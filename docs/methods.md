# Methods

The package `pvnow` contains the data preparation, the combined system, the quantile trees, the network with its two switches and the probe of the logger outage. The other variants and the side studies below were run with research code that is not part of this repository.

## 1. Data

- **Source.** DKA Solar Centre, Alice Springs, Australia. Array 13 (Trina mono-Si, 5.25 kWp) and Array 19 (Sungrid mono-Si, 5.04 kWp). Both share one weather station. [This table](../tables/data_by_year.csv) describes the years 2011–2019.
- **Variables.** Five-minute means of active power, global horizontal irradiance (GHI), air temperature and relative humidity. Array 19 was installed on 15 March 2010 and its record shows zero power until 18 April; power before 19 April 2010 is treated as missing, so that "not yet running" is not learned as "no output". This touches only the 2016 evaluation on Array 19, which trains on 2010–2014.
- **Time stamps.** Each record has one time stamp, in local time (UTC+9:30, no daylight saving). It is read here as the end of its five minutes. What this assumes, and what was checked, is set out at the end of this section.
- **Cleaning**, the same fixed rules for every array, year and model:

| Rule | Limits or action |
|---|---|
| Out of range, set to missing | power below −0.05 or above 6.6 kW; GHI below −20 or above 1,800 W/m²; temperature below −15 or above 60 °C; humidity below 0 or above 105% |
| Small negative power or GHI | set to zero |
| Humidity of 100 to 105% | set to 100% |
| All three weather readings exactly zero | weather set to missing (logger fault); power is kept |
| Very low power in full sun | kept, because it can be a real outage. Such records are marked only in the side study of stops (section 9); the mark plays no part in training or in the main scores |

- **Known faults.** On 18–20 March 2018 and on ten days in February and March 2020 the weather station failed as a whole: the temperature read −17 to −40 °C and the irradiance about zero, while the arrays kept working. The temperature limit removes these records. Because a forecast needs all four variables, none is made then. In 2017 Array 13 stopped 118 times in full sun, for 38 hours in all. These records are real and stay in; [table](../tables/without_moments_near_a_stop.csv) gives the results without them. [This table](../tables/unusual_records_by_year.csv) counts both kinds by year.
- **Possible drift.** In clear hours the measured irradiance rises against the clear-sky model from 1.03 in 2011 to 1.10–1.11 from 2019 on. The sensor may drift, or the air became drier.
- **No gaps are filled**, neither in inputs nor in targets.
- **Fifteen-minute means** need all three five-minute values.
- **Weather in the last hour.** Four statistics of the last twelve five-minute GHI values: mean, standard deviation, mean absolute change, range.

### Time stamps, and when a reading is available

In both downloads every stamp lies on a five-minute mark and none occurs twice. No statement was found in the provider's notes on the data on whether a stamp marks the start or the end of its five minutes. Three questions have to be kept apart.

*The order of the records.* A forecast made "at 12:00" uses the records stamped up to 12:00 and is scored on the records stamped from 12:05 to 13:00. No record is on both sides, whatever the stamps mean. Every result here is a backtest in this sense.

*Power and weather on one five-minute grid.* If the weather records ran ahead of the power records, weather from after the newest power reading would enter the inputs. This was checked. From 2009 to 2023 the five-minute changes of power and of irradiance match best in the same record in every month (180 months for Array 13, 165 for Array 19): by year the correlation is 0.71 to 0.97 in the same record and −0.05 to −0.23 one record earlier or later, and the two arrays match each other in the same way ([table](../tables/time_stamps_between_channels.csv)). So on the five-minute grid the channels are aligned: no month shows a shift of one record or more. Where inside a record the sampling boundaries lie, the files do not say.

