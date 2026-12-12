# Atlas-Earth-10M-A (v3, bias-adaptive guidance): pre-registration (ParadoxAI Lab, 9 December 2026, before any v3 code or training)

v2 ([`PREREG_EARTH_V2.md`](PREREG_EARTH_V2.md), results [`earth/results_v2/SUMMARY.md`](earth/results_v2/SUMMARY.md))
won 160, tied 16 and lost 24 of 200 comparisons on 2026, but it was worse than v1 on India weather (T, Td, SLP).
A post-hoc diagnostic ([`earth/results_v2/diag_india/DIAG_INDIA.md`](earth/results_v2/diag_india/DIAG_INDIA.md))
traced this to the raw guidance, mostly AIFS. v2 learned a fixed correction for AIFS's cold afternoon bias at Indian
stations in 2024–25. In 2026 that bias went away, much of it after AIFS Single v2 became operational (12 May 2026),
and v2 overshot. With AIFS guidance switched off, v2's India day-1 T MAE fell from 1.286 to 1.206 °C. v3 tests the
fix suggested by that diagnosis on data no Atlas-Earth model has seen.

Everything below is fixed now. It changes only through dated addenda written before the result they could affect.
Losses are published with wins.

**Why a new test period.** 2026 was v2's test and its results, and the diagnostic, have been seen, so 2026 cannot
test v3. v3 may train and select on 2026. It is **tested once on 2026-12-01 → 2027-02-28** (90 daily 00 UTC starts).
What the lab holds of that period at this commit: the live workflows (`wx-live`, `delhi-live-log`) fetch recent
station observations and METARs as **inputs** to the Atlas-WX live forecasts and the Delhi log. No error statistic of
any system in the test period has been computed. No v3 training, selection or code reads those files, and the
test-period observations used for scoring are fetched separately after 2027-02-28.

## 1. Model

- **Atlas-Earth-10M-A** = the v1 model (width 448, one shared core) with v2's guidance architecture: a per-element
  rank-32 linear layer `gemb`, second factor initialised to zero, so step 0 equals v1. **Weather guidance is changed
  in two ways; ocean and USCRN guidance stay exactly as in v2.**
  1. **Bias-adaptive weather guidance.** For each system s ∈ {IFS, GFS, AIFS}, station i, variable v ∈ {T, Td, WS,
     SLP} and issued step k ∈ {0, 3, …, 24} h, the trailing bias of the run on day d is

     b_s(i, v, k, d) = mean over the runs d′ = d−30 … d−1 of [F_s(d′, k) − O(d′ + k)],

     over the pairs present. It uses only observations at or before 00 UTC on day d, so it is available when a
     forecast issued at 00 UTC on day d is made. If fewer than 10 pairs are present, b = 0. The model reads, per
     system and step: **F − b** for T, Td, WS and SLP; the wind direction as two unit components (no correction);
     and **b** itself for T, Td and SLP. That is 9 channels per system, plus one presence flag per system:
     **3 × 9 + 3 = 30 channels** (v2: 21).
  2. **Per-system dropout.** During training each system's channels and flag are removed independently with
     probability 0.3, on top of v2's whole-guidance dropout of 0.2.
- **Total trainable parameters ≤ 10,000,000.** The exact count is printed, written into the checkpoint and recorded
  in addendum 1 before training.

## 2. Data and splits

- Sites: v1's frozen site lists, unchanged. Observations for 2026-12-01 → 2027-02-28 are fetched for exactly those
  ids (release `earth-data-v3`, SHA-256 checked) only after 2027-02-28. In the test a station enters a family only if
  ≥ 25% of its test-period values are present (decided from presence alone).
- Guidance: IFS, GFS and AIFS 00 UTC runs at the 8,791 stations, from the Atlas-WX Stage 2 archive (2024-02 → 2025-12),
  release `earth-guidance-v2` (2026-01 → 2026-11) and a new release `earth-guidance-v3` (2026-12 → 2027-02, fetched
  with the same code, `atlas/wx/fetch_nwp_runs.py --hours 0 --max-lead 24`). Issued forecasts may be fetched at any
  time; they contain no outcome.
