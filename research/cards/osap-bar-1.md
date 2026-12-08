# osap-bar-1 card: 212 published US stock signals and 114 placebos at the pick bar (empirical null, post-publication, fixed combinations)

Lane `osap-bar-1` (DEEPER/WIDER, desktop lead, run 7-10 Dec 2026), written 2026-12-08 (01:05-01:10 UTC by the commit clock;
header time corrected after the run, no rule text changed), pushed in the first commit of branch `osap-bar-1` (from `origin/main` 8c30be30),
**before any return, Sharpe or z of an OSAP portfolio or of the comparator was read or computed
in this lane**. What had been read: the OSAP file schemas (column names, row counts) and
aggregate counts of the documentation file `SignalDoc.csv` (212 predictors, 114 placebos, 5
dropped; publication years 1973-2016; sample end years 1968-2014; holding periods and data
categories counted; the papers' own median reported mean return 0.705% a month, t 4.0, for
predictors and 0.23%, t 1.1, for placebos). Data: data-wide-3's cache (PR #401, not yet merged;
loader pins `DW3_OSAP_PIN` copied from its branch).

**Data and licence.** Open Source Asset Pricing (Chen and Zimmermann 2022, "Open Source
Cross-Sectional Asset Pricing", Critical Finance Review 11(2); release 2026.10 on Hugging Face,
`OpenSourceAP/CrossSection`, dataset card `license: cc-by-4.0`). Statistics only: no return row
is printed, committed or republished; every record cites the source.

## Questions

1. **Empirical null.** Under the repo's own bar procedure (below), how often does a placebo
   long-short portfolio (published-but-weak or constructed non-predictor) clear the bar? Gross
   and net, on its full sample and on its post-publication window.
2. **Post-publication.** How many of the 212 predictors clear the bar on post-publication
   months alone, net of a cost haircut by turnover class? Compared with the placebo rate.
3. **Fixed combination.** Does an equal-weight combination of the predictors, each entering
   only after its publication, clear the bar net of costs?

## Prior and power (fixed now; why only cleaner negatives are possible)

The prior is negative. Literature `[memory, not checked today]`: McLean and Pontiff (2016)
find predictor returns about 26% lower out of sample and about 58% lower after publication;
Chen and Velikov (2023, "Zeroing in on the expected returns of anomalies", JFQA) put the
average anomaly's post-publication return net of trading costs at a few basis points a month.
`SUMMARY.md` says the pick bar is out of reach for every class tested; the closest was
xs-century-1's century style book in alpha form (z 2.75).

Power (data-value-1 rule: post-publication samples plan at 0.5 x published). The difference
form's SE for two uncorrelated monthly series over T years is about
sqrt((2 + 0.5 (S1^2 + S2^2)) / T) in annual Sharpe units (Jobson-Korkie, Memmel). A typical
predictor (the papers' median 0.7% a month at a long-short volatility of about 3-4% a month,
`[memory]`) has a published annual Sharpe of about 0.6-0.8; planned post-publication 0.3-0.4
gross, against a comparator Sharpe of about 0.4-0.5 `[memory]`: expected d about 0, expected z
about 0, **power about 0 at z 4.72**. A strong one (published 1.5, planned 0.75, T 30 years):
SE about 0.28, expected z about 1.1, power about 0. The combination (literature combinations
of many anomalies reach in-sample Sharpes of about 1.5-2 gross `[memory]`; planned 0.75-1.0
gross, less net; T about 30 years): expected z about 1-2, **power about 0**. Every question is
therefore labelled **cleaner negatives only**: the lane can rule out that published US stock
signals, after publication and costs, are a pick at this bar; it cannot find one. The
calibration in question 1 is the result of interest.

## The bar procedure (fixed now)

