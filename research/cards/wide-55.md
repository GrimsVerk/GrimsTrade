# wide-55 card: twelve mechanisms on the book's non-US-stock assets (long Treasuries, gold, bitcoin) from fields no wide lane used, scored before any number; gates W90 `hoard-cost` (does the as-known real 10-year yield forecast gold's return?) and W91 `duration-sink` (does the Fed's holding of long Treasuries forecast TLT's return?)

Lane `wide-55` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (14:20-14:40 UTC; pushed ce09b18 at 14:40:04 UTC, stamp fixed before any number), **before any
price, return, yield, dose or dose-outcome number of either gate was read or computed**. What
had been read: coverage only (file names, first and last dates, column and series names; no
value) of the cached datahub monthly gold file, the P8 `H.15 RIFLGFCY10_N.B` and P8 vintage `BLS CUSR0000SA0` cache
files, the Federal Reserve H.4.1 data file (series codes; the distribution code `Y10GT`,
"Maturing in over 10 years") and the Yahoo daily files (symbols); fiscaldata.treasury.gov's
robots.txt (allows all) and **one format probe of the MSPD table 1 endpoint, which printed the
first two rows (2001-01-31: bills and notes outstanding)**. Those two amounts are part of W91's
denominator; nothing about the Fed's holdings or TLT was seen. Gate ids **W90** and **W91**
(reserved by the lead for this lane). Lane wide-54 (same brief, US-stock angle) had no card on
`origin` at 14:36 UTC; its worktree had no card file either, so overlap was checked against
`main` only.

## Fields

Fields of wide-1 .. wide-48 are listed on `cards/wide-49.md`; wide-49 .. wide-53 on
`cards/wide-53.md` (plus hydraulics, nephrology, fisheries science, dendrochronology, fire science,
volcanology, toxicology, entomology, aerodynamics, electrochemistry in wide-53). Oncology
(wide-27) and mining engineering (wide-15) were checked and are taken.

**Fields picked here, none the source of a scored mechanism before** (searched
`research/wide-*.md`, `research/cards/wide-*.md` and `ideas.md` on `main`): **rheology,
semiconductor physics, metallurgy, gemmology, chemical engineering, navigation, marketing
science, haematology, ergonomics, petroleum engineering, palaeontology and virology**. Each is
paired with a computational object (Bingham yield-stress model, the depletion approximation,
assay mass balance, residence-time distribution, a Kalman filter with a sluggish gain, the Bass
diffusion model, a perishable-inventory renewal model, Rohmert's endurance curve, Arps decline
curves, Signor-Lipps range confidence intervals, an SIR fit). One candidate is carried from
wide-12 (D4 `debt-maturity-supply`, parked unseen at 4), scored the same way.

**Brief's angle.** Outcomes in the book's non-US-stock assets (TLT, GLD, BTC); slow, as-known,
keyless series with long history preferred. All twelve target the **return** of TLT, gold or BTC.

## Twelve mechanisms (claim, dose and source, dating, outcome)

`[memory]` marks a literature fact not checked today.

