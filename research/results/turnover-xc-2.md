# TX1 results (turnover-xc-2), run 2026-12-09 08:18 UTC

Gate rows: 1170 market-years, 23 return years (1999-2022), 84 markets; dose SD on the gate rows 0.532 log points (b is per SD of the dose).
Rows per market: ARE 9, ARG 17, AUS 18, AUT 18, BEL 12, BGD 10, BGR 5, BHR 11, BRA 22, BWA 11, CAN 18, CHE 18, CHL 23, CHN 22, CIV 7, COL 23, CYP 12, CZE 11, DEU 17, DNK 8, EGY 15, ESP 18, EST 9, FIN 11, FRA 13, GBR 12, GHA 4, GRC 20, HKG 17, HRV 9, HUN 21, IDN 23, IND 23, IRL 16, ISL 3, ISR 19, ITA 12, JAM 12, JOR 21, JPN 18, KAZ 2, KEN 11, KOR 23, KWT 3, LKA 21, LTU 11, LUX 16, LVA 11, MAR 18, MEX 23, MLT 11, MUS 18, MYS 23, NGA 12, NLD 8, NOR 17, NZL 15, OMN 16, PAK 17, PER 22, PHL 23, POL 22, PRT 14, PSE 5, QAT 6, ROU 12, RUS 11, SAU 16, SGP 17, SRB 2, SVK 9, SVN 10, SWE 11, THA 23, TTO 5, TUN 11, TUR 23, UKR 3, USA 16, VEN 9, VNM 6, ZAF 21, ZMB 1, ZWE 8.

## Primary

| cell | b (% a year per dose SD) | DK t | rows | return years |
|---|---:|---:|---:|---:|
| TX1 primary (two-way FE, r0 r1 rv, DK 2) | -1.718 | -1.40 | 1170 | 23 |

b per log point of the dose: -3.232 % a year.

## Gate conditions

1. b < 0: -1.718 -> yes
2. DK t <= -2: -1.40 -> NO
3. rank of t among 21 (20 earlier-dose calendars k = 6..25 years, most negative = 1): 4 -> NO
4. shared-phase joint null (1,000 draws, seed 2302): share of draws with t <= true 0.194; null 5% quantile -2.22, 95% |t| quantile 2.60 -> NO

**TX1: FAIL**

Calendar t: median +0.24, 5% -1.62, 95% +1.39, min -2.63, max +1.98; rows per calendar 128..846, return years 12..22.
Calendar t by k: 6 -1.57, 7 -1.46, 8 +0.79, 9 +0.75, 10 +1.12, 11 +0.06, 12 +0.14, 13 -0.41, 14 -0.03, 15 +0.82, 16 -0.13, 17 +0.59, 18 +0.34, 19 -1.14, 20 +1.36, 21 +0.90, 22 +0.38, 23 -0.61, 24 -2.63, 25 +1.98.
Joint null t: median +0.08, SD 1.47, 5% -2.22, 95% +2.30; P(|t| >= 2) 0.182.

## Shown cells (never gating)

| cell | b | t | rows | return years |
|---|---:|---:|---:|---:|
| 1 no controls | -1.743 | -1.30 | 1170 | 23 |
| 2 without the volatility control | -1.594 | -1.40 | 1170 | 23 |
| 3 country effects only (no year effects) | -1.685 | -1.18 | 1170 | 23 |
| 4 dose not year-demeaned (year effects in the fit only) | -1.849 | -1.40 | 1170 | 23 |
| 5 today's WDI values (not as-known), same rows | +0.291 | +0.49 | 841 | 23 |
| 6 level form: ln TR first-published (no own-past demeaning) | -5.478 | -2.02 | 1170 | 23 |
| 7a developed | +0.388 | +0.60 | 363 | 23 |
| 7b emerging | -2.129 | -1.53 | 807 | 23 |
| 8a dose years <= 2014 (S&P-era first prints) | -1.463 | -1.04 | 908 | 19 |
| 8b dose years >= 2015 (WFE-era first prints) | -2.282 | -1.71 | 262 | 6 |
| 9 own return of R-1 added as a control | -1.637 | -1.38 | 1165 | 23 |
| 10 DK lags 1 | -1.718 | -1.29 | 1170 | 23 |
| 10 DK lags 4 | -1.718 | -1.70 | 1170 | 23 |
| 11 outcome R+1 (one year later) | -1.890 | -0.98 | 1171 | 23 |
| 12 dose winsorised 1/99% | -2.045 | -1.58 | 1170 | 23 |
| 13a return years < 2010 | -1.992 | -1.29 | 492 | 11 |
| 13b return years >= 2010 | -0.090 | -0.09 | 678 | 12 |

Cell 14, each market alone (NW t, 2 lags, constant, no controls; markets with >= 8 rows):

b < 0 in 31 of 71 markets.

Dose on gate rows: corr with r0 +0.13, with rv +0.06.
