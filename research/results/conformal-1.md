# conformal-1: adaptive-conformal loss cap against own-vol (tables)

Card: `cards/conformal-1.md`. Written by `lib/conformal1.py`. Books are the `tsmom12` sleeve x share + bills; cap C = 1.5% weekly book loss (excess of bills). Sharpe on daily excess returns (365 days); d = paired stationary bootstrap (block 20 days, 2,000 draws), SE = sd of the draws, p one-sided. Breaches: Friday weeks with a book loss above C. MDD on the total-return curve. Turnover = traded notional a year at resets (the sleeve's own trading is common to all books).

## six S: 1997-02-01..2025-10-31

| Book | Share | Sharpe | Growth/yr | MDD | Breaches (rate) | Most in 13 wk | Worst week | Turnover/yr | Cost/yr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aci-main | 0.77 | 1.059 | 14.1% | 19.8% | 112 of 1500 (7.5%) | 6 | 13.0% | 0.27 | 0.01% |
| aci-g02 | 0.77 | 1.034 | 13.7% | 17.8% | 108 of 1500 (7.2%) | 5 | 11.3% | 0.40 | 0.02% |
| aci-a05 | 0.58 | 1.057 | 10.8% | 13.1% | 58 of 1500 (3.9%) | 3 | 8.5% | 0.46 | 0.02% |
| aci-main-lag2 | 0.77 | 1.058 | 14.2% | 20.0% | 112 of 1500 (7.5%) | 6 | 13.2% | 0.27 | 0.01% |
| aci-static | 0.75 | 1.061 | 13.4% | 16.5% | 101 of 1500 (6.7%) | 5 | 10.9% | 0.28 | 0.01% |
| own_vol_70 | 0.66 | 1.014 | 11.4% | 15.4% | 80 of 1500 (5.3%) | 5 | 10.1% | 0.26 | 0.01% |
| ownvol-w@aci-main | 0.77 | 1.059 | 14.0% | 17.2% | 109 of 1500 (7.3%) | 6 | 11.4% | 0.24 | 0.01% |
| fixed@aci-main | 0.77 | 0.918 | 14.7% | 27.9% | 151 of 1500 (10.1%) | 8 | 15.3% | 0.12 | 0.01% |
| ownvol-w@aci-g02 | 0.77 | 1.059 | 14.0% | 17.2% | 110 of 1500 (7.3%) | 6 | 11.4% | 0.24 | 0.01% |
| fixed@aci-g02 | 0.77 | 0.918 | 14.7% | 27.9% | 151 of 1500 (10.1%) | 8 | 15.3% | 0.12 | 0.01% |
| ownvol-w@aci-a05 | 0.58 | 1.054 | 10.4% | 10.7% | 59 of 1500 (3.9%) | 3 | 7.0% | 0.39 | 0.02% |
| fixed@aci-a05 | 0.58 | 0.918 | 11.6% | 20.3% | 97 of 1500 (6.5%) | 6 | 11.5% | 0.16 | 0.01% |
| ownvol-w@aci-main-lag2 | 0.77 | 1.060 | 14.1% | 17.4% | 108 of 1500 (7.2%) | 6 | 11.5% | 0.24 | 0.01% |
| fixed@aci-main-lag2 | 0.77 | 0.918 | 14.7% | 27.9% | 151 of 1500 (10.1%) | 8 | 15.3% | 0.12 | 0.01% |

Return inside each window (breaches in it):

| Book | 1998 | 2018 | 2020 | 2008 crisis | 2022 rates |
|---|---:|---:|---:|---:|---:|
| aci-main | -9.4% (5) | -1.3% (0) | -16.5% (2) | -2.7% (9) | -5.4% (1) |
| aci-g02 | -9.7% (4) | -1.3% (0) | -14.9% (2) | -2.5% (9) | -6.2% (1) |
| aci-a05 | -6.5% (3) | -0.6% (0) | -10.9% (2) | -1.2% (2) | -3.4% (1) |
| aci-main-lag2 | -9.4% (5) | -1.3% (0) | -16.6% (2) | -2.7% (9) | -5.3% (1) |
| aci-static | -10.0% (5) | -1.1% (0) | -13.7% (2) | -2.7% (9) | -4.2% (1) |
| own_vol_70 | -8.6% (4) | -0.6% (0) | -12.7% (2) | -1.7% (5) | -3.0% (1) |
| ownvol-w@aci-main | -11.9% (6) | -1.1% (0) | -14.3% (2) | -2.7% (9) | -4.3% (1) |
| fixed@aci-main | -14.0% (7) | -3.8% (1) | -18.1% (2) | -1.5% (3) | -9.8% (2) |
| ownvol-w@aci-g02 | -11.9% (6) | -1.1% (0) | -14.3% (2) | -2.7% (9) | -4.3% (1) |
| fixed@aci-g02 | -14.0% (7) | -3.8% (1) | -18.1% (2) | -1.5% (3) | -9.8% (2) |
| ownvol-w@aci-a05 | -7.1% (3) | -0.5% (0) | -8.8% (2) | -1.3% (3) | -2.2% (1) |
| fixed@aci-a05 | -10.5% (5) | -2.7% (0) | -13.7% (2) | -0.6% (0) | -7.2% (1) |
| ownvol-w@aci-main-lag2 | -11.9% (6) | -1.1% (0) | -14.4% (2) | -2.7% (9) | -4.2% (1) |
| fixed@aci-main-lag2 | -14.0% (7) | -3.8% (1) | -18.0% (2) | -1.5% (3) | -9.8% (2) |

| Sharpe difference | d | SE | d/SE | p |
|---|---:|---:|---:|---:|
| aci-main - ownvol-w@aci-main | -0.000 | 0.027 | -0.01 | 0.490 |
| aci-g02 - ownvol-w@aci-g02 | -0.025 | 0.028 | -0.88 | 0.805 |
| aci-a05 - ownvol-w@aci-a05 | +0.003 | 0.030 | +0.10 | 0.453 |
| aci-main-lag2 - ownvol-w@aci-main-lag2 | -0.002 | 0.027 | -0.06 | 0.510 |
| aci-main - fixed@aci-main | +0.141 | 0.080 | +1.77 | 0.035 |
| aci-g02 - fixed@aci-g02 | +0.116 | 0.079 | +1.47 | 0.061 |
| aci-a05 - fixed@aci-a05 | +0.139 | 0.101 | +1.37 | 0.077 |
| aci-main-lag2 - fixed@aci-main-lag2 | +0.140 | 0.080 | +1.75 | 0.035 |
| aci-main - own_vol_70 | +0.045 | 0.039 | +1.13 | 0.120 |
| aci-main - aci-static | -0.002 | 0.021 | -0.10 | 0.525 |
| ownvol-w@aci-main - own_vol_70 | +0.045 | 0.029 | +1.57 | 0.057 |

| Bound (sleeve level) | Weeks | Miss rate | Crash weeks | Miss in crash weeks | Weeks at share 0 |
|---|---:|---:|---:|---:|---:|
| aci-main | 1475 | 9.7% | 34 | 20.6% | 0 |
| aci-g02 | 1475 | 10.0% | 34 | 20.6% | 0 |
| aci-a05 | 1475 | 4.7% | 34 | 14.7% | 0 |
| aci-main-lag2 | 1475 | 9.7% | 34 | 20.6% | 0 |
| aci-static | 1475 | 8.5% | 34 | 20.6% | 0 |

Matched own-vol k: ownvol-w@aci-main 0.1071, ownvol-w@aci-g02 0.1073, ownvol-w@aci-a05 0.0660, ownvol-w@aci-main-lag2 0.1071

## us US-A: 1930-07-01..1993-12-31

| Book | Share | Sharpe | Growth/yr | MDD | Breaches (rate) | Most in 13 wk | Worst week | Turnover/yr | Cost/yr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aci-main | 0.84 | 0.770 | 10.3% | 30.7% | 260 of 3313 (7.8%) | 6 | 11.3% | 0.41 | 0.02% |
| aci-g02 | 0.82 | 0.747 | 10.0% | 27.3% | 252 of 3313 (7.6%) | 6 | 15.7% | 0.75 | 0.04% |
| aci-a05 | 0.63 | 0.807 | 8.8% | 19.6% | 140 of 3313 (4.2%) | 5 | 6.8% | 0.47 | 0.02% |
| aci-main-lag2 | 0.84 | 0.771 | 10.4% | 30.8% | 259 of 3313 (7.8%) | 6 | 11.3% | 0.41 | 0.02% |
| aci-static | 0.89 | 0.753 | 10.5% | 34.5% | 281 of 3313 (8.5%) | 6 | 9.8% | 0.28 | 0.01% |
| own_vol_70 | 0.80 | 0.778 | 10.2% | 34.8% | 226 of 3313 (6.8%) | 5 | 10.0% | 0.24 | 0.01% |
| ownvol-w@aci-main | 0.84 | 0.766 | 10.2% | 27.9% | 258 of 3313 (7.8%) | 6 | 9.5% | 0.31 | 0.02% |
| fixed@aci-main | 0.84 | 0.668 | 10.0% | 32.9% | 282 of 3313 (8.5%) | 7 | 15.6% | 0.07 | 0.00% |
| ownvol-w@aci-g02 | 0.82 | 0.774 | 10.0% | 26.7% | 246 of 3313 (7.4%) | 6 | 9.0% | 0.33 | 0.02% |
| fixed@aci-g02 | 0.82 | 0.668 | 9.8% | 32.1% | 273 of 3313 (8.2%) | 7 | 15.2% | 0.07 | 0.00% |
| ownvol-w@aci-a05 | 0.63 | 0.806 | 8.7% | 18.9% | 138 of 3313 (4.2%) | 5 | 6.2% | 0.40 | 0.02% |
| fixed@aci-a05 | 0.63 | 0.670 | 8.4% | 25.1% | 165 of 3313 (5.0%) | 6 | 11.6% | 0.12 | 0.01% |
| ownvol-w@aci-main-lag2 | 0.84 | 0.768 | 10.2% | 27.8% | 258 of 3313 (7.8%) | 6 | 9.5% | 0.31 | 0.02% |
| fixed@aci-main-lag2 | 0.84 | 0.669 | 10.0% | 32.9% | 282 of 3313 (8.5%) | 7 | 15.6% | 0.07 | 0.00% |

Return inside each window (breaches in it):

| Book | 1987 | 1990 |
|---|---:|---:|
| aci-main | -19.6% (3) | -2.4% (1) |
| aci-g02 | -19.0% (3) | -2.2% (1) |
| aci-a05 | -15.1% (2) | -1.0% (0) |
| aci-main-lag2 | -19.6% (3) | -2.4% (1) |
| aci-static | -21.0% (3) | -3.0% (2) |
| own_vol_70 | -16.7% (2) | -1.8% (1) |
| ownvol-w@aci-main | -20.6% (3) | -2.9% (2) |
| fixed@aci-main | -24.6% (4) | -4.1% (2) |
| ownvol-w@aci-g02 | -19.6% (3) | -2.7% (2) |
| fixed@aci-g02 | -23.9% (4) | -3.9% (2) |
| ownvol-w@aci-a05 | -13.4% (2) | -1.2% (0) |
| fixed@aci-a05 | -18.5% (3) | -2.6% (2) |
| ownvol-w@aci-main-lag2 | -20.6% (3) | -2.9% (2) |
| fixed@aci-main-lag2 | -24.6% (4) | -4.1% (2) |

| Sharpe difference | d | SE | d/SE | p |
|---|---:|---:|---:|---:|
| aci-main - ownvol-w@aci-main | +0.004 | 0.021 | +0.21 | 0.413 |
| aci-g02 - ownvol-w@aci-g02 | -0.027 | 0.038 | -0.71 | 0.760 |
| aci-a05 - ownvol-w@aci-a05 | +0.002 | 0.017 | +0.09 | 0.449 |
| aci-main-lag2 - ownvol-w@aci-main-lag2 | +0.003 | 0.021 | +0.15 | 0.435 |
| aci-main - fixed@aci-main | +0.101 | 0.041 | +2.45 | 0.009 |
| aci-g02 - fixed@aci-g02 | +0.078 | 0.045 | +1.74 | 0.044 |
| aci-a05 - fixed@aci-a05 | +0.138 | 0.058 | +2.40 | 0.009 |
| aci-main-lag2 - fixed@aci-main-lag2 | +0.103 | 0.041 | +2.48 | 0.009 |
| aci-main - own_vol_70 | -0.008 | 0.027 | -0.31 | 0.619 |
| aci-main - aci-static | +0.017 | 0.017 | +1.01 | 0.164 |
| ownvol-w@aci-main - own_vol_70 | -0.013 | 0.032 | -0.39 | 0.648 |

| Bound (sleeve level) | Weeks | Miss rate | Crash weeks | Miss in crash weeks | Weeks at share 0 |
|---|---:|---:|---:|---:|---:|
| aci-main | 3129 | 9.9% | 22 | 27.3% | 0 |
| aci-g02 | 3129 | 10.0% | 22 | 27.3% | 0 |
| aci-a05 | 3129 | 4.9% | 22 | 13.6% | 0 |
| aci-main-lag2 | 3129 | 9.9% | 22 | 27.3% | 0 |
| aci-static | 3129 | 10.9% | 22 | 27.3% | 0 |

Matched own-vol k: ownvol-w@aci-main 0.0928, ownvol-w@aci-g02 0.0880, ownvol-w@aci-a05 0.0601, ownvol-w@aci-main-lag2 0.0928

## us US-B: 1994-01-01..2025-10-31

| Book | Share | Sharpe | Growth/yr | MDD | Breaches (rate) | Most in 13 wk | Worst week | Turnover/yr | Cost/yr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aci-main | 0.78 | 0.607 | 8.2% | 20.7% | 151 of 1661 (9.1%) | 6 | 10.6% | 0.44 | 0.02% |
| aci-g02 | 0.75 | 0.563 | 7.5% | 21.2% | 145 of 1661 (8.7%) | 6 | 11.3% | 0.75 | 0.04% |
| aci-a05 | 0.57 | 0.615 | 6.6% | 13.1% | 81 of 1661 (4.9%) | 6 | 6.6% | 0.41 | 0.02% |
| aci-main-lag2 | 0.78 | 0.607 | 8.2% | 20.7% | 151 of 1661 (9.1%) | 6 | 10.6% | 0.44 | 0.02% |
| aci-static | 0.78 | 0.628 | 8.5% | 19.4% | 150 of 1661 (9.0%) | 7 | 9.8% | 0.39 | 0.02% |
| own_vol_70 | 0.65 | 0.623 | 7.5% | 19.3% | 102 of 1661 (6.1%) | 6 | 8.1% | 0.26 | 0.01% |
| ownvol-w@aci-main | 0.78 | 0.629 | 8.5% | 19.4% | 151 of 1661 (9.1%) | 7 | 9.7% | 0.39 | 0.02% |
| fixed@aci-main | 0.78 | 0.604 | 8.7% | 21.9% | 163 of 1661 (9.8%) | 8 | 10.7% | 0.11 | 0.01% |
| ownvol-w@aci-g02 | 0.75 | 0.633 | 8.2% | 18.3% | 142 of 1661 (8.5%) | 7 | 9.2% | 0.39 | 0.02% |
| fixed@aci-g02 | 0.75 | 0.604 | 8.4% | 21.1% | 156 of 1661 (9.4%) | 8 | 10.3% | 0.12 | 0.01% |
| ownvol-w@aci-a05 | 0.57 | 0.629 | 6.8% | 13.0% | 79 of 1661 (4.8%) | 5 | 6.4% | 0.40 | 0.02% |
| fixed@aci-a05 | 0.57 | 0.603 | 7.1% | 16.2% | 93 of 1661 (5.6%) | 5 | 7.8% | 0.15 | 0.01% |
| ownvol-w@aci-main-lag2 | 0.78 | 0.629 | 8.5% | 19.4% | 151 of 1661 (9.1%) | 7 | 9.7% | 0.39 | 0.02% |
| fixed@aci-main-lag2 | 0.78 | 0.604 | 8.7% | 21.9% | 163 of 1661 (9.8%) | 8 | 10.7% | 0.11 | 0.01% |

Return inside each window (breaches in it):

| Book | 1998 | 2018 | 2020 | 2008 crisis | 2022 rates |
|---|---:|---:|---:|---:|---:|
| aci-main | -12.8% (5) | -12.0% (5) | -16.2% (2) | -5.4% (4) | -8.2% (3) |
| aci-g02 | -11.4% (4) | -12.2% (5) | -16.8% (2) | -4.6% (4) | -6.7% (3) |
| aci-a05 | -8.8% (3) | -7.5% (5) | -10.2% (2) | -2.4% (3) | -5.1% (1) |
| aci-main-lag2 | -12.8% (5) | -12.0% (5) | -16.2% (2) | -5.4% (4) | -8.2% (3) |
| aci-static | -13.8% (6) | -11.3% (5) | -15.1% (2) | -5.2% (4) | -7.5% (3) |
| own_vol_70 | -10.4% (4) | -9.1% (5) | -14.3% (2) | -3.5% (3) | -5.7% (3) |
| ownvol-w@aci-main | -13.9% (6) | -11.3% (5) | -15.1% (2) | -5.2% (4) | -7.4% (3) |
| fixed@aci-main | -17.1% (7) | -13.9% (5) | -16.2% (2) | -5.9% (4) | -8.4% (3) |
| ownvol-w@aci-g02 | -13.1% (6) | -10.6% (5) | -14.2% (2) | -4.8% (4) | -7.0% (3) |
| fixed@aci-g02 | -16.4% (7) | -13.3% (5) | -15.6% (2) | -5.6% (4) | -8.1% (3) |
| ownvol-w@aci-a05 | -9.0% (4) | -7.3% (5) | -10.0% (2) | -2.6% (3) | -4.7% (1) |
| fixed@aci-a05 | -12.4% (4) | -10.1% (5) | -11.9% (2) | -3.6% (3) | -6.0% (3) |
| ownvol-w@aci-main-lag2 | -13.9% (6) | -11.3% (5) | -15.1% (2) | -5.2% (4) | -7.4% (3) |
| fixed@aci-main-lag2 | -17.1% (7) | -13.9% (5) | -16.2% (2) | -5.9% (4) | -8.5% (3) |

| Sharpe difference | d | SE | d/SE | p |
|---|---:|---:|---:|---:|
| aci-main - ownvol-w@aci-main | -0.022 | 0.013 | -1.66 | 0.946 |
| aci-g02 - ownvol-w@aci-g02 | -0.071 | 0.029 | -2.43 | 0.993 |
| aci-a05 - ownvol-w@aci-a05 | -0.014 | 0.011 | -1.24 | 0.901 |
| aci-main-lag2 - ownvol-w@aci-main-lag2 | -0.022 | 0.013 | -1.66 | 0.946 |
| aci-main - fixed@aci-main | +0.003 | 0.047 | +0.06 | 0.493 |
| aci-g02 - fixed@aci-g02 | -0.041 | 0.055 | -0.75 | 0.770 |
| aci-a05 - fixed@aci-a05 | +0.011 | 0.061 | +0.19 | 0.447 |
| aci-main-lag2 - fixed@aci-main-lag2 | +0.003 | 0.047 | +0.06 | 0.493 |
| aci-main - own_vol_70 | -0.016 | 0.022 | -0.73 | 0.757 |
| aci-main - aci-static | -0.021 | 0.013 | -1.68 | 0.949 |
| ownvol-w@aci-main - own_vol_70 | +0.006 | 0.022 | +0.29 | 0.411 |

| Bound (sleeve level) | Weeks | Miss rate | Crash weeks | Miss in crash weeks | Weeks at share 0 |
|---|---:|---:|---:|---:|---:|
| aci-main | 1593 | 10.0% | 34 | 38.2% | 0 |
| aci-g02 | 1593 | 10.0% | 34 | 35.3% | 0 |
| aci-a05 | 1593 | 5.3% | 34 | 29.4% | 0 |
| aci-main-lag2 | 1593 | 10.0% | 34 | 38.2% | 0 |
| aci-static | 1593 | 9.9% | 34 | 41.2% | 0 |

Matched own-vol k: ownvol-w@aci-main 0.0945, ownvol-w@aci-g02 0.0891, ownvol-w@aci-a05 0.0624, ownvol-w@aci-main-lag2 0.0945

## ACI over the whole history (sanity: Gibbs-Candes bound)

| Data | Rule | alpha | Updates | Miss rate | Bound on abs(miss - alpha) |
|---|---|---:|---:|---:|---:|
| six | aci-main | 0.10 | 1527 | 9.9% | 0.119 |
| six | aci-g02 | 0.10 | 1527 | 10.0% | 0.030 |
| six | aci-a05 | 0.05 | 1527 | 4.8% | 0.125 |
| six | aci-main-lag2 | 0.10 | 1527 | 9.9% | 0.119 |
| six | aci-static | 0.10 | 1527 | 8.8% | inf |
| us | aci-main | 0.10 | 4775 | 10.0% | 0.038 |
| us | aci-g02 | 0.10 | 4775 | 10.0% | 0.010 |
| us | aci-a05 | 0.05 | 4775 | 5.0% | 0.040 |
| us | aci-main-lag2 | 0.10 | 4775 | 10.0% | 0.038 |
| us | aci-static | 0.10 | 4775 | 10.6% | inf |