- **P1 `hoard-cost`** (rheology: a Bingham fluid does not flow until the applied stress exceeds
  its yield stress; object: the Bingham plastic model, flow rate proportional to the excess
  stress). Gold is an inert store: holding it gives up the real yield of the safe alternative.
  The real yield is the stress on the holder; while it is high, only holders who are paid for it
  keep the hoard, so gold must be priced to earn more afterwards (required-return parity; the
  Gibson's-paradox reading of Barsky and Summers 1988 and the level relation in Erb and Harvey
  2013 `[memory]`: gold's real price is low when real rates are high). **Claim: the higher the
  as-known real 10-year yield, the higher gold's return over the next month, beyond gold's own
  past returns and volatility (b > 0).** Dose: P8 `H.15 RIFLGFCY10_N.B` (unrevised market series) minus
  CPI inflation over 12 months from the P8 vintage `BLS CUSR0000SA0` vintage current the day before.
  Outcome: gold (datahub monthly; GLD and BTC shown). **Gated as W90.**
- **P2 `duration-sink`** (semiconductor physics: a reverse-biased junction sweeps carriers out
  of the depletion region, and the fewer free carriers, the higher the resistance; object: the
  depletion approximation). The Fed's holding of long Treasuries removes duration risk from
  private hands; in preferred-habitat models the term premium scales with the duration private
  investors must hold (Vayanos and Vila 2021; Greenwood and Vayanos 2014; Li and Wei 2013
  `[memory]`). **Claim: the larger the Fed's holding of Treasuries maturing in over 10 years as
  a share of the marketable debt held by the public, the lower TLT's return over the next four
  weeks, beyond its own past returns and variance (b < 0).** Dose: H.4.1 (weekly, Wednesday
  level, released Thursday) over MSPD table 1 (monthly, keyless). Outcome: TLT. **Gated as
  W91.**
- **P3 `refinery-flow`** (metallurgy: an assay mass balance follows the metal through the
  refinery; object: a mass balance). Swiss refinery exports of gold to Asia as a hidden demand
  flow that persists; outcome gold. Swiss customs data, new host, monthly from 2012.
- **P4 `duty-season`** (gemmology: a stone's value is set at cutting and retail mark-up). Indian
  import-duty changes and the wedding season as a demand flow for gold. Duty changes are
  announced in the budget; the season is a calendar.
- **P5 `warehouse-holdup`** (chemical engineering: holdup over throughput is the residence
  time; object: a residence-time distribution). COMEX registered gold over open interest as the
  convenience yield of deliverable metal; low stocks, a scarcity premium on gold. History not
  available keyless (CME publishes the current day only).
- **P6 `easing-drift`** (navigation: dead reckoning with a sluggish gain misses the turn;
  object: a Kalman filter whose gain is set too low). Real-time unemployment rises forecast
  bond excess returns because forecasters under-predict the Fed's easing (Cieslak 2018
  `[memory]`). Outcome TLT. A public series read as a forecast error.
- **P7 `adoption-saturation`** (marketing science: the Bass diffusion model; object: its
  imitation coefficient fitted on a rolling window). Slowing growth of BTC unique addresses
  (blockchain.com, cached) as a saturating adoption curve; lower BTC returns.
- **P8 `bill-share`** (haematology: red cells live 120 days and a blood bank turns its stock
  over; object: a perishable-inventory renewal model). The T-bill share of marketable debt
  (MSPD) as the supply of short safe assets: the more of the debt is bills, the less duration
  the public holds, the lower the term premium (Greenwood, Hanson and Stein 2015 `[memory]`):
  claim b < 0 on the bill share for TLT's return. Outcome TLT.
- **P9 `holder-fatigue`** (ergonomics: Rohmert's curve, endurance falls steeply with load;
  object: the endurance curve). The length and depth of TLT's current drawdown as holders'
  fatigue; capitulation, then higher returns.
- **P10 `depletion-floor`** (petroleum engineering: Arps decline curves; object: hyperbolic
  decline). Falling world gold mine output (USGS, annual, published each January) as a
  supply-scarcity signal for gold.
- **P11 `extinction-pulse`** (palaeontology: Signor-Lipps, extinctions look gradual because
  last appearances are smeared backward; object: range confidence intervals). Clustered failures
  of crypto exchanges and stablecoins as a pulse that BTC prices with delay.
- **P12 `token-contagion`** (virology: an SIR fit; object: the reproduction number of new
  infections). The number of new crypto tokens listed per week as the speculative contagion's
  reproduction number; high R, lower BTC returns.
- **D4 `debt-maturity-supply`** (carried from wide-12, parked unseen at 4): the maturity-weighted
  share of marketable debt (MSPD per-security detail) as the duration supply; higher, a higher
  TLT return (Greenwood and Vayanos 2014).

## Score (wide-11's filters F1 and F2, wide-10's six points; before any number)

Points: cause 1, dose 2, post-sample 1 (8 train years after the source's sample), power 1
(>= 200 dosed events or >= 300 non-overlapping observations in the judging years), unseen 1, not
killed in other words 1; F2 only with controls costs 1. A mechanism already tested in other words
is filtered, whatever its score.

| # | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Filter / nearest tested mechanism |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---|
| P1 `hoard-cost` | pass (b): an opportunity-cost premium for holding a zero-yield store | pass (no agent sets real yields after gold; gold's own past returns are controls anyway) | 0 | 2 | 1 (Erb and Harvey's sample ends 2012 `[memory]`) | 1 (608 monthly rows 1975-2025, 608 non-overlapping one-month windows) | 1 (no run has read a real yield against gold; wide-1 noted "the real rate for GLD" as spot carry, never carded) | 1 (macro-1's `real-rate` gated risk assets only, gold kept its trend slot; `ts-carry` used the yield over bills on TLT and stocks; reviewer option: `ts-carry`'s mechanism, the yield given up is gold's negative carry) | 0 | **6** | **new** (reviewer option `ts-carry`'s) |
| P2 `duration-sink` | pass (b): a term premium on the duration held privately | with controls (the Fed bought in bond-market stress and to lower yields: it reacts to TLT's own yields) | 0 | 2 | 1 (Li and Wei 2013, Greenwood and Vayanos 2014: samples end by 2012 `[memory]`) | 0 (about 1,000 weekly rows 2005-2025, about 250 non-overlapping four-week windows, few QE swings) | 1 (H.4.1 maturity buckets read by no run; macro-1's `liquidity` used total assets) | 1 (D4 parked unseen; `liquidity` is the quantity of money on risk assets) | -1 | **4** | **new**: first duration-supply gate (D4's mechanism through the Fed's side) |
| D4 `debt-maturity-supply` | pass (b) | with controls | 0 | 2 | 1 | 0 | 1 | 1 | -1 | 4 | carried; not gated: P2 is the same mechanism, with cached weekly data; gating both would spend one mechanism twice |
| P8 `bill-share` | pass (b) | with controls (bill issuance follows deficits and cash needs) | 0 | 2 | 1 | 0 | 1 | **0** (the same duration-supply mechanism as P2 / D4 through the short end) | -1 | 3 | not gated (under P2's mechanism) |
| P3 `refinery-flow` | pass (a): published three weeks after the month, the flow persists | with controls (Asian buying rises on dips) | 0 | 2 | 0 (no source) | 0 (monthly 2012-2025) | 1 | 1 | -1 | 3 | parked: new host, short history |
| P5 `warehouse-holdup` | pass (b): convenience yield | with controls (stocks are drawn when prices rise) | 0 | 2 | 0 | 0 | 1 | 1 | -1 | 3 | parked: no keyless history |
| P6 `easing-drift` | **fail**: a public series read as a forecast error (neither a hidden flow nor a premium) | pass | - | - | - | - | - | - | - | filtered | (Cieslak's own reading) |
| P7 `adoption-saturation` | **fail**: a public on-chain count read as news (wide-53 N6's ground) | with controls | - | - | - | - | - | - | - | filtered | info-1's `tx_growth` |
| P10 `depletion-floor` | **fail**: an annual public statistic read as news | with controls | - | - | - | - | - | - | - | filtered | - |
| P4 `duty-season` | **fail**: duties announced in the budget, the season a calendar | pass | - | - | - | - | - | - | - | filtered | W13 `festival-gold` |
| P12 `token-contagion` | **fail**: a public count read as a contrarian signal (wide-20's ground) | with controls | - | - | - | - | - | - | - | filtered | - |
| P9 `holder-fatigue` | pass (b) | **fail**: a transform of TLT's own price path | - | - | - | - | - | - | - | filtered | fast re-entry lines |
| P11 `extinction-pulse` | pass (a) | pass | 0 | 1 | 0 | 0 | 1 | **0** (W37 `hack-drift`: losses as a coin drift) | 0 | 2 | filtered in other words (W37) |

Tie rule (wide-10): fewest data fetches (cached first), then the higher prior. **Picked: P1 as W90
(score 6, cached, prior 4%), P2 as W91 (score 4, cached apart from one MSPD table of about 300
rows, prior 3%; D4 ties at 4 but needs the per-security MSPD pages).** Seven of the thirteen fail
F1 / F2 or repeat a tested mechanism.

## Data

- **Gold**: datahub `core/gold-prices` monthly file cached 2026-11-18 (`lib/long_gold.py`;
  monthly average of the London fixings, not a month-end price; used from 1975-01, when US
  holding became legal; months after 2025-10 not read).
- **H.15 RIFLGFCY10_N.B**: P8 cache `<P8>/api/latest/H.15 RIFLGFCY10_N.B/` (daily from 1962-01-02; a value is used from the
  day after its date). **BLS CUSR0000SA0**: P8 vintages `<P8>/api/vintages/BLS CUSR0000SA0.json` through
  `lib/macro.py` (`vintage_records`, the vintage current on the day before; observations older
  than the first vintage follow the protocol's 45-day rule).
- **H.4.1**: Federal Reserve DDP file cached 2026-11-19 (`fed-ddp/h41-2026-11-19/H41.zip`): the
  Wednesday level of U.S. Treasury securities held outright maturing in over 10 years
  (distribution `Y10GT`) and in total; released Thursday.
- **MSPD table 1** (fiscaldata.treasury.gov, keyless; robots allow all; one fetch of about 300
  monthly rows, 2001-01 .. 2025-10, saved under `<cache>/fiscaldata/wide-55/`): total marketable
  debt held by the public at each month end; used from 10 days after the month end (published
  on the fourth business day).
- **Prices**: Yahoo daily files cached 2026-11-12 (`yahoo-1d/2026-11-12/`), adjusted close of
  TLT, IEF, GLD, BTC-USD, read to 2025-10-31. **No new request to any Yahoo host** (lead's rule of
  2026-12-07); these cached files only.

## W90 `hoard-cost` (frozen)

- **Rows.** Month ends m from **1975-01** to **2025-08** (the outcome's last month 2025-10).
- **Dose.** R(m) = H.15 RIFLGFCY10_N.B at the last observation dated <= m_end - 1 day, minus pi(m) = 100 x
  (CPI of the vintage's latest month / CPI 12 months earlier - 1), vintage current on m_end - 1.
  Percent.
- **Outcome.** y(m) = ln(G(m+2) / G(m+1)), G the monthly gold figure (both months lie after the
  decision; a month average, so the outcome starts about half a month after m_end on average).
- **Controls.** c1 = ln(G(m) / G(m-1)); c12 = ln(G(m) / G(m-12)); v12 = ln SD of the twelve
  monthly log changes of G up to m; constant. **NW t, 2 lags** (adjacent outcomes share the
  averaging).
- **Placebos.** (1) Earlier-dose calendars R(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`, **seed 5590**) of R on its full
  monthly series 1966-06 .. 2025-08, IAAFT if |end - start| / SD > 1, else phase; **gating if
  the dry run's lag-1 acf of R >= 0.8**; the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 earlier-dose calendars (most positive =
  1); rank <= 2 of 41 surrogates when gating. Kill-only against the family bar.
- **Dry run** (printed and pushed before the real run): rows, R's SD, acf1, end gap, family,
  rho_k for every k, corr(R, c12), corr(R, v12), the regime line (`gatenull6.dry_run_line`,
  predicted sign +1) at the **mid-sample cut 2000-01-01** and at the #272 cut 2009-01-01, and the
  smoothing screen (`smoothscreen1`, kind `yield`) on the monthly R series.
- **Shown cells (not gating).** 1. Horizon 3 months, ln(G(m+4) / G(m+1)), NW 4. 2. No controls.
  3. H.15 RIFLGFCY10_N.B alone as the dose. 4. Inflation pi alone as the dose (predicted b < 0). 5. Rows
  1975-1999 / 2000-2025. 6. Without rows 1979-01 .. 1982-12 (the Volcker years). 7. GLD:
  month-end decisions 2005-12 .. 2025-09, outcome ln of GLD adjusted close from the first bar
  >= m_end + 1 day to the first bar >= m_end + 29 days, same controls from GLD's month-end
  closes, NW 1. 8. BTC-USD the same way, 2015-12 .. 2025-09 ("digital hoard", b > 0). 9. The
  12-month change of R as the dose.
- **R90 (kill-only, only if W90 passes; fixed now).** Weekly GLD design, Friday decisions
  2006-01 .. 2025-09, dose R as known on the Friday, outcome the GLD log return from the first bar
  >= F+3 to the first bar >= F+31, controls rv4, rv52, c4, c52 of GLD, NW 4; ranks among k =
  27..105 weeks (odd) and 40 IAAFT surrogates (seed 5590). Not independent of W90 (same dose,
  overlapping years): it can kill, not confirm. W90 stands only if R90 also passes.

## W91 `duration-sink` (frozen)

- **Rows.** H.4.1 Wednesdays W from the first Wednesday whose every earlier-dose calendar (105
  weeks back) has a dose, to **2025-09-24**.
- **Dose.** D(W) = (Treasuries held outright maturing in over 10 years, Wednesday level W) /
  (total marketable debt held by the public at the latest month end e with e + 10 days <= W).
- **Outcome.** y(W) = ln(TLT adjusted close at the first bar dated >= W+30 / at the first bar
  dated >= W+2) (entry on the Friday after the Thursday release); NaN if the exit bar is later
  than W+37.
- **Controls.** rv4 = ln of the sum of squared daily TLT log returns of the bars in (W-28, W];
  rv52 the same over (W-364, W]; c4 = ln(last close <= W / last close <= W-28); c52 the same
  over 364 days; constant. **NW t, 4 lags.**
- **Placebos.** Earlier-dose calendars D(W - k weeks), **k = 27, 29, ..., 105 (40, odd)**,
  controls at W; 40 surrogates of D on its full weekly series, **seed 5591**, family by the
  end-gap rule, gating if lag-1 acf >= 0.8, the other family shown.
- **Pass (all).** b < 0; NW t <= -2; rank of t <= 2 of 41 shifted (most negative = 1); rank <= 2
  of 41 surrogates when gating. Kill-only.
- **Dry run:** rows, D's SD, acf1, end gap, family, rho_k for every k, corr(D, c52), corr(D,
  rv4), the regime line (predicted sign -1) at the **mid-sample cut 2015-01-01** and at the #272
  cut 2009-01-01, and the smoothing screen (kind `yield`, D in percent) on the weekly D series.
- **Shown cells (not gating).** 1. Horizon 13 weeks (W+2 .. W+93; NW 12). 2. No controls. 3. The
  Fed's total Treasury holdings over marketable debt as the dose. 4. The 5-10-year bucket
  (`Y10`) as the dose. 5. Rows to 2014-12 / from 2015-01. 6. Without rows 2008-09 .. 2009-06.
  7. IEF in place of TLT. 8. The 52-week change of D as the dose.
- **No replication is fixed**: no independent cached sample (another central bank's long
  holdings) exists. A pass would stand as "kill-only pass, unreplicated" until a replication
  lane (e.g. the Bank of England's gilt holdings) runs.

## Guesses (before any number)

- W90: R's acf1 above 0.95 (surrogates gate, IAAFT); t between -2.0 and +1.5 (the 1980-2001
  gold bear came with high real yields, which favours b < 0); regime line likely flags the hard
  side; P(pass) 4%.
- W91: D rises from near 0 to a peak after 2020; acf1 near 1; t between -1.5 and +1.5; the
  regime line likely flags (D up, TLT returns down after 2015 favours b < 0, the easy side);
  P(pass) 3%.

## Counting

- W90 and W91 are new mechanisms by this card's call (lead decides): W90 the opportunity cost of
  a zero-yield store as a premium on gold (reviewer option: `ts-carry`'s, as wide-1 grouped
  "the real rate for GLD" with spot carry); W91 the duration-supply premium (D4's mechanism,
  never gated).
- Count carried in (launch brief; `main` 71b2d48): 131 mechanisms, 29 tested by a strategy, none
  passed; 87 gates, five kill-only passes; bar 0.10 / 131 = 0.00076. **After this lane, both
  counted new: 133 mechanisms, 89 gates, bar 0.10 / 133 = 0.00075**; W90 under `ts-carry`'s:
  132, bar 0.00076.
- Do not redo after the fact: no other windows, horizons, doses, maturities, deflators or
  sources once the gate numbers are seen; shown cells are shown, not gates.
