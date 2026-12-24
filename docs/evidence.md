# Evidence map

One row per claim, including the predictions that turned out wrong. All numbers were computed from the stored forecasts by scripts that do not use the training code, the main ones by two independent scripts.

Differences are changes in daytime MAE unless stated, so negative means better. Intervals are 95% unless another level is given; wider levels were fixed beforehand where several tests form a family. Differences inside ±1% (±1.87 W on Array 13) were fixed beforehand as "no practical difference". The names A3, A6 and so on are explained under [variants](methods.md#3-models).

## Confirmed on 2020–2022 (test written first, run once)

| Claim | Result |
|---|---|
| The latest five-minute reading lowers the error of power-only trees (three fits of each tree model) | −6.10 W [−7.00, −5.28]; 2020 −5.8, 2021 −6.3, 2022 −6.3; 2023 −4.5 |
| 24 h of weather history lowers it slightly | −0.98 W [−1.92, −0.09]; 2020 +1.1, 2021 −1.4, 2022 −2.7. The prediction made beforehand (no gain) was wrong, and the gain is fragile |
| With the latest reading present, weather history adds nothing | −0.06 W [−0.83, 0.72] |

## Confirmed or not on 2020–2022, both arrays (eleven tests written first, run once on 23 December)

Mean of the three years, 99.55% intervals. The tests and the code were frozen before the years were opened ([protocol](final_test.md)). The year 2023, reported separately, has the same sign in all eleven.

| Test | Predicted | Array 13 | Array 19 |
|---|---|---|---|
| Online recalibration of the trees (MAE) | −2 to −6 W | −2.5 W [−4.2, −0.8]: **confirmed** | not tested |
| Networks added to the recalibrated trees (MAE) | −3 to −7 W; −3 to −5 W | −6.1 W [−7.3, −4.8]: **confirmed** | −2.6 W [−3.7, −1.1]: **confirmed**, smaller than predicted |
| Interval width by weather state against by forecast level (90% interval score) | −300 to −500 W; −350 to −550 W | −446 W [−507, −386]: **confirmed** | −458 W [−519, −387]: **confirmed** |
| Weather state from the array's own power no worse than from irradiance (limit 2%) | supported | −10 W [−24, 5], limit +26: **confirmed** | −16 W [−54, 7], limit +25: **confirmed** |
| Quantile trees, power only, against grouped errors (90% interval score) | −80 to −230 W; −70 to −150 W | −113 W [−152, −76]: **confirmed** | −131 W [−178, −54]: **confirmed** |
| Last-hour irradiance added to the quantile trees (90% interval score) | −25 to −90 W; −40 to −100 W | −68 W [−82, −53]: **confirmed** | −41 W [−69, +19]: **not confirmed** |

The last test is sensitive to one event: Array 19 stood still from 17 to 25 August 2021. In a check made after the result was known, the ten days from 17 to 26 August were left out of the scoring of 2021. Nothing else was changed: the models, their corrections and the validation data of the 2022 evaluation stay as they were. The difference is then −59 W [−72, −47], by year −70, −55 and −52 W instead of −70, −0.4 and −52 W, and the other verdicts do not change. The ten days hold 1,456 of the 56,556 targets of 2021 and add 54 W to the difference of that year. The verdict of the test stays: not confirmed.

Reported without a verdict, 95% intervals. The protocol named the first, third, seventh and eighth row and the Array 19 part of the sixth as results to be described. The other rows were added after the years had been opened:

| Quantity, 2020–2022 | Array 13 | Array 19 |
|---|---|---|
| Combined system against the proposed network, single fit | −21.5 W [−24.3, −18.7] | −10.8 W [−13.5, −8.7] |
| The same, with the network averaged over five fits and recalibrated | −6.9 W [−7.8, −6.1] | −8.1 W [−9.5, −6.8] |
| Weather state in the attention (A3 − A6, ten seeds) | +0.2 W [−2.3, 2.7]; recalibrated −0.1 W [−1.3, 1.1] | −0.3 W [−2.7, 2.0]; recalibrated −0.4 W [−3.1, 2.2] |
| The same, six years 2017–2022, recalibrated, with the ten seeds that exist in every year. With these seeds 2017–2019 alone gives +0.4 W [−0.6, 1.4] and −0.5 W [−1.5, 0.5] | +0.2 W [−0.6, 0.9] | −0.4 W [−1.9, 1.0] |
| The same with every seed that exists: twenty in 2017–2019, ten in 2020–2022 | 0.0 W [−0.7, 0.7] | only ten seeds exist |
| Latest five-minute reading, trees with seed 11 as in the combined system. The first opening used three seeds and gave −6.10 W; by year the two differ by 0.1 to 0.3 W ([table](../tables/newest_reading_by_year.csv)) | −5.9 W [−6.8, −5.1]; 2020 −5.7, 2021 −6.0, 2022 −6.0; 2023 −4.7 | −5.4 W [−6.3, −4.6]; 2020 −6.0, 2021 −5.2, 2022 −5.1; 2023 −3.5 |
| Simple power-only version against the proposed network | −15.5 W [−18.1, −12.9] | −8.5 W [−12.2, −5.9] |
| Quantile trees corrected per weather state against corrected once | −17 W [−22, −12] | −18 W [−23, −13] |
| Cost of promised power, margin by weather state against one margin | −32% [−34, −30] | −32% [−34, −29] |

## Fixed before the runs, second array (2017–2019, first test 2016–2019)

Nine tests, all written down before any model had been trained on Array 19. For the first no firm prediction was made. Of the other eight, six came out as predicted and two did not.

| Test | Result | Verdict |
|---|---|---|
| Why does weather history turn harmful for the trees on Array 13 from 2018? Jump on Array 13 minus jump on Array 19 | 11.1 − 3.1 = +8.0 W [5.6, 10.2] | mostly a cause of Array 13's own |
| Latest five-minute reading | −4.86 W, 98.33% [−5.60, −4.15] | reproduced |
| Weather state in the attention (A3 − A6, ten seeds each) | −0.69 W, 98.33% [−2.75, 1.29], band ±1.47 | no gain shown; equivalence not shown |
| Trees and networks blended against the trees | −3.53 W, 98.33% [−4.24, −2.81] | supported |
| Interval width by weather state | score −476 W [−513, −436] | supported |
| State from the array's power no worse than from the sensor | −25 W [−46, −6], limit +22.7 | supported |
| Online recalibration of the trees | −0.08 W, 97.5% [−0.15, 0.00] | **not supported; the prediction (−2 to −5 W) was wrong** |
| Networks added to the recalibrated trees | −4.25 W, 97.5% [−4.93, −3.58] | supported |
| Weather state in the attention after recalibration, equivalence | −0.50 W, 97.5% [−1.65, 0.64], band ±1.43 | **equivalence not shown; the prediction was wrong** |

## Found on Array 13, written down as tests on 23 December, then run on Array 19

Four tests with 98.75% intervals. All four came out as predicted, and inside the predicted range.

| Test on Array 19, 2017–2019 | Result | On Array 13 (2017–2019; 2015–2016) |
|---|---|---|
| Quantile trees, power only, against the point forecast with groups (90% interval score) | −108 W [−136, −79] | −161 W; −221 W |
| Last-hour irradiance added to the quantile trees | −70 W [−84, −57] | −54 W; −73 W |
| Quantile trees corrected per weather state against corrected once | −15 W [−21, −10]; coverage under variable cloud 86% to 91% | −14 W; −14 W; 86% to 91% |
| Trees trained again with the newest year added (MAE) | −1.67 W [−2.06, −1.31] | −4.91 W [−5.70, −4.12] |

## Fixed before the runs, development years

| Claim | Result |
|---|---|
| Weather state in the feature attention: no practical effect | +0.65 W, 99.29% [−0.54, 1.78], inside ±1.87 W |
| Weather state in the temporal attention: no practical effect | −0.53 W, 99.29% [−1.74, 0.61], inside ±1.87 W |
| The same two effects with every network trained until it stops (limit 120 epochs instead of 40) | feature attention +0.67 W, 99.29% [−0.56, 1.93]; temporal attention −0.70 W [−2.00, 0.50]. **The verdict changes: the intervals just leave the ±1.87 W band.** After online recalibration they are inside: +0.24 W [−0.32, 0.76] and −0.26 W [−0.80, 0.24] |
| Proposed model against the same model with the state only at the output | +1.21 W, 98.75% [−0.68, 3.14]: cannot be decided from the raw errors; trained until they stop +1.02 W [−0.92, 3.01] |
| The same with networks of twice the width (64), twenty fits each, trained until they stop | +1.20 W, 97.5% [−1.08, 3.41]: cannot be decided, as expected; after online recalibration +0.54 W, 97.5% [−0.38, 1.48], inside ±1.87 W, as predicted |
| Weather state relative to a clear sky, as probabilities: in both attentions against at the output only (K3 − K6), twenty fits each, trained until they stop | −0.13 W, 98.75% [−1.93, 1.82]: cannot be decided, as expected; after online recalibration −0.29 W, 98.75% [−1.12, 0.56], inside ±1.87 W, as predicted |
| Weather state relative to a clear sky, as statistics (C3 − C6) | −0.01 W, 98.75% [−2.39, 2.44]: cannot be decided, as expected; after online recalibration +0.09 W, 98.75% [−0.88, 1.06], inside ±1.87 W, as predicted |
| Any weather description at the output against none | six contrasts, none shows a gain, also when every network is trained until it stops |
| Learned against fixed time encoding | +0.71 W, 99.29% [−0.57, 2.13]; trained until they stop +1.16 W [−0.18, 2.63]. The prediction (a gain of 1–2 W) was wrong |
| Weather history in the networks, raw errors | plain GRU +0.2 W, dual attention −0.2 W; harmful at 15 min (+5.8, +6.9), helpful at 60 min (−4.8, −7.3). Trained until they stop: +0.1 and 0.0 W; +5.8 and +6.8; −5.0 and −6.7 |
| Intervals by weather state, checked on 2015 and 2016 after being designed on 2017–2019 | interval score −386 W [−429, −345] |

## Exploratory, development years

| Claim | Result |
|---|---|
| Online recalibration lowers the error of the trees | −5.5 W [−7.0, −4.1] over five years, every year |
| … and of the networks, by more | −14.2 W [−16.9, −11.5] |
| … and does not depend on fine tuning | better in 44 of 45 and 27 of 27 setting-years around the centre |
| Combined system against the best tree model | −10.5 W [−12.3, −8.7] in 2017–2019; −11.4 W [−13.1, −9.8] over five years, every year |
| Combined system against the proposed network, single fit | Array 13: 160.0 against 188.7 W (−15.2%); Array 19: 135.6 against 146.1 W (−7.2%) |
| Combined system against the proposed network treated the same way (five fits averaged, recalibrated online) | Array 13 −8.1 W [−9.2, −7.2] (−4.8%), Array 19 −4.7 W [−5.6, −4.0] (−3.4%); at 15 minutes −11% and −8%, at 60 minutes −2% and −1%. A second run of the first comparison, with other random draws, gives [−9.2, −7.1] ([table](../tables/system_against_wider_network.csv)) |
| The same against the proposed network with twice the width | Array 13: single fit −24.2 W [−26.6, −21.8] (−13.1%); five fits averaged and recalibrated, four groups of seeds, −5.2 to −6.9 W (−3.1 to −4.1%); at 15 minutes −9 to −10%, at 60 minutes −2.2 to +0.3 W |
| Combined system against the proposed network by season, month and hour | better in 36 of 36 months on each array and in each of the 14 hours with daytime targets (6:00 to 19:00); winter −36% and −15%, summer −8% and −5% |
| Combined system against the proposed network in RMSE | Array 13: 354 against 373 W (−5%); Array 19: 305 against 313 W (−3%) |
| The four main differences do not depend on the definition of daytime | five definitions; the only exception is adding the networks on Array 19 when the night is counted too (−0.2 W [−0.5, 0.1]), because networks output a few watts at night: night error of the recalibrated networks 8.4 W against 2.8 W for the recalibrated trees on Array 19, and 3.4 against 2.5 W on Array 13 |
| Networks with the latest reading, recalibrated, against the recalibrated trees | Array 13 −2.9 W [−4.7, −0.9]; Array 19 −2.0 W [−2.9, −1.1] |
| A corrected reference without training matches the MAE of the proposed network on the drifting array, not on the healthy one. In RMSE the network is ahead on both | MAE: Array 13 187.9 against 188.7 W, Array 19 160.3 against 146.1 W. RMSE: 410 against 373 W, 352 against 313 W |
| Models moved from Array 13 to Array 19 without retraining | networks 176.7 W, with online correction 144.5 W, retrained 139.4 W |
| Real failure of the weather logger in 2016 | trees with weather +162 W [114, 210] against power-only trees; proposed network +27 W [23, 32] against the same network with weather at the output only |
| After recalibration the attention routes, the time encoding and five of the six weather descriptions are all inside ±1.87 W, with either training limit | the sixth, weather state added to the statistics: +0.83 W, 99.17% [−0.30, 1.92]; trained until they stop +0.90 W [−0.24, 2.08] |
| After recalibration weather history helps the networks | plain GRU −2.3 W, 97.5% [−3.9, −0.7]; dual attention −2.8 W [−5.1, −0.2]. Trained until they stop: −2.4 W [−4.0, −0.7] and −2.7 W [−5.1, −0.1] (borderline: other random draws put the upper end at 0.0); at 15 min +2.2 and +3.3 W, at 60 min −7.1 and −8.2 W |
| Which network goes into the combined system (three fits each) | Array 13: another tree fit −0.6 W, power-only GRU −2.1, GRU with weather −3.9, dual attention −4.5. Array 19: power-only GRU −3.0, GRU with weather −4.0, dual attention −3.2 to −4.0 |
| What each part of the combined system adds | removing online recalibration +8.1 W on Array 13 and +0.8 W on Array 19, the networks +6.1 and +4.2, the latest reading +5.0 and +4.2, the trees +3.2 and +2.2 |
| A power-only version with one plain GRU, equal weights and fixed settings | 166.7 W on Array 13 and 137.6 W on Array 19: 12% and 6% below the proposed network |
| The gain of weather-dependent intervals does not depend on using three states | two states bring 87–97% of it, five states 107–117% |
| Power data arriving late | latest reading −3.75 W [−4.31, −3.20] at 5 minutes and −3.73 W [−4.32, −3.12] at 10 minutes of delay; a model trained on punctual data and fed data 10 minutes late is 54 to 55 W worse than one trained for it |
| Length of the power history | 1 h 178.5 W, 3 h 179.6, 6 h 180.4, 12 h 180.4, 24 h 169.7, 48 h 168.3 (origins shared by all lengths) |
| More inputs for the best trees | twelve readings of the last hour −0.98 W [−1.31, −0.67]; clear-sky terms −0.27 W [−0.86, 0.31]; last-hour irradiance statistics +0.32 W [−0.84, 1.58] |
| More training years | from one to five years: proposed network −11%, boosted trees −8%, ridge −3%. The networks stop improving after three or four years: proposed network 187.5 W with four years and 188.9 W with five, plain GRU 190.6 W with three and 192.8 W with five |
| Other network families, three fits each, trained until they stop | single fits: Transformer 185.4 W, dual attention 187.1 to 188.9, TCN 188.1, CNN-GRU 192.8, PatchTST 193.0, LSTM 195.0, DLinear 231.9; trees 176.9 and 170.5 |
| The same families in the network slot of the combined system | gain over the recalibrated trees: Transformer 5.3 W (the best of eleven, so a selected result; 0.7 W [0.3, 1.2] ahead of the system with A6 and 0.3 W ahead of the best dual-attention variant), dual attention without a weather state 5.0, TCN 4.9, dual attention with it 4.5 to 4.6, GRU 3.9, PatchTST 3.7, CNN-GRU 3.6, LSTM 3.5, GRU that sees power only 2.1, DLinear 0.0 |
| Networks of twice the width against the usual width, twenty fits each | with weather in the attention −3.8 W, 97.5% [−5.9, −1.7]; without −4.0 W [−6.0, −1.9]; after recalibration −1.4 W [−2.3, −0.4] and −1.7 W [−2.6, −0.8] |
| Size and learning rate of the networks, five fits each | dual attention: width 32 186.2 W, 64 181.2, 128 182.2; learning rate 0.0003 193.5, 0.003 185.6. Plain GRU: 193.2, 188.1, 189.4. In the combined system width 64 gains 1.4 W [1.1, 1.7] and 1.5 W [1.2, 1.9] |
| Settings of the trees, against the default of depth 6 and learning rate 0.05 | depth 4 together with learning rate 0.1: +2.4 W [1.9, 2.9], of which +1.4 W remain against depth 6 with the same rate; depth 8 −0.1 W [−0.4, 0.3]; learning rate 0.1 +1.0 W [0.8, 1.3] |
| Trees trained again with the newest year added | HF1 −4.9 W [−5.7, −4.1]; on top of online recalibration −2.9 W [−3.5, −2.4]; in the combined system −1.1 W [−1.3, −0.9] |
| The weaker the power model, the more weather history helps | −2.9 W with 100 trees, +1.5 W with the full number |
| Interval width by weather state, five years | coverage under variable cloud 76% to 91%; interval score −24% |
| Power that can be promised 15 to 60 minutes ahead when 95% of the promises must be kept | cost against one safety margin for the same forecast of the combined system: margin by weather state −25% [−28, −23] on Array 13 and −33% [−36, −30] on Array 19; margin by forecast level alone −0.3% [−1.4, 0.9] and −0.9% [−1.8, 0.0]; trees for the lower bound with last-hour irradiance −29% and −37%. Better point forecast alone −2%. Against the original network with one margin, as in [figure](../figures/promised_power.png): −27% and −34% |
| A state from the array's own power does as well | difference −26 W [−52, −4] in its favour on a score of 1,536 W |
| Attention weights: accuracy depends on them, but ten equally good fits give ten different time profiles | correlation between seeds about 0 |
| Weather state in the attention, by weather and lead time | six situations and three states at four lead times: none of 72 intervals, widened for their number, excludes zero, as trained or recalibrated; high variability −0.4 to +0.9 W on 383–488 W. A3 − A6 by state on both arrays, 2017–2019 and 2020–2022: 0 of 96 intervals (95%) exclude zero |
| What the weather state does to the attention | replaced by another state: 5–8% of the time weight moves; the forecast changes by 26–38 W through the variable weights and 19–29 W through the time weights (A3, mean of 15, 30 and 60 minutes) |
| The attention follows the weather without being told | share of the time weight on the last three hours in clear, overcast and variable hours: 12.9, 21.7 and 11.7% with the state only at the output, 15.4, 23.1 and 14.1% with the state in both attentions; equal weights would give 12.5%. Not only a matter of the hour: between 9:00 and 16:00, with states relative to a clear sky, 10.6, 17.3 and 12.0% against 13.0, 18.5 and 13.9% |
| Four lead times look at nearly the same hours | time weights of two lead times differ by 2.8–8.6% in the proposed network |
| The original "overcast" state is partly a clock | 66% of its daytime cases have the sun below 25°, 47% a clear-sky index above 0.8 (mean of 2017–2019) |
| A cleaner weather state at the output | against the original state −1.1 W [−2.5, 0.1] (predicted: between −1 and +1); against no state −0.3 W [−2.0, 1.4]. The proposed network with it against with the original state: −2.3 W [−4.0, −0.6], after recalibration −0.9 W [−1.6, −0.2]. By situation and lead time, none of 4 × 24 intervals, widened for their number, excludes zero |
| State from power against state from irradiance as a ratio of the two interval scores, both resampled; the limit is 1.02 | 2017–2019: 0.966 (upper end of the 99.55% interval 1.002) on Array 13 and 0.978 (1.002) on Array 19; 2020–2022: 0.993 (1.004) and 0.987 (1.005). No verdict changes |
| Intervals set by the power state cover less evenly | hours that the irradiance sensor calls variable: 89.2 against 91.5% on Array 13 and 89.4 against 91.8% on Array 19 in 2017–2019, 86.1 against 89.2% and 87.0 against 89.0% in 2020–2022. Overcast: 87.8 against 92.2%, 90.2 against 92.1%, 83.5 against 87.0% and 84.7 against 87.4% |
| Coverage of the 90% intervals of the combined system by year, 2017 to 2022 | Array 13: 89.2, 94.2, 92.4, 87.2, 85.5 and 89.9%. Array 19: 92.6, 90.7, 92.0, 87.4, 86.6 and 90.2%. Misses below the interval 3.0 to 6.7%, above it 2.9 to 7.9% |
| The same year for choosing settings and for calibrating the intervals | with the validation year split by weeks into one half for each: coverage 91.96 against 91.91% on Array 13 and 91.83 against 91.76% on Array 19; the intervals become 0.9 and 0.8% wider |
| Calibrating the intervals on the last 365 days, updated daily, instead of the fixed validation year | yearly coverage 88.2 to 92.9% instead of 85.5 to 94.2% on Array 13 and 88.5 to 91.1% instead of 86.6 to 92.6% on Array 19; 2020–2022: 88.8 instead of 87.5% and 89.1 instead of 88.1%, interval score 0.8 and 1.5% better; 2017–2019: 91.2 instead of 91.9% and 90.8 instead of 91.8%, score 1.7 and 0.3% better |
| Coverage without the moments near a stop of the array | +2.1 points on Array 13 in 2017, +1.1 points on Array 19 in 2021, 0.3 points or less in the other ten array-years |
| The proposed network with the newest reading (A3l5) against the same network without the weather state in its attentions (A6l5); fits and dates resampled | Array 13, ten fits each: as trained +1.0 W [−2.8, 5.0], recalibrated 0.0 W [−1.4, 1.3], inside ±1.87 W as predicted. Array 19, five fits each: −1.0 W [−2.9, 0.8] and −0.7 W [−1.9, 0.5], undecided |
| Five such fits averaged and recalibrated; the combined system built with them | Array 13: 163.4 W, a second group of five 163.5 W (predicted 162.5 to 164.5); system 160.3 W against 160.0 W. Array 19: 136.9 W (predicted 137 to 139: just outside); system 135.0 against 135.6 W |
| The combined system against these five fits | Array 13: −3.4 W [−4.1, −2.8], second group −3.5 W [−4.0, −3.0]; Array 19: −1.4 W [−1.8, −1.0] (predicted −2 to −4 on both: wrong for Array 19) |
| What closes the gap between a single fit of the proposed network and the combined system | Array 13: averaging and recalibration 20.6 W, newest reading 4.7 W, blending with the trees 3.4 W. Array 19: 5.8, 3.4 and 1.4 W |
| The stored forecasts of A3l5 are those of the public network with both switches on and the newest reading | largest difference 0.001 W in six fits; the errors of all 90 network fits equal the records of the training code |
| Seeds of the trees: five fits with seeds 11 to 55, 2017–2019 | trees with the newest reading: 170.5 to 170.6 W on Array 13, 139.6 to 139.9 W on Array 19; standard deviation 0.05 and 0.10 W (predicted: below 0.4) |
| Gain from the newest reading for each tree seed; then fits and dates resampled | Array 13: −6.2 to −6.4 W, together −6.2 W [−7.0, −5.5]. Array 19: −4.9 to −5.1 W (predicted: −4.4 to −5.4 for every seed), together −5.0 W [−5.6, −4.4] |
| Combined system built with each tree seed | Array 13: 159.93 to 159.98 W; Array 19: 135.49 to 135.57 W (predicted: changes below 0.5 W) |
| Gain from adding the networks to the recalibrated trees, for each tree seed | Array 13: −6.1 to −6.3 W, together −6.2 W [−7.5, −4.8]. Array 19: −4.0 to −4.2 W, together −4.1 W [−4.7, −3.6] |
| Forecasts that cannot be issued without weather data | 5.1% in 2016, 3.5% in 2020, 0.0–0.9% in the other years to 2022. In these gaps the simple power-only version has 197 and 174 W against 274 and 238 W for clear-sky persistence; all gaps together, 411 daytime hours, 198 against 271 W |
| Blocks of 1, 14 or 28 days instead of seven | none of 20 main comparisons changes its position to zero; the intervals are 0.5 to 1.7 times as wide |
| Stops of Array 13 in full sun | 2017: 118 stops, 38.4 hours; cases within an hour of a stop are 3.8–5.4% of the daytime cases and 19–21% of the error. Combined system without them: 181.8 instead of 217.3 W in 2017, 146.4 instead of 160.0 W in 2017–2019; Array 19 133.7 instead of 135.6 W. No verdict changes |
| Large departures from clear-sky persistence (at least 20% of the rating; 2.8, 4.1 and 8.5% of the daytime targets at 15, 30 and 60 minutes) are rarely forecast. Found means that the forecast departs at least as far in the same direction | at most about 6% found at 15 and 30 min; 35–39% at 60 min; 16 to 64% of the forecast departures are false alarms |

## Checks added on 24 December, after the first public version

No model was trained for these and no verdict changes. They use the stored forecasts and tables; the years 2020–2023 are only described.

| Claim | Result |
|---|---|
| Both attention routes together, for each time code (networks trained until they stop; fits and dates resampled) | learned code, A3 − A6: +1.0 W [−0.6, 2.6], recalibrated +0.2 W [−0.5, 0.8]. Fixed code, A2 − A1: −1.1 W [−3.1, 0.9], recalibrated −0.2 W [−1.1, 0.7]. Difference between the two codes: −2.1 W [−4.7, 0.4], recalibrated −0.3 W [−1.4, 0.7]. As trained none of the six contrasts lies inside ±1.87 W; after recalibration all six do |
| A3 − A6 after recalibration, year by year from 2017 to 2022 (ten seeds) | Array 13: −0.5, +1.1, +0.6, −0.7, +1.0 and −0.6 W. Array 19: −1.6, 0.0, 0.0, −0.6, −0.7 and +0.1 W |
| How the verdict "no practical difference" depends on the width of the band | of the ten main comparisons of the attention, 2 lie inside ±0.5%, 6 inside ±1% and 10 inside ±2% |
| Dependence between days | correlation of the daily differences in error from one day to the next: 0.06 to 0.20 for six comparisons between similar models, below 0.1 at 7, 14 and 28 days; combined system against the proposed network 0.50, and 0.24 at 28 days |
| Coverage of the 90% intervals of the combined system, with intervals from resampled weeks | 2017–2019: 91.9% [91.1, 92.6] on Array 13 and 91.8% [91.1, 92.4] on Array 19. 2020–2022: 87.5% [86.7, 88.3] and 88.1% [87.0, 89.1] |
| Groups too small for margins of their own (fewer than 200 validation cases) | 0.3% of the test cases with states from irradiance and 0.5% with states from power; at most 0.8% and 1.2% in one year |
| Corrections of the quantile trees that narrow the interval | negative in 12 of 112 corrections made once (smallest −6.2 W) and in 102 of 448 made per state (smallest −14.8 W). Ends crossed as trained: none. After the correction: at most 26 of 183,484 cases |
| Forecasts that could be issued but are not scored because a target is missing | 0 to 68 a year in 2017–2022 (at most 0.21%); 120 and 124 in 2023 (0.51 and 0.53%) |
| The eleven final tests with one year left out, and with the years weighted by their cases | every estimate keeps its sign, except the state from power on Array 13 without 2022 (+1.3 W; the limit is +26 W). Weighting by cases moves no estimate by more than 1 W |
| The eleven final tests with 100,000 draws instead of 10,000 and another random seed | no end of an interval moves by more than 2.6 W, or 6.3% of the half-width of its interval; the eleven verdicts are the same |
| Margins by forecast level alone, intervals around the forecast of the trees, 2017–2019 | against one pair of margins −67 W [−83, −50] on Array 13 and −69 W [−81, −56] on Array 19; the weather state then adds −400 W [−445, −351] and −476 W [−513, −436] |
| The newest reading, year by year, trees with seed 11 | the error falls in each of the fourteen array-years: by 2.5 to 4.0% in 2017–2022, by 2.8 and 2.2% in 2023 |
| The outage of the weather logger in 2016, day by day | 1,694 forecasts on 19 calendar days, 681 with a daytime target 15 minutes ahead. The daily table gives back the errors of the whole outage: 241 W for the power-only trees, 403 W for the trees with weather, 250 and 278 W for the two networks |
| Time stamps against the position of the sun on 416 clear days, 2011–2019. End-of-interval stamps on an exact clock give −2.5 minutes | median by year: −2.5, −2.5, −1.0, −1.0, +0.5, +2.0, −2.5, +1.75 and +2.5 minutes |

## Data

| Claim | Result |
|---|---|
| Array 13 lost winter afternoon output in 2014–2016 | at 15:00, 13%, 25% and 33% below Array 19 per kWp; back to 7–8% from 2017. At 16:00 the gap is 42% in 2014, 61% and 60% in 2015 and 2016, and 42% in 2017. The cause is not recorded; shade is a guess |
| Both arrays give less per unit of measured irradiance over the years | −12% and −10% from 2011 to 2019: sensor drift or ageing |
| … and most of it seems to come from the sensor or the air | in clear hours the measured irradiance rises against a clear-sky model from 1.03 (2011) to 1.11 (2019), in every season |
| The low temperatures of 2018 are a failure of the weather station | 18–20 March 2018, 638 records between −40 and −17 °C, irradiance about zero for 24 hours while the arrays worked; the same in February and March 2020 (2,404 records, 82 hours). After cleaning, 5 test cases of 2018 and 3 of 2020 still contain a wrong reading |
