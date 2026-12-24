import numpy as np
import pandas as pd
import pytest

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


def test_a_file_for_another_year_or_array_is_refused(tmp_path, records):
    write_years(records, tmp_path / "13")
    Fold(13, YEAR, tmp_path)                                                    # complete: accepted
    good = (tmp_path / "13" / "2014.npz").read_bytes()
    for wrong in ("2013.npz", "2012.npz"):                                      # 2012 is a leap year
        (tmp_path / "13" / "2014.npz").write_bytes((tmp_path / "13" / wrong).read_bytes())
        with pytest.raises(ValueError):
            Fold(13, YEAR, tmp_path)
    (tmp_path / "13" / "2014.npz").write_bytes(good)
    write_years(records["2015":"2015"], tmp_path / "13", source="another download")
    with pytest.raises(ValueError):
        Fold(13, YEAR, tmp_path)
    write_years(records, tmp_path / "19", array=13)                             # filed under the wrong array
    with pytest.raises(ValueError):
        Fold(19, YEAR, tmp_path)


def test_fingerprint_follows_the_data(tmp_path, records, fold, data_dir):
    assert Fold(13, YEAR, data_dir).fingerprint == fold.fingerprint
    changed = records.copy()
    changed.loc[changed.index[-2000], "humidity"] += 1                          # one reading
    write_years(changed, tmp_path / "13")
    assert Fold(13, YEAR, tmp_path).fingerprint != fold.fingerprint


def test_weather_history_adds_three_variables_to_the_trees(fold):
    origins = fold.test[:50]
    plain, more = fold.tree_inputs(origins, latest=False), fold.tree_inputs(origins, False, False, True)
    assert more.shape[1] - plain.shape[1] == 3 * 96
    assert np.array_equal(more[:, 0:384:4], plain[:, :96])                      # power comes first at each step
    assert np.array_equal(more[:, 384:], plain[:, 96:])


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


def test_a_missing_target_removes_the_score_but_not_the_forecast(tmp_path, records):
    changed = records.copy()
    gap = pd.Timestamp(f"{YEAR}-03-10 12:00", tz=records.index.tz)
    changed.loc[gap, "power"] = np.nan
    write_years(changed, tmp_path / "13")
    fold = Fold(13, YEAR, tmp_path)
    issued, scored = fold.time[fold.issuable()], fold.time[fold.test]
    assert set(scored) < set(issued)
    before = gap - pd.Timedelta(minutes=30)             # its 30-minute target is the quarter-hour with the gap
    assert before in issued and before not in scored
    assert gap not in issued                            # the gap is also in the history of later forecasts

