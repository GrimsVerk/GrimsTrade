# house-price-1 card: `house-price`, does a country's market lag its peers after its real house prices rose faster than theirs?

Lane house-price-1, written 2026-12-02 (pushed 14:12 UTC), **before any house-price value or any
return was read for this rule** (card pushed first; the git push time is what counts). Field:
housing / real-estate economics and macro-finance. Gate **W55** (reserved for this lane by the
run lead), replication **R55** fixed below.

**A new mechanism**: asset-price overvaluation in housing (a price, not a quantity of debt).
W51/W53 tested household borrowing and W54 corporate borrowing; this tests whether a real
house-price boom marks low expected returns on the same country's equity. Literature
`[memory]`: Borio and Lowe (2002, BIS WP 114: property-price gaps, with credit gaps, signal
financial distress); Jorda, Schularick and Taylor (2015, "Leveraged bubbles", JME: credit-fuelled
house-price booms are followed by deeper recessions); Knoll, Schularick and Steger (2017, "No
price like home", AER: the long-run house-price series behind JST `hpnom`); Lustig and Van
Nieuwerburgh (2005, JF) and Piazzesi, Schneider and Tuzel (2007, JFE): housing collateral and the
housing share move expected stock returns (high housing value, low expected stock returns, in
US time series); Case and Shiller (1989): house prices trend and then revert slowly. Against:
Greenwood, Shleifer and You (2019, "Bubbles for Fama") find that sharp equity run-ups predict
crashes more than low mean returns; housing booms may raise bank and builder earnings for a while.
Search before this card: no house-price, property-price, price-to-rent or housing row in
`research/tries.md`, `research/ideas.md` or `research/gate-null.md` (grep 2026-12-02 14:05
UTC); corp-credit-1 (#258) proposed this lane. Count: one more mechanism and one more gate row
(two if R55 runs), based on `main` eae698c (**119 / 29 / 52**, four kill-only passes):
**120 / 29 / 53** (54 with R55); re-based at merge.

## What was seen before this card (disclosed)

- hh-credit-1 and corp-credit-1 records, cards, code and results (#255, #258) and
  gate-null-5's note (#259, open: an off-centre shifted median is ordinary for slow panel doses
  and does not flag false passes). W53's shown cells (2008-2010 carries much of it; as-known
  rows opposite sign) and W54's household-control cell are known to me. House prices and
  household credit co-move in the big booms (Spain, Ireland, the Nordics around 1990), so W53
  is a prior I cannot unsee; the shown cell "with W53's household dose as a control" separates
  them.
- P8's robots.txt (crawl delay 1 s; `/series`, P8's graph CSV allowed) and
  P8's robots.txt (crawl delay 2 s; `/series`, P8's vintage CSV allowed),
  read 2026-12-02 14:08 UTC.
- P8 series page BIS real residential property prices, BIS key Q.<cc>.R.628 (P8 copy): "Real Residential Property Prices for United States", BIS,
  Index 2010=100, quarterly, not seasonally adjusted (BIS deflates its nominal series by CPI).
- P8 graph CSVs of BIS real residential property prices, BIS key Q.<cc>.R.628 for the 22 markets, curl's default UA, 1.5 s apart: **only
  first and last observation dates and the row count were printed, no value.** First quarter:
  IT 1947Q1, JP 1955Q1, NZ 1962Q2, GB 1968Q2; AU, BE, CA, CH, DE, DK, FI, FR, IE, NL, NO, SE, US
  1970Q1; ES 1971Q1; HK 1979Q4; AT 1986Q3; MY 1988Q1; SG 1998Q1. Last 2026Q2 for all but JP
  (2025Q4). No gaps (count = span).
- P8 vintage series pages for the 22 ids: **vintages 2014-06-08 .. 2026-10-29 / 2026-11-26 for every
  country**; nothing earlier. So the as-known period starts 2014Q2, two years earlier than W53's.
