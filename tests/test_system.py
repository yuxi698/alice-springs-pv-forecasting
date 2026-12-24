import numpy as np
import pandas as pd
import pytest

from pvnow.scores import difference, headline, interval_score
from pvnow.system import Year, blend, intervals, recalibrate, recent_error, widen_quantiles


def year(number, fold, origins):
    return Year(fold.time[origins], fold.targets(origins), fold.daytime(origins))


def test_recent_error_is_at_least_a_day_old(fold):
    test = year(2017, fold, fold.test)
    forecast = np.repeat(fold.power[fold.test, None], 4, axis=1)
    lead = 3
    target = test.origin + pd.Timedelta(minutes=60)
    day = pd.Timestamp("2017-05-10", tz=target.tz)
    before = recent_error(forecast[:, lead], test, lead, 7)
    changed = Year(test.origin, test.measured.copy(), test.daytime)
    changed.measured[target.normalize() >= day] += 1                        # new measurements from that day on
    after = recent_error(forecast[:, lead], changed, lead, 7)
    same = target.normalize() <= day
    assert np.array_equal(before[same], after[same])                        # that day does not know them yet
    assert not np.array_equal(before[~same], after[~same])


def test_recalibration_removes_a_shadow_that_comes_every_afternoon(fold):
    val, test = (year(0, fold, o) for o in (fold.val, fold.test))
    shaded = []
    for y in (val, test):
        hour = np.stack([(y.origin + pd.Timedelta(minutes=m)).hour for m in (15, 30, 45, 60)], axis=1)
        shaded.append(Year(y.origin, y.measured * np.where((hour >= 14) & (hour < 16), 0.6, 1), y.daytime))
    new_test, _, chosen = recalibrate(test.measured, shaded[1], val.measured, shaded[0])
    before = headline(test.measured, shaded[1].measured, test.daytime)
    after = headline(new_test, shaded[1].measured, test.daytime)
    assert after < 0.6 * before and all(share == 1 for _, share in chosen)


def test_blend_finds_the_better_forecast(fold):
    val = year(0, fold, fold.val)
    noise = np.random.default_rng(0).normal(size=val.measured.shape)
    good, bad = val.measured + 0.01 * noise, val.measured + noise[::-1]
    mixed, _, weight = blend(good, bad, good, bad, val)
    assert (weight >= 0.95).all() and np.allclose(mixed, weight * good + (1 - weight) * bad)


def test_intervals_keep_their_promise_in_every_group():
    generator = np.random.default_rng(0)
    n = 40_000
    group = generator.integers(2, size=(2, n))
    forecast = np.full((2, n), 10.0)
    measured = forecast + generator.normal(size=(2, n)) * np.where(group == 0, 0.2, 2)
    low, high = intervals(forecast[1], group[1], forecast[0], group[0], measured[0])
    for g in (0, 1):
        assert abs(((measured[1] >= low) & (measured[1] <= high))[group[1] == g].mean() - 0.9) < 0.01
    low, high = widen_quantiles(forecast[1] - 0.1, forecast[1] + 0.1, group[1], forecast[0] - 0.1,
                                forecast[0] + 0.1, group[0], measured[0])
    for g in (0, 1):
        assert abs(((measured[1] >= low) & (measured[1] <= high))[group[1] == g].mean() - 0.9) < 0.01


def test_a_negative_margin_cannot_turn_an_interval_inside_out():
    n = 1000
    measured = np.random.default_rng(0).normal(size=n)
    group = np.zeros(n, int)
    wide = np.full(n, 10.0)                             # far too wide in the validation year ...
    narrow = np.full(n, 0.5)                            # ... so the test intervals are narrowed by a lot
    low, high = widen_quantiles(1 - narrow, 1 + narrow, group, -wide, wide, group, measured)
    assert (high >= low).all() and (low >= 0).all()
    assert np.isfinite(interval_score(low, high, measured))


def test_interval_score():
    low, high = np.array([0.0, 0.0]), np.array([1.0, 1.0])
    assert interval_score(low, high, np.array([0.5, 0.5])) == 1
    assert np.isclose(interval_score(low, high, np.array([0.5, 1.1])), 1 + 20 * 0.1 / 2)
    with pytest.raises(ValueError):
        interval_score(high, low, np.array([0.5, 0.5]))             # ends the wrong way round


def test_difference_has_the_right_sign(fold):
    test = year(2017, fold, fold.test)
    error = np.abs(np.random.default_rng(0).normal(size=test.measured.shape))
    estimate, low, high = difference([(test.origin, 0.9 * error, error, test.daytime)], draws=500)
    assert low < estimate < high < 0
    for days in (1, 28):                                # other block lengths give the same estimate
        other = difference([(test.origin, 0.9 * error, error, test.daytime)], draws=500, block_days=days)
        assert np.isclose(other[0], estimate) and other[1] < other[0] < other[2]


def test_difference_draws_the_fits_too(fold):
    test = year(2017, fold, fold.test)
    generator = np.random.default_rng(0)
    error = np.abs(generator.normal(size=test.measured.shape))
    level = np.array([0.7, 0.9, 1.1, 1.3])[:, None, None]           # four fits that differ a lot
    fits = level * error
    one = [(test.origin, fits.mean(axis=0), error, test.daytime)]   # the four fits taken as given
    drawn = [(test.origin, fits, error, test.daytime)]              # another four could have come
    fixed, random = difference(one, draws=2000), difference(drawn, draws=2000)
    assert np.isclose(fixed[0], random[0])                          # same estimate ...
    assert random[2] - random[1] > 3 * (fixed[2] - fixed[1])        # ... much less certain
    swapped = difference([(test.origin, error, fits, test.daytime)], draws=2000)
    assert np.isclose(swapped[0], -random[0]) and swapped[1] < 0 < swapped[2]


def test_difference_refuses_a_year_with_too_few_cases(fold):
    test = year(2017, fold, fold.test)
    error = np.ones(test.measured.shape)
    few = np.zeros_like(test.daytime)
    few[:50] = True                                     # all daytime cases in the first week
    with pytest.raises(ValueError):
        difference([(test.origin, error, error, few)], draws=200)
