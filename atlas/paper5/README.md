# Threshold paper (ICML 2027 draft, anonymous)

**Beyond Scaling: Data, Size and Input Thresholds for Station World Models, Tested Before the Results.**
Draft built from the committed results only (Atlas-Earth v1–v3, the India diagnosis and the v3 validation check included): `atlas/THRESHOLD_FUNCTIONS.md`, `atlas/wx/results/` (Stage 1, 2025 test),
`atlas/earth/results/` (Atlas-Earth-10M), and the live test on branch `wx-live-log`.

- `main.tex` — the paper; `refs.bib` — references; `figs5.py` — figures (numbers copied from the result files).
- `live.tex`, `ledger.tex`, `models.tex`: **generated daily** by `update_numbers.py` from committed records. Never
  edit them by hand. They cover:
  - the live test, including its single end-of-test score once `atlas/wx/results/LIVE_TEST.json` exists;
  - Atlas-Earth v2's 2026 totals;
  - Atlas-Earth v3's validation and the India check;
  - v3's seed replicates, from `atlas/earth/results_v3/replicates/seed*/`;
  - v3's single test, from `atlas/earth/results_v3/test/results.json`;
  - the prediction ledger (`ledger.json`). Pending outcomes are filled from `results_v3/test/PREDICTIONS.json` and
    `atlas/wx/results/LIVE_TEST_predictions.json`, in the format `{"A-1": {"held": true, "note": "..."}}`;
  - the model inventory, from `MODELS_ALL.md`.
- `ledger.json`: every pre-registered prediction of the lab's station-model studies, with its probability, outcome and
  source file. Add new studies' predictions here when they are registered.
- Build: `python figs5.py && python update_numbers.py && latexmk -pdf main.tex` → `main.pdf`.

Layout: the official ICML style (`icml2026.sty` / `icml2026.bst`, the latest released; anonymous submission mode with line numbers). Switch to `icml2027.sty` when ICML publishes it.
