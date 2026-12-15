# Research records: plain-language index

One row per lane record in `research/` (not cards, results, reviews, lib or notes; not the
ledgers `SUMMARY.md`, `tries.md`, `gate-null.md`, `ideas.md`, `protocol.md`, `pr-map.md`,
`owner-decisions.md`). Built by lane `records-index-1` on 2026-12-08 from each record's own
title and answer section; 322 records (350 after summary-30's rows of the same day, 360 after summary-31's, 370 after summary-32's, 371 after per-market-ir-1's, 372 after p8-slip-2's, 373 after tally-11-open's, 400 after summary-33's, 401 after held-rows-rebuild-1's, 402 after held-rows-rebuild-2's, 403 after ci-speed-3's, 433 after index-rows-1's, 443 after summary-35's). Where a record is unclear the row says "see record".
Private sources appear only by their ids (P1, P8, P10, P15, X1). The record itself is always the
authority: a row is a pointer, not a result.

**Columns.** Date: the day the record first landed in git (`git log --diff-filter=A`). Gate: the
gate ids the lane ran (W = first gate, R = replication); see `gate-null.md` for every gate's numbers.
PR: the lane's own pull request; "(c)" means that PR was closed unmerged and the record reached
`main` through another PR (most through the research archive, #118).

**Verdict words.**

- **pass**: the card's own claim held (often a narrow or descriptive claim). A pass is not a new
  pick: no strategy in this index has cleared the project bar, and every kill-only gate pass was
  killed by its replication (those rows read "killed").
- **fail**: did not meet the bar the card set before the run.
- **killed**: a card's kill rule fired, or a first (kill-only) pass was killed by its replication.
- **data**: a descriptive finding, a survey or data gathered; no pass/fail claim.
- **tool**: a method, rule, code or bookkeeping change built or checked.
- **parked**: stopped for lack of usable data; may reopen.
- **open**: undecided (too few events, a weak test, or a kill-only score that did not contradict).

Counts in this index: 149 data, 148 fail, 86 tool, 32 killed, 12 pass, 10 open, 6 parked.

## Themes

- [Trend and timing](#trend-and-timing) (98)
- [Cross-section premia](#cross-section-premia) (15)
- [Macro, policy and other non-price inputs](#macro-policy-and-other-non-price-inputs) (113)
- [Text and news](#text-and-news) (8)
- [Old and historical markets](#old-and-historical-markets) (32)
- [Data surveys](#data-surveys) (41)
- [Engineering and rules](#engineering-and-rules) (136)

## Trend and timing

Rules on the live book: the 12-month trend rule, its variants, crash insurance, sizing (own-vol, caps), coins, learned models and screens of price inputs.

| Record | Date | What it asked | What it found | Verdict | Gate | PR |
|---|---|---|---|---|---|---|
| [risk-map](risk-map.md) | 2026-11-12 | How big a drop and how much crypto go with each level of growth for the trend rule and its variants? | Every step up in growth came with a deeper drop; three presets, none of them skill. | data | - | #9 |
| [breadth-1](breadth-1.md) | 2026-11-13 | Do weak signals pay on a wide book or at a higher frequency? | One coin-book turnover tilt passed the card's bar, but plain trend on one coin did about as well, and it did not survive dsr-1's project-wide correction; frequency helped nowhere. | pass | - | #22 |
| [fm-1](fm-1.md) | 2026-11-13 | Do time-series foundation models know anything the trend rule does not? | No: their early edge was recall of pretraining years; on unseen years it vanishes. | fail | - | #25 |
| [ideas-1](ideas-1.md) | 2026-11-13 | Do eight popular retail trading rules beat the plain 12-month trend rule? | None of the eight does. | fail | - | #20 |
| [info-1](info-1.md) | 2026-11-13 | Do 23 inputs the trend rule lacks (positioning, options, crypto derivatives and others) forecast the week? | None reaches the useful level, in sample or walk-forward. | fail | - | #21 |
| [rl-1](rl-1.md) | 2026-11-13 | Can a reinforcement-learning agent beat the trend rule out of sample? | No: all five agents and all 50 seeds lose to it. | fail | - | #17 |
| [rl-2](rl-2.md) | 2026-11-13 | Can an agent that may only adjust the trend rule add to it? | Constraining it stopped losses but added nothing; all four fail. | fail | - | #18 |
| [rl-3](rl-3.md) | 2026-11-13 | Is the limit the inputs or the learner (planted-signal control)? | The learner misses weaker planted signals, but the inputs are the bigger limit: none comes near a useful level. | data | - | #19 |
| [short-1](short-1.md) | 2026-11-13 | Would a short side on crypto perpetuals add a gain worth its risk? | No variant passed; going short in downtrends lost. | fail | - | #23 |
| [rl-4](rl-4.md) | 2026-11-17 | Can any learner pass the planted-signal gate? | A lasso passes it; no RL variant does; the lasso then finds nothing usable on the perpetuals book. | fail | - | #38 |
| [coin-cap](coin-cap.md) | 2026-11-18 | Does capping the combined coin weight inside the trend rule help? | Caps tie on worst loss (set by 2000-02); the weekly coin stop does most for coin crashes. | data | - | #49 (c) |
| [coin-cap-verdict](coin-cap-verdict.md) | 2026-11-18 | Is any coin risk control worth adding, and which? | If one is wanted, the weekly coin stop; it is a risk preference, not a proven rule. | data | - | #69 (c) |
| [cointop-1](cointop-1.md) | 2026-11-18 | Does a coin-top exit learned on 100 coins improve the coin slots? | It cuts losses but adds nothing to Sharpe: a smaller position, not a better rule. | fail | - | #40 (c) |
| [combo-1](combo-1.md) | 2026-11-18 | Where do the credible models fail, and do two that fail apart beat the trend rule together? | Both blends are dead by the card; nothing wins both the fast fall and the turn. | killed | - | #70 |
| [combo-2](combo-2.md) | 2026-11-18 | Does combo-1 change with T-bill cash, and with a partner for joint stock-bond falls? | No verdict changes; both blends still fail. | fail | - | #75 |
| [deep-1](deep-1.md) | 2026-11-18 | Where do the tested models fail, and does any combination beat the trend rule? | No combination does: they are the same six assets at different sizes and lose in the same weeks. | fail | - | #36 |
| [eu-1](eu-1.md) | 2026-11-18 | Does the trend rule keep its character on European funds seen in euros? | Character holds: similar Sharpe, smaller worst loss than holding. | pass | - | #59 (c) |
| [eu-2](eu-2.md) | 2026-11-18 | What do per-order fees, book size and a currency hedge do to the trend rule in a small euro book? | Fixed fees matter a lot without coins; minimum book sizes per fee tier given. | data | - | #62 (c) |
| [eu-3](eu-3.md) | 2026-11-18 | Can a slower clock or fewer slots cut orders in a small coin-free euro book without changing the rule? | No: every variant that cuts orders a lot changes the rule. | fail | - | #63 (c) |
| [eu-4](eu-4.md) | 2026-11-18 | Can whipsaw reducers cut fees while keeping the rule? | They cut orders but deepen the worst drawdown past the bar. | fail | - | #68 (c) |
| [eu-5](eu-5.md) | 2026-11-18 | Does cutting only drift top-ups reduce orders without changing the rule? | Yes: a 5/25 band keeps the rule's behaviour and cuts orders about 30 to 21 a year. | pass | - | #73 (c) |
| [eu-6](eu-6.md) | 2026-11-18 | Should a small coin-free euro book run trend at all? | Trend is insurance paid for, not a better investment, on that book. | data | - | #77 (c) |
| [eu-7](eu-7.md) | 2026-11-18 | Can trend's crash insurance be kept while applying it in fewer places? | No: the insurance comes from where trend is applied; no variant passes. | fail | - | #80 (c) |
| [eu-8](eu-8.md) | 2026-11-18 | Do cash interest and a stocks-plus-long-bond variant change which rule fits which investor? | Cash interest shrinks trend's cost; the stocks-and-bonds variant fails narrowly. | fail | - | #85 (c) |
| [evo-1](evo-1.md) | 2026-11-18 | Can an evolutionary search find a trading rule that survives an honest correction? | Stopped: the search cannot find a planted rule at any setting. | killed | - | #44 |
| [evo-2](evo-2.md) | 2026-11-18 | Does a narrower evolved-rule search find a calibrated planted rule? | It finds the plant in 1 of 3 fresh worlds (needs 2); stopped before any real data. | fail | - | #58 (c) |
| [gsy-1](gsy-1.md) | 2026-11-18 | Does a 'Bubbles for Fama' run-up flag improve the trend rule? | The warning is real, but as an exit it adds almost nothing (weak pass on the letter; did not survive dsr-1's project-wide correction). | pass | - | #55 (c) |
| [insure-1](insure-1.md) | 2026-11-18 | Is 'trend is crash insurance' statistically solid on US stocks since 1927, and what does it cost? | The insurance is real and is timing, but it cost about as much growth as it saved and fails in fast crashes. | pass | - | #87 (c) |
| [insure-2](insure-2.md) | 2026-11-18 | Is trend's insurance cheaper than holding less, per era and outside the US? | Yes, robustly, but not free: since 2002 it cost 1.3-1.5 log points of growth per point of loss avoided. | pass | - | #90 (c) |
| [ls-trend-1](ls-trend-1.md) | 2026-11-18 | Is the missing crisis alpha the missing short side and the narrow universe? | Yes: long-short on a wide 34-ETF book reproduces the crash gains; both pieces are needed. | data | - | #83 |
| [ls-trend-2](ls-trend-2.md) | 2026-11-18 | Does adding the wide long-short trend book to the trend rule at gross 1 help? | A risk choice, not an edge. | fail | - | #89 |
| [micro-1](micro-1.md) | 2026-11-18 | Do minute-bar features forecast the coming week? | No: none of six does. | fail | - | #46 |
| [month-end-bonds](month-end-bonds.md) | 2026-11-18 | Does wide-1's post-hoc month-end bond pattern hold in a clean test? | Not replicated by the pre-set bar. | fail | - | #45 |
| [rl-5](rl-5.md) | 2026-11-18 | Does a lasso on perpetuals inputs, screened by return spread, find anything? | No input cleared the screen, so no model was trained. | fail | - | #42 (c) |
| [rl-6](rl-6.md) | 2026-11-18 | Can a slower carry be detected by a learner, and should the RL line close? | Closed: no learner or input beats the plain rules; the limit is the number of independent bets. | fail | - | #52 (c) |
| [rp-1](rp-1.md) | 2026-11-18 | Why did the where-vol book lose more than live risk-parity funds in 2022? | It is not a risk-parity book; its 2022 gap is mostly the coins. | data | - | #86 |
| [slow-1](slow-1.md) | 2026-11-18 | Do the inputs forecast at 4 and 13 weeks where they failed at one week? | No: none of 49 inputs passes at either horizon. | fail | - | #35 |
| [survey-3](survey-3.md) | 2026-11-18 | Does cross-asset time-series momentum (survey-2's second pick) beat the trend rule? | Fails train, every variant. | fail | - | #64 |
| [trend-tune](trend-tune.md) | 2026-11-18 | What earns the 12-month trend rule its money, and does honest tuning beat it? | Tuning does not help (12 months stays); the rule pays on stocks by sitting out long bear markets and hands much back by returning late. | fail | - | #34 |
| [trend-where](trend-where.md) | 2026-11-18 | Does keeping the trend filter only where it buys calm beat using it everywhere? | A tie, slightly ahead but not provably; the live rule stays. | fail | - | #43 (c) |
| [volume-1](volume-1.md) | 2026-11-18 | Does the six assets' own trading volume forecast the coming week? | No feature does. | fail | - | #41 |
| [wide-1](wide-1.md) | 2026-11-18 | Do four new hypotheses from other fields beat the trend rule? | All four fail; two leave a faint trace too small to trade. | fail | - | #33 |
| [wide-2](wide-2.md) | 2026-11-18 | Do trend age, patch-leaving or crowded-trend ideas improve the trend rule? | Waiting before trusting a new trend makes it worse, behind in all five eras. | fail | - | #47 |
| [wide-3](wide-3.md) | 2026-11-18 | Do three more cross-field mechanisms beat the trend rule? | All three fail. | fail | - | #54 |
| [wide-4](wide-4.md) | 2026-11-18 | Do the tax-date reserve drain and other new mechanisms beat the trend rule? | Both tested ideas fail. | fail | - | #57 |
| [bear-legs](bear-legs.md) | 2026-11-19 | How do multi-leg bear markets drive the price of trend insurance? | Most 25% falls come in legs; no observable told a bear rally from the bottom, so the late buy-back is the insurance's price. | data | - | #103 (c) |
| [diversifier-1](diversifier-1.md) | 2026-11-19 | Does a merger-arbitrage slot next to the trend rule lower risk? | Preferred on risk by the card, but only by holding less; a T-bill slot does nearly the same. | data | - | #95 |
| [fast-reentry](fast-reentry.md) | 2026-11-19 | Does returning sooner after the low keep more of trend's insurance? | In between: it wins back much of the rebound but pays in the fall itself. | data | - | #94 (c) |
| [risk-menu](risk-menu.md) | 2026-11-19 | Which risk dial (fixed shares, own-vol sizing, blends, holding, 60/40) suits which worry, on one footing? | A menu of picks per worry; no dial is provably better on return per risk. | data | - | #101 |
| [short-sleeve](short-sleeve.md) | 2026-11-19 | Does a small downtrend short in US stock ETFs next to the trend rule add edge or insurance? | No edge, and not insurance by the card's rule. | fail | - | #99 |
| [survey-7](survey-7.md) | 2026-11-19 | Does same-calendar-month seasonality pass an event-study gate? | No: t 0.19, rank 31 of 41. | fail | - | #97 |
| [vol-timing](vol-timing.md) | 2026-11-19 | Is ls-trend-2's control just volatility timing of the trend rule? | Covered by the existing trend-vol idea; no new card. | data | - | #98 |
| [breadth-book-1](breadth-book-1.md) | 2026-11-24 | Does a broader long-only universe raise the trend rule's Sharpe? | No: more markets made it worse. | fail | - | #143 |
| [coin-drift-1](coin-drift-1.md) | 2026-11-24 | Does letting held coin slots drift help, checked on about 90 coins? | The drift band fails its main test; the gain is mostly costs saved. | fail | - | #157 |
| [e4-anatomy-1](e4-anatomy-1.md) | 2026-11-24 | Where does e4's lead over the trend rule come from? | From the year after a market's low: its faster legs buy back earlier. | data | - | #168 |
| [gap-2002-1](gap-2002-1.md) | 2026-11-24 | How far does the trend rule trail holding since 2002, per series, and why? | The gap splits into fall, rebound lag and calm drag per series. | data | - | #162 |
| [halving-2](halving-2.md) | 2026-11-24 | Does the bitcoin halving-phase rule transfer to other halving coins? | No: it works only with bitcoin's own dates (bitcoin beta). | fail | - | #137 |
| [hedge-books-1](hedge-books-1.md) | 2026-11-24 | Does an online allocator (Hedge) across 16 existing books beat the trend rule? | No: it misses the bar and trails an equal split. | fail | - | #175 |
| [insure-3](insure-3.md) | 2026-11-24 | Is trend cheaper or dearer crash insurance than buying puts (1986-2025)? | Much cheaper in total and in slow bears; puts were better in the two fast crashes. | data | - | #160 |
| [insure-4](insure-4.md) | 2026-11-24 | Does holding put protection only while trend is in the market help? | Worse than the trend rule on Sharpe, though it adds fast-crash cover. | fail | - | #165 |
| [iv-call-1](iv-call-1.md) | 2026-11-24 | Does a call on the US equity implied-volatility index (P10 a) cover trend's fast crashes at a fair cost? | Best cover tested, but it did not pay for itself; it rests on one crash (2020). | fail | - | #167 |
| [lagcost-1](lagcost-1.md) | 2026-11-24 | What does execution lag cost each live paper book? | Gains from an earlier run are below the +0.10 asked and include zero; no change. | fail | - | #144 |
| [ownvol-anatomy-1](ownvol-anatomy-1.md) | 2026-11-24 | Where does own-vol's lead over the trend rule come from? | Risk removal in wild spells, not holding less and not the leverage effect. | data | - | #172 |
| [pooled-1](pooled-1.md) | 2026-11-24 | Are eight near-miss trend variants a small real edge, pooled over 41 markets? | None shown; two killed, two (e4, own-vol at 70%) stay open with a positive lean. | open | - | #142 |
| [pooled-2](pooled-2.md) | 2026-11-24 | Do e4 and own-vol at 70% beat the trend rule outside equities? | Own-vol is killed by the card; e4 stays open only because the test cannot see small edges. | killed | - | #159 |
| [seasonal-1](seasonal-1.md) | 2026-11-24 | Does same-calendar-month seasonality pay on long histories? | Dead: it lost to holding and, as an overlay, to the trend rule. | fail | - | #148 |
| [turbulence-1](turbulence-1.md) | 2026-11-24 | Does financial turbulence add anything over a volatility trigger as a crash overlay? | No: it is a volatility trigger in disguise; the line closes. | fail | - | #134 |
| [wide-16](wide-16.md) | 2026-11-24 | Can ideas on building and sizing the book from other fields pass, on a design that can pass? | Both fail the project bar. | fail | - | #145 |
| [wide-18](wide-18.md) | 2026-11-24 | Do ideas from physics, signal processing and control improve the trend rule? | Both fail; the volume clock is worse where it was meant to help. | fail | - | #169 |
| [wide-19](wide-19.md) | 2026-11-24 | Do ideas from meteorology, actuarial science and operations research improve the trend rule? | Both fail the card's bar. | fail | - | #173 |
| [asset-ledger-1](asset-ledger-1.md) | 2026-11-25 | What does trend timing buy and cost, per live asset? | It about paid for itself on US stocks over the long record; not on bonds, gold or coins. | data | - | #214 |
| [breadth-anatomy-1](breadth-anatomy-1.md) | 2026-11-25 | Why does a broader trend book have a lower Sharpe? | The added markets have a low trend Sharpe, not a high correlation. | data | - | #180 |
| [calm-drag-1](calm-drag-1.md) | 2026-11-25 | What is the trend rule's calm-market drag made of? | Not costs and not late buy-backs after real falls; the split is shown per series. | data | - | #203 |
| [coin-drift-2](coin-drift-2.md) | 2026-11-25 | Does wide-16's coin drift band hold on six coins and years it never saw? | No: behind the trend rule; killed by the card. | killed | - | #190 |
| [omori-1](omori-1.md) | 2026-11-25 | Does an aftershock-clock buy-back rule help the trend rule? | Not run: killed in step 1 as an already tested record in other words. | killed | - | #187 |
| [reentry-reconcile-1](reentry-reconcile-1.md) | 2026-11-25 | Why does e4 gain after the low when faster re-entry rules did not? | Per fall its buy-back leaks like the old rules; in Sharpe its graded smaller buy-back carries most of its lead. | data | - | #178 |
| [rev-costloss-1](rev-costloss-1.md) | 2026-11-25 | How good is the trend rule's exit as a crash warning? | A real but narrow warning: skill on US stocks, useful only for some cost/loss ratios. | data | - | #182 |
| [rl-7](rl-7.md) | 2026-11-25 | Does a small learned policy beat the trend rule on about 50,000 market-months? | No: +0.016 Sharpe a market, z 0.46. | fail | - | #209 |
| [tick-tier-1](tick-tier-1.md) | 2026-11-25 | Did 12-month trend break after 2009 on stock indices and currencies but not bonds? | Inconclusive by the deciding statistic; trend's Sharpe fell in all classes. | open | - | #181 |
| [calm-drag-2](calm-drag-2.md) | 2026-12-02 | Are returns worse after fast-volatility spikes, and does a trend-gated fast cap help? | Returns are not worse after spikes; the gated cap dies on the card. | killed | - | #269 |
| [commod-flip-1](commod-flip-1.md) | 2026-12-02 | Why does the re-entry phase flip sign on commodities and commodity currencies? | None of the carded mechanisms explains the flip. | data | - | #297 |
| [conformal-1](conformal-1.md) | 2026-12-02 | Does an adaptive-conformal loss cap beat own-vol sizing? | Dead by the card's kill rule. | killed | - | #251 |
| [fastcap-1](fastcap-1.md) | 2026-12-02 | Does a fast daily risk forecast as a loss cap beat slow own-vol? | Dead by the kill rule, for both forecasts. | killed | - | #253 |
| [fastcap-stocks-1](fastcap-stocks-1.md) | 2026-12-02 | Do the fast cap and the re-share timetable work on single stock markets, pooled? | Dead by the kill rule, both books, narrowly. | killed | - | #266 |
| [ownvol-invested-1](ownvol-invested-1.md) | 2026-12-02 | Should own-vol's sigma use only the weeks the sleeve is held? | Dead on all three kill conditions. | killed | - | #271 |
| [reentry-lean-1](reentry-lean-1.md) | 2026-12-02 | Does the half year after a trend re-entry pay more per unit of risk on unseen data? | Replicates by the descriptive rule, but not universal and not separated from a plain rebound. | pass | - | #276 |
| [reentry-placebo-1](reentry-placebo-1.md) | 2026-12-02 | Does the re-entry lean beat the same lean at other invested dates? | No: dead by the card's kill rule. | killed | - | #279 |
| [reshare-1](reshare-1.md) | 2026-12-02 | After a fast risk cut, does lifting the share back on a timetable help? | Dead by the kill rule (K3 only, narrowly). | killed | - | #256 |
| [vol-reset-1](vol-reset-1.md) | 2026-12-02 | Does own-vol's reset frequency matter? | Not confirmed: frequency is not a Sharpe lever. | fail | - | #263 |
| [breadth-ind-1](breadth-ind-1.md) | 2026-12-07 | Does the breadth switch work on a book with no haven (10 US industries, 1927-2025)? | Dead by the card: behind the trend rule in every era block. | killed | - | #359 |
| [combo-3](combo-3.md) | 2026-12-07 | Does switching between two books by the state that separates their failures help? | Both combinations fail and are killed by the insurance rule. | killed | - | #352 |
| [fall-split-1](fall-split-1.md) | 2026-12-07 | Does the re-entry phase gap depend on the fall before the exit or on skew? | Neither explains the flip. | data | - | #345 |
| [fastcap-nonstock-1](fastcap-nonstock-1.md) | 2026-12-07 | Do the fast cap and re-share timetable work on bond, FX and commodity markets? | Dead by the kill rule, both books. | killed | - | #347 |
| [fastcap-twin-1](fastcap-twin-1.md) | 2026-12-07 | Is the fast cap's Sharpe cost on non-stock markets just holding less? | A real cost: share-matched, slow own-vol is still ahead. | data | - | #358 |
| [halving-score-1](halving-score-1.md) | 2026-12-07 | What is the one forward score of bitcoin's 2025-2026 halving window? | Not contradicted on both sources; a kill-only score, and the rule stays failed on train. | open | - | #397 |
| [ownvol-gap-1](ownvol-gap-1.md) | 2026-12-07 | Why does research own-vol differ from the replay of the live own-vol module? | A replay artefact: before warm-up the live module holds a fixed 70%. | data | - | #357 |
| [p1-joint-null-1](p1-joint-null-1.md) | 2026-12-08 | Do the P1 crash-insurance timing verdicts survive nulls that draw all countries jointly? | Yes: bonds keep timing (p 0.000), stocks keep lower exposure only; rules out same-month co-movement, not the crisis calendar. | pass | - | #456 |
| [p1-joint-null-2](p1-joint-null-2.md) | 2026-12-15 | Does the timing on the stale-filtered P1 equity index (p1-stale-ownvol-1) survive nulls that draw groups jointly? | The timing survives (p_J 0.001, p_J_cl 0.001, 44 falls in 13 clusters), but the card's validity check fails (the joint worlds do not cluster falls more than the per-segment ones), so by the card no wording changes; the verdict stays "Holds, timing beyond autocorrelation". | open | - | #599 |

## Cross-section premia

Style and factor premia across assets, countries and stocks, and carry.

| Record | Date | What it asked | What it found | Verdict | Gate | PR |
|---|---|---|---|---|---|---|
| [carry-2](carry-2.md) | 2026-11-13 | Does the crypto premium carry found by short-1 hold on venues and coins it never saw? | A weak replication: present everywhere but smaller, clear only in the funding form, gone at 30 bps a side. | open | - | #26 |
| [carry-3](carry-3.md) | 2026-11-17 | Does the funding carry survive real costs and its held-out year? | It passed train but failed the held-out year (Sharpe -0.65). | fail | - | #31 |
| [survey-4](survey-4.md) | 2026-11-18 | Which effects survived after publication, and do carry and Halloween work on the book? | Both tested picks fail train. | fail | - | #72 |
| [breadth-screen](breadth-screen.md) | 2026-11-19 | Do multi-signal's five signals regain their published signs on 34 ETFs? | No: all five ICs sit near zero on the wider book. | fail | - | #106 |
| [multi-signal](multi-signal.md) | 2026-11-19 | Do value, carry, cross-sectional momentum or low risk rank the six assets beyond the trend rule? | No: none carries enough extra information. | fail | - | #104 |
| [xs-century-1](xs-century-1.md) | 2026-11-24 | Does a century-long long-short style book add to the trend rule? | Not after published costs (z 2.75 against 4.70); easily before them. | fail | - | #170 |
| [fx-value-real-1](fx-value-real-1.md) | 2026-11-25 | Does currency value with the real exchange rate help, alone and in the century book? | Fail, both primaries: no better than the proxy. | fail | - | #197 |
| [vm-style-1](vm-style-1.md) | 2026-11-25 | Does market-volatility management make the century style book add to the trend rule? | No; kill rule K2 hit: the managed book adds less than the unmanaged one. | killed | - | #179 |
| [wide-37](wide-37.md) | 2026-12-02 | Do country equity markets reverse over long horizons (JST 1880-1977)? | Fails, t -0.54. | fail | W64 | #282 |
| [reversal-3rd-1](reversal-3rd-1.md) | 2026-12-07 | Does the skip-year country reversal hold on a third sample (eight emerging markets)? | Fails, t -0.96; the lead is closed. | fail | R64 | #350 |
| [aqr-century-bar-1](aqr-century-bar-1.md) | 2026-12-08 | Does any published century style premium beat trend on its own markets after publication? | None does; 16 of 43 are cleaner negatives, the rest too short to say. | fail | - | #421 |
| [bsv-bar-1](bsv-bar-1.md) | 2026-12-08 | Does any published global factor premium beat trend on its own markets over 1800-2016? | None does; only 'trend plus all styles' clears the mechanism bar, not the pick bar, and only at the stated costs. | fail | - | #416 |
| [bsv-turnover-1](bsv-turnover-1.md) | 2026-12-08 | With measured turnover, does 'trend plus all styles' stay above the mechanism bar? | No: z falls from +3.80 to +2.86. | fail | - | #424 |
| [jkp-bar-1](jkp-bar-1.md) | 2026-12-08 | Do the 153 JKP global factors beat trend at the pick bar after publication and costs? | No: 0 of 140 (US), 0 of 140 (ex US), 0 of 26 themes; pick bar moved to N 1,761, z 4.84. | killed | - | #458 |
| [osap-bar-1](osap-bar-1.md) | 2026-12-08 | Do 212 published US stock signals clear the pick bar after publication and costs? | None, nor any placebo or combination; a cleaner negative. | fail | - | #419 |

## Macro, policy and other non-price inputs

Macro and policy data, credit, rates and term premia, flows and positioning, plus the wide lanes' cross-field mechanisms (weather, disasters, calendars and so on) tested as gates.

| Record | Date | What it asked | What it found | Verdict | Gate | PR |
|---|---|---|---|---|---|---|
| [invest-1](invest-1.md) | 2026-11-13 | Which slow signals improve a long-horizon allocation over 60/40 and the trend rule? | None that can be proven; valuation forecasts the decade but does not pay an allocator. | fail | - | #24 |
| [macro-1](macro-1.md) | 2026-11-13 | Does stepping out during a macro phase (hikes, inversions, spreads and so on) beat the trend rule? | No macro phase rule beat it in a way that can be trusted. | fail | - | #16 |
| [ann-1](ann-1.md) | 2026-11-18 | Is there an announcement premium on Fed (FOMC) days in daily bars? | No: the gate statistic is near zero; dead. | fail | - | #65 |
| [survey-2](survey-2.md) | 2026-11-18 | Does the Fed (FOMC) meeting cycle, top pick of 2023-2026 research, work on the book? | It replicates in the paper's years and is gone after publication. | fail | - | #60 |
| [usd-1](usd-1.md) | 2026-11-18 | Does the dollar's 13-week change forecast risk assets on data no screen had seen? | It does not replicate (an echo only). | fail | - | #39 (c) |
| [wide-5](wide-5.md) | 2026-11-18 | Do dealer backlog and index extension, two Treasury flows, beat the trend rule? | Both fail. | fail | - | #71 |
| [wide-6](wide-6.md) | 2026-11-18 | Do critical slowing down and lunar phases pass event-study gates? | Both fail. | fail | W3 | #76 |
| [wide-7](wide-7.md) | 2026-11-18 | Do wash-sale echo, festival gold and December withdrawals pass gates? | All three fail. | fail | W12, W13, W14 | #81 |
| [wide-8](wide-8.md) | 2026-11-18 | Do catastrophe claims and geomagnetic storms pass gates (plus a forward turn-of-year test)? | Both gates fail; the turn-of-year test is set up forward. | fail | W15, W16 | #88 |
| [weather-1](weather-1.md) | 2026-11-19 | Do heating-degree-day surprises move natural gas? | Fails all three tests, wrong sign. | fail | - | #116 |
| [weather-2](weather-2.md) | 2026-11-19 | Are weather-outlook revisions usable for a natural-gas test? | Yes, feasible from 2012 (13 winters); data step only. | data | - | #117 |
| [wide-10](wide-10.md) | 2026-11-19 | Do Fed purchases and stablecoin issuance pass gates? | Both fail. | fail | W20, W21 | #102 |
| [wide-11](wide-11.md) | 2026-11-19 | Does hedging pressure pass a gate, with two new filters for the score? | Fails; filters F1 and F2 added. | fail | W22 | #109 |
| [wide-12](wide-12.md) | 2026-11-19 | Do custody flow and inflation dispersion pass gates? | Both fail, wrong sign. | fail | W23, W24 | #112 |
| [wide-13](wide-13.md) | 2026-11-19 | Do data-wide-1's top two ideas (safe-haven act, bank failures) pass gates? | Both fail, wrong sign. | fail | W25, W26 | #120 |
| [wide-15](wide-15.md) | 2026-11-24 | Do congressional workload and tax-refund runoff pass gates? | Both fail. | fail | W27, W28 | #139 |
| [wide-17](wide-17.md) | 2026-11-24 | Do temperature and outbreak premia pass gates? | Both fail (t below 2). | fail | W29, W30 | #171 |
| [wide-20](wide-20.md) | 2026-11-24 | Does air-disaster mood pass a gate? | Fails. | fail | W31 | #176 |
| [jst-gates-1](jst-gates-1.md) | 2026-11-25 | Do a consumption cycle and a bank-capital premium pass gates on the JST panel? | Both fail. | fail | W38, W39 | #210 |
| [parked-gates-1](parked-gates-1.md) | 2026-11-25 | Do drought-inflation and margin-susceptibles pass gates? | Drought passed kill-only, then its replication R32 killed it; the other fails. | killed | W32, R32, W33 | #188 |
| [wide-21](wide-21.md) | 2026-11-25 | Does a solar-maximum recession dose pass a gate? | Fails. | fail | W35 | #194 |
| [wide-22](wide-22.md) | 2026-11-25 | Does grid-load premium pass a gate? | Kill-only pass, then killed by its replication R36. | killed | W36, R36 | #202 |
| [wide-23](wide-23.md) | 2026-11-25 | Does crypto hack drift pass a gate? | Fails. | fail | W37 | #205 |
| [wide-24](wide-24.md) | 2026-11-25 | Does earthquake drift pass a gate? | Fails, wrong sign. | fail | W40 | #215 |
| [wide-25](wide-25.md) | 2026-11-25 | Does cabinet collapse pass a gate? | Fails, wrong sign. | fail | W41 | #221 |
| [wide-26](wide-26.md) | 2026-11-25 | Do drought food margins (and a record-closing sports-mood gate) pass? | Both fail. | fail | W43, W18 | #223 |
| [wide-27](wide-27.md) | 2026-11-25 | Does statistical revision noise pass a gate? | Fails. | fail | W44 | #226 |
| [patent-1](patent-1.md) | 2026-11-26 | Can the patent release be used as an as-known dose? | No as-known vintages exist; the idea stays parked. | parked | - | #233 |
| [w41-neg-1](w41-neg-1.md) | 2026-11-26 | Does W41's post-hoc negative side hold on independent years (JST 1921-1959)? | Dead (t -1.27). | fail | W41n | #229 |
| [wide-28](wide-28.md) | 2026-11-26 | Does an arms-fear dose pass a gate? | Kill-only pass, then killed by its replication R45. | killed | W45, R45 | #230 |
| [wide-29](wide-29.md) | 2026-11-26 | Does IPO heat pass a gate? | Fails. | fail | W46 | #235 |
| [wide-30](wide-30.md) | 2026-11-26 | Does the payout ratio pass a gate? | Fails. | fail | W47 | #240 |
| [corp-credit-1](corp-credit-1.md) | 2026-12-02 | Does corporate credit forecast returns across 21 markets? | Fails (t -1.20). | fail | W54 | #258 |
| [ecy-parts-1](ecy-parts-1.md) | 2026-12-02 | Which input carries ecy-trend's train edge? | The bond-yield leg does most of it; the valuation (CAPE) yield adds nothing. | data | - | #254 |
| [hh-credit-1](hh-credit-1.md) | 2026-12-02 | Does household credit forecast returns across 21 markets? | Kill-only pass, then fails its replication on JST 1880-1977. | killed | W53, R53 | #255 |
| [house-price-1](house-price-1.md) | 2026-12-02 | Do house prices forecast returns across 21 markets? | Fails (t -1.37). | fail | W55 | #261 |
| [house-value-1](house-value-1.md) | 2026-12-02 | Does housing valuation forecast returns across 18 markets? | Fails (ranks 11 and 4). | fail | W56 | #265 |
| [infl-memory-xc-1](infl-memory-xc-1.md) | 2026-12-02 | Does inflation memory forecast returns across countries? | Fails, wrong sign. | fail | W63 | #281 |
| [invest-rescore-1](invest-rescore-1.md) | 2026-12-02 | Does invest-1's train evidence survive without the interpolated yields? | Yes: the ecy-trend gain over the trend rule stays (+0.11, p 0.001). | data | - | #250 |
| [patent-gate-1](patent-gate-1.md) | 2026-12-02 | Does a patent surge pass a gate? | Fails. | fail | W50 | #244 |
| [wide-31](wide-31.md) | 2026-12-02 | Do inventory build and bank births pass gates? | Both fail. | fail | W48, W49 | #245 |
| [wide-32](wide-32.md) | 2026-12-02 | Does card credit with an as-known dose pass a gate? | Fails; four other mechanisms not gateable. | fail | W51 | #249 |
| [wide-33](wide-33.md) | 2026-12-02 | Do a deficit premium and settlement fails pass gates? | Both fail on the sign. | fail | W57, W58 | #268 |
| [wide-34](wide-34.md) | 2026-12-02 | Does income growth pass a gate? | Fails (t -0.23). | fail | W59 | #274 |
| [wide-35](wide-35.md) | 2026-12-02 | Do inflation memory and slowing jobless claims pass gates? | Both fail. | fail | W60, W61 | #275 |
| [wide-36](wide-36.md) | 2026-12-02 | Does synchronisation of national business cycles pass a gate? | Fails (t -0.21). | fail | W62 | #278 |
| [wide-38](wide-38.md) | 2026-12-02 | Does synchronisation of national credit cycles pass a gate? | Fails (t +1.13). | fail | W65 | #286 |
| [wide-39](wide-39.md) | 2026-12-02 | Does inflation uncertainty forecast bond returns across countries? | Fails, wrong sign. | fail | W66 | #291 |
| [wide-40](wide-40.md) | 2026-12-02 | Does Wright's term-premium level claim hold on W66's panel? | No fresh tradable outcome and no level relation; no gate. | data | - | #294 |
| [wide-41](wide-41.md) | 2026-12-02 | Does the share of countries in a credit boom forecast world crashes? | Fails. | fail | W68 | #295 |
| [wide-42](wide-42.md) | 2026-12-02 | Does the share of countries with high public debt forecast bond-minus-bill returns? | Fails on the surrogate rank despite a high t. | fail | W69 | #300 |
| [wide-43](wide-43.md) | 2026-12-02 | Does the share of economies with rising unemployment forecast bad times? | Fails. | fail | W71 | #304 |
| [zc-curve-1](zc-curve-1.md) | 2026-12-02 | Can free yield curves be built for W66's panel, and does a curve trade pass a gate? | Curves built; the gate fails, wrong sign. | fail | W70 | #303 |
| [affine-tp-1](affine-tp-1.md) | 2026-12-03 | Does an affine term premium on four zero curves support Wright's level claim? | Fails (t +0.54). | fail | W74 | #309 |
| [par-carry-1](par-carry-1.md) | 2026-12-03 | Does curve carry hold on the par-priced countries (JP, SE, DE, NO)? | Fails (t +1.25); not confirmed. | fail | R76 | #319 |
| [spread-unseen-1](spread-unseen-1.md) | 2026-12-03 | Does the own term spread forecast on unseen samples? | Fails: the US leg misses; the Japan leg passes alone. | fail | W79 | #332 |
| [tp-realtime-1](tp-realtime-1.md) | 2026-12-03 | Is a real-time term premium the same series as the revised one? | No: it differs in all four countries; no gate. | data | - | #315 |
| [tp-rt-gate-1](tp-rt-gate-1.md) | 2026-12-03 | Does the real-time term premium predict relative bond returns? | Fails (t -0.35). | fail | W78 | #329 |
| [wide-44](wide-44.md) | 2026-12-03 | Do crude inventories against their norm forecast oil futures' premium? | Fails (t -0.28). | fail | W72 | #310 |
| [wide-45](wide-45.md) | 2026-12-03 | Does a monthly contraction-prevalence dose forecast US returns? | Kill-only pass, then killed by its replication R73. | killed | W73, R73 | #311 |
| [wide-46](wide-46.md) | 2026-12-03 | Do bursts of new federal rules carry a regulatory-risk premium? | Fails, wrong sign. | fail | W75 | #314 |
| [wide-47](wide-47.md) | 2026-12-03 | Does duration-neutral curve carry across four countries pass a gate? | Fails on the shared-phase null condition. | fail | W76 | #316 |
| [wide-48](wide-48.md) | 2026-12-03 | Does turnover in US industry employment carry a reallocation premium? | Fails. | fail | W77 | #324 |
| [wide-49](wide-49.md) | 2026-12-07 | Does output variability (top of thirteen cross-field ideas) pass a gate? | Fails, wrong sign. | fail | W80 | #338 |
| [wide-50](wide-50.md) | 2026-12-07 | Does a kink in the capacity-utilisation premium pass a gate? | Fails, wrong sign. | fail | W81 | #341 |
| [wide-51](wide-51.md) | 2026-12-07 | Do a serial-test exit and a slow variance load pass gates? | Both fail. | fail | W82, W83 | #344 |
| [wide-52](wide-52.md) | 2026-12-07 | Do leverage and crowding loads forecast beyond US stocks? | Both fail. | fail | W84, W85 | #349 |
| [wide-53](wide-53.md) | 2026-12-07 | Do speculators' implied-volatility futures shorts (P10 a) or Treasury basis shorts forecast? | Both dead on the sign. | fail | W86, W87 | #353 |
| [wide-54](wide-54.md) | 2026-12-07 | Does dealers' net long in stock-index futures forecast US stocks? | Dead; the lean is the 2008-09 crisis. | fail | W88 | #364 |
| [wide-55](wide-55.md) | 2026-12-07 | Do the real yield and Fed long-Treasury holdings forecast gold and long bonds? | Both fail. | fail | W90, W91 | #365 |
| [wide-56](wide-56.md) | 2026-12-07 | Do foreigners' net purchases of US stocks forecast the US market? | Dead, wrong sign. | fail | W89 | #367 |
| [wide-57](wide-57.md) | 2026-12-07 | Does the tail of the implied-volatility index's jumps (P10 a) forecast US stocks? | Dead (t +1.21). | fail | W93 | #370 |
| [wide-58](wide-58.md) | 2026-12-07 | Do official gold buying and the wage share of consumption forecast? | Both dead. | fail | W95, W96 | #381 |
| [wide-59](wide-59.md) | 2026-12-07 | Do the housing share of consumption and housing starts forecast US stocks? | Both dead. | fail | W97, W98 | #387 |
| [wide-60](wide-60.md) | 2026-12-07 | Does the banking system's balance sheet forecast the US market? | Bank safe-asset share passed kill-only, later killed by R99 (r99-1); noncore funding dead. | killed | W99, W100 | #391 |
| [wide-61](wide-61.md) | 2026-12-07 | Do business and government investment rates forecast the US market? | Both dead. | fail | W101, W102 | #390 |
| [wide-62](wide-62.md) | 2026-12-07 | Do professional forecasters' disagreement and recession odds forecast the US market? | Both dead. | fail | W103, W104 | #394 |
| [cfo-survey-1](cfo-survey-1.md) | 2026-12-08 | Do finance chiefs' expected stock returns (CFO Survey) predict lower US returns after Greenwood and Shleifer's sample? | Predicted sign (t -3.21), but only 4th of 41 phase surrogates; F2 met with controls. | fail | W112 | #462 |
| [ec-industry-1](ec-industry-1.md) | 2026-12-08 | Does EC industry confidence predict lower 12-month returns in 11 European markets, in W114's design? | Kill-only pass (t -4.91, 0.1st percentile of the joint null), one signal with W114; killed by R117. | killed | W117 | #482 |
| [ec-industry-rep-1](ec-industry-rep-1.md) | 2026-12-08 | Does W117 replicate on 16 other EC survey countries? | No: t -2.02, rank 15 of 41; W117 is dead. | killed | R117 | #491 |
| [h8-cell-1](h8-cell-1.md) | 2026-12-08 | Do W100's shown as-known cells hold when rebuilt from the Board's weekly H.8 archive instead of P8? | Yes: equal values, t +2.02 and +0.65 as published; verdict unchanged. | tool | - | #454 |
| [insider-tell-1](insider-tell-1.md) | 2026-12-08 | Does aggregate insider net buying forecast the US market? | Dead (t +0.86). | fail | W107 | #412 |
| [ip-asknown-1](ip-asknown-1.md) | 2026-12-08 | Does W83's slow-variance gate hold outside the US on industrial production as first printed? | No: wrong sign (t +0.24), 17 markets 1986-1999. | fail | W118 | #475 |
| [lending-standards-1](lending-standards-1.md) | 2026-12-08 | Do tighter bank lending standards (US and Japan surveys, release-dated) predict lower returns? | No: t -1.31, joint bootstrap p 0.113. | fail | W115 | #476 |
| [maturity-wall-1](maturity-wall-1.md) | 2026-12-08 | Does a high short-term share of company debt (Z.1, first release) predict higher returns? | No: t -0.10; real-time slope also below zero. | fail | W116 | #471 |
| [money-asknown-1](money-asknown-1.md) | 2026-12-08 | Does R106's money-growth kill hold on money as first printed (OECD MEI, Dallas Fed vintages)? | Yes: wrong sign again (t -2.68); R106 did not depend on revised data. | fail | R106b | #451 |
| [money-growth-1](money-growth-1.md) | 2026-12-08 | Does money growth as first known forecast the US market, and abroad? | Dead on both legs. | fail | W106, R106 | #411 |
| [partisan-xc-1](partisan-xc-1.md) | 2026-12-08 | Do markets with more left cabinet seats earn more over the next year (18 markets, 1976-2022)? | No: t +0.52, rank 14 of 41. | fail | W121 | #493 |
| [policy-surprise-1](policy-surprise-1.md) | 2026-12-08 | Do long bonds drift for weeks after hawkish Fed surprises (daily measure)? | No: slope zero (t +0.00). | fail | W105 | #410 |
| [policy-surprise-2](policy-surprise-2.md) | 2026-12-08 | Does a cleaner 30-minute Fed surprise find the bond drift? | No: small slope with the predicted sign; fails. | fail | W109 | #418 |
| [r99-1](r99-1.md) | 2026-12-08 | Does W99's bank safe-asset share replicate on Canada? | Fails (t +0.60); W99 is dead. | killed | R99 | #405 |
| [sentiment-eu-1](sentiment-eu-1.md) | 2026-12-08 | Does Schmeling's (2009) consumer-confidence effect hold in 2006-2025 in 11 European markets? | Kill-only pass (t -4.67, 0.4th percentile of the joint null), far above the bar; killed by R114. | killed | W114 | #461 |
| [sentiment-eu-rep-1](sentiment-eu-rep-1.md) | 2026-12-08 | Does W114 replicate on the EC survey countries the paper did not use? | No: t -2.10, rank 1 of 41, but only the 5.8th percentile of the joint null; W114 is dead. | killed | R114 | #480 |
| [sentiment-eu-vintage-1](sentiment-eu-vintage-1.md) | 2026-12-08 | Does W114 hold on the confidence balances as printed in each month's press release? | Yes (t -4.72); moot after R114. | data | - | #484 |
| [sentiment-joint-null-1](sentiment-joint-null-1.md) | 2026-12-08 | With both EC doses in one regression, does either add anything under calibrated nulls? | Consumer adds nothing beyond industry; industry beyond consumer borderline; one survey-confidence signal. | data | - | #487 |
| [strike-idleness-1](strike-idleness-1.md) | 2026-12-08 | Does labour-dispute idleness forecast the US market? | Dead (t +0.02). | fail | W108 | #413 |
| [survey-mfg-1](survey-mfg-1.md) | 2026-12-08 | Does the Philadelphia Fed factory survey's outlook predict lower next-month US returns? | No: wrong side (t +0.67). | fail | W113 | #453 |
| [tankan-xc-1](tankan-xc-1.md) | 2026-12-08 | Does Japan's TANKAN business-conditions index (first published) predict lower 12-month returns, in W117's design? | No: t -1.30, rank 19 of 41, 19th percentile of the phase null. | fail | W122 | #492 |
| [beige-book-tone-1](beige-book-tone-1.md) | 2026-12-08 | Does a Beige Book that reads stronger than the last one predict higher US returns over the next four weeks? | No: t +0.42, rank 13 of 41 shifted calendars, 28 of 41 random days. | fail | W124 | #497 |
| [trilemma-shock-xc-1](trilemma-shock-xc-1.md) | 2026-12-09 | Can trilemma policy-rate shocks on the JST panel be re-tested under the re-test rule? | Stopped at step 1, no statistic: the sign puts it under W106's mechanism, and R106 already had more power (0.89 against 0.80 at IR 0.30). (Re-read note 2026-12-09, power-scale-recompute-1: on the pooled scale the candidate has at most 0.615 and R106 0.348; the stop stands on the 0.70 bar alone.) | data | - | #514 |
| [demography-xc-1](demography-xc-1.md) | 2026-12-09 | Can the middle-aged / young ratio be tested on an open long panel? | Stopped at step 1, no statistic: new mechanism and the UN data pass, but power at IR 0.30 is 0.03-0.08 (dose too persistent); wide-20 had filtered it on F1. | data | - | #516 |
| [invest-rate-xc-1](invest-rate-xc-1.md) | 2026-12-09 | Does a high investment rate come before lower equity returns in 16 JST countries, 1880-2020 (Cochrane 1991)? | No: predicted sign but t -1.31, rank 5 of 41, shared-phase percentile 17; W48's mechanism stays dead (first re-test under the re-test rule). | fail | W125 | #512 |
| [policy-rate-xc-1](policy-rate-xc-1.md) | 2026-12-09 | Do markets earn less in the month after their central bank has been hiking (BIS rates, 57 markets, 1996-2025)? | No, narrowly: t -2.07, rank 2 of 41, but the shared-phase null's 95% abs t is 2.14; `fed-hiking`'s mechanism stays dead (power guard passed only on the month-demeaned dose). (Re-read note 2026-12-09, power-scale-recompute-1: the guard's 0.759 was per row; on the pooled scale 0.058 at IR 0.30, so it would not have passed; result and count stand.) | fail | W126 | #515 |
| [turnover-xc-1-step1](turnover-xc-1-step1.md) | 2026-12-09 | Can aggregate share turnover (Jones 2002) be tested across markets on an open source? | Step 1, no outcome statistic: new mechanism by the lane's reading, World Bank WDI turnover ratio open with vintages from 1998, power 0.66 at IR 0.30 (0.08 at 0.15) on N_eff 169. (Re-read note 2026-12-09, power-scale-recompute-1: these are per-row figures; on the pooled scale 0.041.) | data | - | #523 |
| [turnover-us-long-1](turnover-us-long-1.md) | 2026-12-09 | Is there an open long US turnover ratio for a turnover gate? | Stopped at step 1, no statistic: none before 1975, and power at IR 0.30 is 0.014 on a level dose. | data | - | #524 |
| [top-share-xc-1-step1](top-share-xc-1-step1.md) | 2026-12-09 | Can the top 1% income share (Toda and Walsh) be tested on an open panel? | Step 1, no outcome statistic: new mechanism (lead's ruling), WID open by its own statement; the JST leg has 0.47 power at IR 0.30. (Re-read note 2026-12-09, power-scale-recompute-1: per-row figure; on the pooled scale 0.469 for W128's design.) | data | - | #532 |
| [turnover-xc-2](turnover-xc-2.md) | 2026-12-09 | Does share turnover above its own past (first-published WDI) come before lower next-year returns in 84 markets? | No: predicted sign but t -1.40, calendar rank 4 of 21, shared-phase percentile 19.4; new mechanism, dead. | fail | W127 | #534 |
| [top-share-xc-2](top-share-xc-2.md) | 2026-12-09 | Does a rising top 1% income share come before lower equity returns on country-years the 2017 paper did not use? | No: wrong sign, t +0.19, calendar rank 24 of 41; new mechanism, dead. | fail | W128 | #535 |
| [carbon-xc-1](carbon-xc-1.md) | 2026-12-09 | Can the carbon-transition premium (ideas-hunt-7 rank 1) be gated across countries with enough power? | Step 1, no return read: power 1.000 at IR 0.30 per row, but 0.088 at a yearly portfolio IR of 0.30 (reviewer's check); the DK t is oversized on 22 years. After R1 the lead ruled that CX1 does not run (re-read note, power-scale-recompute-1); W129 reserved, not used. | data | - | #557 |
| [country-risk-xc-1-step1](country-risk-xc-1-step1.md) | 2026-12-09 | Can governance change (WGI, ideas-hunt-7 rank 2) be tested across markets on an as-known open dose? | Step 1, no return read: no as-known route (the open World Bank archive holds the scores only from its December 2023 vintage: two return years, power at most 0.69 at IR 0.30); the current release is revised (first-published and current values correlate 0.83); the re-test guard fails, stopped. Re-read note (power-scale-recompute-1): fails on the pooled scale too. | data | - | #560 |
| [tax-wedge-xc-1-step1](tax-wedge-xc-1-step1.md) | 2026-12-09 | Can corporate tax-rate changes (ideas-hunt-7 rank 3) be gated across markets on an open source? | Step 1, no return read: the dose is open (CC BY-NC 4.0, 90 markets), but at the pooled per-year scale power is 0.109 at IR 0.30 (0.043 at 0.15; simulated, null critical value 4.81); stopped, no gate. | data | - | #562 |
| [combine-xc-1](combine-xc-1.md) | 2026-12-09 | Does combining four failed country-panel doses (W121, W126-W128) beat the best single one? | Not clearly: the combination has t +2.23 against W126's +1.75, rank 1 of 41, but inside its shared-phase null (95% abs t 2.59): "adds, but not beyond noise"; the other three readings show nothing. "No reliable signal" is the better reading (post hoc, nothing counted). | data | - | #566 |
| [cycle-fx-modern-1](cycle-fx-modern-1.md) | 2026-12-09 | Does an as-known monthly route (real-time OECD industrial production, 1962-1998 issues) give the business-cycle currency premium enough power? | No: measured N_eff 42 (16 currencies), power 0.079 at IR 0.30 (0.17 even with month effects removed); `cycle-fx-xc` stays parked on this route. | parked | - | #568 |

## Text and news

Word counts and news indices.

| Record | Date | What it asked | What it found | Verdict | Gate | PR |
|---|---|---|---|---|---|---|
| [panic-words-1](panic-words-1.md) | 2026-11-25 | Does a newspaper panic-word count pass a gate? | Fails, wrong sign. | fail | W34 | #193 |
| [fed-record-tone-1](fed-record-tone-1.md) | 2026-12-08 | Does the tone of the FOMC Record of Policy Actions 1967-1992 predict bond returns after release? | No: t -0.64, ranks 5 and 8 of 41; class closed. | fail | W120 | #478 |
| [fed-text-1](fed-text-1.md) | 2026-12-08 | Does a word-count tone of Fed statements, dated by release, forecast returns? | Calendar built; the tone gate fails. | fail | W110 | #420 |
| [news-uncertainty-1](news-uncertainty-1.md) | 2026-12-08 | Does news-based policy uncertainty forecast US returns next month? | Kill-only pass, later killed by its replication R111 (r111-1). | killed | W111 | #423 |
| [policy-calendar-1](policy-calendar-1.md) | 2026-12-08 | When was each FOMC Record of Policy Actions 1967-1992 released? | 269 of 272 Records dated by the Board's printed press release; calendar committed. | data | - | #460 |
| [r111-1](r111-1.md) | 2026-12-08 | Does W111 replicate on 19 other countries? | Fails (t +1.47); W111 is dead. | killed | R111 | #428 |
| [news-pessimism-day-1](news-pessimism-day-1.md) | 2026-12-08 | Does daily newspaper pessimism (a fixed negative-word share of financial articles, word counts only) predict a lower US market the next session? | Kill-only pass on 1927-1936 (t -2.11, rank 2 of 41), later killed by its replication R123. | killed | W123 | #495 |
| [news-pessimism-rep-1](news-pessimism-rep-1.md) | 2026-12-09 | Does W123 replicate on 1936-1963? | Fails (t +0.07, rank 24 of 41); W123 is dead. | killed | R123 | #504 |

## Old and historical markets

Pre-1950 and pre-1900 markets, and the checks on old data.

| Record | Date | What it asked | What it found | Verdict | Gate | PR |
|---|---|---|---|---|---|---|
| [trend-1926](trend-1926.md) | 2026-11-18 | Does the trend rule pay on US stocks since 1927 as a property, or only because of 2000-2002? | Its lead over holding is the collapses of 1929-1932 and 1973-1974; outside them it ties or trails. | data | - | #37 (c) |
| [e4-indep-1](e4-indep-1.md) | 2026-11-25 | Does e4 beat the trend rule on independent pre-1927 stock data? | Contradicted: it trails by 0.065 Sharpe a market. | fail | - | #198 |
| [fx-peg-1](fx-peg-1.md) | 2026-11-25 | With a real-time peg filter, is trend insurance on floating currencies 1791-1970? | Only as lower exposure; no timing beyond average exposure. | fail | - | #222 |
| [insure-1709-1](insure-1709-1.md) | 2026-11-25 | Does trend's crash insurance hold on UK monthly data 1709-1866? | Holds in 7 of 7 falls; timing not separable from autocorrelation. | pass | - | #212 |
| [insure-1870-1](insure-1870-1.md) | 2026-11-25 | Does trend's crash insurance hold on 1870-1965 annual data? | Yes, in 9 of 9 effective falls, but narrowly on timing. | pass | - | #186 |
| [insure-bonds-1](insure-bonds-1.md) | 2026-11-25 | Does trend's crash insurance hold on long government-bond histories? | Too few falls; at a lower threshold the evidence is split. | open | - | #219 |
| [insure-jstbonds-1](insure-jstbonds-1.md) | 2026-11-25 | Does trend's crash insurance hold on JST annual government-bond returns? | Only as lower exposure: weaker than claimed. | fail | - | #225 |
| [jst-autocorr-1](jst-autocorr-1.md) | 2026-11-25 | Is insure-1870-1's timing an artefact of smoothed early indices? | Partly what autocorrelation alone gives; the data are not shown to be averaged. | data | - | #192 |
| [jst-autocorr-2](jst-autocorr-2.md) | 2026-11-25 | Where does the autocorrelation of early JST annual equity returns come from? | Averaging is ruled out and no documented flag explains it; origin open. | data | - | #204 |
| [stale-checks-1](stale-checks-1.md) | 2026-11-25 | Are the pre-1926 insurance results artefacts of averaged or stale prices? | Averaging is real but barely moves the timing statistic; no result turns around. | data | - | #220 |
| [ownvol-indep-1](ownvol-indep-1.md) | 2026-11-26 | Does own-vol at 70% beat the trend rule on pre-1927 stock data it never saw? | Not confirmed, not contradicted. | open | - | #231 |
| [jst-credit-smooth-1](jst-credit-smooth-1.md) | 2026-12-02 | Is JST credit to GDP interpolated between benchmark years? | No; most smoothing flags are real persistence. | data | - | #287 |
| [rail-1](rail-1.md) | 2026-12-02 | Does trend insurance hold on US railroad stocks 1857-1870 (P15)? | Stopped: the cached file is a smoothed curve; the raw index was needed. | parked | - | #242 |
| [smooth-screen-1](smooth-screen-1.md) | 2026-12-02 | Which historical series are smoothed, averaged, interpolated or stale? | One past result (invest-1's pre-1953 bond yields) can carry look-ahead; the rest is listed. | data | - | #246 |
| [german-audit-1](german-audit-1.md) | 2026-12-08 | Is the German 1870-1914 share database clean enough for a momentum test? | No: it records almost no firm exits; NO-GO, sketch parked. | parked | - | #437 |
| [german-lit-1](german-lit-1.md) | 2026-12-08 | Has momentum on German shares before 1914 already been tested? | 1900-1914 momentum is published; 1876-1899 and the open database are untested; an audit checklist written. | data | - | #432 |
| [lisbon-audit-1](lisbon-audit-1.md) | 2026-12-08 | Is the Lisbon share list 1900-1973 rich enough for a momentum card? | No: median 17 usable lines a month against a rule of 20; parked. | parked | - | #450 |
| [lit-small-mkts-1](lit-small-mkts-1.md) | 2026-12-08 | Has any stock-level signal been published for Portuguese shares before 1988, or for small European markets before 1926? | None for Portuguese shares (only index momentum on monthly averages); the Dutch, Swiss, French and Belgian markets before 1926 are already tested. | data | - | #464 (c) |
| [p1-bonds-1](p1-bonds-1.md) | 2026-12-08 | Does trend insurance show timing on UK-quoted sovereign bonds 1869-1926 (P1)? | Holds, with timing beyond autocorrelation: the first bond sample to show it. | pass | - | #399 |
| [p1-stocks-1](p1-stocks-1.md) | 2026-12-08 | Does trend insurance show timing on UK-quoted equities 1869-1926 (P1)? | Holds only as lower exposure. | fail | - | #415 |
| [rail-2](rail-2.md) | 2026-12-08 | Do rail-1's carded tests work on the raw railroad index (P15)? | Too few falls (one), as expected. | open | - | #407 |
| [stockholm-hunt-1](stockholm-hunt-1.md) | 2026-12-08 | Is there free and open stock-level data for a small market after 1925? | None found; the firm-level sets need an account or have unread terms. | data | - | #472 |
| [x1-fetch-1](x1-fetch-1.md) | 2026-12-08 | Can the Portuguese exchange files 1900-1987 (X1) be downloaded by script? | Open for non-commercial use, but only a browser can fetch them. | data | - | #441 |
| [x1-structure-1](x1-structure-1.md) | 2026-12-08 | What do the Portuguese exchange files (X1) hold, and is a momentum test worth it? | Weekly prices 1900-1974, sparse trades; alone a low-power test. | data | - | #443 |
| [p1-credit-bonds-1](p1-credit-bonds-1.md) | 2026-12-09 | Does trend's timing on credit slides hold for P1's corporate and railway bonds? | Too few falls: 19 falls in 11 clusters at 15%, 11 of them Russian; 6 clusters with a gap where the card needed 8; the question stays open. Correction 2026-12-15 (#598): a verdict-text fix in code; verdict and numbers unchanged. | open | - | #565 |
| [p1-stale-ownvol-1](p1-stale-ownvol-1.md) | 2026-12-09 | Is the P1 equity index smooth because of stale prices, and does own-vol work on it? | Mostly not stale: on the traded-only index the median lag-1 acf is +0.200 against +0.231, above the card's smoothness line, so own-vol was not run. The timing verdict moves to "Holds, timing beyond autocorrelation" (13 of 13 clusters, p_null_cl 0.001), through re-clustering rather than a larger gap in the same falls; one data set scored about 16 ways: fragile. | data | - | #571 |
| [p1-railway-issuer-1](p1-railway-issuer-1.md) | 2026-12-09 | Does trend's timing on credit slides show issuer by issuer in P1's railway debentures? | Holds, timing beyond autocorrelation: 311 segments of 223 issuers 1870-1926, 120 falls at 20% in 10 linked clusters; the rule lost less in 9 of 10 clusters; G +0.127 (joint p 0.002), G_cl +0.123 (joint p 0.085). Fragile: price only chains into 5 clusters and loses it; both eras alone have too few falls. | pass | - | #577 |
| [p1-default-split-1](p1-default-split-1.md) | 2026-12-09 | Can P1's sovereign pool be split by default status from P1 itself? | No (step A): the cleaned bond file has no dated default or arrears notes; stopped. P1's railway section file has a payment-date column (an arrears clock); the government-loans section file is a CoS browser item. | parked | - | #582 |
| [xtsmom-uk-long-1](xtsmom-uk-long-1.md) | 2026-12-09 | Can `xtsmom` be re-tested on UK shares and consols, monthly 1755-2017? | Stopped at step 1, no outcome read: power 0.93 at pooled IR 0.30 on the full span (earlier best 0.27), but 0.06 on the untouched 1755-1799 leg (a published 1800-2014 sample counts as seen); no gate, W130 released. | data | - | #585 |
| [short-rate-uk-long-1](short-rate-uk-long-1.md) | 2026-12-09 | Can `fed-hiking` be re-tested on the UK short rate and UK shares, as known at the time? | Stopped at step 1, no outcome read: the guard fails on the full span (40.4% at pooled IR 0.30, slow-noise cell, direct-Sharpe reading) and on the untouched leg alone (14.3%); no gate, W131 released. | data | - | #586 |
| [drought-uk-long-1](drought-uk-long-1.md) | 2026-12-15 | Can `drought-inflation` be re-tested on English rainfall (wet sign) and UK consols, monthly, on the untouched 1767-1961? | Stopped at step 1, no outcome read: 80% power at pooled IR 0.30 on independent noise, but 38.5% in the slow-noise cell on the direct-Sharpe reading (dose acf1 0.94), against 70% needed; no gate. | data | - | #604 |
| [cabinet-uk-long-1](cabinet-uk-long-1.md) | 2026-12-15 | Can `cabinet-collapse` be re-tested on UK shares after changes of Prime Minister outside an election, untouched 1721-1920 plus 1960-1975? | Stopped at step 1, no outcome read: 42 events; 78.7-88.3% at pooled IR 0.30 on independent noise, 46.8% in the slow-noise cell on the direct-Sharpe reading (position acf1 0.83); an event dose did not escape the slow-cell collapse; no gate. | data | - | #607 |

## Data surveys

Literature surveys and data hunts: what exists, what is free and open, what was cached.

| Record | Date | What it asked | What it found | Verdict | Gate | PR |
|---|---|---|---|---|---|---|
| [survey-2026-11](survey-2026-11.md) | 2026-11-12 | What does the literature say about each strategy family for this book? | A verdict per family and 14 ideas to test. | data | - | #4 |
| [data-long-1](data-long-1.md) | 2026-11-18 | Which free long histories exist for the bond, gold and risky slots? | An inventory of sources with spans and terms. | data | - | #48 |
| [data-long-2](data-long-2.md) | 2026-11-18 | Do the gold loader and cross-checks hold, and does trend-where work on long bonds and gold? | Loader built; gaps between sources explained. | data | - | #51 (c) |
| [survey-5](survey-5.md) | 2026-11-18 | What do live track records say as post-sample evidence? | Expected live Sharpe after the measured haircut is far below the backtest. | data | - | #78 |
| [data-wide-1](data-wide-1.md) | 2026-11-19 | Which free keyless sources could carry gate doses? | 23 sources inventoried, 9 verified, loaders for 4. | data | - | #114 |
| [survey-6](survey-6.md) | 2026-11-19 | Which strategy families paid investors live, net of fees? | None paid more than the plain holding; some diversified. | data | - | #91 |
| [data-long-3](data-long-3.md) | 2026-11-24 | Can free long histories for rates, currencies and commodities be built? | Yes: cached, and the bond rebuild matches the real ETFs closely. | data | - | #152 |
| [data-long-4](data-long-4.md) | 2026-11-24 | Can free long histories of consumer prices, equity yields and policy rates be built? | Yes: monthly consumer prices for all 11 economies (start 1913-1990 by country), equity yields for most. | data | - | #174 |
| [survey-7b](survey-7b.md) | 2026-11-24 | What does 2024-2026 literature say on trend crashes, tail hedges, vol management and decay? | A literature map; see record. | data | - | #177 |
| [data-wide-2](data-wide-2.md) | 2026-11-25 | Which free sources add independent episodes? | Monthly stocks after 1927 are used up; pre-1927 bonds and stocks are not. | data | - | #206 |
| [survey-8](survey-8.md) | 2026-11-25 | What does 2017-2026 literature say on intermediaries, flows, macro and text indices? | A literature map; most timing signals are dead on power as picks. | data | - | #201 |
| [survey-9](survey-9.md) | 2026-11-25 | How does the long-history trend literature compare with the project's finding? | No paper tests this rule against this comparison; the famous studies test long-short books. | data | - | #216 |
| [zc-widen-1](zc-widen-1.md) | 2026-12-03 | Can more free zero curves be added? | Yes: four more curve sets cached. | data | - | #326 |
| [data-hunt-check-1](data-hunt-check-1.md) | 2026-12-08 | Are the claimed new open stock-level sets real and usable? | One German set confirmed but browser-only; a French set has no bulk route; nine claims are private or unreleased. | data | - | #431 |
| [data-value-1](data-value-1.md) | 2026-12-08 | Which data class we lack would make a pass likely? | None at the pick bar; three classes give a fair chance at the mechanism bar. | data | - | #402 |
| [data-wide-3](data-wide-3.md) | 2026-12-08 | Which free data libraries and new kinds of input can be cached? | 514 MB from 14 sources cached and pinned. | data | - | #401 |
| [data-wide-4](data-wide-4.md) | 2026-12-08 | Is there a free monthly panel of 20+ countries from 1900? | No; near-misses are private or browser-only. | data | - | #438 |
| [ideas-triage-1](ideas-triage-1.md) | 2026-12-08 | Which of about 80 untested ideas earn a card now? | Four earn a card, two need a data check first; most are dead gates in other words or failed the filters. | data | - | #468 |
| [ideas-triage-2](ideas-triage-2.md) | 2026-12-08 | Which candidate cards are ready after W117? | Eight; R117, partisan-xc and tankan-xc launched. | data | - | #488 |
| [inputs-map-1](inputs-map-1.md) | 2026-12-08 | Which kinds of input have been tested and which not? | Most kinds are tested and every one has failed so far; gaps listed. | data | - | #408 |
| [inputs-wide-1](inputs-wide-1.md) | 2026-12-08 | Which non-price inputs have a long real-time history? | Money as first printed for many countries before 1999 fills the one real gap. | data | - | #436 |
| [p8-resource-1](p8-resource-1.md) | 2026-12-08 | Can the public-domain US series be re-taken from their publishers? | Yes: one loader maps each old id to its publisher. | data | - | #414 |
| [tankan-api-1](tankan-api-1.md) | 2026-12-08 | Does the Bank of Japan statistics API pass the source test for TANKAN? | Yes; 372 series cached, first releases checked from 2004. | data | - | #463 |
| [yields-hunt-1](yields-hunt-1.md) | 2026-12-08 | Are there open daily non-US government yields? | Yes (UK, Japan, Switzerland, Canada); month-end bond idea parked. | data | - | #481 |
| [ideas-triage-3](ideas-triage-3.md) | 2026-12-09 | Which card candidates are ready after W124? | None with a new mechanism; seven under dead mechanisms (best two: JST investment-rate and trilemma-shock panels); led to the re-test rule. | data | - | #510 |
| [etf-open-alternatives-1](etf-open-alternatives-1.md) | 2026-12-09 | Is there an open daily price source for the runner's ETF books? | No for SPY, QQQ and GLD; only TLT has an open proxy (Treasury 20-year par yield); private mode with P2 stays the route. | data | - | #503 (c) |
| [open-shadow-sketch](open-shadow-sketch.md) | 2026-12-09 | What could a separate public set of books on fully open data be? | A sketch only (no card, no code): open stand-ins, one to two months late for equities; no open daily series for gold or coins. | data | - | #503 (c) |
| [ideas-hunt-4](ideas-hunt-4.md) | 2026-12-09 | Which mechanisms not among the 148 can be tested with real power on long open panels? | Two look new: the top 1% income share (Toda and Walsh 2020) and aggregate turnover (Jones 2002), power about 0.5-0.6 at IR 0.30; both await counting and source rulings. | data | - | #521 |
| [ideas-hunt-5](ideas-hunt-5.md) | 2026-12-09 | Which bond, currency and commodity mechanisms are new and testable on long open panels? | One: the business-cycle currency premium (power 0.44 at IR 0.30, assumed N_eff); new but parked by the lead until a design reaches 0.70. | data | - | #531 |
| [ideas-hunt-6](ideas-hunt-6.md) | 2026-12-09 | Do daily and event-level doses give real power on the annual-IR yardstick? | Only when the dose differs across many markets (N_eff counts unit-years); two candidates parked (financial-stability report tone under W105; influenza pending terms). | data | - | #536 |
| [p8-resource-2](p8-resource-2.md) | 2026-12-09 | Do the W50 and W53-W56 inputs have open copies? | BIS credit and house prices do (open BIS bulk files); all five recorded t's reproduce; the as-known W53-W55 cannot be rebuilt from one vintage; W50's patent counts stay quarantined. | data | - | #541 |
| [bond-resource-1](bond-resource-1.md) | 2026-12-09 | Can the bond family's P8 inputs be reproduced and re-sourced? | Reproduced exactly (W63, W66, W74, W76, W78); W74 cured; W70 and R76 not re-runnable; publisher A's open copy awaits a hand download. | data | - | #544 |
| [bis-vintage-1](bis-vintage-1.md) | 2026-12-09 | Can dated open snapshots of the BIS bulk files be kept for as-known gates? | Yes: six files under the cache root with a sha256 manifest and an as-of reader that never falls back; the first vintage equals the earlier copies. (Note 2026-12-09, review-nits-1: the next snapshot holds seven files.) | tool | - | #555 |
| [ideas-hunt-7](ideas-hunt-7.md) | 2026-12-09 | Which mechanisms fit broad country panels with as-known open doses? | Three candidates, none carded: carbon-transition premium (0.76 at IR 0.30), country risk (re-test guard fails under W57 or W27), tax wedge (0.66). | data | - | #556 |
| [ideas-hunt-8](ideas-hunt-8.md) | 2026-12-09 | Which mechanisms do seven unmined fields offer? | Four candidates, each next to a dead mechanism; on R1's pooled-IR scale annual designs need about 155 years for 0.70, and the best (local heat shocks on JST 1902-2020) reaches about 0.52; no step-1 lane. | data | - | #559 |
| [longpanel-data-1](longpanel-data-1.md) | 2026-12-09 | Which long open panels (sovereign bonds from 1815, long commodity prices) exist, and can an agent fetch them? | Two leads with deposits, two of three carrying CC0, but every route is closed to agents; nothing fetched, three CoS browser items. The sovereign panel's 1869-1929 London prices come mostly from the same source as P1; the commodity leads are annual. (The CoS ruled all three open on 2026-12-09: longpanel-data-2.) | data | - | #573 |
| [ideas-hunt-9](ideas-hunt-9.md) | 2026-12-09 | Which designs can clear the pooled-IR guard? | Only the span of years buys power (about 155 years at the bar); four candidates reach 0.70 at IR 0.30 at the bar, all re-tests of dead mechanisms on the open UK monthly series from 1709; ranks 1 and 2 became xtsmom-uk-long-1 and short-rate-uk-long-1. Review corrections of 2026-12-10 are in the record. | data | - | #579 |
| [bea-fetch-1](bea-fetch-1.md) | 2026-12-09 | Can BEA's tables for the held BEA rows be fetched within robots and terms? | Yes: 16 table views, current vintage only; they cover W48, W96, W97 and W102 in full, but no as-known dose can be built from them; W48's inventories need a splice of two pieces. | data | - | #583 |
| [longpanel-data-2](longpanel-data-2.md) | 2026-12-09 | What structure and pooled-IR power do the three long open panels have? | None can carry a stand-alone gate under R1: four-century commodities 0.94 on all years but 0.46 on the untouched 1675-1799 leg; 1850-2025 commodities 0.55-0.59; sovereign bonds 0.50 (0.25 outside P1's years). Both proposals parked (lead 3); the sovereign panel serves cross-check cells only. | data | - | #584 |
| [bea-histdatacore-1](bea-histdatacore-1.md) | 2026-12-15 | Does BEA's release archive hold as-known vintages for W97, W102 and W48? | Not reachable by script: BEA's data is public domain and its terms do not bar scripts, but the archive's pages and files are robots-closed (Tier 2); no vintage fetched (11 requests). The gates' own vintage is the one held-rows-rebuild-3 ran on, so the archive could cure W97 or W102 only if their P8 copies were stale, W48 not at all. Browser read done (CoS round 8); file fetch deferred until held copies are shown stale (see held-rows-p8look-1). | data | - | #592 |
| [longdata-hunt-1](longdata-hunt-1.md) | 2026-12-15 | Which open data is long enough for R1's guard on an untouched leg? | Only where the claim is modern and the dose exogenous or political; the classic signals' long spans are already used. Ranked: rainfall and consols (195 years), UK ministry changes (216, with the stale early index), UK prices (about 185); W41n's seen years cut by the lead's ruling; three browser items. Analytic power only. | data | - | #596 |

## Engineering and rules

The bar, the register, gate methods (size, power, nulls), gate anatomies and tallies, and tooling.

| Record | Date | What it asked | What it found | Verdict | Gate | PR |
|---|---|---|---|---|---|---|
| [dsr-1](dsr-1.md) | 2026-11-18 | How much survives a project-wide multiple-testing correction? | The trend rule's profit is credible; its edge over holding is not. | data | - | #74 |
| [register-2](register-2.md) | 2026-11-18 | What record length, shape and trial correlation should the bar use? | Measured and written into the register. | tool | - | #92 |
| [errata-2](errata-2.md) | 2026-11-19 | Which corrections did review-2 require? | Every correction recorded. | tool | - | #122 |
| [gate-power](gate-power.md) | 2026-11-19 | Could the event-study gates have found a real effect (power)? | Verdict section not filled; see record. | open | - | #125 |
| [register-3](register-3.md) | 2026-11-19 | Can the harness log each try's shape, with a family-balanced correlation sample? | Built and tested. | tool | - | #100 |
| [register-4](register-4.md) | 2026-11-19 | Can a committed weekly-returns store let the bar regenerate on any checkout? | Built and tested. | tool | - | #108 |
| [wide-9](wide-9.md) | 2026-11-19 | Do ENSO and crypto fork dates pass gates under a placebo null, and what null should gates use? | Both fail; gates are judged against their own placebos from now on. | fail | W17, W19 | #93 |
| [alpha-form-1](alpha-form-1.md) | 2026-11-24 | Does any rule in the record add to the trend rule in alpha form? | Nothing passes; the two near the lower line are known artefacts. | data | - | #154 |
| [power-map-1](power-map-1.md) | 2026-11-24 | Which kinds of strategy could ever pass the bar? | No testable kind has a realistic chance at the bar. | data | - | #150 |
| [reconcile-1](reconcile-1.md) | 2026-11-24 | Does the live paper record match the gym? | Yes: no mismatch between runner and gym. | tool | - | #141 |
| [evalue-forward-1](evalue-forward-1.md) | 2026-11-25 | Can an anytime-valid sequential test let the forward record confirm an edge sooner? | No: where valid it rejects later than the fixed-horizon test. | data | - | #184 |
| [forward-se-1](forward-se-1.md) | 2026-11-25 | Can the forward registry's verdict get a dependence-robust standard error? | Built (Newey-West with fixed-b p). | tool | - | #189 |
| [gate-null-2](gate-null-2.md) | 2026-11-25 | Is the shifted-calendar null too liberal for persistent doses? | Yes: the rank rule is mis-sized for persistent doses. | tool | - | #124 |
| [registry-moments-1](registry-moments-1.md) | 2026-11-25 | How should noisy long-run variance be handled in the forward registry? | A new sizing rule using an upper value of the estimate. | tool | - | #208 |
| [gate-family-1](gate-family-1.md) | 2026-11-26 | How surprising are three kill-only passes among 40 first gates? | Not very under the gates' own nulls (about 0.2-0.4). | data | - | #234 |
| [gate-null-3](gate-null-3.md) | 2026-11-26 | Would gate-null-2's surrogate rule have blocked the three passes? | It blocks one of three; all three failed replication anyway. | tool | - | #239 |
| [acf-rule-1](acf-rule-1.md) | 2026-12-02 | Is lag-1 autocorrelation the right trigger for the surrogate family? | It misses jittery persistence but the rule kept its size; no change. | tool | - | #292 |
| [annual-size-1](annual-size-1.md) | 2026-12-02 | Are the pre-1939 JST world gate rules sized for persistent annual doses? | The outcome decides the size; an aligned era step breaks every rule. | tool | - | #302 |
| [chf-drop-1](chf-drop-1.md) | 2026-12-02 | Is the inflation family's lean Switzerland's? | No: Japan carries W63; no single country carries W66. | data | - | #299 |
| [dfa-grid-1](dfa-grid-1.md) | 2026-12-02 | Is the rolling DFA dose's movement box-grid noise? | Mostly yes; it cut W60's and W63's power, but neither gate reopens. | tool | - | #288 |
| [gate-null-4](gate-null-4.md) | 2026-12-02 | Does a shared post-2008 break make the shifted null favour one sign? | Yes, materially. | tool | - | #248 |
| [gate-null-5](gate-null-5.md) | 2026-12-02 | Is a slow panel dose's off-centre shifted null a warning sign? | No: it is ordinary and size is fine. | tool | - | #259 |
| [gate-null-6](gate-null-6.md) | 2026-12-02 | Is a W58-like lean ordinary for crisis-dominated weekly doses? | Yes; the rank rule keeps its size; a regime flag added to dry runs. | tool | - | #272 |
| [irish-dose-1](irish-dose-1.md) | 2026-12-02 | Is Ireland's weight in W53 a 2015 GDP artefact? | Not for W53; for W54 it depends on the denominator. | data | - | #289 |
| [kfair-1](kfair-1.md) | 2026-12-02 | How much does an in-sample constant k (rule C) flatter own-vol books and comparisons? | It flatters a book's own Sharpe by about +0.03 to +0.06 on the six and moves one-sided comparisons. | data | - | #267 |
| [lomo-null-1](lomo-null-1.md) | 2026-12-02 | Is 'the t rests on one or two markets' unusual under a matched null? | Ordinary in 6 of 7 gates; W38 is just more concentrated. | data | - | #298 |
| [panel-cycle-1](panel-cycle-1.md) | 2026-12-02 | Is there a slow cycle in the relative-return panel behind the shifted nulls' lean? | No, beyond small-sample bias. | tool | - | #277 |
| [panel-dk-size-1](panel-dk-size-1.md) | 2026-12-02 | Is the panel gates' DK t sized correctly? | No: oversized in five of six gates. | tool | - | #284 |
| [panel-episodes-1](panel-episodes-1.md) | 2026-12-02 | Do the BIS panel gates' leaning nulls rest on shared crisis episodes? | Partly, mostly Japan 1990-1998. | data | - | #262 |
| [panel-lomo-2](panel-lomo-2.md) | 2026-12-02 | Do the same few markets carry W53, W55 and W56? | No by the card's rule; each has its own carriers. | data | - | #285 |
| [panel-snull-2](panel-snull-2.md) | 2026-12-02 | Is the older panel gates' DK t oversized under their own shared-phase null? | Badly for W38, just for W50 and W63; by the dose-side rule five of six keep their size. | tool | - | #305 |
| [panel-tdrop-1](panel-tdrop-1.md) | 2026-12-02 | Does dropping one to three markets halve W53's t? | No; 11 of the other 13 panel t's are halved by some drop. | data | - | #293 |
| [w38-sweden-1](w38-sweden-1.md) | 2026-12-02 | Why does Sweden weigh so much in W38? | Its dose and returns together, mostly in two years. | data | - | #301 |
| [w54-lomo-1](w54-lomo-1.md) | 2026-12-02 | Does W54's leaning band rest on a few markets? | Spread by the card's rule. | data | - | #280 |
| [w66-capital-1](w66-capital-1.md) | 2026-12-02 | Is W66's capital part one episode? | No by the card's rule; partly 2021-2023 short-rate repricing. | data | - | #296 |
| [common-dose-size-1](common-dose-size-1.md) | 2026-12-03 | Does W73's full rule keep its size on its own design? | Yes (1.6-2.1% false passes); parts alone are oversized. | tool | - | #317 |
| [dk-bspec-1](dk-bspec-1.md) | 2026-12-03 | Why is the DK t oversized for doses with B's spectrum? | Sharp spectral peaks of the real outcome, not long memory. | tool | - | #323 |
| [dk-smallt-1](dk-smallt-1.md) | 2026-12-03 | Do fixed-b values or a wild bootstrap fix the short DK panel's oversize? | For iid doses yes; not for slow common-timing doses, so the S-null kill stays. | tool | - | #313 |
| [era-break-1](era-break-1.md) | 2026-12-03 | Do other era breaks (1973, 1980) upset the post-1950 designs? | Size and power per break given; see record. | tool | - | #320 |
| [era-fix-1](era-fix-1.md) | 2026-12-03 | Does a 1914 era remedy (dummy or demeaning) restore size for pre-1939 gates? | Both cut the oversize a lot. | tool | - | #307 |
| [era-oos-1](era-oos-1.md) | 2026-12-03 | Does era-screen-1's screen hold out of sample? | Yes: it misses no dangerous cell in the main sets. | tool | - | #336 |
| [era-screen-1](era-screen-1.md) | 2026-12-03 | Does an era-dummy screen flag dangerous break years? | Yes: it names the broken side in 50 of 50 design-years. | tool | - | #331 |
| [nw-fixedb-1](nw-fixedb-1.md) | 2026-12-03 | Does fixed-b fix the annual NW gate designs' small-sample oversize? | Partly; nothing sizes W69's design. | tool | - | #325 |
| [outcome-swap-1](outcome-swap-1.md) | 2026-12-03 | What drives the shared-phase null excess of W50 and W63? | Labels given per gate (outcome panel times common timing, or outcome panel). | data | - | #321 |
| [sapower-1](sapower-1.md) | 2026-12-03 | What do the gate rule's parts cost in power at equal size? | Most of the IAAFT rank's cost is t's oversize; the full rule stays weak. | tool | - | #333 |
| [si-swap-2](si-swap-2.md) | 2026-12-03 | Do W39, W41 and W41n have a shared-phase excess to explain? | No: unresolved for all three; no new kill line. | tool | - | #334 |
| [size-post1950-1](size-post1950-1.md) | 2026-12-03 | What size and power do the post-1950 JST world gate rules have? | Sized without a step; see record for power. | tool | - | #312 |
| [tp-country-1](tp-country-1.md) | 2026-12-03 | Are W78's single-country cells unusual? | Yes, and they are the term spread. | data | - | #330 |
| [w38-anatomy-2](w38-anatomy-2.md) | 2026-12-03 | Why is W38's DK t oversized under its shared-phase null? | Outcome-panel driven, not the war rows alone. | data | - | #308 |
| [w63-si-1](w63-si-1.md) | 2026-12-03 | Should an SI kill line be added on W63's design? | No: the SI premium belongs to the real path. | tool | - | #328 |
| [w73-power-1](w73-power-1.md) | 2026-12-03 | How much power does W73's full rule have? | Weak at a planted t of 3 (29-32%). | tool | - | #322 |
| [p2-size-1](p2-size-1.md) | 2026-12-07 | At matched size, is proposal 2 more powerful than the adopted panel rule? | No: keep the adopted rule. | tool | - | #355 |
| [panel-power-1](panel-power-1.md) | 2026-12-07 | How much power does the adopted panel rule have at partial R^2 1%? | Underpowered: 32-55%. | tool | - | #348 |
| [regime-null-1](regime-null-1.md) | 2026-12-07 | Why does W86's null lean, and can a regime-keeping placebo fix it? | Pre-window dose meets the 2008-09 rows; no placebo family restores size. | tool | - | #360 |
| [regime-null-2](regime-null-2.md) | 2026-12-07 | Does a within-regime block-resampling t-null hold size? | Yes, with one borderline cell, at a small power cost. | tool | - | #371 |
| [regime-null-3](regime-null-3.md) | 2026-12-07 | Should the t-null be proposed under the pre-stated rule? | No: it sits at the line and costs power. | tool | - | #378 |
| [regime-null-4](regime-null-4.md) | 2026-12-07 | Does a step-gated regime flag (b) hold size on slow monthly doses? | Yes; (b) is proposed under the card. | tool | - | #388 |
| [rulec-speed-1](rulec-speed-1.md) | 2026-12-07 | How much does rule C flatter a fast own-vol book on short histories (synthetic series)? | It flatters without any edge, more on short histories. | data | - | #369 |
| [rulec-speed-2](rulec-speed-2.md) | 2026-12-07 | Do volatility-dependent models reproduce the real rule-C gap? | No; under the null most of the gap is rule X's handicap (post hoc). | data | - | #382 |
| [shift-wave-1](shift-wave-1.md) | 2026-12-07 | Is the shifted rank mis-sized for slow own-normed doses? | Yes alone, but the 'both' rule keeps its size. | tool | - | #339 |
| [shift-wave-2](shift-wave-2.md) | 2026-12-07 | Is the shifted rank mis-sized on panel designs with own-normed doses? | Alone yes; the full adopted rule keeps its size; no change. | tool | - | #342 |
| [shift-wave-3](shift-wave-3.md) | 2026-12-07 | Does the 0.8 line hold on short 12-month overlapping designs? | Yes; no change. | tool | - | #361 |
| [shift-wave-4](shift-wave-4.md) | 2026-12-07 | Is the gate rule sized on W72's and W75's 3-month designs? | Yes; no change. | tool | - | #373 |
| [step-dose-1](step-dose-1.md) | 2026-12-07 | Do step doses break the surrogate families? | No; the full rule keeps its size. | tool | - | #379 |
| [tally-1](tally-1.md) | 2026-12-07 | What common effect size do the eight failed panel gates rule out? | Somewhere from 0.69% to 1.77% partial R^2. | data | - | #362 |
| [tally-2](tally-2.md) | 2026-12-07 | Simulated jointly, what do the eight failed panel gates rule out? | About 0.8-0.9% partial R^2. | data | - | #372 |
| [tally-3](tally-3.md) | 2026-12-07 | What do the six failed bond panels jointly rule out? | About 1.7% partial R^2. | data | - | #380 |
| [tally-4](tally-4.md) | 2026-12-07 | What common information ratio do the failed equity panels rule out? | About 0.26 (bond 0.39). | data | - | #383 |
| [tally-5](tally-5.md) | 2026-12-07 | Is the IR map robust to the DK lag choice, and what do added gates change? | Robust; equity IR95 falls to 0.22. | data | - | #392 |
| [tally-joint-1](tally-joint-1.md) | 2026-12-07 | Can a shared-phase joint draw pass both checks? | No; the own-span draw gives about 0.84%. | data | - | #385 |
| [trend-dgp-1](trend-dgp-1.md) | 2026-12-07 | Do fitted trends or within-year dependence explain the real rule-C gap? | No: they reach about half of it. | data | - | #386 |
| [variance-null-1](variance-null-1.md) | 2026-12-07 | Does the gate rule keep its size on W83's variance design? | Yes; the NW t alone does not; no change. | tool | - | #351 |
| [data-audit-1](data-audit-1.md) | 2026-12-08 | How should downloaded data come off the tree? | A proposal; a guard test followed. | tool | - | #425 |
| [dose-rebuild-1](dose-rebuild-1.md) | 2026-12-08 | Do W81, W90 and W100's doses rebuild from their publishers? | Yes; no verdict changes. | tool | - | #448 |
| [eng-latecron-1](eng-latecron-1.md) | 2026-12-08 | What does a late daily run do to the record? | The record prices and dates a late run correctly. | tool | - | #417 |
| [eng-register-n](eng-register-n.md) | 2026-12-08 | How should search rows and exact duplicates count in the register? | Search rows at their stated N; exact duplicates once. | tool | - | #434 |
| [eng-stepflag-1](eng-stepflag-1.md) | 2026-12-08 | Can one helper apply rule (b) the same way on every gate? | Built (kill-only). | tool | - | #433 |
| [ledger-consistency-1](ledger-consistency-1.md) | 2026-12-08 | Do the headline counts recount mechanically from gate-null.md, and do verdicts agree across files? | Yes; recount script and test added (a tool, not a gate). | tool | - | #466 |
| [p0-held-copy-1](p0-held-copy-1.md) | 2026-12-08 | Can the old price host's bars be held read-only and every gate re-run from the held copy? | Yes: held under the cache root with a manifest; W27/W28 byte-identical. | tool | - | #470 |
| [p8-exit-1](p8-exit-1.md) | 2026-12-08 | Can P8 stay a data source under its terms? | No: retired; cached copies kept, not used. | tool | - | #406 |
| [regime-null-5](regime-null-5.md) | 2026-12-08 | Does rule (b) hold both adoption lines on pooled seeds? | Yes: it qualifies for adoption. | tool | - | #422 |
| [replicate-old-1](replicate-old-1.md) | 2026-12-08 | Do six older gate records reproduce from their committed code and the cache? | Yes: all six reproduce exactly; no verdict can change. | tool | - | #455 |
| [tally-6](tally-6.md) | 2026-12-08 | Does fixing tally-3's mirror-side plant move the headlines? | By 0-6%; the headlines stay. | data | - | #409 |
| [tally-bond-indep-1](tally-bond-indep-1.md) | 2026-12-08 | Does an independent re-implementation of W70's tally draws agree with the fixed code? | Yes: 0 of 10,000 booleans differ. | tool | - | #469 |
| [tally-joint-2](tally-joint-2.md) | 2026-12-08 | Does tally-joint-1's fallback joint draw change when re-run on the correct side, checked by independent code? | Independent code agrees exactly; only the side reading moves (0.69% to 0.71%). (provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative).) | data | - | #457 |
| [gate-power-2](gate-power-2.md) | 2026-12-08 | How much power did each gate have to see a real effect? | Most could see only large effects: median 46% at a partial R^2 of 1% (upper bound), 33 of 83 under 80% even at 4%; about 20% at a realistic IR of 0.15 (post hoc). After gate-power-custody (65 rows kept; 14 held, built from P8-origin reads after #406; W50, W53-W55 withdrawn by #547): median 46%, 26 of 65 under 80% at 4%. (Scale note 2026-12-09, power-scale-recompute-1: the IR figures are the kill-only rule, not the bar; at the bar see power-scale-recompute-1 and power-floor-1. W96 back in (2026-12-15, held-rows-rebuild-3): 66 rows, 46.3% at r 1%.) | data | - | #489 |
| [tally-7](tally-7.md) | 2026-12-08 | Do the gates landed since tally-6 move the family tallies? | W115 and R106b enter the equity family; no headline moves by more than 10%. (provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative).) | data | - | #490 |
| [trail-privacy-1](trail-privacy-1.md) | 2026-12-08 | How can personal keys leave the record branch without breaking append-only? | One sanctioned runner migration to hash ids, logged in the corrections file; N unchanged. | tool | - | #485 |
| [register-redact-1](register-redact-1.md) | 2026-12-08 | Can a research key from a source made private later be redacted in the record and the register? | Yes: hash-listed redaction in both, checked against the listed hash; N and the bar unchanged. | tool | - | #501 |
| [tally-8](tally-8.md) | 2026-12-09 | Do four catch-up panel fails (R106, R111, R117, W121) move the tallies? | Yes, by more than 10%: equity IR 0.26 to 0.22 (0.22 to 0.19 with additions); bond unchanged. (provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative).) | data | - | #505 |
| [labels-3](labels-3.md) | 2026-12-08 | Can open publishers' series be keyed by the publisher's own code instead of a private source's mnemonics? | Yes: a mechanical relabel of the current tree; history untouched, no number changed. | tool | - | #473 |
| [data-paths-2](data-paths-2.md) | 2026-12-09 | Can every research lib read downloaded data through the harness loaders instead of `research/data/`? | Yes: 19 libs moved, outputs byte-identical; the P0 held manifest covers the in-place folders; a guard test freezes the rest. | tool | - | #511 |
| [runner-health-1](runner-health-1.md) | 2026-12-09 | Is the daily runner healthy before the private-mode PR? | Yes: 27 of 27 scheduled runs succeeded (start delay median 5.2 h); the trail checks pass; a post-run checklist and revert commands are written down. | tool | - | #520 |
| [tally-9](tally-9.md) | 2026-12-09 | Do W125, a one-year horizon map and a cross-calendar check move the family tallies? | Equity IR about 0.22 (0.21 with additions); common r without W41 0.33-0.47% on one yearly scale; the chained bound loosens the upper ends (post hoc). (provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative).) (Correction 2026-12-09, tally-12-joint: W121-W56 does not bind (+0.030 on 2,406 cells); the readings stay as recorded.) | data | - | #519 |
| [per-market-ir-1](per-market-ir-1.md) | 2026-12-09 | What common IR do the failed equity panels rule out per market, without cross-market breadth? | Results withdrawn under p8-exit-1 (p8-slip-2): the readings rested on designs rebuilt from P8-origin files. | data | - | #527 |
| [gate-power-3](gate-power-3.md) | 2026-12-09 | How much power did the 20 gates gate-power-2 could not re-run have? | No more than the others: median 36% at r 1%; R106 about 71% at IR 0.30 (post hoc), so the trilemma call stands. After gate-power-custody: R36 withdrawn (P8-origin, no open route), 19 rows kept; all 84 kept rows of both lanes 41.5% at r 1%. (Scale note 2026-12-09, power-scale-recompute-1: the IR figures are the kill-only rule, not the bar. W96 back in (2026-12-15, held-rows-rebuild-3): all 85 kept rows 42.2% at r 1%.) | data | - | #518 |
| [p8-slip-2](p8-slip-2.md) | 2026-12-09 | What did lanes compute from P8-origin inputs after p8-exit-1, and how is it handled? | Files read after #406: withdrawn (per-market-ir-1, check-E cells with W50 / W53-W55, #529); the five tallies' readings stay, marked provisional; W56 shown clean and restored; a read gate in code. | tool | - | #542 |
| [tally-11-open](tally-11-open.md) | 2026-12-09 | What do the equity tallies read without W50 and W53-W55, on open-built gates and draws only? | Looser, none tighter: equity IR95 about 0.25 (about 0.24 with additions); common r without W41 about 0.4 to 0.65% (headline 0.63%); J3 about 0.5 to 0.7%. Post hoc re-reading forced by the P8 custody rule, not a new test; W125 now carries most of the common-r headline. SUMMARY quotes only this re-tally. (Correction 2026-12-09, tally-12-joint: W121-W56 does not bind; the readings stay as recorded; SUMMARY now relies on tally-12-joint's most cautious reading (CoS ruling R2).) | data | - | #545 |
| [review-444](review-444.md) | 2026-12-08 | Can the private record mode's public fields be inverted to recover P2 prices? | Yes on the first private day (a weight gave a close to the cent): whole-percent weights as a stopgap, later replaced by private-publish-2 to -4. | tool | - | #467 |
| [private-publish-2](private-publish-2.md) | 2026-12-08 | Can private mode publish no field that is a continuous function of a P2 price? | Yes: commitments, discrete state labels and monthly whole-percent returns only. | tool | - | #483 |
| [private-publish-3](private-publish-3.md) | 2026-12-08 | Can a leak test bound what all published cells together reveal about P2 returns? | Yes: an LP reader fails the build if any P2 return is bounded tighter than 1 point; a separate salt secret; close lines; generic failures. | tool | - | #499 |
| [private-publish-4](private-publish-4.md) | 2026-12-09 | What is the simplest private mode with nothing to invert? | Commitment lines only for the P2-priced books; coin books keep labels and monthly returns; private mode stays off. | tool | - | #502 |
| [register-redact-2](register-redact-2.md) | 2026-12-09 | Can stage 2 of the research-key redaction run, with the guard checking case-insensitively? | Yes: 63 keys on 65 register rows; N, N_eff and the bar identical. | tool | - | #507 |
| [ci-health-1](ci-health-1.md) | 2026-12-09 | Why do main's CI runs show cancelled? | The concurrency group cancelled every run on a new push; runs on main now finish, timeout 45 minutes. | tool | - | #525 |
| [tally-r114](tally-r114.md) | 2026-12-09 | Does R114 on a per-calendar adapter move the equity tally? | It reproduces exactly and enters the family but moves no reading (weaker than R117 and bound to it; post hoc). | data | - | #528 |
| [data-paths-3](data-paths-3.md) | 2026-12-09 | Can the last research readers and old docstrings go through the harness loaders? | Yes: outputs byte-identical; the guard test catches aliases and f-strings. | tool | - | #530 |
| [names-ids-4](names-ids-4.md) | 2026-12-09 | Can names built from private sources' series codes be replaced by plain words? | Yes: 129 lines in 40 files down to 10 in 6; no number changed; the guard matches substrings. | tool | - | #533 |
| [ci-speed-1](ci-speed-1.md) | 2026-12-09 | Why are the audit-data tests slow? | They re-read every branch's tally nine times; a memo cut the offline suite from 1,078 s to 361 s, no check weakened. | tool | - | #543 |
| [tally-calendar-adapters](tally-calendar-adapters.md) | 2026-12-09 | Do R117 and W115 reproduce on the per-calendar adapter? | Yes, exactly; R117 is weaker on it (15.8% at r 1%); the family readings are withheld under p8-exit-1. | data | - | #540 (c) |
| [p8-slip-3](p8-slip-3.md) | 2026-12-09 | Which gate-power figures rest on P8-origin reads, and how are the bond draws guarded? | W50 and W53-W55 power rows withdrawn, W56's kept; bond draws gated; raw P8 readers limited to their gates. | tool | - | #547 |
| [ci-speed-2](ci-speed-2.md) | 2026-12-09 | Can the next slow tests share their fixtures? | Yes: a session memo of the backtest replay cut the offline suite from 377 s to 221 s. | tool | - | #548 |
| [gate-power-custody](gate-power-custody.md) | 2026-12-09 | Which gate-power rows read P8-origin copies after #406, and what do the kept rows say? | 14 held, R36 withdrawn; kept 65 rows median 46.3% at r 1%, all 84 kept rows 41.5%; no re-test guard changes. (W96 back in 2026-12-15, held-rows-rebuild-3: 66 rows 46.3%, all 85 kept rows 42.2% at r 1%.) | data | - | #550 |
| [p8-audit-ci](p8-audit-ci.md) | 2026-12-09 | Can every test and lane run be stopped from opening P8-origin files? | Yes: an open-audit hook for every pytest session and lane script; full suite 0 P8-origin opens. | tool | - | #551 |
| [gate-power-cure-1](gate-power-cure-1.md) | 2026-12-09 | Can W82's power row be cured on the open unemployment vintages? | No: they are quarterly (t +0.515 on 105 rows against +0.425 on 176); W82 stays held, aggregates unchanged; more draw sets gated. | data | - | #554 |
| [held-rows-rebuild-1](held-rows-rebuild-1.md) | 2026-12-09 | Do the held gate-power rows have open routes, and what power do they show on open doses? | Three rebuilt as new labelled rows outside the aggregates: W90-rb 50.8% at r 1% (held 50.0%), W83-rb 41.0% (held 53.3%, fewer rows), W82-rb 21.8% (held 24.9%); the other 11 have no open copy on disk (BEA: CoS browser item; publisher A and B: owner by hand; W51: Board archive fetch lane). | data | - | #561 |
| [held-rows-rebuild-2](held-rows-rebuild-2.md) | 2026-12-09 | Do the Dallas Fed real-time OECD files rebuild W73 / R73, and may the Board's G.19 archive be fetched for W51? | No and yes-but: the Dallas Fed files end with the 1998-11 vintage (W73 needs 2013-06 on), so no rebuilt row; the Board's robots.txt is a real 404 and its terms say public domain, so scripts are allowed, but each release prints only 13 periods against W51's 73-month one-vintage dose; the lead ruled no-go on the archive fetch, so W51 stays held with no open route. | data | - | #576 |
| [ci-speed-3](ci-speed-3.md) | 2026-12-09 | Where does the offline suite spend its time under the open-audit hook? | Not in the hook (0.11 s a session); the research-tally reading re-parsed the same rows, now parsed once (one reading 10.8 s to 5.3 s CPU). | tool | - | #569 |
| [log-guard-1](log-guard-1.md) | 2026-12-09 | Does any daily-runner output name a private source? | One live path quoted an answer's text into the public log (the two bill-rate parsers); it now describes the answer, and an offline test finds no private name or host in any output, public or private mode. | tool | - | #522 |
| [tally-12-joint](tally-12-joint.md) | 2026-12-09 | Drawn jointly, do the linked gates of tally-11-open's open set tighten the tallies? | Not reliably: the plain joint reading is near independent (common r 0.35%), but re-pairing under-reaches five links, and readings run from 0.35% to 0.70% by which links are bounded. SUMMARY relies on the most cautious reading (CoS ruling R2: common r 0.70%, IR95 0.275 / 0.321). W121-W56 was keyed on Japan cells only; on all common markets +0.030, not binding. Post hoc. | data | - | #553 |
| [restricted-audit-2](restricted-audit-2.md) | 2026-12-09 | Can the open-audit hook also refuse P0, P10, P2 and the key files? | Yes: held and runner-written P0 copies, P10, P2 rows, the private ledger and the key files are refused, classed by the code that wrote each file; P0 reproduction still works behind its flag; full suite with flags unset 0 refusals after one fix. | tool | - | #558 |
| [gate-power-4](gate-power-4.md) | 2026-12-09 | How much power did six more open gates (W121, W125-W128, W115) have? | On R1's scale at IR 0.30: W125 27.6%, W128 26.3%, W126 26.4%, W115 3.5%, W121 3.0%, W127 1.4%; the per-row r columns overstate power. P0 rows left out (CoS ruling). W123 / R123 pass rule (d) in 99.6% / 100% of draws at r 1%. Dated note 2026-12-15 (power-floor-1): W126's 26.4% is a coarse-grid upper bound, 4.7% on the fine grid; six-row median 4.1%. | data | - | #570 |
| [hook-replay-1](hook-replay-1.md) | 2026-12-09 | Do the numbers recorded since 2026-12-08 22:00 UTC reproduce under the open-audit hook? | Every number that could be re-run without the flag reproduced exactly; the hook refused one unguarded P8 read (h8-cell-1); some items cannot be replayed without the flag. Note 2026-12-09 (p8-gap-3): three corrections, no number moves. | tool | - | #572 |
| [names-ids-5](names-ids-5.md) | 2026-12-09 | Can the last code-derived labels of names-ids-4 be put in plain words? | Yes: the 10-year yield column label (48 lines in 21 files), wide-49's cache-folder constant and slow-1's report names; no number changed. | tool | - | #574 |
| [power-calib-1](power-calib-1.md) | 2026-12-09 | Is the cards' analytic power formula right on synthetic panels shaped like recent gates? | At the per-market IR it is quoted for, it understates power (99-100% simulated at IR 0.30 against the formula's 30-89%); R106's 0.71 against 0.89 is a yardstick difference. It led to CoS ruling R1: guards on the pooled per-year IR, simulated, with the design's own critical value (4.5-4.7 on 22 periods); there a 22-24-year panel has about 1-2% power at IR 0.30. | data | - | #575 |
| [power-scale-recompute-1](power-scale-recompute-1.md) | 2026-12-09 | On which IR scale were the power tables, and what power did the kept gates have at the bar? | The IR columns were already pooled per period, but at the kill-only line. Over 67 kept rows at IR 0.30: median 15.9% at the bar, 5.0% against each design's own critical value; on the lower of the mean-t and direct-Sharpe readings 12.8% and 2.6%. Guards passed per row fail pooled (W125 0.558, W126 0.058, W128 0.469); results stand. Later note (power-floor-1): W59's design is refused since p8-gap-3; SUMMARY quotes these figures for 66 rows (W59 out). | data | - | #578 |
| [p8-gap-3](p8-gap-3.md) | 2026-12-09 | Can hook-replay-1's two findings (h8-cell-1's unguarded P8 read, W59's row) be fixed? | Yes: the read now goes through the guard (W100) and reproduces; the CoS classed h8-cell-1's re-run a minor slip with no new value; W59 is untouched (no P8 value reaches its design) but its cached draws are now refused; aggregates unchanged. | tool | - | #580 |
| [held-rows-rebuild-3](held-rows-rebuild-3.md) | 2026-12-15 | Do the held BEA rows (W96, W97, W102, W48) reproduce on BEA's own tables? | W96 cured (same 577 rows, t equal, power row equal) and back in the aggregates (gate-power-2 66 rows, 46.3% at r 1%; all kept rows 85, 42.2%). W97 and W102 not cured (why: held-rows-p8look-1, rounding, and a stale capital stock for W102). W48 misses the card's 1e-10 bar (t gap 1.28e-10) and stays not cured (lead's ruling: the bar was fixed before the number). | data | - | #589 |
| [power-floor-1](power-floor-1.md) | 2026-12-15 | What power did the kept gates have with R1's synthetic floor on every row? | 73 kept rows: median 2.0% at pooled IR 0.30 (0.6% at 0.15), none at 50%, about 4.2 passes expected (0.7 at 0.15); the floor binds in 28 rows and lifts all 7 below-bar critical values above the bar; a finer grid lowers W41, W40, W18 and W126 (26.4% to 4.7%). | data | - | #591 |
| [forward-record-power-1](forward-record-power-1.md) | 2026-12-15 | How many years of live forward record would it take to confirm an edge? | On R1's scale, 50% power at one-sided 5% needs 10.8 / 30.1 / 120 years at pooled IR 0.50 / 0.30 / 0.15 (41 / 114 / 458 at the research bar); every book has 0.05-0.09 years; pooling the books helps little (they move together). No gate. | data | - | #594 |
| [held-rows-p8look-1](held-rows-p8look-1.md) | 2026-12-15 | Why do W97's and W102's P8 copies differ from BEA's table? | W97: rounding (the copies carry BEA's current vintage to the million, the table to 0.1 billion). W102: rounding on investment plus a government capital stock stale in 2021-2024. A cure needs BEA figures to the million (robots-closed files, a CoS browser item). | data | - | #603 |
| [intraday-origin-1](intraday-origin-1.md) | 2026-12-15 | How should the audit hook class the desktop hourly store, and gate-power-4's held P0 draws? | File by file by writer: coin series and the collector's log open, seeded ETF hours and the revisions log P0 (runner kind), every other name P2; held P0 draws, and any `p0-held-<date>/` folder, P0 that no flag opens. Runner untouched. | tool | - | #600 |
| [killswitch-card-1](killswitch-card-1.md) | 2026-12-15 | Can a stop rule for the live books be carded that keeps healthy books running? | Yes, on synthetic data (not applied): false stops at active IR 0.30 4.1% in ten years; a broken book stopped at month 6 in 65-76% of cases and within 12 months in 98.7-99.8%; a book with IR 0 only 13.6% in ten years: only large failures are caught. | tool | - | #601 |
| [names-pass-p8codes-1](names-pass-p8codes-1.md) | 2026-12-15 | Can P8's own series codes leave the current tree (first pass)? | Yes for records, cards and nine modules: plain-words labels citing the publisher's code, keyed through the private registry; no number changed; seven append-only rows wait for the combined redaction. | tool | - | #595 |
| [names-pass-p8codes-2](names-pass-p8codes-2.md) | 2026-12-15 | Can the long-run macro builders drop P8's series codes too? | Yes: 275 occurrences in 20 files relabelled; bond-resource-1 re-run byte-identical, three other results identical in a synthetic-read check; no number changed. | tool | - | #605 |
| [register-redact-3](register-redact-3.md) | 2026-12-09 | Can the last stage of the research-key redaction run, with the old log rows cleaned once? | Yes: 77 keys and an idea-level id; 141 old `tries.md` rows cleaned to their ids (32 keep a short public head: gate id, verdict or one of 4 `wide-<n> candidate` notes); N, N_eff and the bar unchanged. Merged 2026-12-15 after a finished daily run. | tool | - | #538 |
| [p8-treasury-prefix-1](p8-treasury-prefix-1.md) | 2026-12-15 | Can the long-run builders' last P8-prefix Treasury reads move to the open source? | Yes: the seven daily Treasury yields are read by their public Board H.15 keys from the open file (input series identical), and smooth-screen-1's daily rows take their kind from a declared table; no committed number changed. | tool | - | #609 |
