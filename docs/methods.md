# Methods

The package `pvnow` contains the data preparation, the combined system, the quantile trees, the network with its two switches and the probe of the logger outage. The other variants and the side studies below were run with research code that is not part of this repository.

## 1. Data

- **Source.** DKA Solar Centre, Alice Springs, Australia. Array 13 (Trina mono-Si, 5.25 kWp) and Array 19 (Sungrid mono-Si, 5.04 kWp). Both share one weather station. [This table](../tables/data_by_year.csv) describes the years 2011–2019.
- **Variables.** Five-minute means of active power, global horizontal irradiance (GHI), air temperature and relative humidity. Array 19 was installed on 15 March 2010 and its record shows zero power until 18 April; power before 19 April 2010 is treated as missing, so that "not yet running" is not learned as "no output". This touches only the 2016 evaluation on Array 19, which trains on 2010–2014.
- **Time stamps.** Each record has one time stamp, in local time (UTC+9:30, no daylight saving). It is read here as the end of the five minutes. This reading cannot let a forecast see the future: the inputs are the records stamped up to the moment of the forecast and the targets are the records stamped after it, so no record is on both sides. If the stamp marked the start of the five minutes, every forecast would simply be made five minutes later by the clock. The stamps are not exact either. On 416 clear days of 2011–2019 the measured irradiance follows the sun as end-of-interval stamps predict in 2011, 2012 and 2017. In the years between, and again by 2019, it lags by up to five minutes, as if the logger's clock ran slow and was set again; a sensor that is not level would look similar ([table](../tables/time_stamps_against_the_sun.csv)). Every result assumes that a reading can be used as soon as its five minutes have ended; finding 2 shows what a delay costs.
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

## 2. Task and evaluation

- **Forecast.** At the end of every quarter of an hour, the mean power of the next four quarters of an hour (15, 30, 45 and 60 minutes ahead). Only measurements up to that moment are used, no weather forecast.
- **Cases.** A forecast can be issued when the past 24 hours are complete in all four variables. It is scored when all four targets were measured as well, so that every lead time is scored on the same forecasts: about 34,000 per year. This second condition is known only afterwards. It removes at most 0.2% of the forecasts that could be issued in a year of 2017–2022, and 0.5% in 2023 ([table](../tables/cases_by_year.csv)). All models are scored on the same cases. A model that reads only power could forecast in a few more; [table](../tables/coverage_and_fallback.csv) counts them.
- **Rolling evaluation.** For test year *y*, models are trained on the years *y*−6 to *y*−2 and every choice is made on year *y*−1. The measurements of year *y* are used in two ways only: as targets for scoring and, once they are a day old, in the online recalibration (section 5), which never uses a value that had not yet been measured when the forecast is made. Within a test year the fitted models and all settings stay fixed. From one test year to the next everything is fitted again, so the measurements of 2020 are test data in one evaluation, validation data in the evaluation of 2021 and training data in that of 2022. This is a rolling backtest of one fixed procedure, not one frozen model tested on three years. Development years: 2017–2019, later also 2015 and 2016. Final years: 2020–2022, kept back until the tests on them had been written down; 2023 is reported separately because a third of the year is missing. The rule, written before the years were opened, was that a year with fewer than 17,500 scored forecasts, day and night together, leaves the main analysis. Every year from 2017 to 2022 has 31,700 to 34,700; 2023 has about 23,200 and stays apart because the protocol named it so ([table](../tables/cases_by_year.csv)).
- **Main measure.** Mean absolute error over daytime targets (measured GHI of the target interval at least 50 W/m²), averaged over 15, 30 and 60 minutes. Interval scores and coverages are averaged over all four lead times. Both conventions were fixed before the final tests. Test years count equally. Also reported: RMSE, bias, percent of rating, skill against clear-sky persistence, and four other definitions of daytime. *Skill* is 1 − MAE of the model / MAE of clear-sky persistence, computed for each test year and lead time and then averaged; it is not computed from the averaged errors.
- **Daytime is known only afterwards.** The measured GHI of the target decides what is scored, not when a forecast is made: point forecasts are made for every case, day and night. The margins of the intervals are computed from the daytime errors of the validation year, and the intervals are scored on daytime targets. A system in use would need a rule that is known beforehand, such as the height of the sun; none was tested.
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

**A weather state without the height of the sun** (K and C, added on 24 December). Each of the twelve five-minute GHI values of the last hour is first divided by the clear-sky GHI of the same five minutes (the model of the clear-sky persistence; the ratio is limited to 2). The same four statistics and the same kind of mixture follow. If the clear-sky GHI of any of the twelve is below 50 W/m², there is no state: the three probabilities are one third each and the statistics are set to their mean. K uses the probabilities, C the four standardised statistics themselves.

