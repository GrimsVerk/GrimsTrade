# cycle-fx-modern-1: dose-only statistics (no return computed)

Bar z = 3.209 (0.10 / 150 mechanisms). Power = Phi(IR sqrt(N_eff) / 1.08 - z) at IR 0.15 / 0.30 / 0.50. N_eff = dose years x M_eff, capped by sum_i T_i (1 - rho_i) / (1 + rho_i); c over pairs with >= 120 shared months (unseen part: >= 60; quarterly: a third of that; quarterly rho at lag 3 months).

## Monthly rows

| Design | Cur. | Rows | Months | c (pairs) | M_eff | rho pooled / median | years x M_eff | cap | N_eff | Power 0.15 / 0.30 / 0.50 |
|---|---:|---:|---:|---|---:|---|---:|---:|---:|---|
| all dose rows 1974-01..1998-11 | 17 | 4,786 | 299 | 0.566 (120) | 1.69 | 0.978 / 0.979 | 42 | 55 | **42** | 0.011 / 0.080 / 0.419 |
| **primary rows** (dose, both rates, spot m-12, m, m+1) | 16 | 4,379 | 299 | 0.568 (105) | 1.68 | 0.978 / 0.980 | 42 | 50 | **42** | 0.010 / 0.079 / 0.416 |
| primary rows, unseen part 1974-01..1982-12 | 15 | 1,454 | 108 | 0.581 (91) | 1.64 | 0.961 / 0.952 | 15 | 40 | **15** | 0.004 / 0.016 / 0.077 |

## Quarterly sampling (sensitivity: decision months Mar, Jun, Sep, Dec)

| Design | Cur. | Rows | Months | c (pairs) | M_eff | rho pooled / median | years x M_eff | cap | N_eff | Power 0.15 / 0.30 / 0.50 |
|---|---:|---:|---:|---|---:|---|---:|---:|---:|---|
| all dose rows 1974-01..1998-11 | 17 | 1,588 | 99 | 0.567 (120) | 1.69 | 0.936 / 0.940 | 14 | 56 | **14** | 0.004 / 0.015 / 0.069 |
| **primary rows** (dose, both rates, spot m-12, m, m+1) | 16 | 1,453 | 99 | 0.569 (105) | 1.68 | 0.936 / 0.940 | 14 | 50 | **14** | 0.004 / 0.015 / 0.069 |
| primary rows, unseen part 1974-01..1982-12 | 15 | 488 | 36 | 0.607 (91) | 1.58 | 0.892 / 0.871 | 5 | 39 | **5** | 0.002 / 0.005 / 0.014 |

## Month effects removed (shown, NOT credited)

| Design | Cur. | Rows | Months | c (pairs) | M_eff | rho pooled / median | years x M_eff | cap | N_eff | Power 0.15 / 0.30 / 0.50 |
|---|---:|---:|---:|---|---:|---|---:|---:|---:|---|
| all dose rows 1974-01..1998-11 | 17 | 4,786 | 299 | -0.052 (120) | 105.97 | 0.972 / 0.974 | 2640 | 70 | **70** | 0.020 / 0.190 / 0.750 |
| **primary rows** (dose, both rates, spot m-12, m, m+1) | 16 | 4,379 | 299 | -0.055 (105) | 88.77 | 0.972 / 0.971 | 2212 | 67 | **67** | 0.019 / 0.174 / 0.717 |
| primary rows, unseen part 1974-01..1982-12 | 15 | 1,454 | 108 | -0.067 (91) | 245.21 | 0.968 / 0.942 | 2207 | 38 | **38** | 0.009 / 0.067 / 0.362 |

## Coverage per currency (primary rows; first and last decision month)

| Currency | Dose rows | Primary rows | First | Last | rho (monthly) |
|---|---:|---:|---|---|---:|
| AUS | 114 | 114 | 1981-12 | 1991-05 | 0.941 |
| AUT | 299 | 299 | 1974-01 | 1998-11 | 0.985 |
| BEL | 296 | 296 | 1974-01 | 1998-11 | 0.979 |
| CAN | 299 | 299 | 1974-01 | 1998-11 | 0.980 |
| FIN | 0 | 0 | - | - | nan |
| FRA | 299 | 299 | 1974-01 | 1998-11 | 0.983 |
| DEU | 299 | 299 | 1974-01 | 1998-11 | 0.983 |
| GRC | 270 | 270 | 1976-06 | 1998-11 | 0.979 |
| IRL | 261 | 0 | - | - | nan |
| ITA | 299 | 299 | 1974-01 | 1998-11 | 0.976 |
| JPN | 299 | 299 | 1974-01 | 1998-11 | 0.991 |
| MEX | 0 | 0 | - | - | nan |
| NLD | 288 | 288 | 1974-12 | 1998-11 | 0.989 |
| NZL | 0 | 0 | - | - | nan |
| NOR | 299 | 153 | 1986-03 | 1998-11 | 0.970 |
| PRT | 299 | 299 | 1974-01 | 1998-11 | 0.953 |
| ESP | 276 | 276 | 1975-12 | 1998-11 | 0.976 |
| SWE | 299 | 299 | 1974-01 | 1998-11 | 0.985 |
| CHE | 291 | 291 | 1974-09 | 1998-11 | 0.987 |
| TUR | 0 | 0 | - | - | nan |
| GBR | 299 | 299 | 1974-01 | 1998-11 | 0.961 |
