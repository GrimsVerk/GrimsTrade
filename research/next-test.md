# The next test, and three verdicts side by side

One command keeps the list of ideas and results, names the next test and writes what three rules
say about each idea. It is for new tests only: no past verdict changes. All numbers here come from
simulated markets.

## Which verdict counts

**`machine` with its check leads.** Only its "yes" makes an idea a candidate. The other two verdicts are there to compare. Their "yes"
never turns a "no" into a candidate. A candidate must still pass the strategy bar (`BAR.md`).

| Column | Rule | Hidden test of 23 December 2026: false finds | Counts? |
|---|---|---|---|
| **`machine`** | the new rules of [`machine-1.md`](machine-1.md), on data that pass the reaction check | 1% to 3% | **yes** |
| `today` | one test over its own pass line, or two weaker passes, the second on unused data | 15% to 22% | no |
| `machine2` | the repaired rules of [`machine-2.md`](machine-2.md), on all data except ideas made from past prices | **11% to 37%: failed** | no |

The false shares are those in the three groups that decided: worlds like our record, rougher ones, and ones where most inputs answer prices. The line was 10%, fixed before.
In worlds like our record `machine` with its check found 0.9 real winners per 134 tests, 1.3 to 1.4 times as many as today's rules. With both held to 10% false it is 4.2 to 4.6
times. Those 1,800 worlds have been opened since, so nothing tuned on them can be called tested.

`machine` also picks the tests, unless `round --pick RULE` says otherwise. Who picks can change between rounds, never inside one. Who picks changes nothing about
which verdict counts. A round is six tests.

## How to use it

    uv run python research/lib/nexttest1.py add IDEA.json --data DIR
    uv run python research/lib/nexttest1.py check --data DIR
    uv run python research/lib/nexttest1.py round --tests 134 --data DIR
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
| `machine` | length, dates, tests left, and two numbers of the input: how slowly it moves and how much a test on it could show | **yes, through the check** |
| `machine2` | the same as `machine` | no |
| `today` | the order of the ideas, which data sets they have, which are unused | no |

**Ties.** When two next tests are worth exactly the same to `machine`, the last bit of a float decides,
and that bit can differ between computers. Either choice is valid. What counts is the choice the
record holds: keep one record, and don't work it out again on another computer.

## The check: what it reads, and when

**What.** The full outcome file of every data set you list, for every idea, also those that will never be tested.

**When.** When you run `check`, which `machine` demands before it names its first test, and again for each idea added later. It must know at the start which data
sets it may use, because it plans over the whole list.

**What it does with them.** It takes the input's surprise in each month and compares it with the outcomes of the six months BEFORE. It never compares the input with the outcome
that follows, which is what the test does.

**What comes out.** "Reacts" or "does not react", and one number for the strength, without its direction. Both are stored. Only yes or no reaches `machine`. A data set
that reacts is not used.

**Does it use the data up? We say no, and the data stay "unused" for the later test.** The reasons:

- The answer can only take data away from `machine`. It never helps an idea.
- It does not tell which way the test will go. Over 490,000 simulated data sets without an effect, the
  correlation between the check's number and the test's score stayed between -0.02 and 0.01.
- The hidden test was run exactly like this, with the check on every data set first. The 1% to 3% false finds include whatever the check gives away.

**What is still true:** the outcomes have been opened. If anyone looks at the files, plots them or tries the tested link while they are open, the data are used, and then the label
must say so. The command cannot stop that. Nobody should do it.

The check does tell one thing: where inputs react, test scores are wilder in both directions. That is what it is for.

Each data set is checked once, and its input cannot be swapped afterwards: a changed input is a new idea. In a round picked by `today` or `machine2` no check is needed first. It runs together
with the test.

**The price.** The check throws data away: about 4 in 10 data sets in our worlds like the record, most of them where many inputs answer prices. An idea with no data set left cannot
become a candidate here. The report lists such ideas. No other verdict takes the place of the missing one.

