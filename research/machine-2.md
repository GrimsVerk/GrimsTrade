# machine-2: the repaired rules, which failed

Methods lane `machine-2`, 2026-12-23 (UTC). Made-up worlds only: no real outcome read, no verdict changed, nothing downloaded.
`machine`, its statistic, its check and their scores are the files of commit 4a4c0fd4, byte for byte (`tests/test_machine2.py`).

**Status: FAILED its hidden test. Do not use its verdict.** `machine` with its check passed the same test and leads: [`next-test.md`](next-test.md).
There is no new variant.

## The hidden test

1,800 worlds from a generator whose builder had not read the rules. The pass rule was written before the repair began. Run once, on commit 75088303. Winners per world,
false share of finds in brackets, each rule at its own setting. First number: unused by this mechanism. Second: unused by any test of ours.

| Worlds | Today, strongest | `machine` with its check | `machine2` |
|---|---|---|---|
| **like our record (400)** | 0.70 (16%) / 0.63 (15%) | 0.92 (1%) / 0.89 (2%) | 0.96 (**11%**) / 0.93 (**13%**) |
| **rougher (300)** | 0.53 (22%) / 0.48 (20%) | 0.77 (3%) / 0.84 (3%) | 0.95 (**26%**) / 0.96 (**29%**) |
| **most inputs answer prices (300)** | 0.69 (20%) / 0.63 (21%) | 0.69 (3%) / 0.66 (2%) | 1.17 (**37%**) / 1.25 (**36%**) |
| little unused data (200) | 0.39 (15%) / 0.35 (10%) | 0.31 (2%) / 0.32 (3%) | 0.36 (16%) / 0.38 (19%) |
| heavier picking (200) | 0.65 (27%) / 0.60 (24%) | 0.60 (2%) / 0.64 (1%) | 0.68 (13%) / 0.70 (12%) |
| faults in the data (200) | 0.51 (21%) / 0.42 (22%) | 0.63 (1%) / 0.59 (2%) | 0.77 (8%) / 0.73 (11%) |
| nothing real (200): worlds with a claim | 12% / 9% | 0% / 1% | 20% / 20% |

| Needed, both meanings, first three rows decide | `machine2` | `machine` with its check |
|---|---|---|
| at most 10% false in all three | **no**: 11% to 37% | yes: 1% to 3% |
| at 10% false, 1.5 times today's winners in worlds like our record | yes: 2.05 / 2.04 | yes: 4.2 / 4.6 |
| 0.9 times the winners of `machine` with its check | yes: 1.05 / 1.04 | - |

- `machine2` finds no more than `machine` with its check in worlds like our record (0.96 against 0.92), with 7 to 10 times the false share. Its surest finds are the false ones: at 10% false it keeps 0.00
  to 0.02 winners in the second and third row.
- The gain of `machine` with its check over today's rules is 4.2 [2.6, 6.4] and 4.6 [2.5, 6.9] at 10% false, but 1.3 and 1.4 at own settings, in worlds like our record. Where most inputs answer prices
  it is 1.0 at own settings: the check throws most of those data sets out.
- If any yes of the three counted, each rule on its own tests: 14% to 34% false. If all three must say yes: 0% to 2% false, and about 70% to 80% of the winners of `machine` with its check are lost (first three rows).
- Numbers: `results/machine-2-hidden.json`.

**These worlds are now open.** They were read for the next section. Nothing changed after looking at them can be called tested on them, and no further hidden test is planned.

## Why it failed

**In one sentence:** it took out of the input what the WHOLE past outcome could have made of it, but these inputs had answered only the NEW part of the price, and what was taken out too much is itself
a trace of the slow part that comes next month.

Step by step, for an input that falls after gains:

1. A month's outcome has a part that is new and a part that is late (a stale price) or slow (drift). The input answers the new part at once.
2. The repair fits the input on past outcomes and removes the fit. It cannot tell the two parts apart, so it removes an answer to both.
3. The input never answered the late part. So the "rest" now contains the late part, with a plus sign.
4. The late part goes on next month. The rest goes with the next outcome, although the input itself foretells nothing.

