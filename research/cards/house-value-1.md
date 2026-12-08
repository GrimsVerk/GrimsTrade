# house-value-1 card: `house-value`, does a country's market lag its peers when its house prices are high relative to income?

Lane house-value-1, written 2026-12-02 (UTC), **before any house-price, income or price-to-income
value or any return was read for this rule** (card pushed first; the git push time is what
counts). Field: housing / real-estate economics and macro-finance. Gate **W56** (reserved for this
lane by the run lead), replication **R56** fixed below.

**Not W55 again.** house-price-1 (W55, PR #261) gated the three-year *growth* of BIS real
residential prices and failed (DK t -1.37, ranks 5/41 and 5/41). This card gates a valuation
*level*: house prices relative to household income, as a gap to the country's own trailing
ten-year mean (Borio and Lowe style), which W55's growth dose does not measure (a market can be
far above its own valuation norm after slow growth, or below it after a fast recovery). A shown
cell puts W55's growth dose in the same regression.

Literature `[memory]`: Borio and Lowe (2002, BIS WP 114: asset-price and credit *gaps* to a
one-sided trend signal financial distress); Drehmann, Borio and Tsatsaronis (2011, IJCB: one-sided
HP gaps, lambda 400,000 on quarterly data, the Basel credit-gap convention); Campbell, Davis,
Gallin and Martin (2009, JUE) and Gallin (2006, 2008, REE): price-to-income and price-to-rent
ratios mean-revert, mostly through prices; Himmelberg, Mayer and Sinai (2005, JEP): the ratios
are imperfect valuation measures (user cost moves); Mack and Martinez-Garcia (2011, Dallas Fed
Globalization WP 99): the international house price database used here; Jorda, Schularick and
Taylor (2015, JME): credit-fuelled housing booms precede deeper busts; Lustig and Van Nieuwerburgh
(2005, JF): high housing collateral value, low expected stock returns (US time series). Against:
Himmelberg et al.; Greenwood, Shleifer and You (2019): run-ups predict crashes more than low means.

Search before this card: W55's record and card (branch `house-price-1`); no price-to-income,
price-to-rent or valuation-level row in `research/tries.md`, `research/ideas.md` or
`research/gate-null.md` (grep 2026-12-02 16:28 UTC).

## Data search (what was checked, before this card)

- `fred.stlouisfed.org/robots.txt` (crawl delay 1 s; `/searchresults` disallowed, so no search)
  and `alfred.stlouisfed.org/robots.txt` (crawl delay 2 s; `/search` disallowed), read
  2026-12-02 16:26 UTC. FRED tag page `tags/series?t=price-to-rent`: no such tag (the page falls
  back to popular series). FRED source page `source?soid=14`: not publisher A (Surveys of Consumers).
  **No publisher A price-to-rent or price-to-income series was found on FRED/ALFRED** with the allowed
  pages (FRED carries BIS property prices, W55's source, but those are price indexes without
  income or rent). publisher A's own API serves scripts a Cloudflare challenge (next-steps 9a): not used.
- **Dallas Fed International House Price Database (IHPD)**, `www.dallasfed.org/robots.txt` read
  2026-12-02 16:27 UTC (disallows `/api/`, `/Search`, `/forms/`; no crawl delay; 2 s kept). The
  page `research/international/houseprice` links one xlsx per quarterly release with sheets HPI
  (nominal house prices), RHPI (real), PDI (nominal personal disposable income), RPDI (real),
  Index 2005 = 100, 1975Q1 onward. **Archived releases from 2011Q2 ("hp1102") to 2026Q4** (the
  2026 files answered 404 on 2026-12-02; hp1102 and hp2504 answered 200). The release label is
  the last data quarter (hp1102 ends 2011Q2, hp2504 ends 2025Q4); release dates are not on the
  page.
