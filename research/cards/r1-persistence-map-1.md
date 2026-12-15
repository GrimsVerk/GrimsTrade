# Card: r1-persistence-map-1 (R1's two readings over dose persistence and years: a power and size map, and a seed-stable ratio probe for guard_power)

Methods lane `r1-persistence-map-1`, 2026-12-15 (UTC), lead 4 (DEEPER). Branch from `main`
0372c15d. Simulation only: synthetic outcomes, no outcome series read, no book record, no gate,
no verdict, nothing re-scored, **no count change**, no download. This card is committed and pushed
**before any number of this lane is computed**.

## Why

Three long-data designs stopped at step 1 on R1's guard (`docs/DECISIONS.md`, R1 and its dated
note of 2026-12-09): #586 short-rate-uk-long-1 (40.4% on the full span), #604 drought-uk-long-1
(38.5%), #607 cabinet-uk-long-1 (46.8%). In each, the mean-t reading (i) stays near or above 70%
and the direct-Sharpe reading (ii) (mean / SD of the implied pooled portfolio, times sqrt(12))
falls well below it in the `slow20` noise cell when the dose is persistent. review-604 measured
64 / 58 / 40 / 29% at dose acf1 0.69 / 0.85 / 0.94 / 0.97 (after the fact); review-607 found
that `guard_power`'s 500-draw ratio probe makes the slow20 mean-t figure seed-sensitive (66.5% vs
74.3%). The CoS has an open question (Q3): is reading (ii)'s annualisation the right one? This
lane gives that ruling a table. It does not argue for an answer and recommends none.

## (a) Seed-stable ratio probe (fixed here)

- `shortrateuklong1.guard_power` gains two keyword options: `probe_draws` (default **500**, the
  old value) and `probe_seed` (default None = the run's `seed`, the old value). With the
  defaults every call is byte-identical to today's (offline test). No recorded number is edited.
- **Stable option: `probe_draws=50_000`** (100 times the old probe) for both ratios (mean-t
  probe through `design_power`, direct-Sharpe probe through `direct_sharpe`).
- For each design's guard leg, as recorded: #586 "main 1781-2005 (gate)" (Gaussian, t(4),
  slow20), #604 "untouched 1767-1961 (guard)" (Gaussian, t(4), slow20), #607 "guard" (Gaussian,
  t(4), slow20, stale): `guard_power` with the recorded main seed, draws and 100,000 null draws
  (so the null critical value and the power draws are the recorded run's), and the probe at
  (1) 500 draws, probe seeds = the recorded seed plus 4 others, and (2) 50,000 draws, 3 probe
  seeds. Reported: ratio_t, ratio_s, power by both readings, and the guard (lowest over cells and
  readings), each as range over probe seeds. The dose grids are rebuilt by each design's own code
  (dose only, as R1 allows; the outcome is never read), every run under the P8 audit hook.
- If a full re-run of one design does not reproduce its recorded guard at the recorded probe
  seed, that design is reported as not reproduced and its stable figures are shown but marked.

## (b) The map (fixed here)

Own vectorised engine (`research/lib/r1persist1.py`), checked against `powercalib1.dk_bt` and
`shortrateuklong1.direct_sharpe`'s formula on identical arrays (offline tests):

- **Design:** one market, monthly (ppy 12), market effects (demeaned), Driscoll-Kraay / Newey-West
  t with 12 Bartlett lags and no small-sample factor (`powercalib1.dk_bt`, as the three designs),
  every month a row, T = 12 x years.
- **Dose:** Gaussian stationary AR(1) with monthly lag-1 autocorrelation rho, **drawn fresh for
  every draw** (the map is about a design class, not one realisation; the guards hold their one
  dose fixed). rho in {0, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.97}; years in {100, 155, 200,
  300, 400}.
- **Noise cells** (unit variance; one market so the common-factor share is immaterial):
  Gaussian iid; t(4) iid (unit variance); **slow20** = `powercalib1.SLOW[0]` (20% of the variance
  an AR(1) with annual autocorrelation 0.5, i.e. 0.5^(1/12) a month, 80% iid); **stale** =
  #586's post-hoc stale cell `shortrateuklong1.POSTHOC_CELL` (60% an AR(1) with 0.5 a month, 40%
  iid), on every row. (#607's own stale cell, 100% AR(1) 0.5 on its pre-1825 rows only, is a
  subset design and is covered in (a).)
- **Plant:** y = beta x d~ + e, d~ the demeaned dose at unit SD, beta = IR_market / sqrt(12)
  (noise SD 1; the noise scale cancels in every reading). Per point: **100,000 null draws** (the
  bar critical value c_bar = the 1 - 0.10/150 quantile of the null t, R1's floor, and the 5% value
  c_05) and **20,000 separate draws** for the readings and power. The DK t is linear in beta on a
  given draw (the plant is fitted exactly, so the residual and the HAC variance do not move), so
  one set of draws serves every plant.
- **Readings of "pooled per-year IR 0.30"**, each turned into a per-market IR by the ratio of
  its yardstick at per-market IR 0.30, as `guard_power` does:
  (i) mean-t: mean t shift / sqrt(years) (R1, reading (i));
  (ii) direct Sharpe: mean over draws of mean(p) / SD(p) x sqrt(12), p(t) = d~(t) y(t) (R1,
  reading (ii), `direct_sharpe`);
  (iii) annual-sum Sharpe: p summed over non-overlapping 12-month years, mean / SD of the yearly
  sums, no scaling factor;
  (iv) HAC Sharpe: (ii) with SD(p) x sqrt(12) replaced by sqrt(12 x long-run variance of p),
  Bartlett 12 lags (Lo 2002's correction for serially correlated returns).
- **Power** at pooled IR 0.30 per reading: share of the 20,000 draws with the DK t >= c_bar
  (R1's basis, the headline), and >= c_05 (the size held at 5% by the cell's own simulation).
- **Size (false-positive checks), each at nominal one-sided 5%, on the 100,000 null draws:**
  T1 the gate's DK t >= 1.645; T2 the iid Sharpe t that reading (ii)'s sqrt(12) presumes,
  mean(p) / SD(p) x sqrt(T) >= 1.645; T3 the annual-sum t, mean / SD x sqrt(years) >= the
  Student-t(years - 1) 95% point; T4 the HAC-Sharpe t (12 lags) >= 1.645. Each alternative
  reading is shown with its own check: (i) T1, (ii) T2, (iii) T3, (iv) T4. Sizes are shown in
  every cell and at every rho, at 100, 200 and 400 years at least.
- **Monte Carlo error** stated: power SE about 0.3 pp at 20,000 draws; c_bar from about 67
  exceedances.

## (c) What is read off (fixed here)

- The **crossing**: the rho at which the direct-Sharpe (ii) power in slow20 at 200 years falls
  through 0.70, by linear interpolation between grid points (if it never crosses, said so; if
  it crosses more than once, every crossing given).
- **Why the readings differ**: the record states the algebra (which term of each yardstick
  carries the serial correlation of p) and checks it against the map; no new test.
- The alternative readings (i), (iii), (iv) and the status quo (ii) are tabulated side by side
  with power and own size, under each cell. **No recommendation.**

## Budget and cuts (fixed here)

At most 4 processes, one BLAS thread each, no GPU. If the map runs long, cut the grid in this
order: years 400, then 300, then rho 0.3 and 0.6; never the size checks. Seeds: map 2026_1215
plus the point's index; (a) as above.

## Not a try

No outcome, no gate, no gate id, no count change. Precedent for method studies (#591
power-floor-1, #601 killswitch-card-1): one "methods note" row in `research/tries.md`.
