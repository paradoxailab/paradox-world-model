# Atlas-TS v2: GIFT-Eval development check, result (29 Dec 2026)

Rule and gate: `PREREG_FEV_V2.md`. Run: Kaggle `aditya16kumar/atlas-ts-v2-dev-gifteval` (CPU), saved Atlas-TS weights,
up to 600 sampled test windows per configuration. The run reached Kaggle's 12-hour limit after **87 of 97**
configurations; the gate is computed on those 87.

**Result: geometric mean of v2/v1 CRPS = 1.0006 -> STOP.** v2 is very slightly worse than v1 and does not go to
fev-bench.

The rule switched away from Atlas-TS on 4 configurations:

| configuration | chosen | v1 CRPS | v2 CRPS |
|---|---|---|---|
| ett2/W/short | AutoETS | 0.3381 | 0.1152 |
| us_births/M/short | AutoETS | 0.0104 | 0.0120 |
| bitbrains_rnd/5T/short | AutoTheta | 0.5037 | 0.6596 |
| bitbrains_rnd/H/short | AutoTheta | 0.6742 | 1.3741 |

Reading: picking one model per task from a single holdout fixes occasional disasters but also makes confident wrong
switches. Prediction F-1..F-4 are not tested, since v2 is not run on fev-bench.