- **Counts only (no value printed)**: hp1102 has 19 countries + a publisher A-19 aggregate, HPI and PDI
  1975Q1 .. 2011Q2 (Ireland HPI to 2010Q4, UK PDI to 2011Q1); hp2504 has 26 + 2 aggregates,
  1975Q1 .. 2025Q4, no gaps. Of the 21 markets of W53/W55, **18 are covered**: AU, BE, CA, CH,
  DE, DK, ES, FI, FR, GB, IE, IT, JP, NL, NO, NZ, SE, US; **AT, HK and SG are not** (they drop
  out). So a keyless, quarterly, vintaged valuation level exists for 18 >= 12 markets and the
  lane goes on (the data-blocked branch of the task does not apply).
- JST R6 (cached by data-long-4; W55's card counted its rows): `housing_rent_yd` (rent / price,
  annual), `hpnom`, `cpi`, `eq_tr`, `bill_rate`. No value read.

## Hypothesis

Where house prices are high relative to household income compared with the country's own recent
norm, households and banks hold an overvalued, debt-financed asset; such valuations revert
slowly, mostly through prices (Gallin), and the reversal drags on banks, builders and spending.
Equity investors in that country extrapolate the domestic boom. The country's market does worse
than its peers over the next twelve months. **b < 0.**

Filters (wide-11): F1 (b), a mispricing or time-varying premium on public quarterly data,
contested. F2 passes only with controls (own past 12- and 36-month relative returns, market
dummies; W55's growth dose in a shown cell).

## Data and dating

- **Price-to-income**: R(i, q) = HPI(i, q) / PDI(i, q) from the IHPD release used at d (nominal
  both, so the deflator cancels). Index levels are not comparable across countries; the gap to
  the country's own mean is.
- **Decision dates**: last day of each calendar quarter d.
- **Which release is known at d (as-known)**: release v (label quarter Q_v) is known at d if
  Q_v <= d - 2 **and** the xlsx's own `docProps/core.xml` modified date is on or before the last
  day of d (a reposted file counts from its repost date, which is later and so conservative).
  The latest such release is used; L(i, d) = its last quarter with both HPI and PDI. Releases
  dated after **2025-11-30** are never used (train cut).
- **Before the first known release** (hp1102, Q 2011Q2): hp1102 with L = d - 3 quarters (**not
  as-known**: carries revisions to 2011). The "as-known rows only" cell shows the gate without
  those rows. The dry run reports the first as-known d and the vintage lag d - L.
- **Returns, markets**: W53's (`hhcredit1`): French international country returns, USD, block 1,
  `Mkt`; the US from French's US factors; months up to **2025-10**. Markets: the 18 above
  (`hhcredit1.MARKETS` minus AT, HK, SG); the excess return is still taken against the mean of
  the other markets *in the gate set* (18).

## Rule (frozen)

- **Dose.** g(i, d) = 100 [ln R(i, L) - (1/40) sum_{q = L-39..L} ln R(i, q)], the log gap (in
  %) of price-to-income to its trailing ten-year mean, all 40 quarters from the release used at d
  (needs all 40). **D(i, d) = g(i, d) minus the mean of g(j, d) over markets with g at d.**
- **Outcome, controls, rows, statistic**: W53's exactly: e(i, m) = ln(1 + r(i, m)) minus the mean
  over the other gate markets (USD); y = sum of e over the twelve months after d; c12, c36 over
  the 12 and 36 months up to d; market dummies; rows d = **1985Q3 .. 2024Q3** with D and all
  months present; OLS of 100 y on D, c12, c36, market dummies; t of b with Driscoll-Kraay SEs by
  decision quarter, Bartlett, **6 lags** (`hhcredit1.fit`). b in % over twelve months per pp of
  D. **Predicted b < 0**; ranks on -t.

## Placebo nulls (both gating, gate-null.md rank rule)

- **Shifted (earlier only, 40 calendars):** D_k(i, d) = D(i, d - k), k = **13 .. 52 quarters**;
  rows with undefined shifted dose dropped for that placebo. Pass needs -t **among the 2 highest
  of 41**. Shown beside it: rho_k = corr(D(i, d), D(i, d - k)) on the kept rows (gate-null-5).
- **Surrogates (40, seed 5656):** each market's D replaced by an IAAFT surrogate over its own
  quarters (`hhcredit1.surrogates`); true rows and controls kept. Pass needs -t **among the 2
  highest of 41**.

## Gate (pass only if all hold)

1. b < 0. 2. t <= -2. 3. -t among the 2 highest of 41 in the shifted **and** the surrogate family.

**Kill-only** (gate-null step 7): the smallest p a rank shows is 1/41 = 0.024, far above the
family bar. A fail kills the idea; a pass only says "not dead yet".

**Replication R56, fixed now, run only if the gate passes** (earlier, non-overlapping years,
other data, a price-to-*rent* level): JST R6, annual, R53's design (`hhcredit1_r53`): P2R(i, s) =
-ln(housing_rent_yd(i, s)) (price-to-rent, log); g(i, s) = 100 [P2R(i, s) - mean of P2R(i,
s-9 .. s)] (trailing ten-year mean, all ten years needed); D = g minus the year's cross-country
mean; outcome the JST local equity excess (`jstgates1.excess(eq_tr, bill_rate)`) of year **s + 2**
minus the mean over the other JST countries with a value; controls the same relative excess of
s + 1 and of s - 1 .. s + 1; country dummies; DK by year, 2 lags; outcome years 1880 .. 1977
without jstgates1's disrupted country-years; 40 IAAFT surrogates per country (seed 5657). Pass: b
< 0, t <= -2, -t among the 2 highest of 41.

## Shown, not gating

- **With W55's growth dose as a control** (houseprice1's as-known BIS dose, rows where both
  exist): does the level say anything the growth does not? And with W53's household dose.
