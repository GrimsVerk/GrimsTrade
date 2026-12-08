# rail-1: US railroad stocks 1857-1870: stopped, the cached file is a smoothed curve

Lane `rail-1`, 2026-12-02 (UTC). Branch `rail-1`. Research only: fake money, no fetch from
publisher D's data host, no change to the gym, the daily runner, the scoreboard or the live strategies.
Card: [`cards/rail-1.md`](cards/rail-1.md) (commit 05d1c8d, before any number; amendment
before any rule number). Code: `lib/rail1.py` (ready, not run), tests `tests/test_rail1.py`.

## The answer on one screen

**No test was run. The publisher D railroad file in the cache (US railroad stock price index, smoothed (P15 b)) is Macaulay's smoothed
curve, not the price index, so both tests (insurance count and timing; own-vol against
`tsmom12`) would have look-ahead on it. The raw index (publisher D US railroad stock price index, raw (P15 a)) is not cached and needs a
manual browser download.** Lane queue items 3(c) and 8(b) stay open: the US railroad months
before 1871 are still unspent, but they are not "cached" as the queue, SUMMARY and
ownvol-indep-1 say.

| Check (card's before-scoring step) | US railroad stock price index, smoothed (P15 b) (cached) | What a raw monthly index shows |
|---|---:|---|
| Lag-1 acf of monthly log changes, 1857-1870 (166 pairs) | **+0.961** | +0.26 to +0.40 for Macaulay's averaged index (Schwert 1990); +0.25 for Cowles averages |
| Lag-2 acf | +0.911 | small |
| Lag-1 acf 1871-1900 / 1901-1929 | +0.964 / +0.970 | (as above) |
| sd of monthly log changes, 1857-1870 | 0.017 | 0.051 (Schwert, Macaulay 1857-1862) |
| Correlation with Shiller's monthly changes, 1871-1925 | 0.45 (Shiller sd 0.033) | 0.91 (Schwert, Macaulay against Cowles) |
| Zero-change months | 9.0% | |

- **The levels move in smooth runs.** 1857: 21.0, 20.6, 20.0, 19.4, 18.7, 18.1, 17.5, 17.0,
  16.5, 16.1, 15.9, 15.7. The 1857 panic (a sharp fall in late summer and autumn 1857) is a
  gentle year-long slide here.
- **The source says so, indirectly.** The publisher D doc of US railroad stock price index, smoothed (P15 b) cites Macaulay's "The Smoothing
  of Time Series" (NBER 1931) besides his 1938 book. The publisher D chapter XI index
  (publisher D's index page, read once; robots.txt
  allows it) lists four railroad series: **US railroad stock price index, raw (P15 a)** "American Railroad Stock Prices
  01/1855-07/1914, 12/1914-01/1937" (the raw index), **US railroad stock price index, smoothed (P15 b)** 01/1857-12/1929 (the smoothed
  one: it ends years before the raw series, as a two-sided smoother must), later US railroad stock index (P15 c) 1918-1957 and
  later US railroad stock index, second (P15 d) 1949-1964 (later railroad indices).
- **Why it cannot be used.** A graduated (two-sided) curve puts later prices into each month.
  A 12-month trend rule on it "knows" part of the next months; falls are spread out and
  smaller. Any insurance count, timing share or own-vol Sharpe on it would be an artefact.
- **e4-indep-1's note was wrong on this point** (#198, `e4-indep-1.md` data table: "168
  monthly levels, no gap, cached ... a US-only pool before 1871 is still unspent"). It never
  ran a rule on US railroad stock price index, smoothed (P15 b), so no earlier result is affected. ownvol-indep-1 (#231), SUMMARY and
  the Lane queue repeated "publisher D railroads, cached". Not edited here (older records stay as
  written); `next-steps.md` items 3(c) and 8(b) now say what is needed.

## What the next lane needs (manual step for the owner or a browser session)

1. Download by hand in a browser (publisher D's data host disallows scripts):
   `<publisher D file>` and
   the matching doc file. Save them as `<cache_root>/e4-indep-1/<P15 folder>/P15 a's data file`
   and `the doc file of P15 a` (the local data cache, never git). About 40 KB.
2. Read `the doc file of P15 a`: which months are Macaulay's index (Schwert dates it from 1857-01; the
   publisher D index says US railroad stock price index, raw (P15 a) starts 1855-01, so 1855-1856 may be another source) and whether
   prices are monthly averages (expected: g 1).
3. Run `GRIMSTRADE_DATA=<cache_root> uv run --with xlrd python research/lib/rail1.py before`,
   then `... run --log`. The card's tests are coded and unchanged; `check_raw` refuses any
   series with a lag-1 acf of 0.80 or more.

**Power, unchanged from the card:** the window gives about 14-16 years of one market. With
4 or fewer falls of 25% the count test cannot reach p < 0.05 ("Too few falls" is the expected
insurance verdict); the railroads alone cannot confirm or contradict own-vol short of
|d| > 0.15, and P4+ should move ownvol-indep-1's D (-0.007, SE 0.021) by less than about 0.01.
So the expected value of the manual download is small: one more description, not a decision.

## Logged

`tries.md`: one `note` row (data check; no rule run). Downloads: none (one HTML page read from
publisher D's site for the series list, not kept).
