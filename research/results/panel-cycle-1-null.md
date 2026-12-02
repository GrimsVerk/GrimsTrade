# panel-cycle-1 post-review null, run 2026-12-02 18:42 UTC

Post-review, not carded (the lead's review of #277). Part A on P21 under a calendar-year
permutation null: 500 draws (seed 7373), whole calendar years of the real
cross-section permuted without replacement (`year_permutation`), so each year's
cross-section is kept and any dependence across years is removed; rows rebuilt by
`cycle_rows` (a late-starting market's permuted years can leave gaps, which drop rows).
Percentile = share of null draws at or below the real value.

| Cell | coef | real b (t) | null mean b (mean t) | pct of real b | pct of real t |
|---|---|---|---|---:|---:|
| All rows (the card's test) | L6 | -0.049 (-2.37) | -0.028 (-0.90) | 30 | 10 |
| All rows (the card's test) | L9 | -0.053 (-2.51) | -0.025 (-0.92) | 18 | 10 |
| d 1984Q4-2000Q4 (card label 1978-2000) | L6 | -0.100 (-2.32) | -0.062 (-1.34) | 28 | 24 |
| d 1984Q4-2000Q4 (card label 1978-2000) | L9 | -0.122 (-4.15) | -0.048 (-1.26) | 12 | 5 |
| d 2001-2024 | L6 | -0.045 (-1.91) | -0.050 (-1.26) | 56 | 26 |
| d 2001-2024 | L9 | +0.002 (+0.11) | -0.040 (-1.13) | 84 | 85 |
| Wider (L4, L6, L9, L12) | L4 | -0.115 (-4.48) | -0.047 (-1.32) | 7 | 1 |
| Wider (L4, L6, L9, L12) | L6 | -0.064 (-4.27) | -0.044 (-1.22) | 33 | 1 |
| Wider (L4, L6, L9, L12) | L9 | -0.054 (-3.03) | -0.038 (-1.23) | 33 | 9 |
| Wider (L4, L6, L9, L12) | L12 | -0.045 (-1.71) | -0.032 (-1.08) | 37 | 31 |

| Cell | real Wald p (L6, L9) | null share p < 0.05 | share of null p <= real p |
|---|---:|---:|---:|
| All rows (the card's test) | 0.011 | 0.274 | 0.128 |
| d 1984Q4-2000Q4 (card label 1978-2000) | 0.000 | 0.466 | 0.116 |
| d 2001-2024 | 0.162 | 0.368 | 0.556 |
| Wider (L4, L6, L9, L12) | 0.000 | 0.362 | 0.034 |

