# Atlas-Earth-10M-H (v2, hybrid): pre-registration (ParadoxAI Lab, 8 December 2026, before any v2 data is downloaded)

v1 ([`PREREG_EARTH.md`](PREREG_EARTH.md), results [`earth/results/SUMMARY.md`](earth/results/SUMMARY.md)) lost 48 of
236 comparisons on 2025: weather against bias-corrected NWP and on pressure and wind direction (31), waves against
GFS-Wave and ECMWF WAM (8), sunlight against bias-corrected GFS (2), slow indices (7). v1 read no forecast. v2 is the
hybrid that PREREG_EARTH §3 left for a later version: the same model, reading the issued forecasts of the systems it
lost to as extra inputs. Everything below is fixed now; changes only by dated addenda written before the result they
could affect. Losses are published with wins.

**Why a new test year.** 2025 was v1's test and its results have been seen, so 2025 cannot test v2. v2 is trained and
selected on data to 2025-12-31 and **tested once on 2026-01-01 → 2026-11-30**, a period no Atlas-Earth model has been
trained, selected or scored on. What the lab has seen of 2026 so far: the arrival delay of GHCNh (checked 3 Dec 2026,
`PREREG_WX.md`) and the December 2026 inputs of the Atlas-WX live test; no forecast error of any system in the test
period has been computed.

## 1. Model

- **Atlas-Earth-10M-H** = the v1 model (`atlas/earth/train_earth.py`, width 448, one shared core) plus, for three
  elements, **guidance channels**: the issued forecasts of other systems for each forecast hour, entering through a
  per-element linear layer `gemb` (forecast-step guidance → state), added to the state at every latent step next to
  the time-of-day forcing. `gemb` starts at zero, so at step 0 v2 gives exactly v1's forecasts (function-preserving
  warm start, checked to maximum difference 0 before training).
- **Total trainable parameters ≤ 10,000,000** (v1 9,889,808 plus `gemb`); the exact count is printed and written into
  the checkpoint.
- Guidance per element (00 UTC runs, the same runs a forecast issued at 00 UTC could read; standardised with the
  element's v1 scalers; issued leads interpolated linearly in time to the element's step; each system has a presence
  flag, and a missing system is zeros with flag 0):

| Element | Guidance | Channels |
|---|---|---|
| Weather (T, Td, WS, WD, SLP) | ECMWF IFS, NOAA GFS, ECMWF AIFS: T, Td, WS, SLP and wind direction as two unit components | 3 × 6 + 3 flags = 21 |
| Ocean (wave height, period, SST) | NOAA GFS-Wave: significant wave height, peak period | 2 + 1 flag = 3 |
| Sunlight and soil (USCRN) | NOAA GFS: 3-h mean DSWRF, soil moisture and temperature 0–0.1 m (held at the 24 h value before 24 h) | 3 + 1 flag = 4 |

  Air quality, sea level, rivers and the slow indices get no guidance (air already won against every opponent in
  India; no free issued forecast archive was reached for the others).
- **Guidance dropout:** during training each element window's guidance is removed entirely (flags 0) with probability
  0.2, so the model still forecasts when a system is missing.

## 2. Data and splits

- Sites: v1's frozen site lists (release `earth-data-v1`), unchanged; observations for 2026 are fetched for exactly
  those ids (release `earth-data-v2`, SHA-256 checked). In the test a site enters a variable's families only if ≥ 25%
  of its 2026-01-01 → 2026-11-30 values are present (decided by the fetcher from presence alone).
- Guidance archives: IFS, GFS, AIFS at the 8,791 weather stations 2024-02-01 → 2025-12-31 (the Atlas-WX Stage 2
  archive) and 2026-01-01 → 2026-11-30 (fetched with the same code, `atlas/wx/fetch_nwp_runs.py`); GFS-Wave and GFS
  land at the ocean and USCRN sites 2024-02-01 → 2026-11-30 (`atlas/earth/opponents_earth.py`).
- **Train** 2024-02-01 → 2025-08-31 for windows of guided elements (the archives start 2024-02-01); unguided elements
  train on their full history to 2025-08-31. **Validation** 2025-09-01 → 2025-12-31 (selection only). **Test**
  2026-01-01 → 2026-11-30, daily 00 UTC starts, once. The slow indices stay in training but are **not tested** in v2
  (11 months is too short for monthly indices).
- Scalers, climatologies and fitted tides: v1's (training years only), unchanged.

## 3. Training and selection

Warm start from v1's tested checkpoint (`earth10m_best.pt`, SHA-256 recorded in an addendum before training);
40,000 steps; AdamW, lr 3e-4, cosine schedule with 1,000 warm-up steps; batch, loss (10/50/90% pinball + 0.1 ×
reconstruction of 15% hidden inputs) and element sampling as v1; seed 801. The checkpoint with the lowest validation
error (mean over weather, air, ocean, sea level, USCRN, rivers of centre-site median MAE / training SD) is the one
tested. No search on the test period.

## 4. Opponents (2026; each forecast raw and bias-corrected by the 30-day trailing mean error per site × lead)

Exactly v1's (PREREG_EARTH §4, as scored in v1), plus two of the lab's own fixed models:

