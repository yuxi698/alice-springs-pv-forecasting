# Figures

All errors are daytime errors in W. Array 13 is rated 5.25 kW, Array 19 5.04 kW. The four figures of the other sites, at the end, give errors in percent of the rating of each array.

### Combined system

Steps from the proposed network to the combined system on both arrays, 2017–2019. The axes do not start at zero.

![Combined system](combined_system.png)

### Original hypothesis

The idea the project started from, in every setting it was tested in: the proposed network against the same network with the weather state only at the output, 95% intervals. Negative values mean that the weather state in the attention helps. (a) As trained. (b) After online recalibration. No interval excludes zero.

![Original hypothesis](original_hypothesis.png)

### Final test

The final test on 2020–2022: eleven tests written down first, with 99.55% intervals. Dark grey: size predicted beforehand. Light grey: range in which the state from power counts as good enough.

![Final test](final_test.png)

### Example days

Three days of 2018 on Array 13: forecasts of the boosted trees with the newest reading and their 90% intervals by forecast level and weather state. For each weather state, among the days on which at least 70% of the daytime forecasts are in that state (60% for overcast), the day with the median error, taken as the mean absolute error of that forecast 15 and 60 minutes ahead. For illustration only.

![Example days](example_days.png)

### Interval methods

90% prediction intervals by method, both arrays, 2017–2019. (a) Interval score; the axis does not start at zero. (b) Coverage when cloud is variable.

![Interval methods](interval_methods.png)

### Promised power

Power promised 15 to 60 minutes ahead when 95% of the promises must be kept, both arrays, 2017–2019. (a) Share of promises kept when cloud is variable; the axis does not start at zero. (b) Cost against the proposed network (here "original network") with one margin, with 95% intervals. Cost is the power left unpromised plus 19 times the power missing. The text of finding 4 measures the cost against the combined system with one margin instead.

![Promised power](promised_power.png)

### Study design

Rolling evaluation. Each row is one test year with its five training years and its validation year. The final years were opened twice, each time with the tests written down first.

![Study design](study_design.png)

### Array13 shading

Output of Array 13 relative to Array 19, per kWp. (a) Monthly ratio. (b) Loss in May to July by hour of day, records with at least 100 W/m² of irradiance; cells below 5% are not labelled.

![Array13 shading](array13_shading.png)

### Model comparison

Daytime MAE of all model families, test years 2017–2019. The axis starts at 150 W.

![Model comparison](model_comparison.png)

### Error by lead time

Daytime MAE by lead time, test years 2017–2019. The proposed network is the mean of five single fits.

![Error by lead time](error_by_lead_time.png)

### Final test inputs

First opening of the final years 2020–2022: which inputs help the trees, Array 13. Points are differences from the power-only trees, bars 95% intervals. *2023 is reported separately.

![Final test inputs](final_test_inputs.png)

### Weather history and model strength

Effect of 24 h of weather history on boosted trees, by number of trees and by test year. Bars are 95% intervals.

![Weather history and model strength](weather_history_and_model_strength.png)

### Attention contrasts

Effect of each design choice in the dual-attention GRU, 20 seeds per variant. Bars are intervals widened for the number of tests in each family.

![Attention contrasts](attention_contrasts.png)

### Attention by weather

Effect of the weather state in each attention by situation and lead time, twenty seeds per variant, 2017–2019, as trained. Bars are 95% intervals widened for the 48 comparisons. Negative values mean that the state helps.

![Attention by weather](attention_by_weather.png)

### State and attention

What the weather state does in trained networks, mean of ten networks and of 2017–2019. (a) Share of the time weight on the last three hours, by weather state. (b) Mean absolute change of the forecast of the proposed network when its attention is given another state. (c) Share of the time weight that differs between two lead times, proposed network.

![State and attention](state_and_attention.png)

### Weather states

The three weather states in 2018. (a, b) States as in the proposed network, from absolute irradiance. (c, d) States from irradiance relative to a clear sky. (e) One day with both. That *overcast* state contains many clear hours with a low sun.

![Weather states](weather_states.png)

### Runs and years

Daytime MAE of twenty training runs per variant and test year. The spread between runs is larger than the differences between variants.

![Runs and years](runs_and_years.png)

### Attention weights

