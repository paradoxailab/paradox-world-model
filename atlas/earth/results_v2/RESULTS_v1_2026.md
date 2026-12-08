# Atlas-Earth-10M — 2026 test (single scoring run)

MAE of Atlas-Earth-10M (median) and of each opponent on the same site-hours; WIN / TIE / LOSS per atlas/PREREG_EARTH.md §5 (Holm within each family). Every family is listed.

| element | variable | region | lead | opponent | MAE Atlas | MAE opp. | diff | Holm p | 95% CI | verdict | pairs |
|---|---|---|---|---|---:|---:|---:|---:|---|---|---:|
| weather | T | rest of world | day 1 | persistence | 1.603 | 3.895 | -2.29 | 8e-281 | [-2.32, -2.26] | **WIN** | 50151761 |
| weather | T | rest of world | day 1 | climatology | 1.612 | 3.417 | -1.8 | 4.8e-101 | [-1.82, -1.79] | **WIN** | 49505266 |
| weather | T | rest of world | day 1 | ifs | 1.673 | 1.699 | -0.0263 | 0.29 | [-0.0497, -0.00432] | **TIE** | 17309311 |
| weather | T | rest of world | day 1 | ifs bc | 1.671 | 1.257 | +0.415 | 3.8e-121 | [0.407, 0.421] | **LOSS** | 17236486 |
| weather | T | rest of world | day 1 | gfs | 1.672 | 1.984 | -0.312 | 4.9e-42 | [-0.335, -0.291] | **WIN** | 17425338 |
| weather | T | rest of world | day 1 | gfs bc | 1.67 | 1.432 | +0.238 | 1.1e-52 | [0.232, 0.245] | **LOSS** | 17352517 |
| weather | T | rest of world | day 1 | aifs | 1.754 | 1.54 | +0.214 | 4.5e-16 | [0.19, 0.237] | **LOSS** | 8817097 |
| weather | T | rest of world | day 1 | aifs bc | 1.753 | 1.133 | +0.619 | 4.8e-207 | [0.611, 0.628] | **LOSS** | 8779998 |
| weather | Td | rest of world | day 1 | persistence | 1.641 | 2.25 | -0.61 | 9.8e-211 | [-0.617, -0.603] | **WIN** | 48579728 |
| weather | Td | rest of world | day 1 | climatology | 1.645 | 3.716 | -2.07 | 2.7e-89 | [-2.09, -2.05] | **WIN** | 47999137 |
| weather | Td | rest of world | day 1 | ifs | 1.716 | 1.567 | +0.148 | 5.4e-15 | [0.128, 0.168] | **LOSS** | 14509191 |
| weather | Td | rest of world | day 1 | ifs bc | 1.713 | 1.276 | +0.437 | 2.8e-124 | [0.429, 0.444] | **LOSS** | 14439834 |
| weather | Td | rest of world | day 1 | gfs | 1.72 | 2.13 | -0.41 | 1.3e-24 | [-0.434, -0.386] | **WIN** | 16917291 |
| weather | Td | rest of world | day 1 | gfs bc | 1.718 | 1.521 | +0.196 | 7.8e-30 | [0.188, 0.204] | **LOSS** | 16847868 |
| weather | Td | rest of world | day 1 | aifs | 1.816 | 1.469 | +0.347 | 1.4e-39 | [0.327, 0.367] | **LOSS** | 7847727 |
| weather | Td | rest of world | day 1 | aifs bc | 1.814 | 1.177 | +0.636 | 4.4e-158 | [0.628, 0.644] | **LOSS** | 7812565 |
| weather | WD | rest of world | day 1 | persistence | 55.04 | 57.29 | -2.26 | 8.1e-09 | [-2.45, -2.06] | **WIN** | 44267678 |
| weather | WD | rest of world | day 1 | climatology | 55.1 | 81.93 | -26.8 | 0 | [-27.2, -26.5] | **WIN** | 43839307 |
| weather | WD | rest of world | day 1 | ifs | 56.89 | 40.66 | +16.2 | 1.4e-305 | [15.9, 16.5] | **LOSS** | 11794421 |
| weather | WD | rest of world | day 1 | ifs bc | 56.89 | 48.1 | +8.79 | 4.8e-91 | [8.52, 9.07] | **LOSS** | 11719474 |
| weather | WD | rest of world | day 1 | gfs | 56.86 | 42.33 | +14.5 | 2.7e-249 | [14.2, 14.8] | **LOSS** | 14900471 |
| weather | WD | rest of world | day 1 | gfs bc | 56.86 | 48.97 | +7.89 | 2.1e-80 | [7.63, 8.16] | **LOSS** | 14825912 |
| weather | WD | rest of world | day 1 | aifs | 59.17 | 41.33 | +17.8 | 2.6e-292 | [17.5, 18.2] | **LOSS** | 6367358 |
| weather | WD | rest of world | day 1 | aifs bc | 59.18 | 48.53 | +10.6 | 7.1e-105 | [10.3, 10.9] | **LOSS** | 6328666 |
| weather | WS | rest of world | day 1 | persistence | 1.292 | 1.814 | -0.522 | 0 | [-0.528, -0.516] | **WIN** | 47886651 |
| weather | WS | rest of world | day 1 | climatology | 1.298 | 1.577 | -0.279 | 1.2e-162 | [-0.285, -0.274] | **WIN** | 47391601 |
| weather | WS | rest of world | day 1 | ifs | 1.3 | 1.434 | -0.134 | 8.8e-44 | [-0.147, -0.122] | **WIN** | 12767218 |
| weather | WS | rest of world | day 1 | ifs bc | 1.3 | 1.145 | +0.155 | 3e-54 | [0.148, 0.161] | **LOSS** | 12691512 |
| weather | WS | rest of world | day 1 | gfs | 1.302 | 1.513 | -0.211 | 2e-117 | [-0.225, -0.198] | **WIN** | 16123004 |
| weather | WS | rest of world | day 1 | gfs bc | 1.301 | 1.21 | +0.0911 | 2.8e-20 | [0.0845, 0.0977] | **LOSS** | 16047607 |
| weather | WS | rest of world | day 1 | aifs | 1.333 | 1.452 | -0.119 | 7.8e-37 | [-0.132, -0.106] | **WIN** | 6886718 |
| weather | WS | rest of world | day 1 | aifs bc | 1.333 | 1.131 | +0.202 | 2e-76 | [0.196, 0.209] | **LOSS** | 6847625 |
| weather | SLP | rest of world | day 1 | persistence | 2.1 | 2.701 | -0.601 | 0.00072 | [-0.611, -0.591] | **WIN** | 25296778 |
| weather | SLP | rest of world | day 1 | climatology | 2.604 | 5.326 | -2.72 | 2.9e-25 | [-2.78, -2.66] | **WIN** | 24425151 |
| weather | SLP | rest of world | day 1 | ifs | 2.721 | 0.9674 | +1.75 | 1.4e-13 | [1.7, 1.81] | **LOSS** | 8310440 |
| weather | SLP | rest of world | day 1 | ifs bc | 2.615 | 0.5687 | +2.05 | 4.6e-20 | [2.01, 2.08] | **LOSS** | 8262569 |
| weather | SLP | rest of world | day 1 | gfs | 2.754 | 1.038 | +1.72 | 1.3e-11 | [1.66, 1.77] | **LOSS** | 9586524 |
| weather | SLP | rest of world | day 1 | gfs bc | 2.649 | 0.645 | +2 | 1.9e-17 | [1.97, 2.04] | **LOSS** | 9538880 |
| weather | SLP | rest of world | day 1 | aifs | 3.067 | 0.9703 | +2.1 | 8e-11 | [2.04, 2.16] | **LOSS** | 4417778 |
| weather | SLP | rest of world | day 1 | aifs bc | 2.93 | 0.5497 | +2.38 | 9.3e-16 | [2.34, 2.42] | **LOSS** | 4393089 |
| weather | T | India | day 1 | persistence | 1.175 | 4.09 | -2.92 | 2.5e-79 | [-3.1, -2.73] | **WIN** | 461096 |
| weather | T | India | day 1 | climatology | 1.176 | 1.72 | -0.544 | 3.4e-42 | [-0.605, -0.485] | **WIN** | 458293 |
| weather | T | India | day 1 | ifs | 1.209 | 1.496 | -0.288 | 4.2e-39 | [-0.363, -0.218] | **WIN** | 265676 |
| weather | T | India | day 1 | ifs bc | 1.209 | 1.048 | +0.161 | 4.1e-50 | [0.145, 0.178] | **LOSS** | 264754 |
| weather | T | India | day 1 | gfs | 1.21 | 1.836 | -0.627 | 3e-127 | [-0.705, -0.552] | **WIN** | 267509 |
| weather | T | India | day 1 | gfs bc | 1.21 | 1.209 | +0.0011 | 0.82 | [-0.0205, 0.0222] | **TIE** | 266588 |
| weather | T | India | day 1 | aifs | 1.298 | 1.37 | -0.072 | 0.0014 | [-0.14, -0.00878] | **WIN** | 133286 |
| weather | T | India | day 1 | aifs bc | 1.299 | 1.03 | +0.27 | 8.7e-135 | [0.249, 0.291] | **LOSS** | 132824 |
| weather | Td | India | day 1 | persistence | 1.218 | 1.58 | -0.363 | 2.8e-63 | [-0.407, -0.323] | **WIN** | 460543 |
| weather | Td | India | day 1 | climatology | 1.22 | 1.947 | -0.726 | 1.4e-44 | [-0.804, -0.65] | **WIN** | 457737 |
| weather | Td | India | day 1 | ifs | 1.205 | 1.798 | -0.593 | 9.3e-36 | [-0.717, -0.482] | **WIN** | 228940 |
| weather | Td | India | day 1 | ifs bc | 1.205 | 1.204 | +0.00055 | 0.65 | [-0.0319, 0.0311] | **TIE** | 228023 |
| weather | Td | India | day 1 | gfs | 1.212 | 4.3 | -3.09 | 5.1e-70 | [-3.45, -2.73] | **WIN** | 266998 |
| weather | Td | India | day 1 | gfs bc | 1.212 | 1.756 | -0.544 | 1.1e-24 | [-0.655, -0.438] | **WIN** | 266077 |
| weather | Td | India | day 1 | aifs | 1.252 | 1.415 | -0.162 | 4e-17 | [-0.257, -0.0855] | **WIN** | 121562 |
| weather | Td | India | day 1 | aifs bc | 1.252 | 1.083 | +0.17 | 2e-16 | [0.145, 0.193] | **LOSS** | 121100 |
| weather | WD | India | day 1 | persistence | 52.63 | 54.74 | -2.12 | 0.015 | [-5.27, 1.23] | **TIE** | 364447 |
| weather | WD | India | day 1 | climatology | 52.92 | 66.91 | -14 | 7.1e-29 | [-16.2, -11.7] | **WIN** | 363147 |
| weather | WD | India | day 1 | ifs | 56.66 | 47.87 | +8.8 | 1.5e-32 | [7.05, 10.4] | **LOSS** | 149032 |
| weather | WD | India | day 1 | ifs bc | 56.51 | 57.92 | -1.41 | 0.3 | [-2.77, -0.102] | **TIE** | 147566 |
| weather | WD | India | day 1 | gfs | 56.71 | 50.46 | +6.25 | 5.9e-17 | [4.45, 7.91] | **LOSS** | 188309 |
| weather | WD | India | day 1 | gfs bc | 56.59 | 59.06 | -2.47 | 0.18 | [-3.77, -1.2] | **TIE** | 186881 |
| weather | WD | India | day 1 | aifs | 58.9 | 48.21 | +10.7 | 1.6e-40 | [8.85, 12.5] | **LOSS** | 79363 |
| weather | WD | India | day 1 | aifs bc | 58.73 | 58.41 | +0.317 | 0.23 | [-1.24, 1.86] | **TIE** | 78545 |
| weather | WS | India | day 1 | persistence | 0.8576 | 1.289 | -0.432 | 0 | [-0.477, -0.385] | **WIN** | 410252 |
| weather | WS | India | day 1 | climatology | 0.8593 | 1.007 | -0.147 | 2.3e-42 | [-0.175, -0.12] | **WIN** | 408400 |
| weather | WS | India | day 1 | ifs | 0.7862 | 1.645 | -0.859 | 1.6e-45 | [-1.02, -0.708] | **WIN** | 172131 |
| weather | WS | India | day 1 | ifs bc | 0.7868 | 0.9433 | -0.157 | 1.6e-22 | [-0.198, -0.117] | **WIN** | 170718 |
| weather | WS | India | day 1 | gfs | 0.7875 | 2.32 | -1.53 | 7.4e-52 | [-1.76, -1.32] | **WIN** | 217635 |
| weather | WS | India | day 1 | gfs bc | 0.7879 | 1.097 | -0.309 | 7.4e-35 | [-0.359, -0.263] | **WIN** | 216251 |
| weather | WS | India | day 1 | aifs | 0.8083 | 1.675 | -0.867 | 4.1e-40 | [-1.03, -0.715] | **WIN** | 91424 |
| weather | WS | India | day 1 | aifs bc | 0.8085 | 0.9296 | -0.121 | 4.6e-12 | [-0.164, -0.0807] | **WIN** | 90619 |
| weather | SLP | India | day 1 | persistence | 1.088 | 1.508 | -0.42 | 4.2e-234 | [-0.441, -0.4] | **WIN** | 213585 |
| weather | SLP | India | day 1 | climatology | 1.751 | 2.106 | -0.356 | 0.94 | [-0.598, -0.0781] | **TIE** | 210439 |
| weather | SLP | India | day 1 | ifs | 1.741 | 0.8766 | +0.865 | 0.056 | [0.655, 1.1] | **TIE** | 185458 |
| weather | SLP | India | day 1 | ifs bc | 1.695 | 0.4592 | +1.24 | 0.0093 | [1.02, 1.48] | **LOSS** | 184629 |
| weather | SLP | India | day 1 | gfs | 1.767 | 0.9567 | +0.81 | 0.062 | [0.587, 1.06] | **TIE** | 214191 |
| weather | SLP | India | day 1 | gfs bc | 1.723 | 0.5346 | +1.19 | 0.015 | [0.972, 1.44] | **TIE** | 213368 |
| weather | SLP | India | day 1 | aifs | 1.779 | 0.8602 | +0.919 | 0.062 | [0.725, 1.13] | **TIE** | 97183 |
| weather | SLP | India | day 1 | aifs bc | 1.709 | 0.4278 | +1.28 | 0.015 | [1.11, 1.48] | **TIE** | 96760 |
| air | PM2.5 | India | day 1 | persistence | 15.84 | 18.8 | -2.96 | 5e-10 | [-3.43, -2.5] | **WIN** | 2827155 |
| air | PM2.5 | India | day 1 | climatology | 17.5 | 31.42 | -13.9 | 2.4e-35 | [-15.6, -12.4] | **WIN** | 1610123 |
| air | PM2.5 | India | day 1 | CAMS (day 1) | 16.02 | 27.01 | -11 | 3e-35 | [-12, -10] | **WIN** | 2853117 |
| air | PM2.5 | India | day 1 | CAMS (day 1) bc | 15.91 | 21.76 | -5.86 | 6.6e-38 | [-6.53, -5.22] | **WIN** | 2840604 |
| air | PM2.5 | India | days 2-3 | persistence | 23.29 | 22.76 | +0.527 | 0.56 | [-0.212, 1.23] | **TIE** | 5563286 |
| air | PM2.5 | India | days 2-3 | climatology | 24.72 | 31.4 | -6.69 | 7e-11 | [-8.36, -5.14] | **WIN** | 3213955 |
| air | PM2.5 | rest of world | day 1 | persistence | 4.487 | 4.884 | -0.397 | 3e-21 | [-0.466, -0.331] | **WIN** | 3251747 |
| air | PM2.5 | rest of world | day 1 | climatology | 3.575 | 5.733 | -2.16 | 1.7e-77 | [-2.41, -1.93] | **WIN** | 1666490 |
| air | PM2.5 | rest of world | days 2-3 | persistence | 6.337 | 6.691 | -0.354 | 0.007 | [-0.501, -0.204] | **WIN** | 6468973 |
| air | PM2.5 | rest of world | days 2-3 | climatology | 4.955 | 5.726 | -0.771 | 1.1e-15 | [-0.983, -0.573] | **WIN** | 3335613 |
| air | NO2 | India | day 1 | persistence | 10.53 | 13.76 | -3.23 | 1.8e-30 | [-3.63, -2.82] | **WIN** | 2827118 |
| air | NO2 | India | day 1 | climatology | 11.42 | 30.03 | -18.6 | 9.4e-275 | [-20.3, -17] | **WIN** | 1622094 |
| air | NO2 | India | day 1 | CAMS (day 1) | 10.68 | 29.42 | -18.7 | 4.1e-235 | [-20, -17.5] | **WIN** | 2853720 |
| air | NO2 | India | day 1 | CAMS (day 1) bc | 10.68 | 14.35 | -3.68 | 2.4e-98 | [-3.98, -3.39] | **WIN** | 2841109 |
| air | NO2 | India | days 2-3 | persistence | 13.96 | 15.84 | -1.88 | 9.3e-14 | [-2.32, -1.4] | **WIN** | 5562176 |
| air | NO2 | India | days 2-3 | climatology | 15.27 | 30.05 | -14.8 | 5.9e-323 | [-16.2, -13.4] | **WIN** | 3238310 |
| air | NO2 | rest of world | day 1 | persistence | 6.081 | 8.06 | -1.98 | 2e-251 | [-2.12, -1.84] | **WIN** | 2734968 |
| air | NO2 | rest of world | day 1 | climatology | 5.704 | 7.664 | -1.96 | 1.1e-78 | [-2.35, -1.64] | **WIN** | 1435718 |
| air | NO2 | rest of world | days 2-3 | persistence | 7.422 | 9.625 | -2.2 | 3e-126 | [-2.37, -2.03] | **WIN** | 5435276 |
| air | NO2 | rest of world | days 2-3 | climatology | 6.925 | 7.662 | -0.737 | 2.9e-21 | [-1.09, -0.463] | **WIN** | 2870092 |
| air | O3 | India | day 1 | persistence | 8.462 | 14.11 | -5.65 | 3e-56 | [-6.18, -5.14] | **WIN** | 2731112 |
| air | O3 | India | day 1 | climatology | 8.308 | 20.7 | -12.4 | 1.5e-233 | [-13.5, -11.4] | **WIN** | 1519553 |
| air | O3 | India | day 1 | CAMS (day 1) | 8.538 | 63.49 | -55 | 0 | [-56.7, -53.3] | **WIN** | 2755756 |
| air | O3 | India | day 1 | CAMS (day 1) bc | 8.532 | 18.62 | -10.1 | 7.3e-148 | [-10.5, -9.67] | **WIN** | 2743564 |
| air | O3 | India | days 2-3 | persistence | 10.98 | 15.15 | -4.17 | 5.8e-35 | [-4.64, -3.7] | **WIN** | 5375654 |
| air | O3 | India | days 2-3 | climatology | 10.63 | 20.72 | -10.1 | 4.7e-181 | [-11.2, -9.08] | **WIN** | 3033368 |
| air | O3 | rest of world | day 1 | persistence | 13.75 | 21.58 | -7.83 | 6.3e-127 | [-8.3, -7.38] | **WIN** | 2188712 |
| air | O3 | rest of world | day 1 | climatology | 12.66 | 17.09 | -4.43 | 4.9e-183 | [-4.67, -4.21] | **WIN** | 1411058 |
| air | O3 | rest of world | days 2-3 | persistence | 18.58 | 25.48 | -6.9 | 5.8e-126 | [-7.4, -6.4] | **WIN** | 4347852 |
| air | O3 | rest of world | days 2-3 | climatology | 16.64 | 17.09 | -0.449 | 8e-07 | [-0.67, -0.223] | **WIN** | 2817662 |
| ocean | WVHT | rest of world | day 1 | persistence | 0.2423 | 0.2757 | -0.0334 | 2.9e-47 | [-0.0371, -0.0298] | **WIN** | 1121042 |
| ocean | WVHT | rest of world | day 1 | climatology | 0.2417 | 0.4565 | -0.215 | 1.4e-76 | [-0.231, -0.199] | **WIN** | 1075596 |
| ocean | WVHT | rest of world | day 1 | GFS-Wave | 0.2591 | 0.2113 | +0.0478 | 2.3e-20 | [0.0285, 0.0664] | **LOSS** | 348469 |
| ocean | WVHT | rest of world | day 1 | GFS-Wave bc | 0.2588 | 0.1708 | +0.0881 | 4e-47 | [0.0758, 0.101] | **LOSS** | 347006 |
| ocean | WVHT | rest of world | day 1 | ECMWF WAM (day 1) | 0.2436 | 0.1787 | +0.0649 | 1.9e-22 | [0.045, 0.0837] | **LOSS** | 1110336 |
| ocean | WVHT | rest of world | day 1 | ECMWF WAM (day 1) bc | 0.2434 | 0.1417 | +0.102 | 7.3e-51 | [0.0893, 0.114] | **LOSS** | 1105366 |
| ocean | WVHT | rest of world | days 2-3 | persistence | 0.4121 | 0.5127 | -0.101 | 9.4e-36 | [-0.111, -0.0908] | **WIN** | 2224757 |
| ocean | WVHT | rest of world | days 2-3 | climatology | 0.4124 | 0.4563 | -0.0439 | 2.1e-08 | [-0.0498, -0.0373] | **WIN** | 2150709 |
| ocean | WVHT | rest of world | days 2-3 | GFS-Wave | 0.4296 | 0.2314 | +0.198 | 6.9e-55 | [0.172, 0.224] | **LOSS** | 696581 |
| ocean | WVHT | rest of world | days 2-3 | GFS-Wave bc | 0.429 | 0.2001 | +0.229 | 1.6e-66 | [0.208, 0.251] | **LOSS** | 689381 |
| ocean | DPD | rest of world | day 1 | persistence | 1.389 | 1.65 | -0.261 | 2.6e-308 | [-0.279, -0.243] | **WIN** | 1088807 |
| ocean | DPD | rest of world | day 1 | climatology | 1.392 | 2.023 | -0.63 | 3.3e-111 | [-0.672, -0.589] | **WIN** | 1045622 |
| ocean | DPD | rest of world | day 1 | GFS-Wave | 1.431 | 1.461 | -0.0298 | 0.054 | [-0.108, 0.0328] | **TIE** | 344919 |
| ocean | DPD | rest of world | day 1 | GFS-Wave bc | 1.43 | 1.509 | -0.079 | 8.6e-06 | [-0.126, -0.0352] | **WIN** | 343463 |
| ocean | DPD | rest of world | day 1 | ECMWF WAM (day 1) | 1.391 | 2.001 | -0.61 | 3.8e-117 | [-0.701, -0.524] | **WIN** | 1078792 |
| ocean | DPD | rest of world | day 1 | ECMWF WAM (day 1) bc | 1.39 | 1.546 | -0.155 | 6.2e-14 | [-0.191, -0.12] | **WIN** | 1073812 |
| ocean | DPD | rest of world | days 2-3 | persistence | 1.899 | 2.455 | -0.556 | 1.9e-168 | [-0.584, -0.528] | **WIN** | 2158924 |
| ocean | DPD | rest of world | days 2-3 | climatology | 1.904 | 2.02 | -0.116 | 1.9e-08 | [-0.139, -0.0947] | **WIN** | 2090719 |
| ocean | DPD | rest of world | days 2-3 | GFS-Wave | 1.936 | 1.493 | +0.443 | 2.6e-76 | [0.363, 0.509] | **LOSS** | 689520 |
| ocean | DPD | rest of world | days 2-3 | GFS-Wave bc | 1.935 | 1.562 | +0.373 | 4.9e-51 | [0.326, 0.417] | **LOSS** | 682368 |
| ocean | WTMP | rest of world | day 1 | persistence | 0.3452 | 0.4161 | -0.0709 | 1.4e-45 | [-0.0826, -0.0602] | **WIN** | 2275114 |
| ocean | WTMP | rest of world | day 1 | climatology | 0.3466 | 1.414 | -1.07 | 9.4e-81 | [-1.12, -1.01] | **WIN** | 2214165 |
| ocean | WTMP | rest of world | days 2-3 | persistence | 0.6017 | 0.6708 | -0.0691 | 4.1e-29 | [-0.0784, -0.0605] | **WIN** | 4515874 |
| ocean | WTMP | rest of world | days 2-3 | climatology | 0.6311 | 1.417 | -0.786 | 1.7e-34 | [-0.837, -0.738] | **WIN** | 4428549 |
| sealevel | level | India | day 1 | persistence | 32.23 | 257.6 | -225 | 3.2e-154 | [-308, -171] | **WIN** | 21340 |
| sealevel | level | India | day 1 | climatology | 34.35 | 187.7 | -153 | 7.5e-185 | [-253, -107] | **WIN** | 21612 |
| sealevel | level | India | day 1 | tide + surge persistence | 34.35 | 46.81 | -12.5 | 8e-19 | [-22, 3.29] | **TIE** | 21636 |
| sealevel | level | India | day 1 | tide + surge persistence bc | 33.8 | 40.52 | -6.72 | 2.8e-08 | [-14.3, 8.5] | **TIE** | 21507 |
| sealevel | level | India | day 1 | tide | 34.35 | 79.24 | -44.9 | 2.1e-64 | [-80.6, -24.4] | **WIN** | 21636 |
| sealevel | level | India | day 1 | tide bc | 33.8 | 46.46 | -12.7 | 3.7e-12 | [-21.5, 2.8] | **TIE** | 21507 |
| sealevel | level | India | days 2-3 | persistence | 48.38 | 262.3 | -214 | 4.5e-162 | [-292, -160] | **WIN** | 42223 |
| sealevel | level | India | days 2-3 | climatology | 51.56 | 187.3 | -136 | 2.9e-150 | [-227, -90.9] | **WIN** | 42956 |
| sealevel | level | India | days 2-3 | tide + surge persistence | 51.56 | 53.94 | -2.38 | 0.18 | [-13.2, 19.6] | **TIE** | 43004 |
| sealevel | level | India | days 2-3 | tide + surge persistence bc | 50.95 | 49.89 | +1.06 | 1 | [-8.37, 22.1] | **TIE** | 42489 |
| sealevel | level | India | days 2-3 | tide | 51.56 | 79.27 | -27.7 | 9e-22 | [-60.3, -7.23] | **WIN** | 43004 |
| sealevel | level | India | days 2-3 | tide bc | 50.95 | 48.75 | +2.2 | 1 | [-8.48, 20.9] | **TIE** | 42489 |
| sealevel | level | rest of world | day 1 | persistence | 44.61 | 473.3 | -429 | 0 | [-478, -383] | **WIN** | 1312345 |
| sealevel | level | rest of world | day 1 | climatology | 45.4 | 331.4 | -286 | 0 | [-320, -255] | **WIN** | 1297579 |
| sealevel | level | rest of world | day 1 | tide + surge persistence | 45.24 | 70.59 | -25.3 | 1.7e-63 | [-28.8, -22.1] | **WIN** | 1307655 |
| sealevel | level | rest of world | day 1 | tide + surge persistence bc | 45.13 | 63.68 | -18.5 | 4.4e-57 | [-21.2, -16.1] | **WIN** | 1302809 |
| sealevel | level | rest of world | day 1 | tide | 45.24 | 103.9 | -58.7 | 2.7e-206 | [-64, -53.5] | **WIN** | 1307655 |
| sealevel | level | rest of world | day 1 | tide bc | 45.13 | 73.31 | -28.2 | 7.3e-308 | [-30.8, -25.5] | **WIN** | 1302809 |
| sealevel | level | rest of world | days 2-3 | persistence | 71.6 | 479.1 | -407 | 0 | [-456, -363] | **WIN** | 2606842 |
| sealevel | level | rest of world | days 2-3 | climatology | 72.94 | 331.1 | -258 | 0 | [-291, -229] | **WIN** | 2582418 |
| sealevel | level | rest of world | days 2-3 | tide + surge persistence | 72.65 | 88.24 | -15.6 | 8.8e-43 | [-18.3, -12.9] | **WIN** | 2602073 |
| sealevel | level | rest of world | days 2-3 | tide + surge persistence bc | 72.44 | 84.99 | -12.5 | 7.6e-26 | [-15, -10] | **WIN** | 2578432 |
| sealevel | level | rest of world | days 2-3 | tide | 72.65 | 103.9 | -31.3 | 4.8e-72 | [-36.8, -25.9] | **WIN** | 2602073 |
| sealevel | level | rest of world | days 2-3 | tide bc | 72.44 | 76.22 | -3.78 | 1.4e-05 | [-5.94, -1.25] | **WIN** | 2578432 |
| sunlight (3-h mean) | SOLARAD | USA | day 1 | GFS DSWRF | 45.27 | 65.31 | -20 | 4.6e-77 | [-21.9, -18.1] | **WIN** | 355272 |
| sunlight (3-h mean) | SOLARAD | USA | day 1 | GFS DSWRF bc | 45.32 | 38.25 | +7.07 | 2e-36 | [6.26, 7.91] | **LOSS** | 354126 |
| sunlight (3-h mean) | SOLARAD | USA | day 1 | persistence | 45.27 | 183.5 | -138 | 3.2e-77 | [-145, -132] | **WIN** | 355235 |
| sunlight (3-h mean) | SOLARAD | USA | days 2-3 | GFS DSWRF | 50.4 | 68.01 | -17.6 | 7e-52 | [-19.5, -15.7] | **WIN** | 710599 |
| sunlight (3-h mean) | SOLARAD | USA | days 2-3 | GFS DSWRF bc | 50.58 | 42.96 | +7.62 | 1e-31 | [6.85, 8.4] | **LOSS** | 704875 |
| sunlight (3-h mean) | SOLARAD | USA | days 2-3 | persistence | 50.39 | 185.6 | -135 | 1.1e-72 | [-142, -129] | **WIN** | 710280 |
| uscrn | SOLARAD | USA | day 1 | persistence | 48.8 | 186.1 | -137 | 2.5e-75 | [-145, -130] | **WIN** | 1064806 |
| uscrn | SOLARAD | USA | day 1 | climatology | 48.88 | 55.44 | -6.56 | 8.8e-31 | [-7.22, -5.9] | **WIN** | 1058965 |
| uscrn | SOLARAD | USA | days 2-3 | persistence | 53.66 | 188.4 | -135 | 7.2e-71 | [-142, -128] | **WIN** | 2129037 |
| uscrn | SOLARAD | USA | days 2-3 | climatology | 53.74 | 55.42 | -1.68 | 0.0044 | [-2.33, -1.03] | **WIN** | 2118228 |
| uscrn | SM5 | USA | day 1 | persistence | 0.00695 | 0.008152 | -0.0012 | 6.2e-102 | [-0.00147, -0.00094] | **WIN** | 845524 |
| uscrn | SM5 | USA | day 1 | climatology | 0.00678 | 0.05395 | -0.0472 | 0 | [-0.0522, -0.0425] | **WIN** | 745049 |
| uscrn | SM5 | USA | day 1 | GFS soil | 0.01083 | 0.07359 | -0.0628 | 0 | [-0.0695, -0.0565] | **WIN** | 35555 |
| uscrn | SM5 | USA | day 1 | GFS soil bc | 0.01073 | 0.02811 | -0.0174 | 2.9e-290 | [-0.0186, -0.0162] | **WIN** | 35408 |
| uscrn | SM5 | USA | days 2-3 | persistence | 0.01661 | 0.01983 | -0.00322 | 1.7e-63 | [-0.0036, -0.00285] | **WIN** | 1686450 |
| uscrn | SM5 | USA | days 2-3 | climatology | 0.01624 | 0.05393 | -0.0377 | 1.2e-212 | [-0.0421, -0.0335] | **WIN** | 1491115 |
| uscrn | SM5 | USA | days 2-3 | GFS soil | 0.01973 | 0.07404 | -0.0543 | 0 | [-0.0609, -0.0481] | **WIN** | 71156 |
| uscrn | SM5 | USA | days 2-3 | GFS soil bc | 0.01954 | 0.03047 | -0.0109 | 9.6e-118 | [-0.0121, -0.00982] | **WIN** | 70448 |
| uscrn | SM10 | USA | day 1 | persistence | 0.005241 | 0.005875 | -0.000633 | 7.9e-65 | [-0.000815, -0.000461] | **WIN** | 846956 |
| uscrn | SM10 | USA | day 1 | climatology | 0.005037 | 0.04862 | -0.0436 | 0 | [-0.0476, -0.0397] | **WIN** | 746061 |
| uscrn | SM10 | USA | day 1 | GFS soil | 0.008151 | 0.07297 | -0.0648 | 0 | [-0.0717, -0.0583] | **WIN** | 35462 |
| uscrn | SM10 | USA | day 1 | GFS soil bc | 0.008045 | 0.02765 | -0.0196 | 0 | [-0.0207, -0.0185] | **WIN** | 35318 |
| uscrn | SM10 | USA | days 2-3 | persistence | 0.01251 | 0.01461 | -0.0021 | 3.8e-55 | [-0.00237, -0.00182] | **WIN** | 1689751 |
| uscrn | SM10 | USA | days 2-3 | climatology | 0.01227 | 0.04864 | -0.0364 | 1.6e-306 | [-0.04, -0.0329] | **WIN** | 1492795 |
| uscrn | SM10 | USA | days 2-3 | GFS soil | 0.01489 | 0.07339 | -0.0585 | 0 | [-0.0652, -0.0521] | **WIN** | 70953 |
| uscrn | SM10 | USA | days 2-3 | GFS soil bc | 0.01469 | 0.02991 | -0.0152 | 9.7e-257 | [-0.0164, -0.014] | **WIN** | 70253 |
| uscrn | ST5 | USA | day 1 | persistence | 0.7929 | 2.47 | -1.68 | 2.5e-84 | [-1.94, -1.43] | **WIN** | 926152 |
| uscrn | ST5 | USA | day 1 | climatology | 0.7864 | 2.444 | -1.66 | 2.1e-59 | [-1.75, -1.57] | **WIN** | 825064 |
| uscrn | ST5 | USA | day 1 | GFS soil | 1.043 | 2.864 | -1.82 | 1.4e-154 | [-2.04, -1.62] | **WIN** | 38671 |
| uscrn | ST5 | USA | day 1 | GFS soil bc | 1.042 | 1.684 | -0.643 | 2.2e-21 | [-0.75, -0.537] | **WIN** | 38535 |
| uscrn | ST5 | USA | days 2-3 | persistence | 1.404 | 2.821 | -1.42 | 6.4e-75 | [-1.66, -1.19] | **WIN** | 1850302 |
| uscrn | ST5 | USA | days 2-3 | climatology | 1.394 | 2.444 | -1.05 | 2e-29 | [-1.12, -0.977] | **WIN** | 1649626 |
| uscrn | ST5 | USA | days 2-3 | GFS soil | 1.608 | 2.921 | -1.31 | 2.6e-66 | [-1.54, -1.11] | **WIN** | 77327 |
| uscrn | ST5 | USA | days 2-3 | GFS soil bc | 1.607 | 1.816 | -0.209 | 0.001 | [-0.338, -0.0823] | **WIN** | 76654 |
| uscrn | ST10 | USA | day 1 | persistence | 0.6049 | 1.564 | -0.959 | 1.5e-97 | [-1.14, -0.793] | **WIN** | 918843 |
| uscrn | ST10 | USA | day 1 | climatology | 0.6018 | 2.19 | -1.59 | 3.7e-53 | [-1.69, -1.49] | **WIN** | 817814 |
| uscrn | ST10 | USA | days 2-3 | persistence | 1.1 | 1.907 | -0.807 | 7.3e-85 | [-0.971, -0.659] | **WIN** | 1835717 |
| uscrn | ST10 | USA | days 2-3 | climatology | 1.086 | 2.191 | -1.1 | 2.7e-30 | [-1.19, -1.02] | **WIN** | 1635099 |
| rivers | Q | USA | days 1-3 | persistence | 6.452 | 7.821 | -1.37 | 2.5e-37 | [-1.54, -1.22] | **WIN** | 7787986 |
| rivers | Q | USA | days 1-3 | climatology | 6.46 | 27.53 | -21.1 | 7.5e-64 | [-24.8, -17.8] | **WIN** | 7777371 |
| rivers | Q | USA | days 4-10 | persistence | 12.51 | 15.26 | -2.75 | 2.8e-22 | [-3.09, -2.45] | **WIN** | 18147436 |
| rivers | Q | USA | days 4-10 | climatology | 12.52 | 27.29 | -14.8 | 1.2e-36 | [-17.5, -12.4] | **WIN** | 18134393 |

Totals: WIN 138, TIE 21, LOSS 41, n/a 0 of 200.

## Not tested

- weather: Atlas-WX Stage 2 2026 forecasts not made before this scoring run
- weather: FGN2, FourCastNet v2, Aurora 1.0 (2026 forecasts not obtained)
- sea level: STOFS not fetched in v1
- rivers: National Water Model not fetched in v1
- rivers: GloFAS (only a reanalysis archive reachable)
- slow: not tested in v2 (PREREG_EARTH_V2 §2: 11 months too short for monthly indices)
