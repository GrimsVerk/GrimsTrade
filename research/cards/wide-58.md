# wide-58 card: two non-price state variables, screened on data and look-ahead before any number; gates W95 `vault-flow` (does the world official sector's past year of gold buying, in ounces, forecast gold's next-month return?) and W96 `wage-cover` (does the share of consumption paid by wages, a labour-share / operating-leverage premium state, forecast the US market's next-month excess return?)

Lane `wide-58` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (19:03-19:09 UTC; pushed 7be0204 at 19:09:29 UTC, the first commit of branch
`wide-58`), **before
any dose-outcome number was read or computed** and before any dose value of either gate was
printed. Gate ids **W95** and **W96** (held by the lead for this lane).

What had been read before this card (coverage only):

- **publisher B International Liquidity (IL)**, SDMX 2.1 at publisher B's SDMX endpoint (keyless;
  its API host's robots.txt answers 502 and its data host's robots.txt 404, so no rule is
  published; one query per series, no crawl). Dataflow `publisher B.STA:IL(13.0.1)`, indicator
  `RGV_REVS` "Gold reserves (volume)", unit `FTO` (fine troy ounces), frequency M, country
  `G001` (World) and `GX010` (Advanced, Emerging and Developing Economies): 845 observations
  each, yearly 1950-1956 (December), monthly 1957-01 .. 2026-10, no missing value, scale 10^6.
  **Disclosure**: the first CSV line printed while checking the header showed the 1950-12 world
  level of `GX010` (one number, 26 years before the first gate row; no change, no outcome).
- **P8 graph CSVs** (P8's robots.txt: all agents allowed except graph images
  and search pages; crawl delay 1 s kept): `BEA A576RC` (wage and salary disbursements, monthly
  SAAR) and `BEA DPCERC monthly` (personal consumption expenditures, monthly SAAR), both 1959-01 .. 2026-10,
  814 months; `PRS85006173` (BLS nonfarm business labour share, quarterly index) 1947Q1 ..
  2026Q3. Only dates and row counts were printed.
- **Cached, no download**: datahub monthly gold (`datahub-gold/2026-11-18/monthly.csv`, W90's
  outcome; a file-head check printed the 1833-01 price, nothing near the gate years), French
  factors monthly and daily (`french/2026-11-12`), Yahoo daily GLD (cached 2026-11-12; **no new
  request to any Yahoo host**).

Downloads (all under `<cache>/wide-58/`, not committed): publisher B the world file 1.1 MB,
the country file 1.1 MB, IL structure file 3.4 MB (plus a 0.5 MB dataflow list, not
kept); P8 three CSVs, 35 KB. **Total 5.6 MB.**

## Brief and spent directions

A NON-PRICE state variable with a plausible premium reading. Spent and not redone: methods from
other sciences on the book's own prices (wide-57), positioning reports (wide-54), foreign-holdings
flows (wide-56), and every row of `ideas.md` / `gate-null.md`. The brief names wide-56's M4
`vault-flow` as the candidate if a keyless official-reserves history of enough length exists: it
does (publisher B gold, monthly from 1957), so W95 gates it. W96 is a new field.

## Screen (data and look-ahead first; no outcome number)

| # | Candidate | Data (keyless, robots, length) | Look-ahead risk | Decision |
|---|---|---|---|---|
| S1 | `vault-flow` (wide-56 M4; silo engineering, Janssen's saturating floor pressure): the official sector's 12-month change in gold held, in ounces | publisher B gold `RGV_REVS` World, monthly 1957-01 .. 2026-10, keyless | today's revised series (IL vintages only from 2026-01); publisher B publishes about two months after the month, late reporters later; reveals (China 2009-04, 2015-07) sit in the month they were reported `[memory]` | **gated as W95**, newest month three full months old |
| S2 | `wage-cover` (plant physiology: the source-sink ratio, the share of growth paid by current photosynthesis rather than stored reserves): wage and salary disbursements over PCE, ln, minus its own trailing ten-year mean | P8 `BEA A576RC`, `BEA DPCERC monthly`, monthly 1959-01 .. 2026-10, keyless | revised NIPA (P8 vintages exist from the 1990s `[memory]`: a follow-up, not this gate); personal income and outlays published about four weeks after the month | **gated as W96**, newest month two full months old at entry |
| S3 | wide-48's C2 `goodwin-cycle` (Lotka-Volterra phase of labour share and employment) | P8 labour share quarterly (now reachable) | same as S2, quarterly | not gated: the same labour-share state as S2 in a phase form with more choices; S2 is the direct premium reading. The quarterly labour share is W96's shown cell 4 |
| S4 | wide-20's P12 `strike-idleness` (BLS major work stoppages) | the BLS server refuses scripts (data-wide-1) | low | parked: data (not retried) |
| S5 | wide-56's M5 `insider-tell` (SEC Form 4 data sets) | SEC asks for a contact e-mail in the User-Agent, which the lane rules forbid | low | excluded by the rules |
| S6 | publisher B reserves excluding gold (official FX accumulation) to TLT | publisher B gold `RXF11_REVS` | as S1 | killed in other words: W23 `custody-selling` (official demand for Treasuries) and wide-56's foreign-holdings brief |

S1 and S2 are both non-price: ounces of metal held by monetary authorities, and a ratio of two
income-account flows. Neither is a transform of the outcome's price (wide-11's F2): S1 counts
metal, not its value; S2's numerator and denominator are both dollar flows of the same month.

