# W77 `employment-turnover`: dry run (no b or t)

Card: `research/cards/wide-48.md`. `DRY=1 uv run python -I research/lib/wide48.py`.

- coverage: CES1000000001 1939-01..2026-10, CES2000000001 1939-01..2026-10, CES3100000001 1939-01..2026-10, CES3200000001 1939-01..2026-10, CES4142000001 1939-01..2026-10, CES4200000001 1939-01..2026-10, CES4300000001 1972-01..2026-10, CES4422000001 1964-01..2026-10, CES5000000001 1939-01..2026-10, CES5500000001 1939-01..2026-10, CES6000000001 1939-01..2026-10, CES6500000001 1939-01..2026-10, CES7000000001 1939-01..2026-10, CES8000000001 1939-01..2026-10, CES9000000001 1939-01..2026-10
- shares 1939-01 .. 2026-10: 1054 months, contiguous True
- turnover T 1940-01 .. 2026-10; max 8.88 at 1946-02; mean by decade: 1940s 3.02, 1950s 1.20, 1960s 0.70, 1970s 0.97, 1980s 0.98, 1990s 0.78, 2000s 0.95, 2010s 0.57, 2020s 1.14
- dose 1945-01 .. 2026-10: 982, contiguous True
- gate rows 849 (1954-01 .. 2024-09); all 40 shifts defined True
- dose (full) mean -0.050, SD 0.466; on gate rows mean -0.004, SD 0.443; lag-1 acf 0.939; |end - start| / SD 0.24
- surrogate family: phase; gating: True
- corr(D, 12-month employment growth) on gate rows -0.627
- rho_k: 25: -0.16, 27: -0.18, 29: -0.20, 31: -0.21, 33: -0.20, 35: -0.19, 37: -0.17, 39: -0.14, 41: -0.09, 43: -0.05, 45: -0.04, 47: -0.06, 49: -0.08, 51: -0.11, 53: -0.11, 55: -0.10, 57: -0.10, 59: -0.10, 61: -0.10, 63: -0.10, 65: -0.12, 67: -0.13, 69: -0.13, 71: -0.12, 73: -0.12, 75: -0.11, 77: -0.09, 79: -0.06, 81: -0.03, 83: +0.02, 85: +0.05, 87: +0.06, 89: +0.08, 91: +0.09, 93: +0.07, 95: +0.05, 97: +0.04, 99: +0.02, 101: +0.01, 103: +0.03
- cut 2009-01-01: W77 regime check: dose post-2008 shift +0.16 SD, outcome +0.49 SD, r_break +0.014; favours b > 0, predicted b > 0: no flag.
- cut 1984-01-01: W77 regime check: dose from 1984-01-01 shift -0.03 SD, outcome +0.24 SD, r_break -0.002; favours b < 0, predicted b > 0: no flag. (shown)
