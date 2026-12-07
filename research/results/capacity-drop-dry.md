# W81 `capacity-drop`: dry run (no dose-outcome fit)

Card: `research/cards/wide-50.md`. Code: `research/lib/wide50.py` at d5aad072, `DRY=1`, 2026-12-07
08:15 UTC. Inputs fetched in the cloud on 2026-12-07. The regime lines read dose and outcome
means by era (the #272 diagnostic), no slope.

- French Mkt-RF months 1926-07 .. 2025-10 (read up to 2025-10)
- vintages 568 (1979-08 .. 2026-11); gap rows 1958-01 .. 2024-09: 801; gate months without a dose 0
- lag m - L counts on the gate rows: {0: 543}
- dose series 1970-12 .. 2024-09: 646, contiguous True
- gate rows 543 (1979-07 .. 2024-09); all 40 shifts defined True
- gap G on gate rows: mean -0.42, SD 3.82, min -13.54, max +5.68 (percentage points)
- hinge H > 0 in 0.61 of gate rows, 6 separate spells; by decade: 1970s 1.00, 1980s 0.60, 1990s 0.57, 2000s 0.33, 2010s 0.87, 2020s 0.75
- hinge H (dose series) mean 1.137, SD 1.370; on gate rows mean 1.187, SD 1.340; lag-1 acf 0.958; abs(end - start) / SD 0.00
- surrogate family: phase; gating: True
- corr(H, G) on gate rows +0.725; corr(H, rv) -0.215
- mean abs difference between the as-known and the current-vintage gap: 1.14 points (543 rows)
- rho_k: 25: -0.17, 27: -0.20, 29: -0.21, 31: -0.21, 33: -0.20, 35: -0.19, 37: -0.18, 39: -0.16, 41: -0.14, 43: -0.12, 45: -0.10, 47: -0.07, 49: -0.03, 51: +0.02, 53: +0.07, 55: +0.11, 57: +0.14, 59: +0.17, 61: +0.19, 63: +0.20, 65: +0.22, 67: +0.23, 69: +0.23, 71: +0.21, 73: +0.18, 75: +0.14, 77: +0.08, 79: +0.02, 81: -0.03, 83: -0.06, 85: -0.09, 87: -0.12, 89: -0.15, 91: -0.17, 93: -0.18, 95: -0.18, 97: -0.16, 99: -0.14, 101: -0.11, 103: -0.09
- cut 2009-01-01: W81 regime check: dose post-2008 shift +0.23 SD, outcome +0.48 SD, r_break +0.025; favours b > 0, predicted b < 0: no flag.
- cut 1995-01-01: W81 regime check: dose from 1995-01-01 shift -0.34 SD, outcome +0.05 SD, r_break -0.004; favours b < 0, predicted b < 0: no flag. (shown)