## Mechanisms

- **W95 `vault-flow`.** Central banks buy and sell gold slowly, for reserve-policy reasons, with
  little regard to price, and in programmes that last years (sales under the 1999-2014 Central
  Bank Gold Agreements, purchases by emerging-market banks since 2010) `[memory]`. The holdings
  are reported with a lag. A known past year of net official buying is then a forecast of a
  hidden coming year of buying, a persistent, price-insensitive demand that the market absorbs
  at a premium over time (the flow-pressure reading of W23 and W89, here on gold). **Claim: the
  larger the official sector's net gold purchases over the past year (as known), the higher
  gold's return over the next month (b > 0).** F2 with controls: some central banks buy dips or
  sell into rallies, so gold's own past return and volatility are controls.
- **W96 `wage-cover`.** When wages take a large share of what households spend, profits are
  squeezed and firms carry more operating leverage from wage bills that do not move with output
  (Danthine and Donaldson 2002, Favilukis and Lin 2016 `[memory]`); equity is then riskier and
  priced for a higher premium. Santos and Veronesi (2006) found that the share of consumption
  financed by labour income forecasts stock returns with a positive sign at long horizons
  `[memory]`. **Claim: the higher the share of consumption paid by wages (relative to its own
  past ten years), the higher the US market's excess return in the month after it is known
  (b > 0).** F2 with controls: the share rises in recessions as profits fall faster than
  wages, when past returns are low and volatility high; c12, c1 and rv are controls.

## W95 `vault-flow` (frozen)

- **Holdings.** H(j) = publisher B gold `RGV_REVS`, country `G001` (World), unit FTO, month j (monthly
  from 1957-01).
- **Dose.** D(m) = ln(H(m-3) / H(m-15)): the 12-month log change ending three months before the
  decision. Defined from 1958-04.
- **Rows.** Month ends m from **1975-01** to **2025-08** (W90's rows: the outcome's last month
  2025-10; the free gold market and US private ownership from 1975).
- **Outcome.** y(m) = ln(G(m+2) / G(m+1)), G the datahub monthly gold figure (W90's outcome,
  a month average; both months after the decision).
- **Controls** (W90's). c1 = ln(G(m) / G(m-1)); c12 = ln(G(m) / G(m-12)); v12 = ln SD of the
  twelve monthly log changes of G up to m; constant. **NW t, 2 lags** (adjacent averaged
  outcomes overlap).
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m (D(1975-01 - 103) = D(1966-06) exists). (2) 40 surrogates
  (`gatenull2.surrogate_doses`, **seed 5695**) of D on its full monthly series 1958-04 ..
  2025-08, IAAFT if |end - start| / SD > 1, else phase (the end-gap rule); **gating if the dry
  run's lag-1 acf of D >= 0.8**; the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 earlier-dose calendars (most positive =
  1); rank <= 2 of 41 surrogates when gating. Kill-only against the family bar (smallest rank p
  1/41). A single-series gate: #284's S-null kill does not apply.
- **Dry run** (printed and pushed before the real run): rows, D's coverage, SD, acf1, end gap,
  family, rho_k for every k, corr(D, c12), corr(D, v12), the regime line
  (`gatenull6.dry_run_line`, predicted sign +1) at the **mid-sample cut 2000-01-01** and at the
  #272 cut 2009-01-01 (shown), and the smoothing screen (`smoothscreen1`, kind `yield`) on D.
