# ideas-triage-1: of about 80 untested rows in `ideas.md`, four earn a card now, two need a data check first, and most of the rest are dead gates in other words or failed the filters

Meta lane `ideas-triage-1`, 2026-12-08 (UTC). Branch `ideas-triage-1` (from `main` e1ba0e5a).
Reading and arithmetic only: **no statistic computed on any data, no card, no gate, no `tries.md`
row, no download.** Nothing here is re-scored, and nothing changes a count or verdict. The rows
in `ideas.md` are not edited (append-only); one pointer line was added at its end.

Counts used (on `main`, `research/gate-null.md` "Count after R111", `research/SUMMARY.md`
"Verdicts of 2026-12-08"): **141 mechanisms, 30 tested by a strategy, none passed; 112 gates;
seven kill-only passes, all seven killed by their replications; mechanism bar p < 0.10 / 141 =
0.00071 (z 3.19). Pick bar: register N 1,448, N_eff 656, z 4.78** (`research/register/BAR.md`).

## In plain words

- `ideas.md` has about 80 rows (some stand for a whole set) that were never tested by a gate or
  a strategy. Most of them are not good next tests. About a third are **mechanisms that already
  have a dead gate**, under another name. About a third **failed the F1/F2 filters**, or have too
  few independent events to decide anything. Some rows still say "new" or "parked" although a
  later lane gated the idea (see "Stale rows" below).
- **Four rows earn a card now** (CARD-NEXT): the Portuguese 1900-1973 momentum test (but the
  coverage audit comes first, before any card), banks' lending standards from the US loan-officer
  survey, the short-term share of corporate debt, and corporate-fraud revelations. Even for
  these, if a plausible effect is real, the chance of clearing the mechanism bar is about 2-25%,
  and the chance of clearing the pick bar is under 2%. They can rule a published size in or out.
  They will almost certainly not produce a pick.
- **The idea with the most power is month-end bond buying** (`month-end-bonds`), but only on
  data we do not have: daily non-US government-bond yields, from a source whose terms allow
  our use. All US data for it has already been seen, and the effect itself was found after the
  fact.
- **The list is close to used up.** data-value-1's arithmetic says the best remaining tests
  are new eras and long multi-country histories: the P1 stocks and bonds, the P19 39-market
  indices once they are on disk, and the Portuguese share files. Apart from those, those are not rows of
  `ideas.md`.

## Method

For each row whose status is not tested (status `new`, `parked`, `listed`, `filtered`, `not
gated`, `open`, `forward (proposed)`, or a sketch; read from the table cells of `ideas.md`, 123
row lines, 80 after dropping rows a later row or record shows as tested):

- **(a) Mechanism.** Which of the 141 mechanisms it would test, and whether that mechanism
  already has a gate. Gate ids and names come from the records (`gate-null.md` count sections;
  `SUMMARY.md` verdicts; the `ideas.md` rows of each gate).
- **(b) Data.** *open* (free, no account; may be named), *held* (already on disk under the
  cache root, per the record cited), *private* (an id from the private registry: named only by
  id), *missing* (not found free, or the host refuses scripts or AI agents).
- **(c) Value**, in data-value-1's terms (`research/data-value-1.md`). The expected t of a real
  effect at the plausible top is t_exp = h x t_pub x sqrt(Y_ours / Y_pub), with h = 0.5 (0.74
  only for a genuinely new era, the lead's call in data-value-1). Then P(mech) = Phi(t_exp -
  3.19) and P(pick) = Phi(t_exp - 4.78). For a gate (not a strategy), P(pick) is only an upper
  bound on what a strategy built on the same input could reach. N_eff: independent
  observations, by the record's count or roughly T(1 - rho)/(1 + rho) for a persistent dose
  (`inputs-map-1.md`, "How to read"). Published t-values marked `[memory]` were not checked
  against the paper in this lane, so a card must check them first. "-" means not estimated:
  the row is a duplicate, was filtered, or has no published return size.
