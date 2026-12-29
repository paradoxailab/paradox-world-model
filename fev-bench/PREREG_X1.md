# Atlas-TS-X1 on fev-bench: pre-registration

Written 28 December 2026, before any X1 forecast on GIFT-Eval or fev-bench. Plan: `PLAN_ATLAS_TS_P.md`, stage 1.
Like v2 (`PREREG_FEV_V2.md`), the idea follows from v1's fev-bench results, so this is not a blind test.

## The method (fixed)

Per task: fit Atlas-TS exactly as v1 on window 0's past data. On the holdout (the last H steps of each training
series, at most 1,000 series, fixed seed 0), forecast with a pool of eight models:

* Atlas-TS (v1);
* statistical: AutoETS, AutoTheta, AutoARIMA, random walk with drift, seasonal naive (statsforecast);
* **outside the transformer / LLM family (experiments):** Hankel-DMD (a Koopman-operator method: linear dynamics on a
  delay embedding) and an echo state network (reservoir computing: a fixed random recurrent network of 200 units with
  a ridge-regression readout). Their quantiles come from the task's pooled, scaled backtest errors.

For every quantile level separately, combination weights (non-negative, summing to 1) are fitted by linear
programming to minimise the scaled pinball loss on the holdout (at most 20,000 points, fixed seed). Each evaluation
window is forecast by every model with a positive weight, combined with those weights, and quantiles are sorted.
No covariates yet (stage 1b adds a covariate-aware gradient-boosted model).

## Gates

* GIFT-Eval development check (saved Atlas-TS weights, same sampled test windows as the v2 check): X1 must improve on
  v1 (geometric mean of X1/v1 CRPS < 1) and on v2. If not, it does not go to fev-bench.
* The two new methods are kept in the pool only as long as they receive weight; we report how often they do.

## Predictions

* X-1: on GIFT-Eval, X1 is better than v1 overall (P = 0.85) and better than v2 (P = 0.7).
* X-2: Hankel-DMD or the echo state network receives at least 10% weight at the median on at least 15% of tasks (P = 0.4).
* X-3: on fev-bench, X1's SQL skill exceeds 33% (P = 0.5); top 40 on SQL (P = 0.45).

## Note added 29 Dec 2026 (before any X1 result was read beyond the first 5 configurations)

The first X1 check finished only 5 of 97 GIFT-Eval configurations in Kaggle's 12-hour limit (the eight-model pool on
up to 1,000 holdout series is slow on CPU). The method is unchanged; the configurations are split over five Kaggle
kernels (`--shard k --shards 5`) so the check can finish. The 5 finished rows (all M4) are reported with the rest.
