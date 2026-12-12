# Atlas-Earth v3: exploratory India validation check (12 December 2026)

**Not the test, and it grades no prediction.** This is the check announced in
[PREREG_EARTH_V3 addendum 5](../../../PREREG_EARTH_V3.md). Period: daily 00 UTC starts 2026-09-01 → 2026-11-29,
day 1 (lead hours 1–24). Stations: the 112 Indian stations, plus a fixed random sample of 400 others (seed 801).
Script: [`val_india_v3.py`](../../val_india_v3.py). Raw output: `val_india_v3.json`. It ran on CPU from the frozen
checkpoints: v3 `174518c9…`, Control C `82a5de1c…`, v2 `5a598344…`, v1 `4eab8ad2…`.

![India validation](india_validation.png)

**Caveat.** v3 and Control C chose their checkpoint on this period (lowest pooled validation error, all elements),
and they trained on data up to 31 Aug 2026. v1 and v2 never saw 2026 before their own test. So on this window the
comparison with v1 and v2 favours the newer models. Only the Dec 2026 – Feb 2027 test is a fair comparison.
Intervals are site-block bootstrap 95%.

## India (112 stations), day-1 MAE on the same site-hours

| | v1 | v2 | Control C | **v3** | v3 − Control C | v3 − v2 |
|---|---|---|---|---|---|---|
| T (°C) | 1.055 | 1.166 | 0.888 | **0.869** | −0.020 [−0.030, −0.011] | −0.297 [−0.322, −0.273] |
| Td (°C) | 1.101 | 1.387 | 0.991 | 0.998 | +0.007 [−0.004, +0.019] | −0.389 [−0.417, −0.360] |
| Wind speed (m/s) | 0.830 | 0.784 | 0.750 | **0.743** | −0.007 [−0.011, −0.002] | −0.040 [−0.048, −0.032] |
| Wind direction (°) | 56.4 | 54.2 | 47.9 | 48.5 | +0.6 [+0.4, +0.9] | −5.7 [−7.3, −4.3] |
| SLP (hPa) | 2.351 | 2.722 | 2.348 | 2.368 | +0.019 [−0.001, +0.037] | −0.355 [−0.395, −0.318] |

- **Temperature bias (forecast − observed) in India:** v2 **+0.64 °C**, v1 +0.16, Control C +0.08, v3 **−0.02**.
  The warm bias behind v2's India regression is gone in both new models.
- **v3 vs Control C on India T:** v3 is better in each of Sep, Oct and Nov (0.909/0.842/0.853 vs
  0.922/0.855/0.889), and at 73 of 112 stations (39 worse). On India Td they are equal.
- **Against bias-corrected AIFS** (on its 6-hourly lead hours), India T: AIFS bc 0.893, v3 0.915. v3 is still
  0.022 °C worse [+0.005, +0.036]. v3 beats raw AIFS (1.221), bias-corrected IFS (0.951) and bias-corrected GFS
  (1.062).
- **Sea-level pressure:** every NWP system remains far better (raw IFS 0.80 vs v3 2.36 hPa).

## Rest of world (400 random stations)

| | v1 | v2 | Control C | **v3** | v3 − Control C |
|---|---|---|---|---|---|
| T (°C) | 1.535 | 1.192 | 1.010 | 1.005 | −0.005 [−0.012, +0.002] |
| Td (°C) | 1.547 | 1.296 | 1.021 | 1.051 | **+0.029 [+0.024, +0.035]** |
| Wind speed (m/s) | 1.291 | 1.052 | 0.978 | 0.966 | −0.012 [−0.016, −0.007] |
| Wind direction (°) | 55.0 | 42.6 | 39.3 | 39.5 | +0.3 [+0.1, +0.4] |
| SLP (hPa) | 3.096 | 2.851 | 2.670 | 2.714 | **+0.045 [+0.031, +0.060]** |

- On these stations v3 beats bias-corrected AIFS on T (1.036 vs 1.104) and equals it on Td (1.083 vs 1.078).

## Reading

1. Most of the India gain over v2 comes from retraining on data up to Aug 2026. Control C, without the bias fix,
   already removes v2's warm bias (0.888 vs 1.166 °C).
2. The bias fix adds a small, consistent gain on India temperature (−2%), and on wind speed everywhere.
3. It costs a little elsewhere: dew point and sea-level pressure outside India are worse than Control C.
4. Pooled over all stations and elements the two are equal (training record), which matches 2 and 3 cancelling.
5. Pre-registered A-7 (v3 beats bias-corrected AIFS on India T, p = 0.30) looks unlikely from this window. A-8 (the
   same outside India, p = 0.35) looks possible. None of this is a grade: only the test grades.
