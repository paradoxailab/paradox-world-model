# Atlas-WX — the 2025 test

Rules: [`atlas/PREREG_WX.md`](../../PREREG_WX.md) §4–§6 and the Stage 2 addendum (30 Nov 2026). Model: the selected 10M core widened to read the issued IFS, GFS and AIFS forecasts (Stage 2, trained on 2024 only). Test: every frozen station, forecast starts 00 and 12 UTC through 2025, scored once. Each cell compares Atlas-WX with one opponent on the same station-hours: **WIN** = lower error, Holm-adjusted p < 0.01 and the station-bootstrap 95% interval excludes 0; **LOSS** the mirror; otherwise **TIE**.

Stage 2 training: best validation E2 0.2116 at step 100000 (step 0, the widened 10M: nan); 10,932,172 parameters.

**All 810 family × opponent comparisons: 739 WIN, 40 TIE, 21 LOSS, 10 not scorable (no common station-hours).** Every one is in [`TEST_2025_families.csv`](TEST_2025_families.csv).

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
- P6, Day 1, Europe
- P6, Days 2–3, Europe
- P6, Days 4–7, Europe
- P6, Day 1, North America
- P6, Days 2–3, North America
- P6, Days 4–7, North America
- P6, Days 4–7, East Asia
- P6, Days 4–7, Rest of world
- P6, Day 1, Europe
- P6, Days 2–3, Europe
- P6, Days 4–7, Europe
- P6, Day 1, North America
- P6, Days 2–3, North America
- P6, Days 4–7, North America
- P6, Day 1, East Asia
- P6, Days 2–3, East Asia
- P6, Days 4–7, East Asia
- P6, Day 1, Rest of world
- P6, Days 2–3, Rest of world
- P6, Days 4–7, Rest of world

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

W1, W2, W11–W13 (Stage 1) are in [`STAGE1.md`](STAGE1.md).
