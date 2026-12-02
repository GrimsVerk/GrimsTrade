# W62 `cycle-sync` result (wide-36)

Card: `research/cards/wide-36.md`. Code: `research/lib/wide36.py`. JST R6 (CC BY-NC-SA
4.0): statistics only.

## Smoothing screen (`smoothscreen1` on annual log `rgdpmad` levels: statistics of log growth)

| Country | 1871-1913 | 1914-1949 | 1950-1984 | 1985-2020 |
|---|---|---|---|---|
| AUS | raw (-; acf1 -0.32) | smoothed (1a 1c 3a; acf1 +0.64) | raw (-; acf1 +0.09) | raw (-; acf1 +0.33) |
| BEL | raw (-; acf1 -0.36) | raw (-; acf1 +0.19) | raw (-; acf1 +0.12) | raw (-; acf1 +0.10) |
| CAN | raw (-; acf1 -0.09) | smoothed (1b 1c 3a; acf1 +0.43) | raw (-; acf1 +0.07) | mild (3a; acf1 +0.30) |
| CHE | raw (-; acf1 +0.08) | raw (-; acf1 -0.22) | raw (-; acf1 +0.25) | raw (-; acf1 +0.22) |
| DEU | raw (-; acf1 +0.05) | raw (-; acf1 +0.23) | smoothed (1b 1c 3a; acf1 +0.49) | raw (-; acf1 -0.18) |
| DNK | raw (-; acf1 -0.26) | raw (-; acf1 +0.02) | raw (-; acf1 -0.15) | raw (-; acf1 +0.24) |
| ESP | raw (-; acf1 -0.07) | raw (-; acf1 +0.16) | raw (-; acf1 +0.22) | smoothed (1b 3a; acf1 +0.41) |
| FIN | raw (-; acf1 +0.06) | raw (-; acf1 +0.24) | raw (-; acf1 +0.19) | mild (3a; acf1 +0.41) |
| FRA | raw (-; acf1 -0.36) | raw (-; acf1 +0.24) | smoothed (1c 3a; acf1 +0.38) | raw (-; acf1 +0.14) |
| GBR | raw (-; acf1 +0.18) | raw (-; acf1 +0.39) | raw (-; acf1 +0.08) | mild (3a; acf1 +0.30) |
| ITA | raw (-; acf1 +0.19) | raw (-; acf1 +0.39) | raw (-; acf1 +0.24) | mild (3a; acf1 +0.30) |
| JPN | raw (-; acf1 -0.39) | raw (-; acf1 +0.04) | smoothed (1a 1b 1c 3a; acf1 +0.62) | raw (-; acf1 +0.23) |
| NLD | raw (-; acf1 -0.25) | raw (-; acf1 +0.19) | raw (-; acf1 +0.20) | mild (3a; acf1 +0.33) |
| NOR | mild (3a; acf1 +0.38) | raw (-; acf1 -0.00) | raw (-; acf1 +0.06) | smoothed (1a 1b 1c 3a; acf1 +0.57) |
| PRT | raw (-; acf1 -0.04) | raw (-; acf1 -0.39) | raw (-; acf1 +0.28) | smoothed (1b 1c 3a; acf1 +0.43) |
| SWE | raw (-; acf1 -0.37) | raw (-; acf1 +0.17) | raw (-; acf1 +0.32) | raw (-; acf1 +0.22) |
| USA | raw (-; acf1 -0.27) | mild (3a; acf1 +0.45) | raw (-; acf1 +0.05) | raw (-; acf1 +0.28) |

Countries `smoothed` in 1950-2020: DEU, ESP, FRA, JPN, NOR, PRT.

## Dry run (counts only)

- Dose years 1901-2020 contiguous (120); gate rows 69 (dose years 1950-2018); markets per outcome year 1952-2020 min 15, max 16.
- D: mean 0.493, SD 0.210, lag-1 acf 0.42 (surrogates shown only); |end - start| / SD 4.55 -> iaaft; random-phase floor sqrt(pi/68) = 0.215.

## Result

- **Gate: b -0.016 log points per unit of D (-0.33% per SD of 0.204), NW t -0.21, 69 rows; rank of t 26 of 41 earlier-dose calendars and 20 of 41 iaaft surrogates (shown only): FAIL.**
- Shown: rank among 40 `phase` surrogates 23 of 41.
- Shifted null: SD 1.11, |t| >= 2 5%, 5/50/95% -1.70/+0.37/+1.76, extremes -2.12/+3.08.
- iaaft null: SD 1.32, |t| >= 2 10%, 5/50/95% -2.44/-0.28/+1.21, extremes -4.31/+1.99.
- phase null: SD 0.98, |t| >= 2 2%, 5/50/95% -1.36/+0.09/+1.79, extremes -2.10/+1.99.
- Shifted t by k: 3:+0.47, 4:-0.73, 5:-0.74, 6:-0.74, 7:+0.90, 8:-0.39, 9:+0.96, 10:+1.87, 11:+0.75, 12:-0.57, 13:+0.87, 14:-0.09, 15:-0.97, 16:-0.70, 17:+0.27, 18:+0.01, 19:+1.65, 20:+3.08, 21:+1.01, 22:+1.40, 23:+1.23, 24:-2.12, 25:-0.58, 26:+0.91, 27:+1.00, 28:-0.16, 29:-0.01, 30:-0.58, 31:-0.62, 32:-0.58, 33:+1.46, 34:+0.80, 35:+0.61, 36:+1.02, 37:+0.62, 38:+0.73, 39:+1.76, 40:-0.57, 41:-1.95, 42:-1.68.
- R62 not run (the gate did not pass).

## Shown cells (not gating)

| Cell | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-0.016** | **-0.21** | **69** |
| No controls | +0.003 | +0.04 | 69 |
| Without gbar | +0.036 | +0.45 | 69 |
| 3-year mean of r | +0.048 | +0.35 | 69 |
| r minus its past 10-year mean | -0.036 | -0.44 | 69 |
| Look-ahead reference: two-sided band-pass Hilbert phases (NOT as-known) | -0.076 | -0.94 | 69 |
| Concordance: mean pairwise corr of x over t-9..t | -0.008 | -0.09 | 69 |
| Outcome year t+1 (half a year of look-ahead) | -0.033 | -0.21 | 69 |
| Real total return outcome | -0.027 | -0.33 | 69 |
| Dose years 1950-1983 | -0.108 | -1.21 | 34 |
| Dose years 1984-2018 | +0.048 | +0.43 | 35 |
| Without outcome years 2008-2010 | -0.002 | -0.02 | 66 |
| Without screen-smoothed countries (11 left) | +0.083 | +0.99 | 69 |

- Feedback: D(t) on Y(t): b -0.240, t -1.56; on Y(t-1): b -0.245, t -1.52 (dose years 1950-2018).
- corr(D, gbar) on gate years -0.45; D mean on gate years 0.541.
