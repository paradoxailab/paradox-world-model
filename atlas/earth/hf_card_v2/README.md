---
license: apache-2.0
library_name: pytorch
tags:
- earth-system
- weather-forecasting
- air-quality
- ocean
- hydrology
- time-series
- world-model
- hybrid-nwp
- paradoxai-lab
---

# Atlas-Earth-10M-H — one hybrid model of the Earth elements, 9.94M parameters

**ParadoxAI Lab** · [paradoxailab.com](https://paradoxailab.com) · [Aditya Kumar](https://www.linkedin.com/in/aditya-kumar16/), [Anupam Singh](https://www.linkedin.com/in/anupam16singh/) (LinkedIn) ·
code and rules: [github.com/paradoxailab/paradox-world-model](https://github.com/paradoxailab/paradox-world-model) (`atlas/earth/`)

**Follow ParadoxAI Lab:** [Website](https://paradoxailab.com) · [AtlasWeb](https://atlaswebapp.paradoxailab.com) · [Substack](https://paradoxailab.substack.com) · [YouTube](https://www.youtube.com/@paradoxailab) · [Instagram](https://www.instagram.com/paradoxailab/) · [X](https://x.com/paradoxailab) · [LinkedIn](https://www.linkedin.com/company/paradoxai-lab/) · [GitHub](https://github.com/paradoxailab/paradox-world-model) · [All models](https://huggingface.co/PARADOXAIlabs) · info@paradoxailab.com

**Atlas-Earth-10M-H is [Atlas-Earth-10M](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m) (v1) plus guidance:
it also reads issued IFS, GFS and AIFS forecasts at weather stations, GFS-Wave at buoys and GFS radiation and soil at
USCRN sites.** Guidance enters through a zero-initialised rank-32 layer (52,512 parameters), so at step 0 it is exactly
v1. Every rule — data, splits, opponents, statistics and nine predictions with probabilities — was committed in
[`atlas/PREREG_EARTH_V2.md`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/PREREG_EARTH_V2.md)
before any v2 data was downloaded, and the 2026 test (1 Jan – 30 Nov 2026) was scored **once**. Losses are reported
with wins.

## 2026 test: **160 WIN · 16 TIE · 24 LOSS** (200 comparisons)

![Atlas-Earth-10M-H 2026 results by element](figs/earth_2026_by_element.png)

**WIN** = lower mean absolute error, Holm-adjusted p < 0.01 (Diebold–Mariano, Newey–West) **and** the site-block
bootstrap 95% interval excludes 0; **LOSS** the mirror; otherwise **TIE**.

- **Like for like on 2026:** v2 160 / 16 / 24; the frozen v1, scored once on the same data and opponents, 138 / 21 / 41.
- **Against v1 on the same 2026 site-hours: 41 WIN · 0 TIE · 3 LOSS.** The 3 losses are **India weather**
  (temperature, dew point, sea-level pressure; +9%, +16%, +11% MAE).
- **33 of 46 families won against every system tested**, among them day-1 wind speed (beats raw and bias-corrected
  IFS, GFS and AIFS, in India and elsewhere), wave period (beats GFS-Wave and ECMWF WAM), sunlight (beats GFS DSWRF),
  soil (beats GFS soil) and India PM2.5, NO₂ and O₃ (beats CAMS).

![v2 vs v1 on 2026](figs/v2_vs_v1_2026.png)

### Where it loses

- **Temperature and dew point:** bias-corrected AIFS is better (day-1 T, rest of world: 1.35 vs 1.13 °C); TIE with
  bias-corrected IFS on temperature.
- **Sea-level pressure:** every NWP system is far better.
- **Wind direction:** loses to raw IFS, GFS and AIFS.
- **India weather:** loses to bias-corrected NWP on T, Td and SLP, and is worse than v1 there.
- **Wave height day 1:** bias-corrected ECMWF WAM is better.

### Why v2 regressed on India weather (post-hoc diagnostic; changes no result)

v2 was **17% better than v1 in India on the Sep–Dec 2025 validation** (T 0.837 vs 1.007 °C) but 9% worse in 2026,
and **with guidance switched off it equals v1** (1.178 vs 1.176). The cause is mostly **AIFS**. Its afternoon
temperature bias at the 112 Indian stations was −0.4 to −0.9 °C through the training window (2024-03 → 2025-08),
which v2 learned to correct. It moved to about +0.2 °C in Jun–Sep 2026, after **AIFS Single v2 became operational on
12 May 2026**, and v2 overshot. With AIFS guidance switched off, v2's India T MAE is 1.206 °C. Full report:
`diag_india/DIAG_INDIA.md`.

![AIFS bias shift and v2's India regression](diag_india/india_aifs_shift.png)

The fix — each forecast corrected by its own trailing 30-day bias before the model reads it, plus per-system
dropout — is pre-registered as Atlas-Earth-10M-A (v3,
[`atlas/PREREG_EARTH_V3.md`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/PREREG_EARTH_V3.md)),
tested once on 2026-12-01 → 2027-02-28.

### Not tested

Atlas-WX Stage 2, FGN2 (WeatherNext 2), FourCastNet v2, Aurora 1.0, STOFS, the National Water Model, GloFAS; the slow
climate indices (11 months too short). **No "best in the world" claim is made.**

## Predictions (scored once)

| | Prediction | P | Outcome |
|---|---|---|---|
| H-1 | Day-1 T, rest of world and India: WIN against v1 | 0.85 | **failed** (WIN outside India, LOSS in India) |
| H-2 | Day-1 T, rest of world: WIN against bias-corrected IFS | 0.55 | **failed** (TIE) |
| H-3 | Day-1 T, India: WIN against bias-corrected AIFS | 0.45 | **failed** |
| H-4 | Day-1 SLP: no LOSS against any NWP opponent | 0.50 | **failed** |
| H-5 | Day-1 wave height: WIN against raw GFS-Wave | 0.60 | **held** |
| H-6 | Sunlight day 1: WIN against bias-corrected GFS | 0.50 | **held** |
| H-7 | India T: TIE or LOSS against Atlas-WX Stage 2 | 0.60 | not tested |
| H-8 | Fewer LOSS cells than v1 on 2026 | 0.80 | **held** (24 vs 41) |
| H-9 | India PM2.5: still WIN against bias-corrected CAMS | 0.60 | **held** |

4 of 8 tested predictions held; Brier score 0.261.

## What is in this repository

| File | What it is |
|---|---|
| `earth10mH_best.pt` | the tested checkpoint (step 40,000, chosen on Sep–Dec 2025 validation); weights, config, v1 scalers |
| `earth10mH_hist.json` | validation history |
| `results/` | `SUMMARY.md`, `RESULTS.md` (every comparison), `results.json`, `PREDICTIONS.md`, the frozen v1's 2026 run, logs |
| `figs/` | the 2026 figures |
| `diag_india/` | the post-hoc India diagnostic: report, data, figure |
| `SHA256SUMS` | SHA-256 of every file |

Training: warm start from v1 (SHA-256 `4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b`), 40,000
steps on one Colab L4 (61 min), seed 801, AdamW lr 3e-4, guidance dropout 0.2. Splits: train to 2025-08-31 (guided
windows from 2024-02-01), validation 2025-09-01 → 2025-12-31, test 2026-01-01 → 2026-11-30. Data: releases
`earth-data-v1`, `earth-data-v2`, `earth-opponents-v1`, `earth-guidance-v2` on GitHub, SHA-256 checked.

Citation: ParadoxAI Lab (Aditya Kumar, Anupam Singh), *Atlas-Earth-10M-H: a pre-registered test of a compact hybrid
model of the Earth elements*, 2026.

---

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
| Instagram | [@paradoxailab](https://www.instagram.com/paradoxailab/) |
| Email | info@paradoxailab.com |
| Co-founders | [Aditya Kumar](https://www.linkedin.com/in/aditya-kumar16/) · [Anupam Singh](https://www.linkedin.com/in/anupam16singh/) (LinkedIn) |
