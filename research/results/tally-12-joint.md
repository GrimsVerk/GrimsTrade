# tally-12-joint: results, 2026-12-09 19:29 UTC

Card `research/cards/tally-12-joint.md`; trace and checks `results/tally-12-joint-check.md`. **Post hoc, descriptive.** Gate set: tally-11-open's (W50, W53, W54, W55 out, bound by the P8 custody rule). Linked gates drawn jointly by constrained re-pairing of their own stored draws (1000 tuples in part A, 1000 in part B (J3)).

Baseline: tally-11-open's reading trees on this lane's inputs reproduce its record, largest gap 0.

Edges that fail check A: part A R114-R117, R106-W39, R106-W64, R106-R106b, W125-R53; part B R114-R117, R106-JST3, R106-R106b. Edges chained by Frechet in the bounded variant (review fix: a failed edge inside a part of passed edges also chains the passed edges at its ends): part A R114-R117, R106-W39, R106-W64, R106-R106b, W125-R53, R111-R117, R117-R106, R114-R111, R114-W39, R114-R53; part B R114-R117, R106-JST3, R106-R106b.

## Readings (95%; 90% in the json)

| Family | Reading | tally-11-open chain | links ignored (tally-11-open) | chain, ISO3 bindings (not carded, post hoc) | product | random pairing | **joint** | joint, A-failed edges bounded | joint vs chain | tightens? |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| equity common r (HM) | without W41 | 0.63% | 0.41% | 0.46% | 0.34% | 0.35% | **0.35%** | 0.45% | -44% | **TIGHTENS** |
| equity common r (HM) | main | 0.10% | 0.09% | 0.10% | 0.08% | 0.09% | **0.09%** | 0.10% | -10% | **TIGHTENS** (bounded: no) |
| equity common r (HM) | without W41, new gates without R111 (post hoc) | 0.57% | - | 0.46% | 0.39% | 0.39% | **0.40%** | 0.46% | -30% | **TIGHTENS** |
| equity common r (ordinary) | without W41 | 0.56% | - | 0.43% | 0.31% | 0.32% | **0.32%** | 0.39% | -43% | **TIGHTENS** |
| J3 | J3 main | 0.70% | 0.48% | 0.50% | 0.42% | 0.43% | **0.44%** | 0.51% | -37% | **TIGHTENS** |
| J3 | J3 S1 | 0.80% | 0.53% | 0.55% | 0.46% | 0.48% | **0.48%** | 0.57% | -40% | **TIGHTENS** |
| equity IR | equity main (eleven) | 0.249 | - | 0.232 | 0.189 | 0.191 | **0.192** | 0.251 | -23% | **TIGHTENS** (bounded: no) |
| equity IR | equity without W41 (ten) | 0.271 | - | 0.253 | 0.204 | 0.205 | **0.206** | 0.277 | -24% | **TIGHTENS** (bounded: no) |
| equity IR | equity with additions | 0.237 | - | 0.221 | 0.170 | 0.169 | **0.175** | 0.292 | -26% | **TIGHTENS** (bounded: no) |
| equity IR | equity with additions, without W41 | 0.258 | - | 0.241 | 0.182 | 0.181 | **0.188** | 0.326 | -27% | **TIGHTENS** (bounded: no) |

