# Atlas-Earth-10M-H — 2026 test (single scoring run)

MAE of Atlas-Earth-10M-H (median) and of each opponent on the same site-hours; WIN / TIE / LOSS per atlas/PREREG_EARTH_V2.md §5 (Holm within each family). Every family is listed.

| element | variable | region | lead | opponent | MAE Atlas | MAE opp. | diff | Holm p | 95% CI | verdict | pairs |
|---|---|---|---|---|---:|---:|---:|---:|---|---|---:|
| weather | T | rest of world | day 1 | persistence | 1.251 | 3.895 | -2.64 | 0 | [-2.67, -2.61] | **WIN** | 50151761 |
| weather | T | rest of world | day 1 | climatology | 1.252 | 3.417 | -2.16 | 1.2e-112 | [-2.19, -2.14] | **WIN** | 49505266 |
| weather | T | rest of world | day 1 | ifs | 1.292 | 1.699 | -0.408 | 3.6e-175 | [-0.428, -0.389] | **WIN** | 17309311 |
| weather | T | rest of world | day 1 | ifs bc | 1.29 | 1.257 | +0.033 | 0.02 | [0.0281, 0.0378] | **TIE** | 17236486 |
| weather | T | rest of world | day 1 | gfs | 1.299 | 1.984 | -0.686 | 0 | [-0.705, -0.667] | **WIN** | 17425338 |
| weather | T | rest of world | day 1 | gfs bc | 1.297 | 1.432 | -0.135 | 2.2e-16 | [-0.14, -0.13] | **WIN** | 17352517 |
| weather | T | rest of world | day 1 | aifs | 1.352 | 1.54 | -0.189 | 2.3e-31 | [-0.209, -0.169] | **WIN** | 8817097 |
| weather | T | rest of world | day 1 | aifs bc | 1.35 | 1.133 | +0.217 | 2.5e-44 | [0.212, 0.222] | **LOSS** | 8779998 |
| weather | T | rest of world | day 1 | Atlas-Earth-10M v1 | 1.255 | 1.609 | -0.354 | 6.4e-71 | [-0.361, -0.347] | **WIN** | 50249857 |
| weather | T | rest of world | day 1 | Atlas-Earth-10M v1 bc | 1.254 | 1.608 | -0.355 | 1.3e-62 | [-0.363, -0.347] | **WIN** | 50049241 |
| weather | Td | rest of world | day 1 | persistence | 1.444 | 2.25 | -0.807 | 4.1e-125 | [-0.818, -0.795] | **WIN** | 48579728 |
| weather | Td | rest of world | day 1 | climatology | 1.445 | 3.716 | -2.27 | 4.9e-100 | [-2.3, -2.25] | **WIN** | 47999137 |
| weather | Td | rest of world | day 1 | ifs | 1.43 | 1.567 | -0.137 | 3.9e-09 | [-0.155, -0.119] | **WIN** | 14509191 |
| weather | Td | rest of world | day 1 | ifs bc | 1.429 | 1.276 | +0.153 | 5.9e-12 | [0.147, 0.159] | **LOSS** | 14439834 |
| weather | Td | rest of world | day 1 | gfs | 1.523 | 2.13 | -0.607 | 1.8e-51 | [-0.629, -0.585] | **WIN** | 16917291 |
| weather | Td | rest of world | day 1 | gfs bc | 1.522 | 1.521 | +0.000518 | 0.85 | [-0.00711, 0.00801] | **TIE** | 16847868 |
| weather | Td | rest of world | day 1 | aifs | 1.529 | 1.469 | +0.0599 | 0.011 | [0.0407, 0.0778] | **TIE** | 7847727 |
| weather | Td | rest of world | day 1 | aifs bc | 1.528 | 1.177 | +0.35 | 7.9e-36 | [0.344, 0.356] | **LOSS** | 7812565 |
| weather | Td | rest of world | day 1 | Atlas-Earth-10M v1 | 1.446 | 1.643 | -0.198 | 1.8e-16 | [-0.205, -0.191] | **WIN** | 48672233 |
| weather | Td | rest of world | day 1 | Atlas-Earth-10M v1 bc | 1.445 | 1.655 | -0.211 | 1.1e-17 | [-0.218, -0.203] | **WIN** | 48482398 |
| weather | WD | rest of world | day 1 | persistence | 42.73 | 57.29 | -14.6 | 3.8e-184 | [-14.8, -14.3] | **WIN** | 44267678 |
| weather | WD | rest of world | day 1 | climatology | 42.69 | 81.93 | -39.2 | 0 | [-39.6, -38.8] | **WIN** | 43839307 |
| weather | WD | rest of world | day 1 | ifs | 42.93 | 40.66 | +2.26 | 3e-36 | [2.08, 2.45] | **LOSS** | 11794421 |
| weather | WD | rest of world | day 1 | ifs bc | 42.93 | 48.1 | -5.17 | 1.8e-95 | [-5.36, -4.98] | **WIN** | 11719474 |
| weather | WD | rest of world | day 1 | gfs | 43.94 | 42.33 | +1.61 | 1.6e-12 | [1.43, 1.8] | **LOSS** | 14900471 |
| weather | WD | rest of world | day 1 | gfs bc | 43.95 | 48.97 | -5.01 | 8.2e-75 | [-5.2, -4.83] | **WIN** | 14825912 |
| weather | WD | rest of world | day 1 | aifs | 44.62 | 41.33 | +3.3 | 8.3e-42 | [3.09, 3.5] | **LOSS** | 6367358 |
| weather | WD | rest of world | day 1 | aifs bc | 44.63 | 48.53 | -3.9 | 2.4e-41 | [-4.1, -3.7] | **WIN** | 6328666 |
| weather | WD | rest of world | day 1 | Atlas-Earth-10M v1 | 42.78 | 55.1 | -12.3 | 0 | [-12.5, -12.2] | **WIN** | 44371159 |
| weather | WD | rest of world | day 1 | Atlas-Earth-10M v1 bc | 42.79 | 57.35 | -14.6 | 0 | [-14.7, -14.4] | **WIN** | 44172929 |
| weather | WS | rest of world | day 1 | persistence | 1.074 | 1.814 | -0.741 | 0 | [-0.748, -0.733] | **WIN** | 47886651 |
| weather | WS | rest of world | day 1 | climatology | 1.078 | 1.577 | -0.5 | 1.2e-190 | [-0.507, -0.492] | **WIN** | 47391601 |
| weather | WS | rest of world | day 1 | ifs | 1.049 | 1.434 | -0.386 | 0 | [-0.397, -0.375] | **WIN** | 12767218 |
| weather | WS | rest of world | day 1 | ifs bc | 1.048 | 1.145 | -0.0964 | 2.7e-69 | [-0.1, -0.0927] | **WIN** | 12691512 |
| weather | WS | rest of world | day 1 | gfs | 1.078 | 1.513 | -0.435 | 0 | [-0.448, -0.423] | **WIN** | 16123004 |
| weather | WS | rest of world | day 1 | gfs bc | 1.077 | 1.21 | -0.133 | 2.2e-93 | [-0.137, -0.128] | **WIN** | 16047607 |
| weather | WS | rest of world | day 1 | aifs | 1.087 | 1.452 | -0.365 | 0 | [-0.377, -0.354] | **WIN** | 6886718 |
| weather | WS | rest of world | day 1 | aifs bc | 1.087 | 1.131 | -0.0439 | 2e-09 | [-0.0477, -0.0401] | **WIN** | 6847625 |
| weather | WS | rest of world | day 1 | Atlas-Earth-10M v1 | 1.075 | 1.293 | -0.219 | 9.5e-147 | [-0.222, -0.215] | **WIN** | 47990326 |
| weather | WS | rest of world | day 1 | Atlas-Earth-10M v1 bc | 1.075 | 1.313 | -0.239 | 5.3e-113 | [-0.242, -0.235] | **WIN** | 47789636 |
| weather | SLP | rest of world | day 1 | persistence | 1.963 | 2.701 | -0.738 | 3.3e-25 | [-0.752, -0.724] | **WIN** | 25296778 |
| weather | SLP | rest of world | day 1 | climatology | 2.411 | 5.326 | -2.92 | 5.3e-31 | [-2.98, -2.85] | **WIN** | 24425151 |
| weather | SLP | rest of world | day 1 | ifs | 2.516 | 0.9674 | +1.55 | 9.1e-13 | [1.49, 1.6] | **LOSS** | 8310440 |
| weather | SLP | rest of world | day 1 | ifs bc | 2.416 | 0.5687 | +1.85 | 1.2e-19 | [1.82, 1.88] | **LOSS** | 8262569 |
| weather | SLP | rest of world | day 1 | gfs | 2.557 | 1.038 | +1.52 | 3.5e-11 | [1.47, 1.57] | **LOSS** | 9586524 |
| weather | SLP | rest of world | day 1 | gfs bc | 2.457 | 0.645 | +1.81 | 3e-17 | [1.78, 1.84] | **LOSS** | 9538880 |
| weather | SLP | rest of world | day 1 | aifs | 2.822 | 0.9703 | +1.85 | 1.3e-10 | [1.79, 1.91] | **LOSS** | 4417778 |
| weather | SLP | rest of world | day 1 | aifs bc | 2.694 | 0.5497 | +2.14 | 1.1e-15 | [2.11, 2.18] | **LOSS** | 4393089 |
| weather | SLP | rest of world | day 1 | Atlas-Earth-10M v1 | 2.422 | 2.609 | -0.187 | 1.8e-13 | [-0.194, -0.179] | **WIN** | 25372919 |
| weather | SLP | rest of world | day 1 | Atlas-Earth-10M v1 bc | 2.338 | 3.064 | -0.726 | 1.4e-12 | [-0.766, -0.687] | **WIN** | 25257149 |
| weather | T | India | day 1 | persistence | 1.285 | 4.09 | -2.81 | 1.1e-65 | [-3, -2.62] | **WIN** | 461096 |
| weather | T | India | day 1 | climatology | 1.286 | 1.72 | -0.434 | 1.2e-16 | [-0.507, -0.363] | **WIN** | 458293 |
| weather | T | India | day 1 | ifs | 1.292 | 1.496 | -0.204 | 1e-10 | [-0.287, -0.129] | **WIN** | 265676 |
| weather | T | India | day 1 | ifs bc | 1.291 | 1.048 | +0.243 | 2.4e-32 | [0.222, 0.264] | **LOSS** | 264754 |
| weather | T | India | day 1 | gfs | 1.305 | 1.836 | -0.531 | 5.7e-47 | [-0.617, -0.449] | **WIN** | 267509 |
| weather | T | India | day 1 | gfs bc | 1.304 | 1.209 | +0.095 | 0.00024 | [0.0644, 0.125] | **LOSS** | 266588 |
| weather | T | India | day 1 | aifs | 1.403 | 1.37 | +0.0328 | 0.23 | [-0.0397, 0.0953] | **TIE** | 133286 |
| weather | T | India | day 1 | aifs bc | 1.403 | 1.03 | +0.373 | 2.9e-58 | [0.351, 0.395] | **LOSS** | 132824 |
| weather | T | India | day 1 | Atlas-Earth-10M v1 | 1.286 | 1.176 | +0.109 | 1.1e-06 | [0.0831, 0.134] | **LOSS** | 461728 |
| weather | T | India | day 1 | Atlas-Earth-10M v1 bc | 1.285 | 1.132 | +0.153 | 5.6e-12 | [0.127, 0.178] | **LOSS** | 460009 |
| weather | Td | India | day 1 | persistence | 1.416 | 1.58 | -0.165 | 0.0018 | [-0.227, -0.106] | **WIN** | 460543 |
| weather | Td | India | day 1 | climatology | 1.417 | 1.947 | -0.53 | 1.4e-11 | [-0.627, -0.432] | **WIN** | 457737 |
| weather | Td | India | day 1 | ifs | 1.351 | 1.798 | -0.447 | 1.3e-12 | [-0.582, -0.323] | **WIN** | 228940 |
| weather | Td | India | day 1 | ifs bc | 1.351 | 1.204 | +0.146 | 6.3e-07 | [0.1, 0.191] | **LOSS** | 228023 |
| weather | Td | India | day 1 | gfs | 1.42 | 4.3 | -2.88 | 7.3e-49 | [-3.26, -2.5] | **WIN** | 266998 |
| weather | Td | India | day 1 | gfs bc | 1.42 | 1.756 | -0.336 | 2.2e-06 | [-0.467, -0.208] | **WIN** | 266077 |
| weather | Td | India | day 1 | aifs | 1.433 | 1.415 | +0.0188 | 0.32 | [-0.0842, 0.106] | **TIE** | 121562 |
| weather | Td | India | day 1 | aifs bc | 1.434 | 1.083 | +0.351 | 1.7e-40 | [0.313, 0.388] | **LOSS** | 121100 |
| weather | Td | India | day 1 | Atlas-Earth-10M v1 | 1.417 | 1.22 | +0.197 | 1e-06 | [0.167, 0.227] | **LOSS** | 461172 |
| weather | Td | India | day 1 | Atlas-Earth-10M v1 bc | 1.417 | 1.179 | +0.238 | 1.3e-09 | [0.208, 0.27] | **LOSS** | 459453 |
| weather | WD | India | day 1 | persistence | 49.31 | 54.74 | -5.43 | 1.1e-07 | [-8.92, -1.63] | **WIN** | 364447 |
| weather | WD | India | day 1 | climatology | 49.47 | 66.91 | -17.4 | 3.3e-43 | [-19.9, -14.8] | **WIN** | 363147 |
| weather | WD | India | day 1 | ifs | 53.7 | 47.87 | +5.83 | 1.1e-27 | [4.71, 7] | **LOSS** | 149032 |
| weather | WD | India | day 1 | ifs bc | 53.58 | 57.92 | -4.34 | 1e-13 | [-5.56, -3.04] | **WIN** | 147566 |
| weather | WD | India | day 1 | gfs | 54.54 | 50.46 | +4.08 | 3.1e-11 | [2.79, 5.43] | **LOSS** | 188309 |
| weather | WD | India | day 1 | gfs bc | 54.45 | 59.06 | -4.61 | 3e-11 | [-5.88, -3.28] | **WIN** | 186881 |
| weather | WD | India | day 1 | aifs | 55.88 | 48.21 | +7.67 | 2.9e-34 | [6.28, 9.2] | **LOSS** | 79363 |
| weather | WD | India | day 1 | aifs bc | 55.75 | 58.41 | -2.66 | 0.00095 | [-4.04, -1.26] | **WIN** | 78545 |
| weather | WD | India | day 1 | Atlas-Earth-10M v1 | 49.47 | 52.87 | -3.4 | 6.9e-20 | [-4.36, -2.32] | **WIN** | 366150 |
| weather | WD | India | day 1 | Atlas-Earth-10M v1 bc | 49.4 | 53.59 | -4.2 | 2.4e-24 | [-5.41, -2.81] | **WIN** | 363937 |
| weather | WS | India | day 1 | persistence | 0.8121 | 1.289 | -0.477 | 0 | [-0.523, -0.429] | **WIN** | 410252 |
| weather | WS | India | day 1 | climatology | 0.8129 | 1.007 | -0.194 | 1.3e-78 | [-0.223, -0.164] | **WIN** | 408400 |
| weather | WS | India | day 1 | ifs | 0.7457 | 1.645 | -0.9 | 1.2e-52 | [-1.06, -0.753] | **WIN** | 172131 |
| weather | WS | India | day 1 | ifs bc | 0.7465 | 0.9433 | -0.197 | 3.2e-41 | [-0.234, -0.161] | **WIN** | 170718 |
| weather | WS | India | day 1 | gfs | 0.755 | 2.32 | -1.56 | 4.7e-56 | [-1.79, -1.35] | **WIN** | 217635 |
| weather | WS | India | day 1 | gfs bc | 0.7556 | 1.097 | -0.342 | 1.1e-47 | [-0.388, -0.297] | **WIN** | 216251 |
| weather | WS | India | day 1 | aifs | 0.7706 | 1.675 | -0.905 | 1.8e-46 | [-1.06, -0.758] | **WIN** | 91424 |
| weather | WS | India | day 1 | aifs bc | 0.7711 | 0.9296 | -0.158 | 8.3e-25 | [-0.196, -0.124] | **WIN** | 90619 |
| weather | WS | India | day 1 | Atlas-Earth-10M v1 | 0.8131 | 0.8598 | -0.0466 | 2.8e-38 | [-0.0548, -0.0381] | **WIN** | 411792 |
| weather | WS | India | day 1 | Atlas-Earth-10M v1 bc | 0.8137 | 0.8489 | -0.0352 | 1.5e-17 | [-0.0433, -0.0262] | **WIN** | 409610 |
| weather | SLP | India | day 1 | persistence | 1.286 | 1.508 | -0.222 | 5.8e-10 | [-0.261, -0.184] | **WIN** | 213585 |
| weather | SLP | India | day 1 | climatology | 1.939 | 2.106 | -0.167 | 0.71 | [-0.401, 0.0976] | **TIE** | 210439 |
| weather | SLP | India | day 1 | ifs | 1.923 | 0.8766 | +1.05 | 0.018 | [0.84, 1.27] | **TIE** | 185458 |
| weather | SLP | India | day 1 | ifs bc | 1.876 | 0.4592 | +1.42 | 0.0021 | [1.21, 1.66] | **LOSS** | 184629 |
| weather | SLP | India | day 1 | gfs | 1.955 | 0.9567 | +0.998 | 0.018 | [0.784, 1.24] | **TIE** | 214191 |
| weather | SLP | India | day 1 | gfs bc | 1.91 | 0.5346 | +1.38 | 0.0028 | [1.17, 1.61] | **LOSS** | 213368 |
| weather | SLP | India | day 1 | aifs | 1.961 | 0.8602 | +1.1 | 0.018 | [0.905, 1.32] | **TIE** | 97183 |
| weather | SLP | India | day 1 | aifs bc | 1.89 | 0.4278 | +1.46 | 0.0021 | [1.29, 1.66] | **LOSS** | 96760 |
| weather | SLP | India | day 1 | Atlas-Earth-10M v1 | 1.955 | 1.767 | +0.188 | 0.0087 | [0.16, 0.215] | **LOSS** | 214193 |
| weather | SLP | India | day 1 | Atlas-Earth-10M v1 bc | 1.91 | 2.233 | -0.323 | 0.27 | [-0.587, -0.0986] | **TIE** | 213368 |
| air | PM2.5 | India | day 1 | persistence | 14.21 | 18.8 | -4.59 | 3.8e-20 | [-5.01, -4.16] | **WIN** | 2827155 |
| air | PM2.5 | India | day 1 | climatology | 16.12 | 31.42 | -15.3 | 1.1e-36 | [-17, -13.7] | **WIN** | 1610123 |
| air | PM2.5 | India | day 1 | Atlas-Earth-10M v1 | 14.4 | 16.02 | -1.62 | 8.1e-14 | [-1.72, -1.53] | **WIN** | 2853117 |
| air | PM2.5 | India | day 1 | Atlas-Earth-10M v1 bc | 14.29 | 15.5 | -1.21 | 1.2e-10 | [-1.46, -1.01] | **WIN** | 2840604 |
| air | PM2.5 | India | day 1 | CAMS (day 1) | 14.4 | 27.01 | -12.6 | 5.8e-47 | [-13.7, -11.7] | **WIN** | 2853117 |
| air | PM2.5 | India | day 1 | CAMS (day 1) bc | 14.29 | 21.76 | -7.48 | 9.4e-61 | [-8.13, -6.85] | **WIN** | 2840604 |
| air | PM2.5 | India | days 2-3 | persistence | 18.26 | 22.76 | -4.51 | 4.4e-12 | [-5.06, -3.98] | **WIN** | 5563286 |
| air | PM2.5 | India | days 2-3 | climatology | 20.71 | 31.4 | -10.7 | 1.1e-21 | [-12.4, -9.17] | **WIN** | 3213955 |
| air | PM2.5 | India | days 2-3 | Atlas-Earth-10M v1 | 18.65 | 23.61 | -4.96 | 2e-28 | [-5.27, -4.65] | **WIN** | 5695709 |
| air | PM2.5 | India | days 2-3 | Atlas-Earth-10M v1 bc | 18.3 | 20.54 | -2.24 | 9.3e-32 | [-2.52, -2] | **WIN** | 5636172 |
| air | PM2.5 | rest of world | day 1 | persistence | 4.164 | 4.884 | -0.72 | 1.6e-59 | [-0.798, -0.648] | **WIN** | 3251747 |
| air | PM2.5 | rest of world | day 1 | climatology | 3.389 | 5.733 | -2.34 | 7.3e-82 | [-2.6, -2.12] | **WIN** | 1666490 |
| air | PM2.5 | rest of world | day 1 | Atlas-Earth-10M v1 | 4.178 | 4.501 | -0.323 | 1.7e-28 | [-0.376, -0.282] | **WIN** | 3260265 |
| air | PM2.5 | rest of world | day 1 | Atlas-Earth-10M v1 bc | 4.161 | 4.488 | -0.327 | 1e-08 | [-0.503, -0.218] | **WIN** | 3246218 |
| air | PM2.5 | rest of world | days 2-3 | persistence | 5.372 | 6.691 | -1.32 | 1.3e-46 | [-1.42, -1.23] | **WIN** | 6468973 |
| air | PM2.5 | rest of world | days 2-3 | climatology | 4.507 | 5.726 | -1.22 | 3.2e-23 | [-1.43, -1.03] | **WIN** | 3335613 |
| air | PM2.5 | rest of world | days 2-3 | Atlas-Earth-10M v1 | 5.413 | 6.376 | -0.963 | 5.7e-15 | [-1.12, -0.828] | **WIN** | 6512542 |
| air | PM2.5 | rest of world | days 2-3 | Atlas-Earth-10M v1 bc | 5.38 | 6.291 | -0.911 | 2.5e-14 | [-1.21, -0.714] | **WIN** | 6447668 |
| air | NO2 | India | day 1 | persistence | 9.989 | 13.76 | -3.77 | 2.1e-42 | [-4.15, -3.4] | **WIN** | 2827118 |
| air | NO2 | India | day 1 | climatology | 10.81 | 30.03 | -19.2 | 2e-290 | [-21, -17.5] | **WIN** | 1622094 |
| air | NO2 | India | day 1 | Atlas-Earth-10M v1 | 10.14 | 10.68 | -0.541 | 4e-87 | [-0.704, -0.419] | **WIN** | 2853720 |
| air | NO2 | India | day 1 | Atlas-Earth-10M v1 bc | 10.14 | 10.65 | -0.518 | 3e-15 | [-0.648, -0.406] | **WIN** | 2841109 |
| air | NO2 | India | day 1 | CAMS (day 1) | 10.14 | 29.42 | -19.3 | 2.6e-248 | [-20.7, -18] | **WIN** | 2853720 |
| air | NO2 | India | day 1 | CAMS (day 1) bc | 10.14 | 14.35 | -4.22 | 2.9e-147 | [-4.55, -3.92] | **WIN** | 2841109 |
| air | NO2 | India | days 2-3 | persistence | 12.3 | 15.84 | -3.55 | 1.2e-48 | [-3.92, -3.18] | **WIN** | 5562176 |
| air | NO2 | India | days 2-3 | climatology | 13.62 | 30.05 | -16.4 | 0 | [-18.1, -14.9] | **WIN** | 3238310 |
| air | NO2 | India | days 2-3 | Atlas-Earth-10M v1 | 12.63 | 14.28 | -1.65 | 4.8e-106 | [-1.93, -1.42] | **WIN** | 5697424 |
| air | NO2 | India | days 2-3 | Atlas-Earth-10M v1 bc | 12.6 | 13.72 | -1.12 | 1.4e-26 | [-1.28, -0.981] | **WIN** | 5637977 |
| air | NO2 | rest of world | day 1 | persistence | 5.87 | 8.06 | -2.19 | 1.7e-237 | [-2.33, -2.05] | **WIN** | 2734968 |
| air | NO2 | rest of world | day 1 | climatology | 5.577 | 7.664 | -2.09 | 9.4e-79 | [-2.49, -1.76] | **WIN** | 1435718 |
| air | NO2 | rest of world | day 1 | Atlas-Earth-10M v1 | 5.881 | 6.092 | -0.211 | 3.8e-33 | [-0.234, -0.189] | **WIN** | 2741677 |
| air | NO2 | rest of world | day 1 | Atlas-Earth-10M v1 bc | 5.873 | 6.08 | -0.206 | 1.6e-07 | [-0.227, -0.185] | **WIN** | 2728069 |
| air | NO2 | rest of world | days 2-3 | persistence | 6.841 | 9.625 | -2.78 | 6.2e-159 | [-2.96, -2.61] | **WIN** | 5435276 |
| air | NO2 | rest of world | days 2-3 | climatology | 6.535 | 7.662 | -1.13 | 1.1e-38 | [-1.5, -0.837] | **WIN** | 2870092 |
| air | NO2 | rest of world | days 2-3 | Atlas-Earth-10M v1 | 6.861 | 7.44 | -0.579 | 2.7e-15 | [-0.644, -0.519] | **WIN** | 5471144 |
| air | NO2 | rest of world | days 2-3 | Atlas-Earth-10M v1 bc | 6.841 | 7.247 | -0.406 | 3.3e-09 | [-0.442, -0.369] | **WIN** | 5412034 |
| air | O3 | India | day 1 | persistence | 8.076 | 14.11 | -6.04 | 8.3e-63 | [-6.56, -5.53] | **WIN** | 2731112 |
| air | O3 | India | day 1 | climatology | 7.935 | 20.7 | -12.8 | 1.3e-234 | [-13.8, -11.8] | **WIN** | 1519553 |
| air | O3 | India | day 1 | Atlas-Earth-10M v1 | 8.15 | 8.538 | -0.388 | 2e-73 | [-0.412, -0.362] | **WIN** | 2755756 |
| air | O3 | India | day 1 | Atlas-Earth-10M v1 bc | 8.144 | 8.268 | -0.124 | 0.0027 | [-0.194, -0.0391] | **WIN** | 2743564 |
| air | O3 | India | day 1 | CAMS (day 1) | 8.15 | 63.49 | -55.3 | 0 | [-57.1, -53.6] | **WIN** | 2755756 |
| air | O3 | India | day 1 | CAMS (day 1) bc | 8.144 | 18.62 | -10.5 | 1.2e-165 | [-10.9, -10.1] | **WIN** | 2743564 |
| air | O3 | India | days 2-3 | persistence | 9.691 | 15.15 | -5.46 | 1.4e-58 | [-5.93, -5] | **WIN** | 5375654 |
| air | O3 | India | days 2-3 | climatology | 9.592 | 20.72 | -11.1 | 3.5e-201 | [-12.2, -10.1] | **WIN** | 3033368 |
| air | O3 | India | days 2-3 | Atlas-Earth-10M v1 | 9.875 | 11.15 | -1.28 | 6.3e-82 | [-1.36, -1.2] | **WIN** | 5501348 |
| air | O3 | India | days 2-3 | Atlas-Earth-10M v1 bc | 9.869 | 10.43 | -0.563 | 1.1e-18 | [-0.655, -0.457] | **WIN** | 5443896 |
| air | O3 | rest of world | day 1 | persistence | 13.03 | 21.58 | -8.55 | 9.5e-137 | [-9.02, -8.1] | **WIN** | 2188712 |
| air | O3 | rest of world | day 1 | climatology | 12.14 | 17.09 | -4.95 | 4.3e-184 | [-5.18, -4.72] | **WIN** | 1411058 |
| air | O3 | rest of world | day 1 | Atlas-Earth-10M v1 | 13.06 | 13.78 | -0.724 | 1.4e-67 | [-0.79, -0.656] | **WIN** | 2194937 |
| air | O3 | rest of world | day 1 | Atlas-Earth-10M v1 bc | 13.06 | 13.29 | -0.232 | 1.5e-05 | [-0.28, -0.185] | **WIN** | 2184263 |
| air | O3 | rest of world | days 2-3 | persistence | 16.36 | 25.48 | -9.12 | 2.6e-214 | [-9.56, -8.7] | **WIN** | 4347852 |
| air | O3 | rest of world | days 2-3 | climatology | 15.39 | 17.09 | -1.7 | 2.9e-32 | [-1.88, -1.53] | **WIN** | 2817662 |
| air | O3 | rest of world | days 2-3 | Atlas-Earth-10M v1 | 16.39 | 18.61 | -2.22 | 4.4e-35 | [-2.47, -1.97] | **WIN** | 4381371 |
| air | O3 | rest of world | days 2-3 | Atlas-Earth-10M v1 bc | 16.4 | 16.81 | -0.414 | 1.6e-05 | [-0.482, -0.343] | **WIN** | 4334643 |
| ocean | WVHT | rest of world | day 1 | persistence | 0.1537 | 0.2757 | -0.122 | 3.6e-62 | [-0.134, -0.11] | **WIN** | 1121042 |
| ocean | WVHT | rest of world | day 1 | climatology | 0.1532 | 0.4565 | -0.303 | 2.5e-81 | [-0.327, -0.28] | **WIN** | 1075596 |
| ocean | WVHT | rest of world | day 1 | Atlas-Earth-10M v1 | 0.1539 | 0.2426 | -0.0888 | 8.7e-57 | [-0.098, -0.0798] | **WIN** | 1122162 |
| ocean | WVHT | rest of world | day 1 | Atlas-Earth-10M v1 bc | 0.1537 | 0.2507 | -0.097 | 2.3e-60 | [-0.107, -0.0872] | **WIN** | 1117144 |
| ocean | WVHT | rest of world | day 1 | GFS-Wave | 0.1564 | 0.2113 | -0.0549 | 1.5e-121 | [-0.067, -0.0435] | **WIN** | 348469 |
| ocean | WVHT | rest of world | day 1 | GFS-Wave bc | 0.1563 | 0.1708 | -0.0145 | 1.3e-16 | [-0.0184, -0.0109] | **WIN** | 347006 |
| ocean | WVHT | rest of world | day 1 | ECMWF WAM (day 1) | 0.1543 | 0.1787 | -0.0243 | 3.4e-05 | [-0.0389, -0.0113] | **WIN** | 1110336 |
| ocean | WVHT | rest of world | day 1 | ECMWF WAM (day 1) bc | 0.1542 | 0.1417 | +0.0125 | 9e-06 | [0.00749, 0.0175] | **LOSS** | 1105366 |
| ocean | WVHT | rest of world | days 2-3 | persistence | 0.1999 | 0.5127 | -0.313 | 4.3e-68 | [-0.341, -0.285] | **WIN** | 2224757 |
| ocean | WVHT | rest of world | days 2-3 | climatology | 0.1999 | 0.4563 | -0.256 | 1.5e-63 | [-0.279, -0.234] | **WIN** | 2150709 |
| ocean | WVHT | rest of world | days 2-3 | Atlas-Earth-10M v1 | 0.2011 | 0.4142 | -0.213 | 1.9e-66 | [-0.233, -0.193] | **WIN** | 2243337 |
| ocean | WVHT | rest of world | days 2-3 | Atlas-Earth-10M v1 bc | 0.2005 | 0.4316 | -0.231 | 1.3e-66 | [-0.253, -0.21] | **WIN** | 2218710 |
| ocean | WVHT | rest of world | days 2-3 | GFS-Wave | 0.2004 | 0.2314 | -0.031 | 2.8e-33 | [-0.0413, -0.0214] | **WIN** | 696581 |
| ocean | WVHT | rest of world | days 2-3 | GFS-Wave bc | 0.1997 | 0.2001 | -0.000339 | 0.75 | [-0.00336, 0.00243] | **TIE** | 689381 |
| ocean | DPD | rest of world | day 1 | persistence | 1.216 | 1.65 | -0.434 | 3.6e-243 | [-0.46, -0.408] | **WIN** | 1088807 |
| ocean | DPD | rest of world | day 1 | climatology | 1.22 | 2.023 | -0.803 | 1.4e-156 | [-0.85, -0.756] | **WIN** | 1045622 |
| ocean | DPD | rest of world | day 1 | Atlas-Earth-10M v1 | 1.217 | 1.391 | -0.174 | 1.1e-103 | [-0.189, -0.159] | **WIN** | 1090618 |
| ocean | DPD | rest of world | day 1 | Atlas-Earth-10M v1 bc | 1.216 | 1.458 | -0.242 | 7.5e-115 | [-0.26, -0.224] | **WIN** | 1085590 |
| ocean | DPD | rest of world | day 1 | GFS-Wave | 1.231 | 1.461 | -0.23 | 4.1e-83 | [-0.299, -0.177] | **WIN** | 344919 |
| ocean | DPD | rest of world | day 1 | GFS-Wave bc | 1.23 | 1.509 | -0.279 | 4.1e-83 | [-0.318, -0.243] | **WIN** | 343463 |
| ocean | DPD | rest of world | day 1 | ECMWF WAM (day 1) | 1.217 | 2.001 | -0.784 | 1.5e-207 | [-0.869, -0.7] | **WIN** | 1078792 |
| ocean | DPD | rest of world | day 1 | ECMWF WAM (day 1) bc | 1.217 | 1.546 | -0.329 | 3.1e-75 | [-0.363, -0.294] | **WIN** | 1073812 |
| ocean | DPD | rest of world | days 2-3 | persistence | 1.392 | 2.455 | -1.06 | 2.3e-275 | [-1.12, -1.01] | **WIN** | 2158924 |
| ocean | DPD | rest of world | days 2-3 | climatology | 1.401 | 2.02 | -0.62 | 5e-91 | [-0.662, -0.576] | **WIN** | 2090719 |
| ocean | DPD | rest of world | days 2-3 | Atlas-Earth-10M v1 | 1.399 | 1.906 | -0.507 | 1.1e-154 | [-0.541, -0.471] | **WIN** | 2180208 |
| ocean | DPD | rest of world | days 2-3 | Atlas-Earth-10M v1 bc | 1.398 | 1.978 | -0.58 | 2.6e-162 | [-0.616, -0.543] | **WIN** | 2155817 |
| ocean | DPD | rest of world | days 2-3 | GFS-Wave | 1.398 | 1.493 | -0.095 | 4.4e-24 | [-0.153, -0.0499] | **WIN** | 689520 |
| ocean | DPD | rest of world | days 2-3 | GFS-Wave bc | 1.398 | 1.562 | -0.164 | 2.2e-31 | [-0.194, -0.135] | **WIN** | 682368 |
| ocean | WTMP | rest of world | day 1 | persistence | 0.3339 | 0.4161 | -0.0822 | 4.3e-44 | [-0.0949, -0.0705] | **WIN** | 2275114 |
| ocean | WTMP | rest of world | day 1 | climatology | 0.3356 | 1.414 | -1.08 | 1.6e-83 | [-1.14, -1.02] | **WIN** | 2214165 |
| ocean | WTMP | rest of world | day 1 | Atlas-Earth-10M v1 | 0.3368 | 0.348 | -0.0111 | 3.3e-24 | [-0.0129, -0.00938] | **WIN** | 2277532 |
| ocean | WTMP | rest of world | day 1 | Atlas-Earth-10M v1 bc | 0.3357 | 0.3462 | -0.0105 | 2.3e-06 | [-0.013, -0.00806] | **WIN** | 2267852 |
| ocean | WTMP | rest of world | days 2-3 | persistence | 0.5688 | 0.6708 | -0.102 | 5.5e-46 | [-0.115, -0.0896] | **WIN** | 4515874 |
| ocean | WTMP | rest of world | days 2-3 | climatology | 0.5952 | 1.417 | -0.822 | 3.3e-40 | [-0.874, -0.772] | **WIN** | 4428549 |
| ocean | WTMP | rest of world | days 2-3 | Atlas-Earth-10M v1 | 0.5979 | 0.6339 | -0.036 | 2.9e-07 | [-0.0421, -0.0301] | **WIN** | 4554631 |
| ocean | WTMP | rest of world | days 2-3 | Atlas-Earth-10M v1 bc | 0.594 | 0.697 | -0.103 | 1.5e-05 | [-0.113, -0.0933] | **WIN** | 4506927 |
| sealevel | level | India | day 1 | persistence | 31.27 | 257.6 | -226 | 1.9e-154 | [-309, -172] | **WIN** | 21340 |
| sealevel | level | India | day 1 | climatology | 33.35 | 187.7 | -154 | 2.4e-192 | [-253, -108] | **WIN** | 21612 |
| sealevel | level | India | day 1 | Atlas-Earth-10M v1 | 33.36 | 34.35 | -0.991 | 1.3e-05 | [-2.07, -0.371] | **WIN** | 21636 |
| sealevel | level | India | day 1 | Atlas-Earth-10M v1 bc | 32.78 | 33.66 | -0.878 | 0.19 | [-2.71, 0.439] | **TIE** | 21507 |
| sealevel | level | India | day 1 | tide + surge persistence | 33.36 | 46.81 | -13.5 | 4.1e-22 | [-23.3, 1.53] | **TIE** | 21636 |
| sealevel | level | India | day 1 | tide + surge persistence bc | 32.78 | 40.52 | -7.74 | 1.1e-10 | [-15.6, 6.62] | **TIE** | 21507 |
| sealevel | level | India | day 1 | tide | 33.36 | 79.24 | -45.9 | 5.2e-69 | [-82.6, -24.8] | **WIN** | 21636 |
| sealevel | level | India | day 1 | tide bc | 32.78 | 46.46 | -13.7 | 3.3e-13 | [-21.9, 0.661] | **TIE** | 21507 |
| sealevel | level | India | days 2-3 | persistence | 47.03 | 262.3 | -215 | 2.1e-164 | [-294, -161] | **WIN** | 42223 |
| sealevel | level | India | days 2-3 | climatology | 50.34 | 187.3 | -137 | 1.8e-157 | [-228, -91.8] | **WIN** | 42956 |
| sealevel | level | India | days 2-3 | Atlas-Earth-10M v1 | 50.34 | 51.56 | -1.22 | 0.00074 | [-2.11, -0.678] | **WIN** | 43004 |
| sealevel | level | India | days 2-3 | Atlas-Earth-10M v1 bc | 49.66 | 50.95 | -1.29 | 0.32 | [-2.17, -0.394] | **TIE** | 42489 |
| sealevel | level | India | days 2-3 | tide + surge persistence | 50.34 | 53.94 | -3.6 | 0.02 | [-13.9, 18.7] | **TIE** | 43004 |
| sealevel | level | India | days 2-3 | tide + surge persistence bc | 49.66 | 49.89 | -0.231 | 1 | [-9.22, 20.9] | **TIE** | 42489 |
| sealevel | level | India | days 2-3 | tide | 50.34 | 79.27 | -28.9 | 5.4e-24 | [-62.4, -7.9] | **WIN** | 43004 |
| sealevel | level | India | days 2-3 | tide bc | 49.66 | 48.75 | +0.91 | 1 | [-9.26, 18.8] | **TIE** | 42489 |
| sealevel | level | rest of world | day 1 | persistence | 43.88 | 473.3 | -429 | 0 | [-479, -384] | **WIN** | 1312345 |
| sealevel | level | rest of world | day 1 | climatology | 44.64 | 331.4 | -287 | 0 | [-321, -256] | **WIN** | 1297579 |
| sealevel | level | rest of world | day 1 | Atlas-Earth-10M v1 | 44.36 | 45.12 | -0.764 | 3.6e-75 | [-0.919, -0.636] | **WIN** | 1314797 |
| sealevel | level | rest of world | day 1 | Atlas-Earth-10M v1 bc | 44.25 | 44.93 | -0.675 | 0.0055 | [-1.16, -0.282] | **WIN** | 1309927 |
| sealevel | level | rest of world | day 1 | tide + surge persistence | 44.48 | 70.59 | -26.1 | 2.8e-66 | [-29.6, -22.9] | **WIN** | 1307655 |
| sealevel | level | rest of world | day 1 | tide + surge persistence bc | 44.37 | 63.68 | -19.3 | 9.6e-61 | [-22, -16.8] | **WIN** | 1302809 |
| sealevel | level | rest of world | day 1 | tide | 44.48 | 103.9 | -59.4 | 9e-213 | [-64.7, -54.3] | **WIN** | 1307655 |
| sealevel | level | rest of world | day 1 | tide bc | 44.37 | 73.31 | -28.9 | 0 | [-31.6, -26.3] | **WIN** | 1302809 |
| sealevel | level | rest of world | days 2-3 | persistence | 70.09 | 479.1 | -409 | 0 | [-458, -364] | **WIN** | 2606842 |
| sealevel | level | rest of world | days 2-3 | climatology | 71.35 | 331.1 | -260 | 0 | [-292, -230] | **WIN** | 2582418 |
| sealevel | level | rest of world | days 2-3 | Atlas-Earth-10M v1 | 70.89 | 72.49 | -1.59 | 6.7e-42 | [-1.89, -1.33] | **WIN** | 2616285 |
| sealevel | level | rest of world | days 2-3 | Atlas-Earth-10M v1 bc | 70.7 | 72.78 | -2.08 | 0.00025 | [-2.75, -1.45] | **WIN** | 2592524 |
| sealevel | level | rest of world | days 2-3 | tide + surge persistence | 71.06 | 88.24 | -17.2 | 1.9e-49 | [-19.9, -14.5] | **WIN** | 2602073 |
| sealevel | level | rest of world | days 2-3 | tide + surge persistence bc | 70.86 | 84.99 | -14.1 | 1.6e-31 | [-16.5, -11.7] | **WIN** | 2578432 |
| sealevel | level | rest of world | days 2-3 | tide | 71.06 | 103.9 | -32.9 | 3.3e-84 | [-38.4, -27.6] | **WIN** | 2602073 |
| sealevel | level | rest of world | days 2-3 | tide bc | 70.86 | 76.22 | -5.36 | 1.1e-09 | [-7.38, -3.03] | **WIN** | 2578432 |
| sunlight (3-h mean) | SOLARAD | USA | day 1 | GFS DSWRF | 31.94 | 65.31 | -33.4 | 7.6e-150 | [-35, -31.8] | **WIN** | 355272 |
| sunlight (3-h mean) | SOLARAD | USA | day 1 | GFS DSWRF bc | 31.97 | 38.25 | -6.27 | 1.1e-84 | [-6.78, -5.77] | **WIN** | 354126 |
| sunlight (3-h mean) | SOLARAD | USA | day 1 | persistence | 31.93 | 183.5 | -152 | 1.1e-84 | [-158, -145] | **WIN** | 355235 |
| sunlight (3-h mean) | SOLARAD | USA | days 2-3 | GFS DSWRF | 35.18 | 68.01 | -32.8 | 2.9e-151 | [-34.5, -31.2] | **WIN** | 710599 |
| sunlight (3-h mean) | SOLARAD | USA | days 2-3 | GFS DSWRF bc | 35.28 | 42.96 | -7.68 | 9.2e-106 | [-8.22, -7.11] | **WIN** | 704875 |
| sunlight (3-h mean) | SOLARAD | USA | days 2-3 | persistence | 35.17 | 185.6 | -150 | 3e-83 | [-157, -144] | **WIN** | 710280 |
| uscrn | SOLARAD | USA | day 1 | persistence | 36.19 | 186.1 | -150 | 1.2e-82 | [-157, -143] | **WIN** | 1064806 |
| uscrn | SOLARAD | USA | day 1 | climatology | 36.23 | 55.44 | -19.2 | 1e-99 | [-20.3, -18.2] | **WIN** | 1058965 |
| uscrn | SOLARAD | USA | day 1 | Atlas-Earth-10M v1 | 36.2 | 48.8 | -12.6 | 6.4e-82 | [-13.4, -11.8] | **WIN** | 1064903 |
| uscrn | SOLARAD | USA | day 1 | Atlas-Earth-10M v1 bc | 36.24 | 49.15 | -12.9 | 5.5e-110 | [-13.9, -12] | **WIN** | 1061468 |
| uscrn | SOLARAD | USA | days 2-3 | persistence | 39.34 | 188.4 | -149 | 6.1e-81 | [-156, -142] | **WIN** | 2129037 |
| uscrn | SOLARAD | USA | days 2-3 | climatology | 39.38 | 55.42 | -16 | 4.3e-88 | [-17, -15.1] | **WIN** | 2118228 |
| uscrn | SOLARAD | USA | days 2-3 | Atlas-Earth-10M v1 | 39.35 | 53.67 | -14.3 | 2e-80 | [-15.1, -13.6] | **WIN** | 2129960 |
| uscrn | SOLARAD | USA | days 2-3 | Atlas-Earth-10M v1 bc | 39.47 | 55.36 | -15.9 | 1.5e-128 | [-16.9, -14.9] | **WIN** | 2112792 |
| uscrn | SM5 | USA | day 1 | persistence | 0.006629 | 0.008152 | -0.00152 | 1.2e-113 | [-0.00177, -0.00129] | **WIN** | 845524 |
| uscrn | SM5 | USA | day 1 | climatology | 0.006444 | 0.05395 | -0.0475 | 0 | [-0.0525, -0.0428] | **WIN** | 745049 |
| uscrn | SM5 | USA | day 1 | Atlas-Earth-10M v1 | 0.006713 | 0.007035 | -0.000323 | 1.2e-53 | [-0.000422, -0.000232] | **WIN** | 846373 |
| uscrn | SM5 | USA | day 1 | Atlas-Earth-10M v1 bc | 0.006675 | 0.008012 | -0.00134 | 2.1e-164 | [-0.00154, -0.00114] | **WIN** | 842819 |
| uscrn | SM5 | USA | day 1 | GFS soil | 0.01017 | 0.07359 | -0.0634 | 0 | [-0.0701, -0.0572] | **WIN** | 35555 |
| uscrn | SM5 | USA | day 1 | GFS soil bc | 0.01008 | 0.02811 | -0.018 | 0 | [-0.0192, -0.0169] | **WIN** | 35408 |
| uscrn | SM5 | USA | days 2-3 | persistence | 0.01497 | 0.01983 | -0.00486 | 1.2e-96 | [-0.00534, -0.00438] | **WIN** | 1686450 |
| uscrn | SM5 | USA | days 2-3 | climatology | 0.01462 | 0.05393 | -0.0393 | 7.9e-231 | [-0.0438, -0.0351] | **WIN** | 1491115 |
| uscrn | SM5 | USA | days 2-3 | Atlas-Earth-10M v1 | 0.01526 | 0.01692 | -0.00166 | 7.1e-33 | [-0.00189, -0.00143] | **WIN** | 1693778 |
| uscrn | SM5 | USA | days 2-3 | Atlas-Earth-10M v1 bc | 0.01513 | 0.01964 | -0.00451 | 1.1e-178 | [-0.00502, -0.00403] | **WIN** | 1677204 |
| uscrn | SM5 | USA | days 2-3 | GFS soil | 0.01775 | 0.07404 | -0.0563 | 0 | [-0.0629, -0.0501] | **WIN** | 71156 |
| uscrn | SM5 | USA | days 2-3 | GFS soil bc | 0.01758 | 0.03047 | -0.0129 | 1.3e-232 | [-0.014, -0.0118] | **WIN** | 70448 |
| uscrn | SM10 | USA | day 1 | persistence | 0.004973 | 0.005875 | -0.000901 | 4.5e-89 | [-0.00105, -0.000758] | **WIN** | 846956 |
| uscrn | SM10 | USA | day 1 | climatology | 0.004795 | 0.04862 | -0.0438 | 0 | [-0.0479, -0.0399] | **WIN** | 746061 |
| uscrn | SM10 | USA | day 1 | Atlas-Earth-10M v1 | 0.005038 | 0.005307 | -0.000269 | 2.2e-53 | [-0.000349, -0.000195] | **WIN** | 847641 |
| uscrn | SM10 | USA | day 1 | Atlas-Earth-10M v1 bc | 0.004997 | 0.006039 | -0.00104 | 1.5e-97 | [-0.00119, -0.000894] | **WIN** | 844141 |
| uscrn | SM10 | USA | day 1 | GFS soil | 0.007804 | 0.07297 | -0.0652 | 0 | [-0.0721, -0.0586] | **WIN** | 35462 |
| uscrn | SM10 | USA | day 1 | GFS soil bc | 0.007702 | 0.02765 | -0.02 | 0 | [-0.0211, -0.0188] | **WIN** | 35318 |
| uscrn | SM10 | USA | days 2-3 | persistence | 0.01155 | 0.01461 | -0.00305 | 9.1e-77 | [-0.00343, -0.00267] | **WIN** | 1689751 |
| uscrn | SM10 | USA | days 2-3 | climatology | 0.01129 | 0.04864 | -0.0374 | 2.5e-318 | [-0.041, -0.0338] | **WIN** | 1492795 |
| uscrn | SM10 | USA | days 2-3 | Atlas-Earth-10M v1 | 0.0118 | 0.01275 | -0.000955 | 1.5e-24 | [-0.00114, -0.000778] | **WIN** | 1695946 |
| uscrn | SM10 | USA | days 2-3 | Atlas-Earth-10M v1 bc | 0.01164 | 0.01501 | -0.00337 | 1.4e-111 | [-0.00377, -0.00297] | **WIN** | 1678974 |
| uscrn | SM10 | USA | days 2-3 | GFS soil | 0.01382 | 0.07339 | -0.0596 | 0 | [-0.0663, -0.0532] | **WIN** | 70953 |
| uscrn | SM10 | USA | days 2-3 | GFS soil bc | 0.01363 | 0.02991 | -0.0163 | 0 | [-0.0174, -0.0152] | **WIN** | 70253 |
| uscrn | ST5 | USA | day 1 | persistence | 0.6411 | 2.47 | -1.83 | 1.1e-92 | [-2.11, -1.57] | **WIN** | 926152 |
| uscrn | ST5 | USA | day 1 | climatology | 0.6417 | 2.444 | -1.8 | 8.8e-68 | [-1.9, -1.71] | **WIN** | 825064 |
| uscrn | ST5 | USA | day 1 | Atlas-Earth-10M v1 | 0.6425 | 0.7944 | -0.152 | 2.4e-126 | [-0.178, -0.129] | **WIN** | 926354 |
| uscrn | ST5 | USA | day 1 | Atlas-Earth-10M v1 bc | 0.642 | 0.687 | -0.045 | 3.6e-09 | [-0.0589, -0.031] | **WIN** | 923092 |
| uscrn | ST5 | USA | day 1 | GFS soil | 0.7815 | 2.864 | -2.08 | 3.2e-197 | [-2.31, -1.88] | **WIN** | 38671 |
| uscrn | ST5 | USA | day 1 | GFS soil bc | 0.7801 | 1.684 | -0.904 | 4.7e-40 | [-1, -0.81] | **WIN** | 38535 |
| uscrn | ST5 | USA | days 2-3 | persistence | 0.9714 | 2.821 | -1.85 | 1.7e-141 | [-2.11, -1.6] | **WIN** | 1850302 |
| uscrn | ST5 | USA | days 2-3 | climatology | 0.9687 | 2.444 | -1.48 | 2.1e-45 | [-1.56, -1.39] | **WIN** | 1649626 |
| uscrn | ST5 | USA | days 2-3 | Atlas-Earth-10M v1 | 0.9768 | 1.41 | -0.434 | 2e-60 | [-0.467, -0.402] | **WIN** | 1852273 |
| uscrn | ST5 | USA | days 2-3 | Atlas-Earth-10M v1 bc | 0.9749 | 1.363 | -0.388 | 4.6e-36 | [-0.419, -0.358] | **WIN** | 1836121 |
| uscrn | ST5 | USA | days 2-3 | GFS soil | 1.038 | 2.921 | -1.88 | 1.2e-174 | [-2.1, -1.69] | **WIN** | 77327 |
| uscrn | ST5 | USA | days 2-3 | GFS soil bc | 1.036 | 1.816 | -0.779 | 1.1e-28 | [-0.882, -0.678] | **WIN** | 76654 |
| uscrn | ST10 | USA | day 1 | persistence | 0.468 | 1.564 | -1.1 | 4.8e-102 | [-1.29, -0.92] | **WIN** | 918843 |
| uscrn | ST10 | USA | day 1 | climatology | 0.4684 | 2.19 | -1.72 | 1.8e-61 | [-1.83, -1.62] | **WIN** | 817814 |
| uscrn | ST10 | USA | day 1 | Atlas-Earth-10M v1 | 0.4696 | 0.6066 | -0.137 | 1.3e-98 | [-0.165, -0.113] | **WIN** | 919075 |
| uscrn | ST10 | USA | day 1 | Atlas-Earth-10M v1 bc | 0.4691 | 0.4579 | +0.0112 | 0.069 | [-0.00819, 0.0325] | **TIE** | 915838 |
| uscrn | ST10 | USA | days 2-3 | persistence | 0.7551 | 1.907 | -1.15 | 2e-173 | [-1.33, -0.99] | **WIN** | 1835717 |
| uscrn | ST10 | USA | days 2-3 | climatology | 0.7502 | 2.191 | -1.44 | 2.8e-43 | [-1.54, -1.35] | **WIN** | 1635099 |
| uscrn | ST10 | USA | days 2-3 | Atlas-Earth-10M v1 | 0.7605 | 1.106 | -0.345 | 3.2e-66 | [-0.374, -0.317] | **WIN** | 1837686 |
| uscrn | ST10 | USA | days 2-3 | Atlas-Earth-10M v1 bc | 0.7588 | 1.031 | -0.272 | 4.3e-26 | [-0.301, -0.242] | **WIN** | 1821715 |
| rivers | Q | USA | days 1-3 | persistence | 6.421 | 7.821 | -1.4 | 7.5e-38 | [-1.58, -1.24] | **WIN** | 7787986 |
| rivers | Q | USA | days 1-3 | climatology | 6.428 | 27.53 | -21.1 | 1.3e-63 | [-24.9, -17.8] | **WIN** | 7777371 |
| rivers | Q | USA | days 1-3 | Atlas-Earth-10M v1 | 6.421 | 6.452 | -0.0316 | 8.1e-06 | [-0.0456, -0.0195] | **WIN** | 7789863 |
| rivers | Q | USA | days 1-3 | Atlas-Earth-10M v1 bc | 6.431 | 7.578 | -1.15 | 2e-42 | [-1.24, -1.06] | **WIN** | 7739753 |
| rivers | Q | USA | days 4-10 | persistence | 12.44 | 15.26 | -2.82 | 4.3e-22 | [-3.17, -2.5] | **WIN** | 18147436 |
| rivers | Q | USA | days 4-10 | climatology | 12.45 | 27.29 | -14.8 | 3.5e-36 | [-17.6, -12.5] | **WIN** | 18134393 |
| rivers | Q | USA | days 4-10 | Atlas-Earth-10M v1 | 12.44 | 12.51 | -0.0706 | 0.009 | [-0.0976, -0.048] | **WIN** | 18162284 |
| rivers | Q | USA | days 4-10 | Atlas-Earth-10M v1 bc | 12.5 | 15.63 | -3.12 | 1.3e-31 | [-3.49, -2.8] | **WIN** | 17754472 |

Totals: WIN 239, TIE 20, LOSS 29, n/a 0 of 288.

## Not tested

- weather: Atlas-WX Stage 2 2026 forecasts not made before this scoring run
- weather: FGN2, FourCastNet v2, Aurora 1.0 (2026 forecasts not obtained)
- sea level: STOFS not fetched in v1
- rivers: National Water Model not fetched in v1
- rivers: GloFAS (only a reanalysis archive reachable)
- slow: not tested in v2 (PREREG_EARTH_V2 §2: 11 months too short for monthly indices)
