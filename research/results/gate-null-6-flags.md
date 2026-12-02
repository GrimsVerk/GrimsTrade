# gate-null-6, Part B: the regime-shift diagnostic over the single-series gates

Descriptive only: no verdict flips, no count change. Delta = (mean on rows dated
>= 2009-01-01 minus mean before) / SD on the gate rows, for the dose (true calendar) and
the outcome; r_break = p (1 - p) Delta_x Delta_y; favoured = sign(Delta_x Delta_y);
FLAG when favoured = predicted and |Delta_x| >= 0.25 and |Delta_y| >= 0.10; n/a with
fewer than 24 rows a side. Rows: each gate's own rows (multi-asset gates: all rows).

| Gate | rows (pre / post) | rebuilt t | Delta_x | Delta_y | r_break | favoured | predicted | flag | stored |
|---|---|---:|---:|---:|---:|:-:|:-:|---|---|
| W22 `hedging-pressure` | 0 / 1484 | +0.49 | - | - | - | - | + | n/a | t +0.49: fail |
| W23 `custody-selling` | 0 / 1644 | -1.20 | - | - | - | - | + | n/a | t -1.20 (wrong sign): fail |
| W24 `inflation-disagreement` | 0 / 124 | -0.75 | - | - | - | - | + | n/a | t -0.75 (wrong sign): fail |
| W25 `act-haven` | 418 / 1748 | -1.02 | +0.71 | -0.13 | -0.014 | - | + | - | t -1.02 (wrong sign): fail |
| W26 `failure-premium` | 469 / 875 | -0.48 | +0.37 | +0.23 | +0.019 | + | + | **FLAG** | t -0.48 (wrong sign): fail |
| W27 `congress-workload` | 778 / 875 | -0.19 | +0.03 | +0.14 | +0.001 | + | + | - | t -0.19 (wrong sign): fail |
| W28 `refund-runoff` | 104 / 2895 | +1.44 | -0.62 | +0.33 | -0.007 | - | + | - | t +1.44: fail |
| W29 `temperature-premium` | 193 / 200 | +1.63 | +0.45 | +0.20 | +0.022 | + | + | **FLAG** | t +1.63: fail |
| W30 `outbreak-premium` | 208 / 874 | +1.68 | +0.02 | +0.33 | +0.001 | + | + | - | t +1.68: fail |
| W32 `drought-inflation` | 78 / 198 | -3.71 | +0.01 | -0.18 | -0.000 | - | - | - | t -3.71, rank 1: PASS (kill-only), killed by R32 |
| W33 `margin-susceptibles` | 528 / 201 | +0.05 | +0.29 | +0.14 | +0.008 | + | + | **FLAG** | t +0.05: fail |
| W35 `solar-max-recession` | 1656 / 175 | -0.87 | -0.61 | +0.11 | -0.006 | - | - | **FLAG** | t -0.87: fail |
| W36 `grid-load-premium` | 420 / 199 | -2.31 | -0.21 | +0.17 | -0.008 | - | - | - | t -2.31, rank 1: PASS shifted-only (kill-only), killed by R36 |
| W43 `drought-food-margin` | 588 / 198 | +0.07 | -0.23 | -0.14 | +0.006 | + | - | - | t +0.07 (wrong sign): fail |
| W44 `revision-noise` | 228 / 199 | +0.24 | +0.70 | +0.35 | +0.061 | + | + | **FLAG** | t +0.24: fail |
| W45 `arms-fear` | 5 / 177 | +3.50 | - | - | - | - | + | n/a | t +3.50, ranks 2/2: PASS (kill-only), killed by R45 |
| W46 `ipo-heat` | 216 / 189 | -1.09 | +0.12 | +0.55 | +0.016 | + | - | - | t -1.09: fail |
| W47 `payout-ratio` | 216 / 174 | +0.80 | +0.03 | +0.49 | +0.003 | + | + | - | t +0.80: fail |
| W48 `inventory-build` | 216 / 187 | +0.58 | +0.07 | +0.51 | +0.009 | + | - | - | t +0.58 (wrong sign): fail |
| W49 `bank-births` | 216 / 186 | -1.20 | -0.42 | +0.49 | -0.051 | - | - | **FLAG** | t -1.20: fail |
| W51 `card-credit` | 216 / 190 | -0.42 | +0.26 | +0.56 | +0.036 | + | - | - | t -0.42: fail |
| W58 `settlement-fails` | 251 / 770 | +1.16 | -0.11 | -0.08 | +0.002 | + | - | - | t +1.16 (wrong sign): fail |

