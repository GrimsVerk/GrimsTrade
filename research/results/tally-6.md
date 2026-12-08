# tally-6: results, 2026-12-08 01:06 UTC

Card `research/cards/tally-6.md`. tally-3's runs re-run with every seed unchanged and y flipped to the stated convention (the gate's predicted side on the fitter's side). Checks S1-S3: `results/tally-6-check.md` (S1 / S2: 16 / 16 of 16 draw sets pass).

## Per gate: rule (d) power, correct side (new) against the mirror side (tally-3), same draws

Power in % at each r; the difference new - old in points with its paired Monte Carlo SE in brackets. Bond gates on the J2 joint draws.

| Gate | r 0 old / new | r 0.5% old / new | **r 1% old / new** | r 2% old / new | r 4% old / new | largest abs diff / SE | r50 old / new | r95 old / new |
|---|---|---|---|---|---|---|---|---|
| W41 | 2.0 / 1.9 (-0.1, 0.6) | 100.0 / 100.0 (+0.0, 0.0) | **100.0 / 100.0 (+0.0, 0.0)** | 100.0 / 100.0 (+0.0, 0.0) | 100.0 / 100.0 (+0.0, 0.0) | 0.2 | 0.07% / 0.07% | 0.24% / 0.24% |
| W41n | 2.2 / 2.0 (-0.2, 0.6) | 19.4 / 15.0 (-4.4, 1.8) | **33.6 / 27.6 (-6.0, 2.4)** | 57.4 / 49.5 (-7.9, 2.7) | 83.8 / 81.5 (-2.3, 1.8) | 3.0 | 1.65% / 2.03% | > 4% / > 4% |
| W50 | 2.2 / 2.0 (-0.2, 0.6) | 26.4 / 23.7 (-2.7, 2.2) | **45.7 / 44.6 (-1.1, 2.7)** | 73.8 / 73.8 (+0.0, 2.2) | 94.2 / 95.7 (+1.5, 1.0) | 1.5 | 1.12% / 1.16% | > 4% / 3.90% |
| W63 | 1.9 / 2.1 (+0.2, 0.6) | 20.4 / 21.8 (+1.4, 2.1) | **37.9 / 36.1 (-1.8, 2.6)** | 63.4 / 64.3 (+0.9, 2.6) | 89.2 / 90.5 (+1.3, 1.4) | 0.9 | 1.45% / 1.40% | > 4% / > 4% |
| W66 | 1.0 / 2.0 (+1.0, 0.5) | 12.9 / 12.7 (-0.2, 1.6) | **25.9 / 22.9 (-3.0, 2.2)** | 50.0 / 43.3 (-6.7, 2.6) | 75.8 / 75.4 (-0.4, 2.1) | 2.5 | 2.00% / 2.37% | > 4% / > 4% |
| W70 | 1.2 / 1.1 (-0.1, 0.5) | 14.3 / 12.1 (-2.2, 1.6) | **26.3 / 23.3 (-3.0, 2.2)** | 44.0 / 45.4 (+1.4, 2.6) | 71.9 / 75.6 (+3.7, 2.1) | 1.7 | 2.36% / 2.24% | > 4% / > 4% |
| W76 | 2.6 / 2.6 (+0.0, 0.7) | 12.1 / 9.5 (-2.6, 1.5) | **18.8 / 16.1 (-2.7, 1.9)** | 31.7 / 27.6 (-4.1, 2.4) | 53.5 / 48.7 (-4.8, 2.7) | 1.8 | 3.65% / > 4% | > 4% / > 4% |
| R76 | 3.3 / 2.3 (-1.0, 0.7) | 13.2 / 12.2 (-1.0, 1.6) | **19.5 / 19.3 (-0.2, 2.0)** | 34.3 / 33.2 (-1.1, 2.5) | 59.3 / 55.8 (-3.5, 2.7) | 1.3 | 3.30% / 3.42% | > 4% / > 4% |
| W78 | 2.0 / 2.1 (+0.1, 0.6) | 9.2 / 9.5 (+0.3, 1.4) | **15.0 / 14.6 (-0.4, 1.7)** | 23.6 / 24.4 (+0.8, 2.2) | 43.8 / 41.0 (-2.8, 2.6) | 1.1 | > 4% / > 4% | > 4% / > 4% |

## Dose skew (the reviewer's point): per-market skewness of each dose's real values

| Dose (gates) | markets | skew min | median | max | max abs | note |
|---|---:|---:|---:|---:|---:|---|
| W41 (W41) | 18 | +3.38 | +7.52 | +18.90 | 18.90 | values [0.0, 1.0], event share 0.023 |
| W41n (W41n) | 15 | -1.18 | +0.84 | +4.09 | 4.09 |  |
| W50 (W50) | 21 | -0.97 | -0.02 | +1.21 | 1.21 |  |
| W63 (W63) | 7 | -0.47 | +0.03 | +0.66 | 0.66 |  |
| W66 (W66, W70) | 7 | -1.32 | +0.44 | +0.88 | 1.32 |  |
| W76 (W76) | 4 | -0.69 | -0.24 | +0.59 | 0.69 |  |
| R76 (R76) | 4 | -0.47 | +0.23 | +1.09 | 1.09 |  |
| W78 (W78) | 4 | -3.21 | -0.37 | +0.81 | 3.21 |  |

