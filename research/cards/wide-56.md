# wide-56 card: fourteen mechanisms on the live book's assets from fields and doses no wide lane used (no positioning reports), scored before any number; one gate, W89 `foreign-tide` (do foreigners' net purchases of US stocks, as published by the Treasury's TIC system, forecast the US market's return?); W92 not used

Lane `wide-56` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (14:40-14:48 UTC; pushed f7e3e93 at 14:48:53 UTC in
the first commit of branch `wide-56`), **before any price, return, flow, auction or dose-outcome
number was read or computed**. What had been read: coverage only. (1) The Treasury's TIC file
`s1_globl.txt` (U.S. transactions with foreigners in long-term securities, by type and country;
downloaded 2026-12-07 14:45 UTC from `ticdata.treasury.gov`, which serves no robots.txt (404);
3.2 MB): its header (columns [1]..[12], gross purchases by foreigners from US residents and gross
sales by foreigners to US residents of Treasury bonds and notes, agency bonds, US corporate bonds,
US corporate stocks, foreign bonds, foreign stocks; millions of dollars), its 97 country codes,
and that code 99996 "Grand Total" has 553 months, 1977-01 .. 2023-01 (the file stops at the
Treasury's February 2023 series break). No amount was printed. (2) The fiscaldata
`auctions_query` endpoint (robots.txt of `fiscaldata.treasury.gov` allows all): for `Bond`
auctions, 455 rows 1979-11-01 .. 2026-10-21, term labels and counts, and that the bid-to-cover
field is filled from 2000-02-10 (359 rows). No ratio was printed. Gate ids **W89** and **W92**
(reserved by the lead for this lane); **W92 is not used** (below).

## Fields and the brief's angle

Fields of wide-1 .. wide-48 are listed on `cards/wide-49.md`; wide-49 .. wide-53 on
`cards/wide-54.md`; wide-54 added vascular surgery, ichthyology, urban economics, oncology, sleep
science, hematology, mycology, ophthalmology, seed science, speleology; wide-55 (parallel, card
on `origin/wide-55`, read at 14:45 UTC) rheology, semiconductor physics, metallurgy, gemmology,
chemical engineering, navigation, marketing science, haematology, ergonomics, petroleum
engineering, palaeontology, virology. **Doses wide-55 uses or scores are left alone here**: the
real 10-year yield on gold, the Fed's long-Treasury holdings, MSPD bill share and maturity, Swiss
refinery exports, Indian duties, COMEX stocks, real-time unemployment, BTC addresses, USGS mine
output, crypto failures and token listings.

**Fields picked here, none of them the source of a scored mechanism before** (searched
`research/*.md` and `research/cards/*.md` on `main` for each name): **irrigation engineering,
orthopaedics, obstetrics, silo engineering, signals intelligence, viticulture, radiology,
philology, pulmonology, pomology, cartography, mountaineering physiology, pyrotechnics,
philately**. Each gives a computational object (named per candidate).

**Doses picked here, none read by a gate or a card before** (same search): the Treasury's TIC
transactions by type (the TIC system appears only in `data-wide-1.md`'s source list; W23 used
the New York Fed's custody holdings, not TIC), Treasury auction bid-to-cover ratios, official
gold reserves, SEC insider-transaction data sets, FOMC dissents, the Fed's discount-window
credit, Z.1 equity allocation and money-fund assets, ETH burn, US Mint bullion-coin sales.
**No positioning report (COT, TFF) is used anywhere** (brief: wide-54 found those premia spent).

**Angle.** At least half the candidates must target the return of an asset the book holds (US
stocks, long Treasuries, gold, bitcoin, ether): all fourteen do (US stocks 8, TLT 2, gold 2,
BTC 1, ETH 1). Slow, as-known, keyless, long-history series are preferred: the gate's dose is
monthly from 1977.

## Fourteen mechanisms (claim, dose and source, dating, outcome)

`[memory]` marks a literature fact not checked today.

- **M1 `foreign-tide`** (irrigation engineering: a release upstream reaches the fields as a
  routed, persistent wave; object: Muskingum routing, outflow a lagged, smoothed copy of inflow).
  Foreign investors' net buying of US stocks is persistent month to month and pushes prices
  while it lasts (Froot, O'Connell and Seasholes 2001 on cross-border flows, sample to 1998;
  Bohn and Tesar 1996 on return chasing `[memory]`). The flow is published about six to seven
  weeks after the month, but next months' flow is not public in time: a known past flow
  forecasts a hidden coming flow. **Claim: the larger foreigners' net purchases of US corporate
  stocks as a share of their gross trading in them (TIC S, Grand Total), the higher the US
  market's excess return in the month after it is known, beyond the market's own past returns
  and variance (b > 0).** Outcome: French US Mkt-RF. **Gated as W89.**
- **M2 `auction-concession`** (orthopaedics: Wolff's law, bone remodels to carry the load put on
  it, after a lag; object: a strain-adaptive remodelling rate). A weak Treasury auction (low
  bid-to-cover at the 10- and 30-year auctions; fiscaldata, from 2000) leaves dealers with
  duration to carry; the concession is paid back as the inventory is placed (Lou, Yan and Zhang
  2013 `[memory]`). Claim: lower bid-to-cover, higher TLT return over the next four weeks.
- **M3 `foreign-duration`** (obstetrics: transfer across the placenta follows the gradient,
  Fick's law; object: a gradient-driven transfer rate). Foreigners' net purchases of Treasury
  bonds and notes (TIC S, columns [1] and [7]) as a persistent demand flow; claim: larger net
  buying, higher TLT return the month after it is known.
- **M4 `vault-flow`** (silo engineering: Janssen's effect, a silo's wall carries the load so the
  floor pressure saturates; object: Janssen's exponential pressure curve). Central banks' gold
  purchases (official reserves in tonnes, publisher B statistics, monthly from the 1950s) are slow,
  price-insensitive and reported with a lag; claim: the larger the past year's official buying,
  the higher gold's return over the next month.
- **M5 `insider-tell`** (signals intelligence: traffic analysis reads intent from message volume
  without reading content; object: a volume detector against a baseline). Aggregate open-market
  purchases less sales by corporate insiders (SEC Form 4 insider-transaction data sets, 2006-)
  forecast the market (Seyhun 1988, Lakonishok and Lee 2001 `[memory]`); claim: more net insider
  buying, higher US market return over the next month.
- **M6 `miner-stress`** (viticulture: a vine's yield falls once water stress passes a threshold;
  object: a crop water-stress index). Miners' revenue per unit of hash rate (blockchain.com,
  cached) against its past year as miner stress; stressed miners sell coins; claim: lower BTC
  return while stress is high.
- **M7 `holder-basis`** (radiology: a cumulative dose register with decay; object: an
  exponentially weighted dose sum). Bitcoin's market value over its realised value (Coin Metrics
  `CapMVRVCur`) as the holders' unrealised gain (Grinblatt and Han 2005's capital-gains overhang
  `[memory]`); claim: a larger overhang, higher BTC return (disposition-driven underreaction).
- **M8 `dissent-count`** (philology: stemmatics counts variant readings among copies to find
  where the tradition splits; object: a variant count). The number of dissents at the last FOMC
  meeting as policy disagreement; claim: more dissent, a higher uncertainty premium, higher US
  stock return over the next month.
- **M9 `reserve-gasp`** (pulmonology: spirometry, the share of capacity expelled in one second
  falls under obstruction; object: the FEV1/FVC ratio). Banks' discount-window credit (H.4.1,
  weekly) as funding stress; claim: high borrowing, a funding premium, higher US stock return
  over the next four weeks.
