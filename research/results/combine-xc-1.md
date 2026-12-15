# combine-xc-1 results (post hoc, descriptive, no gate), run 2026-12-09 22:54 UTC

Card `research/cards/combine-xc-1.md` (pushed 83796e2e before any outcome number). Outcome: JKP USD market return of m + 1, % a month; market and month effects; controls c12, c1, rv; DK t by month, 12 lags; 40 earlier-dose calendars s = 25..103; 1,000 shared-phase surrogates, seed 5661.

## Frame A: W121, W126, W127, W128

Rows 2501, markets 18, months 216, dose months 2002-12 .. 2022-11.
Dose months in the span with no row (a component has no dose there): 24: 2007-12 .. 2008-11, 2014-12 .. 2015-11.

Each component alone (signed: predicted direction positive; b in % a month per SD of its demeaned dose):

| component | b | DK t |
|---|---:|---:|
| W121 | +0.050 | +0.96 |
| W126 | +0.076 | +1.75 |
| W127 | +0.035 | +0.79 |
| W128 | +0.008 | +0.14 |

Best single: W126, t +1.75. Additive benchmark t_add = sum t / sqrt(1'R1) = +1.95.

| combination | b | DK t | rows | calendar rank (of 41) | calendar t median, 5% / 95% | null median, SD | null 95% q | null 95% abs q | share of null >= true t | t > t_best | t >= 2 | rank <= 2 | beyond null | reading |
|---|---:|---:|---:|---:|---|---|---:|---:|---:|---|---|---|---|---|
| EW | +0.191 | +2.23 | 2501 | 1 | -0.67, -2.80 / +1.42 | +0.04, 1.31 | +2.02 | 2.59 | 0.039 | yes | yes | yes | no | adds, but not beyond noise |
| XW | +0.018 | +0.00 | 1766 | 30 | +0.53, -0.77 / +2.22 | -0.05, 1.46 | +2.42 | 2.88 | 0.479 | no | no | no | no | no signal is the better reading |

EW implied IR (N_eff 121): +0.218; one-sided 95% upper bound +0.380 (tally-11-open IR95 0.249; 4 components, 4.57 effective, each at IR95 would give about 0.53).

## Frame B: W126, W127, W128

Rows 5613, markets 43, months 276, dose months 1998-12 .. 2022-11.
Dose months in the span with no row (a component has no dose there): 12: 2014-12 .. 2015-11.

Each component alone (signed: predicted direction positive; b in % a month per SD of its demeaned dose):

| component | b | DK t |
|---|---:|---:|
| W126 | +0.035 | +0.65 |
| W127 | +0.004 | +0.07 |
| W128 | -0.130 | -2.01 |

Best single: W126, t +0.65. Additive benchmark t_add = sum t / sqrt(1'R1) = -0.72.

| combination | b | DK t | rows | calendar rank (of 41) | calendar t median, 5% / 95% | null median, SD | null 95% q | null 95% abs q | share of null >= true t | t > t_best | t >= 2 | rank <= 2 | beyond null | reading |
|---|---:|---:|---:|---:|---|---|---:|---:|---:|---|---|---|---|---|
| EW | -0.082 | -0.93 | 5613 | 31 | -0.27, -1.97 / +0.95 | +0.00, 1.05 | +1.72 | 1.98 | 0.801 | no | no | no | no | no signal is the better reading |
| XW | -0.485 | -0.43 | 5036 | 20 | -0.44, -1.40 / +1.33 | +0.07, 1.05 | +1.80 | 2.05 | 0.679 | no | no | no | no | no signal is the better reading |

EW implied IR (N_eff 227): -0.066; one-sided 95% upper bound +0.052 (tally-11-open IR95 0.249; 3 components, 2.76 effective, each at IR95 would give about 0.41).

Log lines:

- {'frame': 'A', 'kind': 'EW', 'b': 0.1914455349742172, 't': 2.225016705304471, 'rows': 2501, 'rank': 1, 'share': 0.039, 'reading': 'adds, but not beyond noise', 'lo': '2002-12', 'hi': '2022-11', 't_best': 1.7521252322812464, 'k_best': 'W126', 'ir': 0.2184561856117117, 'ir_up': 0.37996527652080264}
- {'frame': 'A', 'kind': 'XW', 'b': 0.017546030562338277, 't': 0.004646957937311505, 'rows': 1766, 'rank': 30, 'share': 0.479, 'reading': 'no signal is the better reading', 'lo': '2008-12', 'hi': '2022-11', 't_best': 1.7521252322812464, 'k_best': 'W126'}
- {'frame': 'B', 'kind': 'EW', 'b': -0.08193988646331253, 't': -0.9262377854331952, 'rows': 5613, 'rank': 31, 'share': 0.801, 'reading': 'no signal is the better reading', 'lo': '1998-12', 'hi': '2022-11', 't_best': 0.6467451903123945, 'k_best': 'W126', 'ir': -0.06639468590988842, 'ir_up': 0.0515223976289626}
- {'frame': 'B', 'kind': 'XW', 'b': -0.4849169887841108, 't': -0.42678932300704636, 'rows': 5036, 'rank': 20, 'share': 0.679, 'reading': 'no signal is the better reading', 'lo': '2003-12', 'hi': '2022-11', 't_best': 0.6467451903123945, 'k_best': 'W126'}
