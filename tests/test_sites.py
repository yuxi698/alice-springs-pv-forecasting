"""Arrays at other sites: the conversion of their files, and the cases that are not scored."""

import numpy as np
import pandas as pd
import pytest

from pvnow import __main__ as cli
from pvnow import config, data, sites
from pvnow.cases import LEADS, Fold
from pvnow.config import NETWORK_SEEDS, POWER_SCALE, TIME_ZONE
from tests.conftest import YEAR, write_years
from tests.test_main import rough_forecast, store


def test_arrays_are_named_by_a_number_or_a_word():
    assert config.array_key("13") == 13 and config.array_key("golden") == "golden"
    for name in sites.SOURCES:
        assert config.ARRAYS[name].other_site and config.ARRAYS[name].rating_kw == POWER_SCALE
    assert not config.ARRAYS[13].other_site and not config.ARRAYS[19].other_site


def daily_file(folder, day, minutes, power, extra_column=False):
    stamps = pd.Timestamp(day) + pd.to_timedelta(minutes, unit="min")
    table = pd.DataFrame({"measured_on": stamps.strftime("%Y-%m-%d %H:%M:%S"), "ac_power__1": power,
                          "poa_irradiance__2": 500.0, "ambient_temp__3": 10.0})
    if extra_column:
        table["ambient_temp__4"] = 11.0
    table.to_csv(folder / f"system_10__date_{day.replace('-', '_')}.csv", index=False)


def test_five_minute_means_use_nothing_later_than_their_stamp(tmp_path):
    minutes = np.array([m for m in range(30) if m not in (7, 10, 11)])      # one record missing, then two
    daily_file(tmp_path, "2017-06-01", minutes, power=minutes.astype(float))
    daily_file(tmp_path, "2017-06-02", np.arange(30), power=np.arange(30.0), extra_column=True)
    means = sites.five_minute_means(tmp_path)["power"]
    assert means.loc["2017-06-01 00:05"] == 2                   # the records stamped 00:00 to 00:04
    assert means.loc["2017-06-01 00:10"] == np.mean([5, 6, 8, 9])           # four of five are enough
    assert np.isnan(means.loc["2017-06-01 00:15"])              # three are not
    assert means.loc["2017-06-01 00:30"] == 27                  # 00:25 to 00:29; nothing after the stamp
    assert means.index.max() == pd.Timestamp("2017-06-01 00:30")            # the second file is not used:
    with pytest.raises(ValueError):                             # it has two columns of temperature
        sites.five_minute_means(tmp_path / "nothing here")


def test_the_file_of_the_provider_is_read_on_its_five_minute_stamps(tmp_path):
    rows = ["timestamp,Active_Power,Wind_Speed,Weather_Temperature_Celsius,Global_Horizontal_Radiation",
            '"2022-03-01 12:00:00",10,1,25,800', '"2022-03-01 12:02:30",99,1,25,800',
            '"2022-03-01 12:05:00",11,1,25,810', '"2022-03-01 12:05:00",98,1,25,810',
            '"2022-03-01 12:10:00",12,1,25,820']
    (tmp_path / "file.csv").write_text("\n".join(rows))
    table = sites.read_dka(tmp_path / "file.csv")
    assert table["power"].tolist() == [10, 11, 12] and table["ghi"].tolist() == [800, 810, 820]
    assert set(table.columns) == {"power", "ghi", "temperature"}         # stamps off the grid and repeated stamps are dropped


def sunny_days(source, days=4, first="2022-03-01"):
    """Five-minute records of an array that follows a midday bell exactly."""
    time = pd.date_range(first, periods=288 * days, freq="5min")
    hour = (time.hour + time.minute / 60).to_numpy()
    bell = np.clip(np.sin(np.pi * (hour - 6) / 12), 0, None)
    scale = 1000 if source.watts else 1
    return pd.DataFrame({"power": 0.8 * source.rating_kw * scale * bell, "ghi": 1000 * bell,
                         "temperature": 15 + 10 * bell}, index=time)


def test_conversion_rules():
    pytest.importorskip("pvlib")
    source = sites.SOURCES["yulara_sd1"]
    records = sunny_days(source)
    at = lambda clock: pd.Timestamp(f"2022-03-01 {clock}")
    records.loc[at("10:00"), "power"] = np.nan                               # one record missing
    records.loc[at("11:00"):at("11:20"), "power"] = np.nan                   # five in a row
    records.loc[at("13:00"):at("14:00"), "ghi"] = np.nan                     # thirteen in a row
    records.loc[at("15:00"), "ghi"] = 5000.0                                 # outside the valid range
    records.loc["2022-03-03", "power"] = 0.0                                 # the array stands still for a day
    records.loc[pd.Timestamp("2022-03-03 12:00"), "power"] = np.nan          # ... with a gap in it
    table, power, irradiance = sites.converted(records, source)

    assert np.isclose(table["power"].max(), 0.8 * POWER_SCALE)               # on the rating of Array 13
    assert (table["humidity"] == sites.HUMIDITY).all()
    assert table.loc[at("10:00"), "power"] == table.loc[at("09:55"), "power"]            # filled with the last value
    assert table.loc[at("11:10"), "power"] == table.loc[at("10:55"), "power"]            # three records are filled ...
    assert table.loc[at("11:15"):at("11:20"), "power"].isna().all()                      # ... the fourth and fifth are not
    assert table.loc[at("13:55"), "ghi"] == table.loc[at("12:55"), "ghi"]                # twelve records of irradiance
    assert np.isnan(table.loc[at("14:00"), "ghi"])
    assert table.loc[at("15:00"), "ghi"] == table.loc[at("14:55"), "ghi"]
    assert table.loc["2022-03-03", "power"].isna().all()                                 # nothing to forecast, nothing filled
    assert table.loc["2022-03-02", "power"].notna().all() and table.loc["2022-03-04", "power"].notna().all()

    ends = lambda *clocks: sorted(pd.DatetimeIndex([at(c) for c in clocks]).tz_localize(TIME_ZONE).asi8)
    assert sorted(power) == ends("10:00", "11:00", "11:15")                  # 11:00, 11:05 and 11:10 were filled
    assert sorted(irradiance) == ends("13:00", "13:15", "13:30", "13:45", "14:00", "15:00")


