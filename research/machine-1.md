# machine-1: rules for what to test, how, and when to stop

Methods lane `machine-1`, 2026-12-22/23 (UTC). Made-up worlds only: no outcome read, no gate, no
verdict, nothing re-scored, no count change, no download. `SUMMARY`, `BAR`, the register and the
ledger are not edited.

## Answer

1. **The rules passed the hidden test.** In 300 simulated programmes made like our record by someone who had not seen the
   rules, they find 2.4 times [1.8, 4.4] the real winners of today's rules at their strongest, at 10% false finds, under the project's
   meaning of "unused" (no gate of ours has seen the outcomes). Under the looser one it is 2.3 [1.6, 4.1]. Needed: 2.0 for both.
2. **The pass is narrow.** At their own setting 9.5% [6.9, 12.3] and 9.3% [6.6, 12.0] of the finds are false. Allowed: 10%.
   Both ranges reach past the lines.
3. **It does not hold everywhere.** With rougher noise a third of the finds are false (33.5% and 31.8%). **Do not use the rules
   when the input reacts to past outcomes, least of all where prices are stale.** `research/lib/machinecheck1.py` tests a data set for that first.
4. **The numbers are small.** One programme of 134 tests ends with about 0.9 real winners, against 0.5 for today's rules.
5. No past gate becomes a candidate. The least unlikely has a 92% chance of being false.

**Later the same day, a second hidden test** (1,800 new worlds, run once): these rules **with their check** had 1% to 3% false finds in all three deciding groups, also the rougher one, and 4.2 / 4.7 times the winners of
today's rules at 10% false in worlds like our record (1.3 / 1.4 times at own settings). They lead new tests, with the check always on. A repaired version without a check failed:
[`machine-2.md`](machine-2.md). How to use it: [`next-test.md`](next-test.md).

What the owner has to choose, in plain words: [`machine-1-choice.md`](machine-1-choice.md).

## The hidden test

1,300 worlds from a separate generator, written from the public record. Its builder had not seen the rules, and the pass line was
fixed in writing first. Run once on commit b27cf5ea. Numbers: `results/machine-1-hidden.json`. Gains are over `today_best`
at 10% false; "own" is the new rules' false share at their own setting. Project's meaning first, looser meaning second.

| Group | Gain at 10% false | Own false share | Today's own false share |
|---|---|---|---|
| **like our record (300 worlds, decides)** | 2.4 [1.8, 4.4] / 2.3 [1.6, 4.1] | 9.5% / 9.3% | 18% |
| **rougher noise** | 3.5 [1.1, 5.9] / 3.3 [1.0, 5.9] | **33.5% / 31.8%** | 17% |
| little unused data | **1.8** [1.1, 4.1] / **1.5** [1.0, 3.9] | 9.0% / 9.5% | 12% |
| nothing real (worlds with a claim) | - | 5% / 4.5% of worlds | 9.5% of worlds |
| more real ideas, smaller effects | 4.7 [1.2, 54] / 4.2 [1.3, 51] | 8.4% / 8.3% | 17% |
| heavier picking | 2.3 [0.7, 12] / **1.0** [0.5, 12] | **10.8%** / 9.9% | 32% |

- **The late change of the dial does not decide the main group.** At the frozen setting, without any dial for the new rules, they find 0.93 and 0.95
  winners a world. `today_best` finds 0.41 when tuned to 10% false. That is 2.2 and 2.3 times. No range was computed for this ratio.
- In the rougher group the gain at 10% false is not a reason to use the rules: nobody can turn that dial without knowing the
  answers. At today's own false share the gain there is 1.2 [0.8, 1.8], so none is shown.
- Where little data is unused the rules are safe enough but find less than twice as much.
- The rules' own false share was 1% to 3% in most of our worlds and is 9.5% here. Our worlds were too kind: they had
  no stale prices, and only one kind had reacting inputs.

## Where the rules must not be used

**Likely cause.** The hidden worlds are spent as a test, so this was looked for in our own. We turned on the differences of the rougher group one at a time in our own worlds (few real ideas, seed 505, 200 worlds each,
sizes are our guesses). False share of the frozen rules at their own setting:

