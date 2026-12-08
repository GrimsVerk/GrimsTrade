# patent-gate-1 card: `patent-surge`, does a country's market beat its peers in the year after its US patent grants grew faster than theirs?

Lane patent-gate-1, written 2026-12-02 (about 11:57 UTC), **before any return was read for this
rule** (card pushed first; the commit time is in git). Field: patent administration (grant
flows). Candidate O1 of `research/wide-27.md` (scored 6, parked on data; `research/patent-1.md`).
Gate **W50** (reserved for this lane by the run lead; another lane uses W48-W49), replication
**R50** fixed below. No second gate.

## Dating convention (lead decision 2026-12-02, recorded in `docs/DECISIONS.md`)

P8's patent release (P14 data) has no as-known vintages (P8's vintage first vintage is 2021-03-19 for the whole
1992-2020 history). The run lead decided that a fixed, conservative release lag may stand in
for missing vintages for annual count series that are not revised in substance: **the count
for year t is usable from 1 July of year t+1** (wider than the ~3-month lag the first vintage
suggests). Robustness row: usable from 1 January t+2. The owner may reverse this. Before the
gate, the lane checks how much the counts could have been revised (step "Revision check"
below); that check does not change the rule.

## What was seen before this card (disclosed)

- P8 graph CSVs of the per-country utility patent series (P14, P8 copy) for the 21 Ken French international markets
  (AU AT BE CA DK FI FR DE HK IE IT JP MY NL NZ NO SG ES SE CH GB), fetched 2026-12-02 about 11:54 UTC
  (curl's default UA, 2 s apart; robots.txt read first: P8's graph CSV allowed), cached under
  `patent-gate-1/<P8>/2026-12-02/`: each file 29 rows, 1992-01-01 .. 2020-01-01. The only values
  seen: Japan's first two rows (1992 21,925; 1993 22,293) shown by a `head` on the format. No
  growth, dose or return was computed. `utility patent grants (P14, P8 copy)` does not exist (404; the US is not a
  dosed market anyway).
- Wayback Machine: the availability API (archive.org robots.txt allows it) lists snapshots of
  USPTO's PTMT table `cst_utl.htm` ("Patent Counts by Country/State and Year, Utility Patents")
  at 2004-10-23, 2008-05-31 and 2012-06-01. The CDX index and the 2004 page itself answered 429
  (too many requests) at about 11:55-11:56 UTC: no content seen.
