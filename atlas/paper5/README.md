# Threshold paper (ICML 2027 draft, anonymous)

**Where the Information Comes From: Pre-Registered Data, Size and Input Thresholds for Station World Models.**
Draft built from the committed results only: `atlas/THRESHOLD_FUNCTIONS.md`, `atlas/wx/results/` (Stage 1, 2025 test),
`atlas/earth/results/` (Atlas-Earth-10M), and the live test on branch `wx-live-log`.

- `main.tex` — the paper; `refs.bib` — references; `figs5.py` — figures (numbers copied from the result files).
- `live.tex` — **generated daily** by `update_numbers.py` (live-test forecasts committed / missed; Atlas-Earth-10M-H
  2026 totals once `atlas/earth/results_v2/results.json` exists). Never edited by hand.
- Build: `python figs5.py && python update_numbers.py && latexmk -pdf main.tex` → `main.pdf`.

Layout: the official ICML style (`icml2026.sty` / `icml2026.bst`, the latest released; anonymous submission mode with line numbers). Switch to `icml2027.sty` when ICML publishes it.
