# ParadoxAI Lab — what has been built (status at 8 December 2026, 17:50 IST)

Every number here is copied from a result file in this repository; every rule was committed before the run it
governs. Losses are listed with wins. No "best in the world" claim is made anywhere.

## 1. Models

| Model | Parameters | What it does | Result | Where |
|---|---|---|---|---|
| **Atlas-100M** | 98,599,994 | 24 h station forecasts of weather, PM2.5 and road traffic from one shared core | **Weather WIN 100/100** against ten zero-shot opponents; air quality WIN against 7 of 9 foundation models; traffic a clear loss against specialists | [`atlas/m100/RESULTS.md`](atlas/m100/RESULTS.md) · [HF](https://huggingface.co/PARADOXAIlabs/atlas-100m) |
| **Atlas-WX Stage 2** | 10,932,172 | Station weather 1–7 days at 8,791 stations; reads issued IFS, GFS, AIFS forecasts | **2025 test: 739 WIN, 40 TIE, 21 LOSS** of 810 (losses: sea-level pressure, India 6 h rain, one dew-point cell) | [`atlas/wx/results/TEST_2025.md`](atlas/wx/results/TEST_2025.md) · [HF](https://huggingface.co/PARADOXAIlabs/atlas-wx) |
| **Atlas-Earth-10M** (flagship) | 9,889,808 | One model of seven Earth elements: weather, air, ocean, sea level, sunlight and soil, rivers, slow climate indices; no NWP input | **2025 test: 155 WIN, 33 TIE, 48 LOSS** of 236; wins every tested opponent on India next-day PM2.5, NO₂, O₃ (near zero-shot) and US soil; loses weather to bias-corrected NWP, waves to GFS-Wave and WAM | [`atlas/earth/results/SUMMARY.md`](atlas/earth/results/SUMMARY.md) · [HF](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m) |
| **Atlas-Earth-10M-H** (v2, hybrid) | 9,942,320 | v1 warm-started, plus guidance from IFS/GFS/AIFS, GFS-Wave and GFS land through a zero-initialised rank-32 layer | **2026 test: 160 WIN, 16 TIE, 24 LOSS** of 200 (frozen v1 on the same 2026 data: 138 / 21 / 41); **vs v1: 41 WIN, 3 LOSS** (losses: India T, Td, SLP); 33 of 46 families won against every system tested | [`atlas/earth/results_v2/SUMMARY.md`](atlas/earth/results_v2/SUMMARY.md) · [HF](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-h) |
| Weather-only control | 9,989,650 | Same design, weather only (prediction E-10) | 2024 weather validation 0.25077 vs Atlas-Earth 0.25876: joint training costs weather **3.19%** (E-10 failed, limit 3%) | [`atlas/earth/results/train_wxonly10m.log`](atlas/earth/results/train_wxonly10m.log) |

All 73 models in 7 families (all trained and on Hugging Face; v3 and Control C await their pre-registered test): [`MODELS_ALL.md`](MODELS_ALL.md).

## 2. Atlas-Earth-10M in detail

- **Pre-registration** [`atlas/PREREG_EARTH.md`](atlas/PREREG_EARTH.md) (4 Dec 2026, before any download) with five
  dated addenda (Indian air joining and qualification, scaling fix and restart, resume, the fresh scored run on Colab Pro+).
- **Data release `earth-data-v1`** (GitHub, SHA-256 checked): 8,791 weather stations, 1,281 air monitors (481 in
  India), 376 ocean buoys, 204 tide gauges, 8,615 river gauges, 155 USCRN stations, 7 slow climate indices.
- **Opponent release `earth-opponents-v1`**: CAMS, ECMWF WAM, GFS-Wave, GFS radiation and soil for 2025.
- **Predictions:** 6 held (E-1, E-3, E-4, E-6, E-8, E-9), 2 failed (E-5 waves, E-10 joint training), 1 not tested
  (E-7, National Water Model), 1 indicative (E-2).
- **Not tested yet:** Atlas-WX Stage 2 in the same pass, Google DeepMind FGN2, NVIDIA FourCastNet v2, Microsoft
  Aurora 1.0, STOFS, National Water Model, GloFAS, IRI ENSO plume.
- **Figures:** [`atlas/earth/results/figs/`](atlas/earth/results/figs/).

![Atlas-Earth-10M 2025 results by element](atlas/earth/results/figs/earth_2025_by_element.png)

## 2b. Atlas-Earth-10M-H (v2) in detail

- **Pre-registration** [`atlas/PREREG_EARTH_V2.md`](atlas/PREREG_EARTH_V2.md) (before any v2 download) with two addenda
  (exact parameter count and v1 SHA-256; how H-8 is scored, written before any 2026 result).
- **Training:** 40,000 steps on a Colab L4 (61 min), best validation 0.18904. **One 2026 scoring run** (8 Dec 2026).
- **Predictions:** 4 held (H-5 waves, H-6 sunlight, H-8 fewer losses than v1, H-9 India PM2.5), 4 failed (H-1 India T
  vs v1, H-2, H-3, H-4), 1 not tested (H-7). Brier 0.261.
- **Still loses:** temperature to bias-corrected AIFS, sea-level pressure to every NWP system, wind direction to raw
  NWP, India weather (also worse than v1 there; post-hoc cause: AIFS bias shift in 2026, [`DIAG_INDIA.md`](atlas/earth/results_v2/diag_india/DIAG_INDIA.md)), wave height to bias-corrected ECMWF WAM.

![Atlas-Earth-10M-H 2026 results](atlas/earth/results_v2/figs/earth_2026_by_element.png)

## 3. Live test (Atlas-WX, 90 days)

Forecasts committed publicly **before** their weather happens, on branch `wx-live-log` by the `wx-live` workflow:
**8 forecasts** so far (3 Dec 00 UTC → 6 Dec 12 UTC). Scoring rules for the 90 days are written before any scoring.

## 4. Open items

Done 7 Dec 2026: Atlas-Earth-10M published on Hugging Face ([PARADOXAIlabs/atlas-earth-10m](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m)), checkpoint SHA-256 verified.

Done 9 Dec 2026: weather-only control on Hugging Face ([atlas-earth-10m-weather-only](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-weather-only)); the Atlas-Earth data releases mirrored as the dataset [atlas-earth-data](https://huggingface.co/datasets/PARADOXAIlabs/atlas-earth-data) (332 files, SHA-256 checked). All 71 trained models are on Hugging Face (12 as variants inside `atlas-100m` and `atlas-wx`).

Done 12 Dec 2026: Atlas-Earth-10M-A (v3) and Control C trained and published on Hugging Face before their test ([PARADOXAIlabs/atlas-earth-10m-a](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-a)), both checkpoints' SHA-256 verified there and recorded in PREREG_EARTH_V3 addendum 5; exploratory India validation check in [VAL_INDIA.md](atlas/earth/results_v3/val_india/VAL_INDIA.md). All 73 trained models are now on Hugging Face.

Done 8 Dec 2026: Atlas-Earth-10M-H trained, scored once on 2026 and published on Hugging Face ([PARADOXAIlabs/atlas-earth-10m-h](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-h)), checkpoint SHA-256 verified.


| Item | Who |
|---|---|
| v3 (Atlas-Earth-10M-A): pre-registered 9 Dec 2026 ([`atlas/PREREG_EARTH_V3.md`](atlas/PREREG_EARTH_V3.md)); code and test-period scorer done (addenda 1–2); v3 and Control C trained and selected 12 Dec 2026 (validation: v3 0.20080, Control C 0.20088, equal within 0.2% in every element; [`training record`](atlas/earth/results_v3/TRAINING.md), addendum 4); guidance fetched month by month from Jan 2027; test Dec 2026–Feb 2027 scored once in March 2027 | Lab |
| FGN2 (WeatherNext 2) data request form | Lab owner |
| GitHub releases `atlas-wx-test2025`, `atlas-wx-stage1` from `releases/*.md` | Lab owner |
| FourCastNet v2 and Aurora 2025 runs (Colab) | Lab |
| AtlasWeb integration of the India forecasts (preview first, deploy only on approval) | Lab |
| Live-test scoring script for the 90-day Atlas-WX test | Lab, before scoring |

---

**Follow ParadoxAI Lab:** [Website](https://paradoxailab.com) · [AtlasWeb](https://atlaswebapp.paradoxailab.com) · [Substack](https://paradoxailab.substack.com) · [YouTube](https://www.youtube.com/@paradoxailab) · [Instagram](https://www.instagram.com/paradoxailab/) · [X](https://x.com/paradoxailab) · [LinkedIn](https://www.linkedin.com/company/paradoxai-lab/) · [Hugging Face](https://huggingface.co/PARADOXAIlabs) · [GitHub](https://github.com/paradoxailab) · [info@paradoxailab.com](mailto:info@paradoxailab.com)
