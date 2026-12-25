# Related work

The prior work that each choice leans on. This is a list, not a review. The bibliographic details of every entry were looked up on 23 December 2026, and the entries changed here on 24 December. For most papers only the abstract or the first pages were read.

## Closest prior work: these ideas are not new and must not be presented as new

| Idea in this project | Prior work | What is different here |
|---|---|---|
| Online recalibration (finding 5) | Bacher, Madsen and Nielsen (2009), Online short-term solar power forecasting, *Solar Energy* 83(10), 1772–1783, doi:10.1016/j.solener.2009.05.016. Clear-sky curve learned from the system's own power, model updated online | A much simpler correction (share of the median error of the last weeks at the same clock time) for a model that is already trained, tested on a drifting and on a healthy array |
| Correcting forecasts for shade from recent data | Kappler, Starosta, Munzke, Schwarz and Hiller (2024), Detection of shading for short-term power forecasting of photovoltaic systems using machine learning techniques, *EPJ Photovoltaics* 15, 17, doi:10.1051/epjpv/2024013. Day-ahead, hourly; shading ratio from inverter data and irradiance of the day before | No inverter data and no irradiance needed; 15 to 60 minutes ahead; multi-year test |
| Intervals grouped by situation (finding 4) | Renkema, Visser and AlSkaif (2024), Enhancing the reliability of probabilistic PV power forecasts using conformal prediction, *Solar Energy Advances* 4, 100059, doi:10.1016/j.seja.2024.100059. Grouped ("Mondrian") conformal prediction, day-ahead | Groups by weather state, 15 to 60 minutes ahead; a state from the array's own power does as well as one from an irradiance sensor |
| Attention inside a recurrent network, both over inputs and over time | Qin, Song, Chen, Cheng, Jiang and Cottrell (2017), A dual-stage attention-based recurrent neural network for time series prediction, *IJCAI-17*, 2627–2633, doi:10.24963/ijcai.2017/366 | The attention also sees a weather state; the tests here show that this does not help |

## Evaluation

| Choice | Reference |
|---|---|
| Results must be reported against a sound reference forecast | Yang et al. (2020), Verification of deterministic solar forecasts, *Solar Energy* 210, 20–37, doi:10.1016/j.solener.2020.04.019 |
| Long test periods give larger errors than short ones, combined models tend to win, and there are signs of cherry-picking in published errors. A direct argument for testing on whole years, several of them | Nguyen and Müsgens (2022), What drives the accuracy of PV output forecasts?, *Applied Energy* 323, 119603, doi:10.1016/j.apenergy.2022.119603 (180 papers) |
| Skill scores make studies comparable | Nguyen and Müsgens (2026), A meta-analysis of solar forecasting based on skill score, *Journal of Renewable and Sustainable Energy* 18, 026102, doi:10.1063/5.0300682 (2,068 publications screened, 500 full texts read, 5,277 observations taken from 250 studies). The preprint of 2022, arXiv:2208.10536, read 320 full texts and built a database of 4,687 points; cite the numbers of the version that is cited |
| Forecasting from the power history alone | Pedro and Coimbra (2012), Assessment of forecasting techniques for solar power production with no exogenous inputs, *Solar Energy* 86(7), 2017–2028, doi:10.1016/j.solener.2012.04.004 |
| Correcting forecasts after the model has run | Yang and van der Meer (2021), Post-processing in solar forecasting: Ten overarching thinking tools, *Renewable and Sustainable Energy Reviews* 140, 110735, doi:10.1016/j.rser.2021.110735 |
| The time base of the data of this site: steps of 30 minutes on 1 January 2010, 5 March 2010 and 25 August 2015 in the files as they were in October 2016, found by comparison with the irradiance measured at the airport. The files used here show no such step (methods, section 1) | Copper, Jongjenkit and Bruce (2016), Calculation of PV system degradation rates in a hot dry climate, Asia-Pacific Solar Research Conference, https://apvi.org.au/solar-research-conference/wp-content/uploads/2017/02/J-Copper-K.-Jongjenkit-and-A-Bruce_Calculation-of-PV-System-Degradation-Rates-in-a-Hot-Dry-Climate.pdf |
| Resampling blocks of days | Künsch (1989), The jackknife and the bootstrap for general stationary observations, *Annals of Statistics* 17(3), 1217–1241, doi:10.1214/aos/1176347265 |
| Showing "no practical difference" with a margin fixed beforehand | Lakens (2017), Equivalence tests: a practical primer for t tests, correlations, and meta-analyses, *Social Psychological and Personality Science* 8(4), 355–362, doi:10.1177/1948550617697177 |
| The best amount to promise is a quantile set by the ratio of the two costs, and knowing the uncertainty can be worth more than a better forecast ([figure](../figures/promised_power.png)) | Pinson, Chevallier and Kariniotakis (2007), Trading wind generation from short-term probabilistic forecasts of wind power, *IEEE Transactions on Power Systems* 22(3), 1148–1156, doi:10.1109/TPWRS.2007.901117 |
| Interval score | Gneiting and Raftery (2007), Strictly proper scoring rules, prediction, and estimation, *JASA* 102(477), 359–378, doi:10.1198/016214506000001437 |