- **Statistic (decides): the difference form of the pick bar.** d = SR(signal) - SR(yardstick)
  over the common months, annual Sharpes of monthly returns (mean / sd x sqrt(12)). SE:
  Jobson-Korkie with Memmel's (2003) correction, Var(d_monthly) = (1/T) [2 - 2 rho +
  0.5 (s1^2 + s2^2 - 2 s1 s2 rho^2)], monthly Sharpes s, scaled by sqrt(12). **z = d / SE.**
  For every series with z >= 3.0 a check: circular block bootstrap of d (12-month blocks,
  2,000 draws, seed 20261208); **the larger SE decides** (alpha-form-1's cautious rule).
- **Bar: z >= 4.72** (`research/register/BAR.md` on `main`, rows through 2026-12-08 00:30:
  N 1,189, N_eff 539 at measured rho 0.55, DSR 0.95). Reported beside it: z >= 3.27 (the ONC
  end of BAR's range) and z >= 1.645 (one test, no deflation). The bar after adding this lane's
  own count is reported too (Counting, below); the verdict uses 4.72 unless a result lands
  between the two, which would be stated.
- **Beside it, not deciding: the alpha form** (xs-century-1's statistic, `xs_century.alpha`):
  OLS r = a + b T + e, z = a / SE_NW(a). Counted at the same thresholds, so the record shows
  whether the lens changes the count. It never changes a verdict.
- **Yardstick: `tsmom12`'s rule on the US stock market, monthly, above bills** (xs-century-1's
  proxy, `xs_century_run.tsmom_market`): Ken French Mkt = Mkt-RF + RF; in month t hold the
  market when the compound total return of months t-12..t-1 is > 0, else bills; scored as
  p_t (Mkt_t - RF_t). Why this and not the six-asset `tsmom12`: the six-asset series starts in
  1994 and is a multi-asset book; the OSAP series are US stocks from 1926, so the same rule on
  the same market is the like-for-like bar over the signals' own months, and it is the proxy
  the record already used (xs-century-1, trend-1926). Above bills because a long-short
  portfolio is self-financing (its return is already an excess return). For the combinations
  only, robustness: the stored six-asset `tsmom12` (`xs_century_run.tsmom_six`, 1994-03 ..
  2025-10, above the French RF).
- **Months:** train only, through 2025-10 (nothing after 2025-11-09; OSAP's November and
  December 2025 are not read into any statistic). A window needs at least **60 months** with
  both series present to be scored; shorter ones are counted and listed as not scored.
- **Returns:** OSAP `PredictorPortsFull.parquet` and `PlaceboPortsFull.parquet`, rows
  `port == "LS"` (the original-paper construction, "Full Sets OP"), percent per month / 100.
  Months with a missing return are dropped pairwise.

## Windows (from `SignalDoc.csv`, fixed now)

- **Post-publication** (decides question 2): from January of (publication `Year` + 1) to
  2025-10. OSAP gives the publication year only; the year after is the first month surely after
  publication (McLean and Pontiff use the journal date; this is a little later and so cleaner).
- **Full sample** (question 1 and a descriptive line for predictors): every month the series
  has, to 2025-10.
- Also descriptive: in-sample (SampleStartYear-01 .. SampleEndYear-12) and the gap between
  sample end and publication; shown as counts and medians only.

## Costs (fixed now, by turnover class; monthly haircut on the long-short return)

From `SignalDoc.csv` columns `Portfolio Period` (holding period of the paper's construction, in
months) and `Cat.Data`. Levels `[memory]` after Novy-Marx and Velikov (2016, "A taxonomy of
anomalies and their trading costs", RFS: low-turnover anomalies cost about 0.1% a month, mid
about 0.2-0.3%, high-turnover price signals about 1% or more) and Chen and Velikov (2023):

| Class | Rule | Haircut a month |
|---|---|---:|
| low | Portfolio Period >= 12 | 0.10% |
| high | Cat.Data in {Price, Trading, Options} and Portfolio Period <= 1 or missing | 0.60% |
| mid | everything else | 0.25% |

Net = gross - haircut every month the portfolio is held. Robustness counts: gross (0) and
double haircuts. The haircut is not a measured cost (no stock-level turnover is available); the
OP construction is often equal-weighted, where real costs on small stocks are higher, so the
haircut is if anything kind. Stated in Limits.

## Question 1: empirical null (placebos)

For each placebo, full sample and post-publication window: d, z (difference form) and z
(alpha form), gross, net, double net. Reported: the count and share at z >= 1.645 / 3.27 /
4.72 for each cell; the quantiles (median, 90th, 95th, 99th, max) of z. The same table for the
212 predictors beside it. Reading: the placebo share at 4.72 is the bar's empirical false-pass
rate on published US long-short portfolios; the predictors' excess over it is what the bar
lets through beyond "published-but-weak". Caveat fixed now: placebos are not pure nulls (OSAP's
placebos include signals the original paper found weak but nonzero), so their rate is an upper
reference for a true null, not the null itself. Also reported: how many predictors' post-
publication z exceeds the placebos' post-publication 95th percentile (an empirical one-sided
5% test per predictor, not deflated).

## Question 2: post-publication

For each predictor with >= 60 post-publication months: d, z, net (decides), gross and double
net beside. Count at 4.72 (and 3.27, 1.645). Compared with the placebo rate of question 1 (same
window rule). Descriptive splits (not deciding): by cost class; by publication year (<= 2005 vs
later, about the median); by OSAP's `Predictability in OP` (1_clear vs 2_likely). Also the mean
post-publication net return and its decay against the full-sample mean (one ratio, all
predictors pooled), as the McLean-Pontiff check on this release.

## Question 3: fixed combinations (no optimisation)

- **C1 (primary): equal weight of every predictor in its post-publication window.** In month t
  the combination's return is the plain average of the net returns of the predictors whose
  post-publication window contains t and whose return in t is present. Starts at the first month
  with at least **20** such predictors (the count is reported), ends 2025-10.
- **C2: category-balanced.** The same, but first an equal-weight average within each `Cat.Data`
  group that has at least one active predictor that month, then an equal weight across those
  groups.
- Costs: each predictor's own haircut (no netting of trades across predictors, which would make
  real costs lower: kind to the cost side, harsh to the combination). Gross and double net
  logged as robustness; C1 against the six-asset `tsmom12` (1994-03..2025-10) as robustness.
