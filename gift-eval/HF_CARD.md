---
license: apache-2.0
library_name: pytorch
pipeline_tag: time-series-forecasting
tags: [time-series, forecasting, gift-eval, deep-learning]
---
# Atlas-TS on GIFT-Eval (ParadoxAI Lab)

Atlas-TS is a small forecaster (__PARAMS__ parameters per model, under the 10M cap) **trained from scratch on each GIFT-Eval configuration's own training split only**: no pretraining, no external data, no test-period data (leaderboard type `deep-learning`, `testdata_leakage: No`). Each configuration's forecast is the average of the quantiles of three seed models.

This repository holds the **exact weights of the run submitted to the GIFT-Eval leaderboard** ([SalesforceAIResearch/gift-eval#293](https://github.com/SalesforceAIResearch/gift-eval/pull/293), under review), with its training log and result files.

## Results: all 97 configurations

Official splits, prediction lengths and rolling test windows; multivariate datasets forecast per variate; metrics from `evaluate_model(..., axis=None, mask_invalid_label=True, allow_nan_forecast=False)`. Scores relative to Seasonal Naive, geometric mean over configurations (lower is better; 1.0 = Seasonal Naive):

| | configurations | MASE (rel.) | CRPS (rel.) |
|---|---|---|---|
| **All** | **97** | **0.810** | **0.559** |
| short | 55 | 0.771 | 0.579 |
| medium | 21 | 0.827 | 0.520 |
| long | 21 | 0.900 | 0.547 |

Lower than Seasonal Naive on MASE in 77 of 97 configurations, and on CRPS in 94 of 97.

By domain:

| domain | configurations | MASE (rel.) | CRPS (rel.) |
|---|---|---|---|
| Econ/Fin | 6 | 0.832 | 0.781 |
| Energy | 32 | 0.971 | 0.701 |
| Healthcare | 5 | 0.523 | 0.488 |
| Nature | 15 | 0.812 | 0.421 |
| Sales | 4 | 0.737 | 0.440 |
| Transport | 15 | 0.672 | 0.501 |
| Web/CloudOps | 20 | 0.784 | 0.511 |

<details><summary>Every configuration (MASE, CRPS, and both relative to Seasonal Naive)</summary>

| configuration | MASE | CRPS | MASE / SN | CRPS / SN |
|---|---|---|---|---|
| bitbrains_fast_storage/5T/long | 1.4820 | 0.6313 | 1.304 | 0.536 |
| bitbrains_fast_storage/5T/medium | 1.2740 | 0.6207 | 1.044 | 0.518 |
| bitbrains_fast_storage/5T/short | 1.0375 | 0.4294 | 0.913 | 0.355 |
| bitbrains_fast_storage/H/short | 1.4157 | 0.6163 | 1.090 | 0.603 |
| bitbrains_rnd/5T/long | 4.4850 | 0.7220 | 1.281 | 0.614 |
| bitbrains_rnd/5T/medium | 5.1357 | 0.6148 | 1.131 | 0.526 |
| bitbrains_rnd/5T/short | 2.6082 | 0.4536 | 1.323 | 0.412 |
| bitbrains_rnd/H/short | 7.4020 | 0.6311 | 1.226 | 0.508 |
| bizitobs_application/10S/long | 3.0655 | 0.0534 | 0.956 | 1.167 |
| bizitobs_application/10S/medium | 1.7642 | 0.0224 | 0.655 | 0.524 |
| bizitobs_application/10S/short | 1.1994 | 0.0131 | 0.535 | 0.377 |
| bizitobs_l2c/5T/long | 0.7353 | 0.3280 | 0.506 | 0.506 |
| bizitobs_l2c/5T/medium | 0.6012 | 0.2563 | 0.483 | 0.492 |
| bizitobs_l2c/5T/short | 0.2692 | 0.0736 | 0.273 | 0.281 |
| bizitobs_l2c/H/long | 0.8938 | 0.3994 | 0.627 | 0.424 |
| bizitobs_l2c/H/medium | 0.6941 | 0.3311 | 0.460 | 0.366 |
| bizitobs_l2c/H/short | 0.6131 | 0.2862 | 0.505 | 0.549 |
| bizitobs_service/10S/long | 1.6111 | 0.0581 | 1.178 | 1.088 |
| bizitobs_service/10S/medium | 1.1969 | 0.0295 | 0.906 | 0.619 |
| bizitobs_service/10S/short | 0.8446 | 0.0160 | 0.689 | 0.401 |
| car_parts/M/short | 1.0020 | 1.0690 | 0.834 | 0.621 |
| covid_deaths/D/short | 35.8669 | 0.0777 | 0.765 | 0.614 |
| electricity/15T/long | 1.0884 | 0.0927 | 0.935 | 0.823 |
| electricity/15T/medium | 1.0145 | 0.0897 | 0.882 | 0.796 |
| electricity/15T/short | 1.2119 | 0.1070 | 0.706 | 0.649 |
| electricity/D/short | 1.8257 | 0.0814 | 0.919 | 0.783 |
| electricity/H/long | 1.4063 | 0.1000 | 0.923 | 0.652 |
| electricity/H/medium | 1.2920 | 0.0909 | 0.928 | 0.713 |
| electricity/H/short | 1.0686 | 0.0791 | 0.787 | 0.748 |
| electricity/W/short | 1.5635 | 0.0536 | 0.748 | 0.540 |
| ett1/15T/long | 1.1870 | 0.2732 | 0.997 | 0.803 |
| ett1/15T/medium | 1.1618 | 0.2706 | 0.978 | 0.841 |
| ett1/15T/short | 0.7949 | 0.1817 | 0.851 | 0.753 |
| ett1/D/short | 1.9134 | 0.3382 | 1.076 | 0.828 |
| ett1/H/long | 1.5566 | 0.3065 | 1.053 | 0.651 |
| ett1/H/medium | 1.3541 | 0.2779 | 0.864 | 0.639 |
| ett1/H/short | 0.9288 | 0.2050 | 0.950 | 0.853 |
| ett1/W/short | 1.2777 | 0.2255 | 0.722 | 0.723 |
| ett2/15T/long | 0.9760 | 0.0970 | 0.964 | 0.731 |
| ett2/15T/medium | 0.9520 | 0.0950 | 0.906 | 0.765 |
| ett2/15T/short | 0.8655 | 0.0745 | 0.811 | 0.773 |
| ett2/D/short | 1.8609 | 0.1475 | 1.339 | 0.962 |
| ett2/H/long | 1.1708 | 0.1106 | 1.038 | 0.532 |
| ett2/H/medium | 1.2149 | 0.1160 | 0.981 | 0.623 |
| ett2/H/short | 0.8172 | 0.0704 | 0.885 | 0.791 |
| ett2/W/short | 3.9686 | 0.3381 | 5.098 | 2.529 |
| hierarchical_sales/D/short | 0.8159 | 0.6291 | 0.719 | 0.362 |
| hierarchical_sales/W/short | 0.7415 | 0.3635 | 0.723 | 0.437 |
| hospital/M/short | 0.7824 | 0.0572 | 0.850 | 0.916 |
| jena_weather/10T/long | 0.6812 | 0.0675 | 0.895 | 0.284 |
| jena_weather/10T/medium | 0.6802 | 0.0690 | 0.950 | 0.326 |
| jena_weather/10T/short | 0.3337 | 0.0359 | 0.449 | 0.231 |
| jena_weather/D/short | 1.2542 | 0.0640 | 0.797 | 0.304 |
| jena_weather/H/long | 1.3395 | 0.1031 | 1.057 | 0.246 |
| jena_weather/H/medium | 0.9112 | 0.0648 | 1.025 | 0.189 |
| jena_weather/H/short | 0.5941 | 0.0600 | 0.822 | 0.389 |
| kdd_cup_2018/D/short | 1.2079 | 0.3642 | 0.807 | 0.540 |
| kdd_cup_2018/H/long | 1.0856 | 0.4804 | 0.813 | 0.513 |
| kdd_cup_2018/H/medium | 1.1340 | 0.4480 | 0.794 | 0.590 |
| kdd_cup_2018/H/short | 1.0956 | 0.4478 | 0.817 | 0.818 |
| loop_seattle/5T/long | 0.9137 | 0.0822 | 0.731 | 0.647 |
| loop_seattle/5T/medium | 0.8688 | 0.0773 | 0.753 | 0.659 |
| loop_seattle/5T/short | 0.6115 | 0.0534 | 0.802 | 0.660 |
| loop_seattle/D/short | 0.9951 | 0.0498 | 0.574 | 0.482 |
| loop_seattle/H/long | 1.0880 | 0.0716 | 0.704 | 0.383 |
| loop_seattle/H/medium | 1.0502 | 0.0706 | 0.709 | 0.436 |
| loop_seattle/H/short | 0.9879 | 0.0700 | 0.764 | 0.671 |
| m4_daily/D/short | 3.2447 | 0.0225 | 0.990 | 0.923 |
| m4_hourly/H/short | 1.1581 | 0.0277 | 0.971 | 0.737 |
| m4_monthly/M/short | 0.9842 | 0.0968 | 0.781 | 0.794 |
| m4_quarterly/Q/short | 1.2300 | 0.0795 | 0.768 | 0.811 |
| m4_weekly/W/short | 2.0676 | 0.0402 | 0.744 | 0.660 |
| m4_yearly/A/short | 3.0610 | 0.1078 | 0.772 | 0.786 |
| m_dense/D/short | 0.6716 | 0.0639 | 0.402 | 0.281 |
| m_dense/H/long | 0.7890 | 0.1245 | 0.534 | 0.297 |
| m_dense/H/medium | 0.7932 | 0.1242 | 0.505 | 0.329 |
| m_dense/H/short | 0.8233 | 0.1361 | 0.553 | 0.495 |
| restaurant/D/short | 0.6829 | 0.2588 | 0.679 | 0.382 |
| saugeen/D/short | 2.8006 | 0.3476 | 0.821 | 0.594 |
| saugeen/M/short | 0.8019 | 0.3485 | 0.821 | 0.783 |
| saugeen/W/short | 1.6012 | 0.5031 | 0.804 | 0.685 |
| solar/10T/long | 0.9050 | 0.3460 | 1.039 | 0.513 |
| solar/10T/medium | 1.0010 | 0.3851 | 1.080 | 0.588 |
| solar/10T/short | 0.9312 | 0.4730 | 0.842 | 0.550 |
| solar/D/short | 0.9873 | 0.2818 | 0.854 | 0.504 |
| solar/H/long | 1.0745 | 0.4480 | 1.003 | 0.416 |
| solar/H/medium | 0.9960 | 0.3707 | 1.065 | 0.392 |
| solar/H/short | 1.0065 | 0.3786 | 1.057 | 0.640 |
| solar/W/short | 0.9697 | 0.1504 | 0.660 | 0.717 |
| sz_taxi/15T/long | 0.6356 | 0.2430 | 0.920 | 0.568 |
| sz_taxi/15T/medium | 0.5787 | 0.2202 | 0.811 | 0.581 |
| sz_taxi/15T/short | 0.5686 | 0.2102 | 0.744 | 0.681 |
| sz_taxi/H/short | 0.5899 | 0.1434 | 0.799 | 0.671 |
| temperature_rain/D/short | 1.4054 | 0.5865 | 0.699 | 0.463 |
| us_births/D/short | 0.3079 | 0.0155 | 0.165 | 0.129 |
| us_births/M/short | 0.4653 | 0.0104 | 0.612 | 0.619 |
| us_births/W/short | 0.9348 | 0.0118 | 0.598 | 0.613 |

</details>

CRPS here is GIFT-Eval's `mean_weighted_sum_quantile_loss`. Seasonal Naive values are from `results/seasonal_naive/` in the GIFT-Eval repository. These are the scores of one completed test run; no claim of rank is made here, as the leaderboard maintainers have not reviewed the submission yet.

## Reproducibility

* **From these weights (exact):** `eval_from_weights.py` reproduces the reported scores without retraining. Checked for bizitobs_application and bizitobs_service, medium and long: identical to 6 decimals.
* **By retraining (exact in the same environment):** three from-scratch reruns on Kaggle T4 (PyTorch 2.11.0+cu130, gluonts 0.17.0, gift-eval installed with `--no-deps`) gave exactly the submitted MASE, with the same context length and stopping step for every seed. The GIFT-Eval maintainers saw different numbers on bizitobs_application in their own environment; training on this small dataset is sensitive to hardware and library versions (early stopping). Details: [the pull request](https://github.com/SalesforceAIResearch/gift-eval/pull/293).

```bash
git clone https://github.com/paradoxailab/paradox-world-model && cd paradox-world-model/gift-eval
huggingface-cli download PARADOXAIlabs/atlas-ts-gifteval --local-dir atlas-ts-gifteval
python eval_from_weights.py --weights atlas-ts-gifteval/weights --configs bizitobs_application/10S/medium
```

## Files

* `weights/<config>.pt`: `{config, cfg, freq, code_commit, state_dicts[3]}`, one file per configuration
* `train_log.jsonl`: per configuration, the context lengths tried and their holdout loss, the one chosen, and for every seed its best holdout loss, steps run and seconds
* `all_results.csv`, `config.json`: the files in the pull request
* `SHA256SUMS`

Run: Kaggle notebook [anupam16singh/gifteval-kaggle](https://www.kaggle.com/code/anupam16singh/gifteval-kaggle), version 2, T4 GPU, code commit `110f9b4`. Code, notebook and pre-registration: [paradox-world-model/gift-eval](https://github.com/paradoxailab/paradox-world-model/tree/main/gift-eval).

ParadoxAI Lab — Anupam Singh and Aditya Kumar