## Methods

| Choice | Reference |
|---|---|
| Split conformal prediction | Lei, G'Sell, Rinaldo, Tibshirani and Wasserman (2018), Distribution-free predictive inference for regression, *JASA* 113(523), 1094–1111, doi:10.1080/01621459.2017.1307116 |
| Intervals from quantile models, corrected with held-out data | Romano, Patterson and Candès (2019), Conformalized quantile regression, *Advances in Neural Information Processing Systems* 32, 3543–3553, arXiv:1905.03222 |
| Weighted mean of two forecasts | Bates and Granger (1969), The combination of forecasts, *Operational Research Quarterly* 20(4), 451–468, doi:10.1057/jors.1969.103 |
| Boosted trees | Chen and Guestrin (2016), XGBoost: A scalable tree boosting system, *KDD '16*, 785–794, doi:10.1145/2939672.2939785 |
| Trees often beat networks on tabular data | Grinsztajn, Oyallon and Varoquaux (2022), Why do tree-based models still outperform deep learning on typical tabular data?, *Advances in Neural Information Processing Systems* 35 (NeurIPS 2022, Datasets and Benchmarks), doi:10.52202/068431-0037; preprint arXiv:2207.08815 |
| GRU | Cho et al. (2014), Learning phrase representations using RNN encoder–decoder for statistical machine translation, *EMNLP 2014*, 1724–1734, doi:10.3115/v1/D14-1179 |
| LSTM | Hochreiter and Schmidhuber (1997), Long short-term memory, *Neural Computation* 9(8), 1735–1780, doi:10.1162/neco.1997.9.8.1735 |
| Transformer | Vaswani et al. (2017), Attention is all you need, *Advances in Neural Information Processing Systems* 30, arXiv:1706.03762 |
| TCN | Bai, Kolter and Koltun (2018), An empirical evaluation of generic convolutional and recurrent networks for sequence modeling, arXiv:1803.01271 |
| PatchTST | Nie, Nguyen, Sinthong and Kalagnanam (2023), A time series is worth 64 words: Long-term forecasting with Transformers, *ICLR 2023*, arXiv:2211.14730 |
| DLinear | Zeng, Chen, Zhang and Xu (2023), Are Transformers effective for time series forecasting?, *AAAI-23* 37(9), 11121–11128, doi:10.1609/aaai.v37i9.26317 |
| Learned time encoding | Kazemi et al. (2019), Time2Vec: Learning a vector representation of time, arXiv:1907.05321 |
| Attention weights are not an explanation by themselves | Jain and Wallace (2019), Attention is not Explanation, *NAACL-HLT 2019*, 3543–3556, doi:10.18653/v1/N19-1357 |
| Contributions of inputs to tree forecasts | Lundberg et al. (2020), From local explanations to global understanding with explainable AI for trees, *Nature Machine Intelligence* 2, 56–67, doi:10.1038/s42256-019-0138-9 |

## Others who used the same site

Many papers forecast DKASC arrays with attention models. Two examples:

- Pian and Chen (2025), A high-precision short-term photovoltaic power forecasting model based on multivariate variational mode decomposition and gated recurrent unit-attention with crested porcupine optimizer-enhanced vector weighted average algorithm, *Sensors* 25(19), 5977, doi:10.3390/s25195977. A GRU with attention after signal decomposition.
- Song, Xiao, Chen and Madsen (2025), Probabilistic ultra-short-term solar photovoltaic power forecasting using natural gradient boosting with attention-enhanced neural networks, *Energy and AI* 20, 100496, doi:10.1016/j.egyai.2025.100496. A convolutional and bidirectional LSTM network with attention, then gradient boosting for the intervals, five minutes ahead (also reported by pv magazine Australia, 21 March 2025).

Their errors cannot be compared with the ones here directly: array, resolution, horizon, test period and the definition of daytime all differ. To say who is better, their test would have to be repeated on the same data.
