# machine-1: rules for what to test, how, and when to stop

Methods lane `machine-1`, 2026-12-22/23 (UTC). Made-up worlds only: no outcome read, no gate, no
verdict, nothing re-scored, no count change, no download. `SUMMARY`, `BAR`, the register and the
ledger are not edited.

## Answer

1. **Against today's rules at their strongest, the new rules find 2.1 times [2.0, 2.3] the real winners in the
   ordinary world at 10% false finds**, with "unused data" read as the project reads it (no gate of ours has
   seen the outcomes). With the looser reading (no test of the same mechanism has) it is 1.8 times [1.6, 2.0].
   So the gain needs no change of that rule. In the world most like our record (`sparse`) it is 3.7 and 2.6.
2. **The range is wide:** 1.2 times where strong ideas are plentiful (`rich`), about 1.9 with little spare data,
   and 0.9 to 1.2 in the trial's four simple cells, where the new rules are no better.
3. **At their own setting the new rules stay under 10% false in every kind of world that has winners**: 0% to 4%,
   and 9% [5%, 12%] where most data is spoiled and nobody knows it.
4. **That setting is cautious.** The gains "at 10% false" loosen the claim lines of both sides until each reaches 10%.
   As frozen, without loosening, the new rules find 1.4 times what today's strongest rules find at 10% false in the
   ordinary world (1.3 with the looser reading), and fewer in `rich` and the simple cells.
5. **The looser pass line of the early trial finds nothing extra.** At the same share of false finds,
   Benjamini-Hochberg finds 0.95 to 0.98 times what the fixed line finds.
6. **Old gates:** no past gate becomes a candidate. The least unlikely has a 92% chance of being false.

These are our own worlds. The test on hidden worlds, made by someone else, is not in this note.

- Code: `research/lib/machinesim1.py` (worlds), `machinerules1.py` (rules), `machinescore1.py` (one scoring command),
  `machinebar1.py`, `machinebrief1.py`, `machinereread1.py`; tests `tests/test_machine1.py`; world files:
  [`machine-format.md`](machine-format.md).
- Numbers: `results/machine-1-check2.json` (seed 404, the table below), `-stress.json` (hard cases), `-reread.json`,
  `-brief.json`, `-own-bar.json`, `-variants.txt`. About the first version only: `-check.json` (seed 202), `-design.json`.

## The one check of the second freeze (commit b27cf5ea, seed 404, 200 worlds a kind, 134 tests a world)

Run once, after the freeze. Winners per world, false share of all finds in brackets, each rule at its own setting. Gains are
the new rules over today's, with 90% ranges over worlds. "Strongest": a find by either of today's routes counts, and
follow-ups wait at the back of the queue. "As run": follow-ups go straight after their parent.

### Unused by any test of ours (the project's own rule)

