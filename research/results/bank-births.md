# W49 `bank-births`: results

Card: `research/cards/wide-31b.md`. Code: `research/lib/wide31.py w49`. One real run.
Row months below are the card's m (the code's m' minus 3).

- FDIC records 13431; births 1940-01 .. 2025-10: 10281 (all classes 11516); dose SD 0.733; gate rows 402.
- Lag-1 acf 0.991; |end - start| / SD 1.63; surrogates `iaaft`, gating: True.
- **Gate: b -2.044 % per unit of H over 12 months, t -1.20; rank of -t 14 of 41 (shifted), 6 of 41 (surrogates). Pass: False.**

| Cell | b, % | t | Rows |
|---|---:|---:|---:|
| Gate | -2.044 | -1.20 | 402 |
| Horizon 3 months (NW 3) | -0.574 | -1.20 | 402 |
| Horizon 6 months (NW 6) | -1.028 | -1.21 | 402 |
| No controls | -1.982 | -1.06 | 402 |
| Without rv | -1.959 | -1.06 | 402 |
| All classes (savings institutions included) | -2.639 | -1.58 | 402 |
| Rows 1991-01 .. 2007-12 | -0.326 | -0.06 | 204 |
| Rows 2008-01 .. 2024-06 | -1.357 | -0.76 | 198 |
| Without rows 2009-01 .. 2013-12 | +2.088 | +0.84 | 342 |

| Null | SD | share \|t\|>=2 | 5% | 50% | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shifted (k 25..103) | 0.69 | 0.00 | -1.92 | -0.80 | +0.10 | -1.98 | +0.20 |
| Surrogates (iaaft) | 1.31 | 0.10 | -2.29 | +0.37 | +1.91 | -2.79 | +3.04 |

Shifted t by k: 25: -1.58, 27: -1.53, 29: -1.60, 31: -1.65, 33: -1.73, 35: -1.86, 37: -1.92, 39: -1.98, 41: -1.92, 43: -1.83, 45: -1.71, 47: -1.50, 49: -1.29, 51: -1.01, 53: -0.80, 55: -0.57, 57: -0.39, 59: -0.26, 61: -0.11, 63: -0.07, 65: +0.01, 67: +0.10, 69: +0.20, 71: +0.17, 73: +0.03, 75: -0.11, 77: -0.23, 79: -0.44, 81: -0.69, 83: -0.81, 85: -0.87, 87: -0.93, 89: -1.04, 91: -1.03, 93: -0.91, 95: -0.76, 97: -0.63, 99: -0.48, 101: -0.30, 103: -0.21

R49: not run (the gate failed)
