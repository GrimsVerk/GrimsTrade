# acf-rule-1 Part 1: persistence of the audited doses (run output)

Card `research/cards/acf-rule-1.md`; produced by `research/lib/acfrule1.py audit` in 3 s.

| Gate | dose | stored acf1 | rho1 | rho2 | rho2/rho1 | L | rho_L | phi_L = rho_L^(1/L) | low-freq share (>= 2 y) | AR(1) 0.8 ref | class |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| W58 `settlement-fails` | weekly, whole dose 1998-2026 | 0.68 | 0.684 | 0.553 | 0.809 | 52 | -0.162 | n/a | 0.28 | 0.15 | genuinely low persistence |
| W62 `cycle-sync` | annual, 1901-2020 | 0.42 | 0.400 | 0.119 | 0.296 | 2 | 0.119 | 0.344 | n/a | n/a | genuinely low persistence |
| W63 `inflation-memory` xc (current dose, as gated) | monthly panel, 7 countries, gate months | 0.69 | 0.694 | 0.631 | 0.910 | 12 | 0.245 | 0.890 | 0.57 | 0.53 | persistent beneath jitter |
| W63, grid-averaged dose (dfa-grid-1; not gated) | monthly panel, 7 countries, gate months | - | 0.990 | 0.974 | 0.983 | 12 | 0.641 | 0.964 | 0.97 | 0.53 | above the line |
| W41 `cabinet-collapse` | monthly binary events, 18 countries, gate rows | -0.007 | -0.017 | -0.011 | n/a | 12 | 0.032 | 0.751 | 0.08 | 0.54 | genuinely low persistence |
| W60 (reference, gated both) | monthly US, whole dose span | 0.88 | 0.883 | 0.766 | 0.868 | 12 | 0.087 | 0.816 | 0.72 | 0.54 | above the line |
