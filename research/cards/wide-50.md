# wide-50 card: one of wide-49's two carried candidates gated (W81 `capacity-drop`: traffic flow's capacity drop as a kink in the utilisation premium, real-time manufacturing capacity utilisation on the US market); ten mechanisms from unused fields scored (part B, below)

Lane `wide-50` (WIDER, cloud lead 2026-12-07), part A written 2026-12-07 07:50-08:01 UTC
(pushed b58d9513 at 08:00:48 UTC; its first time stamp, "08:00-08:15", was a slip), part B added
and pushed before the gate's dry run, **before any return or dose-outcome number was read or
computed**. What had been read by then:

- robots.txt of `www.philadelphiafed.org` (only `/api/`, the error pages and search are
  disallowed) and, by wide-49 the same day, of P8's host and P8's host;
- the Philadelphia Fed's Livingston pages and its documentation of the discontinued stock-price
  forecasts (a text with the index level Livingston printed on each questionnaire 1952-1990; no
  forecast file was downloaded and nothing was computed from it);
- the documentation of the Philadelphia Fed's real-time capacity-utilisation files;
- **dose-only facts** (no price, no return): P8 `G.17 CAPUTL.B50001.S` as fetched today, counted for how often
  wide-49's hinge is active (below); coverage of P8 `G.17 CAPUTL.B00004.S`, G.17 manufacturing capacity utilisation, older SIC basis (P8 copy), of P8 vintage `G.17 CAPUTL.B50001.S`
  vintages and of the real-time workbook `cumMvMd.xlsx` (column labels, first and last observed
  month per vintage, missing-cell counts; no value printed).

