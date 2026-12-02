# wide-34 card: `income-growth`, does a country's market lag its peers after a year of strong real household income growth?

Lane wide-34, written 2026-12-02 (UTC), **before any income growth value, any dose and any
return was read for this rule** (card pushed first; the git push time is what counts). Field:
consumption-based asset pricing on a cross-country household-income panel. Gate **W59** (reserved
for this lane by the run lead), replication **R59** fixed below. The lane's second assignment,
W60 (dealer repo financing), is scored in the record (`research/wide-34.md`) before any gate.

## Earlier income or consumption gates (searched first)

`research/tries.md`, `research/ideas.md`, `research/gate-null.md` grepped 2026-12-02 for income,
disposable, wage, consumption, PDI: **no income gate exists.** The nearest is **W38
`consumption-cycle`** (jst-gates-1, dead, kill-only): the Hamilton cycle of JST real consumption
per head predicting the next year's *absolute* JST equity excess return, 14 countries, outcome
years 1904-1947 (t -1.88, rank 3/21; the dose of year t-1 gave t -0.57). How this differs:

- **Dose**: real *disposable income* growth over one year (the household budget, IHPD `RPDI`),
  not consumption's deviation from a cycle filter.
- **Panel, years, outcome**: the 18 IHPD markets of W56, decision quarters 1978-2024, outcome the
  market's USD return *relative to its peers* (the global market cancels), not 14 JST countries'
  absolute returns 1904-1947.
- **Dating**: from the IHPD release known at each quarter (as-known from 2013Q4), as W56.

**The mechanism is W38's** (consumption-based premium: good times for households lower the
premium they demand). So **W59 adds a gate, not a mechanism** (as W53 under W51, W56 under W55).

## What was seen before this card (disclosed)

- No new download. The IHPD archive (59 releases hp1102 .. hp2504, file dates) was fetched by
  house-value-1 (#265) into the local cache `house-value-1/raw/` (26 MB): read here, not
  re-fetched, so no new host. W56 used the HPI and PDI sheets as a price-to-income ratio; no lane
  has computed real income growth from them.
- **Coverage (counts only)**: sheet `RPDI` (real personal disposable income, index) in hp1102,
  hp1302 and hp2502: all 18 markets from 1975Q1 to the release's last quarter (hp1102: to 2011Q2,
  GB to 2011Q1), no gaps.
- **Smoothing screen (queue 13(b), before the first rule)**: `research/lib/smoothscreen1.py` on
  RPDI levels (quarterly log changes), hp1102 and hp2502, whole span and 1975-1999 / 2000- halves.
  **hp1102 (the fallback release, 1975-2011): `smoothed` for BE, CH, DK, ES, IE, IT, NL, NZ**
  (lag-1 acf of quarterly changes +0.36 to +0.55; annual national accounts interpolated to
  quarters `[memory]`); raw for AU, CA, DE, FI, FR, GB, JP, NO, SE, US. hp2502: smoothed CH, ES,
  IE, JP, NZ; mild AU, BE, DK; the rest raw (1975-1999 also flags US, DE, JP, NL). Only these
  dose-side statistics were seen; no growth value, dose or return.
- JST R6 (cached by data-long-4, local only): the column list was printed (`wage` and `cpi`
  exist; JST has no disposable income). No value read.

## Hypothesis

A year in which a country's households' real disposable income grew faster than its peers' is a
good-times state for that country's investors: in habit and consumption-cycle models
(Campbell and Cochrane 1999; Atanasov, Moller and Priestley, JF 2020, consumption cycle;
Cooper and Priestley, RFS 2009, output gap, also across G7 countries `[memory]`) expected returns
fall when consumption and income run above their recent path. **The country's market does worse
than its peers in USD over the twelve months after the income growth is public: b < 0.**

