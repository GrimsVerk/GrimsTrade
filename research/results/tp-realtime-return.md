# W78 `tp-realtime-return`: run output

Lane tp-rt-gate-1, card `research/cards/tp-rt-gate-1.md`; produced by `research/lib/tprtgate1.py` (the one real run). Statistics only.

## Dry run (counts and dose checks)

| Country | RT TP10 | months abs RT > 5 pp | RT mean / SD (pp) | FS mean / SD | dose D | bond excess (publisher A) | gate rows |
|---|---|---:|---|---|---|---|---:|
| CA | 1995-12 .. 2025-09 | 2 | +0.88 / 1.43 | +1.21 / 1.07 | 1995-12 .. 2025-09 | 1955-02 .. 2025-09 | 344 (1995-12 .. 2024-07) |
| CH | 1997-12 .. 2025-07 | 0 | -0.25 / 0.87 | +1.00 / 0.93 | 1997-12 .. 2025-07 | 1972-02 .. 2025-08 | 319 (1997-12 .. 2024-06) |
| GB | 1994-12 .. 2025-09 | 2 | +0.49 / 1.55 | +0.80 / 1.04 | 1995-12 .. 2025-09 | 1960-02 .. 2025-09 | 344 (1995-12 .. 2024-07) |
| US | 1994-12 .. 2025-09 | 0 | +1.10 / 0.85 | +1.35 / 1.09 | 1995-12 .. 2025-09 | 1953-05 .. 2025-09 | 344 (1995-12 .. 2024-07) |

Gate rows 1351 (1995-12 .. 2024-07).
Pooled within-country lag-1 acf of D 0.883: IAAFT gates: True.
D on the gate rows: SD 0.946 pp.
Shifted (row, k) pairs with no dose: 10240 of 54040.
Correlation of the RT dose with the FS dose on the gate rows: +0.504 (1351).
Design check (>= 600 rows, every country has rows): ok.

## Result

**W78: b -0.167% over twelve months per pp of relative RT TP10 (-0.158% per SD of 0.946 pp), DK t -0.35, 1351 rows; rank of t 26 of 41 earlier-dose calendars and 27 of 41 IAAFT surrogates (gating); S null (1000 draws, seed 7879): percentile 40.9, P(|t| >= 2) 24.4%, 95% |t| 3.34 (#284 kill: t must exceed it): FAIL.**

Shifted null: SD 1.92, median +1.99, 5/95% -1.95/+3.73, extremes -2.12/+3.98, share |t| > 2 55%.
IAAFT null: SD 1.30, median -0.08, 5/95% -2.04/+2.06, extremes -2.44/+3.21, share |t| > 2 15%.

| Cell (% over twelve months per pp of relative TP10) | b | t | rows |
|---|---:|---:|---:|
| **Gate (RT TP10)** | -0.167 | -0.35 | 1351 |
| 1. Full-span TP10 dose | +1.970 | +2.57 | 1611 |
| 2. No controls | -0.164 | -0.33 | 1351 |
| 3. Outcome m+2 .. m+13 | -0.133 | -0.27 | 1352 |
| 4. Horizon 6 months (m+3 .. m+8, DK 9) | -0.102 | -0.39 | 1352 |
| 5. Zero-curve 10y excess over the 1-month rate | -0.124 | -0.19 | 1350 |
| 6. + relative term spread (10y - 3m, m+1) | -0.405 | -0.79 | 1351 |
| 7. Dose months with abs RT TP10 > 5 pp left out | -0.018 | -0.04 | 1343 |
| 8a. Rows 1991-01 .. 2007-12 | -0.958 | -3.29 | 556 |
| 8b. Rows 2008-01 .. 2024-07 | +0.990 | +0.86 | 795 |
| 8c. Without rows 2020-01 .. 2023-12 | -0.470 | -1.20 | 1159 |
| 9. Without CA | +0.627 | +0.95 | 957 |
| 9. Without CH | -0.725 | -1.59 | 1032 |
| 9. Without GB | +0.215 | +0.22 | 957 |
| 9. Without US | +1.000 | +1.59 | 957 |
| 10. Fama-MacBeth (four countries a month, NW 12; n = months) | +0.845 | +1.36 | 319 |

Cell 1's own S null (FS dose's draws, seed 7880): percentile 98.3, P(|t| >= 2) 12.1%, 95% |t| 2.58.
Pooled correlation of D with the relative term spread on the gate rows: +0.351 (1351).

