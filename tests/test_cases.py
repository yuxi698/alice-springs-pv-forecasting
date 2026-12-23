import numpy as np
import pandas as pd

from pvnow import data
from pvnow.cases import Fold
from tests.conftest import YEAR, write_years


def test_years_do_not_overlap(fold):
    year = lambda origins, step: set((fold.time[origins] + pd.Timedelta(minutes=15 * step)).year)
    for step in (1, 4):                                         # first and last target
        assert year(fold.train, step) == set(range(YEAR - 6, YEAR - 1))
        assert year(fold.val, step) == {YEAR - 1}
        assert year(fold.test, step) == {YEAR}


def test_targets_are_the_next_four_quarter_hours(fold):
    origin = fold.test[1000]
    assert np.array_equal(fold.targets(np.array([origin]))[0], fold.power[origin + 1:origin + 5])


def test_newest_reading_ends_at_the_origin(fold, records):
    origin = fold.test[1000]
    assert np.isclose(fold.latest[origin], records["power"].loc[fold.time[origin]], rtol=1e-6)


def test_nothing_after_the_origin_enters_the_inputs(tmp_path, records, fold):
    cut = pd.Timestamp(f"{YEAR}-07-01 12:00", tz=records.index.tz)
    changed = records.copy()
    changed.loc[changed.index > cut] *= 0.5
    write_years(changed, tmp_path / "13")
    other = Fold(13, YEAR, tmp_path)
    before = fold.test[fold.time[fold.test] <= cut][-500:]
    assert (fold.targets(before[-1:]) != other.targets(before[-1:])).all()      # the change is real
    assert np.array_equal(fold.tree_inputs(before, True, True), other.tree_inputs(before, True, True))
    assert np.array_equal(fold.scaled[:before[-1] + 1], other.scaled[:before[-1] + 1], equal_nan=True)
    for name in ("irradiance", "power"):
        a, b = (getattr(f, f"{name}_state").labels(getattr(f, f"{name}_statistics")[before])
                for f in (fold, other))
        assert np.array_equal(a, b)


def test_a_gap_removes_every_case_it_touches(tmp_path, records):
    changed = records.copy()
    gap = pd.Timestamp(f"{YEAR}-03-10 12:00", tz=records.index.tz)
    changed.loc[gap, "ghi"] = np.nan
    write_years(changed, tmp_path / "13")
    fold = Fold(13, YEAR, tmp_path)
    times = fold.time[fold.test]
    missing = times[(times >= gap - pd.Timedelta(hours=3)) & (times < gap + pd.Timedelta(hours=26))]
    assert missing.max() >= gap + pd.Timedelta(hours=24)                        # cases resume …
    assert not ((missing >= gap) & (missing < gap + pd.Timedelta(hours=24))).any()   # … after a day
