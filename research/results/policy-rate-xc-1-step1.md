# policy-rate-xc-1 step 1 (c): power guard output (dose side only, no return read)

Output of `uv run python -I research/lib/policyratexc1_step1.py`, 2026-12-09. BIS WS_CBPOL (cite BIS); JKP location list only.

```
z = 3.205 (0.10 / 148)
JKP locations 95; with a BIS policy rate (own or euro) 57
--- dose months 1996-01..2025-09 (after the papers; train ends 2025-11-09)
hike flag (primary): markets 57, country-months 17988, mean per month 50.4, pairs 1594, mean pairwise corr 0.359, effective markets 2.69, median acf1 0.882, years 29.8, cap 1579, N_eff 80, power at IR 0.15/0.30/0.50 0.025 / 0.236 / 0.826
three-state (shown): markets 57, country-months 17988, mean per month 50.4, pairs 1596, mean pairwise corr 0.387, effective markets 2.51, median acf1 0.896, years 29.8, cap 1318, N_eff 75, power at IR 0.15/0.30/0.50 0.022 / 0.210 / 0.786
last change a cut (shown): markets 56, country-months 17948, mean per month 50.3, pairs 1539, mean pairwise corr 0.366, effective markets 2.64, median acf1 0.924, years 29.8, cap 1273, N_eff 79, power at IR 0.15/0.30/0.50 0.024 / 0.229 / 0.816
hike flag, month-demeaned (design with month effects): markets 57, country-months 17988, mean per month 50.4, pairs 1596, mean pairwise corr 0.021, effective markets 24.84, median acf1 0.840, years 29.8, cap 1858, N_eff 739, power at IR 0.15/0.30/0.50 0.716 / 1.000 / 1.000
hike flag, month-demeaned, euro members other than deu dropped: markets 38, country-months 12573, mean per month 35.2, pairs 703, mean pairwise corr -0.028, effective markets 622.37, median acf1 0.827, years 29.8, cap 1285, N_eff 1285, power at IR 0.15/0.30/0.50 0.962 / 1.000 / 1.000
participation ratio, raw hike flag: 4.71; N_eff 140; power 0.059 / 0.533 / 0.988
participation ratio, month-demeaned hike flag: 6.64; N_eff 197; power 0.105 / 0.758 / 1.000
--- dose months 1986-01..2025-09 (shown)
hike flag (primary): markets 57, country-months 20964, mean per month 43.9, pairs 1594, mean pairwise corr 0.348, effective markets 2.76, median acf1 0.875, years 39.8, cap 1754, N_eff 110, power at IR 0.15/0.30/0.50 0.040 / 0.383 / 0.950
three-state (shown): markets 57, country-months 20964, mean per month 43.9, pairs 1596, mean pairwise corr 0.370, effective markets 2.60, median acf1 0.894, years 39.8, cap 1618, N_eff 104, power at IR 0.15/0.30/0.50 0.037 / 0.353 / 0.934
last change a cut (shown): markets 56, country-months 20961, mean per month 43.9, pairs 1539, mean pairwise corr 0.352, effective markets 2.73, median acf1 0.910, years 39.8, cap 1809, N_eff 108, power at IR 0.15/0.30/0.50 0.039 / 0.377 / 0.947
hike flag, month-demeaned (design with month effects): markets 57, country-months 20964, mean per month 43.9, pairs 1596, mean pairwise corr 0.013, effective markets 28.43, median acf1 0.836, years 39.8, cap 2334, N_eff 1130, power at IR 0.15/0.30/0.50 0.928 / 1.000 / 1.000
hike flag, month-demeaned, euro members other than deu dropped: markets 38, country-months 14559, mean per month 30.5, pairs 703, mean pairwise corr -0.031, effective markets 402.52, median acf1 0.829, years 39.8, cap 1624, N_eff 1624, power at IR 0.15/0.30/0.50 0.992 / 1.000 / 1.000
participation ratio, raw hike flag: 5.26; N_eff 209; power 0.116 / 0.792 / 1.000
participation ratio, month-demeaned hike flag: 7.88; N_eff 313; power 0.228 / 0.956 / 1.000
--- earlier tests of fed-hiking's mechanism (US Fed dose; BIS US monthly as proxy of H.15 daily)
fed-hiking hike-and / hike-alone, train 1994-02..2025-10: markets 1, country-months 381, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.915, years 31.8, cap 17, N_eff 17, power at IR 0.15/0.30/0.50 0.004 / 0.020 / 0.096
hike-and@GSPC 1962-01..1993-01: markets 1, country-months 373, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.684, years 31.1, cap 70, N_eff 31, power at IR 0.15/0.30/0.50 0.008 / 0.049 / 0.266
deep-1 hike-and@idx 1962-01..2025-10: markets 1, country-months 766, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.795, years 63.8, cap 87, N_eff 64, power at IR 0.15/0.30/0.50 0.018 / 0.162 / 0.689
hike-and@N225 1966-01..2025-10: markets 1, country-months 718, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.815, years 59.8, cap 73, N_eff 60, power at IR 0.15/0.30/0.50 0.017 / 0.145 / 0.647
hike-and@FTSE 1985-01..2025-10: markets 1, country-months 490, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.888, years 40.8, cap 29, N_eff 29, power at IR 0.15/0.30/0.50 0.007 / 0.044 / 0.241
hike-and@GDAXI 1988-12..2025-10: markets 1, country-months 443, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.916, years 36.9, cap 19, N_eff 19, power at IR 0.15/0.30/0.50 0.005 / 0.024 / 0.121
hike-and@etf 2001-05..2025-10: markets 1, country-months 294, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.919, years 24.5, cap 12, N_eff 12, power at IR 0.15/0.30/0.50 0.003 / 0.013 / 0.058
hike-and@coin 2017-08..2025-10: markets 1, country-months 99, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.881, years 8.2, cap 6, N_eff 6, power at IR 0.15/0.30/0.50 0.002 / 0.006 / 0.020
```

