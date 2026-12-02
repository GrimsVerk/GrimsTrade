# chf-drop-1: leave-one-country-out of W63 and W66 (descriptive)

Lane chf-drop-1, card `research/cards/chf-drop-1.md`; produced by `research/lib/chfdrop1.py` (the one run). Statistics only, no levels.

## W63

Primary: the panel without X (dose demeaned and outcome relative over the six others; rows, fit and nulls by the gate's own code). Shifted rank and IAAFT rank: 1 = highest t of 41. S: shared-phase null, 1,000 draws.

| Dropped | b | DK t | rows | acf1 | shifted rank | shifted median (5/95%) | IAAFT rank | IAAFT median | S pct | S P(abs t >= 2) | S mean t | half-way |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| none (7 countries) | -1.966 | -0.70 | 2461 | 0.694 | 24 | -0.42 (-1.38/+0.91) | 29 | -0.00 | 28.1 | 10.2% | +0.02 | baseline (reproduces: yes) |
| CA | -4.745 | -1.31 | 2058 | 0.690 | 35 | -0.88 (-2.00/+0.67) | 35 | +0.27 | 15.7 | 12.8% | +0.02 | no |
| CH | -2.467 | -0.79 | 2059 | 0.719 | 26 | -0.36 (-1.60/+1.38) | 32 | +0.33 | 25.9 | 11.6% | +0.03 | no |
| DE | -1.205 | -0.43 | 2194 | 0.691 | 25 | -0.32 (-1.11/+1.06) | 32 | +0.10 | 35.2 | 9.8% | +0.02 | no |
| GB | -1.813 | -0.55 | 2058 | 0.715 | 19 | -0.74 (-1.56/+0.49) | 26 | -0.01 | 33.9 | 12.3% | +0.00 | no |
| JP | -0.384 | -0.15 | 2069 | 0.692 | 35 | +0.45 (-0.52/+2.08) | 23 | -0.03 | 46.6 | 11.3% | +0.00 | yes |
| NO | -1.570 | -0.53 | 2270 | 0.675 | 19 | -0.66 (-1.60/+0.98) | 30 | -0.18 | 31.5 | 7.3% | +0.04 | no |
| SE | -2.472 | -0.66 | 2058 | 0.678 | 26 | -0.44 (-2.43/+1.09) | 33 | +0.20 | 27.6 | 7.3% | +0.01 | no |

Card's rule (half-way line t >= -0.349): **W63: another country carries it (JP)**.

Secondary: X's rows dropped from the seven-country fit (dose and benchmark over all seven kept), and the exact FWL contribution of X's rows to the full b_y (contributions sum to -1.966; FWL b -1.966; fit b -1.966).

| X | b without X's rows | DK t | rows | shifted rank | FWL contrib. | share of b |
|---|---:|---:|---:|---:|---:|---:|
| CA | -3.986 | -1.20 | 2058 | 29 | +1.185 | -60% |
| CH | -2.237 | -0.73 | 2059 | 25 | +0.044 | -2% |
| DE | -1.128 | -0.42 | 2194 | 22 | -1.073 | 55% |
| GB | -2.029 | -0.67 | 2058 | 20 | -0.558 | 28% |
| JP | -0.709 | -0.27 | 2069 | 34 | -1.045 | 53% |
| NO | -1.597 | -0.56 | 2270 | 23 | -0.486 | 25% |
| SE | -2.308 | -0.68 | 2058 | 26 | -0.032 | 2% |

Without rows 2020-01 .. 2023-12: seven countries +0.970 | +0.40 | 2125; without CH as well +0.901 | +0.31 | 1771 (b | t | rows).

## W66

Primary: the panel without X (dose demeaned and outcome relative over the six others; rows, fit and nulls by the gate's own code). Shifted rank and IAAFT rank: 1 = highest t of 41. S: shared-phase null, 1,000 draws.

| Dropped | b | DK t | rows | acf1 | shifted rank | shifted median (5/95%) | IAAFT rank | IAAFT median | S pct | S P(abs t >= 2) | S mean t | half-way |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| none (7 countries) | -6.236 | -1.59 | 2461 | 0.966 | 40 | +0.18 (-1.58/+0.95) | 36 | +0.09 | 7.0 | 6.2% | -0.07 | baseline (reproduces: yes) |
| CA | -10.805 | -2.58 | 2058 | 0.965 | 41 | +0.12 (-1.41/+0.62) | 37 | +0.08 | 2.0 | 9.6% | -0.09 | no |
| CH | -5.535 | -1.43 | 2059 | 0.959 | 41 | +0.35 (-1.25/+1.27) | 38 | -0.41 | 11.9 | 6.6% | -0.13 | no |
| DE | -4.230 | -0.94 | 2194 | 0.965 | 33 | +0.33 (-1.80/+1.14) | 34 | +0.11 | 20.1 | 5.8% | -0.01 | no |
| GB | -6.936 | -1.72 | 2058 | 0.971 | 41 | +0.38 (-1.14/+0.69) | 34 | -0.32 | 9.7 | 9.6% | -0.14 | no |
| JP | -6.640 | -1.33 | 2069 | 0.966 | 32 | -0.65 (-1.92/+0.56) | 32 | +0.06 | 13.5 | 8.9% | -0.02 | no |
| NO | -6.229 | -1.58 | 2270 | 0.967 | 41 | +0.09 (-1.47/+0.86) | 41 | -0.09 | 6.8 | 6.7% | -0.04 | no |
| SE | -5.258 | -1.21 | 2058 | 0.966 | 34 | +0.16 (-2.57/+1.11) | 36 | +0.15 | 14.2 | 7.1% | -0.06 | no |

Card's rule (half-way line t >= -0.796): **W66: no single country carries it**.

Secondary: X's rows dropped from the seven-country fit (dose and benchmark over all seven kept), and the exact FWL contribution of X's rows to the full b_y (contributions sum to -6.236; FWL b -6.236; fit b -6.236).

| X | b without X's rows | DK t | rows | shifted rank | FWL contrib. | share of b |
|---|---:|---:|---:|---:|---:|---:|
| CA | -9.360 | -2.23 | 2058 | 41 | +1.216 | -19% |
| CH | -5.174 | -1.34 | 2059 | 41 | -2.355 | 38% |
| DE | -4.435 | -1.04 | 2194 | 34 | -1.887 | 30% |
| GB | -6.801 | -1.80 | 2058 | 41 | -0.611 | 10% |
| JP | -6.275 | -1.36 | 2069 | 32 | -0.553 | 9% |
| NO | -6.129 | -1.60 | 2270 | 40 | -0.270 | 4% |
| SE | -5.448 | -1.37 | 2058 | 35 | -1.777 | 28% |

Without rows 2020-01 .. 2023-12: seven countries -1.972 | -0.48 | 2125; without CH as well -4.313 | -0.92 | 1771 (b | t | rows).

**Family (card): not Switzerland's alone** (W63: another country carries it (JP); W66: no single country carries it).
