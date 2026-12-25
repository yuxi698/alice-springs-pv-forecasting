"""Seven artificial years, so that the tests need neither the real data nor a GPU."""

import numpy as np
import pandas as pd
import pytest

from pvnow import data
from pvnow.cases import Fold
from pvnow.config import TIME_ZONE

YEAR = 2017


def artificial_records(first=2011, last=YEAR, seed=0):
    """A clear-sky curve times slowly changing cloud, every five minutes."""
    time = pd.date_range(f"{first}-01-01", f"{last + 1}-01-01", freq="5min", inclusive="left", tz=TIME_ZONE)
    generator = np.random.default_rng(seed)
    hour = (time.hour + time.minute / 60).to_numpy()
    season = 1 + 0.25 * np.cos(2 * np.pi * time.dayofyear.to_numpy() / 365)
    clear = np.clip(np.sin(np.pi * (hour - 6) / 12), 0, None) * season
    wave = pd.Series(generator.normal(size=len(time))).ewm(span=60).mean().to_numpy()
    cloud = 1 / (1 + np.exp(12 * wave - 2))
    ghi = 900 * clear * cloud
    return pd.DataFrame({"power": ghi / 230, "ghi": ghi, "temperature": 20 + 10 * clear,
                         "humidity": 40 - 15 * clear}, index=time)


def write_years(records, folder, array=13, source="artificial"):
    five = data.clean(records)
    quarter = data.quarter_hours(five).join(data.last_hour_statistics(five["ghi"]))
    data.save_years(five, quarter, folder, array, source, sorted(set(five.index.year)),
                    data.written_zeros(records))


def at_the_edge_of_daytime(records, folder):
    """Two sets of data in which one quarter-hour of the test year has 49.999999 and 50.000000 W/m2.

    Daytime starts at 50 W/m2, so the quarter-hour is scored in the second set only. In single
    precision, in which the five-minute readings are stored, the two numbers are the same.
    """
    end = pd.Timestamp(f"{YEAR}-03-15 12:00", tz=records.index.tz)
    three = pd.date_range(end - pd.Timedelta(minutes=10), end, freq="5min")
    folds = []
    for name, ghi in (("below", 49.999999), ("at", 50.0)):
        changed = records.copy()
        changed.loc[three, "ghi"] = ghi
        write_years(changed, folder / name / "13")
        folds.append(Fold(13, YEAR, folder / name))
    return end, folds


@pytest.fixture(scope="session")
def records():
    return artificial_records()


@pytest.fixture(scope="session")
def data_dir(tmp_path_factory, records):
    folder = tmp_path_factory.mktemp("data")
    write_years(records, folder / "13")
    return folder


@pytest.fixture(scope="session")
def fold(data_dir):
    return Fold(13, YEAR, data_dir)