## Corrected 2026-12-09 ~04:20 UTC (after the first complete gate launch came out NaN)

53 BIS monthly cells are the string "NaN" (AR 2001-x, HR 2017-2022). Python read them as float NaN; the hike rule then gave 0 there. The corrected loader skips them (missing). Dose-only rerun, same script; the guard figure moves from 0.758 to 0.759 (IR 0.30, month-demeaned, participation ratio); every other figure by at most 0.003.

```
z = 3.205 (0.10 / 148)
JKP locations 95; with a BIS policy rate (own or euro) 57
--- dose months 1996-01..2025-09 (after the papers; train ends 2025-11-09)
hike flag (primary): markets 57, country-months 17921, mean per month 50.2, pairs 1593, mean pairwise corr 0.361, effective markets 2.68, median acf1 0.882, years 29.8, cap 1554, N_eff 80, power at IR 0.15/0.30/0.50 0.025 / 0.234 / 0.823
three-state (shown): markets 57, country-months 17921, mean per month 50.2, pairs 1595, mean pairwise corr 0.387, effective markets 2.51, median acf1 0.896, years 29.8, cap 1286, N_eff 75, power at IR 0.15/0.30/0.50 0.022 / 0.210 / 0.786
last change a cut (shown): markets 56, country-months 17895, mean per month 50.1, pairs 1539, mean pairwise corr 0.367, effective markets 2.63, median acf1 0.924, years 29.8, cap 1332, N_eff 78, power at IR 0.15/0.30/0.50 0.024 / 0.228 / 0.814
hike flag, month-demeaned (design with month effects): markets 57, country-months 17921, mean per month 50.2, pairs 1595, mean pairwise corr 0.021, effective markets 24.93, median acf1 0.840, years 29.8, cap 1853, N_eff 742, power at IR 0.15/0.30/0.50 0.718 / 1.000 / 1.000
hike flag, month-demeaned, euro members other than deu dropped: markets 38, country-months 12571, mean per month 35.2, pairs 703, mean pairwise corr -0.028, effective markets 623.29, median acf1 0.827, years 29.8, cap 1281, N_eff 1281, power at IR 0.15/0.30/0.50 0.961 / 1.000 / 1.000
participation ratio, raw hike flag: 4.73; N_eff 141; power 0.060 / 0.536 / 0.989
participation ratio, month-demeaned hike flag: 6.65; N_eff 198; power 0.106 / 0.759 / 1.000
--- dose months 1986-01..2025-09 (shown)
hike flag (primary): markets 57, country-months 20897, mean per month 43.8, pairs 1593, mean pairwise corr 0.349, effective markets 2.74, median acf1 0.875, years 39.8, cap 1731, N_eff 109, power at IR 0.15/0.30/0.50 0.040 / 0.381 / 0.949
three-state (shown): markets 57, country-months 20897, mean per month 43.8, pairs 1595, mean pairwise corr 0.370, effective markets 2.60, median acf1 0.894, years 39.8, cap 1588, N_eff 103, power at IR 0.15/0.30/0.50 0.037 / 0.352 / 0.934
last change a cut (shown): markets 56, country-months 20908, mean per month 43.8, pairs 1539, mean pairwise corr 0.353, effective markets 2.72, median acf1 0.910, years 39.8, cap 1865, N_eff 108, power at IR 0.15/0.30/0.50 0.039 / 0.375 / 0.946
hike flag, month-demeaned (design with month effects): markets 57, country-months 20897, mean per month 43.8, pairs 1595, mean pairwise corr 0.013, effective markets 28.53, median acf1 0.836, years 39.8, cap 2329, N_eff 1134, power at IR 0.15/0.30/0.50 0.930 / 1.000 / 1.000
hike flag, month-demeaned, euro members other than deu dropped: markets 38, country-months 14557, mean per month 30.5, pairs 703, mean pairwise corr -0.031, effective markets 403.36, median acf1 0.829, years 39.8, cap 1620, N_eff 1620, power at IR 0.15/0.30/0.50 0.991 / 1.000 / 1.000
participation ratio, raw hike flag: 5.29; N_eff 210; power 0.117 / 0.795 / 1.000
participation ratio, month-demeaned hike flag: 7.90; N_eff 314; power 0.228 / 0.957 / 1.000
--- earlier tests of fed-hiking's mechanism (US Fed dose; BIS US monthly as proxy of H.15 daily)
fed-hiking hike-and / hike-alone, train 1994-02..2025-10: markets 1, country-months 381, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.915, years 31.8, cap 17, N_eff 17, power at IR 0.15/0.30/0.50 0.004 / 0.020 / 0.096
hike-and@GSPC 1962-01..1993-01: markets 1, country-months 373, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.684, years 31.1, cap 70, N_eff 31, power at IR 0.15/0.30/0.50 0.008 / 0.049 / 0.266
deep-1 hike-and@idx 1962-01..2025-10: markets 1, country-months 766, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.795, years 63.8, cap 87, N_eff 64, power at IR 0.15/0.30/0.50 0.018 / 0.162 / 0.689
hike-and@N225 1966-01..2025-10: markets 1, country-months 718, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.815, years 59.8, cap 73, N_eff 60, power at IR 0.15/0.30/0.50 0.017 / 0.145 / 0.647
hike-and@FTSE 1985-01..2025-10: markets 1, country-months 490, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.888, years 40.8, cap 29, N_eff 29, power at IR 0.15/0.30/0.50 0.007 / 0.044 / 0.241
hike-and@GDAXI 1988-12..2025-10: markets 1, country-months 443, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.916, years 36.9, cap 19, N_eff 19, power at IR 0.15/0.30/0.50 0.005 / 0.024 / 0.121
hike-and@etf 2001-05..2025-10: markets 1, country-months 294, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.919, years 24.5, cap 12, N_eff 12, power at IR 0.15/0.30/0.50 0.003 / 0.013 / 0.058
hike-and@coin 2017-08..2025-10: markets 1, country-months 99, mean per month 1.0, pairs 0, mean pairwise corr 1.000, effective markets 1.00, median acf1 0.881, years 8.2, cap 6, N_eff 6, power at IR 0.15/0.30/0.50 0.002 / 0.006 / 0.020
```
