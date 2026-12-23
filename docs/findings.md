# Findings

How sure each finding is:

- **Confirmed**: the test was written down first and then run on 2020–2022, years that were kept back while the methods were designed. They were opened twice: on 21 December 2026 for two input effects on Array 13, and on 23 December for eleven tests on both arrays ([the final test](final_test.md)). Ten of these eleven were confirmed, one was not (finding 4).
- **Reproduced**: the test was written down first and run on a second array, Array 19. It stands at the same site and shares the weather station, so this shows that the result does not depend on the equipment. It is not a test in another climate.
- **Development**: found on Array 13 in 2015–2019, the years on which the methods were also designed.

*The proposed network* is the network this project started from: a GRU with two attentions that are told what the weather is like ([diagram](../figures/network_diagram.png)). *The combined system* is the end result ([diagram](../figures/system_diagram.png)).

Errors are daytime mean absolute errors (MAE), averaged over 15, 30 and 60 minutes ahead. Array 13 is rated 5.25 kW and Array 19 5.04 kW, so 10 W is about 0.2% of the rating. The interval score of a 90% interval is its width plus 20 times the distance by which the power falls outside it. Lower is better for both. Square brackets are 95% intervals unless stated.

## 1. A combined system beats every single model, on both arrays and in new years

![Error of each step from the proposed network to the combined system, on both arrays](../figures/combined_system.png)

| MAE in W | Array 13, 2017–2019 | Array 19, 2017–2019 | Array 13, 2020–2022 | Array 19, 2020–2022 |
|---|---|---|---|---|
| clear-sky persistence | 260.6 | 214.7 | 258.0 | 233.9 |
| the same, recalibrated online (no training at all) | 187.9 | 160.3 | 198.4 | 186.5 |
| proposed dual-attention GRU, single fit | 188.7 | 146.1 | 188.8 | 170.4 |
| the same, five fits averaged and recalibrated online | 168.1 | 140.3 | 174.3 | 167.8 |
| boosted trees, power history | 176.9 | 144.8 | 181.9 | 167.8 |
| + latest five-minute reading | 170.5 | 139.9 | 175.9 | 162.4 |
| + online recalibration | 166.0 | 139.8 | 173.4 | 162.3 |
| **+ dual-attention GRUs, blended in: the combined system** | **160.0** | **135.6** | **167.3** | **159.7** |
| against the proposed network, single fit | −15% | −7% | −11% | −6% |
| against the same network, averaged and recalibrated | −4.8% | −3.4% | −4.0% | −4.8% |
| against the trees with the latest reading, not recalibrated | −6.2% | −3.1% | −4.9% | −1.7% |

Tests on 2020–2022, with 99.55% intervals. Adding the networks to the recalibrated trees lowers the error by 6.1 W [4.8, 7.3] on Array 13 and by 2.6 W [1.1, 3.7] on Array 19. Recalibrating the trees lowers it by 2.5 W [0.8, 4.2] on Array 13. **Confirmed.** The gain from the networks on Array 19 was a little smaller than predicted (3 to 5 W); in 2017–2019 it had been 4.2 W, 97.5% interval [3.6, 4.9]. On Array 13 the system also wins in 2015 and 2016, two years that played no part in its design.

**A fair comparison with the proposed network.** A large part of the gain over a single fit on Array 13, and some of it on Array 19, comes from steps that help the proposed network as well: averaging five fits and recalibrating online. When it gets both, the combined system is still better, by 3.4 to 4.8% in all four cases of the table. This remaining gain is large 15 minutes ahead (8 to 11%) and small 60 minutes ahead (1 to 3%).

A larger proposed network narrows the gap but does not close it. With twice the width it reaches 184 W as a single fit on Array 13 in 2017–2019, and 165 to 167 W when five fits are averaged and recalibrated (twenty fits in four groups). The combined system, unchanged and still built from narrow networks, is 13% and 3.1 to 4.1% better. This gain comes from the short lead times: 9 to 10% at 15 minutes, and almost nothing at 60 minutes (−2.2 to +0.3 W).