## Headlines: stored, recomputed on the old draws, on the new draws

r readings as partial R^2, IR readings as annual IR. 'old' = the same report code on tally-3's mirror-side draws (equals 'stored' where the code is unchanged); change = new / old - 1. **Bold** = moves by more than 10%.

| Record | Reading | stored | old | new | change |
|---|---|---:|---:|---:|---:|
| tally-3 | equity_readings/main (tally-2 J main x three new, independent)/r95 | 0.18% | 0.18% | 0.19% | +5.6% |
| tally-3 | equity_readings/main (tally-2 J main x three new, independent)/r90 | 0.14% | 0.14% | 0.14% | +0.0% |
| tally-3 | equity_readings/post hoc: without W41 (tally-2 J main x W41n x W50)/r95 | 0.62% | 0.62% | 0.64% | +3.2% |
| tally-3 | equity_readings/post hoc: without W41 (tally-2 J main x W41n x W50)/r90 | 0.46% | 0.46% | 0.48% | +4.3% |
| tally-3 | equity_readings/post hoc: without W41, calibrated/r95 | 0.66% | 0.66% | 0.68% | +3.0% |
| tally-3 | equity_readings/post hoc: without W41, E-S2 bounds/r95 | 1.10% | 1.10% | 1.10% | +0.0% |
| tally-3 | equity_readings/E-S2 bounds on tally-2's S2/r95 | 0.22% | 0.22% | 0.22% | +0.0% |
| tally-3 | bond_readings/J2/joint (counted)/r95 | 1.66% | 1.66% | 1.73% | +4.2% |
| tally-3 | bond_readings/J2/joint (counted)/r90 | 1.34% | 1.34% | 1.37% | +2.2% |
| tally-3 | bond_readings/J2/independent product of the same marginals/r95 | 1.85% | 1.85% | 1.91% | +3.2% |
| tally-3 | bond_readings/J/joint (counted)/r95 | 1.59% | 1.59% | 1.75% | **+10.1%** |
| tally-4 | equity/main: eleven gates, W41 in (J five x six independent)/IR95 | 0.262 | 0.262 | 0.265 | +1.1% |
| tally-4 | equity/main: eleven gates, W41 in (J five x six independent)/IR90 | 0.220 | 0.220 | 0.224 | +1.8% |
| tally-4 | equity/E-S1 bounds/IR95 | 0.326 | 0.326 | 0.326 | +0.0% |
| tally-4 | equity/E-S2 bounds/IR95 | 0.355 | 0.355 | 0.355 | +0.0% |
| tally-4 | equity/without W41 (J five x five independent)/IR95 | 0.288 | 0.288 | 0.291 | +1.0% |
| tally-4 | bond/J2 joint (counted)/IR95 | 0.393 | 0.393 | 0.401 | +2.0% |
| tally-4 | bond/J2 joint (counted)/IR90 | 0.350 | 0.350 | 0.352 | +0.6% |
| tally-4 | bond/independent product of the same marginals/IR95 | 0.419 | 0.419 | 0.429 | +2.4% |
| tally-4 | per_gate/W41/ir95 | 0.671 | 0.671 | 0.670 | -0.1% |
| tally-5 | maps/T4/equity with additions/IR95 | 0.223 | 0.223 | 0.227 | +1.8% |
| tally-5 | maps/T4/equity with additions/IR90 | 0.184 | 0.184 | 0.188 | +2.2% |
| tally-5 | maps/T4/equity with additions, E-S2/IR95 | 0.351 | 0.351 | 0.351 | +0.0% |
| tally-5 | maps/T4/equity with additions, without W41/IR95 | 0.245 | 0.245 | 0.249 | +1.6% |
| tally-5 | maps/T4/bond with W74/IR95 | 0.376 | 0.376 | 0.380 | +1.1% |
| tally-5 | maps/T4/bond with W74/IR90 | 0.336 | 0.336 | 0.338 | +0.6% |
| tally-5 | maps/A1/equity main (eleven)/IR95 | 0.271 | 0.271 | 0.275 | +1.5% |
| tally-5 | maps/A3/equity main (eleven)/IR95 | 0.257 | 0.257 | 0.261 | +1.6% |
| tally-5 | maps/A2/bond J2 six/IR95 | 0.414 | 0.414 | 0.422 | +1.9% |
| tally-5 | maps/A1/bond J2 six/IR95 | 0.390 | 0.390 | 0.400 | +2.6% |
| tally-5 | maps/A3/bond J2 six/IR95 | 0.386 | 0.386 | 0.396 | +2.6% |
| tally-joint-1 | J3/readings/main/r95 | 0.84% | 0.84% | 0.84% | +0.0% |
| tally-joint-1 | J3/readings/main/r90 | 0.65% | 0.65% | 0.65% | +0.0% |
| tally-joint-1 | J3/readings/side (post hoc set): without W41, W41n in the JST draw, W50 independent/r95 | 0.66% | 0.66% | 0.67% | +1.5% |

All 148 r / IR readings of the four reports compared (JSON `compare`): baseline (old recomputed against stored) largest gap 0; readings moving by more than 10%: 1: tally-3: bond_readings/J/joint (counted)/r95 (+10.1%)
