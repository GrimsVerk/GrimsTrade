# Gate `survey-mfg` (survey-mfg-1; card research/cards/survey-mfg-1.md)

Code `research/lib/surveymfg1.py`, one real run. Inputs: Manufacturing Business Outlook Survey (Federal Reserve Bank of Philadelphia; informational, educational and research use; file not committed), cached French factors. No Yahoo file, no P8 file, no network.

## Dry run (as pushed before the real run)

- survey file 1968-05 .. 2025-09 read to 2025-09 (689 months of `gafdfna`); coverage of shown series: `gafdfsa` 1968-05 .. 2025-09 (689), `cefdfna` 1968-05 .. 2025-09 (689), `gacdfna` 1968-05 .. 2025-09 (689)
- row m reads survey month m+1 (released on its third Thursday, inside row m+1)
- dose 1973-04 .. 2025-08: 629 periods, gaps > 1 0; SD 27.4736; on gate rows mean -2.3011, SD 27.4736
- lag-1 acf 0.907; |end - start| / SD 1.03; surrogate family iaaft; gating True
- gate rows 629 (1973-04 .. 2025-08); rows with all 40 shifted doses defined 526
- corr(dose, c12) +0.176, corr(dose, rv) -0.067 on gate rows
- rho_k: 25: -0.16, 27: -0.21, 29: -0.23, 31: -0.27, 33: -0.31, 35: -0.37, 37: -0.41, 39: -0.40, 41: -0.38, 43: -0.39, 45: -0.41, 47: -0.42, 49: -0.38, 51: -0.33, 53: -0.29, 55: -0.28, 57: -0.26, 59: -0.23, 61: -0.16, 63: -0.11, 65: -0.08, 67: -0.07, 69: -0.06, 71: -0.03, 73: -0.02, 75: -0.01, 77: -0.03, 79: -0.06, 81: -0.07, 83: -0.04, 85: -0.01, 87: +0.00, 89: +0.01, 91: +0.05, 93: +0.09, 95: +0.10, 97: +0.08, 99: +0.07, 101: +0.08, 103: +0.11
- regime, cut 2009-01-01: survey-mfg regime check: dose from-2009-01-01 shift +0.13 SD, outcome +0.18 SD, r_break +0.005; favours b > 0, predicted b < 0: no flag. Pre-window check (descriptive): dose gap n/a (0 dose values in the 103 periods before the window); shifted median t -0.20, window-rotation median t -0.05 (40 rotations); shifted median against the side the regime shifts favour.
- regime, cut 1999-07-01 (shown): survey-mfg regime check: dose from-1999-07-01 shift +0.16 SD, outcome -0.00 SD, r_break -0.000; favours b < 0, predicted b < 0: no flag.
- smoothing screen (survey-mfg): n 628, acf1 -0.14, acf2 -0.03, VR(6) 0.70, zero share 0.00, class raw (-)
- corr(dose, c1) +0.052 on gate rows (c1 = Mkt-RF of the release month)
- rule (b), gate (h 1): survey-mfg regime check: dose post-2008 shift +0.13 SD, outcome +0.18 SD, r_break +0.005; favours b > 0, predicted b < 0: no flag. Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 1-month outcome, 629 rows (428 before / 201 from 2009-01-01), dose acf1 0.906: out of scope (monthly 1-month outcome (sized on 3 and 12; stays on SQ-both)); STEP no (Delta_x +0.13 SD, dose break 1981-04-30, -333 months from the cut, window +-24); FLAG no (Delta_y +0.18 SD, favours b > 0, predicted b < 0); verdict: out of scope.
- rule (b), shown cell 1 (h 12): survey-mfg regime check: dose post-2008 shift +0.12 SD, outcome +0.52 SD, r_break +0.013; favours b > 0, predicted b < 0: no flag. Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 618 rows (428 before / 190 from 2009-01-01), dose acf1 0.911: in scope; STEP no (Delta_x +0.12 SD, dose break 1981-02-28, -335 months from the cut, window +-24); FLAG no (Delta_y +0.52 SD, favours b > 0, predicted b < 0); verdict: (b) does not act.

## Gate

- b +0.00457 per dose unit (+0.12567 per SD 27.4736), NW t +0.67, n 629
- rank of t among 41 earlier-dose calendars (most negative = 1): 28 (median -0.20, SD 1.08, 5-95% -1.70 .. +1.57)
- rank among 41 iaaft surrogates (gating): 27 (median -0.32, SD 1.37)
- rank among 41 phase surrogates (shown): 30 (median +0.09, SD 1.17)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b +0.0163, t +0.25, n 618
-    rule (b) on cell 1 (descriptive): survey-mfg regime check: dose post-2008 shift +0.12 SD, outcome +0.52 SD, r_break +0.013; favours b > 0, predicted b < 0: no flag. Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 618 rows (428 before / 190 from 2009-01-01), dose acf1 0.911: in scope; STEP no (Delta_x +0.12 SD, dose break 1981-02-28, -335 months from the cut, window +-24); FLAG no (Delta_y +0.52 SD, favours b > 0, predicted b < 0); verdict: (b) does not act.
- 2. no controls: b +0.0051, t +0.76, n 629
- 3. surveys 1973-05 .. 2003-02 (Campbell-Diebold's years): b -0.0034, t -0.44, n 358; surveys 2003-03 .. 2025-09 (after their sample): b +0.0414, t +2.86, n 271
- 4. outcome one month later (survey M before Mkt-RF of M+2; surveys 1973-05 .. 2025-08): b -0.0001, t -0.01, n 628
- 5. 12-month change: b +0.0097, t +1.39, n 629
- 6. raw unadjusted level: b +0.0076, t +1.01, n 629
- 7. adjusted level `gafdfsa` (revised seasonal factors): b +0.0073, t +0.91, n 629
- 8. future capital expenditures `cefdfna`, same transform: b -0.0187, t -1.11, n 629
- 9. current general activity `gacdfna`, same transform: b -0.0087, t -0.88, n 629
- 10. without surveys 2008-09 .. 2009-06: b +0.0028, t +0.40, n 619; without surveys 2020-03 .. 2021-12: b +0.0031, t +0.45, n 607

Earlier-dose t's: 25: +1.08, 27: +1.73, 29: +1.50, 31: +2.35, 33: +1.43, 35: +0.91, 37: +1.31, 39: +1.56, 41: +1.08, 43: +1.33, 45: +0.90, 47: +1.18, 49: +0.46, 51: -0.31, 53: -0.81, 55: -0.25, 57: +0.56, 59: -0.10, 61: -0.48, 63: -0.58, 65: -0.96, 67: -0.23, 69: -0.40, 71: -0.65, 73: -0.41, 75: -1.69, 77: -2.28, 79: -1.92, 81: -0.86, 83: -0.49, 85: +0.03, 87: +0.10, 89: +1.22, 91: -0.17, 93: +0.25, 95: -0.60, 97: -0.32, 99: -0.25, 101: -0.62, 103: -1.56