- **Train:** weather windows 2024-02-01 → 2026-08-31; other elements as v2, extended to 2026-08-31 where their 2026
  data exist. **Validation:** 2026-09-01 → 2026-11-30 (selection only). **Test:** 2026-12-01 → 2027-02-28, **weather
  only, once.** Other elements are not tested in v3; their v2 results stand.
- Scalers, climatologies and fitted tides: v1's, unchanged.

## 3. Training and selection

- **v3:** warm start from v1 (`earth10m_best.pt`, SHA-256 `4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b`),
  fresh zero-initialised `gemb`. 40,000 steps; AdamW, lr 3e-4, cosine schedule, 1,000 warm-up steps; loss, batch and
  element sampling as v2; seed 901. The checkpoint with the lowest mean validation error (as v2) is the one tested.
- **Control C** (to separate the fix from the extra training data): the v2 recipe exactly (raw guidance, 21 channels,
  whole-guidance dropout only) on v3's training window, seed and steps, warm-started from v1. Selected the same way.
- The two runs differ only in the weather guidance encoding and the per-system dropout. That is two changes, not
  one, and is stated as such. No search on the test period.

## 4. Opponents (test period; each raw and bias-corrected by the 30-day trailing mean error per site × lead)

- ECMWF IFS, NOAA GFS, ECMWF AIFS (00 UTC runs);
- **Atlas-Earth-10M v1** and **Atlas-Earth-10M-H (v2)**, the published checkpoints, unchanged (v2 reads its raw
  guidance as in its test);
- **Control C** (§3);
- persistence; climatology.

Any NWP model change during the test period (ECMWF and NCEP change logs) is recorded and is not a reason to exclude
data. Any opponent not obtained is listed as "not tested".

## 5. Statistics and claim rule

As v2: MAE per variable (wind direction angular); families = variable × region (India: station ids `IN*`; rest of
world) × day 1. Diebold–Mariano (Newey–West) + 10,000 site-block bootstrap. **WIN** = lower MAE, Holm p < 0.01 within
the family and the bootstrap interval excludes 0; **LOSS** the mirror; else **TIE**. "Most accurate among the systems
tested" only for a family won against every opponent above. Never "best in the world".

## 6. Predictions (probability each holds; scored once after the test)

| | Prediction | P |
|---|---|---|
| A-1 | India day-1 T: v3 WINs against v2 | 0.70 |
| A-2 | India day-1 Td: v3 WINs against v2 | 0.70 |
| A-3 | India day-1 T: v3 WINs against Control C (the fix, not the data) | 0.55 |
| A-4 | India day-1 T: v3 WINs against v1 | 0.55 |
| A-5 | Rest of world day-1 T: no LOSS against v2 | 0.75 |
| A-6 | India day-1 T: \|mean error\| of v3 < 0.30 °C | 0.65 |
| A-7 | India day-1 T: v3 WINs against bias-corrected AIFS | 0.30 |
| A-8 | Rest of world day-1 T: v3 WINs against bias-corrected AIFS | 0.35 |
| A-9 | Rest of world day-1 SLP: v3 still LOSES against bias-corrected IFS | 0.85 |
| A-10 | Over the weather families v2 and v3 share, v3 has fewer LOSS cells than v2 (v2 frozen, scored once on the same test period with the same scorer, excluding cells where v2 or v3 is the opponent) | 0.65 |

## 7. Order (each step dated when done)

1. This file committed (before any v3 code, training or test-period scoring data).
2. v3 code (bias-adaptive guidance, per-system dropout, Control C option, test-period scorer) committed and checked on
   synthetic data; addendum 1 with the exact parameter counts and the v2 checkpoint SHA-256.
3. Train and select v3 and Control C (Colab). Allowed from now, since training and validation data end 2026-11-30.
4. Fetch the guidance for 2026-12 → 2027-02 (monthly, as each month ends) and, after 2027-02-28, the test-period
   observations (release `earth-data-v3`).
