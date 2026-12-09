# tally-12-joint: trace and checks (before any reading)

## Trace of every draw, dose and curve file read (before any reading)

| Gate set | files (cache folder / glob) | files | sha256 of the sorted per-file sha256 list | equal to tally-11-open's manifest | design built by |
|---|---|---:|---|---|---|
| W56, W59 (rebuilt) | tally-11-open/q2-W5[69]-J-[0-9][0-9][0-9].npz; tally-11-open/q2-W5[69]-J3-[0-9][0-9][0-9].npz | 160 | `5024f02c8d15d4de` | yes | tally11open.open_designs (houseval1, wide34, hhcredit1.load_rets) |
| W38 | tally-1/W38-PS-[0-9][0-9][0-9].npz; tally-joint-1/W38-J3-[0-9][0-9][0-9].npz; tally-5/A-W38.npz | 81 | `ed5facb42f39d7c0` | yes | tally1.load (dksmallt1, panelsnull2) |
| W39 | panel-power-1/W39-PS-[0-9][0-9][0-9].npz; tally-joint-1/W39-J3-[0-9][0-9][0-9].npz; tally-5/A-W39.npz | 81 | `5dcbb420b38093ee` | yes | panelpower1.load (dksmallt1, panelsnull2) |
| W57 | tally-1/W57-PS-[0-9][0-9][0-9].npz; tally-5/A-W57.npz | 41 | `34726ae86f2aa0e0` | yes | tally1.load -> paneldksize1.load_gate W57 branch (wide33, patentgate1.load_rets) |
| W41 | tally-6/W41-PS-[0-9][0-9][0-9].npz; tally-5/A-W41.npz | 41 | `a95d070c3ab6a02e` | yes | tally3.load (panelsnull2) |
| W41n | tally-6/W41n-PS-[0-9][0-9][0-9].npz; tally-6/W41n-J3-[0-9][0-9][0-9].npz; tally-5/A-W41n.npz | 81 | `3299cf7e86390829` | yes | tally3.load (panelsnull2) |
| W115 | tally-calendar-adapters/W115-[0-9][0-9][0-9].npz; tally-calendar-adapters/A-W115.npz | 41 | `7d60868cf0bb8578` | yes | tallycaladapt.build_w115 (lendstd1) |
| W115 (k = 0 draws, decomposition only) | tally-7/W115-[0-9][0-9][0-9].npz; tally-7/A-W115.npz | 41 | `f08bde519c6d96f0` | yes | tally7.load_w115 (lendstd1) |
| R106b | tally-7/R106b-[0-9][0-9][0-9].npz; tally-7/A-R106b.npz | 41 | `5acddc7f1977b22b` | yes | tally7.load_r106b |
| R106 | tally-8/R106-[0-9][0-9][0-9].npz; tally-8/A-R106.npz; tally-8/dose-R106.json | 42 | `b1c68492bc99be5a` | yes | tally8.load_new R106 |
| R111 | tally-8/R111-[0-9][0-9][0-9].npz; tally-8/A-R111.npz; tally-8/dose-R111.json | 42 | `7af1f710a232b055` | yes | tally8.load_new R111 |
| R117 | tally-calendar-adapters/R117-[0-9][0-9][0-9].npz; tally-calendar-adapters/A-R117.npz; tally-8/dose-R117.json | 42 | `499973b4125f1cc6` | yes | tallycaladapt.build_r117 (ecindustryrep1, sentimenteu1) |
| R117 (k = 0 draws, decomposition only) | tally-8/R117-[0-9][0-9][0-9].npz; tally-8/A-R117.npz | 41 | `4dea11d6312f2a2a` | yes | tally8.load_new R117 |
| R114 | tally-r114/R114-[0-9][0-9][0-9].npz; tally-r114/A-R114.npz; tally-8/dose-R114.json | 42 | `31e8650aeaac5bba` | yes | tallyr114.build |
| W121 | tally-8/W121-[0-9][0-9][0-9].npz; tally-8/A-W121.npz; tally-8/dose-W121.json | 42 | `86bcee9dd218237e` | yes | tally8.load_new W121 |
| W125 | tally-9/W125-[0-9][0-9][0-9].npz; tally-9/A-W125.npz; tally-9/dose-W125.json | 42 | `8256215f8414c480` | yes | tally9.load_w125 (investratexc1) |
| R53 | tally-5/R53-[0-9][0-9][0-9].npz; tally-5/A-R53.npz | 41 | `b517e696d836f0d5` | yes | tally5.src_r53 |
| W64 | tally-5/W64-[0-9][0-9][0-9].npz; tally-5/A-W64.npz | 41 | `57d1c86dd980cdc9` | yes | tally5.src_w64 |
| R64 | tally-5/R64-[0-9][0-9][0-9].npz; tally-5/A-R64.npz | 41 | `7ac0a9d204f0c819` | yes | tally5.src_r64 |
| shared | tally-8/check-ok.json; tally-5/check-ok.json; tally-9/hmap.json | 3 | `b94f96e904cadc98` | yes | - |
| tally-11-open check E and checks | tally-11-open/check-E-open.json; tally-11-open/check-ok.json | 2 | `b4a39d1fae908432` | yes (2 not listed there) | - |

