"""Settings that every step shares."""

from __future__ import annotations

from dataclasses import dataclass

TIME_ZONE = "Australia/Darwin"      # local time at Alice Springs, no daylight saving; converted files of other sites
                                    # keep their own local standard time and are read under this name as well
LEAD_MINUTES = (15, 30, 45, 60)
SCORED_LEADS = (0, 1, 3)            # the headline error is the mean of 15, 30 and 60 minutes
HISTORY = 96                        # quarter-hours of history: 24 hours
TRAINING_YEARS = 5                  # followed by one validation year and the test year
DAYLIGHT_GHI = 50.0                 # W/m2, a target counts as daytime from this irradiance on
POWER_SCALE = 5.25                  # kW, the models work on power divided by this
NETWORK_SEEDS = (11, 22, 33, 44, 55)
QUANTILES = (0.05, 0.1, 0.5, 0.9, 0.95)    # levels of the quantile trees, in the order of their forecasts
FIT_VERSION = 1                     # to be raised whenever stored fits stop being comparable with new ones:
                                    # inputs built in another way (scaling, time code, statistics of the last
                                    # hour, the newest reading) or a model fitted in another way
SITE = dict(latitude=-23.7618, longitude=133.8748, altitude=547.0)  # approximate, for clear-sky irradiance


@dataclass(frozen=True)
class Array:
    """One array: 13 and 19 at the Desert Knowledge Australia Solar Centre (DKASC), the others elsewhere.

    The files of the arrays at other sites are written by `pvnow.sites.convert`, with the power
    already on the rating of Array 13. That is why their rating reads 5.25 kW here; the true
    ratings are in `pvnow/sites.py`.
    """

    file: str
    rating_kw: float
    sha256: str                     # of the file behind the results in this repository
    first_power: str | None = None  # power before this day is ignored
    years: tuple = (2009, 2023)     # first and last year that `prepare` writes
    other_site: bool = False        # converted file: comes with a list of quarter-hours that are not scored


ARRAYS = {
    13: Array(
        file="92-Site_DKA-M6_B-Phase.csv",
        rating_kw=5.25,
        sha256="5abf092436afc9324272c97d2db561e524787d40d1d97f49fbf8317efccff4ca",
    ),
    19: Array(
        file="98-Site_DKA-M8_B-Phase.csv",
        rating_kw=5.04,
        sha256="e8d6db177fc5d6811257999cb2cb292b5e7bd2954e3abbf29de40cdbf7213a5c",
        first_power="2010-04-19",
    ),
    "yulara_sd1": Array(
        file="yulara_sd1.csv",
        rating_kw=POWER_SCALE,
        sha256="ac40d71f0a4c237f3c60829cadbcff68ddfdee86674cfe8df8612a64e0a353b7",
        years=(2016, 2025),
        other_site=True,
    ),
    "yulara_ca": Array(
        file="yulara_ca.csv",
        rating_kw=POWER_SCALE,
        sha256="a612a28c6224f69e5bbdeca56f6931f9bf5abf4be5adf583782e5565583fae1f",
        years=(2016, 2025),
        other_site=True,
    ),
    "golden": Array(
        file="golden.csv",
        rating_kw=POWER_SCALE,
        sha256="e0787cdd665d4b9f2a5b83a8a8761df9261637c4ce1cf316fb1889dd79d53351",
        years=(2011, 2021),
        other_site=True,
    ),
}


def array_key(text: str):
    """Arrays 13 and 19 are named by their number, the arrays at other sites by a word."""
    return int(text) if text.isdigit() else text