- JST R6 (cached by data-long-4): header has `hpnom`, `cpi`, `housing_rent_yd`,
  `housing_capgain`, `eq_tr`, `bill_rate`. **Counts only**: country-years with a three-year
  change of hpnom/cpi and clean outcome years s + 2 in 1880..1977 (R53's row rule): DNK 80,
  SWE 80, AUS 78, NOR 76, BEL 75, FRA 74, USA 65, NLD 56, DEU 55, CHE 54, GBR 54, FIN 49, JPN
  37, ITA 3, ESP 2, PRT 0 (about 840 in all, twice R53's 415); `housing_rent_yd` similar. No
  value read.
- Ken French international country returns and US factors: read by many lanes, never against
  this dose.

## Hypothesis

When a country's real house prices rise faster than other countries' over three years, its
households and banks are exposed to an overvalued, credit-financed asset; booms of this kind
tend to reverse slowly and drag on banks, builders and consumption (Jorda, Schularick and
Taylor), and investors in that country's equity are too optimistic about the domestic economy.
The country's market does worse than its peers over the next twelve months. **b < 0.**

Filters (wide-11): F1 (b), a mispricing or time-varying premium on public quarterly data,
contested (see Greenwood, Shleifer and You). F2 passes only with controls: house prices follow
the same domestic boom as equity prices; the gate carries the country's own past 12- and
36-month relative returns and market dummies.

## Data (keyless) and dating

- **House prices**: BIS residential property prices, real (CPI-deflated), Index 2010=100,
  P8 BIS real residential property prices, BIS key Q.<cc>.R.628. P(i, q) = value for quarter q.
- **Decision dates**: the last day of each calendar quarter d.
- **As-known from 2014Q2**: for d = 2014Q2 .. 2025Q3 the P8 vintage known on the last day
  of d (P8's vintage CSV, at most 12 vintage dates per request, 2.5 s apart; vintage dates:
  2014-06-08, every quarter end 2014Q2 .. 2025Q3, and 2025-11-30); L(i, d) = its last quarter
  with a value.
- **Before 2014Q2 there are no vintages**: the first vintage (2014-06-08) with a conservative lag
  L(i, d) = d - 3 quarters (BIS property prices usually appear one to two quarters after the
  quarter; the dry run measures the lag on the vintages). Those rows carry revisions up to 2014
  and are **not as-known**; the "as-known rows only" cell shows the gate without them.
- **Returns**: Ken French international country returns, block 1 (USD), column `Mkt`, for W53's
  20 French markets; the US from French's US factors (Mkt-RF + RF). Months up to **2025-10**
  (train cut). Malaysia is left out as in W53/W54 (same market set, `hhcredit1.MARKETS`; its
  French returns end 2001-10).

## Rule (frozen)

- **Dose.** x(i, d) = 100 [ln P(i, L) - ln P(i, L - 12)], the three-year real log growth in %,
  both quarters from the vintage used at d (a log change, because index levels with a 2010 base
  are not comparable across countries). **D(i, d) = x(i, d) minus the mean of x(j, d) over the
  markets with x defined at d.**
- **Excess return, outcome, controls, rows, statistic**: W53's exactly (`hhcredit1`): e(i, m) =
  ln(1 + r(i, m)) minus the mean over the other markets (`wide25.excess`, USD); y = sum of e over
  the twelve months after d; c12, c36 over the 12 and 36 months up to d; market dummies; rows
  d = **1978Q1 .. 2024Q3** with D and all months present; OLS of 100 y on D, c12, c36 and
  market dummies, t of b with Driscoll-Kraay SEs by decision quarter, Bartlett, **6 lags**
  (`hhcredit1.fit`). b in % over twelve months per pp of D. **Predicted sign b < 0**; ranks on -t.

## Placebo nulls (both gating)

- **Shifted family (earlier only, 40 calendars):** D_k(i, d) = D(i, d - k), k = **13 .. 52
  quarters**; rows whose shifted dose is undefined dropped for that placebo. Pass needs -t
  **among the 2 highest of 41**.
- **Surrogate family (40, seed 5555):** each market's D over its own quarters replaced by an
  IAAFT surrogate (`hhcredit1.surrogates`); true rows and controls kept. Pass needs -t **among
  the 2 highest of 41**.
- **Shown with the shifted family, not gating**: rho_k = correlation of D(i, d) with D(i, d - k)
  on the rows kept for shift k (gate-null-5's echo diagnostic), one column per k.

## Gate (pass only if all hold)

1. b < 0. 2. t <= -2. 3. -t ranks among the 2 highest of 41 in the shifted family **and** in the
surrogate family.

**Kill-only** (gate-null step 7): the smallest p a rank shows is 1/41 = 0.024, far above the
family bar (0.10 / 120 = 0.00083). A fail kills the idea; a pass only says "not dead yet".

**Replication R55, fixed now, run only if the gate passes** (earlier, non-overlapping years,
other data): JST R6, annual, R53's design (`hhcredit1_r53.rows_for` / `fit` / `relative`):
H(i, s) = hpnom / cpi; x(i, s) = 100 [ln H(i, s) - ln H(i, s - 3)]; D = x minus the year's
cross-country mean; outcome the JST local equity excess (`jstgates1.excess(eq_tr, bill_rate)`)
of year **s + 2** minus the mean over the other JST countries with a value; controls the same
relative excess of s + 1 and of s - 1 .. s + 1; country dummies; DK by year, 2 lags; outcome
years 1880 .. 1977 without jstgates1's disrupted country-years. 40 IAAFT surrogates per country
(seed 5556). Pass: b < 0, t <= -2, -t among the 2 highest of 41. Shown with R55, not gating:
the same design with the three-year change of `housing_rent_yd` (rent / price, in pp; predicted
b > 0, a falling rental yield being a rising price-to-rent).

## Shown, not gating

- **With W53's household dose as a control** (D_hh from hh-credit-1's cached P8 vintages,
  W53's dating, rows where both exist): does the price say anything household credit does not?
- Without rows whose outcome overlaps 2008-2010 (d = 2007Q1 .. 2010Q3).
- As-known rows only (d = 2014Q2 .. 2024Q3).
- Latest-vintage dose (P8 vintage 2025-11-30), L = d - 2 for every d.
- Local-currency returns; USD excess over the US bill (not relative).
- No controls; no market dummies.
- Halves: d = 1978Q1 .. 2000Q4 and 2001Q1 .. 2024Q3.
- Fama-MacBeth (quarterly cross-sectional slope, NW 4 lags).
- Both nulls' width (SD, share past 2, 5/50/95%, extremes) and the true t's distance from each
  null's median in null SDs.
- On a pass only: drop each market and each calendar year.

## Power and my guess (written before any number)

The demeaned three-year real house-price growth probably has an SD of 12-18 pp (the Nordic,
Spanish, Irish and Hong Kong booms and busts are large). The dose co-moves with W53's household
credit dose, whose gate passed largely on 2008-2010 and failed on JST; house prices also lead
banking busts in Borio and Lowe. **Guess: b negative, t between -2.5 and +0.5, middle-to-high
ranks; pass 10%.** If it passes, I expect the household-control cell to halve it.

## On the outcome

Pass: drop-one cells, then R55. Fail: dead; one `screen` row in `research/tries.md` and
`robustness` rows for the shown cells; R55 not run.
