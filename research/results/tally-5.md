# tally-5: results, 2026-12-07 20:51 UTC

Post hoc, descriptive (card `cards/tally-5.md`). IR = delta / sqrt(years) of each gate's implied position; delta re-weighted per draw by sqrt(V_gate / V_alt) (A1 Bartlett lags 2L + 1; A2 non-overlapping annual blocks; A3 non-overlapping blocks of whole years covering L + 1 periods). Rule (d) (W74) / (d') (R53, W64, R64) pass booleans per draw.

## Check A0 and check T

Check A0 (regenerated draws, own-lag V, reproduce every cached t at r 0 and r 1%): largest gap 0.0e+00 over 21 gates: **passes**.

Check T (this lane's tally code on tally-4's map reproduces tally-4's IR95s): equity main 0.262 vs 0.262; E-S1 0.326 vs 0.326; E-S2 0.355 vs 0.355; without W41 0.288 vs 0.288; bond J2 0.393 vs 0.393; bond independent 0.419 vs 0.419: **passes**.

## A: the map per gate

| Gate | L | blocks A2 / A3 | V ratio A1 / A2 / A3 (median) | IR at r 1%: T4 | A1 | A2 | A3 | single-gate IR95: T4 | A1 | A2 | A3 |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| W53 | 6 | 47 / 24 | 0.98 / 0.84 / 1.19 | 0.433 | 0.444 | 0.471 | 0.404 | not reached | not reached | not reached | not reached |
| W54 | 6 | 47 / 24 | 1.00 / 0.86 / 1.20 | 0.414 | 0.419 | 0.445 | 0.382 | not reached | not reached | not reached | not reached |
| W55 | 6 | 47 / 24 | 1.00 / 0.89 / 1.24 | 0.398 | 0.405 | 0.420 | 0.361 | not reached | not reached | not reached | not reached |
| W56 | 6 | 40 / 20 | 0.96 / 0.94 / 1.01 | 0.506 | 0.526 | 0.520 | 0.509 | not reached | not reached | not reached | not reached |
| W59 | 6 | 47 / 24 | 1.00 / 0.92 / 1.07 | 0.509 | 0.516 | 0.527 | 0.496 | 0.872 | 0.885 | 0.904 | 0.850 |
| W38 | 2 | 44 / 15 | 0.92 / 1.01 / 0.95 | 0.336 | 0.360 | 0.327 | 0.352 | not reached | not reached | not reached | not reached |
| W39 | 2 | 96 / 32 | 0.94 / 1.11 / 1.06 | 0.261 | 0.276 | 0.247 | 0.255 | 0.483 | 0.510 | 0.458 | 0.472 |
| W57 | 1 | 47 / 24 | 1.02 / 0.94 / 1.07 | 0.339 | 0.342 | 0.344 | 0.330 | not reached | not reached | not reached | not reached |
| W41 | 6 | 47 / 47 | 0.98 / 0.98 / 0.98 | 1.397 | 1.419 | 1.428 | 1.428 | 0.671 | 0.682 | 0.686 | 0.686 |
| W41n | 2 | 38 / 13 | 0.90 / 1.07 / 1.01 | 0.362 | 0.392 | 0.343 | 0.371 | not reached | not reached | not reached | not reached |
| W50 | 1 | 28 / 14 | 0.92 / 1.10 / 0.98 | 0.500 | 0.535 | 0.470 | 0.514 | not reached | not reached | not reached | not reached |
| W63 | 18 | 34 / 17 | 0.98 / 0.91 / 1.05 | 0.376 | 0.387 | 0.392 | 0.375 | not reached | not reached | not reached | not reached |
| W66 | 18 | 34 / 17 | 1.12 / 0.84 / 1.12 | 0.306 | 0.294 | 0.330 | 0.293 | not reached | not reached | not reached | not reached |
| W70 | 18 | 34 / 17 | 1.06 / 0.83 / 1.09 | 0.308 | 0.303 | 0.334 | 0.300 | not reached | not reached | not reached | not reached |
| W76 | 18 | 34 / 17 | 1.05 / 0.91 / 1.03 | 0.256 | 0.256 | 0.267 | 0.260 | not reached | not reached | not reached | not reached |
| R76 | 18 | 34 / 17 | 1.00 / 0.95 / 1.07 | 0.274 | 0.278 | 0.279 | 0.271 | not reached | not reached | not reached | not reached |
| W78 | 18 | 29 / 15 | 1.08 / 0.91 / 1.10 | 0.282 | 0.278 | 0.292 | 0.273 | not reached | not reached | not reached | not reached |
| R53 | 2 | 98 / 33 | 0.90 / 1.11 / 0.97 | 0.247 | 0.266 | 0.232 | 0.256 | not reached | not reached | not reached | not reached |
| W64 | 2 | 94 / 32 | 0.93 / 1.01 / 1.00 | 0.337 | 0.354 | 0.331 | 0.338 | not reached | not reached | not reached | not reached |
| R64 | 2 | 22 / 8 (few) | 0.82 / 1.17 / 0.88 | 0.250 | 0.284 | 0.228 | 0.276 | not reached | not reached | not reached | not reached |
| W74 | 18 | 35 / 18 | 1.32 / 0.72 / 1.17 | 0.204 | 0.181 | 0.239 | 0.191 | not reached | not reached | not reached | not reached |

Blocks are counted over each gate's DK period span (empty blocks add 0).

## Tallies on each map (IR95; IR90 in brackets)

| Reading | tally-4 (own lags L) | A1 Bartlett 2L + 1 | A2 annual blocks | A3 blocks covering L + 1 |
|---|---:|---:|---:|---:|
| equity main (eleven) | 0.262 (0.220) | 0.271 (0.228) | 0.258 (0.217) | 0.257 (0.216) |
| equity E-S1 (eleven) | 0.326 (0.287) | 0.337 (0.297) | 0.322 (0.285) | 0.315 (0.277) |
| equity E-S2 (eleven) | 0.355 (0.317) | 0.370 (0.329) | 0.346 (0.311) | 0.343 (0.305) |
| equity without W41 (ten) | 0.288 (0.249) | 0.299 (0.259) | 0.282 (0.244) | 0.281 (0.243) |
| equity with additions | 0.223 (0.184) | 0.234 (0.193) | 0.219 (0.180) | 0.222 (0.184) |
| equity with additions, E-S2 | 0.351 (0.311) | 0.366 (0.324) | 0.342 (0.306) | 0.339 (0.301) |
| equity with additions, without W41 | 0.245 (0.206) | 0.258 (0.216) | 0.239 (0.200) | 0.243 (0.204) |
| bond J2 six | 0.393 (0.350) | 0.390 (0.347) | 0.414 (0.370) | 0.386 (0.344) |
| bond six, independent | 0.419 (0.366) | 0.415 (0.365) | 0.441 (0.386) | 0.411 (0.360) |
| bond with W74 | 0.376 (0.336) | 0.370 (0.331) | 0.400 (0.355) | 0.368 (0.329) |

Moves against tally-4's map (equity main, bond J2): A1 +3.4% / -0.8%; A2 -1.5% / +5.3%; A3 -1.9% / -1.8%. **Card rule -> proposed headline map: tally-4 (own lags L)** (the lead decides).

## Leave one out (25% line)

- tally-4 (own lags L), equity main (eleven) (IR95 0.262): W53 0.267 (+2%); W54 0.267 (+2%); W55 0.267 (+2%); W56 0.264 (+1%); W59 0.272 (+4%); W38 0.271 (+3%); W39 0.315 (+20%); W57 0.281 (+7%); W41 0.288 (+10%); W41n 0.273 (+4%); W50 0.271 (+3%). **Carried by: no single gate.**
- tally-4 (own lags L), equity with additions (IR95 0.223): W53 0.228 (+2%); W54 0.228 (+2%); W55 0.228 (+2%); W56 0.226 (+1%); W59 0.232 (+4%); W38 0.232 (+4%); W39 0.259 (+16%); W57 0.237 (+6%); W41 0.245 (+10%); W41n 0.233 (+4%); W50 0.231 (+4%); R53 0.247 (+11%); W64 0.233 (+4%); R64 0.226 (+1%). **Carried by: no single gate.**
- tally-4 (own lags L), bond J2 six (IR95 0.393): W63 0.432 (+10%); W66 0.445 (+13%); W70 0.441 (+12%); W76 0.447 (+14%); R76 0.430 (+9%); W78 0.412 (+5%). **Carried by: no single gate.**
- tally-4 (own lags L), bond with W74 (IR95 0.376): W63 0.412 (+10%); W66 0.426 (+13%); W70 0.421 (+12%); W76 0.427 (+14%); R76 0.411 (+9%); W78 0.393 (+5%); W74 0.393 (+5%). **Carried by: no single gate.**

## B: the additions per gate

| Gate | rule | rows | Y | mean t at r 0 | power r 0 | 0.5% | **1%** | 2% | 4% | r50 | IR at r 1% | single-gate IR95 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R53 | d-prime | 415 | 80.0 | -0.00 | 2.9 | 23.5 | 38.6 | 67.5 | 93.3 | 1.37% | 0.247 | not reached |
| W64 | d-prime | 1,056 | 74.0 | -0.03 | 4.6 | 16.9 | 27.7 | 43.3 | 64.5 | 2.55% | 0.337 | not reached |
| R64 | d-prime | 175 | 22.0 | +0.02 | 2.4 | 4.8 | 6.4 | 8.7 | 14.6 | > 4% | 0.250 | not reached |
| W74 | d | 1,636 | 34.6 | +0.01 | 2.4 | 6.4 | 9.5 | 15.7 | 26.6 | > 4% | 0.204 | not reached |
