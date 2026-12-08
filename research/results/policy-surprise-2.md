# policy-surprise-2: W109 `policy-surprise-drift-hf`, the real run

Card `research/cards/policy-surprise-2.md`; written by `research/lib/polsurp2.py real`.
Statistics only (SF Fed data: no surprise value is printed).

- Events 253 (1994-02-04 .. 2025-09-17); dose: USMPD 30-minute statement surprise rebuilt on rows <= 2025-11-09 (pp of the one-year yield), SD 0.0296, acf1 -0.085.
- **Gate: 20-year par bond excess return, days +2 .. +20, on the surprise: b -6.29 % per pp (-0.186 % per one-SD surprise), HC1 t -0.71 (predicted b < 0).**
- Family S (40 shifted calendars, k = +19 .. +97 odd, carried dose): rank 14 of 41; SD 0.97, share abs(t) >= 2 2%, 5/50/95% -1.40 / -0.33 / +1.42, min -2.06, max +1.70
- Family R (40 same-weekday draws, seed 10901, carried dose; shortfall 0): rank 12 of 41; SD 0.85, share abs(t) >= 2 0%, 5/50/95% -1.56 / -0.17 / +1.40, min -1.74, max +1.68
- **Verdict: FAIL.**
- W109 regime check: dose post-2008 shift +0.14 SD, outcome -0.06 SD, r_break -0.002; favours b < 0, predicted b < 0: no flag.

Shift-by-shift t (family S): +19: +0.14, +21: +0.47, +23: +0.92, +25: +0.64, +27: -0.73, +29: -0.58, +31: +0.53, +33: +1.00, +35: +1.25, +37: +0.96, +39: +1.70, +41: +1.69, +43: +0.75, +45: +1.27, +47: +1.41, +49: +0.95, +51: +0.00, +53: -0.49, +55: +0.15, +57: -0.67, +59: -1.04, +61: -0.87, +63: -1.06, +65: -0.31, +67: -0.99, +69: +0.27, +71: +0.19, +73: -0.54, +75: -1.20, +77: -0.98, +79: -0.82, +81: -1.38, +83: -1.48, +85: -2.06, +87: -0.42, +89: -1.40, +91: -1.06, +93: -0.67, +95: -0.34, +97: -0.04

## Shown cells (not gating)

| # | Cell | b (% per pp) | HC1 t | n |
|---|---|---:|---:|---:|
| 1 | dose: Bauer-Swanson MPS (pp of ED4), events to 2023-12-13 | -4.57 | -0.90 | 239 |
| 2 | outcome: 2-year par bond excess return | -0.02 | -0.02 | 253 |
| 3 | outcome: 10-year par bond excess return | -4.45 | -0.72 | 253 |
| 4 | outcome: TLT excess return (cached Yahoo), events from 2002-08-13 | -15.43 | -1.37 | 185 |
| 5 | events 1994-2007 | +5.65 | +0.51 | 112 |
| 5 | events 2008-2025 | -23.93 | -1.55 | 141 |
| 5 | events 2019-2025 | -20.90 | -0.88 | 53 |
| 6 | without the 5 largest abs(dose) | -17.14 | -1.91 | 248 |
| 7 | window +2 .. +10 | -3.00 | -0.52 | 253 |
| 8 | day-0 reaction: 20-year bond excess return on day 0 | -4.41 | -2.37 | 253 |

Cell 9, permutation null (40 permutations of the surprise across the events, seed 10902): rank 10 of 41; SD 0.88, share abs(t) >= 2 2%, 5/50/95% -1.67 / +0.09 / +1.12, min -1.80, max +2.06

Largest abs(dose) events (dropped in cell 6): 1995-07-06, 2001-11-06, 2003-06-25, 2007-09-18, 2008-12-16