- **(d) Blockers.** F1/F2 (`wide-11.md` step 1; F1 is waived for information-class lanes from
  `inputs-map-1.md`, F2 is not), release dates (data dated by real release; licensed-data rule),
  survivorship, owner decisions (`owner-decisions.md`), host rules (lane rules: no P8 fetch,
  no Yahoo, ECB and BoE IADB refuse agents).
- **(e) Call**: CARD-NEXT (worth a card now; data reachable; no dead gate on the same
  mechanism, or a genuinely new era of one), NEEDS-DATA (would be worth a card, but its data
  is not reachable yet), PARK (blocked by a decision or a design limit, not by value),
  DUPLICATE (its mechanism already has a dead gate or test, or a later row tested it), LOW-VALUE
  (not worth a card: P(mech) under about 2% even if real, or failed F1/F2 with no waiver).

The arithmetic for the six rows with a number (Python's `math.erf`, inputs as in the table):
maturity-wall 1.85 / 1.08 (full / post-publication) -> P(mech) 0.09 / 0.018;
lending-standards 1.92 / 1.20 -> 0.10 / 0.023, and with two more countries' surveys (25
years, rho 0.5) 2.50 -> 0.24; month-end-bonds on one / three non-US markets 2.65 / 3.25 ->
0.30 / 0.52 (P(pick) 0.017 / 0.063); gold-platinum 0.63 -> 0.005; ecy-trend pooled 0.80 ->
0.008.

## Ranked table

Rank order: CARD-NEXT by value, then NEEDS-DATA, PARK, DUPLICATE, LOW-VALUE. The first 15
rows are the top 15. **Only 4 rows qualify as CARD-NEXT**, so ranks 5-15 are the best of the
others, not cards. "L" is the row's line in `ideas.md` on `main` e1ba0e5a.

