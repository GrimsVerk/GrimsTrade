# Card jst-credit-smooth-1: is the persistence of JST credit to GDP real, or interpolation in the sources?

Lane `jst-credit-smooth-1` (DEEPER, data quality), written 2026-12-02 ~21:55 UTC, **before any
statistic of this lane was computed**. Descriptive: no rule is run, no gate id is taken, no verdict
changes. Research only, fake money, cached keyless data only (new downloads: 0 bytes).

## Why

wide-38 (W65 `fincycle-sync`, PR #286) ran `smoothscreen1` on annual JST R6 credit to GDP
(ln(tloans / gdp), gaps of at most 6 years bridged linearly) in four periods and found 8 of 12
countries `smoothed` in 1950-2017 (CAN, DEU, DNK, FIN, GBR, ITA, SWE, USA; mostly 1985-2017,
acf1 of the log change +0.40 to +0.76). Credit to GDP is a stock over a flow and the post-1985
booms were long, so the persistence may be real; or the JST credit sources may be benchmark
years with annual values interpolated in between. It matters for any JST credit gate and for how
to read R53 (thh) and R54 (tbus).

**Known before writing (disclosed):** only wide-38's screen table and result (quoted above) and
the coverage of the cached files (first and last quarter, row counts), read to fix the data list.
No JST credit value, no BIS value and no statistic was looked at.

## Data (all cached; no new host)

- **JST R6** (`JSTdatasetR6.xlsx`, data-long-4's cache, CC BY-NC-SA 4.0, statistics only):
  `tloans` (bank loans to the non-financial private sector), `thh` (to households), `tbus` (to
  business), `gdp` (nominal). Raw annual values, **no bridging** (gaps stay gaps and are counted
  separately).
- **BIS credit to GDP** via P8 (cached 2026-12-02 by hh-credit-1 and corp-credit-1, latest
  vintage): BIS household credit to GDP, BIS key Q.<cc>.H.A.M.770.A (P8 copy) (households and NPISHs, all lenders, % of GDP, break-adjusted) and
  BIS non-financial corporate credit to GDP, BIS key Q.<cc>.N.A.M.770.A (P8 copy) (non-financial corporations, same). BIS private non-financial = H + N, so the
  tloans comparator is **H + N**; thh compares with H, tbus with N. Concept gap, stated up front:
  JST counts **bank** loans, BIS counts credit **from all lenders** (bonds and non-bank loans too,
  mostly on the corporate side), so levels differ and some divergence in changes is expected.
- **Countries:** the 12 W65 countries (AUS, CAN, CHE, DEU, DNK, FIN, GBR, ITA, JPN, NOR, SWE,
  USA) for tloans, the main question. Shown: thh and tbus for the 17 JST countries with a cached
  BIS series (the 12 plus BEL, ESP, FRA, IRL, NLD; PRT has none), the R53/R54 panel.
- **Annual BIS value:** the **Q4 value** (stock at year end over the four-quarter GDP sum, the
  same timing as JST's year-end stock over calendar-year GDP). Shown: the mean of the four
  quarters. Overlap = years with both, at most 2020 (JST R6 ends 2020).

## Statistics (fixed now)

1. **Linearity (direct interpolation test), JST only, all years.** For each JST series x (tloans,
   thh, tbus, gdp) and three transforms (level x, ln x, and the ratio x/gdp for credit), the
   second difference at year t: D2(t) = z(t+1) - 2 z(t) + z(t-1) (all three years present).
   Year t is **near-linear** in a transform if |D2(t)| <= tol, with tol = 0.001 (0.1%) for ln x,
   and tol = max(0.001 |z(t)|, 2 u) for level and ratio, u the rounding unit of the stored values
   (10^-k, k the most decimal places of that country-series' values, capped at 6; for the ratio,
   u is ignored). A **linear stretch** is a run of at least 2 consecutive near-linear years (same
   transform), so at least 4 points on one line or geometric curve; its years are
   **interpolated years** (the run's two end points, the likely benchmarks, are not). Chance
   baseline, shown beside it: the same statistic on BIS annual Q4 credit to GDP (ratio and ln
   ratio; no level exists) and on JST gdp.
2. **Matched screen.** `smoothscreen1.screen(levels, "price", annual=True)` and `classify` on
   (a) JST tloans/gdp and (b) BIS (H + N) annual Q4, on **the same years** (overlap inside each of
   wide-38's periods 1950-1984 and 1985-2017; whole overlap shown). A period with fewer than 20
   changes is `short` (the screen's rule). Shown: BIS quarterly native screen 1985-2017.
3. **Agreement, per country over the overlap:** corr of levels (both in % of GDP), corr of annual
   log changes, SD ratio of log changes (JST / BIS), corr of JST change(t) with BIS change(t-1)
   and (t+1) (a JST series that averages or lags gives lead/lag correlations near the
   contemporaneous one), and the lag-1 acf of each.

## What counts as what, per country-period (fixed now)

For each of the 12 countries and each wide-38 period (1881-1913, 1914-1949, 1950-1984,
1985-2017), on tloans (any transform), first match wins:

- **interpolated:** at least 25% of the period's years are interpolated years (statistic 1).
- **partly interpolated:** some interpolated years, under 25% (then the rules below still apply
  and are reported beside it).
- **real persistence:** not interpolated; the matched BIS screen is also `smoothed`; and the
  overlap corr of annual log changes is >= 0.6.
- **JST-specific smoothing:** not interpolated; the matched BIS screen has >= 20 changes and is
  `raw` or `mild` while the matched JST screen is `smoothed`.
- **both persistent, series disagree:** BIS also `smoothed`, change corr < 0.6.
- **not smoothed:** neither the matched JST screen nor wide-38's screen is `smoothed`.
- **undetermined:** fewer than 20 overlap changes (no BIS test possible) and not interpolated.

## Consequence for the JST credit gates (fixed now)

A dose row **touches** an interpolated year if any credit value it uses is an interpolated year
of that series (or, for W65, a bridged gap year): R53 x(i,s) = 100 thh/gdp at s minus at s-3
(signal years of its run, outcome 1880-1977); R54 the same with tbus; W65 d(t) = L(t) - L(t-5) of
ln(tloans/gdp) for the 12 countries, dose years 1952-2017 (shown also: the full 1910-2017 input
span). Share of rows that touch: >= 25% **rests on interpolated stretches**, 5-25% **partly**,
< 5% **no**. Listed for every JST credit use found in `research/lib` (grep for tloans, thh,
tbus); W53/W54 use BIS and are out of scope. Descriptive only: no verdict changes, no rerun of a
gate.

## Kill rule / pass

None (descriptive). The lane succeeds if it gives every flagged country-period one label above
and every JST credit gate a touch share. Failure modes stated in advance: the BIS overlap may be
too short before 1985 to label anything but `undetermined` or `interpolated`; a concept gap
(bank vs all lenders) can lower change correlations without any smoothing, so a low correlation
alone is never read as interpolation.

## Outputs

`research/lib/jstcreditsmooth1.py` (pure functions + main), `tests/test_jstcreditsmooth1.py`,
`research/results/jst-credit-smooth.md` (tables), record `research/jst-credit-smooth-1.md`,
note rows in `research/tries.md`, next-steps item 13(b).
