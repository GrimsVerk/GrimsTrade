# Wide 36: W62 `cycle-sync` (Kuramoto synchronisation of national business cycles) fails, t -0.21

Research run wide-36, 2026-12-02 (WIDER lane, from about 18:20 UTC). Branch `wide-36` (from
`main` e547fe7), PR #278 into `main`. Research only: fake money, cached keyless data, no change to
the gym, the daily runner or the live strategies. Train only: JST R6 ends in 2020.

Task (run lead): wide-35's candidate K3 (`research/wide-35.md`, PR #275), parked there because
monthly publisher A CLI dating is unreliable, on annual JST real GDP with a fixed as-known lag: does the
synchronisation of national business cycles (Kuramoto order parameter) predict the world equity
premium?

## Step 1. Prior work and score

No gate in `ideas.md`, `tries.md`, `gate-null.md` or `SUMMARY.md` measured business-cycle
synchronisation. The closest records are `absorption-ratio` (co-movement of asset returns, a
crash warning, dead), breadth and contagion records (price transforms, F2), W24 (dispersion of
inflation forecasts) and W38 / W59 / wide-35 K4 (the level of the cycle, not its alignment). The
table is on the card. Score 5 (cause 1, dose 2, post 1, power 0, unseen 1, not killed 1, F2
cost -1), the same as wide-35's K3. Only the premium reading (b > 0) is gated; the crash-warning
reading fails F1.

## Step 2. Card, code, data

Card [`cards/wide-36.md`](cards/wide-36.md) pushed before any value was read (27676cd, 18:24
UTC); code `research/lib/wide36.py` and five offline tests `tests/test_wide36.py` pushed before
the first run (a36f5d8). One real run; the dry run printed only counts, acf, end mismatch and the
smoothing screen.

- **Data:** JST R6 (cached by data-long-4; no new download, no new host): `rgdpmad`, `eq_tr`,
  `bill_rate`, `eq_dp`, `cpi`. New downloads this run: 0 bytes.
- **Dose:** g = log growth of `rgdpmad`; x = g minus its mean over the past ten years; phase
  theta = atan2(-v / sv, x / sx) with v = x(t) - x(t-1) and SDs over t-19..t (a causal phase
  plane; a Hilbert transform needs future years; the one-sided difference v adds a phase offset
  of about pi/P for a cycle of period P, shared only among countries with the same period: the
  rule is frozen and this does not affect the test's validity, only what r measures); D(t) = |mean over 17 countries of exp(i theta)|.
  GDP of year t is used from mid t+1, so the outcome is year **t+2**.
- **Outcome:** equal-weight mean over the 16 JST equity markets of ln(1 + eq_tr) - ln(1 +
  bill_rate), with jst-gates-1's drop list and at least 8 markets.
- **Post-war gate, pre-war replication:** post-war GDP was published within about a year (the lag
  is real); pre-war GDP is a later reconstruction and early equity indices are smoothed; the
  pre-war span has about 31 usable outcome years.

**Smoothing screen** (`smoothscreen1` on annual log GDP levels, so the statistics are measured on log growth; four periods): almost all
countries `raw` in 1871-1913; AUS and CAN `smoothed` in 1914-1949; **DEU, FRA, JPN `smoothed` in
1950-1984 and ESP, NOR, PRT in 1985-2020** (acf1 of growth +0.38 to +0.62). Part of that is real
growth persistence (post-war catch-up, Japan's high-growth era), part may be smoothing; either
way a smoothed series' phase lags. Table in [`results/cycle-sync.md`](results/cycle-sync.md).

**Dry run:** D defined 1901-2020 (contiguous); 69 gate rows; 15-16 markets per outcome year;
D mean 0.49 (the random-phase floor for 17 countries is 0.21, so cycles are clearly
synchronised), SD 0.21, lag-1 acf 0.42 (so the surrogate family is shown only, by the card);
|end - start| / SD 4.55 (2020, the pandemic, has r near 1), so IAAFT surrogates.

## Step 3. Result: fails

**b -0.016 log points per unit of D (-0.33% a year per SD of 0.20), NW t -0.21 against a
predicted b > 0; rank of t 26 of 41 earlier-dose calendars and 20 of 41 IAAFT surrogates (shown
only; phase 23 of 41). Dead; R62 not run.**

| Cell (log points per unit of D) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-0.016** | **-0.21** | **69** |
| No controls | +0.003 | +0.04 | 69 |
| Without the world-growth control | +0.036 | +0.45 | 69 |
| 3-year mean of r | +0.048 | +0.35 | 69 |
| r minus its past 10-year mean | -0.036 | -0.44 | 69 |
| Two-sided band-pass Hilbert phases (look-ahead, NOT as-known) | -0.076 | -0.94 | 69 |
| Concordance: mean pairwise correlation of x over t-9..t | -0.008 | -0.09 | 69 |
| Outcome year t+1 (half a year of look-ahead) | -0.033 | -0.21 | 69 |
| Real total return outcome | -0.027 | -0.33 | 69 |
| Dose years 1950-1983 | -0.108 | -1.21 | 34 |
| Dose years 1984-2018 | +0.048 | +0.43 | 35 |
| Without outcome years 2008-2010 | -0.002 | -0.02 | 66 |
| Without the 6 screen-smoothed countries (11 left) | +0.083 | +0.99 | 69 |

Nulls (t): shifted SD 1.11, 5% past |2|, median +0.37, 5/95% -1.70/+1.76, extremes -2.12/+3.08
(k 20); IAAFT SD 1.32, median -0.28, min -4.31 (the dose's 2020 spike makes some draws carry one
extreme year); phase SD 0.98. Feedback: D(t) on the world excess return of t, t -1.56, and of
t-1, t -1.52 (synchronisation runs a little higher after bad market years, as expected: common
downturns align phases); corr(D, world growth) -0.45.

**Reading (no rule).** Nothing. Every as-known form of the dose (level, smoothed, detrended,
correlation concordance) and both outcome definitions sit within |t| 0.5 of zero; the halves
disagree in sign; the look-ahead Hilbert phase, which a real-time reader could not have, is not
better (t -0.94). Removing the six countries whose post-war GDP screens smoothed moves t to
+0.99, still nowhere near the bar; that cell was named on the card, but one forking cell out of
a dozen at t +1 is ordinary. The world equity premium two years on does not depend on how
aligned national cycles are, at least not at a size 69 annual rows can see (t about 2 needs
R^2 near 6%).

**Count after this run** (W62 is a new mechanism): **125 mechanisms, 29 tested by a strategy,
none passed; 60 gates (after #275's W60 and W61), four kill-only passes
(W32, W36, W45, W53), each killed by its replication; family bar p < 0.10 / 125 = 0.0008.**

Do not redo: business-cycle synchronisation of JST GDP (order parameter, phase estimator,
window or correlation concordance) as a world equity premium dose at one- or two-year horizons.

## Follow-ups (not run)

- WIDER: synchronisation of **financial** cycles (JST credit/GDP or house prices, Borio's
  medium-term cycle, 8-20 years) against world bond-minus-equity returns: a different state
  variable (credit, not output) and a different asset; power is the obstacle (few cycles).
- DEEPER: the cross-section instead of the world mean: does a country whose cycle is out of
  phase with the world (low own projection on the mean phase vector) earn a lower premium than
  in-phase countries (it diversifies the world investor)? 16 markets x 69 years with a
  market-demeaned outcome, as W57's design; the dose is new but it is the same mechanism, so it
  would count under W62.