The gain over the proposed network does not come from a few good weeks. The combined system is better in each of the 36 months of 2017–2019 on both arrays, and at every hour of the day. The gain is largest in winter (−36% on Array 13, −15% on Array 19) and smallest in summer, when clouds move fast (−8% and −5%; [figure](../figures/errors_by_month.png), [table](../tables/errors_by_season_month_hour.csv)).

Measured by root mean squared error (RMSE), which weighs large misses more, the order is the same but the gains are smaller: 354 against 373 W for the proposed network on Array 13 (−5%) and 305 against 313 W on Array 19 (−3%). In 2020–2022 it is 339 against 356 W (−5%) and 328 against 340 W (−4%). The large misses come from cloud that no model here sees coming (finding 8). The results do not depend on how daytime is defined: four other definitions give the same picture ([table](../tables/definition_of_daytime.csv)).

## 2. The newest reading is worth more than a day of weather history

Adding one number, the power of the last five minutes, lowers the MAE of the trees by 3.4%: 6.1 W [5.3, 7.0] on 2020–2022 (**confirmed**) and 4.9 W [4.3, 5.5] on Array 19 (**reproduced**), in every single year. On Array 19 in 2020–2022 it is 5.4 W [4.6, 6.3]. If power data arrive five or ten minutes late, the newest reading that has arrived still keeps about 60% of that value (−3.7 W [−4.3, −3.1]), provided the model was trained for late data. A model trained on punctual data and then fed data ten minutes late is 54 W worse than one trained for the delay, so the delay has to be known before training. (Development.)

The rest of the value lies at the same time yesterday. Trees that see 3, 6 or 12 hours of power are no better than trees that see one hour (178 to 180 W). With 24 hours the error drops by 11 W, because yesterday at this time comes into view, and 48 hours add only 1.5 W more ([figure](../figures/history_length.png)). The contributions of the inputs show the same pattern ([figure](../figures/input_contributions.png)).

Other inputs add little: all twelve five-minute readings of the last hour instead of only the latest 1.0 W [0.7, 1.3], solar position and clear-sky terms 0.3 W [−0.3, 0.9], statistics of the last hour of irradiance nothing (−0.3 W [−1.6, 0.8]), although these clearly help the prediction intervals (finding 4). (Development.)

Adding 24 hours of irradiance, temperature and humidity to the trees is not reliable. It gave −1.0 W [−1.9, −0.1] on 2020–2022, between −3 and +10 W on Array 13 in 2015–2019, and made Array 19 worse in all four years. In a network the same history helps 60 minutes ahead and harms 15 minutes ahead. After online recalibration it gains 7 to 8 W at 60 minutes and costs 2 to 3 W at 15; on balance it gains 2.4 W [−4.0, −0.7] in the plain GRU and 2.7 W [−5.1, −0.1] in the dual-attention GRU (97.5% intervals). Without recalibration the two effects cancel.

## 3. Feeding the weather state into the attention does not help

![Change in error when the attention sees the weather state: no interval excludes zero](../figures/original_hypothesis.png)

This was the idea the project started from. Seventeen variants were trained with twenty seeds each on three test years. A difference inside ±1% (±1.87 W) was fixed beforehand as "no practical difference". The table gives the change in MAE when the weather state is let into one attention, with 99.29% intervals.

| Weather state in | as planned, at most 40 epochs | trained until every network stops by itself | the same, after online recalibration |
|---|---|---|---|
| feature attention | +0.65 W [−0.54, 1.78] | +0.67 W [−0.56, 1.93] | +0.24 W [−0.32, 0.76] |
| temporal attention | −0.53 W [−1.74, 0.61] | −0.70 W [−2.00, 0.50] | −0.26 W [−0.80, 0.24] |

As planned, both effects lie inside the band. With longer training they keep their size, but the intervals widen and one end of each just leaves it. After recalibration they are well inside again. So no gain was found under any condition, and any effect is at most about 1%.

