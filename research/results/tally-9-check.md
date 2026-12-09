# tally-9: W125 adapter check and check E (before any rate)

| Gate | rows (record) | DK lags | controls | record t | gate's own fit t (its fitter) | adapter t (same orientation) | gap to own fit | shifted calendars: max gap (rows equal) | side check: adapter t on the fitter's side, expected | reproduces |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| W125 | 1,585 (1585) | 2 | 3 | -1.31 | -1.305117 | -1.305117 | 3.6e-14 | 7.7e-14 (yes; 40 shifts) | -1.305, -1.31 (yes) | **yes** |

## Check E (abs(rho) >= 0.20 on >= 30 cells binds); sensitivities: last month only, aggregate moved +1 / -1 period (shown, do not decide)

| Gate | with | kind | rho | cells | combination | sensitivities rho (cells) |
|---|---|---|---:|---:|---|---|
| W125 | W38 | same calendar (annual) | +0.193 | 724 | independent | - |
| W125 | W39 | same calendar (annual) | -0.012 | 1712 | independent | - |
| W125 | W41n | same calendar (annual) | +0.021 | 327 | independent | - |
| W125 | R53 | same calendar (annual) | +0.230 | 1092 | bound | - |
| W125 | W64 | same calendar (annual) | +0.160 | 916 | independent | - |
| W125 | R64 | same calendar (annual) | - | 0 | independent | - |
| W125 | R106b | same calendar (annual) | -0.066 | 427 | independent | - |
| W125 | R106 | same calendar (annual) | -0.125 | 1562 | independent | - |
| R111 | W53 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R111 | W54 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R111 | W55 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R111 | W56 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R111 | W59 | monthly -> quarterly | +0.104 | 128 | independent | +0.08 (128); +0.05 (128); +0.07 (128) |
| R111 | W115 | monthly -> quarterly | +0.448 | 101 | bound | +0.35 (101); +0.37 (102); +0.51 (100) |
| R111 | W38 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R111 | W39 | monthly -> annual | +0.007 | 187 | independent | +0.02 (179); -0.02 (179); -0.05 (195) |
| R111 | W57 | monthly -> annual | -0.058 | 125 | independent (a sensitivity binds) | -0.00 (121); -0.26 (126); -0.03 (124) |
| R111 | W41n | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R111 | W50 | monthly -> annual | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R111 | R106b | monthly -> annual | +0.461 | 18 | independent | +0.26 (14); +0.48 (14); +0.10 (21) |
| R111 | R106 | monthly -> annual | -0.014 | 227 | independent | -0.01 (218); +0.07 (218); -0.16 (236) |
| R111 | R53 | monthly -> annual | +0.070 | 236 | independent | +0.11 (227); +0.06 (227); +0.04 (245) |
| R111 | W64 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R111 | R64 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R111 | W125 | monthly -> annual | +0.159 | 170 | independent | +0.07 (163); +0.09 (163); +0.18 (177) |
| R117 | W53 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R117 | W54 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R117 | W55 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R117 | W56 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R117 | W59 | monthly -> quarterly | - | 0 | independent | - (0); - (0); - (0) |
| R117 | W115 | monthly -> quarterly | - | 0 | independent | - (0); - (0); - (0) |
| R117 | W38 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R117 | W39 | monthly -> annual | +0.185 | 34 | independent (a sensitivity binds) | +0.33 (33); +0.21 (33); +0.11 (35) |
| R117 | W57 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R117 | W41n | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R117 | W50 | monthly -> annual | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| R117 | R106b | monthly -> annual | -0.241 | 13 | independent | -0.22 (12); -0.35 (12); +0.06 (14) |
| R117 | R106 | monthly -> annual | +0.233 | 35 | bound | +0.28 (34); +0.22 (34); +0.06 (36) |
| R117 | R53 | monthly -> annual | -0.062 | 36 | independent | -0.07 (35); -0.02 (35); -0.02 (37) |
| R117 | W64 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R117 | R64 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R117 | W125 | monthly -> annual | -0.086 | 36 | independent (a sensitivity binds) | +0.08 (35); +0.06 (35); -0.22 (37) |
| W121 | W53 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| W121 | W54 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| W121 | W55 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| W121 | W56 | monthly -> quarterly | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | bound (stays: conservative default) | withdrawn (P8-origin, p8-exit-1) |
| W121 | W59 | monthly -> quarterly | -0.042 | 178 | independent | -0.01 (179); -0.04 (179); -0.01 (177) |
| W121 | W115 | monthly -> quarterly | +0.067 | 90 | independent | +0.06 (91); +0.06 (91); +0.16 (89) |
| W121 | W38 | monthly -> annual | -0.068 | 448 | independent | -0.10 (447); -0.10 (437); -0.05 (463) |
| W121 | W39 | monthly -> annual | -0.075 | 1458 | independent | -0.08 (1459); -0.08 (1445); -0.05 (1472) |
| W121 | W57 | monthly -> annual | +0.021 | 389 | independent | +0.01 (401); +0.01 (400); +0.03 (378) |
| W121 | W41n | monthly -> annual | -0.096 | 674 | independent | -0.09 (676); -0.09 (662); -0.06 (674) |
| W121 | W50 | monthly -> annual | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | independent as used in the readings (its basis is withdrawn) | withdrawn (P8-origin, p8-exit-1) |
| W121 | R106b | monthly -> annual | -0.003 | 385 | independent | -0.01 (386); -0.04 (384); +0.01 (386) |
| W121 | R106 | monthly -> annual | -0.040 | 1436 | independent | -0.04 (1435); -0.04 (1425); -0.05 (1449) |
| W121 | R53 | monthly -> annual | -0.049 | 1066 | independent | -0.03 (1066); -0.05 (1062); -0.07 (1054) |
| W121 | W64 | monthly -> annual | +0.000 | 602 | independent | -0.00 (603); +0.05 (596); -0.02 (607) |
| W121 | R64 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| W121 | W125 | monthly -> annual | +0.001 | 1178 | independent | +0.01 (1181); +0.01 (1172); -0.01 (1171) |
| W125 | W41 | monthly -> annual | +0.035 | 1193 | independent | +0.05 (1192); +0.06 (1186); +0.01 (1186) |

