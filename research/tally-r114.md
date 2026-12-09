# tally-r114: R114 now reproduces exactly and enters the equity family, but it changes no reading: it is weaker than R117 at every effect size and bound to it, so the Frechet minimum never picks it (every equity reading of tally-8 and tally-9 moves by exactly 0)

**Readings provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative).** (p8-slip-2; see the note at the end.)

**Verdict: R114 is in, and nothing moves. A new adapter fits each earlier-dose calendar on the
gate's own rows and re-scales the dose and controls within country on each calendar, as the
gate itself does. It reproduces R114 exactly: the k = 0 fit and all 40 calendars to 2e-15, rows
equal, real-t rank 1 of 41 as in the record. So R114 enters the equity family by tally-7's
rules (rule (d), joins J3), as tally-8's card had put it. Its power is low: 14.2% at r 1%, r50
above 4%, IR at r 1% 0.33, size 1.8%. Check E binds it to R117 (+0.57 on 5,534 cells) and
R111 (-0.31 on 272), and across calendars to W39 (+0.38, 34 cells) and R53 (-0.29, 36 cells).
R114's pass rate lies below R117's at every grid point of r, so in every Frechet minimum it
joins, R117 or R111 sets the value. Every reading of tally-8 (the card's headline set) and of
tally-9 (now SUMMARY's set) is unchanged to the last digit. Change 0, Monte Carlo spread 0.
Bond not touched.**

Lane `tally-r114`, 2026-12-09 (UTC; follow-up of tally-8 / tally-9; descriptive, **post hoc by
construction**; desktop cache). Branch `tally-r114` (from `main` e6af11a3; `origin/main` merged
after #519 landed), PR #528. Research only: no strategy, no new gate, **nothing re-scored, no
verdict or count change, no mechanism resurrected, nothing adopted**. No download (0 bytes, no
network). New per-draw summaries (40 batches, about 2 MB) and small JSON files are in the local
cache (`tally-r114/`).

- Card [`cards/tally-r114.md`](cards/tally-r114.md), pushed before any number (064b9a6c).
- Code: `research/lib/tallyr114.py` (per-calendar adapter, extended fitter, checks, draws,
  check A0), `research/lib/tallyr114_report.py` (cross-calendar check E, readings A and B);
  offline tests `tests/test_tallyr114.py` (5).
- Checks: [`results/tally-r114-check.md`](results/tally-r114-check.md) (before any rate).
  Tables: [`results/tally-r114.md`](results/tally-r114.md), every number in
  `results/tally-r114.json`.
- Compute: 3 processes x 1 BLAS thread; 1,000 PS draws in about 2 min; report about 12 min.

## In plain words

tally-8 had to leave R114 out. The gate rescales its inputs separately for every comparison
calendar, and tally-8's simulator could not do that. This lane's simulator copies the gate
exactly, so R114 now counts. But R114 is a weak gate. It has 16 smaller European markets over
19 years, so even a real effect of 1% would show up only about one time in seven. Its dose is
also strongly tied to R117's, which runs on the same countries. The tally's cautious rule counts
two tied gates as one: the stronger. R117 is stronger than R114 at every effect size, so
adding R114 changes nothing.

## Family entry (card, decided before any number)

By tally-7's rules (tally-8's card): a failed panel gate (16 markets, DK t by month) with a
12-month return outcome, so **equity, rule (d), joins J3**. The only open point was the check,
because the PS fitter has to load the design. The card met it with one stated extension of
`panelpower1.batch_stats`: each calendar on its own rows and basis, plus a hook that z-scores
every fitted dose column within country on the fit's rows (k = 0, the 40 calendars, the IAAFT
surrogates, the nested S draws), as the gate's own fit and S null do. With the identity hook it
equals `batch_stats` (offline test, 1e-12). Only R114 uses it. R117 and the other
z-within-country gates keep their stored k = 0-scaled draws (stated on the card; follow-up).

## Checks (before any rate; all pass)

| Check | result |
|---|---|
| dose column vs the gate's design | 8.9e-16 |
| t at k = 0: adapter / own fit | -2.098655 / -2.098655 (gap 1.8e-15), 2,864 rows, record -2.10 |
| the 40 calendars: largest gap to `fit(gate_rows(shift = s))` | 2.1e-15, rows equal on all 40 |
| real-t rank of 41: adapter / own | 1 / 1 (tally-8's k = 0-scaled adapter gave 4) |
| hook vs the gate's own S-null re-z-scoring (5 paths) | 3.6e-15 |
| check A0 (per-draw t at r 0 and r 1% recomputed) | 0 / 0 |

1,438 row-calendar instances (over the 40) fall outside the k = 0 rows; the planted term is 0
there (no own-month dose; card).

**Check E, same calendar (tally-8's):** R114 with R117 +0.574 (5,534 cells), with R111 -0.313
(272), **both bound**; W121 and W41 share no market. So the monthly new-gate group becomes
{R111, R117, R114} (one minimum). **Across calendars (tally-9's aggregation, for reading B):**
bound with W39 (+0.377, 34 cells; sensitivities +0.52 / +0.45 / +0.32) and R53 (-0.285, 36
cells). The rest are independent: R106 -0.02 (35), W125 -0.01 (36), R106b -0.23 on only 13 cells.
No quarterly gate shares a market.

## Result: R114's power (rule (d), %, 1,000 PS draws, SEED 3628, gate index 24)

| rows | years | r 0 | r 0.5% | r 1% | r 2% | r 4% | r50 | single-gate r95 | IR at r 1% |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2,864 | 19.0 | 1.8 | 8.7 | **14.2** | 25.7 | 47.5 | > 4% | > 4% | 0.330 |

R117 (tally-8, same countries, k = 0-scaled adapter): 2.9 / 11.6 / 18.1 / 29.7 / 49.5. R114's
pass rate is lower at **every** point of the r grid (0 to 4%), so its fail curve lies above
R117's everywhere. In a Frechet minimum with R117 it can never set the value.

## Readings

**A (card headline): tally-8's readings, by tally-8's own report code.** Baseline (unchanged
code) against `results/tally-8.json`: gap 0. With R114: **every reading identical** (largest
absolute change 0.0). Equity common r without W41 0.35% (0.43% without R111), as carded 0.14%,
calibrated 0.36%, E-S2 0.64%; J3 main 0.51%, S1 0.57%; calibrated eight 0.52%; equity IR95
eleven 0.223, with additions 0.193, without W41 0.246 / 0.211, E-S2 0.320. Monte Carlo error
(2,000 resamples of R114's draws): zero width on all four headline readings. Leave one out:
dropping R114 changes nothing; no single gate carries either IR reading (as tally-8).

**B (secondary): tally-9's readings, by tally-9's pieces, R114 added last to its Frechet
order.** #519 merged during the lane, so `origin/main` was merged in. Baseline against
`results/tally-9.json`: gap 0. With R114, every value is again **identical**. Horizon-matched
common r without W41 0.47%, J3 0.58%, equity IR95 0.224 / with additions 0.213, E-S2 1.52% /
0.474. R114's cross-calendar links (W39, R53) pull nothing new into tally-9's chain: R114 sits
in the same minimum as R111 and R117, and their curves are lower.

**Headline moves** (card: more than 10% or a change in the quoted rounding): **none**.

## Reading (post hoc)

1. R114 was the one equity panel fail left out of the tallies. With it in, the tally
   covers every failed panel gate that tally-7's rules admit, up to W125. The numbers in
   SUMMARY stand as they are.
2. The zero change does not depend on the order of the Frechet steps or on the
   cross-calendar links. R114 is bound to R117 in both readings, and R117 is the stronger gate
   at every r on the grid. Under the independent product (which check E rules out for this
   pair) R114 would tighten the readings slightly. That is not a reading of this lane.
3. Why R114 is weak: 2,864 rows, but 16 smaller markets over 19 years with a 12-month
   overlapping outcome (DK 12 lags), a persistent dose, and its own re-scaling per calendar.
   Its size at r 0 is 1.8%. The re-scaled calendars are a slightly harder comparison than the
   k = 0-scaled ones (post hoc; not tested here).

## Guess against result

Adapter reproduces to under 1e-12, rank 1 on both (**right**: 2e-15, 1 / 1). Power at r 1%
20-35% (**wrong**: 14.2%); r50 above 1.5% (**right**, > 4%); size at most 5% (**right**,
1.8%); IR at r 1% about 0.4 (**wrong**: 0.33). Check E: R114-R117 bound above 0.5 (**right**,
+0.57); R114-R111 bound (**right**, -0.31); W121 / W41 no shared market (**right**). Common r
unchanged (**right**); J3 tightens 0-8% (**right at the edge**: 0); IR moves under 3% (**right**,
0); no headline moves (**right**). B: binds into tally-9's chain across calendars via R106
(**wrong**: via W39 and R53, not R106) and changes nothing (**right**).

## Limits

- Post hoc in every sense (a known fail; the set and the rules were defined after the results).
- R114 is the only gate on the per-calendar adapter. R117, W114's design sibling, stays on the
  k = 0-scaled adapter, so the pair R114-R117 is compared on slightly different yardsticks.
  R117's own rank side agreed under both (tally-8), and its curve is the one that binds here.
  Re-running R117 on the per-calendar adapter could move its curve and with it the J3 and IR
  readings; not done (tally-8's "do not redo"; follow-up).
- The planted term is 0 on the 1,438 row-calendar instances without an own-month dose (card).
- Inherits tally-8's and tally-9's limits (rule (d) as a uniform yardstick, PS error model,
  lag-0 linear plant, grid top 4%, Frechet bounds within check E).

## Do not redo

R114's 1,000 PS draws (SEED 3628, gate index 24, per-calendar adapter) and its check E (same
calendar and across calendars).

## Follow-ups (not run)

- **DEEPER:** run R117 (and W115, the other z-within-country gate) on the per-calendar adapter
  so that the gates sharing R114's design use one yardstick. R117's curve sets the R111 / R117 /
  R114 minimum in J3, so that run could move J3. `tallyr114.Rescaled` takes any gate whose
  calendars have their own rows.
- tally-10-joint (separate lane) should include R114 in the joint simulation of the linked
  gates: under a joint null it is no longer dominated by a minimum, and it adds a little.

## Rows in `tries.md`

One `note` row (R114's entry, adapter checks, power, check E, readings A and B unchanged), not
counted as a try of a strategy or gate. No gate row, no count change.

## Note 2026-12-09 (p8-slip-2): P8-origin inputs read after p8-exit-1

After p8-exit-1 (PR #406, merged 2026-12-08 10:21 UTC; the rule: no lane reads a P8-origin file) this lane read P8-origin files for check E (R114 against W50 and W53-W55's designs); those pairs share no cell (n = 0), so no number came from them and none is withdrawn. The readings were computed before 08:55 UTC 2026-12-09 from cached null draws that include W50 and W53-W55's: they stay as recorded, marked provisional (CoS ruling 2026-12-09 13:27 UTC); nothing new may build on them and no decision may cite them; the bond readings are provisional too (W63, re-sourcing pending).
