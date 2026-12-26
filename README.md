# Solar power forecasts 15 to 60 minutes ahead at Alice Springs

How well can the output of a small solar array be forecast for the next hour from nothing but its own readings and a weather station next to it? This project tests that on two arrays of about 5 kW at the [Desert Knowledge Australia Solar Centre](https://dkasolarcentre.com.au), on whole years from 2015 to 2022. Version 1.3 then takes the result, with every setting unchanged, to three arrays at two other sites: Yulara, in the same desert, and Golden in Colorado.

![Error of each step from the proposed network to the combined system, on both arrays](figures/combined_system.png)

## What came out

1. **A combination wins.** Boosted trees and five small attention networks, corrected every day with their own recent errors and then blended, have a lower error (daytime MAE, the main measure) than every single model tried here. That holds on both arrays and in years kept back for a final test. A few variants of the combination that were found later are about 1 W better in the development years; they have not been tested on later years.
2. **The newest five minutes are worth more than a day of weather history.** Adding this one number lowers the error of the trees by 3.4% on Array 13 and by 3.3% on Array 19 over the six test years, and by 2.5 to 4.0% in each single year.
3. **The idea the project started from showed no gain.** Letting the attention of the network see the weather state changed the error by about a watt at most, in either direction, and in none of these overall comparisons does the interval exclude zero. That was so in the main test on Array 13 (17 variants, 20 random seeds each), with a network of twice the width, with a weather state taken relative to clear-sky irradiance so that it follows the height of the sun less, on the second array and in the final years (ten seeds each). Split by kind of weather and lead time on Array 13, 10 of 216 ordinary 95% intervals exclude zero, about what chance alone gives (5% of 216 is 11), and none does once the number of comparisons is allowed for. The networks do respond to the state; routing it through the attention did not make their forecasts consistently better. After the daily correction the difference on Array 13 lies inside ±1%, the size fixed beforehand as "no practical difference". Without the correction, and on Array 19, the tests are less sharp: a gain of up to 2% cannot be excluded there.
4. **The weather state is very useful for something else: saying how sure a forecast is.** Under variable cloud, 90% intervals made with one pair of margins for all forecasts covered only 67 to 78% of the measurements, depending on array and period. Intervals whose margins follow the weather state covered 89 to 92%, and they are narrower on average. If the owner has to promise power in advance and a shortfall counts 19 times as much as power left unpromised, this lowers the loss by 25 to 33%, while a better forecast alone lowers it by 2 to 4%. No prices went into this.
5. **Most of this works from the array's own power.** A simple version that reads nothing else keeps most of the gain in accuracy. It differs from the full system in more than its inputs, so this does not measure what the weather sensors are worth. A weather state computed from power gives intervals whose score, averaged over three years, is no worse than with an irradiance sensor (the test allowed 2%). They cover 2 to 4 points less in hours that the irradiance sensor calls variable or overcast, and single years differ. Every model was scored on moments with complete weather data, so this is not yet a test of a site without a weather station.
6. **At two other sites the main findings held, with other sizes.** With every setting unchanged, the method was run on two arrays at Yulara, in the same desert, and on one at Golden, Colorado, where winters bring snow. Fifteen tests were written down first: 13 were reproduced, 2 undecided, none went the other way. The newest five-minute reading lowered the error of the trees at all three arrays (by 2.7%, 3.0% and 4.2%), the combined system beat its trees and its networks (reproduced at all three arrays in both tests), and margins that follow the weather state improved the intervals (reproduced at all three arrays). Letting the attention see the weather state showed no gain at any array; that it changes the error by less than 1% was reproduced at Golden, undecided at Yulara SD1 and Yulara CA. The combined system is 21%, 36% and 15% below clear-sky persistence there, against 39% and 37% at Alice Springs: [two other sites](docs/other_sites.md).

| Error in W | Array 13, 2017–2019 | Array 19, 2017–2019 | Array 13, 2020–2022 | Array 19, 2020–2022 |
|---|---|---|---|---|
| clear-sky persistence (reference) | 260.6 | 214.7 | 258.0 | 233.9 |
| proposed attention network, one fit (mean error of five fits in 2017–2019, of ten in 2020–2022) | 188.7 | 146.1 | 188.8 | 170.4 |
| boosted trees, 24 hours of power | 176.9 | 144.8 | 181.9 | 167.8 |
| boosted trees with the newest five minutes | 170.5 | 139.9 | 175.9 | 162.4 |
| **combined system** | **160.0** | **135.6** | **167.3** | **159.7** |

Mean absolute error in daytime, averaged over 15, 30 and 60 minutes ahead. The arrays are rated 5.25 and 5.04 kW, so 160 W is about 3% of the rating.

**Is the comparison fair?** Not entirely: a system is compared with a single network. On Array 13 the gap of 28.7 W closes in three steps. Fitting the proposed network five times, averaging the fits and correcting them every day closes 20.6 W. Giving it the newest five-minute reading as well closes another 4.7 W. The last 3.4 W (2%) separate it from the final system, which adds the trees and also uses the network without the weather state in its attention; adding the trees to the proposed networks themselves gains 3.1 W. On Array 19 the three steps are 5.8, 3.4 and 1.4 W (trees added to the proposed networks: 1.9 W). So most of the gain is open to the proposed network too, and nothing here shows that its attention holds it back.

**The final test.** The years 2020 to 2022 were kept back. Eleven tests were written down, with the expected sizes, before these years were opened for them. Ten were confirmed. The eleventh was not; its result turns on a nine-day stop of Array 19. Checks made afterwards show that eight of the ten hold up when a year is left out or the days are resampled in longer blocks. Two do not, the gain from recalibrating the trees on Array 13 and the gain from the networks on Array 19: [the final test](docs/final_test.md). For Array 19 these years had never been read; what was known were the results of its neighbour under the same sky. For Array 13 it was their second use, because a first test had already shown the errors of the trees in these years. That each test was written before it was run is the author's own record; it was not registered with a third party.

![Three example days with 90% prediction intervals](figures/example_days.png)

## Where to read on

| | |
|---|---|
| [Findings](docs/findings.md) | nine findings with their size, their uncertainty and how firmly each is established |
| [The final test](docs/final_test.md) | what was written down beforehand, and what happened |
| [Two other sites](docs/other_sites.md) | the method, unchanged, on three arrays at Yulara and at Golden, Colorado: fifteen tests written down first |
| [Evidence](docs/evidence.md) | every claim in one row, including the predictions that were wrong |
| [Methods](docs/methods.md) | data rules, models, correction, intervals, statistics |
| [Experiments](docs/experiments.md) | the 3,142 fits at Alice Springs, the 546 at the other sites, and what each group was for |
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

An array at another site needs one more step first. `convert` writes the file that `prepare` reads; [the page on the other sites](docs/other_sites.md#running-it) says where the measurements are and what the step does (it needs pvlib):

```bash
python -m pvnow convert  --array yulara_sd1 --source 7-Site_SD-PV2-DB-SD-1A.csv    # or yulara_ca, golden
python -m pvnow prepare  --array yulara_sd1 --csv yulara_sd1.csv
python -m pvnow train    --array yulara_sd1 --years 2022 2023
python -m pvnow evaluate --array yulara_sd1 --years 2022 2023
```

`prepare` takes a few seconds. `train` fits up to 24,000 trees and five networks for each test year; it was made for a GPU and is slow without one (`--device cpu`). Finished fits are kept, so it can be stopped and started again. `evaluate` prints the errors of every step and the coverage, width and score of each kind of interval (one width, by forecast level, by level and weather state; around the trees and around the combined system), also for the hours that the irradiance sensor calls overcast, variable or clear. Stored forecasts are used again only if they can be checked. Each fit keeps a record with four things: a fingerprint of its cases and of every number that its models and its scores read from the data (hashed in the precision in which it is stored, the five-minute readings of power included); the hash of the download; its settings (those of the model, the shared ones, the levels of quantile trees, and a version number for the way inputs are built and models are fitted); and the hashes of its own files. A fit is refused if one of these is missing or differs, or if its forecasts do not hold exactly one value for each case and lead time (and level). The code itself is not hashed: a change to it is noticed only if that version number, `FIT_VERSION` in `pvnow/config.py`, was raised with it. The version of the package is written into the record but not compared. Fits stored by version 1.0 or 1.1 have no such record: they are refused, not deleted, so train them again or read them with the version that wrote them.

| File | Content |
|---|---|
| `pvnow/data.py` | cleaning rules, fifteen-minute means, statistics of the last hour |
| `pvnow/cases.py` | training, validation and test years; inputs and targets |
| `pvnow/weather.py` | the weather state |
| `pvnow/trees.py` | boosted trees, for the forecast and for quantiles |
| `pvnow/networks.py`, `training.py` | the attention network with its two switches |
| `pvnow/system.py` | daily correction, blending, prediction intervals |
| `pvnow/scores.py` | errors, interval score, bootstrap over blocks of days and over fits |
| `pvnow/sites.py` | arrays at other sites: their files written in the layout that `prepare` reads, short gaps filled and listed |
| `pvnow/faults.py` | the logger outage of 2016: weather set to zero through the whole outage, forecasts made again, daytime from a clear-sky model |
| `tests/` | run with `python -m pytest`; artificial data, no GPU needed |

**How this code relates to the results.** The forecasts behind the tables were made with research code. `pvnow` is a clean rewrite of the final pipeline, checked against it on the real data: the prepared data agree, the networks give the same forecasts for the same weights (to 0.01 W), and the stored forecasts lead to the same errors for the combined system and its parts and to the same [table of interval methods](tables/interval_methods_array13.csv) and the same [intervals by forecast level](tables/intervals_by_forecast_level.csv). For the logger outage the package finds the same 1,694 moments. From the stored models the networks give the stored forecasts to within 0.002 W. The trees give them exactly only when the time of day and of year are coded in single precision, as the research code did. The package codes them in double precision and rounds afterwards. The two codes differ by about 0.000001 at most. But in the stored trees with the newest reading, 36% of the thresholds on these inputs are exactly a value of the code, so a difference in the last digit sends a case down another branch. Of the 6,776 forecasts of the outage (1,694 moments, four lead times), 49 to 64% then differ for the three kinds of trees, by 4 to 5 W on average. Of the 2,730 for a daytime target, the ones that are scored, 95 to 98% differ, by 10 to 12 W on average, and the error of the fit comes out 2.6 to 3.9 W higher ([table](tables/logger_failure_2016_package_against_research_trees.csv)). These numbers are for the fit with seed 11, the one the package reads. [The table of the outage](tables/logger_failure_2016.csv) gives the mean of three fits of each kind of tree, so the two must not be set side by side: the rise for the trees that use weather is 162 W as the mean of the three fits (165, 151 and 169 W fit by fit), and for the fit with seed 11 it is 165 W with the research code and 164 W when the package reads it ([table](tables/logger_failure_2016_trees_by_fit.csv)). Trees trained with the package are trained and used with one code, so this concerns only research models read by the package. A new training run will differ slightly in any case, because of random numbers and hardware. For the arrays at the other sites the same kind of check is described on [their page](docs/other_sites.md#running-it).

## Limits

- The study was built on two arrays that stand at one desert site and share one weather station. Five of its findings were then tested on three more arrays: two at Yulara, in the same desert, and one at Golden, Colorado, which has more cloud and snow in winter ([other sites](docs/other_sites.md)). That is still a single array outside the desert, and none in a maritime, tropical or mostly overcast climate. Everything else on this page was tested at Alice Springs only.
- The models here rarely forecast sudden changes caused by cloud: 15 and 30 minutes ahead they find at most 6% of the large ones. Whether sky cameras or satellite images do better was not tested.
- The 90% intervals are not exactly calibrated. In 2020 to 2022 those around the combined system, with margins by forecast level and weather state from irradiance, covered 87.5% [86.7, 88.3] and 88.1% [87.0, 89.1] of the daytime measurements on the two arrays, and 87.5% and 88.0% with the state from power: about 12 misses in 100 where 10 were intended. In 2017 to 2019 they covered 91.4 to 91.9%. The errors differ much from year to year, and margins taken from one year were too wide or too narrow for the next. Calibrating on errors that no choice had seen, instead of the year that also stops the training and sets the correction, brings back 0.2 to 0.6 of the 1.9 to 2.5 missing points, with wider intervals and a better interval score on one array only. Calibrating on a rolling year brings back about half. The cause of the rest was not isolated.
- On Array 13 the final tests were a second use of the final years. Only the tests on Array 19 ran on untouched years.
- "No practical difference" means inside ±1% of the error. That margin was fixed beforehand, but it is a convention and is not derived from a cost.
- The final years of Alice Springs are used up, and the test years of the other sites have been used for the five tests reported there. New ideas need data from 2024 on, or yet another site.
- The intervals given for differences describe these test years and these fitted models, not other years. Two arrays in three years are not six independent trials.
- The evaluation follows the order of the records. The files do not establish when a reading would have been available in real time: every result assumes that a time stamp marks the end of its five minutes, that the logger's clock is right and that a reading arrives at once. What could be checked was checked: in every month tested, the five-minute changes of power and of irradiance match best at zero lag, and no lasting step of half an hour was found around the three dates at which an earlier study saw one in the data of this site. The files do not establish the exact sampling boundaries or the time at which a reading became available ([methods](docs/methods.md)).
- Two of the ten confirmed final tests lose their verdict under a variation of the analysis ([the final test](docs/final_test.md)).

## Origin and reuse

The proposed network goes back to a university group project. The group's code and results are not included. No licence has been chosen yet, so please ask before reusing code or figures.
