# fraud-revelation-1 dry run (events, dose, nulls, regime line, screen; no dose-outcome fit)

## W-new `fraud-revelation`

- AAERs: 3351 list rows parsed, 0 rows without a number or date skipped, 42 duplicates dropped, 3309 events to 2025-08: 3277; coverage start M0 2000-01; months with zero events from M0 3; events per year 1965: 1, 1966: 1, 1967: 1, 1968: 1, 1997: 5, 1999: 22, 2000: 140, 2001: 121, 2002: 207, 2003: 219, 2004: 211, 2005: 190, 2006: 164, 2007: 223, 2008: 149, 2009: 178, 2010: 128, 2011: 127, 2012: 85, 2013: 87, 2014: 91, 2015: 109, 2016: 107, 2017: 76, 2018: 96, 2019: 96, 2020: 87, 2021: 77, 2022: 87, 2023: 111, 2024: 64, 2025: 16
- litigation releases: 11591 list rows parsed, 77 rows without a number or date skipped, 7 duplicates dropped, 11584 events to 2025-08: 11515; coverage start M0 1997-01; months with zero events from M0 0; events per year 1995: 120, 1996: 339, 1997: 394, 1998: 347, 1999: 370, 2000: 447, 2001: 445, 2002: 613, 2003: 615, 2004: 486, 2005: 495, 2006: 434, 2007: 462, 2008: 421, 2009: 515, 2010: 439, 2011: 417, 2012: 367, 2013: 317, 2014: 266, 2015: 271, 2016: 269, 2017: 308, 2018: 357, 2019: 321, 2020: 301, 2021: 292, 2022: 306, 2023: 314, 2024: 287, 2025: 180
- earlier-dose calendars k 25 .. 103 (40); French Mkt-RF to 2025-10
- dose 2001-03 .. 2025-08: 294 periods, gaps > 1 0; SD 0.4263; on gate rows mean -0.0811, SD 0.4552
- lag-1 acf 0.707; |end - start| / SD 1.35; surrogate family iaaft; gating False
- gate rows 191 (2009-10 .. 2025-08); rows with all 40 shifted doses defined 191
- corr(dose, c12) -0.117, corr(dose, rv) -0.056 on gate rows
- rho_k: 25: -0.07, 27: +0.00, 29: -0.11, 31: -0.23, 33: -0.10, 35: +0.11, 37: -0.06, 39: -0.12, 41: -0.00, 43: +0.11, 45: +0.19, 47: +0.03, 49: +0.12, 51: +0.18, 53: +0.16, 55: +0.08, 57: -0.17, 59: -0.08, 61: -0.02, 63: -0.14, 65: -0.13, 67: -0.06, 69: +0.01, 71: -0.13, 73: -0.17, 75: +0.07, 77: -0.02, 79: -0.06, 81: -0.00, 83: +0.01, 85: +0.10, 87: -0.05, 89: +0.14, 91: +0.14, 93: +0.07, 95: +0.12, 97: -0.02, 99: +0.01, 101: -0.01, 103: -0.00
- regime, cut 2017-03-01: W-new regime check: dose from-2017-03-01 shift -0.13 SD, outcome -0.01 SD, r_break +0.000; favours b > 0, predicted b > 0: no flag.
- smoothing screen (fraud-revelation): n 293, acf1 +0.05, acf2 -0.09, VR(6) 0.53, zero share 0.01, class raw (-)
- rule (b) helper, gate (h 1; out of scope by its text): out of scope (monthly 1-month outcome (sized on 3 and 12; stays on SQ-both); dose acf1 0.696 < 0.9; 0 / 191 rows before / from 2009-01-01 (needs 24 a side)); acf1 0.696; Delta_x +nan, Delta_y +nan; break none; STEP False; FLAG False; verdict out of scope
