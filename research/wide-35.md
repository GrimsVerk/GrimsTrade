# Wide 35: cross-field survey; W60 `inflation-memory` (t -0.62) and W61 `claims-slowing` (t +0.69) fail

Research run wide-35, 2026-12-02 (WIDER lane, from about 18:00 UTC). Branch `wide-35` (from
`main` 6c20f95), PR into `main`. Research only: fake money, keyless public data, no change to the
gym, the daily runner or the live strategies. Train only: no return after 2025-10 and no data
release dated after 2025-11-30 is used, except W61's `ETA 539 initial claims SA`, the 2026-12-02 vintage (seasonal
factors revised in spring 2026); see Step 4.

Task (run lead): bring in hypotheses from other fields (ecology, physics, epidemiology,
seismology, signal processing, hydrology) that the record has not tried; score 3-5 with the
`ideas.md` convention; card and gate the best one or two as W60 / W61.

**Count carried in**: `main` after #268 = 122 mechanisms / 29 tested by a strategy / 56 gates;
#274 (wide-34, merged) added W59 (counted under W38) and left W60 unused, so this run takes
**W60** (and W61 if a second candidate is gated). W60, left unused by wide-34, now names
`inflation-memory`.

## Step 1. What the suggested directions already have in the record

Searched `research/ideas.md`, `tries.md`, `gate-null.md` and the write-ups on 2026-12-02 for
slowing, AC1, flicker, Omori, aftershock, Hurst, DFA, entropy, contagion, prevalence, epidemic,
synchron, quake, persistence, inflation. Every price-based version of the suggested directions
is done or filtered:

| Direction (field) | In the record | Status |
|---|---|---|
| Critical slowing down before crashes: rising AC1, variance, skew of returns (ecology; Scheffer et al. 2009) | `critical-slowing`, wide-6 event-study gate on the six assets | dead: AC1 trend t 1.4 / 0.1; variance adds nothing once the level of volatility is controlled |
| Flickering before a regime shift (ecology) | wide-17 Y10 | filtered (F2: a function of the price path) |
| Omori aftershock decay of volatility to time re-entry (seismology) | `omori-clock` (omori-1 step 1), wide-24 Q3 `aftershock-renewal` | dead (overlap): the fitted rate is a smoothed volatility plus time since the shock |
| Hurst / DFA / entropy regime of returns (hydrology, econophysics) | `hurst-entropy-gate` (parked, F2), wide-18 `perm-entropy`, `tail-index` | filtered or overlap (functions of the price path) |
| Contagion across the panel; share of markets in a drawdown as a prevalence (epidemiology) | `contagion-catchup` (tested, dead), breadth records (breadth-1, breadth-screen, breadth-anatomy-1) | dead or filtered: a drawdown share is a transform of the panel's prices (F2) |
| Earthquakes as shocks (seismology) | W40 `quake-drift` (wide-24) | dead |
| Epidemics (epidemiology) | W30 `outbreak-premium`, `attention-peak`, wide-31 S3 `flu-season` | dead or filtered |

