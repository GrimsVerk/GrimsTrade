# reversal-3rd-1 card: R64, the skip-year country reversal (formation s-5..s-2) on a third sample, eight emerging markets 1997-2024

Lane `reversal-3rd-1` (WIDER, replication), written 2026-12-07 (UTC) **before any return of the
tested sample was computed in this lane** (card pushed first; the commit time is in git). Lane
queue 16(a) / 14(h): wide-37 (#282, `research/wide-37.md`) found W64 `country-reversal` dead on
JST 1880-1977 (t -0.54), but its carded, shown (non-gating) skip-year cell (dose s-5..s-2) gave
b -0.065, t -2.80, tercile book Sharpe +0.19 (z +1.67); its own permutation null (t at
percentile 2.7) and the lead reading are post hoc, and the cell is one of five shown dose forms
(about 13.5% after Bonferroni). This card tests that one form, unchanged, on markets neither
earlier sample touched.

## Label and what it can decide

**R64**: a replication of a shown cell of W64 on a new sample. Same mechanism (W64's), same dose
form, outcome construction, fit, null family and book bar; only the sample and the return
currency change (below). Counted like R32-R76: **one more gate under W64's mechanism**, no new
mechanism. Like R76 it runs after W64's **fail**, so W64's verdict cannot flip either way.

**Kill-only.** A fail ends the skip-year lead: "do not redo the skip-year country reversal on
these markets", and wide-37's lead line is closed as not replicated. A pass does **not** revive
W64, adopt anything, or touch the book: it would only say the lead survived one fresh sample;
the family bar (p < 0.10 / 128 = 0.00078 by main's SUMMARY today, lower once open lanes add mechanisms) stays far below what 1,000 permutations
can show (smallest p 0.001), and any strategy would need its own card.

## Which samples are used up (from wide-37's own design)

- **JST 1880-1977, 16 markets** (AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR,
  PRT, SWE, USA): the skip-year form was seen there (wide-37).
- **The modern French panel P21** (20 French developed markets without Malaysia, plus the US;
  returns 1975-2025): panel-cycle-1 (#277) saw its own-lag profile, which led to W64.
- **JST after 1977 does not count as fresh.** wide-37 read returns of 1880-1977 only "because the
  modern panel starts 1978", and its record says JST 1978-2020 overlaps P21 in years. Every JST
  market except Portugal is a P21 market, so JST 1978-2020 is the same markets and years as P21
  in another index family. Portugal 1978-2020 alone (one market) cannot form a cross-section.
- **Fresh = a market in neither panel.** wide-37's follow-up names "markets outside both panels
  (a keyless long annual index set for smaller or emerging markets)". The years 1997-2024
  overlap P21's years: the test is fresh in markets, not in calendar time (global shocks such as
  1997-98 and 2008 hit both). Said here before the run.

## Data (frozen)

- **Equity: no new download.** Eight emerging-market headline price indices cached by insure-2
  (`insure-2/raw-2026-11-18/yahoo/<ticker>.json`, Yahoo chart API, daily closes, local currency,
  to 2025-10-31): Brazil `^BVSP` (first day 1993-04-27), India `^BSESN` (1997-07-01), Indonesia
  `^JKSE` (1990-04-06), Israel `^TA125.TA` (1992-10-08), Korea `^KS11` (1996-12-11), Malaysia
  `^KLSE` (1993-12-03), Mexico `^MXX` (1991-11-08), Taiwan `^TWII` (1997-07-02). These are all
  cached indices outside both panels (the other 17 cached indices are P21 markets). Malaysia is
  in French's country file (returns to 2001-10) but was left out of P21 by #277 and of every
  test: it counts as fresh; a shown cell drops it.
- **No new Yahoo request.** query1.finance.yahoo.com's robots.txt disallows all agents (read
  2026-12-07). **Disclosure:** before reading it, this lane sent 17 monthly-chart probe requests
  for other indices (Turkey, Thailand, Philippines, China, Greece and others, start dates only);
  those files were deleted unread beyond the first and last date and are not used. So Turkey,
  Thailand, Philippines, China and Greece, though available there, are **not** in the sample.
- **BIS** (stats.bis.org, keyless, fetched by `research/lib/reversal3rd1_fetch.py` into
  `<cache_root>/reversal-3rd-1/bis/`, 2.2 MB): monthly CPI (WS_LONG_CPI; no Taiwan series),
  monthly end-of-period USD exchange rates (WS_XRU, all eight), policy rates (WS_CBPOL; fetched,
  but too short for Indonesia, Korea, Mexico and absent for Taiwan, so **not used**).
- Data ends 2025-10-31 (Yahoo) / 2025-09 (BIS): nothing in the held-out window beyond that is
  read; **calendar years to 2024 only** (2025 is incomplete).

## Definitions (wide-37's, changes marked)

- **Year-end level** P(i, y): the last daily close dated in calendar year y, if it is dated on
  or after 1 December of y; else missing. A return for year y needs P(i, y-1) and P(i, y).
- **Data check (before returns are used):** a daily close ratio within 5% of 10^k (k = +-1, +-2,
  +-3) is a rebase and is spliced (earlier levels rescaled); any other daily log change beyond
  0.25 in absolute value is listed in the dry run and kept. Null or zero closes are skipped.
- **Return (CHANGED: USD price return instead of local excess over the bill).**
  e(i, y) = ln P(i, y) - ln P(i, y-1) - [ln X(i, y) - ln X(i, y-1)], X = BIS end-of-December
  local currency per USD. Why: wide-37's local excess return needs a bill rate; BIS policy rates
  miss three markets before 1999-2005 and Taiwan entirely, and BIS has no Taiwan CPI. The US
  bill (wide-37's USD cell subtracts it) is the same for every market in a year and cancels in
  the relative return. Price indices, not total returns: dividend yields differ across markets
  mostly as a level (absorbed by market dummies); after a bad run yields rise, so leaving
  dividends out slightly **understates** the loser leg (against the prediction). wide-37's own
  USD cell gave a result close to its local one (t -0.70 vs -0.54).
- **Hyperinflation drop (unchanged rule, jstgates1.hyper_years):** market-year dropped if the
  December-to-December CPI ratio exceeds 1.5 (BIS CPI; Taiwan has no BIS CPI and is never
  dropped). No war, closure or interpolation list applies.
- **Years read:** return years from the first calendar year with at least 6 markets (by the
  presence rule above, before any return value is computed) to 2024. Expected from the first
  dates: 1997 (Indonesia, Israel, Brazil, Malaysia, Mexico, Korea), 8 markets from 1998.
- **Relative return** r(i, y) = e(i, y) minus the equal-weight mean over markets with a value in
  y; defined only with at least 6 markets (unchanged).
- **Dose (unchanged, the skip-year form):** D(i, s) = r(i, s-5) + r(i, s-4) + r(i, s-3) +
  r(i, s-2), all four needed (the most recent year s-1 is skipped).
- **Rows:** outcome years s up to 2024 with e(i, s) and D(i, s) defined; a year enters only with
  at least 6 rows. Expected about 2003-2024 (2002 has 5), 7-8 markets a year, about 170-180 rows.

## Test (unchanged from wide-37)

(a) OLS of e(i, s) on D(i, s), year dummies and market dummies (first dropped); t of b:
Driscoll-Kraay by outcome year, 2 lags (`gatepower.dk_fit`, via `wide37.fit`).
**Null:** 1,000 calendar-year permutations of the whole return matrix of the years read (seed
3764, as wide-37): every market's e of old year perm(Y) goes to new year Y, missing values move
with their year; r, D, rows and the fit are rebuilt. Percentile of the real t = share of null
t's <= the real t.

(b) Tercile book: each outcome year with n rows, k = floor(n / 3) (2 here), long the k lowest D,
short the k highest (ties by market code), equal weights, B(s) = mean e(long) - mean e(short)
(USD price returns), held one year. Sharpe = mean / SD (ddof 1), annual. Circular block
bootstrap, block 4, 10,000 draws (seed 3765); z = mean / SD of bootstrap means.

## Pass rule (fixed now; all three, outcome years to 2024)

1. b < 0 and DK t <= -2;
2. the real t at or below the 5th percentile of the 1,000 permutation t's;
3. book Sharpe > 0 and bootstrap z >= 1.645.

**R64 passes** only if all three hold; otherwise it **fails** and the skip-year lead is closed
(kill-only, above). No other cell can rescue it.

## Shown, not gating (one statistic each)

1. Local real returns (BIS CPI-deflated, 7 markets, Taiwan out), same dose and fit.
2. Local nominal returns (8 markets).
3. W64's own gate dose s-4..s-1 on this sample (does the no-skip form behave as on JST?).
4. Without market dummies.
5. Without Malaysia (7 markets).
6. Outcome years 2003-2012 and 2013-2024: t and book Sharpe.
7. Fama-MacBeth slope (NW 2 t).
8. Null: mean b, mean t, 5th percentile, share of t <= -2 (size of the naive rule); permutation
   percentile of the book mean.
9. Book: mean, SD, worst year, share of positive years, turnover.

## Power (written before any number)

Low, and said now. About 22 outcome years x 7-8 markets = about 175 rows (JST had 1,008 for this
dose), and the tercile book holds 2 markets per leg. Two things work against a pass even if the
effect is real:
- **Size of the slope against noise.** If the JST estimate b -0.065 were the truth, with an EM
  4-year relative dose SD of perhaps 0.5-0.6 log points and a relative annual return SD near 0.3,
  the expected t is about 0.065 x 0.55 x sqrt(175) / 0.3 = 1.6: P(t <= -2) roughly 30%. The JST
  number is the best of five forms, so the true slope is likely smaller (winner's curse); at half
  of it, P(t <= -2) is near 10%.
- **The market-dummy bias** of a four-year own-return block is about -4/T with T about 22 years
  per market, so the permutation null's centre will sit well below zero (perhaps -0.1 in b terms,
  larger than JST's -0.017), which makes condition 2 harder than condition 1.
The dry run adds a synthetic power check on this panel's exact shape (no real returns: i.i.d.
normal relative returns with SD 0.30, planted b = -0.065 and -0.0325, 200 draws each, the gate's
three conditions with a 200-draw permutation null per draw) and prints it before the real run.
**Reading of a fail:** weak evidence against the lead, not proof it is absent; but under the
kill-only rule it closes the lead all the same. **Guess: b negative, t between -0.5 and -2,
permutation percentile 15-50%, fail; about 10% pass.**

## Code and tries

Code `research/lib/reversal3rd1.py` (reuses `wide37`'s relative/dose/fit/book/bootstrap/
permute functions, imported, not edited) and offline tests `tests/test_reversal3rd1.py`, pushed
before the real run. Modes: `dry` (counts, data checks, synthetic power), `run` (the card's run,
writes `research/results/reversal-3rd-1.md`). One `screen` row for R64 in `tries.md`, one
`robustness` row for the shown cells, a `note` row for the power check.

## Dry run (added before the real run; counts and synthetic power only, no real return tested)

`reversal3rd1.py dry`, 2026-12-07 ~10:40 UTC. Data checks: no rebase found; one listed jump kept
(BR 1999-01-15, +0.288 log, the day after the real devaluation); hyperinflation drops BR 1994,
MX 1995 (both before the years read), ID 1998. Years read 1997-2024 (6 markets in 1997, 7 in
1998, 8 from 1999). **175 rows, 22 outcome years 2003-2024**, 21-22 per market (ID from 2004).
**Synthetic power** (i.i.d. normal relative returns, SD 0.30, on this exact presence mask, 200
draws, 200 permutations each): at the JST slope b -0.065: condition 1 met 67%, condition 2 27%,
condition 3 40%, **all three 20%**; at half of it (b -0.0325): 45% / 15% / 20%, **all three 9%**.
Condition 1 alone is badly oversized on 22 years (the market-dummy bias), so condition 2 does the
work. A fail is therefore weak evidence; the kill-only reading above stands as fixed.
