# Atlas-WX Stage 1 — size selection (finished 29 Nov 2026, 02:20 UTC)

Rules: [`atlas/PREREG_WX.md`](../../PREREG_WX.md) §2–3 and addenda (24, 25 and 29 Nov 2026). Data: GHCNh, 8,791 frozen
stations (station-list SHA-256 `dd1da8fc…7123ab1`), input L = 48 h, k = 16 neighbours, H = 24 h. Train 1995–2022, validation
2023 (every 4th station, every 6th hour; 64,457,695 points). Seed 600, batch 256, cap 200,000 steps, early stopping on
validation (patience 6 checks of 2,000 steps). The larger four are grown function-preservingly from the trained 10M.
Validation E = mean over T, Td, WD, WS, SLP of MAE / benchmark scale (lower is better).

| Candidate | Parameters | Grown by | Steps run | Best step | Validation E | vs 10M | Hardware (s/step) |
|---|---:|---|---:|---:|---:|---:|---|
| **10M (selected)** | 9,942,032 | — | 200,000 (end of schedule) | 200,000 | **0.28813** | — | RTX PRO 6000 (0.014) |
| 28.5M | 28,472,032 | 1,7,7 | 14,000 (patience) | 2,000 | 0.29007 | +0.67% | RTX PRO 6000 (0.027) |
| 97.6M | 97,621,300 | 2,6,6 | 14,000 (patience) | 2,000 | 0.29142 | +1.14% | A100 80 GB (0.107) |
| 185.3M | 185,252,968 | 3,5,5 | 14,000 (patience) | 2,000 | 0.29129 | +1.10% | A100 80 GB, 2 parts (0.186) |
| 251.9M | 251,879,368 | 3,7,7 | 14,000 (patience) | 2,000 | 0.29162 | +1.21% | A100 80 GB, 2 parts (0.236) |

**Selected: the 10M** (lowest validation E; every other candidate is more than 0.5% worse). Only the 10M goes to Stage 2.

What happened, plainly: every grown model started exactly where the 10M ended (validation 0.2903 on the quick check at
step 0, so check G0 held), then got worse as soon as it trained further, and early stopping ended each run 12,000 steps
after its best check at step 2,000. Under the registered rule the kept checkpoint is the best one within the run, which
starts at step 2,000, so no candidate could fall back to its step-0 weights. On this data, schedule and selection rule,
more parameters did not help.

Predictions about Stage 1 (formally scored with all others after the test, §7):

| | Prediction | P | Outcome |
|---|---|---:|---|
| W1 | The selected size is one of the larger candidates (not 10M) | 0.70 | **failed** (10M selected) |
| W2 | 97.6M beats 10M on validation E by ≥ 1% | 0.50 | **failed** (97.6M is 1.14% worse) |
| W11 | 251.9M is selected | 0.25 | **failed** |
| W12 | 185.3M's validation E is lower than 97.6M's | 0.60 | held, by 0.04% (0.29129 vs 0.29142) |
| W13 | 251.9M lower than 185.3M by more than 0.5% | 0.40 | **failed** (251.9M is 0.11% worse) |

Disclosure: the 185.3M was added on 29 Nov while the 10M and 28.5M results already existed on the run's Drive, unseen;
see the 04:35 IST correction addendum. Logs and result files: `PWM-WX/runs` on the lab's Colab Pro+ Drive
(`log_wx_s1_*.txt`, `wx_s1_*_s600.json`, checkpoints `wx_s1_*_s600.pt`).
