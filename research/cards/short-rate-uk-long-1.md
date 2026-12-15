# Card short-rate-uk-long-1: does a UK short rate above its own past year predict lower UK share excess returns two months later? 1781-2005 monthly, a re-test of `fed-hiking` (gate W131, reserved)

Lane `short-rate-uk-long-1`, 2026-12-09 UTC, branch `short-rate-uk-long-1` (from `main` 4ddf76ab,
merged with `main` 9c9207be), PR #586. **Step 1 only** (this card, dose properties and dose-only
power); step 2 (the outcome) runs only after the lead's go. Gate id **W131** (reserved by the lead
for step 2). Source: `research/ideas-hunt-9.md` rank 2 (`short-rate-uk-long`, PR #579).

Written and pushed **before any number of this test**: no share return, no excess return, no
dose value, no dose statistic, no power figure had been computed or printed when this card was
committed. Read before it: the workbook's sheet list and the M9 sheet's header rows (column
titles, sources and timing notes; text only, no value), the long CSV's list of variable ids and
row counts per id (no value), the workbook's disclaimer and front-page text boxes, the Bank of
England's legal and research-datasets pages (Terms, below), the records named below.

## Lead rulings carried in (brief)

- **Counting:** a **re-test of `fed-hiking`** (a dead, strategy-tested mechanism; W126
  `policy-rate-xc` already sits under it). Reading: the rate relative to its own recent mean is
  tightening. **+1 gate in N whatever it finds; no new mechanism.**
- **Re-test guard, pooled scale** (`docs/DECISIONS.md` 2026-12-09, re-test rule, and CoS ruling R1
  after power-calib-1, #575): power at a **pooled IR of 0.30** of at least **0.70**, AND at least
  **twice `fed-hiking`'s best earlier gate power on the same yardstick**, both computed by
  `powercalib1.design_power`'s method on the doses alone, against each design's own simulated
  null critical value at the bar. Pooled IR (lead's clarification) = the per-period Sharpe,
  annualised, of the tradable portfolio the statistic implies (here: the position equal to the
  entering dose, long UK shares against bills when it is below its mean). When period sizes are
  uneven (the earlier panel gate W126), both readings are simulated, (i) mean t / sqrt(years)
  and (ii) the direct Sharpe of the implied pooled portfolio, and the guard uses the lower power.
  (CoS confirmed 2026-12-09 23:20 UTC: pooled IR = the direct per-period Sharpe; simulate both;
  the guard uses the lower power.)
- **Never read share returns or excess returns in relation to the dose** in step 1: no statistic
  involving the outcome. At most 2 processes.

## The claim and its sign

- **Claim:** when the short rate stands above its own mean of the past twelve months (money has
  been tightening), UK share excess returns are lower afterwards. **Predicted sign: b < 0.**
- **Sources.** Ang and Bekaert, "Stock return predictability: is it there?", RFS 20(3), 2007,
  651-707: the short rate is "strongly negatively predictive" of equity returns at short
  horizons, the only robust short-run predictor, in US, UK, German, French and Japanese data
  `[search snippet: abstract; country tables not read]`. Campbell, "Stock returns and the term
  structure", JFE 18(2), 1987 (US monthly 1959-1983): the state of the term structure predicts
  excess stock returns `[search snippet: abstract]`; the relative bill rate (the bill rate minus
  its 12-month moving average) as a negative predictor is Campbell (1991) and Hodrick (1992)
  `[memory]`. Monetary-stance form: Jensen, Mercer and Johnson (JFE 1996) and Conover, Jensen
  and Johnson (JBF 1999, 16 countries 1956-1995): expected returns higher in expansive than in
  restrictive monetary environments `[memory]`. Fama and Schwert (1977): a negative coefficient
  of monthly stock returns on the bill rate level `[search snippet]`. Not re-read in full text.
- **F1 (b):** a state variable of the premium (as W126's card read `fed-hiking`): tight money,
  higher discount rates and funding costs, lower prices later or a lower premium demanded in the
  tightening phase. **F2: passes with controls**: bill rates in this era follow gold flows,
  trade credit and Bank Rate, not share prices directly; the outcome's own past 1- and 12-month
  returns are controlled. The rate level is controlled too (below), so the dose is the change of
  stance, not "high rates".
- **Prior: low to moderate.** `fed-hiking` failed as a strategy (1994-2025) and narrowly as W126
  (DK t -2.07, the #284 condition missed). The UK pre-1952 years are unseen by the papers named
  above `[memory]`. Guess before any number: P(kill-only pass) about 15%.

## Data (open; on disk; no new host, no download)

- Bank of England, **"A millennium of macroeconomic data" v3.1** (cite the Bank of England and
  the series' own sources: Weiller and Mirowski 2000, Heim and Mirowski, Nishimura 1971, Capie
  and Webber 1985). Workbook
  `<cache>/insure-1709-1/boe/millennium.xlsx` (read with `insure1709.xlsx_sheet`, stdlib, no
  formula evaluated) and the monthly long CSV `<cache>/jst-autocorr-2/boe/monthly.csv` (the share
  index, as insure-1709-1 read it). Never committed; statistics only.
- **Short rate (dose): M9 column "Spliced series for discount rate on prime short-term paper
  1718-2005"** (CSV id `spliced-series-for-discount-rate-on-prime-short-term-paper`). The sheet's
  notes (read as text) give its sources and timing: East India bonds, 6-month rate, **end-quarter
  observations** 1718Q1-1797Q4; East India bonds 1797-1825 (Heim and Mirowski), **April
  observations, interpolated**; three-month prime bills 1824-1939 (Overend Gurney, from June 1857
  the Economist), **monthly average of weekly data**; prime bank bills 3 months 1870-1982
  (Capie and Webber), **end month**; eligible bills 1975-2005 (Bank of England), **end month**;
  the spliced column: "mixture of month end and month average".
- **Bank Rate (secondary, shown):** M9 column "Bank Rate 1694-1972, Minimum Lending Rate
  1972-1981, ... Bank Rate 2006+", **end month** (CSV id `bank-rate-1694-2015`, or the workbook
  column where the CSV ends).
- **Shares (outcome, step 2 only):** M13 spliced monthly share price index (price only, no
  dividends; three shares to 1824, 681 companies cap-weighted 1825-1866, then spliced indices).
  Not read in step 1.

### Terms (read 2026-12-09 at the lead's request, before any use in this lane; quoted)

Earlier records label this workbook "Open Government Licence v3". **The pages read here do not
say that for this dataset**, so the record uses the website terms below.

- The workbook's own `Disclaimer` sheet (text box, read from the cached copy): "All material
  included herein is intended for general informational purposes only. ... The Bank of England
  makes no representations or warranties as to the accuracy or completeness of the information
  contained herein. ... Any dispute arising out of use of this information database or the Terms
  and Conditions found on the Bank of England's website shall be governed by the laws of
  England". Its front page: "It is hoped the spreadsheet will be of use to students and
  researchers of the UK's economic history"; "the data do not represent official Bank of England
  data or National Statistics"; the dataset was built "based on an initial set of series for
  which the authors were able to obtain permission from the publishers /authors to publish
  online". No licence line anywhere in the workbook (sheets and text boxes searched).
- `www.bankofengland.co.uk/legal` (fetched once 2026-12-09, 80,536 bytes, sha256 aae713af...,
  saved under `<cache>/short-rate-uk-long-1/2026-12-09/`; robots.txt on disk, 2026-12-09 copy:
  `User-agent: *`, only `/boeapps/...`, `/search`, `/forms` and similar paths disallowed, no AI
  agent named): "Unless otherwise stated, the copyright and any other rights in the contents of
  the Resources, including but not limited to images, text and data, are owned by the Governor
  and Company of the Bank of England." "You may (and unless otherwise specifically stated, such
  as in the case of the Rulebook and the Database, ...) download, display or print the Resources
  for personal use or internal use within an individual organisation for non-commercial
  purposes." "The Bank typically grants permission for non-commercial re-use of the Resources,
  particularly in an academic or education context." On the Bank of England Database only:
  "Reproduction of data in the Database is subject to the terms of the UK Open Government
  Licence". The research-datasets page that links the workbook (fetched once, same folder) states
  no licence.
- **Reading:** this lane's use (download once, read locally for non-commercial research, publish
  only our own statistics, never the data) is within "download ... for personal use or internal
  use ... for non-commercial purposes". Free, no account. Whether the source stays named as
  open, or the "OGL v3" label is corrected in earlier records, is the lead's / CoS's call
  (flagged in the hand-back); this lane re-publishes no value.

## As-known construction of the short rate R(m) (fixed here)

1. **Source of each month.** The spliced column's value at month m is matched (equal within
   1e-6) against the source columns of M9 (East India end-quarter, East India April, prime bills
   1824-1939, prime bills 1855-1914, prime bank bills 6 months, prime bank bills 3 months
   1870-1982, eligible bills 1975-2005). A month's source is the matching column (if several
   match, the one that matched the previous month; if none, "unmatched", reported). A **segment**
   is a maximal run of consecutive months with one source; a **splice month** is the first month
   of each segment after the first.
2. **Known when.** Monthly-average and end-month sources: the value of month m is known at the
   end of m. **End-quarter source: only the values of March, June, September and December are
   observations;** R(m) = the latest quarter-end value at or before m. **April-interpolated
   source: only April values are observations;** R(m) = the latest April value at or before m
   (interpolated months are never used: they contain the next April). If a quarter-end or April
   value is missing, R carries the latest observation.
   **Usury ceiling (lead, #579 review; fixed here):** before the Bank Charter Act of 1833 the
   usury laws capped discount rates at 5% (bills of up to three months freed from 1833-08
   `[memory]`), so a rate at the ceiling is censored: the true market rate was at least 5%, and
   a dose built on it understates tightening. **Rule:** a dose month m before 1833-08 whose
   window m-11 .. m holds any R >= 4.95 leaves the gate (one dummy per such row, like the
   splice dummies). Applied to every source alike (the pre-1825 East India bond rates are
   market yields that may not have been capped; the rule does not try to tell). Rows dropped by
   it are counted in step 1. Shown cell: from 1833-08.
3. **Dose D(m) = R(m) minus the mean of R over m-11 .. m**, in percentage points, defined only
   when m-11 .. m all lie in **one segment**. **Splice-month dummies:** every month whose
   twelve-month window straddles a splice gets its own dummy, i.e. that row leaves the gate (one
   dummy per affected month; a level jump between sources then never enters the dose). The
   number of such rows is reported in step 1.
4. Bank Rate variant: the same with Bank Rate's end-month value (one source; no splice dummies
   unless the column's own notes show a break).

## The gate (step 2, fixed now; run only after the lead's go)

- **Rows:** dose months m from **1781-01 to 2005-10** (outcome month m+2 <= 2005-12, the short
  rate's last year; 1781 is ideas-hunt-9's start, fixed there before any number), every variable
  present, D(m) defined (step 3 above).
- **Outcome y(m)** = the share index's simple return of month **m+2** (one month skipped: the
  index is stale, lag-1 autocorrelation +0.25 / +0.50 / +0.23 in its three source periods,
  insure-1709-1) **minus R(m+2) / 12**, in % a month (excess over the as-known prime-paper rate).
- **Controls (known at the end of m):** c1 = share return of m; c12 = share log return over m-11
  .. m; lvl = ln(1 + R(m) / 100) (separates "tightening" from "high rates" and takes out the
  mechanical part of the bill rate in the excess return, about R(m+2)/12); constant.
- **Statistic:** OLS slope b of y on D with the controls; **Newey-West t, Bartlett, 12 lags**
  (the dose is persistent and the index stale; 12 is fixed, not chosen). Predicted b < 0.
- **Placebos:** (1) earlier-dose calendars D(m - k), k = 25, 27, ..., 103 (40), controls at m,
  rows where D(m - k) does not exist drop from that calendar only; (2) 40 surrogates of D
  (`gatenull2.surrogate_doses`, IAAFT if the end gap / SD > 1, else phase) on the gate rows' D
  in time order (dropped rows removed, the surrogate put back on the same rows), **gating if the
  lag-1 acf of D on the gate rows >= 0.8**, else shown; seed **1311**.
- **Real null at the bar:** 20,000 surrogates of D by the same generator (seed 1312), each
  refitted like the true dose; c_real = |the 0.10 / N quantile of their t| on the predicted side
  (N = the mechanisms on `main` at step 2; 150 now, z 3.209).
- **Rule (b):** out of scope (no gate row after 2009; a 1-month outcome). #284 does not apply
  (single series).

### Step-2 decision rule (fixed now)

- **Kill-only pass (all):** b < 0; NW t <= -2; rank of t <= 2 of 41 among the earlier-dose
  calendars (most negative = 1); rank <= 2 of 41 among the surrogates when gating.
- **Bar reading, printed beside the verdict:** t <= -c*, c* = the larger of c_synth (this card's
  step-1 simulated null critical value of the Gaussian cell) and c_real (R1 (b)).
- **Counting either way:** +1 gate under `fed-hiking`; by the re-test rule a pass is **only a
  kill-only pass**, even at the bar, and needs its own replication on untouched data before
  anything else (the lead names it). **Fail (any kill-only condition missed): dead**; no re-run
  on another window, dose form, horizon, lag, control set or rate column.

### The unseen part

The papers above used US data from 1952-1959 on and international data from about 1956 (UK
samples in Ang and Bekaert and Conover et al. are post-war) `[memory]`. **Also seen (lead, from
the #579 review):** Stuart (2022), "Stock return predictability before the First World War"
(IRENE working paper 22-02), used this same Bank of England prime short-term rate to predict UK
monthly returns 1876-1913, with a negative and significant coefficient. **Unseen part: dose
months 1781-01 .. 1875-12 and 1914-01 .. 1951-12** (about 133 years). It is a shown cell (its b, t and rank), with its own step-1 power;
it never changes the verdict, and a pass whose unseen-part t is not negative is reported as
resting on seen years.

### Shown cells (fixed here; never gating)

1. Unseen part (1781-1875 and 1914-1951); seen part (1876-1913 and 1952-2005).
2. From 1825-01 (bill-rate era, monthly data only); from 1833-08 (after the usury ceiling).
3. Without the suspension years (dose and outcome months in 1797-03 .. 1821-05 and 1914-08 ..
   1925-04 dropped).
4. No controls; without lvl.
5. Price return outcome (no R/12 subtracted), all controls.
6. No skip (outcome month m+1).
7. NW lags 2 and 24.
8. **Bank Rate variant (stated secondary):** dose = Bank Rate at the end of m minus its mean over
   m-11 .. m, dose months 1845-01 .. 2016-10 (after the 1844 Act; Bank Rate was pinned by the
   usury laws before about 1833), outcome = share return of m+2 minus Bank Rate(m+2)/12, controls
   c1, c12, ln(1 + Bank Rate(m)/100). Reported beside the verdict; never changes it.

## Step 1 (dose only; after this card is pushed)

- **Dose properties:** each segment's source, first and last month and length; the splice
  months; the rows dropped by the splice dummies; the as-known rule's effect (how many months
  carry a quarter-end or April value); coverage of the gate rows; D's SD and lag-1/lag-12 acf
  per era and on the gate rows; the end gap and the surrogate family. The same for Bank Rate.
- **Power** (`research/lib/shortrateuklong1.py`, synthetic outcomes only, never a share
  return): the true dose grid (NaN on dropped rows) through `powercalib1`'s engine (ppy 12, NW
  12 lags, constant only). Pooled IR planted at 0.15 / 0.30 / 0.50 by both readings (mean t /
  sqrt(years); the direct annualised Sharpe of the position D~(m) x y(m)); 2,000 planted draws
  and **100,000 null draws** per cell for the design's own critical value at 0.10 / 150. Noise
  cells: Gaussian; Student-t(4) (fat monthly tails); slow20 (20% of the variance in a slow AR(1)
  part, annual autocorrelation 0.5, about the stale index's lag-1). **Guard figure = the lowest
  power at pooled IR 0.30 over the three cells and the two readings.** Reported also: the
  analytic Phi(0.30 sqrt(years) - c), the unseen part, the from-1825 cell and the Bank Rate
  variant. The guard is judged on the full span; the unseen part's simulated power is
  reported beside it (lead). **IR is per year (annualised)** throughout. Controls c1 and c12 are not modelled (they involve the outcome); the dose is
  residualised on lvl and the constant before the plant.
- **`fed-hiking`'s earlier gates on the same yardstick, same method:** (a) W126 (BIS policy
  rates, 57 JKP markets, hike flag, dose months 1996-01 .. 2025-09, country and month effects,
  DK 12 lags; the dose-side grid as W126's step 1 built it, no return read), both readings,
  lower one taken; (b) the strategy tests (train 1994-2025 and the robustness sets, deep-1's
  1962-2025), as W126's card proxied them: the hike flag on BIS's US monthly rate over each span,
  one series. **Best earlier = the largest of these.** Guard: lowest new figure >= 0.70 AND >= 2 x
  best earlier.
- **Record:** `research/short-rate-uk-long-1.md` (step 1), `results/short-rate-uk-long-1-step1.md`,
  one `note` row in `tries.md` (no try, no gate yet). Then stop for the lead's go.

## Limits named in advance

- Price-only share index (no dividends): the dividend yield's slow variation is not in y; a
  small, slow omission for a one-month timing slope.
- The usury ceiling before 1833: rows near it leave the gate (above), so censoring cannot bias
  the dose; the cost is fewer pre-1833 rows.
- Pre-1824 rates are East India bond yields (6-month), not bills; the as-known rule makes the
  1797-1824 dose change once a year (from April values only). Shown cell 2 drops them.
- The 1824-1857 prime-bill rates come from one discount house's records given to a Select
  Committee in 1857: the market quoted such rates daily, so the dose is taken as public at the
  end of the month, but the published series itself was compiled later.
- War, suspensions of convertibility and the 1932-1951 cheap-money years (near-constant rates)
  are regimes; shown cell 3.
- Literature signs are `[memory]` or `[search snippet]`, not read in full text.

## Counting

+1 gate (W131) under `fed-hiking`'s mechanism if step 2 runs, whatever it finds; no new
mechanism. Step 1 adds no gate and no try (one `note` row). Counts carried in (`main` 9c9207be,
`ledgerconsistency1.py`): **150 mechanisms, 30 tested, 132 gates, ten kill-only passes; bar 0.10
/ 150 = 0.000667, z 3.209.**

## Amendment A (2026-12-09, step 1, after dose-side coverage only; no outcome read)

The source match of rule 1 left the spliced column's months between the East India end-quarter
observations unmatched (the column fills them; 638 months in 1718-1797), so every quarter would
have been its own segment. **Reading added:** an unmatched run bounded on both sides by months of
one source belongs to that source (filled months, never observations under rule 2). Only the
end-quarter era is affected; its as-known R is unchanged by this (it used quarter-end values
only). The run after 2005-07 matches the euro-commercial-paper column 12 (2005-08 .. 2013-04;
added to the match list), so the gate's last three dose months leave by the splice dummies and the
gate rows end at 2005-07. Nothing else changed.

## Amendment B (2026-12-09, CoS ruling labelled 23:40 UTC, relayed by the lead; before any outcome)

Written after the step-1 results above (the guard failed by this card's rule; the untouched
leg's Gaussian-cell power, 40.2%, was already shown) and before the computation below.

1. **Terms, corrected wording** (replaces the "Reading" of the Terms section): the Bank of
   England's "A millennium of macroeconomic data" v3.1 is **free to download; the publisher's
   website terms allow personal or internal non-commercial use; reuse or republication needs
   permission; third-party series inside it (the share index from 1962-05) remain their
   owners'.** It is **not** under the Open Government Licence (the BoE legal page, read
   2026-12-09, states that licence for its Database only; quotes in the Terms section above).
   No row, rebuilt copy or derived series of it goes in any public file (no chart, no per-year
   table); only our own statistics.
2. **A gate may run only if the guard is met on the UNTOUCHED leg alone**, "seen" decided
   generously: any published paper's sample counts as seen. Seen: 1876-1913 (Stuart 2022, this
   rate on UK monthly returns) and 1952-2005 (the post-war papers named above). **Untouched leg:
   dose months 1781-01 .. 1875-12 and 1914-01 .. 1951-12.** Guard figure on it: the lowest power
   at pooled IR 0.30 over this card's three noise cells and both readings, against its own
   simulated null critical value (100,000 draws). If it is below 0.70, **the lane stops at step
   1** (lead's choice tonight: no replication run).
3. **Third-party share index.** The outcome's share index rests on a third party's index from
   1962-05 (the workbook's own note); outcome months from 1962-05 on (dose months from 1962-03)
   rest on it. **Pre-registered beside the full sample** (if a gate ever runs): the same
   statistic, controls and placebos on the gate rows whose outcome month m+2 is before 1962-05
   (dose months 1781-01 .. 1962-02). Its dose-only power is shown in step 1.

## Outcome of amendment B (2026-12-09, recorded 2026-12-15; no new number)

The untouched leg's guard figure is **14.3%** (record, "Amendment B result"): below 0.70, so by
rule 2 above **the lane stops at step 1**. No outcome was read, no replication run, no gate ran;
**W131 is released**. Counts unchanged. The full-span figure (40.4%) failed the guard too.

Note (2026-12-15, review of #586; the amendment above is not edited): amendment A was committed
together with the step-1 power results (b605d17d, 23:26 UTC), not before them, as the record
already says ("amendment A with the results"). It changes dose-side segment matching only; no
outcome was read and no verdict depends on it.