11. Per country (local excess on own RT TP10, c12 + c36 on local excess, constant, NW 18):

| Country | b | t | rows |
|---|---:|---:|---:|
| CA | +0.391 | +0.60 | 344 |
| CH | +2.256 | +4.13 | 319 |
| GB | +0.669 | +1.25 | 356 |
| US | +3.186 | +3.40 | 356 |

Descriptive diagnostic (docs/DECISIONS.md 2026-12-02; does not change the verdict):

| Cell | rows | true t | shifted median | SD | lean (SDs) | rank (1 = lowest of 41) | median move to 0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 1351 | -0.35 | +1.99 | 1.92 | +1.04 | 16 | |
| Drop Japan 1990-98 | 1351 | -0.35 | +1.99 | 1.92 | +1.04 | 16 | +0.00 |

Warning: dropping Japan 1990-98 removed no rows; check that `window` uses the episode's month index (y * 12 + m - 1).

| k | t_k | rho_k within-market | rows |
|---:|---:|---:|---:|
| 25 | +3.31 | +0.29 | 1251 |
| 27 | +2.48 | +0.28 | 1243 |
| 29 | +2.08 | +0.29 | 1235 |
| 31 | +1.95 | +0.28 | 1227 |
| 33 | +2.08 | +0.28 | 1219 |
| 35 | +2.15 | +0.30 | 1211 |
| 37 | +2.45 | +0.29 | 1203 |
| 39 | +2.85 | +0.29 | 1195 |
| 41 | +3.18 | +0.28 | 1187 |
| 43 | +3.38 | +0.27 | 1179 |
| 45 | +3.72 | +0.28 | 1171 |
| 47 | +3.98 | +0.28 | 1163 |
| 49 | +3.80 | +0.28 | 1155 |
| 51 | +3.46 | +0.28 | 1147 |
| 53 | +2.88 | +0.26 | 1139 |
| 55 | +2.37 | +0.24 | 1131 |
| 57 | +2.03 | +0.21 | 1123 |
| 59 | +1.87 | +0.17 | 1115 |
| 61 | +1.92 | +0.12 | 1107 |
| 63 | +2.23 | +0.06 | 1099 |
| 65 | +2.44 | +0.02 | 1091 |
| 67 | +2.48 | -0.01 | 1083 |
| 69 | +2.07 | -0.03 | 1075 |
| 71 | +1.23 | -0.03 | 1067 |
| 73 | +0.28 | -0.01 | 1059 |
| 75 | -0.90 | +0.02 | 1051 |
| 77 | -1.68 | +0.04 | 1043 |
| 79 | -2.11 | +0.06 | 1035 |
| 81 | -2.12 | +0.06 | 1027 |
| 83 | -1.94 | +0.05 | 1019 |
| 85 | -1.68 | +0.04 | 1011 |
| 87 | -1.25 | +0.02 | 1003 |
| 89 | -0.75 | -0.01 | 995 |
| 91 | -0.53 | -0.05 | 987 |
| 93 | -0.58 | -0.08 | 979 |
| 95 | -0.64 | -0.13 | 971 |
| 97 | -0.62 | -0.16 | 963 |
| 99 | -0.55 | -0.19 | 955 |
| 101 | -0.54 | -0.19 | 947 |
| 103 | -0.43 | -0.20 | 939 |
