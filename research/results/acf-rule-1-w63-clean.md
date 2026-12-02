# acf-rule-1 Part 2a: W63's design, shifted only vs both (clean) (run output)

Card `research/cards/acf-rule-1.md`; produced by `CLEAN=1 research/lib/acfrule1.py w63` in 33 s.

W63 design: 2461 rows, rotation span 1989-02 .. 2025-08, 145 draws (offsets 24 .. 312, step 2; CLEAN: o <= n - 127). Pooled acf1 of the dose: current 0.694, grid 0.990. Both doses get 40 IAAFT surrogates per country (`hhcredit1.surrogates`, seed 6363). Gate: b > 0, t >= 2, rank <= 2 of 41.

| truth | R^2 | dose | shifted only | both | surrogate rank <= 2 & t >= 2 & b > 0 | rank-only shifted | rank-only surrogate | t >= 2 |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| none | 0.0% | cur | 9.0% | 5.5% | 5.5% | 18.6% | 6.2% | 9.0% |
| none | 0.0% | grid | 10.3% | 3.4% | 3.4% | 32.4% | 6.9% | 10.3% |
| grid | 1.0% | cur | 18.6% | 15.9% | 15.9% | 28.3% | 17.2% | 18.6% |
| grid | 1.0% | grid | 45.5% | 41.4% | 41.4% | 64.1% | 43.4% | 45.5% |
| grid | 2.0% | cur | 22.8% | 17.9% | 17.9% | 34.5% | 20.7% | 26.9% |
| grid | 2.0% | grid | 60.7% | 58.6% | 59.3% | 69.0% | 61.4% | 62.8% |
| cur | 1.0% | cur | 47.6% | 42.8% | 46.2% | 64.1% | 51.7% | 51.0% |
| cur | 1.0% | grid | 19.3% | 13.8% | 13.8% | 47.6% | 16.6% | 20.7% |

- Truth grid, R^2 1%, current dose: shifted only passes 27, both 23 of 145 draws (power cost of both +2.8%).
- Truth cur, R^2 1%, current dose: shifted only passes 69, both 62 of 145 draws (power cost of both +4.8%).
