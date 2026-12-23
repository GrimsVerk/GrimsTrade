# The next test, and three verdicts side by side

One command keeps the list of ideas and results, names the next test and writes what three rules
say about each idea. It is for new tests only: no past verdict changes. All numbers here come from
simulated markets.

## Which verdict counts

One rule **leads**. It picks the tests, and only its "yes" makes an idea a candidate. The other two are
there to compare. Their "yes" never turns a "no" into a candidate. A candidate must still pass the
strategy bar (`BAR.md`).

The leading rule is one setting: `round --lead RULE`. It can change between rounds, never inside one.
A round is six tests.

| Column | Rule | Used on |
|---|---|---|
| `today` | one test over its own pass line, or two weaker passes, the second on unused data | all data |
| `machine` | the new rules of [`machine-1.md`](machine-1.md) | data that pass the reaction check |
| `machine2` | the repaired rules of [`machine-2.md`](machine-2.md); they still have to pass a hidden test | all data, except ideas made from past prices |

## How to use it

    uv run python research/lib/nexttest1.py add IDEA.json --data DIR
    uv run python research/lib/nexttest1.py check --data DIR
    uv run python research/lib/nexttest1.py round --lead machine --tests 134 --data DIR
    uv run python research/lib/nexttest1.py next
    uv run python research/lib/nexttest1.py result IDEA/SET --data DIR
    uv run python research/lib/nexttest1.py report

After six results, `report` shows the table and `round` starts the next round. `--tests` is the size of
the whole plan, needed once.

An idea is a small file. Anything missing is refused, with the reason:

    {"idea": "carry-7", "family": "carry", "parent": null, "hold": 1, "past_prices": false, "legs": [
      {"set": "old", "market": "US shares", "start": "1926-07", "months": 600,
       "study_read": true, "test_read": false}]}

- `family`: relatives and follow-ups share it. They are judged together and count once.
- `parent`: the idea whose result inspired this one. It must have a result.
- `hold`: 12 if yearly outcomes overlap, else 1.
- `past_prices`: is the input built from past prices of the market it is to predict, or from their volatility? See below.
- `legs`: every data set the idea can be tested on, the most natural first test at the top.
- `study_read`, `test_read`: has a study behind the idea, or any earlier test of ours, used these outcomes?
- Two files per data set in DIR, one number a month: `carry-7--old.x.npy` is the input known before the
  month, with its sign turned so that high means a rise. `carry-7--old.y.npy` is the outcome.
- DIR stays off GitHub. The record holds results, not data. Do not name a private source in it.

A data set on which a statistic cannot be worked out counts as no evidence, for every rule: for example an event that falls
only in the last 11 months, with yearly outcomes.

If you run another test than the one named, it is stored, marked and paid for from the plan.

## What a rule may see before a result exists

`next` works from the record alone and is not told where the data are, so it cannot pass on more
than this:

| Rule | Knows before a test | Reads outcomes early? |
|---|---|---|
| `today` | the order of the ideas, which data sets they have, which are unused | no |
| `machine2` | also: length, dates, tests left, and two numbers of the input: how slowly it moves and how much a test on it could show | no |
| `machine` | the same as `machine2` | **yes, through the check** |

**The check is the one exception.** `machine` plans over the whole list, so it must know at the start
which data sets it may use. The check therefore reads the outcomes of every listed data set before the first
test. We allow this, for four reasons:

- It compares the input with outcomes that came **before** it. The test uses those that come after.
- Only "reacts" or "does not react" and the strength leave the check. The direction does not.
- The answer can only take data away from `machine`. It never helps an idea.
- It does not tell which way the test will go. Over 490,000 simulated data sets without an effect, the
  correlation between the check's number and the test's score stayed between -0.02 and 0.01.

It does tell something else: where inputs react, test scores are wilder in both directions. That is what the
check is for.

