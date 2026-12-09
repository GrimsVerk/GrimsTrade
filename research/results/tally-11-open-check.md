# tally-11-open: checks before any rate

## Open designs of the pair (no W53-W55 loader called)

| Gate | rows | own fit rows | recorded t | own fit t | design t (vectorised DK) | gap design / own | gap / record | ok |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| W56 | 2,615 | 2,615 | -2.238 | -2.237796 | -2.237796 | 0.0e+00 | 2.0e-04 | yes |
| W59 | 3,030 | 3,030 | -0.229 | -0.229419 | -0.229419 | 3.3e-16 | 4.2e-04 | yes |

Union calendar of the pair: offsets [35, 0], 196 quarters, 18 markets.

## Dependence kept (pooled dose correlation W56-W59, real against the mean of the first 200 draws; abs diff <= 0.10)

| Construction | real | draws mean | 5-95% | ok |
|---|---:|---:|---|---|
| J | +0.033 | +0.018 | -0.02 to +0.05 | yes |
| J3 | +0.033 | +0.017 | -0.02 to +0.06 | yes |

All pass: **yes**.


## Trace of every draw set read (before any rate)

| Gate set | draw files (cache folder / glob) | files | sha256 of the sorted per-file sha256 list | design built by | input folders its loader opened (cache root) | P8 path refused? |
|---|---|---:|---|---|---|---|
| W56, W59 (rebuilt) | tally-11-open/q2-W5[69]-J-[0-9][0-9][0-9].npz; tally-11-open/q2-W5[69]-J3-[0-9][0-9][0-9].npz | 160 | `5024f02c8d15d4de...` | tally11open.open_designs (houseval1, wide34, hhcredit1.load_rets) | data-long-4/french, french/2026-11-12, house-value-1/raw | none |
| W38 | tally-1/W38-PS-[0-9][0-9][0-9].npz; tally-joint-1/W38-J3-[0-9][0-9][0-9].npz; tally-5/A-W38.npz | 81 | `ed5facb42f39d7c0...` | tally1.load (dksmallt1, panelsnull2) | data-long-4/jst | none |
| W39 | panel-power-1/W39-PS-[0-9][0-9][0-9].npz; tally-joint-1/W39-J3-[0-9][0-9][0-9].npz; tally-5/A-W39.npz | 81 | `5dcbb420b38093ee...` | panelpower1.load (dksmallt1, panelsnull2) | data-long-4/jst | none |
| W57 | tally-1/W57-PS-[0-9][0-9][0-9].npz; tally-5/A-W57.npz | 41 | `34726ae86f2aa0e0...` | tally1.load -> paneldksize1.load_gate W57 branch (wide33, patentgate1.load_rets) | data-long-4/french, wide-33/wb | none |
| W41 | tally-6/W41-PS-[0-9][0-9][0-9].npz; tally-5/A-W41.npz | 41 | `a95d070c3ab6a02e...` | tally3.load (panelsnull2) | data-long-4/french, wide-25/parlgov | none |
| W41n | tally-6/W41n-PS-[0-9][0-9][0-9].npz; tally-6/W41n-J3-[0-9][0-9][0-9].npz; tally-5/A-W41n.npz | 81 | `3299cf7e86390829...` | tally3.load (panelsnull2) | data-long-4/jst, wide-25/parlgov | none |
| W115 | tally-calendar-adapters/W115-[0-9][0-9][0-9].npz; tally-calendar-adapters/A-W115.npz | 41 | `7d60868cf0bb8578...` | tallycaladapt.build_w115 (lendstd1) | data-wide-3/jkp, french/2026-11-12, lending-standards-1/2026-12-08 | none |
| W115 (k = 0 draws, decomposition only) | tally-7/W115-[0-9][0-9][0-9].npz; tally-7/A-W115.npz | 41 | `f08bde519c6d96f0...` | tally7.load_w115 (lendstd1) | data-wide-3/jkp, french/2026-11-12, lending-standards-1/2026-12-08 | none |
| R106b | tally-7/R106b-[0-9][0-9][0-9].npz; tally-7/A-R106b.npz | 41 | `5acddc7f1977b22b...` | tally7.load_r106b | data-long-4/jst, inputs-wide-1/2026-12-08 | none |
| R106 | tally-8/R106-[0-9][0-9][0-9].npz; tally-8/A-R106.npz; tally-8/dose-R106.json | 42 | `b1c68492bc99be5a...` | tally8.load_new R106 | data-long-4/jst | none |
| R111 | tally-8/R111-[0-9][0-9][0-9].npz; tally-8/A-R111.npz; tally-8/dose-R111.json | 42 | `7af1f710a232b055...` | tally8.load_new R111 | data-wide-3/jkp, r111-1/2026-12-08 | none |
| R117 | tally-calendar-adapters/R117-[0-9][0-9][0-9].npz; tally-calendar-adapters/A-R117.npz; tally-8/dose-R117.json | 42 | `499973b4125f1cc6...` | tallycaladapt.build_r117 (ecindustryrep1, sentimenteu1) | data-wide-3/jkp, inputs-wide-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08 | none |
| R117 (k = 0 draws, decomposition only) | tally-8/R117-[0-9][0-9][0-9].npz; tally-8/A-R117.npz | 41 | `4dea11d6312f2a2a...` | tally8.load_new R117 | data-wide-3/jkp, inputs-wide-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08 | none |
| R114 | tally-r114/R114-[0-9][0-9][0-9].npz; tally-r114/A-R114.npz; tally-8/dose-R114.json | 42 | `31e8650aeaac5bba...` | tallyr114.build | data-wide-3/jkp, inputs-wide-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08 | none |
| W121 | tally-8/W121-[0-9][0-9][0-9].npz; tally-8/A-W121.npz; tally-8/dose-W121.json | 42 | `86bcee9dd218237e...` | tally8.load_new W121 | data-long-4/french, wide-25/parlgov | none |
| W125 | tally-9/W125-[0-9][0-9][0-9].npz; tally-9/A-W125.npz; tally-9/dose-W125.json | 42 | `8256215f8414c480...` | tally9.load_w125 (investratexc1) | data-long-4/jst | none |
| R53 | tally-5/R53-[0-9][0-9][0-9].npz; tally-5/A-R53.npz | 41 | `b517e696d836f0d5...` | tally5.src_r53 | data-long-4/jst | none |
| W64 | tally-5/W64-[0-9][0-9][0-9].npz; tally-5/A-W64.npz | 41 | `57d1c86dd980cdc9...` | tally5.src_w64 | data-long-4/jst | none |
| R64 | tally-5/R64-[0-9][0-9][0-9].npz; tally-5/A-R64.npz | 41 | `7ac0a9d204f0c819...` | tally5.src_r64 | insure-2/raw-2026-11-18, reversal-3rd-1/bis | none |
| shared | tally-8/check-ok.json; tally-5/check-ok.json; tally-9/hmap.json | 3 | `b94f96e904cadc98...` | - | - | none |

