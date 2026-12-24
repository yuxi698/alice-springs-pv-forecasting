"""The logger outage of 2016: what a system does when its weather sensors read zero.

From 17 June to 5 July 2016 the weather logger of the site wrote zeros for irradiance, temperature
and humidity while the arrays kept working. The cleaning rules recognise such zeros and remove
them, so the normal evaluation makes no forecast on these days.

This module asks what a system without that rule would have forecast. It puts the zeros back,
lets the trained models of the test year 2016 forecast through the outage, and compares their
errors with those of the same models on the 16 days before and after. No irradiance was measured
during the outage, so daytime is defined by the irradiance of a cloudless sky, which needs the
package pvlib.
"""

from __future__ import annotations

import copy

import numpy as np
import pandas as pd

from .cases import LEADS, Fold
from .config import DAYLIGHT_GHI, SCORED_LEADS, SITE, TIME_ZONE
from .data import VARIABLES, last_hour_statistics, load_year, quarter_hours

YEAR = 2016
OUTAGE = ("2016-06-17 22:10", "2016-07-05 13:30")   # first and last record with power but no weather
REFERENCE = (("2016-06-01", "2016-06-17"), ("2016-07-07", "2016-07-23"))


def as_written(fold: Fold) -> Fold:
    """A copy of the fold in which the weather of the outage reads zero, as the logger wrote it.

    Only the inputs of the models change. The measured power, the targets and everything that was
    learned from the training years stay as they are.
    """
    years = range(fold.first_year, fold.year + 1)
    five = np.concatenate([load_year(fold.data_dir, fold.array, y)[0] for y in years]).astype(float)
    time = pd.date_range(f"{years[0]}-01-01", f"{fold.year + 1}-01-01", freq="5min",
                         inclusive="left", tz=TIME_ZONE)
    start, end = (pd.Timestamp(moment, tz=TIME_ZONE) for moment in OUTAGE)
    removed = ((time >= start) & (time <= end) & np.isfinite(five[:, 0])
               & ~np.isfinite(five[:, 1:]).all(axis=1))
    five[removed, 1:] = 0
    records = pd.DataFrame(five, index=time, columns=VARIABLES)
    quarter = quarter_hours(records).join(last_hour_statistics(records["ghi"]))
    quarter = quarter.reindex(fold.time).to_numpy()

    # Replace only the quarter-hours that a zero reaches: three records for a mean, twelve for the
    # statistics of the last hour. Everything else stays exactly as the models saw it in training.
    reached = pd.Series(removed.astype(float))
    in_mean = reached.rolling(3, min_periods=1).max().to_numpy()[::3] > 0
    in_hour = reached.rolling(12, min_periods=1).max().to_numpy()[::3] > 0

    fold.irradiance_state                                   # fitted before the copy, so both share it
    faulty = copy.copy(fold)
    faulty.values = fold.values.copy()
    faulty.values[in_mean, 1:] = quarter[in_mean, 1:4]
    faulty.irradiance_statistics = fold.irradiance_statistics.copy()
    faulty.irradiance_statistics[in_hour] = quarter[in_hour, 4:]
    faulty.scaled = fold.scaler.transform(faulty.values.astype("float32"))
    return faulty


def outage_origins(fold: Fold, faulty: Fold):
    """Origins that exist only because the zeros were put back, and whether each lies in the outage.

    The few origins just after the outage, whose 24 hours of history still reach into it, are
    returned too but are not scored.
    """
    every = faulty._origins(fold.year, fold.year + 1)
    new = np.setdiff1d(every, fold.test)
    time = fold.time[new]
    new = new[(time >= pd.Timestamp("2016-06-17", tz=TIME_ZONE))
              & (time < pd.Timestamp("2016-07-08", tz=TIME_ZONE))]
    start, end = (pd.Timestamp(moment, tz=TIME_ZONE) for moment in OUTAGE)
    return new, np.asarray((fold.time[new] >= start) & (fold.time[new] <= end))


def reference_cases(fold: Fold) -> np.ndarray:
    """The normal test cases of the 16 days before and the 16 days after the outage."""
    time, chosen = fold.time[fold.test], np.zeros(len(fold.test), bool)
    for start, stop in REFERENCE:
        chosen |= (time >= pd.Timestamp(start, tz=TIME_ZONE)) & (time < pd.Timestamp(stop, tz=TIME_ZONE))
    return fold.test[chosen]


def clear_sky_irradiance(time: pd.DatetimeIndex) -> np.ndarray:
    """Irradiance of a cloudless sky in W/m2 for quarter-hours labelled by their end.

    Ineichen model at the middle of every five minutes, then the mean of three, like the
    measurements. `time` must be a regular quarter-hour axis.
    """
    try:
        import pvlib
    except ImportError as error:
        raise ImportError("this step needs pvlib: pip install pvlib") from error
    place = pvlib.location.Location(SITE["latitude"], SITE["longitude"], tz=TIME_ZONE,
                                    altitude=SITE["altitude"])
    five = pd.date_range(time[0] - pd.Timedelta(minutes=10), time[-1], freq="5min")
    clear = place.get_clearsky(five - pd.Timedelta(minutes=2.5), model="ineichen")["ghi"]
    return clear.to_numpy().reshape(-1, 3).mean(axis=1)


def daytime(origins: np.ndarray, clear: np.ndarray) -> np.ndarray:
    """A target counts as daytime when a cloudless sky would give at least 50 W/m2."""
    return clear[origins[:, None] + LEADS] >= DAYLIGHT_GHI


def absolute_errors(forecasts, measured) -> np.ndarray:
    """Absolute errors in kW, averaged over the fits of a model. forecasts: (fits, cases, leads)."""
    return np.abs(np.asarray(forecasts, float) - measured).mean(axis=0)


def mean_errors(errors, day) -> list:
    """Daytime MAE in W for each lead time, then the mean of 15, 30 and 60 minutes."""
    each = [1000 * errors[day[:, lead], lead].mean() for lead in range(errors.shape[1])]
    return each + [float(np.mean([each[lead] for lead in SCORED_LEADS]))]


def change(errors_a, errors_b, time, day, draws=5000, level=0.95, seed=1):
    """Headline error of model A minus that of model B in W, with a bootstrap interval.

    Whole days are drawn with replacement among the days that have cases. The fits are not drawn.
    """
    number, days = pd.factorize(pd.DatetimeIndex(time).normalize())
    total = np.stack([np.bincount(number[day[:, k]], (errors_a - errors_b)[day[:, k], k], len(days))
                      for k in SCORED_LEADS], axis=1)
    cases = np.stack([np.bincount(number[day[:, k]], minlength=len(days)) for k in SCORED_LEADS], axis=1)
    total, cases = total[cases[:, 0] > 0], cases[cases[:, 0] > 0]
    drawn = np.random.default_rng(seed).integers(len(total), size=(draws, len(total)))
    samples = (total[drawn].sum(axis=1) / cases[drawn].sum(axis=1)).mean(axis=1)
    tail = 50 * (1 - level)
    low, high = np.percentile(samples, [tail, 100 - tail])
    return 1000 * float((total.sum(axis=0) / cases.sum(axis=0)).mean()), 1000 * low, 1000 * high