So a check does not count as a read, and the data stay "unused". Each data set is checked once, and its input
cannot be swapped afterwards: a changed input is a new idea. When `today` or `machine2`
leads, nothing is read early: the check runs together with the test.

The command cannot stop a person from opening the files. Nobody should.

## Ideas made from past prices: `machine2` cannot tell

`machine2` takes out of the input what past outcomes of the same market made of it. That is how it avoids false
finds. If the input is made of those outcomes, little or nothing is left to judge. The planner cannot see this by
itself: it knows the input alone, and would have to read outcomes to find out. So the person says it.

**`past_prices` is a required field.** Say `true` if the input is built from past prices of the market it is to
predict, or from their volatility: momentum, trend, reversal, price over an average, valuation ratios, past volatility,
memory of a crash. Prices of another market do not count. Decide it from how the input is built, before any
result, and not from the data.

With `true`:

- `machine2` plans no test on the idea and its verdict is "cannot tell: made from past prices".
- The idea waits for a round led by `today`. The report lists such ideas.
- A "yes" of `today` on them is weak. It often says yes to inputs that react to past prices when nothing is there. The report says so
  beside each one.

What is left of a real idea with a Sharpe ratio of 0.5, 400 simulated tests per row. "Kept" is the evidence left, as a share of what the
rule had planned with. "Finds" is the share of tests over 2 for `machine2`, and over its own pass line for `today`.

| Input | Kept | `machine2` finds | `today` finds | `today` finds when nothing is real |
|---|---|---|---|---|
| nothing from past prices | 103% | 70% | 8% | 0% |
| last month, turned (reversal) | 4% | 1% | 2% | 0% |
| price over its 10-month average | 7% | 1% | 25% | 7% |
| last 12 months (momentum) | 34% | 14% | 13% | 3% |
| last 12 months without the last one | 36% | 9% | 6% | 0% |
| valuation, 9/10 of its news is price | 56% | 6% | 0% | 0% |
| valuation, half of its news is price | 95% | 35% | 1% | 0% |
| months 13 to 60, turned (five-year reversal) | 101% | 49% | 0% | 0% |
| last 12 months of another market, 0.6 alike | 77% | 63% | 18% | 1% |

An outside critic measured other forms on other worlds: 3% to 5% kept for one to three months, 31% for valuation, 48% for five-year
reversal, 52% for twelve-month momentum. So how much is left of a slow input depends on its form. The field treats them all alike, which costs `machine2` some
five-year and valuation ideas it could have judged.

**A second net.** After a test, `machine2` knows how much evidence was left. If it is less than half and the idea is no find, the
report says "cannot tell" with the share, instead of "no". This reads no outcome early. It catches a forgotten `true` for reversal and price
over an average nearly always, for momentum 9 times in 10, for valuation less than half the time. It also catches an input that reacts strongly to
past outcomes without being made from them. It does not save the test.

**Not in the hidden test.** The hidden worlds have no such label. There `machine2` is scored without it, and spends tests on these ideas.

## What the other two verdicts mean

They judge tests they did not choose. Their verdict says "on these tests, this rule would say yes". It
does not say what the rule would have found if it had led.

- `today` takes the first and the second test that were run on an idea as its two tests.
- `machine` judges all tests on data that pass the check, whoever picked them.

Real finds per programme of 134 tests, with the share of false finds in brackets. 200 simulated programmes per
row:

| Market | Leads | Verdict of `today` | Verdict of `machine` | If any yes counted |
|---|---|---|---|---|
| like our record | `today` | **0.6 (26%)** | 0.4 (3%) | 0.7 (24%) |
| like our record | `machine` | 0.8 (5%) | **1.4 (2%)** | 1.5 (4%) |
| more real ideas | `today` | **1.5 (2%)** | 1.8 (1%) | 2.2 (2%) |
| more real ideas | `machine` | 2.5 (2%) | **4.3 (1%)** | 4.5 (2%) |
| stale prices, half the inputs react | `today` | **0.8 (76%)** | 0.2 (3%) | 0.8 (75%) |
| stale prices, half the inputs react | `machine` | 0.5 (7%) | **0.8 (4%)** | 0.8 (8%) |

