import json

import numpy as np
import pytest

from pvnow import __main__ as cli
from pvnow.cases import Fold
from pvnow.config import NETWORK_SEEDS, QUANTILES
from tests.conftest import YEAR, at_the_edge_of_daytime, write_years


def store(runs, fold, model, seed, val, test, without=(), **changed):
    """Stores a fit as `train` does. `changed` replaces entries of its record, `without` removes some."""
    folder = cli.stored(runs, fold.array, fold.year, model, seed)
    folder.mkdir(parents=True, exist_ok=True)
    record = {**cli.keep(folder, fold, model, seed, val, test, {}), **changed}
    record = {key: value for key, value in record.items() if key not in without}
    (folder / "record.json").write_text(json.dumps(record))
    return folder


def rough_forecast(fold, origins, seed):
    """The power at the origin plus some noise: good enough to stand in for a trained model."""
    noise = np.random.default_rng(seed).normal(scale=0.1, size=(len(origins), 4))
    return np.maximum(fold.power[origins, None] + noise, 0)


def test_forecasts_made_for_other_data_are_refused(tmp_path, fold):
    val, test = (rough_forecast(fold, o, 0) for o in (fold.val, fold.test))
    store(tmp_path, fold, "trees", 11, val, test)
    assert np.array_equal(cli.load(tmp_path, fold, "trees", 11, "test"), test)
    store(tmp_path, fold, "trees", 11, val, test, cases="made for other data")
    with pytest.raises(ValueError, match="other data"):
        cli.load(tmp_path, fold, "trees", 11, "test")
    store(tmp_path, fold, "trees", 11, val, test[:-1])                  # one case short
    with pytest.raises(ValueError, match="one complete forecast"):
        cli.load(tmp_path, fold, "trees", 11, "test")
    gap = test.copy()
    gap[5, 2] = np.nan
    store(tmp_path, fold, "trees", 11, val, gap)                        # one forecast missing
    with pytest.raises(ValueError, match="one complete forecast"):
        cli.load(tmp_path, fold, "trees", 11, "test")


def test_forecasts_that_cannot_be_checked_are_refused(tmp_path, fold):
    val, test = (rough_forecast(fold, o, 0) for o in (fold.val, fold.test))
    folder = store(tmp_path, fold, "trees", 11, val, test)
    assert np.array_equal(cli.load(tmp_path, fold, "trees", 11, "val"), val)
    for missing in ("cases", "download", "made with", "files"):         # as stored before version 1.2
        store(tmp_path, fold, "trees", 11, val, test, without=(missing,))
        with pytest.raises(ValueError, match="cannot be checked"):
            cli.load(tmp_path, fold, "trees", 11, "test")
    store(tmp_path, fold, "trees", 11, val, test, **{"fingerprint version": 2})    # an older fingerprint
    with pytest.raises(ValueError, match="cannot be checked"):
        cli.load(tmp_path, fold, "trees", 11, "test")
    store(tmp_path, fold, "trees", 11, val, test, without=("fingerprint version",))
    with pytest.raises(ValueError, match="cannot be checked"):
        cli.load(tmp_path, fold, "trees", 11, "test")
    (folder / "record.json").write_text("{}")                           # an empty record
    with pytest.raises(ValueError, match="cannot be checked"):
        cli.load(tmp_path, fold, "trees", 11, "test")
    (folder / "record.json").unlink()                                   # no record at all
    with pytest.raises(ValueError, match="no record"):
        cli.load(tmp_path, fold, "trees", 11, "test")


def test_forecasts_for_data_that_are_scored_differently_are_refused(tmp_path, records):
    """One quarter-hour with 49.999999 W/m2 in one set of data and 50.000000 W/m2 in the other."""
    _, (below, at) = at_the_edge_of_daytime(records, tmp_path)
    val, test = (rough_forecast(below, o, 0) for o in (below.val, below.test))
    store(tmp_path / "runs", below, "trees", 11, val, test)
    assert np.array_equal(cli.load(tmp_path / "runs", below, "trees", 11, "test"), test)
    for part in ("val", "test"):
        with pytest.raises(ValueError, match="other data"):
            cli.load(tmp_path / "runs", at, "trees", 11, part)


