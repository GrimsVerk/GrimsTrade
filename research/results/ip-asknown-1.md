# ip-asknown-1: W83 `slow-variance-load` outside the US on industrial production as known (card research/cards/ip-asknown-1.md)

Code `research/lib/ipasknown1.py`, one real run. Statistics only. Sources: Real-Time Historical Database for the OECD, Federal Reserve Bank of Dallas, underlying data OECD Main Economic Indicators; Jensen, Kelly and Pedersen country market returns, daily, vw_cap (CC BY-NC 4.0). sha256 of every file checked against its cache manifest.

## Panel and dry-run lines

- countries entering (17): AUS 120, AUT 96, BEL 101, CAN 147, CHE 131, DEU 147, ESP 140, FRA 144, GBR 147, GRC 69, IRL 45, ITA 147, JPN 147, NLD 144, NOR 113, PRT 84, SWE 112; left out (< 24 rows): LUX 0
- gate rows 2034, months 1986-11 .. 1999-01 (147 distinct); US cell rows 147
- months in the row span without an as-known dose (stale or skipped issue): AUS 27, AUT 15, BEL 15, CHE 3, FRA 3, GRC 3, NLD 3, PRT 6
- dose age at entry (end of m+1 minus L's end month, months): {3: 51, 4: 51, 5: 51, 6: 554, 7: 557, 8: 558, 9: 69, 10: 70, 11: 73}
- dose on gate rows: mean +2.32, SD 4.22 pp; pooled lag-1 acf 0.927 (gating surrogates: True)
- end gap |end - start| / SD per country on 1977-01 .. 1999-01: median 0.98 (min 0.01, max 4.54); family phase
- dependence: mean pairwise cross-country dose corr +0.29 (136 pairs); N_eff per month 17 / (1 + 16 rho) = 3.0; DK by month: about 147 months, 49 non-overlapping quarters
- shifted calendars: rows min 1977, max 2002
- corr(G, rv12) pooled +0.071
- regime line at 1993-01 (shown; rule (b) out of scope): Delta_x -0.03, Delta_y -0.50
- smoothing screen (last-print quarterly ln IP changes): AUS stale, AUT raw, BEL stale, CAN mild, CHE stale, DEU stale, ESP raw, FRA stale, GBR stale, GRC raw, IRL raw, ITA raw, JPN smoothed, NLD stale, NOR stale, PRT raw, SWE stale

## Gate

- **b +0.0016 ln-variance units per point of G (+0.0069 per SD 4.22), DK t +0.24 (predicted b < 0), 2034 rows; rank of -t 32 of 41 earlier-dose calendars, 24 of 41 multivariate phase surrogates (gating: True). Pass: False.**
- Shown, not gating: rank of -t among 40 multivariate iaaft surrogates: 27 of 41.

## Nulls

- Earlier-dose calendars: SD 1.76, share abs t >= 2 0.33, 5% -2.27, median -0.58, 95% +3.57, min -2.42, max +3.84.
- phase surrogates: SD 1.93, share abs t >= 2 0.35, 5% -2.06, median +0.02, 95% +3.56, min -3.11, max +4.02.
- iaaft surrogates: SD 1.36, share abs t >= 2 0.12, 5% -1.90, median -0.06, 95% +2.34, min -2.26, max +3.99.
- Shifted t_k: 25: +3.84, 27: +3.74, 29: +3.56, 31: +3.26, 33: +3.11, 35: +2.56, 37: +2.14, 39: +0.78, 41: -0.10, 43: -0.44, 45: -1.07, 47: -1.62, 49: -2.11, 51: -1.48, 53: -1.13, 55: -1.33, 57: -0.99, 59: -0.48, 61: -0.47, 63: -0.58, 65: -1.25, 67: -1.69, 69: -2.26, 71: -2.42, 73: -2.17, 75: -2.34, 77: -2.03, 79: -0.89, 81: -0.63, 83: -0.40, 85: -0.31, 87: -0.58, 89: -0.76, 91: -0.70, 93: +0.30, 95: +0.23, 97: +0.21, 99: +0.01, 101: -0.44, 103: -1.09

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1a. Horizon 1 month (DK 0) | -0.0001 | -0.02 | 2034 |
| 1b. Horizon 6 months (DK 6) | -0.0002 | -0.02 | 2020 |
| 2. No rv12 | +0.0019 | +0.27 | 2034 |
| 3. No controls (country dummies kept) | +0.0085 | +0.88 | 2034 |
| 4a. Rows <= 1992-12 | +0.0031 | +0.28 | 874 |
| 4b. Rows >= 1993-01 | +0.0032 | +0.34 | 1160 |
| 6. Last print in the database as the dose (same L; not as known) | -0.0076 | -1.20 | 2034 |
| 7a. Without rows whose outcome touches 1987-10 .. 1987-12 | +0.0024 | +0.37 | 1986 |
| 7b. Without rows whose outcome touches 1998-08 .. 1998-10 | -0.0024 | -0.39 | 1949 |
| 9. Level outcome RV (not log) | +0.7541 | +0.85 | 2034 |
| 10. Return cell: excess return m+2..m+4 (%), controls c12, c1, rv | -0.0426 | -0.26 | 2034 |
| 11a. Month dummies added (cross-country slope only) | +0.0038 | +1.12 | 2034 |
| 11c. US alone (MEI as-known IP, JKP US daily; NW 3) | -0.0286 | -0.84 | 147 |
| 11b. Per-country slopes (t; NW 3): 7 of 17 negative | | | |

Per-country t: AUS +0.31, AUT +1.08, BEL +2.76, CAN +0.40, CHE +0.74, DEU +1.34, ESP -0.82, FRA +0.85, GBR -1.94, GRC -0.34, IRL +3.42, ITA -1.06, JPN -0.77, NLD +0.42, NOR -0.31, PRT +0.52, SWE -2.46.
