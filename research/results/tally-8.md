# tally-8: results, 2026-12-09 03:28 UTC

Card `research/cards/tally-8.md`; checks `results/tally-8-check.md`. Post hoc, descriptive. New gates entering: R106, R111, R117, W121 (rule (d), 1,000 PS draws each, SEED 3628); dropped at the check: R114. Every other gate on its stored draws (tally-6's corrected side; tally-7's W115 and R106b). Check E: R106 bound with W39, W64, R106b (enters as min(product of those present, q_R106); with the whole reading in J3, where W39 is inside the joint JST cluster); R111 bound with R117 (min); W121 independent.

## The new gates: rule (d) power, %

| Gate | rows | Y | mean t at r 0 | r 0% | r 0.5% | r 1% | r 2% | r 4% | r50 | single-gate r95 | IR at r 1% | A0 gaps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R106 | 1,095 | 88.0 | +0.01 | 2.4 | 25.1 | 45.0 | 76.0 | 95.5 | 1.14% | 3.92% | 0.244 | 0e+00 / 0e+00 |
| R111 | 5,791 | 35.7 | -0.02 | 2.9 | 59.1 | 84.6 | 98.5 | 100.0 | 0.40% | 1.64% | 0.755 | 0e+00 / 0e+00 |
| R117 | 2,873 | 19.0 | -0.05 | 2.9 | 11.6 | 18.1 | 29.7 | 49.5 | > 4% | > 4% | 0.400 | 0e+00 / 0e+00 |
| W121 | 9,225 | 47.0 | -0.04 | 2.0 | 57.3 | 85.7 | 98.8 | 100.0 | 0.42% | 1.52% | 0.555 | 0e+00 / 0e+00 |

mean t at r 0 on the fitter's side (negative = the predicted side).

## Readings: tally-7 (current) / this lane without the new gates (baseline) / with them

Baseline check (this lane's code without the new gates against tally-7's values): largest gap 0; IR curves against tally-7's code 0.0e+00: **passes**. Change = new / baseline - 1; **bold** = more than 10%.

