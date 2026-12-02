# panel-lomo-2, run 2026-12-02 20:22 UTC

Card: `research/cards/panel-lomo-2.md`. Named sets fixed from W54: FC = HK + IE, T3 = HK + ES + IE (restricted to each panel). Dropping a market drops its outcome rows only; the dose stays demeaned as on the record.

## W53 (band k 27-33, 21 markets)

Reproduction of the record (t -2.71, median -0.91, SD 1.20, rank 1, rows 3,114): **yes** (t -2.71, median -0.91, SD 1.20, rank 1, rows 3,114).

Primary reference: M0, the base family median (-0.91). B0 (base band median) -2.39; primary half-way line -1.65 (needs a move of +0.74); lean-gone half-way line -1.19.

### Leave one market out

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 3114 | -0.260 | -2.71 | 1 | -0.91 (1.20) | -2.39 | -2.36 | 7/7 |  |  |
| Drop AU (173 rows) | 2941 | -0.282 | -2.89 | 1 | -1.00 (1.27) | -2.34 | -2.30 | 7/7 | no | no |
| Drop AT (101 rows) | 3013 | -0.265 | -2.72 | 2 | -0.89 (1.24) | -2.46 | -2.42 | 7/7 | no | no |
| Drop BE (161 rows) | 2953 | -0.251 | -2.53 | 1 | -0.79 (1.10) | -2.11 | -2.08 | 4/7 | no | no |
| Drop CA (180 rows) | 2934 | -0.277 | -2.83 | 3 | -0.99 (1.25) | -2.57 | -2.59 | 7/7 | no | no |
| Drop DK (105 rows) | 3009 | -0.279 | -2.94 | 1 | -1.12 (1.30) | -2.63 | -2.63 | 7/7 | no | no |
| Drop FI (136 rows) | 2978 | -0.228 | -2.57 | 6 | -1.20 (1.19) | -2.83 | -2.76 | 7/7 | no | no |
| Drop FR (173 rows) | 2941 | -0.257 | -2.68 | 1 | -0.96 (1.20) | -2.41 | -2.37 | 7/7 | no | no |
| Drop DE (187 rows) | 2927 | -0.258 | -2.57 | 2 | -0.94 (1.06) | -2.27 | -2.27 | 6/7 | no | no |
| Drop HK (121 rows) | 2993 | -0.240 | -2.44 | 6 | -0.97 (1.15) | -2.48 | -2.50 | 6/7 | no | no |
| Drop IE (76 rows) | 3038 | -0.269 | -2.92 | 1 | -0.56 (0.98) | -1.37 | -1.32 | 0/7 | yes | no |
| Drop IT (187 rows) | 2927 | -0.247 | -2.61 | 1 | -1.03 (1.09) | -2.25 | -2.26 | 6/7 | no | no |
| Drop JP (187 rows) | 2927 | -0.285 | -2.97 | 1 | -0.65 (1.44) | -2.12 | -2.12 | 5/7 | no | no |
| Drop NL (121 rows) | 2993 | -0.260 | -2.56 | 3 | -0.80 (1.19) | -2.44 | -2.38 | 7/7 | no | no |
| Drop NZ (121 rows) | 2993 | -0.233 | -2.45 | 2 | -1.02 (1.08) | -2.32 | -2.28 | 6/7 | no | no |
| Drop NO (184 rows) | 2930 | -0.310 | -2.93 | 1 | -0.40 (0.95) | -1.77 | -1.65 | 0/7 | no | no |
| Drop SG (120 rows) | 2994 | -0.218 | -2.36 | 8 | -1.19 (1.18) | -2.72 | -2.65 | 7/7 | no | no |
| Drop ES (161 rows) | 2953 | -0.280 | -2.79 | 1 | -0.59 (1.23) | -2.12 | -2.03 | 4/7 | no | no |
| Drop SE (161 rows) | 2953 | -0.260 | -2.67 | 3 | -0.89 (1.35) | -2.53 | -2.49 | 7/7 | no | no |
| Drop CH (85 rows) | 3029 | -0.264 | -2.72 | 1 | -0.84 (1.22) | -2.41 | -2.36 | 7/7 | no | no |
| Drop GB (187 rows) | 2927 | -0.262 | -2.66 | 2 | -0.93 (1.32) | -2.53 | -2.47 | 7/7 | no | no |
| Drop US (187 rows) | 2927 | -0.243 | -2.39 | 1 | -0.83 (1.10) | -2.05 | -2.02 | 4/7 | no | no |

