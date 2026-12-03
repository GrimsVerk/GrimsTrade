# dk-smallt-1: size and power of small-T corrections for the DK t, 2026-12-03 03:30 UTC

2,000 draws per cell (Monte Carlo SE 0.49 points at 5%); nested S cells 500 draws x 399 surrogates. Two-sided, nominal 5%. Size labels (card): keeps <= 6.0, edge, mis-sized >= 7.3, conservative <= 3.5. Power at beta = 2.8 x the cell's null SD of b (a test knowing that SD: 80%); SA = size-adjusted (|t| above the cell's own null 95% |t|).

## W38 (T 30, L 2, b 0.100; critical |t|: t2 2.000, FB 2.243, FBs 2.230, T1 2.045, Tk 2.060)

Alignment check (S draws vs the real dose, pooled within-market correlation): median -0.014, max abs 0.570; draws with abs corr >= 0.95: 0 (none dropped if 0).

Size (% rejecting under the null; bold: mis-sized, >= 7.3%):

| cell | t2 | z | FB | FBs | T1 | Tk | WB | null SD of t | null 95% abs t |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S-O1 | **10.3** | **11.2** | **7.3** | **7.4** | **9.6** | **9.3** | 5.9 | 1.25 | 2.47 |
| S-O2 | **12.9** | **14.0** | **8.6** | **8.9** | **12.0** | **11.7** | **7.3** | 1.34 | 2.60 |
| S-O0 | **18.3** | **19.1** | **12.9** | **13.2** | **17.3** | **16.9** | **11.4** | 1.47 | 2.89 |
| I-O1 | **8.4** | **9.2** | 5.8 | 5.9 | **8.0** | **7.7** | 5.2 | 1.15 | 2.34 |
| I-O2 | **10.2** | **10.9** | 7.0 | 7.2 | **9.8** | **9.8** | 6.7 | 1.22 | 2.48 |
| I-O0 | **9.6** | **10.0** | 6.7 | 6.8 | **9.0** | **8.6** | 6.4 | 1.20 | 2.40 |

Power (% at the planted effect) and size-adjusted power SA:

| cell | t2 | z | FB | FBs | T1 | Tk | WB | SA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S-O1 | 84.8 | 85.9 | 80.2 | 80.5 | 83.9 | 83.5 | 74.5 | 74.6 |
| S-O2 | 86.2 | 86.7 | 81.8 | 82.0 | 85.2 | 85.0 | 78.4 | 74.4 |
| S-O0 | 90.3 | 90.8 | 87.3 | 87.4 | 89.8 | 89.6 | 84.0 | 76.4 |
| I-O1 | 82.2 | 83.0 | 75.9 | 76.2 | 81.1 | 80.7 | 74.2 | 74.0 |
| I-O2 | 83.9 | 84.6 | 78.8 | 79.0 | 82.7 | 82.3 | 77.1 | 72.0 |
| I-O0 | 83.9 | 84.5 | 77.5 | 78.0 | 83.0 | 82.5 | 76.1 | 73.3 |

Corrections keeping size in the four synthetic cells: FB 1 of 4, T1 0 of 4, Tk 0 of 4, WB 2 of 4. **Best correction: WB**; its labels: S-O1 keeps, S-O2 mis-sized, S-O0 mis-sized, I-O1 keeps, I-O2 edge, I-O0 edge.

Power minus SA, points (card: a cost when SA is more than 5 points above a correction that keeps size; a positive value in a cell where the test is oversized is size, not power): FB: S-O1 +5.6, S-O2 +7.4, I-O1 +2.0, I-O2 +6.8; T1: S-O1 +9.3, S-O2 +10.8, I-O1 +7.2, I-O2 +10.7; Tk: S-O1 +9.0, S-O2 +10.5, I-O1 +6.7, I-O2 +10.3; WB: S-O1 -0.1, S-O2 +4.0, I-O1 +0.2, I-O2 +5.1.

Nested S cells (first 500 draws): S-null kill condition SK alone and with the best correction (size %, power %):

| cell | WB size (500) | SK size | WB AND SK size | WB power | SK power | WB AND SK power | cost of SK on top |
|---|---:|---:|---:|---:|---:|---:|---|
| S-O1 | 6.6 | 6.0 (keeps) | 4.8 | 74.6 | 74.2 | 72.0 | +2.6 |
| S-O2 | 6.2 | 3.6 (keeps) | 3.4 | 80.6 | 75.0 | 73.8 | +6.8 (over the line) |
| S-O0 | 11.4 | 5.2 (keeps) | 5.2 | 84.6 | 77.4 | 76.4 | +8.2 (over the line) |

