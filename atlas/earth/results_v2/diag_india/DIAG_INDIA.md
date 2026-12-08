# Why Atlas-Earth-10M-H got worse than v1 on India weather (post-hoc diagnostic, 9 Dec 2026)

**This is exploration after the single 2026 scoring run. It changes no scored result and no verdict.** Anything it
suggests can only be tested on new data under a new pre-registration, never on 2026.
Scripts: `atlas/earth/diag_india_v2.py`, `atlas/earth/diag_india_nwp.py` (frozen v1 and v2 checkpoints, 112 Indian
stations and 400 randomly chosen other stations, seed 801). Raw output: `diag_india.json`, `diag_india_nwp.json`.

## Findings

**1. The regression is in 2026 only.** On the Sep–Dec 2025 validation period v2 was clearly better than v1 in India.

| India, day-1 MAE | v1 | v2 | v2, guidance off |
|---|---:|---:|---:|
| T, Sep–Dec 2025 (validation) | 1.007 | **0.837** | 1.002 |
| T, 2026 (test) | **1.176** | 1.286 | 1.178 |
| Td, Sep–Dec 2025 | 1.071 | **0.914** | 1.058 |
| Td, 2026 | 1.220 | 1.417 | **1.218** |

**2. The guidance causes it.** With all guidance switched off, v2 equals v1 in India in 2026 (T 1.178 vs 1.176), so v2
did not forget India. The 2026 guidance misleads it: a warm bias of up to +1.1 °C in the Indian afternoon (07–14 UTC)
and a dry dew-point bias of up to −0.6 °C. 91 of 112 stations got worse on T, and 102 on Td.

**3. Mostly AIFS.** v2 on India 2026 with one system's guidance switched off:

| India 2026, day-1 MAE | T | Td | SLP | T bias |
|---|---:|---:|---:|---:|
| all guidance (as scored) | 1.286 | 1.417 | 1.955 | +0.69 |
| without IFS | 1.336 | 1.660 | 1.940 | −0.47 |
| without GFS | 1.289 | 1.462 | 2.245 | −0.27 |
| **without AIFS** | **1.206** | **1.248** | **1.809** | −0.17 |
| v1 (no guidance) | 1.176 | 1.220 | 1.767 | |

**4. AIFS's error at Indian stations changed.** Afternoon (06–12 UTC) T bias of raw AIFS at the 112 stations:
−0.4 to −0.9 °C through the v2 training window (2024-03 → 2025-08), then about zero, then **+0.1 to +0.24 °C in
Jun–Sep 2026**. At the other stations it moved much less (about −0.1 → 0). AIFS's India MAE also rose in Apr–Jun 2026
(1.59–1.80 vs 1.21–1.35 in 2024–25). ECMWF made AIFS Single v2 and IFS Cycle 50r1 operational on **12 May 2026**.
Most of v2's excess error comes after that date (Jun +0.17, Aug +0.33, Sep +0.21 °C against v1). There is some excess
before it too (Mar +0.14), so the upgrade is not the whole story.

![AIFS bias shift and v2's India regression](india_aifs_shift.png)

**5. Ruled out.**
- **Station order:** the 2026 NWP files used the same 8,791-station list as training (identical SHA-256), so there is
  no misassignment, either of guidance or of the published NWP opponents.
- **Missing guidance:** coverage in India is 98–100%.
- **Fewer observations:** India's observation density was about 51% of hours in both the training window and 2026.
- **Training share:** India's share of v2's training samples was 1.3%, equal to its share of stations.

## Interpretation

v2 learned, from 19 months of AIFS v1 forecasts, a fixed correction for AIFS's cold afternoon bias in India. When that
bias went away in 2026, much of it after the AIFS Single v2 upgrade, v2 kept applying the correction and overshot,
running warm. India was hit hardest because AIFS's bias shifted most there, and only 1.3% of training samples carried
India-specific information. Bias-corrected AIFS, which re-estimates its bias from the last 30 days, adapted. v2 could
not.

## What this suggests for a next version (to be pre-registered and tested on data after 2026, not on 2026)

1. **Bias-adaptive guidance.** Give the model each system's forecast after a trailing 30-day bias correction (or the
   trailing bias as an extra channel), so an NWP upgrade does not leave a stale learned correction.
2. **NWP version awareness.** Add a model-version flag, and fine-tune on data after each upgrade.
3. **Stronger per-system dropout,** so no single system's systematic error is trusted blindly.