| World | Today, as run | Today, strongest | New | Gain at today's strongest's own false share | Gain at 10% false | At 10% false, over today as run |
|---|---|---|---|---|---|---|
| ordinary | 1.64 (4%) | 1.75 (2%) | 4.56 (1% [0, 1]) | 3.1 [2.4, 3.4] | 2.1 [2.0, 2.3] | 2.6 [2.4, 3.0] |
| sparse | 0.46 (13%) | 0.45 (11%) | 1.09 (0% [0, 1]) | 3.3 [2.5, 3.8] | 3.7 [2.4, 5.9] | 4.4 [2.7, 6.4] |
| rich | 4.61 (1%) | 5.47 (1%) | 10.59 (0% [0, 1]) | 2.0 [1.7, 2.1] | 1.2 [1.2, 1.3] | 1.7 [1.6, 1.8] |
| live-size | 0.53 (7%) | 0.47 (6%) | 0.91 (1% [0, 2]) | 5.2 [2.4, 6.4] | 4.3 [3.4, 6.3] | 5.1 [3.6, 6.7] |
| crowded | 1.10 (8%) | 1.52 (5%) | 3.63 (0% [0, 1]) | 3.0 [2.2, 3.3] | 1.9 [1.7, 2.1] | 4.0 [3.2, 5.3] |
| slow | 1.17 (6%) | 1.29 (3%) | 4.01 (2% [1, 2]) | 3.8 [2.9, 4.3] | 2.7 [2.5, 3.0] | 4.0 [3.2, 4.8] |
| fickle | 2.02 (14%) | 2.56 (6%) | 4.69 (0% [0, 0]) | 2.4 [2.1, 2.5] | 2.0 [1.7, 2.3] | 4.6 [3.5, 5.9] |
| leaky | 0.85 (11%) | 0.85 (9%) | 2.31 (1% [1, 2]) | 3.4 [2.9, 4.0] | 3.1 [2.8, 4.6] | 4.1 [3.0, 6.2] |
| mislabelled | 2.02 (14%) | 2.56 (6%) | 4.71 (0% [0, 0]) | 2.4 [2.1, 2.5] | 2.0 [1.7, 2.2] | 4.6 [3.5, 5.8] |
| searched | 0.62 (72%) | 0.74 (51%) | 1.00 (9% [5, 12]) | 2.4 [2.0, 2.7] | 21.6 [9.0, 41.6] | 18.0 [10.7, 42.4] |
| reacting | 1.22 (4%) | 1.19 (3%) | 3.59 (1% [0, 1]) | 3.6 [3.0, 4.1] | 2.6 [2.2, 3.1] | 3.0 [2.6, 3.4] |
| linked | 1.61 (6%) | 1.67 (4%) | 4.43 (1% [0, 1]) | 3.3 [2.8, 3.5] | 2.3 [2.0, 2.7] | 3.1 [2.8, 3.7] |
| scarce | 1.15 (3%) | 1.26 (2%) | 2.52 (2% [1, 3]) | 1.9 [1.3, 2.6] | 1.9 [1.7, 2.3] | 2.7 [2.4, 3.2] |
| strange | 0.56 (10%) | 0.49 (6%) | 2.84 (3% [2, 4]) | 6.7 [4.8, 8.3] | 5.3 [4.3, 7.2] | 8.2 [5.1, 20.0] |
| worst | 0.16 (67%) | 0.36 (37%) | 1.07 (0% [0, 1]) | 4.3 [3.5, 5.4] | 18.1 [8.4, 100.1] | 54.4 [15.5, 136.6] |
| ideal-30-50 | 8.00 (0%) | 8.00 (0%) | 15.81 (0% [0, 0]) | 1.9 [1.2, 2.0] | 1.1 [1.1, 1.1] | 1.1 [1.1, 1.1] |
| ideal-10-50 | 2.76 (1%) | 2.76 (1%) | 4.88 (1% [0, 1]) | 1.7 [1.3, 1.8] | 1.1 [1.1, 1.2] | 1.1 [1.1, 1.2] |
| ideal-30-30 | 1.83 (1%) | 1.83 (1%) | 1.08 (0% [0, 1]) | 1.3 [0.3, 1.7] | 1.0 [0.9, 1.1] | 1.0 [0.9, 1.1] |
| ideal-10-30 | 0.60 (2%) | 0.60 (2%) | 0.53 (0% [0, 0]) | 1.4 [0.7, 1.9] | 1.2 [1.1, 1.4] | 1.2 [1.1, 1.4] |
| empty | 0, claims in 12% of worlds | 0, claims in 8% of worlds | 0, claims in 0% of worlds | - | - | - |

### Unused by this mechanism (looser)

