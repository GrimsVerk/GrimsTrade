# dfa-grid-1: DFA box-grid jitter and W60/W63 power (run output)

Card `research/cards/dfa-grid-1.md`; produced by `research/lib/dfagrid1.py`. Descriptive and planted-signal control only: no fit of the real outcome on a new dose.

**Post-review correction (#288; numbers below unchanged, first run):** the true-dose column of every draw stays at least 24 months from the real alignment, but after the circular wrap some shifted placebo columns D(m - k) were real-aligned (52 W60 / 51 W63 draws within 24 months); those placebo t-values entered the ranks and were never printed or read. Read the post-review clean run, `results/dfa-grid-1-clean.md` (offsets o <= n - 127).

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

W60: 405 rows, rotation span 1990-03 .. 2025-10 (428 months), 191 draws (offsets 24 .. 404, step 2); surrogate rule per dose: current phase, gating, grid phase, gating.
W63: 2461 rows, rotation span 1989-02 .. 2025-08 (439 months), 196 draws; IAAFT surrogates gating: current False (pooled acf 0.694), grid True (pooled acf 0.990).

| Design | truth | R^2 | dose | pass (gate rule) | pass (shifted only) | t >= 2 | b > 0 | median t |
|---|---|---:|---|---:|---:|---:|---:|---:|
| W60 | none | 0.0% | cur | 6.8% | 6.8% | 6.8% | 49.2% | -0.05 |
| W60 | none | 0.0% | grid | 3.7% | 7.9% | 7.9% | 55.5% | +0.15 |
| W60 | grid | 0.5% | cur | 7.9% | 8.4% | 9.9% | 61.8% | +0.25 |
| W60 | grid | 0.5% | grid | 10.5% | 22.5% | 23.6% | 68.1% | +0.74 |
| W60 | grid | 1.0% | cur | 7.9% | 8.9% | 11.5% | 68.6% | +0.39 |
| W60 | grid | 1.0% | grid | 15.2% | 26.2% | 28.8% | 72.8% | +1.00 |
| W60 | grid | 2.0% | cur | 9.9% | 10.5% | 15.2% | 72.8% | +0.59 |
| W60 | grid | 2.0% | grid | 23.0% | 31.9% | 35.6% | 83.2% | +1.34 |
| W60 | cur | 0.5% | cur | 9.4% | 10.5% | 16.2% | 72.8% | +0.62 |
| W60 | cur | 0.5% | grid | 7.9% | 17.8% | 18.3% | 62.8% | +0.44 |
| W60 | cur | 1.0% | cur | 11.0% | 11.5% | 18.3% | 80.1% | +0.91 |
| W60 | cur | 1.0% | grid | 8.9% | 19.4% | 19.9% | 64.9% | +0.56 |
| W60 | cur | 2.0% | cur | 13.6% | 15.2% | 28.8% | 89.5% | +1.29 |
| W60 | cur | 2.0% | grid | 11.0% | 22.0% | 23.0% | 68.1% | +0.73 |
| W63 | none | 0.0% | cur | 11.7% | 11.7% | 12.8% | 53.6% | +0.06 |
| W63 | none | 0.0% | grid | 2.6% | 7.7% | 7.7% | 56.6% | +0.17 |
| W63 | grid | 0.5% | cur | 20.9% | 20.9% | 21.9% | 69.9% | +0.76 |
| W63 | grid | 0.5% | grid | 18.4% | 28.6% | 28.6% | 83.2% | +1.47 |
| W63 | grid | 1.0% | cur | 24.0% | 24.0% | 25.0% | 75.0% | +1.03 |
| W63 | grid | 1.0% | grid | 42.3% | 48.0% | 48.0% | 90.8% | +1.95 |
| W63 | grid | 2.0% | cur | 28.6% | 28.6% | 33.2% | 87.8% | +1.39 |
| W63 | grid | 2.0% | grid | 60.2% | 63.8% | 65.3% | 94.4% | +2.64 |
| W63 | cur | 0.5% | cur | 35.2% | 35.2% | 42.3% | 90.3% | +1.68 |
| W63 | cur | 0.5% | grid | 8.2% | 13.3% | 13.8% | 74.0% | +0.73 |
| W63 | cur | 1.0% | cur | 54.1% | 54.1% | 59.7% | 96.4% | +2.36 |
| W63 | cur | 1.0% | grid | 11.2% | 15.8% | 16.8% | 78.6% | +0.96 |
| W63 | cur | 2.0% | cur | 76.5% | 76.5% | 83.7% | 100.0% | +3.31 |
| W63 | cur | 2.0% | grid | 14.8% | 23.0% | 24.5% | 81.6% | +1.27 |

Paired at R^2 = 1% (draws where only one dose passes the gate rule):

- W60, truth grid: grid passes alone in 27, current alone in 13 of 191 draws; grid minus current +7.3%.
- W60, truth cur: grid passes alone in 16, current alone in 20 of 191 draws; grid minus current -2.1%.
- W63, truth grid: grid passes alone in 56, current alone in 20 of 196 draws; grid minus current +18.4%.
- W63, truth cur: grid passes alone in 1, current alone in 85 of 196 draws; grid minus current -42.9%.

- **W60 (card reading, truth A, R^2 1%): grid 15.2% vs current 7.9%: jitter cost the design power.** Both pass shares are below 20%: the design could not find a 1% link with either dose.
- **W63 (card reading, truth A, R^2 1%): grid 42.3% vs current 24.0%: jitter cost the design power.**

Run time 74 s.
