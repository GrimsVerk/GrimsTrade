# bsv-bar-1 results (statistics only; written by `research/lib/bsvbar1.py`)

Card `research/cards/bsv-bar-1.md`. Data: Baltussen, Swinkels and Van Vliet (2021),
doi 10.1016/j.jfineco.2021.06.030; dataset doi 10.25397/eur.14237024.v1 (CC BY 4.0).
Bars: pick z >= 4.72 (ONC end 3.27), mechanism z >= 3.18; cleaner negative:
d + 1.645 SE < +0.31. Annual Sharpe of monthly returns x sqrt(12).

## Candidates against trend on the same instruments (1x costs decide)

| Candidate | Comparator | Months | SR cand | SR comp | rho | d | SE | z (1x) | z gross | z 2x | d new sample | d replication | alpha IR (NW t) | Verdict | Negative |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| Momentum EQ | Trend EQ | 2602 (1800-01..2016-12) | +0.51 | +0.78 | +0.50 | -0.27 | 0.084 | -3.21 | -3.00 | -3.42 | -0.32 | +0.01 | +0.14 (+1.80) | fail | strong cleaner negative |
| Momentum FI | Trend FI | 2542 (1800-10..2016-12) | +0.12 | +0.48 | +0.33 | -0.36 | 0.081 | -4.43 | -4.02 | -4.84 | -0.36 | -0.37 | -0.04 (-0.54) | fail | strong cleaner negative |
| Momentum COM | Trend COM | 1658 (1878-03..2016-12) | +0.50 | +0.54 | +0.49 | -0.04 | 0.101 | -0.39 | -0.12 | -0.65 | +0.01 | -0.20 | +0.27 (+3.04) | fail | cleaner negative |
| Momentum FX | Trend FX | 2551 (1800-03..2016-12) | +0.22 | +0.35 | +0.66 | -0.13 | 0.063 | -2.03 | -1.70 | -2.37 | -0.11 | -0.31 | -0.01 (-0.22) | fail | strong cleaner negative |
| Value EQ | Trend EQ | 2602 (1800-01..2016-12) | +0.20 | +0.78 | -0.03 | -0.58 | 0.119 | -4.91 | -5.19 | -4.62 | -0.64 | -0.27 | +0.23 (+2.84) | fail | strong cleaner negative |
| Value FI | Trend FI | 1733 (1872-03..2016-12) | +0.18 | +0.61 | -0.05 | -0.43 | 0.121 | -3.58 | -3.98 | -3.18 | -0.47 | -0.28 | +0.21 (+1.97) | fail | strong cleaner negative |
| Value COM | Trend COM | 1637 (1878-03..2016-12) | +0.21 | +0.54 | -0.28 | -0.33 | 0.145 | -2.29 | -2.68 | -1.91 | -0.29 | -0.47 | +0.38 (+3.89) | fail | strong cleaner negative |
| Value FX | Trend FX | 1720 (1871-03..2016-12) | +0.07 | +0.40 | -0.27 | -0.33 | 0.133 | -2.49 | -2.73 | -2.25 | -0.36 | -0.22 | +0.18 (+2.03) | fail | strong cleaner negative |
| Carry EQ | Trend EQ | 2602 (1800-01..2016-12) | +0.57 | +0.78 | +0.05 | -0.21 | 0.118 | -1.79 | -1.94 | -1.65 | -0.29 | +0.25 | +0.53 (+6.72) | fail | strong cleaner negative |
| Carry FI | Trend FI | 2558 (1800-02..2016-12) | +0.50 | +0.48 | +0.05 | +0.01 | 0.095 | +0.15 | -0.12 | +0.42 | +0.03 | -0.11 | +0.47 (+7.34) | fail | cleaner negative |
| Carry COM | Trend COM | 1619 (1878-03..2016-12) | +0.20 | +0.55 | +0.21 | -0.35 | 0.127 | -2.73 | -2.96 | -2.50 | -0.36 | -0.31 | +0.08 (+0.92) | fail | strong cleaner negative |
| Carry FX | Trend FX | 2550 (1800-03..2016-12) | +0.47 | +0.35 | +0.05 | +0.12 | 0.116 | +1.04 | +0.89 | +1.18 | +0.13 | +0.00 | +0.45 (+5.42) | fail | undecided |
| Seasonal EQ | Trend EQ | 2602 (1800-01..2016-12) | +0.38 | +0.78 | +0.02 | -0.41 | 0.106 | -3.84 | -2.66 | -5.02 | -0.43 | -0.31 | +0.36 (+4.84) | fail | strong cleaner negative |
| Seasonal FI | Trend FI | 2539 (1800-10..2016-12) | +0.53 | +0.49 | -0.05 | +0.05 | 0.113 | +0.42 | +1.93 | -1.26 | +0.15 | -0.61 | +0.56 (+7.95) | fail | cleaner negative |
| Seasonal COM | Trend COM | 1643 (1879-01..2016-12) | +0.20 | +0.53 | +0.04 | -0.33 | 0.119 | -2.78 | -1.20 | -4.36 | -0.28 | -0.50 | +0.18 (+2.14) | fail | strong cleaner negative |
| Seasonal FX | Trend FX | 2542 (1800-03..2016-12) | +0.12 | +0.35 | +0.21 | -0.23 | 0.090 | -2.51 | -1.16 | -3.81 | -0.17 | -0.64 | +0.05 (+0.65) | fail | strong cleaner negative |
| BAB EQ | Trend EQ | 2602 (1800-01..2016-12) | +0.37 | +0.78 | +0.19 | -0.41 | 0.095 | -4.32 | -4.51 | -4.12 | -0.44 | -0.23 | +0.23 (+2.43) | fail | strong cleaner negative |
| BAB FI | Trend FI | 2541 (1800-10..2016-12) | +0.01 | +0.48 | +0.08 | -0.48 | 0.095 | -5.03 | -5.29 | -4.74 | -0.52 | -0.27 | -0.03 (-0.45) | fail | strong cleaner negative |
| BAB COM | Trend COM | 1657 (1878-04..2016-12) | +0.04 | +0.54 | -0.06 | -0.50 | 0.135 | -3.72 | -3.94 | -3.50 | -0.49 | -0.58 | +0.07 (+0.86) | fail | strong cleaner negative |
| BAB FX | Trend FX | 2174 (1801-04..2016-12) | +0.04 | +0.39 | +0.13 | -0.36 | 0.108 | -3.33 | -3.45 | -3.20 | -0.37 | -0.41 | -0.02 (-0.21) | fail | strong cleaner negative |
| Momentum MA | Trend MA | 2604 (1800-01..2016-12) | +0.56 | +0.90 | +0.55 | -0.35 | 0.072 | -4.81 | -4.12 | -5.50 | -0.35 | -0.34 | +0.08 (+1.08) | fail | strong cleaner negative |
| Value MA | Trend MA | 2602 (1800-01..2016-12) | +0.25 | +0.90 | -0.11 | -0.65 | 0.111 | -5.84 | -6.52 | -5.14 | -0.68 | -0.47 | +0.35 (+4.76) | fail | strong cleaner negative |
| Carry MA | Trend MA | 2604 (1800-01..2016-12) | +0.83 | +0.90 | +0.10 | -0.07 | 0.112 | -0.61 | -0.89 | -0.32 | -0.08 | -0.02 | +0.75 (+9.73) | fail | cleaner negative |
| Seasonal MA | Trend MA | 2604 (1800-01..2016-12) | +0.59 | +0.90 | +0.03 | -0.31 | 0.103 | -3.04 | -0.20 | -5.90 | -0.23 | -0.82 | +0.56 (+7.44) | fail | strong cleaner negative |
| BAB MA | Trend MA | 2604 (1800-01..2016-12) | +0.22 | +0.90 | +0.09 | -0.69 | 0.096 | -7.18 | -7.43 | -6.89 | -0.72 | -0.56 | +0.14 (+1.86) | fail | strong cleaner negative |
| combo-ew | trend-ew | 1642 (1880-03..2016-12) | +1.29 | +1.12 | +0.28 | +0.17 | 0.130 | +1.29 | +2.85 | -0.36 | +0.15 | +0.24 | +1.01 (+9.69) | fail | undecided |
| combo-iv | trend-iv | 1642 (1880-03..2016-12) | +1.01 | +1.07 | +0.27 | -0.06 | 0.123 | -0.46 | +1.09 | -2.03 | -0.15 | +0.22 | +0.75 (+7.47) | fail | cleaner negative |
| trend-plus-styles-ew | trend-ew | 1642 (1880-03..2016-12) | +1.49 | +1.12 | +0.63 | +0.37 | 0.098 | +3.80 | +5.50 | +1.86 | +0.38 | +0.35 | +1.01 (+9.71) | near | undecided |

## Comparators (1x costs)

| Series | Months | SR 1x | SR gross | Max DD |
|---|---:|---:|---:|---:|
| Trend EQ | 2604 (1800-01..2016-12) | +0.78 | +0.84 | 43.8% |
| Trend FI | 2604 (1800-01..2016-12) | +0.47 | +0.55 | 51.5% |
| Trend COM | 1666 (1878-03..2016-12) | +0.54 | +0.62 | 46.9% |
| Trend FX | 2602 (1800-03..2016-12) | +0.34 | +0.39 | 50.7% |
| Trend MA | 2604 (1800-01..2016-12) | +0.90 | +1.01 | 30.9% |
| trend-ew | 1642 (1880-03..2016-12) | +1.12 | +1.23 | 15.9% |
| trend-iv | 1642 (1880-03..2016-12) | +1.07 | +1.18 | 17.1% |
