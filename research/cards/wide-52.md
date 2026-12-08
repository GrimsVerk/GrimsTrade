# wide-52 card: thirteen mechanisms on outcomes beyond US stocks (coins, gold, bonds, currencies) from fields no wide lane used, cross-pollinated with computational maths, scored before any price; gates W84 `leverage-load` (does the price of coin leverage forecast bitcoin's variance beyond its own past variance?) and W85 `crowding-load` (does speculators' one-sided crowding in gold futures forecast gold's variance?)

Lane `wide-52` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (09:50-10:00 UTC; pushed bb80cfb at 10:00:33 UTC; its first time stamp, "09:58-10:20", was a slip, fixed before any number), **before
any price, return, variance, dose or dose-outcome number was read or computed**. What had been
read: coverage only (first and last dates, file and column names, no value) of the cached files
named under "Data": the Yahoo daily files of GLD (2004-11-18 .. 2026-11-12) and BTC-USD
(2014-09-17 .. 2026-11-12), the Binance USD-M monthly funding files of BTCUSDT (2020-01 ..
2026-10, column names `calc_time`, `funding_interval_hours`, `last_funding_rate`), and the
header of the CFTC legacy futures-only file (columns `Noncommercial Positions-Long (All)`,
`-Short (All)`, `Open Interest (All)` and the trader-concentration columns exist). Gate ids
**W84** and **W85** (reserved by the lead; W81 is wide-50's, PR #341, W82 and W83 wide-51's,
PR #344, both open).

## Fields

Fields of wide-1 .. wide-48 are listed on `cards/wide-49.md`; wide-49 added physiology,
insurance mathematics, control engineering (macro), soil science, traffic flow, forestry,
evolutionary game theory on surveys, epidemiology of information, immunology, acoustics, optics /
astrometry and central-bank linguistics; wide-50 (#341, open) infrastructure engineering,
scheduling theory, coding theory, sedimentology, geomorphology, bibliometrics, ethology,
anaesthesiology, naval architecture, pharmacodynamics and the thermodynamics of computation;
wide-51 (#344, open) medical screening, numerical analysis, optimal transport, computational
geometry, glaciology, nuclear physics, tribology, archaeology, percolation theory, allometry,
fluid dynamics and computational topology.

**Fields picked here, none of them the source of a scored mechanism before** (searched
`research/wide-*.md`, `research/cards/wide-*.md` and `ideas.md` for each): structural
engineering (buckling), avalanche science (snow mechanics), geotechnical engineering
(liquefaction), electrical circuit theory, levee engineering (seepage), hydrogeology, fracture
mechanics (stress concentration), horology, endocrinology (set-point regulation), quantum
information (von Neumann entropy), apiculture, pedestrian crowd dynamics and the ornithology of
migration counts. Each is paired with a computational-maths object (an eigenvalue amplification
factor, a hazard / extreme-value estimate, a pore-pressure ratio, an error-correction model, a
CUSUM change point, a Kalman state, a Herfindahl index, a periodic kernel, a feedback gain, a
spectral entropy, a storage balance, a social-force flux, a count forecast).

**Brief's angle.** When to hold or reduce risk in the live trend book, on outcomes it holds or
could hold beyond US stock returns (coins, gold, bonds, currencies), with non-macro doses
(microstructure, institutional rhythms, cross-asset or information measures). After wide-51,
the record says the US macro-premium class is exhausted and the one variance gate (W83, macro
dose on US stock variance) failed only narrowly. So the two picks forecast the **quantity of
risk** of two assets the book holds (BTC, GLD), from **positioning and leverage doses**, not
macro states: the input a risk dial (own-vol sizing, the coin cap) would use.

## Thirteen mechanisms (claim, dose and source, dating, outcome)

`[memory]` marks a literature fact not checked today.

- **M1 `leverage-load`** (structural engineering: a column under an axial load P loses
  stiffness as P approaches the Euler critical load, so the same small disturbance gives a
  deflection amplified by 1 / (1 - P / P_cr); computational object: the smallest eigenvalue of
  the loaded stiffness matrix). Translated: perpetual-futures leverage is the load; the funding
  rate is its price (longs pay shorts when leveraged longs crowd); exchanges' liquidation
  engines close positions by contract once margin is used up, so a crowded book turns a small
  move into a cascade. **Claim: the higher the average funding rate of the BTC perpetual over
  the past four weeks, the higher bitcoin's realised variance over the next four weeks, beyond
  what its own past variance predicts (predicted b > 0).** Finance twins: crypto carry and
  crash risk (Schmeling, Schrimpf and Todorov 2023, "Crypto carry") `[memory]`; leverage cycles
  (Geanakoplos 2010) `[memory]`. Dose: Binance BTCUSDT funding (8-hourly, cached). Outcome: ln
  realised variance of daily BTC log returns. **Gated as W84.**
- **M2 `crowding-load`** (avalanche science: a slab loaded onto a weak layer releases when the
  load passes the layer's strength; avalanche danger is forecast from the accumulated load, not
  from recent slides; computational object: a hazard rate rising with load, the tail of an
  extreme-value fit). Translated: speculators' one-sided position in a futures market is the
  load; when it must be unwound (margin calls, stop-outs, redemptions) the same traders sell
  together (Brunnermeier, Nagel and Pedersen 2008, "Carry trades and currency crashes": crowded
  speculator positions predict crash risk) `[memory]`. **Claim: the larger the absolute net
  position of non-commercial traders in COMEX gold futures as a share of open interest, the
  higher gold's (GLD's) realised variance over the next four weeks, beyond its own past
  variance (predicted b > 0).** Dose: CFTC legacy COT, futures only, gold 088691 (cached).
  Outcome: ln realised variance of daily GLD log returns. **Gated as W85.**
- **M3 `basis-load`** (geotechnical engineering: under cyclic loading pore pressure in a
  saturated sand builds until effective stress reaches zero and the soil liquefies; object: the
  pore-pressure ratio). Translated: leveraged funds' net short in Treasury futures is mostly the
  cash-futures basis trade financed in repo; a haircut rise forces it to sell cash bonds at once
  (March 2020). Claim: a larger leveraged-fund net short as a share of open interest forecasts
  higher TLT variance (b > 0). Dose: CFTC TFF `Lev_Money_Positions_Long/Short_All` in the
  Treasury bond and note futures (cached, from 2006-06). Outcome: ln RV of TLT.
- **M4 `venue-gradient`** (electrical circuit theory: a potential difference between two nodes
  drives a current until it closes; object: an error-correction model of two cointegrated
  prices). Claim: a premium of the US venue's BTC price over a European venue's is US
  institutional order flow arriving, and it continues: BTC returns are higher over the next
  week (b > 0). Dose: Coinbase minus Bitstamp BTC/USD close (cached 1-minute bars). Outcome:
  BTC return.
- **M5 `peg-seepage`** (levee engineering: seepage and sand boils precede a levee breach;
  object: a CUSUM change point on the leak rate). Claim: small discounts of the largest
  stablecoin to the dollar are the crypto system's dollar leg leaking; they forecast higher BTC
  variance (b > 0). Dose: USDT/USD discount (venue prices; cache not checked). Outcome: ln RV of
  BTC.
- **M6 `fiscal-cash-swing`** (hydrogeology: pumping draws an aquifer down and recharge refills
  it; object: a Kalman filter of the water table). Claim: when the Treasury's cash account
  rises fast it drains bank reserves, and risk assets (BTC, stocks) earn less over the next
  month (b < 0). Dose: four-week change of the Treasury General Account (Daily Treasury
  Statement, cached). Outcome: BTC and SPY returns.
- **M7 `position-concentration`** (fracture mechanics: a crack starts where stress
  concentrates at a notch, not where the average stress is highest; object: a Herfindahl /
  top-k share). Claim: when the four largest traders hold a large share of one side of a
  futures market, one forced exit moves the price; the asset's variance is higher (b > 0).
  Dose: CFTC legacy `Concentration-Net LT =4 TDR-Long / -Short (All)` in gold, Treasury bonds
  (cached). Outcome: ln RV of GLD, TLT.
- **M8 `expiry-pin`** (horology: an escapement releases stored energy at fixed beats; object: a
  periodic kernel). Claim: quarterly expiries of BTC futures and options (CME, Deribit) pin the
  price before and release it after; variance is higher in the week after expiry, more so the
  larger the expiring open interest.
- **M9 `rebalance-pressure`** (endocrinology: a hormone's set point is defended by feedback;
  object: the loop's gain). Claim: pensions with fixed stock-bond weights sell the asset that
  outperformed within the quarter at quarter end; TLT and SPY reverse at month and quarter end,
  scaled by the quarter-to-date stock-minus-bond return (Harvey, Mazzoleni and Melone 2025)
  `[memory]`.
- **M10 `diversification-entropy`** (quantum information: the von Neumann entropy of a density
  matrix; object: the entropy of the normalised eigenvalue spectrum of the book's correlation
  matrix). Claim: when the spectrum's entropy falls (one factor drives everything), the
  diversification of the trend book is about to fail; cut risk.
- **M11 `reserve-bid`** (apiculture: a colony lays in stores before winter in proportion to the
  threat it senses; object: a storage balance). Claim: central banks' net gold purchases are a
  price-insensitive flow that persists; gold earns more in the months after large reported
  purchases (b > 0). Dose: official gold holdings (publisher B reserves data, monthly, about two months
  late; not cached). Outcome: GLD return.
- **M12 `taker-flow`** (pedestrian crowd dynamics: Helbing's social-force model, a crowd's flux
  through a door follows the pressure behind it; object: a signed flux). Claim: the share of
  perpetual-futures volume bought by takers measures aggressive demand that continues: BTC
  returns are higher next week (b > 0). Dose: Binance `metrics` taker buy / sell ratio (cached,
  from 2021-12). Outcome: BTC return.
- **M13 `migration-count`** (ornithology: counts at a migration bottleneck early in the season
  forecast the season's flight; object: a count forecast). Claim: Japanese investors' weekly net
  purchases of foreign bonds (Japan Ministry of Finance, published the next Thursday) persist,
  and the yen weakens over the following weeks (b > 0 on USD/JPY). Dose: MOF weekly portfolio
  flows (only the intervention file is cached). Outcome: USD/JPY return.

## Score (wide-11's filters F1 and F2, wide-10's six points; before any number)

Points: cause 1, dose 2, post-sample 1 (8 train years after the source's sample, or after the
idea was formed), power 1 (>= 200 dosed events or >= 300 non-overlapping observations in the
judging years), unseen 1, not killed in other words 1; passing F2 only with controls costs 1.
The brief adds a filter: a mechanism already tested in other words is filtered, whatever its
score. **F1 for a variance outcome:** wide-51's reading (M2 there) is kept: a forecast of the
quantity of risk passes F1 (b), since knowing it does not remove the variance (variance is not a
price that the forecast moves).

| # | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Filter / nearest tested mechanism |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---|
| M1 `leverage-load` | pass (b): quantity of risk | with controls (funding rises in rallies and after calm: c4, c52 and two past variances are controls) | 1 (liquidation by exchange contract) | 2 | 0 (Schmeling et al.'s sample ends about 2022 `[memory]`) | 0 (rows 2021-2025: about 250 weekly rows, about 60 non-overlapping four-week windows) | 1 (info-1 screened funding against returns only; carry-3 traded funding as a return premium) | 1 (wide-1's E4 "leverage is the predator of calm prices" was killed by info-1's return IC; this claim is about variance: the lead may read it as E4) | -1 | **4** | **new**: first gate of leverage on the quantity of coin risk |
| M2 `crowding-load` | pass (b): quantity of risk | with controls (speculators follow trends: c4, c52, past variances) | 0 (unwinds are choices; margin calls are contract but not the trigger the dose measures) | 2 | 1 (BNP's sample ends 2006 `[memory]`) | 0 (GLD rows 2005-2025: about 1,040 weekly rows, about 260 non-overlapping four-week windows) | 1 (W22 and info-1 used the same COT family against returns only) | 1 (W22 `hedging-pressure` is a premium on returns, dead; this is crowding into crash risk) | -1 | **4** | **new** (the lead may count it under W22's if the dose's overlap with W22's weighs more than the outcome) |
| M3 `basis-load` | pass (b) | with controls (TFF leveraged funds include trend followers who short bond futures in bond bear markets) | 1 (repo haircuts and margins by contract) | 2 | 0 (Barth and Kahn 2021, Schrimpf, Shin and Sushko 2020 `[memory]`) | 0 (rows 2008-2025 after shifts: about 230 non-overlapping windows) | 1 | 1 | -1 | 4 | new; not gated (lower prior: the TFF category mixes the basis trade with trend followers, and one large unwind, 2020, carries the story) |
| M5 `peg-seepage` | pass (b) | with controls (discounts appear after coin falls) | 1 (redemption terms) | 2 | 0 | 0 (2019 on; three or four depeg episodes) | 1 | 1 | -1 | 4 | new; **parked: data** (no cached USDT/USD series found by name; a fetch loses the tie in any case) and power |
| M13 `migration-count` | contested: published weekly flows read as persistence | with controls (flows follow hedged yield gaps and the yen) | 0 | 2 | 0 (no literature known to me) | 1 (weekly 2005 on) | 1 | 1 | -1 | 4 | new; parked: an FX outcome the book does not hold, two fetches (MOF weekly file, P8 `H.10 RXI_N.B.JA`), prior 2% |
| M11 `reserve-bid` | contested (a): a reported flow, persistence needed | pass? (central banks say they are price-insensitive; unverified) | 0 | 2 | 0 (a post-2022 story) | 0 (monthly, revised, no vintages) | 1 | 1 | 0 | 4 | parked: data (new host, revised series without vintages) |
| M7 `position-concentration` | pass (b) | with controls (the largest shorts are swap dealers hedging, scaled with the trend) | 0 | 2 | 0 (formed today) | 0 | 1 | 1 | -1 | 3 | new; parked (follow-up: a shown cell would spend its unseen point, so it is not shown in W85) |
| M4 `venue-gradient` | **fail**: a public price spread read as news of coming flow (the ground wide-49 used for M12 `gdi-parallax`) | with controls | - | - | - | - | - | - | - | filtered | - |
| M6 `fiscal-cash-swing` | **fail**: end-of-quarter cash targets are announced in the quarterly refunding | pass | - | - | - | - | - | 0 (`tax-drain` W2 and macro-1's `liquidity`) | - | filtered | `tax-drain`, `liquidity` |
| M8 `expiry-pin` | **fail**: fixed calendar dates, open interest public before the window | pass | - | - | - | - | - | 0 (pinning, wide-1 / W1) | - | filtered | W1 |
| M9 `rebalance-pressure` | pass (a) | **fail**: the dose is a transform of the book's own prices | - | - | - | - | - | - | - | filtered | - |
| M10 `diversification-entropy` | pass | **fail**: a transform of the book's own prices | - | - | - | - | - | 0 (`absorption-ratio`, dead) | - | filtered | `absorption-ratio` |
| M12 `taker-flow` | pass (a) | **fail**: aggregated trade signs are a transform of the tape that makes the price | - | - | 0 | 0 (2021-12 on) | 0 (info-1 screened Binance `metrics`) | - | - | filtered | info-1 |

Tie rule (wide-10): fewest data fetches (cached first), then the higher prior. M1, M2, M3 tie
at 4 and are all cached; M5, M13, M11 need fetches. Priors that the gate passes: **M1 10%**
(leverage cascades are the most cited cause of coin crashes; past variance will absorb part),
**M2 6%**, M3 4%. **Picked: M1 as W84, M2 as W85.** Seven of the thirteen are filtered or
parked on data; four fail F1 / F2 outright, as in the earlier wide lanes.

## Why the shifted and surrogate nulls are valid for a variance outcome

The outcome is ln realised variance, not a return. Both placebo families replace only the dose
and keep the outcome, the controls and the row set as they are. Under the null (the dose says
nothing about future variance beyond the controls) a placebo dose with the true dose's
persistence (exactly, for the earlier-dose calendars; its spectrum, for phase / IAAFT
surrogates) gives a t from the same distribution as the true dose's. That is the point of using
them here: ln RV is far more persistent than a return, and overlapping four-week windows with a
persistent dose make the NW t oversized (spurious-regression risk); a placebo family carries
exactly that oversize, because the outcome's own persistence is untouched. The log makes the
residuals close to symmetric, so a rank of t is not driven by a few variance spikes as much as
a level would be (the level is a shown cell). Two things the families do not cover, and the dry
run therefore prints: a shared break (the regime line of #272), and an outcome-variance spike
that coincides with a dose extreme (episode-drop cells).

## Data (cached on the desktop; no download for the gates)

- **BTC**: Yahoo daily `BTC-USD` (cache `yahoo-1d/2026-11-12/`), UTC days, close; read to
  2025-10-31 (train cut). Funding: Binance USD-M monthly files `fundingRate/BTCUSDT`
  (`binance/futures/um/monthly/`), 2020-01 .. 2025-10 read (later months not read).
- **Gold**: Yahoo daily `GLD` adjusted close (same cache), read to 2025-10-31. CFTC legacy COT
  futures-only yearly zips `cftc/legacy/` (1986 .. 2025), market code 088691 (gold, COMEX).
  Report dates in info-1's shutdown windows are dropped (`wide11_events.COT_DROP`); report dates
  after 2025-10-31 are not read.

## W84 `leverage-load` (frozen)

- **Rows.** Each Friday f (UTC day) from **2021-01-01** to **2025-10-03** (the last Friday whose
  28-day outcome ends by 2025-10-31). Weekly index = Friday's week.
- **Dose.** F(f) = mean of BTCUSDT `last_funding_rate` over the payments with `calc_time` in
  (f - 28 days, f + 1 day) UTC, i.e. up to Friday's last payment, times 3 x 365 (an annual
  rate). Every payment is public at its time. The dose series is defined for every Friday from
  2020-01-31 (first full 28-day window) to 2025-10-03, contiguous.
- **Outcome.** y(f) = ln of the sum of squared daily log returns of BTC close on the days f+1 ..
  f+28.
- **Controls.** rv4 = ln of the sum of squared daily log returns on days f-27 .. f; rv52 = the
  same over f-363 .. f; c4 = ln(close f / close f-28); c52 = ln(close f / close f-364);
  constant. **NW t, 4 lags** (weekly rows, four-week overlap).
- **Placebos.** (1) Earlier-dose calendars F(f - 7k days), **k = 9, 10, ..., 48 weeks (40)**,
  controls at f. Shorter than the monthly gates' 25-103 because the funding files start 2020-01;
  clean, since the shifted dose's own outcome window ends at f - 7k + 28 < f for every k >= 5.
  The cost: at the short shifts the placebo doses share some of the true dose's slow movement
  (rho_k printed in the dry run), which makes rank 1-2 harder, not easier. (2) 40 surrogates of
  F (`gatenull2.surrogate_doses`, **seed 5284**): IAAFT if |end - start| / SD > 1, else phase;
  **gating if the dry run's lag-1 acf of F >= 0.8**; the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 earlier-dose calendars (most positive
  = 1); rank <= 2 of 41 surrogates when gating. Smallest rank p 1/41: kill-only against the
  family bar.
- **Dry run** (printed and pushed before the real run): rows, dose coverage and gaps, F's SD,
  acf, end gap, family, rho_k for every k, corr(F, c52) and corr(F, rv4) on the gate rows, the
  regime line (`gatenull6.dry_run_line`, predicted sign +1) at **cut 2023-01-01** (the #272 cut
  2009 lies before every row; the mid-sample cut is used instead and labelled), and the
  smoothing screen (`smoothscreen1`, kind `yield`) on the 8-hourly funding series.
- **Shown cells (not gating).** 1. Horizon 1 week (NW 0). 2. Horizon 13 weeks (NW 12). 3. No
  rv52. 4. No controls. 5. |F| as the dose. 6. Rows 2021-01 .. 2023-06 / 2023-07 .. 2025-10.
  7. Without rows 2022-04 .. 2022-12 (the Terra and FTX collapses). 8. Level outcome RV (not
  log). 9. **Downside cell**: ln of the sum of squared negative daily returns (the cascade
  claim is about forced selling). 10. **Return cell**: ln(close f+28 / close f) on F with c4,
  c52, rv4 (descriptive: if variance rises without return falling, a cut removes risk, not
  return). 11. Data checks: share of payments at the 0.01% default rate, the largest F and its
  date, count of payments per window.
- **R84 (kill-only replication, only if W84 passes; fixed now):** the same rule on ETH
  (Binance ETHUSDT funding, cached; Yahoo `ETH-USD`), same rows, IAAFT rank only (plus b > 0,
  t >= 2, rank <= 2). Not independent of BTC (shared crypto shocks): it can kill, it cannot
  confirm much. W84 stands only if R84 also passes.

## W85 `crowding-load` (frozen)

- **Rows.** COT report dates T (Tuesday as of date; holiday weeks use the report's own date)
  from **2005-11-22** (GLD has a full year of past bars) to **2025-09-23** (outcome ends by
  2025-10-31), report dates in the shutdown windows dropped. Weekly index = the week of T.
- **Dose.** C(T) = |NC long - NC short| / OI, from `Noncommercial Positions-Long (All)`,
  `-Short (All)` and `Open Interest (All)` of code 088691 (later file wins on duplicates).
  Defined for every report date from 1986 on (shifted placebos reach back to 2003).
- **Outcome (as W22's timing, `wide11_events`).** y(T) = ln of the sum of squared daily log
  returns of GLD adjusted close from the first bar dated >= T + 7 (after the Friday release and
  a day) to the first bar dated >= T + 35; NaN if the exit bar is later than T + 42.
- **Controls.** rv4 = ln of the sum of squared daily log returns of the bars in (T - 28, T];
  rv52 = the same over (T - 364, T]; c4 = ln(last close <= T / last close <= T - 28); c52 the
  same over 364 days; constant. **NW t, 4 lags.**
- **Placebos.** (1) Earlier-dose calendars C(week of T - k), **k = 27, 29, ..., 105 weeks (40,
  odd)**, earlier only, controls at T (W58's offsets; clean: the shifted dose's own outcome
  window ends at least 22 weeks before T). (2) 40 surrogates (**seed 5285**) of C on its full
  weekly series 1986 .. 2025-09 (dropped weeks skipped, the series treated as evenly spaced),
  family by the end-gap rule, gating if lag-1 acf >= 0.8, the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 shifted; rank <= 2 of 41 surrogates when
  gating. Kill-only.
- **Dry run:** as W84, with the regime line at the #272 cut 2009-01-01 (and 2016-01-01 shown),
  the smoothing screen (kind `yield`) on the weekly C series, corr(C, c52), corr(C, rv52), and
  the share of gate rows where non-commercials are net long.
- **Shown cells (not gating).** 1. Horizon 1 week (bars T+7 .. T+14; NW 0). 2. Horizon 13 weeks
  (NW 12). 3. No rv52. 4. No controls. 5. Signed net (NC long - NC short) / OI as the dose. 6.
  Rows 2005-11 .. 2015-09 / 2015-10 .. 2025-09. 7. Without rows 2008-07 .. 2009-03; without rows
  2013-03 .. 2013-07 (the gold crash). 8. Level outcome RV. 9. Downside cell (negative returns
  only). 10. Return cell: ln(exit / entry) on C with c4, c52, rv4 (descriptive). 11. **Skewness
  cell** (BNP's own statistic): sample skewness of the daily log returns over T+7 .. T+91 (13
  weeks), with controls c4, c52 and the past 52-week skewness; predicted b < 0 on the signed net
  (crowded longs crash down). NW 12.
- **R85 (kill-only replication, only if W85 passes; fixed now):** BNP's own market, the yen:
  legacy COT code 097741 (Japanese yen, CME), the same |NC net| / OI dose, outcome ln RV of
  daily USD/JPY log changes from P8 `H.10 RXI_N.B.JA` (one keyless file, fetched only after a pass),
  report dates 1988-01-05 .. 2005-09-27 (years W85 never sees), shifted family k 27..105 and
  IAAFT rank, same pass rule. W85 stands only if R85 also passes.

## Guesses (before any number)

- W84: t between -1.0 and +2.5; past variance absorbs most of the link; the downside cell more
  positive than the gate; the return cell negative (high funding, lower returns, as carry-3
  lost on price); P(pass) 10%.
- W85: t between -1.5 and +1.5; rank in the middle; the skewness cell negative but small;
  P(pass) 6%.

## Counting

- W84 and W85 are new mechanisms by this card's call (lead decides): W84 coin leverage as a
  forecast of the quantity of coin risk (reviewer option: wide-1's E4, killed by a return
  screen, which would make W84 a re-test, not a new mechanism); W85 speculative crowding as a
  forecast of gold's quantity of risk (reviewer option: W22's mechanism, same COT family).
- Count carried in (`gate-null.md`, "Count after W80", `main`): 128 mechanisms, 29 tested by a
  strategy, none passed; 79 gates; bar 0.10 / 128 = 0.00078. Pending: #341 (W81, under W36's
  mechanism: +1 gate), #344 (W82, W83, new by their card: +2 mechanisms, +2 gates). After this
  lane, on `main` alone and both counted new: 130 mechanisms, 81 gates, bar 0.10 / 130 =
  0.00077; with #341 and #344 merged as carded: 132 mechanisms, 84 gates, bar 0.10 / 132 =
  0.00076.
- Do not redo after the fact: no other windows, horizons, doses, venues or thresholds once the
  gate numbers are seen; shown cells are shown, not gates.