So the only untried ground is the same tools applied to **non-price state variables** with a
signed channel that passes F1 (wide-11: a flow that is not public, or a risk premium) and F2
(the dose is not a transform of the asset's own price).

## Step 2. Candidates and scores (written before any dose or return was computed)

Score columns as wide-10 (cause 1, dose 2, post-sample 1, power 1, unseen 1, not killed 1),
minus 1 when F2 passes only with controls (wide-11). Cause is 0 when the mechanism has no single
signed channel (wide-31's S6 convention).

| # | Mechanism (field) | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Prior |
|---:|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| K1 `inflation-memory` | the long memory of US inflation (DFA exponent, the hydrologist's Hurst exponent of the Nile, Hurst 1951; DFA, Peng et al. 1994) sets how long an inflation shock lasts; the more persistent, the more inflation risk a long nominal bond carries, so the term premium and later bond excess returns are higher (Cogley and Sargent 2002/2005 on drifting persistence; Wright 2011 on inflation uncertainty and term premia, sample to 2009 `[memory]`) | pass (b): a premium | pass (CPI does not follow bond prices; the gate still carries the bond's own past returns) | 1 | 2 | 1 (2010-2024 after Wright's sample) | 1 (CPI from 1913, daily 10-year yield from 1962; 1964-1989 for a replication) | 1 | 1, with a risk: persistent inflation came with high yields (1970s-80s), so it may be the yield-level family (`ts-value`, `mortgage-convexity`) in disguise; shown with the yield change as a control | 0 | **7** | 2% |
| K2 `claims-slowing` | critical slowing down of the labour market: rising lag-1 autocorrelation of weekly initial claims (detrended in a 52-week window) before a recession (ecology early-warning signals; Scheffer et al. 2009, Dakos et al. 2012) | only on a premium reading (shocks that last longer carry a higher premium, b > 0); the ecology reading (a crash warning in public data, b < 0) fails F1 | with controls (claims and the market both follow the cycle) | 0 (two opposite signed channels) | 2 | 1 | 1 (claims weekly from 1967) | 1 | 1 (wide-6 tested CSD on prices only) | -1 | 5 | 1% |
| K3 `cycle-sync` | phase synchronisation of national business cycles (Kuramoto order parameter, coupled oscillators): a synchronised world diversifies worse, so the world equity premium is higher | pass (b) | with controls | 1 | 2 | 1 | 0 (one world series; publisher A CLIs are heavily revised, as-known only via P8 vintage in recent years; the cycle phase needs a two-sided filter) | 1 | 1 | -1 | 5 | 1% |
| K4 `contraction-prevalence` | epidemiological prevalence: the share of the 21 markets' economies with rising unemployment as a global bad-times dose for the world premium | pass (b) | with controls | 1 | 2 | 1 | 1 | 1 | 0 (the countercyclical premium of W38 / W59, counted another way; both dead) | -1 | 5 | 1% |
| K5 `drawdown-prevalence`, `omori-reentry`, `hurst-returns`, `flicker-returns` | the suggested directions on prices | - | fail (transforms of price paths) | - | - | - | - | - | - | - | filtered | - |

**Picked by the rule: K1 `inflation-memory`** (score 7) as **W60**. K2-K4 tie at 5; the
tie-break (fewest data fetches) goes to K2 (one keyless P8 file), to be gated as W61 only if
time allows after W60 and only with the premium sign (b > 0) fixed on its own card.

## Step 3. W60 `inflation-memory` gate

Rule, data, both placebo families, gate, R60, shown cells, power and guess:
[`cards/wide-35.md`](cards/wide-35.md), pushed before any number (ffa9883, 18:07 UTC; header
time then corrected to the commit clock, no rule text changed). Code `research/lib/wide35.py`
and offline tests `tests/test_wide35.py` (5) pushed before the first run (2cab8ac); after the
dry run (counts, acf, screen only) the code was extended to *show* the other surrogate family's
rank (1548c8f), because the card's screen paragraph named IAAFT while its rule section fixes
phase or IAAFT by the end-mismatch test; the rule section governs (phase, |end - start| / SD
0.28), and both families preserve the dose's spectrum. Result:
[`results/inflation-memory.md`](results/inflation-memory.md).

### Data

No new download, so no new host: `BLS CUUR0000SA0` (data-long-4's P8 vintage 2025-11-10) and
`H.15 RIFLGFCY10_N.B` (data-long-3's), French factors (2026-11-12). The NSA CPI-U is not revised, so the
latest vintage is the as-known value; CPI for m is used from the end of m+1.

**Smoothing screen** (`smoothscreen1` on monthly log CPI levels): `smoothed` in 1962-1979 (flags
1b 1c 2 3a; acf1 +0.47, VR6 3.50), 1980-1999 (1a 1b 1c 2 3a; acf1 +0.60), 2020-2025 (1a 1c
3a); `mild` in 2000-2019 (acf1 +0.49, acf2 +0.04). Expected by the card: inflation persistence
is what the dose measures, and CPI shelter prices come from a six-month rent panel, so part of
the measured memory is mechanical. Flag 2 (stale) comes from CPI rounded to 0.1 in the early
years (zero changes). The phase surrogates keep the dose's own autocorrelation.

### Dry run (counts only)

Dose 1936-01 .. 2025-09 (1,077 months, contiguous); gate rows 405 (1991-01 .. 2024-09); lag-1
acf 0.883; |end - start| / SD 0.28 (phase surrogates, gating); every shift defined. DFA
exponent on the gate rows: mean 0.64, SD 0.12 (weakly persistent noise, as expected for
anchored inflation).

### Result: fails

**b -4.48% over twelve months per unit of D (-0.52% per SD of 0.116), NW t -0.62 against a
predicted b > 0; rank of t 15 of 41 earlier-dose calendars and 31 of 41 phase surrogates (IAAFT,
shown: 33 of 41). Dead; R60 not run.**

| Cell (% over twelve months per unit of D) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-4.480** | **-0.62** | **405** |
| Horizon 3 months (NW 3) | -3.679 | -1.57 | 405 |
| Horizon 6 months (NW 6) | -2.657 | -0.60 | 405 |
| No controls | -3.351 | -0.43 | 405 |
| Without rv | -3.713 | -0.50 | 405 |
| Level DFA exponent, not detrended | -5.105 | -0.83 | 405 |
| AR(4) sum of coefficients, detrended | -13.138 | -2.05 | 405 |
| + 60-month change of the 10-year yield | -4.756 | -0.64 | 405 |
| + 12-month CPI inflation | -7.213 | -1.01 | 405 |
| Rows 1991-01 .. 2007-12 | +4.885 | +0.62 | 204 |
| Rows 2008-01 .. 2024-09 | -2.747 | -0.24 | 201 |
| Without rows 2020-01 .. 2023-12 | -1.459 | -0.22 | 357 |

Nulls (t): shifted SD 1.13, median -0.97, 5/95% -2.11/+1.73; phase SD 1.24, median -0.14;
IAAFT SD 1.44, median +0.14. The shifted null leans negative (median -0.97), as the slow
monthly doses of W53-W56 did; the gate's t sits near that median.

Reading (no rule): no sign of a persistence premium in 1991-2024. Every cell is negative except
the first half; the second estimator of persistence (AR(4) sum) is more negative (t -2.05),
the wrong sign for the card, which matches the guess that persistence rose in 2021-2022 while
long bonds lost. Without 2020-2023 the slope is near zero (t -0.22). The yield-level and
inflation-level controls change nothing, so the dose is not the `ts-value` family in disguise;
it is simply not priced as the card said, at least not at twelve months.

Count after W60 alone: 123 mechanisms, 58 gates (on `main` after W59). The run's final count is
at the end of Step 4.

Do not redo: inflation persistence (DFA, Hurst or AR-sum) as a US term-premium dose at a
twelve-month horizon.

## Step 4. W61 `claims-slowing` gate

Card [`cards/wide-35b.md`](cards/wide-35b.md), written after W60's result and pushed before any
claims value was read (6c6d1f5, 18:11:53 UTC; header time then corrected to the commit clock,
no rule text changed). Correction: the card's download time says about 18:09 UTC; the files
were written at 18:11:20 UTC, 33 seconds before the card's commit; no value was read either
way. It gates only the premium reading (b > 0); the ecology
crash reading (b < 0) fails F1 and is not tested. Code `research/lib/wide35.py w61` and two
more offline tests pushed before the first run (145ec87). Result:
[`results/claims-slowing.md`](results/claims-slowing.md).

### Data

One new keyless download (host P8's host, robots.txt read first: all robots
allowed, crawl delay 1 s; two files 2 s apart): `ETA 539 initial claims SA` and `ETA 539 initial claims NSA` P8's graph CSV, 112,586
bytes in all, cached under `wide-35/<P8>/2026-12-02/` (hashes on the card). `ETA 539 initial claims NSA` was not used
(the card names why). `ETA 539 initial claims SA` is the 2026-12-02 vintage, not as-known for any row: each week's seasonally adjusted value uses factors re-estimated up to five years after the week, and the spring-2026 revision (after the 2025-11-30 cut) rewrote about 2021-2025. This departs from `protocol.md`'s macro rule (revised series from P8 vintages); the gate fails, so it cannot have produced a pass. A post-review check on the unrevised `ETA 539 initial claims NSA` with a past-only seasonal adjustment is shown in Step 4. **Smoothing screen** on weekly log ETA 539 initial claims SA levels: `raw` in
all four periods (acf1 of weekly changes -0.32, -0.21, -0.20 in 1967-2019; +0.32 in 2020-2025,
VR6 1.50, the pandemic jump and its decay, still `raw` by the card thresholds).

### Dry run (counts only)

ETA 539 initial claims SA weeks 1967-01-07 .. 2025-10-25 (3,069); dose 1972-12 .. 2025-09 (634 months, contiguous);
gate rows 405; lag-1 acf 0.866; |end - start| / SD 1.66, so IAAFT surrogates gate; AC1 S(m) on
the gate rows mean 0.49, SD 0.19.

### Result: fails

**b +6.35% over twelve months per unit of D (+1.14% per SD of 0.180), NW t +0.69 (the predicted
sign); rank of t 16 of 41 earlier-dose calendars and 6 of 41 IAAFT surrogates (phase, shown: 11
of 41). Dead; R61 not run.**

| Cell (% over twelve months per unit of D) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+6.345** | **+0.69** | **405** |
| Horizon 3 months (NW 3) | +0.975 | +0.36 | 405 |
| Horizon 6 months (NW 6) | +5.848 | +1.13 | 405 |
| No controls | +6.713 | +0.72 | 405 |
| Without rv | +6.844 | +0.75 | 405 |
| Variance reading: ln SD of residuals, detrended | +3.240 | +0.95 | 405 |
| Level S(m), not detrended | +6.790 | +0.67 | 405 |
| Rows 1991-01 .. 2007-12 | +7.638 | +0.65 | 204 |
| Rows 2008-01 .. 2024-09 | +6.787 | +0.67 | 201 |
| Without rows 2019-01 .. 2021-12 | +5.749 | +0.60 | 369 |

Nulls (t): shifted SD 1.17, median +0.13, 5/95% -1.79/+1.84; IAAFT SD 1.02, median -0.19;
phase SD 1.23. The gate's t is inside both nulls.

Reading (no rule): a weak positive slope, stable across halves and without the pandemic years,
and the variance reading points the same way; none of it is near the bar. In the premium reading
nothing distinguishes slow recovery of layoffs from noise at a twelve-month horizon; in the crash
reading (not gated) the sign is wrong on `ETA 539 initial claims SA`, so the record gives no support to critical
slowing down as a warning for the US market either.

**Post-review checks (shown, not gating; `research/lib/wide35.py review`)**:

- As-known W61: the same rule on the unrevised `ETA 539 initial claims NSA` after a past-only seasonal adjustment
  (ln x(w) minus the mean over the five previous years of that week's deviation from its
  centred 52-week mean; 52-week years drift about one day a year): b -8.48% per unit, t -1.05,
  405 rows, shifted rank 34 of 41 on t (dose 1978-05 .. 2025-09). The sign flips against
  `ETA 539 initial claims SA`'s +0.69: the slope rests on how the seasonal pattern is removed, and neither version is
  near the bar in either direction.
- W60 rho_k (correlation of D(m) with D(m-k) on the gate rows) at the top shifts: k 25 +0.26,
  k 27 +0.23, k 29 +0.26 (shifted t +2.50, +2.45, +1.70); k 37 and 39 -0.11 (t -2.06, -2.61).
  The 120-month DFA window means a 25-27-month shift still shares about 95 of its 120 months,
  so the top shifted t are partly echoes of the dose; the gate's own t (-0.62) is far from them
  either way.

**Count after this run** (W60 and W61 are new mechanisms): **124 mechanisms, 29 tested by a
strategy, none passed; 59 gates, four
kill-only passes (W32, W36, W45, W53), each killed by its replication; family bar p < 0.10 /
124 = 0.00081.**

Do not redo: critical-slowing-down indicators (AC1 or variance of detrended weekly claims) as a
US equity dose at a twelve-month horizon, either sign.

## Data size

New downloads this run: 112,586 bytes (`ETA 539 initial claims SA`, `ETA 539 initial claims NSA`). Everything else was already cached.
