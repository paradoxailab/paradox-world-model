# All benchmarks

Every benchmark ParadoxAI Lab has run, with wins and losses side by side. Each line links to the result files it is
copied from. Pre-registered tests were fixed in this repository before they ran; live boards score every forecast from
its first issue, with no backfill. No result here is a claim of "best": read the losses with the wins.

| Benchmark | Model | What was compared | Result (wins and losses) | Status | Source |
|---|---|---|---|---|---|
| **GIFT-Eval** (Salesforce, 97 configurations) | Atlas-TS, trained from scratch per configuration (1.1–2.0M parameters) | Seasonal Naive baseline; leaderboard entry | MASE **0.810**, CRPS **0.559** relative to Seasonal Naive (geometric mean). Lower than Seasonal Naive on MASE in 77/97 and CRPS in 94/97; weakest domain Energy (MASE 0.971). Saved weights and three from-scratch reruns reproduce the scores exactly; the maintainers saw different numbers in their environment | Submitted, [under review](https://github.com/SalesforceAIResearch/gift-eval/pull/293) | [GIFT-Eval section](#gift-eval) · [weights](https://huggingface.co/PARADOXAIlabs/atlas-ts-gifteval) |
| **fev-bench** (AutoGluon, 100 tasks) | Atlas-TS, trained from scratch per task | 73 models on the official leaderboard: pretrained foundation models, task-specific deep models, statistical baselines | **61st of 73** on probabilistic forecasts (win rate 20.6%, skill 26.4%); **65th of 73** on point forecasts (win rate 19.6%, skill 13.4%). Far behind pretrained foundation models (Chronos-3 Large: 92% win rate). Ahead of every statistical baseline on win rate; among from-scratch models, ahead of PatchTST, DeepAR, CatBoost, LightGBM on probabilistic forecasts, behind TFT | **Merged** 27 Dec 2026 | [pull request](https://github.com/autogluon/fev/pull/271) · [runner](fev-bench/run_fev_shard.py) |
| **WEATHER-5K** (5,672 stations, 24 h) | Atlas-5K 10M / 25M | 9 foundation-model configurations + persistence (709 stations); PhysicsFormer; ECMWF-HRES | WIN **50/50** against the foundation models on the 2023 test and on fresh 2024–25 NOAA data; 25M error 17.0% below TimesFM 3.0. Beats PhysicsFormer and HRES on 4 of 5 variables; **loses on sea-level pressure** (+3.0% and +71%) | Done | [README](README.md#atlas-5k-10m-and-25m-on-weather-5k-2026-11-19) · [paper](atlas/paper4/Atlas5K_growth_preprint.pdf) |
| **Atlas-100M multi-domain** | Atlas-100M (98.6M) | Ten zero-shot opponents (weather), 9 foundation models (air quality), trained traffic specialists | Weather WIN **100/100** (709 stations); India level (WIN 19, TIE 74, LOSS 7). Air quality WIN against 7 of 9 on trained stations, mostly ties on new ones. **Traffic: clear loss** (22 of 24 against specialists) | Done | [README](README.md#latest-atlas-100m-one-model-for-weather-air-quality-and-traffic-2026-11-21-v10) |
| **Atlas-WX 2025 test** (8,791 GHCNh stations, 1–7 days) | Atlas-WX 10M | Raw and bias-corrected ECMWF IFS, NOAA GFS, ECMWF AIFS, MOS, persistence, climatology | **739 WIN, 40 TIE, 21 LOSS** of 810 cells. Losses: sea-level pressure against bias-corrected IFS/AIFS and MOS (14), India 6 h rain against raw IFS/GFS/AIFS (6), one dew-point cell | Done (pre-registered) | [TEST_2025.md](atlas/wx/results/TEST_2025.md) |
| **Atlas-Earth v1, 2025** (seven Earth elements) | Atlas-Earth-10M | CAMS, NWP, wave, sunlight and soil systems | **155 WIN, 33 TIE, 48 LOSS** of 236. Wins: India PM2.5, NO₂, O₃; US soil. Losses: weather against bias-corrected NWP, waves, slow indices | Done (pre-registered) | [SUMMARY.md](atlas/earth/results/SUMMARY.md) |
| **Atlas-Earth v2 (hybrid), 2026** | Atlas-Earth-10M-H | Same systems, 2026 Jan–Nov | **160 WIN, 16 TIE, 24 LOSS** of 200. Losses: pressure against every NWP system, wind direction, WAM wave height, **India weather worse than v1** | Done (pre-registered) | [SUMMARY.md](atlas/earth/results_v2/SUMMARY.md) |
| **Atlas-Earth v3** | Atlas-Earth-10M-A | v1, v2, a control, IFS, GFS, AIFS | Test window 2026-12-01 → 2027-02-28; weights frozen before the test | Awaiting test | [PREREG_EARTH_V3.md](atlas/PREREG_EARTH_V3.md) |
| **India Live** (43 cities, daily, live) | Atlas-WX; Atlas PM2.5 (Atlas-Earth v1) | Raw and bias-corrected IFS, GFS, AIFS, persistence; CAMS | As of 26 Dec 2026: next-day temperature **beats raw IFS, GFS and AIFS, loses to bias-corrected IFS**. PM2.5 since 18 Dec: Atlas 17.4 vs **CAMS 29.2** µg/m³ (157 city-days, Atlas lower), **persistence lower than Atlas** (11.0) | Live | [paradoxailab.com/live](https://paradoxailab.com/live) · [rules](atlas/PREREG_INDIA_LIVE.md) |
| **ParadoxBench** (6 traffic networks, 2 IMD rainfall regions) | PWM-Dyn v0.3–v0.7 (0.3–0.4M) | TimesFM 2.5 / 3.0, Chronos, published specialists | v0.7 under real sensor outages: lower error than v0.6 on 5 of 6 networks (−10.8% to −21.5%), **slightly worse on METR-LA** (+1.5%) | Done | [PWM-Dyn_ParadoxBench.md](PWM-Dyn_ParadoxBench.md) · [RESULTS.md](RESULTS.md) |

## fev-bench

Atlas-TS was merged into [fev-bench](https://github.com/autogluon/fev/pull/271) on 27 December 2026: all 100 tasks,
trained from scratch on each task's data before the first cutoff, no pretraining, no covariates. Positions below are
computed with fev's own leaderboard code (`scripts/generate_fev_bench_figures.py`: baseline Seasonal Naive, missing
results imputed, ordered by win rate) on the merged results, 73 models, 28 Dec 2026. Skill score: % better than
Seasonal Naive.

| Metric | Position | Win rate | Skill score |
|---|---|---|---|
| Probabilistic (SQL) | 61 of 73 | 20.6% | 26.4% |
| Point (MASE) | 65 of 73 | 19.6% | 13.4% |

The leaders are pretrained foundation models (Chronos-3 Large: win rate 92.1% / skill 53.5% on SQL). Atlas-TS is
weakest on very short or strongly trending series (cumulative COVID counts, yearly economics, FRED). This is a clear
loss against pretrained models, reported as such.

## GIFT-Eval

Atlas-TS is trained from scratch on each configuration's own training split only (no pretraining, no external data,
no test-period data; leaderboard type `deep-learning`). Each forecast averages the quantiles of three seed models.
Official splits and rolling test windows; multivariate datasets per variate. Scores relative to Seasonal Naive,
geometric mean over configurations (1.0 = Seasonal Naive, lower is better):

| | Configurations | MASE | CRPS |
|---|---|---|---|
| **All** | **97** | **0.810** | **0.559** |
| short | 55 | 0.771 | 0.579 |
| medium | 21 | 0.827 | 0.520 |
| long | 21 | 0.900 | 0.547 |

| Domain | Configurations | MASE | CRPS |
|---|---|---|---|
| Econ/Fin | 6 | 0.832 | 0.781 |
| Energy | 32 | 0.971 | 0.701 |
| Healthcare | 5 | 0.523 | 0.488 |
| Nature | 15 | 0.812 | 0.421 |
| Sales | 4 | 0.737 | 0.440 |
| Transport | 15 | 0.672 | 0.501 |
| Web/CloudOps | 20 | 0.784 | 0.511 |

Every configuration's MASE and CRPS: [`results` table on Hugging Face](https://huggingface.co/PARADOXAIlabs/atlas-ts-gifteval) and `all_results.csv` there.

**Reproducibility.** The saved weights reproduce the submitted scores exactly ([`gift-eval/eval_from_weights.py`](gift-eval/eval_from_weights.py)),
and so does retraining in the same environment: three from-scratch reruns on Kaggle T4 (PyTorch 2.11.0+cu130,
gluonts 0.17.0, gift-eval installed with `--no-deps`) matched the submission exactly, seed by seed. The GIFT-Eval
maintainers measured MASE higher by 0.16 (medium) and 0.19 (long) on bizitobs_application in their environment;
the cause (hardware, library versions, or the pinned gluonts) is being worked out in the pull request.

Run: Kaggle notebook [anupam16singh/gifteval-kaggle](https://www.kaggle.com/code/anupam16singh/gifteval-kaggle), version 2, T4 GPU, code commit `110f9b4`.
Rules: [`gift-eval/PREREG_GIFTEVAL.md`](gift-eval/PREREG_GIFTEVAL.md). Code: [`gift-eval/`](gift-eval).
