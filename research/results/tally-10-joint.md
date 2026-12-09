# tally-10-joint: results, 2026-12-09 08:50 UTC

Card `research/cards/tally-10-joint.md`; checks `results/tally-10-joint-check.md`. Post hoc, descriptive. 1000 joint tuples (constrained re-pairing of each gate's own stored draws).

Baseline (tally-9's report through this checkout against `results/tally-9.json`): largest gap 0: **passes**.

## Readings (95%; 90% in the json)

| Family | Reading | tally-9 links ignored | product (this code) | random pairing | **joint (main)** | joint, spread kept | joint, A-failed edges bounded (post hoc) | tally-9 Frechet | joint vs Frechet |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| equity common r (HM) | without W41 | 0.33% | 0.28% | 0.28% | **0.29%** | 0.30% | 0.31% | 0.47% | **-38.3%** |
| equity common r | without W41 | 0.30% | 0.27% | 0.27% | **0.27%** | 0.28% | 0.29% | 0.47% | **-42.6%** |
| equity common r (HM) | main | 0.08% | 0.08% | 0.08% | **0.08%** | 0.08% | 0.08% | 0.10% | **-20.0%** |
| equity common r | main | 0.13% | 0.11% | 0.11% | **0.11%** | 0.12% | 0.12% | 0.17% | **-35.3%** |
| equity common r (HM) | without W41, new gates without R111 (post hoc) | 0.35% | 0.32% | 0.31% | **0.33%** | 0.33% | 0.35% | 0.47% | **-29.8%** |
| equity common r | without W41, new gates without R111 (post hoc) | 0.35% | 0.32% | 0.31% | **0.33%** | 0.33% | 0.35% | 0.47% | **-29.8%** |
| equity IR | equity main (eleven) | 0.199 | 0.175 | 0.173 | **0.181** | 0.182 | 0.190 | 0.224 | **-19.2%** |
| equity IR | equity without W41 (ten) | 0.216 | 0.189 | 0.187 | **0.195** | 0.196 | 0.206 | 0.244 | **-20.1%** |
| equity IR | equity with additions | 0.189 | 0.155 | 0.154 | **0.162** | 0.160 | 0.181 | 0.213 | **-23.9%** |
| equity IR | equity with additions, without W41 | 0.206 | 0.169 | 0.167 | **0.176** | 0.175 | 0.196 | 0.232 | **-24.1%** |

Monte Carlo error (2,000 bootstrap resamples of whole joint tuples; 5% / median / 95%): HM common r without W41 0.28% / 0.29% / 0.31%; common r without W41 0.26% / 0.27% / 0.28%; IR eleven 0.176 / 0.181 / 0.185; IR with additions 0.157 / 0.162 / 0.167; HM common r without W41, A-failed edges bounded 0.30% / 0.31% / 0.32%; common r without W41, A-failed edges bounded 0.27% / 0.29% / 0.30%; IR eleven, A-failed edges bounded 0.186 / 0.190 / 0.193; IR with additions, A-failed edges bounded 0.178 / 0.181 / 0.184.

## Post hoc: R114 added (after #528; the card's gate set was fixed before)

R114's four links (R117 +0.57, R111 -0.31, W39 +0.38, R53 -0.29) re-paired on top of the main tuples; check A fails on all four (R114-R117 reaches +0.18). Bounded instead, R114 changes nothing (its fail rate is above R117's at every r, tally-r114), i.e. the reading without R114.

| Reading | joint main (without R114) | with R114, joint | with R114, product |
|---|---:|---:|---:|
| equity common r (HM) :: without W41 | 0.29% | 0.29% | 0.28% |
| equity IR :: equity main (eleven) | 0.181 | 0.181 | 0.173 |
| equity IR :: equity with additions | 0.162 | 0.161 | 0.153 |

Leave one out on the joint HM common r without W41 (0.29%): F5 0.40% (+38%); W115 0.30% (+3%); W38 0.31% (+7%); W39 0.32% (+10%); W57 0.31% (+7%); W41n 0.31% (+7%); W50 0.31% (+7%); R106b 0.31% (+7%); R106 0.31% (+7%); R111 0.33% (+14%); R117 0.30% (+3%); W121 0.37% (+28%); W125 0.35% (+21%); joint component (all linked) 0.94% (+224%). **Carried by: F5, W121, joint component (all linked).**

