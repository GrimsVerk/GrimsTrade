# common-dose-size-1: size of W73's full rule on its own design (2026-12-03 04:10 UTC)

Null doses replace W73's B on W73's real rows (9,691 market-months, 21 markets, DK 18);
per draw the whole rule is re-run, the S kill nested (1000 shared-phase draws of the null dose itself). Rates in % with MC SE; predicted side b > 0 unless marked. Leak-free: draws with abs(r0) <= 0.10, r0 = corr(null dose, real B) at the real alignment.

| Rate | S all | S leak-free | I all | I leak-free | A1 all | A1 leak-free | A12 all | A12 leak-free |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| t >= 2 | 9.8 (0.9) | 10.3 (1.8) | 11.8 (1.0) | 13.0 (1.9) | 5.2 (0.7) | 4.0 (0.9) | 4.3 (0.6) | 5.0 (1.0) |
| |t| >= 2 | 18.8 (1.2) | 17.7 (2.2) | 21.3 (1.3) | 20.6 (2.3) | 9.6 (0.9) | 7.2 (1.2) | 9.5 (0.9) | 9.6 (1.4) |
| shifted rank alone | 19.7 (1.3) | 22.7 (2.4) | 21.6 (1.3) | 23.9 (2.5) | 24.7 (1.4) | 23.8 (2.0) | 16.9 (1.2) | 18.4 (1.8) |
| IAAFT rank alone | 4.7 (0.7) | 3.7 (1.1) | 4.9 (0.7) | 4.3 (1.2) | 6.0 (0.8) | 5.4 (1.1) | 4.2 (0.6) | 4.8 (1.0) |
| S kill alone | 2.2 (0.5) | 1.7 (0.7) | 2.9 (0.5) | 2.7 (0.9) | 2.7 (0.5) | 2.2 (0.7) | 2.3 (0.5) | 2.4 (0.7) |
| t + shifted | 8.1 (0.9) | 8.3 (1.6) | 9.3 (0.9) | 9.6 (1.7) | 4.7 (0.7) | 3.8 (0.9) | 3.8 (0.6) | 4.4 (1.0) |
| t + IAAFT | 4.4 (0.6) | 3.7 (1.1) | 4.7 (0.7) | 4.0 (1.1) | 3.0 (0.5) | 2.2 (0.7) | 3.1 (0.5) | 3.3 (0.8) |
| t + both ranks | 3.6 (0.6) | 3.3 (1.0) | 3.9 (0.6) | 2.7 (0.9) | 2.8 (0.5) | 2.0 (0.7) | 2.8 (0.5) | 2.8 (0.8) |
| full rule (nested S) | 1.6 (0.4) | 1.3 (0.7) | 2.1 (0.5) | 1.3 (0.7) | 2.0 (0.4) | 1.3 (0.5) | 1.9 (0.4) | 2.0 (0.6) |
| full rule (S 95% fixed) | 2.3 (0.5) | 1.7 (0.7) | 2.5 (0.5) | 2.0 (0.8) | 0.7 (0.3) | 0.7 (0.4) | 0.6 (0.2) | 0.4 (0.3) |
| mirrored b < 0: t + both ranks | 4.2 (0.6) | 3.7 (1.1) | 3.5 (0.6) | 2.3 (0.9) | 2.1 (0.5) | 2.2 (0.7) | 3.9 (0.6) | 2.8 (0.8) |
| mirrored b < 0: full rule (nested S) | 2.2 (0.5) | 1.0 (0.6) | 1.8 (0.4) | 1.0 (0.6) | 1.4 (0.4) | 1.6 (0.6) | 2.3 (0.5) | 1.5 (0.6) |
| mirrored b < 0: full rule (S 95% fixed) | 2.7 (0.5) | 1.7 (0.7) | 2.1 (0.5) | 1.0 (0.6) | 0.3 (0.2) | 0.0 (0.0) | 1.0 (0.3) | 0.4 (0.3) |

