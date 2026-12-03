---
license: apache-2.0
library_name: pytorch
tags:
- weather
- weather-forecasting
- time-series
- station-forecast
- world-model
- paradoxai-lab
datasets:
- NOAA GHCNh
---

# Atlas-WX — station weather, 1–7 days, 8,791 stations worldwide

**ParadoxAI Lab** · [paradoxailab.com](https://paradoxailab.com) · Aditya Kumar, Anupam Singh ·
code and rules: [github.com/paradoxailab/paradox-world-model](https://github.com/paradoxailab/paradox-world-model) (`atlas/wx/`)

Atlas-WX forecasts temperature, dew point, wind direction, wind speed and sea-level pressure at weather stations,
1 to 7 days ahead, trained from scratch on NOAA GHCNh observations (8,791 frozen stations, 1995–2022). Every rule —
data, sizes, selection, the 2025 test and its opponents, and 13 predictions with probabilities — was committed in
[`atlas/PREREG_WX.md`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/PREREG_WX.md) **before**
the run it governs. Losses are reported with wins.

## What is in this repository

**Stage 1 — size selection (finished 29 Nov 2026).** Five sizes; the larger four were grown function-preservingly from the
trained 10M. Validation on 2023 (every 4th station, every 6th hour; 64,457,695 points). Validation E = mean over T,
Td, WD, WS, SLP of MAE / benchmark scale (lower is better).

| File | Parameters | Grown by | Best step | Validation E | vs 10M | Status |
|---|---:|---|---:|---:|---:|---|
| `stage1/wx_s1_10m_s600.pt` | 9,942,032 | — | 200,000 | **0.28813** | — | **selected** for Stage 2 |
| `stage1/wx_s1_30m_s600.pt` | 28,472,032 | 1,7,7 | 2,000 | 0.29007 | +0.67% | not selected |
| `stage1/wx_s1_100m_s600.pt` | 97,621,300 | 2,6,6 | 2,000 | 0.29142 | +1.14% | not selected |
| `stage1/wx_s1_185m_s600.pt` | 185,252,968 | 3,5,5 | 2,000 | 0.29129 | +1.10% | not selected |
| `stage1/wx_s1_250m_s600.pt` | 251,879,368 | 3,7,7 | 2,000 | 0.29162 | +1.21% | not selected |

On this data, schedule and selection rule, **more parameters did not help**: every grown model started where the 10M
ended and got worse as it trained further. Four of the five Stage 1 predictions failed (W1, W2, W11, W13); W12 held.
Full report: [`STAGE1.md`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/wx/results/STAGE1.md).
Each `stage1/*.json` file holds that run's results; `stage1/log_*.txt` the training logs; `SHA256SUMS` every file's hash.

**Stage 2 — the 10M reading issued IFS, GFS and AIFS forecasts (`stage2/wx_s2_s700.pt`, 10,932,172 parameters).**
The selected 10M, widened function-preservingly to read the forecasts ECMWF IFS, NOAA GFS and ECMWF AIFS actually
issued (the freshest 00/12 UTC run issued at least 6 h before each start) and to forecast 6 h precipitation. Trained
on 2024 only; best validation E2 0.2116 at the 100,000-step cap. Then scored **once** on every 2025 forecast at all
8,791 stations, against raw and bias-corrected IFS, GFS and AIFS, MOS, persistence and climatology (Diebold–Mariano
with Newey–West, station bootstrap, Holm):

| 810 family × opponent cells | WIN | TIE | LOSS | not scorable |
|---|---:|---:|---:|---:|
| 2025 test | **739** | 40 | **21** | 10 |

| Variable | Day 1, vs bias-corrected IFS (range over 5 regions) | Day 1, vs MOS |
|---|---|---|
| T (°C) | −0.293 to −0.149 | −0.157 to −0.056 |
| Td (°C) | −0.229 to −0.120 | −0.166 to −0.001 |
| WS (m/s) | −0.221 to −0.152 | −0.075 to −0.021 |
| SLP (hPa) | −0.053 to +0.043 | +0.006 to +0.080 |
| P6 MAE (mm) | −0.657 to −0.202 | −0.657 to −0.043 |

(Mean error difference, Atlas-WX minus the opponent; negative = Atlas-WX better.) **Losses** (all 21 are in
`results/TEST_2025_families.csv`): sea-level pressure against bias-corrected IFS/AIFS and MOS (14 cells), India 6 h
rain MAE against raw IFS/GFS/AIFS (6, thin data), one dew-point cell. Pre-registered predictions W3–W8 held. Full
report: `results/TEST_2025.md`.

## Load a checkpoint

```python
import sys
from huggingface_hub import hf_hub_download
sys.path.insert(0, "paradox-world-model/atlas")           # git clone https://github.com/paradoxailab/paradox-world-model
from atlas.grow import load_any                           # builds the Atlas from the checkpoint's own cfg
model = load_any(hf_hub_download("PARADOXAIlabs/atlas-wx", "stage1/wx_s1_10m_s600.pt")).eval()
print(sum(p.numel() for p in model.parameters()))         # 9,942,032
```

Inputs: 48 h of hourly observations at the station and its 15 nearest neighbours; outputs: the next hours of the five
variables (standardised with the benchmark scaler in `run_atlas_wx.py`). See `atlas/wx/run_atlas_wx.py`.

## Limits

- Station point forecasts, not a global gridded model (WeatherBench 2 is a different task).
- One seed per size. The Stage 1 files have validation results only; the 2025 test is Stage 2's.
- Stage 2 needs the issued IFS/GFS/AIFS forecasts at the station as input; ML weather models (GraphCast, WeatherNext 2)
  were not among the opponents.
- "Best" is never claimed here. The lab's rule (§6 of the pre-registration) allows it only after a WIN against every
  opponent in the 2025 test **and** a 90-day live test.

## Licence and citation

Weights and code: Apache-2.0. GHCNh data: NOAA NCEI terms. Cite with
[CITATION.cff](https://github.com/paradoxailab/paradox-world-model/blob/main/CITATION.cff).
All ParadoxAI Lab models in one table:
[MODELS_ALL.md](https://github.com/paradoxailab/paradox-world-model/blob/main/MODELS_ALL.md).