def test_cold_readings_at_golden_are_kept():
    pytest.importorskip("pvlib")
    source = sites.SOURCES["golden"]
    records = sunny_days(source, days=12, first="2010-12-30")
    cold, broken = pd.Timestamp("2011-01-05 12:00"), pd.Timestamp("2011-01-05 12:30")
    records.loc[cold, "temperature"], records.loc[broken, "temperature"] = -20.0, -70.0
    table, _, _ = sites.converted(records, source)
    assert table.index[0] == pd.Timestamp("2011-01-01 00:00")                # the years named for this array only
    assert table.loc[cold, "temperature"] == -15                             # a real reading in a cold place
    assert table.loc[broken, "temperature"] == table.loc[broken - pd.Timedelta(minutes=5), "temperature"]
    assert np.isclose(table["power"].max(), 0.8 * POWER_SCALE)               # the source gives W


def test_prepare_keeps_the_list_of_filled_quarter_hours(tmp_path, records):
    part = records["2016-12-31":"2017-12-31"]
    names = {new: old for old, new in data.COLUMNS.items()}
    out = part.rename(columns=names).tz_localize(None)
    out.insert(0, "timestamp", out.index.strftime("%Y-%m-%d %H:%M:%S"))
    out.to_csv(tmp_path / "yulara_sd1.csv", index=False)
    with pytest.raises(ValueError, match="missing"):
        data.prepare("yulara_sd1", tmp_path / "yulara_sd1.csv", tmp_path / "data", 2017, 2017)
    np.savez(tmp_path / "yulara_sd1_filled.npz", power=np.array([30, 10]), irradiance=np.array([20, 10]))
    data.prepare("yulara_sd1", tmp_path / "yulara_sd1.csv", tmp_path / "data", 2017, 2017)
    assert data.load_filled(tmp_path / "data", "yulara_sd1").tolist() == [10, 20, 30]
    assert data.load_filled(tmp_path / "data", 13) is None


@pytest.fixture(scope="module")
def other_site(tmp_path_factory, records):
    """The artificial years as an array at another site, with two filled quarter-hours in the test year."""
    folder = tmp_path_factory.mktemp("other")
    write_years(records, folder / "yulara_sd1", array="yulara_sd1")
    filled = pd.DatetimeIndex([f"{YEAR}-03-10 12:00", f"{YEAR}-09-20 09:30"]).tz_localize(TIME_ZONE)
    np.save(folder / "yulara_sd1" / "filled.npy", filled.asi8)
    return folder, filled


def test_a_case_with_a_filled_target_is_not_scored(other_site):
    folder, filled = other_site
    fold = Fold("yulara_sd1", YEAR, folder)
    left_out = fold.time[fold.test[~fold.scored(fold.test)]]
    expected = sorted(end - pd.Timedelta(minutes=15 * int(lead)) for end in filled for lead in LEADS)
    assert sorted(left_out) == expected                          # the four forecasts that aim at each of them
    assert fold.scored(fold.val).all() and fold.scored(fold.train).all()


def test_evaluate_leaves_unscored_cases_out_of_everything(tmp_path, other_site):
    folder, _ = other_site
    fold = Fold("yulara_sd1", YEAR, folder)
    wrong = ~fold.scored(fold.test)
    assert wrong.sum() == 8
    results = []
    for name, shift in (("as it is", 0.0), ("absurd where it is not scored", 100.0)):
        for model, seeds in (("trees", (11,)), ("network", NETWORK_SEEDS)):
            for seed in seeds:
                val, test = (rough_forecast(fold, o, seed) for o in (fold.val, fold.test))
                test[wrong] += shift
                store(tmp_path / name, fold, model, seed, val, test)
        results.append(cli.evaluate_year("yulara_sd1", YEAR, folder, tmp_path / name))
    (errors, table), (errors_absurd, table_absurd) = results
    assert errors.equals(errors_absurd) and table.equals(table_absurd)


def test_train_reports_the_error_of_the_scored_cases(tmp_path, other_site, monkeypatch):
    import argparse
    import json

    from pvnow.scores import headline

    folder, _ = other_site
    fold = Fold("yulara_sd1", YEAR, folder)
    wrong = ~fold.scored(fold.test)

    def stand_in(fold, seed, folder=None, **settings):
        val, test = (rough_forecast(fold, o, seed) for o in (fold.val, fold.test))
        test[wrong] += 100.0                                     # absurd where it is not scored
        return val, test, {}

    monkeypatch.setattr("pvnow.trees.fit_trees", stand_in)
    cli.train(argparse.Namespace(array="yulara_sd1", years=[YEAR], data=folder, runs=tmp_path,
                                 models=["trees"], device="cpu"))
    record = json.loads((tmp_path / "yulara_sd1" / str(YEAR) / "trees" / "11" / "record.json").read_text())
    good = rough_forecast(fold, fold.test, 11)[~wrong]
    expected = 1000 * headline(good, fold.targets(fold.test)[~wrong], fold.daytime(fold.test)[~wrong])
    assert np.isclose(record["test error W"], expected)