*The clock.* Whether a forecast could have been issued at 12:00 by the clock is a separate question, and the files do not settle it. Here a stamp is read as the end of its five minutes, the logger's clock is taken to be right, and a reading is taken to be available at once. If the stamp marked the start, the newest reading would be complete only at 12:05. The same forecast for the same records could then be issued at 12:05, and every clock time in this study would move by five minutes. If readings arrive late, the forecast has to be made with older readings; finding 2 shows what five or ten minutes cost. The sun fixes the clock only roughly. A clear-sky curve fits the irradiance of 638 clear days of 2009–2023 best when the stamps are shifted by −7 to +8 minutes, with yearly medians from −3.5 to +4; end-of-interval stamps on an exact clock would give −2.5 and start-of-interval stamps +2.5. The middle of the daylight, taken from the first and the last record of a day that has light, lies within 2 minutes of solar noon in every year from 2010 for the irradiance and within 3 minutes for the power of Array 19, which is what end-of-interval stamps give ([table](../tables/time_stamps_against_the_sun.csv)). For the power of Array 13 it lies 1.5 to 6.4 minutes before solar noon. The day of that array is shorter at its end: from March to August its last record with light comes 10 to 20 minutes before that of Array 19 (finding 5 describes its loss in the afternoon), while its five-minute changes match the irradiance in the same record. So this is the shape of its day and says nothing about its clock. The two measures do not agree to the minute: a sensor that is not level shifts the first, an uneven horizon the second.

Two things were looked for in particular. An earlier study of this site (Copper, Jongjenkit and Bruce 2016) found the time base of the provider's data moved by 30 minutes on 1 January 2010, 5 March 2010 and 25 August 2015, in the files as they were in October 2016. The files used here show no such step. No clear day lies more than 8 minutes off. At each of the three dates the middle of the daylight of the 30 days after differs from that of the 30 days before by less than 8 minutes, and at no date from 2009 to 2023 by more than 15. From 24 to 26 August 2015 no record is missing ([table](../tables/time_stamps_dates_checked.csv)). The second thing is a stretch in which the clock itself seems to have run slow. From March to September 2009 the daylight of the irradiance lies 7 to 13 minutes before solar noon, against at most 3.4 minutes in the same months of 2010, and the power of Array 13 moves with it; at the start of October 2009 both return by 10 minutes within a few days. The year 2009 is used only as a training year of the 2015 evaluation.

## 2. Task and evaluation

- **Forecast.** At the end of every quarter of an hour, the mean power of the next four quarters of an hour (15, 30, 45 and 60 minutes ahead). Only measurements up to that moment are used, no weather forecast.
- **Cases.** A forecast can be issued when the past 24 hours are complete in all four variables. It is scored when all four targets were measured as well, so that every lead time is scored on the same forecasts: about 34,000 per year. This second condition is known only afterwards. It removes at most 0.2% of the forecasts that could be issued in a year of 2017–2022, and 0.5% in 2023 ([table](../tables/cases_by_year.csv)). Far more is lost before that, for want of 24 complete hours: a forecast could be issued at 90.7 to 99.1% of the quarter-hours of a year in 2017–2022, and at 67% of those of 2023. All models are scored on the same cases. A model that reads only power could forecast in a few more; [table](../tables/coverage_and_fallback.csv) counts them.
- **Rolling evaluation.** For test year *y*, models are trained on the years *y*−6 to *y*−2 and every choice is made on year *y*−1. Nothing is fitted or chosen on year *y*. Its measurements enter in four ways. As inputs: a forecast reads the 24 hours before it is made. In the online recalibration (section 5), which uses only errors that were measured at least 23 hours before the forecast is made. As targets for scoring. And to choose afterwards which forecasts are scored: those whose four targets were measured and, for daytime errors, those with a measured irradiance of at least 50 W/m² at the target. The last two are not known when a forecast is made, and no model reads them. Within a test year the fitted models and all settings stay fixed. From one test year to the next everything is fitted again, so the measurements of 2020 are test data in one evaluation, validation data in the evaluation of 2021 and training data in that of 2022. This is a rolling backtest of one fixed procedure, not one frozen model tested on three years. Development years: 2017–2019, later also 2015 and 2016. Final years: 2020–2022, kept back until the tests on them had been written down; 2023 is reported separately because a third of the year is missing. The rule, written before the years were opened, was that a year with fewer than 17,500 scored forecasts, day and night together, leaves the main analysis. Every year from 2017 to 2022 has 31,700 to 34,700; 2023 has about 23,200 and stays apart because the protocol named it so ([table](../tables/cases_by_year.csv)).
- **Main measure.** Mean absolute error over daytime targets (measured GHI of the target interval at least 50 W/m²), averaged over 15, 30 and 60 minutes. Interval scores and coverages are averaged over all four lead times. Both conventions were fixed before the final tests. Test years count equally. Also reported: RMSE, bias, percent of rating, skill against clear-sky persistence, and four other definitions of daytime. *Skill* is 1 − MAE of the model / MAE of clear-sky persistence, computed for each test year and lead time and then averaged; it is not computed from the averaged errors.
- **Daytime is known only afterwards.** The measured GHI of the target decides what is scored, not when a forecast is made: point forecasts are made for every case, day and night. The margins of the intervals are computed from the daytime errors of the validation year, and the intervals are scored on daytime targets. A system in use would need a rule that is known beforehand, such as the height of the sun; none was tested. So the scores are those of the forecasts whose targets turned out to lie in daytime. They are not the scores of a rule for when to issue a forecast.
- **Situations at the time of the forecast** ([figure](../figures/errors_by_situation.png), [table](../tables/errors_by_weather_and_lead_time.csv), [table](../tables/weather_in_attention_by_weather.csv)). Six groups, with limits taken from the five training years. *Rapid fall* and *rapid rise*: the ratio of power to clear-sky irradiance changed over the last quarter of an hour by less than the 5% point or more than the 95% point of its daytime changes. *High variability*: the mean absolute five-minute change of GHI in the last hour is at or above its 75% point. *Stable*: it is at or below its median; stable cases are split at their median clear-sky index into *high irradiance* (called *clear, stable* in [figure](../figures/errors_by_situation.png)) and *low irradiance* (*overcast, stable*). *Moderate*: the rest. A rapid fall or rise takes precedence over the other groups. Cases with a mean GHI below 50 W/m² in the last hour are not shown.
- Negative forecasts are set to zero for every model.

