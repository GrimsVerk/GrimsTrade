# reentry-lean-1: is the half-year after a trend re-entry a better-paid phase, out of sample?

Lane `reentry-lean-1` (DEEPER), card written 2026-12-02 about 18:05 UTC (first commit a7f862a, 18:07) **before any number on
the data below is computed in this lane** (no sleeve return, phase split or share on any of
these series has been printed; only the published records of ownvol-indep-1, pooled-2 and
ownvol-invested-1 were read). Research only: fake money, cached keyless data, no download, no
change to the gym, the daily runner, the scoreboard, the workflows, the live strategies or the
`own_vol_70` paper book. Nothing after 2025-10-31 is read; the held-out year stays untouched.

## Origin (post hoc, so not judged on its own data)

ownvol-invested-1 (#271, post hoc table, uncarded): the `tsmom12` sleeve's annualised mean / vol
on invested days in the 182 days after a re-entry (first invested week after >= 4 flat weeks)
was 1.55 against 0.55 on its other invested days (US 1930-1993), 0.82 against 0.48 as the mean
of pooled-1's 41 markets (higher in 35 of 41). sigma52, which counts flat weeks as 0, raises
own-vol's share in that phase, so it leans into re-entries by accident. The idea came from
pooled-1's 41 markets and the US daily series, so **it is not judged on them** here (nor on the
six, nor US 1994-2025).

## Hypothesis

H: On markets the origin did not use, the trend sleeve earns more per unit of risk in the half
year after a re-entry than on its other invested time.

Alternative (the confound): re-entries follow falls, so the phase is a rebound window. Then
the gap is a property of drawdown depth, not of the re-entry: invested periods at the same
depth without a recent re-entry earn as much.

## Data (fixed)

Two independent pools, neither used by the origin:

- **P4**: ownvol-indep-1's (= e4-indep-1's) four pre-1927 stock markets, US (Shiller, gap 1),
  GB, DE, FR (publisher D, segments and gaps as `e4indep1.PRIMARY`), monthly, price returns, cash at 0,
  cost 2 bps a side, segments with >= 48 scored months, as `ownvolindep1.build` builds them.
- **B21**: pooled-2's judged non-equity series: US Treasuries 2/10/30y (daily, weekly engine),
  8 daily currencies (weekly engine), 9 foreign government bonds and FX-EUR (monthly). Excess
  over the US bill, pooled-2's loaders, lags, costs and signals unchanged.
- **Shown, not judged**: pooled-2's 8 commodity spot series (COM8; smoothed PPI, not
  investable, as pooled-2 kept them apart) and ownvol-indep-1's secondary N5 (DK, FI, IE, NO,
  SE, French country files 1975-2025: new markets, but the 41's calendar).

**Deciding pool: J25 = P4 + B21, equal weight per series.** P4 ends in 1927 and B21 starts in
the 1950s-1970s, so the two share no calendar.

## Definitions (fixed)

- Sleeve: the `tsmom12` long/flat sleeve's net return per step, from pooled-2's frozen engines
  (`pooled2_core.decide_weekly` + `pooled1_core.held/returns` on daily steps; `decide_monthly`
  on monthly steps). Scored from the rule's first eligible step (+ lag).
- Daily-step series (weekly engine): as ownvol-invested-1. A week (Monday-Sunday) is invested if
  the sleeve is held on any of its steps; a re-entry is an invested week after >= 4 flat weeks
  (flat weeks counted only after the scored start); the phase is the 182 days from that week's
  Monday. Statistics on daily steps, annualised x 252.
- Monthly series: a re-entry is an invested month after >= 1 flat month (4 weeks ~ 1 month);
  the phase is that month and the next 5 (6 months). Annualised x 12.
- Only invested steps enter: phase = invested and in phase; other = invested and not in phase.

## Test A (descriptive replication; always run)

