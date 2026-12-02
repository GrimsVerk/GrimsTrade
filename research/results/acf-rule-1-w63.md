# acf-rule-1 Part 2a: W63's design, shifted only vs both (run output)

> **Superseded (review of #292): this run leaks.** Offsets 24..414 let a shifted placebo k = 25..103 meet the real alignment (o + k = 439) for o = 336..414 (40 draws; 51 within 24 months), so the real W63 outcome was fitted on the current and grid doses inside the shifted ranks of those draws (inherited from #288's first run). No real-aligned t was printed or read. Use [`acf-rule-1-w63-clean.md`](acf-rule-1-w63-clean.md) (CLEAN=1, o <= n - 127, 145 draws, pass shares only).

Card `research/cards/acf-rule-1.md`; produced by `research/lib/acfrule1.py w63` in 44 s.

W63 design: 2461 rows, rotation span 1989-02 .. 2025-08, 196 draws (offsets 24 .. 414, step 2). Pooled acf1 of the dose: current 0.694, grid 0.990. Both doses get 40 IAAFT surrogates per country (`hhcredit1.surrogates`, seed 6363). Gate: b > 0, t >= 2, rank <= 2 of 41.

| truth | R^2 | dose | shifted only | both | surrogate rank <= 2 & t >= 2 & b > 0 | rank-only shifted | rank-only surrogate | t >= 2 | median t |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| none | 0.0% | cur | 11.7% | 7.1% | 8.2% | 19.9% | 8.7% | 12.8% | +0.06 |
| none | 0.0% | grid | 7.7% | 2.6% | 2.6% | 26.5% | 5.1% | 7.7% | +0.17 |
| grid | 1.0% | cur | 24.0% | 21.4% | 21.9% | 31.1% | 23.0% | 25.0% | +1.03 |
| grid | 1.0% | grid | 48.0% | 42.3% | 42.3% | 67.3% | 43.9% | 48.0% | +1.95 |
| grid | 2.0% | cur | 28.6% | 24.5% | 24.5% | 37.8% | 27.0% | 33.2% | +1.39 |
| grid | 2.0% | grid | 63.8% | 60.2% | 60.7% | 75.0% | 62.8% | 65.3% | +2.64 |
| cur | 1.0% | cur | 54.1% | 49.0% | 52.0% | 66.3% | 56.1% | 59.7% | +2.36 |
| cur | 1.0% | grid | 15.8% | 11.2% | 11.2% | 45.4% | 13.3% | 16.8% | +0.96 |

- Truth grid, R^2 1%, current dose: shifted only passes 47, both 42 of 196 draws (power cost of both +2.6%).
- Truth cur, R^2 1%, current dose: shifted only passes 106, both 96 of 196 draws (power cost of both +5.1%).