## Per-cell distributions (median [5%, 95%])

| Cell | draws | leak-free | IAAFT gates | true t | S 95% abs t | share S95 > 2.93 | shifted median | share >= +1.46 | leak-free: shifted 95% / share >= +1.46 | IAAFT median | S median |
|---|---:|---:|---:|---|---|---:|---|---:|---|---|---|
| S | 1000 | 300 | 100.0% | +0.00 [-2.61, +2.48] | +3.04 [+2.84, +3.23] | 81.5% | +0.06 [-1.61, +1.80] | 11.4% | +1.60 / 9.3% | +0.02 [-0.48, +0.54] | +0.02 [-0.08, +0.13] |
| I | 1000 | 301 | 100.0% | +0.06 [-2.51, +2.77] | +3.06 [+2.92, +3.22] | 93.4% | +0.02 [-1.60, +1.76] | 9.0% | +1.53 / 7.3% | +0.03 [-0.47, +0.57] | +0.03 [-0.07, +0.13] |
| A1 | 1000 | 446 | 100.0% | -0.04 [-1.95, +2.03] | +2.13 [+1.54, +2.89] | 4.0% | -0.04 [-1.32, +1.19] | 2.3% | +1.15 / 0.4% | +0.00 [-0.37, +0.39] | -0.00 [-0.08, +0.09] |
| A12 | 1000 | 457 | 100.0% | -0.04 [-2.06, +1.89] | +2.31 [+1.75, +2.90] | 4.4% | +0.02 [-1.33, +1.35] | 4.3% | +1.08 / 2.0% | -0.00 [-0.41, +0.40] | +0.00 [-0.08, +0.09] |

Full rule, nested S minus S 95% fixed at 2.93 (points, SE). The SE of the difference is paired over the same draws (chosen after the run; the card did not fix it). With the per-rate MC SEs only A1 and A12 differ by more than 2 SE (S 1.1, I 0.6).
- S b > 0: -0.7 (SE 0.26)
- S b < 0: -0.5 (SE 0.26)
- I b > 0: -0.4 (SE 0.20)
- I b < 0: -0.3 (SE 0.17)
- A1 b > 0: +1.3 (SE 0.39)
- A1 b < 0: +1.1 (SE 0.33)
- A12 b > 0: +1.3 (SE 0.36)
- A12 b < 0: +1.3 (SE 0.36)

Post hoc (after the card's run): t + shifted + S kill (nested), the rule a common-dose gate would face with acf1 < 0.8 (IAAFT shown only), b > 0, all / leak-free:
- S: 2.1 (0.5) / 1.3 (0.7)
- I: 2.6 (0.5) / 2.3 (0.9)
- A1: 2.4 (0.5) / 2.0 (0.7)
- A12: 2.2 (0.5) / 2.4 (0.7)

## Alignment check (r0 = corr(null dose, real B) at the real alignment)

| Cell | r0 SD | abs r0 > 0.3 | r0 > 0.8 | near-rotation (+-24 m, > 0.8) | corr(r0, t) | full nested: abs r0 <= 0.1 / > 0.1 / > 0.3 | shifted median: abs r0 <= 0.1 / > 0.3 |
|---|---:|---:|---:|---:|---:|---|---|
| S | 0.238 | 21.7% | 0.0% | 0.0% | +0.38 | 1.3 / 1.7 / 1.8 (n 217 > 0.3) | -0.01 / +0.29 |
| I | 0.242 | 22.7% | 0.0% | 0.0% | +0.38 | 1.3 / 2.4 / 3.5 (n 227 > 0.3) | -0.00 / +0.13 |
| A1 | 0.166 | 7.1% | 0.0% | 0.0% | +0.19 | 1.3 / 2.5 / 0.0 (n 71 > 0.3) | -0.01 / -0.08 |
| A12 | 0.158 | 5.3% | 0.0% | 0.0% | +0.28 | 2.0 / 1.8 / 5.7 (n 53 > 0.3) | +0.05 / -0.22 |