(a) Increase in MAE when attention weights are replaced after training, with 95% intervals. (b) Time weights of ten networks that differ only in the random seed.

![Attention weights](attention_weights.png)

### Errors by situation

Array 13: daytime MAE by situation at the time of the forecast, mean of 2017–2019. The proposed network is the mean of five single fits, the boosted trees are those with the newest reading. The six situations are defined in the methods, section 2; [this table](../tables/errors_by_weather_and_lead_time.csv) gives the numbers for every model and the share of cases in each situation. The figure shows 15 and 60 minutes ahead; 30 and 45 minutes are in the table only.

![Errors by situation](errors_by_situation.png)

### Intervals by weather state

90% prediction intervals of the boosted trees, 2015–2019. (a) Coverage by weather state. (b) Interval score.

![Intervals by weather state](intervals_by_weather_state.png)

### Coverage and fallback

(a) Of the moments with 24 complete hours of power, the share at which the weather history is missing, so that the combined system cannot be run. (b) MAE in these gaps for the simple power-only version and for clear-sky persistence.

![Coverage and fallback](coverage_and_fallback.png)

### Second array

The planned tests on Array 19 next to the same quantities on Array 13, 2017–2019.

![Second array](second_array.png)

### Sensor faults

Increase in MAE under simulated faults of the weather sensors, 2017–2019, with 95% intervals.

![Sensor faults](sensor_faults.png)

### Array stops

Stops of the array. (a) Power of both arrays on one day; Array 13 stops several times. (b) MAE of the combined system with all cases and without those within an hour of a stop; the axis does not start at zero.

![Array stops](array_stops.png)

### Error by month and hour

Mean error of the 60-minute forecast by month and hour in 2018, before and after online recalibration. Array 13.

![Error by month and hour](error_by_month_and_hour.png)

### Input contributions

Mean absolute contribution of each input to the forecasts of the boosted trees (TreeSHAP). (a) Power-only model, by age of the reading, logarithmic scale. (b) Model with all inputs.

![Input contributions](input_contributions.png)

### History length

MAE of the boosted trees by hours of power history.

![History length](history_length.png)

### Training years

MAE by years of training data, mean of the test years 2017–2019. The axis does not start at zero.

![Training years](training_years.png)

### What each part adds

Increase in MAE when one part of the combined system is removed or simplified, with 95% intervals, both arrays, 2017–2019. The four simplifications are: no weather data, one network, equal weights, fixed recalibration.

![What each part adds](what_each_part_adds.png)

### Errors by month

Daytime MAE by month, mean of 2017–2019 and of 15, 30 and 60 minutes ahead. The labels give the change in July and in November.

![Errors by month](errors_by_month.png)

### Network diagram

The proposed network and the three places where the weather state can enter. The idea the project started from concerns places 1 and 2.

![Network diagram](network_diagram.png)

### System diagram

The combined system: two recalibrated forecasts, their weighted mean, and an interval whose width follows the weather state. The interval is aimed at 90% of the cases; finding 4 gives what it covered.

![System diagram](system_diagram.png)

### Other sites tests

The five tests at the three arrays of the other sites. (a) Change in daytime MAE, in percent of the error of the model it is compared with; inside the grey band of ±1% the proposed network and its twin count as no different in practice. (b) Change in the interval score of 90% intervals when the margins follow the weather state. The lines are the intervals of the plans: 99.5% at Yulara, 99% at Golden. [Table](../tables/other_sites_tests.csv).

![Other sites tests](other_sites_tests.png)

### Other sites errors

Daytime MAE of five models at the two Alice Springs arrays and at the three arrays of the other sites, in percent of the rating of each array, mean of 15, 30 and 60 minutes. Each panel has its own scale. [Table](../tables/other_sites_and_alice_springs.csv).

![Other sites errors](other_sites_errors.png)

### Other sites intervals

Coverage of 90% intervals around the combined system at the other sites, over all daytime targets and in hours of variable cloud, for three ways of setting the margins. The dashed line is the intended 90%. Mean of the test years with a verdict. [Table](../tables/other_sites_intervals.csv).

![Other sites intervals](other_sites_intervals.png)

### Other sites golden by month

Golden: daytime MAE by calendar month in 2017 to 2021, in percent of the rating. [Table](../tables/other_sites_by_month.csv).

![Other sites golden by month](other_sites_golden_by_month.png)
