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

## Amendment X1.1, 29 Dec 2026 (runtime only; written before any further X1 result was read)

The five sharded kernels each finished one configuration and then ran for more than six hours on their second
(m4_hourly, seasonal period 24; electricity/15T, period 96). The cause is the holdout stage: AutoARIMA (and on some
data AutoETS/AutoTheta) with a long seasonal period on up to 1,000 series. Results seen so far: the 5 M4 rows of the
first kernel and the same two M4 rows again (m4_yearly 0.1066 -> 0.1068, m4_quarterly 0.0779 -> 0.0742).

X1.1 changes only what the pool is allowed to cost; the combination rule (per-quantile LP weights, non-negative,
summing to 1, minimum scaled pinball loss on the holdout) and the gates are unchanged:

* holdout series for the weights: at most 500 (was 1,000), fixed seed 0;
* AutoARIMA joins the pool only when the seasonal period is at most 12;
* each pool model is first timed on 20 holdout series; if its projected holdout time exceeds 240 s it is left out of
  the pool for that task (logged under `skipped`);
* the echo state network's fixed random reservoir is built once instead of once per series (identical numbers).

The X1.1 check replaces the stopped X1 kernels on the same five shards. Its result is reported against v1 and v2 with
the same gate as X1; the 7 X1 rows above are reported alongside.
