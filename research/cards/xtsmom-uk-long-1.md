# Card xtsmom-uk-long-1: cross-asset time-series momentum on UK shares and consols, 1755-2016 (re-test of `xtsmom`; step 1)

Lane `xtsmom-uk-long-1` (2026-12-09, UTC). **Written and pushed before any number of this test is
computed.** Step 1 only: this card, the dose's own properties (coverage, persistence, splices) and
dose-only power by simulation (`research/lib/powercalib1.design_power`, synthetic outcomes only).
**No share or consol return is read against the dose at step 1**: no regression, correlation, plot
or summary of any later return beside the dose. Step 2 (the outcome) runs only after the lead's go.

Known before the card: ideas-hunt-9 (#579, rank 1) and its analytic power arithmetic (0.95 at pooled
IR 0.30 on 262 years, 0.90 on 1755-1979); the earlier `xtsmom` card and its recorded result
(`cards/xtsmom.md`, `results/xtsmom.md`: a long-only stock-slot gate on the US 10-year bond's trend,
1994-2025 and the index set from 1962, no gate, failed train; the bond-up minus bond-down spread on
the S&P 500 index was +21.5 bps a day, t 2.2, in 1980-1993 and near zero after 1994); the workbook
notes of M9, M10 and M13 (sources and timing, read below); the first and last year of each series
in the cached monthly CSV. No value of any series has been looked at by this lane.

**Counting (the lead's rulings, 2026-12-09).** A **re-test of `xtsmom`** under the re-test rule
(`docs/DECISIONS.md`, 2026-12-09, as amended by CoS ruling R1): +1 gate in N whatever it finds,
no new mechanism; a pass is only a kill-only pass and needs its own replication on untouched data.
F1 is read with the **risk-appetite** reading (accepted by the lead): gains in the safe asset lower
the price of risk, so equity returns follow; a premium-state reading, not an announced inefficiency.
**Gate id W130**, reserved by the lead for step 2. Counts on `main` at the branch point (4ddf76ab,
`ledgerconsistency1`): 150 mechanisms, 30 tested, 132 gates, ten kill-only passes; bar
p < 0.10 / 150 = 0.000667, one-sided z = 3.209. Step 2 uses the bar on `main` on the day it runs.

## Claim

Pitkajarvi, Suominen and Vaittinen, "Cross-asset signals and time series momentum", JFE 136(1),
2020, 63-85 (DOI 10.1016/j.jfineco.2019.02.011): in 20 developed markets, about 1980-2016, **the
past 12-month bond return predicts the next month's equity return with a positive sign, and the
past 12-month equity return predicts the next month's bond return with a negative sign.** Read
again 2026-12-09 in search summaries only (the authors' repository records and a university news
page): the signs, the 20 countries and the slow-moving-capital reading are confirmed; one summary
says results are similar with volatility-scaled signals. The exact regression form was not read
(the full text and the working paper refuse automated reading, as `cards/xtsmom.md` found); the
look-back of 12 months, the one-month hold and excess returns are from the earlier card's
secondary summary. The one-month skip is **this card's** choice (stale-price defence), not the
paper's.

## Data (open, on disk, no fetch)

Bank of England, "A millennium of macroeconomic data" v3.1 (licence wording corrected by amendment 2:
free to download; the publisher's website terms allow personal or internal non-commercial use;
reuse or republication needs permission; third-party series inside it, the share index from
1962-05, remain their owners'; open in our sense, CoS ruling 2026-12-09): the monthly long CSV `<cache_root>/jst-autocorr-2/boe/monthly.csv` (series
values) and the workbook `<cache_root>/insure-1709-1/boe/millennium.xlsx` (notes and source columns,
for splice identification only). Read with `python -I`; nothing committed.

- **Shares:** `spliced-monthly-share-price-index-weighted-by-market` (M13 spliced column; price
  index, no dividends). Sources per the M13 notes: Neal 1709-1824 (three shares, unweighted, end
  month), Acheson et al. 1825-1870 (681 companies, cap-weighted, end month), Smith and Horne
  1867-1914 (end month), a London and Cambridge Economic Service index (one column is
  "interpolated annual observations"), Banker's Magazine indices 1896-1956, Morgan 1914-1925
  ("around 20th of the month"), the Actuaries' index ("last Tuesday of each month"), then the
  FT/FTSE All-Share. Which source the spliced column follows in which month is identified after
  this card by matching its monthly change to each source column (tolerance 1e-6, as
  insure-1709-1 did).
- **Consols:** `long-term-consols-yield-1753-2015-corrected-for-goschen-s` (M10 spliced column,
  "mixture of end months and averages"). Sources per the M10 notes: Neal 1753-1823 (end month),
  Odlyzko 1823-1860 (last week of month; a weekly-average version also listed), publisher D
  1840-1888 (timing as listed), Klovland 1870-1914 corrected for Goschen's conversion (last Friday
  of month), Capie and Webber (mixture of end month and averages), the 2.5% consols (monthly
  average; redeemed 2015). Splices identified the same way.