It does not matter either how the weather is described. Probabilities, a hard label, raw statistics of irradiance and no description at all differ by at most 0.7 W after recalibration, and the five planned comparisons between them all lie inside the band. Adding the weather state on top of the statistics leans towards harm (+0.9 W [−0.2, 2.1]). A learned time encoding instead of a fixed one is 1.2 W better at 15 minutes and 2.0 W worse at 60 minutes, so nothing on balance ([figure](../figures/attention_contrasts.png)).

On Array 19 the proposed model again shows no gain (−0.7 W, 98.33% interval [−2.8, 1.3]); there the test cannot rule out a gain of up to about 2%.

The years 2020–2022, with ten seeds per model, say the same: +0.2 W [−2.3, 2.7] on Array 13 and −0.3 W [−2.7, 2.0] on Array 19. All six years together, after recalibration: +0.2 W [−0.6, 0.9] and −0.4 W [−1.9, 1.0]. On Array 13 this excludes a gain of more than 0.3%. On Array 19 a gain of about 1% can still not be excluded.

**A larger network does not change the answer.** The networks are narrow (32 units), so the test was repeated on Array 13 with twice the width, twenty fits per model, and rules written down before training. The proposed network, compared with the same network that sees the weather state only at its output, differs by +1.2 W [−1.1, 3.4] as trained and by +0.5 W [−0.4, 1.5] after recalibration (97.5% intervals). The first is too uncertain for a verdict; the second means no practical difference. Both came out as predicted. [This figure](../figures/original_hypothesis.png) shows this comparison in every setting it was tested in: two widths, two arrays, years before and after 2020, with and without recalibration. None shows a gain.

## 4. The weather state is very useful for saying how certain a forecast is

![Three example days with 90% prediction intervals: clear, overcast, variable cloud](../figures/example_days.png)

If every forecast gets the same 90% interval, the interval holds only 76–78% of the time under variable cloud and is far too wide on clear days. Setting the width by weather state brings the coverage under variable cloud to 91–92%. Compared with intervals that already depend on the level of the forecast, it improves the interval score by 400 W on Array 13 (−22%) and by 476 W [436, 513] on Array 19 (−30%). In 2020–2022 the gain is 446 W [386, 507] (−25%) and 458 W [387, 519] (−27%), with 99.55% intervals. **Confirmed on both arrays.**

The intervals also become narrower on average: 909 instead of 1,159 W on Array 13 (−22%) and 773 instead of 1,060 W on Array 19 (−27%). For a battery or a reserve this is the practical gain: less power held back on clear days, more when cloud is moving.

The weather state can be computed from the array's own power instead of an irradiance sensor, with results at least as good: 25 W better [6, 46] on Array 19 in 2017–2019, and in 2020–2022 10 W better [−5, 24] on Array 13 and 16 W better [−7, 54] on Array 19, where being up to 2% worse would have been accepted. **Confirmed on both arrays.** The number of states is not critical: two states bring 87–97% of the gain of three, five states 107–117% ([table](../tables/number_of_weather_states_array13.csv)).

**The best intervals need a model of their own.** The method above adds a width to an existing forecast. Trees trained to predict the 5% and 95% quantiles directly do better: the interval score falls by another 161 W on Array 13 [138, 184] and 108 W on Array 19 (98.75% interval [79, 136]). Four statistics of the last hour of irradiance lower it by a further 54 W [40, 67] and 70 W [57, 84]. Even these trees cover only 86% under variable cloud, and correcting them separately for each weather state repairs that (91% on both arrays) and lowers the score again by 14 and 15 W. Altogether the score is 38% (Array 13) and 45% (Array 19) below that of one width for all ([figure](../figures/interval_methods.png), [table](../tables/interval_methods_array13.csv)). The three steps were found on Array 13, then written down as tests and run on Array 19. **Reproduced.** So the weather information that does nothing for the forecast itself clearly helps to say how far off it may be.

