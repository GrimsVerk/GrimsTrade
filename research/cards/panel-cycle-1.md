# Card panel-cycle-1: does the relative-return panel have its own slow cycle that makes shifted nulls lean?

Lane `panel-cycle-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**). No strategy,
no backtest, no gate, no new verdict, no count change, no adoption decision. Lane queue 14(b),
sharpened by wide-34 (#274, "Ideas for next lanes" 3). **Card written and pushed before any
number of this lane is computed.**

## Question

Five cross-country panel gates share hhcredit1's design (100 x twelve-month relative USD log
return after decision quarter d; controls c12/c36 = own relative return over the last 12/36
months; market dummies; Driscoll-Kraay (DK) by quarter, 6 lags; earlier-dose family k = 13..52
quarters). Their shifted families have extreme placebos at long lags with rho_k near 0:

| Gate | Panel | Lean side | Leaning band (from the records, fixed here) |
|---|---|---|---|
| W53 `hh-credit` | 21 markets | negative | k 27-33 |
| W54 `corp-credit` | 21 markets | negative | k 24-37 |
| W55 `house-price` | 21 markets | negative | k 24-41 |
| W56 `house-value` | 18 IHPD markets | negative | k 32-41 |
| W59 `income-growth` | 18 IHPD markets | positive | k 24-27 |

Does the relative-return panel have its own slow cycle (reversal or continuation of relative
returns about 6 and 8-10 years apart) that any slow dose correlated with relative returns
around its own date lines up with? If so, how much of each gate's lean does it explain?

Not redone: gate-null-5 (#259: the lean is ordinary for slow panel doses and size is kept;
the doses have no AR(2) cycle), panel-episodes-1 (#262: Japan 1990-98 carries a third to a
half of W53-W55's leans; W54's band survives the five episodes). This lane asks about the
**outcome's** own dynamics, which neither lane measured: gate-null-5 simulated doses against the
fixed real outcome, panel-episodes-1 dropped named episodes.

## Data

Cached only, no download: French international country returns (USD, `data-long-4/french/
2026-11-24`) and the US from the French factors, through `hhcredit1.load_rets` and
`wide25.excess`; months through 2025-10. Two outcome panels:
- **P21**: relative return over the 21 markets (W53, W54, W55's outcome).
- **P18**: relative return over the 18 IHPD markets (`houseval1.restrict`; W56, W59's outcome).

Doses for Part C rebuilt with the existing loaders (imported, not edited): W53
`gatenull5.load_real`, W54 `gatenull5.load_w54`, W55 `panelepisodes1.load_w55`, W56
`houseval1` (`doses(load_releases())`, rows from d 1985Q3), W59 `wide34`
(`doses(load_rels(), first)`). Each must reproduce its record's true t and shifted median
(to 0.01), or it is reported as not reproduced and left out of Part C.

## Definitions (fixed here)

e(i, m): monthly relative log return of market i (`wide25.excess`); m = last month of quarter d.
y = e summed over m+1 .. m+12 (the gates' outcome); c12 = m-11 .. m; c36 = m-35 .. m.

Lag blocks of the outcome's own past (sums of e):
- **L6** = months m-83 .. m-60 (the two years 5-7 years before d; centre about 6.5 years
  before the outcome window's centre, i.e. about k = 26 quarters).
- **L9** = months m-119 .. m-84 (the three years 7-10 years before d; centre about 9 years,
  k about 36 quarters).

Rows for Parts A and B: every (i, d) with d in 1978Q1 .. 2024Q3 and y, c12, c36, L6, L9 all
defined (so rows need ten years of a market's past; independent of any dose).

## Part A: the primary test (one test, on P21)

Regression A: 100 y ~ L6 + L9 + c12 + c36 + market dummies; DK by quarter, 6 lags (the gates'
statistic, full covariance). **Test: DK Wald chi2(2) on (L6, L9). "Slow cycle found" if
p < 0.05 on P21.** Shown beside it (not part of the test): the same on P18; L6 alone, L9 alone;
the two halves d 1978-2000 / 2001-2024; Fama-MacBeth (cross-sectional slopes per quarter,
Newey-West 4); without 2008-2010 outcome rows; without Japan 1990-98 outcome rows
(`panelnull.JAPAN_1990_98`); a wider cell with L4 (m-59 .. m-36, years 3-5) and L12
(m-155 .. m-120, years 10-13) added (fewer rows). Reading of the sign: b < 0 = relative
reversal at that lag, b > 0 = continuation.

## Part B: own-lag profile, variance ratio, spectrum (descriptive)

1. **Own-lag profile on the shifted grid**: for k = 13..52, 100 y ~ Y_k + c12 + c36 + dummies,
   DK, where Y_k = e summed over the 12 months ending k quarters before d (m - 3k - 11 ..
   m - 3k). t^y_k beside each gate's t_k is the picture the question asks for.
2. **Variance ratio** per market on monthly e (each market's own months, demeaned),
   VR(q) = var of overlapping q-month sums / (q var(e)), q = 12, 24, ..., 144 months; pooled
   over markets weighting by months. Null: 1,000 calendar-year block bootstraps (whole calendar
   years of the full cross-section drawn with replacement, so cross-market correlation and
   within-year dependence are kept, dependence across years is not; seed 7171); percentile of
   the real VR(q).
3. **Spectrum**: per market the calendar-year relative returns (years with all 12 months),
   demeaned; periodogram averaged over markets; **share of variance in periods 6-10 years**
   against the same bootstrap (percentile). Markets with at least 30 years.

A cycle in the sense of the question shows as VR(q) below (reversal) or above (continuation)
its bootstrap 5-95% band at q 72-120 and a band share outside its 5-95% band. Descriptive; not
part of the "found" rule.

## Part C: how much of each gate's lean the cycle explains (descriptive, run in either case)

Per gate, on its rows R' that also have L6 and L9 (rows cut, so the base is recomputed):
- (a) the gate's fit as is: true t, 40 shifted t, shifted median, lean (median / SD), mean t_k
  over the gate's leaning band (table above);
- (b) the same with L6 and L9 added as controls in the true and every shifted fit.

**Explained share** of the lean = 1 - |measure (b)| / |measure (a)|, for the shifted median and
for the band mean t_k. Benchmark: 200 draws in which L6 and L9 are taken from another market
(a random derangement of the markets, same quarters; seed 7272), the same share each time;
the real share's percentile. Also shown: the base on the full gate rows (the record, to show
what the row cut does), and the bridge: within-market corr of D(i, s) with c12 and c36 at s
(does the dose move with relative returns around its own date, which the mechanism needs).

## Rules (fixed here)

- **Cycle found** = Part A's Wald p < 0.05 on P21.
- **Cycle explains a gate's lean** = explained share of the shifted median >= 0.5 and above
  the 90th percentile of its benchmark.
- **A null that keeps the cycle is proposed (not adopted)** only if the cycle is found and it
  explains the lean in at least three of the five gates; the proposal would be the "lag-
  controlled shifted null" (L6 and L9 as controls in the true and every shifted fit). Otherwise
  nothing is proposed and the record says why. Adoption is the lead's.
- No verdict changes either way (all five gates stay as recorded).

## Guess (before any number)

International relative returns revert over 3-5 years (Richards 1997, Balvers, Wu and Gilliland
2000 `[memory]`), mostly inside c36's reach; at 6-10 years I expect little: Wald p > 0.05
(60%), L6 slightly negative. Part C: explained shares under 0.3 in most gates; W59's positive
lean not matched by a continuation. Probability the proposal rule fires: 15%.

## Limits known in advance

- Rows need ten years of past returns: early rows (before about 1985) and late-starting markets
  lose rows, so Part C compares on R', not on the gates' full rows.
- One outcome path; the 21 and 18-market panels overlap heavily (not two independent tests).
- DK with about 160 quarters and overlapping outcomes can over-reject; Fama-MacBeth and the
  bootstrap views are shown beside it.
