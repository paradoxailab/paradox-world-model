# Atlas-Earth-10M: pre-registration (ParadoxAI Lab, 4 December 2026, before any Atlas-Earth data is downloaded)

The lab's flagship: one model of the Earth elements that change physically, weather included, with **at most 10,000,000
trainable parameters in total** (all elements together), built so it runs on an ordinary CPU server and inside AtlasWeb.
India is the focus of the scoring and of the product; the rest of the world is used for training (more data) and scored
too. Plan and source checks: [`PLAN_EARTH.md`](PLAN_EARTH.md). Every loss is published next to every win. Nothing here
is changed after data is downloaded except by dated addenda written before the result they could affect; the single
2025 scoring run is the last step. The Atlas-WX live test ([`PREREG_WX.md`](PREREG_WX.md)) is separate and untouched.

## 1. Elements, truth and where each is scored

| # | Element | Variables (hourly unless stated) | Truth | Scored in India? |
|---|---|---|---|---|
| E1 | Weather | T, Td, WD, WS, SLP, P6 | GHCNh, the 8,791 frozen Atlas-WX stations (161 in India) | yes |
| E2 | Air | PM2.5, NO₂, O₃ | OpenAQ archive on AWS (CPCB and other networks), every location with ≥ 1 year of data | yes |
| E3 | Ocean | wave height, dominant period, sea-surface temperature | NOAA NDBC buoys, incl. Indian Ocean buoys reported there | Indian Ocean buoys, if ≥ 3 qualify |
| E4 | Sea level | water level and surge (level minus fitted tide) | UHSLC fast-delivery hourly gauges | Indian gauges, if ≥ 3 qualify |
| E5 | Rivers | daily discharge | USGS daily values | **no** (no free Indian gauge archive reached; India outputs are labelled "not verified") |
| E6 | Sunlight | GHI | NOAA USCRN, SURFRAD | **no** (as E5) |
| E7 | Soil | soil moisture and temperature, 5 and 10 cm | NOAA USCRN | **no** (as E5) |
| E8 | Slow (monthly) | Niño 3.4, Indian Ocean Dipole (DMI), all-India monsoon rainfall, global temperature anomaly, Mauna Loa CO₂, Arctic sea-ice extent, NH snow cover | NOAA PSL/CPC, IITM, NASA GISTEMP v4, NOAA GML, NSIDC, Rutgers | the India-relevant indices (DMI, all-India rainfall, Niño 3.4) are reported first |

Earthquakes and volcanoes: monitoring only, never forecast (`PLAN_EARTH.md` §1).

A site qualifies if it has ≥ 50% of hours (days, for E5) present in the validation year and in the test year. The site
lists are written by the fetchers from the data alone (no forecast looked at) and frozen with their SHA-256 in an
addendum before training starts.

## 2. Splits (fixed now)

- E1–E7: **train** through 2023, **validation** 2024 (model selection and early stopping only), **test** 2025, once.
- E8: train through 2014, validation 2015–2017, **test 2018–2025** (hindcasts issued each month from data up to the
  month before, leads 1–6 months), once.
- Inputs never include data after the forecast start. Climatologies, scalers and fitted tides use training years only.

## 3. Model and selection

- **Atlas-Earth-10M**: the Atlas design (`atlas/atlas/model.py`) with one core shared by all elements and, per element,
  its own input layer, output layer, forcing embedding and geometry-bias MLP (the Atlas-100M arrangement). The core
  width is the largest that keeps the total — core plus every element's layers — at or under 10,000,000; the exact
  count is printed at start and written into the checkpoint.
- Trained from scratch on E1–E8 together (no weights from Atlas-WX or any other model), elements sampled in proportion
  to the square root of their training windows. Each element: 10/50/90% quantiles, pinball loss, physical bounds.
- One run, seed 800; the checkpoint with the lowest validation error (mean over elements of MAE / training standard
  deviation) is the one tested. No hyperparameter search on the test year.
- Pure model: no NWP or other opponent forecast is read as input in this version (a hybrid version, if made, gets its
  own addendum before its training).

## 4. Opponents (each raw and, where it is a forecast, bias-corrected by the 30-day trailing mean error per site × lead)

