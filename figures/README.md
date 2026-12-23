# Figures

All errors are daytime errors in W. Array 13 is rated 5.25 kW, Array 19 5.04 kW.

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

Three days of 2018: for each weather type the day with the median error.

![Example days](example_days.png)

### Interval methods

90% prediction intervals by method, both arrays, 2017–2019. (a) Interval score; the axis does not start at zero. (b) Coverage when cloud is variable.

![Interval methods](interval_methods.png)

### Promised power

Power promised 15 to 60 minutes ahead when 95% of the promises must be kept, both arrays, 2017–2019. (a) Share of promises kept when cloud is variable; the axis does not start at zero. (b) Cost against the proposed network (here "original network") with one margin, with 95% intervals. Cost is the power left unpromised plus 19 times the power missing.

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

### Final test inputs

First opening of the final years 2020–2022: which inputs help the trees, Array 13. Points are differences from the power-only trees, bars 95% intervals. *2023 is reported separately.

![Final test inputs](final_test_inputs.png)

### Weather history and model strength

Effect of 24 h of weather history on boosted trees, by number of trees and by test year. Bars are 95% intervals.

![Weather history and model strength](weather_history_and_model_strength.png)

### Attention contrasts

Effect of each design choice in the dual-attention GRU, 20 seeds per variant. Bars are intervals widened for the number of tests in each family.

![Attention contrasts](attention_contrasts.png)

### Attention weights

(a) Increase in MAE when attention weights are replaced after training, with 95% intervals. (b) Time weights of ten networks that differ only in the random seed.

![Attention weights](attention_weights.png)

### Errors by situation

MAE by situation at the time of the forecast, 2017–2019.

![Errors by situation](errors_by_situation.png)

### Intervals by weather state

90% prediction intervals of the boosted trees, 2015–2019. (a) Coverage by weather state. (b) Interval score.

![Intervals by weather state](intervals_by_weather_state.png)

### Second array

The planned tests on Array 19 next to the same quantities on Array 13, 2017–2019.

![Second array](second_array.png)

### Sensor faults

Increase in MAE under simulated faults of the weather sensors, 2017–2019, with 95% intervals.

![Sensor faults](sensor_faults.png)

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

The combined system: two recalibrated forecasts, their weighted mean, and an interval whose width follows the weather state.

![System diagram](system_diagram.png)
