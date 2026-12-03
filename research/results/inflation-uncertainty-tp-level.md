# W74 `inflation-uncertainty-tp-level`: run output

Lane affine-tp-1, card `research/cards/affine-tp-1.md`; produced by `research/lib/affinetp1.py` (the one real run). Statistics only.

## Honesty checks H1-H4 (card; any failure: no gate)

| Country | months fitted | RMSE 2y / 5y / 10y (pp) | max abs eig Phi | short-rate R^2 on X | TP10 mean / SD (pp) |
|---|---|---|---:|---:|---|
| CA | 1986-01 .. 2025-09 (477; 0 outside the run) | 0.045 / 0.033 / 0.046 | 0.9915 | 0.998 | +1.69 / 1.28 |
| CH | 1988-01 .. 2025-07 (451; 0 outside the run) | 0.056 / 0.015 / 0.005 | 0.9937 | 0.988 | +1.11 / 1.06 |
| GB | 1985-01 .. 2025-09 (489; 0 outside the run) | 0.066 / 0.034 / 0.011 | 0.9908 | 0.999 | +1.24 / 1.24 |
| US | 1985-01 .. 2025-09 (489; 0 outside the run) | 0.015 / 0.008 / 0.007 | 0.9838 | 0.992 | +2.02 / 1.55 |

H2 (US vs published ACMTP10, levels): corr 0.972, mean difference (ours - ACM) +0.72 pp, 489 months; 12-month changes corr 0.942 (477 months).
H3 (NS-rule 1-month rate vs BoE's published 1-month, GB): RMSE 0.301 pp, mean -0.021, 190 months. Shown: NS rule vs US Svensson 1m RMSE 0.337; vs CH Svensson 1m 0.506; NS rule at 3m vs BoC 3m RMSE 0.215 pp.
H1 bar 0.2 pp, H2 bar 0.8, H3 bar 0.5 pp, H4 eig < 1: **all hold: True**.

## Dry run (counts; no dose-outcome number)

Gate rows 1636: CA 415 (1991-01 .. 2025-07), CH 391 (1992-11 .. 2025-05), GB 415 (1991-01 .. 2025-07), US 415 (1991-01 .. 2025-07).
Pooled within-country lag-1 acf of D on the gate rows 0.980: IAAFT gates: True. D SD 0.086. Outcome SD 0.622 pp.
Clean shifts (k = 61 .. 139): True.

## Result

**W74: b +0.352 pp of 10-year term premium per unit of D (+0.030 pp per SD of 0.086), DK t +0.54, 1636 rows; rank of t 21 of 41 clean shifted calendars and 18 of 41 IAAFT surrogates (gating); S-null 95% |t| 3.20 (kill if t <= it): FAIL.**

Shared-phase S null (paneldksize1.shared_phase, 1000 draws, seed 7475): true t at percentile 64.1; P(|t| >= 2) 22.2%; 95% |t| 3.20; mean t -0.04.
Clean shifted null (k 61..139): SD 2.14, median +0.60, 5/95% -2.57/+3.40, extremes -2.60/+3.52, share |t| > 2 52%.
IAAFT null: SD 1.51, median +0.09, 5/95% -1.35/+2.48, extremes -5.44/+4.07, share |t| > 2 12%.
W66's shifts (k 25..103, shown, overlapping windows): rank 3 of 41; SD 1.18, median -1.68, 5/95% -2.83/+0.53, extremes -2.85/+0.90, share |t| > 2 45%.

| Cell (pp of TP per unit of dose) | b | t | rows |
|---|---:|---:|---:|
| **Gate (TP10*, relative, D)** | +0.352 | +0.54 | 1636 |
| 1. Raw TP10 level, relative, on level dose L | -0.783 | -1.77 | 1658 |
| 2. Raw TP10 level, relative, on D | +1.399 | +2.26 | 1658 |
| 3. Change TP10(m+14) - TP10(m+2), relative, on D | +0.380 | +0.83 | 1610 |
| 4. 5-10y forward TP*, relative, on D | +0.515 | +0.62 | 1636 |
| 5. K = 3 | +0.332 | +0.58 | 1636 |
| 6. NS short-rate rule in all four | +0.389 | +0.59 | 1636 |
| 7. Real-time ACM (expanding, >= 120 months) | -1.346 | -2.53 | 1166 |
| 8a. Rows 1991-01 .. 2007-12 | -0.337 | -0.28 | 794 |
| 8b. Rows 2008-01 .. 2025-07 | +0.674 | +0.76 | 842 |
| 8c. Without rows 2020-01 .. 2023-12 | +0.066 | +0.09 | 1444 |
| 9. + 12-month CPI inflation, demeaned | +0.150 | +0.23 | 1636 |
| 10. Without CA | +0.389 | +0.43 | 1173 |
| 10. Without CH | +0.076 | +0.12 | 1245 |
| 10. Without GB | +2.362 | +1.77 | 1173 |
| 10. Without US | -0.664 | -0.49 | 1173 |
| 11. Fama-MacBeth (monthly slopes, NW 12; n = months) | -1.397 | -1.34 | 391 |

Cell 1's own S null (L's draws, seed 7476): percentile 21.8; P(|t| >= 2) 30.4%; 95% |t| 4.05.

