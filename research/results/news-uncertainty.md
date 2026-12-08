# W111 `news-uncertainty` (news-uncertainty-1; card research/cards/news-uncertainty-1.md)

Code `research/lib/newsunc1.py`, one real run. Inputs: Baker-Bloom-Davis news-based EPU (`Main News Index`, CC BY 4.0; cite Baker, Bloom and Davis 2016 and www.PolicyUncertainty.com), EMV (Baker, Bloom, Davis and Kost 2019), SF Fed Daily News Sentiment Index (Shapiro, Sudhof and Wilson; Buckman et al. 2020), cached French factors. No Yahoo file, no FRED / ALFRED file, no network.

## Dry run (as pushed before the real run)

- EPU `Main News Index` 1900-01 .. 2025-08 (1508 months, non-positive values 0); legacy news index 1985-01 .. 2025-08; EMV 1985-01 .. 2025-08; SF Fed sentiment months 1980-01 .. 2025-08
- source check, 1985-01 .. 2025-08 (main against legacy news index): 488 common months; corr(ln main, ln legacy) 1.0000; log ratio mean +0.0000, max abs 0.0000
- dose 1905-01 .. 2025-08: 1448 periods, gaps > 1 0; SD 0.3111; on gate rows mean +0.0298, SD 0.3160
- lag-1 acf 0.674; |end - start| / SD 2.20; surrogate family iaaft; gating False
- gate rows 1180 (1927-05 .. 2025-08); rows with all 40 shifted doses defined 1180
- corr(dose, c12) -0.253, corr(dose, rv) +0.392 on gate rows
- rho_k: 25: +0.14, 27: +0.11, 29: +0.11, 31: +0.06, 33: +0.05, 35: +0.05, 37: -0.00, 39: -0.03, 41: -0.08, 43: -0.08, 45: -0.09, 47: -0.08, 49: -0.10, 51: -0.11, 53: -0.06, 55: -0.05, 57: -0.05, 59: -0.03, 61: -0.02, 63: -0.02, 65: -0.03, 67: -0.03, 69: -0.06, 71: -0.00, 73: -0.01, 75: -0.03, 77: -0.02, 79: -0.00, 81: +0.01, 83: +0.06, 85: +0.06, 87: +0.08, 89: +0.11, 91: +0.12, 93: +0.12, 95: +0.15, 97: +0.15, 99: +0.13, 101: +0.15, 103: +0.13
- regime, cut 1976-07-01: W111 regime check: dose from-1976-07-01 shift +0.08 SD, outcome +0.01 SD, r_break +0.000; favours b > 0, predicted b > 0: no flag. Pre-window check (descriptive): dose gap -0.45 SD against the gate rows (103 values in the 103 periods before the window); shifted median t -0.30, window-rotation median t -0.37 (40 rotations); shifted median against the side the regime shifts favour.
- regime, cut 2009-01-01 (shown): W111 regime check: dose from-2009-01-01 shift +0.34 SD, outcome +0.12 SD, r_break +0.006; favours b > 0, predicted b > 0: FLAG (easy side).
- regime, cut 1985-01-01 (shown): W111 regime check: dose from-1985-01-01 shift +0.06 SD, outcome +0.03 SD, r_break +0.000; favours b > 0, predicted b > 0: no flag.
- smoothing screen (news-uncertainty): n 1447, acf1 -0.31, acf2 -0.06, VR(6) 0.31, zero share 0.00, class raw (-)

## Gate

- b +1.29496 per dose unit (+0.40915 per SD 0.3160), NW t +2.41, n 1180
- rank of t among 41 earlier-dose calendars (most positive = 1): 1 (median -0.30, SD 0.89, 5-95% -1.88 .. +0.82)
- rank among 41 iaaft surrogates (shown): 1 (median -0.08, SD 1.08)
- rank among 41 phase surrogates (shown): 2 (median -0.40, SD 1.06)
- **PASS (kill-only)**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b +5.4841, t +1.23, n 1169
- 2. no controls: b +1.3227, t +1.89, n 1180
- 3. rows 1927-05 .. 1984-12: b +1.0161, t +1.04, n 692; 1985-01 .. 2012-12: b +2.6143, t +2.70, n 336; 2013-01 .. 2025-08: b +1.2515, t +1.53, n 152
- 4. ln E(m), not demeaned: b +0.7159, t +2.11, n 1180
- 5. without 2020-03 .. 2021-12: b +1.2520, t +2.24, n 1158; without 2008-09 .. 2009-06: b +1.3139, t +2.41, n 1170; without 1929-10 .. 1932-12: b +0.8564, t +1.84, n 1141
- 6. rows 1990-01 .. 2025-08, legacy news index: b +1.5047, t +2.64, n 428; main index: b +1.5047, t +2.64, n 428
- 7. EMV overall tracker (fails F2), rows 1990-01 .. 2025-08: b +1.3779, t +1.67, n 428
- 8. SF Fed news sentiment (predicted b < 0; lexicon look-ahead before 2017), rows 1985-01 .. 2025-08: b +0.7973, t +0.49, n 488; rows 2017-01 .. 2025-08: b -2.4904, t -1.27, n 104

Earlier-dose t's: 25: -1.09, 27: -0.54, 29: -0.51, 31: -1.28, 33: +0.79, 35: +0.70, 37: +0.92, 39: +0.66, 41: +0.43, 43: +0.38, 45: -0.01, 47: +1.04, 49: -0.33, 51: +0.27, 53: +0.81, 55: +0.59, 57: -0.32, 59: +0.18, 61: +0.06, 63: -1.16, 65: -1.85, 67: -2.08, 69: -1.04, 71: -1.20, 73: -1.92, 75: -1.47, 77: -1.01, 79: -0.66, 81: -1.88, 83: -1.74, 85: -1.06, 87: -0.47, 89: -0.24, 91: -0.29, 93: -0.81, 95: +0.23, 97: +0.26, 99: +0.41, 101: +0.05, 103: +0.08
