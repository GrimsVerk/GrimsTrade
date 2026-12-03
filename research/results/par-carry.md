# R76 `curve-carry` on the par countries: run output

Lane par-carry-1, card `research/cards/par-carry-1.md`; produced by `research/lib/parcarry1.py` (the one real run). Statistics only, no levels.

## Dry run (counts and data checks; no dose-outcome number)

| Country | kind | 3m rate | trade months | carry months | jumps > 5 SD | gate rows |
|---|---|---|---|---|---:|---:|
| DE | par | 1950-01 .. 2025-09 | 1987-03 .. 2025-09 | 1987-02 .. 2025-09 | 1 | 404 |
| JP | par | 1953-01 .. 2025-09 | 1986-08 .. 2025-09 | 1986-07 .. 2025-09 | 1 | 404 |
| NO | par | 1979-01 .. 2025-09 | 1985-04 .. 2025-09 | 1985-03 .. 2025-09 | 0 | 404 |
| SE | par | 1955-01 .. 2025-09 | 1987-02 .. 2025-09 | 1987-01 .. 2025-09 | 0 | 404 |

Gate rows 1616 (1991-01 .. 2024-08).
Pooled within-country lag-1 acf of D on the gate rows 0.833: IAAFT gates: True. D SD 0.392 pp a year. Outcome y SD 1.93%.
Pooled corr(carry, 5y-10y par slope) from 1991-01: -0.054 (1668 country-months).
Clean shifts (k = 25 .. 103): True.

## Result

**R76: b +0.396% over twelve months per pp a year of relative carry (+0.155% per SD of 0.392), DK t +1.25, 1616 rows; rank of t 12 of 41 clean shifted calendars and 9 of 41 IAAFT surrogates (gating); S-null 95% |t| 2.69 (kill if t <= it): FAIL.**

Shared-phase S null (paneldksize1.shared_phase, 1000 draws, seed 7679): true t at percentile 82.4; P(|t| >= 2) 14.1%; 95% |t| 2.69; mean t -0.05.
Shifted null (k 25..103): SD 0.91, median +0.52, 5/95% -0.21/+2.61, extremes -0.40/+2.96, share |t| > 2 15%.
IAAFT null: SD 1.27, median +0.02, 5/95% -1.57/+2.21, extremes -2.62/+2.72, share |t| > 2 12%.

| Cell (% over twelve months per pp a year of carry) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | +0.396 | +1.25 | 1616 |
| 1. No controls | +0.169 | +0.51 | 1616 |
| 2. No country dummies (constant) | +0.628 | +1.98 | 1616 |
| 3. No skip: outcome m+1 .. m+12 | +0.573 | +1.81 | 1616 |
| 4a. Rows 1991-01 .. 2007-12 | +0.577 | +1.32 | 816 |
| 4b. Rows 2008-01 .. 2024-08 | +0.161 | +0.40 | 800 |
| 5. Without rows 2020-01 .. 2023-12 | +0.547 | +1.81 | 1424 |
| 6. Value dose: relative 5y-10y par slope | +3.948 | +4.48 | 1616 |
| 7. Carry own-detrended (60 months), demeaned | -0.062 | -0.17 | 1573 |
| 8. Without DE | +0.393 | +0.94 | 1212 |
| 8. Without JP | +0.890 | +1.96 | 1212 |
| 8. Without NO | +0.217 | +0.37 | 1212 |
| 8. Without SE | +0.347 | +0.78 | 1212 |
| 11. Trade returns winsorised 1/99% per country | +0.287 | +0.91 | 1616 |
| 12. Pooled 8 (par 4 + zero 4, relative and demeaned within group) | +0.737 | +3.02 | 3230 |
| 9. Fama-MacBeth (monthly slopes, 4 countries, NW 12; n = months) | +0.246 | +0.56 | 404 |

10. Per country (local trade on own carry, c12 + c36 on the local trade, constant, NW 18):

| Country | b | t | rows |
|---|---:|---:|---:|
| DE | +0.189 | +0.35 | 404 |
| JP | +1.556 | +2.50 | 404 |
| NO | -0.445 | -1.34 | 404 |
| SE | -0.525 | -1.35 | 404 |

13. Diagnostic block (descriptive):

Descriptive diagnostic (docs/DECISIONS.md 2026-12-02; does not change the verdict):

| Cell | rows | true t | shifted median | SD | lean (SDs) | rank (1 = lowest of 41) | median move to 0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 1616 | +1.25 | +0.52 | 0.91 | +0.57 | 30 | |
| Drop Japan 1990-98 | 1522 | +1.34 | +0.62 | 0.92 | +0.67 | 31 | -0.10 |
| Drop 2008-09 (all four) | 1476 | +1.21 | +0.21 | 0.94 | +0.22 | 31 | +0.31 |

| k | t_k | rho_k within-market | rows |
|---:|---:|---:|---:|
| 25 | +2.60 | +0.04 | 1616 |
| 27 | +2.50 | +0.04 | 1616 |
| 29 | +2.33 | +0.08 | 1616 |
| 31 | +1.85 | +0.13 | 1616 |
| 33 | +1.51 | +0.15 | 1616 |
| 35 | +0.85 | +0.14 | 1616 |
| 37 | +0.42 | +0.11 | 1616 |
| 39 | +0.19 | +0.08 | 1616 |
| 41 | +0.05 | +0.05 | 1616 |
| 43 | +0.11 | +0.04 | 1616 |
| 45 | +0.41 | +0.03 | 1616 |
| 47 | +0.46 | +0.03 | 1616 |
| 49 | +0.55 | +0.03 | 1612 |
| 51 | +0.79 | +0.00 | 1607 |
| 53 | +1.05 | -0.04 | 1603 |
| 55 | +1.53 | -0.07 | 1598 |
| 57 | +1.58 | -0.08 | 1592 |
| 59 | +2.12 | -0.10 | 1586 |
| 61 | +2.87 | -0.14 | 1580 |
| 63 | +2.96 | -0.15 | 1574 |
| 65 | +1.99 | -0.13 | 1568 |
| 67 | +0.97 | -0.13 | 1562 |
| 69 | +0.42 | -0.11 | 1556 |
| 71 | +0.14 | -0.11 | 1549 |
| 73 | -0.31 | -0.10 | 1541 |
| 75 | -0.40 | -0.12 | 1533 |
| 77 | -0.05 | -0.11 | 1525 |
| 79 | +0.49 | -0.09 | 1517 |
| 81 | +0.87 | -0.04 | 1509 |
| 83 | +0.90 | -0.03 | 1501 |
| 85 | +0.79 | -0.03 | 1493 |
| 87 | +0.77 | -0.03 | 1485 |
| 89 | +0.49 | -0.03 | 1477 |
| 91 | +0.37 | -0.04 | 1469 |
| 93 | +0.37 | -0.06 | 1461 |
| 95 | +0.40 | -0.04 | 1453 |
| 97 | +0.30 | -0.06 | 1445 |
| 99 | +0.11 | -0.03 | 1437 |
| 101 | +0.04 | -0.01 | 1429 |
| 103 | -0.21 | +0.00 | 1421 |
