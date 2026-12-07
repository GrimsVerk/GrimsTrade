# regime-null-1, Part 1: the real gates under each family (descriptive)

Card: `research/cards/regime-null-1.md`. Code: `research/lib/regimenull1.py real`.
Cached inputs only (CFTC TFF zips; Yahoo daily files cached 2026-11-12, read as cached,
no new Yahoo request; NY Fed fails file; French factors; Ritter IPO sheet). Nothing is
re-scored: ranks are shown for the comparison of families only.

## W86 (design D86; predicted sign +)

- rows 848; true t -0.7849 (stored -0.78); with the post-2008 dummy -0.6399; F2 blocks (grid positions) [(104754, 105644)] = F1 (merged)
- check against the gate's own code: t -0.784949, max shifted-t gap 8.4e-14

| Family | true t | median | SD | min | max | negative | rank of true t |
|---|---:|---:|---:|---:|---:|---:|---:|
| F0 | -0.78 | -1.28 | 0.52 | -2.29 | -0.69 | 40 of 40 | 6 of 41 |
| F1 | -0.78 | -0.34 | 0.60 | -1.62 | +0.43 | 27 of 40 | 25 of 41 |
| F2 | -0.78 | -0.34 | 0.60 | -1.62 | +0.43 | 27 of 40 | 25 of 41 |
| B | -0.64 | +0.29 | 0.87 | -1.40 | +1.50 | 16 of 40 | 30 of 41 |

### W86: where the lean sits (fixed on the card)

- dose before the window (102 report weeks, 104649 .. 104753 week index): mean +0.2124 against -0.1642 on the gate rows; gap +3.28 SD of the gate-row dose
- rows from 2010-09-01 (771 rows): true t +0.16; F0 median +0.59 (15 of 40 negative); F1 median +0.33
- rows before 2010-09-01 (77 rows): true t -2.54; F0 median -1.55 (38 of 40 negative); F1 median -0.30
- full rows: F0 median -1.28, F1 median -0.34; card's reading: pre-window import if F1's median is within +-0.5 of 0: **True**

## W58 (design D58; predicted sign -)

- rows 1021; true t +1.1569 (stored +1.16); with the post-2008 dummy +1.1622; F2 blocks (grid positions) [(104521, 104770), (104771, 105645)]
- check against the gate's own code: t +1.156880, max shifted-t gap 0.0e+00

| Family | true t | median | SD | min | max | negative | rank of true t |
|---|---:|---:|---:|---:|---:|---:|---:|
| F0 | +1.16 | -0.30 | 0.91 | -2.44 | +0.98 | 27 of 40 | 41 of 41 |
| F1 | +1.16 | -0.74 | 0.87 | -2.67 | +0.76 | 33 of 40 | 41 of 41 |
| F2 | +1.16 | -0.35 | 1.06 | -2.21 | +1.81 | 25 of 40 | 38 of 41 |
| B | +1.16 | -0.34 | 0.90 | -2.32 | +1.01 | 26 of 40 | 41 of 41 |

## W46 (design D46; predicted sign -)

- rows 405; true t -1.0914 (stored -1.09); with the post-2008 dummy -1.1368; F2 blocks (grid positions) [(23892, 24107), (24108, 24296)]
- check against the gate's own code: t -1.091434, max shifted-t gap 0.0e+00

| Family | true t | median | SD | min | max | negative | rank of true t |
|---|---:|---:|---:|---:|---:|---:|---:|
| F0 | -1.09 | -0.09 | 1.38 | -3.01 | +1.59 | 21 of 40 | 10 of 41 |
| F1 | -1.09 | +0.24 | 1.00 | -1.92 | +1.61 | 19 of 40 | 8 of 41 |
| F2 | -1.09 | +0.43 | 0.69 | -0.95 | +1.13 | 15 of 40 | 1 of 41 |
| B | -1.14 | -0.06 | 1.13 | -2.41 | +1.17 | 22 of 40 | 12 of 41 |