## 3. Models

**References**

- *Persistence*: the last quarter of an hour stays as it is.
- *Clear-sky persistence*: the ratio of power to clear-sky irradiance stays as it is, while the clear-sky irradiance follows the sun (Ineichen model, `pvlib`). Below 50 W/m² of clear-sky irradiance the power is kept.
- *Ridge regression*: 24 hours of all four variables and the time code; penalty 0.1, 1, 10 or 100, chosen on the validation year.

**Boosted trees** (XGBoost). One model per lead time, absolute error as the objective, depth 6, learning rate 0.05, at least 5 cases per leaf, 80% of rows and columns per tree, 256 bins. The number of trees is the multiple of 50, up to 6,000, with the lowest validation error, the same for the four lead times; training stops after 300 trees without improvement. With power alone the best number was 4,400 to 6,000; in 2019 the limit was reached, so these trees could be slightly better still.

| Name in files | Inputs | Columns |
|---|---|---|
| HF0 | 24 hours of power in quarter-hour steps, time code of the four targets | 96 + 48 |
| HF1 | HF0 and the mean power of the last five minutes | 145 |
| HF2 | HF0 and 24 hours of GHI, temperature and humidity | 432 |
| HF3 | HF2 and the last five minutes | 433 |

The *time code* of a target is the sine and cosine, at one and two cycles, of the time of day, the time of year and the lead time: twelve numbers.

**The proposed network** (A3), from which the project started, is a GRU with two attentions ([figure](../figures/network_diagram.png)). For each of the 96 past steps it sees the four standardised variables and a time code.

1. *Weather state.* A Gaussian mixture with three components is fitted to the four last-hour statistics of the training years (hours with a mean GHI of at least 50 W/m²). At each forecast it gives three probabilities. At night all three are one third. The three states are called clear and stable, overcast (the least irradiance) and variable cloud. Because the mixture sees absolute irradiance, *overcast* also contains many clear hours with a low sun ([figure](../figures/weather_states.png), [table](../tables/weather_states.csv)).
2. *Feature attention.* A small network scores the four variables at every past step from their values, the time code and the weather probabilities. The softmax of the scores, times four, multiplies the variables.
3. *GRU* with 32 units reads the 96 steps.
4. *Temporal attention.* For each lead time, every past step gets a score from the GRU state, its time code, the time code of the target and the weather probabilities. The softmax-weighted mean of the GRU states is the context.
5. *Read-out.* Context, last GRU state, time code of the target, weather probabilities and a marker of the lead time go through one hidden layer of 32 units.

