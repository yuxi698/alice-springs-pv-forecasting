"""Settings that every step shares."""

from __future__ import annotations

from dataclasses import dataclass

TIME_ZONE = "Australia/Darwin"      # local time at Alice Springs, no daylight saving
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
    """One array of the Desert Knowledge Australia Solar Centre (DKASC)."""

    file: str
    rating_kw: float
    sha256: str                     # of the download behind the results in this repository
    first_power: str | None = None  # power before this day is ignored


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
}