Regeneration (check R): each node's design loader, run under the audit hook (one process per group of nodes, so the input folders are those of the group's runs, the open real-dose loaders included).

| Node | stored draws | n | check R (max abs t gap at r 0) | markets (ISO3) | input folders opened |
|---|---|---|---|---|---|
| F2 | tally-11-open/q2-W56-J-NNN.npz; tally-11-open/q2-W59-J-NNN.npz | W56 1000, W59 1000 | W56 0.0e+00, W59 0.0e+00 | W56: AUS BEL CAN CHE DEU DNK ESP FIN FRA GBR IRL ITA JPN NLD NOR NZL SWE USA; W59: AUS BEL CAN CHE DEU DNK ESP FIN FRA GBR IRL ITA JPN NLD NOR NZL SWE USA | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, wide-25/parlgov |
| W115 | tally-calendar-adapters/W115-NNN.npz | W115 1000 | W115 0.0e+00 | W115: JPN USA | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, wide-25/parlgov |
| W121 | tally-8/W121-NNN.npz | W121 1000 | W121 6.7e-15 | W121: AUS AUT BEL CAN CHE DEU DNK ESP FIN FRA GBR IRL ITA JPN NLD NOR NZL SWE | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, wide-25/parlgov |
| R111 | tally-8/R111-NNN.npz | R111 1000 | R111 0.0e+00 | R111: AUS BRA CAN CHL CHN DEU ESP FRA GBR GRC IND IRL ITA JPN KOR MEX PAK RUS SGP | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, r111-1/2026-12-08, wide-25/parlgov |
| R117 | tally-calendar-adapters/R117-NNN.npz | R117 1000 | R117 0.0e+00 | R117: BGR CYP CZE EST GRC HRV HUN LTU LUX LVA MLT POL PRT ROU SVK SVN | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, r111-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08, wide-25/parlgov |
| R114 | tally-r114/R114-NNN.npz | R114 1000 | R114 0.0e+00 | R114: BGR CYP CZE EST GRC HRV HUN LTU LUX LVA MLT POL PRT ROU SVK SVN | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08, wide-25/parlgov |
| R106 | tally-8/R106-NNN.npz | R106 1000 | R106 1.8e-15 | R106: AUS BEL CAN CHE DEU DNK ESP FIN FRA GBR IRL ITA JPN NLD NOR PRT SWE | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08, wide-25/parlgov |
| W39 | panel-power-1/W39-PS-NNN.npz | W39 1000 | W39 3.1e-15 | W39: AUS BEL CAN CHE DEU DNK ESP FIN FRA GBR ITA JPN NLD NOR PRT SWE USA | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, wide-25/parlgov |
| R106b | tally-7/R106b-NNN.npz | R106b 1000 | R106b 8.9e-16 | R106b: AUS BEL CHE DEU DNK ESP FIN FRA GBR ITA JPN NLD NOR PRT SWE | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, wide-25/parlgov |
| W64 | tally-5/W64-NNN.npz | W64 1000 | W64 0.0e+00 | W64: AUS BEL CHE DEU DNK ESP FIN FRA GBR ITA JPN NLD NOR PRT SWE USA | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, wide-25/parlgov |
| R53 | tally-5/R53-NNN.npz | R53 1000 | R53 0.0e+00 | R53: AUS BEL CAN CHE DEU DNK ESP FIN FRA GBR IRL ITA JPN NLD NOR PRT SWE USA | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08, wide-25/parlgov |
| W125 | tally-9/W125-NNN.npz | W125 1000 | W125 4.0e-15 | W125: AUS BEL CHE DEU DNK ESP FIN FRA GBR ITA JPN NLD NOR PRT SWE USA | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, wide-25/parlgov |
| JST3 | tally-joint-1/W38-J3-NNN.npz; tally-joint-1/W39-J3-NNN.npz | W38 1000, W39 1000 | W38 1.3e-15, W39 2.7e-15 | W38: AUS BEL CAN CHE DEU DNK ESP FIN FRA GBR ITA JPN NLD NOR PRT SWE USA; W39: AUS BEL CAN CHE DEU DNK ESP FIN FRA GBR ITA JPN NLD NOR PRT SWE USA | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, wide-25/parlgov |
| Q3 | tally-11-open/q2-W56-J3-NNN.npz; tally-11-open/q2-W59-J3-NNN.npz | W56 1000, W59 1000 | W56 0.0e+00, W59 0.0e+00 | W56: AUS BEL CAN CHE DEU DNK ESP FIN FRA GBR IRL ITA JPN NLD NOR NZL SWE USA; W59: AUS BEL CAN CHE DEU DNK ESP FIN FRA GBR IRL ITA JPN NLD NOR NZL SWE USA | data-long-4/french, data-long-4/jst, data-wide-3/jkp, french/2026-11-12, house-value-1/raw, inputs-wide-1/2026-12-08, lending-standards-1/2026-12-08, r111-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08, wide-25/parlgov |

