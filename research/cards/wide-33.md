# wide-33 card A: `deficit-premium`, does a country's market earn more after its current-account deficit widened?

Lane wide-33, written 2026-12-02 (about 17:05 UTC), **before any return was read and before any
dose was computed for this rule** (card pushed first; the commit time is in git). Field:
international macroeconomics (external balances). Reopens wide-32's parked V1 `deficit-premium`
(scored 6, the best-scored untried mechanism in `research/ideas.md`; parked because FRED's publisher A
MEI current-account series end 2013-14 and publisher A API blocks scripts). Gate **W57** (W57 and
W58 reserved for this lane by the run lead; W52 unused; W56 may be #265's), replication **R57**
fixed below. Card B (`cards/wide-33b.md`) is the lane's second gate, W58.

## What was seen before this card (disclosed)

- `api.worldbank.org/robots.txt`: 404 (no rules); `data.worldbank.org` (another host, not used)
  answers with a Cloudflare challenge. publisher B's robots.txt: 404.
- World Bank API, indicator `BN.CAB.XOKA.GD.ZS` (current account balance, % of GDP, WDI,
  `lastupdated` 2026-11-11), one request per market for the 21 Ken French international markets,
  3 s apart (several answered 502 and were retried), cached under
  `wide-33/wb/2026-12-02/`. Only the coverage was printed (first year, last year, years with a
  value; no gaps): AU 1989-2025, AT 2005-2025, BE 2002-2025, CA 1960-2025, DK 1975-2025, FI
  1975-2025, FR 1975-2025, DE 1971-2025, HK 1998-2025, IE 2005-2025, IT 1970-2025, JP 1996-2025,
  MY 1974-2025, NL 1967-2025, NZ 2000-2025, NO 1975-2025, SG 1972-2025, ES 1975-2025, SE
  1970-2025, CH 1977-2025, GB 1970-2025. One value was seen by a `head` on the format
  (Australia 2025, about -2.8). No change, dose or return was computed.
- publisher B's outlook database April 2005 full database (`WEOApr2005all.xls`, the only older vintage file found at a
  script-readable address; the 2004 and 2006 files also exist, other years 404) cached under
  `wide-33/weo/` for the revision check below: not opened yet.
- Ken French international country returns (cached by data-long-4): read by other lanes
  (W41, W50, W53-W55), never against a current-account dose.

## Hypothesis

A current account that moves into deficit (against the country's own past five years) means
the country leans more on foreign financing. Foreign investors bear a sudden-stop and
devaluation risk they must be paid for, so the country's assets, in US dollars, should earn a
premium afterwards. Currency analogue: Della Corte, Riddiough and Sarno (RFS 2016): currencies
of net-debtor countries with foreign-currency-funded liabilities earn a risk premium
`[memory]`. **The country's market beats the other developed markets in USD over the twelve
months after the year's current account is public, the more its balance fell: b < 0** (b is the
slope on the balance, so a deficit, a lower balance, predicts a higher return).

**The opposite channel, said now:** Gourinchas and Rey (JPE 2007) find that external imbalances
are closed partly by expected currency depreciation `[memory]`, which would give the deficit
country lower USD returns (b > 0). The card tests the premium sign only; a significant b > 0
would be written as "the adjustment channel, not tested here" and is not a pass.

Filters (wide-11): F1 passes as a premium (b), a slow public state, not a scheduled event. F2
passes only with controls: deficits widen in booms, when the market has risen (and the currency
appreciated); the gate carries the country's own past 12- and 36-month relative returns and
country dummies; the shifted calendars use earlier doses only.

## Data (keyless) and dating

