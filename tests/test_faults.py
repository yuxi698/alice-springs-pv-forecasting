import argparse
import copy

import numpy as np
import pandas as pd
import pytest

from pvnow import __main__ as cli
from pvnow import faults
from pvnow.cases import Fold
from pvnow.config import TIME_ZONE
from tests.conftest import artificial_records, write_years
from tests.test_main import store


@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    """Seven artificial years in which the weather logger writes zeros during the outage of 2016."""
    records = artificial_records(2010, 2016, seed=1)
    start, end = (pd.Timestamp(moment, tz=TIME_ZONE) for moment in faults.OUTAGE)
    during = (records.index >= start) & (records.index <= end)
    records.loc[during, ["ghi", "temperature", "humidity"]] = 0
    folder = tmp_path_factory.mktemp("outage")
    write_years(records, folder / "13")
    return folder


@pytest.fixture(scope="module")
def fold(data_dir):
    return Fold(13, faults.YEAR, data_dir)


def outage_window():
    return tuple(pd.Timestamp(moment, tz=TIME_ZONE) for moment in faults.OUTAGE)


def test_the_normal_evaluation_makes_no_forecast_during_the_outage(fold):
    start, end = outage_window()
    time = fold.time[fold.test]
    assert not ((time > start) & (time <= end)).any()
    assert ((time > end + pd.Timedelta(days=1)) & (time < end + pd.Timedelta(days=2))).any()


def test_zeros_are_put_back_only_where_the_logger_wrote_them(fold):
    start, end = outage_window()
    faulty = faults.as_written(fold)
    inside = np.asarray((fold.time > start + pd.Timedelta(minutes=15)) & (fold.time <= end))
    assert (faulty.values[inside, 1:] == 0).all() and np.isnan(fold.values[inside, 1:]).all()
    assert np.array_equal(faulty.values[:, 0], fold.values[:, 0], equal_nan=True)       # power is untouched
    away = np.asarray((fold.time < start) | (fold.time > end + pd.Timedelta(hours=1)))
    assert np.array_equal(faulty.values[away], fold.values[away], equal_nan=True)
    assert np.array_equal(faulty.irradiance_statistics[away], fold.irradiance_statistics[away], equal_nan=True)
    assert np.array_equal(faulty.scaled[away], fold.scaled[away], equal_nan=True)
    assert faulty.irradiance_state is fold.irradiance_state                             # nothing is learned again


def test_the_new_origins_lie_in_the_outage(fold):
    start, end = outage_window()
    origins, inside = faults.outage_origins(fold, faults.as_written(fold))
    assert inside.sum() > 1500 and not np.isin(origins, fold.test).any()
    time = fold.time[origins]
    assert ((time[inside] >= start) & (time[inside] <= end)).all()
    assert (time[~inside] > end).all() and (time[~inside] <= end + pd.Timedelta(days=1)).all()


def test_reference_days_are_normal_test_cases(fold):
    reference = faults.reference_cases(fold)
    days = fold.time[reference].normalize().unique()
    assert np.isin(reference, fold.test).all() and len(days) == 32


def test_clear_sky_follows_the_sun():
    pytest.importorskip("pvlib")
    time = pd.date_range("2016-06-20", periods=96, freq="15min", tz=TIME_ZONE)
    clear = faults.clear_sky_irradiance(time)
    assert clear[:20].max() == 0 and 500 < clear.max() < 800               # night; a winter noon
    assert 12 <= time[int(np.argmax(clear))].hour <= 13


def test_change_between_two_models():
    time = pd.date_range("2016-06-18", periods=10 * 96, freq="15min", tz=TIME_ZONE)
    generator = np.random.default_rng(0)
    worse, better = (np.abs(generator.normal(size=(len(time), 4))) * scale for scale in (1.0, 0.8))
    day = np.ones((len(time), 4), bool)
    estimate, low, high = faults.change(worse, better, time, day, draws=500)
    assert 0 < low < estimate < high and np.isclose(estimate, 1000 * (worse - better)[:, [0, 1, 3]].mean())


def test_trees_that_read_the_weather_suffer_in_the_outage(fold, data_dir, tmp_path, capsys):
    pytest.importorskip("pvlib")
    from pvnow.trees import fit_trees
    small = copy.copy(fold)
    small.train = fold.train[::8]
    for model in ("trees_power_history", "trees_weather_history"):
        folder = cli.stored(tmp_path, 13, faults.YEAR, model, 11)
        folder.mkdir(parents=True)
        val, test, _ = fit_trees(small, max_trees=100, device="cpu", folder=folder, **cli.MODELS[model][1])
        store(tmp_path, fold, model, 11, val, test)
    cli.outage(argparse.Namespace(array=13, data=data_dir, runs=tmp_path))
    printed = capsys.readouterr().out
    line = next(row for row in printed.splitlines() if row.strip().startswith("trees_weather_history - "))
    assert float(line.split("outage ")[1].split(" ")[0]) > 50              # W worse than power-only trees
    assert "trees_power_history" in printed and "ratio" in printed
