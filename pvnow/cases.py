"""One evaluation: five training years, one validation year, one test year.

A case is a moment at which a forecast is made, called its origin. Its inputs end at the origin,
its four targets are the mean powers of the next four quarter-hours.
"""

from __future__ import annotations

from functools import cached_property
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from .config import (ARRAYS, DAYLIGHT_GHI, HISTORY, POWER_SCALE, TIME_ZONE, TRAINING_YEARS)
from .data import last_hour_statistics
from .weather import WeatherState

LEADS = np.arange(1, 5)
PAST = np.arange(-HISTORY + 1, 1)


def fixed_time_code(coordinates: np.ndarray) -> np.ndarray:
    """Sine and cosine, at one and two cycles, of each time coordinate."""
    angle = 2 * np.pi * coordinates[..., None]
    code = np.concatenate([np.sin(angle), np.cos(angle), np.sin(2 * angle), np.cos(2 * angle)], axis=-1)
    return code.reshape(*coordinates.shape[:-1], -1)


class Fold:
    """Data of one test year. Everything that is learned here comes from the training years."""

    def __init__(self, array: int, year: int, data_dir="data"):
        self.array, self.year = array, year
        first = year - TRAINING_YEARS - 1
        five, quarter = [], []
        for y in range(first, year + 1):
            with np.load(Path(data_dir) / str(array) / f"{y}.npz") as file:
                five.append(file["five"][:, 0].astype(float))
                quarter.append(file["quarter"])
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

    def _origins(self, first: int, stop: int) -> np.ndarray:
        """Origins with 24 complete hours behind them and four measured targets in [first, stop)."""
        complete = np.isfinite(self.values).all(axis=1).astype(float)
        history = pd.Series(complete).rolling(HISTORY).sum().to_numpy() == HISTORY
        statistics = np.isfinite(self.irradiance_statistics).all(axis=1)
        measured = np.isfinite(self.power)
        targets = np.zeros(len(measured), bool)
        targets[:-4] = measured[1:-3] & measured[2:-2] & measured[3:-1] & measured[4:]
        begin, end = (pd.Timestamp(y, 1, 1, tz=TIME_ZONE) for y in (first, stop))
        inside = ((self.time + pd.Timedelta(minutes=15) >= begin)
                  & (self.time + pd.Timedelta(minutes=60) < end))
        return np.flatnonzero(history & statistics & targets & inside)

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

    def tree_inputs(self, origins, latest=True, irradiance_hour=False) -> np.ndarray:
        """24 hours of power, the time code of the targets and, if wanted, the newest five minutes
        and the statistics of the last hour of irradiance."""
        columns = [self.scaled[origins[:, None] + PAST, 0],
                   fixed_time_code(self.target_time(origins)).reshape(len(origins), -1)]
        if latest:
            columns.append(self.latest[origins, None] / POWER_SCALE)
        if irradiance_hour:
            columns.append(self.irradiance_statistics[origins])
        return np.hstack(columns).astype("float32")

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