An input that rises after gains gets the opposite sign and a z that is too low. So only inputs that fall after gains make false finds.

**Shown on the hidden worlds.** False finds against false ideas tested, first three rows together (390 false finds among 99,828 tested; project's meaning):

| Input of the false idea | Share of false finds | Share of false ideas tested | One false find in |
|---|---|---|---|
| **falls after gains, within the same month** | **79%** | 6.5% | 21 |
| no answer of its own, but a relative of an earlier idea | 11% | 18% | 410 |
| falls after gains, later | 7% | 13% | 440 |
| rises after gains, same month | 0% (none) | 5.5% | - |
| rises after gains, later | 1% | 10% | 2,600 |
| follows volatility only | 0% (one) | 6% | 6,200 |
| events or yearly inputs that answer prices | 0% (one) | 9% | 9,000 |
| no answer, no relative | 1% | 32% | 16,000 |

- By group the first line makes 67% (like our record), 77% (rougher) and 84% (most inputs answer). In the other meaning: 58%, 75%, 87%.
- Of those 310 false finds, 74% have a strong answer (more than 0.55 of the input's spread) and 76% are on a stale market.
- On single false data sets nobody had picked over (45 worlds of each group), strong same-month falls: the plain t averages 0.3 on stale markets and the repaired z **2.1**, with 38% over 2.5.
  On markets that are not stale it is 0.5 and 4%. For inputs that rise it is -2.0 and 0%. Without an answer it is 0.0.
- The check stops these: 0% to 1% of the strong ones pass it, 4% to 10% of the middle ones, 32% to 48% of the weak ones.
- Fear inputs, which the critic and the designer had named as the weakest spot, played no part by themselves.

**Shown by a small experiment** in worlds of our own (`machinestudy2.py part`, seed 1901, 600 tests a line). The input falls after gains and foretells nothing by itself:

| Outcome | Input answers | Plain t | Repaired z | Over 2.5 |
|---|---|---|---|---|
| 55% of it priced late | only the new part | 0.1 | **5.4** | 99.8% |
| 55% of it priced late | the whole outcome | -6.1 | 0.0 | 0.5% |
| 10% slow drift | only the new part | 0.1 | **1.6** | 17% |
| 10% slow drift | the whole outcome | -1.8 | 0.1 | 0.3% |
| no late or slow part | only the new part | 0.0 | 0.0 | 0% |

**Why our own worlds did not show it.** There an input answered the whole outcome, late part and drift included, which is exactly the case the repair is right for. The one form that answers news alone
was made a month later on purpose, because at once it would truly have predicted our kind of stale price (`react_to` in `machinesim2.py`). So the case that failed was left out by the designer, knowingly, with a reason that holds for
those worlds only. The repair was checked against the designer's own picture of a reaction, in hundreds of cells, and never against another picture.

**Is it an error of the statistic?** It answers another question. Such an input together with the past outcomes does say something about the next month: it shows which part of the last move was late. The input alone
does not, and that is what an idea claims and what the test counts.

**Only likely, not shown:** that the relatives (11%) inherited their answer from the idea they copy (the detail files do not say so for each one); that slow drift explains the false finds on markets that are not stale; how real
inputs behave. A real valuation ratio answers the whole price, late part included. That would suit the repair better than these worlds did, but nobody has measured it.

**The mark for past prices** (`past_prices` in the command) did not exist in these worlds, so `machine2` was scored without it. A person would have marked some of these inputs, such as valuation ratios. How many
is not known, so this does not rescue the result.

**An idea for a mend, not built and not tested:** let the repaired evidence count only where the plain link between input and next outcome has the same sign and a size to match. A rest that predicts while the whole input does not is
the mark of this fault. It would need new hidden worlds.

---

# What was believed before the hidden test

Everything below is practice, from the designer's own worlds. **The safety shown there did not hold.** It is kept as the record of how the rules were built.

## The practice result

- In our own worlds like the record, rougher ones and ones where every input reacts, 1% to 4% of the finds of `machine2` were false. An outside critic's own worlds gave 0% to 8%.
- It found 1.1 to 1.8 times the winners of `machine` with its check in worlds like our record or rougher, 2.6 to 3.0 times where all react, 0.9 to 1.0 in calm ones.
- So we proposed it as leader without a check. The hidden test says no to both.

## What was wrong, and the repair

An input that reacts to past outcomes looked like one that predicts them. The first statistic modelled the outcomes to correct for it, and was wrong whenever the
model was: with stale prices, or a reaction within the month.

The new one (`clean_z` in `research/lib/machinerules2.py`) works on the input instead:

- It splits the input into the part that past outcomes made (estimated on the last six, and carried on by the input's own memory) and the rest. It keeps the rest.
- The thought was: if the idea is false, the rest has nothing to do with any outcome, earlier or later. **This is wrong** when the input answers only part of the outcome (see above).
- Slow drift and a one-month echo are then filtered out of both sides, for precision and the right error bars.
- The price: an input that reacts strongly loses part of its evidence.

`machine` chooses the tests on this evidence with its own code. The claim lines are new: average chance of being false at most 10%, no single one above 40%,
and either z of 2 in one test or z of 1 over all unused data.

The fault is well known as Stambaugh's bias (Stambaugh 1999). We compared four ways round it. The standard answers are a corrected regression (Amihud and Hurvich 2004)
and IVX (Kostakis, Magdalinos and Stamatogiannis 2015; with the residuals added, Demetrescu and Rodrigues 2016). IVX looked safe in our worlds but kept a small bias (0.1 to 0.3)
and found less. Keeping the input's own part is close in spirit to the residual form. Every variant, 69 in all with those of machine-1, is in `results/machine-1-variants.txt`.

## The evidence when nothing is real

Fresh seed 1801. Share of tests over a z of 2.5 (right is 0.6%), average and worst cell:

| Study | Cells | First statistic | Repaired | Mean z, repaired (right is 0) |
|---|---|---|---|---|
| every mix of stale prices, slow noise, fat tails and reactions of 0 to 0.7, 0 to 3 months late | 200 | 4.0%, worst 54% | 0.4%, worst 2.0% | -0.23 to 0.28 |
| reactions not allowed for: to signs, falls or volatility, 7 months late, changing sides, yearly | 60 | 8.0%, worst 71% | 0.5%, worst 2.7% | -0.68 to 0.29 |
| outcomes not allowed for: longer echoes, swings, breaks | 55 | 4.5%, worst 64% | 0.4%, worst 3.0% | -1.53 to 0.14 |

One cell is left out of the last row: a yearly rhythm in both input and outcome, which is a true link.

What a real effect loses (Sharpe ratio 0.4, mean z, first statistic / repaired): no reaction 2.21 / 2.34, reaction -0.4 1.88 / 2.11, reaction +0.7 2.16 / 1.41.

## Whole programmes, fresh seed 1701

134 tests a world. Winners per world, false share of the finds in brackets, with a 90% range for `machine2`. "Own programmes": each rule spends its own 134 tests.
"Same tests": `machine2` picks the tests and all three judge them, as in the command. \* 8% of ideas real, stale prices and reactions set after our record.

### Unused by any test of ours (the project's own rule)

| Worlds | Today, strongest | `machine` with its check | `machine2` | Winners at 10% false: today / with check / `machine2` | Any yes, own programmes | Any yes, same tests | All yes, same tests |
|---|---|---|---|---|---|---|---|
| like the record\*, 200 | 0.56 (31%) | 1.22 (2%) | 1.70 (3% [1, 4]) | 0.01 / 1.85 / 2.25 | 1.92 (14%) | 1.85 (12%) | 0.64 (1%) |
| like the record, reaction one month late\*, 200 | 0.58 (57%) | 1.23 (2%) | 1.71 (2% [1, 4]) | 0.01 / 1.86 / 2.26 | 1.96 (30%) | 1.91 (36%) | 0.64 (1%) |
| rough, 200 | 0.79 (34%) | 1.20 (2%) | 1.75 (3% [2, 5]) | 0.01 / 1.88 / 2.29 | 2.20 (17%) | 2.13 (19%) | 0.56 (0%) |
| every input reacts, 200 | 0.69 (45%) | 0.41 (2%) | 1.23 (1% [0, 2]) | 0.00 / 0.63 / 1.72 | 1.60 (26%) | 1.55 (30%) | 0.15 (0%) |
| all rough\*, 150 | 0.39 (75%) | 0.86 (2%) | 1.52 (3% [2, 5]) | 0.00 / 1.23 / 1.91 | 1.78 (41%) | 1.68 (51%) | 0.23 (0%) |
| calm, 100 | 1.06 (13%) | 1.72 (1%) | 1.72 (2% [1, 4]) | 0.87 / 2.60 / 2.59 | 2.24 (9%) | 2.26 (9%) | 1.04 (0%) |
| `sparse`, 200 | 0.40 (16%) | 1.22 (2%) | 1.40 (4% [2, 7]) | 0.27 / 1.61 / 1.75 | 1.50 (8%) | 1.49 (6%) | 0.64 (2%) |
| `ordinary`, 150 | 1.54 (3%) | 4.21 (1%) | 5.21 (3% [2, 5]) | 3.43 / 6.44 / 6.61 | 5.71 (4%) | 5.49 (4%) | 2.27 (0%) |
| `searched`, 100 | 0.90 (51%) | 1.37 (5%) | 1.60 (9% [6, 13]) | 0.15 / 1.70 / 1.74 | 1.93 (37%) | 1.96 (30%) | 0.99 (3%) |
| `scarce`, 100 | 1.60 (2%) | 2.67 (3%) | 3.08 (4% [2, 6]) | 3.38 / 5.23 / 4.73 | 3.62 (4%) | 3.65 (4%) | 1.65 (1%) |
| `worst`, 100 | 0.44 (36%) | 1.12 (0%) | 1.25 (2% [0, 3]) | 0.04 / 1.42 / 1.38 | 1.40 (16%) | 1.36 (14%) | 0.63 (0%) |
| nothing real (share of worlds with a claim), 150 | 34% | 1% | 0% | - | 35% | 29% | 0% |

### Unused by this mechanism (looser)

| Worlds | Today, strongest | `machine` with its check | `machine2` | Winners at 10% false: today / with check / `machine2` | Any yes, own programmes | Any yes, same tests | All yes, same tests |
|---|---|---|---|---|---|---|---|
| like the record\*, 200 | 1.14 (42%) | 1.25 (4%) | 1.36 (3% [1, 4]) | 0.18 / 1.71 / 1.89 | 2.00 (31%) | 1.75 (20%) | 0.74 (1%) |
| like the record, reaction one month late\*, 200 | 1.17 (61%) | 1.25 (4%) | 1.33 (4% [2, 5]) | 0.01 / 1.69 / 1.95 | 2.03 (48%) | 1.79 (40%) | 0.74 (1%) |
| rough, 200 | 1.27 (41%) | 1.36 (1%) | 1.72 (4% [3, 6]) | 0.01 / 1.69 / 2.38 | 2.52 (28%) | 2.19 (22%) | 0.60 (2%) |
| every input reacts, 200 | 1.07 (54%) | 0.50 (1%) | 1.28 (4% [2, 6]) | 0.05 / 0.68 / 1.76 | 1.94 (40%) | 1.70 (34%) | 0.18 (0%) |
| all rough\*, 150 | 0.75 (82%) | 0.87 (4%) | 1.35 (2% [1, 4]) | 0.00 / 1.13 / 1.75 | 1.83 (66%) | 1.65 (56%) | 0.31 (0%) |
| calm, 100 | 1.65 (17%) | 1.80 (5%) | 1.63 (5% [2, 9]) | 1.14 / 2.43 / 2.39 | 2.57 (15%) | 2.17 (12%) | 1.10 (0%) |
| `sparse`, 200 | 0.77 (24%) | 1.12 (4%) | 1.18 (4% [2, 6]) | 0.39 / 1.47 / 1.55 | 1.43 (16%) | 1.39 (10%) | 0.72 (1%) |
| `ordinary`, 150 | 2.91 (5%) | 4.65 (2%) | 5.07 (3% [2, 3]) | 4.29 / 6.61 / 6.91 | 6.17 (4%) | 5.52 (5%) | 2.72 (0%) |
| `searched`, 100 | 1.71 (70%) | 1.12 (0%) | 1.11 (0% [0, 0]) | 0.41 / 1.73 / 1.72 | 2.08 (66%) | 2.04 (44%) | 0.97 (0%) |
| `scarce`, 100 | 2.01 (4%) | 3.16 (2%) | 3.37 (2% [1, 3]) | 3.57 / 4.87 / 5.03 | 4.01 (4%) | 3.93 (3%) | 1.85 (1%) |
| `worst`, 100 | 0.65 (48%) | 1.21 (5%) | 1.23 (8% [4, 11]) | 0.13 / 1.36 / 1.38 | 1.52 (32%) | 1.32 (14%) | 0.61 (2%) |
| nothing real (share of worlds with a claim), 150 | 59% | 1% | 0% | - | 60% | 39% | 0% |

- **At own settings `machine2` finds 3 times the winners of today's strongest rules** in worlds like our record (1.1 to 1.2 times under the looser meaning), at a fraction of their false share. At 10% false the ratio is far
  higher but says little: there today's rules find almost nothing in these worlds.
- `searched` and `worst` come closest to the 10% line: 9% [6, 13] under one meaning, 8% [4, 11] under the other.
- The rougher worlds draw their noise, reactions and shapes anew for each world, in a wide spread (`research/lib/machinesim2.py`).

## What was known to be weak

- **Inputs that measure fear** (past volatility, worst month, memory of a crash). Where volatility rises after falls and outcomes have a little memory, the evidence is
  too kind to "buy after fear": the critic found a mean z of +0.6, and 1.5% to 3.2% of tests over 2.5 instead of 0.6%. With three more data sets it is 5.5% to 10.5%. More data does not cure
  it. In whole programmes the false share was 3% to 6% with 40% such ideas, and 8.3% [2.1, 16.2] with only such ideas (2.9% under the other meaning of "unused").
  Left as it is: another round of tuning on it would fit our own worlds. Such ideas count as made from past prices.
- **Ideas made from past prices.** 3% to 5% of the evidence is left for one to three months, about a third for a valuation ratio, a third to a half for twelve-month
  momentum. Without the mark, 49 of 134 tests went to them in the critic's programmes like our record.
- **Long sums of past outcomes, turned round** (five-year reversal): the mean z is +0.6 when nothing is real.
- **Searched data** that nobody marked as searched: 9% [6, 13] false.
- **An input that leads because another market's prices are stale** counts as real. It does predict, but may not be tradable.
- Small numbers: about 1.4 to 1.7 winners in a programme of 134 tests.

## Rule for data that say nothing

A legal file can make a statistic divide by zero, for example an event only in the last 11 months with yearly outcomes. Such a data set now counts as no evidence for every rule. The other cases found:
yearly sums that never change, outcomes that stand still for the first 60 months, two markets of which one stands still in the months they share. All other numbers stay the same: 34 worlds
from earlier seeds were scored again, with files equal byte for byte.

One event only, monthly, is not mended: today's statistic gives it a huge t. That is today's rule as it is, and it counts against `today_best` where such inputs occur.

## Repeat

    uv run python research/lib/machinescore2.py score DIR --work FOLDER --part 1/8 --minutes 18 --json OUT.json
    uv run python research/lib/machinescore2.py dev KIND N SEED
    uv run python research/lib/machinestudy2.py grid|odd|strange|past|part|power N SEED

World files: [`machine-format.md`](machine-format.md). Code: `machinerules2.py` (rules), `machinescore2.py` (scorer), `machinesim2.py` (rougher worlds), `machinestudy2.py` (studies
of the statistic). Numbers: `results/machine-2-check.json`, `results/machine-2-statistic.json`, `results/machine-2-hidden.json`, `results/machine-2-cause.json`. Seeds used for design: 1101 to 1605, for this check: 1701 and 1801.
