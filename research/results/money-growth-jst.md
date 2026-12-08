# R106 `money-growth` on JST broad money (money-growth-1; card research/cards/money-growth-1.md)

Code `research/lib/moneygrowth1.py` (jstgates1's W39 machinery, fed -d of year t for the outcome of t+2; every b and t below is sign-adjusted: positive = money growth predicts a higher excess return; ranks count from the predicted side). Statistics only (JST R6, CC BY-NC-SA 4.0; Jorda, Schularick and Taylor 2017).

## Dry run (as pushed before the real run)

- countries (15): AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, PRT, SWE; rows 1095 (AUS 84, BEL 31, CHE 62, DEU 65, DNK 88, ESP 77, FIN 81, FRA 70, GBR 88, ITA 76, JPN 75, NLD 65, NOR 88, PRT 57, SWE 88)
- dose pooled lag-1 acf +0.50; dose years 1880 .. 2019
- rows with all 40 shifted doses: 689

## Gate

- **b -0.0128 (log excess return per 1 SD of dose), DK t -1.09, rows 1095; shift rank 32 of 41.**
- Shift null (40 earlier doses, k = 5..44 years): SD 1.19, share |t| >= 2 8%, 5/50/95% -2.01 / -0.14 / +1.82, extremes -2.45 / +2.14.
- Bootstrap under H0 (B 199): p 0.870; SD 1.15, share |t| >= 2 10%, 5/50/95% -1.99 / +0.15 / +1.92, extremes -3.36 / +3.21.
- Phase surrogates (40, shown): rank 37 of 41; SD 1.13, share |t| >= 2 10%, 5/50/95% -1.84 / +0.11 / +1.76, extremes -3.00 / +2.49.
- Halves: b +0.0041 (t +0.61, 388 rows) and b -0.0261 (t -1.43, 707 rows); without suspect periods b -0.0126 (t -1.00, 988 rows).
- Shift placebo t by k: 5 +0.38, 6 +1.31, 7 -0.41, 8 +0.92, 9 -0.93, 10 -2.44, 11 -0.69, 12 -0.45, 13 -1.11, 14 +0.40, 15 +1.82, 16 +1.46, 17 -0.80, 18 -0.38, 19 +0.49, 20 -0.13, 21 -1.18, 22 +0.35, 23 +0.21, 24 -0.23, 25 +0.76, 26 -0.14, 27 -1.20, 28 -1.52, 29 -0.10, 30 -1.47, 31 -2.45, 32 -0.99, 33 -1.47, 34 -1.99, 35 -0.70, 36 +0.22, 37 +0.30, 38 +0.83, 39 +1.38, 40 +2.14, 41 +1.52, 42 +1.64, 43 +1.86, 44 -0.16.
- **Verdict by the card: KILL (clean): b <= 0 for money growth (wrong sign).**

Shown, not gating (sign-adjusted; (c) is narrow money `narrowm`; (j) counts countries whose own money slope is positive):

| Cell | Result |
|---|---|
| (a) no controls | b -0.0182, t -1.58, rows 1095 |
| (b) dose of year t-1 (second lag) | b -0.0256, t -2.54, rows 1083 |
| (c) narrow money | b -0.0108, t -0.96, rows 1122, shift rank 33 of 41 |
| (d) without suspect periods | b -0.0126, t -1.00, rows 988 (107 suspect rows left out) |
| (e) half 1 | b +0.0041, t +0.61, rows 388 |
| (e) half 2 | b -0.0261, t -1.43, rows 707 |
| (f) feedback, lag-shifted: d(s) on y(s+1) (first) and y(s) (second) | on y(t) b -0.390 t -2.06; on y(t-1) b +0.254 t +1.25; rows 1095 |
| (i) common rows | b -0.0153, t -1.04, rows 689, shift rank 31 of 41 |
| (j) countries with a positive own money slope (no controls, >= 10 rows) | 2 of 15 |
| (k) government bond excess return as outcome | b -0.0101, t -2.17, rows 1095 |