- Balance: World Bank WDI `BN.CAB.XOKA.GD.ZS`, annual, % of GDP, as cached above (one vintage,
  2026-11-11: **no vintages, the values are today's revised ones**). CA(i, t) for market i,
  year t.
- **Public date (the run lead's fixed-lag convention, `docs/DECISIONS.md` 2026-12-02, written
  for annual series without vintages): year t's balance is usable from 1 July t+1.** National
  balance-of-payments offices publish the year's fourth quarter in March-April t+1 `[memory]`,
  so 1 July is a margin of about three months. Robustness row: usable from 1 January t+2.
- **Revisions are larger here than for patent counts** (benchmark revisions, BPM5 to BPM6 in
  2014 `[memory]`). The revision check below measures them against the WEO April 2005 vintage;
  it does not change the rule.
- Returns: Ken French international country returns, block 1 ("Value-Weight Dollar Returns"),
  column `Mkt`, % per month, months up to **2025-10** only (train only), parsed and turned into
  relative log returns exactly as W50 (`wide25.parse_block`, `wide25.excess`: the market minus
  the mean of the other French markets with a value).

## Rule (frozen)

- **Dose.** x(i, t) = CA(i, t) - mean of CA(i, t-5) .. CA(i, t-1) (pp of GDP; all six years
  present). **D(i, t) = x(i, t) minus the mean of x(j, t) over the markets with x defined in
  year t.**
- **Outcome.** y(i, t) = sum of the relative log returns e(i, m) over m = July t+1 .. June t+2.
- **Controls.** c12 = sum of e(i, m) over July t .. June t+1; c36 = over July t-2 .. June t+1.
  Country dummies.
- **Rows.** Every (i, t), **t = 1977 .. 2023**, with D(i, t) defined and all e(i, m) of outcome
  and controls present (outcomes July 1978 .. June 2025). Code: `patentgate1.base_rows` /
  `fit` with this dose.
- **Statistic.** OLS of 100 y on D, c12, c36 and the country dummies; t of b with
  Driscoll-Kraay standard errors (scores summed by signal year, Bartlett, 1 lag;
  `gatepower.dk_fit`). b in % over twelve months per pp of D.
- **Predicted sign: b < 0.** Ranks on -t (the most negative t ranks 1).

## Placebo nulls (both gating)

- **Shifted family, earlier only, 20 calendars:** D_k(i, t) = D(i, t - k), k = 2 .. 21 years
  (k = 1 left out: four of its five window years are the true dose's). Rows where D(i, t - k)
  is undefined are dropped for that placebo. Annual data allow only about 20 calendars (each
  costs k years of rows), so **a pass needs rank 1 of 21** (one-sided p 0.048), and the
  surrogate family carries the 5% level as well.
- **Surrogate family, 40 IAAFT surrogates per market** (`patentgate1.surrogates`, seed 5757:
  each market's D over its own defined years, in time order, replaced by an IAAFT surrogate;
  one generator, markets in sorted order). **Pass needs rank <= 2 of 41.**
- The dry run prints the pooled lag-1 and lag-2 acf of D, rows per market and rows per shift.

## Gate (pass only if all hold)

1. b < 0.
2. t <= -2.
3. -t ranks 1 of 21 in the shifted family **and** among the 2 highest of 41 IAAFT surrogates.

**Kill-only** (gate-null step 7): about 47 annual cross-sections of 10-21 markets that co-move
within a year; the smallest p a rank shows is 1/41 = 0.024, above the family bar (0.10 / 122 =
0.00082 with this lane's two mechanisms on `main`'s 120) and the register's. A fail kills the
idea; a pass says only "not dead yet", and R57 decides.

**Replication R57, fixed now, run only if the gate passes** (earlier, non-overlapping years,
other data): JST R6 (cached by data-long-4, CC BY-NC-SA, local only), the same dose from
100 x `ca` / `gdp` (nominal, local currency), x(i, s) = ratio(s) minus its mean over s-5 .. s-1,
demeaned by year; outcome the JST local equity excess (ln(1 + eq_tr) - ln(1 + bill_rate)) of
year s + 2 minus the mean of the other JST countries, outcome years **1880 .. 1977**, controls
the relative excess of year s + 1 and of years s - 1 .. s + 1, country dummies, DK by signal year
2 lags, disrupted country-years removed (`jstgates1.dropped`), as R53 (`hhcredit1_r53.py`).
40 IAAFT surrogates (seed 5758). Pass: b < 0, t <= -2, -t among the 2 highest of 41.

## Revision check (descriptive; before the real run; does not change the rule)

Read `BCA_NGDPD` (current account, % of GDP) from the WEO April 2005 vintage for the 21
markets and compare with the World Bank values for the same country-years up to 2004: median
and largest absolute difference (pp of GDP) of CA and of x (the dose before demeaning), and
their correlation. If the file cannot be parsed, say so.

## Shown, not gating

- Usable from 1 January t+2 (outcome January .. December t+2).
- The balance's level (CA demeaned by year, no own-past term).
- Three-year change: CA(t) - CA(t-3), demeaned by year.
- No controls; no country dummies; signal-year halves 1977-1999 and 2000-2023; local-currency
  returns (block 2); Fama-MacBeth yearly slopes.
- Each null's width (SD of placebo t, share |t| >= 2, 5/50/95%, extremes) and the shifted
  calendars one by one.

## Power and my guess (written before any number)

Twelve-month relative returns have an SD of about 15-20%; x has an SD of perhaps 2-3 pp; a
pass needs about 2-3% a year per SD, the size of the currency carry premia, which have the
opposite channel (depreciation) working against them. **Guess: b near 0, t between -1.5 and
+1.5, middle ranks; prior of a pass 3%.**

## On the outcome

Pass: drop each market and each year (shown), then run R57. Fail: dead, one `screen` row and
`robustness` rows in `research/tries.md`; R57 not run.
