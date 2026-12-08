# wide-39: inflation uncertainty across countries; W66 fails (DK t -1.59, wrong sign)

Lane `wide-39` (WIDER), 2026-12-02 (UTC, from about 21:40). Follow-up 1 of infl-memory-xc-1
(#281, W63): Wright's (2011) own dose is inflation *uncertainty*, not persistence. Branch
`wide-39` (from `main` be25dbe), PR into `main`. Research only: fake money, keyless cached data
(no new download, 0 bytes), no change to the gym, the daily runner or the live strategies. Train
only: no return after 2025-09 and no CPI after 2025-09.

- Card [`cards/wide-39.md`](cards/wide-39.md), pushed before any number (c69f1ca, 21:45:30
  UTC; header time then corrected to the commit clock, no rule text changed).
- Code `research/lib/wide39.py` (imports `inflmemxc1`'s loaders, outcome, rows, fit and nulls
  unchanged) and offline tests `tests/test_wide39.py` (5) pushed before the first run (120c05d,
  21:47:34 UTC). Then one dry run (counts, acf, regime lines) and the one real run, no code
  change in between.
- Output [`results/inflation-uncertainty-xc.md`](results/inflation-uncertainty-xc.md)
  (statistics only).

## Question and earlier work

Is a country's 10-year bond's twelve-month excess over local bills, relative to the other
countries' bonds, higher after its monthly inflation has been harder to forecast than theirs?
Dose: ln of the residual SD of an AR(4) (with constant) of W60's trailing-seasonally-adjusted
monthly BIS CPI inflation over the last 120 months, minus its own past 60-month mean, demeaned
across JP, GB, CH, CA, DE, SE, NO by month. Everything else is W63's: outcome months m+3..m+14,
controls own relative excess 12/36 months, country dummies, DK by month 18 lags, rows
1991-01..2024-07, W63's stale rule, shifted calendars k = 25..103 months, 40 IAAFT surrogates per
country (gating when the pooled acf of D is at least 0.8). Predicted b > 0. Gate **W66**.

Earlier work found by the search: **W24 `inflation-disagreement`** (wide-12) already tested the
same claim on the US (SPF 10-year CPI forecast dispersion against TLT/IEF next quarter, t -0.75,
dead), and W60/W63 tested inflation *persistence* (dead). This lane's dose is the scale of the
unpredictable part of inflation, which persistence measures (DFA exponent, AR sum) leave out;
it is a model-based uncertainty, cross-country and relative, at twelve months. **Count: under
W24's mechanism** (a second dose; the brief's "new mechanism if distinct from W60" does not
apply because W24 counted inflation uncertainty already).

## Dry run

Same rows as W63 (the stale rule is unchanged): 2,461 gate rows; DE 267 and NO 191 of about
400. **Pooled within-country lag-1 acf of D 0.966**, so the IAAFT family gates (unlike W63's
0.69). D's SD 0.077 (in ln units; a factor of about 1.08 in the residual SD); the residual SD
averages 0.30% a month on the gate rows (ln SD 0.22 across rows). Single-series regime check
(descriptive): CA flagged on the easy side (dose fell after 2008 with the outcome); GB, JP, SE,
NO and CH have the dose rising after 2008 while local excess fell (favours b < 0).

## Result: fails

**b -6.24% over twelve months per unit of D (-0.48% per SD of 0.077), DK t -1.59 against a
predicted b > 0; rank of t 40 of 41 earlier-dose calendars and 36 of 41 IAAFT surrogates (both
gating). Dead; R66 not run.**