- **M10 `issue-bearing`** (pomology: alternate bearing, a heavy crop year exhausts the tree for
  the next; object: an alternate-bearing index). Net equity issuance of non-financial firms
  (Z.1) as supply; claim: heavy issuance, lower US stock return over the next year.
- **M11 `allocation-share`** (cartography: Tissot's indicatrix measures how much a projection
  inflates an area; object: a share distortion). Investors' aggregate allocation to equities
  (Z.1: equities over equities plus debt and cash held by the public); claim: a higher equity
  share, lower US stock return over the following quarters.
- **M12 `oxygen-reserve`** (mountaineering physiology: oxygen reserve against altitude; object:
  a reserve-depletion curve). Money-market fund assets over stock-market value as "cash on the
  sidelines"; claim: more cash, higher US stock return.
- **M13 `burn-rate`** (pyrotechnics: a composition's burn rate rises with pressure; object:
  Vieille's law, rate proportional to pressure to a power). ETH burned under EIP-1559 against
  issuance; claim: high net burn (deflation), higher ETH return.
- **M14 `coin-rush`** (philately: a rush on a new issue marks the top of a collecting craze;
  object: a sales-surge ratio). US Mint gold bullion-coin sales against their past year as a
  retail frenzy; claim: a surge, lower gold return over the next quarter.

## Score (wide-11's filters F1 and F2, wide-10's six points; before any number)

Points: cause 1, dose 2, post-sample 1 (8 train years after the source's sample), power 1
(>= 200 dosed events or >= 300 non-overlapping observations in the judging years), unseen 1,
not killed in other words 1; passing F2 only with controls costs 1. A mechanism already tested
in other words is filtered, whatever its score.

| # | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Filter / nearest tested mechanism |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---|
| M1 `foreign-tide` | pass (a): published 6-7 weeks after the month, the flow persists and the coming months' flow is not public | with controls (foreigners chase US returns, Bohn and Tesar) | 0 | 2 | 1 (Froot, O'Connell and Seasholes' sample ends 1998) | 1 (448 monthly rows 1985-12 .. 2023-03, non-overlapping one-month outcomes) | 1 (no gate or card read TIC) | 1 (W23 `custody-selling` read foreign official custody holdings against TLT, a different flow and asset; reviewer option: 0, W23's mechanism) | -1 | **5** | **gated as W89**; nearest W23 |
| M4 `vault-flow` | pass (a): reported with a lag, slow and persistent | with controls (some central banks buy dips) | 0 | 2 | 1 | 1 (monthly 1960s-) | 1 | 1 | -1 | 4 | **parked: data** (publisher B statistics moved to a new portal in 2025; keyless history not verified today) |
| M5 `insider-tell` | pass (a): insiders' information | with controls (insiders buy after falls) | 0 | 2 | 1 (Lakonishok and Lee's sample ends 1995) | 0 (2006-: about 230 non-overlapping months) | 1 | 1 (W46 `ipo-heat` is issuers' timing by issuance, not open-market trades; reviewer option 0) | -1 | 4 | **parked: data** (SEC quarterly data sets, roughly 1-2 GB, and SEC's access policy asks for a contact e-mail in the User-Agent, which the lane rules forbid) |
| M2 `auction-concession` | pass (b): an absorption premium | with controls (bid-to-cover follows yield level and volatility) | 0 | 2 | 1 (Lou, Yan and Zhang's sample ends 2008) | 0 (TLT from 2002: about 270 months) | 1 | **0**: the Grossman-Miller inventory premium on Treasuries is W9 `dealer-backlog` (dead), again W88 on the index (dead) | -1 | 3 | not gated: killed in other words |
| M3 `foreign-duration` | pass (a) | with controls | 0 | 2 | 1 | 0 (TLT from 2002) | 1 | **0**: W23 `custody-selling` (foreign demand for Treasuries to TLT, dead, wrong sign) | -1 | 3 | not gated; shown as W89's cell 7 on the stock outcome only |
| M9 `reserve-gasp` | pass (b): a funding-stress premium | with controls (borrowing rises in market falls) | 0 | 2 | 0 | 0 (primary credit from 2003; earlier window credit a different program) | 1 | **0**: W26 `failure-premium` and W39 `bank-capital-premium` (bank stress premia, dead) | -1 | 2 | not gated |
| M8 `dissent-count` | pass (b): an uncertainty premium | pass | 0 | 1 (counts 0-3) | 0 | 0 (8 meetings a year) | 1 | **0**: W66 / W70 / W74 (uncertainty premia, dead) | 0 | 2 | not gated |
| M10 `issue-bearing` | pass (b) | with controls (issuers wait for rallies) | 0 | 2 | 0 (Baker-Wurgler, published) | 0 (quarterly) | 1 | **0**: W46 `ipo-heat` (issuers' timing, dead) | -1 | 2 | not gated |
| M11 `allocation-share` | pass (b): a supply premium | **fail**: the share is mostly a transform of the stock market's own price level | - | - | - | - | - | - | - | filtered | valuation lines |
| M6 `miner-stress` | pass (a) | **fail**: miners' revenue per hash is coin price times issuance over hash rate, a transform of BTC's price | - | - | - | - | - | - | - | filtered | info-1's `hash_growth` |
| M7 `holder-basis` | pass (b) | **fail**: realised value is a weighted average of past prices, so the ratio is a transform of BTC's price path | - | - | - | - | - | - | - | filtered | rl-2's `mvrv` input |
| M12 `oxygen-reserve` | **fail**: a public count read as contrarian sentiment ("cash on the sidelines" is not a flow: every buyer's cash goes to a seller) | with controls | - | - | - | - | - | - | - | filtered | wide-20's ground |
| M13 `burn-rate` | **fail**: a public on-chain count read as news | with controls (burn follows activity, which follows price) | - | - | - | - | - | - | - | filtered | wide-53 N6's ground |
| M14 `coin-rush` | **fail**: a public sales count read as a contrarian signal | with controls | - | - | - | - | - | - | - | filtered | wide-20's ground |

Tie rule (wide-10): fewest data fetches, then the higher prior. **Picked: M1 as W89 (score 5,
one fetch already made for coverage, prior 3%).** **W92 is not used**: the two candidates at 4
(M4, M5) are parked on data the lane cannot get cleanly within its rules and budget, and every
other candidate is killed in other words or filtered. Six of fourteen fail F1 or F2; five more
score 2-3.

## Data

- **TIC S, `s1_globl.txt`** (Treasury, US public domain; downloaded 2026-12-07 14:45 UTC to
  `<cache>/treasury/tic-wide-56/s1_globl.txt`, 3.2 MB; not committed). Code 99996 (Grand
  Total), months 1977-01 .. 2023-01. Column [4] gross purchases of US corporate stocks by
  foreigners, [10] gross sales of US corporate stocks by foreigners; [1] / [7] Treasury bonds and
  notes; [6] / [12] foreign stocks. **Vintage caveat**: the file carries today's revised
  amounts, not the first releases (no keyless vintage archive); the three-month delay below is
  about twice the release lag, and revisions of monthly transactions are small `[memory]`, but
  the dose is not strictly as first known.
- **US market**: Kenneth French's factors, monthly and daily (`french/2026-11-12/`, cached),
  Mkt-RF in percent, read to 2025-10. **Prices**: EFA from the Yahoo daily files cached
  2026-11-12 (R89 only). **No new request to any Yahoo host** (lead's rule of 2026-12-07).
- Code: `research/lib/wide56.py`, built on wide-28's monthly design (`wide28.build`, `fit`:
  Driscoll-Kraay / NW t through `gatepower.dk_fit`).

## W89 `foreign-tide` (frozen)

- **Flow month j**: N_j = [4] - [10] (foreigners' net purchases of US corporate stocks), G_j =
  [4] + [10], code 99996.
- **Dose.** D(m) = (N_{m-4} + N_{m-3} + N_{m-2}) / (G_{m-4} + G_{m-3} + G_{m-2}): the three flow
  months ending two months before m. With wide-28's timing (row m enters at the **end of month
  m+1**), the newest flow month used is three full months old at entry (release lag 6-7 weeks;
  the extra margin covers the older Treasury Bulletin schedule).
- **Rows.** m from **1985-12** (the first m whose every earlier-dose calendar, D(m - 103), is
  defined; D starts 1977-05) to **2023-03** (D's last month, flow month 2023-01).
- **Outcome.** y(m) = Mkt-RF (%) of month m+2 (h = 1).
- **Controls** (wide-28's): c12 = sum of Mkt-RF over months m-10 .. m+1; c1 = Mkt-RF of month
  m+1; rv = ln of the summed squared daily Mkt-RF over months m-1 .. m+1; constant. **NW t, 2
  lags** (the dose is a three-month sum).
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`, **seed 5689**) of D on its full
  monthly series 1977-05 .. 2023-03, IAAFT if |end - start| / SD > 1, else phase; **gating if
  the dry run's lag-1 acf of D >= 0.8**; the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 earlier-dose calendars (most positive
  = 1); rank <= 2 of 41 surrogates when gating. Smallest rank p 1/41: kill-only against the
  family bar. A single-series gate: #284's S-null kill and the panel MDE line do not apply.
- **Dry run** (printed and pushed before the real run): rows, D's coverage, SD, acf1, end gap,
  family, rho_k for every k, corr(D, c12), corr(D, rv) on the gate rows, the share of gate rows
  with D > 0, the regime line (`gatenull6.dry_run_line`, predicted sign +1) at the **mid-sample
  cut 2005-01-01** (the #272 cut 2009-01-01 shown beside it), and the smoothing screen
  (`smoothscreen1`, kind `yield`) on the monthly D series.
- **Shown cells (not gating).** 1. Horizon 3 months (Mkt-RF of m+2 .. m+4; NW 3). 2. One-month
  dose N_{m-2} / G_{m-2}. 3. No controls. 4. One month less delay: D from flow months m-3 .. m-1
  (the modern release lag; rows where defined). 5. Rows 1985-12 .. 2004-07 / 2004-08 .. 2023-03.
  6. Without rows 2008-09 .. 2009-06. 7. M3 (killed in other words; descriptive): foreigners'
  net purchases of Treasury bonds and notes ([1] - [7]) over gross, same timing, same stock
  outcome (no predicted sign). 8. N scaled by the mean of G over the 12 flow months ending m-2
  instead of the same three months' G. 9. All rows where D is defined (from 1977-05 + the
  controls' 12 months). 10. Total Europe (19992) alone as the flow.
- **R89 (kill-only replication, only if W89 passes; fixed now).** The same mechanism on another
  market: US residents' net purchases of foreign stocks, F_j = [12] - [6] (foreigners' sales to
  minus purchases from US residents), over [6] + [12], same three-month sum and timing; outcome
  the EFA log return of month m+2 (month-end adjusted closes, cached Yahoo, as percent); controls
  c12, c1, rv built from EFA's daily log returns the same way; NW 2; rows from 2003-08 to
  2023-03; rank among the 40 shifted calendars and 40 IAAFT surrogates (seed 5689); pass b > 0,
  t >= 2, both ranks <= 2. W89 stands only if R89 also passes. Partly the same years and a
  correlated market: it can kill, not confirm.

## Guesses (before any number)

- D's lag-1 acf about 0.6-0.7 (a three-month sum of a noisy monthly flow), so possibly no
  gating surrogates; corr(D, c12) positive (return chasing); D > 0 in most rows since 2000.
- W89: t between -1 and +1.5; P(pass) 3%.

## Counting

- **Proposed: new** (cross-border portfolio flow pressure on the US stock market; no gate read
  a foreign or cross-border flow into stocks). Reviewer option: W23's mechanism (foreign demand
  for one US asset class as a persistent flow), as the lead counted the TFF gates under W22.
  The lead decides.
- Count carried in (brief, counts on `main` at launch): **131 mechanisms, 29 tested by a
  strategy, none passed; 87 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed
  by its replication; bar 0.10 / 131 = 0.00076.** This lane adds one gate: counted new, +1
  mechanism and +1 gate (bar 0.10 / 132 = 0.00076); under W23's, +1 gate only. Other lanes'
  gates of this window (W88 under W9's, wide-55's W90 / W91) are added by the lead.
- Do not redo after the fact: no other windows, horizons, doses, scalings, countries,
  delays or thresholds once the gate number is seen; shown cells are shown, not gates.
