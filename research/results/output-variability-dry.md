# W80 `output-variability`: dry run (counts only, 2026-12-07 06:28 UTC)

Card: `research/cards/wide-49.md`. `DRY=1 uv run python -I research/lib/wide49.py`. No fit was run.

- French Mkt-RF months 1926-07 .. 2025-10 (read up to 2025-10)
- vintages 1174 (1927-01-31 .. 2024-10-31); V rows 1926-12 .. 2024-09: 1174; rows without V 0
- lag m - L counts: {0: 1165, 1: 9}
- V max 9.90 at 1934-01; mean by decade: 1920s 2.34, 1930s 4.60, 1940s 2.45, 1950s 1.82, 1960s 0.91, 1970s 0.71, 1980s 0.67, 1990s 0.47, 2000s 0.57, 2010s 0.49, 2020s 1.65
- share of zero latest monthly changes by decade (rounding): 1920s 0.16, 1930s 0.10, 1940s 0.11, 1950s 0.20, 1960s 0.04, 1970s 0.02, 1980s 0.06, 1990s 0.03, 2000s 0.00, 2010s 0.00, 2020s 0.00
- dose 1931-12 .. 2024-09: 1114, contiguous True
- gate rows 1011 (1940-07 .. 2024-09); all 40 shifts defined True
- dose (full) mean -0.035, SD 0.525; on gate rows mean -0.052, SD 0.533; lag-1 acf 0.959; |end - start| / SD 1.23
- surrogate family: iaaft; gating: True
- corr(D, G) on gate rows -0.462; corr(D, rv) +0.231
- rho_k: 25: -0.09, 27: -0.12, 29: -0.14, 31: -0.15, 33: -0.15, 35: -0.15, 37: -0.14, 39: -0.13, 41: -0.12, 43: -0.13, 45: -0.14, 47: -0.15, 49: -0.18, 51: -0.20, 53: -0.22, 55: -0.22, 57: -0.20, 59: -0.16, 61: -0.11, 63: -0.07, 65: -0.05, 67: -0.03, 69: -0.04, 71: -0.04, 73: -0.03, 75: -0.02, 77: -0.00, 79: +0.01, 81: +0.03, 83: +0.03, 85: +0.01, 87: -0.02, 89: -0.06, 91: -0.08, 93: -0.11, 95: -0.14, 97: -0.15, 99: -0.15, 101: -0.14, 103: -0.14
- cut 2009-01-01: W80 regime check: dose post-2008 shift +0.28 SD, outcome +0.39 SD, r_break +0.016; favours b > 0, predicted b > 0: FLAG (easy side).
- cut 1984-01-01: W80 regime check: dose from 1984-01-01 shift +0.15 SD, outcome +0.07 SD, r_break +0.003; favours b > 0, predicted b > 0: no flag. (shown)
