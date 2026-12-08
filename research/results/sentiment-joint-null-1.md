# sentiment-joint-null-1: results (calibrated nulls for the two-dose regression)

Card: `research/cards/sentiment-joint-null-1.md`. Code: `research/lib/sentimentjoint1.py`. Statistics only; no data rows.

## Real fit (W117 cell 4 re-run)

Rows 2486, months 2006-01..2024-12, 11 countries; pooled corr(z industry, z consumer) +0.649.

| Fit | b per SD | DK t |
|---|---:|---:|
| Industry alone | -0.660 | -4.94 |
| Consumer alone | -0.440 | -4.67 |
| Both: industry | -0.552 | -2.93 |
| Both: consumer | -0.166 | -1.31 |

## Null 1: joint shared-phase null of both doses (10,000 draws, seed 8118)

| Statistic | real t | percentile P(t* <= t) | null 5% | null 95% | 95% abs t | SD | P(abs t* >= 2) | median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Two-dose: industry | -2.93 | 5.06% | -2.93 | +2.89 | 3.31 | 1.84 | 0.319 | -0.00 |
| Two-dose: consumer | -1.31 | 21.28% | -2.41 | +2.44 | 2.81 | 1.53 | 0.196 | -0.02 |
| Industry alone | -4.94 | 0.12% | -3.14 | +3.09 | 3.50 | 1.98 | 0.367 | -0.01 |
| Consumer alone | -4.67 | 0.28% | -2.88 | +2.94 | 3.37 | 1.81 | 0.289 | -0.01 |

Share of draws with both t*_I <= t_I and t*_C <= t_C: 0.82%. Correlation of t*_I and t*_C across draws: +0.001. NaN draws: 0.

## Null 2: 'adds beyond' conditional nulls

Per-country projection (months where both doses exist, gate grid): slope c_i of the target dose on the other, residual acf1, corr of the two doses.

| Country | c (industry on consumer) | resid acf1 | c (consumer on industry) | resid acf1 | corr |
|---|---:|---:|---:|---:|---:|
| AT | +0.826 | 0.909 | +0.581 | 0.876 | +0.693 |
| BE | +0.828 | 0.812 | +0.610 | 0.765 | +0.711 |
| DE | +1.160 | 0.972 | +0.413 | 0.959 | +0.693 |
| DK | +0.570 | 0.825 | +0.385 | 0.850 | +0.468 |
| ES | +0.617 | 0.860 | +0.972 | 0.855 | +0.774 |
| FI | +1.304 | 0.874 | +0.406 | 0.832 | +0.727 |
| FR | +0.809 | 0.778 | +0.718 | 0.771 | +0.762 |
| IE | +0.337 | 0.746 | +1.029 | 0.902 | +0.589 |
| IT | +0.510 | 0.959 | +0.576 | 0.910 | +0.542 |
| NL | +0.436 | 0.885 | +1.302 | 0.889 | +0.754 |
| SE | +0.622 | 0.939 | +0.286 | 0.936 | +0.422 |

| Test | real t | p = P(t* <= t) | null 5% | null median | null SD | P(abs t* >= 2) | reading (card threshold) |
|---|---:|---:|---:|---:|---:|---:|---|
| Industry beyond consumer (10,000 draws, seed 8119) | -2.93 | 0.0204 | -2.50 | -0.11 | 1.57 | 0.223 | adds beyond the other |
| Consumer beyond industry (10,000 draws, seed 8120) | -1.31 | 0.2080 | -2.22 | -0.07 | 1.39 | 0.145 | does not add beyond the other |

Monte Carlo SE of p (binomial): industry 0.0014, consumer 0.0041.

**Card outcome: A.**
