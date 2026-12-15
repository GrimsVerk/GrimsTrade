# combine-xc-1 design (doses and coverage only, no return value), 2026-12-09 19:35 UTC

- W121: 18 markets, 22673 market-months, dose months 1900-05 .. 2022-12
- W126: 57 markets, 29547 market-months, dose months 1945-07 .. 2026-11
- W127: 84 markets, 14040 market-months, dose months 1998-12 .. 2022-11
- W128: 51 markets, 18660 market-months, dose months 1881-12 .. 2028-11

## Frame A: W121, W126, W127, W128

Rows 2501, markets 18, months 216, dose months 2002-12 .. 2022-11.
Markets: aus, aut, bel, can, che, deu, dnk, esp, fin, fra, gbr, irl, ita, jpn, nld, nor, nzl, swe.

Correlation of the two-way-demeaned signed doses:

| | W121 | W126 | W127 | W128 |
|---|---|---|---|---|
| W121 | +1.000 | -0.047 | -0.171 | -0.052 |
| W126 | -0.047 | +1.000 | -0.045 | -0.083 |
| W127 | -0.171 | -0.045 | +1.000 | +0.151 |
| W128 | -0.052 | -0.083 | +0.151 | +1.000 |

Mean off-diagonal -0.041; effective components K/(1+(K-1)c) 4.57.
- N_eff EW combination: markets 18, mean pairwise corr -0.060, M_eff 24.14, participation ratio 6.03, median acf1 0.939, years 20.0, cap 122, N_eff 122 (corr) / 121 (PR)
- N_eff W121: markets 18, mean pairwise corr -0.038, M_eff 16.22, participation ratio 4.28, median acf1 0.973, years 20.0, cap 46, N_eff 46 (corr) / 46 (PR)
- N_eff W126: markets 18, mean pairwise corr 0.077, M_eff 6.03, participation ratio 3.56, median acf1 0.780, years 20.0, cap 312, N_eff 121 (corr) / 71 (PR)
- N_eff W127: markets 18, mean pairwise corr -0.055, M_eff 21.81, participation ratio 5.19, median acf1 0.971, years 20.0, cap 45, N_eff 45 (corr) / 45 (PR)
- N_eff W128: markets 18, mean pairwise corr -0.053, M_eff 20.73, participation ratio 4.95, median acf1 0.974, years 20.0, cap 41, N_eff 41 (corr) / 41 (PR)
- Expanding-window combination: forecasts need 60 earlier dose months; rows with a forecast 1766 (counted with a zero outcome, presence only).

## Frame B: W126, W127, W128

Rows 5613, markets 43, months 276, dose months 1998-12 .. 2022-11.
Markets: arg, aus, aut, bel, bra, can, che, chl, chn, col, cze, deu, dnk, esp, est, fin, fra, gbr, grc, hkg, hrv, hun, idn, ind, irl, isl, ita, jpn, kor, lux, mex, mys, nld, nor, nzl, per, pol, prt, rus, svn, swe, tha, usa.

Correlation of the two-way-demeaned signed doses:

| | W126 | W127 | W128 |
|---|---|---|---|
| W126 | +1.000 | +0.013 | -0.028 |
| W127 | +0.013 | +1.000 | +0.147 |
| W128 | -0.028 | +0.147 | +1.000 |

Mean off-diagonal +0.044; effective components K/(1+(K-1)c) 2.76.
- N_eff EW combination: markets 36, mean pairwise corr -0.025, M_eff 33.07, participation ratio 9.46, median acf1 0.916, years 24.0, cap 291, N_eff 291 (corr) / 227 (PR)
- N_eff W126: markets 36, mean pairwise corr 0.022, M_eff 13.39, participation ratio 5.76, median acf1 0.823, years 24.0, cap 581, N_eff 321 (corr) / 138 (PR)
- N_eff W127: markets 36, mean pairwise corr -0.039, M_eff 59.11, participation ratio 7.30, median acf1 0.971, years 24.0, cap 88, N_eff 88 (corr) / 88 (PR)
- N_eff W128: markets 36, mean pairwise corr 0.019, M_eff 13.90, participation ratio 7.36, median acf1 0.973, years 24.0, cap 84, N_eff 84 (corr) / 84 (PR)
- Expanding-window combination: forecasts need 60 earlier dose months; rows with a forecast 5036 (counted with a zero outcome, presence only).
