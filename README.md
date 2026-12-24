# Solar power forecasts 15 to 60 minutes ahead at Alice Springs

How well can the output of a small solar array be forecast for the next hour from nothing but its own readings and a weather station next to it? This project tests that on two arrays of about 5 kW at the [Desert Knowledge Australia Solar Centre](https://dkasolarcentre.com.au), on whole years from 2015 to 2022.

![Error of each step from the proposed network to the combined system, on both arrays](figures/combined_system.png)

## What came out

1. **A combination wins.** Boosted trees and five small attention networks, corrected every day with their own recent errors and then blended, have a lower error than every single model. That holds on both arrays and in years kept back for a final test. A few variants of the combination that were found later are about 1 W better in the development years; they have not been tested on later years.
2. **The newest five minutes are worth more than a day of weather history.** Adding this one number lowers the error of the trees by 3.4% on average, and by 2.5 to 4.0% in each of the six test years on both arrays.
3. **The idea the project started from brought no gain.** Letting the attention of the network see the weather state never lowered the error. That was so in the main test on Array 13 (17 variants, 20 random seeds each), with a network of twice the width, with a weather state that no longer contains the time of day, on the second array and in the final years (ten seeds each). After the daily correction the difference on Array 13 lies inside ±1%, the size fixed beforehand as "no practical difference". Without the correction, and on Array 19, the tests are less sharp: a gain of up to 2% cannot be excluded there.
4. **The weather state is very useful for something else: saying how sure a forecast is.** Under variable cloud, 90% intervals made with one pair of margins for all forecasts covered only 67 to 78% of the measurements, depending on array and period. Intervals whose margins follow the weather state covered 89 to 92%, and they are narrower on average. If the owner has to promise power in advance, this cuts the cost by 25 to 33%, while a better forecast alone saves 2 to 4%.
5. **Most of this works from the array's own power.** A simple version that reads nothing else keeps most of the gain in accuracy. It differs from the full system in more than its inputs, so this does not measure what the weather sensors are worth. A weather state computed from power gives intervals whose score, averaged over three years, is no worse than with an irradiance sensor (the test allowed 2%). They cover 2 to 4 points less in cloudy hours, and single years differ. Every model was scored on moments with complete weather data, so this is not yet a test of a site without a weather station.

| Error in W | Array 13, 2017–2019 | Array 19, 2017–2019 | Array 13, 2020–2022 | Array 19, 2020–2022 |
|---|---|---|---|---|
| clear-sky persistence (reference) | 260.6 | 214.7 | 258.0 | 233.9 |
| proposed attention network, one fit (mean error of five fits in 2017–2019, of ten in 2020–2022) | 188.7 | 146.1 | 188.8 | 170.4 |
| boosted trees, 24 hours of power | 176.9 | 144.8 | 181.9 | 167.8 |
| boosted trees with the newest five minutes | 170.5 | 139.9 | 175.9 | 162.4 |
| **combined system** | **160.0** | **135.6** | **167.3** | **159.7** |

Mean absolute error in daytime, averaged over 15, 30 and 60 minutes ahead. The arrays are rated 5.25 and 5.04 kW, so 160 W is about 3% of the rating.

**Is the comparison fair?** Not entirely: a system is compared with a single network. On Array 13 the gap of 28.7 W closes in three steps. Fitting the proposed network five times, averaging the fits and correcting them every day closes 20.6 W. Giving it the newest five-minute reading as well closes another 4.7 W. The last 3.4 W (2%) come from blending with the trees. On Array 19 the three steps are 5.8, 3.4 and 1.4 W. So most of the gain is open to the proposed network too, and nothing here shows that its attention holds it back.

**The final test.** The years 2020 to 2022 were kept back. Eleven tests were written down, with the expected sizes, before these years were opened for them. Ten were confirmed. The eleventh was not; its result turns on a nine-day stop of Array 19: [the final test](docs/final_test.md). For Array 19 these years had never been looked at. For Array 13 it was their second use, because a first test had already shown the errors of the trees in these years. That each test was written before it was run is the author's own record; it was not registered with a third party.

![Three example days with 90% prediction intervals](figures/example_days.png)

## Where to read on

| | |
|---|---|
| [Findings](docs/findings.md) | nine findings with their size, their uncertainty and how firmly each is established |
| [The final test](docs/final_test.md) | what was written down beforehand, and what happened |
| [Evidence](docs/evidence.md) | every claim in one row, including the predictions that were wrong |
| [Methods](docs/methods.md) | data rules, models, correction, intervals, statistics |
| [Experiments](docs/experiments.md) | the 3,142 fits and what each group was for |
| [Related work](docs/related_work.md) | what each choice leans on |
| [Origin and data terms](docs/origin_and_data.md) | where the idea comes from, what the data provider allows |
| [`figures/`](figures), [`tables/`](tables) | all figures and tables |

## Running it

The measurements may not be passed on, so download them first: open [the download page](https://dkasolarcentre.com.au/download?location=alice-springs), accept the terms and take the file of Array 13 (`92-Site_DKA-M6_B-Phase.csv`) or Array 19 (`98-Site_DKA-M8_B-Phase.csv`).

```bash
pip install -e .
python -m pvnow prepare  --array 13 --csv 92-Site_DKA-M6_B-Phase.csv
python -m pvnow train    --array 13 --years 2017 2018 2019
python -m pvnow evaluate --array 13 --years 2017 2018 2019
```

Two side studies have commands of their own:

```bash
# trees that forecast quantiles; `evaluate` then compares every kind of interval
python -m pvnow train    --array 13 --models quantile_trees quantile_trees_irradiance

# what the models do when the weather sensors read zero, as in June 2016 (needs pvlib)
python -m pvnow train    --array 13 --years 2016 --models all
python -m pvnow outage   --array 13
```

`prepare` takes a few seconds. `train` fits up to 24,000 trees and five networks for each test year; it was made for a GPU and is slow without one (`--device cpu`). Finished fits are kept, so it can be stopped and started again. `evaluate` prints the errors of every step and the coverage, width and score of each kind of interval (one width, by forecast level, by level and weather state; around the trees and around the combined system), also for the hours that the irradiance sensor calls overcast, variable or clear. Stored forecasts carry a fingerprint of the data they were made for, and are refused if the data have been prepared again from another file.

| File | Content |
|---|---|
| `pvnow/data.py` | cleaning rules, fifteen-minute means, statistics of the last hour |
| `pvnow/cases.py` | training, validation and test years; inputs and targets |
| `pvnow/weather.py` | the weather state |
| `pvnow/trees.py` | boosted trees, for the forecast and for quantiles |
| `pvnow/networks.py`, `training.py` | the attention network with its two switches |
| `pvnow/system.py` | daily correction, blending, prediction intervals |
| `pvnow/scores.py` | errors, interval score, bootstrap over blocks of days and over fits |
| `pvnow/faults.py` | the logger outage of 2016: zeros put back, forecasts made again, daytime from a clear-sky model |
| `tests/` | run with `python -m pytest`; artificial data, no GPU needed |

**How this code relates to the results.** The forecasts behind the tables were made with research code. `pvnow` is a clean rewrite of the final pipeline, checked against it on the real data: the prepared data agree, the networks give the same forecasts for the same weights (to 0.01 W), and the stored forecasts lead to the same errors for the combined system and its parts and to the same [table of interval methods](tables/interval_methods_array13.csv) and the same [intervals by forecast level](tables/intervals_by_forecast_level.csv). For the logger outage the package finds the same 1,694 moments and, from the stored models, the same forecasts: to 0.001 W for the networks, and exactly for the trees once their time inputs are computed in single precision as in the research code. A new training run will differ slightly, because of random numbers and hardware.

## Limits

- Both arrays stand at one desert site and share one weather station. Nothing here has been tested in a cloudier climate.
- The models here rarely forecast sudden changes caused by cloud: 15 and 30 minutes ahead they find at most 6% of the large ones. Whether sky cameras or satellite images do better was not tested.
- The 90% intervals are not exactly calibrated. In 2020 to 2022 those of the combined system covered 87.5% [86.7, 88.3] and 88.1% [87.0, 89.1] of the measurements on the two arrays, about 12 misses in 100 where 10 were intended; in 2017 to 2019 they covered 92%. Calibrating them on a rolling year instead of a fixed one brings back about half of the missing coverage.
- On Array 13 the final tests were a second use of the final years. Only the tests on Array 19 ran on untouched years.
- "No practical difference" means inside ±1% of the error. That margin was fixed beforehand, but it is a convention and is not derived from a cost.
- The final years are used up. New ideas need data from 2024 on, or another site.
- The intervals given for differences describe these test years and these fitted models, not other years. Two arrays in three years are not six independent trials.
- The time stamps of the records are exact only to a few minutes, and every result assumes that a reading can be used as soon as its five minutes have ended ([methods](docs/methods.md)).

## Origin and reuse

The proposed network goes back to a university group project. The group's code and results are not included. No licence has been chosen yet, so please ask before reusing code or figures.
