"""Arrays at other sites, written in the layout of the Alice Springs files.

The method was built on two arrays at Alice Springs. To test it elsewhere without changing a single
setting, the measurements of another array are converted first; `prepare`, `train` and `evaluate` then
read the result as they read the Alice Springs files. The conversion does this:

    power        measured power / rating of the array * 5.25 kW, the rating of Array 13, so that
                 every scale in the code holds. Errors are then read as shares of the rating.
    humidity     is not in the files of these arrays: the column is constant.
    irradiance   at Golden it is measured in the plane of the array (40 degrees, facing south) and
                 takes the place of horizontal irradiance wherever the method uses irradiance.
    time         stays the local standard time of the source. The rest of the package reads it under
                 the zone name of Alice Springs, which has no daylight saving either; only the name
                 is wrong.
    cold         at Golden a temperature below -15 degrees C, the lower limit of the cleaning rules,
                 enters as -15. The limit was set for a desert.
    stops        a day without output gets no power value, because there is nothing to forecast:
                 at least 36 five-minute records of the day have a power value under a clear-sky
                 irradiance of 300 W/m2 or more, and the median of power / rating over them is
                 below 0.02. At Golden this includes days on which snow covers the array all day.
    short gaps   are filled with the last value before the gap: up to one hour of irradiance and
                 temperature, up to fifteen minutes of power. Without this, one missing record
                 removes every forecast of the following 24 hours, and these files have hundreds
                 of single missing records a year. Filled values serve as inputs only: a forecast
                 is not scored when one of its four targets holds a filled power or irradiance
                 record. The conversion lists those quarter-hours.

None of this was done to the Alice Springs files, which have almost no gaps. The clear-sky irradiance
needs the package pvlib.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .config import POWER_SCALE, TIME_ZONE
from .data import COLUMNS, VALID_RANGE

HUMIDITY = 50.0                                     # percent, written into every record
LONGEST_FILL = {"power": 3, "ghi": 12, "temperature": 12}       # five-minute records
STOP = dict(clear_sky=300.0, records=36, share_of_rating=0.02)  # the rule for a day without output


@dataclass(frozen=True)
class Source:
    """An array at another site and what is needed to read its measurements."""

    name: str
    rating_kw: float
    latitude: float
    longitude: float
    altitude: float
    time_zone: str                      # of the time stamps in the source: local standard time
    plane: tuple | None = None          # tilt and azimuth, where irradiance is measured in the plane of the array
    coldest: float | None = None        # lowest temperature that still counts as a reading, where the limit is too high
    years: tuple | None = None          # first and last year that are converted; by default all in the file
    watts: bool = False                 # the source gives power in W, not in kW


SOURCES = {
    # Yulara, central Australia: DKA Solar Centre, the same provider and terms as Alice Springs.
    # Both arrays read the weather station at Desert Gardens; the coordinates are approximate.
    "yulara_sd1": Source("Yulara, Sails in the Desert 1: 22.56 kW on a roof, near the weather station",
                         22.56, -25.24, 130.99, 500.0, "Australia/Darwin"),
    "yulara_ca": Source("Yulara, Connellan Airport: 105.9 kW on a roof, kilometres from the weather station",
                        105.9, -25.24, 130.99, 500.0, "Australia/Darwin"),
    # Golden, Colorado: NREL PVDAQ system 10, 1.12 kW of CIS thin-film modules, in operation since 2006.
    "golden": Source("Golden, Colorado: NREL PVDAQ system 10, 1.12 kW of thin-film modules",
                     1.12, 39.7404, -105.1774, 1792.8, "Etc/GMT+7", plane=(40.0, 180.0), coldest=-60.0,
                     years=(2011, 2021), watts=True),
}


def clear_sky(stamps: pd.DatetimeIndex, source: Source) -> np.ndarray:
    """Clear-sky irradiance of five-minute records labelled by their end, on the plane of the sensor."""
    try:
        import pvlib
    except ImportError as error:
        raise ImportError("this step needs pvlib: pip install pvlib") from error
    place = pvlib.location.Location(source.latitude, source.longitude, tz=source.time_zone,
                                    altitude=source.altitude)
    middle = stamps.tz_localize(source.time_zone) - pd.Timedelta(minutes=2.5)
    sun = place.get_solarposition(middle)
    sky = place.get_clearsky(middle, model="ineichen", solar_position=sun)
    if source.plane is None:
        return sky["ghi"].to_numpy()
    tilt, azimuth = source.plane
    plane = pvlib.irradiance.get_total_irradiance(tilt, azimuth, sun["apparent_zenith"], sun["azimuth"],
                                                  sky["dni"], sky["ghi"], sky["dhi"], model="isotropic")
    return np.nan_to_num(plane["poa_global"].to_numpy()).clip(0)


def five_minute_means(folder) -> pd.DataFrame:
    """PVDAQ: the one-minute records of the daily files as five-minute means, power in W.

    The value stamped t is the mean of the records stamped t-5 to t-1 minutes and needs four of the
    five. Whether a one-minute record is labelled by its start or by its end, nothing later than t
    enters. A daily file counts only if it has exactly one column for each of the three readings.
    The means are kept to six significant figures, the precision of the intermediate file from
    which the results in this repository were computed.
    """
    parts = []
    for path in sorted(Path(folder).rglob("system_*__date_*.csv"), key=lambda path: path.name):
        day = pd.read_csv(path)
        found = {name: [c for c in day.columns if c.startswith(name + "__")]
                 for name in ("ac_power", "poa_irradiance", "ambient_temp")}
        if all(len(columns) == 1 for columns in found.values()):
            parts.append(pd.DataFrame({"time": pd.to_datetime(day["measured_on"]),
                                       "power": day[found["ac_power"][0]].to_numpy(float),
                                       "ghi": day[found["poa_irradiance"][0]].to_numpy(float),
                                       "temperature": day[found["ambient_temp"][0]].to_numpy(float)}))
    if not parts:
        raise ValueError(f"no daily file with power, irradiance and temperature in {folder}")
    minutes = pd.concat(parts).drop_duplicates("time").set_index("time").sort_index()
    minutes = minutes[minutes.index.second == 0]
    minutes.index = minutes.index + pd.Timedelta(minutes=1)     # a record stamped m belongs to the five minutes that end after it
    bins = minutes.resample("5min", closed="right", label="right")
    means = bins.mean().where(bins.count() >= 4)
    return means.apply(lambda column: np.char.mod("%.6g", column.to_numpy()).astype(float))


def read_dka(path) -> pd.DataFrame:
    """A file of the DKA Solar Centre: the three readings on their five-minute stamps, power in kW."""
    names = {"Active_Power": "power", "Global_Horizontal_Radiation": "ghi",
             "Weather_Temperature_Celsius": "temperature"}
    table = pd.read_csv(path, usecols=["timestamp", *names]).rename(columns=names)
    time = pd.to_datetime(table.pop("timestamp"))
    on_grid = ((time.dt.minute % 5 == 0) & (time.dt.second == 0)).to_numpy()
    table, time = table[on_grid], time[on_grid]
    first = ~time.duplicated().to_numpy()
    table = table[first]
    table.index = pd.DatetimeIndex(time[first])
    if not table.index.is_monotonic_increasing:
        raise ValueError("the time stamps are not in order: look at the file before going on")
    return table


def converted(records: pd.DataFrame, source: Source):
    """The records of another array as `prepare` reads them, and the quarter-hours with a filled record.

    `records` holds power, irradiance and temperature on five-minute stamps in the local time of
    the source. Returns the new table and two arrays of quarter-hour ends, for power and for
    irradiance, as the rest of the package counts time.
    """
    if source.years:
        start, stop = pd.Timestamp(source.years[0], 1, 1), pd.Timestamp(source.years[1] + 1, 1, 1)
    else:
        start, stop = records.index[0].normalize(), records.index[-1].normalize() + pd.Timedelta(days=1)
    grid = pd.date_range(start, stop, freq="5min", inclusive="left")
    records = records.reindex(grid)

    def inside(values, low, high):
        return values.where((values >= low) & (values <= high))

    rating = 1000 * source.rating_kw if source.watts else source.rating_kw
    power = inside(records["power"] / rating * POWER_SCALE, *VALID_RANGE["power"])
    ghi = inside(records["ghi"], *VALID_RANGE["ghi"])
    low, high = VALID_RANGE["temperature"]
    if source.coldest is None:
        temperature = inside(records["temperature"], low, high)
    else:
        temperature = inside(records["temperature"], source.coldest, high).clip(lower=low)
    written_zeros = (ghi == 0) & (temperature == 0)             # a logger that writes zeros
    ghi, temperature = ghi.mask(written_zeros), temperature.mask(written_zeros)

    day = grid.normalize()
    sunny = power.notna().to_numpy() & (clear_sky(grid, source) >= STOP["clear_sky"])
    share = pd.DataFrame({"day": day[sunny], "share": power.to_numpy()[sunny] / POWER_SCALE})
    share = share.groupby("day")["share"].agg(["size", "median"])
    stopped = day.isin(share.index[(share["size"] >= STOP["records"])
                                   & (share["median"] < STOP["share_of_rating"])])

    new = {"power": power.ffill(limit=LONGEST_FILL["power"]).mask(stopped),
           "ghi": ghi.ffill(limit=LONGEST_FILL["ghi"]),
           "temperature": temperature.ffill(limit=LONGEST_FILL["temperature"])}
    old = {"power": power, "ghi": ghi}
    quarter_end = grid.ceil("15min").tz_localize(TIME_ZONE).asi8
    filled = {name: np.unique(quarter_end[(new[name].notna() & old[name].isna()).to_numpy()])
              for name in old}

    table = pd.DataFrame(new, index=grid)
    table["humidity"] = HUMIDITY
    table = table[table[["power", "ghi", "temperature"]].notna().any(axis=1)]
    return table, filled["power"], filled["ghi"]


def convert(array: str, source_path, folder=".") -> None:
    """Writes <array>.csv for `prepare` and <array>_filled.npz, the quarter-hours that are not scored.

    `source_path` is the file downloaded from the DKA Solar Centre for an array at Yulara, or the
    folder with the daily one-minute files of PVDAQ system 10 for Golden (as downloaded, in one
    folder or in the folders by year, month and day of the source; the years 2010 to 2022 suffice).
    """
    source = SOURCES[array]
    records = five_minute_means(source_path) if Path(source_path).is_dir() else read_dka(source_path)
    table, power, irradiance = converted(records, source)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    names = {new: old for old, new in COLUMNS.items()}
    out = table.rename(columns=names)[list(COLUMNS)]
    out.insert(0, "timestamp", table.index.strftime("%Y-%m-%d %H:%M:%S"))
    out.to_csv(folder / f"{array}.csv", index=False, float_format="%.9g")
    np.savez(folder / f"{array}_filled.npz", power=power, irradiance=irradiance)
    print(f"{source.name}: {len(out)} records from {table.index[0]} to {table.index[-1]}; "
          f"quarter-hours with a filled record: {len(power)} of power, {len(irradiance)} of irradiance")
