# wide-61 card: the real economy's physical side, screened on data and look-ahead before any number; gates W101 `invest-rate` (does the business fixed-investment rate as known, against its own past ten years, forecast the US market's next-month excess return? Cochrane's production-based reading) and W102 `public-capital` (does the government investment rate, Belo and Yu's public-capital state, forecast it?)

Lane `wide-61` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (20:25-20:39 UTC; pushed bddd119 at 20:38:56 UTC, the first commit of branch `wide-61`), **before
any dose-outcome number was read or computed and before any dose value of either gate was
printed**. Gate ids **W101** and **W102** (held by the lead for this lane). The sibling lane
wide-60 works the financial-plumbing pool; this lane stays on physical activity.

What had been read before this card (coverage only; dates and counts, no values):

- **Philadelphia Fed real-time data set** (`www.philadelphiafed.org/robots.txt` read 2026-12-07:
  disallows `/api/`, error pages and search only; generic User-Agent): real business fixed
  investment `rinvbfQvQd.xlsx` and real output `routputQvQd.xlsx`, 245 quarterly vintages
  1965Q4 .. 2026Q4 each, none empty, no internal gaps; histories start 1947Q1 except vintages
  1992Q1-Q4 and 2000Q1 (1959Q1), 1996Q1 .. 1997Q1 (1959Q3) and 1999Q4 (investment 1987Q1, output
  1959Q1). Each vintage's last observation is the quarter before its label (two quarters in
  vintage 2025Q4, the shutdown; investment in vintage 1965Q4 ends 1965Q2, output 1965Q3).
  Printed: vintage labels, first and last observed quarters, counts. No value.
- **P8 graph CSVs** (P8's robots.txt read 2026-12-07: all agents allowed except
  graph images and search pages; crawl delay 1 s kept): gross government investment
  `BEA A782RC quarterly`, private nonresidential fixed investment `BEA A008RC quarterly`, nominal `BEA A191RC quarterly`, real `BEA A191RX quarterly`
  (1947Q1 .. 2026Q3, 319 quarters each, none missing); government net stock `BEA government net capital stock annual` and
  private nonresidential net stock `BEA private nonresidential net capital stock annual` (annual 1925 .. 2024, 100 years); real
  business fixed investment `BEA A008RX quarterly` (2007Q1 .. 2026Q3 only; not used). First and last dates
  only.
- **Cached, no download**: French factors monthly and daily (`snaps.FRENCH_PIN`, as wide-59).
  No Yahoo file is used; **no request to any Yahoo host**.

Downloads (under `<cache>/wide-61/`, not committed, by `research/lib/wide61_fetch.py`): two RTDSM
files 487 KB; seven P8 CSVs 30 KB. **Total 0.5 MB.**

## Brief and spent directions

