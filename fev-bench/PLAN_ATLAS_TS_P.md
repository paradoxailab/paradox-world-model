# Atlas-TS-P: a pretrained Atlas-TS for fev-bench (plan, 28 Dec 2026)

Aim stated by the team: a top-10 place on fev-bench. This file records what that takes, the plan, and the gates.
Nothing here is a claim of a result.

## What the top 10 looks like (fev's own leaderboard code, results at commit 9008828, SQL)

| | win rate | skill vs Seasonal Naive |
|---|---|---|
| 1st, Chronos-3 (Large) | 92.1% | 53.5% |
| 10th, Zitra-Titan-3.5 | 77.2% | 50.5% |
| 28th, Farda-1-4M (4M parameters, pretrained) | 62.3% | 49.4% |
| 60th, TFT (best trained-from-scratch model) | 22.0% | 32.2% |
| 61st, Atlas-TS v1 (ours) | 20.6% | 26.4% |

Every one of the top 15 is pretrained on a large corpus and forecasts zero-shot. Size is not the barrier (Farda-1-10M is
21st, Farda-1-28M 14th); pretraining is. 42 of the 100 tasks have covariates and 35 have several target variables,
which the leaders use. **Top 10 is a stretch goal; top 30 is the realistic first target.**

## Plan

1. **Corpus (no fev-bench data).** Public pretraining series with every fev-bench dataset removed by name and source
   (list: `fev_bench_datasets.txt`, the 100 tasks' dataset configs), plus synthetic series (Gaussian-process kernel
   mixtures and TSMixup-style mixes of real series). Leakage is checked per fev dataset and declared in
   `models.yaml` (`trained_on_datasets`); fev imputes any task a model trained on, so overlap only hurts us.
2. **Model.** Atlas-TS architecture made zero-shot: patched input with per-series scaling, the existing encoder and
   latent dynamics, a direct multi-step quantile head; 10M and 30M versions. Phase 2 adds covariates and several
   targets.
3. **Training.** Kaggle T4 and Colab Pro GPU sessions with checkpoints between sessions; one pretraining run per size,
   no tuning on fev-bench.
4. **Gates (in order; stop if one fails):**
   * G1 (GIFT-Eval, zero-shot, our development benchmark): skill clearly above Atlas-TS v1 trained per configuration.
   * G2 (GIFT-Eval): relative CRPS at or below Chronos-Bolt's on the leaderboard.
   * G3: only then run fev-bench once, score with fev's code, publish whatever comes out, and submit as a new entry.
5. **Atlas-TS v2** (`PREREG_FEV_V2.md`) runs alongside as the cheap step: its GIFT-Eval check is on Kaggle now.

## Honest expectations

* Atlas-TS v2: from 61st to roughly the 40s on SQL.
* Atlas-TS-P, if G1 and G2 pass: plausibly 20s–30s; top 10 needs covariates and multivariate support as well, and is
  not promised.
* Timeline: weeks, limited by free GPU hours.

## Revised approach (28 Dec 2026): use what zero-shot models cannot

Zero-shot foundation models see each task only through its recent context. Atlas can also (a) learn from each task's
full training history and (b) use the task's covariates. The plan becomes three stages, each pre-registered and each
required to beat the previous stage on GIFT-Eval (the development benchmark) before fev-bench is touched:

1. **Atlas-TS-X1, learned per-task combination (CPU).** A pool of diverse forecasters (Atlas-TS, AutoETS, AutoTheta,
   AutoARIMA, a drift model, and a gradient-boosted quantile model that uses known covariates), with per-quantile
   combination weights fitted on each task's own training holdout. Generalises v2, which picks one model per task.
2. **Atlas-TS-X2, retrieval-augmented Atlas.** A searchable library of windows from public data (no fev-bench
   dataset); for each forecast, Atlas conditions on the nearest past patterns and what followed them.
3. **Atlas-TS-X3, small pretrained Atlas adapted per task.** 10–30M parameters pretrained on the same library, briefly
   fine-tuned on each task's history before forecasting.

Expectations: X1 into the 30s–40s on SQL; X2/X3 plausibly the 20s if they work; top 10 is not promised.