def test_forecasts_from_another_download_are_refused(tmp_path, records, fold):
    """The same numbers prepared from another file: the record names the download, so it is compared."""
    val, test = (rough_forecast(fold, o, 0) for o in (fold.val, fold.test))
    store(tmp_path / "runs", fold, "trees", 11, val, test)
    write_years(records, tmp_path / "data" / "13", source="another download")
    other = Fold(13, YEAR, tmp_path / "data")
    assert other.fingerprint == fold.fingerprint and other.source != fold.source
    assert np.array_equal(cli.load(tmp_path / "runs", fold, "trees", 11, "val"), val)
    for part in ("val", "test"):
        with pytest.raises(ValueError, match="another download"):
            cli.load(tmp_path / "runs", other, "trees", 11, part)


def test_forecasts_of_another_shape_are_refused(tmp_path, fold):
    """A point forecast has one number per case and lead time, a quantile forecast one per level."""
    val, test = (rough_forecast(fold, o, 0) for o in (fold.val, fold.test))
    steps = np.array([-0.3, -0.2, 0, 0.2, 0.3])
    levels = lambda forecast, number=5: np.maximum(forecast[..., None] + steps[:number], 0)
    store(tmp_path, fold, "trees", 11, val, test)
    store(tmp_path, fold, "quantile_trees", 11, levels(val), levels(test))
    for part, right in (("val", val), ("test", test)):                  # the right shapes are read
        assert np.array_equal(cli.load(tmp_path, fold, "trees", 11, part), right)
        assert np.array_equal(cli.load(tmp_path, fold, "quantile_trees", 11, part), levels(right))
    wrong = {"trees": [(val[..., None], test[..., None]),               # a third axis of length one
                       (levels(val), levels(test))],                    # quantiles filed as a point forecast
             "quantile_trees": [(val, test),                            # no levels
                                (levels(val, 3), levels(test, 3)),      # three levels instead of five
                                (val[..., None], test[..., None])]}     # one level
    for model, pairs in wrong.items():
        for pair in pairs:
            store(tmp_path, fold, model, 11, *pair)
            for part in ("val", "test"):
                with pytest.raises(ValueError, match="one complete forecast"):
                    cli.load(tmp_path, fold, model, 11, part)


def test_quantile_forecasts_for_other_levels_are_refused(tmp_path, fold, monkeypatch):
    """The levels are told apart by their position only, so the record names them in their order."""
    steps = np.array([-0.3, -0.2, 0, 0.2, 0.3])
    val, test = (np.maximum(rough_forecast(fold, o, 0)[..., None] + steps, 0) for o in (fold.val, fold.test))
    store(tmp_path, fold, "quantile_trees", 11, val, test)
    assert cli.made_with("quantile_trees", 11)["quantiles"] == list(QUANTILES)
    assert "quantiles" not in cli.made_with("trees", 11)
    assert np.array_equal(cli.load(tmp_path, fold, "quantile_trees", 11, "test"), test)
    for other in ((0.05, 0.25, 0.5, 0.75, 0.95), tuple(reversed(QUANTILES))):    # other levels, another order
        monkeypatch.setattr(cli, "QUANTILES", other)
        with pytest.raises(ValueError, match="other settings"):
            cli.load(tmp_path, fold, "quantile_trees", 11, "test")