- **Cash:** `spliced-series-for-discount-rate-on-prime-short-term-paper` (M9; per the notes
  1718-2005); where it is missing, `bank-rate-1694-2015` (the official rate) is used. Fixed now.

## Construction (all as known at the end of month m)

- Monthly excess log returns. Shares: r_E(m) = ln(P(m) / P(m-1)) - ln(1 + c(m-1) / 1200).
  Consols, as a perpetuity priced from its yield y (% a year): r_B(m) = ln(y(m-1) / y(m) +
  y(m-1) / 1200) - ln(1 + c(m-1) / 1200) (the coupon cancels, so conversions change nothing in
  the formula; the callable consol after 1888 is a known approximation). c = cash rate, % a year.
  A missing level breaks the return; nothing is interpolated by this lane.
- As-known volatility s_i(m): SD of r_i over months m-35..m (at least 24 present).
- **Dose** of leg L at m: the OTHER asset's 12-month excess return in volatility units,
  z12_o(m) = sum_{k=0..11} r_o(m-k) / (s_o(m) x sqrt 12) (all 12 months present).
  Leg E (outcome shares): dose = +z12_B(m). Leg B (outcome consols): dose = **-**z12_E(m) (the
  paper's negative sign, flipped so that both legs predict b > 0).
- **Controls** (F2; per leg, own slopes): the outcome asset's own z12 at m and its own month-m
  return in volatility units r_own(m) / s_own(m).
- **Outcome (step 2 only):** r_L(m+2) / s_L(m), the own asset's excess return in month m+2
  (month m+1 skipped), in units of its as-known volatility.
- **Rows:** (leg, m) where dose, controls and the outcome month's level exist. Any row whose dose
  window, control or outcome month touches a month where the share or consol series follows an
  **interpolated** source (identified after this card) is dropped from every cell. Months in a
  source segment with more than 20% exactly-zero changes are flagged "stale-suspect" and reported
  (kept; the 1826 cell below drops the thin three-share era).

## Statistic (step 2) and its null

- Pooled time-series regression over both legs, one common slope b on the signed dose, leg
  intercepts and leg-specific control slopes; **t = Driscoll-Kraay by month (Bartlett, 12 lags,
  for the overlapping 12-month dose)**; predicted b > 0, one-sided.
- **Simulated null critical value** of this design (dose and controls as entering the fit, i.e.
  the dose residualised on the controls within each leg; synthetic outcomes; at least 100,000
  draws; `design_power(..., null_draws=100000)`), at the bar 1 - 0.10 / 150. Step 1 reports it
  for two noise cells (Gaussian and Student-t 5).
- Step 2 judges against the **largest** of: z 3.209 (or the bar then), this simulated critical
  value (the larger of the two cells), and a real-outcome null critical value at gate time
  (100,000 stationary block-bootstrap resamples of the outcome months, mean block 12, both legs
  resampled together, dose fixed). The protocol's diagnostic lines for a DK panel gate (#284's
  shared-phase S null, kill-only) and the single-series dry-run line (#272, descriptive) are shown.
- Cells shown at step 2 (descriptive, never selectable, never deciding): each leg alone; from
  1826 (the 681-company index on); without war months (outcome months 1793-02..1815-06,
  1914-07..1918-11, 1939-09..1945-08); the unseen part (outcome months to 1979-12); 1980-2016.

## Power (step 1, dose only)

- **Pooled IR** (CoS ruling R1 and the lead's clarification): the per-year Sharpe of the tradable
  portfolio the statistic implies, whose month-t return is the sum over legs of the entering dose
  times the outcome. Two readings, both simulated: (Y) mean t shift / sqrt(years) (the helper's
  `yardstick_ir`) and (S) the direct annualised Sharpe of that portfolio in the synthetic draws.
  The plant per leg is scaled so that each reading equals 0.15 and 0.30; **the guard uses the
  lower of the two powers.**
- Power = share of draws with t at or above the larger of z and the design's own simulated null
  critical value. Noise cells: **primary** Student-t 5 with a common share 0.40 between the legs'
  noise (eg 0.40; leg B's dose is sign-flipped, so this is a positive share-consol co-movement);
  shown beside it: Gaussian eg 0.40, eg 0, the negative co-movement form (unflipped dose, eg 0.40),
  and a slow-noise cell (w_slow 0.2). The guard reads the primary cell; the lowest cell is shown.
  Draws: 2,000 per power cell; seeds fixed. At most 2 processes.
- Spans: full; 1755-1979 (unseen); from 1826; without war months.
- **Earlier best on the same yardstick.** `xtsmom` has no gate; its only test is the survey-3
  strategy test (US, 1994-2025, and the index set from 1962: at most 64 years). Its design is
  simulated with the same helper and readings on a stand-in dose of the same construction: this
  design's dose over the last 64 years (1953-2016), equity leg alone and both legs, and over the
  last 32 years; the **highest** of these powers (at z, without the null correction, the reading
  most generous to the earlier test) is the earlier best.

## Decision rule (step 1 to step 2)

Step 2 may run only if **all** hold, computed and pushed before any outcome number: (1) power at
pooled IR 0.30, primary cell, lower reading, against max(z, simulated null critical value) is at
least **0.70** on the full span; (2) it is at least **twice** the earlier best above; (3) the lead
gives the go. If (1) or (2) fails, the lane stops at step 1 with a note row and no gate. Step 2
then runs the statistic above once; t at or above the critical value is a kill-only pass of a
re-test (W130), +1 gate in N either way, and needs replication on untouched data before anything
else (no untouched long UK series is known; a replication would need another country's long
open series).

## Risks (fixed before numbers)

- Stale or averaged prices: the three-share index before 1825 and averaged consol sources; the
  one-month skip removes a one-month lead-lag artefact, not a longer one. The 1826 cell shows it.
- Price-only share index: dividends are a slow level shift, absorbed by the leg intercept.
- War episodes, when bonds and shares fell together: the no-war cell shows them.
- Consol callability and conversions after 1888: the yield-priced perpetuity is an approximation.
- My guess before any number: power above 0.70 on the full span; at step 2, a small positive
  slope with t below the bar (the paper's effect was "modest" in the UK).

## Amendment 1 (2026-12-09, about 23:50 UTC; before any number of this lane, after the lead's review notes on #579)

- **Earlier reads of these series, disclosed.** `insure-1709-1` read own-asset `tsmom12` outcomes
  on these exact UK share (1709-1866) and consol series; `insure-bonds-1` read consols 1867-1926
  (own-asset trend, no gates). Neither lined up one asset's past return with the other's later
  return, but both saw how these series' own past returns relate to their own later returns. The
  card already controls for the outcome asset's own past 12-month return (and its month-m
  return); that stays.
- **Possible prior.** Geczy and Samonov ("215 Years of Global Multi-Asset Momentum: 1800-2014",
  SSRN 2015; FAJ 2016 as "Two Centuries of Price-Return Momentum") used long country equity and
  government bond series from 1800. Search summaries describe only own-return and across-asset-class
  momentum (ranking whole asset classes by their own past return), not a bond-to-equity signal;
  the full text was not read (SSRN refuses automated reading). Unverified either way, so the record
  reports, beside the full-span guard, the unseen-part power on **1755-1979** and on **1755-1799**
  (outcome months to 1799-12: the part no known long-history paper covered). The guard stays on the
  full span, as the card says.
- **Values from the publisher's own workbook.** Series values (spliced share index M13, spliced
  consol yield M10, spliced prime-paper rate and Bank Rate M9) are read from the Bank of England
  workbook on disk; the cached CSV (a mirror) is only a cross-check, reported as months that
  differ. The publisher's terms are read and quoted in the record before any number.
- **R1 reading confirmed by the CoS:** pooled IR = the direct per-period (annualised) Sharpe of the
  implied portfolio; both readings simulated; the guard uses the lower power.

## Amendment 2 (2026-12-09, after the step-1 numbers; CoS ruling and the lead's decision, about 23:40 UTC)

- **Licence wording corrected.** The workbook is not under the Open Government Licence (that
  sentence on the publisher's legal page covers its statistical database). It is free to download;
  the publisher's website terms allow personal or internal non-commercial use; reuse or
  republication needs permission; third-party series inside it (the share index from 1962-05)
  remain their owners'. The CoS rules it **open in our sense**; only our own statistics go public
  (no series, per-year tables or charts). Terms quoted and dated in the record. The Data line
  above was corrected in place to this wording; nothing else in the card changed.
- **Untouched-leg rule (CoS).** A gate runs only if the guard is met on the untouched leg alone,
  with "seen" decided generously: Geczy and Samonov's 1800-2014 sample counts as seen, so the
  untouched leg is 1755-1799, whose dose-only power at pooled IR 0.30 is 0.06 (record).
- **Lead's decision: the lane STOPS at step 1.** No step 2, no replication run; **W130 is
  released**. No outcome was read.