Gate id **W81** (W80 was wide-49's, the highest on `main`; W42, W52, W67 stay unused). Inputs
are fetched in the cloud container on 2026-12-07 (allowed list of 20 data hosts, own cache).

## Part A: which of the two carried candidates

wide-49 left two candidates ungated: M6 `capacity-drop` (scored 5, W36's mechanism, low prior)
and M8 `forecaster-switching` (scored 4, new, F1 contested, about 146 surveys). The lanes'
convention (wide-10, wide-11): a candidate that fails F1 or F2 is not picked whatever its
score; among the rest the higher score is picked.

**M8, the F1 question settled: it fails, so it is filtered, not gated.**

- The dose is a published survey (the Livingston Survey's median expected change of a stock
  index; printed in a newspaper column each June and December, since 1990 released by the
  Philadelphia Fed). The claim is contrarian: after forecasters have turned optimistic, prices
  have overshot and returns are lower. That is a **mispricing read off a published number, not a
  flow and not a compensation for risk**, the same structure as wide-20's P10
  `consumer-sentiment`, which the lane filtered on F1 for that reason. F1 (a) does not apply (no
  flow); F1 (b) does not apply to the evolutionary story (nobody is paid for holding a risk).
- **F2 fails as a story too**: the mechanism is that forecasters switch to the rule that paid
  lately, so the share of extrapolators follows past returns. wide-11's F2 fails "if the story
  is that the dose follows prices". (P10 failed F2 in the same way.)
- The only reading that passes F1 is wide-49's "low-premium state" (optimism marks a low
  required return). That reading drops the evolutionary mechanism and is the appetite / fear
  premium of W45 `arms-fear` (kill-only pass, killed by R45), W34 `panic-words` and W46
  `ipo-heat` in other words: not new, "not killed" 0. Scored that way: cause 0, dose 2,
  post-sample 1, power 0 (about 146 half-yearly surveys, 73 years), unseen 1, not killed 0, F2
  cost -1 = **3**.
- Data facts that add to it: the stock question changed index several times (365, 420, 425
  industrials, then the S&P 500 from 1990), the base level printed on the questionnaire is two
  to six weeks older than the answers, so the expected change from the base holds the market's
  own move over those weeks (a price-driven part no control removes cleanly), one base value is
  missing (June 1969), and the Philadelphia Fed states that it does not support the 1952-1990
  series.

**M6 can be carded, but not with the threshold wide-49 wrote.** F1 passes as a premium (b), F2
passes with controls, the data are reachable. Dose-only check of wide-49's wording ("a hinge of
total capacity utilisation above its own past 90th percentile", P8 `G.17 CAPUTL.B50001.S`, 1967 on):

| Reading of "own past" | Rows | Months with the hinge active | Separate spells |
|---|---:|---:|---:|
| expanding from 1967 (wide-49's words) | 658 | 10 | 1 (1973) |
| past 120 months | 598 | 30 | 5 |
| past 240 months | 478 | 6 | 2 |
| 60-month-detrended level, expanding 90th percentile | 598 | 27 | 3 |

Utilisation trends down, so its own past 90th percentile is almost never passed again: that
hinge is a test on one to five spells, the reason wide-49 parked M7 ("about five cycles"). **The
threshold is therefore moved, before any outcome, from the 90th percentile to the series' own
ten-year norm**, on two arguments made without prices: in the fundamental diagram of traffic
flow the critical density sits in the middle of the range (half the jam density in
Greenshields' model `[memory]`), not at its edge; and the utilisation rate above which
bottlenecks and price pressure were found to begin (the "non-accelerating-inflation rate of
capacity utilisation", McElhattan 1978, Garner 1994 `[memory]`) was about the long-run average
of the series. The claim becomes a **kink at the norm**: the premium falls with utilisation, and
falls faster above the norm than below it. wide-49's 90th-percentile hinge is kept as a shown
cell.

Two more changes against wide-49's sketch, both for the sample: the series is **manufacturing**
capacity utilisation (monthly from 1948; total industry starts 1967), and the dose is **as
known** from the Philadelphia Fed's real-time data set (monthly vintages from August 1979; P8 vintage
has `G.17 CAPUTL.B50001.S` vintages from 1996 only). Score with these facts: cause 1, dose 2, post-sample 1
(Cooper and Priestley 2009 `[memory]`, sample to 2005: rows 2009-2024 shown), power 1 (543
monthly rows; about seven spells above the norm expected), unseen 1, not killed 0 (the output-gap
premium in other words: W36 passed kill-only and was killed by R36; W59 dead), F2 cost -1 =
**5**. **Picked: M6. Prior that it passes: 3%.**

## W81 `capacity-drop`: where the mechanism comes from

Traffic flow: on a road, flow rises with density up to a critical density; beyond it more cars
lower the flow, and the road drops into a jam from which it recovers slowly (the capacity drop).
Translated: density is the utilisation of industrial capacity. Up to the norm, more demand is
more output; above it, bottlenecks bind, extra demand turns into costs and delays, and the
expansion is at risk of the jam (the downturn). The premium reading (F1 (b)): the required
return is low in good times (W36's and Cooper and Priestley's output-gap premium); the capacity
drop adds that it is **lower still, more than in proportion, once utilisation is above its
norm**, because that is when investors are most willing to hold risk while the risk of the
jam is highest.

**Hypothesis:** in a regression of the market's excess return over the next twelve months on
the utilisation gap and on its positive part, the positive part has a **negative** coefficient:
**predicted b_H < 0** (a concave kink). The linear gap stays in the regression: it is W36's
mechanism and the cycle control at once, so the gate statistic is what the kink adds to it.

F2 passes with controls: utilisation is a quantity, but it follows the cycle, which prices
lead; the gate cell holds past returns (c12, c1), the market's realised variance and the linear
gap itself.

**Earlier work searched** (`ideas.md`, `gate-null.md`, `SUMMARY.md`, `tries.md`, records and
cards; terms: capacity utilisation / utilization, G.17 CAPUTL.B50001.S, G.17 CAPUTL.B00004.S, output gap, hinge, kink,
threshold, traffic, NAIRCU, Kingman, Cooper, Priestley): no gate, screen or strategy on capacity
utilisation or on a kink of any cycle measure. Nearest: W36 `grid-load-premium` (growth of
industrial electricity sales, kill-only pass, killed by R36), W59 `income-growth`, W38
`consumption-cycle`, W77 `employment-turnover` (all dead), wide-49's M6 (scored, not gated).

**A precedent wide-49 did not cite: wide-22's Q1 `kingman-bottleneck`** (queueing: delays grow
like u / (1 - u) as utilisation nears 1) is the same nonlinearity near the ceiling in other
words. wide-22 scored no number on it, filtered it as a duplicate of W36's channel and wrote
that "the output-gap premium class is parked with W36" and that a test across countries is the
only way past about ten independent swings. So **W81 is a test inside a dead class**, and it is
run for three reasons only: the carried follow-up asks for one of the two candidates and M8
fails the filters; the shape claim (a kink) was never put to a number, W36 tested a linear
relation at one month; and real-time utilisation was never used here. A fail closes the
nonlinear form on US data; a pass would be a lead whose replication has to be across countries
(R81 below), as wide-22 asked. **Mechanism count: under W36's mechanism** (the output-gap
premium; the kink is a shape of it, not a new cause): 128 mechanisms stay 128, bar 0.10 / 128 =
**0.00078**; 79 gates become 80.

## Data

- **Dose**: Philadelphia Fed, Real-Time Data Set for Macroeconomists, capacity utilisation in
  manufacturing, `cumMvMd.xlsx` (568 monthly vintages 1979-08 .. 2026-11, labelled by month; the
  vintage of month v holds the observations published in month v, normally up to v-1; history
  from 1967-01 in the vintages 1979-08 .. 1985-06, from 1969-01 in 1997-02 .. 1998-10, from
  1948-01 in the others). Fetched into `wide-50/phil/2026-12-07/` (1.5 MB; nothing raw in git).
- **Outcome**: Ken French's monthly and daily Mkt-RF, `french/2026-12-07/` (fetched by wide-49's
  fetcher today, the same files W80 ran on). Last return month 2025-10 (`wide28.LAST`, train
  only).
