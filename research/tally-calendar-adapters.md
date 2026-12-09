# tally-calendar-adapters: R117 and W115 now use the same per-calendar adapter as R114, and no reading moves. R117 is weaker on the true yardstick (power at r 1% 15.8% instead of 18.1%), but it sits inside the chained minimum, so every tally-9 / tally-r114 reading changes by exactly 0

**Verdict: one yardstick, the same numbers. R117 and W115 now run on tally-r114's per-calendar
adapter. Both reproduce their gates exactly. R117: t at k = 0 and all 40 calendars to 3e-15,
rows equal, calendar rank 15 of 41 as in the record. W115: to 2e-14, rank 2 of 41. On the true
yardstick R117 is weaker than tally-8 measured: power at r 1% 15.8% (was 18.1%), at r 4% 40.2%
(was 49.5%). R114 now lies above R117 at r of 2% and more, so the pair's order flips at the top
of the grid. W115 hardly changes (power at r 1% 15.3% against 15.5%). Every tally-9 reading,
with R114 in as tally-r114's reading B, is unchanged to the last digit. Common r without W41
(horizon-matched) 0.47%, J3 0.58%, IR95 eleven 0.224, IR95 with additions 0.213, E-S2 1.52% /
0.474. The Monte Carlo spread is 0. R117, W115 and R114 sit inside minima that other gates set.
Under the p8-exit-1 conservative bindings (every check E pair with W50 or W53-W56 bound) the
readings are also unchanged. SUMMARY's numbers stand. Post hoc throughout. Bond not touched.**