## Ideas made from past prices

`past_prices` stays a required field. Say `true` if the input is built from past prices of the market it is to
predict, or from their volatility: momentum, trend, reversal, price over an average, valuation ratios, past volatility,
memory of a crash. Prices of another market do not count. Decide it from how the input is built, before any
result, and not from the data.

What it does now that `machine` leads:

- **It does not stop `machine`.** The check measures the same thing directly, and the hidden test was passed without this mark.
- **It adds a warning to a candidate.** The check looks back six months only. An input made from older prices, or from volatility, can pass it.
- **It still stops `machine2`,** which cannot judge such ideas. Its verdict is "cannot tell: made from past prices".
- **It warns beside a "yes" of `today`,** which often says yes to such inputs when nothing is there.

How many data sets of each kind pass the check (300 simulated each, seeds 1902 and 1903):

| Input | Passes the check |
|---|---|
| nothing from past prices | 99% |
| last month; last 12 months; the same without the last month; price over its 10-month average | 0% |
| valuation, half or more of its news is price | 0% to 1% |
| months 13 to 60, turned (five-year reversal) | 95% |
| past volatility | 44% |

So with these rules **momentum, trend, short reversal and valuation ideas can hardly ever become candidates.** That is a gap, not a verdict on them.

After a test `machine2` says "cannot tell" instead of "no" when less than half of the planned evidence was left. The numbers for each kind of input are in
`results/machine-2-statistic.json`.

## What the other two verdicts mean

They judge tests they did not choose. Their verdict says "on these tests, this rule would say yes". It
does not say what the rule would have found if it had picked the tests.

- `today` takes the first and the second test that were run on an idea as its two tests.
- `machine` judges all tests on data that pass the check, whoever picked them.

Real finds per programme of 134 tests, with the share of false finds in brackets. 200 simulated programmes per
row:

| Market | Picks the tests | Verdict of `today` | Verdict of `machine` | If any yes counted |
|---|---|---|---|---|
| like our record | `today` | **0.6 (26%)** | 0.4 (3%) | 0.7 (24%) |
| like our record | `machine` | 0.8 (5%) | **1.4 (2%)** | 1.5 (4%) |
| more real ideas | `today` | **1.5 (2%)** | 1.8 (1%) | 2.2 (2%) |
| more real ideas | `machine` | 2.5 (2%) | **4.3 (1%)** | 4.5 (2%) |
| stale prices, half the inputs react | `today` | **0.8 (76%)** | 0.2 (3%) | 0.8 (75%) |
| stale prices, half the inputs react | `machine` | 0.5 (7%) | **0.8 (4%)** | 0.8 (8%) |

A "yes" of `machine2` beside a "no" of `machine` is most often worth nothing when the input falls after gains: that is where 87% of its false finds in the hidden test came from.

- Who picks matters more than who judges. `machine` finds two to four times as many when it also picks the tests.
- `today` looks better when `machine` picks, because it then gets better tests on checked data. That is not
  what today's rule achieves alone.
- Counting any yes adds few real finds. It raises the false share of `machine` by 1 to 4 points.
- With nothing real to find, `machine` named something in 0 of 200 programmes when it picked, and `today` in 12.

These are our own simulated markets, which were too kind twice before. Read the differences, not the levels. The levels to trust are those of the hidden test above.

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
the same finds in all 64. The tests repeat the comparison for all seven forms on small markets.

## The record

`research/next-test.jsonl` is only ever added to. Each line carries a fingerprint of itself and of all lines
before it. `verify` finds a changed, removed or swapped line. A cut at the end shows up against git, or with
`verify FINGERPRINT`, if you kept the last one.

## Limits

- Each data set of an idea must be listed before the first test. One added later is a new idea.
- Spell a market the same way every time. Otherwise the command does not see that two tests share outcomes.
- A rule that starts to pick later gets old results only as it asks for them. It does not start from them.
- Data that fail the check cannot make a candidate. The report names ideas that have no other data.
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
