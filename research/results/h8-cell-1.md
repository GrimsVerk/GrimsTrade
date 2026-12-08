# h8-cell-1: W100 as-known cells 2 and 2c from the Board's H.8 release archive

Card research/cards/h8-cell-1.md; code research/lib/h8cell1.py (wide-60's frozen `asknown` and cell path). Archive pages under `<cache>/h8-cell-1/` (sha256 manifest). Shown cells only; W100's verdict is not re-decided.

## Inputs and dose match

- archive: 266 sampled releases (last release of each month 2003-08 .. 2025-09), all three lines parsed in 266
- input DEP (P8 vintages 2012-08 .. 2025-09, 158): printed: 1264 pairs, equal at 0.1 bn 1264, max rel diff 0.0000 (vintage 2012-12, month 2012-09); older: 30257 pairs, equal at 0.1 bn 348, max rel diff 0.0485 (vintage 2012-08, month 2002-08)
- input LTD (P8 vintages 2012-08 .. 2025-09, 158): printed: 1264 pairs, equal at 0.1 bn 1263, max rel diff 0.0001 (vintage 2015-11, month 2015-10); older: 30257 pairs, equal at 0.1 bn 457, max rel diff 0.0424 (vintage 2012-09, month 2006-07)
- input BOR (P8 vintages 2019-08 .. 2025-09, 74): printed: 592 pairs, equal at 0.1 bn 592, max rel diff 0.0000 (vintage 2022-02, month 2022-01); older: 17279 pairs, equal at 0.1 bn 278, max rel diff 0.1875 (vintage 2021-12, month 2009-10)
- archive as-known noncore dose: 2012-07 .. 2025-08 (158 months; 84 before the published cell's first row 2019-07, not regressed)
- archive as-known large time / deposits dose: 2012-07 .. 2025-08 (158 months; 0 before 2012-07, not regressed)
- dose match, cell 2 (P8-based vs archive, cell rows): P8-based 74 months (2019-07 .. 2025-08), publisher 74 (2019-07 .. 2025-08); in both 74, P8-based only 0, publisher only 0; corr 0.999997, max abs diff 0.003321 (2022-05), mean abs diff 0.002094, months differing (> 1e-9) 74
- dose match, cell 2c (P8-based vs archive, cell rows): P8-based 158 months (2012-07 .. 2025-08), publisher 158 (2012-07 .. 2025-08); in both 158, P8-based only 0, publisher only 0; corr 0.999652, max abs diff 0.0132 (2012-07), mean abs diff 0.004167, months differing (> 1e-9) 158

## Cells (shown, not gating)

- 2. as known, archive vintages, rows 2019-07 on: b +5.1275, t +2.02, n 74 (published, P8 vintages: b +5.1201, t +2.02, n 74); re-run on P8 vintages: b +5.1201, t +2.02, n 74; 2b. today's dose, same rows: b +4.9261, t +1.93, n 74
- 2c. large time deposits / deposits as known, archive vintages, rows 2012-07 on: b +1.2049, t +0.65, n 158 (published, P8 vintages: b +1.1459, t +0.62, n 158); re-run on P8 vintages: b +1.1459, t +0.62, n 158; today's, same rows: b +1.1318, t +0.60, n 158