| Element | Opponents |
|---|---|
| E1 | ECMWF IFS, NOAA GFS, ECMWF AIFS (the Atlas-WX archives); Atlas-WX Stage 2 (the lab's own specialist); FGN2 (WeatherNext 2), FourCastNet v2 and Aurora 1.0 if their 2025 forecasts are obtained before the scoring run (§`PLAN_EARTH.md` 4b) |
| E2 | CAMS global (Open-Meteo archive); persistence; climatology |
| E3 | NOAA GFS-Wave (AWS); ECMWF WAM (Open-Meteo marine); persistence; climatology |
| E4 | fitted harmonic tide + persistence of the surge; STOFS where it covers the gauge |
| E5 | NOAA National Water Model (medium range); GloFAS (Open-Meteo); persistence |
| E6 | GFS DSWRF; IFS ssrd if reachable; clear-sky scaled persistence |
| E7 | persistence; GFS soil moisture |
| E8 | damped persistence; climatology; the IRI ENSO plume mean for Niño 3.4 if its archive is found before scoring |

Opponent forecasts are fetched after this file is committed and before the scoring run; any opponent not obtained is
listed as "not tested", not dropped silently.

## 5. Statistics, families, WIN / TIE / LOSS

- Scores: MAE per variable (CRPS also reported for the quantiles). Both forecasts in a pair on the same site-hours.
- **Families:** element × variable × region (India; rest of world) × lead band (E1–E4, E6: day 1, days 2–3, days 4–7
  where forecast; E5, E7: days 1–3, 4–10; E8: months 1–3, 4–6). Holm within each family over its opponents.
- Diebold–Mariano (Newey–West) on daily (E8: monthly) mean loss differences + site-block bootstrap (10,000) 95% interval.
  **WIN:** lower error, Holm-adjusted p < 0.01 and the interval excludes 0; **LOSS** the mirror; else **TIE**.
  E8 has one series per index, so its verdicts use the monthly DM test alone and are reported as indicative.

## 6. Claim rule

"Atlas-Earth-10M is the most accurate site-level forecast of <variable> at <lead band> in <region> among the systems
tested" only if it WINs against **every** opponent of §4 in that family. "Best Earth model in the world" or any
comparison with language-model milestones is never claimed. All families are published, wins and losses.

## 7. Predictions (probability that each holds; scored once, after the test)

| | Prediction | P |
|---|---|---|
| E-1 | E1 weather, India, day 1, T: WIN against raw IFS, GFS and AIFS | 0.80 |
| E-2 | E1: Atlas-Earth-10M is **worse** than Atlas-WX Stage 2 on day-1 T in India (the specialist reads NWP; this does not) | 0.85 |
| E-3 | E2 air, India, day 1, PM2.5: WIN against raw CAMS | 0.80 |
| E-4 | E2 air, India, day 1, PM2.5: WIN against bias-corrected CAMS | 0.50 |
| E-5 | E3 ocean, day 1, wave height: WIN against raw GFS-Wave | 0.35 |
| E-6 | E4 sea level, day 1: WIN against fitted tide + surge persistence | 0.45 |
| E-7 | E5 rivers, days 1–3: WIN against the National Water Model | 0.30 |
| E-8 | E6 sunlight, day 1: WIN against raw GFS DSWRF | 0.55 |
| E-9 | E8: Niño 3.4 months 1–3 is a TIE or LOSS against damped persistence | 0.70 |
| E-10 | Joint training does not make E1 worse: Atlas-Earth-10M's 2024 validation E on weather within 3% of a weather-only run of the same size | 0.50 |

E-10 needs a weather-only run of the same design and size, trained with the same seed and schedule; it is run alongside.

## 8. Order (each step dated in the README when done)

1. This file committed (before any download).
2. Overnight fetch of the truth data (`atlas/earth/fetch_earth.py`, GitHub runners) to the release `earth-data-v1`;
   site lists and SHA-256 frozen by addendum.
3. Train Atlas-Earth-10M and the weather-only control (Colab or any GPU); select on validation.
4. Fetch the opponents' 2025 forecasts; then one scoring run on 2025 (E8: 2018–2025).
5. Publish results with losses; put the India forecasts into AtlasWeb (preview first, deployed only after the lab owner
   approves); start live runs with committed forecasts, as `wx-live`.

## Addendum 1 (4 Dec 2026, 03:30 IST; data fetched, nothing trained, no forecast looked at)

1. **Indian air monitors.** The OpenAQ archive lists India's monitors (CPCB, DPCC, state boards, IMD) under new
   location ids from 2025 and under older ids before; with the §1 rule applied to single ids only 3 Indian locations
   qualified (577 Indian locations have 2025 data, none of them any 2023–2024 data under the same id). Rule added now:
   each Indian location with 2025 data is joined with every older Indian location within 1 km (2018–2024 years), the
   hourly values averaged where they overlap; the §1 qualification (≥ 50% of hours in 2024 and in 2025) is then applied
   to the joined series (`fetch_earth.py air-india-index`, `air-india`; files `air_in_<k>.npz`). The global training
   sample (800 non-Indian locations, 2022–2025) is unchanged.
2. **Sunlight:** SURFRAD is not fetched in v1; E6 uses USCRN only (155 qualifying stations).
3. **All-India rainfall:** the copy reached (IRI Data Library, IITM series) does not cover the E8 test years; the index
   is used for training and reported, but its 2018–2025 verdicts are "not scorable" unless a later copy is found
   before the scoring run.
4. **Fetched so far** (release `earth-data-v1`): ocean 376 buoys, sea level 204 gauges, rivers 8,615 gauges, USCRN
   155 stations, 7 slow indices, air 803 global-sample locations (of 9,225 qualifying worldwide).

## Addendum 2 (4 Dec 2026, 04:00 IST; nothing trained, no forecast looked at)

The joined Indian series (addendum 1) still qualify at only 3 sites: the archive holds almost no Indian monitor data
for 2024 under any id (72 of 577 monitors have an older id within 1 km, and those carry little 2024 data). Rule now
for Indian air sites only: **≥ 50% of 2025 hours present** (the test year); 2024 is not required. Consequences, stated
before training: Atlas-Earth-10M sees almost no Indian air data in training (whatever 2018–2023 data the joined older
ids carry), so its 2025 Indian air forecasts are close to **zero-shot transfer** from the global sample; model
selection on 2024 uses the global sample only. Predictions E-3 and E-4 are kept as written, and the result is
reported as zero-shot.
Result of the rule (data only): 481 of 577 Indian monitors qualify (`air_in_0` … `air_in_7`).

## Addendum 3 (4 Dec 2026, 14:35 IST; training restarted, no test-year forecast looked at)

The first training run (started 13:25 IST on a Colab T4) was stopped at step ~18,000 because of a scaling bug: sites
standardised per site (sea level, rivers, slow indices) with no training-years data fell back to mean 0 / std 1, so
two sea-level gauges with no 2014–2023 data entered the loss in raw millimetres (sea-level validation error ~1.9 in
standardised units). Rule added: such an element's sites need ≥ 5% of training steps present to be used (per-site
scalers come from training years only, §2). The run was restarted from scratch with the same seed and settings; the
stopped run's files are kept aside (`PWM-EARTH/runs/aborted_1/`) and are not used. Only validation (2024) numbers were
seen.

