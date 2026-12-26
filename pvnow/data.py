"""From the raw five-minute file to clean arrays, one file per year.

The time label of a record is the end of its five minutes, in local time. Gaps are never filled
here, neither in the inputs nor in the targets. The files of arrays at other sites arrive with
their short gaps filled and with a list of the quarter-hours concerned (`pvnow/sites.py`); the list
is kept beside the prepared years, and a forecast with such a target is not scored.
"""

from __future__ import annotations

import calendar
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from .config import ARRAYS, TIME_ZONE

COLUMNS = {
    "Active_Power": "power",
    "Global_Horizontal_Radiation": "ghi",
    "Weather_Temperature_Celsius": "temperature",
    "Weather_Relative_Humidity": "humidity",
}
VARIABLES = list(COLUMNS.values())
WEATHER = VARIABLES[1:]
VALID_RANGE = {                     # kW, W/m2, degrees Celsius, percent
    "power": (-0.05, 6.6),
    "ghi": (-20, 1800),
    "temperature": (-15, 60),
    "humidity": (0, 105),
}


def file_hash(path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        while block := file.read(1 << 22):
            digest.update(block)
    return digest.hexdigest()


def read_raw(path, first_year: int, last_year: int) -> pd.DataFrame:
    """Whole years on a regular five-minute grid. Records that do not exist become NaN.

    One extra day at the start lets the first means and statistics of the first year be complete.
    """
    table = pd.read_csv(path, usecols=["timestamp", *COLUMNS]).rename(columns=COLUMNS)
    table.index = pd.DatetimeIndex(pd.to_datetime(table.pop("timestamp")))
    start = pd.Timestamp(first_year, 1, 1) - pd.Timedelta(days=1)
    stop = pd.Timestamp(last_year + 1, 1, 1)
    table = table[(table.index >= start) & (table.index < stop)]
    grid = pd.date_range(start, stop, freq="5min", inclusive="left")
    if table.index.has_duplicates or not table.index.isin(grid).all():
        raise ValueError("duplicate or irregular time stamps: look at the file before going on")
    return table.reindex(grid)[VARIABLES].astype(float).tz_localize(TIME_ZONE)


def written_zeros(records: pd.DataFrame) -> pd.Series:
    """Records in which the logger wrote exactly zero for all three weather readings at once."""
    return (records[WEATHER] == 0).all(axis=1)


def clean(records: pd.DataFrame) -> pd.DataFrame:
    """The same fixed rules for every array and every year."""
    result = records.copy()
    logger_fault = written_zeros(records)
    for name, (low, high) in VALID_RANGE.items():
        result[name] = result[name].where(result[name].between(low, high))
    result.loc[logger_fault, WEATHER] = np.nan              # the power reading is kept
    result["power"] = result["power"].clip(lower=0)
    result["ghi"] = result["ghi"].clip(lower=0)
    result["humidity"] = result["humidity"].clip(upper=100)
    return result


def quarter_hours(records: pd.DataFrame) -> pd.DataFrame:
    """Fifteen-minute means, labelled by their end. All three five-minute values must exist."""
    bins = records.resample("15min", closed="right", label="right")
    return bins.mean().where(bins.count() == 3)


def last_hour_statistics(values: pd.Series) -> pd.DataFrame:
    """Mean, spread, mean change and range of the twelve newest five-minute values."""
    window = values.rolling(12)
    return pd.DataFrame({
        "mean": window.mean(),
        "std": window.std(ddof=0),
        "change": values.diff().abs().rolling(11).mean(),   # eleven changes between twelve values
        "range": window.max() - window.min(),
    })


def prepare(array, csv_path, data_dir="data", first_year=None, last_year=None) -> None:
    """Write data/<array>/<year>.npz with the arrays `five`, `quarter` and `zeros`.

    five      power, irradiance, temperature, humidity every five minutes
    quarter   the same as fifteen-minute means, then the four statistics of irradiance
    zeros     for every five minutes, whether the logger wrote three exact zeros for the weather.
              Cleaning turns these readings into missing ones, like those outside the valid
              ranges; this array keeps the two apart.
    """
    spec = ARRAYS[array]
    first_year = spec.years[0] if first_year is None else first_year
    last_year = spec.years[1] if last_year is None else last_year
    if file_hash(csv_path) != spec.sha256:
        print("note: this file differs from the one used here; the provider updates its files")
    filled = None
    if spec.other_site:
        listed = Path(csv_path).with_name(Path(csv_path).stem + "_filled.npz")
        if not listed.exists():
            raise ValueError(f"{listed} is missing: `convert` writes it next to the file for `prepare`")
        with np.load(listed) as file:
            filled = np.union1d(file["power"], file["irradiance"])
    records = read_raw(csv_path, first_year, last_year)
    if spec.first_power:
        records.loc[records.index < pd.Timestamp(spec.first_power, tz=TIME_ZONE), "power"] = np.nan
    five = clean(records)
    quarter = quarter_hours(five)
    quarter = quarter.join(last_hour_statistics(five["ghi"]))

    years = range(first_year, last_year + 1)
    save_years(five, quarter, Path(data_dir) / str(array), array, file_hash(csv_path), years,
               written_zeros(records))
    if filled is not None:
        np.save(Path(data_dir) / str(array) / "filled.npy", filled)
    for year in years:
        share = np.isfinite(five.loc[five.index.year == year, "power"]).mean()
        print(f"array {array}, {year}: {100 * share:.1f}% of the power records are usable")


def save_years(five: pd.DataFrame, quarter: pd.DataFrame, folder, array, source: str, years,
               zeros: pd.Series) -> None:
    """One file per calendar year. Each file names its array, its year and the download it came from."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for year in years:
        start, stop = (pd.Timestamp(y, 1, 1, tz=TIME_ZONE) for y in (year, year + 1))
        five_year = five[(five.index >= start) & (five.index < stop)]
        quarter_year = quarter[(quarter.index >= start) & (quarter.index < stop)]
        zeros_year = zeros[(zeros.index >= start) & (zeros.index < stop)]
        np.savez_compressed(folder / f"{year}.npz", five=five_year.to_numpy("float32"),
                            quarter=quarter_year.to_numpy(), zeros=zeros_year.to_numpy(bool),
                            array=array, year=year, source=source)


def load_filled(data_dir, array) -> np.ndarray | None:
    """Ends of the quarter-hours that hold a filled record of power or irradiance, as the time axis
    counts them in nanoseconds; None for the arrays whose files have no filled records."""
    if not ARRAYS[array].other_site:
        return None
    path = Path(data_dir) / str(array) / "filled.npy"
    if not path.exists():
        raise ValueError(f"{path} is missing: run `convert` and `prepare` again")
    return np.load(path)


def load_year(data_dir, array, year: int):
    """The arrays `five` and `quarter` of one prepared year, and the download they came from.

    The years are later laid end to end on one time axis. A file of the wrong length, or one that
    was written for another array or year, would shift every later record against its time
    without any error, so it is refused here.
    """
    path = Path(data_dir) / str(array) / f"{year}.npz"
    days = 366 if calendar.isleap(year) else 365
    with np.load(path) as file:
        five, quarter = file["five"], file["quarter"]
        label = {key: file[key].item() for key in ("array", "year", "source") if key in file.files}
    complete = five.shape == (288 * days, 4) and quarter.shape == (96 * days, 8)
    if not complete or label.get("array") != array or label.get("year") != year or "source" not in label:
        raise ValueError(f"{path} does not hold the year {year} of array {array}: run `prepare` again")
    return five, quarter, label["source"]


def load_zeros(data_dir, array, year: int) -> np.ndarray:
    """For every five minutes of a prepared year: did the logger write three exact zeros?"""
    path = Path(data_dir) / str(array) / f"{year}.npz"
    days = 366 if calendar.isleap(year) else 365
    with np.load(path) as file:
        if "zeros" not in file.files:
            raise ValueError(f"{path} was prepared before version 1.2 and does not say which records "
                             "the logger wrote as zeros: run `prepare` again")
        zeros = file["zeros"]
    if zeros.shape != (288 * days,):
        raise ValueError(f"{path} does not hold the year {year} of array {array}: run `prepare` again")
    return zeros