- Per series i: **a_i = Sharpe_phase - Sharpe_other** (annualised mean / sd, ddof 1, of the
  sleeve's net returns on those steps). A series counts if it has >= 2 re-entries; otherwise it
  is listed and dropped.
- **D_A** = equal-weight mean of a_i over the counted series of J25 (and of P4, B21, COM8, N5
  shown separately).
- **SE**: joint circular bootstrap of 12-month calendar blocks over one monthly calendar
  (2,000 draws, seed 0): each draw resamples months, every series takes its steps in the drawn
  months, a_i is recomputed, D is the nanmean over series (a series with fewer than 2 phase or
  2 other steps in a draw is skipped in that draw). Market-cluster SE (sd of a_i / sqrt N) shown
  beside it.
- **Confound control (depth match).** Each invested step gets the asset's drawdown at the start
  of the step (level / running maximum - 1, from the scored start), divided by the series' sd of
  invested returns (annualised), into four bins: >= -0.25, -0.25..-0.5, -0.5..-1.0, < -1.0.
  On one common scale (the series' invested sd), **g_raw** = (mean_phase - mean_other) / sd_inv
  and **g_dep** = sum over bins of w_b (mean_phase,b - mean_other,b) / sd_inv, w_b = the share of
  phase steps in bin b, over bins with >= 1 phase and >= 1 other step (weights renormalised).
  Both annualised, pooled and bootstrapped as D_A. g_dep asks: at the same depth, does the phase
  still earn more?
- Shown too: the asset's own excess return per risk (buy-and-hold, all steps) in phase windows
  against outside them, to show how much of the phase is the asset's rebound.

### A's verdict (fixed)

- **Replicates** if D_A on J25 has z >= 1.645 AND D_A > 0 on P4 and on B21 separately.
- **Contradicted** if D_A + 1.645 SE < +0.17 on J25 (half the origin's pooled-41 gap of 0.34).
- Else **not shown, not contradicted**.
- Reading of the confound (stated, not a kill): if A replicates and g_dep on J25 has z >= 1.645
  and g_dep >= g_raw / 2, the gap is "beyond depth"; if g_dep < g_raw / 2 or its z < 1.0, the
  record says the gap **is not separated from a rebound-after-depth effect**.

## Test B (the explicit lean book): run ONLY if A replicates

If A does not replicate, B is not run and not coded; the record says so.

- **Twin**: own-vol under **rule X** (docs/DECISIONS.md, 2026-12-02): sleeve x min(1, k / sigma),
  monthly resets as pooled-2 (weekly engine: first session of each month, `sigma52_skip` skip 1;
  monthly: 36-month sd with the series gap), k re-solved at each reset by `solve_k` from the
  sigmas of strictly earlier resets, the target share 0.66 until 12 months after the first
  finite sigma, target 0.66, pooled-2's reset costs.
- **Lean**: the same book with the same k, except that a reset falling inside a phase (daily
  steps: the reset session's date in [re-entry Monday, +182 days); monthly: a phase month) sets
  the share to 1 (full slot). Known at the decision: the re-entry week/month's position was
  decided before it.
- Pair statistic: **D_B** = mean over J25 of Sharpe(lean) - Sharpe(twin), scored period returns
  (weekly sums / months as pooled-2), same bootstrap.
- **Kill rules (B; any one kills):** KB1 z(D_B) < 1.645 on J25. KB2 D_B <= 0 on P4 or on B21.
  KB3 (drawdown, with exposure statement) the median over J25 of [maxDD(lean) / mean share(lean)]
  / [maxDD(twin) / mean share(twin)] > 1.10. Shown, not a kill: count of series ahead under
  rule X and under rule C (one k over the whole scored window, labelled in-sample), and KB3
  under rule C.
- Pass of all three = a lead for a carded follow-up only (never selectable here; the project
  bar `register/BAR.md` is far above).

## Tries

A: one `note` row per pool (descriptive, not selectable). B if run: one `variant` row
(`reentry-lean@J25`), one `baseline` row (the rule-X twin), `robustness` rows per pool and for
rule C. Per-series numbers in `results/reentry-lean-1.md` (+ `.json`).

## What would change the picture

A replicates beyond depth: the re-entry phase is a real feature of trend sleeves, and the B
book tests whether leaning in explicitly beats sigma52's accidental lean. A fails, or the gap
is depth: the origin's table is a property of pooled-1's stocks / the US, or of rebounds in
general, and sigma52's zeros keep only their documented role (calm-drag-2, ownvol-invested-1).
