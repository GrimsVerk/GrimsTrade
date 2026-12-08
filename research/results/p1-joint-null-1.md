# p1-joint-null-1: the P1 insurance timing verdicts against joint nulls

Card: `cards/p1-joint-null-1.md`. Written by `lib/p1jointnull1.py`. Data: private dataset P1 (bond pool of p1-bonds-1, equity pool of p1-stocks-1; raw data never committed). G = fall-weighted timing gap, G_cl = cluster-weighted gap; p = share of worlds with the statistic at least the observed; p_J = larger of JAR1 and JBB.

## Summary

| Run | d | Falls / clusters (largest share) | G | p_J G (JAR1 / JBB) | G_cl | p_J G_cl (JAR1 / JBB) | Record's nulls p G / p G_cl (AR1 / BB) | p_boot_cl |
|---|---:|---|---:|---|---:|---|---|---:|
| Bonds primary | 20% | 41 / 13 (0.34) | +0.286 | **0.000** (0.000 / 0.000) | +0.245 | **0.000** (0.000 / 0.000) | 0.000 / 0.000 ; 0.002 / 0.009 | 0.004 |
| Bonds check 2: price only (d 15%) | 15% | 79 / 10 (0.29) | +0.227 | **0.000** (0.000 / 0.000) | +0.056 | **0.130** (0.042 / 0.130) | see record | 0.278 |
| Bonds check 7: signal one month older | 20% | 41 / 13 (0.34) | +0.297 | **0.000** (0.000 / 0.000) | +0.282 | **0.000** (0.000 / 0.000) | see record | 0.000 |
| Stocks primary | 25% | 27 / 10 (0.33) | +0.280 | **0.028** (0.016 / 0.028) | +0.224 | **0.092** (0.081 / 0.092) | 0.010 / 0.018 ; 0.093 / 0.108 | 0.002 |
| Stocks check 6a: d = 20% | 20% | 34 / 9 (0.32) | +0.278 | **0.002** (0.001 / 0.002) | +0.225 | **0.013** (0.008 / 0.013) | see record | 0.002 |
| Stocks check 7: signal one month older | 25% | 27 / 10 (0.33) | +0.235 | **0.036** (0.009 / 0.036) | +0.174 | **0.119** (0.068 / 0.119) | see record | 0.012 |

## Null distributions and clustering in the worlds

### Bonds primary

Observed: G +0.286, G_cl +0.245, 41 falls in 13 linked clusters (3.15 a cluster), largest cluster 34% of the falls; clusters with I > 0: 12 of 13.

| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / clusters | Median falls a cluster | Median largest-cluster share | Joint share of segment-months |
|---|---|---:|---|---:|---|---:|---:|---:|
| AR1, per segment (record) | +0.049 (-0.021 to +0.124) | 0.000 | +0.037 (-0.068 to +0.142) | 0.002 | 40 / 14 | 2.79 | 0.28 | - |
| BB, per segment (record) | +0.061 (-0.024 to +0.157) | 0.000 | +0.060 (-0.051 to +0.180) | 0.009 | 33 / 16 | 1.95 | 0.25 | - |
| JAR1, joint | +0.048 (-0.031 to +0.125) | 0.000 | +0.016 (-0.081 to +0.116) | 0.000 | 40 / 15 | 2.71 | 0.26 | - |
| JBB, joint | +0.063 (-0.031 to +0.164) | 0.000 | +0.039 (-0.073 to +0.155) | 0.000 | 33 / 15 | 2.12 | 0.23 | 0.79 |

### Bonds check 2: price only (d 15%)

Observed: G +0.227, G_cl +0.056, 79 falls in 10 linked clusters (7.90 a cluster), largest cluster 29% of the falls; clusters with I > 0: 9 of 10.

| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / clusters | Median falls a cluster | Median largest-cluster share | Joint share of segment-months |
|---|---|---:|---|---:|---|---:|---:|---:|
| JAR1, joint | -0.028 (-0.081 to +0.025) | 0.000 | -0.078 (-0.213 to +0.051) | 0.042 | 94 / 8 | 12.00 | 0.35 | - |
| JBB, joint | -0.006 (-0.080 to +0.067) | 0.000 | -0.048 (-0.182 to +0.103) | 0.130 | 67 / 8 | 8.71 | 0.37 | 0.79 |

