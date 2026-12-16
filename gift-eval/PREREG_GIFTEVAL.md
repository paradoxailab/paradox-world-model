# Pre-registration: Atlas-TS on GIFT-Eval (deep-learning track)

ParadoxAI Lab · written 16 Dec 2026, **to be committed to `paradoxailab/paradox-world-model` before the first test run**.
Check with `git log --diff-filter=A -- gift-eval/PREREG_GIFTEVAL.md`. Nothing in this file may change after that commit
except through a dated addendum at the end, committed before the run it governs.

## 1. What is entered

**Atlas-TS**: the Atlas world-model core (`atlas/atlas/model.py`: window encoder, one shared latent transition rolled
forward, forcing that enters every transition step, non-crossing quantiles around an anchor) without the spatial engine,
in `gift-eval/atlas_ts.py`. The forcing is the calendar of the forecast horizon (hour, weekday, day of year, month — as
the frequency allows). Nine quantiles 0.1 … 0.9.

* **Leaderboard type: `deep-learning`** — trained from scratch on each configuration's own training data. No
  pretraining, no external data, no other GIFT-Eval dataset, no foundation model.
* **`testdata_leakage`: No.** No test window is used for any choice.
* Organisation: ParadoxAI Lab. Code: this folder. Weights: one set per configuration, published with the results.
* Not entered as `zero-shot` or `pretrained`. A pretrained Atlas is a separate project with its own pre-registration.

## 2. Benchmark and protocol

GIFT-Eval as published (`SalesforceAIResearch/gift-eval`, `src/gift_eval/data.py`): 97 configurations (55 short,
21 × medium and long), the official splits, prediction lengths and rolling test windows. Multivariate datasets are
forecast one variate at a time (`to_univariate=True`, as the leaderboard's per-dataset entries do). Metrics with the
official gluonts `evaluate_model(axis=None, mask_invalid_label=True, allow_nan_forecast=False)`; the leaderboard's
headline numbers are MASE and CRPS (`mean_weighted_sum_quantile_loss`) per configuration, each divided by Seasonal
Naive and aggregated by geometric mean.

## 3. Fixed settings (in `run_gifteval.py`; not tuned on any test window)

| Setting | Value |
|---|---|
| Width, blocks | d = 256; 2 encoder blocks, 2 transition blocks, hidden width 2d; dropout 0.1 |
| Latent steps | S = min(8, H); each step decodes ⌈H / S⌉ horizon steps |
| Loss | pinball over the 9 quantiles on standardised values (window mean and std; constant windows fall back to mean |x|, then 1) |
| Optimiser | AdamW, lr 1e-3, weight decay 1e-4, warm-up 100 steps then cosine to 10%, gradient clip 1.0 |
| Steps | short 3,000 · medium 4,000 · long 5,000; holdout every 100 steps, patience 8, best holdout kept |
| Batch | 256 if L ≤ 256, 128 if L ≤ 512, else 64 |
| **Context length L** | two candidates per configuration: a = clip(max(2H, 2m, 32), ≤1024) and b = clip(max(5H, 5m, 64), ≤1024), m = gluonts seasonality, each capped by the shortest series; **chosen by seed 1's holdout pinball loss** |
| Holdout | the last H steps of each training series (never the GIFT-Eval validation or test windows) |
| Training data in the test run | `Dataset.validation_dataset` (train split plus one validation horizon), as the other per-dataset entries use |
| Parameter cap | 10M per configuration (asserted) |

## 4. Forecast

Seeds 1, 2, 3 at the chosen L; their quantiles are averaged (sorted to guard order). The `mean` forecast is the average
of the nine quantiles. Any non-finite value is replaced by the series' mean and counted in `train_log.jsonl`.

## 5. Order of work

1. **Validation dry run** (`--mode validate`): train on `training_dataset`, score the GIFT-Eval validation window with
   the same metrics. Used only to catch bugs and to estimate the result. **No setting in section 3 may change because of
   it** — if one must (a crash, a non-finite loss), the change is an addendum committed before step 2.
2. **One test run** (`--mode test`) of all 97 configurations with the code at the commit recorded in every log line.
   A configuration that crashes is rerun after a fix recorded in an addendum; no configuration is rerun for its score.
3. Every number is reported, wins and losses, with the position it would take on the leaderboard snapshot of the day.
4. Submission: a pull request to `SalesforceAIResearch/gift-eval` with `results/Atlas-TS/{all_results.csv,config.json}`
   and `notebooks/atlas_ts.ipynb`; weights on Hugging Face (`PARADOXAIlabs/atlas-ts-gifteval`).

## 6. Predictions (probabilities written now)

Positions refer to the snapshot of 16 Dec 2026 (196 entries; `gift_standings.csv` in this folder).

| # | Prediction | P |
|---|---|---|
| G1 | Atlas-TS beats Seasonal Naive on CRPS (relative geometric mean < 1.0) | 0.97 |
| G2 | Atlas-TS beats DLinear-t (CRPS 0.632), the best linear per-dataset entry | 0.80 |
| G3 | Atlas-TS beats PatchTST (0.587), iTransformer (0.620) and TFT (0.605) | 0.65 |
| G4 | Atlas-TS is the best `deep-learning` entry (CRPS below xLSTM-Mixer's 0.510) | 0.30 |
| G5 | Atlas-TS beats Birla AI Labs' Yug (0.529), a 271.8M pretrained model | 0.35 |
| G6 | Atlas-TS's relative MASE is below 0.80 | 0.50 |
| G7 | Long-term configurations are relatively worse for Atlas-TS than short ones (its relative CRPS is higher on long than on short) | 0.60 |

## 7. What this can and cannot show

* A per-dataset model trained on each dataset's own history is compared with zero-shot foundation models that were not;
  the leaderboard keeps them in separate types, and so will every statement we make.
* One architecture setting, three seeds. No claim of "best model" beyond the type and the snapshot date.
* GIFT-Eval's rank resolution is limited (Sikder & Pillutla, NeurIPS 2026: about six rank places between neighbours);
  positions are stated with that caveat.
