# panel-tdrop-1, run 2026-12-02 22:15 UTC

Card: `research/cards/panel-tdrop-1.md`. Dropping a market drops its outcome rows only; the dose and the other markets' relative outcomes stay as built. A drop halves the true t when s x t_drop <= |t_true| / 2 (s = sign of the true t; covers a sign cross).

## W66 (gate, post hoc, 7 markets: CA, CH, DE, GB, JP, NO, SE)

Reproduction of the record (t -1.59, rows 2,461): **yes** (b -6.2362, t -1.59, rows 2,461; load 0 s).

FWL split of the true b (-6.2362; shares of b, sum 100%): DE +38%, CH +36%, SE +22%, JP +19%, GB +10%, NO +3%, CA -28%. Largest single share DE +38%, top two +74%.

Halving line: s x t <= 0.80 (s = sign of the true t, -1.59).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 7 | 7 | 0.0% | 0.0% | -2.10 / -1.37 / -1.13 | -1.04 (DE) | -2.23 (CA) |
| 2 | 21 | 21 | 14.3% | 0.0% | -2.25 / -1.37 / -0.75 | -0.55 (CH + DE) | -2.68 (CA + GB) |
| 3 | 35 | 35 | 28.6% | 2.9% | -2.64 / -1.32 / -0.27 | +0.01 (CH + DE + JP) | -2.74 (CA + GB + NO) |

- Halving 1-drops: none.
- Halving 2-drops (3): CH + DE -0.55, DE + JP -0.75, DE + SE -0.77.
  Top 8 markets in halving pairs (share of halving pairs; base rate 29%): DE 100%, CH 33%, JP 33%, SE 33%.
- Halving 3-drops: 10 of 35; top 8 markets in them (share of halving triples; base rate 43%): DE 90%, CH 50%, JP 50%, SE 50%, GB 30%, NO 30%.

Summary: **true t rests on <= 2 markets** (CH + DE, DE + JP, DE + SE).

Run time 0 s.

## Summary across gates

| Gate | markets | true t | 1-drops halving | 2-drops halving | 3-drops halving | FWL top three (share of b) | top two | summary |
|---|---:|---:|---:|---:|---:|---|---:|---|
| W66 (gate, post hoc) | 7 | -1.59 | 0 of 7 (0.0%) | 3 of 21 (14.3%) | 10 of 35 (28.6%) | DE +38%, CH +36%, SE +22% | +74% | **true t rests on <= 2 markets** (CH + DE, DE + JP, DE + SE) |
