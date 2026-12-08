# inputs-map-1: every kind of input, tested and untested

Lane `inputs-map-1` (meta), 2026-12-08 (UTC). Card: [`cards/inputs-map-1.md`](cards/inputs-map-1.md)
(pushed in 2abceac1 before this map; it fixes the scoring rule used in the ranking). PR #408.
Research only: no statistic was computed on any data. Cache directories were listed only to say
whether a free source is already on disk. Nothing about what anyone might buy; paid sources are
another lane's survey, free sources are data-wide-3's.

## In plain words

- **Most kinds of input have been tested, and every one has failed so far.** The project has
  run 100 pre-registered gates. Nearly all of them used something other than prices: macro
  statistics as first published, credit and bank balance sheets, the yield curve and term
  premium, futures positioning, official and Treasury flows, survey dispersion, newspaper word
  counts, weather, disasters and calendars. Screens covered options, positioning and on-chain
  data at 1, 4 and 13 weeks. None produced a usable rule. Six gates passed only the weak first
  stage. Five of those then failed their repeat on new data. The sixth (W99, banks' holdings of
  government bonds) is waiting for its repeat.
- **So the record does not back "a different kind of information beats a different price
  transform".** Non-price inputs failed about as often as price transforms. One caveat: most
  macro gates rest on 10-40 truly independent observations, so "failed" often means "could not
  be shown", not "shown to be zero".
- **What has honestly never been tried:** what markets expect the central bank to do next
  (futures, or the 2-year yield around Fed meetings); anything read from central-bank text
  (statements, minutes, the Beige Book); the standard news-uncertainty measures; and surveys of
  expected stock returns. Money supply was tried only once, in a weak form (a yes/no switch on
  six assets since 1994).
- **Why these were never tried:** mostly the project's own screening, not missing data, but
  not one filter alone. wide-11's F1 filter ("not announced") cleanly rejected the survey
  readings (consumer sentiment, Livingston stock forecasts) and nowcasts. Central-bank text
  passed F1 as a risk premium (Beige Book) or was "contested" (statement novelty); those were
  parked on low scores ("priced on the day", "text channel dead (W34)"). News uncertainty was
  dropped by F2 (NVIX is fitted to the US equity implied-volatility index (P10 a)) or as "heavily studied" (EPU). Policy surprises
  were never scored as a candidate. The lead has since waived F1 for these lanes; see "Lead's
  calls" at the end.
- **Top proposal:** a cheap test, on data already on disk, of whether bond prices keep drifting
  for weeks after a Fed meeting in the direction of the meeting's surprise. Don't expect any of
  the five proposals to change the book. The bar for a new pick is far above what published
  effects keep once they are known.

## How to read the table

- **Tested** = a pre-registered gate (W-number, judged against its own placebos,
  `gate-null.md`), a strategy try logged in `tries.md`, or a logged screen (weekly or slower IC,
  `info-1`, `slow-1`). **Filtered**, **parked** or **listed** (a card's F1/F2 filter, a power
  verdict, or a survey entry, all before any data) is **not tested** and is counted as untested
  here.
- **Independent observations (free)**: events for an event design; for a persistent dose,
  roughly T x (1 - rho) / (1 + rho) from the lag-1 autocorrelation the gate records report
  (`acf1`), or the record's own count. Orders of magnitude, not measurements. `[memory]` marks
  a fact not checked in this lane.
- Counts on `main` after #391 (merged into this branch): **137 mechanisms, 29 tested by a
  strategy, none passed; 100 gates, six kill-only passes (W32, W36, W45, W53, W73, W99): five
  killed by their replications, W99 pending R99; family bar p < 0.10 / 137 = 0.00073**
  (`gate-null.md`, count after W99 and W100).

## The map

