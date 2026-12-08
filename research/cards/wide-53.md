# wide-53 card: twelve mechanisms on when to hold or reduce risk in the live trend book, from fields no wide lane used, cross-pollinated with computational maths, scored before any number; gates W86 `vol-seller-load` (does speculators' net short in US equity implied-volatility index (P10 a) futures forecast lower SPY returns?) and W87 `basis-load` (wide-52's M3: does leveraged funds' net short in Treasury futures forecast TLT's variance?)

Lane `wide-53` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (10:25-10:34 UTC; pushed ab19a7b at 10:34:06 UTC), **before
any price, return, variance, dose or dose-outcome number was read or computed**. What had been
read: coverage only (first and last report dates, counts of report dates, market names, column
names; no value) of the cached CFTC Traders in Financial Futures (TFF) futures-only zips
(`cftc/tff/`, 2006-2025): US equity implied-volatility index (P10 a) futures (code 1170E1) 2006-08-29 .. 2025-12-30, 980 report dates;
2-, 5-, 10-year notes and the bond (042601, 044601, 043602, 020601) 2006-06-13 .. 2025-12-30,
1,021 each; ultra bond (020604) from 2010-03-02; ultra 10-year (043607) from 2016-03-08; E-mini
S&P 500 (13874A) from 2006-06-13; the column names (`Dealer_`, `Asset_Mgr_`, `Lev_Money_`,
`Other_Rept_Positions_Long_All` / `_Short_All`, `Open_Interest_All`); and the series names and
date ranges of the NY Fed primary-dealer file cached by wide-33 (no value). Gate ids **W86** and
**W87** (reserved by the lead for this lane).

## Fields

