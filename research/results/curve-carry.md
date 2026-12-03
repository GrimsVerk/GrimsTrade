# W76 `curve-carry`: run output

Lane wide-47, card `research/cards/wide-47.md`; produced by `research/lib/wide47.py` (the one real run). Statistics only, no levels.

## Dry run (counts and data checks; no dose-outcome number)

| Country | kind | trade months | carry months | gate rows |
|---|---|---|---|---:|
| CA | zero | 1986-02 .. 2025-09 | 1986-01 .. 2025-09 | 404 |
| CH | zero | 1988-02 .. 2025-07 | 1988-01 .. 2025-07 | 402 |
| GB | zero | 1970-02 .. 2025-09 | 1970-01 .. 2025-09 | 404 |
| US | zero | 1961-07 .. 2025-09 | 1961-06 .. 2025-09 | 404 |

Gate rows 1614 (1991-01 .. 2024-08).
Pooled within-country lag-1 acf of D on the gate rows 0.921: IAAFT gates: True. D SD 0.893 pp a year. Outcome y SD 2.66%.
Pooled corr(carry, 5y-10y zero slope) from 1991-01: -0.524 (1666 country-months).
Clean shifts (k = 25 .. 103): True.

## Result

**W76: b +0.749% over twelve months per pp a year of relative carry (+0.669% per SD of 0.893), DK t +2.67, 1614 rows; rank of t 1 of 41 clean shifted calendars and 1 of 41 IAAFT surrogates (gating); S-null 95% |t| 2.99 (kill if t <= it): FAIL.**

Shared-phase S null (paneldksize1.shared_phase, 1000 draws, seed 7677): true t at percentile 96.1; P(|t| >= 2) 18.7%; 95% |t| 2.99; mean t +0.04.
Shifted null (k 25..103): SD 1.78, median -0.48, 5/95% -3.40/+1.97, extremes -3.53/+2.10, share |t| > 2 40%.
IAAFT null: SD 1.26, median +0.07, 5/95% -1.69/+2.14, extremes -3.35/+2.41, share |t| > 2 12%.

| Cell (% over twelve months per pp a year of carry) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | +0.749 | +2.67 | 1614 |
| 1. No controls | +0.275 | +1.00 | 1614 |
| 2. No country dummies (constant) | +0.770 | +3.14 | 1614 |
| 3. No skip: outcome m+1 .. m+12 | +0.810 | +2.98 | 1615 |
| 4a. Rows 1991-01 .. 2007-12 | +0.928 | +2.23 | 816 |
| 4b. Rows 2008-01 .. 2024-08 | +0.202 | +0.76 | 798 |
| 5. Without rows 2020-01 .. 2023-12 | +0.778 | +2.68 | 1422 |
| 6. Value dose: relative 5y-10y slope | +2.484 | +2.89 | 1614 |
| 7. Carry own-detrended (60 months), demeaned | +0.949 | +3.66 | 1590 |
| 8. Without CA | +0.905 | +2.15 | 1206 |
| 8. Without CH | +0.974 | +3.24 | 1212 |
| 8. Without GB | +0.692 | +1.71 | 1206 |
| 8. Without US | +0.764 | +2.81 | 1206 |
| 11. 2y-10y trade on its own carry | +0.391 | +1.69 | 1614 |
| 9. Fama-MacBeth (monthly slopes, 4 countries, NW 12; n = months) | +0.192 | +0.74 | 402 |

10. Per country (local trade on own carry, c12 + c36 on the local trade, constant, NW 18):

| Country | b | t | rows |
|---|---:|---:|---:|
| CA | +0.212 | +0.87 | 404 |
| CH | +1.008 | +2.37 | 402 |
| GB | +0.549 | +1.42 | 404 |
| US | +0.071 | +0.17 | 404 |

12. Diagnostic block (descriptive):

Descriptive diagnostic (docs/DECISIONS.md 2026-12-02; does not change the verdict):

| Cell | rows | true t | shifted median | SD | lean (SDs) | rank (1 = lowest of 41) | median move to 0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 1614 | +2.67 | -0.48 | 1.78 | -0.27 | 41 | |
| Drop 2008-09 (all four) | 1474 | +2.72 | -0.08 | 1.85 | -0.04 | 41 | +0.40 |

| k | t_k | rho_k within-market | rows |
|---:|---:|---:|---:|
| 25 | -2.64 | +0.20 | 1614 |
| 27 | -2.73 | +0.16 | 1614 |
| 29 | -2.78 | +0.12 | 1614 |
| 31 | -3.08 | +0.08 | 1614 |
| 33 | -3.40 | +0.06 | 1614 |
| 35 | -3.48 | +0.03 | 1614 |
| 37 | -3.53 | -0.01 | 1613 |
| 39 | -3.34 | -0.03 | 1611 |
| 41 | -3.31 | -0.07 | 1609 |
| 43 | -2.88 | -0.10 | 1607 |
| 45 | -2.52 | -0.11 | 1605 |
| 47 | -2.35 | -0.12 | 1603 |
| 49 | -2.14 | -0.13 | 1601 |
| 51 | -2.05 | -0.15 | 1599 |
| 53 | -1.82 | -0.16 | 1597 |
| 55 | -1.54 | -0.15 | 1595 |
| 57 | -1.18 | -0.13 | 1593 |
| 59 | -0.74 | -0.11 | 1591 |
| 61 | -0.45 | -0.11 | 1588 |
| 63 | -0.28 | -0.12 | 1584 |
| 65 | -0.23 | -0.13 | 1580 |
| 67 | -0.30 | -0.12 | 1576 |
| 69 | +0.13 | -0.09 | 1572 |
| 71 | +0.50 | -0.05 | 1568 |
| 73 | +0.29 | -0.07 | 1564 |
| 75 | +0.05 | -0.07 | 1560 |
| 77 | -0.05 | -0.08 | 1556 |
| 79 | -0.30 | -0.09 | 1552 |
| 81 | -0.56 | -0.09 | 1548 |
| 83 | -0.50 | -0.07 | 1544 |
| 85 | -0.31 | -0.07 | 1540 |
| 87 | +0.16 | -0.06 | 1536 |
| 89 | +0.69 | -0.10 | 1532 |
| 91 | +1.24 | -0.12 | 1528 |
| 93 | +1.70 | -0.13 | 1524 |
| 95 | +1.89 | -0.14 | 1520 |
| 97 | +2.10 | -0.14 | 1516 |
| 99 | +2.06 | -0.15 | 1512 |
| 101 | +1.96 | -0.16 | 1508 |
| 103 | +1.89 | -0.18 | 1504 |

R76 not run (W76 failed; card).