Tightened against tally-11-open (joint): without W41 (equity common r (HM)) r95, without W41 (equity common r (HM)) r90, main (equity common r (HM)) r95, main (equity common r (HM)) r90, without W41, new gates without R111 (post hoc) (equity common r (HM)) r95, without W41, new gates without R111 (post hoc) (equity common r (HM)) r90, without W41 (equity common r (ordinary)) r95, without W41 (equity common r (ordinary)) r90, J3 main (J3) r95, J3 main (J3) r90, J3 S1 (J3) r95, J3 S1 (J3) r90, equity main (eleven) (equity IR) IR95, equity main (eleven) (equity IR) IR90, equity without W41 (ten) (equity IR) IR95, equity without W41 (ten) (equity IR) IR90, equity with additions (equity IR) IR95, equity with additions (equity IR) IR90, equity with additions, without W41 (equity IR) IR95, equity with additions, without W41 (equity IR) IR90. With A-failed edges bounded: without W41 (equity common r (HM)) r95, without W41 (equity common r (HM)) r90, main (equity common r (HM)) r90, without W41, new gates without R111 (post hoc) (equity common r (HM)) r95, without W41, new gates without R111 (post hoc) (equity common r (HM)) r90, without W41 (equity common r (ordinary)) r95, without W41 (equity common r (ordinary)) r90, J3 main (J3) r95, J3 main (J3) r90, J3 S1 (J3) r95, J3 S1 (J3) r90, equity main (eleven) (equity IR) IR90.

Not re-read (tally-11-open's values stand): without W41, calibrated / r95 0.65%; without W41, calibrated / r90 0.50%; without W41, E-S2 / r95 1.52%; without W41, E-S2 / r90 1.21%; tally-2 calibrated eight / r95 0.61%; tally-2 calibrated eight / r90 0.47%; equity with additions, E-S2 / IR95 0.474; equity with additions, E-S2 / IR90 0.408.

## Monte Carlo error (2,000 bootstrap resamples of whole joint tuples; 5% / median / 95%)

- HM common r without W41 / joint: 0.33% / 0.35% / 0.37%
- HM common r without W41 / bounded: 0.43% / 0.45% / 0.47%
- common r without W41 / joint: 0.30% / 0.32% / 0.33%
- common r without W41 / bounded: 0.37% / 0.39% / 0.40%
- J3 main / joint: 0.42% / 0.44% / 0.45%
- J3 main / bounded: 0.49% / 0.51% / 0.53%
- IR eleven / joint: 0.187 / 0.192 / 0.196
- IR eleven / bounded: 0.246 / 0.251 / 0.255
- IR with additions / joint: 0.170 / 0.175 / 0.180
- IR with additions / bounded: 0.287 / 0.292 / 0.296

tally-11-open's (its resampling): HM common r without W41 0.62% / 0.63% / 0.65%; common r without W41 0.55% / 0.56% / 0.58%; J3 main 0.68% / 0.70% / 0.71%; IR with additions 0.234 / 0.237 / 0.239; IR eleven 0.246 / 0.249 / 0.252.

Bounded variant, other cuts (review check): every minimal pair of passed part-A edges whose cut leaves no failed edge inside a part, in place of the end rule:

- none: no pair of passed part-A edges is such a minimal cut (a single edge, R111-R117 or R114-R111, already is one; single cuts not read here, see the record).

Leave one out, joint HM common r without W41 (0.35%): F2 0.41% (+17%); W115 0.36% (+3%); W38 0.37% (+6%); W39 0.38% (+9%); W57 0.38% (+9%); W41n 0.37% (+6%); R106b 0.36% (+3%); R106 0.38% (+9%); R111 0.40% (+14%); R117 0.36% (+3%); W121 0.45% (+29%); W125 0.42% (+20%); R114 0.36% (+3%); linked component (all) 2.52% (+620%). **Carried by: W121, linked component (all).**

Leave one out, joint IR eleven (0.192): F2 0.202 (+5%); W115 0.196 (+2%); W38 0.197 (+3%); W39 0.211 (+10%); W57 0.200 (+4%); W41 0.206 (+7%); W41n 0.196 (+2%); R106b 0.195 (+2%); R106 0.207 (+8%); R111 0.202 (+5%); R117 0.194 (+1%); W121 0.204 (+6%); W125 0.212 (+10%); R114 0.194 (+1%). **Carried by: no single factor.**

Cache folders opened in the report run (audit hook): data-long-4, french, house-value-1, panel-power-1, tally-1, tally-11-open, tally-12-joint, tally-5, tally-6, tally-7, tally-8, tally-9, tally-calendar-adapters, tally-joint-1, tally-r114.

