# Atlas-Earth-10M — 2025 test (single scoring run)

MAE of Atlas-Earth-10M (median) and of each opponent on the same site-hours; WIN / TIE / LOSS per atlas/PREREG_EARTH.md §5 (Holm within each family). Every family is listed.

| element | variable | region | lead | opponent | MAE Atlas | MAE opp. | diff | Holm p | 95% CI | verdict | pairs |
|---|---|---|---|---|---:|---:|---:|---:|---|---|---:|
| weather | T | rest of world | day 1 | persistence | 1.534 | 3.702 | -2.17 | 7.5e-223 | [-2.19, -2.14] | **WIN** | 63953518 |
| weather | T | rest of world | day 1 | climatology | 1.539 | 3.233 | -1.69 | 8e-119 | [-1.71, -1.68] | **WIN** | 63185758 |
| weather | T | rest of world | day 1 | ifs | 1.595 | 1.623 | -0.0283 | 0.081 | [-0.0482, -0.00913] | **TIE** | 22660990 |
| weather | T | rest of world | day 1 | ifs bc | 1.595 | 1.205 | +0.389 | 2.2e-235 | [0.383, 0.396] | **LOSS** | 22588876 |
| weather | T | rest of world | day 1 | gfs | 1.595 | 1.897 | -0.302 | 7.8e-89 | [-0.322, -0.284] | **WIN** | 22660990 |
| weather | T | rest of world | day 1 | gfs bc | 1.595 | 1.383 | +0.211 | 4.4e-86 | [0.206, 0.217] | **LOSS** | 22588876 |
| weather | T | rest of world | day 1 | aifs | 1.676 | 1.472 | +0.205 | 1.2e-20 | [0.184, 0.224] | **LOSS** | 11372003 |
| weather | T | rest of world | day 1 | aifs bc | 1.676 | 1.096 | +0.58 | 9.8e-305 | [0.573, 0.588] | **LOSS** | 11335819 |
| weather | Td | rest of world | day 1 | persistence | 1.601 | 2.231 | -0.631 | 2.9e-258 | [-0.637, -0.624] | **WIN** | 60006083 |
| weather | Td | rest of world | day 1 | climatology | 1.603 | 3.6 | -2 | 2.2e-114 | [-2.01, -1.98] | **WIN** | 59324003 |
| weather | Td | rest of world | day 1 | ifs | 1.673 | 1.573 | +0.1 | 4.4e-09 | [0.0812, 0.119] | **LOSS** | 21415407 |
| weather | Td | rest of world | day 1 | ifs bc | 1.673 | 1.259 | +0.414 | 1.5e-142 | [0.406, 0.421] | **LOSS** | 21346522 |
| weather | Td | rest of world | day 1 | gfs | 1.673 | 2.081 | -0.408 | 3.8e-34 | [-0.43, -0.386] | **WIN** | 21422849 |
| weather | Td | rest of world | day 1 | gfs bc | 1.673 | 1.498 | +0.175 | 1.9e-40 | [0.167, 0.183] | **LOSS** | 21353964 |
| weather | Td | rest of world | day 1 | aifs | 1.77 | 1.469 | +0.3 | 8.1e-26 | [0.281, 0.319] | **LOSS** | 10751804 |
| weather | Td | rest of world | day 1 | aifs bc | 1.769 | 1.16 | +0.609 | 5.6e-145 | [0.601, 0.616] | **LOSS** | 10717247 |
| weather | WD | rest of world | day 1 | persistence | 50.12 | 55.96 | -5.84 | 2.8e-122 | [-6.02, -5.66] | **WIN** | 50734560 |
| weather | WD | rest of world | day 1 | climatology | 50.11 | 75.3 | -25.2 | 0 | [-25.5, -24.9] | **WIN** | 50084311 |
| weather | WD | rest of world | day 1 | ifs | 51.9 | 35.55 | +16.3 | 0 | [16.1, 16.6] | **LOSS** | 18021411 |
| weather | WD | rest of world | day 1 | ifs bc | 51.9 | 41.22 | +10.7 | 4.6e-238 | [10.4, 11] | **LOSS** | 17953627 |
| weather | WD | rest of world | day 1 | gfs | 51.9 | 37.47 | +14.4 | 0 | [14.1, 14.7] | **LOSS** | 18021411 |
| weather | WD | rest of world | day 1 | gfs bc | 51.9 | 43.28 | +8.62 | 7.9e-153 | [8.36, 8.89] | **LOSS** | 17953627 |
| weather | WD | rest of world | day 1 | aifs | 53.87 | 36.22 | +17.7 | 0 | [17.3, 18] | **LOSS** | 9023754 |
| weather | WD | rest of world | day 1 | aifs bc | 53.87 | 42 | +11.9 | 1.3e-256 | [11.6, 12.2] | **LOSS** | 8989708 |
| weather | WS | rest of world | day 1 | persistence | 1.281 | 1.794 | -0.513 | 0 | [-0.519, -0.508] | **WIN** | 59494500 |
| weather | WS | rest of world | day 1 | climatology | 1.287 | 1.57 | -0.283 | 2.5e-176 | [-0.288, -0.278] | **WIN** | 58698609 |
| weather | WS | rest of world | day 1 | ifs | 1.28 | 1.439 | -0.158 | 1.4e-65 | [-0.171, -0.146] | **WIN** | 21193845 |
| weather | WS | rest of world | day 1 | ifs bc | 1.28 | 1.132 | +0.148 | 2e-57 | [0.141, 0.154] | **LOSS** | 21126694 |
| weather | WS | rest of world | day 1 | gfs | 1.28 | 1.531 | -0.25 | 5.2e-155 | [-0.264, -0.237] | **WIN** | 21193845 |
| weather | WS | rest of world | day 1 | gfs bc | 1.28 | 1.203 | +0.0774 | 4.2e-19 | [0.0707, 0.0841] | **LOSS** | 21126694 |
| weather | WS | rest of world | day 1 | aifs | 1.31 | 1.462 | -0.152 | 2.2e-58 | [-0.165, -0.139] | **WIN** | 10632331 |
| weather | WS | rest of world | day 1 | aifs bc | 1.309 | 1.117 | +0.193 | 7.6e-98 | [0.186, 0.199] | **LOSS** | 10598640 |
| weather | SLP | rest of world | day 1 | persistence | 2.086 | 2.744 | -0.659 | 6.2e-150 | [-0.668, -0.649] | **WIN** | 32291156 |
| weather | SLP | rest of world | day 1 | climatology | 2.387 | 5.236 | -2.85 | 1.8e-53 | [-2.91, -2.79] | **WIN** | 31371877 |
| weather | SLP | rest of world | day 1 | ifs | 2.465 | 0.9179 | +1.55 | 5e-23 | [1.51, 1.59] | **LOSS** | 12875815 |
| weather | SLP | rest of world | day 1 | ifs bc | 2.422 | 0.576 | +1.85 | 8.7e-32 | [1.82, 1.88] | **LOSS** | 12832844 |
| weather | SLP | rest of world | day 1 | gfs | 2.465 | 0.9878 | +1.48 | 1.8e-21 | [1.44, 1.52] | **LOSS** | 12875815 |
| weather | SLP | rest of world | day 1 | gfs bc | 2.422 | 0.6535 | +1.77 | 1.5e-29 | [1.74, 1.8] | **LOSS** | 12832844 |
| weather | SLP | rest of world | day 1 | aifs | 2.663 | 0.9243 | +1.74 | 8.1e-27 | [1.69, 1.78] | **LOSS** | 6436800 |
| weather | SLP | rest of world | day 1 | aifs bc | 2.615 | 0.5673 | +2.05 | 7.5e-37 | [2.02, 2.08] | **LOSS** | 6415151 |
| weather | T | India | day 1 | persistence | 1.111 | 3.949 | -2.84 | 6.3e-55 | [-3.02, -2.67] | **WIN** | 502886 |
| weather | T | India | day 1 | climatology | 1.111 | 1.72 | -0.61 | 1.5e-47 | [-0.672, -0.548] | **WIN** | 500685 |
| weather | T | India | day 1 | ifs | 1.087 | 1.442 | -0.355 | 2.8e-70 | [-0.425, -0.29] | **WIN** | 303358 |
| weather | T | India | day 1 | ifs bc | 1.087 | 0.9655 | +0.121 | 6.7e-39 | [0.107, 0.135] | **LOSS** | 302441 |
| weather | T | India | day 1 | gfs | 1.087 | 1.749 | -0.663 | 1.3e-91 | [-0.742, -0.587] | **WIN** | 303358 |
| weather | T | India | day 1 | gfs bc | 1.087 | 1.13 | -0.0435 | 0.0038 | [-0.0609, -0.0259] | **WIN** | 302441 |
| weather | T | India | day 1 | aifs | 1.124 | 1.185 | -0.0609 | 0.0051 | [-0.126, -0.00154] | **WIN** | 150253 |
| weather | T | India | day 1 | aifs bc | 1.124 | 0.8653 | +0.258 | 4.4e-145 | [0.242, 0.275] | **LOSS** | 149791 |
| weather | Td | India | day 1 | persistence | 1.207 | 1.575 | -0.368 | 6.6e-55 | [-0.4, -0.338] | **WIN** | 503928 |
| weather | Td | India | day 1 | climatology | 1.207 | 2.088 | -0.881 | 3e-34 | [-0.978, -0.787] | **WIN** | 501717 |
| weather | Td | India | day 1 | ifs | 1.185 | 1.97 | -0.785 | 1.3e-43 | [-0.93, -0.651] | **WIN** | 304329 |
| weather | Td | India | day 1 | ifs bc | 1.185 | 1.243 | -0.0581 | 0.021 | [-0.0975, -0.0208] | **TIE** | 303412 |
| weather | Td | India | day 1 | gfs | 1.185 | 4.608 | -3.42 | 1.2e-47 | [-3.83, -3.01] | **WIN** | 304440 |
| weather | Td | India | day 1 | gfs bc | 1.185 | 1.797 | -0.612 | 2.8e-31 | [-0.715, -0.51] | **WIN** | 303523 |
| weather | Td | India | day 1 | aifs | 1.225 | 1.392 | -0.167 | 1.8e-26 | [-0.262, -0.084] | **WIN** | 151356 |
| weather | Td | India | day 1 | aifs bc | 1.225 | 1.095 | +0.13 | 9.8e-14 | [0.101, 0.156] | **LOSS** | 150894 |
| weather | WD | India | day 1 | persistence | 45.36 | 51.38 | -6.01 | 2.3e-18 | [-8.71, -3.12] | **WIN** | 365007 |
| weather | WD | India | day 1 | climatology | 45.38 | 61.38 | -16 | 5.5e-47 | [-17.9, -14.2] | **WIN** | 364199 |
| weather | WD | India | day 1 | ifs | 45.67 | 37.34 | +8.33 | 7.7e-25 | [6.74, 9.91] | **LOSS** | 198156 |
| weather | WD | India | day 1 | ifs bc | 45.59 | 45.01 | +0.58 | 0.41 | [-0.737, 1.88] | **TIE** | 197044 |
| weather | WD | India | day 1 | gfs | 45.67 | 39.66 | +6.01 | 6.6e-13 | [4.44, 7.57] | **LOSS** | 198156 |
| weather | WD | India | day 1 | gfs bc | 45.59 | 46.75 | -1.16 | 0.098 | [-2.33, -0.00385] | **TIE** | 197044 |
| weather | WD | India | day 1 | aifs | 46.34 | 35.88 | +10.5 | 2.8e-43 | [8.72, 12.3] | **LOSS** | 99004 |
| weather | WD | India | day 1 | aifs bc | 46.27 | 43.64 | +2.63 | 0.0017 | [1.22, 4.06] | **LOSS** | 98446 |
| weather | WS | India | day 1 | persistence | 0.7934 | 1.176 | -0.382 | 0 | [-0.432, -0.333] | **WIN** | 504271 |
| weather | WS | India | day 1 | climatology | 0.7928 | 0.9178 | -0.125 | 1.1e-58 | [-0.151, -0.0992] | **WIN** | 502058 |
| weather | WS | India | day 1 | ifs | 0.6863 | 1.757 | -1.07 | 1e-300 | [-1.23, -0.913] | **WIN** | 304694 |
| weather | WS | India | day 1 | ifs bc | 0.6866 | 0.9065 | -0.22 | 5.8e-160 | [-0.269, -0.171] | **WIN** | 303777 |
| weather | WS | India | day 1 | gfs | 0.6863 | 2.46 | -1.77 | 2e-271 | [-1.98, -1.57] | **WIN** | 304694 |
| weather | WS | India | day 1 | gfs bc | 0.6866 | 1.049 | -0.362 | 1e-115 | [-0.415, -0.31] | **WIN** | 303777 |
| weather | WS | India | day 1 | aifs | 0.6916 | 1.786 | -1.09 | 0 | [-1.26, -0.93] | **WIN** | 151502 |
| weather | WS | India | day 1 | aifs bc | 0.6919 | 0.8664 | -0.175 | 2.1e-108 | [-0.224, -0.126] | **WIN** | 151040 |
| weather | SLP | India | day 1 | persistence | 1.052 | 1.475 | -0.422 | 5.3e-233 | [-0.44, -0.405] | **WIN** | 256908 |
| weather | SLP | India | day 1 | climatology | 1.232 | 1.796 | -0.564 | 0.4 | [-0.643, -0.481] | **TIE** | 252725 |
| weather | SLP | India | day 1 | ifs | 1.253 | 0.856 | +0.397 | 0.4 | [0.267, 0.514] | **TIE** | 257192 |
| weather | SLP | India | day 1 | ifs bc | 1.244 | 0.454 | +0.79 | 0.049 | [0.728, 0.858] | **TIE** | 256446 |
| weather | SLP | India | day 1 | gfs | 1.253 | 0.9478 | +0.305 | 0.4 | [0.198, 0.406] | **TIE** | 257192 |
| weather | SLP | India | day 1 | gfs bc | 1.244 | 0.5276 | +0.716 | 0.072 | [0.655, 0.784] | **TIE** | 256446 |
| weather | SLP | India | day 1 | aifs | 1.29 | 0.872 | +0.418 | 0.4 | [0.279, 0.544] | **TIE** | 128154 |
| weather | SLP | India | day 1 | aifs bc | 1.287 | 0.4352 | +0.852 | 0.034 | [0.789, 0.922] | **TIE** | 127779 |
| air | PM2.5 | India | day 1 | persistence | 18.66 | 22.69 | -4.03 | 2.9e-20 | [-4.61, -3.48] | **WIN** | 3055626 |
| air | PM2.5 | India | day 1 | climatology | 20.3 | 33.96 | -13.7 | 2.8e-25 | [-15.4, -12.1] | **WIN** | 1688288 |
| air | PM2.5 | India | day 1 | CAMS (day 1) | 18.84 | 29.81 | -11 | 1e-40 | [-12, -10] | **WIN** | 3075541 |
| air | PM2.5 | India | day 1 | CAMS (day 1) bc | 18.79 | 25.56 | -6.77 | 4e-47 | [-7.68, -5.92] | **WIN** | 3063464 |
| air | PM2.5 | India | days 2-3 | persistence | 26.86 | 27.81 | -0.954 | 0.0017 | [-1.84, -0.0784] | **WIN** | 6074078 |
| air | PM2.5 | India | days 2-3 | climatology | 28.9 | 34.07 | -5.17 | 9.2e-07 | [-6.78, -3.69] | **WIN** | 3392985 |
| air | PM2.5 | rest of world | day 1 | persistence | 5.591 | 5.37 | +0.221 | 0.018 | [-0.53, 1.62] | **TIE** | 3931661 |
| air | PM2.5 | rest of world | day 1 | climatology | 4.166 | 6.003 | -1.84 | 3.9e-92 | [-2.04, -1.65] | **WIN** | 2079887 |
| air | PM2.5 | rest of world | days 2-3 | persistence | 9.109 | 7.358 | +1.75 | 1.1e-15 | [-0.401, 5.93] | **TIE** | 7834011 |
| air | PM2.5 | rest of world | days 2-3 | climatology | 5.591 | 6.005 | -0.414 | 7.4e-09 | [-0.564, -0.276] | **WIN** | 4168157 |
| air | NO2 | India | day 1 | persistence | 11.3 | 14.69 | -3.39 | 2.8e-23 | [-3.84, -2.93] | **WIN** | 3026483 |
| air | NO2 | India | day 1 | climatology | 12.59 | 32.13 | -19.5 | 1.9e-156 | [-21.2, -17.9] | **WIN** | 1689885 |
| air | NO2 | India | day 1 | CAMS (day 1) | 11.37 | 30.74 | -19.4 | 1.4e-132 | [-20.7, -18.1] | **WIN** | 3046288 |
| air | NO2 | India | day 1 | CAMS (day 1) bc | 11.32 | 15.84 | -4.51 | 4.5e-126 | [-4.9, -4.14] | **WIN** | 3034237 |
| air | NO2 | India | days 2-3 | persistence | 15.12 | 16.98 | -1.86 | 1.7e-12 | [-2.32, -1.38] | **WIN** | 6015293 |
| air | NO2 | India | days 2-3 | climatology | 16.98 | 32.17 | -15.2 | 2.2e-227 | [-16.6, -13.8] | **WIN** | 3396135 |
| air | NO2 | rest of world | day 1 | persistence | 6.283 | 8.337 | -2.05 | 8.1e-283 | [-2.19, -1.92] | **WIN** | 3413601 |
| air | NO2 | rest of world | day 1 | climatology | 5.84 | 7.62 | -1.78 | 4.5e-103 | [-2.05, -1.56] | **WIN** | 1860222 |
| air | NO2 | rest of world | days 2-3 | persistence | 7.717 | 10.02 | -2.3 | 4.7e-197 | [-2.47, -2.14] | **WIN** | 6809423 |
| air | NO2 | rest of world | days 2-3 | climatology | 7.069 | 7.621 | -0.552 | 3.5e-16 | [-0.787, -0.36] | **WIN** | 3729441 |
| air | O3 | India | day 1 | persistence | 9.197 | 15.18 | -5.98 | 8e-33 | [-6.51, -5.45] | **WIN** | 2905252 |
| air | O3 | India | day 1 | climatology | 9.279 | 21.74 | -12.5 | 1.4e-214 | [-13.6, -11.4] | **WIN** | 1582583 |
| air | O3 | India | day 1 | CAMS (day 1) | 9.237 | 61.47 | -52.2 | 0 | [-53.8, -50.7] | **WIN** | 2923999 |
| air | O3 | India | day 1 | CAMS (day 1) bc | 9.205 | 19.19 | -9.99 | 6e-193 | [-10.4, -9.56] | **WIN** | 2912067 |
| air | O3 | India | days 2-3 | persistence | 11.89 | 16.5 | -4.61 | 3.7e-23 | [-5.1, -4.11] | **WIN** | 5775708 |
| air | O3 | India | days 2-3 | climatology | 11.88 | 21.75 | -9.87 | 3.3e-195 | [-11, -8.81] | **WIN** | 3180768 |
| air | O3 | rest of world | day 1 | persistence | 13.59 | 20.85 | -7.25 | 1.2e-86 | [-7.71, -6.83] | **WIN** | 2540457 |
| air | O3 | rest of world | day 1 | climatology | 12.37 | 16.65 | -4.28 | 2.4e-252 | [-4.59, -4.03] | **WIN** | 1628015 |
| air | O3 | rest of world | days 2-3 | persistence | 18.19 | 24.9 | -6.71 | 1.2e-110 | [-7.19, -6.26] | **WIN** | 5062407 |
| air | O3 | rest of world | days 2-3 | climatology | 16.21 | 16.65 | -0.447 | 6.7e-05 | [-0.735, -0.216] | **WIN** | 3258726 |
| ocean | WVHT | rest of world | day 1 | persistence | 0.2483 | 0.2862 | -0.0379 | 3.7e-59 | [-0.0418, -0.0341] | **WIN** | 1440560 |
| ocean | WVHT | rest of world | day 1 | climatology | 0.2459 | 0.4388 | -0.193 | 4.9e-95 | [-0.208, -0.178] | **WIN** | 1364248 |
| ocean | WVHT | rest of world | day 1 | GFS-Wave | 0.2657 | 0.2148 | +0.0509 | 1.5e-23 | [0.0304, 0.0701] | **LOSS** | 440372 |
| ocean | WVHT | rest of world | day 1 | GFS-Wave bc | 0.2656 | 0.1732 | +0.0924 | 1.8e-55 | [0.0797, 0.105] | **LOSS** | 438876 |
| ocean | WVHT | rest of world | day 1 | ECMWF WAM (day 1) | 0.2499 | 0.1873 | +0.0625 | 3.2e-21 | [0.0404, 0.0838] | **LOSS** | 1424851 |
| ocean | WVHT | rest of world | day 1 | ECMWF WAM (day 1) bc | 0.2497 | 0.1445 | +0.105 | 2.6e-61 | [0.0925, 0.118] | **LOSS** | 1419859 |
| ocean | WVHT | rest of world | days 2-3 | persistence | 0.4122 | 0.5203 | -0.108 | 5.2e-57 | [-0.118, -0.0984] | **WIN** | 2873229 |
| ocean | WVHT | rest of world | days 2-3 | climatology | 0.4068 | 0.4395 | -0.0327 | 5.3e-09 | [-0.037, -0.0281] | **WIN** | 2729135 |
| ocean | WVHT | rest of world | days 2-3 | GFS-Wave | 0.429 | 0.2356 | +0.193 | 4.7e-76 | [0.165, 0.221] | **LOSS** | 880761 |
| ocean | WVHT | rest of world | days 2-3 | GFS-Wave bc | 0.4287 | 0.2021 | +0.227 | 1.1e-90 | [0.205, 0.249] | **LOSS** | 873305 |
| ocean | DPD | rest of world | day 1 | persistence | 1.399 | 1.664 | -0.265 | 2.8e-294 | [-0.286, -0.246] | **WIN** | 1395703 |
| ocean | DPD | rest of world | day 1 | climatology | 1.398 | 1.985 | -0.587 | 1.9e-122 | [-0.623, -0.55] | **WIN** | 1321077 |
| ocean | DPD | rest of world | day 1 | GFS-Wave | 1.443 | 1.465 | -0.0225 | 0.32 | [-0.1, 0.0427] | **TIE** | 434239 |
| ocean | DPD | rest of world | day 1 | GFS-Wave bc | 1.443 | 1.504 | -0.0614 | 0.00095 | [-0.113, -0.0125] | **WIN** | 432753 |
| ocean | DPD | rest of world | day 1 | ECMWF WAM (day 1) | 1.4 | 1.9 | -0.5 | 2.2e-94 | [-0.572, -0.435] | **WIN** | 1380848 |
| ocean | DPD | rest of world | day 1 | ECMWF WAM (day 1) bc | 1.399 | 1.495 | -0.0955 | 2e-06 | [-0.127, -0.0651] | **WIN** | 1375880 |
| ocean | DPD | rest of world | days 2-3 | persistence | 1.895 | 2.399 | -0.503 | 8.1e-133 | [-0.535, -0.472] | **WIN** | 2782206 |
| ocean | DPD | rest of world | days 2-3 | climatology | 1.885 | 1.988 | -0.103 | 3e-12 | [-0.121, -0.0844] | **WIN** | 2642711 |
| ocean | DPD | rest of world | days 2-3 | GFS-Wave | 1.935 | 1.508 | +0.426 | 6.7e-71 | [0.348, 0.492] | **LOSS** | 868464 |
| ocean | DPD | rest of world | days 2-3 | GFS-Wave bc | 1.933 | 1.561 | +0.372 | 1.3e-59 | [0.321, 0.42] | **LOSS** | 861090 |
| ocean | WTMP | rest of world | day 1 | persistence | 0.3385 | 0.4104 | -0.072 | 8.4e-51 | [-0.0834, -0.0611] | **WIN** | 2879708 |
| ocean | WTMP | rest of world | day 1 | climatology | 0.3382 | 1.201 | -0.863 | 7.1e-108 | [-0.913, -0.814] | **WIN** | 2794024 |
| ocean | WTMP | rest of world | days 2-3 | persistence | 0.5874 | 0.6606 | -0.0731 | 1e-36 | [-0.0821, -0.0645] | **WIN** | 5746168 |
| ocean | WTMP | rest of world | days 2-3 | climatology | 0.5885 | 1.201 | -0.613 | 1.6e-60 | [-0.652, -0.575] | **WIN** | 5587753 |
| sealevel | level | India | day 1 | persistence | 31.24 | 288.9 | -258 | 1.5e-257 | [-350, -179] | **WIN** | 30728 |
| sealevel | level | India | day 1 | climatology | 33.82 | 237.1 | -203 | 0 | [-356, -112] | **WIN** | 30889 |
| sealevel | level | India | day 1 | tide + surge persistence | 33.8 | 44.77 | -11 | 2.2e-15 | [-23.2, 2.4] | **TIE** | 30917 |
| sealevel | level | India | day 1 | tide + surge persistence bc | 33.71 | 39.18 | -5.47 | 1.2e-05 | [-17.1, 7.5] | **TIE** | 30819 |
| sealevel | level | India | day 1 | tide | 33.8 | 96.2 | -62.4 | 1e-105 | [-111, -30.9] | **WIN** | 30917 |
| sealevel | level | India | day 1 | tide bc | 33.71 | 47.5 | -13.8 | 2.6e-19 | [-22.9, -5.05] | **WIN** | 30819 |
| sealevel | level | India | days 2-3 | persistence | 52.19 | 296 | -244 | 2.3e-274 | [-329, -166] | **WIN** | 61286 |
| sealevel | level | India | days 2-3 | climatology | 55.46 | 237.3 | -182 | 0 | [-322, -94.9] | **WIN** | 61789 |
| sealevel | level | India | days 2-3 | tide + surge persistence | 55.44 | 54.08 | +1.36 | 0.58 | [-12, 22.7] | **TIE** | 61842 |
| sealevel | level | India | days 2-3 | tide + surge persistence bc | 55.33 | 50.81 | +4.51 | 0.047 | [-7.6, 26.5] | **TIE** | 61360 |
| sealevel | level | India | days 2-3 | tide | 55.44 | 96.38 | -40.9 | 4.3e-33 | [-77.2, -14.5] | **WIN** | 61842 |
| sealevel | level | India | days 2-3 | tide bc | 55.33 | 49.89 | +5.44 | 0.047 | [-9.39, 26.3] | **TIE** | 61360 |
| sealevel | level | rest of world | day 1 | persistence | 44.97 | 476.7 | -432 | 0 | [-480, -385] | **WIN** | 1632015 |
| sealevel | level | rest of world | day 1 | climatology | 45.57 | 333 | -287 | 0 | [-321, -256] | **WIN** | 1617714 |
| sealevel | level | rest of world | day 1 | tide + surge persistence | 45.47 | 67.81 | -22.3 | 1.9e-62 | [-25.1, -19.7] | **WIN** | 1625138 |
| sealevel | level | rest of world | day 1 | tide + surge persistence bc | 45.4 | 62.87 | -17.5 | 4e-60 | [-19.7, -15.4] | **WIN** | 1620132 |
| sealevel | level | rest of world | day 1 | tide | 45.47 | 94.6 | -49.1 | 0 | [-53.3, -45.2] | **WIN** | 1625138 |
| sealevel | level | rest of world | day 1 | tide bc | 45.4 | 74.99 | -29.6 | 0 | [-32.2, -27.1] | **WIN** | 1620132 |
| sealevel | level | rest of world | days 2-3 | persistence | 72.28 | 484.2 | -412 | 0 | [-460, -367] | **WIN** | 3258734 |
| sealevel | level | rest of world | days 2-3 | climatology | 73.37 | 333.1 | -260 | 0 | [-292, -230] | **WIN** | 3236007 |
| sealevel | level | rest of world | days 2-3 | tide + surge persistence | 73.21 | 87.49 | -14.3 | 8.3e-43 | [-16.6, -12] | **WIN** | 3250309 |
| sealevel | level | rest of world | days 2-3 | tide + surge persistence bc | 73.03 | 85.93 | -12.9 | 6.4e-37 | [-15.3, -10.7] | **WIN** | 3225514 |
| sealevel | level | rest of world | days 2-3 | tide | 73.21 | 94.72 | -21.5 | 4.4e-230 | [-25.5, -17.9] | **WIN** | 3250309 |
| sealevel | level | rest of world | days 2-3 | tide bc | 73.03 | 78.11 | -5.08 | 1.8e-12 | [-6.88, -3.11] | **WIN** | 3225514 |
| sunlight (3-h mean) | SOLARAD | USA | day 1 | GFS DSWRF | 43.89 | 63.47 | -19.6 | 1.4e-64 | [-21.6, -17.6] | **WIN** | 400039 |
| sunlight (3-h mean) | SOLARAD | USA | day 1 | GFS DSWRF bc | 43.95 | 37 | +6.95 | 9.9e-32 | [6.11, 7.81] | **LOSS** | 398919 |
| sunlight (3-h mean) | SOLARAD | USA | day 1 | persistence | 43.89 | 175.1 | -131 | 4.9e-57 | [-139, -124] | **WIN** | 400019 |
| sunlight (3-h mean) | SOLARAD | USA | days 2-3 | GFS DSWRF | 48.95 | 65.83 | -16.9 | 7.3e-46 | [-18.9, -14.9] | **WIN** | 799958 |
| sunlight (3-h mean) | SOLARAD | USA | days 2-3 | GFS DSWRF bc | 49.13 | 41.19 | +7.94 | 1.3e-32 | [7.07, 8.83] | **LOSS** | 794358 |
| sunlight (3-h mean) | SOLARAD | USA | days 2-3 | persistence | 48.95 | 177.1 | -128 | 6.1e-54 | [-136, -121] | **WIN** | 799796 |
| uscrn | SOLARAD | USA | day 1 | persistence | 47.22 | 177.5 | -130 | 1.5e-55 | [-139, -123] | **WIN** | 1199504 |
| uscrn | SOLARAD | USA | day 1 | climatology | 47.28 | 53.83 | -6.56 | 1.1e-37 | [-7.4, -5.79] | **WIN** | 1189200 |
| uscrn | SOLARAD | USA | days 2-3 | persistence | 52.04 | 179.7 | -128 | 1.2e-52 | [-136, -120] | **WIN** | 2398284 |
| uscrn | SOLARAD | USA | days 2-3 | climatology | 52.07 | 53.85 | -1.77 | 2.4e-05 | [-2.54, -1.03] | **WIN** | 2378185 |
| uscrn | SM5 | USA | day 1 | persistence | 0.006953 | 0.008154 | -0.0012 | 1.7e-94 | [-0.00149, -0.000912] | **WIN** | 917268 |
| uscrn | SM5 | USA | day 1 | climatology | 0.006511 | 0.04722 | -0.0407 | 0 | [-0.0444, -0.0372] | **WIN** | 807191 |
| uscrn | SM5 | USA | day 1 | GFS soil | 0.0108 | 0.07152 | -0.0607 | 0 | [-0.0672, -0.0547] | **WIN** | 38620 |
| uscrn | SM5 | USA | day 1 | GFS soil bc | 0.0107 | 0.02799 | -0.0173 | 1.4e-219 | [-0.0185, -0.0161] | **WIN** | 38472 |
| uscrn | SM5 | USA | days 2-3 | persistence | 0.01637 | 0.01939 | -0.00302 | 4.7e-58 | [-0.00339, -0.00264] | **WIN** | 1828685 |
| uscrn | SM5 | USA | days 2-3 | climatology | 0.01547 | 0.04723 | -0.0318 | 2.3e-217 | [-0.0351, -0.0286] | **WIN** | 1614702 |
| uscrn | SM5 | USA | days 2-3 | GFS soil | 0.01925 | 0.07181 | -0.0526 | 0 | [-0.059, -0.0465] | **WIN** | 77252 |
| uscrn | SM5 | USA | days 2-3 | GFS soil bc | 0.01907 | 0.03022 | -0.0111 | 4.3e-69 | [-0.0124, -0.00996] | **WIN** | 76573 |
| uscrn | SM10 | USA | day 1 | persistence | 0.005633 | 0.006294 | -0.000661 | 1.1e-62 | [-0.000851, -0.000465] | **WIN** | 939624 |
| uscrn | SM10 | USA | day 1 | climatology | 0.00506 | 0.04346 | -0.0384 | 0 | [-0.0419, -0.0351] | **WIN** | 828497 |
| uscrn | SM10 | USA | day 1 | GFS soil | 0.008803 | 0.07215 | -0.0634 | 0 | [-0.0697, -0.0574] | **WIN** | 39316 |
| uscrn | SM10 | USA | day 1 | GFS soil bc | 0.008668 | 0.02848 | -0.0198 | 9.8e-278 | [-0.0211, -0.0186] | **WIN** | 39164 |
| uscrn | SM10 | USA | days 2-3 | persistence | 0.01298 | 0.01494 | -0.00196 | 7.4e-45 | [-0.00225, -0.00164] | **WIN** | 1874527 |
| uscrn | SM10 | USA | days 2-3 | climatology | 0.01208 | 0.04347 | -0.0314 | 9.6e-207 | [-0.0346, -0.0284] | **WIN** | 1657461 |
| uscrn | SM10 | USA | days 2-3 | GFS soil | 0.01541 | 0.07244 | -0.057 | 0 | [-0.0634, -0.0511] | **WIN** | 78655 |
| uscrn | SM10 | USA | days 2-3 | GFS soil bc | 0.01514 | 0.03054 | -0.0154 | 5.2e-118 | [-0.0167, -0.0141] | **WIN** | 77930 |
| uscrn | ST5 | USA | day 1 | persistence | 0.7664 | 2.358 | -1.59 | 1.7e-63 | [-1.86, -1.33] | **WIN** | 1029034 |
| uscrn | ST5 | USA | day 1 | climatology | 0.7514 | 2.155 | -1.4 | 5.7e-97 | [-1.47, -1.33] | **WIN** | 916671 |
| uscrn | ST5 | USA | day 1 | GFS soil | 0.9933 | 2.753 | -1.76 | 3.2e-181 | [-1.97, -1.57] | **WIN** | 42906 |
| uscrn | ST5 | USA | day 1 | GFS soil bc | 0.9912 | 1.61 | -0.619 | 3.6e-22 | [-0.727, -0.517] | **WIN** | 42775 |
| uscrn | ST5 | USA | days 2-3 | persistence | 1.347 | 2.696 | -1.35 | 1.5e-50 | [-1.61, -1.11] | **WIN** | 2056864 |
| uscrn | ST5 | USA | days 2-3 | climatology | 1.317 | 2.154 | -0.836 | 1.5e-41 | [-0.891, -0.785] | **WIN** | 1833527 |
| uscrn | ST5 | USA | days 2-3 | GFS soil | 1.535 | 2.787 | -1.25 | 1.4e-80 | [-1.47, -1.05] | **WIN** | 85827 |
| uscrn | ST5 | USA | days 2-3 | GFS soil bc | 1.531 | 1.711 | -0.179 | 0.00099 | [-0.306, -0.0591] | **WIN** | 85176 |
| uscrn | ST10 | USA | day 1 | persistence | 0.58 | 1.494 | -0.914 | 7.3e-77 | [-1.09, -0.755] | **WIN** | 1041383 |
| uscrn | ST10 | USA | day 1 | climatology | 0.5711 | 1.886 | -1.31 | 3.4e-85 | [-1.38, -1.25] | **WIN** | 929052 |
| uscrn | ST10 | USA | days 2-3 | persistence | 1.057 | 1.822 | -0.765 | 8.4e-60 | [-0.92, -0.623] | **WIN** | 2081373 |
| uscrn | ST10 | USA | days 2-3 | climatology | 1.031 | 1.884 | -0.853 | 2.3e-42 | [-0.904, -0.804] | **WIN** | 1858022 |
| rivers | Q | USA | days 1-3 | persistence | 6.92 | 8.509 | -1.59 | 5.8e-17 | [-1.77, -1.43] | **WIN** | 8867184 |
| rivers | Q | USA | days 1-3 | climatology | 6.928 | 25.89 | -19 | 3e-120 | [-22.1, -16.2] | **WIN** | 8854840 |
| rivers | Q | USA | days 4-10 | persistence | 13.48 | 16.51 | -3.03 | 1.1e-09 | [-3.37, -2.73] | **WIN** | 20670277 |
| rivers | Q | USA | days 4-10 | climatology | 13.49 | 25.96 | -12.5 | 2.4e-89 | [-14.6, -10.6] | **WIN** | 20650566 |
| slow | co2_mlo | global | months 1-3 | persistence | 3.488 | 2.129 | +1.36 | 0.00045 | – | **LOSS (indicative)** | 273 |
| slow | co2_mlo | global | months 1-3 | climatology | 3.488 | 67.14 | -63.6 | 0 | – | **WIN (indicative)** | 273 |
| slow | co2_mlo | global | months 1-3 | damped persistence | 3.488 | 0.6202 | +2.87 | 7.8e-14 | – | **LOSS (indicative)** | 273 |
| slow | co2_mlo | global | months 4-6 | persistence | 2.377 | 3.7 | -1.32 | 2.9e-08 | – | **WIN (indicative)** | 273 |
| slow | co2_mlo | global | months 4-6 | climatology | 2.377 | 67.77 | -65.4 | 0 | – | **WIN (indicative)** | 273 |
| slow | co2_mlo | global | months 4-6 | damped persistence | 2.377 | 1.177 | +1.2 | 6.6e-08 | – | **LOSS (indicative)** | 273 |
| slow | dmi | global | months 1-3 | persistence | 0.2142 | 0.2114 | +0.00277 | 1 | – | **TIE (indicative)** | 273 |
| slow | dmi | global | months 1-3 | climatology | 0.2142 | 0.3734 | -0.159 | 0.0068 | – | **WIN (indicative)** | 273 |
| slow | dmi | global | months 1-3 | damped persistence | 0.2142 | 0.2231 | -0.00892 | 1 | – | **TIE (indicative)** | 273 |
| slow | dmi | global | months 4-6 | persistence | 0.3441 | 0.3298 | +0.0142 | 0.78 | – | **TIE (indicative)** | 273 |
| slow | dmi | global | months 4-6 | climatology | 0.3441 | 0.3743 | -0.0302 | 0.78 | – | **TIE (indicative)** | 273 |
| slow | dmi | global | months 4-6 | damped persistence | 0.3441 | 0.3087 | +0.0354 | 0.4 | – | **TIE (indicative)** | 273 |
| slow | gistemp | global | months 1-3 | persistence | 0.1083 | 0.1048 | +0.00344 | 0.64 | – | **TIE (indicative)** | 273 |
| slow | gistemp | global | months 1-3 | climatology | 0.1083 | 0.7881 | -0.68 | 2.3e-73 | – | **WIN (indicative)** | 273 |
| slow | gistemp | global | months 1-3 | damped persistence | 0.1083 | 0.1491 | -0.0408 | 1.5e-07 | – | **WIN (indicative)** | 273 |
| slow | gistemp | global | months 4-6 | persistence | 0.1246 | 0.1334 | -0.00871 | 0.15 | – | **TIE (indicative)** | 273 |
| slow | gistemp | global | months 4-6 | climatology | 0.1246 | 0.7999 | -0.675 | 3.3e-70 | – | **WIN (indicative)** | 273 |
| slow | gistemp | global | months 4-6 | damped persistence | 0.1246 | 0.2956 | -0.171 | 1.8e-13 | – | **WIN (indicative)** | 273 |
| slow | nino34 | global | months 1-3 | persistence | 0.3259 | 0.3246 | +0.00129 | 1 | – | **TIE (indicative)** | 273 |
| slow | nino34 | global | months 1-3 | climatology | 0.3259 | 0.6659 | -0.34 | 0.00063 | – | **WIN (indicative)** | 273 |
| slow | nino34 | global | months 1-3 | damped persistence | 0.3259 | 0.3007 | +0.0252 | 1 | – | **TIE (indicative)** | 273 |
| slow | nino34 | global | months 4-6 | persistence | 0.5837 | 0.6232 | -0.0395 | 1 | – | **TIE (indicative)** | 273 |
| slow | nino34 | global | months 4-6 | climatology | 0.5837 | 0.6635 | -0.0797 | 0.96 | – | **TIE (indicative)** | 273 |
| slow | nino34 | global | months 4-6 | damped persistence | 0.5837 | 0.554 | +0.0297 | 1 | – | **TIE (indicative)** | 273 |
| slow | seaice_arctic | global | months 1-3 | persistence | 0.5572 | 3.057 | -2.5 | 1.1e-53 | – | **WIN (indicative)** | 273 |
| slow | seaice_arctic | global | months 1-3 | climatology | 0.5572 | 1.165 | -0.607 | 1.1e-14 | – | **WIN (indicative)** | 273 |
| slow | seaice_arctic | global | months 1-3 | damped persistence | 0.5572 | 0.4244 | +0.133 | 0.0017 | – | **LOSS (indicative)** | 273 |
| slow | seaice_arctic | global | months 4-6 | persistence | 0.5454 | 5.725 | -5.18 | 1.5e-217 | – | **WIN (indicative)** | 273 |
| slow | seaice_arctic | global | months 4-6 | climatology | 0.5454 | 1.186 | -0.641 | 1e-12 | – | **WIN (indicative)** | 273 |
| slow | seaice_arctic | global | months 4-6 | damped persistence | 0.5454 | 0.6549 | -0.109 | 0.11 | – | **TIE (indicative)** | 273 |
| slow | snow_nh | global | months 1-3 | persistence | 1.66 | 14.05 | -12.4 | 4.8e-199 | – | **WIN (indicative)** | 273 |
| slow | snow_nh | global | months 1-3 | climatology | 1.66 | 1.444 | +0.216 | 0.14 | – | **TIE (indicative)** | 273 |
| slow | snow_nh | global | months 1-3 | damped persistence | 1.66 | 1.309 | +0.351 | 0.002 | – | **LOSS (indicative)** | 273 |
| slow | snow_nh | global | months 4-6 | persistence | 1.862 | 28.82 | -27 | 0 | – | **WIN (indicative)** | 273 |
| slow | snow_nh | global | months 4-6 | climatology | 1.862 | 1.431 | +0.43 | 0.0036 | – | **LOSS (indicative)** | 273 |
| slow | snow_nh | global | months 4-6 | damped persistence | 1.862 | 1.45 | +0.412 | 0.0036 | – | **LOSS (indicative)** | 273 |

Totals: WIN 155, TIE 33, LOSS 48, n/a 0 of 236.

## Not tested

- sea level: STOFS not fetched in v1
- rivers: National Water Model not fetched in v1
- rivers: GloFAS (only a reanalysis archive reachable)
- slow: IRI ENSO plume archive not found
