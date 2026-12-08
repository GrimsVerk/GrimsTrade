# W48 `inventory-build`: results

Card: `research/cards/wide-31.md`. Code: `research/lib/wide31.py w48`. One real run.
Row months below are the card's m (the code's m' minus 2).

- BEA real manufacturing and trade inventories (P8 copy) months 1967-01 .. 2025-10: 706; dose SD 0.030; gate rows 403.
- Lag-1 acf 0.983; |end - start| / SD 0.94; surrogates `phase`, gating: True.
- **Gate: b +32.551 % per unit of H over 12 months, t +0.58; rank of -t 26 of 41 (shifted), 29 of 41 (surrogates). Pass: False.**

| Cell | b, % | t | Rows |
|---|---:|---:|---:|
| Gate | +32.551 | +0.58 | 403 |
| Horizon 3 months (NW 3) | +9.923 | +0.53 | 403 |
| Horizon 6 months (NW 6) | +19.060 | +0.57 | 403 |
| No controls | +28.435 | +0.46 | 403 |
| Without rv | +27.957 | +0.48 | 403 |
| Quarterly-growth dose ln I(m) - ln I(m-3), detrended | +86.674 | +0.47 | 403 |
| Rows 1991-01 .. 2007-12 | +74.127 | +0.87 | 204 |
| Rows 2008-01 .. 2024-07 | -12.401 | -0.31 | 199 |
| Rows 2010-01 .. 2024-07 (post-publication) | -19.899 | -0.29 | 175 |
| Without rows 2008-01 .. 2009-12 | +84.498 | +1.45 | 379 |

| Null | SD | share \|t\|>=2 | 5% | 50% | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shifted (k 25..103) | 1.13 | 0.12 | -2.21 | +0.06 | +0.99 | -2.30 | +1.04 |
| Surrogates (phase) | 1.29 | 0.20 | -2.20 | -0.05 | +2.03 | -2.94 | +2.37 |

Shifted t by k: 25: -1.65, 27: -1.97, 29: -2.20, 31: -2.30, 33: -2.29, 35: -2.20, 37: -2.06, 39: -1.71, 41: -1.32, 43: -0.88, 45: -0.48, 47: -0.03, 49: +0.37, 51: +0.64, 53: +0.86, 55: +0.93, 57: +0.99, 59: +0.99, 61: +1.00, 63: +1.04, 65: +0.98, 67: +0.90, 69: +0.78, 71: +0.62, 73: +0.40, 75: +0.01, 77: -0.35, 79: -0.73, 81: -1.02, 83: -1.05, 85: -0.93, 87: -0.53, 89: -0.21, 91: +0.10, 93: +0.34, 95: +0.49, 97: +0.63, 99: +0.66, 101: +0.66, 103: +0.59

R48: not run (the gate failed)
