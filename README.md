# Solar power forecasts 15 to 60 minutes ahead at Alice Springs

How well can the output of a small solar array be forecast for the next hour from nothing but its own readings and a weather station next to it? This project tests that on two arrays of about 5 kW at the [Desert Knowledge Australia Solar Centre](https://dkasolarcentre.com.au), on whole years from 2015 to 2022.

![Error of each step from the proposed network to the combined system, on both arrays](figures/combined_system.png)

## What came out

1. **A combination wins.** Boosted trees and five small attention networks, corrected every day with their own recent errors and then blended, have the lowest error of everything tried here. That holds on both arrays and in years kept back for a final test.
2. **The newest five minutes are worth more than a day of weather history.** Adding this one number lowers the error of the trees by 3.4%, in every year.
3. **The idea the project started from did not work.** A network whose attention knows what the weather is like forecasts no better than one whose attention does not. That held for 17 variants with 20 random seeds each, for a network of twice the width, for both arrays and for the final years.
4. **The same weather information is very useful for something else: saying how sure a forecast is.** When clouds move, 90% intervals of one fixed width are right only 67 to 78% of the time. Intervals that follow the weather are right 89 to 92% of the time, and they are narrower on average. If the owner has to promise power in advance, this cuts the cost by 25 to 33%, while a better forecast alone saves 2 to 4%.
5. **No weather station is needed for most of this.** The array's own power tells calm from changing weather just as well as an irradiance sensor.

| Error in W | Array 13, 2017–2019 | Array 19, 2017–2019 | Array 13, 2020–2022 | Array 19, 2020–2022 |
|---|---|---|---|---|
| clear-sky persistence (reference) | 260.6 | 214.7 | 258.0 | 233.9 |
| proposed attention network, one fit | 188.7 | 146.1 | 188.8 | 170.4 |
| boosted trees, 24 hours of power | 176.9 | 144.8 | 181.9 | 167.8 |
| boosted trees with the newest five minutes | 170.5 | 139.9 | 175.9 | 162.4 |
| **combined system** | **160.0** | **135.6** | **167.3** | **159.7** |

Mean absolute error in daytime, averaged over 15, 30 and 60 minutes ahead. The arrays are rated 5.25 and 5.04 kW, so 160 W is about 3% of the rating.

**Is the comparison fair?** Not entirely: a system is compared with a single network. If the network is also fitted five times, averaged and corrected every day, the lead of the combined system shrinks to 3 to 5%. Most of that is 15 minutes ahead; an hour ahead it is 1 to 3%.

**The final test.** The years 2020 to 2022 were kept back. Eleven tests were written down, with the expected sizes, before these years were opened for them. Ten were confirmed. The eleventh was not, and the reason is known: [the final test](docs/final_test.md).

![Three example days with 90% prediction intervals](figures/example_days.png)

## Where to read on

| | |
|---|---|
| [Findings](docs/findings.md) | nine findings with their size, their uncertainty and how firmly each is established |
| [The final test](docs/final_test.md) | what was written down beforehand, and what happened |
| [Evidence](docs/evidence.md) | every claim in one row, including the predictions that were wrong |
| [Methods](docs/methods.md) | data rules, models, correction, intervals, statistics |
| [Experiments](docs/experiments.md) | the 2,821 fits and what each group was for |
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

`prepare` takes a few seconds. `train` fits up to 24,000 trees and five networks for each test year; it was made for a GPU and is slow without one (`--device cpu`). Finished fits are kept, so it can be stopped and started again. `evaluate` prints the errors of every step and the coverage of the intervals.

| File | Content |
|---|---|
| `pvnow/data.py` | cleaning rules, fifteen-minute means, statistics of the last hour |
| `pvnow/cases.py` | training, validation and test years; inputs and targets |
| `pvnow/weather.py` | the weather state |
| `pvnow/trees.py` | boosted trees, for the forecast and for quantiles |
| `pvnow/networks.py`, `training.py` | the attention network with its two switches |
| `pvnow/system.py` | daily correction, blending, prediction intervals |
| `pvnow/scores.py` | errors, interval score, bootstrap |
| `tests/` | run with `python -m pytest`; artificial data, no GPU needed |

**How this code relates to the results.** The forecasts behind the tables were made with research code. `pvnow` is a clean rewrite of the final pipeline, checked against it on the real data: the prepared data agree, the networks give the same forecasts for the same weights (to 0.01 W), and the stored forecasts lead to the same errors for the combined system and its parts. A new training run will differ slightly, because of random numbers and hardware.

## Limits

- Both arrays stand at one desert site and share one weather station. Nothing here has been tested in a cloudier climate.
- No model sees clouds coming from outside the site. That needs sky cameras or satellite images.
- The 90% intervals held 87 to 89% of the time in 2020 to 2022, a little less than promised.
- The final years are used up. New ideas need data from 2024 on, or another site.

## Origin and reuse

The proposed network goes back to a university group project. The group's code and results are not included. No licence has been chosen yet, so please ask before reusing code or figures.
