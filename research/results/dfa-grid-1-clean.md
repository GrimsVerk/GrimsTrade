# dfa-grid-1: DFA box-grid jitter and W60/W63 power (post-review clean run)

Card `research/cards/dfa-grid-1.md`; produced by `research/lib/dfagrid1.py` with CLEAN=1. Descriptive and planted-signal control only. Clean offsets only (o <= n - 127): no column, placebos included, is within 24 months of the real alignment; pass shares only.

## Part (a): month-to-month noise of the DFA-1 exponent (descriptive)

Months: US 1991-01 .. 2024-09 (W60 gate rows), panel 1991-01 .. 2024-07 (each country's defined months). a = exponent, D = own-detrended dose (a minus its past 60-month mean). sd_d = SD of the month-to-month change. jitter = var(a_cur - a_grid) / var(a_cur).

| Series | months | a SD cur / grid / cal | a acf1 cur / grid / cal | D acf1 cur / grid / cal | D sd_d cur / grid / cal | sd_d(D) grid / cur | corr(a_cur, a_grid) | jitter |
|---|---:|---|---|---|---|---:|---:|---:|
| US (W60, BLS CUUR0000SA0) | 405 | 0.116 / 0.107 / 0.160 | 0.906 / 0.997 / 0.974 | 0.894 / 0.996 / 0.974 | 0.051 / 0.009 / 0.037 | 0.18 | 0.541 | 0.85 |
| CA | 403 | 0.110 / 0.105 / 0.196 | 0.814 / 0.996 / 0.988 | 0.784 / 0.996 / 0.980 | 0.068 / 0.010 / 0.031 | 0.14 | 0.416 | 1.12 |
| CH | 403 | 0.139 / 0.134 / 0.121 | 0.868 / 0.999 / 0.987 | 0.797 / 0.998 / 0.985 | 0.072 / 0.006 / 0.019 | 0.09 | 0.818 | 0.35 |
| DE | 267 | 0.112 / 0.098 / 0.158 | 0.881 / 0.998 / 0.986 | 0.797 / 0.996 / 0.978 | 0.057 / 0.006 / 0.026 | 0.11 | 0.668 | 0.59 |
| GB | 403 | 0.162 / 0.143 / 0.187 | 0.865 / 0.999 / 0.987 | 0.756 / 0.997 / 0.962 | 0.085 / 0.007 / 0.031 | 0.09 | 0.756 | 0.44 |
| JP | 403 | 0.121 / 0.117 / 0.137 | 0.838 / 0.999 / 0.984 | 0.690 / 0.997 / 0.974 | 0.069 / 0.006 / 0.025 | 0.09 | 0.751 | 0.48 |
| NO | 191 | 0.073 / 0.059 / 0.099 | 0.548 / 0.996 / 0.989 | 0.737 / 0.996 / 0.979 | 0.054 / 0.005 / 0.015 | 0.09 | 0.454 | 0.91 |
| SE | 403 | 0.138 / 0.138 / 0.171 | 0.851 / 0.998 / 0.974 | 0.831 / 0.998 / 0.974 | 0.075 / 0.009 / 0.039 | 0.12 | 0.656 | 0.69 |

Panel dose (own-detrended, demeaned across the 7 by month), pooled within-country lag-1 acf on the gate months: cur 0.694, grid 0.990, cal 0.971.
US dose, W60's surrogate-rule inputs over the whole dose span (acf1; |end - start| / SD; SD): cur 0.883, 0.28, 0.116; grid 0.996, 0.63, 0.095; cal 0.974, 0.58, 0.131.
Premise check (card): SD of the dose's month-to-month change, grid / current <= 0.80 in the US (0.18) and in at least 5 of 7 countries (7 of 7): holds.

## Part (b): planted-link power on rotated real outcomes (control, not a gate)

W60: 405 rows, rotation span 1990-03 .. 2025-10 (428 months), 139 draws (offsets 24 .. 300, step 2); surrogate rule per dose: current phase, gating, grid phase, gating.
W63: 2461 rows, rotation span 1989-02 .. 2025-08 (439 months), 145 draws; IAAFT surrogates gating: current False (pooled acf 0.694), grid True (pooled acf 0.990).

| Design | truth | nominal R^2 | dose | pass (gate rule) | pass (shifted only) |
|---|---|---:|---|---:|---:|
| W60 | none | 0.0% | cur | 5.0% | 5.0% |
| W60 | none | 0.0% | grid | 4.3% | 10.1% |
| W60 | grid | 0.5% | cur | 6.5% | 7.2% |
| W60 | grid | 0.5% | grid | 11.5% | 27.3% |
| W60 | grid | 1.0% | cur | 6.5% | 7.2% |
| W60 | grid | 1.0% | grid | 17.3% | 32.4% |
| W60 | grid | 2.0% | cur | 7.9% | 8.6% |
| W60 | grid | 2.0% | grid | 26.6% | 38.8% |
| W60 | cur | 0.5% | cur | 7.9% | 9.4% |
| W60 | cur | 0.5% | grid | 9.4% | 22.3% |
| W60 | cur | 1.0% | cur | 9.4% | 10.1% |
| W60 | cur | 1.0% | grid | 10.1% | 23.7% |
| W60 | cur | 2.0% | cur | 12.2% | 14.4% |
| W60 | cur | 2.0% | grid | 12.2% | 26.6% |
| W63 | none | 0.0% | cur | 9.0% | 9.0% |
| W63 | none | 0.0% | grid | 3.4% | 10.3% |
| W63 | grid | 0.5% | cur | 16.6% | 16.6% |
| W63 | grid | 0.5% | grid | 19.3% | 29.7% |
| W63 | grid | 1.0% | cur | 18.6% | 18.6% |
| W63 | grid | 1.0% | grid | 41.4% | 45.5% |
| W63 | grid | 2.0% | cur | 22.8% | 22.8% |
| W63 | grid | 2.0% | grid | 58.6% | 60.7% |
| W63 | cur | 0.5% | cur | 30.3% | 30.3% |
| W63 | cur | 0.5% | grid | 11.0% | 17.9% |
| W63 | cur | 1.0% | cur | 47.6% | 47.6% |
| W63 | cur | 1.0% | grid | 13.8% | 19.3% |
| W63 | cur | 2.0% | cur | 72.4% | 72.4% |
| W63 | cur | 2.0% | grid | 15.9% | 24.8% |

Paired at R^2 = 1% (draws where only one dose passes the gate rule):

- W60, truth grid: grid passes alone in 22, current alone in 7 of 139 draws; grid minus current +10.8%.
- W60, truth cur: grid passes alone in 13, current alone in 12 of 139 draws; grid minus current +0.7%.
- W63, truth grid: grid passes alone in 40, current alone in 7 of 145 draws; grid minus current +22.8%.
- W63, truth cur: grid passes alone in 0, current alone in 49 of 145 draws; grid minus current -33.8%.

- **W60 (card reading, truth A, R^2 1%): grid 17.3% vs current 6.5%: jitter cost the design power.** Both pass shares are below 20%: the design could not find a 1% link with either dose.
- **W63 (card reading, truth A, R^2 1%): grid 41.4% vs current 18.6%: jitter cost the design power.**

Run time 57 s.