| Change | Project's meaning | Looser meaning |
|---|---|---|
| none (few real ideas, 8% real) | 2% | 3% |
| slow noise three times larger | 2% | 4% |
| stale prices in 7 of 10 markets | 5% | 3% |
| fatter tails | 1% | 2% |
| wilder volatility | 2% | 2% |
| slower inputs | 3% | 3% |
| half the inputs react to past outcomes | 3% | 4% |
| **stale prices and reacting inputs** | 65% | 58% |
| everything except stale prices | 10% | 13% |
| everything | 60% | 48% |

No single change does it in this table. The common cause is an **input that reacts to past outcomes**, in two ways:

- **With stale prices**, where part of a month's move shows up a month late, whatever the delay of the reaction. The statistic removes an
  outcome's own past with one smooth average. A one-month echo does not fit that average, so it takes too much out, and the reacting input
  looks like a predictor. With no effect present its z then averages up to 1.6 instead of 0, and more on longer records.
- **When it reacts within one month**, as a valuation ratio does, even without stale prices: 14% [10, 16] false (next table). Inputs that move with the
  outcome ride its slow drift. The table above used a delay of three months and did not show this.

**The check** is `look(x, y).use` in `research/lib/machinecheck1.py`. It needs only the data and does not look at the link under test. It takes
the input's surprises (its change, less what its own last value explains) and correlates them with each of the last six outcomes. **If the strongest
correlation, times the square root of the number of months, is over 3, the input reacts: do not use the new rules on that data set.** Use today's
rule there, knowing that it also claims too much on such inputs, or find other data. The tool shows the one-month echo as well, for information.

How often it catches a single data set (seed 808): 91% to 94% when the reaction has a correlation of 0.3, all when it is 0.7, but only **43% to 49% when it is 0.15**.
With stale prices such a weak reaction still moves z by up to 0.5. It flags 1% to 2% of data sets whose input does not react.