## Check E on ISO3-keyed open doses (abs(rho) >= 0.20 on >= 30 cells binds)

| Pair | rho | cells | binds | tally-11-open rho (cells) | edge here |
|---|---:|---:|---|---|---|
| W56~W115 | +0.201 | 232 | yes | +0.201 (232) | yes |
| W115~R111 | +0.448 | 101 | yes | +0.448 (101) | yes |
| W56~W121 | +0.030 | 2406 | no | +0.219 (143) | yes |
| R111~R117 | -0.436 | 272 | yes | -0.436 (272) | yes |
| R117~R106 | +0.233 | 35 | yes | +0.233 (35) | yes |
| R114~R117 | +0.574 | 5534 | yes | +0.574 (5534) | yes |
| R114~R111 | -0.313 | 272 | yes | -0.313 (272) | yes |
| R114~W39 | +0.377 | 34 | yes | +0.377 (34) | yes |
| R114~R53 | -0.285 | 36 | yes | -0.285 (36) | yes |
| R106~W39 | +0.305 | 1839 | yes | +0.305 (1839) | yes |
| R106~W64 | -0.278 | 878 | yes | -0.278 (878) | yes |
| R106~R106b | +0.381 | 408 | yes | +0.381 (408) | yes |
| W125~R53 | +0.230 | 1092 | yes | +0.230 (1092) | yes |
| W56~R111 | +0.072 | 977 | no | +0.058 (128) | no |
| W59~R111 | +0.031 | 979 | no | +0.104 (128) | no |
| W56~R117 | - | 0 | no | - | no |
| W59~R117 | - | 0 | no | - | no |
| W59~W121 | +0.008 | 3000 | no | -0.042 (178) | no |
| W56~R114 | - | 0 | no | - | no |
| W59~R114 | - | 0 | no | - | no |
| W59~W115 | -0.137 | 232 | no | -0.137 (232) | no |

## Checks K and A per edge (dose correlation on ISO3 cells)

