# wide-54 card: twelve mechanisms on when to hold or reduce risk in the live trend book, from fields no wide lane used, scored before any number; one gate, W88 `dealer-cushion` (wide-53's unpicked N4: does dealers' net long in E-mini S&P 500 futures forecast a higher SPY return?); W89 not used

Lane `wide-54` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (14:12-14:36 UTC; pushed in the first commit of branch `wide-54`), **before
any price, return, variance, position, dose or dose-outcome number was read or computed**. What
had been read: coverage only (codes, market names, first and last report dates, counts of
report dates per year, column names; no position value) of the cached CFTC Traders in Financial
Futures (TFF) futures-only zips (`cftc/tff/`): E-mini S&P 500 (13874A) 2006-06-13 .. 2025-12-30,
1,021 report dates; S&P 500 consolidated (13874+) from 2010-06-15; Nasdaq-100 mini (209742)
2006-06-13 .. 2025-12-30; CME Bitcoin (133741) 2018-04-10 .. 2025-12-30, 404 dates; yen
(097741), dollar index (098662), Eurodollar (132741) and S&P 500 annual dividend index (43874A,
from 2017-06-27) by name and count; the TFF column names (`Dealer_`, `Asset_Mgr_`,
`Lev_Money_`, `Other_Rept_`, `NonRept_Positions_Long_All` / `_Short_All`); and file names in
the cache (`yahoo-1d/2026-11-12/`, `blockchain-com/`, `p10/`, `<P8>/api/latest/`). Gate ids
**W88** and **W89** (reserved by the lead for this lane); **W89 is not used** (below).

## Fields

Fields of wide-1 .. wide-48 are listed on `cards/wide-49.md`; wide-49 .. wide-53 added
physiology, insurance mathematics, control engineering (macro), soil science, traffic flow,
forestry, evolutionary game theory on surveys, epidemiology of information, immunology,
acoustics, optics / astrometry, central-bank linguistics (wide-49); infrastructure engineering,
scheduling theory, coding theory, sedimentology, geomorphology, bibliometrics, ethology,
anaesthesiology, naval architecture, pharmacodynamics, thermodynamics of computation (wide-50);
medical screening, numerical analysis, optimal transport, computational geometry, glaciology,
nuclear physics, tribology, archaeology, percolation theory, allometry, fluid dynamics,
computational topology (wide-51); structural engineering, avalanche science, geotechnical
engineering, electrical circuits, levee engineering, hydrogeology, fracture mechanics, horology,
endocrinology, quantum information, apiculture, crowd dynamics, ornithology (wide-52);
hydraulics, nephrology, fisheries science, dendrochronology, fire science, volcanology,
toxicology, entomology, aerodynamics, electrochemistry (wide-53).

**Fields picked here, none of them the source of a scored mechanism before** (searched
`research/wide-*.md` and `research/cards/wide-*.md` on `main`): **vascular surgery (Laplace's
law), ichthyology (schooling), urban economics (congestion pricing), oncology (Gompertz
growth), sleep science (homeostatic sleep pressure), hematology (blood-bank days of supply),
mycology (mycelial networks), ophthalmology (accommodation and presbyopia), seed science
(dormancy thresholds) and speleology (cave flooding)**. Each comes with a computational object
(a wall-stress ratio, an alignment order parameter, a Vickrey queue, a Gompertz fit, Borbely's
two-process model, a days-of-supply ratio, a network growth exponent, a depth-of-focus ratio, a
threshold germination curve, a reservoir fill fraction). One candidate is carried from wide-53
as the brief allows (N4 `dealer-cushion`, nephrology), and scored the same way.

**Brief's angle.** When to hold or reduce risk in the live trend book (US stocks, bonds, gold,
coins). At least half of the candidates target the **return** of an asset the book holds: all
twelve do (SPY 6, TLT 2, BTC 3, GLD 1). No variance outcome is gated, so the open variance-null
sizing question does not arise.

## Twelve mechanisms (claim, dose and source, dating, outcome)

`[memory]` marks a literature fact not checked today. Sources are keyless and cached unless
said otherwise; every COT dose is used only as released (Tuesday positions, released Friday
T+3; outcomes start at the first bar dated >= T+7).