With `machine2` in the lead (100 to 200 programmes per row, seed 1701, "unused" as the project means it):

| Market | Verdict of `machine2` | Verdict of `today` | Verdict of `machine` | If any yes counted |
|---|---|---|---|---|
| like our record | **1.7 (3%)** | 1.0 (16%) | 1.1 (2%) | 1.9 (12%) |
| like our record, inputs react one month late | **1.7 (2%)** | 1.0 (50%) | 1.1 (2%) | 1.9 (36%) |
| rougher | **1.8 (3%)** | 1.2 (28%) | 1.1 (0%) | 2.1 (19%) |
| every input reacts | **1.2 (1%)** | 0.9 (41%) | 0.3 (0%) | 1.6 (30%) |
| more real ideas | **5.2 (3%)** | 2.5 (3%) | 4.2 (1%) | 5.5 (4%) |

With nothing real to find, `machine2` named something in 0 of 150 programmes, and "any yes" in 29%.

- Who leads matters more than who judges. `machine` finds two to four times as many when it also picks the tests.
- `today` looks better when `machine` leads, because it then gets better tests on checked data. That is not
  what today's rule achieves alone.
- Counting any yes adds few real finds. It raises the false share of `machine` by 1 to 4 points.
- With nothing real to find, `machine` named something in 0 of 200 programmes when it led, and `today` in 12.

These are our own simulated markets, which were too kind before. In the hidden test `machine` had 10% false finds,
and 33% in rougher markets without the check. Read the differences, not the levels.

**Wait for the end.** If every find named after some round counted, 6% would be false in the first market, not
2%. A find of an early round can disappear when later tests come in. The verdicts after the last planned test
count.

## Does it do what the rules do?

Yes. We took 64 simulated markets of 8 kinds through the command, one test at a time, files and all. The outcome
of a test was put in the folder only when it was needed. Then we gave each rule the whole market at once.
Six forms were tried: four of today's rules, and `machine` with and without the check. In all 64
markets, all six ran the same tests in the same order and named the same finds. Scores differ by rounding only
(at most 0.00004).

`machine2` was taken through 64 markets of the same 8 kinds, 134 tests each, with the same result: the same tests in the same order and
the same finds in all 64. That was one step before the freeze. Since then only data sets that say nothing and the mark for past prices
were added. The tests repeat the comparison for all seven forms on small markets.

## The record

`research/next-test.jsonl` is only ever added to. Each line carries a fingerprint of itself and of all lines
before it. `verify` finds a changed, removed or swapped line. A cut at the end shows up against git, or with
`verify FINGERPRINT`, if you kept the last one.

## Limits

- Each data set of an idea must be listed before the first test. One added later is a new idea.
- Spell a market the same way every time. Otherwise the command does not see that two tests share outcomes.
- A rule that takes the lead later gets old results only as it asks for them. It does not start from them.
- With `machine` in the lead, data that fail the check wait for a round led by `today` or `machine2`. The report names those ideas.
- While a round runs, no code of the rules may change, and `nexttest1.py` is part of it. Even a new wording there stops the round.

## Adding a rule

One line in `RULES` in `research/lib/nexttest1.py`: how it picks, how it judges finished tests, and its
statistic if it has its own. The next `round` works out its numbers for everything already in the record. It
reads no outcome that has not been read.

## Repeat the measurements

    uv run python tests/test_nexttest1.py rehearse "like the record" 8 910
    uv run python tests/test_nexttest1.py measure "like the record" 100 911 OUT.json

Kinds of the 64 markets: `ordinary`, `crowded`, `scarce`, `searched`, `strange`, `empty`, `like the record`,
`both, one month late` (seed 910). The table: seeds 911 and 912, 100 each.
