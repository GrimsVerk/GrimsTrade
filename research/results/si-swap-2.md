# si-swap-2: the outcome swap for W39, W41, W41n, 2026-12-03 08:29 UTC

Card: `research/cards/si-swap-2.md`. 2,000 draws per cell (S draws 1-1,000 are panel-snull-2's); draw j of each dose column meets O1 draw j. Bold: oversized (>= 10%). Controls real in every cell. Doses not demeaned (as the gates'). Descriptive only.

## W39

Record: t +0.1734, rows 1,285. Reproduction: S x O0 draws 1-1,000 6.1% (panel-snull-2 6.1%); equal to the stored t's: **yes**. Outcome construction check (max abs difference): 0.0e+00. Run time 24 s.

| dose \ outcome | O0 real: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t | O1 iid: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t |
|---|---|---|---:|---:|---|---|---:|---:|
| S | 5.1 (0.5) | 2.9 / 2.2 | 1.04 | 2.00 | 7.2 (0.6) | 3.6 / 3.6 | 1.08 | 2.18 |
| SI | 5.1 (0.5) | 3.1 / 1.9 | 1.03 | 2.00 | 6.1 (0.5) | 3.4 / 2.8 | 1.05 | 2.08 |
| iid | 6.2 (0.5) | 3.2 / 3.0 | 1.08 | 2.12 | 5.8 (0.5) | 3.0 / 2.8 | 1.08 | 2.05 |

R1 (S x O1 >= 10%): no (7.2%). R2 (SI x O0 >= 10.95%): no (5.1%). S x O0 minus S x O1: -2.1 points. Floor (iid x O1, shown): 5.8%.

**outcome-swap-1 label: "outcome-panel x common-timing driven, like W38 (weak)"; lane label: 'unresolved'.** SI vs S on the real outcome: SI 5.1% vs S 5.1%: **SI = S**; 95% abs t SI 2.00 vs S 2.00 (difference +0.00, bootstrap SE 0.08; shown).

## W41

Record: t -1.7372, rows 9,300. Reproduction: S x O0 draws 1-1,000 5.0% (panel-snull-2 5.0%); equal to the stored t's: **yes**. Outcome construction check (max abs difference): 5.6e-17. Run time 92 s.

| dose \ outcome | O0 real: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t | O1 iid: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t |
|---|---|---|---:|---:|---|---|---:|---:|
| S | 4.5 (0.5) | 2.2 / 2.3 | 1.01 | 1.97 | 4.7 (0.5) | 1.8 / 2.9 | 1.01 | 1.96 |
| SI | 5.0 (0.5) | 2.5 / 2.5 | 1.04 | 2.00 | 5.8 (0.5) | 2.6 / 3.1 | 1.02 | 2.06 |
| iid | 5.5 (0.5) | 2.9 / 2.6 | 1.02 | 2.03 | 5.1 (0.5) | 2.5 / 2.5 | 1.01 | 2.01 |

R1 (S x O1 >= 10%): no (4.7%). R2 (SI x O0 >= 10.95%): no (5.0%). S x O0 minus S x O1: -0.1 points. Floor (iid x O1, shown): 5.1%.

**outcome-swap-1 label: "outcome-panel x common-timing driven, like W38 (weak)"; lane label: 'unresolved'.** SI vs S on the real outcome: SI 5.0% vs S 4.5%: **SI = S**; 95% abs t SI 2.00 vs S 1.97 (difference +0.03, bootstrap SE 0.06; shown).

## W41n

Record: t -1.2730, rows 305. Reproduction: S x O0 draws 1-1,000 8.9% (panel-snull-2 8.9%); equal to the stored t's: **yes**. Outcome construction check (max abs difference): 0.0e+00. Run time 6 s.

| dose \ outcome | O0 real: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t | O1 iid: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t |
|---|---|---|---:|---:|---|---|---:|---:|
| S | 9.2 (0.6) | 4.5 / 4.7 | 1.20 | 2.41 | **11.0** (0.7) | 5.5 / 5.5 | 1.21 | 2.42 |
| SI | **10.8** (0.7) | 5.6 / 5.2 | 1.26 | 2.47 | 8.5 (0.6) | 4.4 / 4.0 | 1.17 | 2.33 |
| iid | 9.3 (0.7) | 4.6 / 4.8 | 1.19 | 2.41 | 7.8 (0.6) | 3.5 / 4.3 | 1.12 | 2.21 |

R1 (S x O1 >= 10%): yes (11.0%). R2 (SI x O0 >= 10.95%): no (10.8%). S x O0 minus S x O1: -1.8 points. Floor (iid x O1, shown): 7.8%.

**outcome-swap-1 label: "dose driven (weak)"; lane label: 'unresolved'.** SI vs S on the real outcome: SI 10.8% vs S 9.2%: **SI = S**; 95% abs t SI 2.47 vs S 2.41 (difference +0.06, bootstrap SE 0.08; shown).

## Summary and tally

| gate | S x O0 | SI x O0 | iid x O0 | S x O1 | SI x O1 | iid x O1 | lane label | SI vs S |
|---|---:|---:|---:|---:|---:|---:|---|---|
| W39 | 5.1 | 5.1 | 6.2 | 7.2 | 6.1 | 5.8 | unresolved | SI = S |
| W41 | 4.5 | 5.0 | 5.5 | 4.7 | 5.8 | 5.1 | unresolved | SI = S |
| W41n | 9.2 | 10.8 | 9.3 | 11.0 | 8.5 | 7.8 | unresolved | SI = S |

SI vs S per design (card's rule, 2 SE of the unpaired difference): W38 S > SI; W50 S > SI; W63 SI > S; W39 SI = S; W41 SI = S; W41n SI = S. **'SI > S' in 1 of 6: not common** (common = at least 3 of 6).

