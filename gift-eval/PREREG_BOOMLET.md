# Atlas-TS on BOOMLET (Datadog BOOM, 32-dataset subset): pre-registration

Written 29 December 2026, before any Atlas-TS run on BOOM data.

* **Method:** exactly the GIFT-Eval Atlas-TS (`run_gifteval.py`, `PREREG_GIFTEVAL.md`): trained from scratch on each
  configuration's own training split, two context lengths tried with seed 1, seeds 1–3 averaged, no tuning on the test
  windows. Only the configuration list and data location change (`--suite boomlet`).
* **Benchmark:** BOOMLET (`boomlet_properties.json` from DataDog/toto, 32 datasets, short/medium/long as BOOM's own
  notebooks define them), BOOM's evaluation (GIFT-Eval protocol, MASE and CRPS scaled by Seasonal Naive, rank).
* **One test run.** Results are published whatever they are, next to BOOM's leaderboard (23 models, led by Toto 2.0).
* **Prediction:** Atlas-TS is below Seasonal Naive on CRPS (scaled < 1) (P = 0.8); it is not in BOOMLET's top 10 by
  rank (P = 0.85), since observability data are spiky and the leaders are pretrained on observability metrics.
