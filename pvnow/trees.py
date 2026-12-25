"""Boosted trees: one model per lead time."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import xgboost as xgb

from . import config
from .cases import Fold
from .config import POWER_SCALE
from .scores import headline

SETTINGS = dict(max_depth=6, min_child_weight=5, subsample=0.8, colsample_bytree=0.8,
                tree_method="hist", max_bin=256)
CHECK_EVERY = 50                    # trees between two looks at the validation year
PATIENCE = 6                        # looks without improvement before stopping
QUANTILES = np.array(config.QUANTILES)


def _grow(fold, settings, inputs, seed, max_trees, folder, validation_loss):
    """Grow four models side by side and keep the number of trees that is best on the validation year."""
    target = fold.targets(fold.train) / POWER_SCALE
    train = xgb.QuantileDMatrix(fold.tree_inputs(fold.train, **inputs), label=target[:, 0],
                                max_bin=SETTINGS["max_bin"])
    val = xgb.DMatrix(fold.tree_inputs(fold.val, **inputs), label=np.zeros(len(fold.val)))
    models = [xgb.Booster({**SETTINGS, **settings, "seed": seed + lead}, [train, val])
              for lead in range(4)]

    best_loss, best_trees, best_val, waited = np.inf, 0, None, 0
    for trees in range(CHECK_EVERY, max_trees + 1, CHECK_EVERY):
        for lead, model in enumerate(models):
            train.set_label(target[:, lead])
            for step in range(trees - CHECK_EVERY, trees):
                model.update(train, step)
        forecast = POWER_SCALE * np.stack([model.predict(val) for model in models], axis=1)
        loss = validation_loss(forecast)
        if loss < best_loss:
            best_loss, best_trees, best_val, waited = loss, trees, forecast, 0
        else:
            waited += 1
        if waited == PATIENCE:
            break

    test = xgb.DMatrix(fold.tree_inputs(fold.test, **inputs))
    models = [model[:best_trees] for model in models]
    if folder is not None:
        for lead, model in enumerate(models):
            model.save_model(Path(folder) / f"lead{lead}.ubj")
    best_test = POWER_SCALE * np.stack([model.predict(test) for model in models], axis=1)
    return best_val, best_test, {"trees": best_trees, "validation loss": float(best_loss)}


def fit_trees(fold: Fold, seed=11, latest=True, weather_history=False, max_trees=6000,
              device="cuda", folder=None):
    """Point forecasts. Returns forecasts for the validation and the test year in kW, and a record."""
    measured, daytime = fold.targets(fold.val), fold.daytime(fold.val)
    settings = dict(objective="reg:absoluteerror", learning_rate=0.05, device=device)
    inputs = dict(latest=latest, weather_history=weather_history)
    val, test, record = _grow(fold, settings, inputs, seed, max_trees, folder,
                              lambda f: headline(np.maximum(f, 0), measured, daytime))
    return np.maximum(val, 0), np.maximum(test, 0), record


def stored_trees(folder, inputs: np.ndarray) -> np.ndarray:
    """Forecasts in kW of the four stored models of one fit, for any table of inputs."""
    table, columns = xgb.DMatrix(inputs), []
    for lead in range(4):
        model = xgb.Booster()
        model.load_model(Path(folder) / f"lead{lead}.ubj")
        model.set_param({"device": "cpu"})
        columns.append(model.predict(table))
    return np.maximum(POWER_SCALE * np.stack(columns, axis=1), 0)


def fit_quantile_trees(fold: Fold, seed=11, irradiance_hour=False, max_trees=2000, device="cuda",
                       folder=None):
    """Forecasts of five quantiles, sorted, with shape (cases, lead times, quantiles)."""
    measured, daytime = fold.targets(fold.val)[:, :, None], fold.daytime(fold.val)

    def quantile_loss(forecast):
        gap = measured - forecast
        loss = np.maximum(QUANTILES * gap, (QUANTILES - 1) * gap).mean(axis=2)
        return np.mean([loss[daytime[:, lead], lead].mean() for lead in range(4)])

    settings = dict(objective="reg:quantileerror", quantile_alpha=QUANTILES, learning_rate=0.1,
                    device=device)
    inputs = dict(latest=True, irradiance_hour=irradiance_hour)
    val, test, record = _grow(fold, settings, inputs, seed, max_trees, folder, quantile_loss)
    return np.maximum(np.sort(val, axis=2), 0), np.maximum(np.sort(test, axis=2), 0), record