**Other networks**, with the same inputs, width 32 and one hidden layer at the read-out: LSTM; CNN-GRU (one causal convolution over five steps, then a GRU); TCN (six causal blocks, dilation 1 to 32); Transformer (one encoder layer, four heads); PatchTST (patches of 16 steps, stride 8, one layer, each variable on its own); DLinear (trend and remainder by a 25-step mean, one linear map each).

## 4. Training of the networks

AdamW, learning rate 0.001, weight decay 0.0001, batches of 256, gradient norm limited to 1. The loss is the mean absolute error of the four lead times over all hours, on power divided by 5.25 kW. After every epoch the daytime error of the validation year is computed; the best epoch is kept, and training stops after five epochs without improvement. The first limit of 40 epochs stopped about a quarter of the fits while they were still improving, so these were trained again with a limit of 120. No fit reached that limit. The comparison of the variants uses twenty random seeds per variant and test year. Its main contrast, A3 against A6, was repeated with twice the width (64 units, 22,397 and 22,301 parameters), again with twenty seeds. The K and C variants were trained with twenty seeds each and the limit of 120 epochs.

## 5. Online recalibration

For a target at clock time *c* on day *D*, take the errors (measured minus forecast) at the same clock time on the last *K* days before *D*. Their median, times a share *s*, is added to the forecast. *K* (7, 14 or 28 days) and *s* (0, 0.25, 0.5, 0.75 or 1) are chosen on the validation year for each model and lead time. The newest error is always 24 hours older than the target, and only errors of the same calendar year are used, so the correction starts from zero every January.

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

The mixture is fitted again for every test year, so its three components have no fixed numbers. They are named by the statistics of their cases: the component with the least irradiance is *overcast*, and of the other two the one with the larger spread is *variable cloud*. Margins are set and applied with the same mixture, so the names matter only where results are shown by state. Coverage by state is always shown by the state from GHI, also for intervals whose margins were set by the state from power. The states are groups of similar statistics, not observed cloud types; no cloud observations were available to check them against.

**Quantile trees.** The boosted trees of section 3 with the quantile loss at 5, 10, 50, 90 and 95% (learning rate 0.1, up to 2,000 trees, a limit that was reached in 2019). For each validation case, take how far the power lies outside the interval, negative if inside. The 90% point of these distances widens or narrows both ends, once for all cases or once per weather state (conformalised quantile regression). *With last-hour irradiance* adds the four GHI statistics to the inputs. The correction can be negative, which narrows the interval: 12 of the 112 corrections made once for all cases are negative (the largest by 6 W), and 102 of the 448 made per weather state (the largest by 15 W). A narrowed interval can end with its lower end above its upper end. As trained this never happened; after the correction it happened in at most 26 of about 183,000 cases per array and period ([table](../tables/quantile_tree_corrections.csv)). The scores here count such an interval as it is. The published code sets its upper end to its lower end, which changes a score by less than 0.1 W.

**One year, several roles.** The validation year stops the training, sets *K*, *s* and the blending weight, and calibrates the intervals. The guarantee of split conformal prediction assumes calibration cases that played no part in building the forecast and that can be exchanged with the test cases. A time series gives neither, so 90% is a target here, not a guarantee. Two checks (finding 4, [table](../tables/interval_coverage_by_year.csv)): with the validation year split by weeks, one half for the settings and the other for the calibration, the coverage changes by less than 0.1 point; with the residuals of the last 365 days instead of the validation year, updated every day and using only days that ended before the day of the forecast, the yearly coverage stays closer to 90%.

**Interval score** of a 90% interval: width + 20 × (distance by which the power misses it). Lower is better.

**Promised power.** The one-sided 5% lower bound, set in the same ways. Cost: power left unpromised + 19 × power missing, which is 20 times the 5% quantile loss.

## 8. Statistics

