# Two other sites

Everything else in this repository comes from two arrays that stand side by side at Alice Springs and read one weather station. Do the main findings appear anywhere else? The method was taken, with every setting unchanged, to three arrays at two other sites: two at Yulara, in the same desert about 340 km away, and one at Golden, Colorado, at 1,790 m above sea level, where winters bring snow. For each site the tests, their decision rules and the expected results were written down before a model was fitted there.

**In short.** Of the fifteen tests, 13 were reproduced, 2 were undecided and none came out the other way.

- The newest five-minute reading lowered the error of the trees at all three arrays, by 2.7%, 3.0% and 4.2%.
- The combined system was better than its trees and better than its networks: reproduced at all three arrays in both tests.
- Margins that follow the weather state made the 90% intervals better: reproduced at all three arrays.
- Letting the attention of the network see the weather state showed no gain at any array. The narrower claim, that it changes the error by less than 1%, was reproduced at Golden, undecided at Yulara SD1 and Yulara CA.
- The sizes are another matter. The combined system is 21%, 36% and 15% below clear-sky persistence at the three arrays, against 39% and 37% at Alice Springs.

![The five tests at the three arrays: change with its interval](../figures/other_sites_tests.png)

## The arrays

| | Yulara SD1 | Yulara CA | Golden |
|---|---|---|---|
| Place | Yulara, central Australia; arid, like Alice Springs | the same | Golden, Colorado, USA: 39.7° N, 1,790 m, at the foot of the Rocky Mountains; a continental climate with cold winters and snow |
| Days on which the irradiance reaches 85% of a clear day | 72 to 90% of the days, by year (2017 to 2023) | the same | 37 to 50% of the days, by year |
| Array | Sails in the Desert 1: 22.56 kW of monocrystalline modules on a roof, 2016 | Connellan Airport: 105.9 kW of monocrystalline modules on a roof, 2016 | 1.12 kW of CIS thin-film modules, fixed at 40°, facing south, 2006 |
| Weather readings | horizontal irradiance and temperature from the weather station of the site | the same station, kilometres from the airport | irradiance in the plane of the array and temperature, beside the array |
| How closely power follows the irradiance sensor: correlation of their five-minute changes in daylight | 0.69 (0.51 to 0.81 by year) | 0.10 (0.06 to 0.14 by year) | 0.98 (0.97 to 0.99 by year) |
| Source | DKA Solar Centre, Yulara Solar System; five-minute records | the same | NREL PVDAQ, system 10; one-minute records |
| Years in the files that were used | 2016 (from April) to 2025 | the same | 2011 to 2021 |
| Test years with a verdict | 2022, 2023 | 2022, 2023 | 2017 to 2021 |
| Test years reported without a verdict | 2024, 2025: the irradiance sensor is unreliable from 2024 on | the same | none |
| Forecasts scored in the test years with a verdict | 44,888 | 44,318 | 142,825 |
| Fits | 168 | 168 | 210 |

Every test year has its own five training years and one validation year, as at Alice Springs ([the arrays in one table](../tables/other_sites_arrays.csv)). At Yulara a third array of 1,058 kW was left out when the data were first looked at, because its output is held down most of the time and does not follow the weather. At Golden a second system at the same place was left out at that stage because it stood still in 2017. [Data by year](../tables/other_sites_data_by_year.csv).

## What was kept and what had to change