- Scored with the bar procedure above (difference form decides; alpha form and the best
  long-only mix gain `xs_century.best_mix` beside it).
- Verdict per combination: **pass** z >= 4.72 net and d > 0 in both halves of its window;
  **near** 3.27 <= z < 4.72; **fail** below. Not a pick in any case: the gym holds no shorts
  (B7) and OSAP portfolios are not tradable as they stand; a pass would be a case for the lead,
  not a paper slot.

## Hindsight in the signal list (addressed now)

The 212 predictors are the signals that were published, survived refereeing and that OSAP
chose to replicate in the 2020s. Three ways that leaks hindsight, and what the design does:

1. **Publication selection on in-sample data**: the in-sample and full-sample windows are
   inflated by construction. Only post-publication months decide; full-sample numbers are
   descriptive.
2. **Replication choice after the fact** (well-cited papers are likelier to be replicated, and
   citations may follow later performance): OSAP's inclusion rule is the original paper's
   evidence, not later returns, but it cannot be checked here. The placebos face the same
   selection, so the predictor-placebo comparison partly differences it out; the split by
   publication year shows whether later-published signals (less post-publication time for
   citations to follow returns) look different. Stated as a limit, not fixed.
3. **The combination's membership**: each predictor enters C1/C2 only from the year after its
   publication, so no signal is used before the market could know of it; but the list of 212
   is the 2026 list, so a 1995 investor could not have known which of the signals then
   published would later be in it. This is a limit of every test on OSAP, stated.

## Counting (proposal; the lead decides)

- Placebos: kind `control` (a calibration, not a strategy; protocol "Planted-signal controls"
  by analogy), one summary row, not counted in N.
- Predictors, post-publication: one summary row of kind `search` (tries.md header: "one row for
  a whole ... search; ... counts as that many tries for any deflation"), Variant cell stating
  **N = number scored**. The register (`register.py`) counts any row as one try today, so the
  proposal is that the next register lane honour the stated multiplicity; this lane does not
  change `register.py` or `BAR.md`.
- Predictors, full sample: one `screen` row (descriptive, not selectable): the same 212 signals,
  so not a second family of trials (A.3: highly correlated with the post-publication tests).
- Combinations C1, C2: one `variant` row each (N + 2); robustness rows `robustness`; the
  comparator one `baseline` row. Sharpe in those rows: monthly returns x sqrt(12), long-short
  self-financing, yardstick above bills (stated in the Variant cell).
- The record states the bar after adding N = scored predictors + 2 at the register's measured
  rho (A.3) and at independence.

## Outputs

- `research/lib/osapbar1.py` (pure functions: windows, cost class, JK-Memmel z, bootstrap,
  combinations; `tests/test_osapbar1.py`, synthetic data, offline) and
  `research/lib/osapbar1_run.py` (reads the cache with `uv run --with pyarrow`, writes
  `research/results/osap-bar-1.md` with statistics only, appends the rows above).
- `research/osap-bar-1.md`: the answer on one screen, Limits, counting; one line in
  `research/ideas.md`; a DONE line in `next-steps.md`.
- CPU only, < 3 GB RSS (only the LS rows of the two portfolio files are loaded).
