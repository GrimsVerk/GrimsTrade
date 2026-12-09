# invest-rate-xc-1 results: IX1 (W-new, lead assigns), JST investment rate, 16 countries

Card `research/cards/invest-rate-xc-1.md` (pushed before any outcome number). Statistics only; JST R6 (CC BY-NC-SA 4.0; Jorda, Schularick and Taylor 2017).

- countries (16): AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, PRT, SWE, USA; rows 1585; outcome years 125 (1880 .. 2020)
- **IX1: b -0.00211 log excess return per pp of GDP (-0.0060 per SD 2.87 pp), DK t -1.31 (predicted b < 0)**
- earlier-dose calendars k 5..44: rank 5 of 41 (most negative = 1); shifted t median -0.14, SD 0.91, 5-95% -1.71 .. +1.16; rows per calendar (every 5th k) 5:1400, 10:1283, 15:1188, 20:1136, 25:1101, 30:996, 35:921, 40:879
- #284 shared-phase null (1000 draws, seed 4801): true t at percentile 17.2; null 5% quantile of t -2.48, 95% quantile of |t| 2.81; null median -0.01
- halves: <= 1950 b -0.00337 t -1.60; >= 1951 b -0.00144 t -0.57; without suspect periods b -0.00290 t -1.89
- rule (b): out of scope (annual panel with year effects; card)
- **Verdict: FAIL (dead): missed t, calendar rank, #284 shared-phase**

## Shown cells (not gating)

- 1. no controls: b -0.00237, t -1.52, rows 1585, years 125
- 2. country effects only: b -0.00630, t -2.58, rows 1585, years 125
- 3. CPI-deflated real total return: b -0.00300, t -1.87, rows 1603, years 125
- 4. T = t + 1 (look-ahead): b -0.00201, t -1.14, rows 1619, years 128
- 5. without the US: b -0.00180, t -1.11, rows 1460, years 125
- 6. outcome years >= 1950: b -0.00128, t -0.52, rows 1023, years 71
- 7. dose years 1946-1950 out: b -0.00253, t -1.51, rows 1554, years 120
- 8. per-country OLS (controls, NW 2): b < 0 in 14 of 16 countries
- 9. level 100 x iy (not as known): b -0.00241, t -1.97, rows 1714, years 130
- 10. DK 4 lags: b -0.00211, t -1.32, rows 1585, years 125
- 11. bond excess as outcome: b -0.00220, t -2.89, rows 1566, years 125
- 12. dose winsorised at pooled 1/99%: b -0.00189, t -1.09, rows 1585, years 125
- 13. b per pooled dose SD (2.87 pp of GDP): -0.0060 log excess return; halves <= 1950: b -0.00337, t -1.60, rows 568, years 55; >= 1951: b -0.00144, t -0.57, rows 1017, years 70
