# ideas-hunt-9: on the pooled-IR guard, only the span of years buys power, not the number of periods; four candidates reach 0.70 at IR 0.30 at the normal bar (three of them also at a null critical value of 3.40), all on the open UK monthly series from 1709 and all re-tests of dead mechanisms

Literature and arithmetic lane `ideas-hunt-9`, 2026-12-09 (UTC). Branch `ideas-hunt-9` from `main`
e5ebb488, merged with `main` 8ebbdd1f (#573). Reading of the repo's own records, web search (search
results only), and arithmetic. **No statistic on any outcome or dose, no return read, no card, no
gate, no data download, no new host touched** (every source named below as on disk was ruled and
cached by an earlier lane). In `ideas.md` this lane only appends sketch rows and a pointer line;
one `note` row is added to `tries.md`. Template: `ideas-hunt-4.md` to `-8.md`.

**Counts on `main`** (8ebbdd1f): `research/lib/ledgerconsistency1.py` prints **150 mechanisms,
30 tested by a strategy, 132 gates, ten kill-only passes**. Bar p < 0.10 / 150 = 0.000667,
one-sided z **3.209**.

## In plain words

- **The new guard** (CoS ruling 2026-12-09 from power-calib-1, PR #575): power is stated at a
  **pooled portfolio IR, per year (annualised)**: the annual Sharpe of a tradable position. On
  that scale the mean t
  of a design is about IR x sqrt(years), whatever the number of markets **and whatever the
  frequency**: a monthly Sharpe s_m over 12T months gives t = s_m x sqrt(12T) = (s_m x sqrt 12) x
  sqrt(T) = IR_year x sqrt(T). So **weekly, daily and event designs buy no power by having more
  periods**; they help only by keeping the null near N(0, 1) (many periods, so no small-sample
  correction). Overlapping outcomes add nothing either: they only make the null wider. Daily and
  event designs fail here **only because the anchor is an annual IR of 0.30**: a short-horizon
  effect with a much larger annual Sharpe would be seen in far fewer years, but the guard does
  not credit a larger effect than the anchor.
- **Consequence:** a design needs about **155 years** of history at z 3.209 (about **171** if
  the card's own simulated null critical value is 3.40; about 198 at 3.70, the order of the
  annual-panel values in #575). Daily designs on the open US daily file (1926-2025) top out at
  0.42; adding the pre-1926 daily US series in Goyal-Welch's variance column (1885-) gives 0.64.
  The open Goyal-Welch monthly file (1871-2025) sits **exactly on the line** (0.70 at z 3.209,
  0.63 at 3.40): every US design built on it alone fails as soon as the card's simulated null is
  a little wider than normal. JST (annual, 1871-2020) fails (0.68 before the small-sample
  correction, about 0.57 after).
- **Only one open series in the cache clears 155 years with margin:** the Bank of England's "A
  millennium of macroeconomic data" v3.1 monthly sheets (not OGL: free to download, the Bank's website terms allow personal or internal
  non-commercial use, no series republished; ruled open
  and cached by data-wide-2 / jst-autocorr-2 / insure-1709-1): a UK share index 1709-2017
  (end month; three shares to 1824, 681 companies cap-weighted 1825-1866, then spliced), the
  consol yield 1753-2015 (corrected for Goschen's conversion), the discount rate on prime
  short-term paper 1718-2005, corporate bond yields from 1854, the dollar-sterling rate from
  1791 and producer prices from 1790. US 1815-1925 monthly stocks exist only in **P1**
  (private), so a US leg spliced to the open post-1926 files would rest on P1.
- **What passes the line is a re-test, not a new mechanism.** A signed claim that reaches back
  155 years and has an open as-known dose is, by construction, a known anomaly. The four
  candidates are re-tests of dead mechanisms (`xtsmom`, `fed-hiking`, `credit-spread`,
  `ts-carry`). The re-test guard is power >= 0.70 **and** >= twice the earlier best; their
  earlier tests were short (32-64 years: 0.07-0.21 at pooled IR 0.30), so twice the best is at
  most 0.42 and **the 0.70 floor binds** for every candidate. How much of each span is unseen
  is not settled: rank 1's pre-1980 years are unseen by its paper but possibly not by a
  multi-asset momentum study (unverified, below), rank 2's 1876-1913 are seen (Stuart 2022),
  rank 4's status is unknown.
- **Rank 1, `xtsmom-uk-long`** (cross-asset time-series momentum, Pitkajarvi, Suominen and
  Vaittinen, JFE 2020: past bond returns predict equity returns with a positive sign, past
  equity returns predict bond returns with a negative sign; 20 markets, about 1980-2016). UK
  shares and consols 1755-2016: **262 years, power 0.95** (0.93 at a null critical value of
  3.40); on 1755-1979, years outside that paper's sample, 0.90, **UNVERIFIED** as unseen: Geczy
  and Samonov's 215-year multi-asset momentum study (1800-2014) may report bond momentum leading
  country equity returns; if it does, the unseen span shrinks to 1755-1799 (45 years, about
  0.12). Earlier best (the strategy test of survey-3, 32-64 years) 0.07-0.21; the guard needs
  max(0.70, 2 x 0.21) = **0.70**: passes. Own-asset trend outcomes on these same BoE series
  were already read (no gate): insure-1709-1 (UK shares 1709-1866 and consols 1754-1866,
  `tsmom12`) and insure-bonds-1 (consols 1867-1926). **Lead's ruling (review of #579): F1's
  risk-appetite reading is accepted for rank 1.**
- **Rank 2, `short-rate-uk-long`** (the relative short rate as a predictor of equity returns,
  sign negative: Campbell 1987, Hodrick 1992 [memory]; the short rate is the most robust
  predictor internationally, Ang and Bekaert, RFS 2007 [memory]; monetary-stance form: Jensen,
  Mercer and Johnson, JFE 1996, and Conover, Jensen and Johnson 1999, 1956-1995, abroad too
  [search snippet]). Dose: the prime-paper discount rate minus its own trailing 12-month mean.
  1781-2005: **225 years, 0.90** (0.86). **Not unseen as first written:** Stuart (2022),
  "Stock return predictability before the First World War" (IRENE working paper 22-02 [cited by
  the lead's review; not opened by this lane]) uses the same BoE prime short rate on UK monthly
  returns 1876-1913 and finds a negative, significant slope. The unseen part is at most
  1781-1875 plus 1914-1951, **133 years: 0.60** (0.52 at c 3.40), under the line. **Lead's
  ruling: counted under `fed-hiking`** (earlier best 0.21, deep-1's 1962-2025; the 0.70 floor
  binds; the full span passes at 0.90).
- **Rank 3, `credit-spread-uk-long`** (the default spread as a premium state: Keim and
  Stambaugh 1986, Fama and French 1989 [memory]: a wider spread, higher later equity
  returns). Corporate yield minus consol yield, 1855-2015: **161 years, 0.72** (0.725), but only
  **0.66** at a null critical value of 3.40. It passes the 0.70 floor at z 3.209 and **fails it
  at c 3.40**: it passes only if the card's simulated null is near normal.
- **Rank 4, `consol-slope-long`** (the term spread predicts excess bond returns, Fama and Bliss
  1987, Campbell and Shiller 1991 [memory]; `ts-carry`'s mechanism; W79's Japan leg passed,
  its US 1952-1990 leg missed). Consol yield minus discount rate on the consol's own excess
  return, 1825-2005: **181 years, 0.80** (0.74). Power is fine; **F2 fails as written** (the
  dose contains the outcome's own yield), and only the lead's `ts-carry` precedent (W76, W78,
  W79 ran with such doses) keeps it on the list.
- **Realism.** tally-11-open put the equity IR95 at about 0.25. At IR 0.15 no candidate reaches
  0.25 power (rank 1: 0.22). A 0.70 guard at IR 0.30 is a statement about paper-sized effects.

## Method

- **Novelty check.** Keyword search over `research/`, `research/cards/` and `docs/` (gate rows of
  `gate-null.md`, every row of `ideas.md`, hunts 4-8, triages 1-3, the long-history lanes
  `insure-1709-1`, `insure-bonds-1`, `p1-bonds-1`, `p1-stocks-1`, `fx-peg-1`, `xs-century-1`,
  `bsv-bar-1`, `aqr-century-bar-1`, `jst-autocorr-2`, `data-long-1` to `-4`, `longpanel-data-1`)
  for: Halloween, Sell in May, turn of the month, January, presidential, partisan, Santa-Clara,
  Valkanov, Pastor, Schwert, CAPE, dividend yield, Goyal, trend, momentum, Baltussen, millennium,
  consol, Bank Rate, discount rate, Gibson, Moreira, weekday, holiday, 1815, seasonal, reversal,
  Pitkajarvi, Suominen, cross-asset, credit spread, default spread, Keim, fed-hiking, Jensen,
  Fama-Schwert, inflation illusion, Modigliani, Boudoukh, sunspot, geomagnetic. Matching by
  **channel**, as the lead counts. Hunts 4-8 searched mostly annual or modern country panels;
  none of their candidates is repeated here.
- **Power on the pooled yardstick** (CoS ruling R1, #575): P = Phi(s x sqrt(T_years) - c), s the
  pooled portfolio IR per year (annualised Sharpe of the position), T_years the span of independent outcome years (months / 12 for
  non-overlapping monthly outcomes; an h-month overlapping outcome sampled monthly has the same
  T_years and a wider null), c the null critical value at the bar. Shown at c = z 3.209 (the
  normal bar) and c = 3.40 (a conservative stand-in for a simulated null with fat monthly tails;
  #575 found 3.29-3.77 on 109 annual periods and about normal on long monthly designs). The card
  replaces c by its own simulated null (`powercalib1.design_power(..., null_draws=20000)` once
  #575's helper is on `main`). Script: lane scratch `ideas-hunt-9-power.py`, standard library
  only, not committed (pure arithmetic; every input is in the table).
- **Re-test guard** (DECISIONS 2026-12-09): power at IR 0.30 of at least 0.70 **and** at least
  twice the best earlier gate, both on the pooled yardstick, so the requirement is
  max(0.70, 2 x best). Earlier tests are read analytically on the same formula from their span
  (strategy tests 1994-2025, 32 years; with the S&P 500 index 1962-1993 out-of-universe set,
  1962-2025, 64 years, 0.21). Twice the best is at most 0.42 here, so the 0.70 floor binds for
  every candidate.
- **Sources.** Every data source named here was ruled open by an earlier lane (BoE millennium:
  open in our sense, not OGL, data-hunt-check-1 / insure-1709-1; Goyal-Welch, Ken French, JST: open by the CoS
  rulings) or is a private id (P1, P15). No new host: nothing needs a robots or terms read
  before step 1. `[memory]` = not re-read; `[search snippet]` = read only in a search result's
  summary. A card checks both against the paper first.

Power at the bar on the pooled yardstick (span in years):

| Design and span | Years | IR 0.15 | IR 0.30 (z 3.209) | IR 0.30 (c 3.40) | IR 0.50 |
|---|---:|---:|---:|---:|---:|
| UK shares and consols 1755-2016 (rank 1) | 262 | 0.22 | **0.95** | 0.93 | 1.00 |
| same, 1755-1979 (outside the paper's sample; unseen status UNVERIFIED) | 225 | 0.17 | 0.90 | 0.86 | 1.00 |
| same, from 1826 (three-share index dropped) | 191 | 0.13 | 0.83 | 0.77 | 1.00 |
| same, 1755-1799 (if the multi-asset momentum study covers 1800-) | 45 | 0.01 | 0.12 | 0.08 | 0.52 |
| UK discount rate and shares 1781-2005 (rank 2) | 225 | 0.17 | **0.90** | 0.86 | 1.00 |
| same, unseen part 1781-1875 plus 1914-1951 | 133 | 0.07 | 0.60 | 0.52 | 1.00 |
| UK Bank Rate direction 1845-2016 (rank 2, variant) | 172 | 0.11 | 0.77 | 0.70 | 1.00 |
| UK credit spread 1855-2015 (rank 3) | 161 | 0.10 | **0.72** | 0.66 | 1.00 |
| UK consol slope 1825-2005 (rank 4) | 181 | 0.12 | **0.80** | 0.74 | 1.00 |
| Goyal-Welch monthly alone 1872-2025 | 154 | 0.09 | 0.70 | 0.63 | 1.00 |
| JST annual 1871-2020 (before the annual correction) | 150 | 0.09 | 0.68 | 0.61 | 1.00 |
| US daily 1885-2025 (variance column plus the open daily file) | 141 | 0.08 | 0.64 | 0.56 | 1.00 |
| US daily, open file 1926-2025 | 100 | 0.04 | 0.42 | 0.34 | 0.96 |
| an earlier strategy test, 1994-2025 | 32 | 0.01 | 0.07 | 0.04 | 0.35 |
| earlier strategy test with its S&P 500 index set, 1962-2025 | 64 | 0.02 | 0.21 | 0.16 | 0.79 |

Years needed for 0.70 at IR 0.30: 154.8 (c 3.209), 171.1 (c 3.40), 198.3 (c 3.70).

## The ranked candidates

| Rank | Candidate | Claim, sign, and why it is (not) one of the 150 | Data and footing | Dose timing (as known) | Years; independent periods | Power IR 0.15 / 0.30 / 0.50 (0.30 at c 3.40) | F1 / F2 | Counting call and re-test guard | Main risks |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | `xtsmom-uk-long` | **Cross-asset time-series momentum**: past 12-month bond return predicts the next month's equity return, **b > 0**; past 12-month equity return predicts the next month's bond return, **b < 0** (Pitkajarvi, Suominen and Vaittinen, "Cross-asset signals and time series momentum", JFE 136(1), 2020, 63-85: 20 developed markets, return series from about 1980 to 2016; read as slow-moving capital [search snippet]). **Nearest: `xtsmom`** (dead: strategy-tested in survey-3 on SPY and the 10-year bond, 1994-2025, plus the S&P 500 index set, 1962-2025 in all (64 years, 0.21); no gate). Own-asset `tsmom12` outcomes on these BoE series were read by insure-1709-1 (shares 1709-1866, consols 1754-1866) and insure-bonds-1 (consols 1867-1926), no gates. Possible prior: Geczy and Samonov, 215 years of multi-asset momentum (1800-2014), may report bond momentum leading country equities (UNVERIFIED) | BoE millennium monthly sheets (not OGL: free to download, the Bank's website terms allow personal or internal non-commercial use, no series republished; on disk): share index M13 (end month), consol yield M10 (end month to 1823, timing of 1823-1888 sources not stated), short rate M9. Consol total return from the yield (price = coupon / yield for a perpetuity, coupon accrual, Goschen conversion handled as the sheet's correction). Excess over the prime-paper discount rate | Both legs use returns known at the end of month m; outcome month m+2 (one-month skip, because the share index is stale-suspect: lag-1 autocorrelation +0.25 / +0.50 / +0.23 in its three source periods, insure-1709-1) | **1755-2016, 262 years** (3,144 months; two legs on one calendar, pooled as one position); 1826-2016 if the three-share index before 1825 is dropped: 191 years | 0.22 / **0.95** / 1.00 (0.93); 1755-1979 (unseen status UNVERIFIED): 0.90 (0.86); from 1826: 0.83 (0.77); 1755-1799 alone: 0.12 | F1: slow-moving capital is an inefficiency; the risk-appetite reading (gains in the safe asset lower the price of risk) is a premium (b), **accepted by the lead (review of #579)**. F2: **passes with controls** (the dose is the other asset's return; control the outcome asset's own past 1- and 12-month return) | Under **`xtsmom`**: earlier best 0.07-0.21, guard needs max(0.70, 0.42) = 0.70: **passes** (0.95; 0.93 at c 3.40). If counted under the `tsmom12` twin's family instead, the twin was never gated on UK data, but its own-asset outcomes on these series were read (insure-1709-1, insure-bonds-1) | Stale equity index pre-1825 (lead-lag artefact on the bond-to-equity leg: the one-month skip and the 1826 start are the card's defences); price-only share index (no dividends: about a constant, small for a timing slope); consol coupon conversions; bonds and shares co-move in war falls, so a few war episodes may dominate (show a drop-wars cell) |
| 2 | `short-rate-uk-long` | **The relative short rate predicts equity returns, b < 0** (Campbell 1987; Hodrick 1992 [memory]; Ang and Bekaert, "Stock return predictability: is it there?", RFS 2007: the short rate is the robust predictor in the US, UK and Germany [memory]). Monetary-stance form: returns are higher in expansive than in restrictive periods (Jensen, Mercer and Johnson 1996; Conover, Jensen and Johnson 1999, non-US markets too [search snippet]). **Nearest: `fed-hiking`** (dead; W126 `policy-rate-xc` under it) | BoE millennium: discount rate on prime short-term paper M9 (1718-2005; East India bonds quarterly to 1797, Heim and Mirowski 1780-1825, Overend Gurney / Economist 3-month bills from 1824); share index M13. Bank Rate's own history (same publisher) for the variant, if the cached workbook carries it monthly (step 1 checks) | Rate at the end of month m minus its mean over m-11..m; outcome month m+2 (skip as rank 1). Market rates were quoted daily, so the dose was public at m | **1781-2005, 225 years** (main); Bank Rate direction 1845-2016, 172 years (variant; Bank Rate was pinned by the usury laws before about 1833 and moved freely only after 1844) | 0.17 / **0.90** / 1.00 (0.86); unseen part at most 1781-1875 plus 1914-1951 (133 years): 0.60 (0.52), since Stuart (2022) used 1876-1913 (an earlier draft said 0.80 and 0.76 for 171 pre-1952 years: superseded); Bank Rate variant 0.77 (0.70) | F1 (b): a state variable of the premium, as W126's card read `fed-hiking`. F2: passes with controls (bill rates follow gold flows and trade credit, not share prices directly; control own past 1- and 12-month return) | **Lead's ruling: under `fed-hiking`**. Earlier best 0.21 (deep-1's 1962-2025; W126 about 0.06 on this yardstick); guard needs max(0.70, 0.42) = 0.70: the full span **passes** at 0.90 (0.86) | Splice breaks in the short rate (East India to Heim-Mirowski to bill rates): a level jump at a splice shows up as a dose spike; the relative-rate dose (minus its own 12-month mean) needs a splice-month dummy fixed on the card. Wars and suspensions of convertibility (1797-1821, 1914-1925) are regime changes: show a cell without them. The usury ceiling of 5% (lifted for short bills in 1833) censors the market discount rate from above in about 1781-1833: the dose cannot rise past the cap. Only about 133 of the 225 years are unseen (Stuart 2022) |
| 3 | `credit-spread-uk-long` | **The default spread as a premium state, b > 0**: a wider corporate-government spread, higher later equity excess returns (Keim and Stambaugh, JFE 1986; Fama and French, JFE 1989 [memory]). **Nearest: `credit-spread`** (dead, strategy-tested: Baa spread above its yearly low, 1994-2025) | BoE millennium: corporate bond yields from 1854, consol yield M10, share index M13 (all on disk). What the corporate yield series holds (railway debentures? an index?) must be read in the sheet's notes first | Spread at the end of month m; outcome month m+2 | **1855-2015, 161 years** | 0.10 / **0.72** / 1.00 (**0.66**) | F1 (b): a premium state. F2: passes with controls (spreads widen after equity falls; control own past 1- and 12-month return) | Under **`credit-spread`**: earlier best 0.07-0.21, guard needs max(0.70, 0.42) = 0.70: **passes at z 3.209 (0.72), fails at c 3.40 (0.66)**; it passes only if the card's simulated null keeps c near 3.2 | **Marginal on power**: fails at c 3.40. The spread is persistent (a near-unit-root dose with a correlated outcome shock biases the slope toward the predicted sign: Stambaugh bias; the card needs the bias-corrected slope or the earlier-dose placebo family). Corporate-yield series composition |
| 4 | `consol-slope-long` | **The term spread predicts excess returns on the long bond, b > 0** (Fama and Bliss, AER 1987; Campbell and Shiller, RES 1991 [memory]). **Nearest: `ts-carry`** (dead; W76, W78, W79, R76 under it; W79's Japan 1986-2024 leg passed at t +3.16, its US 1952-1990 leg missed at +1.70) | BoE millennium: consol yield M10, discount rate M9 (both on disk); consol excess return built as in rank 1 | Slope at the end of month m; outcome month m+1 (bond prices are not stale: consol lag-1 autocorrelation +0.03, insure-1709-1) | **1825-2005, 181 years** (bill-rate era); 1755-2005, 251 years with the older short-rate splices | 0.12 / **0.80** / 1.00 (0.74); from 1755: 0.94 | F1 (b): term premium. **F2 fails as written**: the dose contains the outcome bond's own yield (wide-11's `mortgage-convexity` precedent). Kept only because the lead ran W76, W78 and W79 with own-yield carry doses under `ts-carry` | Under **`ts-carry`**: earlier best about 0.09 (W79's 39-year legs), guard needs max(0.70, 0.18) = 0.70: passes (0.80; 0.74 at c 3.40). F2 consistency: rank 4 is kept only on the lead's `ts-carry` precedent for own-yield carry doses; volatility-managed exposure (rejected below) also fails F2, but it is rejected for its other reasons too (seen, daily data only from 1885, the project's own-vol twins) | F2; a perpetuity callable after the 1880s conversions (the consol is not a fixed-duration bond); the yield's splice sources in 1823-1888 have no stated timing. A search found no long UK test of this regression, but that is not proof it is unseen |

**Ranking.** Rank 1 has the most power, an open source already on disk, and the clearest
re-test (a dead strategy idea never gated, never tried before 1962); its unseen span is
unverified (Geczy and Samonov). Rank 2 has nearly the same power and data, now counted under
`fed-hiking` by the lead, but only about 133 of its years are unseen (0.60) and its short-rate
splices and the usury cap need care. Rank 3 passes at z 3.209 and fails at c 3.40. Rank 4 has
power but fails F2 as written.

**What a step-1 lane for rank 1 must settle first** (no outcome number): (1) the counting call
(`xtsmom` re-test, +1 gate in N; F1's risk-appetite reading already accepted by the lead) and a
read of Geczy and Samonov for bond-to-equity results, which sets the unseen span; (2) read the paper's exact dose (12-month return or sign, excess or total, the skip)
and fix it; (3) read the workbook's notes for the consol yield's timing in 1823-1888 and the
share index's splice months, dose-side only; (4) simulate power with the card's own dose and a
fat-tailed, slow-noise setting (#575's helper), state it at pooled IR 0.15 and 0.30 against the
design's own simulated null, and set it beside the guard's 0.70, before any outcome.

## Rejected, with the reason

| Idea | Reason |
|---|---|
| Halloween / Sell in May on UK 1709-2016 or US 1815-2025 (`halloween`, dead) | Power 0.98, guard passes, but **every year is seen**: Zhang and Jacobsen used UK monthly data 1693-2009 and all available history of about 108 markets [search snippet]. A re-test on the authors' own history is a replication on another copy of the data, not a test. F1 also fails (calendar, no dose: wide-11) |
| Partisan (Democratic-president) premium on US 1857-2025 (W121's mechanism) | Power 0.76 (0.69 at c 3.40), on P1 plus open post-1926 files. But a recent working paper ("Two centuries of presidential puzzles", SSRN 2025-26 [search snippet]) reports that the premium **reverses before 1927**, and 1927-2015 is the claim's own sample (Santa-Clara and Valkanov 2003; Pastor and Veronesi 2020): nothing unseen is left, and the long record already carries both signs |
| January barometer, presidential election cycle, dividend yield on US or UK long histories | Seen on the same long histories by their own papers (Cooper, McConnell and Ovtchinnikov 2006: 1857-2003; Huang 1985: from 1832; Golez and Koudijs 2018: 1629-2015 [memory]); dividend yield is also near a unit root with a persistent outcome shock |
| Sunspot cycle on UK 1750-2016 (W35's re-test) | Guard fails: W35 already had 1871-2023 (152 years, 0.69 on this yardstick); twice that is 1.38 |
| Geomagnetic storms (W16) on monthly UK or US long histories | The claim is daily (returns in the days after storms); a monthly form is another claim. The daily form has no open daily stock series long enough (0.42-0.64) |
| Volatility-managed exposure (Moreira and Muir 2017) or the risk-return trade-off on monthly long histories | F2 fails (the dose is the asset's own past returns); the monthly form needs daily data within each month, which exists openly only from 1885 (0.64); seen at long horizons (Lundblad 2007, 1836-2003 [memory]); the own-vol and inverse-vol books are already the project's twins |
| Expected inflation lowers stock returns (Fama and Schwert 1977) on UK producer prices 1790-2016 | Power 0.90, but hunt-5 rejected inflation illusion on F1 (mispricing) and put the inflation level as a risk under W24 / W60; the pre-1846 price index is a retrospective reconstruction, not as-known; long-horizon UK evidence is seen and of the opposite sign (Boudoukh and Richardson 1993 [memory]) |
| Turn of the month, pre-holiday, weekday, lunar, FOMC and other daily or event designs | Under the pooled yardstick an event design's t is still IR x sqrt(years); the open daily US file gives 100 years (0.42), 141 with the pre-1926 variance column (0.64), and no open daily UK series exists. Many independent events do not help |
| Cross-sectional stock factors (momentum, short-term reversal, dividend-month premium) on P1 1815-1925 spliced to the open post-1926 factor files | Momentum is seen on 1801-1926 (Geczy and Samonov 2016 [memory]) and is a counted style; short-term reversal on monthly newspaper quotes is biased toward the claim by bid-ask bounce and stale prices; the dividend-month premium has no open post-1926 portfolio, so only P1's 111 years (0.48) |
| Any US design on the Goyal-Welch monthly file alone (1871-2025) | Exactly on the line (0.70 at z 3.209, 0.63 at 3.40); its pre-1926 index is a monthly average (smoothed returns). Usable only as a second leg beside a UK design |
| JST annual country panels, any dose | 150 annual periods: 0.68 before and about 0.57 after the annual small-sample correction (#575) |
| Local English temperature (Central England series) as W29's re-test | W29's channel is a priced risk of long-run global warming; a local temperature anomaly in the 18th and 19th centuries is not that risk, so the re-test would test another claim (and the mood reading fails F1, wide-17) |

## Review corrections and the lead's rulings (2026-12-10, review of #579 at 4cc787f2)

Text only; no number was computed from data. (1) The guard is power >= 0.70 and >= twice the
earlier best, so ranks 1-3 need 0.70, not "at most 0.42"; rank 3 (0.725) passes at z 3.209 and
fails at c 3.40. (2) Rank 2's 1876-1913 years are seen (Stuart 2022, the same BoE short rate,
negative and significant); unseen at most 133 years, 0.60 (0.52); the earlier 0.80 / 0.76
figures for its pre-1952 part are superseded. (3) Rank 1 from 1826 at c 3.40 is 0.77, not 0.79;
the `xtsmom` earlier test spans 1962-2025 (64 years, 0.21), not the S&P index from 1980.
(4) Rank 1's novelty: own-asset trend outcomes on these BoE series were read by insure-1709-1
and insure-bonds-1 (no gates); "never saw" for 1755-1979 is UNVERIFIED pending Geczy and
Samonov. (5) Lead's rulings: rank 2 counts under `fed-hiking` (earlier best 0.21, deep-1
1962-2025; floor binds; full span 0.90 passes); F1's risk-appetite reading is accepted for
rank 1.

## Limits

- No dose or outcome was read: every span is the source's documented coverage, not counted
  rows; missing months (the share index has 3,695 values over 1709-2017) shorten the spans.
- The formula assumes non-persistent outcome noise; #575's `slow40` / `heavy` cells cut power
  at IR 0.15, not at 0.30, on the shapes it ran. Fat monthly tails and stale prices in the early
  share index widen the null; c 3.40 is a stand-in, not a measured value.
- Paper details marked [search snippet] or [memory] are unchecked; the card reads the paper
  first.
- Counting calls are the lead's; the nearest mechanism given here is this lane's reading.

## Sources (search results used)

- Pitkajarvi, Suominen and Vaittinen (JFE 2020): research.vu.nl publication page and summaries
  found by search (sample about 1980-2016, 20 markets).
- Zhang and Jacobsen, the Halloween indicator "everywhere and all the time" and the three
  centuries of UK data (1693-2009), summaries found by search.
- "Two centuries of presidential puzzles" (SSRN abstract 6683718), found by search.
- Conover, Jensen and Johnson (FAJ 1999) "Monetary conditions and international investing",
  abstract pages found by search.
