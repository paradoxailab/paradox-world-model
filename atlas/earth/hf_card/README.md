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
- paradoxai-lab
---

# Atlas-Earth-10M — one model of the Earth elements, 9.9M parameters

**ParadoxAI Lab** · [paradoxailab.com](https://paradoxailab.com) · [Aditya Kumar](https://www.linkedin.com/in/aditya-kumar16/), [Anupam Singh](https://www.linkedin.com/in/anupam16singh/) (LinkedIn) ·
code and rules: [github.com/paradoxailab/paradox-world-model](https://github.com/paradoxailab/paradox-world-model) (`atlas/earth/`)

**Follow ParadoxAI Lab:** [Website](https://paradoxailab.com) · [AtlasWeb](https://atlaswebapp.paradoxailab.com) · [Substack](https://paradoxailab.substack.com) · [YouTube](https://www.youtube.com/@paradoxailab) · [Instagram](https://www.instagram.com/paradoxailab/) · [X](https://x.com/paradoxailab) · [LinkedIn](https://www.linkedin.com/company/paradoxai-lab/) · [GitHub](https://github.com/paradoxailab/paradox-world-model) · [All models](https://huggingface.co/PARADOXAIlabs) · info@paradoxailab.com

**One 9,889,808-parameter model, trained from scratch, forecasting seven Earth elements at observing sites: weather,
air quality, ocean waves and sea temperature, sea level, sunlight and soil, rivers, and seven slow climate indices.**
It reads no NWP or other forecast as input. Every rule — data, splits, model size, opponents, statistics and ten
predictions with probabilities — was committed in
[`atlas/PREREG_EARTH.md`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/PREREG_EARTH.md)
**before any data was downloaded**, and the 2025 test was scored **once**. Losses are reported with wins.

## 2025 test: **155 WIN · 33 TIE · 48 LOSS** (236 comparisons)

![Atlas-Earth-10M 2025 results by element](figs/earth_2025_by_element.png)

**WIN** = lower mean absolute error, Holm-adjusted p < 0.01 (Diebold–Mariano, Newey–West) **and** the site-block
bootstrap 95% interval excludes 0; **LOSS** the mirror; otherwise **TIE**. Each pair is scored on its common site-hours.

| Element | WIN | TIE | LOSS | Opponents |
|---|---:|---:|---:|---|
| Weather (T, Td, WS, WD, SLP; day 1; 8,791 stations) | 38 | 11 | **31** | ECMWF IFS, NOAA GFS, ECMWF AIFS (raw and bias-corrected), persistence, climatology |
| Air quality (PM2.5, NO₂, O₃; 1,281 monitors, 481 in India) | **28** | 2 | 0 | CAMS day 1 (raw, bias-corrected; India), persistence, climatology |
| Ocean (wave height, period, SST; NDBC buoys) | 15 | 1 | **8** | GFS-Wave, ECMWF WAM (raw, bias-corrected), persistence, climatology |
| Sea level (UHSLC gauges) | 19 | 5 | 0 | harmonic tide, tide + surge persistence (raw, bias-corrected), persistence, climatology |
| Sunlight (USCRN, 3-h mean) | 4 | 0 | **2** | GFS DSWRF (raw, bias-corrected), persistence |
| Soil (USCRN) | **32** | 0 | 0 | GFS soil (raw, bias-corrected), persistence, climatology |
| Rivers (8,478 USGS gauges) | 4 | 0 | 0 | persistence, climatology |
| Slow climate indices (indicative: one series each) | 15 | 14 | **7** | damped persistence, persistence, climatology |

### India, next-day PM2.5 (near zero-shot)

![India next-day PM2.5](figs/india_pm25_day1.png)

**Against raw and bias-corrected CAMS, persistence and climatology, Atlas-Earth-10M WINs on India next-day PM2.5,
NO₂ and O₃ at about 470 monitors**, although it saw almost no Indian air data in training (the archive holds almost
none for India before 2025).

### Where it loses

- **Weather against NWP:** loses to bias-corrected IFS, GFS and AIFS on day-1 temperature and dew point, and to every
  NWP system on sea-level pressure and wind direction outside India. In India it beats raw IFS, GFS and AIFS on
  temperature but loses to bias-corrected IFS and AIFS. India wind speed: WIN against all 8 opponents.
- **Waves:** loses to GFS-Wave and ECMWF WAM on wave height.
- **Sunlight:** loses to bias-corrected GFS (beats raw GFS).
- **Slow indices:** CO₂ and NH snow cover lose to damped persistence.

### Not tested

Atlas-WX Stage 2 (the lab's NWP-reading weather model), Google DeepMind FGN2 (WeatherNext 2), NVIDIA FourCastNet v2,
Microsoft Aurora 1.0, NOAA STOFS (sea level), the National Water Model and GloFAS (rivers), the IRI ENSO plume.
**No "best in the world" claim is made.**

## 2026: the frozen v1 scored again, and its successor

The same checkpoint, unchanged, was scored once on **2026 (Jan–Nov)** with the same scorer and opponents as its hybrid
successor: **138 WIN · 21 TIE · 41 LOSS** (200 comparisons). The successor,
**[Atlas-Earth-10M-H](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-h)** (v1 + NWP guidance, 9.94M
parameters), scored **160 · 16 · 24** on the same data. It beats v1 on 41 of 44 shared comparisons and is worse only
on India weather (T, Td, SLP), where v1 remains the better of the two. Files: GitHub `atlas/earth/results_v2/`.

## Predictions (scored once)

| | Prediction | P | Outcome |
|---|---|---|---|
| E-1 | India day-1 T: WIN against raw IFS, GFS, AIFS | 0.80 | **held** |
| E-2 | Worse than Atlas-WX Stage 2 on India day-1 T | 0.85 | held, indicative only |
| E-3 | India day-1 PM2.5: WIN against raw CAMS | 0.80 | **held** |
| E-4 | … against bias-corrected CAMS | 0.50 | **held** |
| E-5 | Day-1 wave height: WIN against raw GFS-Wave | 0.35 | **failed** |
| E-6 | Day-1 sea level: WIN against tide + surge persistence | 0.45 | **held** outside India; TIE in India |
| E-7 | Rivers: WIN against the National Water Model | 0.30 | not tested |
| E-8 | Sunlight day 1: WIN against raw GFS | 0.55 | **held** |
| E-9 | Niño 3.4 months 1–3: TIE or LOSS against damped persistence | 0.70 | **held** |
| E-10 | Joint training within 3% of a weather-only run | 0.50 | **failed, narrowly** (3.19% worse on 2024 weather validation: 0.25876 vs 0.25077) |

## What is in this repository

| File | What it is |
|---|---|
| `earth10m_best.pt` | the tested checkpoint (step 116,000, chosen on 2024 validation); weights, config, scalers |
| `earth10m_hist.json` | validation history |
| `results/` | `SUMMARY.md`, `RESULTS.md` (every comparison), `results.json`, training and scoring logs |
| `figs/` | the two figures above |
| `SHA256SUMS` | SHA-256 of every file |

Training: 120,000 steps on one Colab T4, seed 800, AdamW, quantile (10/50/90%) pinball loss plus reconstruction of
15% hidden inputs. Splits: train to 2023, validation 2024, test 2025 (slow indices: train to 2014, validation
2015–2017, test 2018–2025). Data: NOAA GHCNh, OpenAQ, NOAA NDBC, UHSLC, NOAA USCRN, USGS NWIS, NOAA/NASA/NSIDC/Rutgers
indices — public release `earth-data-v1` on GitHub, SHA-256 checked.

Citation: ParadoxAI Lab (Aditya Kumar, Anupam Singh), *Atlas-Earth-10M: a pre-registered test of one compact model
of the Earth elements*, 2026.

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