**Kept:** the models with all their settings, the random seeds, five training years and one validation year, a new training for every test year, the online recalibration ([methods, section 5](methods.md#5-online-recalibration)), the blending, the prediction intervals, the scores and the resampling. No setting was chosen at the new sites. Each array and test year got the same 42 fits: four kinds of boosted trees, the plain GRU with and without weather, ten fits each of the proposed network and of the same network with the weather state only at the output, five fits each of both with the newest reading, and two kinds of quantile trees. What the method itself chooses on each validation year (the days and the share of the recalibration, the weight of the trees in the blend) is listed, with the number of cases, in [this table](../tables/other_sites_cases_and_settings.csv).

**Changed**, because the files differ. All of this was fixed before a model was fitted at the site concerned; `pvnow/sites.py` does it.

- **Power on one scale.** Measured power is divided by the rating of its array and multiplied by 5.25 kW, the rating of Array 13, so that no scale in the code has to be touched. Errors are given in percent of the rating.
- **No humidity.** The files of these arrays do not contain it, so the column is constant. (The provider offers a separate file of the Yulara weather station that lists humidity; it was not used.) The inputs are power, irradiance and temperature.
- **Irradiance in the plane of the array at Golden.** There is no horizontal irradiance in that file. The reading in the plane of the modules takes its place wherever the method uses irradiance: as an input, for the weather state, and for the rule that a target counts as daytime from 50 W/m² on. The clear-sky irradiance behind the reference "clear-sky persistence" is computed for the same plane.
- **Days without output.** A day on which an array gives nothing has no power value and so no forecasts: at least 36 five-minute records of the day have a power value under a clear-sky irradiance of 300 W/m² or more, and the median of power over rating in them is below 0.02. At Yulara that removes seven months of 2020 and up to 17 days in each of the other years; at Golden 5 to 13 days a year, among them days on which snow covers the array from morning to evening. Days with snow for part of the day stay in.
- **Short gaps are filled.** A missing value is replaced by the last one before the gap, for up to an hour of irradiance and temperature and up to fifteen minutes of power. The method needs 24 complete hours of inputs, so one missing five-minute record removes every forecast of the following day, and the Yulara files have hundreds to thousands of single missing records a year from 2019 on. Without the filling, the two Yulara arrays would have had about 8,500 and 10,400 forecasts in 2022 of the 34,000 a complete year gives, and about 2,400 and 1,600 in 2023. Filled values serve as inputs only. A forecast is not scored, and takes no part in the recalibration, the blending or the intervals, when one of its four targets holds a filled record of power or irradiance: 9,241 of 54,129 at Yulara SD1, 9,159 of 53,477 at Yulara CA and 307 of 143,132 at Golden, in the test years with a verdict. The training, with its rule for stopping, used every case. This rule was added after the first count of usable forecasts at Yulara, before any model was fitted there. It is the largest difference between the handling of these files and of the Alice Springs files, which have almost no gaps and were never filled.
- **Cold at Golden.** The cleaning rules treat a temperature below −15 °C as a sensor fault. That limit was set for a desert; at Golden such readings enter as −15 °C (at most 1.7% of the records of a year).
- **One-minute records at Golden** are averaged to five minutes first. The value stamped *t* is the mean of the records stamped *t* − 5 to *t* − 1 minutes and needs four of the five, so that nothing later than *t* enters, whichever end of its minute a record is stamped with.
- **Time** is local standard time at both sites. At Golden the files keep it all year (UTC − 7): on bright days the middle of the measured irradiance lies within 2.3 minutes of the computed one in every year.

## The five tests

Five findings from Alice Springs were turned into tests.

| | Finding | What is compared | Reproduced when |
|---|---|---|---|
| Y1 | [The newest five minutes help the trees](findings.md#2-the-newest-reading-is-worth-more-than-a-day-of-weather-history) | error of the trees with the newest reading minus without | the whole interval is below zero |
| Y2 | [Letting the attention see the weather state makes no practical difference](findings.md#3-feeding-the-weather-state-into-the-attention-showed-no-consistent-gain) | proposed network minus the same network with the state only at the output, ten fits each, every fit recalibrated online | the whole interval is inside ±1% of the error |
| Y3 | [The combined system beats the trees](findings.md#1-a-combined-system-beats-every-single-model-on-both-arrays-and-in-new-years) | combined system minus trees with the newest reading, recalibrated online | the whole interval is below zero |
| Y4 | The combined system beats the networks | combined system minus the mean of five networks, recalibrated online | the whole interval is below zero |
| Y5 | [The weather state makes the intervals better](findings.md#4-the-weather-state-is-very-useful-for-saying-how-certain-a-forecast-is) | interval score of 90% intervals around the combined system: margins by forecast level and weather state from irradiance, minus margins by level alone | the whole interval is below zero |

Errors are daytime MAE, the mean of 15, 30 and 60 minutes ahead, with the test years of an array counting equally. The intervals of the differences come from 10,000 resamplings of seven-day blocks, with the fits of each model resampled as well (`difference` in `pvnow/scores.py`). The ten tests at Yulara share an error rate of 5%, so each uses a 99.5% interval; the five at Golden share 5% and use 99%. A result is *reproduced*, *opposite* (the whole interval on the other side) or *undecided*. The tables also say what the verdict would be if all fifteen tests shared 5% (99.67% intervals).

**What was known when.** These are the author's own records, files with hashes and time stamps, not registered with a third party.

- *Yulara.* When the plan was written (25 December 2026, 20:39 UTC), only the quality of the data had been looked at: counts, gaps, power against rating and against irradiance, time stamps. To try the code, two models of 50 trees had been fitted on a tenth of the training cases of one array; they printed a validation score and no test error. The plan and the converted files were frozen with the code at 20:43 UTC, and the training started after that.
- *Golden.* The plan was written at 21:11 UTC, while the Yulara models were training and before any of their results had been computed; it was not changed afterwards. By then the quality of the data, the number of usable forecasts and the errors of persistence and clear-sky persistence in the test years had been seen. No model was fitted on these data before the freeze. The record that ties the plan to the code was written when the Yulara training had ended (26 December, 00:25 UTC), and the Yulara results were known by then.

## Results

### Errors

| | Array 13, 2017–2019 | Array 19, 2017–2019 | Yulara SD1, 2022–2023 | Yulara CA, 2022–2023 | Golden, 2017–2021 |
|---|---|---|---|---|---|
| clear-sky persistence (reference) | 4.96 | 4.26 | 4.70 | 5.40 | 7.13 |
| proposed attention network, one fit | 3.59 | 2.90 | 3.90 | 3.68 | 6.42 |
| boosted trees, 24 hours of power | 3.37 | 2.87 | 3.92 | 3.70 | 6.51 |
| boosted trees with the newest five minutes | 3.25 | 2.78 | 3.81 | 3.59 | 6.24 |
| **combined system** | **3.05** | **2.69** | **3.70** | **3.48** | **6.10** |
| combined system: error below clear-sky persistence by | 39% | 37% | 21% | 36% | 15% |

Daytime MAE in percent of the rating of each array, mean of 15, 30 and 60 minutes. The Alice Springs rows are the published ones, divided by the ratings. [All models, lead times and years](../tables/other_sites_errors.csv).

![Error of five models at the five arrays, in percent of the rating](../figures/other_sites_errors.png)

At every array the combined system has the lowest error, the trees with the newest reading are better than the trees without it, and every trained model is better than clear-sky persistence. One fit of the proposed network is slightly better than the trees on 24 hours of power at the new arrays (by 0.4%, 0.5% and 1.4%); at Alice Springs the trees were ahead (by 6.7% and 0.9%). How far the combined system gets below clear-sky persistence differs a good deal: 21% at Yulara SD1, 36% at Yulara CA and 15% at Golden, against 39% and 37% at the two Alice Springs arrays. Among the desert arrays, Yulara SD1 stands out. Persistence (9.15% of the rating) and clear-sky persistence (4.70%) are about as good there as at the other desert arrays, but the trained models gain about half as much on them. Why was not examined. At Golden every error is larger: the combined system has 6.10% of the rating against 2.69 to 3.70% at the four desert arrays, and clear-sky persistence 7.13% against 4.26 to 5.40%. The gain over clear-sky persistence is the smallest there, 15%. Which of the differences makes Golden harder (more cloud, snow, another kind of module, irradiance measured in the plane of the array) was not examined.

### The fifteen tests

| Test | Array | Change | Interval | In % of what it is compared with | Verdict | Expected beforehand | If all fifteen shared 5% |
|---|---|---|---|---|---|---|---|
| Y1 newest reading | Yulara SD1 | −0.105 | [−0.140, −0.071] | −2.7% [−3.6, −1.8] | **reproduced** | reproduced, a gain of 2 to 4% | reproduced |
| Y1 newest reading | Yulara CA | −0.112 | [−0.146, −0.080] | −3.0% [−3.9, −2.2] | **reproduced** | reproduced, a gain of 2 to 4% | reproduced |
| Y1 newest reading | Golden | −0.273 | [−0.298, −0.250] | −4.2% [−4.6, −3.8] | **reproduced** | reproduced, a gain of 2 to 4% | reproduced |
| Y2 state in the attention | Yulara SD1 | +0.018 | [−0.018, 0.061] (limit ±0.039) | +0.5% [−0.5, 1.6] | **undecided** | reproduced | undecided |
| Y2 state in the attention | Yulara CA | +0.010 | [−0.044, 0.066] (limit ±0.036) | +0.3% [−1.2, 1.8] | **undecided** | reproduced | undecided |
| Y2 state in the attention | Golden | +0.002 | [−0.018, 0.022] (limit ±0.064) | 0.0% [−0.3, 0.3] | **reproduced** | reproduced | reproduced |
| Y3 system against trees | Yulara SD1 | −0.119 | [−0.151, −0.089] | −3.1% [−4.0, −2.3] | **reproduced** | reproduced, a small gain (1 to 3%) | reproduced |
| Y3 system against trees | Yulara CA | −0.111 | [−0.144, −0.082] | −3.1% [−4.0, −2.3] | **reproduced** | reproduced, a small gain (1 to 3%) | reproduced |
| Y3 system against trees | Golden | −0.113 | [−0.132, −0.094] | −1.8% [−2.1, −1.5] | **reproduced** | reproduced | reproduced |
| Y4 system against networks | Yulara SD1 | −0.032 | [−0.045, −0.020] | −0.9% [−1.2, −0.5] | **reproduced** | reproduced, a small gain (1 to 3%) | reproduced |
| Y4 system against networks | Yulara CA | −0.043 | [−0.062, −0.027] | −1.2% [−1.8, −0.8] | **reproduced** | reproduced, a small gain (1 to 3%) | reproduced |
| Y4 system against networks | Golden | −0.038 | [−0.050, −0.026] | −0.6% [−0.8, −0.4] | **reproduced** | reproduced | reproduced |
| Y5 state for the intervals | Yulara SD1 | −9.678 | [−10.983, −8.367] | −25.4% [−28.9, −22.0] | **reproduced** | reproduced | reproduced |
| Y5 state for the intervals | Yulara CA | −8.469 | [−9.918, −7.125] | −23.5% [−27.5, −19.7] | **reproduced** | possibly undecided: the weather station is kilometres away | reproduced |
| Y5 state for the intervals | Golden | −7.802 | [−8.680, −6.933] | −14.9% [−16.6, −13.2] | **reproduced** | reproduced | reproduced |

Changes and intervals in percent of the rating; for Y5 they are changes of the interval score. The intervals are 99.5% at Yulara and 99% at Golden. [Table with the single years](../tables/other_sites_tests.csv).

**The newest reading (Y1)** was reproduced at all three arrays. It lowers the error of the trees by 2.7% [1.8, 3.6] at Yulara SD1, 3.0% [2.2, 3.9] at Yulara CA and 4.2% [3.8, 4.6] at Golden. At Alice Springs the gain was 3.4% and 3.3% over six years.

**The weather state in the attention (Y2)** was reproduced at Golden, undecided at Yulara SD1 and Yulara CA. After online recalibration the proposed network differs from the same network with the state only at the output by +0.5% [−0.5, 1.6] at Yulara SD1, +0.3% [−1.2, 1.8] at Yulara CA and 0.0% [−0.3, 0.3] at Golden; a positive number means that the proposed network is worse. Every interval includes zero, so no effect is shown in either direction there, as at Alice Springs. Where the verdict is undecided, the interval is too wide to confine the difference to ±1%, which is what the test asked for: it reaches 1.6% at Yulara SD1 and 1.8% at Yulara CA. At Golden the interval is narrow enough: it reaches 0.3% (five test years stand behind it, two behind the intervals at Yulara). At Alice Springs the same test confined the difference on Array 13, with twenty fits a side instead of ten, and was less sharp on Array 19, where a gain of up to 2% could not be excluded.

**The combined system (Y3, Y4)** was reproduced at all three arrays in both tests. It is better than the recalibrated trees by 3.1% [2.3, 4.0] at Yulara SD1, 3.1% [2.3, 4.0] at Yulara CA and 1.8% [1.5, 2.1] at Golden, and better than the recalibrated mean of five networks by 0.9% [0.5, 1.2] at Yulara SD1, 1.2% [0.8, 1.8] at Yulara CA and 0.6% [0.4, 0.8] at Golden.

**The weather state for the intervals (Y5)** was reproduced at all three arrays. Margins that follow the weather state lower the interval score by 25.4% [22.0, 28.9] at Yulara SD1, 23.5% [19.7, 27.5] at Yulara CA and 14.9% [13.2, 16.6] at Golden. That includes Yulara CA, whose power hardly follows the irradiance sensor from one five minutes to the next: the kind of sky over the last hour is evidently shared across the few kilometres.

With one error rate of 5% for all fifteen tests, every verdict stays as it is.

In every single test year with a verdict, 9 array-years in all, the estimates of Y1, Y3, Y4 and Y5 have the sign of the finding.

### What was only described

**Online recalibration.** For the trees with the newest reading it changes the error by 0.0% [0.0, 0.0] at Yulara SD1, 0.0% [0.0, 0.1] at Yulara CA and −0.4% [−0.5, −0.4] at Golden; for the mean of five networks by −0.3% [−0.6, 0.0] at Yulara SD1, −0.2% [−0.7, 0.3] at Yulara CA and −0.3% [−0.5, −0.2] at Golden (95% intervals, here and below; a share of zero can be chosen on the validation year, and then nothing is changed). At Alice Springs it lowered the error of the trees by 2.6% on Array 13, whose output drifted, and by 0.1% on Array 19, and that of the mean of five networks by 8.0% and 1.1%.

**Weather history for the trees.** Adding 24 hours of irradiance and temperature to the 24 hours of power changes the error by +1.0% [0.5, 1.6] at Yulara SD1, −0.5% [−1.3, 0.3] at Yulara CA and −0.6% [−0.9, −0.4] at Golden, and by +0.6% [0.2, 1.0] at Yulara SD1, −0.4% [−1.1, 0.3] at Yulara CA and −0.5% [−0.7, −0.2] at Golden when the trees already have the newest reading. At Golden the interval shows a gain; at Yulara SD1 a loss.

**The proposed network without recalibration** differs from its twin by +0.7% [−0.2, 1.7] at Yulara SD1, +0.6% [−0.6, 2.0] at Yulara CA and +0.1% [−0.2, 0.4] at Golden. When both also get the newest reading, they differ by +0.3% [−1.4, 1.9] at Yulara SD1, +0.5% [−0.6, 1.6] at Yulara CA and +0.1% [−0.3, 0.4] at Golden as trained and by +0.3% [−1.1, 1.6] at Yulara SD1, +0.2% [−0.7, 1.2] at Yulara CA and 0.0% [−0.2, 0.3] at Golden after recalibration.

**Networks against trees.** The recalibrated mean of five networks is better than the recalibrated trees by 2.3% [1.6, 3.0] at Yulara SD1, 1.9% [1.1, 2.8] at Yulara CA and 1.2% [0.8, 1.6] at Golden.

![Coverage of 90% intervals around the combined system, by the way the margins are set](../figures/other_sites_intervals.png)

In hours of variable cloud, 90% intervals around the combined system with margins by forecast level alone covered too few of the measurements: 78% at Yulara SD1, 79% at Yulara CA and 83% at Golden. With margins by level and weather state they covered 90% at Yulara SD1, 90% at Yulara CA and 91% at Golden. Over all daytime targets these intervals covered 90.0% at Yulara SD1, 88.6% at Yulara CA and 90.3% at Golden. A weather state computed from the array's own power, without the irradiance sensor, gave 88% at Yulara SD1, 87% at Yulara CA and 89% at Golden under variable cloud and changed the interval score, against margins by level alone, by −28.1% [−30.8, −25.5] at Yulara SD1, −28.1% [−31.2, −25.1] at Yulara CA and −14.5% [−15.7, −13.3] at Golden. Year by year the coverage with the state from irradiance lay between 89.1 and 90.9% at Yulara SD1, 88.1 and 89.1% at Yulara CA and 89.8 and 91.1% at Golden. The plan had named 2020 at Golden as a year in which the coverage might be off, because its validation year has no November and December: it was 90.6%, inside the range of the other four (89.8 to 91.1%). [Coverage, width and score of every kind of interval, by year](../tables/other_sites_intervals.csv).

**Yulara in 2024 and 2025.** These years carry no verdict: from 2024 on the irradiance sensor reads high and often not at all, so few forecasts have complete inputs and unfilled targets. Errors in percent of the rating:

| | Yulara SD1 2024 | Yulara SD1 2025 | Yulara CA 2024 | Yulara CA 2025 |
|---|---|---|---|---|
| clear-sky persistence | 5.09 | 4.12 | 6.00 | 5.07 |
| trees, 24 hours of power | 4.14 | 3.22 | 4.54 | 3.34 |
| trees with the newest reading | 4.06 | 3.12 | 4.38 | 3.22 |
| trees, power and weather history | 4.25 | 3.49 | 4.69 | 3.41 |
| combined system | 4.02 | 3.06 | 4.35 | 3.17 |
| coverage of the 90% intervals, margins by level and state from irradiance | 89.1% | 91.7% | 85.5% | 93.2% |
| the same with the state from power | 88.3% | 91.9% | 85.8% | 94.1% |
| forecasts scored | 4,895 | 9,065 | 4,573 | 8,826 |

In all four array-years the combined system still has the lowest error. Trees that also read 24 hours of weather are worse than trees on power alone, by 2.1 to 8.2%; in 2022 and 2023 the difference was +1.0% and −0.5%. Margins by weather state from irradiance still lower the interval score, by 19 to 27% against margins by level alone; with the state from power it is 23 to 31%. These years have 17 to 35% as many scored forecasts as 2022, unevenly spread over the year.

**Golden by month.** The error of the combined system is highest in January (7.11% of the rating) and lowest in September (4.78%). It is below clear-sky persistence in every month, by 12 to 19%. November and December rest on four of the five years: the files of 2019 have no usable records for them. [Table](../tables/other_sites_by_month.csv).

![Golden: error by calendar month](../figures/other_sites_golden_by_month.png)

### Expectations that were wrong

The plans also named sizes and a few results outside the fifteen tests. What did not come out as written:

- **State in the attention, Yulara SD1:** expected to be reproduced; the result is undecided.
- **State in the attention, Yulara CA:** expected to be reproduced; the result is undecided.
- **State for the intervals, Yulara CA:** an undecided result was thought likely because the weather station is kilometres away; it was reproduced.
- **Combined system against the trees, Yulara SD1:** a gain of 1 to 3% was expected, as on Array 19; it is 3.1%.
- **Combined system against the networks, Yulara SD1:** a gain of 1 to 3% was expected; it is 0.9%.
- **Combined system against the trees, Yulara CA:** a gain of 1 to 3% was expected, as on Array 19; it is 3.1%.
- **Size of the gain from the newest reading, Golden:** 2 to 4% was expected; it is 4.2%.
- **Recalibration of the networks, Golden:** because the array loses output every year, a larger gain than on Array 19 (1.1%) was expected, nearer to that on Array 13 (8.0%); it is 0.3%.
- **Intervals at Yulara in 2024 and 2025:** with the irradiance sensor failing, margins by weather state from irradiance were expected to lose their advantage; they still lowered the interval score by 19 to 27%.

## Running it

The measurements are not in this repository.

- **Yulara.** Open [the download page of the DKA Solar Centre](https://dkasolarcentre.com.au/download?location=yulara), accept the terms and take the files of *Sails in the Desert 1* (`7-Site_SD-PV2-DB-SD-1A.csv`) and *Connellan Airport* (`8-Site_CA-PV1-DB-CA-1A.csv`).
- **Golden.** The daily files of PVDAQ system 10 lie in a public bucket and need no account, for example `aws s3 sync --no-sign-request s3://oedi-data-lake/pvdaq/csv/pvdata/system_id=10/ pvdaq_10/`. The years 2010 to 2022 suffice (about 0.9 GB).

```bash
pip install -e . pvlib
python -m pvnow convert  --array yulara_sd1 --source 7-Site_SD-PV2-DB-SD-1A.csv
python -m pvnow prepare  --array yulara_sd1 --csv yulara_sd1.csv
python -m pvnow train    --array yulara_sd1 --years 2022 2023
python -m pvnow evaluate --array yulara_sd1 --years 2022 2023

python -m pvnow convert  --array golden --source pvdaq_10
python -m pvnow prepare  --array golden --csv golden.csv
python -m pvnow train    --array golden --years 2017 2018 2019 2020 2021
python -m pvnow evaluate --array golden --years 2017 2018 2019 2020 2021
```

`convert` writes the file that `prepare` reads and, beside it, the list of quarter-hours that hold a filled record. `evaluate` prints errors in W on a rating of 5.25 kW, so 52.5 W are 1% of the rating.

**How this code relates to these results.** As for Alice Springs, the forecasts behind the tables were made with the research code, and `pvnow` is a rewrite checked against it on the real data. For the three arrays here: `convert` gives the converted files of the study byte for byte, and the same lists of quarter-hours; `prepare` gives the same data (the same values are missing, the five-minute readings and the quarter-hour means are identical, and the spread of the last hour differs by less than 0.00001 W/m²); and `evaluate`, run on the stored forecasts, gives the errors and the interval tables of the study (49 numbers for each of the nine array-years with a verdict; the largest difference is 0.3 mW on a rating of 5.25 kW). Everything after the forecasts was computed with the functions of the package (`pvnow/system.py`, `pvnow/scores.py`, `pvnow/weather.py`) and once more by a second program that uses neither the package nor the research code: it rebuilds cases and measurements from the converted files, finds the filled records again from the source files, and repeats errors, recalibration, blending and the resampling (in all thirteen array-years the same cases, the same measurements, errors that agree to the precision in which they are stored and the same chosen settings; in all 15 tests the same estimates and verdicts, with interval ends that differ by at most 7% of the half-width of an interval, the two programs drawing different random samples). Training with the package itself was not run at these sites.

## Limits

- Three arrays at two sites, and only one of them in another climate. Yulara lies in the same desert as Alice Springs, its two arrays share their weather and their weather station, and they have two test years with a verdict. Fifteen tests are not fifteen independent trials.
- Nothing was tuned at the new sites. That keeps the test clean, and it also means the settings may suit these arrays less well than a tuned system would.
- The Yulara files needed their short gaps filled; the Alice Springs files did not. Forecasts whose targets were filled are not scored, but filled values are among the inputs of the others.
- The rule for days without output looks at the whole day, so such a day is only known once it is over. In operation a forecast made that morning would exist and would be wrong; here it is not made and not scored, for every model alike.
- At Golden the irradiance is measured in the plane of the array, and none of the three files has humidity, so "weather" means something slightly different at each site.
- A method that fails here would have been reported as failing, but the choice of sites, arrays and years was the author's. The arrays that were left out were left out before any model was fitted, for the reasons given above.
- The intervals of the differences describe these years and these fitted models. The plans were not registered with a third party.
- From 2024 on the irradiance sensor at Yulara is unreliable, so its last two years carry no verdict.

## Data and acknowledgement

- **Yulara:** Desert Knowledge Australia Centre. 25/12/2026. Download Data: Sails in the Desert 1 (22.6 kW mono-Si, roof, 2016) and Connellan Airport (105.9 kW mono-Si, roof, 2016). Yulara. https://dkasolarcentre.com.au/download?location=yulara, date accessed: 25/12/2026. Five-minute records from 1 April 2016 to 19 February 2026; power in kW, irradiance in W/m², temperature in °C. Both arrays stood still for about seven months of 2020. The terms are those of the Alice Springs data: the measurements may not be passed on, so this repository holds only derived statistics, figures and code. The provider asks that the following caveat stand next to anything published from its data:

  > Desert Knowledge Australia, the Australian Government, the Northern Territory Government and the project managers, Ekistica do not endorse, and accept no legal liability whatsoever arising from, or connected to, the outcomes and conclusions associated with the use of data from the Desert Knowledge Australia Solar Centre.

- **Golden:** NREL, *Photovoltaic Data Acquisition (PVDAQ) Public Datasets*, system 10, DOE Open Energy Data Initiative, https://doi.org/10.25984/1846021, licensed under CC BY 4.0. One-minute records of 2010 to 2022 were downloaded on 25 December 2026; the years 2011 to 2021 are used. Power in W, irradiance in W/m², temperature in °C. The five-minute means, the conversion and all results are the author's.
