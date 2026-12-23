# The new testing rules: what you can choose

> **Closed.** The owner chose B. The repaired rules failed their hidden test on 23 December 2026. The rules with their check passed it (1% to 3% false finds) and lead new tests. See
> [`next-test.md`](next-test.md) and [`machine-2.md`](machine-2.md). The page below is as it was at the choice.

One page in plain words. Numbers and limits: [`machine-1.md`](machine-1.md). Everything was tried in simulated markets, never on
real money or real prices.

## What we found

In simulated markets made like our own record, the new rules find about twice as many real winners as today's rules. That is about 9 real winners in
ten programmes of 134 tests, against about 4 when both sides may have 1 false find in 10. This is just inside the limit we set.

They failed on one kind of hidden market: 1 in 3 finds was false there. The likely cause is an input that reacts to past prices. On markets we made
ourselves with that feature, up to 6 in 10 finds were false. We built a check for it afterwards. It worked on our own markets, but it was not part of
the hidden test.

## What changes for a new test

1. **List the data first.** Write down every data set on which the idea can be tested, and whether any test of ours has read it.
2. **Run the check.** One command says whether the input reacts to past prices. If it does, the new rules are not used on that data. Today's rule is.
3. **Let the computer pick the next test**, from all waiting ideas together. It picks the test most likely to end in a real find.
4. **Judge an idea with its close relatives as one**, over all its data sets.
5. **After the last test, the computer names the finds**, each with its own chance of being false.

A find is still only a candidate. It must pass the same strategy bar as today before any money, real or pretend, follows it.

## What it costs

- **Once:** a small command that keeps the list of ideas and results and names the next test. It does not exist yet. The rules themselves do.
- **Every test:** the data list and the check. Results must be judged together, so tests run in rounds of six.
- **A few finds:** the check removes some ideas from the new rules. In our simulations that costs about one real winner in eight.
- **Some freedom:** you can no longer judge one test alone on the day it is run.

## One idea, step by step

A made-up idea from a simulated programme, picked because it shows every step. It really was a winner.

| Step | What happened |
|---|---|
| Data | Two data sets: 44 years and 19 years. Another test had already read both, so they count for less. |
| Check | The input does not react to past prices (1.9 on both, limit 3). The new rules may be used. |
| Test 82 of 134 | On the 44 years it scores 4.4. That is over the line of 3.2 for a single strong test. |
| Test 85 | On the 19 years it scores 1.4. Right direction, weak. |
| Tests 91 and 97 | A close relative scores 2.7 and 0.0 on the same data. |
| End | All four together: 4 in 100 chance of being false. It is named as a find. |

Today's rules found this one too, from the 44 years alone. In this programme the new rules named five separate finds and today's rules two of those five. All were
real. It was a lucky programme: the average is about 1.

## Where not to use them

- When the check says the input reacts to past prices. Valuation ratios and "buy after a fall" rules are the usual cases. Weak reactions slip through
  about half the time, so think about the input as well.
- When you suspect that data called unused was searched before. Then false finds go over 1 in 10.
- To judge old tests again. No past verdict changes.
- As a reason to skip the strategy bar.

Where little unused data is left they are safe enough, but the gain is less than twice.

## How to go back

Every new test also gets today's verdict, written beside the new one. Going back means reading that column again. No old record is touched, so nothing has to be undone.
You can go back at any time. But expect about one find in a whole programme: the first few results will be too few to show whether the rules work.

## The choice

- **A. Use them for new tests, with the check and with today's verdict beside them.** This is what we advise.
- **B. Repair the weak spot first.** We have an idea for it. It needs new hidden worlds and one more round like this one.
- **C. Stay with today's rules.** Nothing changes.