Lane `tally-calendar-adapters`, 2026-12-09 (UTC). DEEPER follow-up of tally-r114 (#528).
Descriptive and **post hoc by construction**. Desktop cache. Branch `tally-calendar-adapters`
(from `main` 108b75ea), PR #540. Research only: no strategy, no new gate, **nothing re-scored, no
verdict or count change, no mechanism resurrected, nothing adopted**. No download (0 bytes, no
network). The new per-draw summaries (80 batches, a few MB) and small JSON files are in the
local cache (`tally-calendar-adapters/`). The stored tally-7 / tally-8 draws are kept as they
were.

- Card [`cards/tally-calendar-adapters.md`](cards/tally-calendar-adapters.md), pushed before
  any number (bfd53f50).
- Code: `research/lib/tallycaladapt.py` (the R117 build on the union of its calendars' own
  rows, the W115 build on its base panel, checks, draws, check A0) and
  `research/lib/tallycaladapt_report.py` (tally-9's pieces with gates swapped, baselines, change
  table, Monte Carlo, leave one out, p8-exit-1 sensitivity). Offline tests
  `tests/test_tallycaladapt.py` (6).
- Checks: [`results/tally-calendar-adapters-check.md`](results/tally-calendar-adapters-check.md)
  (before any rate). Tables: [`results/tally-calendar-adapters.md`](results/tally-calendar-adapters.md);
  every number is in `results/tally-calendar-adapters.json`.
- Compute: 3 processes x 1 BLAS thread. R117's 1,000 PS draws took about 3 min over 2 processes;
  W115's took 15 s. The report takes about 1.5 min.

## In plain words

Three gates share a design that z-scores the dose again on every comparison calendar: R114, R117
and W115. Until now only R114 was simulated that way. The other two were simulated with a dose
scaled once, so the tied pair R114 / R117 was measured with two different rulers. This lane
gives all three the same ruler. R117 turns out a little weaker than we thought, and R114 is now
the stronger of the two at large effects. But neither gate decides any tally number. The cautious
rule keeps only the strongest of each linked set of gates, and in every linked set R117 and R114
belong to, another gate is stronger. So no number moves.

## Checks (before any rate; all pass)

| Check | R117 | W115 |
|---|---|---|
| 1 dose column against the gate's design | 8.9e-16 | 0 (within-country deviations; see below) |
| 2 t at k = 0: adapter / own fit; rows | -2.024825 / -2.024825 (1.8e-15); 2,873 | -1.314568 / -1.314568 (2.9e-15); 243 |
| 3 the 40 calendars: largest gap to the gate's own calendar t; rows equal | 2.7e-15; yes | 2.0e-14; yes |
| 4 calendar rank of 41: adapter / own / record | 15 / 15 / 15 | 2 / 2 / 2 |
| 5 hook against the gate's own null re-scaling (5 paths) | 4.0e-15 | 1.0e-14 |
| check A0 (per-draw t at r 0 and r 1% recomputed) | 0 / 0 | 0 / 0 |

**Found at the check (not foreseen in the card's wording of check 1):** W115's gate divides its
dose by the country SD and does not remove the country mean; the hook z-scores. The card already
said the country intercepts absorb the mean. So check 1 compares the within-country deviations.
Checks 2, 3 and 5 compare t directly, and they agree to 2e-14. R117's calendars use no rows
outside its k = 0 rows, and neither do W115's, so the planted term is never set to 0.

Each gate's draws use its own earlier seeds (R117: SEED 3628, gate index 25; W115: 3627 / 20).
The surrogate doses are therefore the same as in the stored draws, and the change comes from the
adapter alone.

## Result 1: power on one yardstick (rule (d), %, 1,000 PS draws)

| Gate | adapter | r 0 | r 0.5% | r 1% | r 2% | r 4% | r50 | IR at r 1% |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| R117 | k = 0 scale (tally-8) | 2.9 | 11.6 | 18.1 | 29.7 | 49.5 | > 4% | 0.400 |
| R117 | **per calendar** | 3.4 | 10.5 | **15.8** | 24.7 | 40.2 | > 4% | 0.358 |
| W115 | k = 0 scale (tally-7) | 2.0 | 10.1 | 15.5 | 30.3 | 57.3 | 3.45% | 0.255 |
| W115 | **per calendar** | 2.0 | 10.3 | **15.3** | 30.5 | 57.8 | 3.43% | 0.255 |
| R114 | per calendar (tally-r114) | 1.8 | 8.7 | 14.2 | 25.7 | 47.5 | > 4% | 0.330 |

**The R114 / R117 pair on one yardstick.** R114's pass rate minus R117's, in points, on the
tally grid (r 0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4%):

- against R117 on the old adapter: -1.1, -3.2, -2.9, -3.8, -3.9, -4.8, -4.9, -4.0, -2.7, -2.0
  (R114 below everywhere, as tally-r114 found);
- against R117 per calendar: -1.6, -3.0, -1.8, -1.3, -1.6, -1.4, -0.7, **+1.0, +5.2, +7.3**.

So R114 is now the stronger gate at r of 2% and more. R117's size at r 0 is 3.4%, below the
card's 6% line. Re-scaling each calendar makes R117's comparison harder in the same way as
R114's: the gate's real dose is compared with calendars that are each z-scored on their own
rows.

## Result 2: the readings (tally-9's pieces, R114 in, 95%)

Baselines: the stored draws without R114 reproduce `results/tally-9.json`, and with R114 they
reproduce `results/tally-r114.json` (reading B). The largest gap is **0** for both.

| Reading | tally-9 + R114 (baseline) | R117 adapted | W115 adapted | **both adapted** | both, without R114 | change |
|---|---:|---:|---:|---:|---:|---:|
| equity common r without W41, horizon-matched (SUMMARY's working figure) | 0.47% | 0.47% | 0.47% | **0.47%** | 0.47% | 0 |
| same, ordinary / calibrated / without R111 | 0.47% / 0.50% / 0.47% | same | same | same | same | 0 |
| as carded (with W41), horizon-matched | 0.10% | 0.10% | 0.10% | 0.10% | 0.10% | 0 |
| without W41, E-S2 | 1.52% | 1.52% | 1.52% | **1.52%** | 1.52% | 0 |
| **J3 main** / J3 S1 / tally-2's calibrated eight | 0.58% / 0.65% / 0.58% | same | same | **same** | same | 0 |
| **equity IR95, eleven** | 0.224 | 0.224 | 0.224 | **0.224** | 0.224 | 0 |
| **equity IR95, with additions** | 0.213 | 0.213 | 0.213 | **0.213** | 0.213 | 0 |
| IR95 without W41 / with additions without W41 | 0.244 / 0.232 | same | same | same | same | 0 |
| IR95 with additions, E-S2 | 0.474 | 0.474 | 0.474 | **0.474** | 0.474 | 0 |

The largest absolute change on every column is 0, at the readings' own resolution (r on the
0.01-point fine grid, IR to 0.001). **Headline moves** (more than 10%, or a change in the quoted
rounding): **none**.

**Monte Carlo error** (2,000 resamples of the R117 and W115 draws, the rest fixed; 5% / median
/ 95%): HM common r without W41 0.47 / 0.47 / 0.47%, J3 main 0.58 / 0.58 / 0.58%, IR eleven
0.224 / 0.224 / 0.224, IR with additions 0.213 / 0.213 / 0.213. The spread is zero.

**Leave one out** (25% line, both adapted): as in tally-9. The HM common r without W41 is
carried by F5 and W125 (each +30% when left out). Neither IR reading is carried by any single
gate (the largest change is W125 at +14% on the eleven). R117, W115, R114, R111, R106 and W121
each change it by 0%.

## p8-exit-1 (coordinator's data rule, received mid-lane)

The rule: no new lane may read P8-origin files. The W50 and W53-W56 designs are built from such
files.

- **Files read in this lane** (audit hook on every `open`, run on the check path and on the
  report path):
  - The checks read only R117's and W115's own inputs: the EC survey and Eurostat folders of
    sentiment-eu-1 and sentiment-eu-rep-1, lending-standards-1, the market-return files and the
    factor file. They also read the private registry, for paths only.
  - The report reads only earlier lanes' computed per-draw summaries (tally-1 to tally-9,
    tally-joint-1, panel-power-1, tally-r114, this lane) and the results JSON.
  - **Nothing under a P8-origin folder is opened.** No W50 or W53-W56 design is rebuilt, and no
    check E is recomputed: the bindings come from tally-7 / tally-8 / tally-9 / tally-r114's
    stored check-E files.
- **Still dependent:** the readings use the stored per-draw summaries of W50 and of the joint
  five (W53-W56, W59). Earlier lanes computed those from P8-origin data. Every tally since tally-2
  does the same. Whether stored statistics fall under p8-exit-1 is the lead's call. This lane
  neither reads nor recomputes them.
- **Conservative bindings (sensitivity, as the coordinator asked):** every check E pair of a
  new gate with W50 or W53-W56 is set to bound and marked "excluded under p8-exit-1". That adds
  19 pairs: R111, R117, R114 with all five; W121 with W50, W53, W54, W55 (W121-W56 was already
  bound). Result: **every reading unchanged**, both on the stored draws and with both gates
  adapted (largest change 0). These gates' own curves already lie above the products of factors
  they would be bound to, so the Frechet minimum keeps the same value.

## Reading (post hoc)

1. The yardstick inconsistency that tally-r114 named is gone. R114, R117 and W115 are now all
   simulated the way their gates run. Every z-within-country panel gate in the equity family now
   has its own calendars in its PS draws.
2. Re-scaling each calendar costs R117 power at large r (-9 points at r 4%), as it did for R114.
   A dose that is z-scored on every calendar's own rows makes the earlier-dose comparison
   harder. W115's calendars barely differ from its k = 0-scaled ones (gap 0.041 at most in
   tally-7), so its power barely moves.