A state variable from the real economy's physical side (output, capacity, inventories, vehicles,
freight, resources, business formation, disasters) with a risk-premium reading. Grepped
`gate-null.md`, `ideas.md`, `SUMMARY.md` and the wide-59 record on 2026-12-07 for electricity,
capacity utilisation, G.17 CAPUTL.B50001.S, inventory, Census total business inventories-to-sales ratio (P8 copy), vehicle, BEA total light vehicle sales (P8 copy), tonnage, rail, truck, business
formation, BFS, disaster, hurricane, billion-dollar, G.17 IP.B50001.S, industrial production, mining,
investment, q-theory, production-based, Cochrane, Lamont, Goyal, nonresidential, BEA A008RC quarterly, Belo,
public capital. Spent: electricity (W36 `grid-load-premium`, R36), capacity utilisation (W81),
inventory growth (W48 `inventory-build`, q-theory, Jones and Tuzel 2013), industrial production
(W80 variability, W83 variance), output gap (W36's mechanism, W59, W71), freight and trade volume
(parked under W36), vehicle miles (wide-31 S5), firm births (wide-28 P5, BFS back-filled), energy
(W72), housing (W55, W56, W97, W98), labour share (W96), weather (weather-1/2), demography
(wide-20), outbreaks and air disasters (W30, W31). **Fixed investment in plant and equipment
(the investment rate of Cochrane 1991, Goyal and Welch's `ik`) was never read; public investment
was scored 5 by wide-50 (P1 `public-capital`, "new, WIDER follow-up") and never gated.**

## Screen (data and look-ahead first; no outcome number)

| # | Candidate | Data (keyless, robots, length) | Look-ahead risk | Decision |
|---|---|---|---|---|
| S1 | `invest-rate`: real business fixed investment over real output, against its own past ten years (Cochrane 1991, production-based) | RTDSM quarterly vintages 1965Q4 on, every vintage from 1947Q1 or 1959; P8 BEA A008RC quarterly, BEA A191RC quarterly, private net stock today's | **as known** (vintages); advance GDP about a month after the quarter | **gated as W101** |
| S2 | `public-capital`: gross government investment over the government capital stock (Belo and Yu 2013) | P8 quarterly 1947 on, annual stock 1925 on; P8 vintages of the investment series only from 2012-13 (wide-50) | revised; government investment was first published apart from government consumption in the 1996 comprehensive revision `[memory]`, so before 1996 the series is a later construction | **gated as W102**, today's vintage, with the stock a year behind |
| S3 | inventory-to-sales ratio (P8 Census total business inventories-to-sales ratio 1992 on; real M&T ratio 1967 on) | short or 1967 on | revised | not gated: inventory q-theory, W48's dose class (inventory growth) |
| S4 | new orders over shipments of durables (Jones and Tuzel, RFS 2013) | P8 NAICS series from 1992 only | revised | not gated: short; W48's mechanism |
| S5 | light-vehicle sales (BEA total light vehicle sales (P8 copy) 1976 on) | keyless, 50 years | seasonal factors revised | not gated: a durable-spending cycle meter, W36's / W38's premium |
| S6 | rail carloads, truck tonnage | P8 from 2000 only | low | not gated: short; freight parked under W36 |
| S7 | non-energy mining output (IP metal mining; USGS annual minerals) | keyless | revised IP | not gated: an G.17 IP.B50001.S component with no premium reading of its own |
| S8 | business formation (Census BFS) | 2004 on | back-filled before 2018 (wide-28 P5) | not gated: short, look-ahead |
| S9 | natural-disaster damage (NOAA billion-dollar disasters 1980 on) | keyless while hosted; the database was retired in 2025 `[memory]` | **high**: events are selected by later, CPI-adjusted cost estimates (a threshold set ex post); dates known, costs not | not gated: look-ahead; rare-disaster channel W30 dead |

Both gated doses are non-price ratios of physical investment flows to output or to a capital
stock. Neither is a transform of the market's price (wide-11's F2); both are cyclical, so the
market's own past return and volatility are controls.

## Mechanisms

- **W101 `invest-rate`.** In production-based asset pricing, firms invest until the marginal
  q equals the cost of adjustment; a low cost of capital (a low expected return) raises q and
  investment, so a high investment rate marks a low equity premium and predicts low excess
  returns (Cochrane, JF 46, 1991: the investment-to-capital ratio forecasts the market
  negatively; Goyal and Welch, RFS 2008: `ik` among the few quarterly predictors with some
  out-of-sample bite; Lamont, JF 2000, investment plans `[memory]`). **Claim: the higher the
  business fixed-investment rate as known (log real investment over real output, against its own
  previous ten years), the lower the US market's excess return in the month after it is known
  (b < 0).** Cochrane's own level I/K (today's vintage) is a shown cell.
- **W102 `public-capital`.** Public capital is an input shared by all firms (Aschauer 1989); when
  government invests fast, private capital becomes more productive and more exposed to aggregate
  shocks, and Belo and Yu (JME 60, 2013 `[memory]`) find that a high government investment rate
  predicts high market excess returns (the opposite sign to private investment). **Claim: the
  higher the government investment rate (gross government investment over the government net
  stock of the year before), the higher the US market's excess return in the month after it is
  known (b > 0).** The level, as the paper; the detrended form is a shown cell.

## Common design (both gates; wide-28's monthly timing as W96, W98)

