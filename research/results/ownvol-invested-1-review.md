# ownvol-invested-1, post-review run (tables)

Written by `lib/ownvolinv1.py --review` after the PR review. US frames: a week is invested only if a position was held on a session day (the card's rule; the first run counted the weekend after a Friday entry). The six: weekday-only flag, a check (the six's own definition is unchanged). Weeks whose flag changes: {'US (1926-2025)': 55, 'six': 12}.

### US-A (1930-07-01 .. 1993-12-31, 25 deciding crash windows)

| Book | Mean share | Sharpe | Max DD | Max DD / share | Crash loss | Loss / share | Crash + rebound | Calm excess a year | Turnover |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `slow-d X` | 0.756 | 0.794 | 32.2% | 0.426 | 1.488 | 1.967 | -0.605 | 9.74% | 0.22 |
| `inv52 X` | 0.770 | 0.700 | 35.1% | 0.456 | 1.738 | 2.257 | -0.951 | 9.81% | 0.14 |
| `inv-cal X` | 0.770 | 0.702 | 37.8% | 0.491 | 1.789 | 2.325 | -1.041 | 10.06% | 0.21 |
| `slow-d C` | 0.660 | 0.802 | 19.5% | 0.296 | 1.106 | 1.676 | -0.349 | 8.00% | 0.24 |
| `inv52 C` | 0.660 | 0.690 | 22.6% | 0.343 | 1.316 | 1.995 | -0.705 | 7.98% | 0.17 |

| Pair | d | SE | d / SE |
|---|---:|---:|---:|
| inv52 X - slow-d X | -0.094 | 0.031 | -3.03 |
| inv-cal X - slow-d X | -0.092 | 0.032 | -2.89 |
| inv52 C - slow-d C | -0.113 | 0.043 | -2.63 |

### US-B (1994-01-01 .. 2025-10-31, 14 deciding crash windows)

| Book | Mean share | Sharpe | Max DD | Max DD / share | Crash loss | Loss / share | Crash + rebound | Calm excess a year | Turnover |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `slow-d X` | 0.616 | 0.636 | 13.5% | 0.219 | 0.723 | 1.174 | -0.348 | 8.62% | 0.22 |
| `inv52 X` | 0.617 | 0.613 | 16.3% | 0.264 | 0.855 | 1.385 | -0.424 | 9.33% | 0.20 |
| `inv-cal X` | 0.616 | 0.610 | 16.0% | 0.260 | 0.849 | 1.378 | -0.425 | 9.26% | 0.26 |
| `slow-d C` | 0.660 | 0.643 | 14.6% | 0.221 | 0.794 | 1.203 | -0.387 | 9.36% | 0.22 |
| `inv52 C` | 0.660 | 0.604 | 17.5% | 0.265 | 0.938 | 1.421 | -0.475 | 9.94% | 0.21 |

| Pair | d | SE | d / SE |
|---|---:|---:|---:|
| inv52 X - slow-d X | -0.023 | 0.037 | -0.62 |
| inv-cal X - slow-d X | -0.026 | 0.031 | -0.82 |
| inv52 C - slow-d C | -0.039 | 0.034 | -1.16 |

### six weekdays (1997-02-01 .. 2025-10-31, 5 deciding crash windows)

| Book | Mean share | Sharpe | Max DD | Max DD / share | Crash loss | Loss / share | Crash + rebound | Calm excess a year | Turnover |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `slow-d X` | 0.620 | 1.028 | 11.8% | 0.191 | 0.251 | 0.405 | +0.001 | 10.04% | 0.22 |
| `inv52 X` | 0.611 | 1.049 | 13.7% | 0.224 | 0.282 | 0.462 | -0.005 | 11.10% | 0.22 |
| `inv-cal X` | 0.629 | 1.048 | 13.2% | 0.209 | 0.273 | 0.434 | +0.002 | 10.97% | 0.21 |
| `slow-d C` | 0.660 | 1.061 | 12.8% | 0.194 | 0.278 | 0.422 | -0.001 | 11.12% | 0.22 |
| `inv52 C` | 0.660 | 1.068 | 15.9% | 0.240 | 0.341 | 0.516 | -0.019 | 12.75% | 0.20 |

| Pair | d | SE | d / SE |
|---|---:|---:|---:|
| inv52 X - slow-d X | +0.020 | 0.028 | +0.71 |
| inv-cal X - slow-d X | +0.020 | 0.017 | +1.17 |
| inv52 C - slow-d C | +0.007 | 0.030 | +0.24 |

Mechanism (as in the main tables): re-entries, days the sigmas differ, median inv52 / sigma52, days in phase, fv/sigma (slow-d / inv52 / inv-cal) in phase and other, share slow-d / inv52 in phase and other.

| Set | Re-entries | Differ | inv52 / s52 | Phase days | fv/sigma, phase | fv/sigma, other | Share, phase | Share, other |
|---|---:|---:|---:|---:|---|---|---|---|
| US-A | 28 | 54.9% | 1.29 | 21.5% | 1.35 / 0.75 / 0.83 | 0.89 / 0.84 / 0.86 | 0.86 / 0.73 | 0.72 / 0.82 |
| US-B | 8 | 50.4% | 1.14 | 12.8% | 1.07 / 0.80 / 0.85 | 1.01 / 0.99 / 1.00 | 0.72 / 0.57 | 0.57 / 0.67 |
| six weekdays | 6 | 21.1% | 1.84 | 9.1% | 1.55 / 0.42 / 1.03 | 1.03 / 1.00 / 1.02 | 0.82 / 0.46 | 0.59 / 0.66 |
