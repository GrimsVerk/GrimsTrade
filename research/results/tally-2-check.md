# tally-2: checks before any rate, 2026-12-07 15:05 UTC

## Check 2: real t of each loaded design against the recorded t

| Design | rows | first quarter offset | real t (vectorised) | recorded | ok |
|---|---:|---:|---:|---:|---|
| W53 | 3,114 | 0 | -2.7122 | -2.712 | yes |
| W54 | 3,077 | 0 | -1.2010 | -1.201 | yes |
| W55 | 2,500 | 20 | -1.3673 | -1.367 | yes |
| W56 | 2,615 | 119 | -2.2378 | -2.238 | yes |
| W59 | 3,030 | 84 | -0.2294 | -0.229 | yes |

## Check 3: pooled dose correlation, real against the mean of 200 joint draws (5-95%)

| Pair | real | joint draws mean | 5-95% | abs diff <= 0.10 |
|---|---:|---:|---|---|
| W53-W54 | +0.408 | +0.330 | +0.16 to +0.46 | yes |
| W53-W55 | +0.108 | +0.089 | -0.01 to +0.18 | yes |
| W53-W56 | +0.411 | +0.309 | +0.19 to +0.42 | NO |
| W53-W59 | +0.028 | +0.020 | -0.04 to +0.08 | yes |
| W54-W55 | +0.135 | +0.133 | +0.03 to +0.26 | yes |
| W54-W56 | +0.164 | +0.137 | +0.04 to +0.23 | yes |
| W54-W59 | -0.021 | -0.021 | -0.07 to +0.04 | yes |
| W55-W56 | +0.666 | +0.435 | +0.35 to +0.52 | NO |
| W55-W59 | +0.137 | +0.085 | +0.02 to +0.14 | yes |
| W56-W59 | +0.033 | +0.009 | -0.03 to +0.05 | yes |

All pass: **NO**.
