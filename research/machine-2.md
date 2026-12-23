# machine-2: the repaired rules

Methods lane `machine-2`, 2026-12-23 (UTC). Made-up worlds only: no real outcome read, no verdict changed, nothing downloaded.
`machine`, its statistic, its check and their scores are the files of commit 4a4c0fd4, byte for byte (`tests/test_machine2.py`).

**Status: frozen, not yet through a hidden test.** All numbers here are practice, from worlds made by the designer of the rules.
The first version looked just as safe in its own worlds (1% to 3% false) and had 9.5% in the hidden ones.

## Answer

1. **The fault is repaired in our worlds.** In worlds like our record, rougher ones and ones where every input reacts to past outcomes,
   1% to 4% of the finds of `machine2` are false on fresh seeds. The highest upper end of a 90% range is 6%. An outside critic's own worlds gave 0% to 8%.
2. **It finds more than `machine` with its check** wherever inputs react: 1.1 to 1.8 times as many winners in worlds like our record or rougher, 2.6 to 3.0 times
   where all react. In calm worlds they are about equal (0.9 to 1.0). Under the looser meaning of "unused" the gain in worlds like our record is small (1.1).
3. **It needs no check, so it reads no outcome before a test.**
4. **It cannot judge ideas made from past prices** of the same market. Those are marked by hand and left to today's rule: [`next-test.md`](next-test.md).
5. **`machine2` should lead.** Counting an idea as found when ANY of the three rules says yes makes 4% to 66% of the finds false. When ALL must
   agree it is 0% to 3%, and 40% to 90% of the winners are gone.

## What was wrong, and the repair

An input that reacts to past outcomes looked like one that predicts them. The first statistic modelled the outcomes to correct for it, and was wrong whenever the
model was: with stale prices, or a reaction within the month.

The new one (`clean_z` in `research/lib/machinerules2.py`) works on the input instead:

- It splits the input into the part that past outcomes made (estimated on the last six, and carried on by the input's own memory) and the rest. It keeps the rest.
- If the idea is false, the rest has nothing to do with any outcome, earlier or later. So it cannot go with them except by luck, whatever the outcomes look like.
- Slow drift and a one-month echo are then filtered out of both sides, for precision and the right error bars.
- The price: an input that reacts strongly loses part of its evidence.

`machine` chooses the tests on this evidence with its own code. The claim lines are new: average chance of being false at most 10%, no single one above 40%,
and either z of 2 in one test or z of 1 over all unused data.

The fault is well known as Stambaugh's bias (Stambaugh 1999). We compared four ways round it. The standard answers are a corrected regression (Amihud and Hurvich 2004)
and IVX (Kostakis, Magdalinos and Stamatogiannis 2015; with the residuals added, Demetrescu and Rodrigues 2016). IVX was safe here but kept a small bias (0.1 to 0.3)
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

## Three verdicts: which leads

`machine2`, if it passes the hidden test. The other two are written beside it and never make a candidate. "Any yes" fails the 10% line in 9 of 11 kinds of world under at least one meaning of "unused", because
the false finds of today's rule come along.

## What is still weak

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

**What an attacker should try first:** fear inputs in markets with crashes, several data sets for each idea, and only 2% of ideas real.

## Rule for data that say nothing

A legal file can make a statistic divide by zero, for example an event only in the last 11 months with yearly outcomes. Such a data set now counts as no evidence for every rule. The other cases found:
yearly sums that never change, outcomes that stand still for the first 60 months, two markets of which one stands still in the months they share. All other numbers stay the same: 34 worlds
from earlier seeds were scored again, with files equal byte for byte.

One event only, monthly, is not mended: today's statistic gives it a huge t. That is today's rule as it is, and it counts against `today_best` where such inputs occur.

## Repeat

    uv run python research/lib/machinescore2.py score DIR --work FOLDER --part 1/8 --minutes 18 --json OUT.json
    uv run python research/lib/machinescore2.py dev KIND N SEED
    uv run python research/lib/machinestudy2.py grid|odd|strange|past|power N SEED

World files: [`machine-format.md`](machine-format.md). Code: `machinerules2.py` (rules), `machinescore2.py` (scorer), `machinesim2.py` (rougher worlds), `machinestudy2.py` (studies
of the statistic). Numbers: `results/machine-2-check.json`, `results/machine-2-statistic.json`. Seeds used for design: 1101 to 1605, for this check: 1701 and 1801.