Fields of wide-1 .. wide-48 are listed on `cards/wide-49.md`; wide-49 to wide-52 added
physiology, insurance mathematics, control engineering (macro), soil science, traffic flow,
forestry, evolutionary game theory on surveys, epidemiology of information, immunology,
acoustics, optics / astrometry, central-bank linguistics (wide-49); infrastructure engineering,
scheduling theory, coding theory, sedimentology, geomorphology, bibliometrics, ethology,
anaesthesiology, naval architecture, pharmacodynamics, thermodynamics of computation (wide-50,
#341 open); medical screening, numerical analysis, optimal transport, computational geometry,
glaciology, nuclear physics, tribology, archaeology, percolation theory, allometry, fluid
dynamics, computational topology (wide-51); structural engineering, avalanche science,
geotechnical engineering, electrical circuits, levee engineering, hydrogeology, fracture
mechanics, horology, endocrinology, quantum information, apiculture, crowd dynamics, ornithology
(wide-52, #349 open).

**Fields picked here, none of them the source of a scored mechanism before** (searched
`research/wide-*.md`, `research/cards/wide-*.md` on `main`, wide-50's and wide-52's branches and
`ideas.md`): **hydraulics (water hammer), nephrology (renal clearance), fisheries science
(catch per unit effort), dendrochronology (cohort ages), fire science (fuel and drought
indices), volcanology (the failure-forecast method), toxicology (the therapeutic index),
entomology (locust phase change), aerodynamics (stall hysteresis) and electrochemistry (state
of charge)**. Each is paired with a computational-maths object (the Joukowsky surge / method of
characteristics, a Michaelis-Menten saturation fit, a Schaefer surplus-production model, a Leslie
age matrix, an exponentially decaying accumulator, inverse-rate extrapolation, a ratio of two
Hill-curve EC50s, a threshold autoregression, a Preisach hysteresis operator, a coulomb-counting
state estimator). Two candidates are carried from wide-52 as the brief allows (M3, M7 there),
scored the same way.

**Brief's angle.** When to hold or reduce risk in the live trend book (US stocks, bonds, gold,
coins). At least half of the candidates target the **return** of an asset the book holds (ten
of twelve do); the two variance candidates are wide-52's carried ones. The variance-outcome
nulls are under study in lane variance-null-1: **W87 gates a variance outcome, and its null
sizing is unverified** (the family SDs of W83 and W84 were 0.97-1.47, so the NW t of a
persistent variance outcome is oversized; the placebo families carry that, but their own size
on this design has not been measured).

## Twelve mechanisms (claim, dose and source, dating, outcome)

`[memory]` marks a literature fact not checked today.

- **N1 `vol-seller-load`** (hydraulics: when a valve closes on a moving column of water the
  pressure surge is proportional to the velocity of the flow that must stop, Joukowsky's
  dP = rho c dv; computational object: the method of characteristics, whose surge amplitude
  scales with the flow to be reversed). Translated: speculators who sell US equity implied-volatility index (P10 a) futures are a
  flow of volatility insurance into the equity market; when volatility rises they must buy
  back (margin calls by exchange rule, stop-outs, the daily rebalancing of inverse and
  leveraged US equity implied-volatility index (P10 a) products by prospectus), and their dealers hedge that buying by selling stock
  index futures, so the surge in a sell-off scales with the short to be covered (February 2018
  `[memory]`). As a premium: when insurance supply is crowded, crash risk is cheaply insured
  and the equity premium earned over the next weeks is low. **Claim: the larger leveraged
  funds' net short in US equity implied-volatility index (P10 a) futures as a share of open interest, the lower SPY's return over the
  next four weeks, beyond its own past returns and variance (predicted b > 0 on the signed net
  / OI: more short, lower return).** Dose: CFTC TFF, US equity implied-volatility index (P10 a) futures (1170E1), `Lev_Money_Positions`
  long minus short over `Open_Interest_All`, report date T (Tuesday), released Friday T+3.
  Outcome: SPY log return. Finance twins: Brunnermeier, Nagel and Pedersen (2008) on crowded
  speculative positions and crashes `[memory]`; Cheng (2019, "The US equity implied-volatility index (P10 a) premium") on US equity implied-volatility index (P10 a) futures
  and hedging demand `[memory]`. **Gated as W86.**
- **N2 `basis-load`** (wide-52's M3, geotechnical engineering: pore pressure under cyclic load
  builds until effective stress reaches zero and the sand liquefies; object: the pore-pressure
  ratio). Leveraged funds' net short in Treasury futures is mostly the cash-futures basis trade
  financed in repo; a haircut or margin rise forces the cash bonds out at once (March 2020).
  **Claim: a larger leveraged-fund net short as a share of open interest forecasts higher TLT
  variance over the next four weeks beyond past variance (b > 0).** Dose: CFTC TFF
  `Lev_Money_Positions` in the Treasury note and bond futures. Outcome: ln RV of daily TLT
  returns. Literature: Barth and Kahn (2021), Schrimpf, Shin and Sushko (2020) `[memory]`.
  **Gated as W87** (variance outcome: null sizing unverified).
- **N3 `position-concentration`** (wide-52's M7, fracture mechanics: cracks start where stress
  concentrates; object: a top-k share). The four largest traders' share of one side of a futures
  market (legacy COT concentration columns, gold and Treasury bonds) forecasts variance (b > 0).
  Outcome: ln RV of GLD, TLT.
- **N4 `dealer-cushion`** (nephrology: the kidney clears a load in proportion until its
  filtration capacity saturates; object: a Michaelis-Menten saturation curve fitted to load and
  clearance). Translated: dealers absorb customers' net index-futures selling; holding that
  inventory needs balance sheet, and its holder is paid by a higher return later (intermediary
  asset pricing, He, Kelly and Manela 2017 `[memory]`). **Claim: the larger dealers' net long in
  E-mini S&P 500 futures as a share of open interest (TFF `Dealer_Positions`), the higher SPY's
  return over the next four weeks (b > 0).** Outcome: SPY return.
- **N5 `miner-capitulation`** (fisheries science: when catch per unit effort falls below cost,
  the fleet exits and sells its catch; object: a Schaefer surplus-production model). Claim: when
  miners' revenue per unit of hash rate (blockchain.com miners' revenue over hash rate, cached)
  falls against its past year, miners sell coin inventories and switch off; BTC returns are
  lower over the next four weeks (b > 0 on the revenue ratio). Outcome: BTC return.
- **N6 `dormant-supply`** (dendrochronology: rings date each cohort, and an old cohort dying
  changes the stand; object: a Leslie age-structure matrix). Claim: when coins dormant for a year
  or more start moving (the dormant share of supply falls fast), long-term holders are
  distributing, and BTC returns are lower over the next four weeks. Dose: an on-chain
  active-supply share (Coin Metrics; whether the community file holds it was not checked).
  Outcome: BTC return.