- **N1 `dealer-cushion`** (wide-53's N4; nephrology: the kidney clears a load in proportion
  until its filtration capacity saturates; object: a Michaelis-Menten saturation curve of
  load against clearance). Translated: dealers absorb customers' net index-futures selling;
  holding that inventory uses scarce balance sheet, and whoever holds it is paid by a higher
  return later (Grossman and Miller 1988; intermediary asset pricing, He, Kelly and Manela
  2017 `[memory]`). **Claim: the larger dealers' net long in E-mini S&P 500 futures as a share
  of open interest (TFF `Dealer_Positions`), the higher SPY's return over the next four weeks,
  beyond its own past returns and variance (b > 0).** Outcome: SPY log return. **Gated as
  W88.**
- **N2 `yen-carry-load`** (vascular surgery: Laplace's law, wall stress grows with the radius
  of an aneurysm, so the larger it gets the closer to rupture; object: a wall-stress ratio).
  Leveraged funds' net short in yen futures (TFF 097741) is the carry trade's size; when it
  unwinds (August 2007, August 2024 `[memory]`) the same funds cut equity risk. Claim: the
  larger the net short / OI, the lower SPY's return over the next four weeks (Brunnermeier,
  Nagel and Pedersen 2008 on currency crash risk `[memory]`). Outcome: SPY return.
