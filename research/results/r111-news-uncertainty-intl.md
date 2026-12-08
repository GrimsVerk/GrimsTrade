# R111 `news-uncertainty` outside the US (r111-1; card research/cards/r111-1.md)

Code `research/lib/r111.py`, one real run. Inputs: Baker-Bloom-Davis country news-based EPU indices (`All_Country_Data.xlsx`, CC BY 4.0; cite Baker, Bloom and Davis 2016, the per-country authors listed in the file, and www.PolicyUncertainty.com); Jensen, Kelly and Pedersen (JF 2023) country market returns (CC BY-NC 4.0; statistics only); French factors (source check). No Yahoo file, no FRED / ALFRED file, no network.

## Dry run (as pushed before the real run)

- source check, JKP `usa` `mkt` (x 100) against French Mkt-RF, 1986-01 .. 2025-08: 476 months, corr 0.9689, mean difference -0.015 % a month, SD of difference 1.301
- Australia (aus): dose 2003-01 .. 2025-08 (272 months), SD 0.544, acf1 0.737, end gap 0.53 (phase); gate rows 272 (2003-01 .. 2025-08)
- Brazil (bra): dose 1996-01 .. 2025-08 (356 months), SD 0.482, acf1 0.489, end gap 2.37 (iaaft); gate rows 356 (1996-01 .. 2025-08)
- Canada (can): dose 1990-01 .. 2025-08 (428 months), SD 0.463, acf1 0.773, end gap 1.89 (iaaft); gate rows 428 (1990-01 .. 2025-08)
- Chile (chl): dose 1998-01 .. 2024-07 (319 months), SD 0.427, acf1 0.725, end gap 2.72 (iaaft); gate rows 319 (1998-01 .. 2024-07)
- China (chn): dose 2005-01 .. 2025-08 (248 months), SD 0.421, acf1 0.619, end gap 0.08 (phase); gate rows 248 (2005-01 .. 2025-08)
- France (fra): dose 1992-01 .. 2025-08 (404 months), SD 0.461, acf1 0.660, end gap 0.28 (phase); gate rows 404 (1992-01 .. 2025-08)
- Germany (deu): dose 1998-01 .. 2025-08 (332 months), SD 0.439, acf1 0.642, end gap 2.60 (iaaft); gate rows 332 (1998-01 .. 2025-08)
- Greece (grc): dose 2003-01 .. 2025-08 (272 months), SD 0.300, acf1 0.608, end gap 2.15 (iaaft); gate rows 258 (2003-01 .. 2025-08)
- India (ind): dose 2008-01 .. 2025-08 (212 months), SD 0.505, acf1 0.724, end gap 0.98 (phase); gate rows 212 (2008-01 .. 2025-08)
- Ireland (irl): dose 1990-01 .. 2025-08 (428 months), SD 0.564, acf1 0.767, end gap 1.52 (iaaft); gate rows 428 (1990-01 .. 2025-08)
- Italy (ita): dose 2002-01 .. 2025-08 (284 months), SD 0.372, acf1 0.611, end gap 0.96 (phase); gate rows 284 (2002-01 .. 2025-08)
- Japan (jpn): dose 1992-01 .. 2025-08 (404 months), SD 0.294, acf1 0.803, end gap 0.54 (phase); gate rows 404 (1992-01 .. 2025-08)
- Korea (kor): dose 1995-01 .. 2025-08 (368 months), SD 0.457, acf1 0.720, end gap 0.36 (phase); gate rows 368 (1995-01 .. 2025-08)
- Mexico (mex): dose 2001-01 .. 2025-08 (296 months), SD 0.580, acf1 0.667, end gap 0.29 (phase); gate rows 296 (2001-01 .. 2025-08)
- Pakistan (pak): dose 2015-08 .. 2025-08 (121 months), SD 0.374, acf1 0.531, end gap 2.02 (iaaft); gate rows 121 (2015-08 .. 2025-08)
- Russia (rus): dose 1999-01 .. 2025-08 (320 months), SD 0.563, acf1 0.375, end gap 0.50 (phase); gate rows 281 (1999-01 .. 2022-05)
- Spain (esp): dose 2002-01 .. 2025-08 (284 months), SD 0.228, acf1 0.737, end gap 1.13 (iaaft); gate rows 284 (2002-01 .. 2025-08)
- Singapore (sgp): dose 2008-01 .. 2025-08 (212 months), SD 0.315, acf1 0.783, end gap 1.09 (iaaft); gate rows 212 (2008-01 .. 2025-08)
- UK (gbr): dose 2002-01 .. 2025-08 (284 months), SD 0.482, acf1 0.810, end gap 0.97 (phase); gate rows 284 (2002-01 .. 2025-08)
- gate rows 5791 country-months over 428 months (1990-01 .. 2025-08); pooled dose SD on gate rows 0.456
- pooled lag-1 acf 0.677; surrogates shown (acf1 < 0.8)
- corr(dose, c12) -0.303, corr(dose, rv) +0.301 on gate rows
- pooled rho_k: 25: +0.07, 27: +0.05, 29: +0.03, 31: -0.01, 33: -0.03, 35: -0.04, 37: -0.06, 39: -0.09, 41: -0.13, 43: -0.15, 45: -0.16, 47: -0.19, 49: -0.20, 51: -0.22, 53: -0.21, 55: -0.21, 57: -0.19, 59: -0.19, 61: -0.17, 63: -0.14, 65: -0.14, 67: -0.12, 69: -0.11, 71: -0.06, 73: -0.04, 75: -0.07, 77: -0.06, 79: -0.05, 81: -0.02, 83: +0.00, 85: +0.03, 87: +0.05, 89: +0.05, 91: +0.08, 93: +0.11, 95: +0.11, 97: +0.13, 99: +0.16, 101: +0.17, 103: +0.16