| Family / record | Reading | tally-7 | baseline | **with R106, R111, R117, W121** | change |
|---|---|---:|---:|---:|---:|
| tally-3 equity, common r | main (tally-2 J main x three new, independent) / r95 | 0.18% | 0.18% | **0.14%** | **-22.2%** |
| tally-3 equity, common r | main (tally-2 J main x three new, independent) / r90 | 0.13% | 0.13% | **0.09%** | **-30.8%** |
| tally-3 equity, common r | post hoc: without W41 (tally-2 J main x W41n x W50) / r95 | 0.61% | 0.61% | **0.35%** | **-42.6%** |
| tally-3 equity, common r | post hoc: without W41 (tally-2 J main x W41n x W50) / r90 | 0.45% | 0.45% | **0.26%** | **-42.2%** |
| tally-3 equity, common r | post hoc: without W41, calibrated / r95 | 0.64% | 0.64% | **0.36%** | **-43.8%** |
| tally-3 equity, common r | post hoc: without W41, calibrated / r90 | 0.49% | 0.49% | **0.27%** | **-44.9%** |
| tally-3 equity, common r | post hoc: without W41, E-S2 bounds / r95 | 1.10% | 1.10% | **0.64%** | **-41.8%** |
| tally-3 equity, common r | post hoc: without W41, E-S2 bounds / r90 | 0.81% | 0.81% | **0.48%** | **-40.7%** |
| tally-3 equity, common r | post hoc: without W41 (tally-2 J main x W41n x W50), new gates without R111 (post hoc) / r95 | - | 0.61% | **0.43%** | **-29.5%** |
| tally-3 equity, common r | post hoc: without W41 (tally-2 J main x W41n x W50), new gates without R111 (post hoc) / r90 | - | 0.45% | **0.32%** | **-28.9%** |
| tally-joint-1 J3 (tally-2's eight), common r | main x R106b x one-year new / r95 | 0.79% | 0.79% | **0.51%** | **-35.4%** |
| tally-joint-1 J3 (tally-2's eight), common r | main x R106b x one-year new / r90 | 0.60% | 0.60% | **0.38%** | **-36.7%** |
| tally-joint-1 J3 (tally-2's eight), common r | S1: W57 bounded with the five x R106b x one-year new / r95 | 0.93% | 0.93% | **0.57%** | **-38.7%** |
| tally-joint-1 J3 (tally-2's eight), common r | S1: W57 bounded with the five x R106b x one-year new / r90 | 0.71% | 0.71% | **0.43%** | **-39.4%** |
| tally-2 (eight), common r | main, calibrated x R106b x one-year new / r95 | 0.82% | 0.82% | **0.52%** | **-36.6%** |
| tally-2 (eight), common r | main, calibrated x R106b x one-year new / r90 | 0.60% | 0.60% | **0.38%** | **-36.7%** |
| tally-4 / tally-5 equity, IR | equity main (eleven) / IR95 | 0.256 | 0.256 | **0.223** | **-12.9%** |
| tally-4 / tally-5 equity, IR | equity main (eleven) / IR90 | 0.215 | 0.215 | **0.182** | **-15.3%** |
| tally-4 / tally-5 equity, IR | equity without W41 (ten) / IR95 | 0.281 | 0.281 | **0.246** | **-12.5%** |
| tally-4 / tally-5 equity, IR | equity without W41 (ten) / IR90 | 0.242 | 0.242 | **0.204** | **-15.7%** |
| tally-4 / tally-5 equity, IR | equity with additions / IR95 | 0.220 | 0.220 | **0.193** | **-12.3%** |
| tally-4 / tally-5 equity, IR | equity with additions / IR90 | 0.181 | 0.181 | **0.155** | **-14.4%** |
| tally-4 / tally-5 equity, IR | equity with additions, E-S2 / IR95 | 0.351 | 0.351 | **0.320** | -8.8% |
| tally-4 / tally-5 equity, IR | equity with additions, E-S2 / IR90 | 0.311 | 0.311 | **0.281** | -9.6% |
| tally-4 / tally-5 equity, IR | equity with additions, without W41 / IR95 | 0.241 | 0.241 | **0.211** | **-12.4%** |
| tally-4 / tally-5 equity, IR | equity with additions, without W41 / IR90 | 0.202 | 0.202 | **0.173** | **-14.4%** |
| bond (no new gate) | bond J2 six, IR95 | 0.401 | 0.401 | **0.401** | +0.0% |
| bond (no new gate) | bond with W74, IR95 | 0.380 | 0.380 | **0.380** | +0.0% |
| bond (no new gate) | bond J2 joint r95 (headline) | 1.73% | 1.73% | **1.73%** | +0.0% |
| bond (no new gate) | bond J2 joint r90 | 1.37% | 1.37% | **1.37%** | +0.0% |

Monte Carlo error (2,000 resamples of the new gates' draws, every other gate fixed; 5% / median / 95%): common r without W41 0.34% / 0.35% / 0.35%; J3 main x one-year 0.50% / 0.51% / 0.53%; IR with additions 0.192 / 0.193 / 0.195; IR eleven 0.221 / 0.223 / 0.225.

## Leave one out (25% line), IR95 with the new gates

- equity main (eleven) + tally-7's two + the new (IR95 0.223): W53 0.228 (+2%); W54 0.227 (+2%); W55 0.228 (+2%); W56 0.226 (+1%); W59 0.232 (+4%); W38 0.232 (+4%); W39 0.236 (+6%); W57 0.237 (+6%); W41 0.246 (+10%); W41n 0.230 (+3%); W50 0.230 (+3%); W115 0.223 (+0%); R106b 0.231 (+4%); R106 0.223 (+0%); R111 0.231 (+4%); R117 0.223 (+0%); W121 0.242 (+9%). **Carried by: no single gate.**
- equity with additions + tally-7's two + the new (IR95 0.193): W53 0.198 (+3%); W54 0.197 (+2%); W55 0.197 (+2%); W56 0.196 (+2%); W59 0.201 (+4%); W38 0.200 (+4%); W39 0.211 (+9%); W57 0.203 (+5%); W41 0.211 (+9%); W41n 0.199 (+3%); W50 0.199 (+3%); R53 0.211 (+9%); W64 0.201 (+4%); R64 0.196 (+2%); W115 0.193 (+0%); R106b 0.199 (+3%); R106 0.193 (+0%); R111 0.200 (+4%); R117 0.193 (+0%); W121 0.208 (+8%). **Carried by: no single gate.**

## Family assignment (card)

| Gate | family | reason | state |
|---|---|---|---|
| R106 | equity | JST 15-country panel, one-year excess return; fail | enters |
| R111 | equity | 19-country panel, next-month excess return; fail | enters |
| R114 | equity | 16-country panel, 12-month return; fail (W114 dead) | dropped at the check (card's rank-side rule) |
| R117 | equity | 16-country panel, 12-month return; fail (W117 dead) | enters |
| W121 | equity | 18-country panel, 12-month return, country and month effects; fail | enters |
| W99 | none | single market (US), monthly | outside every reading |
| W100 | none | single market (US), monthly | outside every reading |
| W101 | none | single market (US), monthly | outside every reading |
| W102 | none | single market (US), monthly | outside every reading |
| W103 | none | single market (US), monthly | outside every reading |
| W104 | none | single market (US), monthly | outside every reading |
| W106 | none | single market (US), monthly | outside every reading |
| W107 | none | single market (US), monthly | outside every reading |
| W108 | none | single market (US), monthly | outside every reading |
| W111 | none | single market (US), monthly | outside every reading |
| W105 | none | single market (US), FOMC events | outside every reading |
| W109 | none | single market (US), FOMC events | outside every reading |
| W110 | none | single market (US), FOMC events | outside every reading |
| R99 | none | single market (Canada) | outside every reading |
| W114 | dropped | kill-only pass, killed by R114: out of the pass sensitivity | outside every reading |
| W117 | dropped | kill-only pass, killed by R117: out of the pass sensitivity | outside every reading |
| W112 | none | single market (US) | outside every reading |
| W113 | none | single market (US) | outside every reading |
| W116 | none | single market (US) | outside every reading |
| W118 | none | 17-market panel, but a variance outcome (not a return) | outside every reading |
| W119 | none | single market (US) | pending (not merged): no headline |
| W120 | none | single market (US), event days | outside every reading |
| W122 | none | single market (Japan) | outside every reading |
| W123 | none | single market (US), daily; kill-only pass, killed by R123 (#504) | outside every reading |
| R123 | none | single market (US), daily; replication of W123, fails (#504) | outside every reading |
| W124 | none | single market (US), event days | outside every reading |
