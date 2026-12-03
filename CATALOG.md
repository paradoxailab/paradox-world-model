# Catalog: everything ParadoxAI Lab has published

Every model, dataset, collection and release, with links. Weights live in the Hugging Face organization [**PARADOXAIlabs**](https://huggingface.co/PARADOXAIlabs) (moved from the personal account on 2026-11-22; old links redirect). Results: [`atlas/m100/STANDINGS.md`](atlas/m100/STANDINGS.md).

## Links

| | |
|---|---|
| Website | [paradoxailab.com](https://paradoxailab.com) |
| Hugging Face organization | [huggingface.co/PARADOXAIlabs](https://huggingface.co/PARADOXAIlabs) |
| GitHub | [github.com/paradoxailab/paradox-world-model](https://github.com/paradoxailab/paradox-world-model) |
| Papers (Zenodo) | [zenodo.org/records/24370660](https://zenodo.org/records/24370660) |
| Atlas web app | [atlaswebapp.paradoxailab.com](https://atlaswebapp.paradoxailab.com) |
| LinkedIn (Aditya Kumar) | [linkedin.com/in/aditya-kumar16](https://www.linkedin.com/in/aditya-kumar16/) |

## Datasets (Hugging Face)

| Dataset | What |
|---|---|
| [atlas-benchmark-results](https://huggingface.co/datasets/PARADOXAIlabs/atlas-benchmark-results) | every score, log, plan and station list behind Atlas-100M (CC-BY-4.0) |
| [atlas-station-forecast-archive](https://huggingface.co/datasets/PARADOXAIlabs/atlas-station-forecast-archive) | ECMWF IFS / AIFS and NOAA GFS forecasts at 178 WEATHER-5K stations worldwide, 2024-01 – 2025-08 (123 MB, CC-BY-4.0) |

## Collections (Hugging Face)

- [Atlas-100M: one world model for weather, air quality and traffic](https://huggingface.co/collections/PARADOXAIlabs/atlas-100m-one-world-model-for-weather-air-quality-and-tr-6b02d57fdfabf2809f64c56b)
- [Atlas growth series: 0.97M to 100M](https://huggingface.co/collections/PARADOXAIlabs/atlas-growth-series-097m-to-100m-6b02d58069bc86a3fd6eb7da)
- [Atlas India: PM2.5 and weather over India](https://huggingface.co/collections/PARADOXAIlabs/atlas-india-pm25-and-weather-over-india-6b02d584c3a7647760a614c0)

## GitHub releases

| Release | |
|---|---|
| [atlas-100m-v1.1](https://github.com/paradoxailab/paradox-world-model/releases/tag/atlas-100m-v1.1) (Latest) | traffic follow-ups, India study, hybrid vs ECMWF / GFS |
| [atlas-100m-v1.1-interim](https://github.com/paradoxailab/paradox-world-model/releases/tag/atlas-100m-v1.1-interim) | interim scoreboard (superseded) |
| [atlas-100m-v1.0](https://github.com/paradoxailab/paradox-world-model/releases/tag/atlas-100m-v1.0) | Atlas-100M: weather, air quality, traffic |
| [atlas-100m-v1.0-interim](https://github.com/paradoxailab/paradox-world-model/releases/tag/atlas-100m-v1.0-interim) | interim (superseded) |

## Every model in one table

**[`MODELS_ALL.md`](MODELS_ALL.md)** — all 68 models (the 56 series models, the six Atlas-100M variants and the six
Atlas-WX models) with version, parameters, data, result and status.

### Atlas-WX (station weather, 1–7 days, 8,791 GHCNh stations) — on Hugging Face

| Model | Parameters | Result | Status |
|---|---:|---|---|
| Atlas-WX Stage 1 10M | 9,942,032 | validation E 0.28813 | **selected** for Stage 2 |
| Atlas-WX Stage 1 28.5M | 28,472,032 | 0.29007 (+0.67%) | not selected |
| Atlas-WX Stage 1 97.6M | 97,621,300 | 0.29142 (+1.14%) | not selected |
| Atlas-WX Stage 1 185.3M | 185,252,968 | 0.29129 (+1.10%) | not selected |
| Atlas-WX Stage 1 251.9M | 251,879,368 | 0.29162 (+1.21%) | not selected |
| Atlas-WX Stage 2 (hybrid) | 10,932,172 | 2025 test: 739 WIN / 40 TIE / 21 LOSS of 810 ([TEST_2025.md](atlas/wx/results/TEST_2025.md)) | tested; live test pending |

Repository: [PARADOXAIlabs/atlas-wx](https://huggingface.co/PARADOXAIlabs/atlas-wx) (published 3 Dec 2026 by
[`atlas/wx/publish_hf_wx.py`](atlas/wx/publish_hf_wx.py); every checkpoint SHA-256 verified). Rules: [`atlas/PREREG_WX.md`](atlas/PREREG_WX.md);
Stage 1 report: [`atlas/wx/results/STAGE1.md`](atlas/wx/results/STAGE1.md).

## Models on Hugging Face (59 repositories)

### Atlas-WX (station weather) (1)

| Model | Summary |
|---|---|
| [atlas-wx](https://huggingface.co/PARADOXAIlabs/atlas-wx) | ParadoxAI Lab · Atlas-WX: five Stage 1 sizes (10M selected) and Stage 2 (10.9M) with the 2025 test — 739 WIN / 40 TIE / 21 LOSS of 810 cells. |

### Atlas-100M (multi-domain) (1)

| Model | Summary |
|---|---|
| [atlas-100m](https://huggingface.co/PARADOXAIlabs/atlas-100m) |  |

### Atlas-5K / Atlas-W weather growth series (11)

| Model | Summary |
|---|---|
| [atlas-scale-3m](https://huggingface.co/PARADOXAIlabs/atlas-scale-3m) | ParadoxAI Lab · Paradox World Model series #49 (model 46 of 56 released; series numbers 01–59). |
| [atlas-scale-10m](https://huggingface.co/PARADOXAIlabs/atlas-scale-10m) | ParadoxAI Lab · Paradox World Model series #50 (model 47 of 56 released; series numbers 01–59). |
| [atlas-w1](https://huggingface.co/PARADOXAIlabs/atlas-w1) | ParadoxAI Lab · Paradox World Model series #51 (model 48 of 56 released; series numbers 01–59). |
| [atlas-w10](https://huggingface.co/PARADOXAIlabs/atlas-w10) | ParadoxAI Lab · Paradox World Model series #52 (model 49 of 56 released; series numbers 01–59). |
| [atlas-w10r](https://huggingface.co/PARADOXAIlabs/atlas-w10r) | ParadoxAI Lab · Paradox World Model series #53 (model 50 of 56 released; series numbers 01–59). |
| [atlas-5k-v1](https://huggingface.co/PARADOXAIlabs/atlas-5k-v1) | ParadoxAI Lab · Paradox World Model series #55 (model 52 of 56 released; series numbers 01–59). |
| [atlas-5k-v2a](https://huggingface.co/PARADOXAIlabs/atlas-5k-v2a) | ParadoxAI Lab · Paradox World Model series #56 (model 53 of 56 released; series numbers 01–59). |
| [atlas-5k-v2c](https://huggingface.co/PARADOXAIlabs/atlas-5k-v2c) | ParadoxAI Lab · Paradox World Model series #57 (model 54 of 56 released; series numbers 01–59). |
| [atlas-5k-10m](https://huggingface.co/PARADOXAIlabs/atlas-5k-10m) | ParadoxAI Lab · Paradox World Model series #58 (model 55 of 56 released; series numbers 01–59). |
| [atlas-5k-25m](https://huggingface.co/PARADOXAIlabs/atlas-5k-25m) | ParadoxAI Lab · Paradox World Model series #59 (model 56 of 56 released; series numbers 01–59). |
| [paradox-world-model-series](https://huggingface.co/PARADOXAIlabs/paradox-world-model-series) | ParadoxAI Lab's full model series, oldest first: 56 models (series #01–#59; 508.6 MB). Each has its own repository with the weights, the data it was t… |

### Atlas India / Delhi (PM2.5 and weather) (13)

| Model | Summary |
|---|---|
| [atlas-delhi-v1.0](https://huggingface.co/PARADOXAIlabs/atlas-delhi-v1.0) | ParadoxAI Lab · Paradox World Model series #37 (model 34 of 56 released; series numbers 01–59). |
| [atlas-delhi-v1.1](https://huggingface.co/PARADOXAIlabs/atlas-delhi-v1.1) | ParadoxAI Lab · Paradox World Model series #38 (model 35 of 56 released; series numbers 01–59). |
| [atlas-delhi-v1.2](https://huggingface.co/PARADOXAIlabs/atlas-delhi-v1.2) | ParadoxAI Lab · Paradox World Model series #39 (model 36 of 56 released; series numbers 01–59). |
| [atlas-india-v1.0](https://huggingface.co/PARADOXAIlabs/atlas-india-v1.0) | ParadoxAI Lab · Paradox World Model series #40 (model 37 of 56 released; series numbers 01–59). |
| [atlas-india-v1.3-pretrain](https://huggingface.co/PARADOXAIlabs/atlas-india-v1.3-pretrain) | ParadoxAI Lab · Paradox World Model series #41 (model 38 of 56 released; series numbers 01–59). |
| [atlas-delhi-v1.3](https://huggingface.co/PARADOXAIlabs/atlas-delhi-v1.3) | ParadoxAI Lab · Paradox World Model series #42 (model 39 of 56 released; series numbers 01–59). |
| [atlas-w-v0](https://huggingface.co/PARADOXAIlabs/atlas-w-v0) | ParadoxAI Lab · Paradox World Model series #43 (model 40 of 56 released; series numbers 01–59). |
| [atlas-w-v1-pretrain](https://huggingface.co/PARADOXAIlabs/atlas-w-v1-pretrain) | ParadoxAI Lab · Paradox World Model series #44 (model 41 of 56 released; series numbers 01–59). |
| [atlas-w-v1-delhi](https://huggingface.co/PARADOXAIlabs/atlas-w-v1-delhi) | ParadoxAI Lab · Paradox World Model series #45 (model 42 of 56 released; series numbers 01–59). |
| [atlas-delhi-i1](https://huggingface.co/PARADOXAIlabs/atlas-delhi-i1) | ParadoxAI Lab · Paradox World Model series #46 (model 43 of 56 released; series numbers 01–59). |
| [atlas-v1.4n](https://huggingface.co/PARADOXAIlabs/atlas-v1.4n) | ParadoxAI Lab · Paradox World Model series #47 (model 44 of 56 released; series numbers 01–59). |
| [atlas-p](https://huggingface.co/PARADOXAIlabs/atlas-p) | ParadoxAI Lab · Paradox World Model series #48 (model 45 of 56 released; series numbers 01–59). |
| [atlas-w-delhi-tb](https://huggingface.co/PARADOXAIlabs/atlas-w-delhi-tb) | ParadoxAI Lab · Paradox World Model series #54 (model 51 of 56 released; series numbers 01–59). |

### PWM-Dyn (traffic and rainfall dynamics) (18)

| Model | Summary |
|---|---|
| [pwm-dyn-v0.4-pems08](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.4-pems08) | ParadoxAI Lab · Paradox World Model series #01 (model 1 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.4-pems04](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.4-pems04) | ParadoxAI Lab · Paradox World Model series #02 (model 2 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.4-imd_central_india](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.4-imd_central_india) | ParadoxAI Lab · Paradox World Model series #03 (model 3 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.4-imd_west_coast](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.4-imd_west_coast) | ParadoxAI Lab · Paradox World Model series #04 (model 4 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.4.1-pems08](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.4.1-pems08) | ParadoxAI Lab · Paradox World Model series #05 (model 5 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.4.1-pems04](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.4.1-pems04) | ParadoxAI Lab · Paradox World Model series #06 (model 6 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.6-pems08](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.6-pems08) | ParadoxAI Lab · Paradox World Model series #07 (model 7 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.6-pems04](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.6-pems04) | ParadoxAI Lab · Paradox World Model series #08 (model 8 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.6-pems03](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.6-pems03) | ParadoxAI Lab · Paradox World Model series #09 (model 9 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.6-pems07](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.6-pems07) | ParadoxAI Lab · Paradox World Model series #10 (model 10 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.6-metr-la](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.6-metr-la) | ParadoxAI Lab · Paradox World Model series #11 (model 11 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.6-pems-bay](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.6-pems-bay) | ParadoxAI Lab · Paradox World Model series #12 (model 12 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.7-pems08](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.7-pems08) | ParadoxAI Lab · Paradox World Model series #13 (model 13 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.7-pems04](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.7-pems04) | ParadoxAI Lab · Paradox World Model series #14 (model 14 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.7-pems03](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.7-pems03) | ParadoxAI Lab · Paradox World Model series #15 (model 15 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.7-pems07](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.7-pems07) | ParadoxAI Lab · Paradox World Model series #16 (model 16 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.7-metr-la](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.7-metr-la) | ParadoxAI Lab · Paradox World Model series #17 (model 17 of 56 released; series numbers 01–59). |
| [pwm-dyn-v0.7-pems-bay](https://huggingface.co/PARADOXAIlabs/pwm-dyn-v0.7-pems-bay) | ParadoxAI Lab · Paradox World Model series #18 (model 18 of 56 released; series numbers 01–59). |

### PWM-W / PWM-X / PWM-F (early series) (15)

| Model | Summary |
|---|---|
| [pwm-w-delhi-v0.1](https://huggingface.co/PARADOXAIlabs/pwm-w-delhi-v0.1) | ParadoxAI Lab · Paradox World Model series #19 (model 19 of 56 released; series numbers 01–59). |
| [pwm-w-delhi-v0.2](https://huggingface.co/PARADOXAIlabs/pwm-w-delhi-v0.2) | ParadoxAI Lab · Paradox World Model series #20 (model 20 of 56 released; series numbers 01–59). |
| [pwm-w-weather-v0.3-cpcb](https://huggingface.co/PARADOXAIlabs/pwm-w-weather-v0.3-cpcb) | ParadoxAI Lab · Paradox World Model series #21 (model 21 of 56 released; series numbers 01–59). |
| [pwm-w-weather-v0.3-wmo](https://huggingface.co/PARADOXAIlabs/pwm-w-weather-v0.3-wmo) | ParadoxAI Lab · Paradox World Model series #22 (model 22 of 56 released; series numbers 01–59). |
| [pwm-w-weather-v0.4-cpcb](https://huggingface.co/PARADOXAIlabs/pwm-w-weather-v0.4-cpcb) | ParadoxAI Lab · Paradox World Model series #23 (model 23 of 56 released; series numbers 01–59). |
| [pwm-w-weather-v0.4-wmo](https://huggingface.co/PARADOXAIlabs/pwm-w-weather-v0.4-wmo) | ParadoxAI Lab · Paradox World Model series #24 (model 24 of 56 released; series numbers 01–59). |
| [pwm-w-weather-v0.5-metar](https://huggingface.co/PARADOXAIlabs/pwm-w-weather-v0.5-metar) | ParadoxAI Lab · Paradox World Model series #25 (model 25 of 56 released; series numbers 01–59). |
| [pwm-w-weather-v0.6-cpcb](https://huggingface.co/PARADOXAIlabs/pwm-w-weather-v0.6-cpcb) | ParadoxAI Lab · Paradox World Model series #26 (model 26 of 56 released; series numbers 01–59). |
| [pwm-w-weather-v0.8-cpcb](https://huggingface.co/PARADOXAIlabs/pwm-w-weather-v0.8-cpcb) | ParadoxAI Lab · Paradox World Model series #28 (model 27 of 56 released; series numbers 01–59). |
| [pwm-x-cpcb](https://huggingface.co/PARADOXAIlabs/pwm-x-cpcb) | ParadoxAI Lab · Paradox World Model series #29 (model 28 of 56 released; series numbers 01–59). |
| [pwm-w-live-v0.9](https://huggingface.co/PARADOXAIlabs/pwm-w-live-v0.9) | ParadoxAI Lab · Paradox World Model series #30 (model 29 of 56 released; series numbers 01–59). |
| [pwm-w-v1.0-metar](https://huggingface.co/PARADOXAIlabs/pwm-w-v1.0-metar) | ParadoxAI Lab · Paradox World Model series #32 (model 30 of 56 released; series numbers 01–59). |
| [pwm-w-v1.0-wmo](https://huggingface.co/PARADOXAIlabs/pwm-w-v1.0-wmo) | ParadoxAI Lab · Paradox World Model series #33 (model 31 of 56 released; series numbers 01–59). |
| [pwm-f-encoder-v2.0](https://huggingface.co/PARADOXAIlabs/pwm-f-encoder-v2.0) | ParadoxAI Lab · Paradox World Model series #35 (model 32 of 56 released; series numbers 01–59). |
| [pwm-f-encoder-v2.1](https://huggingface.co/PARADOXAIlabs/pwm-f-encoder-v2.1) | ParadoxAI Lab · Paradox World Model series #36 (model 33 of 56 released; series numbers 01–59). |

Atlas-100M follow-up weights (in `PARADOXAIlabs/atlas-100m`): `traffic/atlas100mT_best.pt`, `traffic/atlas100mT1d_best.pt`, `traffic/atlas100mTXL2_best.pt`, `hybrid/hybrid_best.pt`, `hybrid/hybrid2_best.pt` (SHA-256 in `SHA256SUMS`).
