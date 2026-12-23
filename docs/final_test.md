# The final test

The years 2020 to 2023 were kept back while the methods were designed. They were opened twice. Both times the tests, the decision rules and the expected sizes were written down first, and the code was frozen.

1. On 21 December 2026, on Array 13: do the newest five-minute reading and 24 hours of weather history help the trees? Result in [findings 2](findings.md#2-the-newest-reading-is-worth-more-than-a-day-of-weather-history).
2. On 23 December 2026, on both arrays: the eleven tests on this page. The years of Array 19 had never been opened before.

The years are now used up. A new idea has to be confirmed on data from 2024 on, or at another site.

## Written down before the second opening

*(Finished on 23 December 2026, 11:59 UTC. Translated from Chinese and shortened.)*

**Why a second time.** After the first use, four new things came out of the years 2015 to 2019: online recalibration, the combination of trees and networks, intervals that follow the weather state, and trees trained for quantiles. Their form and settings were chosen on those years, so they need years that played no part.

**Design.** Test years 2020, 2021 and 2022 count equally; 2023, with a third of the year missing, is reported separately. Five training years, one validation year. 248 fits, with the same settings as during development. The eleven tests share an error rate of 5%, so each uses a 99.55% interval. Weeks of dates are resampled together.

**Rules.** A test is confirmed if the upper end of the interval is below zero. For the two tests of the state from power, it is confirmed if the upper end is below 2% of the score of the state from irradiance. If a year has fewer than 17,500 cases it leaves the main analysis. A failed fit is repeated with the same settings and seed. No test, year or limit is changed because of a result, and whatever is not confirmed is reported as not confirmed.

## Result

![Eleven tests: predicted range and result](../figures/final_test.png)

| | Array | Test | Predicted, W | Result, W | Verdict |
|---|---|---|---|---|---|
| 1 | 13 | trees recalibrated online (error) | −2 to −6 | −2.5 [−4.2, −0.8] | confirmed |
| 2 | 13 | networks added to the recalibrated trees (error) | −3 to −7 | −6.1 [−7.3, −4.8] | confirmed |
| 3 | 19 | the same | −3 to −5 | −2.6 [−3.7, −1.1] | confirmed, smaller than predicted |
| 4 | 13 | interval width by weather state (interval score) | −300 to −500 | −446 [−507, −386] | confirmed |
| 5 | 19 | the same | −350 to −550 | −458 [−519, −387] | confirmed |
| 6 | 13 | state from power instead of irradiance (interval score) | no worse than +26 | −10 [−24, 5] | confirmed |
| 7 | 19 | the same | no worse than +25 | −16 [−54, 7] | confirmed |
| 8 | 13 | quantile trees (interval score) | −80 to −230 | −113 [−152, −76] | confirmed |
| 9 | 19 | the same | −70 to −150 | −131 [−178, −54] | confirmed |
| 10 | 13 | last-hour irradiance added to the quantile trees (interval score) | −25 to −90 | −68 [−82, −53] | confirmed |
| 11 | 19 | the same | −40 to −100 | −41 [−69, +19] | **not confirmed** |

**Why the last one failed.** From 17 to 25 August 2021 Array 19 delivered almost nothing in full sun, while Array 13 next to it worked normally. Trees that saw the sunshine kept expecting power. Without these nine days and the day after, the difference is −59 W [−72, −47]. This was looked up after the result was known, so the verdict stays.

In 2023 all eleven differences have the same sign.