The time code is learned (Time2Vec, four outputs for each of the three time coordinates). The model has 8,893 parameters.

**Variants.** They differ from A3 in one or two switches.

| Name | Weather state in feature attention | in temporal attention | at the read-out | Time code |
|---|---|---|---|---|
| A3 | yes | yes | probabilities | learned |
| A6 | – | – | probabilities | learned |
| A7 / A8 | yes / – | – / yes | probabilities | learned |
| A2 / A1 / A7f / A8f | as A3 / A6 / A7 / A8 | as A3 / A6 / A7 / A8 | probabilities | fixed |
| G0 | – | – | nothing | learned |
| G1 / G2 | – | – | four statistics of the last hour, from 15-minute / five-minute GHI | learned |
| G4 | – | – | statistics and probabilities | learned |
| G5 | – | – | the most probable state only | learned |
| K6 / K3 | – / yes | – / yes | probabilities of a state relative to a clear sky | learned |
| C6 / C3 | – / yes | – / yes | the four statistics behind that state | learned |
| A0 | – | – | nothing | fixed |
| P1 | plain GRU, no attention | | nothing | fixed |
| A0pv / P1pv | as A0 / P1, weather history set to zero | | | |
| **A6l5** | – | – | probabilities and the mean power of the last five minutes | learned |
| A3l5 | yes | yes | the same at the output; the attentions see the probabilities only | learned |

**A weather state relative to a clear sky** (K and C, added on 24 December). Each of the twelve five-minute GHI values of the last hour is first divided by the clear-sky GHI of the same five minutes (the model of the clear-sky persistence; the ratio is limited to 2). The same four statistics and the same kind of mixture follow. This takes the height of the sun out of the state as far as the clear-sky model describes it; what is left of it was not measured. If the clear-sky GHI of any of the twelve is below 50 W/m², there is no state: the three probabilities are one third each and the statistics are set to their mean. K uses the probabilities, C the four standardised statistics themselves.

**Other networks**, with the same inputs, width 32 and one hidden layer at the read-out: LSTM; CNN-GRU (one causal convolution over five steps, then a GRU); TCN (six causal blocks, dilation 1 to 32); Transformer (one encoder layer, four heads); PatchTST (patches of 16 steps, stride 8, one layer, each variable on its own); DLinear (trend and remainder by a 25-step mean, one linear map each).

## 4. Training of the networks

AdamW, learning rate 0.001, weight decay 0.0001, batches of 256, gradient norm limited to 1. The loss is the mean absolute error of the four lead times over all hours, on power divided by 5.25 kW. After every epoch the daytime error of the validation year is computed; the best epoch is kept, and training stops after five epochs without improvement. The first limit of 40 epochs stopped about a quarter of the fits while they were still improving, so these were trained again with a limit of 120. No fit reached that limit. The comparison of the variants uses twenty random seeds per variant and test year. Its main contrast, A3 against A6, was repeated with twice the width (64 units, 22,397 and 22,301 parameters), again with twenty seeds. The K and C variants were trained with twenty seeds each and the limit of 120 epochs.

## 5. Online recalibration

For a target at clock time *c* on day *D*, take the errors (measured minus forecast) at the same clock time on the last *K* days before *D*. Their median, times a share *s*, is added to the forecast. *K* (7, 14 or 28 days) and *s* (0, 0.25, 0.5, 0.75 or 1) are chosen on the validation year for each model and lead time. The newest error used is that of the target 24 hours earlier. When the forecast is made, that measurement is 23 hours old for a lead time of 60 minutes and 23 hours 45 minutes for 15 minutes. Only errors of the same calendar year are used, so the correction starts from zero every January.

## 6. The combined system ([figure](../figures/system_diagram.png))

1. Boosted trees with 24 hours of power and the latest five minutes (HF1), recalibrated.
2. The mean of five A6l5 networks (seeds 11 to 55), recalibrated.
3. Their weighted mean. The weight, in steps of 0.05, is chosen on the validation year for each lead time.

The trees are fitted once, with seed 11. Fits with four other seeds change the error of the system by less than 0.1 W (finding 2).

