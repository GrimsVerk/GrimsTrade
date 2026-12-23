# machine-1: rules for what to test, how, and when to stop

Methods lane `machine-1`, 2026-12-22/23 (UTC). Made-up worlds only: no outcome read, no gate, no
verdict, nothing re-scored, no count change, no download. `SUMMARY`, `BAR`, the register and the
ledger are not edited.

- Code: `research/lib/machinesim1.py` (worlds), `machinerules1.py` (today's rules and the new
  ones), `machinescore1.py` (one scoring command), `machinebar1.py`, `machinebrief1.py`,
  `machinereread1.py`; tests `tests/test_machine1.py`; world files: [`machine-format.md`](machine-format.md).
- Numbers: `results/machine-1-brief.json`, `-own-bar.json`, `-design.json` (seed 101, used for
  design), `-check.json` (seed 202, run once after the freeze), `-reread.json`, `-variants.txt`
  (every setting tried).

## Answer

1. **The looser pass line finds nothing extra.** The trial's four results reproduce (28% -> 58% of
   real effects in the kindest cell). At the same pooled share of false finds, Benjamini-Hochberg
   finds 0.95 to 0.98 times what the fixed line finds. All of its gain is a looser line, and where
   only 10% of ideas are real its pooled false share is 12% and 18%, over the 1 in 10 asked for.
2. **Better choice of tests does find more**, at equal false finds, when ideas have a second data
   set nobody has looked at. Table below.
3. **Without spare data the gain is under twice**: about 1.7 times in the ordinary world (design worlds) and
   1.1 to 1.3 times in the four idealised cells. So the first job of a new idea is to find unused data.
4. **Old gates:** no past gate becomes a candidate. The surest has a 90% chance of being false.

## The check on unused worlds (seed 202, 200 worlds a kind, 134 tests a world)

Winners per world, false share of all finds in brackets, each rule at its own setting. Gains are
the new rules over today's, with 90% ranges over worlds. "Today, one test": the gate's own pass line
(R1). "Today, two tests": kill-only, then replication. The last two columns compare with whichever
of the two is stronger at 10% false.

