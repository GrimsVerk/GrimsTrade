# fed-text-1: W110 `fed-text-tone`, the real run

Card `research/cards/fed-text-1.md`; written by `research/lib/fedtext1.py real`.

- Statements with text 239 (scheduled 224); events 222 (1994-03-22 .. 2025-09-17); dose (tone change) SD 0.473, acf1 -0.200; tone level mean +0.183, SD 0.583.
- **Gate: 20-year par bond excess return, days +2 .. +20, on the tone change: b -0.002 % per unit of tone (-0.001 % per dose SD), HC1 t -0.01 (predicted b < 0).**
- Family S (40 shifted calendars, k = +-3 .. +-41 odd, doses carried): rank 37 of 41; SD 1.50, share abs(t) >= 2 25%, 5/50/95% -4.69 / -1.09 / +0.15, min -5.11, max +0.29
- Family R (40 same-weekday draws, seed 11001; shortfall 0): rank 27 of 41; SD 0.92, share abs(t) >= 2 0%, 5/50/95% -1.77 / -0.50 / +1.12, min -1.91, max +1.28
- **Verdict: FAIL.**
- W110 regime check: dose post-2008 shift +0.04 SD, outcome -0.00 SD, r_break -0.000; favours b < 0, predicted b < 0: no flag.

Shift-by-shift t (family S): -3: -0.39, +3: +0.15, -5: -1.05, +5: +0.17, -7: -0.17, +7: -0.01, -9: -0.73, +9: -1.05, -11: -1.76, +11: -1.03, -13: -2.57, +13: -1.10, -15: -3.05, +15: -1.10, -17: -3.28, +17: -0.56, -19: -3.87, +19: -0.84, -21: -4.83, +21: -0.76, -23: -3.75, +23: -0.60, -25: -5.11, +25: -1.31, -27: -4.68, +27: -1.68, -29: -4.17, +29: -1.36, -31: -3.27, +31: +0.29, -33: -1.16, +33: -0.36, -35: -0.50, +35: +0.12, -37: -1.18, +37: -1.09, -39: -1.37, +39: -0.45, -41: -1.09, +41: -0.84

## Shown cells (not gating)

| # | Cell | b | HC1 t | n |
|---|---|---:|---:|---:|
| 1 | dose: tone level | +0.510 | +1.19 | 222 |
| 2 | 2-year par bond excess return | -0.096 | -1.39 | 222 |
| 3 | 10-year par bond excess return | -0.139 | -0.44 | 222 |
| 4 | TLT excess return (cached Yahoo), events from 2002-08-13 | +0.050 | +0.07 | 185 |
| 5 | US market (French Mkt-RF), no sign predicted | -0.116 | -0.22 | 222 |
| 6 | day-0 pricing: 20-year bond, days 0 .. +1 | -0.100 | -0.58 | 222 |
| 7 | control: day-0 2-year par yield change (W105's dose) | -0.007 | -0.01 | 222 |
| 8 | control: USMPD statement-window UST2Y | +0.063 | +0.14 | 222 |
| 9 | events 1994-2007 | +0.027 | +0.06 | 81 |
| 9 | events 2008-2025 | -0.048 | -0.06 | 141 |
| 9 | statements from 2000 | +0.153 | +0.28 | 205 |
| 10 | window +2 .. +10 | +0.268 | +0.97 | 222 |

## Part A: calendar and join (descriptive)

- Statements 247 (1994-02-04 .. 2026-10-28): scheduled 225, unscheduled 15, after the survey-2 calendar (2026, not classified) 7; fetched (released on or before 2025-11-07) 239.
- Statement release times on the page ('For release at'): 84 pages; 07:00 1, 08:00 1, 10:00 1, 11:00 1, 14:00 78, 17:00 1, 21:15 1; the rest say 'For immediate release' (no time).
- Minutes 270 (meetings 1993-02-03 .. 2026-10-28), dated Released label 165, USMPD minutes date 105 [amended after the run, 05:41 UTC (first written as 05:50; the commit is 0c13a4d7 at 05:41), descriptive only: a parser fix reads the 105 labels that precede the link on the Board's 2007-2014 pages, so all 270 are now dated by the Board's own label; the lags below are unchanged in min, median and max]; release minus meeting id: min 19, median 21, max 59 days.
  - meetings 1993-2004: 96 minutes, lag median 50 (min 21, max 59) days
  - meetings 2005-2026: 174 minutes, lag median 21 (min 19, max 24) days
- Join: of 239 fetched statements (224 scheduled), USMPD Statements has 238 (224 scheduled) on the same day; Bauer-Swanson FOMC (update 2023, to 2023) has 222 (209 scheduled). USMPD release hour (ET) on the joined days: 07h 1, 08h 5, 09h 1, 10h 2, 11h 2, 12h 8, 13h 2, 14h 214, 15h 1, 17h 1, 21h 1.
- Correlation of the tone change with: the day-0 2-year par change +0.07 (n 222); USMPD statement-window UST2Y +0.12 (n 222); Bauer-Swanson MPS +0.15 (n 208). (Statistics only; no USMPD or Bauer-Swanson row is printed.)