## Addendum 4 (5 Dec 2026, 13:05 IST; no test-year forecast looked at)

The restarted run (addendum 3) stopped at step 82,000 when its Colab runtime ended (4 Dec, 19:20 IST). It was resumed
on 5 Dec from its own step-80,000 checkpoint (`earth10m_last.pt`: weights, optimiser, schedule and validation history),
same seed and settings, on a Colab T4; steps 80,000–82,000 are run again. Nothing else changes. Validation (2024) at
step 80,000: mean 0.2640 (weather 0.26, air 0.224, ocean 0.307, sea level 0.179, USCRN 0.13, rivers 0.328, slow 0.413).

## Addendum 5 (5 Dec 2026, 22:20 IST; no test-year forecast looked at)

The resumed run (addendum 4) was on a Colab runtime without background execution: it stopped whenever the laptop
running the tab slept or the tab closed, and on the 12 GB runtime it ran out of memory on resume. From now on the run
that is scored is a **fresh run from scratch** on a Colab Pro+ runtime with background execution (any of A100, L4 or T4; High
RAM), same code (`atlas/earth/train_earth.py`), same data releases (SHA-256 checked), seed 800, 120,000 steps, same
selection rule (§3). If its runtime ends it resumes from its own `earth10m_last.pt` (as addendum 4). The earlier run
(`aborted_1/` and the `earth10m` checkpoints up to step 82,000 on the first Drive) is set aside: it is never scored or
published as a result, and its validation numbers (addendum 4) are reported only as history. The weather-only control
(E-10) is trained after it on the same runtime type. Nothing else changes.