| Class | What was tested (gates, strategies, screens) | Verdict | Independent observations, free | Honestly untested |
|---|---|---|---|---|
| 1. Prices and their transforms (trend, momentum, vol, reversal, breadth, ML on price features) | Run 1 (14 literature ideas), run 2 (31 ML versions), RL 1-7, `fm-1` foundation models, trend tune, `e4`, own-vol and fast caps (#251, #253, #256, #266, #347), re-entry rules, breadth, reversal (W64, R64), `critical-slowing` W11 (W82, W83 and W93 have macro or US equity implied-volatility index (P10 a) doses: classes 2 and 11), `deep-1`/`combo-*` blends; thousands of `tries.md` rows | Nothing beats `tsmom12`; `tsmom12` itself is crash insurance, not an edge (SUMMARY, first item). `ecy-trend`, `e4` parked or demoted | Rows are plentiful (US daily from 1926, 41+ stock markets, JST 17 countries from 1870); the binding count for timing is falls: 21 US falls of 25% or more since 1927, 19 effective in 13 developed markets since 1966 | Nothing material within the six-asset long-only book. Cross-sectional and long-short price signals need shorts (answer B7). This class is the most worked |
| 2. Macro levels and vintages (as known against revised) | `macro-1` (real rate, Fed hiking, as-of macro features), `macro-skill` screen (68 feature-asset pairs), RL macro inputs; gates on as-known vintages: W80 output variability, W81 capacity drop, W82 unemployment, W83 G.17 IP.B50001.S, W98 housing starts, W101 investment rate (P8 vintage / Philadelphia RTDSM); on today's vintage: W96, W97, W102; revisions as a dose W44; JST panels W38, W59, W62, W65, W71, W73, W77; inflation memory and uncertainty W60, W63, W66, W70, W74 | All gates fail; W73 passed kill-only and was killed by its replication. `tp-realtime-1` showed full-span model inputs leak the future | P8 vintage/RTDSM from the mid-1960s: about 600-800 monthly rows per series, acf1 0.94-0.998 in the records, so about 10-40 effective per dose; JST annual 17 countries 1870-2020, common shocks, about 100-300 country-years | **Macro surprises against a consensus** (released number minus the forecast; SPF medians are a free quarterly consensus); **nowcasts** (timestamped, from about 2011) `[memory]` (nowcast forms filtered F1: wide-15 X4, wide-22); business surveys (ISM, PMI) not in the free cache. Levels and vintages themselves: well covered |
| 3. Money and credit aggregates (M1/M2, bank credit, household and corporate credit) | `liquidity` strategy (real M2 below zero; Fed balance sheet shrinking: 0.95 / 1.11 and 0.95 / 1.09 against 1.05 / 1.20); M2 as an RL and screen input; W51 card credit, W53 household credit (kill-only pass, killed), W54 corporate credit, W68 credit-boom breadth, W69 public-debt breadth, W33 margin receivables, W39 bank capital, W49 bank births, W60 dealer repo strain, W91 Fed duration holdings, W20 Fed purchases; W99 bank safe-asset share (H.8) and W100 noncore funding | All fail except **W99: kill-only pass (t +2.71, rank 1 of 41 both families), unreplicated**, post hoc 2009-2025 t -1.77 | M2 monthly from 1959 (P8, its vintage archive vintages cached), acf near 1, so about 10-20 effective in growth form; H.8 from 1973 (W99: acf1 0.998); JST credit 17 countries; JST broad and narrow money `[memory: columns money, narrowm; check the header]` | **Money growth as a gate** (a predictive regression with its own placebos) on long data: US M2 1959-2025 with vintages, or the JST money panel 1870-2020. Never run; M2 was only a 0/1 phase on six assets since 1994 (5-7 spells). Credit: covered; W99's R99 is queued |
| 4. Yield-curve shape and term premium | `yield-curve` strategy (out a year after inversion: 1.13 / 1.17), `y10`, `term-tilt`, `ts-carry` (bond carry), W24 / W66 / W70 / W74 (inflation uncertainty on bonds and the curve), W76 curve carry (t +2.67, failed its S-null kill), W78 real-time term premium, W79 term spread on unseen US and Japan data, W90 real yield on gold, `tp-country-1`, `affine-tp-1` | All fail | US monthly from 1953, daily from 1962; about 8 inversions since 1968; JST long and short rates 17 countries from 1870; zero curves for four countries (zc-curve-1); acf1 0.92-0.98, about 10-40 effective per country | The **short end** as a policy-path meter (2-year minus fed funds; Engstrom and Sharpe's near-term forward spread) `[memory]`; **breakeven inflation** (TIPS from 1997). The slope, level and term premium themselves: well covered |
| 5. Market-implied policy expectations (fed funds futures, OIS) | Nothing on expectations. Realised policy only: `fed-hiking`, `real-rate` (strategies); FOMC calendar: `ann-1` (day-0 premium dead after 2015), `fomc-cycle` (dead), `pre-fomc-drift` (dead, literature), `fomc-bond-drift` parked (forward only); `policy-gain` (wide-49 M4) parked; `rate-bet-load` (wide-54 N11, positioning in Eurodollar futures) not gated | No test of an expected-policy input exists | 256 scheduled FOMC statement days 1994-2025 are cached (`derived/survey-2/fomc.csv`; one, 2025-12-10, is in the held-out year); P8 H.15 RIFSPFF_N.D, H.15 RIFSPFF_N.M, H.15 RIFLGFCM03_N.B, H.15 RIFLGFCY02_N.B cached (2-year from 1976 `[memory]`). As events: about 250, independent enough; as a slow dose: about 20-40 effective | **Fed funds futures-implied path never tested; OIS never; policy surprises never** (the day's move of short yields on meeting days); the 2-year yield is used only as a bond-return input (data-long-3, pooled-2), never as a policy-path dose. Published dots (from 2012) never |
| 6. Central-bank text (statements, minutes, Beige Book, speeches) | None tested. `beige-book-tone` (wide-25 P13) scored 3, parked ("priced on the day; narrative-text channel dead (W34)"); `fomc-novelty` (wide-49 M13, edit distance between statements) parked on the same grounds; `dissent-count` (wide-56 M8) called "killed in other words" by W66/W70/W74, which used no text | Never tested. The "text channel dead" reason rests on one gate (W34: one word in local newspapers 1925-1963), a different source and claim | About 250 FOMC statements since 1994; minutes released three weeks after the meeting since 2005 (about 165); Beige Book eight a year, public since 1983 (about 340) `[memory]`. None of the text is cached | **Everything**: statement tone or hawkishness with a fixed dictionary, statement-to-statement change, minutes, Beige Book tone, speeches, other central banks |
| 7. News text and counts | W34 `panic-words` (share of articles with "panic", American Stories 1925-1963; fixed word, no model; wrong sign, t +1.19 against predicted < 0); W25 `act-haven` (GPR daily, a newspaper-count index; wrong sign); official-document counts W27 (roll calls), W75 (Federal Register rules); event counts W30, W31, W37, W40, W41; attention: `attention-peak` (Wikipedia views, coins; dead) | All fail | American Stories 1925-1963 cached (39 year files, 30 GB; the full set runs 1774-1963); GPR daily cached; GDELT only 30 daily files cached. A monthly text share with acf1 near 0.7-0.8 gives about 50-120 effective months per 40 years | **EPU in any form** (data-wide-1 row 5 scored 3, "heavily studied, fails unseen", never gated); **NVIX** filtered F2 (fitted to US equity implied-volatility index (P10 a)); a dictionary uncertainty count on American Stories (fixed in advance, no model); GDELT tone; SF Fed news sentiment (listed, no return claim found); any topic-model or language-model measure (all untested, and contaminated if a model reads old text) |
| 8. Survey expectations (SPF, publisher G, Livingston, AAII) | W24 (SPF 10-year CPI forecast dispersion on bond returns; dead); `gap` (publisher G sentiment inside trend, strategy: -0.09, 0 of 5 eras); `fng` (crypto Fear & Greed; dead); RL macro inputs | All fail | SPF quarterly from 1968, about 230 surveys (dispersion files cached); publisher G monthly from 1978 (US consumer sentiment survey index (P18, P8 copy) cached, vintages too); Livingston semiannual from 1946, about 156; AAII weekly from 1987 (refused scripts, info-1). Persistent: tens effective each | **Survey expectations of stock returns** (Livingston stock forecasts, filtered F1 by wide-50 as "a mispricing read off a published number"; AAII not fetched); `consumer-sentiment` as a gate (wide-20 P10, filtered F1); **SPF recession probability**; publisher G inflation expectations; **SLOOS** lending standards (`lending-standards`, scored 5, parked: ECB portal refuses scripts, US alone a slow quarterly dose) |
| 9. Positioning (CFTC COT) | Screens: info-1 (5 COT inputs, weekly IC; best -0.035), slow-1 (4 and 13 weeks); gates W22 hedging pressure, W85 gold crowding, W86 implied-volatility-futures leveraged funds, W87 Treasury basis, W88 E-mini dealers | All fail; the COT 4-week change was the only screen input above chance, far below the useful level | Weekly from 1986 (legacy) and 2006 (TFF), cached; about 1,300+ weeks per input; slow-1: about 820 effective cells at 4 weeks, 340 at 13 | Rate-futures positioning (`rate-bet-load`, N11; a disguise of W22/W87); currency futures (no currency in the gym). Mostly covered |
| 10. Flows (fund flows, Treasury/TIC, official) | W2 tax-date drain, W4 coupon payments, W6 payday inflows, W9 auction dealer take-up, W10 index extension, W20 Fed purchases, W23 foreign official custody, W28 tax refunds, W89 foreign purchases of US stocks (TIC), W91 Fed duration share, W95 official gold holdings; `rebalance-pressure` (strategy) | All fail | TIC monthly from 1977; H.4.1 weekly from 2002 (cached); NY Fed operations; publisher B reserves. Tens to hundreds effective by design | **Mutual fund and ETF flows** (`fund-flows` filtered: data not keyless, and flows chase returns); spot bitcoin ETF flows (listed, survey-2 S13; from 2024 only) |
| 11. Options-implied measures (US equity implied-volatility index (P10 a), skew, put/call, VRP) | Screens: info-1 (7 P10 inputs incl. put/call, tail-skew index (P10 f), VRP, US equity implied-volatility index (P10 a) term structure, implied-volatility-of-volatility index (P10 b)/US equity implied-volatility index (P10 a)), slow-1 (4 and 13 weeks), wide-1 N2 (VRP killed by its weekly IC -0.002); gates W93 (US equity implied-volatility index (P10 a) tail index), W86 (implied-volatility-futures positioning), W1 opex pinning; `iv-call-1` as a hedge; `macro-skill` US equity implied-volatility index (P10 a) | All fail; screens below the useful level | US equity implied-volatility index (P10 a) from 1990, tail-skew index (P10 f) from 1990, put/call 2006-2019 (free file stops 2019-10), US equity implied-volatility index (P10 a) futures from 2004, DVOL from 2021; about 1,300 weeks; VRP acf moderate | VRP or put/call as a **pre-registered monthly gate with its own placebos** on years the source papers did not use (VRP after 2007): screened, never gated. Option-implied crash probabilities, implied correlation |
| 12. Fundamentals (valuation, earnings, dividends) | invest-1 `cape-tilt`, `real-tilt` (dead), `ecy-tilt`, `ecy-trend` (parked: train +0.09 p 0.002, out of sample +0.04 p 0.13); `ecy-parts-1` (the CAPE part adds nothing; the real bond yield carries it); `ts-carry` (dividend-yield carry, dead); W46 IPO heat, W47 payout ratio, W101 investment rate, W102 public capital, W96 wage share, W97 housing share | All fail; `ecy-trend` parked (right sign, too small to prove) | Shiller monthly from 1871; JST dividend yields 17 countries from 1870; French country E/P annual from 1975; valuation acf near 1, so a few independent decades (invest-1) | Earnings revisions and analyst forecasts (not free); cross-sectional value and quality (factor files arrived with data-wide-3; long-short needs shorts, B7); net equity issuance beyond IPO counts |
| 13. Cross-asset signals | `xtsmom` (bond trend gating stocks; dead), `contagion-catchup` (dead), `spillover`, `transfer-entropy` (dead, literature), info-1 cross-asset 13-week moves, `usd-1` (dollar 13-week: did not replicate), `oil` (strategy), W90 (real yield on gold), `commod-flip-1`, `principal-portfolios` (dead, overlap) | All fail | As class 1 | `gold-platinum` (dead on power: one global dose); `commodity-currency` (parked: no currencies in the gym). Little left |
| 14. Calendar and event | W1, W2, W3 lunar, W5, W6, W12, W13, W14, W16 geomagnetic, W17 fork upgrades, `seasonal-20y`, `fomc-cycle`, `ann-1`, turn-of-year (wide-7, forward only), `month-end-bonds`, `halving` (failed bar, not believed), weather and disasters (W15, W19, W29-W32, W35, W40, W43) | All fail; W32 passed kill-only, killed | Thousands of days; events independent | Nothing material |
| 15. On-chain crypto | rl-2 (MVRV, address growth and more, inside an RL tilt), info-1 (hash rate, Puell, transactions, Fear & Greed, funding, basis), W17 forks, W21 stablecoin issuance, W84 perpetual funding, `carry-2`/`carry-3` (funding carry, failed held-out), `halving`, `attention-peak`, `cointop-1` | All fail | Two coins: about 300-670 weeks; four halving cycles; 30 perps from 2020. Chance alone reaches IC 0.22-0.29 (info-1) | Exchange flows (left out on purpose by rl-2: Coin Metrics revises the labels, no vintages); more coins would be the only way to tell, a book question |

## What the map says about the project's filters

- **The untested classes are untested because of the screening, not for lack of data; F1 is
  only part of it.** wide-11's F1 accepts an input only if it is a flow not public before the
  window, or a risk premium; a public number read as news (a mispricing) fails it. F1 filtered
  consumer sentiment (wide-20 P10), Livingston forecasts (wide-49 M8, filtered in wide-50, which
  also failed it on F2) and nowcast forms (wide-15 X4, wide-22); lending standards (wide-32 V2)
  fail F1 "on a strict reading" (wide-44) but were parked first on data. The rest were not F1
  rejections: the Beige Book (wide-25 P13) **passed** F1 as a premium (b) and was parked on a
  score of 3 (cause 0, "priced on release"; not killed 0, W34); statement novelty (wide-49 M13)
  had F1 "contested" and was parked on a score of 3; NVIX (wide-15 X10) passed F1 (b) and failed
  F2; EPU (data-wide-1 row 5) was scored 3 as "heavily studied, fails unseen"; policy surprises
  were never scored. The common thread is the judgement that a public input is "priced on the
  day", applied in F1 or in the cause point. An expectations or text class read as slow
  diffusion is the owner's "quality of information" idea in its plainest form, and that reading
  fails F1. The lead's waiver (below) covers it; the placebo gate and the family bar stay as the
  guard.
- **"Text channel dead (W34)" is a weak generalisation.** One gate on one English word in local
  newspapers, 1925-1963, came out with the wrong sign at t +1.19. That says little about
  central-bank text or uncertainty dictionaries. It should not park those classes.
- **Power, not only failure.** tally-joint-1 rules out, at 95%, a common partial R squared
  above 0.84% across eight slow gates. Effects smaller than that remain possible, and the
  published effects for most classes here, after the haircut, are smaller than that.

## Ranking of the untested classes (card's rule: P x O, ties by distance from a dead try, then cache)

P = prior after the haircut (0-3); O = independent observations available free (0-3).
Literature facts here are `[memory]` unless a record is cited; a lane must check them first.

| Rank | Untested class | P (evidence) | O (observations) | Score | Tie-break notes |
|---:|---|---|---|---:|---|
| 1 | Policy surprises and the implied policy path (class 5) | 2: post-announcement drift in Treasury yields in the direction of the policy surprise (Brooks, Katz and Lustig, NBER w25127, 2018); short-rate expectation errors predict bond excess returns (Cieslak, RFS 2018) `[memory]` | 2: about 250 scheduled meetings 1994-2025 as events; data cached | **4** | Far from every dead try (ann-1 and fomc-cycle are unconditional calendar premia; this is signed by the surprise); data on disk |
| 2 | Central-bank text with a fixed dictionary (class 6) | 1: statement content forecasts policy and moves yields (Lucca and Trebbi 2009); Beige Book tone tracks activity (Armesto et al. 2009); return evidence thin `[memory]` | 2: about 250 statements; about 340 public Beige Books | 2 | Far (parked, never tested); not cached |
| 3 | Survey expectations of stock returns (class 8) | 2: survey return expectations move opposite to later returns across six surveys (Greenwood and Shleifer, RFS 2014) `[memory]` | 1: Livingston about 156 half-years from 1946 (persistent); AAII refused scripts | 2 | Far (filtered, never tested); not cached |
| 4 | Money growth as a gate on long data (class 3) | 1: mixed; money and "excess liquidity" claims for stock returns are not robust in the published record `[memory]` | 2: US M2 1959-2025 with vintages (1959-1993 unused by `liquidity`); JST panel | 2 | Medium: the same input as the dead `liquidity` strategy, a different design on mostly unused years; cached |
| 5 | News uncertainty by fixed dictionary (class 7) | 2: policy uncertainty predicts higher excess returns (Brogaard and Detzel, MS 2015); news-implied volatility predicts returns 1890-2009 (Manela and Moreira, JFE 2017) `[memory]` | 1: about 470 months 1925-1963, about 50-120 effective; EPU after 2012 adds about 20-40 | 2 | Near: W34 used the same corpus and its t (+1.19, the premium side) is already seen; 1925-1963 lies inside Manela-Moreira's sample; cached |
| 6 | Option-implied VRP as a monthly gate (class 11) | 2: Bollerslev, Tauchen and Zhou 2009; international follow-ups `[memory]` | 1: about 210 months after 2007 | 2 | Near: screened by info-1 and slow-1 (seen) |
| 7 | Macro surprises against a consensus (class 2) | 1 | 2 | 2 | Near: `announcement-premium` dead, W44 |
| 8 | Rate-futures positioning (class 9) | 1 | 1-2 | 1-2 | Near: a disguise of W22/W87 |
| 9 | Fund and ETF flows (class 10) | 1 | 0-1: not keyless | 0-1 | - |
| 10 | Breakeven inflation (class 4) | 1 | 1 | 1 | Medium |

## Top five lanes (sketches, not cards; nothing was run)

Under F1 as written: `policy-surprise-drift` and `return-expectations` fail (slow diffusion
or a mispricing read off a public number); `fed-text-tone` and `money-growth-gate` pass only in
a premium reading (as P13 did); `news-uncertainty-count`, read as a risk premium, passes (b), as
X10 did. The lead waived F1 for all five (Lead's calls, below). Each is a gate
judged against its own placebos (`gate-null.md`), kill-only by step 7 unless it has more
independent episodes than the bar needs. None of them can become a pick on its own: the bar
for a new pick is z >= 4.72 (`register/BAR.md`).

1. **`policy-surprise-drift`: Treasury drift after Fed surprises.** Dose: the change in the
   2-year Treasury yield (primary source: the US Treasury daily par yield curve, 2-year, by the
   lead's call; P8 H.15 RIFLGFCY02_N.B only if lane p8-exit-1 clears P8 use; the 3-month bill as a
   second, pre-stated dose from the same Treasury file) from
   the close before to the close after each scheduled FOMC statement day in
   `derived/survey-2/fomc.csv`. This is a free stand-in for a futures-implied surprise. It
   mixes in the day's other news, so the card names that bias. Outcome: TLT (or the 10-year par
   bond from H.15 RIFLGFCY10_N.B before TLT exists) log return over trading days +2 .. +20 after the
   statement. Predicted sign: negative, since a hawkish surprise means yields keep rising. Gate:
   slope with a Newey-West t; placebos are 40 non-meeting days drawn with the same weekday mix,
   plus a sign-scrambled set; replication fixed on the card. Unseen years: 2017-2025 lie after
   the source paper's sample `[memory: check its end date]`, so they are gating; 1994-2016 is
   shown only. Drop 2025-12-10, which is in the held-out year. About 70 unseen meetings, so the
   gate is kill-only. If it passes, a FOMC-futures dataset (paid, out of scope here) would be
   the replication.
2. **`fed-text-tone`: hawkishness of FOMC statements by a fixed dictionary.** Look-ahead fix:
   **a dictionary fixed on the card, no language model.** The candidate lists are the
   Loughran-McDonald (2011) negative and uncertainty lists, or a hawkish/dovish word-pair list
   published before the test window. The card must name one and freeze it, and say whether the
   list's authors saw the test years. A language model must not score statements: any model
   trained after 1994 has read the reactions to these statements. Dose: tone of statement t
   minus tone of statement t-1. Outcome: TLT and SPY over trading days +2 .. +20. Placebos:
   tone changes re-assigned to shuffled meeting dates. Data: statement texts from the Fed's
   site, about 250 since 1994 (fetch per robots.txt; data-wide-3 to confirm the source). A
   Beige Book variant (about 340 releases since 1983) is a second, separately counted gate,
   with the same dictionary.
3. **`return-expectations`: survey optimism about stocks.** Dose: Livingston median expected
   six-month change of the stock index, from June and December 1952 on (Philadelphia Fed, free).
   Read it as known at the newspaper or release date. Outcome: US market excess return over the
   next 6 and 12 months (French). Predicted sign: negative (Greenwood-Shleifer). Gate:
   earlier-dose shifted placebos plus IAAFT surrogates, since the dose is persistent. Unseen
   data: Livingston before Greenwood-Shleifer's sample start and after its end
   `[memory: their sample covers 1963-2011 for several surveys]`. Kill-only: about 150
   half-years, few independent. wide-50 found two problems the card must answer: the story
   fails F2 (forecasters switch to the rule that paid lately, so the dose follows past returns;
   not waived), and the base level printed on the questionnaire is two to six weeks older than
   the answers, so the expected change holds the market's own move (a price-driven part); the
   index changed several times and the Philadelphia Fed does not support the 1952-1990 series.
   If AAII ever becomes reachable by an allowed route, a weekly replication.
4. **`money-growth-gate`: M2 growth on unused years and other countries.** Dose: 12-month
   growth of real M2 as known (P8 vintage H.6 M2.M vintages, cached; first-release values before
   vintages exist, disclosed), minus its own past 120-month mean. Outcome: French Mkt-RF of
   month m+2. Controls c12, c1, rv. Design as W96-W102, with gating years 1959-1993, which no
   money test here has used. Replication: the JST broad-money panel, 17 countries 1870-2020,
   annual, with a 1914 dummy as era-fix-1 requires. Predicted sign: positive (the liquidity
   story); state the opposite reading (money follows weak activity) on the card. Kill-only.
5. **`news-uncertainty-count`: an uncertainty dictionary on American Stories.** Look-ahead fix:
   **a count measure fixed on the card, no language model.** The dose is the share of articles
   containing (economic OR economy) AND (uncertain OR uncertainty). That is the core term set of
   Baker, Bloom and Davis, published 2016 and frozen now; its policy-term third leg is used as a
   pre-stated variant. Corpus: the cached American Stories 1925-1963. The counting pipeline of
   panic-words-1 is reused unchanged except for the word list. Outcome: French Mkt-RF over
   months m+2 .. m+13. Predicted sign: positive (a risk premium). Gate as W34's (earlier-only
   shifted calendars plus surrogates). Two honest limits, both stated on the card: W34's t
   +1.19 on the same corpus is already seen and leans the same way; and Manela-Moreira's
   1890-2009 sample includes these years, with different text and a fitted model. That is why
   this ranks fifth. A model-based alternative would need a classifier trained only on
   American Stories text before 1925 and scored once on 1925-1963. That avoids contamination
   but costs a training lane; the dictionary version comes first.

## Limits

- Classification is by the dose's source. Some gates sit in two classes (W90: curve and
  cross-asset; W86: options and positioning). Each is listed where its dose comes from.
- The independent-observation counts are orders of magnitude from the records' autocorrelations
  and event counts, not new measurements.
- Literature priors are from memory and the surveys in this repo. A lane that takes a sketch
  checks the paper first and writes what it found on its card.

## Counts

Unchanged: no mechanism gated or tested; one `note` row in `tries.md` (no Sharpe, not
selectable, does not move N). Project counts on `main` at merge time are quoted above.

## Lead's calls (Desktop lead 2026-12-07, after review of PR #408; owner theme 2026-12-08: test new kinds of input)

- **F1 (wide-11) is waived for information-class lanes taken from this map.** Each such card
  must instead (i) state the economic channel by which a public input could still predict
  (slow diffusion, limits to arbitrage, a time-varying risk premium) and (ii) keep the
  placebo / shifted-calendar gate and the family bar unchanged. Every waived test counts toward
  N like any other. F2 is not waived. The waiver is not retroactive: earlier F1 rejections stay
  as recorded.
- **"Text channel dead (W34)" is downgraded to "one weak test (W34)"** in the records' reading,
  by an appended dated note (`panic-words-1.md`), not by editing history.
- **Lanes queued in this order:** `policy-surprise-drift`, `money-growth-gate`, `fed-text-tone`
  (after data-wide-3 finds an allowed source for statement texts dated by release),
  `return-expectations`, `news-uncertainty-count`. This replaces the P x O order above for
  queueing only; the ranking table stays as scored.
- **Data for `policy-surprise-drift`:** H.15 RIFLGFCY02_N.B is a P8 series and P8 use is under review by
  lane p8-exit-1, so the primary source is the US Treasury daily par yield curve (2-year).
- Review correction (same review): the first draft said every untested class was untested
  because of F1 and that all five sketches fail F1; the records show F1 is only part of it
  (see "What the map says about the project's filters"), corrected above.
