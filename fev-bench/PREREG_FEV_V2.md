# Atlas-TS v2 on fev-bench: pre-registration

Written 28 December 2026, before any Atlas-TS v2 forecast on a fev-bench task. v1 stays on the leaderboard as it is;
v2 is a new, separate entry (`atlas-ts-2`).

## Honest context

This is **not a blind test**. The idea comes from v1's merged fev-bench results (61st of 73 on SQL, 65th on MASE),
where a handful of tasks with very short or strongly trending series were far worse than Seasonal Naive
(us_consumption_1Y 8.8×, uk_covid_utla_1W/cumulative 8.7×, world_co2_emissions 4.2×), and AutoETS or AutoTheta beat
Atlas-TS on about 30 of the 100 tasks. v2 is a general rule fixed here, with no per-task or per-dataset choices. It
does not look at any test window. We will report this context with the result.

## The rule (fixed)

For each task:

1. Fit Atlas-TS exactly as v1 (same package commit, same protocol: two context lengths tried with seed 1, seeds 1–3
   at the chosen length, nine quantiles averaged), on window 0's past data only.
2. **Holdout:** the last H steps of each training series (the same holdout Atlas-TS already uses), on at most 1,000
   series chosen with a fixed seed (0) when there are more.
3. Score three candidates on that holdout with the scaled quantile loss (pinball loss averaged over the task's
   quantile levels and the H steps, divided by the series' in-sample seasonal-naive mean absolute error; mean over
   series): **Atlas-TS**, **AutoETS** and **AutoTheta** (statsforecast, fitted on the context before the holdout,
   season length = the task's seasonality, last 1,000 points, as in fev's own statsforecast wrapper).
4. Use a statistical model for the whole task **only if its holdout loss is at least 10% lower than Atlas-TS's**;
   if both qualify, use the lower one. Otherwise use Atlas-TS. (Atlas-TS's own holdout is also its early-stopping
   set, so this comparison leans towards Atlas-TS; the rule accepts that bias.)
5. Forecast every evaluation window with the chosen model from that window's own context. Covariates are not used.

Nothing else changes: no new architecture, no tuning, no choices per dataset.

## Development check (before fev-bench)

The same rule is applied first to GIFT-Eval configurations, using the saved Atlas-TS weights of our GIFT-Eval run
(`PARADOXAIlabs/atlas-ts-gifteval`). If the rule makes the geometric-mean CRPS relative to Seasonal Naive **worse**
than Atlas-TS alone on GIFT-Eval, we stop and do not run fev-bench with it.

## Predictions (written before the run)

* F-1: v2's SQL skill score on fev-bench is higher than v1's 26.4% (P = 0.85).
* F-2: v2 moves up at least 10 positions on SQL (from 61st of 73, same leaderboard code and same set of other
  models) (P = 0.55).
* F-3: v2 is in the top 30 on SQL (P = 0.10).
* F-4: the rule chooses a statistical model on between 10 and 40 of the 100 tasks (P = 0.6).

## Scoring

fev's own leaderboard code (`scripts/generate_fev_bench_figures.py`, baseline Seasonal Naive, missing results imputed,
ordered by win rate), on the fev results directory at the time of scoring plus `atlas-ts-2`. Both v1 and v2 are
reported, wins and losses, whatever the outcome.
