# rail-2: rail-1's carded tests on the raw publisher D railroad index, US 1857-1870

Lane `rail-2`, 2026-12-08 (UTC). Branch `rail-2`. Research only: fake money, cached files, no
fetch, no change to the gym, the daily runner, the scoreboard or the live strategies. Card:
[`cards/rail-1.md`](cards/rail-1.md) (#242) with its amendment, run as written; the only
changes are in the addendum [`cards/rail-2.md`](cards/rail-2.md) (pushed before any number):
FIRST_YM 1857-01, the file pinned, the railroad `Spec`s from 1857-02. Code: `lib/rail1.py`,
tests `tests/test_rail1.py`.

## Data and terms

- **publisher D US railroad stock price index, raw (P15 a)**, "American railroad stock prices", F.R. Macaulay (1938),
  pp. A142-A161; monthly 01/1855-07/1914, 12/1914-01/1937; dollars per share, a chain index of
  13-month segments weighted by shares outstanding each year. 1855-1856 are an unweighted
  splice publisher D calls unreliable: not used (FIRST_YM 1857-01).
- Hand download by the CoS browser agent (publisher D's data host disallows scripts), 2026-12-07, about
  43 KB, pinned as `snaps.p15_manual_dir()` (`<cache_root>/manual-2026-12-07/<P15 folder>/`), a
  byte-identical copy in `<cache_root>/e4-indep-1/<P15 folder>/` for the own-vol path; sha256 of the
  `.dat` `c6f03bd3...6c6a7a` (full value in `lib/rail1.py`, checked on every run).
- **Terms:** publisher D's database, free for research use, cited here. The raw file is
  never committed or republished; records show statistics only (licensed-data rule). One glance
  at raw rows happened (the first five 1855 levels, outside the window, a format check).

## Before scoring (card): the raw file is not smoothed

Computed and pushed before any rule number (`rail1.py before`):

| Series | Months | Missing inside | Lag-1 acf (pairs) | Noise line | Lag-2 acf | Zero-change months | Mean, sd of log returns | Stale-suspect |
|---|---:|---:|---:|---:|---:|---:|---|---|
| US railroad stock price index, raw (P15 a) raw, 1857-01 to 1870-12 | 168 | 0 | +0.240 (166) | 0.128 | -0.063 | 0.6% | +0.0037, 0.0412 | yes |
| US railroad stock price index, smoothed (P15 b) smoothed (rail-1, for comparison) | 168 | 0 | +0.961 (166) | 0.128 | +0.911 | 9.0% | sd 0.017 | (refused) |

- 167 monthly returns, lag-1 acf +0.240: the CoS manifest's "about +0.24, n 167" checks out.
  It is what a time-averaged monthly index shows (Schwert 1990: .26 for Macaulay 1857-1862,
  Working's 0.25 for averages of a random walk), far from the smoothed curve's +0.96; lag 2 is
  near zero (-0.063), as averaging (one-month overlap) predicts and a two-sided smoother does
  not. The sd (0.041) is close to Schwert's 0.051 for 1857-1862 and 2.4 times US railroad stock price index, smoothed (P15 b)'s.
  `check_raw` (lag-1 below 0.80) passes.
- **Stale-suspect: yes** by insure-1709-1's rule (lag-1 above the noise line), as the card
  expected for an averaged index: the AR(1) and block-bootstrap nulls (p_AR) are the deciding
  timing nulls, and GAP 1 (signal one month older than the last average) stays.

## The answer on one screen

**Insurance: "Too few falls" (the card's verdict, as expected).** In 1858-1870 the raw index
has **one** scored fall of 25%: 1864-04 to 1865-04 (26% deep, 12 months), where monthly
`tsmom12` lost 16 log points against holding's 30 (I +14, S +0.46, B -3, N +11). One fall
cannot pass the count test (sign p 0.5). The timing is not beyond chance or autocorrelation:
random dates at the same exposure avoid as much 30% of the time (p_rot 0.295), and the AR(1)
and block-bootstrap worlds give the same timing gap or more about half the time (p_AR 0.560).
**Own-vol: P4+ "not confirmed, not contradicted"** (D -0.002, SE 0.019, z -0.11, upper +0.029;
P4 alone -0.007, SE 0.021, upper +0.028): adding 13 years of railroads barely moves
ownvol-indep-1's result, as the card predicted. The railroads alone: d -0.004 (SE 0.044).
Nothing here changes a pick, a gate, the live rule or the counts. Low value, as the card and
the brief said: about 14 years of one market.

Full tables: [`results/rail-1.md`](results/rail-1.md) (`.json`), written by `lib/rail1.py run`.

## Test 1: insurance (insure-1709-1's code, unchanged)

| Run | Falls | I > 0 | Sign p | S rule / fixed / random (p_rot) | Gap G | p_AR (AR1, BB) | Calm drag a year |
|---|---:|---|---:|---|---:|---|---:|
| 25% fall / 25% rise (primary) | 1 | 1 of 1 | 0.5 | +0.46 / +0.33 / +0.15 (0.295) | +0.171 | 0.560 (0.509, 0.560) | -0.48 |
| 20% / 20% (check) | 2 | 2 of 2 | 0.25 | +0.38 / +0.33 / +0.27 (0.385) | +0.095 | not run (check) | -0.53 |
| signal one month older (check) | 1 | 1 of 1 | 0.5 | +0.38 / +0.33 / +0.19 (0.389) | +0.075 | not run (check) | -1.90 |

- The 20% check adds 1860-09 to 1861-05 (23%, the run-up to and outbreak of the Civil War):
  I +8, S +0.30, but the rule handed it all back in the rebound (N about 0).
- The one-month-older signal (the averaging check) keeps the 1864-65 fall at I +11 and raises
  the calm drag to -1.9 points a year.
- **The 1857 panic is not scored** (post hoc, computed after the run). The largest fall in
  the window, at least 39% from the index's first month 1857-01 to its low in 1857-10, lies
  wholly inside the 12-month warm-up:
  no decision exists before 1858, so it is no episode (the card's rule). It is the one fall a
  longer series would add; 1855-1856 cannot supply the warm-up (publisher D: unreliable splice).
- The bootstrap p of I (0.000) means nothing with one fall (every resample is the same fall);
  the verdict function stops at the fall count, as it should.
- Premium: the rule's pooled premium P 0.59 against 3.80 for the fixed 68% exposure (p_rot of
  P 0.033): on this one fall, being out was cheaper than holding less, a description only.
- **Pooled pre-1871 monthly count (description, not deciding):** insure-1709-1's UK shares
  7 of 7 plus this 1 of 1 = 8 of 8, one-sided sign p 0.0039. Different markets and sources;
  the UK falls end in 1848, none overlaps 1858-1870. It adds one fall to an already one-sided
  count; it is not a new test and cannot be read as stronger evidence than insure-1709-1's own.
- Halves (card): 1858-1862 no 25% fall, 1863-1870 1 of 1.

## Test 2: own-vol (ownvol-indep-1's code, unchanged)

| Set | D | SE | z | Upper | d > 0 | Reading |
|---|---:|---:|---:|---:|---:|---|
| P4 (ownvol-indep-1, recomputed: matches #231) | -0.007 | 0.021 | -0.34 | +0.028 | 2/4 | not confirmed, not contradicted |
| **P4+ (US extended by the railroads, DECIDING)** | **-0.002** | **0.019** | **-0.11** | **+0.029** | 2/4 | **not confirmed, not contradicted** |
| railroads alone | -0.004 | 0.044 | -0.10 | +0.068 | 0/1 | not confirmed, not contradicted (+0.06 not excluded) |
| P5 (railroads as a fifth market) | -0.007 | 0.019 | -0.35 | +0.024 | 2/5 | not confirmed, not contradicted |

- Railroads (US-RR, P5 build): 12.8 scored years 1858-03 to 1870-12; `tsmom12` Sharpe +0.557,
  own-vol +0.552; vol 10.8% vs 8.0%, max drawdown 22.9% vs 16.3%; own-vol mean share 0.79.
- P4+ combined with pooled-1's 41 (inverse variance, not deciding): D +0.012, SE 0.012,
  z +0.97.
- The railroads' SE (0.044) is smaller than the card's guess (0.07-0.10); the reading does not
  change. The US market's d moves from -0.083 to -0.063 with the railroad segment.
- Sharpe here is of a price index without dividends and with cash at 0 (card); both rules are
  scored alike, so d is less affected than either Sharpe.

## Verdict

- Insurance on US railroads 1858-1870: **Too few falls** (one 25% fall, lost less in it,
  timing not separable from chance or autocorrelation). The SUMMARY claim on `tsmom12`
  insurance stays as it is; this adds one per-fall line as description.
- Own-vol: **P4+ not confirmed, not contradicted** (upper +0.029 above the +0.022
  contradiction line, below +0.06). ownvol-indep-1's lean is unchanged.
- **Counting proposal:** no new mechanism, no gate, no pick: the card's own rules
  (`tsmom12` crash insurance, `own_vol_70` against `tsmom12`) on more data. Counts unchanged.
- Value: low, as expected. The pre-1871 US stock months are now spent (except the 1857 panic,
  which no 12-month rule can score here).

## Logged

`tries.md` (idea `rail-1`, lane rail-2): one `note` row (before-scoring check), three
`insure-check` rows (`tsmom12m@rail-1-25`, `-check-20-20`, `-check-lag1`), four own-vol rows
(P4+ `variant`; P4, railroads alone, P5 `robustness`), two `robustness` rows for US-RR
(`tsmom12`, `own_vol_70`). Rotations, AR/BB/iid worlds and the fixed control are re-scorings
(no rows). Downloads by this lane: none (hand download by the CoS browser agent, about 43 KB).

## Follow-ups

- DEEPER (low value, only if a source appears): a point-sampled railroad or NYSE index for
  1855-1857 with weights (the 1857 panic needs a warm-up from 1856). The P1 NYSE monthly
  1815-1925 (now cached by hand) covers it but is P1's own price series: a separate card,
  and data-wide-2 already counted its falls (no rule); not proposed here.
- None for own-vol: the independent pre-1927 stock pool is spent.
