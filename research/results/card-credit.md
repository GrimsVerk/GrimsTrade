# W51 `card-credit`: results

Card: `research/cards/wide-32.md`. Code: `research/lib/wide32.py`. One real run.
Row months below are the card's decision month e (the code's m' plus 1).

- ALFRED vintages 348; e - L counts {2: 346, 3: 1}.
- Dose defined e 1974-04 .. 2025-10; SD 0.1117; gate rows 406.
- Lag-1 acf 0.947; |end - start| / SD 0.95; surrogates `phase`, gating: True.
- **Gate: b -12.386 % per unit of H over 12 months, t -0.42; rank of -t 16 of 41 (shifted), 16 of 41 (surrogates). Pass: False.**

| Cell | b, % | t | Rows |
|---|---:|---:|---:|
| Gate | -12.386 | -0.42 | 406 |
| Horizon 3 months (NW 3) | -12.585 | -1.26 | 406 |
| Horizon 6 months (NW 6) | -21.783 | -1.19 | 406 |
| No controls | -15.769 | -0.55 | 406 |
| Without rv | -14.977 | -0.50 | 406 |
| As-known rows only (1996-12 .. 2024-10) | -34.825 | -0.96 | 335 |
| Latest-vintage dose (2025-11-30, L = e - 2) | -7.899 | -0.29 | 406 |
| Rows 1991-01 .. 2007-12 | -33.894 | -0.50 | 204 |
| Rows 2008-01 .. 2024-10 | -33.109 | -1.42 | 202 |
| Without rows 2008-07 .. 2010-12 | +6.661 | +0.21 | 376 |
| Without rows 2020-03 .. 2021-06 | -7.113 | -0.22 | 390 |

| Null | SD | share \|t\|>=2 | 5% | 50% | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shifted (k 25..103) | 0.96 | 0.00 | -1.57 | -0.02 | +1.34 | -1.66 | +1.39 |
| Surrogates (phase) | 1.53 | 0.23 | -2.05 | +0.35 | +2.62 | -2.58 | +3.33 |

Shifted t by k: 25: +1.35, 27: +1.13, 29: +0.90, 31: +0.70, 33: +0.59, 35: +0.52, 37: +0.51, 39: +0.49, 41: +0.43, 43: +0.39, 45: +0.27, 47: +0.05, 49: -0.10, 51: -0.20, 53: -0.24, 55: -0.35, 57: -0.43, 59: -0.51, 61: -0.68, 63: -0.85, 65: -0.97, 67: -1.05, 69: -1.15, 71: -1.32, 73: -1.49, 75: -1.60, 77: -1.66, 79: -1.57, 81: -1.35, 83: -1.00, 85: -0.61, 87: -0.20, 89: +0.29, 91: +0.67, 93: +0.94, 95: +1.10, 97: +1.30, 99: +1.39, 101: +1.34, 103: +1.30

R51: not run (the gate failed)
