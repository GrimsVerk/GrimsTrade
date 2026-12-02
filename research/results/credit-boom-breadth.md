# W68 `credit-boom-breadth` result (wide-41)

Card: `research/cards/wide-41.md`. Code: `research/lib/wide41.py`. JST R6 (CC BY-NC-SA
4.0): statistics only.

## Smoothing screen (`smoothscreen1` on annual tloans/gdp levels, unbridged: missing years stay NaN)

| Country | 1871-1913 | 1914-1949 | 1950-1984 | 1985-2017 |
|---|---|---|---|---|
| AUS | smoothed (1c; acf1 +0.30) | smoothed (1c; acf1 +0.30) | raw (-; acf1 +0.00) | raw (-; acf1 +0.32) |
| CAN | raw (-; acf1 -0.28) | raw (-; acf1 +0.31) | raw (-; acf1 +0.13) | smoothed (1b 1c; acf1 +0.41) |
| CHE | raw (-; acf1 +0.19) | smoothed (1c; acf1 +0.27) | raw (-; acf1 +0.41) | raw (-; acf1 +0.17) |
| DEU | raw (-; acf1 +0.07) | smoothed (1b 1c; acf1 +0.33) | mild (3a; acf1 +0.20) | smoothed (1c; acf1 +0.09) |
| DNK | smoothed (1b 1c 3a; acf1 +0.47) | raw (-; acf1 +0.01) | mild (3a; acf1 +0.30) | smoothed (1a 1b 1c 3a; acf1 +0.65) |
| FIN | raw (-; acf1 -0.03) | raw (-; acf1 +0.30) | raw (-; acf1 +0.16) | smoothed (1a 1b 1c 3a; acf1 +0.61) |
| GBR | raw (-; acf1 -0.08) | raw (-; acf1 +0.28) | raw (-; acf1 +0.34) | smoothed (1a 1b 1c 3a; acf1 +0.69) |
| ITA | raw (-; acf1 +0.14) | raw (-; acf1 +0.32) | smoothed (1a 1b 1c 3a; acf1 +0.59) | smoothed (1b 1c 3a; acf1 +0.40) |
| JPN | raw (-; acf1 +0.26) | raw (-; acf1 +0.07) | mild (3a; acf1 +0.44) | raw (-; acf1 +0.28) |
| NOR | raw (-; acf1 +0.29) | raw (-; acf1 +0.23) | raw (-; acf1 -0.24) | raw (-; acf1 +0.21) |
| SWE | smoothed (1c; acf1 +0.26) | raw (-; acf1 -0.04) | raw (-; acf1 +0.18) | smoothed (1a 1b 1c 3a; acf1 +0.60) |
| USA | raw (-; acf1 -0.18) | smoothed (1a 3a; acf1 +0.57) | smoothed (1b 1c; acf1 +0.34) | smoothed (1a 1b 1c 3a; acf1 +0.76) |

Countries `smoothed` in 1871-1913 or 1914-1949: AUS, CHE, DEU, DNK, SWE, USA.

## Dry run (counts only)

- Gate rows 37 (dose years 1889-1934): 1889-1909 and 1919-1934.
- Countries with a flag per gate dose year: min 8, max 12; first dose year 1889, last 2020.
- Bridged years used: 0. Country-years with credit but no gap (restart after a missing year, 1880-2017): AUS 9, DEU 18, JPN 9, NOR 9.
- B on 1889-1934: mean 0.481, SD 0.221, lag-1 acf 0.69 (< 0.8: IAAFT shown only); |end - start| / SD 0.56.
- Shifted placebo rows (k 3-42): min 26, max 35.
- W68 regime check: n/a (37 rows before 2009-01-01, 0 from it; needs 24 a side).
- Descriptive, cut 1914: W68 regime check: dose from-1914 shift +1.22 SD, outcome -0.38 SD, r_break -0.115; favours b < 0, predicted b < 0: FLAG (easy side).

## Result

- **Gate: b -0.102 log points a year per unit of B (-2.25% a year per SD of 0.221), NW t -1.16, 37 rows; rank of t 10 of 41 outcome-forward earlier-dose calendars and 7 of 41 IAAFT surrogates (shifted gating, IAAFT shown (acf rule)): FAIL.**
- Shown: rank among 40 phase surrogates 8 of 41.
- Shifted null: SD 1.50, |t| >= 2 18%, 5/50/95% -1.90/+0.45/+2.47, extremes -2.32/+3.51.
- IAAFT null: SD 1.09, |t| >= 2 2%, 5/50/95% -1.56/+0.12/+1.61, extremes -2.31/+1.80.
- Phase null: SD 0.97, |t| >= 2 0%, 5/50/95% -1.45/+0.09/+1.39, extremes -1.69/+1.56.
- Shifted t by k (rows): 3:-0.45 (34), 4:-1.32 (33), 5:-1.56 (32), 6:-1.47 (31), 7:-1.47 (30), 8:-0.74 (29), 9:+1.24 (28), 10:+1.82 (27), 11:+1.91 (26), 12:+2.47 (26), 13:+1.20 (26), 14:+1.66 (26), 15:+0.81 (26), 16:+0.29 (26), 17:+0.01 (26), 18:+0.09 (26), 19:+2.33 (26), 20:+1.86 (26), 21:+2.13 (26), 22:+1.00 (27), 23:+0.59 (28), 24:+1.97 (29), 25:+3.51 (30), 26:+2.48 (31), 27:+1.63 (32), 28:+1.59 (33), 29:+1.06 (34), 30:+0.06 (35), 31:-1.88 (35), 32:-2.30 (35), 33:-0.75 (35), 34:-0.14 (35), 35:+0.13 (35), 36:+0.47 (35), 37:+0.47 (35), 38:+0.43 (35), 39:-1.27 (35), 40:-2.32 (35), 41:-1.83 (35), 42:-0.78 (35).
- R68 not run (W68 did not pass): no dose year after 1934 was fitted; the forward placebos' outcomes reach 1980 (carded).

## Shown cells (not gating)

| Cell | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-0.102** | **-1.16** | **37** |
| 1. With mean dividend yield eq_dp(t+1) as a control | -0.102 | -1.16 | 37 |
| 2. No controls | -0.029 | -0.37 | 39 |
| 3. One-year outcome Y(t+2) (NW 2) | -0.098 | -1.52 | 39 |
| 4. Outcome: world equity over bills, t+2..t+4 | -0.063 | -0.82 | 37 |
| 5. Dose: breadth of the 5-year change of L in its own top tercile | -0.011 | -0.12 | 37 |
| 6. All JST countries with a flag (up to 18; gate years max 16) | -0.097 | -1.07 | 37 |
| 7a. Pre-war dose years 1889-1909 | +0.020 | +0.74 | 21 |
| 7b. Interwar dose years 1919-1934 | -0.164 | -1.44 | 16 |
| 8. Without outcome windows touching 1929-1932 | +0.047 | +2.30 | 31 |
| 9. Without pre-1950 screen-smoothed countries (6 left) | -0.155 | -1.78 | 27 |

- 10. Channel check (dose years 1889-1935): corr(B(t), number of the 12 with a JST crisis start in t+1..t+3) +0.08.
