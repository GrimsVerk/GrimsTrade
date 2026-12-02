# W69 `debt-breadth` result (wide-42)

Card: `research/cards/wide-42.md`. Code: `research/lib/wide42.py`. JST R6 (CC BY-NC-SA
4.0): statistics only.

## Smoothing screen (`smoothscreen1` on annual debtgdp levels, unbridged: missing years stay NaN)

| Country | 1871-1913 | 1914-1949 | 1950-1984 | 1985-2020 |
|---|---|---|---|---|
| AUS | raw (-; acf1 -0.20) | mild (3a; acf1 +0.45) | raw (-; acf1 +0.37) | smoothed (1a 1b 1c 3a; acf1 +0.73) |
| BEL | raw (-; acf1 -0.09) | raw (-; acf1 +0.23) | mild (3a; acf1 +0.43) | raw (-; acf1 +0.28) |
| CAN | raw (-; acf1 +0.24) | mild (3a; acf1 +0.43) | raw (-; acf1 +0.39) | raw (-; acf1 +0.18) |
| CHE | raw (-; acf1 -0.09) | raw (-; acf1 +0.38) | smoothed (1a 1b 1c 3a; acf1 +0.66) | smoothed (1b 1c; acf1 +0.33) |
| DEU | stale (2; acf1 +0.38) | short (-; acf1 +0.75) | stale (2; acf1 +0.33) | stale (2; acf1 +0.23) |
| DNK | raw (-; acf1 +0.05) | raw (-; acf1 +0.07) | smoothed (1a 1b 1c 3a; acf1 +0.77) | raw (-; acf1 +0.12) |
| ESP | smoothed (1b; acf1 +0.40) | raw (-; acf1 +0.09) | smoothed (1a 1b 1c 3a; acf1 +0.69) | smoothed (1a 1b 1c 3a; acf1 +0.51) |
| FRA | raw (-; acf1 +0.31) | short (-; acf1 -0.16) | raw (-; acf1 +0.23) | raw (-; acf1 +0.29) |
| GBR | raw (-; acf1 +0.33) | smoothed (1a 1b 1c 3a; acf1 +0.65) | raw (-; acf1 +0.16) | smoothed (1a 1b 1c 3a; acf1 +0.64) |
| ITA | raw (-; acf1 +0.08) | raw (-; acf1 +0.37) | smoothed (1c; acf1 +0.29) | smoothed (1c 3a; acf1 +0.39) |
| JPN | raw (-; acf1 +0.03) | smoothed (1a 1b; acf1 +0.51) | smoothed (1b 1c 3a; acf1 +0.42) | smoothed (1a 1b 1c 3a; acf1 +0.66) |
| NLD | raw (-; acf1 +0.24) | mild (3a; acf1 +0.47) | smoothed (1a 1b 1c 3a; acf1 +0.74) | smoothed (1c; acf1 +0.30) |
| NOR | raw (-; acf1 -0.00) | smoothed (1c; acf1 +0.36) | smoothed (1a 1b 3a; acf1 +0.51) | raw (-; acf1 +0.10) |
| PRT | raw (-; acf1 -0.10) | raw (-; acf1 -0.11) | smoothed (1c; acf1 +0.35) | smoothed (1c; acf1 +0.32) |
| SWE | raw (-; acf1 +0.27) | raw (-; acf1 +0.41) | smoothed (1a 1b 1c 3a; acf1 +0.83) | raw (-; acf1 +0.46) |
| USA | raw (-; acf1 +0.23) | smoothed (1a; acf1 +0.54) | raw (-; acf1 +0.33) | smoothed (1c 3a; acf1 +0.47) |

Countries `smoothed` in 1871-1913 or 1914-1949: ESP, GBR, JPN, NOR, USA.

## Dry run (counts only)

