# R76 `curve-carry` on the par countries: run output

Lane par-carry-1, card `research/cards/par-carry-1.md`; produced by `research/lib/parcarry1.py` (dry run). Statistics only, no levels.

## Dry run (counts and data checks; no dose-outcome number)

| Country | kind | 3m rate | trade months | carry months | jumps > 5 SD | gate rows |
|---|---|---|---|---|---:|---:|
| DE | par | 1950-01 .. 2025-09 | 1987-03 .. 2025-09 | 1987-02 .. 2025-09 | 1 | 404 |
| JP | par | 1953-01 .. 2025-09 | 1986-08 .. 2025-09 | 1986-07 .. 2025-09 | 1 | 404 |
| NO | par | 1979-01 .. 2025-09 | 1985-04 .. 2025-09 | 1985-03 .. 2025-09 | 0 | 404 |
| SE | par | 1955-01 .. 2025-09 | 1987-02 .. 2025-09 | 1987-01 .. 2025-09 | 0 | 404 |

Gate rows 1616 (1991-01 .. 2024-08).
Pooled within-country lag-1 acf of D on the gate rows 0.833: IAAFT gates: True. D SD 0.392 pp a year. Outcome y SD 1.93%.
Pooled corr(carry, 5y-10y par slope) from 1991-01: -0.054 (1668 country-months).
Clean shifts (k = 25 .. 103): True.
