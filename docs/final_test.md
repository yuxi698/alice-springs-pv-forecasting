# The final test

The years 2020 to 2023 were kept back while the methods were designed. They were opened twice. Both times the tests, the decision rules and the expected sizes were written down first, and the code was frozen. These are the author's own records: files with time stamps, not registered with a third party. This repository was created after the second opening, so the order cannot be checked from outside. The [methods](methods.md) give the times and the hashes of the two files (section 8, *Order of work*).

1. On 21 December 2026, on Array 13: do the newest five-minute reading and 24 hours of weather history help the trees? Result in [findings 2](findings.md#2-the-newest-reading-is-worth-more-than-a-day-of-weather-history).
2. On 23 December 2026, on both arrays: the eleven tests on this page. The years of Array 19 had never been opened before.

**What was known at the second opening.** For Array 19, nothing: its years 2020 to 2023 had never been read, and no model had been trained or scored on them. For Array 13 the first opening had shown the errors of four tree models in 2020 to 2022: with and without the newest reading, with and without 24 hours of weather. The combined system was designed afterwards on 2015 to 2019 only, but with these numbers known, and it uses the same trees. So the six tests on Array 13 are a second use of these years and count for less than the five on Array 19.

The years are now used up. A new idea has to be confirmed on data from 2024 on, or at another site.

## Written down before the second opening

*(Finished on 23 December 2026, 11:59 UTC. Translated from Chinese and shortened.)*

**Why a second time.** After the first use, four new things came out of the years 2015 to 2019: online recalibration, the combination of trees and networks, intervals that follow the weather state, and trees trained for quantiles. Their form and settings were chosen on those years, so they need years that played no part.

**Design.** Test years 2020, 2021 and 2022 count equally; 2023, with a third of the year missing, is reported separately. Five training years, one validation year. 248 fits, with the same settings as during development. The eleven tests share an error rate of 5%, so each uses a 99.55% interval. Weeks of dates are resampled together.

**Rules.** A test is confirmed if the upper end of the interval is below zero. For the two tests of the state from power, it is confirmed if the upper end is below 2% of the score of the state from irradiance. If a year has fewer than 17,500 cases it leaves the main analysis. A failed fit is repeated with the same settings and seed. No test, year or limit is changed because of a result, and whatever is not confirmed is reported as not confirmed.

## Result

![Eleven tests: predicted range and result](../figures/final_test.png)

| | Array | Test | Predicted, W | Result, W | Verdict | Use of the years |
|---|---|---|---|---|---|---|
| 1 | 13 | trees recalibrated online (error) | −2 to −6 | −2.5 [−4.2, −0.8] | confirmed | second |
| 2 | 13 | networks added to the recalibrated trees (error) | −3 to −7 | −6.1 [−7.3, −4.8] | confirmed | second |
| 3 | 19 | the same | −3 to −5 | −2.6 [−3.7, −1.1] | confirmed, smaller than predicted | first |
| 4 | 13 | interval width by weather state (interval score) | −300 to −500 | −446 [−507, −386] | confirmed | second |
| 5 | 19 | the same | −350 to −550 | −458 [−519, −387] | confirmed | first |
| 6 | 13 | state from power instead of irradiance (interval score) | no worse than +26 | −10 [−24, 5] | confirmed | second |
| 7 | 19 | the same | no worse than +25 | −16 [−54, 7] | confirmed | first |
| 8 | 13 | quantile trees (interval score) | −80 to −230 | −113 [−152, −76] | confirmed | second |
| 9 | 19 | the same | −70 to −150 | −131 [−178, −54] | confirmed | first |
| 10 | 13 | last-hour irradiance added to the quantile trees (interval score) | −25 to −90 | −68 [−82, −53] | confirmed | second |
| 11 | 19 | the same | −40 to −100 | −41 [−69, +19] | **not confirmed** | first |

**The last one is sensitive to one event.** From 17 to 25 August 2021 Array 19 delivered almost nothing in full sun, while Array 13 next to it worked normally. Trees that saw the sunshine kept expecting power: on the eight days from 18 to 25 August their intervals score 2,300 to 3,200 W worse per target than those of the power-only trees. The ten days from 17 to 26 August hold 2.6% of the targets of 2021 and add 54 W to the difference of that year, which is −0.4 W with them and −55 W without ([table](../tables/array19_august_2021_by_day.csv)). When these ten days are left out of the scoring of 2021 and nothing else is changed, the difference over the three years is −59 W [−72, −47], by year −70, −55 and −52 W. The models, their corrections and the validation data of the 2022 evaluation stay as they were. The day after the stop is left out too, because its forecasts still read the stop in their 24 hours of history. This was looked up after the result was known, so the verdict stays: not confirmed.

In 2023 all eleven differences have the same sign.

## Beyond the eleven tests

The protocol also named results that would be described without a verdict: the combined system against a single fit of the proposed network, the weather state in the attention, the newest reading on Array 19, the power-only version, quantile trees corrected per weather state, RMSE and the year 2023. Everything else that is reported for 2020 to 2022 was added after the years had been opened and is marked as such in the [evidence](evidence.md): the comparison with five averaged and recalibrated fits of the proposed network, the six years taken together, the cost of promised power, the coverage of the intervals by year and its causes.

## How far these results reach

The intervals come from resampling weeks of dates within each of the three years. They describe these three years and these fitted models. They are not intervals for other years, and two arrays in three years are not six independent trials.

**One year left out.** The table gives each estimate again with one year left out, and with the years weighted by their number of cases instead of equally. No intervals were computed for these columns and no verdict depends on them.

| | Array | Result, W | without 2020 | without 2021 | without 2022 | years weighted by cases | 2023 |
|---|---|---|---|---|---|---|---|
| 1 | 13 | −2.5 | −3.1 | −2.5 | −2.0 | −2.5 | −0.6 |
| 2 | 13 | −6.1 | −6.0 | −6.9 | −5.4 | −6.1 | −4.3 |
| 3 | 19 | −2.6 | −2.5 | −3.6 | −1.8 | −2.6 | −3.5 |
| 4 | 13 | −446 | −416 | −466 | −456 | −447 | −443 |
| 5 | 19 | −458 | −445 | −469 | −460 | −458 | −474 |
| 6 | 13 | −10 | −29 | −0.8 | +1.3 | −9 | −50 |
| 7 | 19 | −16 | −27 | −0.5 | −21 | −16 | −45 |
| 8 | 13 | −113 | −87 | −120 | −132 | −113 | −123 |
| 9 | 19 | −131 | −121 | −158 | −116 | −132 | −135 |
| 10 | 13 | −68 | −63 | −66 | −73 | −68 | −64 |
| 11 | 19 | −41 | −26 | −61 | −35 | −41 | −51 |

Every estimate keeps its sign, with one exception. For the state from power on Array 13 (test 6) the difference is +1.3 W without 2022, far below the limit of +26 W. Year by year it was +30, −27 and −31 W, so the state from power was not the better one in every year.

**More draws.** The tests used 10,000 draws, which leaves 23 draws beyond each end of a 99.55% interval. With 100,000 draws and another random seed no end of an interval moves by more than 2.6 W, or 7% of the half-width of its interval, and all eleven verdicts are the same ([table](../tables/final_tests_by_year.csv)).

**The limit of 2%.** The limits of +26 and +25 W in tests 6 and 7 are 2% of the score that the state from irradiance reached in the same years, so they are estimates as well. When the ratio of the two scores is resampled instead, its upper end is 1.004 on Array 13 and 1.005 on Array 19, against a limit of 1.02 ([table](../tables/state_from_power_as_ratio.csv)).

**The size of a year.** The rule on 17,500 cases counts all scored forecasts of a year, day and night. The years 2020 to 2022 have 31,709 to 33,228 of them on both arrays. The year 2023 has 23,275 and 23,171; the protocol had set it apart beforehand because a third of that year is missing ([table](../tables/cases_by_year.csv)).
