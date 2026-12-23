# Tables

All errors are daytime errors in W, and a difference is always the first model minus the second. `composite` and `mean_15_30_60` are the mean of the errors 15, 30 and 60 minutes ahead. `lo` and `hi` are the ends of the interval, 95% unless a column or the text gives another level. Columns named after a year hold the value of that test year.

| Table | Content |
|---|---|
| `systems_2017_2019`, `systems_2020_2023` | error of every system on both arrays |
| `final_test` | the eleven tests on 2020 to 2022 |
| `all_error_measures`, `definition_of_daytime` | other measures of error, other definitions of daytime |
| `system_against_wider_network` | the combined system against the proposed network of two widths |
| `design_choices_as_trained`, `design_choices_recalibrated`, `original_hypothesis_twice_the_width` | where the weather state enters the network, what describes it, which time code |
| `other_networks_and_tuning`, `networks_in_the_system`, `network_width_in_the_system` | other network families, width, learning rate, depth of the trees |
| `what_each_part_adds`, `refitted_trees`, `history_length`, `training_years` | parts of the system, refit with the newest year, hours of history, years of training |
| `interval_methods_array13`, `interval_methods_array19`, `quantile_trees`, `number_of_weather_states_array13`, `number_of_weather_states_array19` | prediction intervals |
| `promised_power`, `promised_power_cost` | how much power can be promised when 95% of the promises must be kept |
| `errors_by_season_month_hour`, `logger_failure_2016`, `winter_loss_by_hour_percent`, `data_by_year`, `size_and_speed` | where the errors come from, the data, the size of the models |

Short names: `HF0` trees with power history, `HF1` with the newest five-minute reading as well, `HF2` and `HF3` the same with 24 hours of weather. `P1` plain GRU, `A3` the proposed network, `A6` the same with the weather state only at the output; the others are listed under [variants](../docs/methods.md#3-models). `pv` at the end of a name means that the network sees only power. `SP` is clear-sky persistence.