| Rank | Idea (ideas.md line) | (a) Mechanism; gate and verdict | (b) Data | (c) Value: P(mech) / P(pick); N_eff | (d) Blockers | (e) Call |
|---:|---|---|---|---|---|---|
| 1 | Portuguese stock momentum 1900-1973 (L879) | Cross-sectional stock momentum (the stock leg of xs-century-1's style book, tested by a strategy, failed; bsv-bar-1 had momentum fail against trend). No gate. A new era and market | Open (CMVM, the Portuguese exchange files by Costa, Mata and Justino); held: 8 of 9 files under `manual-2026-12-08/x1/`; the method note for the foundational data is still missing (`x1-structure-1.md`) | 1-7% / at most 0.1% (the record's own arithmetic); N_eff about 10-25 | Survivorship: exits must be classed (the German database failed this check, `german-audit-1.md`). Stale prices: only a fifth of firm-weeks have a trade (`x1-structure-1.md`). Dividends only in the index-sample files. Literature check done (`lit-small-mkts-1.md`, merged while this lane ran: no published cross-sectional sort of these shares; proposed split 1926-1973 primary, 1901-1925 replication, which gives the replication data a kill-only pass needs). Kill-only by its sketch | CARD-NEXT (coverage audit first, card only if it passes) |
| 2 | `lending-standards` (L550; wide-32 V2) | Bank credit supply (Chava, Gallmeyer and Park 2015). As a premium it is W39/W38's (dead); as slow diffusion of a public survey it fails F1 strictly (`wide-44.md` lines 22-27), but `inputs-map-1.md` (line 83) lists it among the information inputs F1 filtered, so the F1 waiver applies (it is not in that map's class 8, survey expectations). No gate | Open: the US loan-officer survey from the Fed Board (a primary source the lane rules allow; the P8 copy is retired). Euro-area survey host refuses agents; BoE IADB refuses agents. Bank of Canada and Bank of Japan surveys (about 1999-2000 on): terms and robots not yet read | 10% (US 1990-2025) / 0.2%; 2.3% / 0.02% on post-publication years 2012-2025 only; 24% / 1% if two more countries' surveys can be read; N_eff about 15-25 (quarterly, persistent). t_pub about 3 over 1990-2011 `[memory]` | F1 waiver (the card states the channel). F2 with controls (banks tighten after falls). Release dates: SLOOS publication dates, not survey quarters. Without a second country, a kill-only pass cannot be replicated, and all seven earlier kill-only passes died at replication | CARD-NEXT (read the non-US survey terms first; US gate plus replication plan) |
| 3 | `maturity-wall` (L822; wide-50 P2) | Rollover risk (He and Xiong 2012): the short-term share of non-financial corporate debt as a premium. wide-50: "new; W38's if the cycle carries it". No gate. Related: Baker, Greenwood and Wurgler (2003) on debt maturity and bond returns `[memory]` | Open: Fed Board Z.1, quarterly 1952 on (primary; the record used the P8 copy, now retired). Vintages only from 2019 on P8; Fed Board release archive not checked | 9% / 0.2% (1952-2025, partly in published samples); 1.8% / 0.01% on 2001-2025; N_eff about 10-20 | Today's vintage only (revision look-ahead, as W77 carried it). Counter-cyclical: the cycle control (W38's dose) goes in the gate cell. No replication panel found | CARD-NEXT |
| 4 | `fraud-revelation` (L401; wide-24 Q8) | A trust shock that raises the equity premium (Giannetti and Wang 2016; Povel, Singh and Winton 2007). No gate. A new mechanism | Was parked because the SEC asks for a contact. **Unblocked**: the project contact in the private folder, as insider-tell-1 used it (lane rules, 21:15 UTC ruling). SEC litigation releases from about 1995 `[memory; check]`; the keyless DOJ list starts in 2009 | Not estimated (the papers measure participation, not index returns). wide-24's prior 0.5%. About 360 months, but frauds come out in busts (2001-02, 2008): few independent episodes | F1 pass (a). F2 with controls (frauds come out after falls). Dating: by release date, not by when the fraud happened | CARD-NEXT (low; the highest-scored new mechanism whose data are now reachable) |
| 5 | `month-end-bonds` (L193) | Month-end duration demand (index extension, rebalancing). Its dose form is W10 `extension-dose`, dead: the effect did not grow with the extension size (slope t 0.8, `ideas.md` L203). The calendar effect itself was never carded | US: all seen (TLT/IEF 2003-2025 t 4.3 / 5.4; US yields 1962-2003 read in wide-1). Unseen: LQD (moves with TLT, so little new information), the held-out year (12 month-ends), daily non-US government yields (missing; Japan's finance ministry, Bundesbank and BoE curves would need terms and robots checks, and BoE IADB refuses agents) | If non-US data exist: 30% (one market, 35 years) to 52% (three markets, rho 0.5) / 2-6%, at 0.5 x our own after-the-fact t. That haircut is generous for a post hoc cell. N_eff about 400 month-ends per market | Post hoc (found in wide-1). F1 fails strictly (calendar dates; the extension size is published). Nothing before 1990 in US yields. Survivorship: none | NEEDS-DATA |
| 6 | `crackdown-shock` (L389; wide-23 C2), with `sanctions-designation` (L462) | Unscheduled crypto enforcement (Auer and Claessens 2018). No gate | Missing: a hindsight-free dated list. Lead: OFAC SDN entries with digital-currency addresses (from about 2018), if per-entry dates can be read (robots and terms unchecked) | Not estimated. Two coins, about 8 years: data-value-1 class G-like, cleaner negatives at best | F1 pass (a). A list made from memory has selection bias | NEEDS-DATA |
| 7 | `turn-of-year-losers` (L215) | Tax-loss selling, the seen cell of W14 (dead) | Open (the 21 ETFs' prices are cached) | Power 8% at the lead's slope (`wide-8.md`) | Owner B3: **no freeze** (`owner-decisions.md` line 499). The January 2027 numbers may be printed as a description only | PARK |
| 8 | `ecy-tilt`, `ecy-trend` (L135, L138) | Valuation / real bond yield tilt; tested by a strategy (invest-1), parked; ecy-parts-1: the real bond yield carries it (dead as tested) | Held: the 11 data-long-3 economies' yields and BIS CPI; French country yields 1975 on (`data-long-4.md`) | 0.8% / 0 pooled over about 11 markets (N_eff about 2.2, 50 years; US out of sample z 1.29) | Queue 12(b) in `next-steps.md`. At most a cleaner negative that would close a parked lead | LOW-VALUE |
| 9 | `anomaly-time` (L422) | Anomaly returns concentrated after accounting releases (Bowles et al. 2024). Stock selection; no gate | Missing: firm-level release dates and fundamentals (not free) | Not estimated (data-value-1 class H) | Needs shorts (B7); not applicable to the six | PARK |
| 10 | `gold-platinum` (L446) | Cross-asset lead (Huang and Kilic 2019). Listed "dead on power" by survey-8, no gate | Held now: World Bank Pink Sheet monthly (CC BY 4.0, `data-long-3/worldbank/`), which removes survey-8's data blocker | 0.5% / 0: gold's price was fixed until about 1971, so no years before the paper's sample add anything; about 7 unseen years after it; one global dose | F2 fails for GLD, passes with controls for stocks | LOW-VALUE |
| 11 | `llm-trading-agent` (L79) | Language-model trading. No gate | - | Only a forward test counts (contaminated backtests) | Runner rule: no LLM in the daily runner (`AGENTS.md`); text input rule (lane rules, 00:25 UTC) | PARK |
| 12 | `fm-forward-log` (L146), `fm-fine-tune` (L145) | Pretrained time-series models (fm-1: no zero-shot signal) | Open models | Forward only; a year before any reading | GPU off limits (CPU cap); runner changes need a dry run and review | PARK |
| 13 | `german-mom-1871` (L878) | As rank 1 | Open data, but the audit failed | - | **NO-GO** (`german-audit-1.md`: almost no exits recorded) | PARK |
| 14 | `crypto-carry` (L84), `ls-premium`/`ls-funding` (L133), `w1, w2, w4, f30` (L168), `carry-complement` (L319) | Funding carry (carry-2, carry-3: failed the held-out year; `band` spent it); W84 `leverage-load` (perp funding) dead | Held (funding history from 2020) | Crypto, about 6 years: data-value-1 G1, NEITHER | Owner B6: no perpetual futures in the paper gym (`owner-decisions.md`); held-out year spent | PARK |
| 15 | `fomc-bond-drift` (L241) | FOMC-calendar drift. The class is closed for daily outcomes (W105, W109, W110 dead) | Held (FOMC dates cached) | No honest train test (the paper's sample covers all of our train years) | Forward descriptive only | PARK |
| 16 | `commodity-currency` (L447) | Slow diffusion of commodity prices into FX. No gate | Not on the six; no currencies in the gym | - | B7 (cross-section needs shorts) | PARK |
| 17 | `xs-value-real` (L92) | Country value and carry. Tested: fx-value-real-1 (#197, kill rules; "do not redo"), bsv-bar-1 (#416: 28 global premia fail at the pick bar), aqr-century-bar-1 (#421) | Held (`data-long-4.md`) | - | Done in other words | DUPLICATE |
| 18 | `vol-shift` (L93) | Volatility switch: `vol-calm` (baseline, worse), own-vol (#110, #142, #159), `vol-target-extremes` dead on power | Held | - | F2 fails (a transform of the price path) | DUPLICATE |
| 19 | `volume-screen` (L195) | Own trading volume as an input: **done** by volume-1 (PR #41, merged; `micro-1.md` line 6: under the weekly IC of about 0.05) | Held | - | The row was never updated | DUPLICATE |
| 20 | `coin-top-exit` (L318) | Coin-top exits: **done** by cointop-1 (`cointop-1.md`: no rule passes; held-out year unspent) | Held | - | The row was never updated | DUPLICATE |
| 21 | `month-end-stock-bounce` (L194) | Rebalancing flow: `rebalance-pressure` (dead), `rebalance-threshold` (L445, dead on F1/F2) | Held | - | Post hoc; F2 (the dose is trailing stock-bond returns) | DUPLICATE |
| 22 | `snapshot-shrink` (L201, wide-4 W8, never gated) | Quarter-end balance-sheet snapshots: an anatomy cell of rank 5, descriptive only by its own row | Held | - | Sits on the post hoc month-end bond rally | DUPLICATE (fold into rank 5) |
| 23 | `fatigue-damage` (L200, W7, never gated) | Collapses into `dip-rsi2` (dead) and P4 (own row) | Held | - | Score 2 (`wide-5.md`) | DUPLICATE |
| 24 | `ts-value` (L258) | Dividend-yield timing: `ts-carry` (dead), `cape-tilt`/`real-tilt` dead, ecy (rank 8); Welch and Goyal | Held | - | Prior under 1% (own row) | DUPLICATE |
| 25 | `fast-reentry` (L286) | Trend re-entry: tested out of universe (`fast-reentry.md`, falls; pooled-1 +0.018, z 0.47) | Held | - | Held-out year unspent, but nothing to spend it on | DUPLICATE |
| 26 | `patent-surge` (L482) | **Gated as W50** (patent-gate-1, dead; `ideas.md` L528 section) | - | - | Stale row | DUPLICATE |
| 27 | `deficit-premium` (L549) | **Gated as W57** (wide-33, wrong sign, dead) | - | - | Stale row | DUPLICATE |
| 28 | `public-capital` (L821) | **Gated as W102** (wide-61, dead; `ideas.md` L859) | - | - | Stale row | DUPLICATE |
| 29 | `dealer-cushion` (L834) | **Gated as W88** (wide-54, W9's mechanism, dead; `SUMMARY.md` line 462) | - | - | Stale row | DUPLICATE |
| 30 | `wide-52-open-set` (L811) | M3 `basis-load` **gated as W87** (dead, W22's mechanism; `ideas.md` L833). M7 `position-concentration` is crowding, W85's class (W22's mechanism, dead). M5, M13, M11 parked on data | Held (positioning reports) | - | - | DUPLICATE |
| 31 | `credit-boom-leverage` (L441) | Credit boom: W68 (world breadth) dead; W53, W54 (credit panels) dead, each killed or failed | Held (JST, BIS) | - | Unseen years only 2016-2025 | DUPLICATE |
| 32 | `debt-maturity-supply / bill-share` (L846) | Duration supply: W91 `duration-sink` (dead; its own row says a gate "would test W91's mechanism again") | Open (Treasury) | - | - | DUPLICATE |
| 33 | `dealer-leverage` (L442) | Broker-dealer balance sheets: W99 (killed by R99), W100 dead; wide-60 S4 put the asset-growth form under W99 | Z.1 open (P8 copy retired) | Dead on power by survey-8 | F2 with controls | DUPLICATE |
| 34 | `dealer-treasury-position` (L444), `dealer-repo-strain` (L627) | The term spread with a minus sign (`yield-curve`, `ts-carry`); repo strain "do not reopen" (own row) | - | - | - | DUPLICATE |
| 35 | `margin-leverage` (L503) | Margin debt: W33 `margin-susceptibles` (Z.1 broker receivables, dead) | Missing: the brokerage regulator's statistics (not obtained, lane rules 00:25 UTC) | - | F2 weak (margin debt moves with prices) | DUPLICATE |
| 36 | `underwriting-cycle`, `order-bullwhip`, `bottleneck-minimum` (L789) | W39's, W48's mechanisms (dead); M5's sign unclear (W36 / W32) | Partly (BLS now reachable with the project contact) | - | - | DUPLICATE |
| 37 | `petro-recycling` (L220) | Oil as a dose: `oil` rule dead; `oil_13w` flat (info-1, slow-1) | Held | - | Own row: "seen and killed in other words" | DUPLICATE |
| 38 | `mass-casualty-mood` (L226) | Mood shocks: W18, W31 dead | Terms unclear | - | Own row: P1 renamed | DUPLICATE |
| 39 | `monsoon-gold` (L349) | W13 `festival-gold` (dead) | - | Fails the flow-size check by orders of magnitude | - | DUPLICATE |
| 40 | `river-freight` (L365), `freight-gauge` (L377) | Food and inflation channel W32/R32 dead; output-gap premium W36/R36 dead | Open (USGS) | - | Fails its own size check | DUPLICATE |
| 41 | `heat-yield`, `livestock-heat` (L472) | W43 `drought-food-margin` (dead) | GHCN-daily, several GB | - | - | DUPLICATE |
| 42 | `fragmentation-premium` (L459) | Political-uncertainty premium: W27, W41 dead (and W111/R111 under W27) | ParlGov (CC0) | - | - | DUPLICATE |
| 43 | `rebalance-threshold` (L445), `principal-portfolios` (L449), `spectral-trend` (L419) | `rebalance-pressure`; `xtsmom`/`contagion-catchup`; `trend-where-it-pays`/`trend-tune` (all dead) | - | - | F1/F2 | DUPLICATE |
| 44 | `wide-51-filtered-set` (L801) | Seven are tested mechanisms in other words (W24, W77, W45, W44/W80, W48, W51/W54); one F1, two F2 | - | - | - | DUPLICATE |
| 45 | `wide-57-low-set` (L850) | W61's mechanism; `omori-clock` (dead); W22 | P10 frozen | - | - | DUPLICATE |
| 46 | `wide-58-screened-set` (L854) | W96's; S4 and S5 done as W108 and W107 (dead); W23's | - | - | - | DUPLICATE |
| 47 | `wide-59-screened-set` (L857) | W97 argues against S3; W36, W46, W72 for the rest; S9 F1 | - | - | - | DUPLICATE |
| 48 | `wide-60-screened-set` (L863) | W99, W51/W54/W68, W36; S5 W9/W88; S6 look-ahead | - | - | - | DUPLICATE |
| 49 | `wide-61-screened-set` (L860) | W48, W36/W38, W30; short or back-filled series | - | - | - | DUPLICATE |
| 50 | `bankruptcy-filings` (L515) | Failure waves: W26 `failure-premium` (bank failures, wrong sign) | Missing: no script-readable monthly series | - | - | DUPLICATE |
| 51 | `fomc-dissent` (L221) | Committee dissent: the FOMC text and policy class is closed (W105, W109, W110) | Held | Power 0 (own row) | - | LOW-VALUE |
| 52 | `payday-inflow` (L199, wide-4 W6) | Payday flows into stocks. **Never gated** (`wide-5.md` lines 33-35: listed, scored 4; no `tries.md` row), although `inputs-map-1.md` line 70 lists W6 among tested flows | Held | Prior 1% (own row) | F1: paydays are calendar dates with no measured dose | LOW-VALUE |
| 53 | `tidal-trigger` (L198, W5, never gated) | Calendar flows that matter only under dealer stress | Held | Prior 1-2% (`wide-5.md`) | Needs a calendar no one has looked at; every candidate calendar is already seen | LOW-VALUE |
| 54 | `beige-book-tone` (L461) | Central-bank text. FOMC text is closed (W110); the Beige Book is the untested part of `inputs-map-1.md` class 6 | Open (Fed Board) | Not estimated; about 340 events; score 3 | F1 waiver applies; the backward-shift lesson (`protocol.md` lesson note) | LOW-VALUE |
| 55 | `trend-after-drawdown` (L418) | Strategy-level reversal of trend | Held (century trend series, aqr-century-bar-1) | About 3 live episodes; kill-only | F2 fails (the dose is the strategy's own return) | LOW-VALUE |
| 56 | `factor-zoo-timing` (L414), `vol-target-timing` (L415), `vol-target-extremes` (L416), `trend-barbell` (L417) | Price-path doses; dead on power (survey-7b) | Held | Cannot reach the pooled +0.18 (own rows) | F2 fails | LOW-VALUE |
| 57 | `intermediary-capital-ratio` (L443), `ml-macro-bonds` (L448) | A transform of bank share prices; ML on macro (`ml-*`, `slow-1` dead) | P8 retired | Dead on power | F2; look-ahead (corrigendum) | LOW-VALUE |
| 58 | `long-vol-premium` (L420), `anomaly-market-timing` (L421) | Long-volatility factor; anomaly-based market timing | Needs options (B6/B7) | Dead in the literature (live tail funds; Cakici et al. 2024) | - | LOW-VALUE |
| 59 | `jackpot-substitution` (L224), `jackpot-speculation` (L514) | Lottery substitution | Missing (no keyless jackpot history) | Expected t near 0 (own row); index reach 0 | - | LOW-VALUE |
| 60 | `approval-mood` (L493) | Approval as national mood; premium W27/W41 dead | Missing: the only keyless archive found disallows AI agents | - | F2 weak | LOW-VALUE |
| 61 | `fund-flows` (L516) | Fund flows | Private P7 (2024 on only) | - | Flows chase returns (F2) | LOW-VALUE |
| 62 | `rate-distortion-attention` (L378) | News pressure | Not keyless | Effects on retail volume, not index returns | - | LOW-VALUE |
| 63 | `quake-supply-spillover` (L400) | Supply-network spillover; first link W40 dead | Weights not keyless | Power 0 (a handful of hub quakes) | - | LOW-VALUE |
| 64 | `volcanic-veil` (L364), `pdo-regime` (L366) | Climate regimes; food (W32) and ENSO (W19) channels dead | Open | 4-6 episodes | - | LOW-VALUE |
| 65 | `scotus-business`, `flu-absenteeism`, `news-novelty` (L390), `fed-research-tone` (L483) | Cause 0 or narrative (W34; news count W111/R111 dead) | Partly | - | - | LOW-VALUE |
| 66 | `dev-activity` (L460), `coin-resuspension` (L823), `wide-53-low-set` (L835) | On-chain crypto | Coin-age data missing from the free vendor tier | Two coins: data-value-1 G1, NEITHER | Cause 0; F2 with controls | LOW-VALUE |
| 67 | `stablecoin-resource` (L189), `validator-queue` (L191), `token-unlocks` (L192) | Crypto supply | Partly paid | Two cycles | F2 (W21) / F1 (published schedules) | LOW-VALUE |
| 68 | `lppls-bubble` (L80), `hurst-entropy-gate` (L81), `signature-leadlag` (L82) | Price-path doses | Held | - | F2 fails (`wide-11.md` line 72) | LOW-VALUE |
| 69 | `wide-49-parked-set` (L790), `wide-50-parked-set` (L824), `wide-55-parked-set` (L847) | Mostly tested classes (W24, W46, W27, W73, W68, W48); refinery flows from 2012; no keyless warehouse history | Partly | Scores 2-3 | - | LOW-VALUE |
| 70 | `wide-62-screened-set` (L866) | Survey forms: W24/W103 spent; Livingston dropped by the lead (fails F2, stale base); S8 34 surveys | Open (Philadelphia Fed) | Power | F1/F2 | LOW-VALUE |
| 71 | `forecaster-switching` (L788, L820) | Livingston forecasts; `return-expectations` dropped by the lead (fails F2, as in rank 70) | Open | - | F2 not waived | LOW-VALUE |
| 72 | `carbon-cost`, `terms-of-trade` (L551, L552) | Public prices read as news | Open | - | F1 (filtered before the waiver; the waiver is not retroactive) | LOW-VALUE |
| 73 | Filtered sets: `refund-filtered-set` (L222), `wide-20-filtered-set` (L229), `smoke-cognition`... (L350), `adaptive-radiation`... (L351), `harvest-cash` (L352), `wide-21`..`wide-31-filtered-set` (L367, L380, L391, L403, L463, L473, L484, L494, L504, L526), `wide-49`/`wide-50`/`wide-52`/`wide-53`/`wide-55`/`wide-57-filtered-set` (L791, L825, L812, L836, L848, L851) | Each item's reason is in its row (F1 calendar or announced; F2 price path; power; reach; dead class) | Various | - | F1 waiver is not retroactive; F2 not waived | LOW-VALUE |

Rows left out because a later row or record shows them tested: `ensemble-tsmom` (L90,
superseded), `vm-style-book` (L413, tested as vm-style-1, #179), and the halving and
kill-only rows (all killed).

## Stale rows and one record error (for the next summary lane; rows not edited)

- Rows that still read `new` or `parked` although a later gate or test covers them:
  `patent-surge` L482 (W50), `deficit-premium` L549 (W57), `public-capital` L821 (W102),
  `dealer-cushion` L834 (W88), `wide-52-open-set` M3 L811 (W87), `coin-top-exit` L318
  (cointop-1), `volume-screen` L195 (volume-1, #41).
- `inputs-map-1.md` line 70 lists "W6 payday inflows" among the tested flows. No gate record
  exists: `wide-5.md` lines 33-35 list W5-W8 as scored and untested, `tries.md` has no
  `payday`, `tidal`, `snapshot` or `fatigue` row, and no `gate-null.md` count names W5-W8. W5-W8
  are ids given to listed ideas, not gates (W4 was not checked here).
- `gold-platinum`'s data blocker (Pink Sheet "403 to scripts", `survey-8.md` line 188) is gone:
  the browser download is on disk. Its power verdict stands, because gold's fixed price before
  about 1971 adds no pre-sample years.
- `fraud-revelation`'s data blocker (the SEC contact) is gone under the 21:15 UTC contact
  ruling.

## What the next run should test first, and why

First, the **Portuguese coverage audit** (the momentum sketch at `ideas.md` L879). It computes no return. It checks
whether firms that left the list had a trade or quote in their last weeks, how long prices sat
unchanged, and whether share lines can be mapped. It is the only row in `ideas.md` that sits in
data-value-1's strongest class, a new era no published signal was fitted on. The data are open
and already on disk. A failed audit parks it cheaply, as the German one was parked. If it
passes, the momentum card runs as a kill-only test with its own replication years (1926-1973
primary, 1901-1925 replication, as `lit-small-mkts-1.md` proposes); its value is as one more
independent era to pool.

Second, a **data check, not a card**, for the two rows whose value depends on reading one more
source. (i) Are the Bank of Canada and Bank of Japan loan-officer survey files open to scripts
under their terms? If yes, `lending-standards` becomes a US gate with a ready replication (about
24% at the mechanism bar if the published effect is half real). If no, the US gate alone is
about 10%, and its kill-only pass could never be replicated. (ii) Does any central bank or
finance ministry publish daily government-bond yields under terms that allow our use?
`month-end-bonds` is the only row whose plausible-top effect gives better than even odds at the
mechanism bar (30-52%). That number rests on a post hoc US estimate, though, and on the
unshown assumption that the US month-end demand also exists abroad. Treat it as a long shot
with high power, not a likely pass.

Then `maturity-wall` (Fed Board Z.1, about 9%, today's vintage only) and `fraud-revelation`
(new mechanism, data now reachable, prior 0.5%).

Nothing else in the list is worth a card before the data-value-1 classes that are not ideas
rows: the P1 stocks and bonds, and P19 once its files are on disk. Seven earlier kill-only
passes all died at replication. So a card whose replication data do not exist yet should say
on its face that a pass would decide nothing.