*Simple version without weather data*: HF1 and one plain GRU that sees only power, equal weights, *K* = 14, *s* = 0.5.

## 7. Prediction intervals

**Around an existing forecast** (split conformal prediction). The errors of the validation year are sorted. For a 90% interval, the 5% and 95% points, with the finite-sample correction (*n* + 1), are added to the forecast. This is done

- for all cases together (*one width*),
- by forecast level: thirds of the validation forecasts,
- by forecast level and weather state: three states and night or low sun.

A group with fewer than 200 validation cases uses all cases. This concerns 0.3% of the test cases with states from GHI and 0.5% with states from power, and at most 1.2% in one year ([table](../tables/small_groups.csv)). The weather state comes either from GHI, as in section 3, or from the array's own power: the same four statistics and the same mixture, applied to the last twelve five-minute power values when their mean is at least 5% of the rating.

The mixture is fitted on the five training years of each evaluation, so its three components have no fixed numbers, and a forecast gets the state of the hour before it is made. In the research code the components are named by the statistics of their cases in the validation year: the component with the least irradiance is *overcast*, and of the other two the one with the larger spread is *variable cloud*. The package `pvnow` applies the same rule to the centres of the fitted components. The two rules give the same names in all 16 evaluations (Array 13: 2015 to 2023; Array 19: 2017 to 2023), for the mixture from irradiance and for the one from power ([table](../tables/weather_state_names_by_two_rules.csv)). Margins are set and applied with the same mixture, so the names matter only where results are shown by state. Coverage by state is always shown by the state from GHI, also for intervals whose margins were set by the state from power. The states are groups of similar statistics, not observed cloud types; no cloud observations were available to check them against.

**Quantile trees.** The boosted trees of section 3 with the quantile loss at 5, 10, 50, 90 and 95% (learning rate 0.1, up to 2,000 trees, a limit that was reached in 2019). For each validation case, take how far the power lies outside the interval, negative if inside. The 90% point of these distances widens or narrows both ends, once for all cases or once per weather state (conformalised quantile regression). *With last-hour irradiance* adds the four GHI statistics to the inputs. The correction can be negative, which narrows the interval: 12 of the 112 corrections made once for all cases are negative (the largest by 6 W), and 102 of the 448 made per weather state (the largest by 15 W). A narrowed interval can end with its lower end above its upper end. As trained this never happened; after the correction it happened in at most 26 of about 183,000 cases per array and period ([table](../tables/quantile_tree_corrections.csv)). The upper end is then set to the lower end, here and in the published code, so the interval has no width at that point and is scored like any other. The lower end is never below zero.

**One year, several roles.** The validation year stops the training, sets *K*, *s* and the blending weight, and calibrates the intervals. The guarantee of split conformal prediction assumes calibration cases that played no part in building the forecast and that can be exchanged with the test cases. A time series gives neither, so 90% is a target here, not a guarantee. Three checks were made afterwards (finding 4).

1. *The validation year split by weeks*, 2017–2019 only. The weeks are counted from the first day of the validation year. *K*, *s* and the weights are chosen on the even weeks, and the margins, with the limits of the three forecast levels, are taken from the odd weeks; then the other way round. The trained models, with their number of trees and of epochs, the mixture behind the weather states and the names of its states are not redone: they come from the whole validation year or from the training years. The coverage changes by less than 0.1 point ([table](../tables/calibration_with_split_validation_year.csv)). This is a partial check. It covers the reuse between the settings of the correction and the margins, and nothing else.
2. *Calibration on last year's test errors*, 2017–2022. The margins are taken from the errors that the system of the year before made on its own test year. These are the same moments as the validation cases, forecast by models that were trained and set up without that year. The coverage changes by −0.4 to +0.9 points in single years; in 2020–2022 it rises from 87.5 to 88.2% on Array 13 and from 88.1 to 88.3% on Array 19 ([table](../tables/calibration_on_last_years_test_errors.csv)). For 2017 on Array 19 there is no system of the year before.
3. *Rolling calibration.* With the errors of the last 365 days instead of the validation year, updated every day and using only days that ended before the day of the forecast, the range of the yearly coverage narrows: 88.2 to 92.9% instead of 85.5 to 94.2% on Array 13, and 88.5 to 91.1% instead of 86.6 to 92.6% on Array 19. In 10 of the 12 array-years the coverage ends closer to 90%; Array 13 in 2022 moves away from it (89.9 to 89.7%) and Array 19 in 2018 stays at 90.7% ([table](../tables/coverage_with_rolling_calibration_and_without_stops.csv)).

