# perp-learn-1: a learned market-neutral policy on hundreds of perpetual contracts

2026-12-22. Card: `cards/perp-learn-1.md`. Code: `lib/perplearn1/`, `lib/perpmix1.py`, `../src/grimstrade/perp_gym.py`. Pretend money only.

**Answer: no.** Three training goals all failed to beat a simple mix of three signals on January 2025 to November
2026. By the card's stop rule the learning stopped. The mix is ready for a paper record. It is not proven either.

| January 2025 to November 2026 (practice, already seen) | Return for risk | One standard error | Minus the mix |
|---|---:|---:|---:|
| Three-signal mix (the rival) | **1.08** | 0.7 | |
| Goal 1: profit minus risk and cost, closed form | 0.72 | 0.7 | -0.4 +- 0.9 |
| Goal 2: return for risk by gradients through the account | 0.45 | 0.7 | -0.6 +- 0.8 |
| Goal 3: boosted trees on profit, traded by a cost-aware rule | -0.02 | 0.7 | -1.1 +- 0.9 |

Costs 0.10% per unit traded, funding charged, fills an hour after the decision. Each goal got one look at practice,
so no correction can rescue them: all three are below the rival before any correction. The gaps are within noise. The
finding is "no gain shown", not "learning is worse".

## What happened

- **The mix is rebuilt.** Own code from raw files gives 1.00 (1.59 in the first ten months, 0.43 in the last
  thirteen), the trial's numbers to two decimals. A stock and metal filter that uses past data only gives 1.04; the six-hour
  grid gives 1.08; the full simulator 1.06.
- **Where the trial's first two models lost their money.** Straight-line model: price +1% a year, funding -8%, cost
  -37%. Trees: price +28%, funding -27%, cost -34%. They traded their whole size daily, and the return they were trained on left funding out. Their
  skill was in ranking, not in profit: link with real profit per unit of risk -0.001 and 0.005 (t below 1), against
  0.026 and 0.047 with rank. Shaky contracts usually fall a little and sometimes jump a lot.
- **Fixing all three was not enough.** Inside the fit years the new policies scored 2.8 to 3.1 on half years they
  had not seen (goal 2: ten-month blocks), against 1.4 for the mix. On practice they fell to 0.7 and below.
- **The skill faded.** The trees' link with next-day profit was 0.066 in early 2021, 0.03 in 2023, 0.02 in 2024
  and about 0.00 in late 2026. The left-out scores use later years to fit earlier ones, so they flatter.
- **Cheaper trading does not change the answer.** At 0.03% per unit traded the mix has 1.46 and the best policy 1.34.

## Fills, checked against real trades

60 contract-days, May 2023 to March 2024, with true best quotes: crossing the spread costs 6.7 +- 0.2 bp per unit
traded with the 5 bp fee. Joining the best quote behind the size shown costs 3.1 +- 0.2 bp with the 2 bp fee, after the
price moves against the order. A 10,000 to 100,000 USD account is assumed; the fees are the entry tier's. So the
10 bp headline is cautious. At measured spreads the mix scores 1.25.
A first attempt from trades alone (300 contract-days) gave an impossible 0.1 bp spread: waiting for somebody else's
trade picks the moments when the price came to you. It is not used.

## Checks

- Peeking: every bar after 2024-03-10 scrambled, all 43 inputs, the contract list and the mix's positions rebuilt: nothing up
  to that date changed.
- The simulator matches the long-only gym on one coin, and the fast accounting on the whole book (1.06 and 1.08).
- 300 of 46,677 source files match the publisher's checksums.
- The mix acting once a day and 12 hours late scores 1.17, against 1.08: delay does not hurt it on practice. In the fit
  years it does a little (1.17 against 1.41).

## Count

133 rows in `results/perp-learn-1-tries.md` (not yet in `tries.md`, so not in the project-wide count): 120 policies scored inside the fit years, 3 looks at practice, 8 checks, the baseline and one
screen of 33 inputs. The trial before it had looked at 8 signals at 5 holding times, one mix and 4 model books on the same data,
so the mix itself was picked with some search. The project-wide count in `register/BAR.md` was 1,761 selectable tries, a bar of
about 5 standard errors. The mix is at 1.5.

## What comes next

- **Paper record** (added 2026-12-23): built, rehearsed, off. `perpmix/README.md` has the how. It runs the frozen files
  themselves, so `lib/perpmix1.py` is no longer needed for it. Rehearsed on November 2026 with each file hidden until the
  minute it was published:
  - With all files at hand, five days give the frozen weights to the 6th decimal.
  - As live, 17 of 20 days (9 to 28 November) got a decision; on 3 the files came too late. Weights correlate 0.95 to 0.99 with the frozen
    ones. The gap is this month's funding, which must be rebuilt from the premium: many contracts pay nearly the same
    rate, so tiny errors reorder them. On practice that costs little: 1.11 against 1.17 (+- 0.7).
  - The daily scores match the frozen simulator on 18 days: 0.00004% of capital apart before funding. Rebuilt funding flatters
    by about 0.5% a year; the monthly second score with published rates removes that.
- **Sealed data** (2026-12-01 on) was downloaded unread. At a true score of 1.0, an even chance of confirming it takes
  2.7 years; three weeks show nothing. The sealed test refuses missing funding files and a second run.
- **A second exchange's history** would test the mix on data nobody here has seen.

## Limits

- One exchange. Capacity not measured beyond a square-root impact guess. No margin calls came up at 1x size.
- Practice had been opened by the trial, and an earlier lane (`carry-3`) had already seen carry fail on 2025-11 to 2026-11.
- Source: Binance Vision public data, CC BY-NC-SA 4.0 with personal-use terms; not endorsed by the exchange. No bars, no trained
  models and no positions are in this repository; `perpmix/history.json` holds rounded sums of traded hours and USD volume.