**Is the S-null kill condition still needed on top of WB? yes** (card: yes if the best correction is mis-sized in S-O0 or S-O2; no if it keeps size in all three S cells; else partly).

## W39 (T 88, L 2, b 0.034; critical |t|: t2 2.000, FB 2.050, FBs 2.043, T1 1.988, Tk 1.989)

Alignment check (S draws vs the real dose, pooled within-market correlation): median -0.008, max abs 0.677; draws with abs corr >= 0.95: 0 (none dropped if 0).

Size (% rejecting under the null; bold: mis-sized, >= 7.3%):

| cell | t2 | z | FB | FBs | T1 | Tk | WB | null SD of t | null 95% abs t |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S-O1 | 6.3 | 6.8 | 5.6 | 5.7 | 6.5 | 6.4 | 4.9 | 1.07 | 2.10 |
| S-O2 | **12.7** | **13.4** | **11.7** | **11.7** | **12.7** | **12.7** | **10.8** | 1.31 | 2.62 |
| S-O0 | 5.1 | 5.5 | 4.7 | 4.7 | 5.2 | 5.2 | 3.9 | 1.04 | 2.00 |
| I-O1 | 6.0 | 6.5 | 5.4 | 5.6 | 6.2 | 6.2 | 5.5 | 1.06 | 2.08 |
| I-O2 | 5.3 | 5.9 | 4.8 | 4.8 | 5.5 | 5.4 | 4.8 | 1.06 | 2.01 |
| I-O0 | 5.9 | 6.2 | 5.1 | 5.1 | 5.9 | 5.9 | 4.5 | 1.06 | 2.06 |

Power (% at the planted effect) and size-adjusted power SA:

| cell | t2 | z | FB | FBs | T1 | Tk | WB | SA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S-O1 | 80.7 | 81.5 | 79.5 | 79.7 | 81.0 | 81.0 | 77.3 | 78.5 |
| S-O2 | 88.8 | 89.3 | 88.3 | 88.4 | 88.9 | 88.9 | 87.0 | 76.6 |
| S-O0 | 78.0 | 79.2 | 76.7 | 77.0 | 78.5 | 78.4 | 73.6 | 78.0 |
| I-O1 | 79.5 | 80.6 | 78.0 | 78.0 | 79.9 | 79.8 | 77.3 | 77.5 |
| I-O2 | 81.0 | 82.2 | 79.8 | 79.9 | 81.2 | 81.2 | 79.5 | 80.8 |
| I-O0 | 80.5 | 81.5 | 79.0 | 79.2 | 80.7 | 80.7 | 78.0 | 78.5 |

Corrections keeping size in the four synthetic cells: FB 3 of 4, T1 1 of 4, Tk 1 of 4, WB 3 of 4. **Best correction: FB**; its labels: S-O1 keeps, S-O2 mis-sized, S-O0 keeps, I-O1 keeps, I-O2 keeps, I-O0 keeps.

Power minus SA, points (card: a cost when SA is more than 5 points above a correction that keeps size; a positive value in a cell where the test is oversized is size, not power): FB: S-O1 +1.0, S-O2 +11.7, I-O1 +0.5, I-O2 -0.9; T1: S-O1 +2.5, S-O2 +12.3, I-O1 +2.4, I-O2 +0.4; Tk: S-O1 +2.5, S-O2 +12.3, I-O1 +2.3, I-O2 +0.4; WB: S-O1 -1.2, S-O2 +10.4, I-O1 -0.2, I-O2 -1.3.

Nested S cells (first 500 draws): S-null kill condition SK alone and with the best correction (size %, power %):

| cell | FB size (500) | SK size | FB AND SK size | FB power | SK power | FB AND SK power | cost of SK on top |
|---|---:|---:|---:|---:|---:|---:|---|
| S-O1 | 7.0 | 6.4 (keeps) | 5.4 | 80.4 | 74.2 | 73.2 | +7.2 (over the line) |
| S-O2 | 11.4 | 6.0 (keeps) | 6.0 | 87.4 | 77.6 | 77.6 | +9.8 (over the line) |
| S-O0 | 5.6 | 5.8 (keeps) | 5.6 | 75.4 | 70.4 | 69.8 | +5.6 (over the line) |

**Is the S-null kill condition still needed on top of FB? yes** (card: yes if the best correction is mis-sized in S-O0 or S-O2; no if it keeps size in all three S cells; else partly).

## W53 (T 187, L 6, b 0.037; critical |t|: t2 2.000, FB 2.059, FBs 2.050, T1 1.973, Tk 1.973)