- One-sided HP gap instead of the trailing mean (lambda 400,000, Drehmann et al. 2011; each d
  filters only the data of the release used, so it is one-sided by construction).
- Real house price (RHPI) gap to its trailing ten-year mean, without income.
- As-known rows only; latest release (hp2504, 2025Q4 data; L = d - 2 for every d; not as-known).
- Without rows whose outcome overlaps 2008-2010 (d 2007Q1 .. 2010Q3); halves d 1985Q3 .. 2000Q4
  and 2001Q1 .. 2024Q3.
- Local-currency returns; USD excess over the US bill (not relative); no controls; no dummies.
- Fama-MacBeth (quarterly cross-sectional slope, NW 4 lags).
- Both nulls' width (SD, share past 2, 5/50/95%, extremes) and the true t's distance from each
  null's median in null SDs. On a pass only: drop each market and each calendar year.

## Mechanism count

Same mechanism as W55 (house-price overvaluation: an asset price, not a credit quantity); a level
instead of a growth rate is a second dose of it, as W53 was a second dose of W51's household
credit. **W56 adds a gate, not a mechanism.** Base on `main` 7257598 (after #259): **119 / 29 /
52**, four kill-only passes (W32, W36, W45, W53). If #261 (W55) merges first: 120 / 29 / 53, then
**120 / 29 / 54** after W56 (55 with R56). If this merges before #261, W56 carries the new
mechanism (120 / 29 / 53) and W55 is then counted under it. Re-based at merge.

## Power and my guess (written before any number)

The gap's cross-sectional SD is probably 10-20 pp, the dose is slow (acf1 about 0.97), and it
correlates with W55's growth dose (I guess +0.5 to +0.7) and so shares its weak, post-2000
negative lean. Two forces pull opposite ways: a level gap mean-reverts more reliably than growth
(Gallin), but its peak sits later in the boom than the growth peak, so it can still be high
while equity has already fallen. **Guess: b negative, t between -2.0 and +0.5, middle ranks;
pass 7%.** If it passes, I expect the W55-control cell to keep most of it only if the level
carries its own information.

## On the outcome

Pass: drop-one cells, then R56. Fail: dead; one `screen` row in `research/tries.md` and
`robustness` rows for the shown cells; R56 not run.
