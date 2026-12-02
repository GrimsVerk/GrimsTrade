# W60 `inflation-memory`: results

Card: `research/cards/wide-35.md`. Code: `research/lib/wide35.py`. One real run.

- CPI 1913-01 .. 2025-09; bond excess 1962-02 .. 2025-10; alpha 1931-01 .. 2025-09; dose SD 0.116; gate rows 405.
- DFA exponent a(m) on the gate rows: mean 0.64, SD 0.12.
- Lag-1 acf 0.883; |end - start| / SD 0.28; surrogates `phase`, gating: True; corr of D with 12-month CPI inflation -0.06.
- **Gate: b -4.480 % per unit of D over 12 months, t -0.62; rank of t 15 of 41 (shifted), 31 of 41 (surrogates). Pass: False.**
- Shown, not gating: rank of t among 40 `iaaft` surrogates: 33 of 41.

Smoothing screen (`smoothscreen1`, monthly log CPI levels):

| Period | Changes | acf1 | acf2 | VR6 | Class | Flags |
|---|---:|---:|---:|---:|---|---|
| CPI 1962-1979 | 215 | +0.47 | +0.56 | 3.50 | smoothed | 1b 1c 2 3a |
| CPI 1980-1999 | 239 | +0.60 | +0.38 | 2.68 | smoothed | 1a 1b 1c 2 3a |
| CPI 2000-2019 | 239 | +0.49 | +0.04 | 1.61 | mild | 3a |
| CPI 2020-2025 | 68 | +0.53 | +0.16 | 2.44 | smoothed | 1a 1c 3a |

| Cell | b, % | t | Rows |
|---|---:|---:|---:|
| Gate | -4.480 | -0.62 | 405 |
| Horizon 3 months (NW 3) | -3.679 | -1.57 | 405 |
| Horizon 6 months (NW 6) | -2.657 | -0.60 | 405 |
| No controls | -3.351 | -0.43 | 405 |
| Without rv | -3.713 | -0.50 | 405 |
| Level dose a(m), not detrended | -5.105 | -0.83 | 405 |
| AR(4) sum of coefficients, detrended | -13.138 | -2.05 | 405 |
| + 60-month change of the 10-year yield | -4.756 | -0.64 | 405 |
| + 12-month CPI inflation | -7.213 | -1.01 | 405 |
| Rows 1991-01 .. 2007-12 | +4.885 | +0.62 | 204 |
| Rows 2008-01 .. 2024-09 | -2.747 | -0.24 | 201 |
| Without rows 2020-01 .. 2023-12 | -1.459 | -0.22 | 357 |

| Null | SD | share \|t\|>=2 | 5% | 50% | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shifted (k 25..103) | 1.13 | 0.17 | -2.11 | -0.97 | +1.73 | -2.61 | +2.50 |
| Surrogates (phase) | 1.24 | 0.10 | -1.96 | -0.14 | +1.91 | -2.52 | +2.35 |
| Surrogates (iaaft, shown) | 1.44 | 0.15 | -2.02 | +0.14 | +2.29 | -2.85 | +4.56 |

Shifted t by k: 25: +2.50, 27: +2.45, 29: +1.70, 31: +0.30, 33: -0.88, 35: -1.59, 37: -2.06, 39: -2.61, 41: -2.46, 43: -1.40, 45: -0.34, 47: +0.08, 49: -0.06, 51: -0.35, 53: -0.43, 55: -0.53, 57: -0.80, 59: -1.03, 61: -1.17, 63: -1.49, 65: -2.02, 67: -2.09, 69: -1.84, 71: -1.74, 73: -1.68, 75: -1.47, 77: -1.03, 79: -0.90, 81: -0.98, 83: -0.69, 85: -0.37, 87: +0.01, 89: -0.02, 91: -0.17, 93: -0.64, 95: -1.21, 97: -1.51, 99: -1.51, 101: -1.44, 103: -0.96

R60: not run (the gate failed)
