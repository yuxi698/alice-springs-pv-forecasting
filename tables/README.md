# Tables

All errors are daytime errors in W, and a difference is always the first model minus the second. `composite` and `mean_15_30_60` are the mean of the errors 15, 30 and 60 minutes ahead. `lo` and `hi` are the ends of the interval, 95% unless a column or the text gives another level. Columns named after a year hold the value of that test year.

| Table | Content |
|---|---|
| `systems_2017_2019`, `systems_2020_2023`, `references_2020_2023` | error of every system on both arrays. In `systems_2020_2023` the columns `model`, `fits` and `recalibrated_online` say what each row is; `references_2020_2023` holds persistence, clear-sky persistence and five averaged fits of the proposed network by year and lead time |
| `final_test`, `final_tests_by_year` | the eleven tests on 2020 to 2022; the same by year, with one year left out, with the years weighted by their cases, and with 100,000 draws |
| `cases_by_year` | forecasts that could be issued, forecasts that are scored, and daytime targets, by array and year from 2017 to 2023 |
| `array19_august_2021_by_day` | the interval scores of the two kinds of quantile trees on Array 19 around its stop in August 2021 |
| `all_error_measures`, `definition_of_daytime` | other measures of error, other definitions of daytime |
| `all_models` | every model at every lead time, with RMSE, bias, spread between fits, size and training time |
| `errors_by_weather_and_lead_time` | the main models in six kinds of weather at four lead times |
| `system_against_wider_network` | the combined system against the proposed network of two widths |
| `design_choices_as_trained`, `design_choices_recalibrated`, `original_hypothesis_twice_the_width` | where the weather state enters the network, what describes it, which time code |
| `design_choices_trained_to_the_end`, `design_choices_trained_to_the_end_recalibrated` | the same contrasts with every network trained until it stops (limit of 120 epochs instead of 40) |
| `attention_routes_by_time_code`, `width_of_the_band`, `proposed_network_six_years_by_year` | both attention routes together for each time code; which comparisons count as "no practical difference" with a band of 0.5, 1 or 2%; the proposed network against the same network without the state in its attention, year by year |
| `state_relative_to_clear_sky`, `state_relative_to_clear_sky_levels`, `state_relative_to_clear_sky_by_weather`, `weather_states` | the same question with a weather state that does not contain the height of the sun; what the states contain |
| `weather_in_attention_by_weather`, `what_the_attention_does`, `attention_by_state_relative_to_clear_sky` | effect of the weather state by weather and lead time; what the trained attention does with it |
| `six_years_together`, `six_years_every_seed_array13` | the main comparisons on 2017 to 2022 together, with the seeds that exist in every year and with all seeds |
| `other_networks_and_tuning`, `networks_in_the_system`, `network_width_in_the_system` | other network families, width, learning rate, depth of the trees |
| `tree_seeds`, `tree_seeds_effects`, `tree_seeds_by_year` | the trees and the combined system with five random seeds of the trees |
| `proposed_network_with_newest_reading`, `proposed_network_with_newest_reading_fits` | the proposed network when it also gets the newest five-minute reading (`A3l5`), against the networks of the combined system (`A6l5`) |
| `what_each_part_adds`, `refitted_trees`, `history_length`, `training_years` | parts of the system, refit with the newest year, hours of history, years of training |
| `interval_methods_array13`, `interval_methods_array19`, `intervals_by_forecast_level`, `quantile_trees`, `number_of_weather_states_array13`, `number_of_weather_states_array19` | prediction intervals; `intervals_by_forecast_level` adds margins by forecast level alone and the differences between the steps |
| `interval_coverage_with_intervals`, `small_groups`, `quantile_tree_corrections` | coverage with its number of targets and an interval from resampled weeks; how often a group was too small for margins of its own; corrections of the quantile trees, how many are negative and how often the two ends crossed |
| `interval_coverage_by_year`, `where_undercoverage_comes_from`, `calibration_with_split_validation_year`, `state_from_power_as_ratio` | coverage of the intervals by year, lead time and weather; calibration on a rolling year and without stops of the array; the validation year split in two; the limit of 2% as a ratio |
| `promised_power`, `promised_power_cost` | how much power can be promised when 95% of the promises must be kept |
| `coverage_and_fallback` | forecasts that cannot be issued without weather data, and the power-only way out |
| `block_length_and_dm_test`, `autocorrelation_of_daily_differences` | the main comparisons with other block lengths and a Diebold–Mariano test; how the daily differences in error depend on the days before |
| `newest_reading_by_year`, `night_and_day`, `large_changes_found` | the gain from the newest reading in every array-year; errors at night and by day; large changes of power and how many of them the models forecast (`frequency`: share of the daytime targets, `detected`: share found, `false_alarm_ratio`: share of the forecast changes that did not happen) |
| `time_stamps_against_the_sun` | by year, the shift in minutes at which a clear-sky curve fits the measured irradiance best on clear days; −2.5 is what end-of-interval stamps on an exact clock give |
| `unusual_records_by_year`, `without_moments_near_a_stop`, `comparisons_without_moments_near_a_stop` | failures of the weather station, stops of the arrays, results without them |
| `errors_by_season_month_hour`, `logger_failure_2016`, `logger_failure_2016_by_day`, `winter_loss_by_hour_percent`, `data_by_year`, `size_and_speed` | where the errors come from, the data, the size of the models |

Short names: `HF0` trees with power history, `HF1` with the newest five-minute reading as well, `HF2` and `HF3` the same with 24 hours of weather. `P1` plain GRU, `A3` the proposed network, `A6` the same with the weather state only at the output, `A6l5` and `A3l5` these two with the newest five-minute reading as well; `S` is the combined system and `HF1r` the recalibrated trees; the others are listed under [variants](../docs/methods.md#3-models). `pv` at the end of a name means that the network sees only power. `SP` is clear-sky persistence.

`data_by_year` counts each year on its own, so its first day has no forecast; the evaluation reads the 24 hours of history across the turn of the year, and `cases_by_year` gives its numbers.