## Gate

- b +0.5013 % a month per log point (+0.2288 per pooled SD 0.456), DK t +1.47 (2 lags, by month), n 5791
- rank of t among 41 earlier-dose calendars (most positive = 1): 4 (median +0.22, SD 1.01, 5-95% -1.59 .. +1.51)
- rank among 41 surrogate panels, per-country end-gap family (shown): 6 (median +0.18, SD 1.17)
- rank among 41 surrogate panels, the other family (shown): 5 (median -0.08, SD 1.24)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, DK 12: b -0.8171, t -0.30, n 5616
- 2. no controls (dummies kept): b +0.7965, t +1.85, n 5791
- 3. each country alone (NW 2): 13 of 19 with b > 0; aus -0.70 (272), bra +2.35 (356), can +1.49 (428), chl -0.12 (319), chn -0.66 (248), fra +1.03 (404), deu +0.67 (332), grc +1.57 (258), ind -0.72 (212), irl -1.25 (428), ita +1.65 (284), jpn +0.56 (404), kor +3.30 (368), mex +0.99 (296), pak -0.08 (121), rus +0.85 (281), esp +1.97 (284), sgp +1.03 (212), gbr +0.26 (284)
- 4. imputed months kept: b +0.5048, t +1.49, n 6099
- 5. dose z-scored per country: b +0.2501, t +1.57, n 5791 (b per SD)
- 6. without 2020-03 .. 2021-12: b +0.4738, t +1.31, n 5373; without 2008-09 .. 2009-06: b +0.5867, t +1.67, n 5611
- 7. W111's US dose D_US(m) as an extra control: b +0.1731, t +0.53, n 5791
- 8. developed: b +0.2426, t +0.66, n 3332; emerging: b +0.8423, t +1.88, n 2459
- 9. common rows (all 41 doses defined): b +0.6129, t +1.58, n 3834; rank 3 of 41 calendars on those rows
- 10. rows from 2013-01: b +0.8208, t +1.93, n 2791

Earlier-dose t's: 25: +0.11, 27: +0.74, 29: +0.46, 31: -0.41, 33: +1.29, 35: +0.26, 37: +0.24, 39: +0.15, 41: -0.08, 43: +0.05, 45: +0.92, 47: +0.87, 49: +1.26, 51: +1.39, 53: +0.59, 55: +1.53, 57: +1.51, 59: +1.51, 61: +0.02, 63: -0.98, 65: -1.31, 67: -1.33, 69: -1.58, 71: +0.53, 73: -0.45, 75: +0.20, 77: -0.78, 79: -1.87, 81: -1.94, 83: -1.36, 85: -1.32, 87: +0.63, 89: -1.00, 91: -1.29, 93: +0.65, 95: +1.14, 97: +0.45, 99: +0.22, 101: +0.22, 103: +1.01