- **Intervals for differences** come from a bootstrap: seven-day blocks of dates are drawn with replacement within each test year, the same blocks for all models. The blocks are counted from the first day of the test year that has a forecast, and the last one can be shorter. Where a model has several seeds, these are drawn too, each model's own (`difference` in `pvnow/scores.py`).
- **Single fits and averaged fits.** The error of a *single fit* of a network is the mean of the errors of its fits (five, ten or twenty, as stated). *Five fits averaged* means that the forecasts are averaged first and the error is taken afterwards; intervals for such a system treat its five fits as given. The trees of the combined system are one fit; their seed changes the error by 0.1 W (finding 2).
- **What the intervals describe.** Test years count equally. The intervals describe these test years and these fitted models; they are not intervals for other years, and two arrays in three years are not six independent trials. Two checks on the eleven final tests ([table](../tables/final_tests_by_year.csv)): with any one year left out, or with the years weighted by their number of cases, every estimate keeps its sign except one, the state from power on Array 13, which is +1.3 W without 2022 against a limit of +26 W. The tests used 10,000 draws, which leaves 23 draws beyond each end of a 99.55% interval. With 100,000 draws and another random seed no end moves by more than 7% of the half-width of its interval, and no verdict changes.
- **Dependence between days.** For comparisons between similar models the daily differences in error are weakly correlated: 0.06 to 0.20 from one day to the next and below 0.1 beyond a week. For the combined system against the proposed network the correlation is 0.50 at one day and still 0.24 at 28 days; blocks of 28 days widen that interval from [−31.0, −25.0] to [−33.0, −23.4] W ([table](../tables/block_length_and_dm_test.csv), [table](../tables/autocorrelation_of_daily_differences.csv)).
- **Families of tests** share an error rate of 5% (Bonferroni). A family is the group of tests that was written down together before one batch of runs; the level is given with each result. The error rate is shared inside a family, not across them: about fifty such tests were made in all, so a result at the very edge of its interval can be chance. Two results sit at such an edge and should be read as open: the small gain from weather history in the trees (−1.0 W [−1.9, −0.1]) and in the dual-attention GRU after recalibration (−2.7 W [−5.1, −0.1]).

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
- **No practical difference** means that the whole interval lies inside ±1% of the reference error. The reference is the mean MAE of the dual-attention network without the weather state in its attentions (A6) over the three test years: 187.05 W on Array 13 with the planned 40 epochs, which gives ±1.87 W, and on Array 19 ±1.47 W as trained and ±1.43 W after recalibration. The margin was fixed before the runs. It is a convention and is not derived from a cost. With a band of ±0.5% only the two attention effects after recalibration would still count as no practical difference; with ±2% all ten main comparisons would ([table](../tables/width_of_the_band.csv)). For scale: the steps that did matter here each changed the error by 3% or more, and twenty fits of one network differ among themselves by 3.5 to 5.9 W (standard deviation) as trained and by about 2 W after recalibration. An interval that contains zero but leaves the band is reported as undecided, never as "no difference".
- **Block length.** Blocks of 1, 14 and 28 days instead of seven change the verdict of none of the 20 main comparisons ([table](../tables/block_length_and_dm_test.csv)).
- **Diebold–Mariano test** on daily mean losses (Newey–West variance, seven lags) as a cross-check. It agrees for the trees and the combined system. For A3 against A6 it reports a clear difference of 1 W (statistic 6.5), because it treats the twenty trained networks as given. Another twenty would give another difference. That is why the seeds are drawn too.
- **Order of work.** Hypotheses, decision rules and expected sizes were written down with a time stamp before each batch of runs. Results that contradict them are reported as such. Analyses made after a result was known are marked as such and belong to no family of tests. These records are the author's own files and were not registered with a third party. For the second opening of the final years the protocol was saved on 23 December 2026 at 11:59 UTC and the code was frozen at 14:58 UTC, before these years were scored; the public repository was created later that day, so the order cannot be verified from outside. SHA-256 of the protocol file: `d078f49dab22fb85d2eb6276df71c6560db3a6b35b96c043e32ef30f60dd8e2b`; of the record of the freeze: `88df11e5453883adbb888ba8c72e610059287ea4d9a2927e018cc2b6e8a4f68e`.

## 9. Probes without training

- **Attention.** In trained networks the attention weights are replaced: feature weights by equal ones; temporal weights by equal ones, by the last step only, by the mean over lead times, or by a fixed random reordering of the steps.
- **Swapped weather state.** In trained networks (ten per variant, every twelfth daytime case of 2017–2019) the state that enters one attention is replaced by *certainly clear*, *certainly overcast* or *certainly variable*. The read-out keeps the real state. For the time weights the variable weights and the GRU states are held fixed, so only the route under test can act.
- **Moments near a stop.** A case is left out when the array delivered less than 5% of what the irradiance (at least 500 W/m²) allows at any time from one hour before the forecast to its target. Only the scoring changes.
- **Simulated sensor faults.** GHI 10% too high or too low; noise of 5 or 10% of each variable's standard deviation; 10 or 30% of the weather readings missing (last value held); weather frozen for the last 1 or 6 hours; weather reading zero for the last 1, 6 or 24 hours. Power stays correct.
- **Real fault.** The logger outage from 17 June to 5 July 2016. The cleaning rules remove the zeros the logger wrote, and the normal evaluation has no cases there. For this probe the zeros are put back into the five-minute weather data of the outage, the fifteen-minute means and the last-hour statistics are computed again, and the trained models forecast every moment with 24 complete hours of power. With a mean irradiance of zero the weather state is the one of the night. Daytime is defined by the clear-sky irradiance of the target (at least 50 W/m²), because no measured irradiance exists. That gives 1,694 forecasts, 681 of them with a daytime target 15 minutes ahead ([table](../tables/logger_failure_2016_by_day.csv)). The reference is the same models on the 16 days before and after. In the package this is `python -m pvnow outage`. For the intervals whole days are drawn with replacement; the fits are not drawn.
- **Contributions of inputs** to the forecasts of the trees: TreeSHAP, one in sixteen daytime cases.
