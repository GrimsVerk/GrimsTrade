# gate-power-5: R1-scale power columns with the cured rows W97 and W102

Lane `gate-power-5` (card `research/cards/gate-power-5.md`). Post hoc; no count change. Power in %, lower of the mean-t and direct-Sharpe readings, pooled per-year IR. (a) bar 3.209; (b) c_own (real null, 20,000 draws); (c) R1's value max(c_own, c_syn), c_syn from 100,000 synthetic null draws.

## The two rows

| Gate | rows | years | c_own | c_syn | R1 value | IR at r 1%: mean-t / direct | (a) 0.15 / 0.30 | (b) 0.15 / 0.30 | **(c) 0.15 / 0.30** | grid | repro (r 1%, 4%) |
|---|---:|---:|---:|---:|---:|---|---|---|---|---|---|
| W97 | 944 | 78.7 | 3.44 | 3.41 | 3.44 | 0.37 / 0.14 | 11.3 / 37.0 | 8.3 / 31.6 | 8.3 / 31.6 | coarse | [0.526, 0.997] = [0.526, 0.997]: ok |
| W102 | 832 | 69.3 | 2.83 | 3.23 | 3.23 | 0.37 / 0.08 | 2.9 / 24.6 | 6.6 / 37.0 | 2.8 / 24.2 | coarse | [0.42, 1.0] = [0.42, 1.0]: ok |

## R1 aggregate (power-floor-1's deciding set), before and after

Before equals power-floor-1's recorded aggregate: True.

| | IR | rule | rows | rows >= 50% | median | expected passes |
|---|---:|---|---:|---:|---:|---:|
| before | 0.15 | (a) | 73 | 0 | 3.9 | 3.93 |
| before | 0.15 | (b) | 73 | 0 | 0.7 | 1.11 |
| before | 0.15 | (c) | 73 | 0 | 0.6 | 0.71 |
| before | 0.3 | (a) | 73 | 2 | 12.9 | 11.16 |
| before | 0.3 | (b) | 73 | 1 | 3.0 | 5.68 |
| before | 0.3 | (c) | 73 | 0 | 2.0 | 4.22 |
| after | 0.15 | (a) | 75 | 0 | 3.9 | 4.07 |
| after | 0.15 | (b) | 75 | 0 | 0.7 | 1.26 |
| after | 0.15 | (c) | 75 | 0 | 0.7 | 0.82 |
| after | 0.3 | (a) | 75 | 2 | 13.2 | 11.78 |
| after | 0.3 | (b) | 75 | 1 | 3.5 | 6.37 |
| after | 0.3 | (c) | 75 | 0 | 2.2 | 4.78 |

- Floor binds (after): 29 of 75; classes {'realistic': 0, 'moderate': 0, 'large only': 75}.
- SUMMARY figures (median 0.30 / 0.15, expected passes 0.30): before 2.0 / 0.6 / 4.2, after 2.2 / 0.7 / 4.8; moves at printed precision: True.

## gate-power-4's per-row aggregate line (per-row r scale; overstates pooled power)

Before equals gate-power-4's recorded line: True.

| | rows | median main-rule power at r 0 / 0.5 / 1 / 2 / 4% | expected passes r 0 / 0.5 / 1 / 2 / 4% | realistic / moderate / large only | size > 6% |
|---|---:|---|---|---|---:|
| before | 91 | 4.2 / 28.4 / 42.3 / 65.8 / 89.6 | 4.98 / 31.26 / 43.27 / 57.48 / 70.44 | 38 / 17 / 36 | 27 |
| after | 93 | 4.1 / 28.4 / 43.1 / 66.1 / 89.6 | 5.02 / 32.07 / 44.55 / 59.14 / 72.29 | 40 / 17 / 36 | 27 |
