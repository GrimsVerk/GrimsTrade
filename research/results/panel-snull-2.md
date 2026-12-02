# panel-snull-2: S null draws, 2026-12-02 23:19 UTC

## (a)-(c): the DK t's size under S, the S null's 95% abs t, the true t's percentile

| Gate | draws | rows per draw | true t | P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | mean t | S 95% abs t | true t pct in S | true abs t above S 95%? | reading |
|---|---:|---|---:|---|---|---:|---:|---:|---:|---|---|
| W38 | 1000 | 355 (real 355) | -1.88 | 18.8 (1.2) | 8.7 / 10.1 | 1.48 | +0.05 | 2.88 | 9.8 | no | oversized |
| W39 | 1000 | 1,285 (real 1,285) | +0.17 | 6.1 (0.8) | 3.5 / 2.6 | 1.06 | -0.03 | 2.08 | 58.6 | no | near nominal |
| W41 | 1000 | 9,300 (real 9,300) | -1.74 | 5.0 (0.7) | 2.5 / 2.5 | 1.01 | +0.02 | 2.00 | 3.4 | no | near nominal |
| W41n | 1000 | 305 (real 305) | -1.27 | 8.9 (0.9) | 4.1 / 4.8 | 1.22 | +0.04 | 2.50 | 12.7 | no | near nominal |
| W50 | 1000 | 534 (real 534) | +0.39 | 11.0 (1.0) | 4.9 / 6.1 | 1.25 | +0.07 | 2.44 | 59.4 | no | oversized |
| W63 | 1000 | 2,461 (real 2,461) | -0.70 | 11.0 (1.0) | 5.6 / 5.4 | 1.25 | -0.04 | 2.36 | 30.3 | no | oversized |

## (d): false passes (%) of the gate's dose-side rule

| Gate | predicted side | t-only | t + shifted | rule (SE) | rule vs 5.9% | mirror: t-only / t + shifted / rule | conditions left out |
|---|---|---:|---:|---|---|---|---|
| W38 | b < 0 | 8.7 | 7.1 | 7.1 (0.8) | over | 10.1 / 8.0 / 8.0 | both halves b < 0, no-suspect b < 0, bootstrap p |
| W39 | b < 0 | 3.5 | 3.4 | 3.4 (0.6) | under | 2.6 / 2.3 / 2.3 | both halves b < 0, no-suspect b < 0, bootstrap p |
| W41 | b > 0 | 2.5 | 2.4 | 2.4 (0.5) | under | 2.5 / 2.1 / 2.1 | none |
| W41n | b < 0 | 4.1 | 3.9 | 3.9 (0.6) | under | 4.8 / 4.6 / 4.6 | bootstrap p, both halves b < 0 |
| W50 | b > 0 | 6.1 | 3.6 | 3.2 (0.6) | under | 4.9 / 3.7 / 3.1 | none |
| W63 | b > 0 | 5.4 | 4.2 | 4.2 (0.6) | under | 5.6 / 4.9 / 4.9 | none |

## Leak check: pooled correlation of each S dose with the real dose

| Gate | median | 1% / 99% | min / max | draws >= 0.95 |
|---|---:|---|---|---:|
| W38 | -0.02 | -0.34 / +0.39 | -0.44 / +0.51 | 0 |
| W39 | -0.00 | -0.42 / +0.49 | -0.52 / +0.67 | 0 |
| W41 | -0.00 | -0.02 / +0.04 | -0.03 / +0.06 | 0 |
| W41n | -0.01 | -0.26 / +0.30 | -0.32 / +0.38 | 0 |
| W50 | +0.04 | -0.44 / +0.51 | -0.56 / +0.60 | 0 |
| W63 | +0.00 | -0.26 / +0.28 | -0.31 / +0.43 | 0 |

S: `paneldksize1.shared_phase`, 1,000 draws, demeaned by period only for W50 and W63 (as their doses). 'true t pct in S': share of S t below the true t. Rule: t past 2 and b on the side, shifted rank (strictly beyond, on that side) within the gate's need (W50 1 of 13, others <= 2), and for W50 rank <= 2 of 41 among 40 `patentgate1` IAAFT surrogates of the null dose; 'conditions left out' make the rule rate an upper bound. Monte Carlo SE at 1,000 draws. Descriptive only: none of these gates is re-scored.