5. One scoring run on 2026-12-01 → 2027-02-28, only when the weather file shows at least half the stations reporting
   on or after 2027-02-28. Then one scoring run of frozen v2 on the same period (for A-10).
6. Publish all families with losses; grade A-1 … A-10; GitHub and Hugging Face.

## Addendum 1 (9 Dec 2026, 01:00 IST; before any v3 or Control C training)

1. **Code** (step 2), checked on synthetic data only (`train_earth_v3.py --selftest`: trailing bias equals a direct
   computation, 30 weather channels, short v3 run with resume, short Control C run): `atlas/earth/train_earth_v3.py`
   (reuses `train_earth_v2.py`'s loop), `colab_earth_v3.sh`. Per-system dropout acts during training only.
2. **Exact counts** (width 448): **Atlas-Earth-10M-A 9,944,048** trainable parameters; **Control C 9,942,320** (the
   v2 architecture). Both ≤ 10,000,000.
3. **Checkpoints:** v1, which both start from, has SHA-256 `4eab8ad2…839b`; the Colab script refuses any other file.
   The v2 opponent checkpoint is `earth10mH_best.pt` as published on Hugging Face (PARADOXAIlabs/atlas-earth-10m-h,
   `SHA256SUMS`). The training log prints its SHA-256.
4. **Training data:** weather observations 2014-2025 plus release `earth-data-v2` (2026-01-01 → 2026-11-30), appended
   with v1's scalers. Guidance: the Stage 2 archive (2024-02 → 2025-12) plus release `earth-guidance-v2`
   (2026-01 → 2026-11).
5. **The test-period scorer** (2026-12-01 → 2027-02-28: v3, Control C, frozen v1 and v2, IFS, GFS, AIFS) is not
   written yet. It will be committed and checked on synthetic data, in a dated addendum, before the test-period
   observations are fetched (step 4) and before the scoring run (step 5).

## Addendum 2 (10 Dec 2026, 23:59 IST; before any test-period observation is fetched for scoring, and before training has finished)

1. **Test-period scorer (addendum 1 item 5), committed and checked on synthetic data:**
   - `atlas/earth/score_earth_v3.py` scores weather only. Every system is compared on the same site-hours: v3,
     Control C, v2 (reading its raw guidance, as in its own test), v1, IFS, GFS, AIFS, persistence and climatology,
     each raw and bias-corrected. Families are India / rest of world, day 1. Statistics and verdicts reuse
     `score_earth.py` unchanged.
   - `--primary v2` produces the frozen-v2 run that A-10 needs.
   - `selftest_score_v3.py` passes with both primaries.
2. **Test-period data:**
   - `atlas/earth/fetch_wx_v3.py` fetches GHCNh for 2026-12-01 → 2027-02-28 for the 8,791 stations, with QC as in
     `fetch_ghcnh_all.py`.
   - Workflow `earth-v3-data.yml` has two jobs:
     - `nwp`: guidance runs for 2026-12, 2027-01 and 2027-02, fetched as each month ends, into release
       `earth-guidance-v3`.
     - `obs`: the observations, into release `earth-data-v3`. It refuses to run before 2027-03-01.
3. **Scoring run:** `colab_score_v3.sh` refuses to score until three conditions hold: training has finished, the v1
   SHA-256 matches, and the test-period weather file shows at least half the stations reporting on or after
   2027-02-28. It then scores once with v3 as primary and once with v2 as primary, and prints the SHA-256 of every
   checkpoint it scores.
4. **Training status:** the first Colab run of v3 stopped near step 26,000, when the runtime ended (no error; best
   step so far 6,000). It resumes from `earth10mA_last.pt`. Control C has not started. The training scripts now
   retry release downloads after a connection reset. Nothing else changed.

## Addendum 3 (11 Dec 2026, 12:40 IST; training paused at about step 26,000, nothing about the model changed)

1. **Training environment only.**
   - Checkpoints are now written atomically (to a temporary file, then renamed), so a runtime that dies mid-save
     cannot corrupt `earth10mA_last.pt`. A checkpoint that cannot be read stops the run rather than being skipped.
   - `colab_earth_v3.sh` refuses to start without High RAM. A restart on 10 Dec was killed while appending the 2026
     data on a standard-RAM runtime; it ran no training step and left the checkpoints unchanged.
   - Model, data, optimiser, schedule, seed and step count are unchanged.
2. **Compute:** on 11 Dec Colab refused GPUs on the Pro+ account (usage limits). Training resumes from the saved
   checkpoint when a GPU is granted again. Waiting changes nothing in the test, which begins 2026-12-01 and is scored
   only after 2027-02-28.

## Addendum 4 (12 Dec 2026, 13:00 IST; step 3 done: v3 and Control C trained and selected, no test-period data read)

1. **Training finished.** Logs, validation histories and the run output are in
   [`earth/results_v3/`](earth/results_v3/TRAINING.md).
   - **v3** resumed at step 26,000 on 11 Dec (log: `resumed at step 26000, best 0.20157`) and finished 40,000 steps.
   - **Control C** then ran all 40,000 steps.
   - Both runs used a Tesla T4 with 53 GB RAM, including v3's first 26,000 steps on 8 Dec. On a T4 the training loop
     uses float16 with a gradient scaler, because the T4 has no bfloat16. Model, data, optimiser, schedule, seed and
     step count are as pre-registered.
2. **Selected checkpoints** (lowest mean validation error, 2026-09-01 → 2026-11-30, as §3):

   | Run | Selected step | Mean | Weather | Air | Ocean | Sea level | USCRN | Rivers |
   |---|---|---|---|---|---|---|---|---|
   | v3 (`earth10mA_best.pt`) | 40,000 | 0.20080 | 0.2053 | 0.2296 | 0.2102 | 0.1725 | 0.0973 | 0.2900 |
   | Control C (`earth10mC_best.pt`) | 38,000 | 0.20088 | 0.2055 | 0.2291 | 0.2106 | 0.1721 | 0.0974 | 0.2905 |

   On validation the two are within 0.2% of each other in every element. Validation chose the checkpoints and
   decides nothing else. Predictions A-1 … A-10 are graded only on the test.
3. **Frozen files.** `earth10mA_best.pt` (39,867,735 bytes, written 2026-12-11 21:18 UTC) and `earth10mC_best.pt`
   (39,860,823 bytes, written 2026-12-12 00:10 UTC) are not retrained or edited from here on. The scoring run prints
   the SHA-256 of every checkpoint it scores (addendum 2 item 3); the sizes and write times above let anyone check
   that the scored files are these.
4. **Correction to addendum 2 item 4.** That item said the best step so far was 6,000. Drive's copy of the log had
   stopped at step 9,400. The full log shows new bests up to step 26,000 (0.20157).
5. **Next (step 4):** guidance for 2026-12, 2027-01 and 2027-02, fetched as each month ends. Then the test-period
   observations after 2027-02-28, and one scoring run.

## Addendum 5 (12 Dec 2026, 14:00 IST; before any test-period observation is fetched for scoring)

1. **v3 and Control C are published before their test**, on Hugging Face (`PARADOXAIlabs/atlas-earth-10m-a`,
   with `SHA256SUMS`) and in this repository (card `atlas/earth/hf_card_v3/`, script
   `atlas/earth/publish_hf_earth_v3.py`). §7 step 6 had planned publication after the test. Publishing earlier freezes
   the files in public: the scoring run must report the same SHA-256 values. Nothing about the test, the opponents,
   the statistics or the predictions changes. SHA-256 of the frozen files:
   - `earth10mA_best.pt` (v3): `174518c9f54ebcadd1e45c6eb1d9dcec966f36b390200952dcb7d631b54b532f`
   - `earth10mC_best.pt` (Control C): `82a5de1c84f6ad9041dba63c028babf89ba83bbaa88fcf88ea1ff3e2ccedc428`
   - opponents, unchanged: v2 `5a598344cbf470b14bdb73f3811ac2eeb7ef241a46f390c2d053f993faee1cbe`, v1 `4eab8ad2…839b`
2. **Exploratory India validation check** (`atlas/earth/val_india_v3.py`): day-1 errors of v1, v2, Control C and v3
   at the Indian stations and a fixed random sample of 400 other stations, **validation period 1 Sep – 30 Nov 2026
   only**. It reads no test-period data. It grades no prediction and changes no rule; A-1 … A-10 are graded only on
   the test.

## Addendum 6 (12 Dec 2026, 15:00 IST; before any replicate training and before any test-period observation is fetched for scoring)

1. **Seed replicates.** v3 and Control C are retrained with seeds **902** and **903**. Data, warm start (v1),
   steps, schedule, batch and checkpoint selection (lowest mean validation error) are exactly as §3. Only the seed
   differs. They train on Kaggle (GPU, about 29 GB RAM). The 2014–2025 weather is therefore held on disk (the
   on-disk path of `train_earth.py`, which keeps the same float16 values), and the 2026 data are appended on disk.
   Mixed precision is float16, as for seed 901 on the T4.
2. **The graded models do not change.** A-1 … A-10 are graded on the seed-901 checkpoints, whose SHA-256 values are
   in addendum 5.
3. **How the replicates are reported** (same test, same scorer, run once with the main scoring): for each weather
   family, v3 − Control C day-1 MAE for each seed pair (901, 902, 903; v3 seed s against Control C seed s). The
   effect of the bias fix on a family is called **consistent across seeds** only if the seed-901 verdict is WIN or
   LOSS **and** all three seed pairs give a difference of the same sign. Otherwise it is called **not
   distinguishable from seed variation**. No prediction is added or changed.
4. The exploratory India validation check (addendum 5) is repeated for the replicates. Like the original, it grades
   nothing.
5. A replicate that has not finished training by 2027-02-28 is reported as not run. Nothing else changes.
6. **Note (12 Dec 2026, 16:30 IST; before any replicate finished).** The first Kaggle attempt was stopped at step
   2,000, when its weather validation error was 0.49 against seed 901's 0.22. The on-disk path had recomputed the
   weather scalers from the data, and they differ from the scalers v1 stored and every Atlas-Earth model uses
   (computed: mean T 12.61, SLP 1014.97; v1: 6.84, 552.36). v1's in-memory statistics were accumulated in float32 over
   about 10⁸ values. They are not the exact means, but they are one fixed affine scaling that v1, v2, v3 and Control C
   all train and score with, so they are kept. The replicates now load v1's stored scalers (`ATLAS_WX_SCALERS`). On
   the restart, seed 902's weather validation error at step 2,000 is 0.2238 (seed 901: 0.2247). Nothing else changed.
7. **Seed 902 finished (13 Dec 2026, 00:35 IST; before any test-period observation is fetched for scoring).** Kaggle
   run of 23,010 s on 2× T4. Selected checkpoints, by the same rule as seed 901 (lowest mean validation error):
   v3 step 40,000, validation 0.20073 (weather 0.2052), SHA-256 `2d550acb9a5ed78af2460ed7695fa1cf0f2c76ff1c03184a2000b42761cd5bc9`;
   Control C step 36,000, validation 0.20077 (weather 0.2055), SHA-256 `a0d5e4d5722913a58de2198a37a349e4e0fd9f3793ba61e67b7cda4e006b6b25`.
   Both are on Hugging Face (`replicates/seed902/`, SHA-256 verified after upload) and frozen from now on. Exploratory India
   check (addendum 5 rules, not the test): India day-1 T, v3 − Control C = −0.024 °C [−0.035, −0.015], v3 better at 83
   of 112 stations (seed 901: −0.020 [−0.030, −0.011]); India Td +0.004 [−0.006, +0.015]; rest of world Td +0.027
   [+0.021, +0.033] and SLP +0.059 [+0.046, +0.073], worse, as with seed 901. Record:
   `atlas/earth/results_v3/replicates/seed902/`. Seed 903 started training at about 00:00 IST, 13 Dec.