| World | Today, one test | Today, two tests | New | Gain at the share of "one test" | Gain at the share of "two tests" | New, at 10% false | By hand, at 10% false |
|---|---|---|---|---|---|---|---|
| ordinary | 1.17 (2%) | 2.43 (8%) | 6.34 (7%) | 4.6 [3.9, 5.2] | 2.8 [2.5, 3.0] | 2.5 [2.4, 2.9] | 2.0 [1.9, 2.3] |
| rich | 3.95 (1%) | 5.74 (3%) | 13.14 (8%) | 2.7 [2.2, 2.8] | 2.2 [2.0, 2.3] | 1.7 [1.6, 1.8] | 1.4 [1.3, 1.5] |
| sparse | 0.34 (10%) | 0.62 (28%) | 1.14 (5%) | 4.1 [3.3, 5.1] | 2.7 [2.4, 3.1] | 3.5 [2.6, 4.5] | 2.4 [1.8, 3.1] |
| live-size | 0.34 (8%) | 0.98 (19%) | 2.00 (4%) | 9.2 [4.6, 11.1] | 5.5 [3.9, 6.1] | 7.2 [4.9, 22.4] | 5.8 [4.0, 18.2] |
| crowded | 0.69 (9%) | 1.45 (15%) | 4.95 (9%) | 7.7 [5.5, 8.6] | 3.7 [3.4, 4.2] | 4.4 [3.6, 5.0] | 2.7 [2.3, 3.1] |
| slow | 0.79 (2%) | 1.74 (14%) | 5.63 (8%) | 5.7 [4.3, 6.9] | 3.9 [3.4, 4.2] | 4.3 [3.4, 5.2] | 3.5 [2.8, 4.2] |
| fickle | 1.85 (6%) | 2.57 (20%) | 5.59 (5%) | 3.2 [2.9, 3.5] | 2.7 [2.5, 2.8] | 3.0 [2.7, 3.4] | 2.3 [2.0, 2.7] |
| leaky | 0.54 (6%) | 1.31 (19%) | 2.88 (8%) | 5.5 [4.4, 6.3] | 2.7 [2.5, 3.0] | 3.1 [2.7, 4.3] | 2.2 [1.9, 3.1] |
| scarce | 1.26 (4%) | 0.59 (10%) | 3.44 (5%) | 2.4 [2.0, 2.9] | 7.7 [6.2, 9.2] | 2.1 [1.9, 2.5] | 1.9 [1.7, 2.3] |
| strange | 0.26 (5%) | 1.04 (17%) | 3.38 (5%) | 11.4 [7.5, 14.0] | 4.6 [3.9, 5.4] | 5.3 [4.2, 7.6] | 4.8 [3.7, 6.5] |
| worst | 0.15 (39%) | 0.27 (75%) | 1.26 (4%) | 10.1 [7.6, 13.1] | 7.2 [5.8, 9.4] | 15.1 [7.8, 44.0] | 8.7 [4.5, 27.4] |
| empty | 0, claims in 6% of worlds | 0, claims in 27% | 0, claims in 0% | - | - | - | - |
| ideal-30-50 | 7.85 (0%) | 0 (no second data) | 24.21 (2%) | 1.4 [1.4, 1.5] | - | 1.2 [1.2, 1.2] | 1.2 [1.1, 1.2] |
| ideal-10-50 | 2.65 (0%) | 0 (no second data) | 5.45 (2%) | 1.3 [1.0, 1.8] | - | 1.2 [1.2, 1.3] | 1.4 [1.3, 1.4] |
| ideal-30-30 | 1.82 (0%) | 0 (no second data) | 4.67 (1%) | 1.5 [1.4, 1.6] | - | 1.3 [1.2, 1.4] | 1.3 [1.2, 1.5] |
| ideal-10-30 | 0.65 (2%) | 0 (no second data) | 0.57 (3%) | 1.1 [0.8, 1.9] | - | 1.1 [0.9, 1.4] | 1.3 [1.1, 1.5] |

The rules strictly in force since December (a new card needs 70% power at a pooled IR of 0.30, about
155 years of data) allow no test at all in these worlds, so they find nothing. The comparison uses
the more generous earlier practice.

## Second freeze: what the first one let through

The first freeze (b0f58fa1) trusted the label "nobody has used this data". A stress test after it
(seed 303) called every first data set unused, picked over or not. False finds then passed 1 in 10
where most first data sets were picked over: 16% [14%, 17%] in `fickle` worlds (9 in 10 picked over), 11%
[8%, 13%] in `leaky`, 7% in `sparse`. The table above belongs to the first freeze.

The fix: the rules now also learn, from all tests together, how much first data sets flatter ideas even
when they are called unused (`BIAS`, second column). It was designed on design worlds only (seed 101,
100 worlds a kind). There, false finds in the mislabelled `fickle` worlds fall from 15.8% to 4.2%, and
winners at 10% false change by -2% to +5% over ten kinds of world. At its own setting the rule claims a
little less: 5.4 winners against 5.7 in the ordinary world.

This was one variant, taken as first written. With it, 16 settings of the new rules were tried in all:
seven values of the 10% dial, three of the promise threshold, two wave sizes, one each of the spread
between data sets and the link between relatives, an early stop of the whole hunt, and this. They are in
`results/machine-1-variants.txt` (the early stop in `-design.json`). The case is now a kind of its own, `mislabelled`.

## Where the gain comes from (ordinary world, winners per world at 10% false, seed 202)