- Shown cells only: P8 `G.17 CAPUTL.B00004.S` and `G.17 CAPUTL.B50001.S` as fetched 2026-12-07 (`wide-50/<P8>/2026-12-07/`).
- **Reproduction before the gate** (the cloud brief's data rule): W80's published result file
  (`results/output-variability.md`) is rebuilt from the cache with wide-49's code; the
  difference is reported (it reads published statistics only).

## Rule (frozen)

- Row month m. **Vintage of m**: the vintage labelled m+1 (published about the middle of month
  m+1). L = its last observed month, at most m; the row is used if L >= m - 2 (the dose is then
  as stale as the market's was; counted in the dry run).
- **Norm** N(m) = mean of utilisation over the 120 months L-120 .. L-1, **inside the same
  vintage** (all 120 present). **Gap** G(m) = U(L) - N(m), in percentage points.
  **Hinge H(m) = max(G(m), 0).**
- **Months before 1979-07** (no vintage yet; needed only by the shifted placebo doses and by
  shown cell 8): G and H from the vintage of 1985-07, the first one with the history from 1948,
  cut at month m (L = m). The gate rows never use it.
- **Entry** at the end of m+1. **Outcome** y(m) = sum of Mkt-RF over m+2 .. m+13
  (`wide28.build`, h = 12).
- **Regression**: y on H(m), G(m), c12, c1, rv (`wide28.build`) and a constant. **Newey-West t,
  12 lags.** The gate statistic is b_H and its t.
- **Gate rows** m = **1979-07 .. 2024-09** (every dose from the vintage of its own month; the
  last row whose outcome ends by 2025-10): 543 rows if none is dropped.
- **Dose series** for the placebos: H and G on 1970-12 .. 2024-09 (the gate rows plus the 103
  months the shifts reach back).
- b in % over twelve months per percentage point of utilisation above the norm. **Predicted
  b_H < 0**; ranks on -t, most negative = 1.

## Placebo nulls

- **Shifted earlier-dose calendars** (gating): H(m - k), k = 25, 27, ..., 103 (40), every
  control (G(m) included) kept at m, as in W80. **Clean**: the shifted dose's own alignment
  (outcome m-k+2 .. m-k+13) ends by m - 12 for every k >= 25, and H(m - k) reads observations up
  to m - k only (a unit test checks both for every k).
- **IAAFT / phase surrogates** of H on its dose series (`gatenull2.surrogate_doses`, 40, seed
  **5081**): family IAAFT if abs(end - start) / SD > 1, else phase; **gating if the dry run's
  lag-1 acf of H is >= 0.8**, else shown. The other family is shown.
- Shown, not gating: a **pair-shifted family** (H and G both moved to m - k, the other controls
  at m), because the gate's b_H is a partial effect beside a collinear G and the plain shifted
  family is not; rho_k beside t_k.
- #284's S null does not apply (a single series, not a panel).
- **Regime-shift line** (`gatenull6.dry_run_line`, cut 2009-01-01, the #272 rule for
  single-series gates, on H and y) in the dry run; a 1995-01-01 cut shown.

## Gate (pass only if all hold)

1. b_H < 0. 2. NW t <= -2. 3. Rank of -t <= 2 of 41 shifted calendars. 4. Rank <= 2 of 41
surrogates (when gating).

**Kill-only**: 45 years and about seven spells above the norm; the smallest rank p is 1/41 =
0.024, far above the bar 0.00078. A pass is a lead to replicate, never a strategy input.

**Replication R81 (fixed now, run only after a pass, carded before its data is read):** the same
rule on the manufacturing capacity-utilisation rates of the other G7 economies (publisher A business
tendency surveys, quarterly, through P8) against the French country market returns.

## Shown, not gating

1. Horizon 3 months (NW 3). 2. Horizon 6 months (NW 6). 3. **Linear gap alone** (no hinge; b_G:
W36's mechanism on this dose; predicted < 0). 4. Hinge without the linear gap. 5. No market
controls (H and G only). 6. Rows 1979-07 .. 2001-12 / 2002-01 .. 2024-09. 7. Post-sample: rows
2009-01 .. 2024-09. 8. **Long sample** 1966-08 .. 2024-09 (rows before 1979-07 from the 1985-07
vintage: look-ahead through revisions, and a monthly series the market did not have before
1977). 9. **Current-vintage dose** (P8 `G.17 CAPUTL.B00004.S` as fetched 2026-12-07, L = m), gate rows.
10. Total industry (P8 `G.17 CAPUTL.B50001.S`, current vintage, gate rows): wide-49's series. 11. wide-49's
threshold: max(G - q, 0) with q the 90th percentile of G over all earlier months of the dose
series (at least 120), beside G; its count of active months and spells. 12. Knot at the median
of G over all earlier months instead of at zero. 13. A 60-month norm. 14. Without rows
2008-01 .. 2009-12; without rows 2019-10 .. 2021-12. 15. With the growth of the cycle added as a
control (U(L) - U(L-12), same vintage). 16. **Crash cell** (the traffic claim itself): y = 100
if the summed Mkt-RF from m+2 falls to -20 or lower at any month up to m+13, else 0; same
regression; predicted b_H > 0 (more jams after utilisation above the norm). 17. Data checks:
counts of m - L, share of months with H > 0 in all and by decade, number of separate spells
with H > 0 (a spell ends after twelve months at zero), mean and SD of G, acf of H, corr(H, G),
corr(H, rv), the mean absolute difference between the as-known G and the current-vintage G.

## Power and my guess (written before any number)

543 monthly rows, a 12-month overlapping outcome, NW 12, and a hinge that is zero in about half
the months and strongly collinear with the gap beside it (corr likely above 0.8): little
independent variation is left for b_H, and the number of spells above the norm (about seven) is
the real sample size. The linear part is a mechanism whose only pass was killed by its
replication. **Guess: t of b_H between -1.5 and +1.5, rank in the middle third; the linear gap
alone (cell 3) negative with abs t under 2; pass 3%.**

## Part B: eleven mechanisms from fields no wide lane used (scored before any price; none gated here)

Written 2026-12-07 after part A and **before the gate's code was run on any return**. Nothing was
fetched for part B before the scores were fixed; the repo was searched for each candidate's
terms (`ideas.md`, `tries.md`, records, cards). `[memory]` marks a literature fact not checked
today.

**Fields.** Earlier wide lanes drew on the fields listed on `cards/wide-49.md` plus wide-49's
own twelve (physiology, insurance mathematics, control engineering as a macro mechanism, soil
science, traffic flow, forestry, evolutionary game theory, epidemiology of information spread,
immunology, acoustics, optics, central-bank linguistics). Picked here, none of them the source
of a scored or gated mechanism before: **infrastructure engineering (public works), scheduling
theory, coding theory, sedimentology, geomorphology, bibliometrics, ethology, anaesthesiology,
naval architecture, pharmacodynamics (drug tolerance; wide-4 used the dosing schedule of
pharmacokinetics only) and the thermodynamics of computation.** Looked at and dropped because
the field was used: sleep science (wide-20's filtered set), conflict studies (W25 and wide-12's
parked D3), military spending as a war-risk meter (D3's premium with another meter).

### The mechanisms (claim, why, dose and source, dating, outcome)

- **P1 `public-capital`** (infrastructure engineering: public works are an input shared by every
  firm; Aschauer 1989; Belo and Yu, Journal of Monetary Economics 2013 `[memory]`). Claim: when
  government invests fast in its capital stock, private capital becomes more productive and more
  exposed to aggregate risk, so **the market's expected excess return is higher after a high
  rate of government investment** (the opposite sign of private investment, W48's class). A
  priced risk, F1 (b). Dose: gross government investment relative to the government capital
  stock (BEA national accounts and fixed assets, through P8; quarterly from 1947), against its
  own past five years. Dating: by the P8 vintage as of the end of the quarter after (the
  advance estimate appears about a month after the quarter). Outcome: French Mkt-RF over the
  next four quarters.
- **P2 `maturity-wall`** (scheduling theory: lateness is driven by how many jobs share a
  deadline, not by the total work). Claim: when a large share of corporate debt falls due within
  a year, firms must refinance whatever the market's state (rollover risk; He and Xiong 2012;
  Almeida et al. 2012 `[memory]`), equity is riskier and **the premium is higher**. Dose: the
  short-term share of non-financial corporate debt (Fed Z.1 through P8, quarterly), against
  its own past five years. Dating: Z.1 appears about ten weeks after the quarter; entry at the
  end of the following quarter; P8 vintages where they exist. Outcome: French Mkt-RF, next
  four quarters. Known risk: the short share is counter-cyclical (Chen, Xu and Yang 2021
  `[memory]`), so the cycle control belongs in the gate cell.
- **P3 `liquidity-redundancy`** (coding theory: redundancy lets a message survive noise, and a
  code run below the needed redundancy fails abruptly). Claim: firms' liquid assets against
  their short-term liabilities are the economy's redundancy; a thin buffer means shocks
  propagate, a high premium. Literature: Greenwood 2005 (the share of corporate investment going
  into liquid assets predicts low returns, read as timing `[memory]`). Dose: liquid assets over
  short-term liabilities of non-financial corporations (Z.1 through P8, quarterly). Outcome:
  French Mkt-RF; predicted b < 0 on the buffer.
- **P4 `coin-resuspension`** (sedimentology: a storm resuspends old sediment; old layers are
  otherwise buried and inert). Claim: bitcoin that has not moved for a year is buried supply;
  when old coins move again, long-term holders are selling, a flow that weighs on the price over
  the following weeks. F1 (a): the selling itself is not announced. Dose: weekly fall of the
  share of supply last active more than a year ago (Coin Metrics community API, if the tier
  carries an active-supply metric: info-1 found `mcap_sply_act` missing from it). Dating:
  on-chain data are final the next day. Outcome: BTC over the next four weeks, controls for the
  past 4- and 12-week return (old holders sell into rallies).
- **P5 `tightening-threshold`** (geomorphology: landslides start when rainfall intensity and
  duration together pass a threshold; Caine 1980 `[memory]`). Claim: financial accidents follow
  when the size and the length of a rate-rise cycle together pass a threshold, so returns are low
  after intense, long tightening. Dose: the rise of the policy rate over the past 24 months, by
  country (BIS policy-rate file, 38 central banks). Outcome: country stock returns.
- **P6 `capital-age`** (bibliometrics: obsolescence, the half-life of a literature; Burton and
  Kebler 1960 `[memory]`). Claim: an old capital stock is the trace of years of low investment,
  made when required returns were high; expected returns are high while the stock is old. Dose:
  the average age of private fixed assets (BEA, annual from 1925). Outcome: French Mkt-RF, next
  year.
- **P7 `sentinel-calls`** (ethology: sentinels call more when danger is near). Claim: the number
  of central-bank speeches is the sentinels' calling rate; a surge marks policy risk, a premium
  over the following months. Dose: monthly count of speeches (the BIS collection of central
  bankers' speeches, from 1997, or the Fed Board's own list). Outcome: French Mkt-RF, next three
  months.
- **P8 `duration-half-time`** (anaesthesiology: the context-sensitive half-time; recovery takes
  longer the longer the infusion ran). Claim: the longer the average unemployment spell, the
  slower the recovery, and the longer the bad-times premium stays. Dose: mean duration of
  unemployment (BLS through P8, monthly from 1948) against its own past. Outcome: French
  Mkt-RF, next twelve months.
- **P9 `free-surface`** (naval architecture: liquid free to slosh in half-filled tanks lowers a
  ship's stability). Claim: the share of the financial system's liabilities that can run
  (short-term, uninsured) is its free surface; a high share means a small shock capsizes, a
  crash-risk premium (Krishnamurthy and Vissing-Jorgensen 2015 `[memory]`). Dose: runnable
  liabilities over GDP (Z.1 through P8, quarterly). Outcome: French Mkt-RF.
- **P10 `stimulus-tolerance`** (pharmacodynamics: tachyphylaxis, a repeated dose gives a weaker
  response). Claim: each further round of the same policy stimulus moves markets less. Dose:
  the number of earlier easing announcements in the cycle. Outcome: the market's reaction to the
  next one.
- **P11 `difficulty-drop`** (thermodynamics of computation: computing has an energy cost, and a
  computer whose output is worth less than its energy is switched off). Claim: a fall of
  bitcoin's mining difficulty marks the exit of the marginal miners, whose forced coin sales are
  then over; returns are higher in the following weeks. Dose: the difficulty change at each
  adjustment (Coin Metrics community API). Outcome: BTC over the next four weeks.

### Score (wide-11's filters, wide-10's six points; before any number)

| # | F1 not announced | F2 not price-driven | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Nearest tested mechanism |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---|
| P1 `public-capital` | pass (b): a premium | with controls (state and local budgets follow the cycle, which prices lead) | 1 (appropriations are law) | 2 | 1 (Belo and Yu's sample ends 2010) | 0 (about 310 quarters, fewer after norms and shifts) | 1 | 1 (no gate on public capital; W48 is private investment with the opposite sign) | -1 | **5** | new; W48 `inventory-build` (q-theory) the nearest |
| P2 `maturity-wall` | pass (b) | with controls (firms pick maturities by the yield curve; the short share follows the cycle) | 1 (repayment dates are contracts; wide-12's D4 scored 0 because there the Treasury's choice was the mechanism) | 2 | 0 (no source for the equity premium) | 0 (about 290 quarters) | 1 | 1 | -1 | **4** | new; W38's if the cycle carries it |
| P4 `coin-resuspension` | pass (a) | with controls (old holders sell into rallies) | 0 | 2 | 0 | 1 (weekly, 2012 on) | 1 | 1 (exchange-flow and hash-rate screens of info-1 are other doses) | -1 | **4** | new for coins; data in doubt |
| P3 `liquidity-redundancy` | pass (b) | with controls | 0 | 2 | 1 (Greenwood 2005, sample to 2003) | 0 | 1 | 0 (corporate choices as timing: W46, W47, W48 dead) | -1 | 3 | W46 `ipo-heat` |
| P7 `sentinel-calls` | pass (b) | with controls (officials speak more after market stress) | 0 | 2 | 0 | 1 (about 340 months) | 1 | 0 (workload counts as policy-risk meters: W27, W75; wide-49's M13) | -1 | 3 | W27 `congress-workload` |
| P8 `duration-half-time` | pass (b) | with controls | 0 | 2 | 0 | 1 | 1 | 0 (unemployment as the bad-times dose: W71, W73 and its replication) | -1 | 3 | W73 |
| P9 `free-surface` | pass (b) | with controls | 0 | 2 | 1 | 0 | 1 | 0 (credit booms and scarce intermediary capital: W68, W39) | -1 | 3 | W68 `credit-boom-breadth` |
| P11 `difficulty-drop` | pass (a) | with controls (hash rate follows price) | 1 (the protocol sets the adjustment) | 2 | 0 | 1 | 0 (`hash_growth` screened by info-1 and slow-1) | 0 (wide-1's C4 killed; wide-15's X6 and X7 scored 0 and 1 because the adjustment keeps issuance steady) | -1 | 3 | wide-1 C4 |
| P6 `capital-age` | pass (b) | with controls | 0 | 2 | 0 | 0 (about 100 annual rows, a very slow dose) | 1 | 0 (q-theory in other words: W48) | -1 | 2 | W48 `inventory-build` |
| P5 `tightening-threshold` | **fail**: rate decisions are announced, and low returns after them would be a mispricing, not a premium (wide-20's P10 logic) | fails for bonds (a transform of a yield) | - | - | - | - | - | `fed-hiking` (dead, tested by a strategy) | - | filtered | `fed-hiking` |
| P10 `stimulus-tolerance` | **fail**: announced doses, and the response is the price move on the day | - | - | - | - | - (a handful of rounds) | - | - | - | filtered | W20 `fed-purchase-flow` |

Tie rule (wide-10): fewest data fetches, then the higher prior. **Top: P1 (5).** P2 and P4 tie
at 4; P2 has the surer data (one P8 series against a metric the community tier may not
carry), so the data reality check is done for **P1 and P2** (in the record, coverage only),
with one availability probe for P4. No part B candidate is gated in this lane.
