# W75 `rule-intensity`: results

Card: `research/cards/wide-46.md`. Code: `research/lib/wide46.py`. One real run.

- counts 1995-01 .. 2026-11: 383 months, contiguous True; significant 1996-01 .. 2026-11: 371
- dose 1996-03 .. 2026-11: 369, contiguous True
- gate rows 249 (2004-10 .. 2025-06); all 40 shifts defined True
- dose (full) mean -0.017, SD 0.117; on gate rows mean -0.019, SD 0.109; lag-1 acf 0.718; |end - start| / SD 2.29
- surrogate family: iaaft; gating: False
- rho_k: 25: -0.07, 27: +0.05, 29: -0.04, 31: -0.04, 33: -0.05, 35: -0.21, 37: -0.05, 39: -0.10, 41: +0.02, 43: +0.01, 45: -0.04, 47: +0.12, 49: +0.07, 51: +0.08, 53: +0.03, 55: +0.13, 57: +0.19, 59: +0.11, 61: -0.05, 63: -0.15, 65: -0.04, 67: -0.08, 69: -0.02, 71: -0.02, 73: +0.06, 75: +0.15, 77: +0.05, 79: -0.01, 81: -0.18, 83: -0.28, 85: -0.27, 87: -0.10, 89: -0.02, 91: +0.03, 93: +0.21, 95: +0.29, 97: +0.28, 99: +0.04, 101: -0.02, 103: -0.00
- cut 2009-01-01: W75 regime check: dose post-2008 shift +0.09 SD, outcome +0.77 SD, r_break +0.012; favours b > 0, predicted b > 0: no flag.
- cut 2017-01-01: W75 regime check: dose from 2017-01-01 shift -0.21 SD, outcome +0.16 SD, r_break -0.008; favours b < 0, predicted b > 0: no flag.
- **Gate: b -1.159 % over three months per unit of D (-0.136 % per SD of 0.117), NW t -0.26 (predicted b > 0), 249 rows; rank of t 30 of 41 (shifted), 31 of 41 (iaaft surrogates, gating: False). Pass: False.**
- Shown, not gating: rank among 40 `phase` surrogates: 23 of 41.

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 0.91 | 0.05 | -1.49 | +0.17 | +1.32 | -2.34 | +2.43 |
| iaaft | 1.25 | 0.12 | -2.45 | -0.03 | +1.76 | -3.17 | +2.11 |
| phase | 1.01 | 0.03 | -1.67 | -0.07 | +1.45 | -2.01 | +1.78 |

Shifted t by k: 25: +0.12, 27: +1.22, 29: +0.65, 31: +0.74, 33: +0.14, 35: +0.55, 37: +1.16, 39: +0.38, 41: +0.25, 43: +0.54, 45: -0.15, 47: +0.19, 49: +0.56, 51: +0.25, 53: +0.54, 55: +0.04, 57: +0.19, 59: +0.07, 61: -1.49, 63: -1.53, 65: -0.66, 67: -0.13, 69: +0.15, 71: -0.69, 73: -0.31, 75: -0.95, 77: -0.49, 79: +0.85, 81: +1.74, 83: +2.43, 85: +1.02, 87: +1.08, 89: +0.68, 91: -0.28, 93: -1.26, 95: -2.34, 97: -0.14, 99: -0.28, 101: +0.14, 103: +1.30

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| Horizon 1 month (NW 0) | -1.889 | -0.78 | 249 |
| Horizon 6 months (NW 6) | +5.482 | +0.58 | 246 |
| Horizon 12 months (NW 12) | +13.618 | +1.13 | 240 |
| No controls | +0.222 | +0.04 | 249 |
| Significant final rules only (not as-known) | -0.983 | -0.62 | 249 |
| Rows 2004-10 .. 2014-12 | -11.865 | -1.02 | 123 |
| Rows 2015-01 .. 2025-06 | +2.770 | +0.55 | 126 |
| Without transition-window rows (2008, 2016, 2020, 2024) | -3.224 | -0.68 | 214 |
| Without rows 2019-10 .. 2020-12 | -5.095 | -1.15 | 234 |
| Twelve-month window (D12) | +10.044 | +1.03 | 249 |

## Smoothing screen (monthly ln N)

| Series | n | acf1 | acf2 | VR6 | class | flags |
|---|---:|---:|---:|---:|---|---|
| ln N 1995-2009 | 179 | -0.53 | +0.03 | 0.21 | raw | - |
| ln N 2010-2025 | 191 | -0.51 | +0.05 | 0.18 | raw | - |
