# W71 `contraction-prevalence` result (wide-43)

Card: `research/cards/wide-43.md`. Code: `research/lib/wide43.py`. JST R6 (CC BY-NC-SA
4.0): statistics only.

## Smoothing screen (`smoothscreen1` on annual first differences of `unemp`, unbridged: missing years stay NaN; '-' = fewer than 8 years)

| Country | 1871-1913 | 1914-1949 | 1950-1984 | 1985-2020 |
|---|---|---|---|---|
| AUS | short (-; acf1 +0.41) | smoothed (1c; acf1 +0.44) | raw (-; acf1 -0.09) | raw (-; acf1 +0.37) |
| BEL | - | raw (-; acf1 +0.35) | smoothed (1a 1c 3a; acf1 +0.61) | raw (-; acf1 +0.33) |
| CAN | - | smoothed (1c 2; acf1 +0.33) | raw (-; acf1 +0.00) | raw (-; acf1 +0.23) |
| CHE | - | raw (-; acf1 +0.33) | stale (2; acf1 +0.18) | raw (-; acf1 +0.27) |
| DEU | raw (-; acf1 -0.38) | raw (-; acf1 +0.08) | smoothed (1c; acf1 +0.42) | smoothed (1a 1c 3a; acf1 +0.55) |
| DNK | raw (-; acf1 +0.07) | raw (-; acf1 -0.01) | raw (-; acf1 +0.22) | raw (-; acf1 +0.17) |
| ESP | - | short (-; acf1 +0.29) | smoothed (1a 1b 1c 2 3a; acf1 +0.69) | smoothed (1a 1b 1c 3a; acf1 +0.60) |
| FIN | - | short (-; acf1 +0.02) | stale (2; acf1 +0.27) | smoothed (1a 1b 1c; acf1 +0.61) |
| FRA | short (-; acf1 +0.07) | short (-; acf1 +0.01) | smoothed (1c; acf1 +0.22) | raw (-; acf1 +0.24) |
| GBR | raw (-; acf1 +0.22) | raw (-; acf1 +0.01) | stale (2; acf1 +0.27) | smoothed (1a 3a; acf1 +0.50) |
| ITA | - | raw (-; acf1 +0.26) | smoothed (1c 2; acf1 +0.14) | smoothed (1b 1c 3a; acf1 +0.44) |
| JPN | - | short (-; acf1 +0.24) | stale (2; acf1 +0.10) | smoothed (1c 2 3a; acf1 +0.45) |
| NLD | raw (-; acf1 +0.13) | smoothed (1c; acf1 +0.39) | raw (-; acf1 +0.47) | smoothed (1a 3a; acf1 +0.50) |
| NOR | short (-; acf1 -0.01) | raw (-; acf1 +0.12) | raw (-; acf1 +0.07) | raw (-; acf1 +0.28) |
| SWE | - | stale (2; acf1 +0.06) | stale (2; acf1 +0.16) | smoothed (1a 1c; acf1 +0.51) |
| USA | raw (-; acf1 +0.04) | stale (2; acf1 +0.37) | stale (2; acf1 -0.04) | raw (-; acf1 +0.04) |

Countries `smoothed` in 1950-1984 or 1985-2020: BEL, DEU, ESP, FIN, FRA, GBR, ITA, JPN, NLD, SWE.

## Dry run (counts only)

