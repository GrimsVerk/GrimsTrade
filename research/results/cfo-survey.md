# Gate `cfo-survey` (cfo-survey-1; card research/cards/cfo-survey-1.md)

Code `research/lib/cfosurvey1.py`, one real run. Inputs: The CFO Survey current and historical data (Duke University and the Federal Reserve Banks of Richmond and Atlanta; non-commercial, credited; file not committed), the survey's own release archive (dates only), cached French factors. No Yahoo file, no P8 file, no network.

## Dry run (as pushed before the real run)

- waves with a value: 97 (72 Duke 2001Q4 .. 2019Q4, 25 new from 2020Q3)
- dated by a release document: 65; archive page month + 1 (page, no dated release): 23 (2004Q1, 2014Q1, 2014Q3, 2014Q4, 2015Q1, 2015Q2, 2015Q3, 2015Q4, 2016Q1, 2016Q2, 2016Q3, 2016Q4, 2017Q1, 2017Q2, 2017Q3, 2017Q4, 2018Q1, 2018Q2, 2018Q3, 2018Q4, 2019Q2, 2019Q3, 2019Q4); fallback (no page; end of the month after the quarter): 9 (2001Q4, 2002Q1, 2002Q2, 2002Q3, 2002Q4, 2003Q1, 2003Q2, 2003Q3, 2003Q4)
- days from close to release (waves with both): n 60, min 2, median 6, max 20
- waves released after their own quarter: 2020Q3 (2020-10-07), 2021Q1 (2021-04-07), 2021Q2 (2021-07-14), 2021Q3 (2021-10-14)
- note: page january-2004: special survey, not a quarterly wave (skipped)
- note: page march-2008: (header year 2007 read as 2008: page month, see record)
- note: checks on dated Duke waves: dated 40, with a close day 35, close in page quarter 35, release by end of page month 40
- gate rows from 2012-02 (first row whose wave closed in 2012 or later) to 2024-08
- F2 feedback (descriptive, all 93 waves): e1 on the market's excess return over the 12 months before the close month: slope +0.0315 per % , NW(4) t +2.77, corr +0.371
- dose 2001-12 .. 2024-08: 273 periods, gaps > 1 0; SD 1.3717; on gate rows mean -0.3022, SD 1.2027
- lag-1 acf 0.864; |end - start| / SD 0.14; surrogate family phase; gating True
- gate rows 151 (2012-02 .. 2024-08); rows with all 40 shifted doses defined 151
- corr(dose, c12) +0.598, corr(dose, rv) -0.291, corr(dose, c1) -0.030 on gate rows
- rho_k: 25: -0.23, 27: -0.06, 29: +0.04, 31: +0.14, 33: +0.19, 35: +0.21, 37: +0.25, 39: +0.32, 41: +0.33, 43: +0.29, 45: +0.33, 47: +0.24, 49: +0.09, 51: -0.05, 53: -0.11, 55: -0.11, 57: -0.13, 59: -0.22, 61: -0.27, 63: -0.31, 65: -0.27, 67: -0.21, 69: -0.09, 71: +0.03, 73: +0.12, 75: +0.11, 77: +0.13, 79: +0.15, 81: +0.13, 83: +0.19, 85: +0.23, 87: +0.19, 89: +0.14, 91: +0.12, 93: +0.07, 95: +0.01, 97: -0.01, 99: -0.07, 101: -0.13, 103: -0.17
- regime, cut 2018-07-01: cfo-survey regime check: dose from-2018-07-01 shift +0.10 SD, outcome -0.04 SD, r_break -0.001; favours b < 0, predicted b < 0: no flag. Pre-window check (descriptive): dose gap +0.44 SD against the gate rows (103 values in the 103 periods before the window); shifted median t +0.09, window-rotation median t +0.01 (40 rotations); shifted median against the side the regime shifts favour.
- regime, cut 2020-07-01 (shown): cfo-survey regime check: dose from-2020-07-01 shift +0.24 SD, outcome -0.36 SD, r_break -0.019; favours b < 0, predicted b < 0: no flag.
- smoothing screen (cfo-survey): n 272, acf1 -0.00, acf2 -0.00, VR(6) 0.81, zero share 0.68, class stale (2)
- rule (b), gate (h 12): cfo-survey regime check: n/a (0 rows before 2009-01-01, 151 from it; needs 24 a side). Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 151 rows (0 before / 151 from 2009-01-01), dose acf1 0.871: out of scope (dose acf1 0.871 < 0.9; 0 / 151 rows before / from 2009-01-01 (needs 24 a side)); STEP, FLAG n/a (fewer than 2 rows on a side); verdict: out of scope.
- rule (b), shown cell 1 (all rows, h 12): cfo-survey regime check: dose post-2008 shift -0.75 SD, outcome +0.79 SD, r_break -0.127; favours b < 0, predicted b < 0: FLAG (easy side). Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 273 rows (84 before / 189 from 2009-01-01), dose acf1 0.860: out of scope (dose acf1 0.860 < 0.9); STEP yes (Delta_x -0.75 SD, dose break 2007-09-30, -16 months from the cut, window +-24); FLAG yes (Delta_y +0.79 SD, favours b < 0, predicted b < 0); verdict: out of scope.