**Interval score** of a 90% interval: width + 20 × (distance by which the power misses it). Lower is better.

**Promised power.** The one-sided 5% lower bound, set in the same ways. Cost: power left unpromised + 19 × power missing, which is 20 times the 5% quantile loss.

## 8. Statistics

- **Intervals for differences** come from a bootstrap: seven-day blocks of dates are drawn with replacement within each test year, the same blocks for all models. The blocks are counted from the first day of the test year that has a forecast, and the last one can be shorter. Where a model has several seeds, these are drawn too, separately for each model, and the mean error of the drawn fits takes the place of the mean error of all its fits (`difference` in `pvnow/scores.py`).
- **Single fits and averaged fits.** The error of a *single fit* of a network is the mean of the errors of its fits (five, ten or twenty, as stated). *Five fits averaged* means that the forecasts are averaged first and the error is taken afterwards; intervals for such a system treat its five fits as given. The trees of the combined system are one fit; their seed changes the error by 0.1 W (finding 2).
- **What the intervals describe.** Test years count equally. The intervals describe these test years and these fitted models; they are not intervals for other years, and two arrays in three years are not six independent trials.
- **How firm the eleven final tests are** was checked afterwards in three ways: with one year left out, with longer and shorter blocks and with more draws. Eight of the ten confirmed tests keep their verdict every time and two do not; the details are at the end of this section.
- **Dependence between days.** For comparisons between similar models the daily differences in error are weakly correlated: 0.06 to 0.20 from one day to the next and below 0.1 beyond a week. For the combined system against the proposed network the correlation is 0.50 at one day and still 0.24 at 28 days; blocks of 28 days widen that interval from [−31.0, −25.0] to [−33.0, −23.4] W ([table](../tables/block_length_and_dm_test.csv), [table](../tables/autocorrelation_of_daily_differences.csv)).
- **Families of tests** each share an error rate of 5% (Bonferroni); two batches of two comparisons were made at 95% without sharing and are marked in the table below. Tests of point forecasts compare the daytime MAE averaged over 15, 30 and 60 minutes; tests of intervals compare the 90% interval score averaged over the four lead times. A difference is the first model minus the second, over the test years named with the result. A family is the group of tests that was written down together before one batch of runs; the level is given with each result. The error rate is shared inside a family, not across them: about fifty such tests were made in all, so a result at the very edge of its interval can be chance. Nothing here controls one error rate for the whole project. Two results sit at such an edge and should be read as open: the small gain from weather history in the trees (−1.0 W [−1.9, −0.1]) and in the dual-attention GRU after recalibration (−2.7 W [−5.1, −0.1]).

| Family, in the order in which they were written down | Tests | Level of each interval |
|---|---|---|
| First opening of the final years, Array 13: newest reading, weather history | 2 | 95% (not shared) |
| Where the weather state enters: each attention, both, their interaction | 4 | 98.75% |
| What describes the weather at the read-out | 6 | 99.17% |
| Time code and the two attention routes, all main effects and interactions | 7 | 99.29% |
| Weather history in the networks | 2 | 97.5% |
| Array 19: why weather history turned harmful | 1 | 95% |
| Array 19: newest reading, weather state in the attention, trees and networks blended | 3 | 98.33% |
| Array 19: interval width by weather state, state from power | 2 | 95% (not shared) |
| Array 19: online recalibration of the trees, networks added | 2 | 97.5% |
| Array 19: weather state in the attention after recalibration | 1 | 97.5% |
| Array 19: quantile trees (three tests), refit | 4 | 98.75% |
| Twice the width, as trained and recalibrated | 2 | 97.5% |
| Second opening of the final years, both arrays | 11 | 99.55% |
| Weather state relative to a clear sky | 4 | 98.75% |