Not in the table:

- W21: rows 2019-2025, all after 2009 (n/a by the rule; not rebuilt)
- W34: rows 1927-1963, all before 2009 (n/a by the rule; not rebuilt)
- W31, W37, W40, W18: sparse event doses (out by the card)
- W38, W39, W41, W41n, W50, W53-W57, W59: panel gates (out by the card)
- W19: FileNotFoundError: ONI file research/data/oni/oni.ascii.txt (gitignored, wide-9 lane) not in this worktree, and not in the shared cache
- W20: FileNotFoundError: NY Fed operation files research/data/nyfed/ (gitignored, wide-10 lane) not in this worktree, and not in the shared cache

## Dry-run lines (as a future gate would print them)

- W22 regime check: n/a (0 rows before 2009-01-01, 1484 from it; needs 24 a side).
- W23 regime check: n/a (0 rows before 2009-01-01, 1644 from it; needs 24 a side).
- W24 regime check: n/a (0 rows before 2009-01-01, 124 from it; needs 24 a side).
- W25 regime check: dose post-2008 shift +0.71 SD, outcome -0.13 SD, r_break -0.014; favours b < 0, predicted b > 0: no flag.
- W26 regime check: dose post-2008 shift +0.37 SD, outcome +0.23 SD, r_break +0.019; favours b > 0, predicted b > 0: FLAG (easy side).
- W27 regime check: dose post-2008 shift +0.03 SD, outcome +0.14 SD, r_break +0.001; favours b > 0, predicted b > 0: no flag.
- W28 regime check: dose post-2008 shift -0.62 SD, outcome +0.33 SD, r_break -0.007; favours b < 0, predicted b > 0: no flag.
- W29 regime check: dose post-2008 shift +0.45 SD, outcome +0.20 SD, r_break +0.022; favours b > 0, predicted b > 0: FLAG (easy side).
- W30 regime check: dose post-2008 shift +0.02 SD, outcome +0.33 SD, r_break +0.001; favours b > 0, predicted b > 0: no flag.
- W32 regime check: dose post-2008 shift +0.01 SD, outcome -0.18 SD, r_break -0.000; favours b < 0, predicted b < 0: no flag.
- W33 regime check: dose post-2008 shift +0.29 SD, outcome +0.14 SD, r_break +0.008; favours b > 0, predicted b > 0: FLAG (easy side).
- W35 regime check: dose post-2008 shift -0.61 SD, outcome +0.11 SD, r_break -0.006; favours b < 0, predicted b < 0: FLAG (easy side).
- W36 regime check: dose post-2008 shift -0.21 SD, outcome +0.17 SD, r_break -0.008; favours b < 0, predicted b < 0: no flag.
- W43 regime check: dose post-2008 shift -0.23 SD, outcome -0.14 SD, r_break +0.006; favours b > 0, predicted b < 0: no flag.
- W44 regime check: dose post-2008 shift +0.70 SD, outcome +0.35 SD, r_break +0.061; favours b > 0, predicted b > 0: FLAG (easy side).
- W45 regime check: n/a (5 rows before 2009-01-01, 177 from it; needs 24 a side).
- W46 regime check: dose post-2008 shift +0.12 SD, outcome +0.55 SD, r_break +0.016; favours b > 0, predicted b < 0: no flag.
- W47 regime check: dose post-2008 shift +0.03 SD, outcome +0.49 SD, r_break +0.003; favours b > 0, predicted b > 0: no flag.
- W48 regime check: dose post-2008 shift +0.07 SD, outcome +0.51 SD, r_break +0.009; favours b > 0, predicted b < 0: no flag.
- W49 regime check: dose post-2008 shift -0.42 SD, outcome +0.49 SD, r_break -0.051; favours b < 0, predicted b < 0: FLAG (easy side).
- W51 regime check: dose post-2008 shift +0.26 SD, outcome +0.56 SD, r_break +0.036; favours b > 0, predicted b < 0: no flag.
- W58 regime check: dose post-2008 shift -0.11 SD, outcome -0.08 SD, r_break +0.002; favours b > 0, predicted b < 0: no flag.
