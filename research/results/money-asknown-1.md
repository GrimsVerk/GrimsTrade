# R106-AK: R106 `money-growth` on money as first printed (money-asknown-1; card research/cards/money-asknown-1.md)

Code `research/lib/moneyasknown1.py` (one real run; `jstgates1` and `moneygrowth1` unchanged). Every b and t is sign-adjusted: positive = faster money growth, higher excess return; ranks count from the predicted side. Statistics only. Sources: Real-Time Historical Database for the OECD, Federal Reserve Bank of Dallas, underlying data OECD Main Economic Indicators; JST Macrohistory R6 (CC BY-NC-SA 4.0; Jorda, Schularick and Taylor 2017).

## Panel

- countries (15): AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, PRT, SWE; rows 416 (AUS 19, BEL 32, CHE 33, DEU 33, DNK 32, ESP 33, FIN 22, FRA 33, GBR 29, ITA 33, JPN 31, NLD 32, NOR 18, PRT 18, SWE 18); outcome years 1967 .. 1999 (33)
- vintages read: 2081 issues in 15 files (sha256 checked against inputs-wide-1's manifest); first prints after November of t+1 (not known in time, left out), dose years >= 1964: 6
- dose years 1965 .. 1997; pooled lag-1 acf +0.24
- dependence: mean pairwise cross-country dose correlation +0.12 (105 pairs >= 10 common years); cross-sectional N_eff per year 15 / (1 + 14 rho) = 5.5; DK t clustered by year (2 lags) and bootstrap years drawn jointly, so inference rests on about 33 outcome years

## Gate (R106's statistic, horizon t+2 and kill-only rule; phase rank deciding)

- **b -0.0338 (log excess return per 1 SD of dose), DK t -2.68, rows 416; phase-surrogate rank 41 of 41.**
- Phase surrogates (40, deciding): SD 1.01, share |t| >= 2 0%, 5/50/95% -1.69 / -0.24 / +1.38, extremes -1.95 / +1.88.
- Bootstrap under H0 (B 199): p 0.985; SD 1.24, share |t| >= 2 12%, 5/50/95% -1.85 / +0.18 / +2.29, extremes -3.80 / +3.26.
- Halves (outcome years <= 1983 / >= 1984): b -0.0310 (t -1.86, 190 rows) and b -0.0233 (t -1.46, 226 rows); without suspect periods b -0.0282 (t -1.82, 366 rows).
- Shift t by k (shown, not deciding; rows fall with k): 5 -0.14 (333), 6 -0.06 (318), 7 -1.21 (304), 8 +0.00 (291), 9 +0.88 (277), 10 -0.94 (263), 11 +0.91 (249), 12 +1.64 (234).
- **Verdict by the card: KILL (clean): b <= 0 for money growth (wrong sign).**

## Revision effect (shown, not gating)

| Cell | Result |
|---|---|
| 1. last print in the database (latest MEI issue holding both Q4s; not as known) | b -0.0432, t -3.05, rows 419, phase rank 41 of 41 |
| 2a. R106's JST dose on R106-AK's rows | b -0.0462, t -3.41, rows 393 |
| 2b. R106's JST dose, all JST rows in outcome years 1967 .. 1999 | b -0.0546, t -2.93, rows 457, phase rank 41 of 41 |
| 3. dose agreement (pooled corr / median per-country corr / cells): as known vs last print | +0.93 / +0.95 / 431 |
| 3. as known vs JST | +0.38 / +0.43 / 408 |
| 3. last print vs JST | +0.41 / +0.49 / 411 |
| 5. fresher as-known dose (newest issue by November of t+1, its last 4-quarter growth) | b -0.0268, t -2.06, rows 442, phase rank 40 of 41 |
| 4(a) no controls | b -0.0351, t -2.72, rows 416 |
| 4(b) dose of year t-1 (second lag) | b -0.0228, t -1.59, rows 396 |
| 4(d) without suspect periods | b -0.0282, t -1.82, rows 366 (50 suspect rows left out) |
| 4(e) half 1 | b -0.0310, t -1.86, rows 190 |
| 4(e) half 2 | b -0.0233, t -1.46, rows 226 |
| 4(f) feedback, lag-shifted: d(s) on y(s+1) (first) and y(s) (second) | on y(t) b +0.294 t +1.30; on y(t-1) b +0.718 t +3.08; rows 416 |
| 4(i) common rows (all 8 shown shifts k = 5..12; shift rank) | b -0.0224, t -1.98, rows 230, shift rank 9 of 9 |
| 4(j) countries with a positive own money slope (no controls, >= 10 rows) | 1 of 15 |
| 4(k) government bond excess return as outcome | b -0.0118, t -2.26, rows 416 |