| Part | Edge | cells | target (real rho, cell code) | check-E rho (dict code) | matched mean | 5-95% | share within 0.10 | random pairs mean (sd) | most extreme pair reachable | A | t corr at r 0 |
|---|---|---:|---:|---:|---:|---|---:|---|---:|---|---:|
| A | W56~W115 | 232 | +0.201 | +0.201 | +0.201 | +0.20 to +0.20 | 1.00 | -0.000 (0.175) | +0.60 | yes | +0.065 |
| A | W115~R111 | 101 | +0.448 | +0.448 | +0.434 | +0.38 to +0.46 | 0.99 | +0.003 (0.182) | +0.64 | yes | -0.356 |
| A | W56~W121 | 2406 | +0.030 | +0.030 | +0.030 | +0.03 to +0.03 | 1.00 | +0.002 (0.060) | +0.30 | yes | -0.004 |
| A | R111~R117 | 272 | -0.436 | -0.436 | -0.400 | -0.45 to -0.31 | 0.89 | -0.004 (0.167) | -0.58 | yes | +0.218 |
| A | R117~R106 | 35 | +0.233 | +0.233 | +0.233 | +0.23 to +0.23 | 1.00 | -0.010 (0.213) | +0.81 | yes | -0.010 |
| A | R114~R117 | 5534 | +0.574 | +0.574 | +0.282 | +0.18 to +0.38 | 0.00 | -0.001 (0.121) | +0.46 | **NO** | +0.370 |
| A | R114~R111 | 272 | -0.313 | -0.313 | -0.284 | -0.35 to -0.19 | 0.90 | +0.003 (0.176) | -0.60 | yes | +0.154 |
| A | R114~W39 | 34 | +0.377 | +0.377 | +0.372 | +0.32 to +0.42 | 1.00 | -0.007 (0.282) | +0.84 | yes | +0.089 |
| A | R114~R53 | 36 | -0.285 | -0.285 | -0.285 | -0.29 to -0.28 | 1.00 | -0.006 (0.291) | -0.90 | yes | -0.005 |
| A | R106~W39 | 1839 | +0.305 | +0.305 | +0.139 | +0.08 to +0.20 | 0.04 | +0.002 (0.071) | +0.27 | **NO** | +0.208 |
| A | R106~W64 | 878 | -0.278 | -0.278 | -0.135 | -0.17 to -0.10 | 0.03 | -0.002 (0.047) | -0.21 | **NO** | -0.020 |
| A | R106~R106b | 408 | +0.381 | +0.381 | +0.206 | +0.14 to +0.27 | 0.02 | +0.000 (0.080) | +0.31 | **NO** | +0.266 |
| A | W125~R53 | 1092 | +0.230 | +0.230 | +0.168 | +0.12 to +0.22 | 0.88 | -0.002 (0.064) | +0.30 | **NO** | +0.246 |
| B | W56~W121 | 2406 | +0.030 | +0.030 | +0.030 | +0.03 to +0.03 | 1.00 | +0.001 (0.064) | +0.27 | yes | -0.039 |
| B | R117~R106 | 35 | +0.233 | +0.233 | +0.233 | +0.23 to +0.23 | 1.00 | -0.010 (0.213) | +0.81 | yes | -0.010 |
| B | R114~R117 | 5534 | +0.574 | +0.574 | +0.248 | +0.13 to +0.36 | 0.00 | -0.001 (0.121) | +0.46 | **NO** | +0.305 |
| B | R114~W39 | 34 | +0.377 | +0.377 | +0.358 | +0.27 to +0.42 | 0.95 | +0.004 (0.274) | +0.85 | yes | +0.073 |
| B | R106~W39 | 1839 | +0.305 | +0.305 | +0.186 | +0.15 to +0.22 | 0.20 | -0.001 (0.069) | +0.26 | **NO** | +0.331 |
| B | R106~R106b | 408 | +0.381 | +0.381 | +0.206 | +0.14 to +0.27 | 0.02 | +0.000 (0.080) | +0.31 | **NO** | +0.266 |

## Check M (marginal from the tuples against the node's own first-n curve, max abs gap)

A F2 4.2e-15, A W115 2.1e-15, A W121 5.7e-15, A R111 5.9e-15, A R117 1.6e-15, A R114 2.2e-15, A R106 2.3e-15, A W39 3.7e-15, A R106b 2.0e-15, A W64 2.3e-15, A R53 2.4e-15, A W125 4.2e-15, B JST3 4.1e-15, B R106 2.9e-15, B R106b 2.1e-15, B R117 1.3e-15, B R114 2.0e-15, B Q3 3.8e-15, B W121 5.6e-15

IR mixes on the stored draws the tuples index (max abs t gap): W39 0.0e+00, R53 0.0e+00, W64 0.0e+00.

Baseline gap against tally-11-open's record: 0.

