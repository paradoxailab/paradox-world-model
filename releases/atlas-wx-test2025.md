# Release notes: atlas-wx-test2025 (Atlas-WX — the 2025 test)

**Atlas-WX Stage 2** — the selected 10M station model, widened to read the forecasts ECMWF IFS, NOAA GFS and ECMWF AIFS
actually issued (10,932,172 parameters, trained on 2024 only) — scored **once** on every 2025 forecast at 8,791 GHCNh
stations, under rules committed before the run ([PREREG_WX.md](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/PREREG_WX.md), Stage 2 addendum).

- **810 family × opponent cells: 739 WIN, 40 TIE, 21 LOSS, 10 not scorable.**
- Opponents: raw and bias-corrected IFS, GFS and AIFS; MOS (ridge regression on the three systems and the last
  observation, fitted on 2024); persistence; climatology (1995–2023).
- Losses (all 21 listed in the CSV): sea-level pressure against bias-corrected IFS/AIFS and MOS (14 cells, India and
  rest of world mostly, +0.03 to +0.08 hPa); India 6 h rain MAE against raw IFS/GFS/AIFS (6 cells, thin data: about
  10,000 station-hours at 95 stations); dew point days 2–3, rest of world, against bias-corrected AIFS (+0.03 °C).
- Pre-registered predictions W3–W8 held; W9 not tested (WeatherNext 2 not scored); W10 waits for the 90-day live test.
- **No superlative is claimed.** §6 needs a WIN against every opponent in the 2025 test *and* the live test; ML weather
  models such as GraphCast and WeatherNext 2 were not among the opponents.

---

Rules: [`atlas/PREREG_WX.md`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/PREREG_WX.md) §4–§6 and the Stage 2 addendum (30 Nov 2026). Model: the selected 10M core widened to read the issued IFS, GFS and AIFS forecasts (Stage 2, trained on 2024 only). Test: every frozen station, forecast starts 00 and 12 UTC through 2025, scored once. Each cell compares Atlas-WX with one opponent on the same station-hours: **WIN** = lower error, Holm-adjusted p < 0.01 and the station-bootstrap 95% interval excludes 0; **LOSS** the mirror; otherwise **TIE**.

Stage 2 training: best validation E2 0.2116 at step 100000 of 100000; 10,932,172 parameters.

**All 810 family × opponent comparisons: 739 WIN, 40 TIE, 21 LOSS, 10 not scorable (no common station-hours).** Every one is in [`TEST_2025_families.csv`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/wx/results/TEST_2025_families.csv).

## T (MAE, °C)

Wins / ties / losses over the opponents; ★ = WIN against every opponent in the family (a claim candidate, pending the live test).

| Region | Day 1 | Days 2–3 | Days 4–7 |
|---|---|---|---|
| India | 9 / 0 / 0 ★ | 8 / 1 / 0 | 9 / 0 / 0 ★ |
| Europe | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 8 / 1 / 0 |
| North America | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| East Asia | 9 / 0 / 0 ★ | 7 / 2 / 0 | 8 / 1 / 0 |
| Rest of world | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |

<details><summary>Against each opponent</summary>

| Region | Band | IFS | IFS (bias-corr.) | GFS | GFS (bias-corr.) | AIFS | AIFS (bias-corr.) | MOS | Persistence | Climatology |
|---|---|---|---|---|---|---|---|---|---|---|
| India | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| India | Days 2–3 | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN | WIN |
| India | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| North America | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Days 2–3 | WIN | WIN | WIN | WIN | WIN | TIE | TIE | WIN | WIN |
| East Asia | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| Rest of world | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |

</details>

## Td (MAE, °C)

Wins / ties / losses over the opponents; ★ = WIN against every opponent in the family (a claim candidate, pending the live test).

| Region | Day 1 | Days 2–3 | Days 4–7 |
|---|---|---|---|
| India | 9 / 0 / 0 ★ | 8 / 1 / 0 | 8 / 1 / 0 |
| Europe | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 8 / 1 / 0 |
| North America | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| East Asia | 8 / 1 / 0 | 7 / 2 / 0 | 7 / 2 / 0 |
| Rest of world | 9 / 0 / 0 ★ | 8 / 0 / 1 | 8 / 1 / 0 |

<details><summary>Against each opponent</summary>

