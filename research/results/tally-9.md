# tally-9: results, 2026-12-09 04:32 UTC

Card `research/cards/tally-9.md`; checks `results/tally-9-check.md`. Post hoc, descriptive. W125 enters the equity family (one-year outcome, joins J3); 1,000 PS draws, SEED 3628, gate index 27. Every other gate on its stored draws.

Bindings: tally-8 [('R106', 'W39'), ('R106', 'W64'), ('R106', 'R106b'), ('R111', 'R117')]; W125 same calendar [('W125', 'R53')]; cross-calendar [('R111', 'W115'), ('R117', 'R106'), ('W121', 'W56')].

## W125: rule (d) power, %

| rows | Y | mean t at r 0 | r 0 | r 0.5% | r 1% | r 2% | r 4% | r50 | single-gate r95 | IR at r 1% | A0 gaps |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1,585 | 125 | -0.01 | 4.0 | 48.7 | 76.5 | 95.7 | 99.9 | 0.52% | 1.94% | 0.348 | 0e+00 / 0e+00 |

## Horizon map (card Part B): r_A = s S^2 / (s Q + m VR)

| Gate | outcome window H (periods) | m | rho_w at b = 1, 2, 3 windows | S | Q | VR | r_A / r at r 1% | r50 (r) | r_A50 | surrogate S / Q (draws) | period steps |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---|
| R111 | 1 | 12 | +0.61, +0.53, +0.49 | 5.35 | 71.21 | 1.07 | 2.13 | 0.40% | 0.88% | 5.25 / 71.24 (50) | [1] |
| W115 | 1 | 4 | +0.65, +0.51, +0.44 | 2.59 | 10.77 | 1.12 | 1.48 | 3.45% | > 4% | 2.77 / 11.70 (50) | [1] |
| W41 | 6 | 2 | +0.01 | 1.01 | 2.03 | 1.04 | 0.50 | 0.07% | 0.04% | 1.00 / 2.00 (50) | [1] |

Every other gate in the equity readings has a one-year return outcome (identity).

## Change table

Baseline (this lane's code, no W125, tally-8's bindings, identity map) against tally-8: largest gap 0; IR curves against tally-8's code 3.3e-16: **passes**. Change = horizon-matched (common r) or + W125, cross-calendar E (IR, J3) against tally-8; **bold** = more than 10%.

| Family | Reading | tally-8 | baseline | + W125 | + W125, cross-cal E | **horizon-matched** | change | HM, tally-8's set and E (post hoc) | HM + W125, tally-8's E (post hoc) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| equity common r | main / r95 | 0.14% | 0.14% | 0.13% | 0.17% | **0.10%** | **-28.6%** | 0.09% | 0.08% |
| equity common r | main / r90 | 0.09% | 0.09% | 0.08% | 0.12% | **0.07%** | **-22.2%** | 0.07% | 0.06% |
| equity common r | without W41 / r95 | 0.35% | 0.35% | 0.30% | 0.47% | **0.47%** | **+34.3%** | 0.39% | 0.33% |
| equity common r | without W41 / r90 | 0.26% | 0.26% | 0.21% | 0.35% | **0.35%** | **+34.6%** | 0.28% | 0.23% |
| equity common r | without W41, calibrated / r95 | 0.36% | 0.36% | 0.31% | 0.50% | **0.50%** | **+38.9%** | 0.40% | 0.33% |
| equity common r | without W41, calibrated / r90 | 0.27% | 0.27% | 0.22% | 0.36% | **0.36%** | **+33.3%** | 0.29% | 0.24% |
| equity common r | without W41, E-S2 / r95 | 0.64% | 0.64% | 0.57% | 1.52% | **1.52%** | **+137.5%** | 0.65% | 0.58% |
| equity common r | without W41, E-S2 / r90 | 0.48% | 0.48% | 0.43% | 1.20% | **1.20%** | **+150.0%** | 0.49% | 0.44% |
| equity common r | without W41, new gates without R111 (post hoc) / r95 | 0.43% | 0.43% | 0.35% | 0.47% | **0.47%** | +9.3% | 0.43% | 0.35% |
| equity common r | without W41, new gates without R111 (post hoc) / r90 | 0.32% | 0.32% | 0.27% | 0.35% | **0.35%** | +9.4% | 0.32% | 0.27% |
| J3 / tally-2 eight | J3 main / r95 | 0.51% | 0.51% | 0.41% | 0.58% | **0.58%** | **+13.7%** | 0.51% | 0.41% |
| J3 / tally-2 eight | J3 main / r90 | 0.38% | 0.38% | 0.30% | 0.43% | **0.43%** | **+13.2%** | 0.38% | 0.30% |
| J3 / tally-2 eight | J3 S1 / r95 | 0.57% | 0.57% | 0.45% | 0.65% | **0.65%** | **+14.0%** | 0.57% | 0.45% |
| J3 / tally-2 eight | J3 S1 / r90 | 0.43% | 0.43% | 0.33% | 0.49% | **0.49%** | **+14.0%** | 0.43% | 0.33% |
| J3 / tally-2 eight | tally-2 calibrated eight / r95 | 0.52% | 0.52% | 0.41% | 0.58% | **0.58%** | **+11.5%** | 0.52% | 0.41% |
| J3 / tally-2 eight | tally-2 calibrated eight / r90 | 0.38% | 0.38% | 0.31% | 0.43% | **0.43%** | **+13.2%** | 0.38% | 0.31% |
| equity IR | equity main (eleven) / IR95 | 0.223 | 0.223 | 0.199 | 0.224 | **0.224** | +0.4% | 0.223 | 0.199 |
| equity IR | equity main (eleven) / IR90 | 0.182 | 0.182 | 0.161 | 0.188 | **0.188** | +3.3% | 0.182 | 0.161 |
| equity IR | equity without W41 (ten) / IR95 | 0.246 | 0.246 | 0.216 | 0.244 | **0.244** | -0.8% | 0.246 | 0.216 |
| equity IR | equity without W41 (ten) / IR90 | 0.204 | 0.204 | 0.180 | 0.208 | **0.208** | +2.0% | 0.204 | 0.180 |
| equity IR | equity with additions / IR95 | 0.193 | 0.193 | 0.189 | 0.213 | **0.213** | **+10.4%** | 0.193 | 0.189 |
| equity IR | equity with additions / IR90 | 0.155 | 0.155 | 0.151 | 0.178 | **0.178** | **+14.8%** | 0.155 | 0.151 |
| equity IR | equity with additions, without W41 / IR95 | 0.211 | 0.211 | 0.206 | 0.232 | **0.232** | +10.0% | 0.211 | 0.206 |
| equity IR | equity with additions, without W41 / IR90 | 0.173 | 0.173 | 0.169 | 0.196 | **0.196** | **+13.3%** | 0.173 | 0.169 |
| equity IR | equity with additions, E-S2 / IR95 | 0.320 | 0.320 | 0.320 | 0.474 | **0.474** | **+48.1%** | 0.320 | 0.320 |
| equity IR | equity with additions, E-S2 / IR90 | 0.281 | 0.281 | 0.281 | 0.408 | **0.408** | **+45.2%** | 0.281 | 0.281 |
| bond (no new gate) | bond J2 six, IR95 | 0.401 | 0.401 | 0.401 | 0.401 | **0.401** | +0.0% | 0.401 | 0.401 |
| bond (no new gate) | bond with W74, IR95 | 0.380 | 0.380 | 0.380 | 0.380 | **0.380** | +0.0% | 0.380 | 0.380 |
| bond (no new gate) | bond J2 joint r95 (headline) | 1.73% | 1.73% | 1.73% | 1.73% | **1.73%** | +0.0% | 1.73% | 1.73% |
| bond (no new gate) | bond J2 joint r90 | 1.37% | 1.37% | 1.37% | 1.37% | **1.37%** | +0.0% | 1.37% | 1.37% |

