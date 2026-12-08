# survey-mfg-1 dry run (dose, nulls, regime lines; no dose-outcome fit at shift 0)

## Gate `survey-mfg`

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