| Region | Band | IFS | IFS (bias-corr.) | GFS | GFS (bias-corr.) | AIFS | AIFS (bias-corr.) | MOS | Persistence | Climatology |
|---|---|---|---|---|---|---|---|---|---|---|
| India | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| India | Days 2–3 | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN | WIN |
| India | Days 4–7 | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN | WIN |
| Europe | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| North America | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| East Asia | Days 2–3 | WIN | WIN | WIN | WIN | WIN | TIE | TIE | WIN | WIN |
| East Asia | Days 4–7 | WIN | WIN | WIN | WIN | WIN | TIE | TIE | WIN | WIN |
| Rest of world | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Days 2–3 | WIN | WIN | WIN | WIN | WIN | LOSS | WIN | WIN | WIN |
| Rest of world | Days 4–7 | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN | WIN |

</details>

## WS (MAE, m/s)

Wins / ties / losses over the opponents; ★ = WIN against every opponent in the family (a claim candidate, pending the live test).

| Region | Day 1 | Days 2–3 | Days 4–7 |
|---|---|---|---|
| India | 9 / 0 / 0 ★ | 8 / 1 / 0 | 8 / 1 / 0 |
| Europe | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 8 / 1 / 0 |
| North America | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| East Asia | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| Rest of world | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |

<details><summary>Against each opponent</summary>

| Region | Band | IFS | IFS (bias-corr.) | GFS | GFS (bias-corr.) | AIFS | AIFS (bias-corr.) | MOS | Persistence | Climatology |
|---|---|---|---|---|---|---|---|---|---|---|
| India | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| India | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| India | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| Europe | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| North America | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |

</details>

## SLP (MAE, hPa)

Wins / ties / losses over the opponents; ★ = WIN against every opponent in the family (a claim candidate, pending the live test).

| Region | Day 1 | Days 2–3 | Days 4–7 |
|---|---|---|---|
| India | 6 / 0 / 3 | 6 / 1 / 2 | 6 / 2 / 1 |
| Europe | 6 / 2 / 1 | 7 / 2 / 0 | 8 / 1 / 0 |
| North America | 6 / 3 / 0 | 9 / 0 / 0 ★ | 8 / 1 / 0 |
| East Asia | 8 / 0 / 1 | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| Rest of world | 6 / 0 / 3 | 6 / 1 / 2 | 7 / 1 / 1 |

<details><summary>Against each opponent</summary>

| Region | Band | IFS | IFS (bias-corr.) | GFS | GFS (bias-corr.) | AIFS | AIFS (bias-corr.) | MOS | Persistence | Climatology |
|---|---|---|---|---|---|---|---|---|---|---|
| India | Day 1 | WIN | LOSS | WIN | WIN | WIN | LOSS | LOSS | WIN | WIN |
| India | Days 2–3 | WIN | LOSS | WIN | WIN | WIN | LOSS | TIE | WIN | WIN |
| India | Days 4–7 | WIN | TIE | WIN | WIN | WIN | TIE | LOSS | WIN | WIN |
| Europe | Day 1 | WIN | TIE | WIN | WIN | WIN | TIE | LOSS | WIN | WIN |
| Europe | Days 2–3 | WIN | TIE | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| Europe | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| North America | Day 1 | WIN | TIE | WIN | WIN | WIN | TIE | TIE | WIN | WIN |
| North America | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | TIE | WIN | WIN |
| East Asia | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | LOSS | WIN | WIN |
| East Asia | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Day 1 | WIN | LOSS | WIN | WIN | WIN | LOSS | LOSS | WIN | WIN |
| Rest of world | Days 2–3 | WIN | TIE | WIN | WIN | WIN | LOSS | LOSS | WIN | WIN |
| Rest of world | Days 4–7 | WIN | WIN | WIN | WIN | WIN | TIE | LOSS | WIN | WIN |

</details>

## P6 (MAE, mm)

Wins / ties / losses over the opponents; ★ = WIN against every opponent in the family (a claim candidate, pending the live test).

| Region | Day 1 | Days 2–3 | Days 4–7 |
|---|---|---|---|
| India | 4 / 1 / 2 | 4 / 1 / 2 | 5 / 1 / 2 |
| Europe | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| North America | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| East Asia | 8 / 1 / 0 | 8 / 1 / 0 | 9 / 0 / 0 ★ |
| Rest of world | 8 / 1 / 0 | 8 / 1 / 0 | 9 / 0 / 0 ★ |

<details><summary>Against each opponent</summary>

| Region | Band | IFS | IFS (bias-corr.) | GFS | GFS (bias-corr.) | AIFS | AIFS (bias-corr.) | MOS | Persistence | Climatology |
|---|---|---|---|---|---|---|---|---|---|---|
| India | Day 1 | LOSS | WIN | LOSS | WIN | TIE | n/a | WIN | WIN | n/a |
| India | Days 2–3 | LOSS | WIN | LOSS | WIN | TIE | n/a | WIN | WIN | n/a |
| India | Days 4–7 | LOSS | WIN | TIE | WIN | LOSS | WIN | WIN | WIN | n/a |
| Europe | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Day 1 | WIN | WIN | WIN | WIN | TIE | WIN | WIN | WIN | WIN |
| East Asia | Days 2–3 | WIN | WIN | WIN | WIN | TIE | WIN | WIN | WIN | WIN |
| East Asia | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Day 1 | WIN | WIN | WIN | WIN | TIE | WIN | WIN | WIN | WIN |
| Rest of world | Days 2–3 | WIN | WIN | WIN | WIN | TIE | WIN | WIN | WIN | WIN |
| Rest of world | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |

</details>

## P6 (CRPS, mm)

Wins / ties / losses over the opponents; ★ = WIN against every opponent in the family (a claim candidate, pending the live test).

| Region | Day 1 | Days 2–3 | Days 4–7 |
|---|---|---|---|
| India | 6 / 1 / 0 | 6 / 1 / 0 | 8 / 0 / 0 |
| Europe | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| North America | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| East Asia | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |
| Rest of world | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ | 9 / 0 / 0 ★ |

<details><summary>Against each opponent</summary>

| Region | Band | IFS | IFS (bias-corr.) | GFS | GFS (bias-corr.) | AIFS | AIFS (bias-corr.) | MOS | Persistence | Climatology |
|---|---|---|---|---|---|---|---|---|---|---|
| India | Day 1 | WIN | WIN | WIN | WIN | TIE | n/a | WIN | WIN | n/a |
| India | Days 2–3 | WIN | WIN | WIN | WIN | TIE | n/a | WIN | WIN | n/a |
| India | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | n/a |
| Europe | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Europe | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| North America | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| East Asia | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Day 1 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Days 2–3 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |
| Rest of world | Days 4–7 | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN | WIN |

</details>

## How large the differences are

Mean error difference, Atlas-WX minus the opponent (negative = Atlas-WX better), shown as the range over the five regions. Every value is in the CSV.

| Variable | Band | vs IFS (bias-corr.) | vs AIFS (bias-corr.) | vs MOS | vs raw IFS |
|---|---|---|---|---|---|
| T (°C) | Day 1 | -0.293 to -0.149 | -0.103 to -0.057 | -0.157 to -0.056 | -0.686 to -0.469 |
| T (°C) | Days 2–3 | -0.266 to -0.143 | -0.053 to -0.001 | -0.139 to -0.024 | -0.619 to -0.462 |
| T (°C) | Days 4–7 | -0.355 to -0.194 | -0.112 to -0.045 | -0.060 to -0.004 | -0.608 to -0.509 |
| Td (°C) | Day 1 | -0.229 to -0.120 | -0.066 to -0.023 | -0.166 to -0.001 | -0.758 to -0.422 |
| Td (°C) | Days 2–3 | -0.233 to -0.099 | -0.022 to +0.033 | -0.182 to -0.018 | -0.819 to -0.403 |
| Td (°C) | Days 4–7 | -0.391 to -0.218 | -0.088 to +0.013 | -0.179 to +0.016 | -0.976 to -0.469 |
| WS (m/s) | Day 1 | -0.221 to -0.152 | -0.267 to -0.145 | -0.075 to -0.021 | -0.730 to -0.396 |
| WS (m/s) | Days 2–3 | -0.236 to -0.119 | -0.259 to -0.120 | -0.065 to -0.009 | -0.854 to -0.346 |
| WS (m/s) | Days 4–7 | -0.300 to -0.217 | -0.257 to -0.155 | -0.065 to +0.000 | -1.062 to -0.396 |
| SLP (hPa) | Day 1 | -0.053 to +0.043 | -0.055 to +0.061 | +0.006 to +0.080 | -0.354 to -0.071 |
| SLP (hPa) | Days 2–3 | -0.142 to +0.030 | -0.079 to +0.042 | -0.060 to +0.048 | -0.483 to -0.093 |
| SLP (hPa) | Days 4–7 | -0.377 to +0.002 | -0.214 to +0.042 | -0.069 to +0.067 | -0.695 to -0.296 |
| P6 MAE (mm) | Day 1 | -0.657 to -0.202 | -0.272 to -0.129 | -0.657 to -0.043 | -0.175 to +0.507 |
| P6 MAE (mm) | Days 2–3 | -0.936 to -0.235 | -0.285 to -0.166 | -0.936 to -0.094 | -0.184 to +0.367 |
| P6 MAE (mm) | Days 4–7 | -1.004 to -0.379 | -0.660 to -0.297 | -1.004 to -0.216 | -0.273 to +0.380 |
| P6 CRPS (mm) | Day 1 | -2.241 to -0.334 | -0.518 to -0.305 | -2.241 to -0.175 | -1.045 to -0.234 |
| P6 CRPS (mm) | Days 2–3 | -2.566 to -0.373 | -0.538 to -0.341 | -2.566 to -0.230 | -1.218 to -0.255 |
| P6 CRPS (mm) | Days 4–7 | -2.598 to -0.502 | -2.162 to -0.426 | -2.598 to -0.339 | -1.155 to -0.350 |