- **No practical difference** means that the whole interval lies inside ±1% of the reference error. The reference is the mean MAE of the dual-attention network without the weather state in its attentions (A6) over the three test years: 187.05 W on Array 13 with the planned 40 epochs, which gives ±1.87 W, and on Array 19 ±1.47 W as trained and ±1.43 W after recalibration. The margin was fixed before the runs. It is a convention and is not derived from a cost. For the comparison of the networks that get the newest reading (finding 3), which was not planned, no band had been fixed; it is read against this band and against 1% of the error of those networks themselves, with the same result. With a band of ±0.5% only the two attention effects after recalibration would still count as no practical difference; with ±2% all ten main comparisons would ([table](../tables/width_of_the_band.csv)). For scale: the steps that did matter here each changed the error by 3% or more, and twenty fits of one network differ among themselves by 3.5 to 5.9 W (standard deviation) as trained and by about 2 W after recalibration. An interval that contains zero but leaves the band is reported as undecided, never as "no difference".
- **Block length.** Blocks of 1, 14 and 28 days instead of seven change the verdict of none of the 20 main comparisons of the development years ([table](../tables/block_length_and_dm_test.csv)). The eleven final tests are a different matter; see above.
- **Diebold–Mariano test** on daily mean losses (Newey–West variance, seven lags) as a cross-check. It agrees for the trees and the combined system. For A3 against A6 it reports a clear difference of 1 W (statistic 6.5). A likely reason is that it treats the twenty trained networks as given, where another twenty would give another difference; that is why the seeds are drawn too in the main analysis. This reason was not isolated: the two procedures also weight the days differently and estimate the variance differently.
- **Order of work.** Hypotheses, decision rules and expected sizes were written down with a time stamp before each batch of runs. Results that contradict them are reported as such. Analyses made after a result was known are marked as such and belong to no family of tests. These records are the author's own files and were not registered with a third party. For the second opening of the final years the protocol was saved on 23 December 2026 at 11:59 UTC and the code was frozen at 14:58 UTC, before these years were scored; the public repository was created later that day, so the order cannot be verified from outside. SHA-256 of the protocol file: `d078f49dab22fb85d2eb6276df71c6560db3a6b35b96c043e32ef30f60dd8e2b`; of the record of the freeze: `88df11e5453883adbb888ba8c72e610059287ea4d9a2927e018cc2b6e8a4f68e`.

### How firm the eleven final tests are

The verdicts stand as the protocol defines them: three years, blocks of seven days, 10,000 draws, a 99.55% interval whose upper end must lie below the limit. Three checks were made afterwards. The verdicts of the protocol are kept. Some of these checks give other verdicts, and they show which verdicts depend on the set-up.

*One year left out* ([table](../tables/final_tests_one_year_left_out.csv)). Each test was computed again on two of the three years, with its own 99.55% interval and the same rule; for the two tests that allow 2%, the limit was taken from the same two years. Of the 33 results, 31 give the verdict of all three years: 29 confirmed and 2 not confirmed. In all, 30 of the 33 are confirmed. A year is left out of the scoring only; the models of later years that were trained or validated on it stay as they are. The two results that differ are on Array 19. Without 2022 the gain from adding the networks is −1.8 W [−3.3, +0.5] and is not confirmed. Without 2021, the year of the nine-day stop, the gain from the last-hour irradiance in the quantile trees is −61 W [−77, −46] and would be confirmed. The estimates keep their sign in 32 of the 33; the state from power on Array 13 is +1.3 W [−16.1, 18.7] without 2022, against a limit of +25 W. Two years give wider intervals than three, so a lost verdict need not mean another effect.

