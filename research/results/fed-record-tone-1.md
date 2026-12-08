# fed-record-tone-1: gate W120 `fed-record-tone` (card label W-new), the real run

Card `research/cards/fed-record-tone-1.md`; written by `research/lib/fedrecord1.py real`.

- meeting Records 269; with a text unit 267; units with H + D = 0: 6 (2 before 1970)
- releases 255; with several Records 12 (26 Records); rule-derived Records 3, of which the latest of their release 0
- releases whose day 0 is a later session than the printed date: 6
- events 252 1967-07-31 .. 1993-02-05; sessions between events min 8 median 24; overlapping window pairs 36
- dose SD 0.570, acf1 across events -0.262; tone level acf1 +0.506
- family S (k = +21 .. +99) events per calendar: min 170 max 240
- family R events per draw: min 252 max 252; shortfall 0
- rule (b): out of scope (event rows, one-month outcome, no row after 2009); #272 line: not applicable (cut 2009)
- **Gate: 10-year par bond excess return, days +2 .. +20, on the tone change: b -0.166 % per unit of tone (-0.094 % per dose SD), HC1 t -0.64, n 252 (predicted b < 0).**
- Family S (40 forward-shifted calendars, k = +21 .. +99 odd, doses carried): rank 5 of 41; SD 1.11, share abs(t) >= 2 20%, 5/50/95% -1.07 / +0.57 / +2.47, min -1.09, max +2.92
- Family R (40 same-weekday draws, seed 13101; shortfall 0): rank 8 of 41; SD 0.86, share abs(t) >= 2 0%, 5/50/95% -1.35 / +0.35 / +1.33, min -1.63, max +1.54
- **Verdict: FAIL.**

Shift-by-shift t (family S): +21: -0.48, +23: -0.72, +25: +0.15, +27: +0.49, +29: +1.05, +31: +0.06, +33: +1.25, +35: +0.52, +37: +0.37, +39: +0.90, +41: +0.45, +43: +0.61, +45: +1.05, +47: +0.53, +49: +0.71, +51: +1.50, +53: +2.92, +55: +2.05, +57: +2.38, +59: +2.08, +61: +2.44, +63: +1.53, +65: +1.91, +67: +2.44, +69: +2.91, +71: +2.28, +73: +1.07, +75: +1.11, +77: +0.68, +79: +0.23, +81: +0.01, +83: -1.07, +85: -0.48, +87: -1.09, +89: -0.13, +91: +0.12, +93: -1.07, +95: -0.27, +97: -0.34, +99: -0.19

## Shown cells (not gating)

| # | Cell | b | t | n |
|---|---|---:|---:|---:|
| 1 | dose: tone level | +0.211 | +0.85 | 252 |
| 2 | 20-year par bond (H.15 20-year; windows with data) | -0.523 | -1.28 | 202 |
| 3 | 1-year par bond | +0.000 | +0.00 | 252 |
| 4 | US market (French Mkt-RF), no sign predicted | -0.437 | -0.95 | 252 |
| 5 | release pricing: 10-year, days 0 .. +1 | -0.050 | -0.47 | 252 |
| 6 | releases before 1976-05-24 (90- and 45-day rules) | +0.109 | +0.36 | 104 |
| 6 | releases from 1976-05-24 | -0.317 | -0.88 | 148 |
| 7 | window +2 .. +10 | -0.193 | -1.18 | 252 |
| 8 | Newey-West t, 1 event lag | -0.166 | -0.63 | 252 |
| 9 | control: 10-year excess return days -19 .. 0 | -0.099 | -0.38 | 252 |
| 10 | control: 10-year excess return meeting to day 0 | -0.173 | -0.67 | 252 |
| 11 | text unit: whole Record | +0.069 | +0.15 | 252 |
| 12 | one-Record releases only | -0.206 | -0.78 | 241 |

Cell 13 (backward shifts k = -3 .. -41, dose carried; a description, not a null): median t -1.14, min -2.20, max +0.87; -3: -1.67, -5: -1.35, -7: -0.96, -9: -1.65, -11: -1.65, -13: -1.89, -15: -1.80, -17: -2.20, -19: -1.62, -21: -1.27, -23: -1.01, -25: +0.01, -27: -0.21, -29: -0.01, -31: -0.64, -33: -0.79, -35: -1.31, -37: +0.87, -39: +0.00, -41: -0.08

Correlation of the tone change with the whole-Record tone change: +0.57; with the 10-year return days -19 .. 0: -0.13.
