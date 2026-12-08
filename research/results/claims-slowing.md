# W61 `claims-slowing`: results

Card: `research/cards/wide-35b.md`. Code: `research/lib/wide35.py w61`. One real run.

- ETA 539 initial claims SA weeks 1967-01-07 .. 2025-10-25: 3069; dose SD 0.180; gate rows 405.
- AC1 S(m) on the gate rows: mean 0.49, SD 0.19.
- Lag-1 acf 0.866; |end - start| / SD 1.66; surrogates `iaaft`, gating: True.
- **Gate: b +6.345 % per unit of D over 12 months, t +0.69; rank of t 16 of 41 (shifted), 6 of 41 (surrogates). Pass: False.**
- Shown, not gating: rank of t among 40 `phase` surrogates: 11 of 41.

Smoothing screen (`smoothscreen1`, weekly log ETA 539 initial claims SA levels):

| Period | Changes | acf1 | acf2 | VR6 | Class | Flags |
|---|---:|---:|---:|---:|---|---|
| ETA 539 initial claims SA 1967-1989 | 1199 | -0.32 | -0.07 | 0.39 | raw | - |
| ETA 539 initial claims SA 1990-2007 | 938 | -0.21 | -0.24 | 0.37 | raw | - |
| ETA 539 initial claims SA 2008-2019 | 625 | -0.20 | -0.19 | 0.36 | raw | - |
| ETA 539 initial claims SA 2020-2025 | 303 | +0.32 | +0.02 | 1.50 | raw | - |

| Cell | b, % | t | Rows |
|---|---:|---:|---:|
| Gate | +6.345 | +0.69 | 405 |
| Horizon 3 months (NW 3) | +0.975 | +0.36 | 405 |
| Horizon 6 months (NW 6) | +5.848 | +1.13 | 405 |
| No controls | +6.713 | +0.72 | 405 |
| Without rv | +6.844 | +0.75 | 405 |
| Variance reading: ln SD of residuals, detrended | +3.240 | +0.95 | 405 |
| Level S(m), not detrended | +6.790 | +0.67 | 405 |
| Rows 1991-01 .. 2007-12 | +7.638 | +0.65 | 204 |
| Rows 2008-01 .. 2024-09 | +6.787 | +0.67 | 201 |
| Without rows 2019-01 .. 2021-12 | +5.749 | +0.60 | 369 |

| Null | SD | share \|t\|>=2 | 5% | 50% | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shifted (k 25..103) | 1.17 | 0.07 | -1.79 | +0.13 | +1.84 | -2.13 | +2.34 |
| Surrogates (iaaft) | 1.02 | 0.07 | -1.85 | -0.19 | +1.33 | -2.87 | +2.04 |
| Surrogates (phase, shown) | 1.23 | 0.05 | -1.71 | -0.02 | +2.00 | -1.90 | +3.04 |

Shifted t by k: 25: -0.64, 27: -0.05, 29: +0.51, 31: +0.89, 33: +0.97, 35: +1.19, 37: +1.36, 39: +1.37, 41: +1.35, 43: +1.28, 45: +0.92, 47: +0.25, 49: -0.12, 51: -0.51, 53: -0.93, 55: -1.82, 57: -2.13, 59: -1.79, 61: -1.55, 63: -1.66, 65: -1.28, 67: -0.80, 69: -0.49, 71: -0.46, 73: -0.40, 75: -0.11, 77: +0.18, 79: +0.09, 81: -0.05, 83: +0.32, 85: +0.83, 87: +1.21, 89: +1.32, 91: +1.82, 93: +2.34, 95: +2.11, 97: +1.33, 99: +0.25, 101: -0.71, 103: -1.41

R61: not run (the gate failed)