## Claim candidates (2025 test only)

§6 allows a superlative only where Atlas-WX WINs against every opponent in the 2025 test **and** the live test. None is claimed yet. Families that win against every opponent in 2025:

- T, Day 1, India
- T, Days 4–7, India
- T, Day 1, Europe
- T, Days 2–3, Europe
- T, Day 1, North America
- T, Days 2–3, North America
- T, Days 4–7, North America
- T, Day 1, East Asia
- T, Day 1, Rest of world
- T, Days 2–3, Rest of world
- T, Days 4–7, Rest of world
- Td, Day 1, India
- Td, Day 1, Europe
- Td, Days 2–3, Europe
- Td, Day 1, North America
- Td, Days 2–3, North America
- Td, Days 4–7, North America
- Td, Day 1, Rest of world
- WS, Day 1, India
- WS, Day 1, Europe
- WS, Days 2–3, Europe
- WS, Day 1, North America
- WS, Days 2–3, North America
- WS, Days 4–7, North America
- WS, Day 1, East Asia
- WS, Days 2–3, East Asia
- WS, Days 4–7, East Asia
- WS, Day 1, Rest of world
- WS, Days 2–3, Rest of world
- WS, Days 4–7, Rest of world
- SLP, Days 2–3, North America
- SLP, Days 2–3, East Asia
- SLP, Days 4–7, East Asia
- P6 MAE, Day 1, Europe
- P6 MAE, Days 2–3, Europe
- P6 MAE, Days 4–7, Europe
- P6 MAE, Day 1, North America
- P6 MAE, Days 2–3, North America
- P6 MAE, Days 4–7, North America
- P6 MAE, Days 4–7, East Asia
- P6 MAE, Days 4–7, Rest of world
- P6 CRPS, Day 1, Europe
- P6 CRPS, Days 2–3, Europe
- P6 CRPS, Days 4–7, Europe
- P6 CRPS, Day 1, North America
- P6 CRPS, Days 2–3, North America
- P6 CRPS, Days 4–7, North America
- P6 CRPS, Day 1, East Asia
- P6 CRPS, Days 2–3, East Asia
- P6 CRPS, Days 4–7, East Asia
- P6 CRPS, Day 1, Rest of world
- P6 CRPS, Days 2–3, Rest of world
- P6 CRPS, Days 4–7, Rest of world

## Predictions (§7)

| | Prediction | P | Outcome |
|---|---|---:|---|
| W3 | Day 1, T: WIN against raw ECMWF IFS in all five regions | 0.85 | held |
| W4 | Day 1, T: WIN against bias-corrected IFS in all five regions | 0.65 | held |
| W5 | Day 1, T: WIN against the MOS baseline in all five regions | 0.40 | held |
| W6 | Day 1, SLP: not a WIN against bias-corrected IFS in Europe | 0.55 | held |
| W7 | Days 4–7, T: WIN against bias-corrected IFS in all five regions | 0.30 | held |
| W8 | Day 1, P6 CRPS: WIN against bias-corrected IFS in India | 0.40 | held |
| W9 | Day 1, T: WIN against the WeatherNext 2 ensemble mean, if tested | 0.45 | not tested (deviation 2) |
| W10 | Live test agrees with the 2025 test in >= 80% of the families it covers | 0.70 | waits for the live test |

W1, W2, W11–W13 (Stage 1) are in [`STAGE1.md`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/wx/results/STAGE1.md).

## Notes

- **MOS fallback.** As coded before the test (`score_wx.py`), MOS falls back to bias-corrected IFS at a station and lead with fewer than 120 training rows in 2024. Indian 6 h precipitation reports are sparse, so there MOS equals bias-corrected IFS (identical rows in the CSV).
- **Thin cells.** India P6 rests on about 10,000 station-hours at 95 stations; AIFS's archive starts later than IFS's and GFS's, so its comparisons cover fewer station-hours (see `n_pairs`). Ten cells have no common station-hours and are not scored.
- **Same inputs for everyone.** Raw, bias-corrected and MOS opponents read the same issued runs as Atlas-WX (the freshest 00/12 UTC run issued at least 6 h before each start), through the same interpolation.
- **Not tested:** WeatherNext 2, GraphCast and other ML weather models (deviation 2). No superlative is claimed; §6 also needs the live test.