## Gate

- b -3.87948 per dose unit (-4.66568 per SD 1.2027), NW t -3.21, n 151
- rank of t among 41 earlier-dose calendars (most negative = 1): 1 (median +0.09, SD 2.05, 5-95% -2.53 .. +3.32)
- rank among 41 phase surrogates (gating): 4 (median -0.28, SD 2.09)
- rank among 41 iaaft surrogates (shown): 1 (median +0.08, SD 1.78)
- **FAIL**

## Shown cells (not gating)

- 1. all rows 2001-12 .. 2024-08: b -2.1722, t -1.51, n 273
-    rule (b) on cell 1 (descriptive): cfo-survey regime check: dose post-2008 shift -0.75 SD, outcome +0.79 SD, r_break -0.127; favours b < 0, predicted b < 0: FLAG (easy side). Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 273 rows (84 before / 189 from 2009-01-01), dose acf1 0.860: out of scope (dose acf1 0.860 < 0.9); STEP yes (Delta_x -0.75 SD, dose break 2007-09-30, -16 months from the cut, window +-24); FLAG yes (Delta_y +0.79 SD, favours b < 0, predicted b < 0); verdict: out of scope.
- 2. rows before the gate (waves to 2011, Greenwood-Shleifer's years): b +1.9850, t +0.73, n 122
- 3. no controls (the raw Greenwood-Shleifer regression): b -4.1408, t -2.76, n 151
- 4. c24 added (the market's year before c12's window): b -2.5776, t -2.95, n 151
- 5. horizon 3 months, NW 3: b +0.1602, t +0.20, n 151
- 6. raw level (no design demeaning): b -2.7962, t -2.26, n 151
- 7. ten-year expectation (design-demeaned): b -11.2828, t -2.53, n 151
- 8. without rows 2020-01 .. 2021-12: b -2.8309, t -2.77, n 127
- 9. by design: Duke waves (rows 2012-02 .. 2020-08): b -4.1597, t -3.24, n 103; new survey (rows 2020-09 .. 2024-08): b -5.6716, t -2.73, n 48
- 10. every wave one month staler: b -4.5885, t -3.36, n 151

Earlier-dose t's: 25: +2.77, 27: +2.82, 29: +2.80, 31: +2.56, 33: +2.37, 35: +2.15, 37: +0.94, 39: -0.13, 41: -0.96, 43: -2.14, 45: -2.47, 47: -2.65, 49: -2.72, 51: -2.52, 53: -2.42, 55: -2.47, 57: -1.75, 59: -0.17, 61: +1.14, 63: +1.44, 65: +1.94, 67: +1.98, 69: +2.40, 71: +2.77, 73: +3.22, 75: +3.32, 77: +3.45, 79: +3.69, 81: +1.80, 83: +0.28, 85: -0.10, 87: -0.20, 89: -0.73, 91: -1.01, 93: -1.38, 95: -1.32, 97: -1.22, 99: -0.85, 101: -0.17, 103: +0.49