- **N7 `fuel-dryness`** (fire science: danger is fuel load times dryness, the Keetch-Byram index
  accumulating dry days and resetting on rain; object: an exponentially decaying accumulator).
  Claim: asset managers' net long in index futures (fuel) times the number of weeks since SPY's
  realised variance was last high (dryness) forecasts lower SPY returns. Outcome: SPY return.
- **N8 `accelerating-build`** (volcanology: Voight's failure-forecast method, the inverse rate
  of a precursor falls linearly to zero before an eruption; object: inverse-rate extrapolation).
  Claim: when the growth of implied-volatility-futures open interest accelerates (its inverse rate falls), the
  short-volatility trade is building toward a blow-off; SPY returns are lower over the next four
  weeks. Outcome: SPY return.
- **N9 `therapeutic-margin`** (toxicology: the therapeutic index, toxic dose over effective dose;
  object: the ratio of two Hill-curve EC50s). Claim: the coin variance risk premium (Deribit DVOL
  squared over BTC's past realised variance) is compensation for crash risk; BTC earns more over
  the next four weeks when it is high (b > 0). Outcome: BTC return.
- **N10 `swarm-phase`** (entomology: locusts switch from solitary to gregarious once density
  passes a threshold; object: a threshold autoregression). Claim: when the number of reportable
  speculators long E-mini S&P futures (legacy COT trader counts; columns not checked) is high
  against its past three years, the crowd is gregarious and SPY returns are lower. Outcome: SPY
  return.
- **N11 `stall-hysteresis`** (aerodynamics: lift rises with the angle of attack to the critical
  angle, collapses, and recovers only at a much lower angle; object: a Preisach hysteresis
  operator). Claim: volatility-targeting funds lever up as realised volatility falls and must
  cut when it rises; their implied exposure (a function of SPY's trailing volatility) forecasts
  lower SPY returns when high. Outcome: SPY return.
- **N12 `battery-depth`** (electrochemistry: a battery near empty delivers less and degrades;
  object: a coulomb-counting state-of-charge estimator). Claim: the Fed's overnight reverse-repo
  balance (P8 `NY Fed overnight reverse repo total (P8 copy)`, cached) is the system's liquidity buffer; once it is near empty,
  balance-sheet run-off and Treasury cash builds drain bank reserves directly, and SPY and BTC
  earn less over the next month. Outcome: SPY, BTC returns.

## Score (wide-11's filters F1 and F2, wide-10's six points; before any number)

Points: cause 1, dose 2, post-sample 1 (8 train years after the source's sample, or after the
idea was formed), power 1 (>= 200 dosed events or >= 300 non-overlapping observations in the
judging years), unseen 1, not killed in other words 1; passing F2 only with controls costs 1.
The brief adds a filter: a mechanism already tested in other words is filtered, whatever its
score. N2 and N3 keep wide-52's scores, re-checked against the same rule.

| # | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Filter / nearest tested mechanism |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---|
| N1 `vol-seller-load` | pass (b): an insurance-supply premium; the covering flow is not public before the window (a) | with controls (vol sellers add after calm and rallies: c4, c52, rv4, rv52) | 0 (margin calls and ETP rebalancing are contract, but the dose measures leveraged funds, whose unwinds are choices; as W85 scored) | 2 | 1 (BNP's sample ends 2006; Cheng's about 2015 `[memory]`) | 0 (rows 2008-09 .. 2025-09: about 880 weekly rows, about 220 non-overlapping four-week windows) | 1 (info-1 used TFF leveraged funds and asset managers only in SPY, QQQ, TLT, BTC, ETH futures; US equity implied-volatility index (P10 a) futures positioning is in no run: `1170E1` and "US equity implied-volatility index (P10 a) FUTURES" appear only in `iv-call-1` and survey-6, about prices) | 1 (no killed mechanism has an insurance-supply dose; reviewer option: W22's mechanism, as the lead counted W85, since the dose is speculators' net position in one COT market) | -1 | **4** | **new**: first gate of volatility-insurance supply on a held asset's return |
| N2 `basis-load` | pass (b): quantity of risk | with controls (TFF leveraged funds include trend followers who short bond futures in bond bear markets) | 1 (repo haircuts and futures margins by contract) | 2 | 0 (Barth and Kahn 2021, Schrimpf et al. 2020 `[memory]`) | 0 (about 225 non-overlapping windows) | 1 (computed by no run; wide-52 left it unseen) | 1 (W85 / W22 are a premium and gold crowding; reviewer option: W22's, as W85) | -1 | **4** | new (wide-52's carried M3) |
| N4 `dealer-cushion` | pass (b): inventory premium | with controls (dealers' futures hedge their swap and option books, which follow the index) | 0 (no obligation in index futures) | 2 | 1 (He, Kelly and Manela's sample ends 2012 `[memory]`) | 0 | 1 (info-1 did not use TFF dealers) | 1 (`intermediary-capital-ratio` and `dealer-treasury-position` are listed-only in `ideas.md`; `dealer-backlog` is Treasuries over five sessions) | -1 | **4** | new; not gated (lower prior: dealers' index futures are hedges of other books, so the futures position is not their inventory risk) |
| N3 `position-concentration` | pass (b) | with controls (the largest shorts are swap dealers hedging, scaled with the trend) | 0 | 2 | 0 | 0 | 1 | 1 | -1 | 3 | new; parked unseen (wide-52's score; prior below N2's) |
| N8 `accelerating-build` | pass (a) | with controls (open interest builds in calm markets) | 0 | 2 | 0 (no finance source) | 0 | 1 | **0**: the same short-volatility load as N1 seen through its growth rate, and the "leverage is the predator of calm prices" class (wide-1's E4, killed by info-1's return IC) | -1 | 2 | not gated; and gating it beside N1 would spend N1's unseen point on the same dose |
| N9 `therapeutic-margin` | pass (b) | with controls (realised variance is the coin's own prices) | 0 | 2 | 0 | 0 (DVOL 2021 on) | **0** (info-1's `dvol_rv`) | 1 | -1 | 2 | seen; not gated |
| N5 `miner-capitulation` | pass (a) | with controls (miners' revenue is issuance times price) | 0 | 2 | 0 | 0 | **0** (info-1's `puell`, `hash_growth`) | **0** (wide-15 X6 / X7: difficulty adjustment keeps issuance near 144 blocks a day, so the coins miners must sell barely change) | -1 | 1 | filtered in other words (wide-15's issuance argument) |
| N6 `dormant-supply` | **fail**: a public on-chain movement read as news of coming sales (the ground of wide-52's M4) | with controls | - | - | - | - | - | - | - | filtered | - |
| N10 `swarm-phase` | **fail**: a public count read as a contrarian mispricing (wide-20's ground for `consumer-sentiment`) | with controls | - | - | - | - | - | - | - | filtered | - |
| N7 `fuel-dryness` | pass (b) | **fail**: dryness is a transform of SPY's own variance | - | - | - | - | 0 (info-1's `cot_am`) | - | - | filtered | - |
| N11 `stall-hysteresis` | pass (a) | **fail**: the implied exposure is a transform of SPY's own volatility | - | - | - | - | - | 0 (own-vol, fast-cap and calm-drag lines) | - | filtered | own-vol / fast cap |
| N12 `battery-depth` | **fail**: run-off caps are announced, cash targets announced in the refunding (wide-52 M6's ground) | pass | - | - | - | - | - | 0 (`liquidity`, `tax-drain`, wide-52's M6) | - | filtered | `liquidity`, `tax-drain` |

Tie rule (wide-10): fewest data fetches (cached first), then the higher prior. N1, N2, N4 tie at
4, all cached. Priors that the gate passes: **N1 5%** (the covering surge is documented in two
episodes, 2018 and 2020 `[memory]`, but past variance and returns absorb much of the calm-market
build-up), **N2 4%** (wide-52's), N4 2%. **Picked: N1 as W86, N2 as W87.** One return gate on
a held asset (SPY) and one variance gate (TLT). Six of the twelve fail F1 / F2 or repeat a
tested mechanism; two more score 2.

## Data (cached on the desktop; no download for the gates)

- **CFTC TFF** futures-only yearly zips `cftc/tff/` (2006 .. 2025), columns
  `Report_Date_as_YYYY-MM-DD` (two date formats across files), `CFTC_Contract_Market_Code`,
  `Open_Interest_All`, `Lev_Money_Positions_Long_All` / `_Short_All`, `Dealer_Positions_Long_All`
  / `_Short_All`. Report dates in info-1's shutdown windows dropped (`wide11_events.COT_DROP`,
  which also drops every date from 2025-09-30); report dates after 2025-10-31 not read; later
  file wins on duplicates. Released Friday T+3 for Tuesday T; every outcome starts at the first
  bar dated >= T+7 (wide-11's timing), after the release.
- **Prices**: Yahoo daily files cached 2026-11-12 (`yahoo-1d/2026-11-12/`), adjusted close of SPY,
  TLT, QQQ (and IWM, EFA, EEM for R86), read to 2025-10-31. **No new request to any Yahoo host**
  (lead's rule of 2026-12-07: the host's robots.txt disallows agents); only these cached files.
  P10 `the US equity implied-volatility index (P10 a) file` (cached 2026-11-12) for one shown cell.
- **R87 only (after a pass)**: CFTC legacy COT zips `cftc/legacy/` and P8 `H.15 RIFLGFCY10_N.B` (cached
  `<P8>/api/latest/`).

## W86 `vol-seller-load` (frozen)

- **Rows.** TFF report dates T (Tuesday as-of date; holiday weeks use the report's own date) from
  **2008-09-02** (the first report date whose every earlier-dose calendar, 105 weeks back, lies
  inside the US equity implied-volatility index (P10 a) futures series that starts 2006-08-29) to **2025-09-23** (outcome ends by
  2025-10-31), shutdown dates dropped. Weekly index = the week of T.
- **Dose.** V(T) = (Lev long - Lev short) / OI in US equity implied-volatility index (P10 a) futures (1170E1). Defined for every report
  date from 2006-08-29.
- **Outcome.** y(T) = ln(SPY adjusted close at the first bar dated >= T+35 / at the first bar
  dated >= T+7); NaN if the exit bar is later than T+42.
- **Controls.** rv4 = ln of the sum of squared daily SPY log returns of the bars in (T-28, T];
  rv52 = the same over (T-364, T]; c4 = ln(last close <= T / last close <= T-28); c52 the same
  over 364 days; constant. **NW t, 4 lags.**
- **Placebos.** (1) Earlier-dose calendars V(week of T - k), **k = 27, 29, ..., 105 weeks (40,
  odd)**, controls at T (W58 / W85's offsets; clean: the shifted dose's own outcome window ends
  at least 22 weeks before T). (2) 40 surrogates (`gatenull2.surrogate_doses`, **seed 5386**) of V
  on its full weekly series 2006-08 .. 2025-09 (dropped weeks skipped, treated as evenly spaced),
  IAAFT if |end - start| / SD > 1, else phase; **gating if the dry run's lag-1 acf of V >= 0.8**;
  the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 earlier-dose calendars (most positive =
  1); rank <= 2 of 41 surrogates when gating. Smallest rank p 1/41: kill-only against the family
  bar.
- **Dry run** (printed and pushed before the real run): rows, dose coverage and gaps, V's SD, acf,
  end gap, family, rho_k for every k, corr(V, c52) and corr(V, rv4) on the gate rows, the share
  of gate rows with leveraged funds net short, the regime line (`gatenull6.dry_run_line`,
  predicted sign +1) at the **mid-sample cut 2017-01-01** (the #272 cut 2009-01-01 lies four
  months after the first row; shown beside it), and the smoothing screen (`smoothscreen1`, kind
  `yield`) on the weekly V series.
- **Shown cells (not gating).** 1. Horizon 1 week (bars T+7 .. T+14; NW 0). 2. Horizon 13 weeks
  (T+7 .. T+98; NW 12). 3. No rv52. 4. No controls. 5. Dealers' net / OI as the dose (the other
  side; predicted b < 0). 6. Rows 2008-09 .. 2017-03 / 2017-04 .. 2025-09. 7a. Without rows
  2017-12 .. 2018-03 (the inverse-implied-volatility product collapse); 7b. without rows 2020-01 .. 2020-04.
  8. ln US equity implied-volatility index (P10 a) close (last <= T) added as a control. 9. Variance cell: ln RV of SPY over the same
  window, predicted b < 0 (descriptive; variance null sizing unverified). 10. QQQ return in place
  of SPY.
- **R86 (kill-only replication, only if W86 passes; fixed now):** the same rule with the outcome
  the mean of the four-week log returns of IWM, EFA and EEM (the protocol's other-ETF risk
  assets), same rows, rank among the 40 shifted and 40 IAAFT surrogates (b > 0, t >= 2, both
  ranks <= 2). Not independent (the same dose, shared equity shocks): it can kill, not confirm
  much. W86 stands only if R86 also passes.

## W87 `basis-load` (frozen)

- **Rows.** TFF report dates T from **2008-06-17** (every earlier-dose calendar inside the series
  that starts 2006-06-13) to **2025-09-23**, shutdown dates dropped.
- **Dose.** B(T) = -(sum over contracts of (Lev long - Lev short)) / (sum over contracts of OI),
  contracts 2-year (042601), 5-year (044601), 10-year (043602), bond (020601), ultra bond (020604,
  from its first report) and ultra 10-year (043607, from its first report), counted in contracts
  (no duration weighting). Defined for a week only if the four core contracts report. Positive B
  = net short.
- **Outcome.** y(T) = ln of the sum of squared daily log returns of TLT adjusted close from the
  first bar dated >= T+7 to the first bar dated >= T+35; NaN if the exit bar is later than T+42.
- **Controls.** rv4, rv52, c4, c52 of TLT as in W86; constant. **NW t, 4 lags.**
- **Placebos.** As W86: k = 27, 29, ..., 105 weeks (40, odd), controls at T; 40 surrogates of B on
  its full weekly series 2006-06 .. 2025-09, **seed 5387**, family by the end-gap rule, gating if
  lag-1 acf >= 0.8, the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 shifted; rank <= 2 of 41 surrogates when
  gating. Kill-only. **Null sizing for this variance outcome is unverified** (lane
  variance-null-1).
- **Dry run:** as W86 (regime line at 2017-01-01, 2009-01-01 shown; smoothing screen on the weekly
  B series; corr(B, c52), corr(B, rv4); share of gate rows with B > 0).
- **Shown cells (not gating).** 1. Horizon 1 week (NW 0). 2. Horizon 13 weeks (NW 12). 3. No
  rv52. 4. No controls. 5. 10-year note only as the dose. 6. Rows 2008-06 .. 2017-01 / 2017-02 ..
  2025-09. 7. Without rows 2020-01 .. 2020-04 (the March 2020 unwind). 8. Level outcome RV (not
  log). 9. Downside cell (squared negative returns only). 10. Return cell: ln(exit / entry) of
  TLT on B with c4, c52, rv4 (descriptive).
- **R87 (kill-only replication, only if W87 passes; fixed now):** years W87 never sees. Legacy COT
  non-commercial net short / OI summed over 020601, 043602, 044601, 042601 (the closest
  pre-2006 proxy of leveraged funds), report dates 1994-01-04 .. 2006-05-30; outcome ln of the
  sum of squared daily changes of P8 `H.15 RIFLGFCY10_N.B` from the first day >= T+7 to the first day >=
  T+35; controls rv4, rv52 (same on H.15 RIFLGFCY10_N.B changes), c4, c52 (4- and 52-week changes of H.15 RIFLGFCY10_N.B);
  NW 4; shifted k 27..105 and IAAFT (seed 5387) ranks, same pass rule. W87 stands only if R87
  passes.

## Guesses (before any number)

- W86: t between -1.5 and +2.0; leveraged funds net short in most rows; the dose correlates
  positively with c52 (more short after rallies) and negatively with rv4; the variance cell
  negative (more short, more variance to come); P(pass) 5%.
- W87: t between -1.0 and +2.0; the cell without 2020 weaker than the gate; the return cell near
  zero; P(pass) 4%.

## Counting

- W86 and W87 are new mechanisms by this card's call (lead decides): W86 volatility-insurance
  supply as a forecast of the equity return (reviewer option: W22's mechanism, as the lead
  counted W85: speculators' net position in one COT market); W87 the basis trade's leverage as a
  forecast of the quantity of bond risk (wide-52's M3; reviewer option: W22's as well).
- Count carried in (`gate-null.md`, "Count after W82 and W83", `main`, plus the lead's calls on
  #349 in its count note of 10:40): main 130 mechanisms and 81 gates; with #349 (W84 new, W85
  under W22's) 131 mechanisms and 83 gates; with #341 (W81 under W36's) 84 gates; 29 tested by a
  strategy, none passed; bar 0.10 / 131 = 0.00076. **After this lane, both counted new: 133
  mechanisms, 86 gates, bar 0.10 / 133 = 0.00075**; both under W22's: 131, bar 0.00076.
- Do not redo after the fact: no other windows, horizons, doses, contracts, venues or
  thresholds once the gate numbers are seen; shown cells are shown, not gates.
