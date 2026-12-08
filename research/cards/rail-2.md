# Card rail-2: rail-1's carded tests on the raw publisher D railroad index (addendum, no new rule)

Lane `rail-2`, written 2026-12-08 (UTC), **before any number of the tests was computed** on
the raw file (no acf computed by this lane, no return, fall count, rule position or Sharpe).
This is an addendum to [`cards/rail-1.md`](rail-1.md) (#242), not a new test: the questions,
rules, metrics, pass lines, verdict functions, checks and logging are rail-1's card and its
amendment, **unchanged**. Research only: fake money, cached files, no fetch, no change to the
gym, the daily runner, the scoreboard, the workflows or the live strategies.

## Seen before this card

- The publisher D doc of US railroad stock price index, raw (P15 a) (`the doc file of P15 a`): monthly 01/1855-07/1914, 12/1914-01/1937; dollars
  per share; a chain index of 13-month segments chained to 01/1926-01/1927, weighted by the
  number of shares outstanding each year; "the 1855 and 1856 figures are an unweighted
  arithmetic index spliced on to the weighted index in January, 1857. They are not considered
  reliable by publisher D." The doc says nothing on when in the month prices were taken.
- The first five levels of the file (1855-01 to 1855-05, outside the window; a format glance).
- The lead's brief quotes the CoS manifest: "1857-1870 monthly log changes lag-1 acf about
  +0.24, n 167". Not computed by this lane yet; verified below as the card's before-scoring
  step.
- No other number on 1857-1870 from the raw file.

## Data

- **publisher D US railroad stock price index, raw (P15 a)**, "American railroad stock prices", F.R. Macaulay (1938),
  pp. A142-A161. Downloaded by hand in a browser by the CoS browser agent (publisher D's data host
  disallows scripts) to `<cache_root>/manual-2026-12-07/<P15 folder>/P15 a's data file` (+ `.txt`), and a
  byte-identical copy to `<cache_root>/e4-indep-1/<P15 folder>/` (the path rail-1's card names).
  sha256 of the `.dat`: `c6f03bd300314baa73b3bedebfa38ef74777cda24289f1791a1bdfa8006c6a7a`.
- **Terms.** publisher D data, free for research; cited as publisher D's database,
  series US railroad stock price index, raw (P15 a) (Macaulay 1938). Licensed-data rule: the raw file is never committed or
  republished, code reads it and the records show statistics only.

## The only changes (mechanical, as rail-1's amendment and next-steps 3(c) foresee)

1. **`FIRST_YM = 1857-01`** from the doc (1855-1856 are another, unweighted index publisher D calls
   unreliable; Schwert dates Macaulay's index from 1857 too). Insurance path: levels
   1857-01 to 1870-12 (168 levels, 167 returns, as rail-1's card planned). Own-vol path: the
   railroad `Spec`s get `lo = 1857-02` (their first return month; `e4indep1.load_segs` takes
   the level of the month before `lo` as the base, so the 1857-01 level is the base and no
   1856 level is used). Before this, `lo` was `None` (the file's first month, 1855-01).
2. **The file is pinned.** `snaps.p15_manual_dir() = "manual-2026-12-07/<P15 folder>"` (eng-pins
   pattern; the folder carries the hand-download date). `rail1.levels` reads `P15 a's data file`
   from the pinned folder. The own-vol path reads publisher D files through the shared
   `e4indep1_data.p15` (fixed folder `e4-indep-1/<P15 folder>`, not changed here, other lanes use
   it); so `rail1` refuses to run unless both copies have the recorded sha256 above.
3. `tests/test_rail1.py`: the fixture writes the pinned folder too, and the cut test expects
   the first month 1857-01 instead of 1855-01.

Nothing else changes: `check_raw` (lag-1 acf below 0.80) stays, `GAP = 1` stays (the doc does
not say point-sampled; Schwert says averaged), idea name `rail-1` and variant names
`tsmom12m@rail-1-*` / `own_vol_70@rail-1-*` stay (the card's logging), `LAST_YM = 1870-12`.

## Order of work

1. This card pushed (and the PR opened) before any number.
2. The code changes above, with tests, pushed.
3. Before scoring: `rail1.py before` (lag-1 and lag-2 acf, zero-change share, months,
   stale-suspect) recorded and pushed **before** any rule number. If the lag-1 acf is 0.80
   or more, stop (as rail-1).
4. `rail1.py run --log`; record `research/rail-2.md`, results in `results/rail-1.md` and
   `.json` (the code's paths).

## Expected (unchanged from rail-1's card, said again)

Low value: about 14 years of one market. Insurance: "Too few falls" is the likely verdict
(1-4 falls of 25%; with 4 the smallest sign-test p is 0.0625). Own-vol: the railroads alone
cannot confirm or contradict short of |d| > 0.15; P4+ should move ownvol-indep-1's D
(-0.007, SE 0.021) by less than about 0.01; expected reading "not confirmed, not
contradicted". No new mechanism, no gate: the counts do not change.