*Longer and shorter blocks* ([table](../tables/final_tests_block_length.csv)). With blocks of 14 days all eleven verdicts stay. With blocks of 28 days the recalibration of the trees on Array 13 is no longer confirmed: −2.5 W [−5.4, +0.01], against [−4.2, −0.8] with seven days. Its interval grows with the block, to 0.6, 1.3 and 1.6 times the seven-day width for 1, 14 and 28 days, as it does when errors stay related over weeks. The networks added on Array 19 stay confirmed with 28 days, with the upper end at −0.09 W. Both ends lie too close to zero to be settled by 10,000 draws and one way of cutting the year into blocks. With 100,000 draws, another seed and the blocks begun 0, 7, 14 or 21 days earlier, the upper end of the first is +0.02, +0.06, +0.17 and −0.08 W, so it is confirmed in one of the four runs; that of the second is −0.17, −0.22, −1.11 and −0.42 W, confirmed in all four. The other nine tests give the same verdict in all four runs ([table](../tables/final_tests_blocks_of_28_days.csv)). The intervals of the other nine tests are 0.98 to 1.31 times as wide with 28 days as with seven. With blocks of one day the eleventh test would be confirmed, but such blocks ignore that neighbouring days are alike. Blocks of 28 days leave about 13 blocks a year, so these intervals are rough themselves.

*More draws* ([table](../tables/final_tests_by_year.csv)). The tests used 10,000 draws, which leaves 23 draws beyond each end of a 99.55% interval. With 100,000 draws and another random seed, and blocks of seven days as in the protocol, no end moves by more than 2.6 W, or 6.3% of the half-width of its interval, and every upper end stays on the same side of its limit.

So eight of the ten confirmed tests keep their verdict in all of these checks. The recalibration of the trees on Array 13 and the networks added on Array 19 do not; they are supported, not firm. Weighting the years by their number of cases instead of equally moves no estimate by more than 1 W.

## 9. Probes without training

- **Attention.** In trained networks the attention weights are replaced: feature weights by equal ones; temporal weights by equal ones, by the last step only, by the mean over lead times, or by a fixed random reordering of the steps.
- **Swapped weather state.** In trained networks (ten per variant, every twelfth daytime case of 2017–2019) the state that enters one attention is replaced by *certainly clear*, *certainly overcast* or *certainly variable*. The read-out keeps the real state. For the time weights the variable weights and the GRU states are held fixed, so only the route under test can act.
- **Moments near a stop.** A case is left out when the array delivered less than 5% of what the irradiance (at least 500 W/m²) allows at any time from one hour before the forecast to its target. Only the scoring changes.
- **Simulated sensor faults.** GHI 10% too high or too low; noise of 5 or 10% of each variable's standard deviation; 10 or 30% of the weather readings missing (last value held); weather frozen for the last 1 or 6 hours; weather reading zero for the last 1, 6 or 24 hours. Power stays correct.
- **Real fault.** The logger outage from 17 June to 5 July 2016. The cleaning rules remove the zeros the logger wrote, and the normal evaluation has no cases there. For this probe the weather is set to zero in every five-minute record of the outage that has power but no complete weather reading: 5,081 records. In 5,076 of them the logger had written three zeros. The other five, from 13:00 to 13:25 on 5 July, hold a temperature of −40 °C, which the cleaning rules also remove; they are set to zero like the rest. So the probe is "the weather reads zero through the whole outage", not a replay of the file as it was written. The fifteen-minute means and the last-hour statistics are computed again, and the trained models forecast every moment with 24 complete hours of power. With a mean irradiance of zero the weather state is the one of the night. Daytime is defined by the clear-sky irradiance of the target (at least 50 W/m²), because no measured irradiance exists. That gives 1,694 forecasts, 681 of them with a daytime target 15 minutes ahead ([table](../tables/logger_failure_2016_by_day.csv)). Three of them, made at 13:00, 13:15 and 13:30 on 5 July, read one of the five other records; two tables give every [error](../tables/logger_failure_2016_inputs_checked.csv) and every [difference](../tables/logger_failure_2016_inputs_checked_differences.csv) with and without these three. The reference is the same models on the 16 days before and after. In the package this is `python -m pvnow outage`; the package fits each kind of tree once (seed 11). In the tables the error of a model is the mean over its fits: three of each kind of tree (seeds 11, 22 and 33) and five of each network. [This table](../tables/logger_failure_2016_trees_by_fit.csv) gives the trees fit by fit. For the intervals whole days are drawn with replacement; the fits are not drawn. [This table](../tables/logger_failure_2016_by_day.csv) gives the forecasts and the daytime targets of every lead time for each day. This is one outage, so nothing here says how another one would differ.
- **Contributions of inputs** to the forecasts of the trees: TreeSHAP, one in sixteen daytime cases.