12. Per country (own TP10* on own-detrended u, constant, NW 18; uncalibrated):

| Country | b | t | rows |
|---|---:|---:|---:|
| CA | +2.218 | +1.36 | 415 |
| CH | -0.244 | -0.14 | 391 |
| GB | +0.310 | +0.31 | 415 |
| US | +1.198 | +1.51 | 415 |

13. Within-country rho_k beside t_k (gating shifts; descriptive):

| k | t_k | rho_k within-market | rows |
|---:|---:|---:|---:|
| 61 | -2.60 | +0.12 | 1636 |
| 63 | -2.59 | +0.09 | 1636 |
| 65 | -2.56 | +0.07 | 1636 |
| 67 | -2.45 | +0.05 | 1636 |
| 69 | -2.37 | +0.03 | 1636 |
| 71 | -2.29 | +0.01 | 1636 |
| 73 | -2.12 | -0.01 | 1636 |
| 75 | -1.87 | -0.04 | 1636 |
| 77 | -1.53 | -0.06 | 1636 |
| 79 | -1.27 | -0.08 | 1636 |
| 81 | -1.08 | -0.09 | 1636 |
| 83 | -0.83 | -0.10 | 1636 |
| 85 | -0.61 | -0.12 | 1636 |
| 87 | -0.41 | -0.13 | 1636 |
| 89 | -0.27 | -0.15 | 1636 |
| 91 | -0.16 | -0.17 | 1636 |
| 93 | -0.03 | -0.18 | 1636 |
| 95 | +0.16 | -0.20 | 1636 |
| 97 | +0.33 | -0.22 | 1636 |
| 99 | +0.52 | -0.24 | 1635 |
| 101 | +0.69 | -0.25 | 1633 |
| 103 | +0.90 | -0.27 | 1631 |
| 105 | +1.11 | -0.29 | 1629 |
| 107 | +1.39 | -0.31 | 1627 |
| 109 | +1.69 | -0.32 | 1624 |
| 111 | +1.97 | -0.34 | 1620 |
| 113 | +2.31 | -0.35 | 1616 |
| 115 | +2.68 | -0.37 | 1612 |
| 117 | +3.03 | -0.37 | 1608 |
| 119 | +3.40 | -0.35 | 1604 |
| 121 | +3.52 | -0.34 | 1600 |
| 123 | +3.41 | -0.32 | 1596 |
| 125 | +3.31 | -0.31 | 1592 |
| 127 | +3.31 | -0.30 | 1588 |
| 129 | +3.24 | -0.28 | 1584 |
| 131 | +3.15 | -0.26 | 1580 |
| 133 | +3.00 | -0.25 | 1576 |
| 135 | +2.92 | -0.24 | 1572 |
| 137 | +2.83 | -0.23 | 1568 |
| 139 | +2.84 | -0.22 | 1564 |

No replication sample exists (card): a pass would stay unreplicated.