Frozen rules on whole programmes, flagged data left out (seed 808, 200 worlds each, run once; project's meaning; winners per world, false share in brackets):

| World | Data sets flagged | Without the check | With the check |
|---|---|---|---|
| neither | 2% | 1.85 (1% [1, 2]) | 1.78 (1% [0, 2]) |
| set like the record: 1 market in 3 stale, 27% of inputs react, two months late | 40% | 1.69 (6% [4, 8]) | 1.48 (3% [1, 4]) |
| the same, one month late | 40% | 1.71 (28% [24, 31]) | 1.48 (3% [1, 4]) |
| half the inputs react one month late, no stale prices | 64% | 1.48 (13% [10, 16]) | 0.94 (2% [0, 3]) |
| stale prices in 7 of 10 markets, half the inputs react three months late | 65% | 1.97 (66% [63, 69]) | 0.91 (2% [1, 4]) |
| the same, one month late | 65% | 1.71 (64% [60, 67]) | 0.91 (2% [0, 3]) |
| everything rougher | 64% | 1.65 (63% [59, 66]) | 0.82 (4% [1, 6]) |

Under the looser meaning no case is above 4.5% with the check. In worlds set like the record it costs about one winner in eight.

A first check asked for a reaction **and** an echo. It left 15% false (seed 606) when inputs react within a month, so it was dropped.

This was measured in our own worlds only. The first hidden worlds were not used for it. The second hidden test did use it: 3% false in the rougher group.

**A possible repair, not made.** Adding last month's outcome as a separate control brings the average z without effect from 0.87 to -0.14
when inputs react three months late, and from 1.21 to 0.17 with everything on, at no cost where a real effect is present. When they react within one
month a bias of -1.0 stays, so that case needs something more. It would be a new version of the rules, and needs new hidden worlds.

- Code: `research/lib/machinesim1.py` (worlds), `machinerules1.py` (rules), `machinescore1.py` (one scoring command),
  `machinebar1.py`, `machinebrief1.py`, `machinereread1.py`; tests `tests/test_machine1.py`; world files:
  [`machine-format.md`](machine-format.md).
- Numbers: `results/machine-1-check2.json` (seed 404, the table below), `-stress.json` (hard cases), `-reread.json`,
  `-brief.json`, `-own-bar.json`, `-variants.txt`, `-hidden.json` (hidden test), `-rough.json` (rougher noise and the check). About the first version only: `-check.json` (seed 202), `-design.json`.

## Our own check of the second freeze (commit b27cf5ea, seed 404, 200 worlds a kind, 134 tests a world)

In the ordinary world the gain at 10% false is 2.1 [2.0, 2.3] under the project's meaning and 1.8 [1.6, 2.0] under the looser one. It is 1.2 where
strong ideas are plentiful (`rich`) and 0.9 to 1.2 in the trial's four simple cells. At their own setting the new rules stay between 0% and 4% false,
and at 9% [5%, 12%] where most data is spoiled and nobody knows it. As frozen, without loosening their claim lines, they find 1.4 times
what today's strongest rules find at 10% false in the ordinary world, and fewer in `rich` and the simple cells. The early trial's looser pass line
finds nothing extra: 0.95 to 0.98 times today's winners at the same share of false finds.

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
| empty | 0, claims in 24 of 200 worlds | 0, claims in 17 of 200 | 0, claims in 1 of 200 | - | - | - |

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
| empty | 0, claims in 57 of 200 worlds | 0, claims in 50 of 200 | 0, claims in 1 of 200 | - | - | - |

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
`ordinary` from 1.97 to 2.74 (2.1 on the fresh seed) and left the looser one at 1.83. The figures at the frozen setting do not depend on it.

**Count.** 24 variants of the rules and this one of the measure: `results/machine-1-variants.txt`. Seeds: 101 design, 202 and
303 first version, 404 this check, 505, 606 and 808 the rougher noise. All are used up, and so are the hidden worlds.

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

The project's rule guards against all three, and costs few winners (4.6 against 4.9 a world). The hidden test agrees: 0.93 against 0.95. Our advice is to keep it.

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

The by-hand version (`simple`) goes over 10% false in 16 of 19 kinds of world under the project's reading (15% in the
ordinary one). Do not use it.

## What the comparison leaves out

- The rule in force since December (a new card needs 70% power at a pooled IR of 0.30, about 155 years of data) allows no
  test at all in these worlds. It cannot be run here, so it is not scored; the comparison uses the more generous earlier practice.
- The bar for strategies (`BAR.md` and the promotion tests) is not modelled. A find here is a candidate far below that bar.
- The gain counts tests, not the work of finding a second data set. A missing second set was named on only about 21 of 101 cards;
  whether the others have one was not checked.
- An input that rides the outcome's own trend counts as a false find here. Compare such an idea with a plain trend rule.
- In `worst`, `searched` and `live-size` the ratios are large because today's rules find almost nothing. Read the winners.
- The hidden generator is one person's picture of our record. How many ideas are real and how much data is unused are its biggest guesses.
- No real outcome was tested. The gain is shown in simulated markets only.

## Score any set of worlds

    uv run python research/lib/machinescore1.py score DIR --json OUT.json

After the freeze only the world maker changed: new switches, off unless asked for. The 20 kinds come out byte for byte the same,
and the statistic, the rules and the scorer are untouched.

One table a kind is made again with `machinesim1.py make DIR KIND 200 404`, then the command above.

## The old gates, read again (candidates only)

The gates' rows are not in the repository, so the new statistic cannot be computed for any of them.
This reads each **recorded** t, scaled by the gate's real-null spread. 113 gates could be read; 16 have
no usable t or length in the record (listed in the JSON); five of the 134 have no row of their own in
`gate-null.md`'s tables. The estimated share of real mechanisms is 4.5%. The least unlikely are W32 (92% false),
W114 with W117 (93%), W73 (94%) and W45 (94%). None is a candidate. Reading the rows themselves
needs the owner's computer, for every gate. **No verdict changes.**