def test_fits_of_another_version_of_the_code_are_refused(tmp_path, fold, monkeypatch):
    """`FIT_VERSION` is raised when inputs are built or models are fitted in another way."""
    val, test = (rough_forecast(fold, o, 0) for o in (fold.val, fold.test))
    store(tmp_path, fold, "trees", 11, val, test)
    assert np.array_equal(cli.load(tmp_path, fold, "trees", 11, "test"), test)
    monkeypatch.setattr(cli, "FIT_VERSION", cli.FIT_VERSION + 1)
    with pytest.raises(ValueError, match="other settings"):
        cli.load(tmp_path, fold, "trees", 11, "test")
    monkeypatch.setattr(cli, "__version__", "9.9.9")                    # the version of the package alone …
    monkeypatch.setattr(cli, "FIT_VERSION", cli.FIT_VERSION - 1)
    assert np.array_equal(cli.load(tmp_path, fold, "trees", 11, "test"), test)  # … does not refuse a fit


def test_a_file_that_was_changed_after_storing_is_refused(tmp_path, fold):
    val, test = (rough_forecast(fold, o, 0) for o in (fold.val, fold.test))
    folder = store(tmp_path, fold, "trees", 11, val, test)
    np.save(folder / "test.npy", test[::-1].copy())                     # same shape, other rows
    assert np.array_equal(cli.load(tmp_path, fold, "trees", 11, "val"), val)
    with pytest.raises(ValueError, match="not the file that was stored"):
        cli.load(tmp_path, fold, "trees", 11, "test")


def test_forecasts_made_with_other_settings_are_refused(tmp_path, fold, monkeypatch):
    val, test = (rough_forecast(fold, o, 0) for o in (fold.val, fold.test))
    store(tmp_path, fold, "trees", 11, val, test, **{"made with": cli.made_with("trees", 11)})
    assert np.array_equal(cli.load(tmp_path, fold, "trees", 11, "val"), val)
    store(tmp_path, fold, "trees", 11, val, test, **{"made with": cli.made_with("trees_power_history", 11)})
    with pytest.raises(ValueError, match="other settings"):
        cli.load(tmp_path, fold, "trees", 11, "test")
    store(tmp_path, fold, "trees", 11, val, test, **{"made with": cli.made_with("trees", 11)})
    monkeypatch.setattr(cli, "HISTORY", 48)                             # a shared setting was changed since
    with pytest.raises(ValueError, match="other settings"):
        cli.load(tmp_path, fold, "trees", 11, "test")


def test_evaluate_scores_every_kind_of_interval(tmp_path, fold, data_dir):
    for model, seeds in (("trees", (11,)), ("network", NETWORK_SEEDS)):
        for seed in seeds:
            store(tmp_path, fold, model, seed, *(rough_forecast(fold, o, seed) for o in (fold.val, fold.test)))
    errors, table = cli.evaluate_year(13, YEAR, data_dir, tmp_path)
    assert errors.loc["combined system", "MAE"] < errors.loc["trees", "MAE"]
    assert len(table) == 8 and table["coverage %"].between(85, 95).all()
    assert list(table.index[:2]) == ["trees, one width", "trees, by level"]
    assert table.loc["combined system, by level", "mean width W"] != table.loc["combined system, one width", "mean width W"]

    steps = np.array([-0.3, -0.2, 0, 0.2, 0.3])
    for model in ("quantile_trees", "quantile_trees_irradiance"):
        store(tmp_path, fold, model, 11, *(np.maximum(rough_forecast(fold, o, 1)[..., None] + steps, 0)
                                           for o in (fold.val, fold.test)))
    _, table = cli.evaluate_year(13, YEAR, data_dir, tmp_path)
    assert len(table) == 14 and (table["mean width W"] > 0).all()
    corrected = table[table.index.str.contains("corrected")]
    assert len(corrected) == 4 and corrected["coverage %"].between(85, 95).all()
    assert {"overcast %", "variable cloud %", "clear %"} <= set(table.columns)


def test_the_version_is_the_same_everywhere():
    import re
    from pathlib import Path

    import pvnow
    text = (Path(__file__).parents[1] / "pyproject.toml").read_text()
    assert re.search(r'^version = "(.+)"$', text, re.M).group(1) == pvnow.__version__
