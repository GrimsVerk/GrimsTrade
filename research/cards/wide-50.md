# wide-50 card: one of wide-49's two carried candidates gated (W81 `capacity-drop`: traffic flow's capacity drop as a kink in the utilisation premium, real-time manufacturing capacity utilisation on the US market); ten mechanisms from unused fields scored (part B, below)

Lane `wide-50` (WIDER, cloud lead 2026-12-07), part A written 2026-12-07 08:00-08:15 UTC,
**before any return or dose-outcome number was read or computed**. What had been read by then:

- robots.txt of `www.philadelphiafed.org` (only `/api/`, the error pages and search are
  disallowed) and, by wide-49 the same day, of `fred.stlouisfed.org` and `alfred.stlouisfed.org`;
- the Philadelphia Fed's Livingston pages and its documentation of the discontinued stock-price
  forecasts (a text with the index level Livingston printed on each questionnaire 1952-1990; no
  forecast file was downloaded and nothing was computed from it);
- the documentation of the Philadelphia Fed's real-time capacity-utilisation files;
- **dose-only facts** (no price, no return): FRED `TCU` as fetched today, counted for how often
  wide-49's hinge is active (below); coverage of FRED `CUMFNS`, `MCUMFN`, of ALFRED `TCU`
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
total capacity utilisation above its own past 90th percentile", FRED `TCU`, 1967 on):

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
known** from the Philadelphia Fed's real-time data set (monthly vintages from August 1979; ALFRED
has `TCU` vintages from 1996 only). Score with these facts: cause 1, dose 2, post-sample 1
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
cards; terms: capacity utilisation / utilization, TCU, CUMFNS, output gap, hinge, kink,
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
- Shown cells only: FRED `CUMFNS` and `TCU` as fetched 2026-12-07 (`wide-50/fred/2026-12-07/`).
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
rule on the manufacturing capacity-utilisation rates of the other G7 economies (OECD business
tendency surveys, quarterly, through FRED) against the French country market returns.

## Shown, not gating

1. Horizon 3 months (NW 3). 2. Horizon 6 months (NW 6). 3. **Linear gap alone** (no hinge; b_G:
W36's mechanism on this dose; predicted < 0). 4. Hinge without the linear gap. 5. No market
controls (H and G only). 6. Rows 1979-07 .. 2001-12 / 2002-01 .. 2024-09. 7. Post-sample: rows
2009-01 .. 2024-09. 8. **Long sample** 1966-08 .. 2024-09 (rows before 1979-07 from the 1985-07
vintage: look-ahead through revisions, and a monthly series the market did not have before
1977). 9. **Current-vintage dose** (FRED `CUMFNS` as fetched 2026-12-07, L = m), gate rows.
10. Total industry (FRED `TCU`, current vintage, gate rows): wide-49's series. 11. wide-49's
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