**The opposite channel, said now:** "macro momentum" (Brooks 2017, AQR: improving growth trends
predict higher country index returns, read as slow diffusion of public news `[memory]`) gives
b > 0. That reading is filtered out by F1 here (public data read as news, as wide-15's X4 and
wide-32's V4). A significant b > 0 is written as "the momentum channel, not tested", not a pass.

Filters (wide-11): F1 (b), a premium on a public quarterly state. F2 passes only with controls:
income growth is higher in booms, after the market rose; controls are the market's own past 12-
and 36-month relative returns and market dummies; the shifted placebos use earlier doses only.

## Data and dating

- **Income**: RPDI(i, q) from the IHPD release used at d; s(i, q) = 100 ln RPDI(i, q).
- **Known release at d (W56's rule, `houseval1.known`)**: the latest release with label <= d - 2
  and file `docProps/core.xml` modified date on or before the last day of d (and on or before the
  train cut 2025-11-30). L(i, d) = that release's last quarter for market i. **Before the first
  known release (d < 2013Q4): hp1102 with L = d - 3, not as-known** (revised to 2011); hp1102 ends
  2011Q2, so **d 2012Q2 .. 2013Q3 has no dose** (as W56; 6 quarters x 18 markets).
- **Returns, markets, outcome window**: W53/W56's (`hhcredit1`): French international country
  returns, USD, block 1, `Mkt`, the US from French's US factors, months up to **2025-10**; the 18
  IHPD markets (W53's 21 minus AT, HK, SG); the relative return is against the other 17.

## Rule (frozen)

- **Dose.** g(i, d) = s(i, L) - s(i, L - 4): one-year real log growth (%) of disposable income
  at the last quarter of the release used at d (both quarters needed). **D(i, d) = g(i, d)
  minus the mean of g(j, d) over the markets with g at d.**
- **Outcome, controls, rows, statistic**: W53's exactly (`hhcredit1.base_rows`, `fit`): y = sum
  of the relative log returns over the twelve months after d; c12, c36; market dummies; rows d =
  **1978Q1 .. 2024Q3** with D and all months present; OLS of 100 y on D, c12, c36, dummies; t of
  b with Driscoll-Kraay SEs by decision quarter, Bartlett, 6 lags. b in % over twelve months per
  pp of D. **Predicted b < 0**; ranks on -t.
- **Smoothing-safe dose D_s (gating, condition 4 below):** the same, except that for the eight
  markets flagged `smoothed` in hp1102 (BE, CH, DK, ES, IE, IT, NL, NZ) the fallback rows (d <
  2013Q4) use L = d - 7 (one more year), so a quarter interpolated from the next year's annual
  total is not used before that total could have been public. As-known rows are unchanged.

## Placebo nulls (both gating; gate-null.md rank rule)

- **Shifted (earlier only, 40 calendars):** D_k(i, d) = D(i, d - k), k = **13 .. 52 quarters**
  (`hhcredit1.SHIFTS`); rows with an undefined shifted dose dropped for that placebo.
- **Surrogates (40, seed 5959):** each market's D replaced by an IAAFT surrogate over its own
  quarters (`hhcredit1.surrogates`; AR-preserving, the 13(b) treatment for the flagged series).

## Gate (pass only if all hold)

1. b < 0. 2. t <= -2. 3. -t among the 2 highest of 41 in the shifted **and** the surrogate
family. 4. The smoothing-safe dose D_s also gives b < 0 and t <= -2.

**Kill-only** (gate-null step 7): the smallest p a rank shows is 1/41 = 0.024, far above the
family bar (0.10 / 122 = 0.00082). A fail kills the idea; a pass only says "not dead yet".

**Replication R59, fixed now, run only if the gate passes.** JST has no disposable income; its
nearest household-income series is the wage index. JST R6, annual, R53's design
(`hhcredit1_r53`): w(i, s) = 100 ln(wage(i, s) / cpi(i, s)); g(i, s) = w(i, s) - w(i, s - 1)
(one-year real wage growth); D = g minus the year's cross-country mean; outcome the JST local
equity excess (`jstgates1.excess(eq_tr, bill_rate)`) of year **s + 2** minus the mean of the
other JST countries with a value; controls the relative excess of s + 1 and of s - 1 .. s + 1;
country dummies; DK by year, 2 lags; outcome years **1880 .. 1977** without jstgates1's disrupted
country-years; 40 IAAFT surrogates per country (seed 5960). Pass: b < 0, t <= -2, -t among the 2
highest of 41.

## Shown, not gating (descriptive)

- **Lead 2 convention (2026-12-02)**: beside the shifted family, **rho_k pooled and within
  market** (`panelnull.rho_table`); a **"drop Japan 1990-98" cell** (rows of JP whose outcome
  window overlaps 1990-01 .. 1998-12, `panelnull.drop_episodes`) with its own shifted median and
  rank; beside the **"without 2008-2010" cell** (all markets, outcomes overlapping 2008-01 ..
  2010-12), **200 pseudo-episodes** of the same shape (`panelnull.pseudo_episodes`, all 18
  markets, three whole years at a random start in 1979-2024, seed 5961): the real cell's t change
  as a percentile of theirs. None of these changes the verdict.
- Smoothing: the raw-only markets (the ten not flagged in hp1102); D_s's own ranks.
- As-known rows only (d 2013Q4 .. 2024Q3); latest release dated by the cut (hp2502, L = d - 2
  for every d; not as-known).
- Two-year growth (s(L) - s(L - 8)); one-year growth minus its own trailing five-year mean
  growth (an income surprise).
- With W55's house-price growth dose as a control (income and house prices co-move).
- Halves d 1978Q1 .. 2000Q4 and 2001Q1 .. 2024Q3; local-currency returns; USD excess over the US
  bill (not relative); no controls; no dummies; Fama-MacBeth (quarterly slopes, NW 4).
- Both nulls' widths and the true t's distance from each null's median. On a pass only: drop
  each market and each calendar year.

## Mechanism count

W38's mechanism (consumption-based premium), a second dose on another panel: **adds a gate, not
a mechanism.** Base on `main` 6c20f95: 122 / 29 / 56, four kill-only passes (W32, W36, W45,
W53). After W59: **122 / 29 / 57** (58 with R59). W60 adds a gate only if it scores (record).

## Power and my guess (written before any number)

Twelve-month relative returns have an SD of about 15-20%; one-year income growth differences
across these markets have an SD of perhaps 2 pp, much of it common business cycles already
removed by demeaning. A habit premium of 1-2% a year per SD would give t near -1 on about 2,500
overlapping market-quarters. **Guess: b slightly negative or zero, t between -1.5 and +1.0,
middle ranks; prior of a pass 2%.**

## On the outcome

Pass: drop each market and year (shown), then R59. Fail: dead, one `screen` row and `robustness`
rows in `research/tries.md`; R59 not run.
