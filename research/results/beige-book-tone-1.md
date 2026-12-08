# beige-book-tone-1: results of the one real run

Gate (W-new): b +0.344, t +0.42, n 334 (b per unit of tone; +0.092 % per dose SD 0.268)
Family S (forward shifts k=+21..+99): rank 13 of 41; SD 0.90, share abs(t) >= 2 2%, 5/50/95% -1.44 / -0.03 / +1.07, min -1.99, max +2.09
Family R (same-weekday draws, seed 13301): rank 28 of 41; shortfall 0; SD 0.78, share abs(t) >= 2 0%, 5/50/95% -0.59 / +0.64 / +1.82, min -0.93, max +1.98
Verdict: FAIL
W-new beige-book-tone regime check: dose post-2008 shift +0.03 SD, outcome +0.13 SD, r_break +0.001; favours b > 0, predicted b > 0: no flag.

Family S t by k: +21 -1.62, +23 -1.99, +25 -1.33, +27 -1.18, +29 -0.54, +31 -1.13, +33 -0.01, +35 +0.84, +37 +0.10, +39 -0.31, +41 -0.26, +43 +0.21, +45 +0.19, +47 +0.72, +49 +0.64, +51 +0.42, +53 +0.29, +55 +0.24, +57 +0.56, +59 +0.81, +61 +2.09, +63 +1.76, +65 -0.25, +67 +0.72, +69 +0.76, +71 +0.62, +73 +1.03, +75 +0.34, +77 -0.05, +79 -0.80, +81 -0.78, +83 -0.60, +85 -0.46, +87 -1.24, +89 -0.63, +91 -0.60, +93 -0.33, +95 +0.63, +97 -0.55, +99 -1.44

## Shown cells

| # | Cell | b | t | n |
|---|---|---:|---:|---:|
| 1 | dose: tone level | -0.921 | -1.15 | 334 |
| 2 | fed-text-1's full list (change) | +0.117 | +0.15 | 334 |
| 3 | fed-text-1's activity targets only (change) | +0.658 | +1.05 | 334 |
| 4 | window +2..+10 | +0.226 | +0.36 | 334 |
| 5 | release pricing: days 0..+1 | +0.056 | +0.21 | 334 |
| 6a | cover-dated Books (1983-07 .. 1996-09) | -0.667 | -0.65 | 106 |
| 6b | printed-date Books (1996-10 .. 2025) | +0.894 | +0.80 | 228 |
| 6c | before 2009 | -1.228 | -1.19 | 203 |
| 6d | from 2009 | +2.586 | +2.13 | 131 |
| 7 | control: Mkt-RF days -19..0 | +0.341 | +0.42 | 334 |
| 8 | Newey-West t, 1 event lag | +0.344 | +0.46 | 334 |

Cell 9 (backward shifts k=-3..-41, dose carried; a description, not a null): -3 -0.21, -5 -1.05, -7 -0.71, -9 -0.92, -11 -0.38, -13 -0.22, -15 -0.66, -17 -1.17, -19 -1.04, -21 -1.03, -23 +0.63, -25 +1.65, -27 +1.58, -29 +0.30, -31 +0.88, -33 +2.43, -35 +2.64, -37 +2.61, -39 +2.76, -41 +2.61
  median +0.05, min -1.17, max +2.76