| Step (each adds to the last) | Winners at 10% false |
|---|---|
| Today, the stronger form | 2.8 [2.4, 3.0] |
| Sharper measurement, same tests | 3.7 [3.4, 4.0] |
| Adding up two or three unused data sets | 4.3 [3.9, 4.6] |
| Choosing each next test by what it is likely to find, relatives judged together | 7.1 [6.8, 7.5] |

On the design seed: with no spare data the gain is 1.66 [1.34, 2.00] times; with every record twice
as long 2.19 [2.00, 2.53]; with 300 ideas waiting instead of 150, 3.47 [3.08, 4.09]. Stopping the whole hunt early
saves tests but finds fewer winners (`machine_quit`).

## The worlds

150 waiting ideas, 134 leg tests, records as long and as persistent as the 75 measured gates, the
gate's own simulated and real-null pass lines, shared markets, fat tails, moving volatility, slow noise,
siblings on related inputs, follow-up ideas that exist only if the parent's first test was
promising, effects that differ between data sets, and first data sets that were already picked over.

**Does it look like our record?** Slow noise, flattery and follow-ups were set so that they do. In
the world with few real ideas the first-test z averages 0.39 and is positive in 64% of tests, with 12
kill-only passes per 124 gates. The record: 0.44, 63% and 10. All ten recorded passes then failed
their second test. That happens in 27% of such worlds. The record fits a world with few real ideas better than the ordinary one.
About 80 of 101 gate cards do not say that a second sample is missing; the worlds give 85% of ideas one.

Kinds: `ordinary` 20% real; `rich` 30%, and larger effects; `sparse` 5%; `live-size` 30% real, effects half as big; `crowded` ideas on the
same markets; `slow` more slow noise; `fickle` effects that change between data sets; `leaky` 10% real and 30% of
"unused" data in truth used; `scarce` little spare data; `strange` noise and sizes the rules do not assume;
`worst` 5% real and most of these troubles at once; `empty` nothing real; `ideal-*` the trial's own cells (one data set per idea, no complications).

## The rules

**By computer (`machine`).** (1) One statistic: outcomes scaled by their recent volatility, slow
movements given little weight. (2) Test the legs that no study and no earlier idea has used, longest
first; a used leg counts for less and can never make a find by itself. (3) After each six tests, judge every
mechanism with its relatives and follow-ups as one, and learn from all tests together how many ideas are
real and how much used data flatters. (4) Spend the next tests where a true find per test is likeliest. An
idea that disappoints falls down the list; that is the stop. (5) Claim the surest ideas while the
average chance of a false one is at most 10%.

**By hand (`simple`).** Unused data only, longest first; drop an idea whose running z is under 0.5; add the
data sets up; one Benjamini-Hochberg line at 10% over all ideas started. It orders ideas nearly as well,
but its own line lets too many false finds in (see the JSON), so use a stricter q if used at all.

## Score any set of worlds

    uv run python research/lib/machinescore1.py score DIR --json OUT.json

## The old gates, read again (candidates only)

The gates' rows are not in the repository, so the new statistic cannot be computed for any of them.
This reads each **recorded** t, scaled by the gate's real-null spread. 113 gates could be read; 16 have
no usable t or length in the record (listed in the JSON); five of the 134 have no row of their own in
`gate-null.md`'s tables. The estimated share of real mechanisms is 5%. The least unlikely are W32 (90% false),
W114 with W117 (91%), W73 (91%), W99 (93%) and W45 (93%). None is a candidate. Reading the rows themselves
needs the owner's computer, for every gate. **No verdict changes.**

## Limits

- The worlds are ours. The rules and the worlds share ideas about what noise looks like; `strange` breaks
  some of them on purpose, and sealed worlds from someone else are the real test.
- "Unused" is a claim about history. When 30% of it is false (`leaky`) the share of false finds rises but
  stays under 1 in 10. More leakage was not tried.
- The gain counts tests, not the work of finding a second data set.
- In the worst world the ratio is large because today's rules find almost nothing. Read the winners.