- **Atlas-Earth-10M v1** (the published checkpoint, unchanged), every element;
- **Atlas-WX Stage 2** (published `stage2/wx_s2_s700.pt`, SHA-256 `b248be46…7c51`), weather, 00 UTC starts, if its
  2026 forecasts are made before the scoring run; else "not tested";
- FGN2, FourCastNet v2, Aurora 1.0 if their 2026 forecasts are obtained before the scoring run; else "not tested".

Any opponent not obtained is listed as "not tested", never dropped silently.

## 5. Statistics and claim rule

As PREREG_EARTH §5–§6: MAE per variable; families element × variable × region (India; rest of world) × lead band;
Diebold–Mariano (Newey–West) + 10,000 site-block bootstrap; **WIN** = lower MAE, Holm p < 0.01 within the family and
the interval excludes 0; **LOSS** the mirror; else **TIE**. "Most accurate among the systems tested" only for a family
won against every opponent above. Never "best in the world".

## 6. Predictions (probability each holds; scored once after the test)

| | Prediction | P |
|---|---|---|
| H-1 | Weather day-1 T, rest of world and India: v2 WINs against v1 | 0.85 |
| H-2 | Weather day-1 T, rest of world: v2 WINs against bias-corrected IFS | 0.55 |
| H-3 | Weather day-1 T, India: v2 WINs against bias-corrected AIFS | 0.45 |
| H-4 | Weather day-1 SLP, rest of world: no LOSS against any NWP opponent | 0.50 |
| H-5 | Ocean day-1 wave height: v2 WINs against raw GFS-Wave | 0.60 |
| H-6 | Sunlight day 1: v2 WINs against bias-corrected GFS DSWRF | 0.50 |
| H-7 | Weather day-1 T, India: v2 TIEs or LOSES against Atlas-WX Stage 2 (if tested) | 0.60 |
| H-8 | Across the families v1 and v2 share in 2026, v2 has fewer LOSS cells than v1 | 0.80 |
| H-9 | Air, India, day-1 PM2.5: v2 still WINs against bias-corrected CAMS | 0.60 |

## 7. Order (each step dated when done)

1. This file committed (before any v2 download).
2. Fetch 2026 observations and the guidance archives (GitHub runners; releases `earth-data-v2`, `earth-guidance-v2`).
3. v2 code (`gemb`, guidance loader, 2026 scorer) committed and checked on synthetic data; addendum with the v1
   checkpoint SHA-256 and the exact parameter count.
4. Train and select (Colab).
5. One scoring run on 2026-01-01 → 2026-11-30, no earlier than the date GHCNh holds November 2026 for most stations.
6. Publish all families with losses; GitHub and Hugging Face.

## Addendum 1 (8 Dec 2026, 02:00 IST; before any v2 training, no 2026 forecast error computed)

1. **Code** (step 3), checked on synthetic data only (`train_earth_v2.py --selftest`, `selftest_score_v2.py`):
   `atlas/atlas/model.py` option `guide`, `atlas/earth/train_earth_v2.py`, `score_earth.py --year 2026 --extend
   --v1-opp`, `colab_earth_v2.sh`. `gemb` is linear and factorised through rank 32 (`Linear(k·G → 32)` then
   `Linear(32 → d)`, the second initialised to zero), which keeps the per-hour guidance within the budget.
   **Exact count: 9,942,320 trainable parameters** (v1 9,889,808 + `gemb` 52,512). Function-preserving check at
   step 0 on synthetic data: maximum |v2 − v1| = 0.
2. **v1 checkpoint** warm-started from: `earth10m_best.pt`, SHA-256
   `4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b` (as published on Hugging Face); the Colab script
   refuses any other file.
3. **Scoring guard** (step 5): `colab_earth_v2.sh` runs the single 2026 scoring only if the 2026 weather file shows at
   least half the stations reporting on or after 2026-11-30 (from presence alone); otherwise it stops and the run is
   repeated later.
4. **Atlas-WX Stage 2 on 2026** is not implemented in this scorer; unless its 2026 forecasts are made before the
   scoring run it is listed as "not tested" (and prediction H-7 as not tested).

## Addendum 2 (8 Dec 2026, 16:20 IST; v2 trained, its 2026 scoring run in progress, no 2026 result seen)

1. **Training (step 4) done** on Colab (NVIDIA L4; no A100 available): 40,000 steps, best mean validation error
   0.18904 at step 40,000 (`earth10mH_best.pt`); log `earth10mH.log`. The 2026 data guard passed and the single
   scoring run started at 10:42 UTC.
2. **How H-8 is scored.** H-8 needs v1's own 2026 LOSS cells, which the v2 run does not produce (there v1 is only an
   opponent). After the v2 run ends, the frozen v1 checkpoint (SHA-256 above) is scored once on 2026 with the same
   scorer, data, opponents and guard (`score_earth.py --ckpt earth10m_best.pt --year 2026 --extend`, no guidance,
   output `score_2026_v1`). H-8 counts LOSS cells over the (element, variable, region, lead, opponent) cells present in
   both runs, excluding the cells in which v1 or v2 is itself the opponent. Nothing in v2 depends on this run.
