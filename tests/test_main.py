import json

import numpy as np
import pytest

from pvnow import __main__ as cli
from pvnow.config import NETWORK_SEEDS
from tests.conftest import YEAR


def store(runs, fold, model, seed, val, test, cases=None):
    folder = cli.stored(runs, fold.array, fold.year, model, seed)
    folder.mkdir(parents=True, exist_ok=True)
    np.save(folder / "val.npy", val)
    np.save(folder / "test.npy", test)
    (folder / "record.json").write_text(json.dumps({"cases": cases or fold.fingerprint}))


def rough_forecast(fold, origins, seed):
    """The power at the origin plus some noise: good enough to stand in for a trained model."""
    noise = np.random.default_rng(seed).normal(scale=0.1, size=(len(origins), 4))
    return np.maximum(fold.power[origins, None] + noise, 0)


def test_forecasts_made_for_other_data_are_refused(tmp_path, fold):
    val, test = (rough_forecast(fold, o, 0) for o in (fold.val, fold.test))
    store(tmp_path, fold, "trees", 11, val, test)
    assert np.array_equal(cli.load(tmp_path, fold, "trees", 11, "test"), test)
    store(tmp_path, fold, "trees", 11, val, test, cases="made for other data")
    with pytest.raises(ValueError):
        cli.load(tmp_path, fold, "trees", 11, "test")
    store(tmp_path, fold, "trees", 11, val, test[:-1])                  # one case short
    with pytest.raises(ValueError):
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
