# corp-credit-1 card: `corp-credit`, does a country's market lag its peers after its firms borrowed faster than theirs?

Lane corp-credit-1, written 2026-12-02 (about 13:45 UTC), **before any corporate-credit value or
any return was read for this rule** (card pushed first; the commit time is in git). Field:
corporate finance / credit cycles. Gate **W54** (reserved for this lane by the run lead),
replication **R54** fixed below.

**A new mechanism**: corporate leverage and investment-boom overshoot, not W51/W53's household
channel. The borrower differs (firms, not households), the literature differs (Greenwood and
Hanson 2013; Baron and Xiong 2017; Lopez-Salido, Stein and Zakrajsek 2017 on credit-market
sentiment; Jorda, Kornejew, Schularick and Taylor 2022 on corporate debt booms `[memory]`), and
Mian, Sufi and Verner (2017) report that firm debt, unlike household debt, does *not* predict
lower growth `[memory]`. The design is hh-credit-1's (W53), reused by import. Closest listed:
survey-8's parked `credit-boom-leverage` (total bank loans / GDP, never gated) and wide-21's
filtered S11. Count: one more mechanism and one more gate row (two if R54 runs), based on
`main` c7c8168 (**118 / 29 / 49**, three kill-only passes): **119 / 29 / 50** (51 with R54);
re-based at merge (hh-credit-1, #255, adds W53 and R53 under W51's mechanism).

## What was seen before this card (disclosed)

- hh-credit-1's record, card, code and results (#255, branch `hh-credit-1`): W53 (household
  credit, same design) passed kill-only at t -2.71 and failed R53 on JST (t +0.73). Its shown
  cells (2008-2010 carries a large part; as-known rows 2016-2024 the opposite sign) are known to
  me. The household and corporate doses co-move in some booms (Spain, Ireland), so W53's result
  is a prior I cannot unsee; the shown cell "with W53's dose as a control" (below) separates them.
- P8's robots.txt (crawl delay 1 s; P8's graph CSV, `/series/` allowed) and
  P8's robots.txt (crawl delay 2 s; P8's vintage CSV, `/series` allowed),
  read 2026-12-02 13:37 UTC.
- P8 series page BIS non-financial corporate credit to GDP, BIS key Q.<cc>.N.A.M.770.A (P8 copy): "Total Credit to Non-Financial Corporations, Adjusted for
  Breaks, for United States", BIS, percentage of GDP, quarterly.
- P8 graph CSVs of BIS non-financial corporate credit to GDP, BIS key Q.<cc>.N.A.M.770.A for the 22 markets, curl's default UA, 1.5 s apart: **only
  first and last observation dates and the row count were printed, no value.** First quarter: US
  1947Q4, IT 1960Q4, JP 1964Q4, CA 1969Q1, FI and DE 1970Q4, NO 1975Q1, GB 1976Q1, AU and FR
  1977Q4, BE, ES and SE 1980Q4, HK and NL 1990Q4, SG 1991Q1, DK 1994Q4, AT 1995Q4, NZ 1998Q2,
  CH 1999Q4, IE 2002Q1, MY 2006Q1; last 2026Q1 for all; no gaps (count = span).
- P8 vintage series pages for the same 22 ids: **vintages 2016-06-06 .. 2026-09-14 for every
  country** (as for the household series); nothing before.
- JST R6 (cached by data-long-4): the header has `tbus` (bank loans to business), `thh`,
  `tloans`, `gdp`, `eq_tr`, `bill_rate`. **Counts only**: country-years with a three-year change
  of tbus/gdp and outcome year s + 2 in 1880..1977: CHE 98 (s from 1878), GBR 93 (from 1883),
  USA 28, ESP 27, FIN/IRL/JPN 25, BEL/DEU/ITA 23, DNK 22, AUS 21, FRA 15, CAN 12; NLD, NOR, PRT,
  SWE none. No value read.
- Ken French international country returns and US factors: read by many lanes (W41, W50, W51,
  W53), never against this dose.

## Hypothesis

When a country's non-financial firms take on debt faster than other countries' firms (a rise in
corporate credit to GDP over three years), lenders' sentiment is high and firms are investing
into a boom: expected returns on the country's equity are low (Greenwood and Hanson: high
issuance by weak firms marks overheated credit markets; Baron and Xiong: bank credit expansion
predicts crash risk and lower mean returns, not a higher premium), and the market does worse
than its peers over the next twelve months. **b < 0.**

Filters (wide-11): F1 (b), a time-varying premium or a neglected-crash-risk mispricing on
public data (quarterly BIS releases), contested as for `credit-boom-leverage`. F2 passes only
with controls: corporate borrowing follows investment, profits and equity valuations; the gate
carries the country's own past 12- and 36-month relative returns and country dummies.

## Data (keyless) and dating

As W53's card, with the series id changed:

- **Credit**: BIS total credit to non-financial corporations, adjusted for breaks, % of GDP,
  P8 BIS non-financial corporate credit to GDP, BIS key Q.<cc>.N.A.M.770.A (bank loans, bonds and cross-border credit). C(i, q) = value for
  quarter q.
