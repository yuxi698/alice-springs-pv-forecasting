import numpy as np
import pandas as pd
import pytest

from pvnow import data


def frame(**columns):
    index = pd.date_range("2017-06-01", periods=len(columns["power"]), freq="5min", tz="Australia/Darwin")
    return pd.DataFrame(columns, index=index, dtype=float)


def test_cleaning_rules():
    raw = frame(power=[-0.02, 7.0, 1.0, 1.0], ghi=[-5, 500, 0, 500],
                temperature=[20, 20, 0, 70], humidity=[104, 50, 0, 50])
    result = data.clean(raw)
    assert result.iloc[0].tolist() == [0, 0, 20, 100]           # small negatives and damp air
    assert np.isnan(result["power"].iloc[1])                    # out of range
    assert result["power"].iloc[2] == 1                         # logger fault: power is kept
    assert result.iloc[2, 1:].isna().all()                      # ... the three zeros are not
    assert np.isnan(result["temperature"].iloc[3]) and result["ghi"].iloc[3] == 500


def test_quarter_hour_ends_at_its_label_and_needs_three_values():
    raw = frame(power=[9, 1, 2, 3, 4, np.nan, 6], ghi=[0] * 7, temperature=[0] * 7, humidity=[0] * 7)
    means = data.quarter_hours(raw)["power"]                    # records at 00:00, 00:05, …, 00:30
    assert means.loc["2017-06-01 00:15"] == 2                   # 00:05, 00:10 and 00:15
    assert np.isnan(means.loc["2017-06-01 00:30"])              # one value is missing


def test_last_hour_statistics():
    values = pd.Series(np.arange(13.0))
    row = data.last_hour_statistics(values).iloc[-1]            # the values 1 to 12
    assert row["mean"] == 6.5 and row["change"] == 1 and row["range"] == 11
    assert np.isclose(row["std"], np.arange(1, 13).std())


def test_prepare_reads_the_file_as_downloaded(tmp_path, records):
    part = records["2016-12-31":"2017-12-31"].drop(records.index[500_010:500_013], errors="ignore")
    names = {v: k for k, v in data.COLUMNS.items()}
    csv = part.rename(columns=names)
    csv.insert(0, "timestamp", csv.index.tz_localize(None))
    csv.to_csv(tmp_path / "raw.csv", index=False)
    data.prepare(13, tmp_path / "raw.csv", tmp_path / "out", 2017, 2017)
    with np.load(tmp_path / "out/13/2017.npz") as file:
        five, quarter = file["five"], file["quarter"]
    assert five.shape == (365 * 288, 4) and quarter.shape == (365 * 96, 8)
    assert np.isfinite(quarter[0]).all()                        # uses the last minutes of 2016
    expected = part["power"].iloc[288 - 2:288 + 1].mean()
    assert np.isclose(quarter[0, 0], expected)


def test_prepare_keeps_which_readings_the_logger_wrote_as_zeros(tmp_path, records):
    """Cleaning removes three zeros at once and readings outside the valid range alike.

    The prepared year still tells the two apart, which the outage of 2016 needs.
    """
    part = records["2016-12-31":"2017-12-31"].copy()
    zero, cold = (pd.Timestamp(moment, tz=part.index.tz) for moment in ("2017-06-01 12:00", "2017-06-01 12:05"))
    part.loc[zero, ["ghi", "temperature", "humidity"]] = 0
    part.loc[cold, "temperature"] = -40
    csv = part.rename(columns={v: k for k, v in data.COLUMNS.items()})
    csv.insert(0, "timestamp", csv.index.tz_localize(None))
    csv.to_csv(tmp_path / "raw.csv", index=False)
    data.prepare(13, tmp_path / "raw.csv", tmp_path / "out", 2017, 2017)
    five, _, _ = data.load_year(tmp_path / "out", 13, 2017)
    zeros = data.load_zeros(tmp_path / "out", 13, 2017)
    time = pd.date_range("2017-01-01", "2018-01-01", freq="5min", inclusive="left", tz=part.index.tz)
    assert zeros.shape == (365 * 288,) and list(time[zeros]) == [zero]
    assert np.isnan(five[time == zero, 1:]).all() and np.isfinite(five[time == zero, 0]).all()
    assert np.isnan(five[time == cold, 2]).all() and np.isfinite(five[time == cold, 1]).all()

    with np.load(tmp_path / "out/13/2017.npz") as file:         # a year as prepared before version 1.2
        older = {key: file[key] for key in file.files if key != "zeros"}
    np.savez_compressed(tmp_path / "out/13/2017.npz", **older)
    assert data.load_year(tmp_path / "out", 13, 2017)[0].shape == five.shape
    with pytest.raises(ValueError, match="prepare"):
        data.load_zeros(tmp_path / "out", 13, 2017)
