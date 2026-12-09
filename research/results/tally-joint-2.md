# tally-joint-2: results, 2026-12-08 16:57 UTC

Card `research/cards/tally-joint-2.md`. W41n's J3s8 joint draws (tally-joint-1's fallback variant) on the correct side: the original (tally-joint-1, mirror side), A (tally-joint-1's code after tally-6's fix, same seeds) and B (independent implementation, `research/lib/tallyjoint2_indep.py`). Descriptive, post hoc.

## 1. Same draws, three ways

| Comparison | quantity | largest gap / count |
|---|---|---:|
| B's rebuilt outer dose vs A's (40 batches) | max abs gap; NaN pattern same | 0.0e+00; yes |
| B vs A | b, t (all r, all draws) | 2.1e-14, 1.8e-14 |
| B vs A | planted slopes, residual SD of the drawn dose | 4.4e-15, 2.2e-16 |
| B vs A | shifted rank, IAAFT rank: cells differing | 0, 0 |
| B vs A | nested S 95% abs t (where computed); computed in the same cells | 1.0e-14; yes |
| B vs A | rule (d) booleans differing (of 10,000) | 0 |
| A vs original | t at r 0: max abs(A + original) | 0.0e+00 |
| A vs original | residual SD of the drawn dose, planted slopes | 0.0e+00, 0.0e+00 |

## 2. Side check of every gate in the readings

Each loaded adapter's real t must equal -(predicted sign) x (record t): the adapters put the predicted side on the negative side, where the fitter plants.

| Gate | predicted b | record t | expected adapter t | loaded adapter t | ok |
|---|---|---:|---:|---:|---|
| W38 | < 0 | -1.88 | -1.88 | -1.875 | yes |
| W39 | < 0 | +0.17 | +0.17 | +0.173 | yes |
| W41n | < 0 | -1.27 | -1.27 | -1.273 | yes |
| W53 | < 0 | -2.71 | -2.71 | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) |
| W54 | < 0 | -1.20 | -1.20 | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) |
| W55 | < 0 | -1.37 | -1.37 | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) |
| W56 | < 0 | -2.24 | -2.24 | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) |
| W59 | < 0 | -0.23 | -0.23 | -0.229 | yes |
| W57 | < 0 | +1.91 | +1.91 | +1.911 | yes |
| W50 | > 0 | +0.39 | -0.39 | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) |

## 3. W41n rule (d) power (%), J3s8 joint draws

| Draws | r 0% | r 0.25% | r 0.5% | r 0.75% | r 1% | r 1.25% | r 1.5% | r 2% | r 3% | r 4% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| original (mirror side) | 1.3 | 8.4 | 14.7 | 20.2 | 25.9 | 32.3 | 36.9 | 46.5 | 65.9 | 78.5 |
| A (code path, fixed) | 1.5 | 8.4 | 15.3 | 21.4 | 28.0 | 34.3 | 39.6 | 50.2 | 68.9 | 82.0 |
| B (independent) | 1.5 | 8.4 | 15.3 | 21.4 | 28.0 | 34.3 | 39.6 | 50.2 | 68.9 | 82.0 |
| own PS run, mirror (tally-3) | 2.2 | 12.9 | 19.4 | 26.2 | 33.6 | 41.3 | 46.9 | 57.4 | 74.2 | 83.8 |
| own PS run, correct (tally-6) | 2.0 | 8.4 | 15.0 | 21.7 | 27.6 | 33.8 | 38.8 | 49.5 | 68.1 | 81.5 |

Correct minus mirror side at r 1% (same draws): +2.1 points (paired MC SE 2.3). Check (b) row of W41n on the correct side (B against the corrected own run), z at r 0%, 0.25%, 0.5%, 1%, 2%, 4%: -0.9, +0.0, +0.2, +0.2, +0.3, +0.3.

## 4. J3s8 readings: original, A, B (r90 / r95)

| Reading | original | B on the original draws | A | **B** | r95 change |
|---|---|---|---|---|---:|
| main | 0.68% / 0.84% | 0.68% / 0.84% | 0.68% / 0.84% | **0.68% / 0.84%** | +0.0% |
| five joint, W38 / W39 own runs independent | 0.69% / 0.90% | 0.69% / 0.90% | 0.69% / 0.90% | **0.69% / 0.90%** | +0.0% |
| S1: W57 bounded with the five | 0.79% / 0.96% | 0.79% / 0.96% | 0.79% / 0.96% | **0.79% / 0.96%** | +0.0% |
| reference: all eight independent (J3 marginals) | 0.55% / 0.69% | 0.55% / 0.69% | 0.55% / 0.69% | **0.55% / 0.69%** | +0.0% |
| the five alone, joint | 1.41% / 1.78% | 1.41% / 1.78% | 1.41% / 1.78% | **1.41% / 1.78%** | +0.0% |
| the five alone, independent | 0.89% / 1.15% | 0.89% / 1.15% | 0.89% / 1.15% | **0.89% / 1.15%** | +0.0% |
| W38 / W39, joint | 1.33% / 1.59% | 1.33% / 1.59% | 1.33% / 1.59% | **1.33% / 1.59%** | +0.0% |
| side (post hoc set): without W41, W41n in the JST draw, W50 independent | 0.54% / 0.69% | 0.54% / 0.69% | 0.56% / 0.71% | **0.56% / 0.71%** | +2.9% |

F at r 0 / 0.5 / 1 / 2%, side reading: original 0.7162 / 0.1145 / 0.0089 / 0.0000; B 0.7169 / 0.1280 / 0.0095 / 0.0000.

W38 / W39 / W41n all fail, joint (r grid 0%, 0.25%, 0.5%, 0.75%, 1%, 1.25%, 1.5%, 2%, 3%, 4%): original 0.903 / 0.687 / 0.500 / 0.313 / 0.166 / 0.079 / 0.036 / 0.007 / 0.000 / 0.000; B 0.902 / 0.709 / 0.539 / 0.338 / 0.173 / 0.080 / 0.036 / 0.011 / 0.000 / 0.000.