In 2020–2022 the quantile trees win again, by 113 W [76, 152] on Array 13 and 131 W [54, 178] on Array 19. **Confirmed on both arrays.** The last-hour irradiance lowers the score by another 68 W [53, 82] on Array 13 (**confirmed**), but by 41 W [−19, 69] on Array 19 (**not confirmed**). The reason is one event. From 17 to 25 August 2021 Array 19 delivered almost nothing in full sun, while Array 13 next to it worked normally. Trees that saw the sunshine kept expecting power. Without these nine days and the day after, the gain is 59 W [47, 72] and appears in all three years. This check was made after the result was known, so the verdict stays.

The years 2020–2022 were harder than the years used for calibration: 90% intervals held 87 to 89% of the time. Under variable cloud one width for all held only 67%, a width by weather state 89%.

**What this is worth in use.** Suppose the owner promises 15 to 60 minutes ahead how much power the array will at least deliver, and 95% of the promises must be kept. With one safety margin for all situations, only 88% of the promises are kept under variable cloud, and 75% (Array 13) and 77% (Array 19) of the output can be promised. With a margin set by the weather state, 94 to 95% are kept under variable cloud, and 81% and 84% of the output can be promised. The cost, counting a missing kWh as 19 kWh left unpromised (the ratio that belongs to 95%), falls by 25% [23, 28] and 33% [30, 36], and with trees trained for the lower bound by 29% and 37% ([figure](../figures/promised_power.png), [table](../tables/promised_power_cost.csv)). A better point forecast hardly matters for this purpose: replacing the proposed network (called "original network" in the figure) by the combined system saves only 2%. In 2020–2022 the picture is the same: with one margin 83% of the promises are kept under variable cloud, with a margin by weather state 93%, and the cost falls by 32% on both arrays; the better point forecast alone saves 4%. (Exploratory; definitions written down before the first run.)

## 5. A drifting array needs correction; a healthy one does not

![Output of Array 13 relative to Array 19 by month, and the winter loss by hour of day](../figures/array13_shading.png)

Array 13 lost up to a third of its mid-afternoon output in the winters of 2014 to 2016, most likely to shade, and 2016 was the worst year. A trained model then makes the same mistake at the same time every day. Adding a share of the median error of the last 14 to 28 days at that clock time removes it: −5.5 W [−7.0, −4.1] for the trees and −14 W for the networks on Array 13, in all five years. In 2020–2022 the gain for the trees was smaller but still there: 2.5 W [0.8, 4.2], 99.55% interval. **Confirmed.**

On Array 19, which has no such drift, the validation years set the strength of the correction of the trees to zero in nine of twelve cases and to a quarter in the other three, and nothing changes (−0.1 W). The prediction that it would help there too was wrong. So for the trees this is a repair that switches itself off when it is not needed, not a general gain. The networks still gain 1.6 W [1.2, 1.9] there.

It also makes models portable. Networks trained on Array 13 and used on Array 19 without retraining are 27% worse than retrained ones; with online correction at full strength they are 4% worse. (Development, not planned beforehand.)

## 6. The network earns its place, but not because of its attention

Blending the trees with a second tree model gains almost nothing (0.6 W), and neither does a linear network (DLinear, 0.0 W). Every other network gains 3.5 to 5.3 W on Array 13, because it makes different mistakes: a Transformer 5.3 W, a TCN 4.9 W, dual attention 4.5 to 5.0 W, a plain GRU 3.9 W, PatchTST, CNN-GRU and LSTM 3.5 to 3.7 W (three fits each, [table](../tables/networks_in_the_system.csv)). Part of this comes from the weather history the networks read: a plain GRU that sees nothing but power gains 2.1 instead of 3.9 W on Array 13 and 3.0 instead of 4.0 W on Array 19. The networks matter most for the longer lead times: the validation years give them 25 to 40% of the weight 15 minutes ahead and 70 to 80% 60 minutes ahead. Dual attention belongs to the leading group, with or without a weather state, but is not special: the Transformer does slightly better in this role (0.7 W [0.3, 1.2]), and on Array 19 dual attention is no better than a plain GRU.