- Ken French international country returns (`F-F_International_Countries.zip`, cached by
  data-long-4 on 2026-11-24): file list only. Other lanes (wide-25's W41, data-long-4) have read
  these returns, never against a patent dose.

## Hypothesis

Firm-level studies find that the market under-weights innovation output: firms with more
patents per R&D dollar earn more afterwards (Hirshleifer, Hsu and Li, JFE 2013; Cohen, Diether
and Malloy, RFS 2013 `[memory]`). The country analogue: a country whose inventors receive US
utility patents faster than its peers' is adding innovation output that the country's index
prices only slowly, because the aggregate is slow-moving and little read. **The country's
market beats the other developed markets over the twelve months after the count is public:
b > 0.**

Filters (wide-11): F1 passes as a premium (b): a slow state, public weekly in the Official
Gazette, not a scheduled market event. F2 passes only with controls: patenting follows R&D,
which follows booms and market levels. The gate carries the country's own past 12- and 36-month
excess returns and country dummies; the shifted placebo calendars use earlier doses only.

## Data (keyless)

- Counts: P8's patent release (P14 data), the per-country utility patent series (P14, P8 copy), annual US utility patents granted, by
  country of residence of the first-named inventor, 1992-2020 (21 files above). P(i, t) = count
  of country i in year t.
- Returns: Ken French international country returns, block 1 of each `.Dat` file ("Value-Weight
  Dollar Returns, All 4 Data Items Not Reqd"), column `Mkt`, % per month; -99.99 or less is
  missing; months up to **2025-10** only (train only). Parsed by `wide25.parse_block`.
- Markets: all 21 French markets are dosed and enter the comparison mean (Malaysia's returns end
  2001-10, so it has rows only to signal year 1999).

## Rule (frozen)

- **Growth.** g(i, t) = ln P(i, t) - ln P(i, t-1), defined when P(i, t-1) >= 100 and
  P(i, t) >= 1 (a count of 100 has Poisson noise of about 10%; smaller counts would make the
  dose mostly noise). t = 1993 .. 2020.
- **Dose.** D(i, t) = g(i, t) minus the mean of g(j, t) over the countries j with g defined in
  year t (growth relative to the peers' mean).
- **Public date.** D(i, t) is usable from 1 July t+1.
- **Excess return.** e(i, m) = ln(1 + r(i, m)/100) minus the mean over the other French markets
  with a value in month m of ln(1 + r(j, m)/100) (`wide25.excess`).
- **Outcome.** y(i, t) = e(i, m) summed over m = July t+1 .. June t+2 (twelve months).
- **Controls.** c12 = sum of e(i, m) over July t .. June t+1 (the twelve months before entry);
  c36 = sum over July t-2 .. June t+1. Country dummies.
- **Rows.** Every (i, t), t = 1993 .. 2020, with D(i, t) defined and every e(i, m) of the
  outcome and the controls present (outcomes July 1994 .. June 2022).
- **Statistic.** OLS of 100 y on D, c12, c36 and the country dummies; t of b with
  Driscoll-Kraay standard errors (scores summed by signal year t, Bartlett weights, 1 lag;
  `gatepower.dk_fit`). b in % over twelve months per unit of D (log points of relative growth).
- **Predicted sign: b > 0.** Ranks are taken on t (the most positive t ranks 1).

## Placebo nulls: annual data give too few shifted calendars for the standard rank rule

Said here, before any number. The dose exists only for 1993-2020 (28 years). An earlier-dose
calendar D(i, t - k) is defined only for rows t >= 1993 + k, so each shift costs k of the 28
years; 40 earlier calendars (gate-null step 2) cannot be built, and "rank <= 2 of 41" among
shifts is impossible. The rule therefore uses two families, both gating, with ranks fitted to
their size:

- **Shifted family (earlier only, 12 calendars).** D_k(i, t) = D(i, t - k), k = 2 .. 13 years
  (k = 1 is left out: last year's growth, public a year earlier, could carry the same slow
  mechanism; k = 13 leaves 15 signal years, 2006-2020). Same function, same controls; rows
  where D(i, t - k) is undefined are dropped for that placebo. **Pass needs the true t to be
  the highest of 13** (rank 1; one-sided p = 1/13 = 0.077, weaker than 2/41 on its own, which
  is why the surrogate family below carries the 5% level).
- **Surrogate family (40, seed 5050).** For each country, its dose series over its own defined
  years (in time order) is replaced by an IAAFT surrogate (`gatenull2.iaaft_surrogates`: the
  same values in a new order with the same amplitude spectrum; one generator, countries in
  sorted order). IAAFT, not plain phase, because counts of a few hundred make growth skewed
  and heavy-tailed. The true rows and controls are kept. **Pass needs rank <= 2 of 41.**
- The dry run prints the dose's pooled lag-1 and lag-2 autocorrelation (expected small or
  negative for a growth rate), the rows per shift and the rows per country.

## Gate (pass only if all hold)

1. b > 0.
2. t >= 2.
3. t ranks 1 of 13 in the shifted family **and** among the 2 highest of 41 in the surrogate
   family.

**Kill-only** (gate-null step 7): about 28 annual cross-sections of about 20 countries; the
smallest p a rank shows is 1/41 = 0.024, above the family bar (0.10 / 115 = 0.00087 with this
card, on main's 114 / 29 / 45) and the register's 9.8e-5. A fail kills the idea; a pass says
only "not dead yet".

**Replication R50, fixed now, run only if the gate passes** (earlier, non-overlapping years):
the same rule with counts from the earliest reachable archived copy of USPTO's PTMT table
`cst_utl.htm` (counts from 1963), signal years t = **1977 .. 1991** (outcomes July 1978 ..
June 1993, before the gate's first outcome month July 1994; c36 needs returns from July 1975),
against 40 IAAFT surrogates (seed 5051); pass: b > 0, t >= 2, rank <= 2 of 41 (the shifted
family has too few years there and is shown only). If no archived PTMT table with pre-1992
counts can be read, R50 cannot be run, and a W50 pass stays "not dead yet" with no replication.

## Revision check (descriptive, before the real run, does not change the rule)

Compare P8's counts (first vintage 2021) with older published USPTO counts for the same
country-years: the PTMT table `cst_utl.htm` as archived by the Wayback Machine (2004, 2008,
2012, and later copies if listed), read with curl's default UA, one request at a time with
pauses. Report, for the 21 countries and the overlapping years: the largest and median
absolute % difference of the counts, and of the one-year growth g; and which year's count each
snapshot already held (a check on the 1-July lag). If no older table can be read, say so and
keep the lag as the stated assumption. If counts differ by more than 2% for many country-years,
the result is written with that caveat; the rule is not changed.

## Shown, not gating

- Lag robustness (lead's row): outcome January .. December t+2 (count usable from 1 January
  t+2), controls the 12 and 36 months before entry; DK 1.
- Three-year growth: g3 = ln P(t) - ln P(t-3) (P(t-3) >= 100), demeaned by year, t = 1995 ..
  2020.
- No controls; no country dummies.
- Halves: signal years 1993-2006 and 2007-2020.
- Local-currency returns (block 2, "Value-Weight Local Returns").
- Fama-MacBeth: the yearly cross-sectional slope of 100 y on D (constant only), mean and t over
  years.
- Each null's width: SD of placebo t, share with |t| >= 2, 5/50/95% quantiles, extremes; the
  shifted calendars' t and rows one by one.

## Power and my guess (written before any number)

A country's twelve-month return over the other developed markets has an SD of about 15-20%.
With about 450-500 rows, but only 28 years and returns that co-move within a year, the SE of b
per SD of D is perhaps 1-1.5% a year. A pass needs about +3% a year per SD of relative growth:
the size of the firm-level spreads between extreme innovation quintiles, too large for a
country average of many firms. Guess: b near 0, t between -1.5 and +1.5, middle ranks in both
families; shifted placebo t noisier than normal (fewer rows). Prior of a pass: 2%.

## On the outcome

Pass: check that no single country or year carries the slope (drop each country, drop each
year: shown), run the revision-check comparison of growth for the countries with the largest
weight, then run R50 if the PTMT data are reachable. Fail: dead, one `screen` row in
`research/tries.md` and `robustness` rows for the shown cells; R50 is not run.
