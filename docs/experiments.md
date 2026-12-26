# What was run

Every fit stores its settings, a digest of the code, the hash of the raw data, its predictions and their hashes. Counts are finished fits.

| Group | Question | Models | Test years | Fits |
|---|---|---|---|---|
| Original question | Where should the weather state enter the network, what should describe it, which time encoding? | 17 variants of the dual-attention GRU and the plain GRU, 20 seeds each; again with a longer training limit where a network had not stopped; the main contrast once more with networks of twice the width | 2017–2019 | 1,379 |
| Latest reading and weather history | Which inputs matter for boosted trees, also when power arrives 5 or 10 minutes late? | 2×2 design and extensions, up to 3 seeds | 2014–2019 | 201 |
| Strength of the model | Does the value of weather history depend on how well power is modelled? | trees stopped at 100, 300, 1,000 rounds and with 12 history positions, with and without weather | 2015–2019 | 150 |
| Final test, first use | Do the two input effects hold on unseen years? | the 2×2 design, run once | 2020–2023 | 48 |
| Second array | Do the findings hold on Array 19? | trees, networks and quantile trees trained on Array 19; models of Array 13 applied to it | 2016–2019 | 119 |
| Combined system | Which networks join the trees? How do the models compare in 2015 and 2016, and what happens in the real logger outage of 2016? | networks with the latest reading, trees, baselines | 2015–2019 | 93 |
| Other networks | Is the result special to the GRU? | DLinear, LSTM, CNN-GRU, TCN, PatchTST, Transformer | 2017–2019 | 54 |
| Fairness checks | Size, learning rate, tree depth, history length, more inputs, refit with the newest year, quantile trees | trees, networks | 2015–2019 | 151 |
| Earlier runs | Baselines, learning curves by number of training years, history length, training on a single year | all | 2016–2019 | 378 |
| Final test, second use | Do the combined system, online recalibration and the intervals hold on unseen years, on both arrays? | trees, networks and quantile trees; eleven tests written down first | 2020–2023 | 248 |
| Cleaner weather state | Does the answer to the original question change when the weather state no longer contains the height of the sun? | state or statistics relative to a clear sky, at the output only or also in both attentions, 20 seeds each | 2017–2019 | 240 |
| Added after the first public version | Do the results depend on the random seed of the trees? Does the proposed network catch up when it gets the newest reading as well? | trees with and without the newest reading, four more seeds on Array 19 and two on Array 13; the proposed network with the newest reading, ten and five seeds | 2017–2019 | 81 |
| Other sites | Do five of the findings appear at Yulara and at Golden, with nothing tuned there? | four kinds of trees, the plain GRU, the attention network with and without the weather state in its attention and with the newest reading, quantile trees; fifteen tests written down first | Yulara 2022–2025, Golden 2017–2021 | 546 |

Total: 3,688 fits. The 3,142 at Alice Springs took 41 hours of computing, the 546 at the other sites 6 hours.

Without any training: further checks added after the first public version (both attention routes for each time code, the eleven final tests with one year left out and with ten times the draws, coverage with intervals, corrections of the quantile trees, forecasts issued and scored, time stamps against the sun, the outage of 2016 day by day) and for version 1.2 (time stamps between the channels and at three dates, the eleven final tests with one year left out and with other block lengths, calibration on last year's test errors, the inputs of the outage probe, Array 19 in 2021 by lead time, forecasts that can be issued and those that can be scored, the names of the weather states by two rules, blocks of 28 days with more draws), replacement of the attention weights, swapped weather states, eleven simulated sensor faults, online recalibration, blending, prediction intervals and their coverage by year, ramps, errors by weather situation, forecasts without weather data, other block lengths, the records of faults and stops.
