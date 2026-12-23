"""Errors, interval scores and the uncertainty of a difference between two models."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .config import SCORED_LEADS


def mae(forecast, measured, daytime) -> float:
    """Mean absolute error over the daytime targets of one lead time."""
    return float(np.abs(forecast - measured)[daytime].mean())


def headline(forecast, measured, daytime) -> float:
    """Mean of the errors 15, 30 and 60 minutes ahead. All arguments have one column per lead time."""
    return float(np.mean([mae(forecast[:, k], measured[:, k], daytime[:, k]) for k in SCORED_LEADS]))


def rmse(forecast, measured, daytime) -> float:
    return float(np.mean([np.sqrt(((forecast[:, k] - measured[:, k])[daytime[:, k]] ** 2).mean())
                          for k in SCORED_LEADS]))


def interval_score(low, high, measured, miss_rate=0.1) -> float:
    """Width of the interval plus a penalty for every kW by which the power falls outside it."""
    outside = np.maximum(low - measured, 0) + np.maximum(measured - high, 0)
    return float((high - low + 2 / miss_rate * outside).mean())


def difference(years, draws=10_000, level=0.95, seed=1):
    """Change in the headline error from model B to model A, with a bootstrap interval.

    `years` holds one tuple (time, error_a, error_b, daytime) per test year; the errors are absolute
    errors with one column per lead time. Weeks are drawn with replacement within each year, so
    that days with similar weather stay together, and the years count equally.
    """
    generator = np.random.default_rng(seed)
    estimates, samples = [], []
    for time, error_a, error_b, daytime in years:
        day = pd.DatetimeIndex(time).normalize()
        week = ((day - day.min()).days // 7).to_numpy()
        count = week.max() + 1
        drawn = generator.integers(count, size=(draws, count))
        parts, resampled = [], []
        for k in SCORED_LEADS:
            use = daytime[:, k]
            total = np.bincount(week[use], (error_a - error_b)[use, k], count)
            cases = np.bincount(week[use], minlength=count)
            parts.append(total.sum() / cases.sum())
            resampled.append(total[drawn].sum(axis=1) / cases[drawn].sum(axis=1))
        estimates.append(np.mean(parts))
        samples.append(np.mean(resampled, axis=0))
    tail = 50 * (1 - level)
    low, high = np.percentile(np.mean(samples, axis=0), [tail, 100 - tail])
    return float(np.mean(estimates)), float(low), float(high)