- **Shown cells (not gating).** 1. Horizon 3 months, ln(G(m+4) / G(m+1)), NW 4. 2. No
  controls. 3. `GX010` (countries only, without international organisations) as H. 4. The
  3-month change ln(H(m-3) / H(m-6)) as the dose. 5. Rows 1975-1999 / 2000-2025. 6. GLD:
  month-end decisions 2005-12 .. 2025-09, outcome the GLD log return from the first bar >=
  m_end + 1 day to the first bar >= m_end + 29 days (cached Yahoo), controls from GLD month-end
  closes, NW 1 (W90's cell 7). 7. One month less delay: ln(H(m-2) / H(m-14)).
- **No replication is fixed**: no independent sample exists (gold had a fixed official price
  before 1968-1971; another currency's gold price is the same market). A pass would stand as
  "kill-only pass, unreplicated".

## W96 `wage-cover` (frozen)

- **Share.** s(j) = BEA A576RC(j) / PCE(j), month j (P8, today's vintage).
- **Dose.** D(m) = ln s(m-1) minus the mean of ln s(u) over u = m-120 .. m-1 (the trailing ten
  years, as known). With wide-28's timing (row m enters at the **end of month m+1**), the newest
  month used is two full months old at entry (release about four weeks after the month).
  Defined from 1969-01.
- **Rows.** m from **1977-08** (the first m whose every earlier-dose calendar, D(m - 103), is
  defined) to **2025-08** (outcome month m+2 <= 2025-10, French data read to 2025-10).
- **Outcome.** y(m) = Mkt-RF (%) of month m+2 (h = 1).
- **Controls** (wide-28's): c12 = sum of Mkt-RF over months m-10 .. m+1; c1 = Mkt-RF of month
  m+1; rv = ln of the summed squared daily Mkt-RF over months m-1 .. m+1; constant. **NW t, 2
  lags.**
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`, **seed 5696**) of D on its full
  monthly series 1969-01 .. 2025-08, family by the end-gap rule; **gating if the dry run's lag-1
  acf of D >= 0.8**; the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 earlier-dose calendars (most positive =
  1); rank <= 2 of 41 surrogates when gating. Kill-only against the family bar.
- **Dry run** (printed and pushed before the real run): as W95, with corr(D, c12), corr(D, rv),
  the regime line at the **mid-sample cut 2001-08-01** and at the #272 cut 2009-01-01 (shown),
  and the smoothing screen on D.
- **Shown cells (not gating).** 1. Horizon 12 months (Mkt-RF of m+2 .. m+13; NW 12; Santos and
  Veronesi's long horizon). 2. The level ln s(m-1) as the dose (no detrending). 3. No controls.
  4. BLS nonfarm business labour share (`PRS85006173`, quarterly): ln of the latest quarter q
  whose end is at least three months before the end of m+1, minus the mean of ln over the 40
  quarters ending q. 5. Rows 1977-08 .. 2001-07 / 2001-08 .. 2025-08. 6. Without rows 2008-09
  .. 2009-06. 7. Trailing 60-month mean instead of 120. 8. The 12-month change ln s(m-1) -
  ln s(m-13) as the dose.
- **No replication is fixed** (no cached labour-share panel for other markets). A pass would
  stand as "kill-only pass, unreplicated" until a replication lane (e.g. publisher A unit labour cost
  shares with JST or French country returns) runs.

## Tries

Each gate is one row in `research/tries.md` (kind `note`, as wide-55 to
wide-57), plus a pick note. Shown cells are reported in the gate row and the results file, not as
separate tries.

## Guesses (before any number)

- W95: D's acf1 above 0.95 (a 12-month change of a slow stock), gating surrogates; D negative
  through the 1990s-2000s (official sales, gold's bear market) and positive after 2010 (buying,
  gold's rise), so the regime line probably flags the easy side at the 2009 cut; t between -1 and
  +1.8; P(pass) 4%.
- W96: D's acf1 about 0.98; corr(D, c12) negative (the share rises after falls); t between -1 and
  +1.5; P(pass) 4%.

## Counting (proposal; the lead decides)

- **W95: proposed under W23's mechanism** (`custody-selling`: official reserve managers' slow,
  price-insensitive demand for a reserve asset as persistent flow pressure; W89's foreign flow was
  counted there too). Reviewer option: new (a physical commodity bought from the market, not a
  US security held in custody).
- **W96: proposed new** (a labour-share / operating-leverage premium: no gate read the wage share
  of income or consumption; wide-48's C2 was scored, never gated). Reviewer option: W38's
  mechanism (`consumption-cycle`, the consumption-based premium state).
- Count carried in (`gate-null.md` on `main` at launch, recounted): **133 mechanisms, 29 tested by
  a strategy, none passed; 92 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed
  by its replication; bar 0.10 / 133 = 0.00075.** As proposed: +1 mechanism (W96) and +2 gates:
  134 mechanisms, 94 gates, bar 0.10 / 134 = 0.00075.
- Do not redo after the fact: no other windows, horizons, doses, scalings, delays, aggregates or
  detrending lengths once a gate number is seen; shown cells are shown, not gates.
