# Atlas-Earth-10M-H: pre-registered predictions, graded once (2026 test)

Predictions and probabilities from atlas/PREREG_EARTH_V2.md §6 (fixed before any v2 training); H-8 rule from addendum 2. Verdicts are those of the single scoring run (results.json).

| | Prediction | P | Outcome | Evidence |
|---|---|---:|---|---|
| H-1 | Weather day-1 T, rest of world and India: v2 WINs against v1 | 0.85 | **failed** | rest of world WIN (MAE 1.255 vs 1.609, Holm p 6.4e-71); India LOSS (MAE 1.286 vs 1.176, Holm p 1.1e-06) |
| H-2 | Weather day-1 T, rest of world: v2 WINs against bias-corrected IFS | 0.55 | **failed** | TIE (MAE 1.29 vs 1.257, Holm p 0.02) |
| H-3 | Weather day-1 T, India: v2 WINs against bias-corrected AIFS | 0.45 | **failed** | LOSS (MAE 1.403 vs 1.03, Holm p 2.9e-58) |
| H-4 | Weather day-1 SLP, rest of world: no LOSS against any NWP opponent | 0.50 | **failed** | ifs LOSS; ifs bc LOSS; gfs LOSS; gfs bc LOSS; aifs LOSS; aifs bc LOSS |
| H-5 | Ocean day-1 wave height: v2 WINs against raw GFS-Wave | 0.60 | **held** | WIN (MAE 0.1564 vs 0.2113, Holm p 1.5e-121) |
| H-6 | Sunlight day 1: v2 WINs against bias-corrected GFS DSWRF | 0.50 | **held** | WIN (MAE 31.97 vs 38.25, Holm p 1.1e-84) |
| H-7 | Weather day-1 T, India: v2 TIEs or LOSES against Atlas-WX Stage 2 (if tested) | 0.60 | not tested | Atlas-WX Stage 2 not tested (addendum 1 §4) |
| H-8 | Across the families v1 and v2 share in 2026, v2 has fewer LOSS cells than v1 | 0.80 | **held** | 200 shared cells: LOSS v2 24, v1 41 |
| H-9 | Air, India, day-1 PM2.5: v2 still WINs against bias-corrected CAMS | 0.60 | **held** | WIN (MAE 14.29 vs 21.76, Holm p 9.4e-61) |

4 of 8 tested predictions held; Brier score 0.261 over 8 (lower is better; 0.25 = always saying 0.5).