IR readings need no horizon map (they are per year already): the last column repeats + W125, cross-calendar E. J3 / tally-2's eight hold only one-year gates.

Horizon-matched r95 sensitivities: VR1: main 0.10%, without W41 0.47%, without W41, calibrated 0.50%, without W41, E-S2 1.52%; surrogate: main 0.09%, without W41 0.47%, without W41, calibrated 0.50%, without W41, E-S2 1.52%.

Monte Carlo error (2,000 resamples of R106, R111, R117, W121, W125; 5% / median / 95%): HM common r without W41 0.46% / 0.47% / 0.48%; common r without W41 0.46% / 0.47% / 0.48%; J3 main 0.57% / 0.58% / 0.59%; IR with additions 0.212 / 0.213 / 0.215; IR eleven 0.222 / 0.224 / 0.226.

## Leave one out (25% line)

- HM common r without W41 (0.47%): F5 0.61% (+30%); W115 0.47% (+0%); W38 0.50% (+6%); W39 0.51% (+9%); W57 0.52% (+11%); W41n 0.50% (+6%); W50 0.52% (+11%); R106b 0.49% (+4%); R106 0.47% (+0%); R111 0.47% (+0%); R117 0.47% (+0%); W121 0.47% (+0%); W125 0.61% (+30%). **Carried by: F5, W125.**
- equity main (eleven) (0.224): W53 0.229 (+2%); W54 0.228 (+2%); W55 0.229 (+2%); W56 0.226 (+1%); W59 0.232 (+4%); W38 0.232 (+4%); W39 0.235 (+5%); W57 0.237 (+6%); W41 0.244 (+9%); W41n 0.230 (+3%); W50 0.230 (+3%); W115 0.224 (+0%); R106b 0.231 (+3%); R106 0.224 (+0%); R111 0.224 (+0%); R117 0.224 (+0%); W121 0.224 (+0%); W125 0.256 (+14%). **Carried by: no single gate.**
- equity with additions (0.213): W53 0.218 (+2%); W54 0.217 (+2%); W55 0.218 (+2%); W56 0.216 (+1%); W59 0.221 (+4%); W38 0.220 (+3%); W39 0.232 (+9%); W57 0.225 (+6%); W41 0.232 (+9%); W41n 0.219 (+3%); W50 0.219 (+3%); R53 0.213 (+0%); W64 0.221 (+4%); R64 0.216 (+1%); W115 0.213 (+0%); R106b 0.220 (+3%); R106 0.213 (+0%); R111 0.213 (+0%); R117 0.213 (+0%); W121 0.213 (+0%); W125 0.220 (+3%). **Carried by: no single gate.**
