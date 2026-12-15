# p1-joint-null-2: the filtered P1 equity index's timing against joint nulls

Card: `cards/p1-joint-null-2.md`. Written by `lib/p1jointnull2.py`. Data: private dataset P1 (London equities 1869-1926; raw data never committed). Index: p1-stale-ownvol-1's (pairs with both ends traded, A4z fill; base = unfiltered A4z). Nulls: p1-joint-null-1's (JAR1 seed 20, JBB seed 21; AR1 seed 0, BB seed 1 as the record). G = fall-weighted timing gap, G_cl = cluster-weighted gap; p = share of worlds with the statistic at least the observed; p_J = larger of JAR1 and JBB.

## Verdict (card rules, kill-only)

- Plumbing: observed G +0.277, G_cl +0.269, p_boot_cl 0.000; record's nulls p G 0.000 / 0.000, p G_cl 0.001 / 0.001: reproduce #571.
- Validity (JBB median falls a cluster above BB's): False.
- Robust index, d 20%: p_J G 0.001, p_J G_cl 0.001, p_boot_cl 0.000. Joint verdict: Holds, timing beyond autocorrelation; record: Holds, timing beyond autocorrelation; final (weaker): **Holds, timing beyond autocorrelation**. Wording outcome by the p rule (A); **validity check failed: no wording change** (card).
- Description, robust (both ends traded), d 25%: p_J G 0.006, p_J G_cl 0.010 (no verdict change).
- Description, base-A4z (unfiltered), d 20%: p_J G 0.002, p_J G_cl 0.012 (no verdict change).

## Summary

| Run | d | Falls / clusters (largest share) | G | p_J G (JAR1 / JBB) | G_cl | p_J G_cl (JAR1 / JBB) | Record's nulls p G / p G_cl (AR1 / BB) | p_boot_cl |
|---|---:|---|---:|---|---:|---|---|---:|
| robust (both ends traded), d 20% (deciding) | 20% | 44 / 13 (0.34) | +0.277 | **0.001** (0.000 / 0.001) | +0.269 | **0.001** (0.000 / 0.001) | 0.000 / 0.000 ; 0.001 / 0.001 | 0.000 |
| robust (both ends traded), d 25% | 25% | 30 / 9 (0.33) | +0.289 | **0.006** (0.002 / 0.006) | +0.270 | **0.010** (0.006 / 0.010) | see record | 0.000 |
| base-A4z (unfiltered), d 20% | 20% | 34 / 9 (0.32) | +0.278 | **0.002** (0.001 / 0.002) | +0.225 | **0.012** (0.008 / 0.012) | see record | 0.002 |

## Null distributions and clustering in the worlds

### robust (both ends traded), d 20% (deciding)

Observed: G +0.277, G_cl +0.269, 44 falls in 13 linked clusters (3.38 a cluster), largest cluster 34% of the falls; clusters with I > 0: 13 of 13.

| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / clusters | Median falls a cluster | Median largest-cluster share | Joint share of segment-months |
|---|---|---:|---|---:|---|---:|---:|---:|
| AR1, per segment (record) | +0.089 (+0.024 to +0.155) | 0.000 | +0.066 (-0.048 to +0.162) | 0.001 | 51 / 11 | 4.45 | 0.28 | - |
| BB, per segment (record) | +0.093 (+0.017 to +0.165) | 0.000 | +0.073 (-0.043 to +0.176) | 0.001 | 41 / 11 | 3.63 | 0.27 | - |
| JAR1, joint | +0.085 (+0.016 to +0.157) | 0.000 | +0.047 (-0.056 to +0.143) | 0.000 | 50 / 13 | 3.77 | 0.24 | - |
| JBB, joint | +0.092 (+0.005 to +0.183) | 0.001 | +0.061 (-0.065 to +0.169) | 0.001 | 40 / 12 | 3.40 | 0.26 | 0.80 |

### robust (both ends traded), d 25%

Observed: G +0.289, G_cl +0.270, 30 falls in 9 linked clusters (3.33 a cluster), largest cluster 33% of the falls; clusters with I > 0: 9 of 9.

| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / clusters | Median falls a cluster | Median largest-cluster share | Joint share of segment-months |
|---|---|---:|---|---:|---|---:|---:|---:|
| JAR1, joint | +0.123 (+0.030 to +0.212) | 0.002 | +0.095 (-0.024 to +0.206) | 0.006 | 30 / 10 | 2.89 | 0.27 | - |
| JBB, joint | +0.123 (+0.010 to +0.231) | 0.006 | +0.106 (-0.036 to +0.223) | 0.010 | 23 / 9 | 2.57 | 0.29 | 0.80 |

### base-A4z (unfiltered), d 20%

Observed: G +0.278, G_cl +0.225, 34 falls in 9 linked clusters (3.78 a cluster), largest cluster 32% of the falls; clusters with I > 0: 9 of 9.

| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / clusters | Median falls a cluster | Median largest-cluster share | Joint share of segment-months |
|---|---|---:|---|---:|---|---:|---:|---:|
| JAR1, joint | +0.109 (+0.021 to +0.186) | 0.001 | +0.066 (-0.044 to +0.170) | 0.008 | 36 / 13 | 2.91 | 0.25 | - |
| JBB, joint | +0.097 (+0.001 to +0.201) | 0.002 | +0.067 (-0.058 to +0.191) | 0.012 | 28 / 11 | 2.50 | 0.26 | 0.81 |

