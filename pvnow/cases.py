"""One evaluation: five training years, one validation year, one test year.

A case is a moment at which a forecast is made, called its origin. Its inputs end at the origin,
its four targets are the mean powers of the next four quarter-hours.
"""

from __future__ import annotations

import hashlib
from functools import cached_property

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from .config import (ARRAYS, DAYLIGHT_GHI, HISTORY, POWER_SCALE, TIME_ZONE, TRAINING_YEARS)
from .data import last_hour_statistics, load_filled, load_year
from .weather import WeatherState

LEADS = np.arange(1, 5)
PAST = np.arange(-HISTORY + 1, 1)
FINGERPRINT_VERSION = 3             # 1 left out the five-minute readings; 2 hashed in single precision


def fixed_time_code(coordinates: np.ndarray) -> np.ndarray:
    """Sine and cosine, at one and two cycles, of each time coordinate."""
    angle = 2 * np.pi * coordinates[..., None]
    code = np.concatenate([np.sin(angle), np.cos(angle), np.sin(2 * angle), np.cos(2 * angle)], axis=-1)
    return code.reshape(*coordinates.shape[:-1], -1)


class Fold:
    """Data of one test year. Everything that is learned here comes from the training years."""

    def __init__(self, array, year: int, data_dir="data"):
        self.array, self.year, self.data_dir = array, year, data_dir
        self.filled = load_filled(data_dir, array)      # arrays at other sites: quarter-hours with a filled record
        first = self.first_year = year - TRAINING_YEARS - 1
        five, quarter, sources = [], [], set()
        for y in range(first, year + 1):
            five_year, quarter_year, source = load_year(data_dir, array, y)
            five.append(five_year[:, 0].astype(float))
            quarter.append(quarter_year)
            sources.add(source)
        if len(sources) > 1:
            raise ValueError(f"the years of array {array} come from different downloads: "
                             "run `prepare` again")
        self.source = sources.pop()                 # hash of the download the years were prepared from
        self.five_minute_power = np.concatenate(five)
        quarter = np.concatenate(quarter)
        quarter[0] = np.nan         # this mean belongs to the year before, which is not loaded
        self.time = pd.date_range(f"{first}-01-01", f"{year + 1}-01-01", freq="15min",
                                  inclusive="left", tz=TIME_ZONE)
        self.values, self.irradiance_statistics = quarter[:, :4], quarter[:, 4:]
        self.power, self.irradiance = quarter[:, 0], quarter[:, 1]
        self.latest = self.five_minute_power[::3].copy()    # the newest five minutes at each origin
        self.latest[0] = np.nan

        self.train = self._origins(first, year - 1)
        self.val = self._origins(year - 1, year)
        self.test = self._origins(year, year + 1)

        training = np.asarray(self.time < pd.Timestamp(year - 1, 1, 1, tz=TIME_ZONE))
        rows = self.values[training & np.isfinite(self.values).all(axis=1)]
        self.scaler = StandardScaler().fit(rows)
        self.scaled = self.scaler.transform(self.values.astype("float32"))
        self._training = training

    def _origins(self, first: int, stop: int, need_targets: bool = True) -> np.ndarray:
        """Origins with 24 complete hours behind them and four measured targets in [first, stop).

        The 24 hours decide whether a forecast can be made. The four targets decide whether it can
        be scored at every lead time, which is known only afterwards.
        """
        complete = np.isfinite(self.values).all(axis=1).astype(float)
        history = pd.Series(complete).rolling(HISTORY).sum().to_numpy() == HISTORY
        statistics = np.isfinite(self.irradiance_statistics).all(axis=1)
        measured = np.isfinite(self.power)
        targets = np.zeros(len(measured), bool)
        targets[:-4] = measured[1:-3] & measured[2:-2] & measured[3:-1] & measured[4:]
        begin, end = (pd.Timestamp(y, 1, 1, tz=TIME_ZONE) for y in (first, stop))
        inside = ((self.time + pd.Timedelta(minutes=15) >= begin)
                  & (self.time + pd.Timedelta(minutes=60) < end))
        return np.flatnonzero(history & statistics & inside & (targets | (not need_targets)))

    def issuable(self) -> np.ndarray:
        """Origins of the test year at which a forecast can be made, scored or not.

        `test` holds those of them whose four targets were all measured, so that every lead time is
        scored on the same forecasts. In the years used here that leaves out at most 0.5%.
        """
        return self._origins(self.year, self.year + 1, need_targets=False)

    def scored(self, origins: np.ndarray) -> np.ndarray:
        """Whether each case is scored.

        Always, for the arrays at Alice Springs. At the other sites short gaps were filled so that
        the 24 hours of inputs stay complete; a case is left out when one of its four targets holds
        a filled record of power or irradiance, because that target was not measured.
        """
        if self.filled is None:
            return np.ones(len(origins), bool)
        return ~np.isin(self.time.asi8[origins[:, None] + LEADS], self.filled).any(axis=1)

    # ------------------------------------------------------------------ targets

    def targets(self, origins: np.ndarray) -> np.ndarray:
        """Measured power in kW, one column per lead time."""
        return self.power[origins[:, None] + LEADS]

    def daytime(self, origins: np.ndarray) -> np.ndarray:
        return self.irradiance[origins[:, None] + LEADS] >= DAYLIGHT_GHI

    # ------------------------------------------------------------------- inputs

    @cached_property
    def clock(self) -> np.ndarray:
        """Fraction of the day and of the year at every quarter-hour."""
        day = (self.time.hour * 60 + self.time.minute).to_numpy() / 1440
        length = np.where(self.time.is_leap_year, 366, 365)
        return np.column_stack([day, (self.time.dayofyear.to_numpy() - 1 + day) / length])

    def history_time(self, origins):
        """Day, year and age of every step of the history."""
        steps = origins[:, None] + PAST
        age = np.broadcast_to(PAST / HISTORY, steps.shape)
        return np.concatenate([self.clock[steps], age[..., None]], axis=-1)

    def target_time(self, origins):
        """Day, year and lead of every target."""
        steps = origins[:, None] + LEADS
        lead = np.broadcast_to(LEADS / HISTORY, steps.shape)
        return np.concatenate([self.clock[steps], lead[..., None]], axis=-1)

    def tree_inputs(self, origins, latest=True, irradiance_hour=False,
                    weather_history=False) -> np.ndarray:
        """24 hours of power, the time code of the targets and, if wanted, the newest five minutes,
        the statistics of the last hour of irradiance, and 24 hours of irradiance, temperature and
        humidity next to the power."""
        history = self.scaled[origins[:, None] + PAST]
        history = history.reshape(len(origins), -1) if weather_history else history[..., 0]
        columns = [history, fixed_time_code(self.target_time(origins)).reshape(len(origins), -1)]
        if latest:
            columns.append(self.latest[origins, None] / POWER_SCALE)
        if irradiance_hour:
            columns.append(self.irradiance_statistics[origins])
        return np.hstack(columns).astype("float32")

    # -------------------------------------------------------------- identity

    @cached_property
    def fingerprint(self) -> str:
        """Hash of the cases and of every number that a model or a score reads from the data.

        Stored forecasts carry it. Forecasts are matched to cases by position only, so forecasts
        made from other data must never be scored against these cases. The hash covers the array
        and the years, the origins of the three parts in their order, the quarter-hour means of the
        four variables (inputs and targets), the four statistics of the last hour of irradiance,
        and every five-minute power reading, from which the newest reading and the weather state
        from power are taken. A missing value is part of the data. Every block is hashed in the
        precision in which it was read, together with that precision and its shape, and nothing is
        rounded. A quarter-hour irradiance of 49.999999 W/m2 and one of 50.000000 W/m2 are scored
        differently (daytime starts at 50), so they must not share a fingerprint.
        """
        digest = hashlib.sha256(f"cases, version {FINGERPRINT_VERSION}: array {self.array}, "
                                f"years {self.first_year} to {self.year}".encode())
        for origins in (self.train, self.val, self.test):
            digest.update(len(origins).to_bytes(8, "little"))
            digest.update(origins.astype("<i8").tobytes())
        for block in (self.values, self.irradiance_statistics, self.five_minute_power):
            stored = np.array(block)
            stored = stored.astype(stored.dtype.newbyteorder("<"))      # the same bytes on every machine
            stored[np.isnan(stored)] = np.nan       # one bit pattern for every missing value
            digest.update(f"{stored.dtype.str} {stored.shape}".encode())
            digest.update(stored.tobytes())
        return digest.hexdigest()[:32]

    # ------------------------------------------------------------ weather states

    @cached_property
    def irradiance_state(self) -> WeatherState:
        return WeatherState(self.irradiance_statistics[self._training], DAYLIGHT_GHI)

    @cached_property
    def power_statistics(self) -> np.ndarray:
        """The four last-hour statistics, computed from the array's own power."""
        return last_hour_statistics(pd.Series(self.five_minute_power)).to_numpy()[::3]

    @cached_property
    def power_state(self) -> WeatherState:
        minimum = 0.05 * ARRAYS[self.array].rating_kw
        return WeatherState(self.power_statistics[self._training], minimum)