3. On the true yardstick R114 is the stronger of the pair from r 2% up. In the Frechet minimum
   {R111, R117, R114, ...} this changes nothing, because R111 and the chained factors lie lower
   at every r. The zero change does not depend on R114 (the "without R114" column is 0 too).
4. **Proposed for SUMMARY (the lead decides):** no number changes. One sentence for the tally
   paragraph: "R114, R117 and W115, the gates that re-scale their dose per calendar, now all run
   on the per-calendar adapter (tally-r114, tally-calendar-adapters). R117's power at r 1% is
   15.8% on that yardstick (18.1% before). Every equity reading stands (common r without W41
   0.47% horizon-matched, J3 0.58%, IR95 0.224 / 0.213), also when every check E pair with W50 or
   W53-W56 is bound (p8-exit-1)."

## Guess against result

- Adapters reproduce to under 1e-12, ranks 15 / 2 of 41 on both: **right** (3e-15 / 2e-14;
  15 / 2).
- W115's power changes by under 1 point at every r: **right** (largest change +0.5 at r 4%).
- R117's power at r 1% between 13% and 20%: **right** (15.8%).
- R114 at or below R117 at most grid points but not at every one: **right** (above at r 2%,
  3%, 4%).
- W115 changes nothing: **right**. R117 changes nothing in common r and IR: **right**.
- J3 moves 0-5%: **right at the edge** (0).
- No headline moves: **right**.

## Limits

- Post hoc in every sense: known fails, and a yardstick choice made after earlier results.
- A zero change is a property of the Frechet bound. Under a joint simulation of the linked
  gates (tally-10-joint) R117's weaker curve would count. This lane does not measure that.
- The p8-exit-1 sensitivity changes only bindings. The stored draws of W50 and W53-W56 still
  enter every reading (see above).
- Inherits the earlier tallies' limits: rule (d) as one yardstick, the PS error model, a lag-0
  linear plant, a grid that stops at 4% (R117's and R114's r50 are above it), and Frechet bounds
  within check E.

## Do not redo

R117's and W115's 1,000 PS draws on the per-calendar adapter (seeds as stated) and their
checks.

## Follow-ups (not run)

- **tally-10-joint** (separate lane): use this lane's R117 and W115 draws (cache
  `tally-calendar-adapters/`) in place of the stored tally-7 / tally-8 ones, so that the joint
  simulation runs on one yardstick.
- **Lead:** decide whether stored per-draw statistics of P8-origin gates (W50, W53-W56) fall
  under p8-exit-1. If they do, every equity tally reading needs a version without them (the joint
  five carry the HM common r: +30% when left out).

## Rows in `tries.md`

One `note` row (the adapters, their checks, the power of both gates, the readings unchanged, the
p8-exit-1 sensitivity). It does not count as a try of a strategy or gate. No gate row, no count
change.
