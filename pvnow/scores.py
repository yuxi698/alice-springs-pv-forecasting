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
    if np.any(np.asarray(high) < np.asarray(low)):
        raise ValueError("an interval ends below its start")
    outside = np.maximum(low - measured, 0) + np.maximum(measured - high, 0)
    return float((high - low + 2 / miss_rate * outside).mean())


def difference(years, draws=10_000, level=0.95, seed=1, block_days=7):
    """Change in the headline error from model B to model A, with a bootstrap interval.

    `years` holds one tuple (time, error_a, error_b, daytime) per test year. The errors are absolute
    errors with one row per case and one column per lead time. A model that was trained several
    times brings one such table per fit, stacked along a first axis; the two models may have
    different numbers of fits, and the estimate is the difference between their mean errors.

    Blocks of `block_days` days are drawn with replacement within each year, the same blocks for
    both models, so that days with similar weather stay together. The fits of a model are drawn
    with replacement too, separately for each model, because another set of fits would give another
    difference. The years count equally.

    The interval describes these test years and these fits; it is not an interval for other years.
    A high level leaves few draws beyond each end: at 99.55%, the level of the eleven final tests,
    10,000 draws leave 23. Those tests were repeated with 100,000 draws, which moved no end by
    more than 7% of the half-width of its interval.
    """
    generator = np.random.default_rng(seed)
    estimates, samples = [], []
    for time, error_a, error_b, daytime in years:
        fits = [np.asarray(e, float)[None] if np.ndim(e) == 2 else np.asarray(e, float)
                for e in (error_a, error_b)]
        day = pd.DatetimeIndex(time).normalize()
        block = ((day - day.min()).days // block_days).to_numpy()
        count = block.max() + 1
        drawn = generator.integers(count, size=(draws, count))
        times_drawn = np.zeros((draws, count))
        np.add.at(times_drawn, (np.arange(draws)[:, None], drawn), 1)
        share = [generator.multinomial(len(f), np.full(len(f), 1 / len(f)), size=draws) / len(f)
                 if len(f) > 1 else np.ones((draws, 1)) for f in fits]
        parts, resampled = [], []
        for k in SCORED_LEADS:
            use = daytime[:, k]
            cases = np.bincount(block[use], minlength=count)
            cases_drawn = times_drawn @ cases
            if (cases_drawn == 0).any():
                raise ValueError("too few daytime cases: a resampled year would be empty")
            totals = [np.stack([np.bincount(block[use], fit[use, k], count) for fit in f])
                      for f in fits]                                    # one row per fit
            parts.append((totals[0].mean(axis=0) - totals[1].mean(axis=0)).sum() / cases.sum())
            change = share[0] @ totals[0] - share[1] @ totals[1]        # one row per draw
            resampled.append((times_drawn * change).sum(axis=1) / cases_drawn)
        estimates.append(np.mean(parts))
        samples.append(np.mean(resampled, axis=0))
    tail = 50 * (1 - level)
    low, high = np.percentile(np.mean(samples, axis=0), [tail, 100 - tail])
    return float(np.mean(estimates)), float(low), float(high)
