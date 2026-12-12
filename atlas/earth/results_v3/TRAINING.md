# Atlas-Earth-10M-A (v3) and Control C: training record (12 December 2026)

Pre-registration: [`../../PREREG_EARTH_V3.md`](../../PREREG_EARTH_V3.md). This is step 3 (train and select).
**It is not a result.** The test is 2026-12-01 → 2027-02-28 (weather) and is scored once, after 2027-02-28.

| | v3 (bias-adaptive guidance) | Control C (v2 recipe, same data) |
|---|---|---|
| Trainable parameters | 9,944,048 | 9,942,320 |
| Steps | 40,000 (resumed at 26,000) | 40,000 |
| Selected checkpoint | step 40,000 | step 38,000 |
| Mean validation error (6 elements) | **0.20080** | **0.20088** |
| Weather validation error | 0.2053 | 0.2055 |
| GPU | Tesla T4, 53 GB RAM (float16) | Tesla T4, 53 GB RAM (float16) |

![validation curves](figs/v3_vs_C_validation.png)

**What this shows.** On validation (Sep–Nov 2026, all stations pooled) v3 and Control C are equal to within 0.2% in
every element. So far there is no sign that the bias-adaptive guidance helps overall. v3 was built for India, where
AIFS's bias shifted in 2026, and for the test period, which neither model has seen. The pre-registered predictions
(A-1 to A-10) are about India and the rest of the world on the test, and only the test can grade them.

**India check (exploratory, validation only):** [val_india/VAL_INDIA.md](val_india/VAL_INDIA.md). India day-1 temperature
error is v3 0.869 °C, Control C 0.888, v2 1.166 and v1 1.055; v2's +0.64 °C warm bias is gone.

Files: `train_earth10mA.log`, `train_earth10mC.log`, `earth10mA_hist.json`, `earth10mC_hist.json`,
`colab_earth_v3.out` (every Colab attempt since 8 Dec, including the failed ones), `figs/`
(`python3 atlas/earth/figs_v3_train.py`).
