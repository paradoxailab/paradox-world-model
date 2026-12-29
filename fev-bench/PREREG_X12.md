# Pre-registration: Atlas-TS-X1.2 (written 29 Dec 2026, before any X1.2 number)

X1.1 failed its GIFT-Eval development gate (`RESULT_X1_DEV.md`: 1.433 over 97 configurations, 1.010 without one
blow-up). X1.2 keeps the X1 idea (per-task, per-quantile combination of Atlas-TS with a pool of statistical and
non-transformer forecasters) and changes only what that result points to. Code: `AtlasTSX12Model` in
`atlas-ts-2/model.py`.

| X1.1 failure | X1.2 change |
|---|---|
| a pool member's forecast blew up (m_dense/H/long) | every pool member's quantiles are clipped to [min - 2 range, max + 2 range] of the series' own context; non-finite values fall back to Atlas-TS |
| weights from one holdout window (noisy; bitbrains_rnd got Atlas-TS weight 0) | three rolling holdout windows (newest H steps, the H before, the H before that), at most 300 series each; tasks with fewer than two usable windows use Atlas-TS alone |
| no check that the combination generalises | the weights are fitted on the two older windows and checked on the newest; unless the combination's scaled pinball loss there is at least 3% below Atlas-TS's, the task uses Atlas-TS alone; if it passes, the weights are refitted on all three windows |
| weights all-or-nothing | the fitted weights are shrunk half-way to Atlas-TS |

Unchanged: the pool (Atlas-TS, AutoETS, AutoTheta, AutoARIMA for seasonal period <= 12, drift, seasonal naive,
Hankel-DMD, echo state network), the LP fit, the X1.1 runtime budget, no covariates.

These four numbers (3 windows, 300 series, 3% guard, 0.5 shrinkage) are fixed here and are not tuned on any result.

## Gates

1. GIFT-Eval development check, same protocol as v2/X1 (saved Atlas-TS weights, at most 600 sampled test windows per
   configuration, seed 0), all 97 configurations: X1.2 must be better than v1 (geometric mean of X1.2/v1 CRPS < 1) and
   than v2 (1.0006). **Caveat stated in advance:** GIFT-Eval has now been looked at for v2, X1 and X1.1, so passing this
   gate is weaker evidence than before; it is a sanity gate, not the result.
2. The result is fev-bench (which X1.2's design has not seen): run only if gate 1 passes; reported whatever it is.

## Predictions

* P1: X1.2 / v1 on GIFT-Eval below 1 (P = 0.65); below 0.98 (P = 0.3).
* P2: no configuration worse than v1 by more than 15% (P = 0.6).
* P3: the guard keeps Atlas-TS alone on at least a third of the configurations (P = 0.6).
* P4: on fev-bench, SQL skill above v1's 26.4% (P = 0.55); rank better than 61st of 73 on SQL (P = 0.4).