### Bonds check 7: signal one month older

Observed: G +0.297, G_cl +0.282, 41 falls in 13 linked clusters (3.15 a cluster), largest cluster 34% of the falls; clusters with I > 0: 12 of 13.

| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / clusters | Median falls a cluster | Median largest-cluster share | Joint share of segment-months |
|---|---|---:|---|---:|---|---:|---:|---:|
| JAR1, joint | +0.022 (-0.054 to +0.098) | 0.000 | -0.013 (-0.106 to +0.096) | 0.000 | 40 / 15 | 2.71 | 0.26 | - |
| JBB, joint | +0.025 (-0.064 to +0.121) | 0.000 | -0.000 (-0.098 to +0.120) | 0.000 | 32 / 15 | 2.12 | 0.23 | 0.79 |

### Stocks primary

Observed: G +0.280, G_cl +0.224, 27 falls in 10 linked clusters (2.70 a cluster), largest cluster 33% of the falls; clusters with I > 0: 10 of 10.

| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / clusters | Median falls a cluster | Median largest-cluster share | Joint share of segment-months |
|---|---|---:|---|---:|---|---:|---:|---:|
| AR1, per segment (record) | +0.141 (+0.045 to +0.246) | 0.010 | +0.133 (+0.007 to +0.246) | 0.093 | 21 / 10 | 2.18 | 0.26 | - |
| BB, per segment (record) | +0.135 (+0.026 to +0.249) | 0.018 | +0.127 (-0.012 to +0.253) | 0.108 | 16 / 9 | 1.83 | 0.27 | - |
| JAR1, joint | +0.136 (+0.030 to +0.241) | 0.016 | +0.118 (-0.021 to +0.236) | 0.081 | 21 / 9 | 2.20 | 0.27 | - |
| JBB, joint | +0.129 (+0.001 to +0.252) | 0.028 | +0.109 (-0.043 to +0.246) | 0.092 | 16 / 8 | 2.00 | 0.29 | 0.81 |

### Stocks check 6a: d = 20%

Observed: G +0.278, G_cl +0.225, 34 falls in 9 linked clusters (3.78 a cluster), largest cluster 32% of the falls; clusters with I > 0: 9 of 9.

| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / clusters | Median falls a cluster | Median largest-cluster share | Joint share of segment-months |
|---|---|---:|---|---:|---|---:|---:|---:|
| JAR1, joint | +0.109 (+0.021 to +0.187) | 0.001 | +0.066 (-0.045 to +0.171) | 0.008 | 36 / 13 | 2.91 | 0.25 | - |
| JBB, joint | +0.097 (+0.001 to +0.201) | 0.002 | +0.067 (-0.058 to +0.191) | 0.013 | 28 / 11 | 2.50 | 0.26 | 0.81 |

### Stocks check 7: signal one month older

Observed: G +0.235, G_cl +0.174, 27 falls in 10 linked clusters (2.70 a cluster), largest cluster 33% of the falls; clusters with I > 0: 10 of 10.

| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / clusters | Median falls a cluster | Median largest-cluster share | Joint share of segment-months |
|---|---|---:|---|---:|---|---:|---:|---:|
| JAR1, joint | +0.076 (-0.028 to +0.184) | 0.009 | +0.056 (-0.067 to +0.183) | 0.068 | 21 / 9 | 2.22 | 0.27 | - |
| JBB, joint | +0.084 (-0.046 to +0.222) | 0.036 | +0.072 (-0.089 to +0.223) | 0.119 | 16 / 8 | 2.00 | 0.29 | 0.81 |

## Verdicts (card rules, kill-only)

- Validity (JBB median falls a cluster above BB's): bonds True, stocks True.
- Bonds: p_J G 0.000, p_J G_cl 0.000, p_boot_cl 0.004. Card rule (G only): Holds, timing beyond autocorrelation; final (weaker of record and joint): **Holds, timing beyond autocorrelation**. Wording outcome **(A)**.
- Stocks: p_J G 0.028, p_J G_cl 0.092, p_boot_cl 0.002. Card rule: In between; final: **Holds only as lower exposure**. Per-fall clause stays; check 6a joint p G 0.002 / G_cl 0.013.

