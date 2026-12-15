# Card smooth-screen-1: a smoothing, averaging, interpolation and staleness screen of every historical price series

Lane `smooth-screen-1` (DEEPER, data quality), written 2026-12-02 ~12:20 UTC, **before any
statistic of this lane was computed**. Descriptive: no rule is run, nothing is selected or
tuned, no gate id is taken, no rerun of any past result. Research only, fake money, cached
keyless data only (no new download).

## Why

rail-1 (PR #242) found that the cached publisher D railroad file US railroad stock price index, smoothed (P15 b) is Macaulay's two-sided
graduated curve (lag-1 acf of monthly log changes +0.96, against +0.26..0.40 for raw averaged
indices, Schwert 1990). A two-sided smoother puts later prices into each month: any trend
result on it would carry look-ahead. Earlier records found averaging or unexplained
autocorrelation one series at a time (data-long-2: Shiller 10-year yield interpolated before 1953-04,
datahub gold a monthly average and one annual value repeated before 1960; data-long-3: publisher A
long rates and the 10-year yield are monthly averages; stale-checks-1 #220: Shiller/Cowles 1885-1925 acf
+0.250 against Schwert's month-end Dow +0.015; jst-autocorr-1/2 #192 #204: early JST annual
equity acf +0.14..0.19 of unknown origin; insure-1709-1: BoE shares +0.25..+0.50 by source
period; insure-bonds-1: Norway 1822-1842 bonds 23% unchanged-yield months). There is no single
table. This lane builds one, with the same statistics and the same thresholds for every series.

**Known before writing (disclosed):** only the numbers quoted above, from those records. No
statistic of this lane has been computed on any series.

## Inventory (fixed now; later additions allowed only with a dated note, no series dropped)

Every historical price, return, yield or exchange-rate series that a scored result used or that
sits in the local cache (`~/data/grimstrade` or the `GRIMSTRADE_DATA` / `macro.local.json` root),
at its native frequency, by source period where a record names one:

1. **Shiller `ie_data.xls`** (cache of 2026-11-12): stock price P 1871-01..1925-12 (Cowles
   high-low averages) and 1926-01..end (monthly average of daily S&P closes); P+D/12 total
   return; 10-year long rate 1871-01..1953-03 (interpolated per data-long-2) and 1953-04..end;
   Shiller's monthly bond return column if present.
2. **Schwert (1990) Dow Jones month-end composite**, 1885-1925 (stale-checks-1's transcription):
   the point-sampled reference for item 1 and item 3.
3. **publisher D ch. XI files cached by e4-indep-1**: US railroad stock price index, smoothed (P15 b) (US railroads, Macaulay),
   US common stock index (P15 e), GB industrial share index segments (P15 f, g, h) (GB), DE stock price indices (P15 i, j) (DE), FR stock price index (P15 k), US all-common-stock index (P15 l) (FR): whole span and the part
   before 1927-07 that e4-indep-1 / ownvol-indep-1 scored.
4. **Bank of England "millennium" monthly sheet** (insure-1709-1 / jst-autocorr-2 caches):
   spliced share index (by insure-1709-1's source periods), consol yield (Neal to 1823, after),
   USD/GBP, and any other monthly price series in the sheet that a record used.
5. **Norges Bank HMS**: stock index 1914-2001 (total), government bond yields 1820-, exchange
   rates 1819- (end of month to 1914, monthly averages after, per data-wide-2): by those periods.
6. **SNB historical capital-market series**: equity index 1924-1968, SBC index 1959-1997, bond
   price index 1943-1981.
7. **AQR "Commodities for the Long Run"**: equal-weight excess return 1877-02.. (1877-1912 as
   stale-checks-1 (c), and after), plus the spot aggregate if the file has it.
8. **datahub gold monthly**: 1833-1970 and 1971-2025-10.
9. **data-long-3 panel** (`long_x_build.panel()` as pooled-2 scored it, plus raw inputs): US
   bond returns rebuilt from month-end DGS (UST2/5/10/30) and from H.15 RIFLGFCY10_N.M (UST10-avg); GOV10 of 9
   countries (publisher A monthly averages); FX of 9 currencies (month-end H.10 spot; EUR before 1999 =
   monthly-average mark); 12 BLS PPI indices (mid-month point prices); WTI monthly average and
   daily WTI.
10. **data-long-4**: publisher A share price indices (MEI SPASTT01; P8 copy; monthly averages);
    French international country market returns (month-end), 21 countries.
11. **Ken French US**: monthly market (Mkt-RF + RF) 1926-07..; monthly 10/30/49 industries;
    daily 10 industries and 30 industries; daily market.
12. **Yahoo daily** index and ETF closes in the cache (`yahoo-1d/2026-11-12`, insure-2's 21
    country indices, data-long-3 validation ETFs): daily, and month-end.
13. **Damodaran `histretSP.xls`**, annual: S&P TR, T-bill, T-bond, Baa, real estate, gold.
14. **JST R6 annual** (data-long-4's copy), 18 countries: `eq_tr`, `eq_capgain`, `bond_tr`,
    `housing_tr`; periods 1871-1965 and 1966-2020.
15. **P1** NYSE 1815-1925  and the St Petersburg / NYSE
    1865-1917 indices: **screen statistics only**, no rule, no fall count (the owner's ruling on
    P1's terms is pending; a data-quality statistic is not a rule test, and it is committed
    only as a summary number). The P1 country indices are not screened here (hundreds of thin
    chained-median series; data-wide-2 already flags stale quotes and jumps there).

Out of scope (stated, not screened): crypto exchange bars (one calendar since 2010, printed
trades, no smoothing question), CPI, dividend yields, policy and short rates (not traded
prices), and event or dose series.

## Statistics (per series x period; no other statistic decides a class)

Changes x_t: log change of the level between consecutive observations (`ln(P_t / P_{t-1})`); for
a yield or rate series, the first difference of the yield; for a return series, `ln(1 + r_t)`.
A missing observation breaks the pair (no change spans a gap). Daily series are screened daily
and also on month-end levels. A period needs 24 changes (annual: 20) to be classed.

1. **acf(1), acf(2)** of demeaned x on consecutive pairs, with a heteroskedasticity-robust 95% CI
   `acf +- 1.96 * sqrt(sum x_t^2 x_{t-k}^2) / sum x_t^2` (Bartlett's `1/sqrt(n)` shown too).
2. **Variance ratio VR(q), q = 2, 3, 6**: Lo-MacKinlay overlapping estimator with bias
   correction, and its heteroskedasticity-robust z*. (Random walk 1; Working averaging
   `1 + 2 * 0.25 * (1 - 1/q)`; a centred moving average of width w far above that.)
3. **Zero share**: share of x exactly 0 (|x| < 1e-12), and the longest run of zeros.
4. **Step share** (interpolation): among t with x_t != 0 and x_{t-1} != 0, the share where the
   level's first difference equals the previous one to within the series' tick (the smallest
   positive gap between distinct levels, times 1.001) or 1e-9 relative. Baseline: the same
   share after a fixed-seed shuffle of the changes (seed 0); reported side by side.
5. **Working signature**: Working (1960) gives acf(1) = (m^2 - 1) / (2 (2 m^2 + 1)) -> 0.25 for
   an average of m points of a random walk, with acf(2) = 0. "Working-consistent" = 0.25 inside
   acf(1)'s 95% CI and 0 outside it.
6. **Reference overlap** (where a point-sampled or other reference overlaps, same frequency,
   common periods): corr(x_t, ref_{t+k}) for k = -1, 0, +1. **Lead** = corr(x_t, ref_{t+1}) (the
   series moves before the reference: what a two-sided smoother gives); **lag** = corr(x_{t+1},
   ref_t) (the series follows the reference: trailing averaging or stale prices). CI 1.96/sqrt(n).
   Pairs fixed now: Shiller P and Cowles era vs Schwert Dow (1885-1925); Shiller P vs French
   market (1926-07..); US railroad stock price index, smoothed (P15 b) vs Schwert Dow and vs Shiller; GB publisher D vs BoE share index; datahub
   gold vs GLD month-end (2004-12..); H.15 RIFLGFCY10_N.M-based UST10-avg vs month-end UST10; publisher A share price
   averages vs French country month-end returns (same country); AQR commodities vs PPI all
   commodities (1913-..); JST US `eq_capgain` vs Shiller December-to-December; JST GB vs BoE
   December-to-December; Norges Bank stocks (annual Dec-Dec) vs JST NO; Yahoo `^GSPC` month-end
   vs French market. A pair is skipped (and said so) if it has under 24 common changes.

## Classes (thresholds fixed now; first match wins; every flag that fires is listed)

1. **Smoothed or interpolated** if any of:
   (a) acf(1) >= 0.50;
   (b) acf(1) >= 0.30 and acf(2) >= 0.20 (persistence beyond lag 1, which within-period
       averaging cannot give: Working's acf(2) is 0);
   (c) VR(6) >= 2.0;
   (d) step share >= 0.25 and >= 3x its shuffled baseline;
   (e) against a point-sampled reference: lead >= 0.20, its CI above 0, and lead >= half of the
       same-period correlation.
2. **Stale** if the zero share >= 0.05, or the longest zero run >= 3 periods (a fixed or
   administered price counts as stale: it carries no market risk).
3. **Mildly averaged (or lagged)** if acf(1) >= 0.10 with its robust CI's lower end >= 0.05, or
   lag >= 0.20 with its CI above 0 against a point-sampled reference. (This class also takes
   non-synchronous or thin-market lags; the record says which mechanism fits where it can.)
4. **Raw** otherwise.

Annual series have SE about 0.1, so most will read raw unless the acf is large: the class says
"not shown to be smoothed", not "clean".

## Past verdicts

For every scored result (a `tries.md` row of kind variant, robustness, gate or a record's
verdict) that used a series in class 1 or 2 in the months it scored, or class 3 with a short
signal or an unadjusted timing statistic: **could its verdict depend on it?**
- **yes, could depend**: the flagged months are scored, the rule reads the series at its own
  frequency, and the result applied no gap at least as long as the smoothing reaches;
- **unlikely**: the flagged months are a small share of a pooled result (share stated), or the
  result already used a gap / an annual aggregate / an AR-preserving null that covers it;
- **no**: flagged months not used.
Which records used which file is found by searching `research/lib/` and the records for the
cache paths and loader calls. **No result is rerun**; every "yes" becomes a follow-up item for
a DEEPER lane.

## Self-check (not a pass/fail of a hypothesis)

The rules must put the known cases where the records put them: US railroad stock price index, smoothed (P15 b) smoothed (1a); Schwert's
Dow raw; Shiller P 1885-1925 mildly averaged and Working-consistent; datahub gold 1833-1970
stale; Shiller 10-year yield before 1953-04 interpolated (1d). If one of them lands elsewhere, the
miss is reported as a weakness of the thresholds; the thresholds are **not** changed after
seeing the table. Offline tests on synthetic series: a random walk gives acf(1) near 0 and
reads raw; a within-period average of a random walk (Working) gives acf(1) near 0.25 and reads
mildly averaged; a centred moving average reads smoothed; a series with repeated values reads
stale; a linear interpolation between sparse points reads interpolated.

## Deliverables

`research/smooth-screen-1.md` (table, flagged series, past verdicts), `research/lib/smoothscreen1.py`
(statistics and classes, no I/O, no project loader), `research/lib/smoothscreen1_run.py` (reads
the cache with the existing parsers, writes `research/results/smooth-screen-1.md` + `.json`),
`tests/test_smoothscreen1.py` (offline, synthetic), `tries.md` rows of kind `note` (one per
source group, not selectable, no strategy try).