- Gate rows 46 (dose years 1880-1934): 1880-1909 (30) and 1919-1934 (16).
- Countries with a flag per gate dose year: min 9, max 16; first dose year 1880, last 2020.
- Bridged years used: 0.
- B on 1880-1934: mean 0.516, SD 0.180, lag-1 acf 0.89 (>= 0.8: IAAFT gates); |end - start| / SD 1.08; mean on pre-war gate rows 0.503, interwar 0.673.
- Shifted placebo rows (k 3-42): min 35, max 44.
- Echo rho_k = corr(B(t), B(t+k)) on the gate rows: 3:+0.69, 4:+0.66, 5:+0.71, 6:+0.72, 7:+0.72, 8:+0.77, 9:+0.74, 10:+0.68, 11:+0.57, 12:+0.46, 13:+0.35, 14:+0.20, 15:+0.10, 16:+0.05, 17:-0.04, 18:-0.16, 19:-0.23, 20:-0.27, 21:-0.30, 22:-0.36, 23:-0.44, 24:-0.49, 25:-0.54, 26:-0.56, 27:-0.57, 28:-0.60, 29:-0.59, 30:-0.61, 31:-0.63, 32:-0.65, 33:-0.68, 34:-0.66, 35:-0.62, 36:-0.55, 37:-0.51, 38:-0.50, 39:-0.52, 40:-0.55, 41:-0.52, 42:-0.49.
- W69 regime check: n/a (46 rows before 2009-01-01, 0 from it; needs 24 a side).
- Descriptive, cut 1914: W69 regime check: dose from-1914 shift +1.11 SD, outcome +1.27 SD, r_break +0.321; favours b > 0, predicted b > 0: FLAG (easy side).

## Result

- **Gate: b +0.101 log points a year per unit of B (+1.82% a year per SD of 0.180), NW t +5.87, 46 rows; rank of t 1 of 41 outcome-forward earlier-dose calendars and 3 of 41 IAAFT surrogates (both gating): FAIL.**
- Shown: rank among 40 phase surrogates 5 of 41.
- Shifted null: SD 2.60, |t| >= 2 48%, 5/50/95% -6.58/-1.51/+0.87, extremes -7.61/+1.31.
- IAAFT null: SD 3.95, |t| >= 2 62%, 5/50/95% -5.95/-0.52/+5.79, extremes -9.58/+7.93.
- Phase null: SD 4.64, |t| >= 2 68%, 5/50/95% -7.79/-0.99/+8.35, extremes -9.21/+11.06.
- Shifted t by k (rows): 3:+1.26 (43), 4:+1.31 (42), 5:+0.85 (41), 6:+0.50 (40), 7:-0.17 (39), 8:-0.54 (38), 9:-1.41 (37), 10:-2.53 (36), 11:-3.24 (35), 12:-4.30 (35), 13:-4.97 (35), 14:-4.59 (35), 15:-4.90 (35), 16:-5.09 (35), 17:-4.64 (35), 18:-4.64 (35), 19:-6.01 (35), 20:-6.82 (35), 21:-6.56 (35), 22:-7.61 (35), 23:-6.53 (35), 24:-4.20 (35), 25:-3.18 (35), 26:-2.94 (35), 27:-2.37 (35), 28:-2.85 (35), 29:-1.61 (35), 30:-1.21 (35), 31:-0.79 (36), 32:-0.32 (37), 33:+0.14 (38), 34:+0.31 (39), 35:+0.72 (40), 36:+0.53 (41), 37:+0.21 (42), 38:+0.07 (43), 39:-0.24 (44), 40:-0.18 (44), 41:-0.29 (44), 42:-0.75 (44).
- R69 not run (W69 did not pass): no dose year after 1934 was fitted; the forward placebos' outcomes reach 1980 and rho_k read B to 1976 (carded).

## Shown cells (not gating)

| Cell | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+0.101** | **+5.87** | **46** |
| 1. With the mean term spread (ltrate - stir) of t+1 as a control | +0.087 | +3.75 | 46 |
| 2. No controls | +0.063 | +3.58 | 48 |
| 3. One-year outcome Y(t+2) (NW 2) | +0.128 | +4.89 | 48 |
| 4. Dose: breadth of the 5-year change of debtgdp in its own top tercile | +0.043 | +2.58 | 41 |
| 5. Dose: flag against the past 30 observed years only | +0.087 | +5.35 | 46 |
| 6. Dose: the 9 countries with debtgdp from 1870 only | +0.068 | +6.05 | 46 |
| 7a. Pre-war dose years 1880-1909 | +0.074 | +3.39 | 30 |
| 7b. Interwar dose years 1919-1934 | +0.006 | +0.30 | 16 |
| 8. With world inflation of t+1 as a control | +0.107 | +6.30 | 46 |
| 9. Without pre-1950 screen-smoothed countries (11 left) | +0.045 | +1.97 | 45 |

- 10. Channel check (dose years 1880-1934): corr(B(t), mean term spread of t+1) +0.62.