**Shared-phase null of the own dose** (panel-dk-size-1's proposal 3, re-implemented here as
`wide39.shared_phase` because #284 is not on `main`; 1,000 draws, descriptive): the true t
-1.59 sits at the **7.0th percentile**; P(|t| >= 2) **6.2%**, 95% |t| 2.11, mean t -0.07. So for
this dose and outcome the DK t is close to its nominal size, unlike W53 (33.0%) and W56 (35.3%),
and the t is on the wrong side of an unremarkable null.

| Cell (% over twelve months per unit of D) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | **-6.236** | **-1.59** | **2461** |
| No controls | -5.488 | -1.75 | 2461 |
| + term spread (10y - 3m, m+1), demeaned | -6.124 | -1.59 | 2461 |
| + 12-month CPI inflation, demeaned | -4.760 | -1.36 | 2461 |
| + W63's DFA dose | -6.060 | -1.60 | 2461 |
| Level dose u(m), demeaned | -0.712 | -0.40 | 2461 |
| No stale rule | -1.455 | -0.38 | 2809 |
| Twelve-month forecast error (u12) | -3.482 | -1.60 | 2809 |
| Horizon 6 months (DK 9) | -3.283 | -1.59 | 2462 |
| Rows 1991-01 .. 2007-12 | +0.350 | +0.06 | 1181 |
| Rows 2008-01 .. 2024-07 | -12.776 | -3.32 | 1280 |
| Without rows 2020-01 .. 2023-12 | -1.972 | -0.48 | 2125 |
| Without DE and JP rows from 2020-01 (rebasing) | -6.365 | -1.47 | 2351 |
| Absolute: local excess, own dose not demeaned, dummies | -11.952 | -2.18 | 2461 |
| With the US (8 countries) | -2.467 | -0.74 | 2864 |
| Fama-MacBeth (monthly slopes, NW 12; 403 months) | -3.815 | -1.39 | - |

Per country (local excess on the own dose, constant, NW 18): CA +0.46, CH +2.92, DE -3.52,
GB -1.10, JP -1.48, NO -2.36, SE -2.19 (t). Single-series NW t's on a slow dose are not
calibrated (W60, panel-cycle-1); the signs are mixed.

Nulls (t): shifted SD 0.85, median +0.18, 5/95% -1.58/+0.95, extremes -1.65/+1.07, none past
|2|; IAAFT SD 1.17, median +0.09, 5/95% -2.00/+1.65, 8% past |2|.

**Panel diagnostic** (`panelnull.diagnostic_block`, descriptive): drop Japan 1990-98 gives t
-1.30 (2,379 rows; shifted median +0.36). The near shifts (k 25-33) have within-country rho_k
+0.49 to +0.35 and t_k -1.06 to -0.41: echoes of the true negative t, decaying with rho_k. The
far shifts k 89-103 (t_k -0.77 to -1.65) have rho_k -0.07 to -0.13: not echoes (an echo of a
negative t through a negative rho_k would be positive). Full table in the output.

Reading (no rule): no sign of an inflation-uncertainty premium across these countries; the
slope is on the wrong side in every pooled cell except the 1991-2007 half (t +0.06), which is flat (per country CA and CH are positive, CH t +2.92).
The negative side sits in 2008-2024 (t -3.32) and mostly in 2020-2023 (without those rows t
-0.48): countries whose inflation became harder to forecast in the 2021-2023 surge saw their
bonds do worse than the others', the same pattern that turned W60 and W63 negative. That is a
post hoc reading on one episode; with rank 40 of 41 and the 7th percentile it is not a finding
either way. The dose is not the inflation level (+ 12-month inflation t -1.36) nor W63's
persistence (correlation +0.16; with the DFA dose as a control t -1.60). Without the stale rule
(DE and NO keep their low-inflation windows) the slope shrinks to t -0.38; the twelve-month
forecast-error dose, which the index rounding barely touches, gives t -1.60 on those same 2,809
rows. Wright's (2011) result is about yield-curve term-premium estimates in levels; in realised
relative bond excess returns over a year this panel shows none, as W24 showed none in US ETF
returns.

Do not redo: inflation uncertainty (AR residual SD, rolling twelve-month forecast-error RMS,
or survey dispersion, W24) as a term-premium dose on bond excess returns, US or this
cross-country panel, at three or twelve months.

## Guess against result

The card guessed t between -2 and +2 with middle ranks (**t right, ranks wrong**: 40/41 and
36/41, the wrong tail), a shared-phase P(|t| >= 2) of 15-35% (**wrong**: 6.2%), pass 2% (failed).

## Caveats

- CPI is today's BIS vintage (not seasonally adjusted). DE's rebasing (2023) revised months
  from 2020 and JP's (2021) revised 2020-2021, so every DE and JP row from 2020-01 has revised
  months in its window; dropping those rows gives t -1.47 (shown). Other countries' rebasings
  were not checked.
- National indices are rounded to 0.1, so monthly changes are quantized; the rounding adds
  noise variance that is largest in low-inflation and early windows. The stale rule removed the
  worst windows (and cut DE and NO to 267 and 191 rows); the rounding-robust twelve-month dose
  agrees in sign (t -1.60).
- Outcome: publisher A monthly-average yields (smoothed, half a month late; the one-month gap removes
  the overlap), 2025-11-10 vintage; the 3-month rate is interbank or call money (publisher B T-bill or
  discount rate in early years).
- The outcome panel was seen in W63 (against the DFA dose); only its relation to this dose was
  new. Seven countries under common inflation targeting after 1991; power is limited (about 205
  non-overlapping country-years, 2,461 / 12).
- Pre-1991 stretches with only one country defined give D = 0 (demeaned over one country) in
  the dose and so in the null grids (the IAAFT and shared-phase surrogates are built from the
  whole defined dose, as in W63 and #284); this touches only the nulls, which are imported or
  descriptive, not the gate rows.
- The shared-phase null is a re-implementation of panel-dk-size-1's S (#284, in review), tested
  offline for its two defining properties (values kept per country, one phase per frequency for
  all countries); a review of #284 could change the method.

## Count

W66 counts under W24's mechanism (`inflation-disagreement`; a second dose): **126 mechanisms,
29 tested by a strategy, none passed; 64 gates, four kill-only
passes (W32, W36, W45, W53), each killed by its replication; family bar p < 0.10 / 126 =
0.0008.**

## Data size

No new download (0 bytes): BIS CPI (data-long-4), publisher A long and short rates via P8 vintage
(data-long-3), through `inflmemxc1.load()`. Runtime about 10 seconds (1,000 shared-phase fits
included).
