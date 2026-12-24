"""What happens to the forecasts after training.

    1. Online recalibration   add a share of the recent error at the same time of day
    2. Blending               weighted mean of trees and networks
    3. Prediction intervals   wide or narrow, depending on what the last hour looked like

Every setting is chosen on the validation year and then used unchanged in the test year.
Forecasts and measurements are in kW, with one row per case and one column per lead time.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import LEAD_MINUTES
from .scores import mae


@dataclass
class Year:
    """Measurements of one year at the cases that are scored."""

    origin: pd.DatetimeIndex
    measured: np.ndarray
    daytime: np.ndarray


# ------------------------------------------------------------------------ 1. online recalibration

def recent_error(forecast: np.ndarray, year: Year, lead: int, days: int) -> np.ndarray:
    """Median error of the last `days` days at the clock time of each target, for one lead time.

    The errors are laid out as a table with one row per day and one column per clock time. The median
    of the rows above a day is what was known when that day began. So the newest error used is always
    a full day older than the target, and nothing from the future can enter.
    """
    target = year.origin + pd.Timedelta(minutes=LEAD_MINUTES[lead])
    day, clock = target.normalize().tz_localize(None), target.hour * 60 + target.minute
    in_year = day.year == year.origin[-1].year

    errors = pd.Series(year.measured[:, lead] - forecast, index=[day, clock])[in_year]
    first = pd.Timestamp(day[in_year][0].year, 1, 1)
    table = errors.unstack().reindex(pd.date_range(first, first + pd.DateOffset(years=1)))
    known = table.shift(1).rolling(days, min_periods=1).median()

    row, column = known.index.get_indexer(day), known.columns.get_indexer(clock)
    found = (row >= 0) & (column >= 0)
    result = np.zeros(len(forecast))        # stays zero where no earlier error exists
    result[found] = np.nan_to_num(known.to_numpy()[row[found], column[found]])
    return result


def recalibrate(test, test_year: Year, val, val_year: Year):
    """Returns both forecasts corrected, and the chosen (days, share) for each lead time."""
    new_test, new_val, chosen = np.empty_like(test), np.empty_like(val), []
    for lead in range(len(LEAD_MINUTES)):
        best = np.inf, None, None, None
        for days in (7, 14, 28):
            correction = recent_error(val[:, lead], val_year, lead, days)
            for share in (0, 0.25, 0.5, 0.75, 1):
                candidate = np.maximum(val[:, lead] + share * correction, 0)
                error = mae(candidate, val_year.measured[:, lead], val_year.daytime[:, lead])
                if error < best[0]:
                    best = error, days, share, candidate
        _, days, share, new_val[:, lead] = best
        correction = recent_error(test[:, lead], test_year, lead, days)
        new_test[:, lead] = np.maximum(test[:, lead] + share * correction, 0)
        chosen.append((days, share))
    return new_test, new_val, chosen


# ------------------------------------------------------------------------------------ 2. blending

def blend(test_a, test_b, val_a, val_b, val_year: Year):
    """Weighted mean of two forecasts, with one weight per lead time."""
    grid = np.linspace(0, 1, 21)
    weight = np.empty(len(LEAD_MINUTES))
    for lead in range(len(weight)):
        errors = [mae(w * val_a[:, lead] + (1 - w) * val_b[:, lead], val_year.measured[:, lead],
                      val_year.daytime[:, lead]) for w in grid]
        weight[lead] = grid[int(np.argmin(errors))]
    return weight * test_a + (1 - weight) * test_b, weight * val_a + (1 - weight) * val_b, weight


# ------------------------------------------------------------------------------------ 3. intervals

def groups(val, test, val_state=None, test_state=None):
    """Group numbers for the validation and the test cases of one lead time.

    Without states there is one group. With states there are twelve: three levels of the forecast,
    with limits from the validation year, times four states.
    """
    if val_state is None:
        return np.zeros(len(val), int), np.zeros(len(test), int)
    limits = np.quantile(val, [1 / 3, 2 / 3])
    return 4 * np.digitize(val, limits) + val_state, 4 * np.digitize(test, limits) + test_state


def intervals(test, test_group, val, val_group, val_measured, miss_rate=0.1):
    """Split conformal prediction within groups, for one lead time.

    The errors of a group in the validation year say how far the power may lie from the forecast.
    Groups with fewer than 200 validation cases use the errors of all groups together.
    """
    errors = val_measured - val
    low, high = np.empty(len(test)), np.empty(len(test))
    for group in np.unique(test_group):
        own = errors[val_group == group]
        ordered = np.sort(own if len(own) >= 200 else errors)
        n = len(ordered)
        lower = max(int(np.floor((n + 1) * miss_rate / 2)), 1)
        upper = min(int(np.ceil((n + 1) * (1 - miss_rate / 2))), n)
        here = test_group == group
        low[here] = test[here] + ordered[lower - 1]
        high[here] = test[here] + ordered[upper - 1]
    return np.maximum(low, 0), np.maximum(high, 0)


def widen_quantiles(test_low, test_high, test_group, val_low, val_high, val_group, val_measured,
                    miss_rate=0.1):
    """Conformalised quantile regression within groups, for the quantile trees and one lead time."""
    outside = np.maximum(val_low - val_measured, val_measured - val_high)   # negative if inside
    low, high = test_low.copy(), test_high.copy()
    for group in np.unique(test_group):
        own = outside[val_group == group]
        ordered = np.sort(own if len(own) >= 200 else outside)
        n = len(ordered)
        margin = ordered[min(int(np.ceil((n + 1) * (1 - miss_rate))), n) - 1]
        here = test_group == group
        low[here] -= margin
        high[here] += margin
    low = np.maximum(low, 0)
    return low, np.maximum(high, low)       # a negative margin must not turn an interval inside out
