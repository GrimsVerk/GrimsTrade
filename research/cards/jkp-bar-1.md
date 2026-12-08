# jkp-bar-1 card: the 153 JKP global factors, after publication and costs, at the pick bar and the mechanism bar (kill-only)

Lane `jkp-bar-1` (DEEPER/WIDER, desktop lead 2, run 7-10 Dec 2026), written 2026-12-08 evening UTC
from `origin/main` e1ba0e5a, pushed **before any return, mean, Sharpe, correlation or z of a JKP
series or of the comparator was computed or read in this lane**. What had been read: the JKP
files' schemas and metadata counts (data-wide-3's results file; here, per file: location names,
the 153 factor names, the `direction` column per factor, row counts), and the text of Table 9
("Factor and Cluster Details") of the cached JKP documentation (cluster, citation, original
sample, sign, original significance per factor). Records read: `osap-bar-1` (card, record),
`aqr-century-bar-1` (card, record head), `bsv-turnover-1` (record head: PR #416's "trend plus all
styles" z +3.80 fell to +2.86 with measured turnover, so that "near" was never established),
`data-wide-3` (JKP entry), `register/BAR.md` (rows through 2026-12-08 11:03), `gate-null.md`
(141 mechanisms).

**Data and licence.** Jensen, Kelly and Pedersen (2023), "Is There a Replication Crisis in
Finance?", Journal of Finance 78(5); global factor data from jkpfactors.com, cached by
data-wide-3 (#401, pin `DW3_JKP_PIN`, 2026-12-08): `all_countries_all_factors_monthly_vw_cap`,
`all_regions_all_factors_monthly_vw_cap`, `Documentation.pdf`. Licence CC BY-NC 4.0
(non-commercial; CoS ruling 2026-12-08 05:42 UTC: free and open for our use, may be named). Code
reads the files; records show statistics only; no return row is printed, committed or
republished. **No fetch**: every input is in the cache (the factor details come from the cached
documentation, so no new host and no new request).

## What the data are (metadata, read before the card)

- 153 factors, each a long-short tercile portfolio with capped value weights (non-micro
  breakpoints, weights capped at the NYSE 80th percentile), USD excess returns, monthly,
  rebalanced monthly; already signed long the side the original paper found to earn more
  (`direction`). Locations used here: `usa` (country file) and `world_ex_us` (region file).
- Table 9 gives each factor's cluster (13 themes: Investment 22, Low Risk 18, Value 18, Quality
  17, Profit Growth 12, Seasonality 12, Low Leverage 11, Profitability 11, Momentum 8, Debt
  Issuance 7, Accruals 6, Short-Term Reversal 6, Size 5), the original paper (with its year),
  the sign and "Orig. Signif." (1 if the original paper found it significant). 34 factors have
  Orig. Signif. 0; 11 of those cite no paper (JKP's own additions).
- Table 9's sign disagrees with the data's `direction` for two factors (`seas_16_20na`,
  `seas_16_20an`, swapped). The data's `direction` is used (the returns are signed by it); the
  disagreement is noted, not fixed.
- No turnover or trading-cost series is published with these files (the stock-level data that
  would allow measuring turnover need a commercial database). **Measured turnover costs: the
  data do not allow them.** Costs are a class haircut (below), the same approach as osap-bar-1.

## Questions

1. **Single factors, US, post-publication, net:** does any of the 153 JKP factors, on the US,
   from the year after its paper's publication, beat the trend bar at the pick bar or the
   mechanism bar?
2. **Single factors, world ex US, post-publication, net:** the same on JKP's world-ex-US region
   (the out-of-US years are the new, partly independent sample).
3. **Themes and fixed combinations** (US and world ex US): the 13 cluster returns, the
   equal-weight combination of all factors, the cluster-balanced combination, and trend plus
   the combination (the analogue of PR #416's "trend plus all styles"), all with
   post-publication entry and net of costs.
4. **Empirical null (pre-registered, osap-bar-1 lead's call):** JKP's weakest factors (Orig.
   Signif. 0) as published-but-weak placebos: how often do they clear each bar, in the
   difference form and in the alpha form?

## Prior and power (fixed now: kill-only, cleaner negatives at most)

The prior is negative. osap-bar-1 (#405): 0 of 208 US predictors after publication and costs
clear 1.645 against the same yardstick; the equal-weight combination net z -0.75. JKP's own
paper (`[memory]`) finds most factors replicate and that factor premia outside the US are
similar in sign and somewhat smaller, gross of costs. Power plan (data-value-1: 0.5 x
published): a typical JKP factor's published annual Sharpe of about 0.3-0.6 gross `[memory]`
plans at 0.15-0.3 gross, below the yardstick's Sharpe of about 0.6-0.7 (osap-bar-1); expected
d < 0, **power about 0** at z 4.78 and at 3.19. The combinations (in-sample multi-factor
Sharpes of 1-2 gross `[memory]`, planned 0.5-1.0 gross, less net, T about 30 years with SE
about 0.25-0.3): expected z about 0-1.5, **power about 0**. Trend plus factors: bsv-turnover-1's
z +2.86 over 1880-2016 scales to about +2.86 x sqrt(30 / 137) = 1.3 over 30 years; **power
about 0**. So every question is **kill-only**: the lane can kill the JKP factors as picks (or as
a mechanism-bar effect) after publication and costs; it cannot establish one. Any "not killed"
is a case for the lead, never a pick (B7: no shorts in the paper book; JKP portfolios are not
tradable as they stand).

## Bars (fixed now)

- **Statistic (decides): the difference form.** d = SR(candidate, net) - SR(yardstick) over
  the common months, annual Sharpes of monthly returns. SE: Jobson-Korkie with Memmel's
  correction (`osapbar1.jk_memmel`); for every candidate with JK z >= 3.0 also a circular block
  bootstrap of d (12-month blocks, 2,000 draws, seed 20261208), **the larger SE decides**
  (`osapbar1.diff_score`). z = d / SE.
- **Pick bar: z >= 4.78** (`register/BAR.md`, rows through 2026-12-08 11:03: N 1,448, N_eff
  656 at measured rho 0.55, DSR 0.95). Not lowered for the data.
- **Mechanism bar: z >= 3.19** (one-sided p < 0.10 / 141 = 0.00071; `gate-null.md`, 141
  mechanisms). 1.645 shown beside both (one test, no deflation).
- **Alpha form beside, never deciding:** OLS candidate on yardstick, Newey-West z of the
  intercept (`xs_century.alpha`), counted at the same thresholds.
- **Rule (b)** (DECISIONS 2026-12-08, regime-step kill for gates in scope): not in scope; this
  is a pick-bar test of published portfolios, not a timing gate. No gate number is used.

## Yardstick (fixed now)

`tsmom12`'s rule on the US stock market, monthly, above bills (`xs_century_run.tsmom_market` on
the cached Ken French factors, `FRENCH_PIN`): hold the market in month t when the compound total
return of t-12..t-1 is > 0, else bills; scored as p_t (Mkt_t - RF_t). The same yardstick for US
and world-ex-US candidates: the question is whether a factor beats the project's trend bar, not
a same-market trend rule (JKP returns are USD excess returns, so the units agree).
Robustness for the combinations only: the stored six-asset `tsmom12` (`xs_century_run.tsmom_six`,
1994-03..2025-10, above the French RF).

## Months and windows (fixed now)

- Train only, **through 2025-10** (nothing after; JKP's 2025-11 and 2025-12 never enter a
  statistic).
- **Post-publication (decides):** from January of (publication year + 1) to 2025-10; the
  publication year is the year of the paper Table 9 cites. Factors without a cited paper take
  JKP's own year, 2023 (window 2024-01..: too short, not scored; listed).
- At least **60 months** with both series present to be scored; shorter ones counted, listed,
  not scored.
- Full sample (descriptive, in-sample inflated): every month to 2025-10; used for the
  empirical null and one `screen` row.

## Costs (fixed now; monthly haircut on the long-short return, by cluster)

Levels after Novy-Marx and Velikov (2016, RFS) and Chen and Velikov (2023, JFQA) `[memory, not
re-read]`, set for value-weighted terciles (more tradable than OSAP's equal-weight deciles), with
bsv-turnover-1's lesson that momentum and seasonality trade more than guessed:

| Class | Clusters | Haircut a month |
|---|---|---:|
| low | Accruals, Debt Issuance, Investment, Low Leverage, Profitability, Quality, Size, Value | 0.10% |
| mid | Momentum, Low Risk, Profit Growth | 0.30% |
| high | Short-Term Reversal, Seasonality | 0.60% |

Net = gross - haircut every month. Robustness: gross (0x) and 2x. World ex US uses the same
haircuts (real costs there are probably higher: kind to the candidates, so the kill is the
stronger). Not a measured cost (Limits). The gross counts bound the question: a factor that
fails gross fails at any cost.

## Candidates (all, by a rule fixed now)

- **S-US:** every factor with >= 60 post-publication months on `usa` (expected about 140 of
  153 by the publication years). One `search` row, N = number scored.
- **S-XUS:** the same on `world_ex_us`. One `search` row, N = number scored.
- **T-US, T-XUS (themes):** for each of the 13 clusters, the equal-weight average of the
  net returns of its factors in their post-publication windows (a factor enters in its first
  post-publication month; the theme exists in a month with at least 2 entered factors), scored
  if >= 60 months. One `search` row, N = themes scored (up to 26).
- **C1 (US, XUS): all factors, equal weight**, post-publication entry, net of each factor's
  haircut; starts at the first month with >= 20 entered factors (`osapbar1.combine`).
- **C2 (US, XUS): cluster-balanced**: equal weight within each cluster with an entered factor,
  then across those clusters; same start rule.
- **C3 (US, XUS): trend plus factors**: half the risk in the yardstick, half in C1 (weights
  1 / SD of each sleeve's last 36 months, at least 24, ending t-1, normalised;
  `jkpbar1.trend_plus`), against the yardstick. The question PR #416 / bsv-turnover-1 asked.
- C1-C3: one `variant` row each (6). Robustness rows: gross and 2x; C1 and C3 against the
  six-asset `tsmom12`.

## Verdict rules (fixed now; kill-only)

Per candidate, at 1x costs on its post-publication window:
- **Killed** (fail): z < 3.19. **Cleaner negative** if also the one-sided 95% upper bound
  d + 1.645 SE < +0.31 (the bar's close-rule edge over `tsmom12`, BAR.md); **strong** if < 0;
  otherwise "too short to say".
- **Near** (not killed at the pick bar, killed as a pick): 3.19 <= z < 4.78.
- **Not killed**: z >= 4.78 **and** d > 0 in both halves of its window. Still not a pick (B7):
  a case for the lead and a test on tradable series.
- Gross and 2x describe; they never turn a fail into a pass or back.
- The lane's headline: the counts of S-US, S-XUS and themes at 1.645 / 3.19 / 4.78, and the
  verdicts of C1-C3.

## Empirical null (question 4, fixed now)

The 34 Orig. Signif. 0 factors (published or proposed, original evidence weak) are the
placebo set. For each, in each location (US, world ex US), full sample and post-publication:
difference-form z (gross, net) and alpha-form z (net). Reported: the counts and shares at
1.645 / 3.19 / 4.78 and the z quantiles (median, 90th, 95th, max), beside the same table for the
119 Orig. Signif. 1 factors. Caveat fixed now: Orig. Signif. 0 factors are not pure nulls; their
rate is an upper reference for a true null. Kind `control`, one summary row, not counted.

## Effective N (stated in the record)

- Each `search` row states N = number scored (the register counts it at its stated N).
- Beside it, the Li and Ji (2005) effective number of tests of each family, from the
  correlation matrix of the scored factors' net returns over their common months
  (`jkpbar1.effective_n`; pairwise-complete correlations, months where every scored factor of
  the family exists, else the largest such block, stated), and the register's A.3 rule
  (rho 0.55). The bar after adding the lane's count is reported at both; the verdicts use 4.78.

## Counting (proposal; the lead decides)

`baseline` 1 (yardstick); `search` 3 (S-US, S-XUS, themes; N as scored); `variant` 6 (C1-C3 x
US/XUS); `control` 1 (empirical null, not counted); `screen` 1 (full-sample US and XUS,
descriptive, not a second family); `robustness` rows. S-US overlaps osap-bar-1's 208 US
predictors heavily (same papers, other construction); the proposal still counts it at its N
(the cautious choice); the lead may rule it a re-test of the same family. No new mechanism, no
gate; counts of mechanisms and gates unchanged.

## Hindsight and limits known now

- The list of 153 is JKP's 2023 list: a 1995 investor could not have known which signals then
  published would be in it. Post-publication months are out of sample per paper; the list is
  not. Bias favours the factors, so it strengthens a negative.
- Publication by year only (Table 9's citation year; working-paper years are earlier), window
  from the January after.
- JKP rebuild every series from today's data and methods; the cached file is one vintage.
- World ex US coverage grows over time (countries enter in the 1980s-2000s); its factors are
  JKP's own aggregation across countries, not checked here.
- Costs are class haircuts, not measured; no netting across factors in C1-C3 (harsh to the
  combinations).
- Yardstick: a US long-or-cash proxy of the six-asset `tsmom12`; six-asset robustness for the
  combinations.
- B7: long-short portfolios are not holdable in the paper book.

## Outputs

- `research/lib/jkpbar1.py` (pure functions: Table 9 parser, cost class, effective N, trend
  plus; reuses `osapbar1`'s scoring), `tests/test_jkpbar1.py` (synthetic, offline),
  `research/lib/jkpbar1_run.py` (reads the cache, runs `pdftotext -layout` on the cached
  documentation, writes `research/results/jkp-bar-1.md` and `.json`, statistics only, appends the
  rows above to `research/tries.md`; refuses a second logged run).
- `research/jkp-bar-1.md` with a plain verdict line; a DONE line in `next-steps.md`.
- CPU only, one process, < 3 GB RSS.