| World | Today, as run | Today, strongest | New | Gain at today's strongest's own false share | Gain at 10% false | At 10% false, over today as run |
|---|---|---|---|---|---|---|
| ordinary | 2.61 (6%) | 2.98 (6%) | 4.89 (2% [1, 2]) | 1.9 [1.8, 2.2] | 1.8 [1.6, 2.0] | 2.2 [2.0, 2.5] |
| sparse | 0.74 (25%) | 0.80 (18%) | 1.07 (2% [0, 3]) | 2.0 [1.7, 2.2] | 2.6 [2.0, 5.4] | 3.9 [2.4, 5.7] |
| rich | 6.72 (2%) | 8.52 (2%) | 11.90 (1% [0, 1]) | 1.5 [1.4, 1.6] | 1.2 [1.2, 1.3] | 1.7 [1.6, 1.7] |
| live-size | 1.18 (13%) | 1.25 (9%) | 1.16 (2% [0, 3]) | 2.7 [2.1, 3.3] | 2.8 [2.2, 5.2] | 4.4 [2.7, 14.8] |
| crowded | 1.48 (12%) | 2.46 (7%) | 4.14 (1% [0, 1]) | 2.1 [1.8, 2.2] | 1.7 [1.5, 2.0] | 4.0 [3.3, 5.2] |
| slow | 1.89 (12%) | 2.26 (9%) | 4.22 (2% [1, 3]) | 2.7 [2.3, 2.9] | 2.5 [2.2, 3.4] | 3.5 [3.0, 4.3] |
| fickle | 2.90 (18%) | 4.11 (8%) | 5.18 (3% [2, 3]) | 1.6 [1.5, 1.7] | 1.5 [1.4, 1.6] | 3.5 [3.0, 4.7] |
| leaky | 1.41 (19%) | 1.58 (16%) | 2.48 (3% [2, 4]) | 2.2 [1.9, 2.5] | 2.7 [2.2, 3.7] | 3.4 [2.5, 4.5] |
| mislabelled | 2.90 (18%) | 4.11 (8%) | 4.86 (0% [0, 1]) | 1.6 [1.5, 1.8] | 1.6 [1.4, 1.7] | 3.7 [3.2, 4.9] |
| searched | 1.02 (82%) | 1.44 (72%) | 0.83 (1% [0, 2]) | 1.7 [1.5, 1.8] | 8.5 [6.1, 14.8] | 14.4 [9.0, 22.9] |
| reacting | 2.06 (6%) | 2.17 (5%) | 3.75 (2% [1, 3]) | 2.3 [1.9, 2.5] | 2.0 [1.8, 2.1] | 2.2 [2.0, 2.4] |
| linked | 2.75 (10%) | 3.15 (8%) | 4.84 (2% [1, 3]) | 1.9 [1.7, 2.0] | 1.7 [1.6, 2.0] | 2.4 [2.2, 3.0] |
| scarce | 1.39 (5%) | 1.66 (4%) | 2.98 (3% [2, 5]) | 1.9 [1.5, 2.2] | 1.8 [1.5, 2.1] | 2.5 [2.2, 2.8] |
| strange | 1.17 (17%) | 1.23 (13%) | 3.03 (2% [1, 3]) | 4.1 [3.5, 4.5] | 5.5 [3.7, 7.4] | 6.2 [4.9, 7.7] |
| worst | 0.23 (67%) | 0.63 (46%) | 1.19 (4% [2, 6]) | 2.6 [2.2, 3.0] | 8.6 [5.3, 13.5] | 32.1 [18.3, 68.3] |
| ideal-30-50 | 8.00 (0%) | 8.00 (0%) | 14.41 (1% [1, 1]) | 1.3 [0.8, 1.5] | 1.1 [1.1, 1.1] | 1.1 [1.1, 1.1] |
| ideal-10-50 | 2.76 (1%) | 2.76 (1%) | 5.45 (3% [2, 3]) | 1.6 [1.3, 1.7] | 1.2 [1.1, 1.2] | 1.2 [1.1, 1.2] |
| ideal-30-30 | 1.83 (1%) | 1.83 (1%) | 0.69 (1% [0, 2]) | 0.5 [0.2, 1.0] | 0.9 [0.8, 1.0] | 0.9 [0.8, 1.0] |
| ideal-10-30 | 0.60 (2%) | 0.60 (2%) | 0.58 (1% [0, 2]) | 1.6 [0.8, 2.2] | 1.1 [0.9, 1.3] | 1.1 [0.9, 1.3] |
| empty | 0, claims in 28% of worlds | 0, claims in 25% of worlds | 0, claims in 0% of worlds | - | - | - |

Three harder cases with the frozen rules, on the design seed (101, 100 worlds, so practice):

| Case | False share, project's reading | False share, looser reading | Today's strongest |
|---|---|---|---|
| inputs that follow the outcome upwards or downwards | 8% | 10% (9.6%) | 20% and 29% |
| only later data sets spoiled, 4 in 10 the best of ten tries | 6% | 2% | 27% and 38% |
| no spare data at all, ordinary world | 2% | 3% | 4% |

With no spare data the gain at 10% false is 1.5 [1.1, 1.9] and 1.6 [1.2, 2.0].

## How we got here, mistakes included

**First freeze (b0f58fa1).** It was reported with a gain of 2.5 in the ordinary world. That was too high, and the
version was not safe:

- It was compared with a weaker form of today's rules. An outside critic found the stronger form used above; against
  it the ordinary gain was about 1.6.
- It called data unused if the same mechanism had not read it. Under the project's own rule the gain was gone in the
  critic's small trial (20 worlds).
- Its false finds passed 1 in 10 when used first data sets were called unused: 16% [14%, 17%] in `fickle` worlds, 11% [8%, 13%]
  in `leaky` ones (seed 303, our own stress test). With all data sets spoiled the critic found up to 78%.
- Its statistic looked ahead when an input reacts to past outcomes, as valuation ratios do: up to 12.7% false.

**A version between (210ef353, never frozen)** learned the flattery of first data sets only. Later ones still gave 20% to 62% false.

**Second freeze (b27cf5ea).** Every fix was designed on design worlds only (seed 101):

- a one-sided slow-noise filter, with the outcome's own past and the input's next surprise as controls;
- learned flattery for first and later data sets called unused, with its spread;
- both readings of "unused" are tracked while the rules run, and unused data is saved for confirmation when it is scarce;
- a claim needs unused data that stands on its own, or one test over R1's line; at most 8 relatives are tested per mechanism;
- no claim with more than a 25% chance of being false. Added last, after `worst` showed 14.5% false on design worlds.

