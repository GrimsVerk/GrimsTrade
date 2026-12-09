# tally-calendar-adapters: results, 2026-12-09 08:55 UTC

Card `research/cards/tally-calendar-adapters.md`; checks `results/tally-calendar-adapters-check.md`. Post hoc, descriptive. Adapted gates (per-calendar adapter, 1,000 PS draws on each gate's earlier seeds): ['R117', 'W115']. Every other gate on its stored draws; R114 in as tally-r114's reading B.

## Per gate: rule (d) power, %, old adapter (k = 0 scale) against new (per calendar)

| Gate | adapter | r 0% | r 0.5% | r 1% | r 2% | r 4% | r50 | IR at r 1% | mean t at r 0 | A0 gaps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R117 | old | 2.9 | 11.6 | 18.1 | 29.7 | 49.5 | > 4% | 0.400 | -0.05 | 0e+00 / 0e+00 |
| R117 | new | 3.4 | 10.5 | 15.8 | 24.7 | 40.2 | > 4% | 0.358 | -0.04 | 0e+00 / 0e+00 |
| W115 | old | 2.0 | 10.1 | 15.5 | 30.3 | 57.3 | 3.45% | 0.255 | +0.05 | 0e+00 / 0e+00 |
| W115 | new | 2.0 | 10.3 | 15.3 | 30.5 | 57.8 | 3.43% | 0.255 | +0.05 | 0e+00 / 0e+00 |
| R114 | per calendar (tally-r114) | 1.8 | 8.7 | 14.2 | 25.7 | 47.5 | > 4% | 0.330 | +0.03 | 0e+00 / 0e+00 |

R114 minus R117 pass rate, points, on the tally grid (r: 0%, 0.25%, 0.5%, 0.75%, 1%, 1.25%, 1.5%, 2%, 3%, 4%): R117 old adapter -1.1, -3.2, -2.9, -3.8, -3.9, -4.8, -4.9, -4.0, -2.7, -2.0; R117 per calendar -1.6, -3.0, -1.8, -1.3, -1.6, -1.4, -0.7, +1.0, +5.2, +7.3. R114 above R117 (per calendar) at r = [0.02, 0.03, 0.04].

## Baselines

Stored draws, no R114, against results/tally-9.json: largest gap 0; with R114 against results/tally-r114.json (B): 0: **passes**.

## Change table (95%)

| Reading | baseline (tally-9 + R114) | R117 adapted | W115 adapted | both adapted (headline) | both adapted, without R114 (tally-9's set) | p8-exit-1 bound: baseline | p8-exit-1 bound: both adapted | change (headline) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| common r ordinary :: main / r95 | 0.17% | 0.17% | 0.17% | 0.17% | 0.17% | 0.17% | 0.17% | +0.0% |
| common r ordinary :: without W41 / r95 | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | +0.0% |
| common r ordinary :: without W41, calibrated / r95 | 0.50% | 0.50% | 0.50% | 0.50% | 0.50% | 0.50% | 0.50% | +0.0% |
| common r ordinary :: without W41, E-S2 / r95 | 1.52% | 1.52% | 1.52% | 1.52% | 1.52% | 1.52% | 1.52% | +0.0% |
| common r ordinary :: without W41, new gates without R111 (post hoc) / r95 | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | +0.0% |
| common r horizon-matched :: main / r95 | 0.10% | 0.10% | 0.10% | 0.10% | 0.10% | 0.10% | 0.10% | +0.0% |
| common r horizon-matched :: without W41 / r95 | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | +0.0% |
| common r horizon-matched :: without W41, calibrated / r95 | 0.50% | 0.50% | 0.50% | 0.50% | 0.50% | 0.50% | 0.50% | +0.0% |
| common r horizon-matched :: without W41, E-S2 / r95 | 1.52% | 1.52% | 1.52% | 1.52% | 1.52% | 1.52% | 1.52% | +0.0% |
| common r horizon-matched :: without W41, new gates without R111 (post hoc) / r95 | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | 0.47% | +0.0% |
| J3 :: J3 main / r95 | 0.58% | 0.58% | 0.58% | 0.58% | 0.58% | 0.58% | 0.58% | +0.0% |
| J3 :: J3 S1 / r95 | 0.65% | 0.65% | 0.65% | 0.65% | 0.65% | 0.65% | 0.65% | +0.0% |
| J3 :: tally-2 calibrated eight / r95 | 0.58% | 0.58% | 0.58% | 0.58% | 0.58% | 0.58% | 0.58% | +0.0% |
| IR :: equity main (eleven) / IR95 | 0.224 | 0.224 | 0.224 | 0.224 | 0.224 | 0.224 | 0.224 | +0.0% |
| IR :: equity without W41 (ten) / IR95 | 0.244 | 0.244 | 0.244 | 0.244 | 0.244 | 0.244 | 0.244 | +0.0% |
| IR :: equity with additions / IR95 | 0.213 | 0.213 | 0.213 | 0.213 | 0.213 | 0.213 | 0.213 | +0.0% |
| IR :: equity with additions, without W41 / IR95 | 0.232 | 0.232 | 0.232 | 0.232 | 0.232 | 0.232 | 0.232 | +0.0% |
| IR :: equity with additions, E-S2 / IR95 | 0.474 | 0.474 | 0.474 | 0.474 | 0.474 | 0.474 | 0.474 | +0.0% |

Largest absolute change against the baseline (headline columns against 'baseline (tally-9 + R114)'; the p8 adapted column against the p8 baseline): baseline (tally-9 + R114) 0; R117 adapted 0; W115 adapted 0; both adapted (headline) 0; both adapted, without R114 (tally-9's set) 0; p8-exit-1 bound: both adapted vs p8 baseline 0.

p8-exit-1 columns (sensitivity, not the lane's yardstick change): every check E pair of a new gate with W50 or W53-W56 set to bound (excluded under p8-exit-1: those doses are P8-origin), pairs added [('R111', 'W53'), ('R111', 'W54'), ('R111', 'W55'), ('R111', 'W56'), ('R111', 'W50'), ('R117', 'W53'), ('R117', 'W54'), ('R117', 'W55'), ('R117', 'W56'), ('R117', 'W50'), ('W121', 'W53'), ('W121', 'W54'), ('W121', 'W55'), ('W121', 'W50'), ('R114', 'W53'), ('R114', 'W54'), ('R114', 'W55'), ('R114', 'W56'), ('R114', 'W50')]. Change of the p8 baseline against tally-9 + R114: HM common r without W41 (headline) +0.0%; J3 main +0.0%; IR95 eleven +0.0%; IR95 with additions +0.0%; E-S2 common r (HM) +0.0%; E-S2 IR95 with additions +0.0%.

Headline moves (more than 10% or a change in the quoted rounding): HM common r without W41 (headline) no; J3 main no; IR95 eleven no; IR95 with additions no; E-S2 common r (HM) no; E-S2 IR95 with additions no.

Monte Carlo error (2,000 resamples of the adapted gates' draws, the rest fixed; 5% / median / 95%): HM common r without W41 0.47% / 0.47% / 0.47%; J3 main 0.58% / 0.58% / 0.58%; IR eleven 0.224 / 0.224 / 0.224; IR with additions 0.213 / 0.213 / 0.213.

## Leave one out (25% line), headline state

- HM common r without W41 (0.47%): F5 0.61% (**+29.8%**); W115 0.47% (+0.0%); W38 0.50% (+6.4%); W39 0.51% (+8.5%); W57 0.52% (**+10.6%**); W41n 0.50% (+6.4%); W50 0.52% (**+10.6%**); R106b 0.49% (+4.3%); R106 0.47% (+0.0%); R111 0.47% (+0.0%); R117 0.47% (+0.0%); W121 0.47% (+0.0%); W125 0.61% (**+29.8%**); R114 0.47% (+0.0%). **Carried by: F5, W125.**
- IR eleven (0.224): W53 0.229 (+2.2%); W54 0.228 (+1.8%); W55 0.229 (+2.2%); W56 0.226 (+0.9%); W59 0.232 (+3.6%); W38 0.232 (+3.6%); W39 0.235 (+4.9%); W57 0.237 (+5.8%); W41 0.244 (+8.9%); W41n 0.230 (+2.7%); W50 0.230 (+2.7%); W115 0.224 (+0.0%); R106b 0.231 (+3.1%); R106 0.224 (+0.0%); R111 0.224 (+0.0%); R117 0.224 (+0.0%); W121 0.224 (+0.0%); W125 0.256 (**+14.3%**); R114 0.224 (+0.0%). **Carried by: no single gate.**
- IR with additions (0.213): W53 0.218 (+2.3%); W54 0.217 (+1.9%); W55 0.218 (+2.3%); W56 0.216 (+1.4%); W59 0.221 (+3.8%); W38 0.220 (+3.3%); W39 0.232 (+8.9%); W57 0.225 (+5.6%); W41 0.232 (+8.9%); W41n 0.219 (+2.8%); W50 0.219 (+2.8%); R53 0.213 (+0.0%); W64 0.221 (+3.8%); R64 0.216 (+1.4%); W115 0.213 (+0.0%); R106b 0.220 (+3.3%); R106 0.213 (+0.0%); R111 0.213 (+0.0%); R117 0.213 (+0.0%); W121 0.213 (+0.0%); W125 0.220 (+3.3%); R114 0.213 (+0.0%). **Carried by: no single gate.**