## Check E on open doses (abs(rho) >= 0.20 on >= 30 cells binds)

| Gate | with | kind | rho | cells | combination | recorded (tally-7 / tally-9) | sensitivities rho (cells) |
|---|---|---|---:|---:|---|---|---|
| W115 | W56 | same calendar (quarterly; tally-7's fixed factor) | +0.201 | 232 | bound | +0.201 (232) | - |
| W115 | W59 | same calendar (quarterly; tally-7's fixed factor) | -0.137 | 232 | independent | -0.137 (232) | - |
| W125 | W38 | same calendar (annual) | +0.193 | 724 | independent | +0.193 (724) | - |
| W125 | W39 | same calendar (annual) | -0.012 | 1712 | independent | -0.012 (1712) | - |
| W125 | W41n | same calendar (annual) | +0.021 | 327 | independent | +0.021 (327) | - |
| W125 | R53 | same calendar (annual) | +0.230 | 1092 | bound | +0.230 (1092) | - |
| W125 | W64 | same calendar (annual) | +0.160 | 916 | independent | +0.160 (916) | - |
| W125 | R64 | same calendar (annual) | - | 0 | independent | - | - |
| W125 | R106b | same calendar (annual) | -0.066 | 427 | independent | -0.066 (427) | - |
| W125 | R106 | same calendar (annual) | -0.125 | 1562 | independent | -0.125 (1562) | - |
| R114 | R111 | same calendar (monthly) | -0.313 | 272 | bound | -0.313 (272) | - |
| R114 | R117 | same calendar (monthly) | +0.574 | 5534 | bound | +0.574 (5534) | - |
| R114 | W121 | same calendar (monthly) | - | 0 | independent | - | - |
| R114 | W41 | same calendar (monthly) | - | 0 | independent | - | - |
| R111 | W56 | monthly -> quarterly | +0.058 | 128 | independent | +0.058 (128) | +0.07 (128); +0.08 (128); +0.03 (128) |
| R111 | W59 | monthly -> quarterly | +0.104 | 128 | independent | +0.104 (128) | +0.08 (128); +0.05 (128); +0.07 (128) |
| R111 | W115 | monthly -> quarterly | +0.448 | 101 | bound | +0.448 (101) | +0.35 (101); +0.37 (102); +0.51 (100) |
| R111 | W38 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R111 | W39 | monthly -> annual | +0.007 | 187 | independent | +0.007 (187) | +0.02 (179); -0.02 (179); -0.05 (195) |
| R111 | W57 | monthly -> annual | -0.058 | 125 | independent (a sensitivity binds) | -0.058 (125) | -0.00 (121); -0.26 (126); -0.03 (124) |
| R111 | W41n | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R111 | R106b | monthly -> annual | +0.461 | 18 | independent | +0.461 (18) | +0.26 (14); +0.48 (14); +0.10 (21) |
| R111 | R106 | monthly -> annual | -0.014 | 227 | independent | -0.014 (227) | -0.01 (218); +0.07 (218); -0.16 (236) |
| R111 | R53 | monthly -> annual | +0.070 | 236 | independent | +0.070 (236) | +0.11 (227); +0.06 (227); +0.04 (245) |
| R111 | W64 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R111 | R64 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R111 | W125 | monthly -> annual | +0.159 | 170 | independent | +0.159 (170) | +0.07 (163); +0.09 (163); +0.18 (177) |
| R117 | W56 | monthly -> quarterly | - | 0 | independent | - | - (0); - (0); - (0) |
| R117 | W59 | monthly -> quarterly | - | 0 | independent | - | - (0); - (0); - (0) |
| R117 | W115 | monthly -> quarterly | - | 0 | independent | - | - (0); - (0); - (0) |
| R117 | W38 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R117 | W39 | monthly -> annual | +0.185 | 34 | independent (a sensitivity binds) | +0.185 (34) | +0.33 (33); +0.21 (33); +0.11 (35) |
| R117 | W57 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R117 | W41n | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R117 | R106b | monthly -> annual | -0.241 | 13 | independent | -0.241 (13) | -0.22 (12); -0.35 (12); +0.06 (14) |
| R117 | R106 | monthly -> annual | +0.233 | 35 | bound | +0.233 (35) | +0.28 (34); +0.22 (34); +0.06 (36) |
| R117 | R53 | monthly -> annual | -0.062 | 36 | independent | -0.062 (36) | -0.07 (35); -0.02 (35); -0.02 (37) |
| R117 | W64 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R117 | R64 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R117 | W125 | monthly -> annual | -0.086 | 36 | independent (a sensitivity binds) | -0.086 (36) | +0.08 (35); +0.06 (35); -0.22 (37) |
| W121 | W56 | monthly -> quarterly | +0.219 | 143 | bound | +0.219 (143) | +0.22 (144); +0.21 (144); +0.23 (142) |
| W121 | W59 | monthly -> quarterly | -0.042 | 178 | independent | -0.042 (178) | -0.01 (179); -0.04 (179); -0.01 (177) |
| W121 | W115 | monthly -> quarterly | +0.067 | 90 | independent | +0.067 (90) | +0.06 (91); +0.06 (91); +0.16 (89) |
| W121 | W38 | monthly -> annual | -0.068 | 448 | independent | -0.068 (448) | -0.10 (447); -0.10 (437); -0.05 (463) |
| W121 | W39 | monthly -> annual | -0.075 | 1458 | independent | -0.075 (1458) | -0.08 (1459); -0.08 (1445); -0.05 (1472) |
| W121 | W57 | monthly -> annual | +0.021 | 389 | independent | +0.021 (389) | +0.01 (401); +0.01 (400); +0.03 (378) |
| W121 | W41n | monthly -> annual | -0.096 | 674 | independent | -0.096 (674) | -0.09 (676); -0.09 (662); -0.06 (674) |
| W121 | R106b | monthly -> annual | -0.003 | 385 | independent | -0.003 (385) | -0.01 (386); -0.04 (384); +0.01 (386) |
| W121 | R106 | monthly -> annual | -0.040 | 1436 | independent | -0.040 (1436) | -0.04 (1435); -0.04 (1425); -0.05 (1449) |
| W121 | R53 | monthly -> annual | -0.049 | 1066 | independent | -0.049 (1066) | -0.03 (1066); -0.05 (1062); -0.07 (1054) |
| W121 | W64 | monthly -> annual | +0.000 | 602 | independent | +0.000 (602) | -0.00 (603); +0.05 (596); -0.02 (607) |
| W121 | R64 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| W121 | W125 | monthly -> annual | +0.001 | 1178 | independent | +0.001 (1178) | +0.01 (1181); +0.01 (1172); -0.01 (1171) |
| R114 | W56 | monthly -> quarterly | - | 0 | independent | - | - (0); - (0); - (0) |
| R114 | W59 | monthly -> quarterly | - | 0 | independent | - | - (0); - (0); - (0) |
| R114 | W115 | monthly -> quarterly | - | 0 | independent | - | - (0); - (0); - (0) |
| R114 | W38 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R114 | W39 | monthly -> annual | +0.377 | 34 | bound | +0.377 (34) | +0.52 (34); +0.45 (33); +0.32 (35) |
| R114 | W57 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R114 | W41n | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R114 | R106b | monthly -> annual | -0.225 | 13 | independent | - | -0.29 (13); -0.50 (12); +0.14 (14) |
| R114 | R106 | monthly -> annual | -0.015 | 35 | independent | - | -0.09 (35); -0.18 (34); +0.12 (36) |
| R114 | R53 | monthly -> annual | -0.285 | 36 | bound | -0.285 (36) | -0.30 (36); -0.26 (35); -0.23 (37) |
| R114 | W64 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R114 | R64 | monthly -> annual | - | 0 | independent | - | - (0); - (0); - (0) |
| R114 | W125 | monthly -> annual | -0.011 | 36 | independent (a sensitivity binds) | - | +0.15 (36); +0.30 (35); -0.27 (37) |
| W125 | W41 | monthly -> annual | +0.035 | 1193 | independent | +0.035 (1193) | +0.05 (1192); +0.06 (1186); +0.01 (1186) |

Every recomputed pair equals its recorded value (tally-7, tally-9, tally-r114) to the shown digits.