Band median move toward the primary reference over the 21 drops: median -0.02, min -0.44 (FI), max +1.02 (IE); half-way needs +0.74. Top five: IE +1.02, NO +0.62, US +0.34, BE +0.28, ES +0.27.

### Leave one decade out (by decision quarter d)

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 3114 | -0.260 | -2.71 | 1 | -0.91 (1.20) | -2.39 | -2.36 | 7/7 |  |  |
| Drop d 1978-1989 (460 rows) | 2654 | -0.274 | -2.60 | 2 | -1.07 (1.11) | -2.43 | -2.42 | 7/7 | no | no |
| Drop d 1990-1999 (612 rows) | 2502 | -0.177 | -1.93 | 9 | -1.00 (1.32) | -2.53 | -2.53 | 7/7 | no | no |
| Drop d 2000-2009 (803 rows) | 2311 | -0.185 | -1.61 | 11 | -1.02 (1.17) | -2.47 | -2.41 | 7/7 | no | no |
| Drop d 2010-2024 (1239 rows) | 1875 | -0.458 | -2.54 | 1 | +0.46 (0.43) | -0.01 | -0.05 | 0/7 | yes | yes |

### Cumulative drops of W53's own top movers (IE, NO, US, BE, ES)

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 3114 | -0.260 | -2.71 | 1 | -0.91 (1.20) | -2.39 | -2.36 | 7/7 |  |  |
| Drop IE | 3038 | -0.269 | -2.92 | 1 | -0.56 (0.98) | -1.37 | -1.32 | 0/7 | yes | no |
| Drop IE + NO | 2854 | -0.340 | -3.11 | 1 | -0.02 (0.80) | -0.54 | -0.49 | 0/7 | yes | yes |
| Drop IE + NO + US | 2667 | -0.318 | -2.69 | 1 | +0.22 (0.66) | -0.08 | -0.09 | 0/7 | yes | yes |
| Drop IE + NO + US + BE | 2506 | -0.304 | -2.50 | 1 | +0.52 (0.58) | +0.21 | +0.22 | 0/7 | yes | yes |
| Drop IE + NO + US + BE + ES | 2345 | -0.340 | -2.58 | 1 | +1.26 (0.75) | +0.85 | +0.83 | 0/7 | yes | yes |

Own markets needed to meet the primary rule: 1.

### Named sets fixed from W54 (restricted to this panel)

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 3114 | -0.260 | -2.71 | 1 | -0.91 (1.20) | -2.39 | -2.36 | 7/7 |  |  |
| Drop HK + IE | 2917 | -0.243 | -2.39 | 1 | -0.36 (0.78) | -1.24 | -1.30 | 0/7 | yes | no |
| Drop HK + ES + IE | 2756 | -0.271 | -2.46 | 1 | +0.02 (0.72) | -0.69 | -0.69 | 0/7 | yes | yes |

### Every 1-, 2- and 3-market drop (exact enumeration)

| Markets dropped | drops | band median 5/50/95% | meet primary rule | meet lean-gone rule | full-family median 5/50/95% | named set: band median, share of same-size drops moving it at least as far |
|---:|---:|---|---:|---:|---|---|
| 1 | 21 | -2.72 / -2.41 / -1.77 | 4.8% | 0.0% | -1.19 / -0.93 / -0.56 | - |
| 2 | 210 | -2.91 / -2.33 / -1.37 | 11.4% | 2.4% | -1.30 / -0.90 / -0.39 | HK + IE: -1.24, 3.8% |
| 3 | 1330 | -2.99 / -2.28 / -1.11 | 17.3% | 6.1% | -1.39 / -0.89 / -0.28 | HK + ES + IE: -0.69, 1.5% |