- **N3 `small-trader-load`** (ichthyology: a school aligns as density rises and turns as one;
  object: Vicsek's alignment order parameter). Non-reportable traders' net long in E-mini S&P
  futures (TFF `NonRept`) as a share of OI; claim: when small traders are crowded long, SPY
  earns less over the next four weeks. Outcome: SPY return.
- **N4 `fee-pressure`** (urban economics: Vickrey's bottleneck, congestion is priced when
  demand exceeds a fixed capacity; object: a queue with a capacity cap). Bitcoin's block space
  is fixed; on-chain fees (blockchain.com `transaction-fees-usd` over `miners-revenue`, cached)
  spike in speculative frenzies (December 2017, April 2021 `[memory]`). Claim: a high fee share
  against its past year forecasts lower BTC returns over the next four weeks. Outcome: BTC
  return.
- **N5 `futures-saturation`** (oncology: Gompertz growth, a tumour's growth rate falls as it
  nears its carrying capacity; object: a Gompertz fit). CME Bitcoin futures open interest (TFF
  133741, contracts) grows as institutions adopt; claim: when its growth decelerates against a
  Gompertz fit, new institutional demand is saturating, and BTC returns are lower. Outcome: BTC
  return.
- **N6 `event-pressure`** (sleep science: Borbely's two-process model, homeostatic pressure
  builds and is discharged in sleep; object: the two-process model's fast and slow components).
  The ratio of 9-day to 30-day implied volatility (nine-day implied-volatility index (P10 e) / US equity implied-volatility index (P10 a), cached) is the price of
  very near-term event risk; claim: when near-term pressure is high, SPY earns a higher return
  over the next four weeks (a short-dated crash premium, b > 0). Outcome: SPY return.
- **N7 `treasury-cushion`** (hematology: blood banks hold days of supply, and a shortage or glut
  of stored units sets the price of the next unit; object: a days-of-supply ratio). Dealers
  hedge their cash Treasury inventory by selling Treasury futures, so dealers' net short in the
  note and bond futures (TFF `Dealer_`) measures their cash inventory; claim: the larger it is,
  the higher TLT's return over the next four weeks (the inventory premium of N1 on bonds).
  Outcome: TLT return.
- **N8 `address-growth`** (mycology: mycelial networks grow by tip extension and their reach
  scales superlinearly with their mass; object: a network growth exponent). Claim: when the
  number of unique Bitcoin addresses (blockchain.com `n-unique-addresses`, cached) grows fast
  against its past year, new users bring buying, and BTC returns are higher over the next four
  weeks. Outcome: BTC return.
- **N9 `dividend-hedge`** (ophthalmology: the eye's lens loses its range of accommodation with
  age; object: a depth-of-focus ratio). Dealers who sell structured products (autocallables)
  are left long dividend risk and sell it in the S&P 500 dividend futures (TFF 43874A); claim:
  the larger dealers' net short there, the more crowded the structured-product hedge, and the
  lower SPY's return over the next four weeks. Outcome: SPY return.
- **N10 `dollar-load`** (seed science: seeds stay dormant until a threshold of warmth and
  moisture is crossed, then germinate together; object: a threshold germination curve).
  Leveraged funds' net long in dollar index futures (TFF 098662) as a share of OI; claim: a
  crowded long dollar, when it turns, releases gold (priced in dollars), so GLD's return over
  the next four weeks is lower while it lasts and higher once it falls. Outcome: GLD return.
- **N11 `rate-bet-load`** (speleology: a cave fills during a storm until the water reaches the
  sump's lip and then floods the passage at once; object: a reservoir fill fraction).
  Leveraged funds' net short in Eurodollar futures (TFF 132741, to its delisting) bets on
  hikes; claim: when it is large, the rate path is crowded and long bonds earn more over the
  next four weeks once the bet unwinds. Outcome: TLT return.
- **N12 `coin-dealer-cushion`** (nephrology, as N1). Dealers' net long in CME Bitcoin futures
  (TFF 133741) as a share of OI; claim: the larger it is, the higher BTC's return over the next
  four weeks (the inventory premium of N1 on the coin). Outcome: BTC return. **Fixed below as
  R88, N1's kill-only replication** (same mechanism, an asset and a market N1 never sees).

## Score (wide-11's filters F1 and F2, wide-10's six points; before any number)

Points: cause 1, dose 2, post-sample 1 (8 train years after the source's sample, or after the
idea was formed), power 1 (>= 200 dosed events or >= 300 non-overlapping observations in the
judging years), unseen 1, not killed in other words 1; passing F2 only with controls costs 1.
The brief's filter: a mechanism already tested in other words is filtered, whatever its score.
N1 keeps wide-53's score, re-checked against the same rule.

| # | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Filter / nearest tested mechanism |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---|
| N1 `dealer-cushion` | pass (b): inventory premium | with controls (dealers' index futures hedge swap and option books, which follow the index) | 0 (no obligation to hold index futures) | 2 | 1 (He, Kelly and Manela's sample ends 2012 `[memory]`) | 0 (about 885 weekly rows, about 220 non-overlapping four-week windows) | 1 (info-1 used TFF leveraged funds and asset managers only; W86's cell 5 used dealers in US equity implied-volatility index (P10 a) futures, a different market) | 1 (W9 `dealer-backlog`, the same Grossman-Miller premium, died on Treasuries at a five-session horizon; reviewer option: 0, killed in other words) | -1 | **4** | **gated as W88**; nearest: W9's mechanism |
| N7 `treasury-cushion` | pass (b) | with controls | 0 | 2 | 0 | 0 | 1 | **0**: `dealer-treasury-position` (dead: overlap, the term spread with a minus sign) and W9 on Treasuries | -1 | 2 | shown as W88's cell 10 only |
| N12 `coin-dealer-cushion` | pass (b) | with controls (dealers hedge the coin's basis, which follows price) | 0 | 2 | 1 | 0 (rows 2020-04 .. 2025-09 after the 105-week shift margin: about 70 non-overlapping windows) | 1 | 1 | -1 | 4 | same mechanism as N1: **R88**, not a second gate |
| N2 `yen-carry-load` | pass (a): the unwind is not public before the window | with controls (carry shorts follow USD/JPY's trend) | 0 | 2 | 1 (BNP's sample ends 2006) | 0 | 1 (wide-52 named yen COT only as R85, never run) | **0**: W86 (leveraged funds' carry-type short in US equity implied-volatility index (P10 a) futures to SPY's return, dead on the sign) and W22 / W85 (speculators' net in one COT market) | -1 | 3 | not gated: killed in other words |
| N6 `event-pressure` | pass (b) | with controls (implied vol follows SPY's own moves) | 0 | 1 (a ratio of two option prices, not the premium itself) | 0 | 0 | **0** (info-1's `iv_term`, US equity implied-volatility index (P10 a) / three-month implied-volatility index (P10 c)) | 1 | -1 | 1 | seen in other words |
| N9 `dividend-hedge` | pass (b) | with controls | 0 | 0 (no stated path from dividend risk to SPY's return) | 1 | 0 (2017-06 on; after shifts about 80 windows) | 1 | 1 | -1 | 2 | not gated |
| N10 `dollar-load` | pass (a) | with controls (dollar longs follow the dollar's trend) | 0 | 2 | 0 | 0 | 1 | **0**: W22 / W85 (speculators' net in one COT market); `usd_13w` in info-1 | -1 | 2 | not gated |
| N11 `rate-bet-load` | pass (a) | with controls (rate bets follow yields: the asset's own price) | 0 | 2 | 0 | 0 (Eurodollar ends 2023) | 1 | **0**: W22, W87 (leveraged funds' Treasury net, dead) | -1 | 2 | not gated |
| N3 `small-trader-load` | **fail**: a public count read as a contrarian mispricing (wide-20's and wide-53 N10's ground) | with controls | - | - | - | - | - | - | - | filtered | - |
| N4 `fee-pressure` | **fail**: a public on-chain number read as a sign of frenzy (wide-53 N6's ground) | with controls | - | - | - | - | - | - | - | filtered | - |
| N8 `address-growth` | **fail**: a public on-chain count read as news of coming buying | pass | - | - | - | - | 0 (info-1's `tx_growth`) | - | - | filtered | - |
| N5 `futures-saturation` | **fail**: public open interest read as adoption news, no premium | with controls | - | - | - | - | - | - | - | filtered | - |

Tie rule (wide-10): fewest data fetches (cached first), then the higher prior. N1 and N12 tie
at 4, both cached; they are one mechanism (an inventory premium paid to dealers), so N12 becomes
N1's replication (R88) instead of a second gate. **Picked: N1 as W88; prior 2%** (wide-53's:
dealers' index futures are partly hedges of other books, so the futures position is not all
inventory risk). **W89 is not used**: no other candidate scores above 3, and the one at 3
(N2) is killed in other words by W86. Four of twelve fail F1; six more score 1-3.

## Data (cached on the desktop; no download)

- **CFTC TFF** futures-only yearly zips `cftc/tff/` (2006 .. 2025), columns
  `Report_Date_as_YYYY-MM-DD` (two date formats across files), `CFTC_Contract_Market_Code`,
  `Open_Interest_All`, `Dealer_Positions_Long_All` / `_Short_All`, `Asset_Mgr_Positions_Long_All`
  / `_Short_All`. Report dates in info-1's shutdown windows dropped (`wide11_events.COT_DROP`,
  which also drops every date from 2025-09-30); report dates after 2025-10-31 not read; later
  file wins on duplicates. Released Friday T+3 for Tuesday T; every outcome starts at the first
  bar dated >= T+7 (wide-11's timing), after the release.
- **Prices**: Yahoo daily files cached 2026-11-12 (`yahoo-1d/2026-11-12/`), adjusted close of SPY,
  QQQ, TLT, BTC-USD, read to 2025-10-31. **No new request to any Yahoo host** (lead's rule of
  2026-12-07); only these cached files. P10 `the US equity implied-volatility index (P10 a) file` (cached 2026-11-12) for one shown
  cell.
- Code: `research/lib/wide54.py`, reusing `wide53.py`'s helpers (price windows, controls, TFF
  parsing, net share, gate run) so the design is W86's with the dose swapped.

## W88 `dealer-cushion` (frozen)

- **Rows.** TFF report dates T (Tuesday as-of date; holiday weeks use the report's own date) from
  **2008-06-17** (the first report date whose every earlier-dose calendar, 105 weeks back, lies
  inside the E-mini series that starts 2006-06-13) to **2025-09-23** (outcome ends by
  2025-10-31), shutdown dates dropped. Weekly index = the week of T.
- **Dose.** D(T) = (Dealer long - Dealer short) / OI in E-mini S&P 500 futures (13874A).
- **Outcome.** y(T) = ln(SPY adjusted close at the first bar dated >= T+35 / at the first bar
  dated >= T+7); NaN if the exit bar is later than T+42.
- **Controls.** rv4 = ln of the sum of squared daily SPY log returns of the bars in (T-28, T];
  rv52 the same over (T-364, T]; c4 = ln(last close <= T / last close <= T-28); c52 the same over
  364 days; constant. **NW t, 4 lags.**
- **Placebos.** (1) Earlier-dose calendars D(week of T - k), **k = 27, 29, ..., 105 weeks (40,
  odd)**, controls at T. (2) 40 surrogates (`gatenull2.surrogate_doses`, **seed 5388**) of D on
  its full weekly series 2006-06 .. 2025-09 (dropped weeks skipped, treated as evenly spaced),
  IAAFT if |end - start| / SD > 1, else phase; **gating if the dry run's lag-1 acf of D >= 0.8**;
  the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 earlier-dose calendars (most positive =
  1); rank <= 2 of 41 surrogates when gating. Smallest rank p 1/41: kill-only against the family
  bar. A single-series gate, so #284's S-null kill and the panel MDE line do not apply.
- **Dry run** (printed and pushed before the real run): rows, dose coverage and gaps, D's SD, acf,
  end gap, family, rho_k for every k, corr(D, c52) and corr(D, rv4) on the gate rows, the share
  of gate rows with dealers net long, the regime line (`gatenull6.dry_run_line`, predicted sign
  +1) at the **mid-sample cut 2017-01-01** (the #272 cut 2009-01-01 shown beside it), and the
  smoothing screen (`smoothscreen1`, kind `yield`) on the weekly D series.
- **Shown cells (not gating).** 1. Horizon 1 week (bars T+7 .. T+14; NW 0). 2. Horizon 13 weeks
  (T+7 .. T+98; NW 12). 3. No rv52. 4. No controls. 5. Nasdaq-100 mini (209742) dealers' net / OI
  as the dose, QQQ's return and controls as the outcome. 6. Rows 2008-06 .. 2017-01 / 2017-02 ..
  2025-09. 7. Without rows 2008-09 .. 2009-06 (the crisis). 8. S&P 500 consolidated (13874+,
  from 2010-06) dealers' net / OI as the dose (rows where defined). 9. Asset managers' net / OI
  in 13874A as the dose (the other side; info-1's `cot_am`, seen; predicted b < 0). 10. The bond
  twin (N7, killed in other words; descriptive): dealers' net / OI summed over the 2-, 5-, 10-year
  and bond futures (042601, 044601, 043602, 020601), TLT's return and controls; the inventory
  reading predicts b < 0 (more futures short, more cash inventory). 11. ln US equity implied-volatility index (P10 a) close (last <= T)
  added as a control. 12. Variance cell: ln RV of SPY over the same window (descriptive; no
  predicted sign; variance null sizing unverified).
- **R88 (kill-only replication, only if W88 passes; fixed now):** N12. Dealers' net / OI in CME
  Bitcoin futures (133741); outcome BTC-USD's log return over the same window (calendar-day
  bars); controls rv4, rv52, c4, c52 of BTC-USD; NW 4; rows from **2020-04-14** (105 weeks after
  the series' first report, 2018-04-10) to 2025-09-23; rank among the 40 shifted calendars and
  40 IAAFT surrogates (seed 5388), pass b > 0, t >= 2, both ranks <= 2. W88 stands only if R88
  also passes. Little power (about 70 non-overlapping windows): it can kill, not confirm.

## Guesses (before any number)

- Dealers net short in most gate rows (they are the other side of asset managers' long, which
  info-1 found persistent); D's lag-1 acf above 0.9 (surrogates gate); corr(D, c52) negative
  (asset managers add after rallies, dealers take the other side).
- W88: t between -1.5 and +1.5; cell 9 (asset managers) the mirror of the gate; the crisis cell
  not far from the gate; P(pass) 2%.

## Counting

- **Proposed: W88 under W9's mechanism** (`dealer-backlog`: a liquidity provider who absorbs an
  order imbalance is paid by a later price move, Grossman and Miller), here on index futures at
  a four-week horizon; lead decides. Reviewer options: new (the intermediary-inventory premium
  on the equity index, a market W9 never touched), or W22's (a group's net position in one COT
  market, as the lead counted W85-W87).
- Count carried in (brief, counts on `main` at launch): **131 mechanisms, 29 tested by a
  strategy, none passed; 87 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed
  by its replication; bar 0.10 / 131 = 0.00076.** After this lane, under W9's or W22's: **131
  mechanisms, 88 gates, bar 0.00076**; counted new: 132 mechanisms, 88 gates, bar 0.10 / 132 =
  0.00076.
- Do not redo after the fact: no other windows, horizons, doses, contracts, groups or
  thresholds once the gate number is seen; shown cells are shown, not gates.