- **Decision dates**: the last day of each calendar quarter d.
- **As-known from 2016Q2**: for d = 2016Q2 .. 2025Q3 the P8 vintage known on the last day of
  d (P8's vintage CSV, at most 12 vintage dates per request, 2.5 s apart); L(i, d) = its last
  quarter with a value.
- **Before 2016Q2 there are no vintages**: the first vintage (2016-06-06) with a conservative lag
  L(i, d) = d - 3 quarters. Those rows carry revisions up to 2016 and are **not as-known**; the
  "as-known rows only" cell shows the gate without them.
- **Returns**: Ken French international country returns, block 1 (USD), column `Mkt`, for the
  20 French markets with credit; the US from French's US factors (Mkt-RF + RF). Months up to
  **2025-10** (train cut). Malaysia (returns end 2001-10, credit starts 2006) has no row and is
  left out of the demeaning.

## Rule (frozen)

- **Dose.** x(i, d) = C(i, L) - C(i, L - 12) in pp of GDP, both from the vintage used at d.
  **D(i, d) = x(i, d) minus the mean of x(j, d) over the markets with x defined at d.**
- **Excess return.** e(i, m) = ln(1 + r(i, m)) minus the mean over the other markets with a
  value in m (`wide25.excess`, USD).
- **Outcome.** y(i, d) = sum of e(i, m) over the twelve months after d.
- **Controls.** c12, c36 = sums of e(i, m) over the 12 and 36 months up to d's last month;
  market dummies.
- **Rows.** Every (i, d) with d = **1978Q1 .. 2024Q3**, D(i, d) defined and all outcome and
  control months present.
- **Statistic.** OLS of 100 y on D, c12, c36 and market dummies; t of b with Driscoll-Kraay SEs
  by decision quarter, Bartlett, **6 lags** (`hhcredit1.fit`). b in % over twelve months per pp
  of D. **Predicted sign b < 0**; ranks on -t.

## Placebo nulls (both gating)

- **Shifted family (earlier only, 40 calendars):** D_k(i, d) = D(i, d - k), k = **13 .. 52
  quarters**; rows whose shifted dose is undefined dropped for that placebo. Pass needs -t
  **among the 2 highest of 41**.
- **Surrogate family (40, seed 5454):** each market's D over its own quarters replaced by an
  IAAFT surrogate (`hhcredit1.surrogates`); true rows and controls kept. Pass needs -t **among
  the 2 highest of 41**.

## Gate (pass only if all hold)

1. b < 0. 2. t <= -2. 3. -t ranks among the 2 highest of 41 in the shifted family **and** in the
surrogate family.

**Kill-only** (gate-null step 7): the smallest p a rank shows is 1/41 = 0.024, far above the
family bar (0.10 / 119 = 0.00084). A fail kills the idea; a pass only says "not dead yet".

**Replication R54, fixed now, run only if the gate passes** (earlier, non-overlapping years,
other data): JST R6, annual, as R53 with `tbus` for `thh`: B(i, s) = 100 tbus / gdp; x(i, s) =
B(i, s) - B(i, s - 3); D = x minus the year's cross-country mean; outcome the JST local equity
excess (`jstgates1.excess(eq_tr, bill_rate)`) of year **s + 2** minus the mean over the other
JST countries with a value; controls the same relative excess of s + 1 and of s - 1 .. s + 1;
country dummies; DK by year, 2 lags; outcome years 1880 .. 1977 without jstgates1's disrupted
country-years (`hhcredit1_r53.rows_for` / `fit`). 40 IAAFT surrogates per country (seed 5455).
Pass: b < 0, t <= -2, -t among the 2 highest of 41. **Caveat fixed now**: JST `tbus` is bank
loans only (BIS includes bonds and cross-border credit), and its years are the same country-years
R53 used (different variable, same equity outcomes): independent of W54's years, not of R53.

## Shown, not gating

- **With W53's household dose as a control** (D_hh from hh-credit-1's cached P8 vintages,
  same dating, rows where both exist): does the corporate dose say anything household credit
  does not?
- Without rows whose outcome overlaps 2008-2010 (d = 2007Q1 .. 2010Q3).
- As-known rows only (d = 2016Q2 .. 2024Q3).
- Latest-vintage dose (P8 vintage 2025-11-30), L = d - 2 for every d.
- Local-currency returns; USD excess over the US bill (not relative).
- No controls; no market dummies.
- Halves: d = 1978Q1 .. 2000Q4 and 2001Q1 .. 2024Q3.
- Fama-MacBeth (quarterly cross-sectional slope, NW 4 lags).
- Both nulls' width (SD, share past 2, 5/50/95%, extremes) and the true t's distance from the
  shifted median in null SDs (W53's shifted null leaned toward its passing sign).
- On a pass only: drop each market and each calendar year.

## Power and my guess (written before any number)

The demeaned three-year change of corporate credit to GDP is probably wider than the household
one (perhaps 8-12 pp: corporate credit includes cross-border and bond credit and swings with
financial-centre bookings: HK, IE, NL, SG, CH can move by tens of pp). Those outliers carry
leverage in an OLS slope; the card keeps them (no winsorising: a rule fixed now). Mian, Sufi and
Verner and Jorda et al. find corporate debt booms less harmful than household ones `[memory]`;
Baron and Xiong's return effect is for total bank credit. **Guess: b slightly negative, t
between -2 and +1, middle ranks; pass 5%.**

## On the outcome

Pass: drop-one cells, then R54. Fail: dead; one `screen` row in `research/tries.md` and
`robustness` rows for the shown cells; R54 not run.
