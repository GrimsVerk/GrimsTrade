# tally-7: results, 2026-12-08 22:13 UTC

Card `research/cards/tally-7.md`; checks `results/tally-7-check.md`. Post hoc, descriptive. New gates W115 (rule (d)) and R106b (rule (d'), no shift condition: upper bound), 1,000 PS draws each, SEED 3627; every other gate on its stored draws (tally-6's corrected side). W115 combined with the joint five by min(F_five, q_W115) (check E: |rho| >= 0.20 with W53 / W54 / W56); R106b independent (check E).

## The two new gates: rule (d) / (d') power, %

| Gate | rule | rows | Y | mean t at r 0 | r 0% | r 0.5% | r 1% | r 2% | r 4% | r50 | single-gate r95 | IR at r 1% | A0 gaps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| W115 | d | 243 | 35.5 | +0.05 | 2.0 | 10.1 | 15.5 | 30.3 | 57.3 | 3.45% | > 4% | 0.255 | 0e+00 / 0e+00 |
| R106b | d' | 416 | 33.0 | +0.00 | 1.9 | 12.7 | 21.0 | 38.6 | 69.0 | 2.71% | > 4% | 0.305 | 0e+00 / 0e+00 |

mean t at r 0 on the fitter's side (negative = the predicted side).

## Readings: current (tally-6) / this lane without the new gates (baseline) / with them

Baseline check (this lane's code without the new gates against the current value): largest gap 0: **passes**. Change = new / baseline - 1; **bold** = more than 10%.

| Family / record | Reading | current | baseline | **with W115, R106b** | change |
|---|---|---:|---:|---:|---:|
| tally-3 equity, common r | main (tally-2 J main x three new, independent) / r95 | 0.19% | 0.19% | **0.18%** | -5.3% |
| tally-3 equity, common r | main (tally-2 J main x three new, independent) / r90 | 0.14% | 0.14% | **0.13%** | -7.1% |
| tally-3 equity, common r | post hoc: without W41 (tally-2 J main x W41n x W50) / r95 | 0.64% | 0.64% | **0.61%** | -4.7% |
| tally-3 equity, common r | post hoc: without W41 (tally-2 J main x W41n x W50) / r90 | 0.48% | 0.48% | **0.45%** | -6.2% |
| tally-3 equity, common r | post hoc: without W41, calibrated / r95 | 0.68% | 0.68% | **0.64%** | -5.9% |
| tally-3 equity, common r | post hoc: without W41, calibrated / r90 | 0.52% | 0.52% | **0.49%** | -5.8% |
| tally-3 equity, common r | post hoc: without W41, E-S2 bounds / r95 | 1.10% | 1.10% | **1.10%** | +0.0% |
| tally-3 equity, common r | post hoc: without W41, E-S2 bounds / r90 | 0.81% | 0.81% | **0.81%** | +0.0% |
| tally-joint-1 J3 (tally-2's eight), common r | main x R106b / r95 | 0.84% | 0.84% | **0.79%** | -6.0% |
| tally-joint-1 J3 (tally-2's eight), common r | main x R106b / r90 | 0.65% | 0.65% | **0.60%** | -7.7% |
| tally-joint-1 J3 (tally-2's eight), common r | S1: W57 bounded with the five x R106b / r95 | 1.00% | 1.00% | **0.93%** | -7.0% |
| tally-joint-1 J3 (tally-2's eight), common r | S1: W57 bounded with the five x R106b / r90 | 0.77% | 0.77% | **0.71%** | -7.8% |
| tally-2 (eight), common r | main, calibrated (post hoc) x R106b / r95 | - | 0.89% | **0.82%** | -7.9% |
| tally-2 (eight), common r | main, calibrated (post hoc) x R106b / r90 | - | 0.65% | **0.60%** | -7.7% |
| tally-4 / tally-5 equity, IR | equity main (eleven) / IR95 | 0.265 | 0.265 | **0.256** | -3.4% |
| tally-4 / tally-5 equity, IR | equity main (eleven) / IR90 | 0.224 | 0.224 | **0.215** | -4.0% |
| tally-4 / tally-5 equity, IR | equity without W41 (ten) / IR95 | 0.291 | 0.291 | **0.281** | -3.4% |
| tally-4 / tally-5 equity, IR | equity without W41 (ten) / IR90 | 0.253 | 0.253 | **0.242** | -4.3% |
| tally-4 / tally-5 equity, IR | equity with additions / IR95 | 0.227 | 0.227 | **0.220** | -3.1% |
| tally-4 / tally-5 equity, IR | equity with additions / IR90 | 0.188 | 0.188 | **0.181** | -3.7% |
| tally-4 / tally-5 equity, IR | equity with additions, E-S2 / IR95 | 0.351 | 0.351 | **0.351** | +0.0% |
| tally-4 / tally-5 equity, IR | equity with additions, E-S2 / IR90 | 0.311 | 0.311 | **0.311** | +0.0% |
| tally-4 / tally-5 equity, IR | equity with additions, without W41 / IR95 | 0.249 | 0.249 | **0.241** | -3.2% |
| tally-4 / tally-5 equity, IR | equity with additions, without W41 / IR90 | 0.210 | 0.210 | **0.202** | -3.8% |
| bond (no new gate) | bond J2 six, IR95 | 0.401 | 0.401 | **0.401** | +0.0% |
| bond (no new gate) | bond with W74, IR95 | 0.380 | 0.380 | **0.380** | +0.0% |
| bond (no new gate) | bond J2 joint r95 (headline) | 1.73% | 1.73% | **1.73%** | +0.0% |
| bond (no new gate) | bond J2 joint r90 | 1.37% | 1.37% | **1.37%** | +0.0% |

Monte Carlo error of the new readings (2,000 resamples of the two new gates' draws, every other gate fixed; 5% / median / 95%): common r without W41 0.60% / 0.61% / 0.61%; J3 main x R106b 0.78% / 0.79% / 0.79%; IR with additions + the two 0.219 / 0.220 / 0.221.

## Leave one out (25% line), IR95 with the new gates

- equity main (eleven) + W115 + R106b (IR95 0.256): W53 0.261 (+2%); W54 0.261 (+2%); W55 0.261 (+2%); W56 0.258 (+1%); W59 0.266 (+4%); W38 0.265 (+4%); W39 0.305 (+19%); W57 0.274 (+7%); W41 0.281 (+10%); W41n 0.265 (+4%); W50 0.264 (+3%); W115 0.256 (+0%); R106b 0.265 (+4%). **Carried by: no single gate.**
- equity with additions + W115 + R106b (IR95 0.220): W53 0.224 (+2%); W54 0.223 (+1%); W55 0.224 (+2%); W56 0.222 (+1%); W59 0.228 (+4%); W38 0.227 (+3%); W39 0.254 (+15%); W57 0.232 (+5%); W41 0.241 (+10%); W41n 0.226 (+3%); W50 0.226 (+3%); R53 0.242 (+10%); W64 0.228 (+4%); R64 0.222 (+1%); W115 0.220 (+0%); R106b 0.227 (+3%). **Carried by: no single gate.**

## Sensitivity: W114 and W117 counted as passes (tally-1's S2 form)

P(at most k passes) under a common effect; 'at most 0' is the all-fail reading with every gate outside the joint five independent (W115 too), for a like-for-like comparison. Two passes observed (W114, W117); the two are not independent (doses +0.65, same outcome panel), so 'at most 1' is shown beside 'at most 2'.

| Reading | at most 0 | at most 1 | **at most 2** |
|---|---:|---:|---:|
| common r, without W41 + W115 + R106b (all outside the five independent) (95%) | 0.58% | 0.98% | **1.36%** |
| IR, with additions + W115 + R106b (all outside the five independent) (95%) | 0.213 | 0.290 | **0.345** |
| IR, eleven + W115 + R106b (all outside the five independent) (95%) | 0.247 | 0.330 | **0.397** |

## Family assignment (card)

| Gate | family | reason | state |
|---|---|---|---|
| W112 | none | single market (US) | outside every family |
| W113 | none | single market (US) | outside every family |
| W114 | equity-pass | 11-market panel, 12-month return; kill-only pass | pass: sensitivity only |
| W115 | equity | US + Japan panel, next-quarter excess return; fail | enters |
| W116 | none | single market (US) | outside every family |
| W117 | equity-pass | W114's design, other dose; kill-only pass | pass: sensitivity only |
| W118 | none | 17-market panel, but a variance outcome (not a return) | pending (not merged): no headline |
| W119 | none | single market (US) | pending (not merged): no headline |
| R106b | equity | 15-market JST-outcome panel, one-year excess return; clean kill | enters |