As a single fit, no network beats the boosted trees on Array 13: the best reach 185 to 189 W, the trees 177 W and 170 W ([figure](../figures/model_comparison.png)). Five networks that also see the latest reading, averaged and recalibrated, do beat the recalibrated trees, by 2.9 W [0.9, 4.7] on Array 13 and 2.0 W [1.1, 2.9] on Array 19. This is not a matter of tuning. The networks are somewhat too small: twice the width lowers their error by 4 to 5 W (dual attention 187 to 183 W with twenty fits, plain GRU 193 to 188 W with five), of which 1.7 to 2.2 W remain after recalibration. Four times the width brings no more, and other learning rates do not help. In the combined system networks of twice the width gain 1.4 to 1.5 W. Deeper or shallower trees and a higher learning rate do not improve the trees either ([tuning](../tables/other_networks_and_tuning.csv), [width](../tables/network_width_in_the_system.csv)).

Taking one part away at a time shows what matters ([figure](../figures/what_each_part_adds.png), [table](../tables/what_each_part_adds.csv)). Without online recalibration the system loses 8.1 W on Array 13 and 0.8 W on Array 19, without the networks 6.1 and 4.2 W, without the latest reading 5.0 and 4.2 W, without the trees 3.2 and 2.2 W. One network instead of five, equal weights, or fixed recalibration settings each cost about 1 W or less.

**No weather station is needed for most of the gain.** A simple version that reads nothing but the array's own power, with one plain GRU, equal weights and fixed settings, has an MAE of 166.7 W on Array 13 and 137.6 W on Array 19. That is 12% and 6% below the proposed network, which needs irradiance, temperature and humidity. (Development, not planned beforehand.)

## 7. Weather sensors are a weak point

![Increase in error under simulated faults of the weather sensors](../figures/sensor_faults.png)

For 18 days in June and July 2016 the weather logger wrote zeros. The MAE of the trees that use weather rose by 162 W [114, 210] compared with power-only trees, against no difference on normal days. The proposed model, with weather in its attention, suffered 27 W [23, 32] more than the same model with weather only at the output. Power-only models were not affected.

A fault of the array fools the weather inputs the other way round. When Array 19 stood still for nine days in August 2021 (finding 4), the interval trees that saw the sunshine were worse than those that saw only power. A system in use needs a check that the array and the sensors tell the same story.

## 8. No model sees cloud coming from local history alone

Fifteen and thirty minutes ahead, every model finds only about 6% of the large departures from the clear-sky curve; sixty minutes ahead, 35 to 39%. Doing better needs information from outside the site, such as sky cameras or satellite images.

## 9. More years of training data help, most of all the newest one

From one to five training years the error falls by 11% for the proposed network, 8% for the boosted trees and 3% for ridge regression ([figure](../figures/training_years.png)). Most of the gain comes with the first three years. (Development.)

Training the trees once more after adding the newest year, which otherwise only serves for choosing settings, lowers their error by 4.9 W [4.1, 5.7] on Array 13 and by 1.7 W on Array 19 (98.75% interval [1.3, 2.1]; **reproduced**). On the drifting array this overlaps with online recalibration: 170.5 W without either, 166.0 W with recalibration, 165.6 W with the refit, 163.1 W with both. In use, a system like this should be trained again every year.

## What these results do not show

- Both arrays are at one desert site. Nothing here has been tested in a cloudier climate.
- The reserved years are used up. A new idea needs new data to be confirmed: 2024 and later, or another site.
- The intervals are slightly too narrow when a year is harder than the year before (87 to 89% instead of 90% in 2020–2022).
- The proposed network beats the corrected reference on the healthy array (146 against 160 W). On the drifting one the two are level in MAE (189 against 188 W), although the network makes fewer large errors there (RMSE 373 against 410 W).