**One choice of measure was also made after seeing results.** The dial that brings both sides to 10% false now loosens the
new rules' claim lines too, as it always did for today's. On design worlds that moved the project-reading gain in
`ordinary` from 1.97 to 2.74 (2.1 on the fresh seed) and left the looser one at 1.83. Point 4 above does not depend on it.

**Count.** 24 variants of the rules and this one of the measure: `results/machine-1-variants.txt`. Seeds: 101 design, 202 and
303 first version, 404 this check. All four are used up.

## When reuse of data by an unrelated idea does harm

In these worlds the looser reading does little harm: 0% to 4% false. That is partly built in, because unrelated ideas
always have unrelated inputs here. Ideas crowded on the same markets (`crowded`) and slow noise shared by all markets
(`linked`) were tried, and stay at 1% and 2%. Unrelated ideas with similar inputs were not tried. Reuse does harm when:

- **inputs move together:** two "different" ideas are then one idea tested twice on the same luck;
- **the same shock drives many finds:** one crisis can make several unrelated ideas look right at once. Each may be
  within its limit, but the false finds come in a bunch;
- **the next idea is picked after seeing the outcomes.** This is the worst case and the usual one in real research. It
  makes the new idea a follow-up of the old result, whatever its family number says. The worlds model it only for
  follow-ups that are declared.

The project's rule guards against all three, and costs few winners (4.6 against 4.9 a world). Our advice is to keep it.

## The limit of the 1 in 10 promise

The promise holds only as far as "unused" is true. If most data has been searched and nobody says so, the share of
false finds climbs towards 1 in 10 (`searched`: 9%), and heavier spoiling than we tried can pass it. The rules correct for
flattery by comparing tests with each other; they cannot see it if all data is flattered alike. Signs to look for:

- the average z of tests on "unused" data is well above zero while few ideas are strong;
- finds fail on months that came after the card was written. Those months cannot have been searched, so they are the real check.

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
"unused" data in truth used; `scarce` little spare data; `mislabelled` is `fickle` with every used first data set called unused; `searched` 5% real, with 6 in 10 data
sets of every kind the best of ten tries and all called unused; `reacting` half the inputs fall after a good
outcome; `linked` an idea's inputs alike on all its markets,
and slow noise shared by them; `strange` noise and sizes the rules do not assume;
`worst` 5% real and most of these troubles at once; `empty` nothing real; `ideal-*` the trial's own cells (one data set per idea, no complications).

## The rules

(1) One statistic: outcomes scaled by their recent volatility, slow movements given little weight, the input's
reaction to the past taken out. (2) Every six tests, judge each mechanism with its relatives and follow-ups as one, and learn
from all tests together how many ideas are real and how much each kind of data flatters. (3) Spend the next tests where a true
find per test is likeliest. An idea that disappoints falls down the list; that is the stop. (4) While unused data is scarcer
than tests, try ideas on used data first. (5) Claim the surest ideas, each with proof on unused data or over R1's line and at
most a 25% chance of being false, while the average chance is at most 10%.

The promise is an average. Each claim should be shown with its own chance of being false.

The by-hand version (`simple`) goes over 10% false in 15 of 19 kinds of world under the project's reading (15% in the
ordinary one). Do not use it.

## What the comparison leaves out

- The rule in force since December (a new card needs 70% power at a pooled IR of 0.30, about 155 years of data) allows no
  test at all in these worlds. It cannot be run here, so it is not scored; the comparison uses the more generous earlier practice.
- The bar for strategies (`BAR.md` and the promotion tests) is not modelled. A find here is a candidate far below that bar.
- The gain counts tests, not the work of finding a second data set. A missing second set was named on only about 21 of 101 cards;
  whether the others have one was not checked.
- An input that rides the outcome's own trend counts as a false find here. Compare such an idea with a plain trend rule.
- In `worst`, `searched` and `live-size` the ratios are large because today's rules find almost nothing. Read the winners.
- The new rules and these worlds share ideas about what noise looks like. A fresh seed does not test that; hidden worlds do.

## Score any set of worlds

    uv run python research/lib/machinescore1.py score DIR --json OUT.json

One table a kind is made again with `machinesim1.py make DIR KIND 200 404`, then the command above.

## The old gates, read again (candidates only)

The gates' rows are not in the repository, so the new statistic cannot be computed for any of them.
This reads each **recorded** t, scaled by the gate's real-null spread. 113 gates could be read; 16 have
no usable t or length in the record (listed in the JSON); five of the 134 have no row of their own in
`gate-null.md`'s tables. The estimated share of real mechanisms is 4.5%. The least unlikely are W32 (92% false),
W114 with W117 (93%), W73 (94%) and W45 (94%). None is a candidate. Reading the rows themselves
needs the owner's computer, for every gate. **No verdict changes.**