- Gate rows 66 (dose years 1951-2016).
- Countries with a flag per gate dose year: min 16, max 16; B defined without a gap from 1905 (first dose year 1905).
- Bridged years used: 0.
- B on 1951-2016: mean 0.464, SD 0.266, lag-1 acf 0.38 (< 0.8: IAAFT shown only); |end - start| / SD 0.23.
- Shifted placebo rows (k 3-42): min 66, max 66.
- Echo rho_k = corr(B(t), B(t-k)) on the gate rows: 3:-0.12, 4:-0.00, 5:-0.06, 6:-0.09, 7:-0.04, 8:+0.06, 9:+0.18, 10:+0.13, 11:+0.03, 12:+0.04, 13:-0.12, 14:-0.11, 15:-0.07, 16:+0.08, 17:+0.02, 18:+0.11, 19:+0.02, 20:+0.02, 21:+0.06, 22:-0.01, 23:-0.25, 24:-0.34, 25:-0.02, 26:+0.21, 27:+0.16, 28:+0.00, 29:-0.21, 30:-0.08, 31:+0.03, 32:-0.15, 33:-0.23, 34:-0.13, 35:-0.02, 36:-0.05, 37:-0.01, 38:-0.00, 39:-0.15, 40:-0.23, 41:-0.16, 42:-0.01.
- W71 regime check: n/a (56 rows before 2009-01-01, 10 from it; needs 24 a side).
- Era line (descriptive, cut 1974-01-01): W71 regime check: dose from-1974 shift +0.26 SD, outcome +0.02 SD, r_break +0.001; favours b > 0, predicted b > 0: no flag.
- Era means (descriptive): rows before 1974 21 (B 0.417, y +0.0456), from 1974 45 (B 0.486, y +0.0475).

## Result

- **Gate: b +0.106 log points a year per unit of B (+2.83% a year per SD of 0.266), NW t +1.58, 66 rows; rank of t 4 of 41 earlier-dose calendars and 4 of 41 IAAFT surrogates (shifted gating, IAAFT shown (acf rule)): FAIL.**
- Shown: rank among 40 phase surrogates 11 of 41.
- Shifted null: SD 1.07, |t| >= 2 8%, 5/50/95% -1.66/-0.01/+1.62, extremes -2.65/+2.75.
- IAAFT null: SD 1.14, |t| >= 2 2%, 5/50/95% -1.70/+0.42/+1.82, extremes -2.85/+1.93.
- Phase null: SD 1.71, |t| >= 2 28%, 5/50/95% -2.27/+0.06/+3.03, extremes -3.71/+3.32.
- Shifted t by k (rows): 3:+0.29 (66), 4:-1.62 (66), 5:-1.11 (66), 6:-0.65 (66), 7:-0.20 (66), 8:-0.24 (66), 9:+0.42 (66), 10:+0.57 (66), 11:+0.66 (66), 12:-0.35 (66), 13:-0.31 (66), 14:-0.70 (66), 15:-1.23 (66), 16:-1.23 (66), 17:-0.55 (66), 18:+0.35 (66), 19:+2.75 (66), 20:+1.40 (66), 21:+0.22 (66), 22:-1.58 (66), 23:-0.76 (66), 24:-0.24 (66), 25:+0.04 (66), 26:+0.03 (66), 27:+0.23 (66), 28:+0.03 (66), 29:+0.27 (66), 30:-0.00 (66), 31:-0.01 (66), 32:-0.52 (66), 33:+0.07 (66), 34:+0.24 (66), 35:+1.10 (66), 36:+1.60 (66), 37:+1.92 (66), 38:+0.72 (66), 39:-0.34 (66), 40:-1.58 (66), 41:-2.65 (66), 42:-2.33 (66).
- R71 not run (W71 did not pass): no b or t on dose years 1905-1934 was computed (carded).

## Shown cells (not gating)

| Cell | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+0.106** | **+1.58** | **66** |
| 1. With the mean eq_dp of t+1 as a control | +0.082 | +1.23 | 66 |
| 2. No controls | +0.093 | +1.96 | 66 |
| 3. One-year outcome Y(t+2) (NW 2) | +0.132 | +1.09 | 66 |
| 4. One-year outcome Y(t+1), controls Y(t), Y(t-1), gbar(t) (NW 2; 1-2 months of look-ahead in the dose and gbar, see card) | +0.186 | +1.69 | 66 |
| 5. Dose: cross-country mean change of unemp (pp), same 16 | +0.057 | +1.75 | 66 |
| 6. Dose: all 18 countries (PRT, IRL join) | +0.111 | +1.64 | 66 |
| 7. Without the gbar control | +0.112 | +2.08 | 66 |
| 8. Dose years 1951-1983 | -0.077 | -0.96 | 33 |
| 8. Dose years 1984-2016 | +0.241 | +3.53 | 33 |
| 9. Without post-1950 screen-smoothed countries (6 left) | +0.070 | +1.13 | 66 |

- 10. Channel check (dose years 1951-2016): corr(B(t), gbar(t)) -0.53.