Reading (card's rule): W54's trio HK + ES + IE carries W53: **yes**; FC HK + IE: **yes**. Own carriers: **one market carries it (IE)**. Decade drops meeting the primary rule: 2010-2024.

### Exact FWL split of the band's summed slope (full sample)

Sum of b_k over the band: -0.987 (mean -0.141 % per pp).

Markets: IE +54%, NO +30%, ES +19%, US +13%, BE +10%, JP +9%, HK +5%, DE +4%, IT +3%, NZ +3%, NL +1%, CH +1%, AU -0%, FR -0%, AT -3%, CA -5%, SG -6%, SE -6%, GB -6%, FI -12%, DK -13%.

Decades of d: 1978-1989 +1%, 1990-1999 -7%, 2000-2009 +18%, 2010-2024 +88%.

Top ten market x decade: IE 2010-2024 +54%, NO 2000-2009 +22%, ES 2010-2024 +14%, HK 2010-2024 +13%, JP 2010-2024 +12%, AU 2010-2024 +8%, BE 2010-2024 +8%, NO 1990-1999 +6%, US 2010-2024 +5%, CA 2000-2009 +4%; bottom three: FI 1990-1999 -12%, DK 2010-2024 -12%, SE 2000-2009 -9%.

## W56 (band k 32-41, 18 markets)

Reproduction of the record (t -2.24, median -1.21, SD 0.77, rank 11, rows 2,615): **yes** (t -2.24, median -1.21, SD 0.77, rank 11, rows 2,615).

Primary reference: M0, the base family median (-1.21). B0 (base band median) -2.48; primary half-way line -1.85 (needs a move of +0.64); lean-gone half-way line -1.24.

### Leave one market out

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 2615 | -0.084 | -2.24 | 11 | -1.21 (0.77) | -2.48 | -2.46 | 10/10 |  |  |
| Drop AU (151 rows) | 2464 | -0.083 | -2.12 | 12 | -1.18 (0.77) | -2.43 | -2.43 | 10/10 | no | no |
| Drop BE (151 rows) | 2464 | -0.081 | -1.97 | 13 | -1.22 (0.79) | -2.59 | -2.53 | 10/10 | no | no |
| Drop CA (151 rows) | 2464 | -0.085 | -2.22 | 12 | -1.32 (0.72) | -2.46 | -2.44 | 10/10 | no | no |
| Drop DK (126 rows) | 2489 | -0.092 | -2.35 | 10 | -1.25 (0.73) | -2.51 | -2.51 | 10/10 | no | no |
| Drop FI (130 rows) | 2485 | -0.062 | -1.73 | 20 | -1.55 (1.23) | -3.73 | -3.63 | 10/10 | no | no |
| Drop FR (151 rows) | 2464 | -0.082 | -2.16 | 12 | -1.25 (0.77) | -2.52 | -2.50 | 10/10 | no | no |
| Drop DE (151 rows) | 2464 | -0.082 | -1.97 | 13 | -1.15 (0.80) | -2.55 | -2.51 | 10/10 | no | no |
| Drop IE (116 rows) | 2499 | -0.102 | -2.69 | 1 | -1.03 (0.94) | -2.22 | -2.13 | 8/10 | no | no |
| Drop IT (151 rows) | 2464 | -0.066 | -1.72 | 17 | -1.43 (0.80) | -2.70 | -2.65 | 10/10 | no | no |
| Drop JP (151 rows) | 2464 | -0.097 | -2.80 | 1 | -0.55 (0.85) | -2.12 | -2.09 | 7/10 | no | no |
| Drop NL (151 rows) | 2464 | -0.080 | -1.94 | 14 | -0.96 (0.84) | -2.47 | -2.42 | 10/10 | no | no |
| Drop NZ (130 rows) | 2485 | -0.062 | -1.82 | 14 | -1.51 (0.65) | -2.32 | -2.31 | 10/10 | no | no |
| Drop NO (151 rows) | 2464 | -0.099 | -2.36 | 1 | -1.33 (0.63) | -1.86 | -1.86 | 3/10 | no | no |
| Drop ES (151 rows) | 2464 | -0.105 | -2.72 | 1 | -1.26 (0.73) | -2.45 | -2.40 | 10/10 | no | no |
| Drop SE (151 rows) | 2464 | -0.076 | -1.97 | 11 | -1.29 (0.74) | -2.34 | -2.36 | 10/10 | no | no |
| Drop CH (151 rows) | 2464 | -0.087 | -2.01 | 11 | -1.55 (0.76) | -2.22 | -2.22 | 9/10 | no | no |
| Drop GB (150 rows) | 2465 | -0.092 | -2.31 | 10 | -1.32 (0.80) | -2.45 | -2.48 | 10/10 | no | no |
| Drop US (151 rows) | 2464 | -0.086 | -2.28 | 10 | -1.29 (0.74) | -2.43 | -2.40 | 10/10 | no | no |

Band median move toward the primary reference over the 18 drops: median +0.03, min -1.25 (FI), max +0.63 (NO); half-way needs +0.64. Top five: NO +0.63, JP +0.37, CH +0.27, IE +0.27, NZ +0.16.

### Leave one decade out (by decision quarter d)

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 2615 | -0.084 | -2.24 | 11 | -1.21 (0.77) | -2.48 | -2.46 | 10/10 |  |  |
| Drop d 1978-1989 (252 rows) | 2363 | -0.105 | -2.47 | 6 | -1.21 (0.77) | -2.48 | -2.46 | 10/10 | no | no |
| Drop d 1990-1999 (692 rows) | 1923 | -0.028 | -0.63 | 40 | -2.07 (0.78) | -2.87 | -2.84 | 10/10 | no | no |
| Drop d 2000-2009 (720 rows) | 1895 | -0.078 | -1.72 | 5 | -1.09 (0.85) | -1.62 | -1.68 | 2/10 | yes | no |
| Drop d 2010-2024 (951 rows) | 1664 | -0.137 | -2.96 | 1 | -0.77 (0.80) | -1.64 | -1.59 | 2/10 | yes | no |

### Cumulative drops of W56's own top movers (NO, JP, CH, IE, NZ)

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 2615 | -0.084 | -2.24 | 11 | -1.21 (0.77) | -2.48 | -2.46 | 10/10 |  |  |
| Drop NO | 2464 | -0.099 | -2.36 | 1 | -1.33 (0.63) | -1.86 | -1.86 | 3/10 | no | no |
| Drop NO + JP | 2313 | -0.115 | -3.02 | 1 | -0.60 (0.57) | -1.36 | -1.33 | 0/10 | yes | no |
| Drop NO + JP + CH | 2162 | -0.122 | -2.79 | 1 | -0.87 (0.69) | -1.15 | -1.12 | 0/10 | yes | yes |
| Drop NO + JP + CH + IE | 2046 | -0.150 | -3.60 | 1 | -0.13 (1.10) | -0.24 | -0.21 | 0/10 | yes | yes |
| Drop NO + JP + CH + IE + NZ | 1916 | -0.120 | -3.37 | 1 | +0.21 (1.20) | +0.15 | +0.15 | 0/10 | yes | yes |

Own markets needed to meet the primary rule: 2.

### Named sets fixed from W54 (restricted to this panel)

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 2615 | -0.084 | -2.24 | 11 | -1.21 (0.77) | -2.48 | -2.46 | 10/10 |  |  |
| Drop IE | 2499 | -0.102 | -2.69 | 1 | -1.03 (0.94) | -2.22 | -2.13 | 8/10 | no | no |
| Drop ES + IE | 2348 | -0.128 | -3.22 | 1 | -1.06 (0.93) | -2.15 | -2.02 | 7/10 | no | no |

### Every 1-, 2- and 3-market drop (exact enumeration)

| Markets dropped | drops | band median 5/50/95% | meet primary rule | meet lean-gone rule | full-family median 5/50/95% | named set: band median, share of same-size drops moving it at least as far |
|---:|---:|---|---:|---:|---|---|
| 1 | 18 | -2.86 / -2.45 / -2.08 | 0.0% | 0.0% | -1.55 / -1.28 / -0.90 | IE: -2.22, 22.2% |
| 2 | 153 | -3.72 / -2.39 / -1.80 | 7.8% | 0.0% | -1.62 / -1.30 / -0.58 | ES + IE: -2.15, 22.9% |
| 3 | 816 | -3.73 / -2.32 / -1.65 | 15.2% | 1.0% | -1.74 / -1.30 / -0.53 | - |

Reading (card's rule): W54's trio ES + IE carries W56: **no**; FC IE: **no**. Own carriers: **a few markets (2: NO, JP)**. Decade drops meeting the primary rule: 2000-2009, 2010-2024.

### Exact FWL split of the band's summed slope (full sample)

Sum of b_k over the band: -1.323 (mean -0.132 % per pp).

Markets: JP +35%, IE +33%, NO +23%, SE +6%, NZ +6%, CH +6%, ES +5%, BE +5%, NL +5%, US +2%, AU +2%, DK +1%, CA -0%, IT -1%, FR -2%, GB -3%, DE -5%, FI -18%.

Decades of d: 1990-1999 +19%, 2000-2009 +50%, 2010-2024 +31%.

Top ten market x decade: IE 2000-2009 +25%, JP 1990-1999 +15%, NO 2000-2009 +14%, JP 2010-2024 +14%, NO 1990-1999 +13%, IE 2010-2024 +8%, NZ 2000-2009 +7%, ES 2010-2024 +6%, JP 2000-2009 +5%, NZ 2010-2024 +4%; bottom three: FI 1990-1999 -22%, NZ 1990-1999 -5%, NO 2010-2024 -4%.

## W55 (band k 24-41, 21 markets)

Reproduction of the record (t -1.37, median -0.74, SD 0.55, rank 5, rows 2,500): **yes** (t -1.37, median -0.74, SD 0.55, rank 5, rows 2,500).

Primary reference: 0 (+0.00). B0 (base band median) -0.83; primary half-way line -0.41 (needs a move of +0.41); lean-gone half-way line -0.41.

### Leave one market out

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 2500 | -0.060 | -1.37 | 5 | -0.74 (0.55) | -0.83 | -0.83 | 0/18 |  |  |
| Drop AU (70 rows) | 2430 | -0.059 | -1.32 | 5 | -0.77 (0.54) | -0.84 | -0.84 | 0/18 | no | no |
| Drop AT (84 rows) | 2416 | -0.050 | -1.15 | 9 | -0.85 (0.54) | -0.94 | -0.94 | 0/18 | no | no |
| Drop BE (64 rows) | 2436 | -0.063 | -1.42 | 3 | -0.72 (0.53) | -0.81 | -0.80 | 0/18 | no | no |
| Drop CA (180 rows) | 2320 | -0.074 | -1.87 | 1 | -0.68 (0.53) | -0.69 | -0.69 | 0/18 | no | no |
| Drop DK (132 rows) | 2368 | -0.067 | -1.49 | 6 | -0.74 (0.63) | -0.83 | -0.86 | 0/18 | no | no |
| Drop FI (64 rows) | 2436 | -0.060 | -1.33 | 5 | -0.77 (0.53) | -0.85 | -0.86 | 0/18 | no | no |
| Drop FR (100 rows) | 2400 | -0.059 | -1.31 | 6 | -0.75 (0.59) | -0.87 | -0.85 | 0/18 | no | no |
| Drop DE (72 rows) | 2428 | -0.058 | -1.29 | 6 | -0.74 (0.57) | -0.83 | -0.82 | 0/18 | no | no |
| Drop HK (112 rows) | 2388 | -0.091 | -1.71 | 1 | +0.14 (0.52) | -0.10 | -0.01 | 0/18 | yes | yes |
| Drop IE (64 rows) | 2436 | -0.051 | -1.14 | 10 | -0.83 (0.40) | -1.00 | -1.00 | 0/18 | no | no |
| Drop IT (124 rows) | 2376 | -0.047 | -1.05 | 7 | -0.61 (0.57) | -0.77 | -0.72 | 0/18 | no | no |
| Drop JP (187 rows) | 2313 | -0.088 | -1.96 | 1 | -0.34 (0.59) | -0.43 | -0.43 | 0/18 | no | no |
| Drop NL (104 rows) | 2396 | -0.052 | -1.14 | 6 | -0.68 (0.61) | -0.78 | -0.77 | 0/18 | no | no |
| Drop NZ (136 rows) | 2364 | -0.038 | -0.85 | 25 | -1.11 (0.62) | -1.25 | -1.24 | 0/18 | no | no |
| Drop NO (116 rows) | 2384 | -0.054 | -1.21 | 10 | -0.89 (0.53) | -0.97 | -1.01 | 0/18 | no | no |
| Drop SG (92 rows) | 2408 | -0.069 | -1.60 | 3 | -0.76 (0.76) | -0.92 | -0.85 | 0/18 | no | no |
| Drop ES (104 rows) | 2396 | -0.072 | -1.59 | 1 | -0.60 (0.46) | -0.67 | -0.69 | 0/18 | no | no |
| Drop SE (140 rows) | 2360 | -0.044 | -0.99 | 11 | -0.73 (0.53) | -0.90 | -0.88 | 0/18 | no | no |
| Drop CH (187 rows) | 2313 | -0.059 | -1.27 | 5 | -0.93 (0.49) | -1.01 | -1.02 | 0/18 | no | no |
| Drop GB (187 rows) | 2313 | -0.064 | -1.41 | 1 | -0.85 (0.63) | -1.02 | -1.01 | 0/18 | no | no |
| Drop US (181 rows) | 2319 | -0.056 | -1.25 | 5 | -0.70 (0.64) | -0.79 | -0.78 | 0/18 | no | no |

Band median move toward the primary reference over the 21 drops: median -0.01, min -0.42 (NZ), max +0.73 (HK); half-way needs +0.41. Top five: HK +0.73, JP +0.40, ES +0.16, CA +0.14, IT +0.06.

### Leave one decade out (by decision quarter d)

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 2500 | -0.060 | -1.37 | 5 | -0.74 (0.55) | -0.83 | -0.83 | 0/18 |  |  |
| Drop d 1978-1989 (228 rows) | 2272 | -0.102 | -2.57 | 1 | -0.40 (0.73) | -0.40 | -0.47 | 0/18 | yes | yes |
| Drop d 1990-1999 (376 rows) | 2124 | -0.030 | -0.65 | 26 | -0.95 (1.33) | -2.23 | -2.03 | 12/18 | no | no |
| Drop d 2000-2009 (657 rows) | 1843 | -0.037 | -0.66 | 6 | -0.23 (0.49) | -0.41 | -0.39 | 0/18 | yes | yes |
| Drop d 2010-2024 (1239 rows) | 1261 | -0.039 | -0.46 | 5 | +0.05 (0.69) | -0.05 | +0.14 | 0/18 | yes | yes |

### Cumulative drops of W55's own top movers (HK, JP, ES, CA, IT)

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 2500 | -0.060 | -1.37 | 5 | -0.74 (0.55) | -0.83 | -0.83 | 0/18 |  |  |
| Drop HK | 2388 | -0.091 | -1.71 | 1 | +0.14 (0.52) | -0.10 | -0.01 | 0/18 | yes | yes |
| Drop HK + JP | 2201 | -0.130 | -2.36 | 1 | +0.70 (0.62) | +0.35 | +0.60 | 0/18 | yes | yes |
| Drop HK + JP + ES | 2097 | -0.152 | -2.58 | 1 | +0.99 (0.52) | +0.72 | +0.87 | 0/18 | yes | yes |
| Drop HK + JP + ES + CA | 1917 | -0.179 | -3.31 | 1 | +0.99 (0.62) | +1.19 | +1.26 | 0/18 | yes | yes |
| Drop HK + JP + ES + CA + IT | 1793 | -0.163 | -2.99 | 1 | +1.11 (0.75) | +1.41 | +1.46 | 0/18 | yes | yes |

Own markets needed to meet the primary rule: 1.

### Named sets fixed from W54 (restricted to this panel)

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean | band t<=-2 | primary rule | lean-gone rule |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| Base | 2500 | -0.060 | -1.37 | 5 | -0.74 (0.55) | -0.83 | -0.83 | 0/18 |  |  |
| Drop HK + IE | 2324 | -0.083 | -1.49 | 1 | -0.10 (0.36) | -0.16 | -0.21 | 0/18 | yes | yes |
| Drop HK + ES + IE | 2220 | -0.101 | -1.70 | 1 | -0.06 (0.40) | -0.03 | +0.00 | 0/18 | yes | yes |

### Every 1-, 2- and 3-market drop (exact enumeration)

| Markets dropped | drops | band median 5/50/95% | meet primary rule | meet lean-gone rule | full-family median 5/50/95% | named set: band median, share of same-size drops moving it at least as far |
|---:|---:|---|---:|---:|---|---|
| 1 | 21 | -1.02 / -0.84 / -0.43 | 4.8% | 4.8% | -0.93 / -0.74 / -0.34 | - |
| 2 | 210 | -1.26 / -0.86 / -0.12 | 12.4% | 12.4% | -1.08 / -0.75 / +0.05 | HK + IE: -0.16, 6.2% |
| 3 | 1330 | -1.38 / -0.87 / -0.03 | 16.6% | 16.6% | -1.14 / -0.75 / +0.14 | HK + ES + IE: -0.03, 4.9% |

Reading (card's rule): W54's trio HK + ES + IE carries W55: **yes**; FC HK + IE: **partly**. Own carriers: **one market carries it (HK)**. Decade drops meeting the primary rule: 1978-1989, 2000-2009, 2010-2024.

### Exact FWL split of the band's summed slope (full sample)

Sum of b_k over the band: -0.654 (mean -0.036 % per pp).

Markets: HK +96%, JP +51%, CA +22%, ES +21%, IT +14%, NL +9%, US +6%, DK +5%, BE +3%, SG +1%, DE +1%, AU -1%, FR -2%, FI -3%, SE -5%, AT -10%, CH -17%, NO -17%, IE -19%, GB -20%, NZ -34%.

Decades of d: 1978-1989 +49%, 1990-1999 -90%, 2000-2009 +60%, 2010-2024 +81%.

Top ten market x decade: HK 2010-2024 +50%, HK 2000-2009 +45%, CA 1978-1989 +25%, JP 2010-2024 +22%, JP 1978-1989 +18%, ES 2010-2024 +17%, IT 2010-2024 +16%, DK 2010-2024 +12%, JP 2000-2009 +11%, CA 2000-2009 +11%; bottom three: NZ 1990-1999 -49%, IE 2010-2024 -19%, CA 1990-1999 -12%.

## Summary across gates

| Gate | band | B0 | primary ref | T3 drop: band median (pct) | T3 carries | FC drop: band median (pct) | FC carries | own carriers | share of 1/2/3-drops meeting the rule |
|---|---|---:|---:|---|---|---|---|---|---|
| W53 | k 27-33 | -2.39 | -0.91 | HK + ES + IE: -0.69 (1.5%) | yes | HK + IE: -1.24 (3.8%) | yes | one market carries it (IE) | 4.8% / 11.4% / 17.3% |
| W56 | k 32-41 | -2.48 | -1.21 | ES + IE: -2.15 (22.9%) | no | IE: -2.22 (22.2%) | no | a few markets (2: NO, JP) | 0.0% / 7.8% / 15.2% |
| W55 | k 24-41 | -0.83 | +0.00 | HK + ES + IE: -0.03 (4.9%) | yes | HK + IE: -0.16 (6.2%) | partly | one market carries it (HK) | 4.8% / 12.4% / 16.6% |

Answer (card's rule, W53 and W56 decide): **no**, W54's markets do not carry every BIS panel lean.
