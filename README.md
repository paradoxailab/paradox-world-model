# Paradox World Model (PWM)

[![Apache 2.0](https://img.shields.io/badge/licence-Apache--2.0-0b7285.svg)](LICENSE)
[![Models](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-59%20repositories-f6c700)](https://huggingface.co/PARADOXAIlabs)
[![Atlas-Earth-10M](https://img.shields.io/badge/Atlas--Earth--10M-155%20W%20%C2%B7%2033%20T%20%C2%B7%2048%20L-2f9e44)](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m)
[![Atlas-Earth-10M-H](https://img.shields.io/badge/Atlas--Earth--10M--H%202026-160%20W%20%C2%B7%2016%20T%20%C2%B7%2024%20L-2f9e44)](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-h)
[![Atlas-100M](https://img.shields.io/badge/Atlas--100M-weather%20100%2F100-2f9e44)](https://huggingface.co/PARADOXAIlabs/atlas-100m)
[![Papers](https://img.shields.io/badge/papers-Zenodo-1864ab)](https://zenodo.org/records/24370660)
[![Try Atlas](https://img.shields.io/badge/try-Atlas%20live-111111)](https://atlaswebapp.paradoxailab.com)
[![Substack](https://img.shields.io/badge/Substack-ParadoxAI%20Lab-ff6719?logo=substack&logoColor=white)](https://paradoxailab.substack.com)
[![YouTube](https://img.shields.io/badge/YouTube-%40paradoxailab-ff0000?logo=youtube&logoColor=white)](https://www.youtube.com/@paradoxailab)
[![Discord](https://img.shields.io/badge/Discord-ParadoxAI%20Lab-5865F2?logo=discord&logoColor=white)](https://discord.gg/t5wuqGX2me)
[![Medium](https://img.shields.io/badge/Medium-ParadoxAI%20Lab-000000?logo=medium&logoColor=white)](https://paradoxailab.medium.com)
[![Reddit](https://img.shields.io/badge/Reddit-u%2Fparadoxailab-ff4500?logo=reddit&logoColor=white)](https://www.reddit.com/user/paradoxailab/)
[![Slack](https://img.shields.io/badge/Slack-ParadoxAI%20Lab-4A154B?logo=slack&logoColor=white)](https://join.slack.com/t/paradoxai-lab/shared_invite/zt-4kth91hbk-PdMxwFvLgVUwtmYfKHtGzg)
[![Pre-registered](https://img.shields.io/badge/evaluation-pre--registered-7048e8)](atlas/m100/PREREG.md)

**ParadoxAI Lab** · [paradoxailab.com](https://paradoxailab.com) · info@paradoxailab.com · Authors: [Aditya Kumar](https://www.linkedin.com/in/aditya-kumar16/), [Anupam Singh](https://www.linkedin.com/in/anupam16singh/)

**Follow ParadoxAI Lab:** [Website](https://paradoxailab.com) · [AtlasWeb](https://atlaswebapp.paradoxailab.com) · [Substack](https://paradoxailab.substack.com) · [YouTube](https://www.youtube.com/@paradoxailab) · [Instagram](https://www.instagram.com/paradoxailab/) · [X](https://x.com/paradoxailab) · [LinkedIn](https://www.linkedin.com/company/paradoxai-lab/) · [Hugging Face](https://huggingface.co/PARADOXAIlabs) · [GitHub](https://github.com/paradoxailab) · [info@paradoxailab.com](mailto:info@paradoxailab.com) · [Discord: ParadoxAI Lab](https://discord.gg/t5wuqGX2me) · [Medium: ParadoxAI Lab](https://paradoxailab.medium.com) · [Reddit: u/paradoxailab](https://www.reddit.com/user/paradoxailab/)

Compact physical world models for station weather, air quality, traffic and rainfall, trained from scratch on public
data and scored against the strongest public forecasting models on identical windows with paired significance tests.
Every rule and prediction is committed here **before** the run it governs, and every number below is copied from a
result file in this repository.

**Where everything stands (7 Dec 2026): [`STATUS.md`](STATUS.md)** — models, results with losses, the live test and open items.

## At a glance

| | |
|---|---|
| **Largest model** | Atlas-100M — 98,599,994 parameters, one shared core plus per-domain adapters |
| **How it was built** | Grown 0.97M → 9.64M → 24.1M → 98.6M by exact function-preserving expansion. Never restarted |
| **Training** | Real station data only. No images, no text, no pretrained weights. 100k steps, 317.6 min on one A100 |
| **Weather** | WIN 100/100 paired comparisons against ten zero-shot opponents (nine foundation models plus persistence), 709 stations worldwide; in India level with them (WIN 19, TIE 74, LOSS 7) |
| **Air quality** | WIN against 7 of 9 foundation models on trained stations; mostly ties on never-trained ones |
| **Traffic** | A clear loss at 100M (22 of 24 against trained specialists). The TXL2 follow-up closes it against foundation models, not against specialists |
| **Known weaknesses** | Sea-level pressure; transfer to Maharashtra and Karnataka; one seed per model; GraphCast pending |
| **All benchmarks** | Every benchmark with wins and losses side by side: **[`BENCHMARKS.md`](BENCHMARKS.md)** (GIFT-Eval, fev-bench, WEATHER-5K, Atlas-WX, Atlas-Earth, India Live, ParadoxBench) |
| **Everything open** | [59 Hugging Face repositories](https://huggingface.co/PARADOXAIlabs) · [papers](https://zenodo.org/records/24370660) · [benchmark](PWM-Dyn_ParadoxBench.md) · [live app](https://atlaswebapp.paradoxailab.com) |

Every claim here is copied from a result file in this repository, and every pre-registration was committed before the
run it governs. Where we lose, it is written down in the same table as where we win.

**Pre-registrations** (each committed before the run it governs; dates are the commit dates in this repository): [`atlas/m100/PREREG.md`](atlas/m100/PREREG.md) 2026-11-19 · [`atlas/m100/PREREG_TRAFFIC.md`](atlas/m100/PREREG_TRAFFIC.md) 2026-11-21 · [`atlas/PREREG_DELHI.md`](atlas/PREREG_DELHI.md) 2026-11-22 · [`atlas/PREREG_AQ.md`](atlas/PREREG_AQ.md) 2026-11-22 · [`atlas/PREREG_WX.md`](atlas/PREREG_WX.md) 2026-11-23 · [`atlas/PREREG_EARTH.md`](atlas/PREREG_EARTH.md) 2026-12-04 · [`atlas/PREREG_EARTH_V2.md`](atlas/PREREG_EARTH_V2.md) 2026-12-08 · [`atlas/PREREG_EARTH_V3.md`](atlas/PREREG_EARTH_V3.md) 2026-12-09. Check with `git log --diff-filter=A -- <file>`.

**Atlas-WX progress (rules: [`atlas/PREREG_WX.md`](atlas/PREREG_WX.md) §8):** step 1 data frozen 2026-11-24 (8,791 GHCNh stations) · **step 2 Stage 1 finished 2026-11-29: the 10M is selected** — the four larger candidates (28.5M, 97.6M, 185.3M, 251.9M) all scored 0.7–1.2% worse on 2023 validation, so W1, W2, W11 and W13 failed ([`atlas/wx/results/STAGE1.md`](atlas/wx/results/STAGE1.md)) · step 3 forecast download complete 30 Nov (IFS, GFS, AIFS, 2024-02 → 2025-12) · Stage 2 and the test fixed in a pre-registration addendum 30 Nov, before training · step 4 (Stage 2, trained on 2024: best validation E2 0.2116 at the 100,000-step cap) and **step 5, the 2025 test, are done (2 Dec 2026)**: across 8,791 stations and 810 family × opponent cells, **739 WIN, 40 TIE, 21 LOSS** (10 not scorable) against raw and bias-corrected ECMWF IFS, NOAA GFS and ECMWF AIFS, MOS, persistence and climatology. Losses: sea-level pressure against bias-corrected IFS/AIFS and MOS (14), India 6 h rain against raw IFS/GFS/AIFS (6), one dew-point cell. Predictions W3–W8 held. Full result: [`atlas/wx/results/TEST_2025.md`](atlas/wx/results/TEST_2025.md). No superlative is claimed until the 90-day live test. Weights (Stage 1 and Stage 2, SHA-256 verified) and the 2025 results: [`PARADOXAIlabs/atlas-wx`](https://huggingface.co/PARADOXAIlabs/atlas-wx).

**Atlas-Earth-10M (rules: [`atlas/PREREG_EARTH.md`](atlas/PREREG_EARTH.md), committed 2026-12-04 before any download):** one 9,889,808-parameter model of seven Earth elements (weather, air quality, ocean, sea level, sunlight and soil, rivers, slow climate indices), trained from scratch with no NWP input. **The single 2025 scoring run is done (6 Dec 2026): 236 comparisons, 155 WIN, 33 TIE, 48 LOSS** (slow indices indicative). **Wins against every tested opponent: India next-day PM2.5, NO₂ and O₃ (near zero-shot, against raw and bias-corrected CAMS) and US soil moisture and temperature.** **Losses:** weather against bias-corrected IFS/GFS/AIFS and on pressure and wind direction (31), waves against GFS-Wave and ECMWF WAM (8), sunlight against bias-corrected GFS (2), slow indices (7). Predictions: 6 held, 2 failed (waves; joint training costs weather 3.19%, limit 3%), 1 not tested, 1 indicative. Untested: Atlas-WX Stage 2, FGN2, FourCastNet v2, Aurora, STOFS, National Water Model. **Model on Hugging Face: [PARADOXAIlabs/atlas-earth-10m](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m)** (tested checkpoint, SHA-256 verified). Summary: [`atlas/earth/results/SUMMARY.md`](atlas/earth/results/SUMMARY.md); every cell: [`RESULTS.md`](atlas/earth/results/RESULTS.md).

![Atlas-Earth-10M 2025 results by element](atlas/earth/results/figs/earth_2025_by_element.png)

**Atlas-Earth-10M-H (v2, hybrid; rules: [`atlas/PREREG_EARTH_V2.md`](atlas/PREREG_EARTH_V2.md), committed 2026-12-08 before any v2 data):** v1 plus guidance from issued IFS, GFS and AIFS forecasts, GFS-Wave and GFS land (9,942,320 parameters, warm-started from v1). **Scored once on 2026 (Jan–Nov): 160 WIN, 16 TIE, 24 LOSS of 200 against the other systems; the frozen v1 on the same data: 138 / 21 / 41. Against v1: 41 WIN, 3 LOSS.** **33 of 46 families won against every system tested**, among them next-day wind speed (beats raw and bias-corrected IFS, GFS, AIFS), wave period, sunlight, soil and India PM2.5. **Losses:** temperature against bias-corrected AIFS, pressure against every NWP system, wind direction, wave height against ECMWF WAM, and **India weather, where v2 is worse than v1**. Predictions: 4 held, 4 failed, 1 not tested (Brier 0.261). **Model: [PARADOXAIlabs/atlas-earth-10m-h](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-h)** (SHA-256 verified). Summary: [`atlas/earth/results_v2/SUMMARY.md`](atlas/earth/results_v2/SUMMARY.md). Data: [PARADOXAIlabs/atlas-earth-data](https://huggingface.co/datasets/PARADOXAIlabs/atlas-earth-data).

![Atlas-Earth-10M-H 2026 results by element](atlas/earth/results_v2/figs/earth_2026_by_element.png)

![v2 against v1 on 2026](atlas/earth/results_v2/figs/v2_vs_v1_2026.png)

**Why v2 regressed on India weather** (post-hoc diagnostic, changes no result: [`DIAG_INDIA.md`](atlas/earth/results_v2/diag_india/DIAG_INDIA.md)): v2 was 17% better than v1 in India on the Sep–Dec 2025 validation but 9% worse in 2026, and without guidance it equals v1. The cause is mostly AIFS: its afternoon temperature bias at Indian stations moved from about −0.6 °C (2024–25, which v2 learned to correct) to about +0.2 °C in Jun–Sep 2026, after AIFS Single v2 became operational on 12 May 2026. Without AIFS guidance, v2's India T error falls from 1.286 to 1.206 °C (v1 1.176).

![AIFS bias shift and v2's India regression](atlas/earth/results_v2/diag_india/india_aifs_shift.png)

**Atlas-Earth-10M-A (v3, trained, awaiting its test; rules: [`atlas/PREREG_EARTH_V3.md`](atlas/PREREG_EARTH_V3.md), committed 2026-12-09 before any v3 code):** the fix the diagnostic suggests. Each forecast is corrected by its own trailing 30-day bias before the model reads it, and each system is dropped at random in training. Tested once on 2026-12-01 → 2027-02-28 (weather) against v1, v2, a control trained the v2 way on the same data, and IFS, GFS, AIFS. Ten predictions with probabilities are fixed in the file. Training finished on 12 Dec 2026, and the weights are on Hugging Face **before** the test, frozen with their SHA-256: [PARADOXAIlabs/atlas-earth-10m-a](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-a). Pooled over all stations and elements, v3 and its control are equal on validation, within 0.2% ([training record](atlas/earth/results_v3/TRAINING.md)). An exploratory India check on the same validation window ([VAL_INDIA.md](atlas/earth/results_v3/val_india/VAL_INDIA.md)) finds India day-1 temperature error of **0.869 °C for v3**, against 0.888 for the control, 1.166 for v2 and 1.055 for v1. v2's +0.64 °C warm bias is gone. Most of that gain comes from the newer training data; the bias fix adds about 2%. Outside India, v3 is slightly worse than the control on dew point and pressure. Only the test decides.

![India validation: v1, v2, Control C, v3](atlas/earth/results_v3/val_india/india_validation.png)

## fev-bench: Atlas-TS merged (Dec 2026), near the bottom

Atlas-TS is in [fev-bench](https://github.com/autogluon/fev/pull/271) (merged 27 Dec 2026, all 100 tasks). On fev's own
leaderboard computation it is **61st of 73 on probabilistic forecasts and 65th of 73 on point forecasts** (win rate
about 20%). Pretrained foundation models lead by a wide margin; Atlas-TS beats the statistical baselines and most other
from-scratch models on probabilistic forecasts. Details: [`BENCHMARKS.md`](BENCHMARKS.md#fev-bench).

## GIFT-Eval: Atlas-TS on all 97 configurations (submitted Dec 2026, under review)

Atlas-TS, trained from scratch on each configuration's own training split (no pretraining, no external data), scores
**MASE 0.810 and CRPS 0.559 relative to Seasonal Naive** (geometric mean over 97 configurations): short 0.771 / 0.579,
medium 0.827 / 0.520, long 0.900 / 0.547. It is below Seasonal Naive on MASE in 77 of 97 configurations; its weakest
domain is Energy (MASE 0.971). The saved weights, and three from-scratch reruns in the same environment, reproduce the submitted
scores exactly; the leaderboard maintainers measured higher MASE on bizitobs_application in their own environment ([pull request](https://github.com/SalesforceAIResearch/gift-eval/pull/293)). Weights, training log and every
configuration: [PARADOXAIlabs/atlas-ts-gifteval](https://huggingface.co/PARADOXAIlabs/atlas-ts-gifteval) · details:
[`BENCHMARKS.md`](BENCHMARKS.md#gift-eval) · code and rules: [`gift-eval/`](gift-eval).

## All models

**73 models in seven families** (all 73 trained; 2 awaiting their pre-registered test) — every one with its version, parameters, data, result (wins and losses) and status in **[`MODELS_ALL.md`](MODELS_ALL.md)**, generated from [`models/series/SERIES.json`](models/series/SERIES.json) and [`tools/models_extra.json`](tools/models_extra.json) by [`tools/make_models_table.py`](tools/make_models_table.py).

<!-- models:start (written by tools/make_models_table.py) -->
| Family | Models | Parameters | What it is for | Status |
|---|---:|---|---|---|
| [PWM-Dyn (traffic and rainfall dynamics)](MODELS_ALL.md#pwm-dyn-traffic-and-rainfall-dynamics) | 18 | 316.9K – 416.0K | next-hour road traffic (PeMS, METR-LA, PEMS-BAY) and next-day gridded rainfall (IMD) | 18 reported |
| [PWM-W / PWM-X / PWM-F (early Delhi and India weather and air quality)](MODELS_ALL.md#pwm-w--pwm-x--pwm-f-early-delhi-and-india-weather-and-air-quality) | 15 | 884.2K – 10.54M | 24 h Delhi / India PM2.5 and station weather; data-threshold study; 10M India weather encoder | 6 reported, 3 see branch, 3 see paper, 2 not recorded, 1 not adopted |
| [Atlas-5K (station weather, WEATHER-5K, 24 h)](MODELS_ALL.md#atlas-5k-station-weather-weather-5k-24-h) | 5 | 968.7K – 24.10M | 24 h station weather (T, Td, wind, pressure) on the WEATHER-5K benchmark | 3 adopted, 1 reported, 1 validation only |
| [Atlas India / Delhi (PM2.5, with and without weather)](MODELS_ALL.md#atlas-india--delhi-pm25-with-and-without-weather) | 18 | 14.0K – 9.95M | 24 h PM2.5 at CPCB stations, Delhi and all-India; weather-aware variants | 6 reported, 6 not adopted, 4 adopted, 2 stage |
| [Atlas-100M (one model for weather, air quality and traffic)](MODELS_ALL.md#atlas-100m-one-model-for-weather-air-quality-and-traffic) | 6 | 98.60M – 118.97M | 24 h station forecasts of weather, PM2.5 and road traffic from one shared core with per-domain adapters | 6 released |
| [Atlas-WX (station weather, 1–7 days, 8,791 GHCNh stations worldwide)](MODELS_ALL.md#atlas-wx-station-weather-17-days-8791-ghcnh-stations-worldwide) | 6 | 9.94M – 251.88M | 1–7 day forecasts of temperature, dew point, wind, sea-level pressure (and 6 h rain in Stage 2) at weather stations | 4 not selected, 1 selected, 1 tested |
| [Atlas-Earth (one model of the Earth elements, ≤ 10M parameters)](MODELS_ALL.md#atlas-earth-one-model-of-the-earth-elements--10m-parameters) | 7 | 9.89M – 9.99M | one shared model of weather, air quality, ocean, sea level, sunlight and soil, rivers and slow climate indices; v2 and v3 also read issued NWP forecasts | 2 tested, 2 trained 12 Dec 2026, 2 trained 13 Dec 2026, 1 validation only |
<!-- models:end -->

## Latest: Atlas-100M, one model for weather, air quality and traffic (2026-11-21, v1.0)

**Everything we have published — models, datasets, collections, releases, links: [`CATALOG.md`](CATALOG.md).** Hugging Face organization: [huggingface.co/PARADOXAIlabs](https://huggingface.co/PARADOXAIlabs).

**Where we stand (2026-11-22): one-page scoreboard in [`atlas/m100/STANDINGS.md`](atlas/m100/STANDINGS.md)** — weather
WIN 100/100 against ten opponents (nine foundation models and persistence) at 709 stations worldwide; level with them in India (19/74/7); with ECMWF/GFS forecasts as
input (Atlas-100M-H2), WIN against raw and bias-corrected ECMWF IFS and NOAA GFS on temperature, dewpoint and wind at
178 stations worldwide in 2025 (11–34% lower error; loses to bias-corrected IFS on pressure; GraphCast pending); traffic TXL2 with
no losses to foundation models.

98.6M parameters, one set of weights with a shared core and small per-domain adapters, trained only on real station
data. Pre-registered before the first GPU run (`atlas/m100/PREREG.md`); full report with every win, tie and loss in
[`atlas/m100/RESULTS.md`](atlas/m100/RESULTS.md). Weights: [huggingface.co/PARADOXAIlabs/atlas-100m](https://huggingface.co/PARADOXAIlabs/atlas-100m). Of the forecast comparisons, only GraphCast is still pending.

- **Weather:** WIN in all 100 paired comparisons with ten zero-shot opponents (TimesFM 2.5 / 3.0, Chronos-2 uni / multi,
  Chronos-Bolt, TiRex, Sundial, Time-MoE, TTM, persistence) on the 2023 test and the 2024–25 live period; e.g. against
  TimesFM 3.0 on the 2023 test, temperature −25.9%, dew point −25.6%, pressure −25.1%. Full 2023 test: better than
  the published PhysicsFormer on 4 of 5 variables, worse on sea-level pressure (1.474 vs 1.43); equal to our 24.1M model.
- **Air quality (all-India PM2.5):** on trained stations WIN against 7 of 9 foundation models; TIE with TimesFM 3.0,
  TimesFM 3.0 multivariate and our Atlas-India v1.0. On never-trained stations mostly TIEs.
- **Traffic (six road networks): a clear loss.** LOSS in 22 of 24 comparisons with the trained specialists (STID,
  Graph WaveNet, STAEformer) and our own PWM-Dyn; against zero-shot foundation models WIN 7, TIE 11, LOSS 12 (it loses
  to TimesFM on the four PeMS networks). One shared model did not match single-domain models on traffic.
- **Traffic follow-up, Atlas-100M-T** (separately pre-registered, `atlas/m100/PREREG_TRAFFIC.md`): the core frozen,
  weather and air-quality files byte-identical (SHA-256 checked), traffic given 4.84M parameters of its own (LoRA +
  sensor embeddings). 6–10% better than Atlas-100M on all six networks; against the foundation models WIN 14, TIE 16,
  **LOSS 0**; against the specialists and PWM-Dyn still behind (WIN 2, TIE 8, LOSS 14). The largest variant,
  **Atlas-100M-TXL2** (20.45M traffic parameters, one day of look-back, 118,974,606 parameters in all): foundation
  models WIN 18, TIE 12, **LOSS 0**; specialists and PWM-Dyn WIN 4, TIE 13, LOSS 7 (from 0 / 2 / 22). Still not ahead
  of STAEformer or our single-domain PWM-Dyn everywhere. A first 20.45M attempt (TXL) diverged and is reported too.
- These are task-trained results against zero-shot general models; see "What these results do and do not show" in the
  report.

## Atlas-5K 10M and 25M on WEATHER-5K (2026-11-19)

Atlas-5K is a station-graph world model. Each station reads its last 48 hours together with its 31 nearest
neighbours; the model encodes them into a latent state and rolls the state forward with one shared transition and
attention biased by geometry. We grew an adopted 0.97M model twice with exact, function-preserving maps (same forecasts
at the start of training), to **9.64M** and then **24.1M** parameters ("10M" and "25M" below), and trained on.

* **Head-to-head on 709 stations, 24 h ahead:** both models win **all 50** opponent × variable comparisons against
  nine foundation-model configurations (TimesFM 2.5 and 3.0, Chronos-2 uni- and multivariate, Chronos-Bolt, TiRex,
  Sundial, Time-MoE 200M, TTM r2) and persistence, on the 2023 test year **and** on 19 months of fresh NOAA observations
  (January 2024 – August 2025), after the benchmark ends, which Atlas never saw. The foundation models' training corpora are not fully documented; any overlap with these years or with 2023 would favour them, not Atlas. Largest Holm-adjusted p = 0.005.
* **Margin:** the 25M's combined error E is **17.0% below** the best foundation model, TimesFM 3.0 (0.2742 vs 0.3303),
  with 5.0–8.5× fewer parameters than Chronos-2 (120M), Sundial (128M), TimesFM 2.5 (200M), Time-MoE (200M) and Chronos-Bolt (205M); the 10M has 12–21× fewer and is 16.1% below TimesFM 3.0.
* **Full 2023 test** (all 5,672 stations, every hour): the 25M has lower error than **PhysicsFormer** (19.3M, the
  benchmark's best published model) on 4 of 5 variables, **not on sea-level pressure** (+3.0%), and lower error than the
  **ECMWF-HRES** forecast at stations on 4 of 5, **far worse on pressure** (+71%).
* **What size bought:** 10× the parameters (1M → 10M) gave −1.95% validation error; another 2.5× (10M → 25M) gave
  −1.03%, adopted by a margin of 0.00009 in E, with one seed, and no significant gain on pressure.

Paper (NeurIPS format, 16 pages with appendix, proofs, full paired tables, every prediction and the checklist): [`atlas/paper4/Atlas5K_growth_preprint.pdf`](atlas/paper4/Atlas5K_growth_preprint.pdf) ·
rules, predictions and full record: [`atlas/README.md`](atlas/README.md) ·
model card: [`atlas/MODELS.md`](atlas/MODELS.md) ·
raw outputs: [`atlas/results/colab/atlas5k_grown/`](atlas/results/colab/atlas5k_grown) ·
charts: [`atlas/paper4/social/`](atlas/paper4/social)

![Leaderboard on the 2023 test windows](atlas/paper4/social/1_leaderboard_2023.png)

### All results

The tables below are generated from the result files by
[`atlas/paper4/make_tables.py`](atlas/paper4/make_tables.py); nothing is typed by hand. Foundation models are run
zero-shot with 512 hours of history (Atlas uses 48) and scored by their median forecast on identical windows.

**2023 test** (709 stations, 182 forecast starts from 2023-01-03 to 2023-12-31, 24 h each; up to 3,096,912 scored values per variable; hours with no observation are not scored). E = standardised mean error, lower is better.

| Rank | Model | Params | E | Temp. (°C) | Dew pt. (°C) | Wind dir. (°) | Wind spd. (m/s) | Pressure (hPa) |
|---|---|---|---|---|---|---|---|---|
| 1= | **Atlas-5K 25M (ours)** | 24.1M | **0.2742** | 1.391 | 1.460 | 53.93 | 1.179 | 1.466 |
| 1= | **Atlas-100M (ours)** | 98.6M | **0.2742** | 1.390 | 1.458 | 53.85 | 1.179 | 1.471 |
| 3 | Atlas-5K 10M (ours) | 9.64M | 0.2770 | 1.420 | 1.475 | 54.51 | 1.190 | 1.472 |
| 4 | Atlas-5K v2c (ours) | 0.97M | 0.2822 | 1.462 | 1.506 | 55.39 | 1.206 | 1.520 |
| 5 | TimesFM 3.0 (Google) | 0.3B | 0.3303 | 1.876 | 1.960 | 63.06 | 1.327 | 1.965 |
| 6 | Chronos-2 multivariate (Amazon) | 120M | 0.3313 | 1.843 | 1.920 | 62.79 | 1.335 | 2.067 |
| 7 | TiRex (NX-AI) | 35M | 0.3326 | 1.900 | 1.955 | 64.38 | 1.325 | 1.948 |
| 8 | Chronos-2 (Amazon) | 120M | 0.3343 | 1.899 | 1.965 | 63.39 | 1.349 | 2.027 |
| 9 | TimesFM 2.5 (Google) | 200M | 0.3355 | 1.968 | 1.998 | 63.80 | 1.337 | 2.014 |
| 10 | Sundial base (Tsinghua THUML) | 128M | 0.3360 | 1.923 | 2.007 | 64.09 | 1.338 | 2.028 |
| 11 | Chronos-Bolt base (Amazon) | 205M | 0.3372 | 1.897 | 2.016 | 64.40 | 1.359 | 1.990 |
| 12 | Time-MoE (Shi et al.) | 200M | 0.3408 | 1.955 | 2.037 | 65.48 | 1.363 | 1.989 |
| 13 | TTM r2 (IBM Research) | 0.8M | 0.3647 | 2.175 | 2.155 | 65.79 | 1.359 | 2.827 |
| 14 | Persistence | 0 | 0.4361 | 3.738 | 2.224 | 75.69 | 1.724 | 2.785 |

Atlas-100M against Atlas-5K 25M, paired on the same windows: Temp. -0.03% TIE; Dew pt. -0.09% TIE; Wind dir. -0.14% WIN; Wind spd. +0.07% TIE; Pressure +0.40% TIE. Ranks marked = share the same E at four decimals.

**Live, Jan 2024 – Aug 2025** (709 stations, 145 forecast starts from 2024-01-23 to 2025-08-21, 24 h each; up to 1,914,220 scored values per variable; hours with no observation are not scored). E = standardised mean error, lower is better.

| Rank | Model | Params | E | Temp. (°C) | Dew pt. (°C) | Wind dir. (°) | Wind spd. (m/s) | Pressure (hPa) |
|---|---|---|---|---|---|---|---|---|
| 1 | **Atlas-5K 25M (ours)** | 24.1M | **0.3007** | 1.421 | 1.453 | 64.38 | 1.202 | 1.624 |
| 2 | **Atlas-100M (ours)** | 98.6M | 0.3009 | 1.420 | 1.453 | 64.33 | 1.202 | 1.640 |
| 3 | Atlas-5K 10M (ours) | 9.64M | 0.3028 | 1.448 | 1.469 | 64.76 | 1.210 | 1.623 |
| 4 | Atlas-5K v2c (ours) | 0.97M | 0.3071 | 1.487 | 1.498 | 65.40 | 1.227 | 1.655 |
| 5 | TimesFM 3.0 (Google) | 0.3B | 0.3508 | 1.882 | 1.952 | 71.25 | 1.353 | 2.070 |
| 6 | Chronos-2 multivariate (Amazon) | 120M | 0.3522 | 1.848 | 1.916 | 70.78 | 1.367 | 2.175 |
| 7 | Chronos-Bolt base (Amazon) | 205M | 0.3547 | 1.899 | 2.007 | 71.70 | 1.371 | 2.092 |
| 8 | TiRex (NX-AI) | 35M | 0.3558 | 1.927 | 1.955 | 73.34 | 1.357 | 2.058 |
| 9 | Chronos-2 (Amazon) | 120M | 0.3559 | 1.902 | 1.959 | 71.84 | 1.381 | 2.131 |
| 10 | Sundial base (Tsinghua THUML) | 128M | 0.3572 | 1.931 | 1.998 | 72.74 | 1.363 | 2.120 |
| 11 | TimesFM 2.5 (Google) | 200M | 0.3575 | 1.975 | 1.991 | 72.45 | 1.365 | 2.127 |
| 12 | Time-MoE (Shi et al.) | 200M | 0.3665 | 1.993 | 2.049 | 75.27 | 1.397 | 2.115 |
| 13 | TTM r2 (IBM Research) | 0.8M | 0.3829 | 2.176 | 2.120 | 74.28 | 1.375 | 2.854 |
| 14 | Persistence | 0 | 0.4646 | 3.807 | 2.178 | 87.11 | 1.778 | 2.842 |

Atlas-100M against Atlas-5K 25M, paired on the same windows: Temp. -0.06% TIE; Dew pt. -0.05% TIE; Wind dir. -0.07% TIE; Wind spd. -0.05% TIE; Pressure +0.99% LOSS.

**Paired verdicts** (station-block bootstrap, 10,000 resamples, and Diebold–Mariano; the larger p-value, Holm-corrected over the 50 opponent × variable pairs, α = 0.01):

| Our model | Period | Significant wins | Largest Holm p | Margin vs the 9 foundation models (per variable) |
|---|---|---|---|---|
| Atlas-100M (ours) | 2023 test | 50/50 | 0.005 | 11.0% to 48.0% lower MAE |
| Atlas-100M (ours) | Live, Jan 2024 – Aug 2025 | 50/50 | 0.005 | 9.1% to 42.5% lower MAE |
| Atlas-5K 25M (ours) | 2023 test | 50/50 | 0.005 | 11.0% to 48.2% lower MAE |
| Atlas-5K 25M (ours) | Live, Jan 2024 – Aug 2025 | 50/50 | 0.005 | 9.1% to 43.1% lower MAE |
| Atlas-5K 10M (ours) | 2023 test | 50/50 | 0.005 | 10.2% to 47.9% lower MAE |
| Atlas-5K 10M (ours) | Live, Jan 2024 – Aug 2025 | 50/50 | 0.005 | 8.5% to 43.1% lower MAE |

**Against the closest opponent, TimesFM 3.0** (25M's MAE change, paired, with 95% bootstrap interval):

| Period | Temp. | Dew pt. | Wind dir. | Wind spd. | Pressure |
|---|---|---|---|---|---|
| 2023 test | -25.9% [-27.2, -24.6] | -25.5% [-26.8, -24.3] | -14.5% [-15.3, -13.7] | -11.2% [-11.9, -10.5] | -25.4% [-26.6, -24.3] |
| Live, Jan 2024 – Aug 2025 | -24.5% [-25.8, -23.2] | -25.6% [-26.8, -24.2] | -9.6% [-10.7, -8.6] | -11.1% [-11.9, -10.3] | -21.6% [-22.7, -20.4] |

**25M against 10M** (paired, same windows; Holm over the five variables):

| Period | Temp. | Dew pt. | Wind dir. | Wind spd. | Pressure | Significant |
|---|---|---|---|---|---|---|
| 2022 validation | -2.12% (p 0.0005) | -1.19% (p 0.0005) | -1.10% (p 0.0005) | -0.93% (p 0.0005) | -0.42% (p 0.0016) | 5/5 |
| 2023 test | -2.06% (p 0.0005) | -1.04% (p 0.0005) | -1.07% (p 0.0005) | -0.90% (p 0.0005) | -0.45% (p 0.017) | 4/5 |
| Live 2024–25 | -1.86% (p 0.0005) | -1.08% (p 0.0005) | -0.59% (p 0.0005) | -0.66% (p 0.0005) | +0.10% (p 0.56) | 4/5 |

**Full 2023 test** (all 5,672 stations, every hourly window, about 1.18 × 10⁹ values per variable; WEATHER-5K protocol, MAE). Published rows are from the WEATHER-5K paper, compared by number only:

| Model | Params | Temp. | Dew pt. | Wind dir. | Wind spd. | Pressure |
|---|---|---|---|---|---|---|
| Atlas-100M (ours) | 98.6M | 1.396 | 1.466 | 53.23 | 1.172 | 1.474 |
| **Atlas-5K 25M (ours)** | 24.1M | 1.400 | 1.468 | 53.33 | 1.173 | 1.473 |
| Atlas-5K 10M (ours) | 9.64M | 1.429 | 1.486 | 53.93 | 1.183 | 1.477 |
| Atlas-5K v2c (ours) | 0.97M | 1.474 | 1.520 | 54.84 | 1.202 | 1.533 |
| PhysicsFormer (published) | 19.3M | 1.55 | 1.59 | 57.37 | 1.21 | 1.43 |
| ECMWF-HRES at stations (published) | – | 1.76 | 1.85 | 63.8 | 1.48 | 0.86 |
| 25M vs PhysicsFormer | | -9.7% | -7.7% | -7.0% | -3.1% | +3.0% |
| 100M vs PhysicsFormer | | -9.9% | -7.8% | -7.2% | -3.1% | +3.1% |
| 25M vs ECMWF-HRES | | -20.5% | -20.7% | -16.4% | -20.8% | +71.2% |

### What these results do not show

* **Task-trained against zero-shot.** The opponents are general models run zero-shot under their documented settings;
  none was fine-tuned on WEATHER-5K. Atlas is trained on WEATHER-5K's training years and sees its neighbours. The result
  is that a small spatial model beats general models *on this problem*, not that it is a better model in general.
* **Pressure** is the open gap: worse than PhysicsFormer (+3.0%) and far worse than ECMWF-HRES (+71%).
* **One seed** per grown model; the 25M's adoption margin is within seed noise.
* **Growth against restart** is not isolated: no 10M or 25M model was trained from scratch for comparison.
* **24 hours only.** No rainfall, no extremes, no 3–7 day horizons yet.
* **Data overlap is not excluded for the opponents.** Several foundation models were released in 2025 and their corpora may contain NOAA station data from 2023–25. That can only help them; Atlas was trained on 2014–2021 only.
* **Live-data processing differs:** the live period uses NOAA ISD-Lite, whose hourly selection is not WEATHER-5K's; every model's error rises there (E: Atlas 25M +9.7%, 10M +9.3%; the nine foundation models +5.0% to +7.5%).
* **Not compared:** Moirai, Toto, Lag-Llama, MOMENT, Birla AI Labs' Yug-1 and other models outside the ten listed.
* **Published comparisons** (PhysicsFormer, ECMWF-HRES) are by number, not paired, and use the published protocol.
* **Harness amendment:** TTM r2, Sundial and Time-MoE first failed for setup reasons; they were rerun in their
  documented setup (IBM's hourly frequency token; a Python 3.11 environment for `transformers==4.40.1`), recorded in
  commit `ab4726c` before the reruns. No other change.

### How the results were kept honest

| When (UTC) | Commit | What was fixed before the result existed |
|---|---|---|
| 2026-11-16 23:52 | `84e14b9` | 10M rules and predictions, before any run |
| 2026-11-17 02:56 | `e09e239` | 10M adopted; scored once on the 2023 test |
| 2026-11-17 09:03 | `9d5f778` | Head-to-head rules, opponents, tests and predictions, before any opponent score |
| 2026-11-17 09:27 | `3e03ed2` | Amendment before any opponent score: every 8th station, every 2nd day (cost) |
| 2026-11-17 12:33 | `f9be24d` | 2023 test and live-data rules, before running |
| 2026-11-17 14:44 | `79227ce` | Live-data fetch amendment, before any live score |
| 2026-11-17 17:33 | `2b1950e` | 25M rules and predictions, four new opponents, live-data rebuild with identity check, before any run |
| 2026-11-18 09:57 | `396433f` | 25M training and adoption (validation only) |
| 2026-11-18 11:48 | `ab4726c` | Harness fixes for TTM, Sundial, Time-MoE, before their reruns |
| 2026-11-18 17:39 | `a8d51fb` | 25M 2023 test and full head-to-head; every prediction scored, including the failures |
| 2026-11-18 19:56 | `9cf5893` | Models released |

Predictions: for the 25M, 6 of 7 held (the failed one gave adoption only 35%). For the 10M, all 8 training and test
predictions held; its head-to-head prediction "smallest margin on pressure" failed (it was wind speed).
One correction since release: the 25M's validation E is 0.27307 (the result file), not 0.27308 as first written;
the validation pass ran twice and the two passes differ in the fifth decimal (see `atlas/README.md`).

## Models

All released weights are in [`models/series/`](models/series) (56 files, 508.6 MB, SHA-256 in `SHA256SUMS`, index in
`SERIES.json`).
The same 56 models are on **Hugging Face** in the **ParadoxAI Lab organization** [huggingface.co/PARADOXAIlabs](https://huggingface.co/PARADOXAIlabs) (moved from the personal account on 2026-11-22; old links redirect), one repository per model with its model card, oldest first in the index [PARADOXAIlabs/paradox-world-model-series](https://huggingface.co/PARADOXAIlabs/paradox-world-model-series); every uploaded file's SHA-256 was checked against `SHA256SUMS` after upload. Each file holds the weights, the configuration, the dataset name and every result for that model.
The Atlas-5K line:

| # | File | Params | Size | 2023 test E (h2h) | Status |
|---|---|---|---|---|---|
| 57 | `57_atlas-5k_v2c_weather5k_adopted.pt` | 968,672 | 3.9 MB | 0.2822 | parent of #58 |
| 58 | `58_atlas-5k-10m_weather5k_adopted.pt` | 9,639,780 | 38.7 MB | 0.2770 | adopted, grown into #59 |
| 59 | `59_atlas-5k-25m_weather5k_adopted.pt` | 24,103,796 | 96.5 MB | **0.2742** | adopted, current entry |

```python
import sys, torch
sys.path.insert(0, "atlas")                       # the repo's atlas/ folder holds the atlas package
from atlas.model import Atlas
ck = torch.load("models/series/59_atlas-5k-25m_weather5k_adopted.pt", map_location="cpu", weights_only=False)
model = Atlas(**{k: v for k, v in ck["cfg"].items() if k != "grown_from"})
model.load_state_dict(ck["weights"]); model.eval()
print(ck["meta"]["result"])                       # results are inside the file
# q, recon, extras = model(yc, mc, uc, uf, geo, None, static)
# q: [batch, 32 stations, 24 hours, 5 variables, 3 quantiles (10/50/90%)]; the median q[..., 1] is the forecast.
```

Build the inputs exactly as [`atlas/delhi/run_atlas_5k.py`](atlas/delhi/run_atlas_5k.py) does (benchmark scaling,
`neighbours()`, `geometry()`). The 25M file is an ordinary Git file of 96.5 MB; a full clone downloads about 0.5 GB.

## Reproduce

| Step | Where |
|---|---|
| Train the 10M / 25M (Colab, one A100 or L4) | [`atlas/notebooks/atlas_10m_colab.ipynb`](atlas/notebooks/atlas_10m_colab.ipynb), [`atlas/notebooks/atlas_25m_colab.ipynb`](atlas/notebooks/atlas_25m_colab.ipynb) |
| Growth maps | [`atlas/atlas/grow.py`](atlas/atlas/grow.py) |
| Training, adoption rule, single 2023 test | [`atlas/delhi/run_atlas_5k.py`](atlas/delhi/run_atlas_5k.py) |
| Opponents and head-to-head scoring | [`atlas/delhi/score_tsfm_w5k.py`](atlas/delhi/score_tsfm_w5k.py), [`atlas/delhi/pw/opponents.py`](atlas/delhi/pw/opponents.py) |
| Paired tests (bootstrap, Diebold–Mariano, Holm) | [`atlas/delhi/paired_w5k.py`](atlas/delhi/paired_w5k.py) |
| Live NOAA data | [`atlas/delhi/tools/fetch_isd_live.py`](atlas/delhi/tools/fetch_isd_live.py) |
| Paper tables and figures | [`atlas/paper4/make_tables.py`](atlas/paper4/make_tables.py), [`atlas/paper4/figs4.py`](atlas/paper4/figs4.py) |

Cost of the 25M round: about 6 L4-hours of training plus 7.5 A100-hours of evaluation (Time-MoE alone 4.8 h).
WEATHER-5K and NOAA data are downloaded by the scripts and are not redistributed here.

## Repository map

| Path | What it is |
|---|---|
| [`atlas/`](atlas) | **Current work.** The Atlas model family: code (`atlas/atlas/`), experiments and scorers (`atlas/delhi/`), notebooks, papers (`paper` India, `paper2` Atlas-F, `paper3` 10M, `paper4` 10M and 25M), results, model card, threshold functions |
| [`models/series/`](models/series) | Every released model, numbered 01–59, with its dataset and results inside |
| [`atlas/results/`](atlas/results) | Raw run outputs (logs, result JSON) from Colab and Kaggle |
| [`PWM-Dyn_ParadoxBench.md`](PWM-Dyn_ParadoxBench.md) | The earlier front page: PWM-Dyn v0.3–v0.7 and the ParadoxBench traffic and rainfall benchmark |
| [`v0.3-colab/`](v0.3-colab), [`v0.4-paradoxbench/`](v0.4-paradoxbench), [`v0.6-conference/`](v0.6-conference), [`v0.7-realworld/`](v0.7-realworld) | PWM-Dyn versions and ParadoxBench (traffic, IMD rainfall) |
| `delhi-v0.3` … `delhi-v2.0`, `india-v2.0` | PWM-W / PWM-X weather and Delhi air-quality versions |
| [`paper/`](paper), [`paper-conference/`](paper-conference), [`paper-weather/`](paper-weather) | Papers for PWM-Dyn / ParadoxBench and PWM-W |
| [`results/`](results) | ParadoxBench leaderboards and scored rows |
| [`BENCHMARKS.md`](BENCHMARKS.md) | Every benchmark, wins and losses side by side, with links to the result files |
| [`gift-eval/`](gift-eval) | Atlas-TS on GIFT-Eval: code, pre-registration, notebook, evaluation from saved weights |
| [`RESULTS.md`](RESULTS.md) | PWM-Dyn and ParadoxBench results with provenance |
| [`DATA_SOURCES.md`](DATA_SOURCES.md) | Every dataset, its terms and how it is downloaded |

Earlier Atlas results (India air quality with real ECMWF forecasts, threshold functions, Atlas-F) are summarised in
[`atlas/README.md`](atlas/README.md) and [`atlas/THRESHOLD_FUNCTIONS.md`](atlas/THRESHOLD_FUNCTIONS.md).

## Follow the work

| | |
|---|---|
| Website | [paradoxailab.com](https://paradoxailab.com) |
| Atlas, live | [atlaswebapp.paradoxailab.com](https://atlaswebapp.paradoxailab.com) |
| Hugging Face | [huggingface.co/PARADOXAIlabs](https://huggingface.co/PARADOXAIlabs) |
| GitHub | [github.com/paradoxailab](https://github.com/paradoxailab) |
| X | [@paradoxailab](https://x.com/paradoxailab) |
| LinkedIn | [ParadoxAI Lab](https://www.linkedin.com/company/paradoxai-lab/) |
| YouTube | [@paradoxailab](https://www.youtube.com/@paradoxailab) |
| Substack | [paradoxailab.substack.com](https://paradoxailab.substack.com) |
| Medium | [ParadoxAI Lab](https://paradoxailab.medium.com) |
| Discord | [ParadoxAI Lab community](https://discord.gg/t5wuqGX2me) |
| Reddit | [u/paradoxailab](https://www.reddit.com/user/paradoxailab/) |
| Slack | [ParadoxAI Lab workspace](https://join.slack.com/t/paradoxai-lab/shared_invite/zt-4kth91hbk-PdMxwFvLgVUwtmYfKHtGzg) |
| Instagram | [@paradoxailab](https://www.instagram.com/paradoxailab/) |
| Email | info@paradoxailab.com |
| Co-founders | [Aditya Kumar](https://www.linkedin.com/in/aditya-kumar16/) · [Anupam Singh](https://www.linkedin.com/in/anupam16singh/) (LinkedIn) |

Found a number here you cannot reproduce? [Open an issue](https://github.com/paradoxailab/paradox-world-model/issues)
— that is what the frozen windows, the scorers and the raw outputs are in this repository for.

## Licence and citation

Code and our model weights: Apache-2.0 (see [LICENSE](LICENSE)). Data keep their original terms (see
[DATA_SOURCES.md](DATA_SOURCES.md)). TimesFM 3.0 (non-commercial research licence) and TiRex (NXAI community licence)
were used for evaluation only and are not distributed here. Please cite with [CITATION.cff](CITATION.cff).
