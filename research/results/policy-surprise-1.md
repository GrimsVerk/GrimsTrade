# policy-surprise-1: W105 `policy-surprise-drift`, the real run

Card `research/cards/policy-surprise-1.md`; written by `research/lib/polsurp1.py real`.

- Events 253 (1994-02-04 .. 2025-09-17); dose SD 0.068 pp, acf1 +0.062.
- **Gate: 20-year par bond excess return, days +2 .. +20, on the day-0 2-year change: b +0.014 % per pp (+0.001 % per 10 bp), HC1 t +0.00 (predicted b < 0).**
- Family S (40 shifted calendars, k = +-3 .. +-41 odd): rank 24 of 41; SD 1.06, share abs(t) >= 2 2%, 5/50/95% -1.81 / -0.26 / +1.36, min -2.00, max +1.73
- Family R (40 same-weekday draws, seed 10501; shortfall 0): rank 31 of 41; SD 0.80, share abs(t) >= 2 5%, 5/50/95% -1.92 / -0.69 / +0.56, min -2.72, max +1.12
- **Verdict: FAIL.**
- W105 regime check: dose post-2008 shift -0.12 SD, outcome -0.06 SD, r_break +0.002; favours b > 0, predicted b < 0: no flag.

Shift-by-shift t (family S): -3: +1.07, +3: -0.29, -5: -1.28, +5: -1.15, -7: +0.20, +7: -0.80, -9: -0.71, +9: -0.67, -11: +0.60, +11: +1.23, -13: +1.09, +13: -1.02, -15: +1.35, +15: -0.04, -17: -1.04, +17: +0.54, -19: +1.08, +19: +1.09, -21: +0.23, +21: -1.50, -23: +0.71, +23: -0.22, -25: -0.02, +25: -0.92, -27: -1.35, +27: +0.63, -29: -0.61, +29: -1.83, -31: +1.41, +31: +1.01, -33: -1.81, +33: -2.00, -35: -1.39, +35: -0.45, -37: -1.46, +37: +0.65, -39: -0.57, +39: -0.37, -41: +1.73, +41: +0.90

## Shown cells (not gating)

| # | Cell | b (% per pp) | HC1 t | n |
|---|---|---:|---:|---:|
| 1 | 2-year par bond excess return | +0.339 | +0.62 | 253 |
| 2 | 10-year par bond excess return | -0.005 | -0.00 | 253 |
| 3 | TLT excess return (cached Yahoo), events from 2002-08-13 | -1.036 | -0.27 | 185 |
| 4 | US market (French Mkt-RF), no sign predicted | -1.780 | -0.41 | 253 |
| 5 | dose: 3-month bill change | +7.474 | +1.14 | 253 |
| 6 | events 1994-2007 | +1.076 | +0.24 | 112 |
| 6 | events 2008-2025 | -1.032 | -0.24 | 141 |
| 6 | events 2019-2025 | -1.157 | -0.18 | 53 |
| 7 | without the 5 largest abs(dose) | +1.243 | +0.33 | 248 |
| 8 | window +2 .. +10 | -1.444 | -0.74 | 253 |
| 9 | controls: own return -20 .. -1, 20y - 3m spread at day -1 | -0.314 | -0.10 | 253 |

Largest abs(dose) events (dropped in cell 7): 2007-12-11 (-0.23), 2008-03-18 (+0.23), 2009-03-18 (-0.23), 2022-06-15 (-0.25), 2023-12-13 (-0.27)
