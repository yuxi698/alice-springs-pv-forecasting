# Evidence map

One row per claim, including the predictions that turned out wrong. All numbers were computed from the stored forecasts by scripts that do not use the training code, the main ones by two independent scripts.

Differences are changes in daytime MAE unless stated, so negative means better. Intervals are 95% unless another level is given; wider levels were fixed beforehand where several tests form a family. Differences inside ±1% (±1.87 W on Array 13) were fixed beforehand as "no practical difference". The names A3, A6 and so on are explained under [variants](methods.md#3-models).

## Confirmed on 2020–2022 (test written first, run once)

| Claim | Result |
|---|---|
| The latest five-minute reading lowers the error of power-only trees | −6.10 W [−7.00, −5.28]; 2020 −5.8, 2021 −6.3, 2022 −6.3; 2023 −4.5 |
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

The last test failed because of one event: Array 19 stood still from 17 to 25 August 2021. Without these nine days and the day after, a check made after the result was known, the difference is −59 W [−72, −47] and the other verdicts do not change.

Reported without a verdict, 95% intervals:

| Quantity, 2020–2022 | Array 13 | Array 19 |
|---|---|---|
| Combined system against the proposed network, single fit | −21.5 W [−24.3, −18.7] | −10.8 W [−13.5, −8.7] |
| The same, with the network averaged over five fits and recalibrated | −6.9 W [−7.8, −6.1] | −8.1 W [−9.5, −6.8] |
| Weather state in the attention (A3 − A6, ten seeds) | +0.2 W [−2.3, 2.7]; recalibrated −0.1 W [−1.3, 1.1] | −0.3 W [−2.7, 2.0]; recalibrated −0.4 W [−3.1, 2.2] |
| The same, six years 2017–2022, recalibrated | +0.2 W [−0.6, 0.9] | −0.4 W [−1.9, 1.0] |
| Latest five-minute reading | −5.9 W [−6.8, −5.1] | −5.4 W [−6.3, −4.6] |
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
| Combined system against the proposed network treated the same way (five fits averaged, recalibrated online) | Array 13 −8.1 W [−9.2, −7.2] (−4.8%), Array 19 −4.7 W [−5.6, −4.0] (−3.4%); at 15 minutes −11% and −8%, at 60 minutes −2% and −1% |
| The same against the proposed network with twice the width | Array 13: single fit −24.2 W [−26.6, −21.8] (−13.1%); five fits averaged and recalibrated, four groups of seeds, −5.2 to −6.9 W (−3.1 to −4.1%); at 15 minutes −9 to −10%, at 60 minutes −2.2 to +0.3 W |
| Combined system against the proposed network by season, month and hour | better in 36 of 36 months on each array and at every hour; winter −36% and −15%, summer −8% and −5% |
| Combined system against the proposed network in RMSE | Array 13: 354 against 373 W (−5%); Array 19: 305 against 313 W (−3%) |
| The four main differences do not depend on the definition of daytime | five definitions; the only exception is adding the networks on Array 19 when the night is counted too (−0.2 W [−0.5, 0.1]), because networks output a few watts at night |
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
| More training years | from one to five years: proposed network −11%, boosted trees −8%, ridge −3% |
| Other network families, three fits each, trained until they stop | single fits: Transformer 185.4 W, dual attention 187.1 to 188.9, TCN 188.1, CNN-GRU 192.8, PatchTST 193.0, LSTM 195.0, DLinear 231.9; trees 176.9 and 170.5 |
| The same families in the network slot of the combined system | gain over the recalibrated trees: Transformer 5.3 W, dual attention without a weather state 5.0, TCN 4.9, dual attention with it 4.5 to 4.6, GRU 3.9, PatchTST 3.7, CNN-GRU 3.6, LSTM 3.5, GRU that sees power only 2.1, DLinear 0.0 |
| Networks of twice the width against the usual width, twenty fits each | with weather in the attention −3.8 W, 97.5% [−5.9, −1.7]; without −4.0 W [−6.0, −1.9]; after recalibration −1.4 W [−2.3, −0.4] and −1.7 W [−2.6, −0.8] |
| Size and learning rate of the networks, five fits each | dual attention: width 32 186.2 W, 64 181.2, 128 182.2; learning rate 0.0003 193.5, 0.003 185.6. Plain GRU: 193.2, 188.1, 189.4. In the combined system width 64 gains 1.4 W [1.1, 1.7] and 1.5 W [1.2, 1.9] |
| Settings of the trees | depth 4 +2.4 W [1.9, 2.9], depth 8 −0.1 W [−0.4, 0.3], learning rate 0.1 +1.0 W [0.8, 1.3] |
| Trees trained again with the newest year added | HF1 −4.9 W [−5.7, −4.1]; on top of online recalibration −2.9 W [−3.5, −2.4]; in the combined system −1.1 W [−1.3, −0.9] |
| The weaker the power model, the more weather history helps | −2.9 W with 100 trees, +1.5 W with the full number |
| Interval width by weather state, five years | coverage under variable cloud 76% to 91%; interval score −24% |
| Power that can be promised 15 to 60 minutes ahead when 95% of the promises must be kept | cost against one safety margin: margin by weather state −25% [−28, −23] on Array 13 and −33% [−36, −30] on Array 19; trees for the lower bound with last-hour irradiance −29% and −37%. Better point forecast alone −2% |
| A state from the array's own power does as well | difference −26 W [−52, −4] in its favour on a score of 1,536 W |
| Attention weights: accuracy depends on them, but ten equally good fits give ten different time profiles | correlation between seeds about 0 |
| Large departures from the clear-sky curve are rarely seen 15–30 min ahead | about 6% found; 35–39% at 60 min |

## Data

| Claim | Result |
|---|---|
| Array 13 lost winter afternoon output in 2014–2016 | at 15:00, 13%, 25% and 33% below Array 19 per kWp; back to 7–8% from 2017 |
| Both arrays give less per unit of measured irradiance over the years | −12% and −10% from 2011 to 2019: sensor drift or ageing, not separable here |
