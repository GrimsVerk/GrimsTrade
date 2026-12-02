# W65 `fincycle-sync` result (wide-38)

Card: `research/cards/wide-38.md`. Code: `research/lib/wide38.py`. JST R6 (CC BY-NC-SA
4.0): statistics only.

## Smoothing screen (`smoothscreen1` on annual tloans/gdp levels, gaps bridged: statistics of log changes)

| Country | 1881-1913 | 1914-1949 | 1950-1984 | 1985-2017 |
|---|---|---|---|---|
| AUS | smoothed (1c; acf1 +0.38) | smoothed (1c; acf1 +0.31) | raw (-; acf1 +0.00) | raw (-; acf1 +0.32) |
| CAN | raw (-; acf1 -0.22) | raw (-; acf1 +0.31) | raw (-; acf1 +0.13) | smoothed (1b 1c; acf1 +0.41) |
| CHE | raw (-; acf1 -0.23) | smoothed (1c; acf1 +0.27) | raw (-; acf1 +0.41) | raw (-; acf1 +0.17) |
| DEU | raw (-; acf1 +0.19) | smoothed (1a 1b 1c 1d 3a; acf1 +0.55) | mild (3a; acf1 +0.20) | smoothed (1c; acf1 +0.09) |
| DNK | smoothed (1b 3a; acf1 +0.49) | raw (-; acf1 +0.01) | mild (3a; acf1 +0.30) | smoothed (1a 1b 1c 3a; acf1 +0.65) |
| FIN | raw (-; acf1 -0.06) | raw (-; acf1 +0.30) | raw (-; acf1 +0.16) | smoothed (1a 1b 1c 3a; acf1 +0.61) |
| GBR | raw (-; acf1 -0.08) | raw (-; acf1 +0.28) | raw (-; acf1 +0.34) | smoothed (1a 1b 1c 3a; acf1 +0.69) |
| ITA | smoothed (1b 1c; acf1 +0.43) | raw (-; acf1 +0.32) | smoothed (1a 1b 1c 3a; acf1 +0.59) | smoothed (1b 1c 3a; acf1 +0.40) |
| JPN | raw (-; acf1 -0.16) | raw (-; acf1 +0.33) | mild (3a; acf1 +0.44) | raw (-; acf1 +0.28) |
| NOR | raw (-; acf1 +0.28) | raw (-; acf1 +0.28) | raw (-; acf1 -0.24) | raw (-; acf1 +0.21) |
| SWE | raw (-; acf1 +0.17) | raw (-; acf1 -0.04) | raw (-; acf1 +0.18) | smoothed (1a 1b 1c 3a; acf1 +0.60) |
| USA | raw (-; acf1 -0.18) | smoothed (1a 3a; acf1 +0.57) | smoothed (1b 1c; acf1 +0.34) | smoothed (1a 1b 1c 3a; acf1 +0.76) |

Countries `smoothed` in 1950-2017: CAN, DEU, DNK, FIN, GBR, ITA, SWE, USA.

## Dry run (counts only)

- Dose years 1910-2017 contiguous (108; first defined 1910); gate rows 66 (dose years 1952-2017); markets per outcome year 1954-2019 min 15, max 16; replication outcome years with >= 8 markets 22.
- D: mean 0.493, SD 0.194, lag-1 acf 0.65; |end - start| / SD 0.43; random-phase floor sqrt(pi/48) = 0.256.
- W65 regime check: n/a (55 rows before 2009-01-01, 11 from it; needs 24 a side).

## Result

- **Gate: b +0.117 log points per unit of D (+2.19% per SD of 0.187), NW t +1.13, 66 rows; rank of t 5 of 41 earlier-dose calendars and 7 of 41 IAAFT surrogates (both gating): FAIL.**
- Shown: rank among 40 phase surrogates 9 of 41.
- Shifted null: SD 1.05, |t| >= 2 2%, 5/50/95% -1.60/-0.35/+1.43, extremes -1.94/+2.67.
- IAAFT null: SD 1.17, |t| >= 2 15%, 5/50/95% -2.07/-0.07/+2.05, extremes -2.54/+2.37.
- Phase null: SD 1.13, |t| >= 2 5%, 5/50/95% -1.76/+0.23/+1.64, extremes -2.01/+2.14.
- Shifted t by k: 3:+0.47, 4:-0.81, 5:+0.64, 6:+1.74, 7:+1.29, 8:+1.00, 9:+0.51, 10:-0.34, 11:-0.42, 12:-0.57, 13:+0.17, 14:+0.84, 15:+0.50, 16:+2.67, 17:+0.46, 18:-1.31, 19:-1.38, 20:-1.27, 21:-0.84, 22:+0.20, 23:-0.06, 24:-1.28, 25:-1.39, 26:-0.67, 27:-0.36, 28:-1.68, 29:-0.75, 30:-0.56, 31:+1.04, 32:+1.41, 33:+0.27, 34:-0.97, 35:-0.25, 36:-1.44, 37:-1.60, 38:-1.94, 39:-0.57, 40:+0.67, 41:+0.64, 42:-0.40.
- R65 not run (the gate did not pass).

## Shown cells (not gating)

| Cell | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+0.117** | **+1.13** | **66** |
| No controls | +0.000 | +0.00 | 66 |
| Without cbar | +0.092 | +0.91 | 66 |
| Outcome: world equity excess over bills | +0.131 | +1.16 | 66 |
| Outcome year t+1 (half a year of look-ahead) | +0.089 | +0.91 | 66 |
| House-price synchronisation (10 countries; cbar from house cycles) | -0.146 | -1.55 | 66 |
| 8 countries without credit gaps | +0.011 | +0.11 | 66 |
| Crash-reading dose: Re of the order parameter (mean cos theta) | -0.178 | -1.66 | 66 |
| Look-ahead reference: two-sided band-pass (8-20 y) Hilbert phases (NOT as-known) | +0.060 | +0.51 | 66 |
| Dose years 1952-1984 | -0.009 | -0.07 | 33 |
| Dose years 1985-2017 | +0.055 | +0.24 | 33 |
| Without outcome years 2008-2010 | +0.121 | +1.24 | 63 |
| Without screen-smoothed countries (4 left) | +0.145 | +1.41 | 66 |

- Feedback: D(t) on Y(t): b +0.118, t +1.22; on Y(t-1): b +0.174, t +1.83 (dose years 1952-2017).
- Channel check (dose years 1910-2015): corr(D(t), number of the 12 with a JST crisis start in t+1..t+3) +0.03; same for Re +0.30.
- corr(D, gbar) -0.01, corr(D, cbar) +0.11 on gate years; D mean on gate years 0.445.
