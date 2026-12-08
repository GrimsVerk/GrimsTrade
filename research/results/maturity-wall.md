# Gate W116 `maturity-wall` (maturity-wall-1; card research/cards/maturity-wall-1.md)

Code `research/lib/maturitywall1.py`, one real run. Inputs: the Board's Z.1 package (`fed-ddp/z1-2026-12-08/`), the Board's Z.1 release-dates page and archived release data files (`maturity-wall-1/z1-archive/2026-12-08/`), H.15 and G.17 packages, cached French factors (no Yahoo file, no P8 file). Source: Board of Governors of the Federal Reserve System.

## Dry run (as pushed before the real run)

- Z.1 FL104140006.Q today's vintage (2026-12-08): continuous quarters 1951-12-31 .. 2026-06-30 (299); largest |100 x parts ratio - series| 0.0004 pp
- release-dates page: 119 listed releases 1996-09-12 .. 2026-03-19; quarters dated by the list 119, lag median 71 days, range 64 .. 107; L_max 107 days (rule for the 180 other quarters)
- dose D quarters 1956-12-31 .. 2026-06-30 (279)
- dose 1957-03 .. 2024-09: 811 periods, gaps > 1 0; SD 2.7477; on gate rows mean -0.0426, SD 2.9090
- lag-1 acf 0.989; |end - start| / SD 0.12; surrogate family phase; gating True
- gate rows 708 (1965-10 .. 2024-09); rows with all 40 shifted doses defined 708
- corr(dose, c12) -0.114, corr(dose, rv) +0.093, corr(dose, ts) -0.359, corr(dose, ip) -0.250 on gate rows
- rho_k: 25: +0.38, 27: +0.33, 29: +0.28, 31: +0.23, 33: +0.19, 35: +0.15, 37: +0.11, 39: +0.08, 41: +0.06, 43: +0.03, 45: +0.01, 47: +0.00, 49: -0.01, 51: -0.02, 53: -0.02, 55: -0.02, 57: -0.02, 59: -0.01, 61: -0.00, 63: +0.01, 65: +0.02, 67: +0.02, 69: +0.03, 71: +0.04, 73: +0.05, 75: +0.06, 77: +0.07, 79: +0.08, 81: +0.09, 83: +0.10, 85: +0.10, 87: +0.11, 89: +0.11, 91: +0.11, 93: +0.11, 95: +0.11, 97: +0.10, 99: +0.09, 101: +0.09, 103: +0.08
- regime, cut 2009-01-01: maturity-wall regime check: dose from-2009-01-01 shift +0.11 SD, outcome +0.56 SD, r_break +0.013; favours b > 0, predicted b > 0: no flag.
- regime, cut 1995-07-01 (shown): maturity-wall regime check: dose from-1995-07-01 shift -0.42 SD, outcome +0.22 SD, r_break -0.023; favours b < 0, predicted b > 0: no flag.
- smoothing screen (maturity-wall): n 810, acf1 -0.00, acf2 +0.00, VR(6) 1.36, zero share 0.67, class stale (2)
- corr(dose, c1) -0.007 on gate rows
- #272 line with pre-window and rule (b): maturity-wall regime check: dose post-2008 shift +0.11 SD, outcome +0.56 SD, r_break +0.013; favours b > 0, predicted b > 0: no flag. Pre-window check (descriptive): dose gap +0.31 SD against the gate rows (103 values in the 103 periods before the window); shifted median t -0.52, window-rotation median t -0.48 (40 rotations); shifted median against the side the regime shifts favour. Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 708 rows (518 before / 190 from 2009-01-01), dose acf1 0.989: in scope; STEP no (Delta_x +0.11 SD, dose break 1987-01-31, -264 months from the cut, window +-24); FLAG no (Delta_y +0.56 SD, favours b > 0, predicted b > 0); verdict: (b) does not act.
- archived releases read 39 (2016-09-16 .. 2026-03-19; last quarters 2016-06-30 .. 2025-12-31); share column taken from the parts in 0
- share, first release against today: corr +0.746, mean |diff| 1.368 pp, largest 3.559 pp
- dose, as computed in the release against today's: corr +0.889, mean |diff| 0.20 gate-row SD, largest 0.52 SD
- real-time rows 98 (2016-08 .. 2024-09)

## Gate

- b -0.05816 per dose unit (-0.16918 per SD 2.9090), NW t -0.10, n 708
- rank of t among 41 earlier-dose calendars (most positive = 1): 17 (median -0.52, SD 0.79, 5-95% -1.03 .. +1.06)
- rank among 41 phase surrogates (gating): 23 (median -0.06, SD 1.31)
- rank among 41 iaaft surrogates (shown): 18 (median -0.40, SD 1.07)
- SQ-both: fail
- Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 708 rows (518 before / 190 from 2009-01-01), dose acf1 0.989: in scope; STEP no (Delta_x +0.11 SD, dose break 1987-01-31, -264 months from the cut, window +-24); FLAG no (Delta_y +0.56 SD, favours b > 0, predicted b > 0); verdict: (b) does not act.
- real-time check (iii): b -0.3516 on 98 rows -> not met
- **FAIL**

## Shown cells (not gating)

- 1. c12, c1, rv only: b -0.0617, t -0.12, n 708
- 2. no controls: b +0.0278, t +0.06, n 708
- 3. horizon 3 months, NW 3: b -0.0674, t -0.36, n 708
- 4. rows to 1995-06: b +0.3157, t +0.49, n 357; from 1995-07: b -0.8288, t -0.87, n 351; from 2012-07: b -3.9847, t -4.16, n 147
- 5. archived-vintage rows, real-time dose: b -0.3516, t -0.26, n 98 (condition (iii)); same rows, today's dose: b -2.4830, t -2.05, n 98
- 6. raw share s as the dose: b -0.1497, t -0.72, n 708
- 7. every quarter dated by the L_max rule: b -0.0583, t -0.11, n 708
- 8. without 2007-07 .. 2009-12: b +0.2664, t +0.54, n 678; without 2020-01 .. 2021-12: b -0.0413, t -0.07, n 684

Earlier-dose t's: 25: -0.74, 27: -0.80, 29: -0.79, 31: -0.74, 33: -0.62, 35: -0.43, 37: -0.17, 39: +0.12, 41: +0.38, 43: +0.59, 45: +0.78, 47: +0.93, 49: +1.01, 51: +1.05, 53: +1.07, 55: +1.08, 57: +1.03, 59: +0.95, 61: +0.81, 63: +0.66, 65: +0.47, 67: +0.29, 69: +0.06, 71: -0.17, 73: -0.40, 75: -0.63, 77: -0.84, 79: -0.99, 81: -1.02, 83: -1.00, 85: -0.95, 87: -0.88, 89: -0.84, 91: -0.81, 93: -0.78, 95: -0.80, 97: -0.90, 99: -1.03, 101: -1.12, 103: -1.22
