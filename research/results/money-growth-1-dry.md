# money-growth-1 dry run (doses, nulls, regime lines; no dose-outcome fit)

## W106 `money-growth`

- RTDSM M2 vintages 1971Q2 .. 2026Q4 (223); real-time dose rows 1973-01 .. 2025-08
- dose 1973-01 .. 2025-08: 632 periods, gaps > 1 0; SD 3.6342; on gate rows mean -0.4120, SD 3.9310
- lag-1 acf 0.971; |end - start| / SD 1.13; surrogate family iaaft; gating True
- gate rows 529 (1981-08 .. 2025-08); rows with all 40 shifted doses defined 529
- corr(dose, c12) +0.057, corr(dose, rv) +0.302 on gate rows
- rho_k: 25: -0.10, 27: -0.16, 29: -0.20, 31: -0.23, 33: -0.23, 35: -0.22, 37: -0.19, 39: -0.16, 41: -0.12, 43: -0.08, 45: -0.05, 47: -0.02, 49: +0.01, 51: +0.03, 53: +0.04, 55: +0.05, 57: +0.06, 59: +0.06, 61: +0.06, 63: +0.06, 65: +0.05, 67: +0.02, 69: +0.00, 71: -0.03, 73: -0.06, 75: -0.09, 77: -0.11, 79: -0.13, 81: -0.13, 83: -0.13, 85: -0.13, 87: -0.12, 89: -0.12, 91: -0.11, 93: -0.11, 95: -0.11, 97: -0.10, 99: -0.09, 101: -0.07, 103: -0.06
- regime, cut 2004-01-01: W106 regime check: dose from-2004-01-01 shift +0.09 SD, outcome +0.03 SD, r_break +0.001; favours b > 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W106 regime check: dose from-2009-01-01 shift +0.17 SD, outcome +0.16 SD, r_break +0.006; favours b > 0, predicted b > 0: no flag.
- smoothing screen (money-growth): n 631, acf1 -0.00, acf2 -0.00, VR(6) 1.30, zero share 0.67, class stale (2)

## R106 (JST, 17 countries other than the US)

- countries (15): AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, PRT, SWE; rows 1095 (AUS 84, BEL 31, CHE 62, DEU 65, DNK 88, ESP 77, FIN 81, FRA 70, GBR 88, ITA 76, JPN 75, NLD 65, NOR 88, PRT 57, SWE 88)
- dose pooled lag-1 acf +0.50; dose years 1880 .. 2019
- rows with all 40 shifted doses: 689
Note (written after the dry run, before the real run): the card expected 17 R106 countries; JST R6
carries no `eq_tr` or `bill_rate` for Canada and Ireland (money only), so the outcome exists for 15
countries, the W39 universe without the US. Nothing else changes. W106's dose picks the IAAFT
family (end gap 1.13 > 1) and gates on it (acf1 0.971 >= 0.8); phase is shown.
