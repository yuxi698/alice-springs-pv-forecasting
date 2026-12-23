# Methods

The package `pvnow` contains the data preparation, the combined system, the quantile trees and the network with its two switches. The other variants and the side studies below were run with research code that is not part of this repository.

## 1. Data

- **Source.** DKA Solar Centre, Alice Springs, Australia. Array 13 (Trina mono-Si, 5.25 kWp) and Array 19 (Sungrid mono-Si, 5.04 kWp). Both share one weather station. [This table](../tables/data_by_year.csv) describes the years 2011–2019.
- **Variables.** Five-minute means of active power, global horizontal irradiance (GHI), air temperature and relative humidity. The time label is the end of the interval, in local time (UTC+9:30, no daylight saving).
- **Cleaning**, the same fixed rules for every array, year and model:

| Rule | Limits or action |
|---|---|
| Out of range, set to missing | power below −0.05 or above 6.6 kW; GHI below −20 or above 1,800 W/m²; temperature below −15 or above 60 °C; humidity below 0 or above 105% |
| Small negative power or GHI | set to zero |
| Humidity of 100 to 105% | set to 100% |
| All three weather readings exactly zero | weather set to missing (logger fault); power is kept |
| Very low power in full sun | flagged, not removed, because it can be a real outage |

- **No gaps are filled**, neither in inputs nor in targets.
- **Fifteen-minute means** need all three five-minute values.
- **Weather in the last hour.** Four statistics of the last twelve five-minute GHI values: mean, standard deviation, mean absolute change, range.

## 2. Task and evaluation

- **Forecast.** At the end of every quarter of an hour, the mean power of the next four quarters of an hour (15, 30, 45 and 60 minutes ahead). Only measurements up to that moment are used, no weather forecast.
- **Cases.** A forecast is made when the past 24 hours are complete in all four variables and the four targets exist: about 34,000 per year. All models are scored on the same cases.
- **Rolling evaluation.** For test year *y*, models are trained on the years *y*−6 to *y*−2, every choice is made on year *y*−1, and year *y* is only used for scoring. Development years: 2017–2019, later also 2015 and 2016. Final years: 2020–2022, kept back until the tests on them had been written down; 2023 is reported separately because a third of the year is missing.
- **Main measure.** Mean absolute error over daytime targets (measured GHI of the target interval at least 50 W/m²), averaged over 15, 30 and 60 minutes. Test years count equally. Also reported: RMSE, bias, percent of rating, skill against clear-sky persistence, and four other definitions of daytime.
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

1. *Weather state.* A Gaussian mixture with three components is fitted to the four last-hour statistics of the training years (hours with a mean GHI of at least 50 W/m²). At each forecast it gives three probabilities. At night all three are one third.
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
| A0 | – | – | nothing | fixed |
| P1 | plain GRU, no attention | | nothing | fixed |
| A0pv / P1pv | as A0 / P1, weather history set to zero | | | |
| **A6l5** | – | – | probabilities and the mean power of the last five minutes | learned |

**Other networks**, with the same inputs, width 32 and one hidden layer at the read-out: LSTM; CNN-GRU (one causal convolution over five steps, then a GRU); TCN (six causal blocks, dilation 1 to 32); Transformer (one encoder layer, four heads); PatchTST (patches of 16 steps, stride 8, one layer, each variable on its own); DLinear (trend and remainder by a 25-step mean, one linear map each).

## 4. Training of the networks

AdamW, learning rate 0.001, weight decay 0.0001, batches of 256, gradient norm limited to 1. The loss is the mean absolute error of the four lead times over all hours, on power divided by 5.25 kW. After every epoch the daytime error of the validation year is computed; the best epoch is kept, and training stops after five epochs without improvement. The first limit of 40 epochs stopped about a quarter of the fits while they were still improving, so these were trained again with a limit of 120. No fit reached that limit. The comparison of the variants uses twenty random seeds per variant and test year. Its main contrast, A3 against A6, was repeated with twice the width (64 units, 22,397 and 22,301 parameters), again with twenty seeds.

## 5. Online recalibration

For a target at clock time *c* on day *D*, take the errors (measured minus forecast) at the same clock time on the last *K* days before *D*. Their median, times a share *s*, is added to the forecast. *K* (7, 14 or 28 days) and *s* (0, 0.25, 0.5, 0.75 or 1) are chosen on the validation year for each model and lead time. The newest error is always 24 hours older than the target, and only errors of the same calendar year are used, so the correction starts from zero every January.

## 6. The combined system ([figure](../figures/system_diagram.png))

1. Boosted trees with 24 hours of power and the latest five minutes (HF1), recalibrated.
2. The mean of five A6l5 networks (seeds 11 to 55), recalibrated.
3. Their weighted mean. The weight, in steps of 0.05, is chosen on the validation year for each lead time.

*Simple version without weather data*: HF1 and one plain GRU that sees only power, equal weights, *K* = 14, *s* = 0.5.

## 7. Prediction intervals

**Around an existing forecast** (split conformal prediction). The errors of the validation year are sorted. For a 90% interval, the 5% and 95% points, with the finite-sample correction (*n* + 1), are added to the forecast. This is done

- for all cases together (*one width*),
- by forecast level: thirds of the validation forecasts,
- by forecast level and weather state: three states and night or low sun.

A group with fewer than 200 validation cases uses all cases. The weather state comes either from GHI, as in section 3, or from the array's own power: the same four statistics and the same mixture, applied to the last twelve five-minute power values when their mean is at least 5% of the rating.

**Quantile trees.** The boosted trees of section 3 with the quantile loss at 5, 10, 50, 90 and 95% (learning rate 0.1, up to 2,000 trees, a limit that was reached in 2019). For each validation case, take how far the power lies outside the interval, negative if inside. The 90% point of these distances widens or narrows both ends, once for all cases or once per weather state (conformalised quantile regression). *With last-hour irradiance* adds the four GHI statistics to the inputs.

**Interval score** of a 90% interval: width + 20 × (distance by which the power misses it). Lower is better.

**Promised power.** The one-sided 5% lower bound, set in the same ways. Cost: power left unpromised + 19 × power missing, which is 20 times the 5% quantile loss.

## 8. Statistics

- **Intervals for differences** come from a bootstrap: seven-day blocks of dates are drawn with replacement within each test year, the same blocks for all models. Where a model has several seeds, these are drawn too.
- **Families of tests** share an error rate of 5% (Bonferroni). The level is given with each result, for example 99.29% for seven tests.
- **No practical difference** means that the whole interval lies inside ±1% of the reference error (±1.87 W on Array 13). The margin was fixed before the runs.
- **Order of work.** Hypotheses, decision rules and expected sizes were written down with a time stamp before each batch of runs. Results that contradict them are reported as such.

## 9. Probes without training

- **Attention.** In trained networks the attention weights are replaced: feature weights by equal ones; temporal weights by equal ones, by the last step only, by the mean over lead times, or by a fixed random reordering of the steps.
- **Simulated sensor faults.** GHI 10% too high or too low; noise of 5 or 10% of each variable's standard deviation; 10 or 30% of the weather readings missing (last value held); weather frozen for the last 1 or 6 hours; weather reading zero for the last 1, 6 or 24 hours. Power stays correct.
- **Real fault.** The logger outage from 17 June to 5 July 2016, with the zeros the logger wrote.
- **Contributions of inputs** to the forecasts of the trees: TreeSHAP, one in sixteen daytime cases.
