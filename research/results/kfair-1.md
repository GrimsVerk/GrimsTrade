# kfair-1: in-sample constant k (C) against expanding k (X), a methods check (tables)

Card: `cards/kfair-1.md`. Written by `lib/kfair1.py`. C = one k per book solved over the scored window (the lanes' rule, rebuilt); X = k re-solved on the first step of each month from the book's own earlier sigmas, one year of warm-up at the target. Suffix = target mean share (66 = 0.66, 70 = 0.70). d = book minus twin; flat = d(C) - d(X); own = Sharpe(C) - Sharpe(X); SE = sd of 2,000 paired stationary-bootstrap draws (block 20 days), all combinations from the same draws. Pooled: lanes' joint bootstraps.

## six S: 1997-02-01..2025-10-31 (5 deciding windows)

| Book | Share | Sharpe | MDD | Crash loss | Loss / share | Crash + rebound | Calm excess/yr | Turnover/yr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fc-ewma10 X70 | 0.659 | 0.879 | 11.3% | +0.186 | +0.283 | -0.018 | +8.18% | 3.04 |
| slow@fc-ewma10 C | 0.659 | 1.061 | 12.8% | +0.278 | +0.422 | -0.001 | +11.10% | 0.22 |
| fc-ewma10 C66 | 0.660 | 0.930 | 11.7% | +0.184 | +0.280 | -0.012 | +8.50% | 2.95 |
| fc-ewma10 X66 | 0.623 | 0.872 | 10.4% | +0.171 | +0.274 | -0.013 | +7.50% | 3.14 |
| fc-range10 X70 | 0.658 | 0.820 | 10.8% | +0.203 | +0.309 | -0.017 | +7.86% | 1.54 |
| slow@fc-range10 C | 0.658 | 1.061 | 12.8% | +0.278 | +0.422 | -0.000 | +11.09% | 0.22 |
| fc-range10 C66 | 0.660 | 0.870 | 10.9% | +0.216 | +0.327 | -0.017 | +8.33% | 1.51 |
| fc-range10 X66 | 0.629 | 0.818 | 10.1% | +0.186 | +0.296 | -0.012 | +7.35% | 1.58 |
| slow X70 | 0.653 | 1.026 | 12.7% | +0.270 | +0.413 | -0.002 | +10.65% | 0.22 |
| slow-d C66 | 0.660 | 1.061 | 12.8% | +0.278 | +0.422 | -0.001 | +11.12% | 0.22 |
| rs-42 C66 | 0.660 | 0.998 | 12.2% | +0.164 | +0.248 | +0.040 | +9.14% | 2.54 |
| slow-d X66 | 0.620 | 1.028 | 11.8% | +0.251 | +0.405 | +0.001 | +10.04% | 0.22 |
| rs-42 X66 | 0.670 | 0.958 | 11.9% | +0.176 | +0.262 | +0.031 | +9.12% | 2.58 |
| ov-w C66 | 0.660 | 1.063 | 12.7% | +0.274 | +0.415 | -0.001 | +11.29% | 0.21 |
| ov-w X66 | 0.622 | 1.022 | 11.9% | +0.256 | +0.411 | +0.003 | +10.16% | 0.21 |
| ov-m C66 | 0.660 | 1.072 | 13.5% | +0.282 | +0.427 | -0.003 | +11.61% | 0.20 |
| ov-m X66 | 0.620 | 1.037 | 12.5% | +0.254 | +0.409 | +0.003 | +10.43% | 0.20 |

| Combination | Value | SE | Value/SE |
|---|---:|---:|---:|
| fastcap-1 fc-ewma10|dC | -0.1819 | 0.0733 | -2.48 |
| fastcap-1 fc-ewma10|dX | -0.1471 | 0.0697 | -2.11 |
| fastcap-1 fc-ewma10|flat | -0.0348 | 0.0167 | -2.09 |
| fastcap-1 fc-range10|dC | -0.2408 | 0.0971 | -2.48 |
| fastcap-1 fc-range10|dX | -0.2059 | 0.0924 | -2.23 |
| fastcap-1 fc-range10|flat | -0.0349 | 0.0167 | -2.09 |
| fastcap-1 fc-ewma10, all C (review run)|dC | -0.1310 | 0.0689 | -1.90 |
| fastcap-1 fc-ewma10, all C (review run)|dX | -0.1565 | 0.0705 | -2.22 |
| fastcap-1 fc-ewma10, all C (review run)|flat | +0.0255 | 0.0180 | +1.42 |
| reshare-1 rs-42|dC | -0.0625 | 0.0545 | -1.15 |
| reshare-1 rs-42|dX | -0.0705 | 0.0535 | -1.32 |
| reshare-1 rs-42|flat | +0.0080 | 0.0182 | +0.44 |
| reshare-1 fc-ewma10|dC | -0.1310 | 0.0689 | -1.90 |
| reshare-1 fc-ewma10|dX | -0.1565 | 0.0705 | -2.22 |
| reshare-1 fc-ewma10|flat | +0.0255 | 0.0180 | +1.42 |
| vol-reset-1 ov-d - ov-m|dC | -0.0114 | 0.0178 | -0.64 |
| vol-reset-1 ov-d - ov-m|dX | -0.0084 | 0.0169 | -0.50 |
| vol-reset-1 ov-d - ov-m|flat | -0.0030 | 0.0084 | -0.36 |
| vol-reset-1 ov-w - ov-m|dC | -0.0089 | 0.0162 | -0.55 |
| vol-reset-1 ov-w - ov-m|dX | -0.0148 | 0.0158 | -0.94 |
| vol-reset-1 ov-w - ov-m|flat | +0.0059 | 0.0088 | +0.67 |
| own slow-d (sigma52 daily) | +0.0321 | 0.0175 | +1.84 |
| own ov-w (sigma52 weekly) | +0.0410 | 0.0171 | +2.40 |
| own ov-m (sigma52 monthly) | +0.0351 | 0.0172 | +2.03 |
| own fc-ewma10 | +0.0576 | 0.0235 | +2.45 |
| own fc-range10 | +0.0522 | 0.0200 | +2.60 |
| own rs-42 | +0.0400 | 0.0213 | +1.88 |
| own sigma52 daily, fastcap-1's twin | +0.0348 | 0.0167 | +2.09 |

| Pair (True kills) | Rule | K1 | K2 | K3 |
|---|---|---|---|---|
| fastcap-1 fc-ewma10 | C | False | True | True |
| fastcap-1 fc-ewma10 | X | False | True | True |
| fastcap-1 fc-range10 | C | False | True | True |
| fastcap-1 fc-range10 | X | True | True | True |
| fastcap-1 fc-ewma10, all C (review run) | C | False | True | True |
| fastcap-1 fc-ewma10, all C (review run) | X | False | True | True |
| reshare-1 rs-42 | C | False | False | True |
| reshare-1 rs-42 | X | False | False | True |
| reshare-1 fc-ewma10 | C | False | True | True |
| reshare-1 fc-ewma10 | X | False | True | True |

k: slow@fc-ewma10 C 0.0768, slow@fc-range10 C 0.0767, slow-d C66 0.0770, fc-ewma10 C66 0.0747, rs-42 C66 scale 0.8990, ov-w C66 0.0770, ov-m C66 0.0775

## us US-A: 1930-07-01..1993-12-31 (25 deciding windows)

| Book | Share | Sharpe | MDD | Crash loss | Loss / share | Crash + rebound | Calm excess/yr | Turnover/yr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fc-ewma10 X70 | 0.718 | 0.673 | 20.6% | +0.993 | +1.382 | -0.502 | +6.65% | 4.07 |
| slow@fc-ewma10 C | 0.718 | 0.793 | 21.9% | +1.251 | +1.742 | -0.461 | +8.72% | 0.23 |
| fc-ewma10 C66 | 0.660 | 0.676 | 13.8% | +0.807 | +1.222 | -0.308 | +5.68% | 3.81 |
| fc-ewma10 X66 | 0.673 | 0.675 | 17.0% | +0.849 | +1.261 | -0.396 | +5.97% | 3.90 |
| slow X70 | 0.795 | 0.787 | 33.8% | +1.593 | +2.003 | -0.675 | +10.20% | 0.20 |
| slow-d C66 | 0.660 | 0.802 | 19.5% | +1.106 | +1.676 | -0.349 | +8.00% | 0.24 |
| rs-42 C66 | 0.660 | 0.747 | 13.8% | +0.846 | +1.282 | -0.312 | +6.35% | 2.90 |
| slow-d X66 | 0.756 | 0.794 | 32.2% | +1.488 | +1.967 | -0.605 | +9.74% | 0.22 |
| rs-42 X66 | 0.763 | 0.743 | 28.9% | +1.325 | +1.737 | -0.637 | +8.61% | 2.76 |
| ov-w C66 | 0.660 | 0.800 | 19.7% | +1.117 | +1.692 | -0.330 | +8.03% | 0.25 |
| ov-w X66 | 0.756 | 0.789 | 33.0% | +1.511 | +1.999 | -0.606 | +9.78% | 0.22 |
| ov-m C66 | 0.660 | 0.798 | 20.6% | +1.168 | +1.770 | -0.493 | +8.38% | 0.22 |
| ov-m X66 | 0.753 | 0.794 | 32.9% | +1.516 | +2.014 | -0.621 | +9.86% | 0.21 |

| Combination | Value | SE | Value/SE |
|---|---:|---:|---:|
| fastcap-1 fc-ewma10|dC | -0.1191 | 0.0576 | -2.07 |
| fastcap-1 fc-ewma10|dX | -0.1132 | 0.0594 | -1.91 |
| fastcap-1 fc-ewma10|flat | -0.0059 | 0.0320 | -0.18 |
| fastcap-1 fc-ewma10, all C (review run)|dC | -0.1259 | 0.0569 | -2.21 |
| fastcap-1 fc-ewma10, all C (review run)|dX | -0.1188 | 0.0644 | -1.84 |
| fastcap-1 fc-ewma10, all C (review run)|flat | -0.0070 | 0.0292 | -0.24 |
| reshare-1 rs-42|dC | -0.0549 | 0.0447 | -1.23 |
| reshare-1 rs-42|dX | -0.0509 | 0.0378 | -1.35 |
| reshare-1 rs-42|flat | -0.0040 | 0.0287 | -0.14 |
| reshare-1 fc-ewma10|dC | -0.1259 | 0.0569 | -2.21 |
| reshare-1 fc-ewma10|dX | -0.1188 | 0.0644 | -1.84 |
| reshare-1 fc-ewma10|flat | -0.0070 | 0.0292 | -0.24 |
| vol-reset-1 ov-d - ov-m|dC | +0.0045 | 0.0127 | +0.36 |
| vol-reset-1 ov-d - ov-m|dX | +0.0004 | 0.0083 | +0.04 |
| vol-reset-1 ov-d - ov-m|flat | +0.0042 | 0.0091 | +0.46 |
| vol-reset-1 ov-w - ov-m|dC | +0.0020 | 0.0121 | +0.17 |
| vol-reset-1 ov-w - ov-m|dX | -0.0045 | 0.0068 | -0.65 |
| vol-reset-1 ov-w - ov-m|flat | +0.0065 | 0.0094 | +0.70 |
| own slow-d (sigma52 daily) | +0.0081 | 0.0332 | +0.24 |
| own ov-w (sigma52 weekly) | +0.0104 | 0.0342 | +0.30 |
| own ov-m (sigma52 monthly) | +0.0039 | 0.0339 | +0.12 |
| own fc-ewma10 | +0.0011 | 0.0186 | +0.06 |
| own rs-42 | +0.0041 | 0.0463 | +0.09 |
| own sigma52 daily, fastcap-1's twin | +0.0059 | 0.0320 | +0.18 |

| Pair (True kills) | Rule | K1 | K2 | K3 |
|---|---|---|---|---|
| fastcap-1 fc-ewma10 | C | True | True | True |
| fastcap-1 fc-ewma10 | X | False | False | True |
| fastcap-1 fc-ewma10, all C (review run) | C | False | False | True |
| fastcap-1 fc-ewma10, all C (review run) | X | False | False | True |
| reshare-1 rs-42 | C | True | False | True |
| reshare-1 rs-42 | X | True | True | True |
| reshare-1 fc-ewma10 | C | False | False | True |
| reshare-1 fc-ewma10 | X | False | False | True |

k: slow@fc-ewma10 C 0.0718, slow-d C66 0.0639, fc-ewma10 C66 0.0531, rs-42 C66 scale 0.8839, ov-w C66 0.0641, ov-m C66 0.0664

## conformal-1 (aci-main against the weekly own-vol twin)

| Data | Window | Target | Book | Share | Sharpe | MDD | Breaches |
|---|---|---:|---|---:|---:|---:|---:|
| six S | 1997-02-01..2025-10-31 | 0.774 | aci-main | 0.774 | 1.059 | 19.8% | 112 |
| six S | 1997-02-01..2025-10-31 | 0.774 | ownvol-w C | 0.774 | 1.059 | 17.2% | 109 |
| six S | 1997-02-01..2025-10-31 | 0.774 | ownvol-w X | 0.720 | 1.011 | 14.6% | 99 |
| us US-A | 1930-07-01..1993-12-31 | 0.845 | aci-main | 0.845 | 0.770 | 30.7% | 260 |
| us US-A | 1930-07-01..1993-12-31 | 0.845 | ownvol-w C | 0.845 | 0.766 | 27.9% | 258 |
| us US-A | 1930-07-01..1993-12-31 | 0.845 | ownvol-w X | 0.919 | 0.735 | 39.1% | 295 |

| Data | Combination | Value | SE |
|---|---|---:|---:|
| six S | dC | -0.0003 | 0.0269 |
| six S | dX | +0.0471 | 0.0379 |
| six S | flat | -0.0473 | 0.0234 |
| six S | own ownvol-w (sigma52 weekly) | +0.0473 | 0.0234 |
| us US-A | dC | +0.0043 | 0.0207 |
| us US-A | dX | +0.0348 | 0.0278 |
| us US-A | flat | -0.0304 | 0.0297 |
| us US-A | own ownvol-w (sigma52 weekly) | +0.0304 | 0.0297 |

| Data | Rule | K1 | K2 | K3 |
|---|---|---|---|---|
| six S | C | True | True | False |
| six S | X | True | True | False |
| us US-A | C | True | True | False |
| us US-A | X | True | False | False |

## pooled-41 (vol-reset-1's P2; 41 markets, session data)

| Contrast | D | SE | z |
|---|---:|---:|---:|
| ov-d - ov-m|dC | -0.0029 | 0.0033 | -0.90 |
| ov-d - ov-m|dX | -0.0031 | 0.0032 | -0.96 |
| ov-d - ov-m|flat | +0.0001 | 0.0016 | +0.08 |
| ov-w - ov-m|dC | -0.0064 | 0.0044 | -1.45 |
| ov-w - ov-m|dX | -0.0052 | 0.0042 | -1.22 |
| ov-w - ov-m|flat | -0.0013 | 0.0016 | -0.78 |
| own ov-m | +0.0154 | 0.0083 | +1.86 |
| own ov-d | +0.0155 | 0.0081 | +1.91 |
| own ov-w | +0.0141 | 0.0081 | +1.75 |

Markets ahead of ov-m: ov-d C 16, ov-d X 18, ov-w C 17, ov-w X 15

| Market | Group | From | ov-m C / X | ov-d C / X | ov-w C / X | Share ov-m C / X |
|---|---|---|---|---|---|---|
| US-NoDur | US10 | 1928-07-11 | 0.910 / 0.891 | 0.900 / 0.879 | 0.897 / 0.877 | 0.660 / 0.664 |
| US-Durbl | US10 | 1928-07-11 | 0.612 / 0.604 | 0.608 / 0.597 | 0.599 / 0.594 | 0.660 / 0.728 |
| US-Manuf | US10 | 1928-07-11 | 0.788 / 0.770 | 0.795 / 0.783 | 0.792 / 0.779 | 0.660 / 0.726 |
| US-Enrgy | US10 | 1928-07-11 | 0.599 / 0.589 | 0.596 / 0.588 | 0.600 / 0.594 | 0.660 / 0.695 |
| US-HiTec | US10 | 1928-07-11 | 0.695 / 0.682 | 0.690 / 0.691 | 0.699 / 0.686 | 0.660 / 0.708 |
| US-Telcm | US10 | 1928-07-11 | 0.834 / 0.821 | 0.831 / 0.820 | 0.832 / 0.818 | 0.660 / 0.660 |
| US-Shops | US10 | 1928-07-11 | 0.894 / 0.865 | 0.895 / 0.865 | 0.893 / 0.865 | 0.660 / 0.697 |
| US-Hlth | US10 | 1928-07-11 | 0.771 / 0.749 | 0.766 / 0.748 | 0.764 / 0.753 | 0.660 / 0.647 |
| US-Utils | US10 | 1928-07-11 | 0.886 / 0.839 | 0.899 / 0.860 | 0.888 / 0.845 | 0.660 / 0.733 |
| US-Other | US10 | 1928-07-11 | 0.786 / 0.767 | 0.779 / 0.757 | 0.778 / 0.760 | 0.660 / 0.704 |
| Japan | DEV13 | 1967-02-01 | 0.565 / 0.560 | 0.557 / 0.551 | 0.564 / 0.555 | 0.660 / 0.651 |
| Canada | DEV13 | 1981-07-15 | 0.512 / 0.496 | 0.489 / 0.474 | 0.472 / 0.457 | 0.660 / 0.667 |
| UK | DEV13 | 1986-01-15 | 0.405 / 0.391 | 0.396 / 0.383 | 0.407 / 0.390 | 0.660 / 0.744 |
| Australia | DEV13 | 1986-08-27 | 0.382 / 0.349 | 0.372 / 0.347 | 0.370 / 0.336 | 0.660 / 0.720 |
| HongKong | DEV13 | 1989-01-18 | 0.403 / 0.423 | 0.426 / 0.432 | 0.405 / 0.436 | 0.660 / 0.748 |
| Germany | DEV13 | 1990-01-10 | 0.429 / 0.399 | 0.409 / 0.381 | 0.397 / 0.371 | 0.660 / 0.673 |
| Singapore | DEV13 | 1990-01-24 | 0.304 / 0.283 | 0.273 / 0.264 | 0.316 / 0.286 | 0.660 / 0.745 |
| France | DEV13 | 1992-03-18 | 0.340 / 0.327 | 0.312 / 0.308 | 0.311 / 0.315 | 0.660 / 0.689 |
| Switzerland | DEV13 | 1992-11-25 | 0.486 / 0.479 | 0.470 / 0.468 | 0.459 / 0.465 | 0.660 / 0.709 |
| Belgium | DEV13 | 1993-04-28 | 0.472 / 0.444 | 0.423 / 0.406 | 0.439 / 0.423 | 0.660 / 0.681 |
| Netherlands | DEV13 | 1994-10-26 | 0.531 / 0.508 | 0.525 / 0.484 | 0.525 / 0.489 | 0.660 / 0.673 |
| Austria | DEV13 | 1994-11-30 | 0.337 / 0.299 | 0.315 / 0.284 | 0.326 / 0.293 | 0.660 / 0.621 |
| Spain | DEV13 | 1995-07-26 | 0.438 / 0.417 | 0.436 / 0.410 | 0.435 / 0.410 | 0.660 / 0.718 |
| Italy | WIDE10 | 2000-01-12 | 0.128 / 0.113 | 0.123 / 0.125 | 0.114 / 0.110 | 0.660 / 0.674 |
| NewZealand | WIDE10 | 2005-01-20 | 0.722 / 0.711 | 0.733 / 0.727 | 0.728 / 0.716 | 0.660 / 0.684 |
| Israel | WIDE10 | 1994-10-19 | 0.622 / 0.621 | 0.636 / 0.620 | 0.616 / 0.605 | 0.660 / 0.725 |
| Korea | WIDE10 | 1999-01-13 | 0.462 / 0.471 | 0.441 / 0.448 | 0.441 / 0.451 | 0.660 / 0.831 |
| Taiwan | WIDE10 | 1999-07-28 | 0.355 / 0.298 | 0.361 / 0.307 | 0.364 / 0.312 | 0.660 / 0.757 |
| India | WIDE10 | 1999-07-28 | 0.682 / 0.628 | 0.678 / 0.633 | 0.680 / 0.641 | 0.660 / 0.736 |
| Brazil | WIDE10 | 1995-05-17 | 0.441 / 0.503 | 0.452 / 0.507 | 0.441 / 0.498 | 0.660 / 0.798 |
| Mexico | WIDE10 | 1993-12-08 | 0.448 / 0.455 | 0.450 / 0.456 | 0.445 / 0.449 | 0.660 / 0.798 |
| Malaysia | WIDE10 | 1995-12-20 | 0.231 / 0.212 | 0.238 / 0.216 | 0.231 / 0.218 | 0.660 / 0.796 |
| Indonesia | WIDE10 | 1992-05-06 | 0.511 / 0.496 | 0.491 / 0.471 | 0.495 / 0.486 | 0.660 / 0.697 |
| IWM | ETF8 | 2002-06-12 | 0.366 / 0.354 | 0.364 / 0.346 | 0.369 / 0.356 | 0.660 / 0.653 |
| EFA | ETF8 | 2003-09-10 | 0.342 / 0.320 | 0.341 / 0.321 | 0.323 / 0.297 | 0.660 / 0.683 |
| EEM | ETF8 | 2005-04-27 | 0.363 / 0.363 | 0.371 / 0.373 | 0.366 / 0.373 | 0.660 / 0.765 |
| IEF | ETF8 | 2004-08-11 | 0.644 / 0.628 | 0.658 / 0.631 | 0.645 / 0.634 | 0.660 / 0.710 |
| LQD | ETF8 | 2004-08-11 | 0.363 / 0.374 | 0.406 / 0.407 | 0.367 / 0.374 | 0.660 / 0.641 |
| VNQ | ETF8 | 2006-10-11 | 0.266 / 0.294 | 0.277 / 0.289 | 0.271 / 0.274 | 0.660 / 0.751 |
| DBC | ETF8 | 2008-02-21 | 0.028 / -0.040 | 0.038 / -0.038 | 0.016 / -0.053 | 0.660 / 0.755 |
| SLV | ETF8 | 2008-05-14 | 0.262 / 0.234 | 0.277 / 0.243 | 0.272 / 0.233 | 0.660 / 0.742 |

## nonus23 (fastcap-stocks-1's K1-K4)

| Rule | Pair | D | SE | D/SE | Pos | Median d |
|---|---|---:|---:|---:|---:|---:|
| C | fc-ewma10 - slow-d | -0.0286 | 0.0320 | -0.89 | 8 | -0.0547 |
| C | rs-42 - slow-d | -0.0132 | 0.0180 | -0.73 | 10 | -0.0107 |
| C | rs-42 - fc-ewma10 | +0.0154 | 0.0235 | +0.66 | 13 | +0.0146 |
| X | fc-ewma10 - slow-d | -0.0293 | 0.0321 | -0.91 | 9 | -0.0582 |
| X | rs-42 - slow-d | -0.0183 | 0.0168 | -1.09 | 8 | -0.0216 |
| X | rs-42 - fc-ewma10 | +0.0111 | 0.0244 | +0.45 | 13 | +0.0165 |

| Rule | Book | Mean share | Mean Sharpe | Crash loss | Crash + rebound | Calm/yr |
|---|---|---:|---:|---:|---:|---:|
| C | slow-d | 0.660 | 0.470 | 26.46 | -18.79 | +8.89% |
| C | fc-ewma10 | 0.660 | 0.441 | 19.00 | -14.29 | +6.72% |
| C | rs-42 | 0.660 | 0.456 | 20.28 | -14.85 | +7.09% |
| X | slow-d | 0.721 | 0.456 | 31.14 | -21.97 | +9.99% |
| X | fc-ewma10 | 0.682 | 0.427 | 21.90 | -16.26 | +7.32% |
| X | rs-42 | 0.747 | 0.438 | 28.08 | -20.25 | +8.99% |

| Rule | Book (True kills) | K1 | K2 | K3 | K4 | Alone |
|---|---|---|---|---|---|---:|
| C | fc-ewma10 | False | False | False | True | 11 |
| C | rs-42 | True | False | False | False | 10 |
| X | fc-ewma10 | False | False | False | False | 12 |
| X | rs-42 | True | False | True | True | 1 |

| Flattery (C minus X) | D | SE | z |
|---|---:|---:|---:|
| fc-ewma10 - slow-d | +0.0008 | 0.0062 | +0.12 |
| rs-42 - slow-d | +0.0051 | 0.0077 | +0.66 |
| own slow-d | +0.0136 | 0.0085 | +1.60 |
| own fc-ewma10 | +0.0144 | 0.0092 | +1.56 |
| own rs-42 | +0.0187 | 0.0123 | +1.53 |
