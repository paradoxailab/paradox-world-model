# Atlas-TS-X1.1: GIFT-Eval development check — STOP

Pre-registration: `PREREG_X1.md` (with the X1.1 runtime amendment of 29 Dec 2026). Code commit f02e57c, Kaggle
kernels `aditya16kumar/atlas-ts-x1-dev-s0..s4` (version 2), CPU. Saved Atlas-TS weights of the submitted GIFT-Eval run;
the same sampled test windows (at most 600 per configuration, seed 0) for v1 and X1.1. All 97 configurations finished.
Per-configuration numbers: `results/x11_gifteval_dev.csv`.

| | configurations | geometric mean of X1.1 / v1 CRPS | better | worse |
|---|---:|---:|---:|---:|
| all | 97 | **1.433** | 41 | 49 |
| without m_dense/H/long (blow-up, see below) | 96 | **1.010** | 41 | 48 |

Gate: X1 must beat v1 (< 1) and v2 (v2/v1 = 1.0006). **X1.1 fails: it does not go to fev-bench.**

What went wrong, in the numbers:

* **One blow-up.** On m_dense/H/long a pool model's test-window forecast was astronomically large (X1.1 CRPS 7e13
  against 0.12). Nothing in X1.1 bounded a pool member's forecast.
* **bitbrains_rnd** (all four configurations 20-67% worse): seasonal naive won the single holdout window on these spiky
  series and Atlas-TS got weight 0.
* **One holdout window is little evidence.** By test size: fewer than 50 test windows 0.993 (26 configs), 50-300 0.972
  (21), 300+ 1.036 (49).
* Where it helped: ett2/W 0.338 -> 0.118, covid_deaths 0.078 -> 0.036, solar/W 0.150 -> 0.129, saugeen/M, hospital/M,
  m4_quarterly, solar/H.

The two non-transformer methods: Hankel-DMD was the top-weighted model at the median on 1 of 97 configurations
(jena_weather/D) and was skipped by the runtime budget on 13; the echo state network was never the top model. Prediction
X-2 (one of them gets at least 10% median weight on at least 15% of tasks) is checked in the full weights in the Kaggle
output; X-1 (X1 better than v1, P = 0.85) failed.

Note: an interim figure of 0.986 over the first 44 configurations was reported in chat while the run was going; the
second half reversed it.