Alignment check (S draws vs the real dose, pooled within-market correlation): median -0.010, max abs 0.822; draws with abs corr >= 0.95: 0 (none dropped if 0).

Size (% rejecting under the null; bold: mis-sized, >= 7.3%):

| cell | t2 | z | FB | FBs | T1 | Tk | WB | null SD of t | null 95% abs t |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S-O1 | **7.3** | **8.0** | 6.5 | 6.6 | **7.8** | **7.8** | 5.7 | 1.11 | 2.16 |
| S-O2 | **9.2** | **9.7** | **8.2** | **8.2** | **9.5** | **9.5** | **7.4** | 1.21 | 2.40 |
| S-O0 | **32.8** | **34.1** | **30.9** | **31.1** | **33.6** | **33.6** | **29.8** | 1.90 | 3.49 |
| I-O1 | 5.9 | 6.6 | 5.1 | 5.2 | 6.5 | 6.5 | 5.4 | 1.06 | 2.06 |
| I-O2 | 5.7 | 6.4 | 4.9 | 5.1 | 6.1 | 6.1 | 5.0 | 1.06 | 2.05 |
| I-O0 | 5.7 | 6.2 | 5.0 | 5.0 | 6.0 | 6.0 | 5.6 | 1.06 | 2.04 |

Power (% at the planted effect) and size-adjusted power SA:

| cell | t2 | z | FB | FBs | T1 | Tk | WB | SA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S-O1 | 82.8 | 83.6 | 81.3 | 81.4 | 83.2 | 83.2 | 78.1 | 78.3 |
| S-O2 | 85.5 | 86.4 | 84.7 | 84.8 | 86.1 | 86.0 | 82.4 | 76.3 |
| S-O0 | 95.5 | 95.6 | 95.0 | 95.0 | 95.6 | 95.6 | 94.6 | 79.7 |
| I-O1 | 79.8 | 80.9 | 78.2 | 78.5 | 80.5 | 80.5 | 78.5 | 78.0 |
| I-O2 | 79.3 | 80.5 | 77.5 | 77.8 | 80.0 | 80.0 | 77.3 | 77.7 |
| I-O0 | 80.8 | 81.7 | 79.5 | 79.7 | 81.6 | 81.6 | 80.0 | 79.9 |

Corrections keeping size in the four synthetic cells: FB 2 of 4, T1 0 of 4, Tk 0 of 4, WB 3 of 4. **Best correction: WB**; its labels: S-O1 keeps, S-O2 mis-sized, S-O0 mis-sized, I-O1 keeps, I-O2 keeps, I-O0 keeps.

Power minus SA, points (card: a cost when SA is more than 5 points above a correction that keeps size; a positive value in a cell where the test is oversized is size, not power): FB: S-O1 +3.0, S-O2 +8.4, I-O1 +0.2, I-O2 -0.2; T1: S-O1 +4.9, S-O2 +9.8, I-O1 +2.5, I-O2 +2.3; Tk: S-O1 +4.9, S-O2 +9.7, I-O1 +2.5, I-O2 +2.3; WB: S-O1 -0.2, S-O2 +6.1, I-O1 +0.5, I-O2 -0.4.

Nested S cells (first 500 draws): S-null kill condition SK alone and with the best correction (size %, power %):

| cell | WB size (500) | SK size | WB AND SK size | WB power | SK power | WB AND SK power | cost of SK on top |
|---|---:|---:|---:|---:|---:|---:|---|
| S-O1 | 4.8 | 1.8 (keeps) | 1.8 | 78.8 | 66.0 | 64.6 | +14.2 (over the line) |
| S-O2 | 7.8 | 3.6 (keeps) | 3.4 | 84.4 | 67.0 | 66.4 | +18.0 (over the line) |
| S-O0 | 29.2 | 7.8 (edge) | 7.8 | 94.0 | 80.8 | 80.8 | +13.2 (over the line) |

**Is the S-null kill condition still needed on top of WB? yes** (card: yes if the best correction is mis-sized in S-O0 or S-O2; no if it keeps size in all three S cells; else partly).

## Summary

| design | best | S-O0 | S-O2 | S-O1 | I-O1 | I-O2 | SK needed |
|---|---|---:|---:|---:|---:|---:|---|
| W38 | WB | 11.4 | 7.3 | 5.9 | 5.2 | 6.7 | yes |
| W39 | FB | 4.7 | 11.7 | 5.6 | 5.4 | 4.8 | yes |
| W53 | WB | 29.8 | 7.4 | 5.7 | 5.4 | 5.0 | yes |