- Row m enters at the **end of month m+1**. **Outcome** y(m) = French Mkt-RF (%) of month m+2
  (h = 1). **Controls** (wide-28's): c12 = sum of Mkt-RF over m-10 .. m+1; c1 = Mkt-RF of m+1;
  rv = ln of the summed squared daily Mkt-RF over m-1 .. m+1; constant. **NW t, 2 lags.**
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`) of D on its full monthly series,
  IAAFT if |end - start| / SD > 1, else phase (the end-gap rule); **gating if the dry run's lag-1
  acf of D >= 0.8**; the other family shown.
- **Pass (all).** b with the predicted sign; NW t <= -2 (W101) or >= +2 (W102); rank of t <= 2 of
  41 earlier-dose calendars (most negative = 1 for W101, most positive = 1 for W102); rank <= 2 of
  41 surrogates when gating. Kill-only against the family bar (smallest rank p 1/41).
  Single-series gates: #284's S-null kill does not apply.
- **Dry run** (printed and pushed before the real run): rows, D's coverage, SD, acf1, end gap,
  family, rho_k for every k, corr(D, c12), corr(D, rv), the regime line (`gatenull6`, the
  predicted sign) at the mid-sample cut and at the #272 cut 2009-01-01 (shown), the smoothing
  screen.
- Machinery: `wide55.Gate` / `run_gate` / `dose_head` / `cell` and `wide28.build` / `fit`,
  unchanged.
- Data read to 2025-10 (French), no dose month after 2025-08 (train only).

## W101 `invest-rate` (frozen)

- **Vintage of row m.** The latest RTDSM quarterly vintage dated no later than the middle of
  month m+1 (vintage YYQn is taken as of the middle of the quarter's second month `[memory]`; the
  coverage agrees: vintage 2025Q4 lacks 2025Q3, which the shutdown delayed past mid-November).
- **Dose.** In that vintage, r(j) = ln(RINVBF(j) / ROUTPUT(j)); L = the last quarter observed in
  both, used only if L >= the vintage's quarter minus 2. D(m) = r(L) minus the mean of r over
  L-40 .. L-1 (the ten years before). All 41 quarters must be present in that vintage. Real time
  from row **1965-10** (vintage 1965Q4).
- **Rows.** m from **1974-05** (the first m whose D(m - 103) is defined) to **2025-08**. Seed
  **5701**. Mid-sample regime cut **2000-01-01**.
- **Shown cells (not gating).** 1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12. 2.
  Cochrane's level, today's vintage: ln(BEA A008RC quarterly(q) / BEA private nonresidential net capital stock annual(year(q) - 1)), q the latest
  quarter usable at m by W102's rule below. 3. Today's nominal ln(BEA A008RC quarterly / BEA A191RC quarterly) minus its previous
  40 quarters, q the latest quarter whose last month is <= m-1. 4. No controls. 5. Rows 1974-05
  .. 1999-12 / 2000-01 .. 2025-08. 6. Without rows 2008-09 .. 2009-06. 7. As-known four-quarter
  log growth of RINVBF (aggregate investment growth) as the dose. 8. The same dose from the
  newest vintage (2026Q4; today's real series), latest quarter whose last month is <= m-1.
- **No replication fixed** (no cached investment series for another market). A pass stands as
  "kill-only pass, unreplicated".

## W102 `public-capital` (frozen)

- **Rate.** s(q) = BEA A782RC quarterly(q) (SAAR) / BEA government net capital stock annual(year(q) - 1) (P8, today's vintage).
- **Usable at row m** if the last month of q is <= m-1 (advance GDP about a month after the
  quarter) and m >= October of year(q) (the fixed-asset stock of year Y appears around late
  September of Y+1 `[memory]`). D(m) = ln s(q*), q* the latest usable quarter (a step series that
  can stay up to three quarters stale). Defined from 1947-10.
- **Rows.** m from **1956-05** (the first m whose D(m - 103) is defined) to **2025-08**. Seed
  **5702**. Mid-sample regime cut **1991-01-01**.
- **Shown cells (not gating).** 1. Horizon 12 months, NW 12. 2. Detrended: ln s(q*) minus the mean
  of ln s over the 40 quarters before q*. 3. No controls. 4. Rows 1956-05 .. 2010-12 / 2011-01 ..
  2025-08 (after Belo and Yu's sample). 5. Rows 1996-01 .. 2025-08 (after government investment
  was first published as its own series `[memory]`). 6. Without rows 2008-09 .. 2009-06. 7. ln(gross
  government investment / GDP), q the latest quarter whose last month is <= m-1. 8. W101's rows
  1974-05 .. 2025-08.
- **No replication fixed.** A pass stands as "kill-only pass, unreplicated"; its post-2010 cell
  is the only out-of-paper sample.

## Tries

Each gate is one row in `research/tries.md` (kind `note`, as wide-55 to wide-59). Shown cells are
reported in the gate row and the results file, not as separate tries.

## Guesses (before any number)

- W101: acf1 about 0.97 (a quarterly step), end gap below 1 (detrended), so phase gating; t
  between -2 and +1; P(pass) 5% (the best-documented candidate, but in-sample papers end in the
  1990s-2000s).
- W102: acf1 about 0.99, end gap above 1 (the rate fell from the 1960s peak), so IAAFT gating;
  t between -1.5 and +1.5; P(pass) 3%.

## Counting (proposal; the lead decides)

- **W101: proposed under W48's mechanism** (q-theory: firms' investment reveals their cost of
  capital; W48 read inventory investment, Jones and Tuzel 2013). Reviewer options: new
  (production-based pricing of fixed investment) or W36's (the investment rate is the most
  cyclical part of output, so it may be the output-gap premium in another meter).
- **W102: proposed new** (public capital as a shared input raising private firms' aggregate risk
  exposure; the opposite sign to W48 / W101; wide-50 scored it "new"). Reviewer option: W48's.
- Count carried in (`gate-null.md` on `main` fb2c570 at launch, recounted): **134 mechanisms, 29
  tested by a strategy, none passed; 94 gates, five kill-only passes (W32, W36, W45, W53, W73),
  each killed by its replication; bar 0.10 / 134 = 0.00075.** Pending #387 (wide-59: W97 proposed
  new, W98 under W36's). As proposed here: +1 mechanism (W102), +2 gates.
- Do not redo after the fact: no other windows, horizons, doses, scalings, delays or vintages once
  a gate number is seen; shown cells are shown, not gates.
