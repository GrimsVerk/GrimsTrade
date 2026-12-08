# W88 `dealer-cushion`: results

Card: `research/cards/wide-54.md`. Code: `research/lib/wide54.py (helpers of wide53.py)`. One real run. Inputs:
desktop cache (CFTC TFF zips; Yahoo daily files cached 2026-11-12, read as cached, no new
Yahoo request; US equity implied-volatility index (P10 a) history cached 2026-11-12), read to 2025-10-31.

- TFF E-mini S&P 500 reports 991 (2006-06-13 .. 2025-09-23); SPY bars 8247 (1993-01-29 .. 2025-10-31)
- share of gate rows with dealers net long 0.12
- smoothing screen (E-mini dealers' net / OI, weekly, first differences): n 990, acf1 +0.01, acf2 -0.08, VR(6) 0.90, zero share 0.00, class raw (-)
- dose 2006-06-16 .. 2025-09-26: 991 weeks, gaps > 1 week 2; SD 0.1137; on gate rows mean -0.1532, SD 0.1140
- lag-1 acf 0.969; |end - start| / SD 0.96; surrogate family phase; gating True
- gate rows 886 (2008-06-20 .. 2025-09-26); rows with all 40 shifted doses defined 714
- corr(dose, c52) -0.203, corr(dose, rv4) +0.090 on gate rows
- rho_k: 27: +0.50, 29: +0.48, 31: +0.45, 33: +0.43, 35: +0.41, 37: +0.39, 39: +0.37, 41: +0.32, 43: +0.28, 45: +0.25, 47: +0.21, 49: +0.18, 51: +0.15, 53: +0.12, 55: +0.08, 57: +0.04, 59: -0.00, 61: -0.04, 63: -0.07, 65: -0.10, 67: -0.14, 69: -0.17, 71: -0.20, 73: -0.22, 75: -0.24, 77: -0.25, 79: -0.25, 81: -0.26, 83: -0.25, 85: -0.25, 87: -0.24, 89: -0.23, 91: -0.22, 93: -0.23, 95: -0.22, 97: -0.21, 99: -0.20, 101: -0.18, 103: -0.17, 105: -0.16
- regime, cut 2017-01-01: W88 regime check: dose from-2017-01-01 shift -0.19 SD, outcome +0.08 SD, r_break -0.004; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W88 regime check: dose from-2009-01-01 shift +1.01 SD, outcome +1.39 SD, r_break +0.043; favours b > 0, predicted b > 0: FLAG (easy side).
- **Gate: b +0.0395 log return per unit of the dose (+0.0045 per SD 0.1140 on the gate rows), NW t +1.42 (predicted b > 0), 886 rows; rank of t 20 of 41 (shifted), 8 of 41 (phase surrogates, gating: True). Pass: False.**
- Shown, not gating: rank of t among 40 `iaaft` surrogates: 5 of 41.
- Replication: not run (the gate failed)

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 0.78 | 0.15 | -0.29 | +1.34 | +2.17 | -0.41 | +2.31 |
| phase | 1.26 | 0.10 | -1.74 | +0.10 | +2.26 | -2.35 | +3.11 |
| iaaft | 1.30 | 0.12 | -2.07 | -0.07 | +1.95 | -3.03 | +3.06 |

Shifted t_k: 27: +1.21, 29: +2.29, 31: +2.31, 33: +1.87, 35: +2.03, 37: +1.96, 39: +1.86, 41: +1.96, 43: +1.89, 45: +0.95, 47: +0.58, 49: +0.63, 51: +0.01, 53: -0.20, 55: -0.29, 57: -0.37, 59: -0.41, 61: +0.24, 63: +1.20, 65: +1.49, 67: +1.34, 69: +1.93, 71: +1.26, 73: +0.39, 75: +0.64, 77: +0.86, 79: +1.30, 81: +1.93, 83: +2.17, 85: +1.84, 87: +1.70, 89: +1.43, 91: +1.13, 93: +0.96, 95: +1.22, 97: +1.34, 99: +1.58, 101: +2.14, 103: +2.06, 105: +1.69

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 1 week (bars T+7 .. T+14; NW 0) | +0.0105 | +1.10 | 886 |
| 2. Horizon 13 weeks (NW 12) | +0.0556 | +0.78 | 877 |
| 3. No rv52 | +0.0429 | +1.55 | 886 |
| 4. No controls | +0.0414 | +1.63 | 886 |
| 5. Nasdaq-100 mini dealers -> QQQ | -0.0090 | -0.68 | 886 |
| 6a. Rows 2008-06 .. 2017-01 | +0.0936 | +2.63 | 446 |
| 6b. Rows 2017-02 .. 2025-09 | -0.0165 | -0.44 | 440 |
| 7. Without rows 2008-09 .. 2009-06 | -0.0076 | -0.29 | 842 |
| 8. S&P 500 consolidated (13874+) dealers as the dose | -0.0122 | -0.49 | 782 |
| 9. Asset managers' net / OI as the dose (predicted b < 0) | -0.0503 | -1.61 | 886 |
| 10. Bond twin: Treasury dealers' net -> TLT (inventory reading b < 0) | +0.0334 | +0.43 | 886 |
| 11. ln US equity implied-volatility index (P10 a) added as a control | +0.0406 | +1.44 | 886 |
| 12. Variance cell: ln RV of SPY (no predicted sign; ln-variance units) | -1.0896 | -2.37 | 886 |
