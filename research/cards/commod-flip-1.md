# commod-flip-1: why does the re-entry phase flip sign on commodities and commodity currencies?

Lane `commod-flip-1` (DEEPER, descriptive; next-steps item 11 (f), from reentry-lean-1 #276 and
reentry-placebo-1 #279), card written 2026-12-02 (UTC) and pushed **before any number of this
lane is computed**. Research only: fake money, cached keyless data, no download, no change to
the gym, the daily runner, the scoreboard, the workflows, the live strategies or the
`own_vol_70` paper book. Nothing after 2025-10-31 is read; the held-out year stays untouched.

**Descriptive only.** No new gate, no kill rule, no verdict of #276 or #279 changes. Every number
in the record is labelled *carded* (fixed here) or *post hoc*. Rows in `tries.md` are `note`
rows. The data are seen (all 38 series were used by #276 and #279); nothing here can make a
rule.

## What is known (seen, from #276 / #279)

- Test A (sleeve Sharpe in the half year after a re-entry minus other invested time): COM8 mean
  -0.264 (2 of 8 > 0; gold -1.07, natgas -0.72, coal -0.52, livestock -0.32; grains +0.48);
  the commodity currencies CAD, AUD, NZD, NOK -0.255; bonds and other currencies positive.
  #276 also printed g_raw (mean gap over invested sd) and the asset's own phase-minus-outside
  Sharpe (bh gap) per series: on COM8 g_raw is close to a, so the flip is visibly a gap in mean
  return, not in volatility. T1 below is run anyway, as carded, but it is **not expected to
  explain A** (stated now).
- Test B (lean minus own-vol twin at 0.66): COM8 -0.075 (1 of 8 ahead; steel -0.16, natgas
  -0.17, coal -0.10, crude -0.10, gold -0.001), CCY4 +0.062. #279 against share-matched twins:
  COM8 G_RE -0.071, G_DEP -0.041, G_RND -0.048 (every lean loses there). pooled-2 (#159):
  own-vol helps on commodity spot and costs on the commodity currencies.
- A and B do not line up series by series (corr +0.39 over J25; gold has the worst a and B
  -0.001; steel has a > 0 and B -0.16).

So there are three questions: (QA) why is the phase gap negative on COM8 and CCY4; (QB) why does
the lean lose on COM8; (QC) why does it gain on CCY4 although A is negative there.

## Data, sleeve, phases (fixed: #276 / #279 code unchanged)

The 38 series of #276, loaded by `reentrylean1` (test A objects: `load_indep`, `load_pooled2`,
`Series`) and `reentrylean1_b` (`load`, `Sleeve`, `book`, `k_rule_x`, rule X at target 0.66).
Re-entry (>= 4 flat weeks / >= 1 flat month), phase (182 days / 6 months), costs, sigma forms:
unchanged. Only series #276 counted (>= 2 re-entries; all 38 are).

Groups (fixed now):

- **COM8** (8): the seven PPI commodity indices and GOLD (spot; PPI partly smoothed, see
  smooth-screen-1).
- **CCY4** (4): FX-CAD, FX-AUD, FX-NZD, FX-NOK.
- **REST21** (21, the contrast): P4 (US, GB, DE, FR pre-1927) + the 17 other B21 series (3 US
  bonds, 9 foreign bonds, FX-JPY, GBP, CHF, SEK, EUR).
- N5 is shown in the per-series tables only, not in any group.

Contrast statistic for a per-series marker m: group mean minus REST21 mean, **SE = Welch SE
across series** (series as units; ignores shared calendars, so it is optimistic), t = diff / SE.
Episode-level splits are first averaged within series, then across series. Labelled
descriptive; no bootstrap.

"Moves the gap halfway" (used below): for a group G with mean gap g_G (g_raw form, test A's
definition) and REST21's mean gap g_R, a conditioning step that changes g_G to g'_G moves the
gap halfway if (g'_G - g_G) >= (g_R - g_G) / 2.

## Candidate explanations and tests (all fixed now)

### Part A (QA): why the phase gap is negative

**T1 spike volatility in the phase.** Per series: s_p / s_o (sd of sleeve returns on invested
phase steps over invested other steps); a_mean = (m_p - m_o) / s_o x sqrt(ann); a_vol = a -
a_mean. *Supports* if in the group mean a_vol < 0, |mean a_vol| >= |mean a| / 2, and mean
log(s_p / s_o) exceeds REST21's with t >= 2. Otherwise *not supported* (expected, see above).

**T2 trend age (late trends stronger, "supercycle").** Age of an invested step = time since
the most recent re-entry (steps before a series' first re-entry are left out). Bins: [0, 6),
[6, 12), [12, 24), >= 24 months. Per series and bin: sleeve Sharpe on invested steps in the bin
minus the series' Sharpe on all aged invested steps (S_bin - S_all). Also per series: the
**whipsaw rate** (share of re-entries followed by an exit, i.e. a flat step, inside the phase)
and the median invested run length after a re-entry (to the next flat step). *Reading*: which
side carries the flip: compare the group-minus-REST21 contrast in [0, 6) with that in >= 12
(pooled [12, 24) and >= 24; Sharpe on the union). *Supports "late trends stronger"* if the
>= 12 contrast is positive with t >= 2 and larger in size than the [0, 6) contrast; *supports
"re-entries weaker"* if the [0, 6) contrast is negative with t >= 2 and larger in size. A
whipsaw-rate contrast with t >= 2 is reported as "false re-entries more common".

**T3 V-shaped re-entries (the rebound is done by the time the 12-month signal turns).** Per
re-entry, on the asset's own level L (cumulated `bh`): peak = max L over the 730 days (24
months) up to the re-entry step; trough = min L from that peak to the re-entry step; run-up
u = ln(L_re / L_trough) / (asset annualised sd), asset sd = sd of `bh` on all scored steps x
sqrt(ann); recovery f = (L_re - L_trough) / (L_peak - L_trough) (left out when peak = trough).
Each invested phase step belongs to the most recent re-entry. Within each series, re-entries
split at the series' median u (ties to the low half): g_hi - g_lo, where g(S) = (mean sleeve
return on phase invested steps of re-entries in S - mean on other invested steps) / invested sd
x sqrt(ann). *Supports* if (i) the group's mean u exceeds REST21's with t >= 2 and (ii) g_hi -
g_lo < 0 over the 33 non-N5 series with t <= -2 (cross-series t). The counterfactual "group
gap from low-u re-entries only" is shown and checked against "moves the gap halfway". Mean f
by group is shown.

**T4 jump (supply-shock-like) re-entries.** Jump score j = ln(L_re / L_3m) / (asset annualised
sd x sqrt(0.25)), L_3m = level 91 days (3 monthly steps) before the re-entry step. Jump
re-entry: j >= 2. Per series: jump share; g_jump - g_nonjump (series with >= 1 of each).
*Supports* if (i) the group's jump share exceeds REST21's with t >= 2, (ii) g_jump - g_nonjump
< 0 over the 33 series with t <= -2, and (iii) dropping the jump re-entries' phase steps
(from the phase and from "other") moves the group gap halfway. Shown beside it, energy only
(PPI-crude, PPI-natgas, PPI-coal): re-entries within 12 months after a dated oil supply shock
(Kilian 2008's exogenous disruptions 1956-11, 1973-10, 1978-11, 1980-10, 1990-08, 2002-12,
2003-03; plus 2011-02 Libya and 2022-02 Russia): count and their mean episode g against the
other re-entries of the same series. Too few to read beyond "fits / does not fit".

**T5 carry in the phase (FX only; the currency analogue of roll yield).** For the 9 FX series:
per held step, spot return from the spot level (`px_sig`, EUR monthly `r_sig`) and carry =
(1 + excess) / (1 + spot) - 1. Per series: the phase gap in g form computed on held x spot
and on held x carry separately (both over the invested sd of the full sleeve, so they add up
to about g_raw before costs). *Supports* if CCY4's carry part is negative and at least half
of CCY4's g_raw; *not supported* if the spot part carries the gap.

**T6 roll yield / contango (COM8).** Not testable on these series: PPI indices and spot gold
have no futures curve, and no keyless commodity term-structure data is in the cache. Stated as
untested; it would need futures data (a later lane, new download).

### Part B (QB, QC): why the lean loses on COM8 and gains on CCY4

**T7 decomposition of B (re-read of #279's per-series numbers, no recomputation).** Per series
from `results/reentry-placebo-1.json`: d = d66 (lean minus plain 0.66 twin) = exposure (d66 -
G_RE) + generic full-slot override cost (G_RND) + re-entry-specific part (Q_RND = G_RE -
G_RND). Group means for COM8, CCY4, REST21. *Reading*: QB is "own-vol's timing value" if
COM8's G_RND is at least half of its d66; QC is "less own-vol" if CCY4's G_RND > 0 and at
least half of its d66. Also: cross-series correlation of d66 with G_RND and with a over the
33 non-N5 series.

**T8 why overriding own-vol costs (or pays): vol forecastability and the return-vol relation.**
Per series, at each monthly reset where the sleeve is held (rule-X sleeve, frozen sigma as
`reentrylean1_b`): sigma (frozen, from `Sleeve.sigma`) and the sleeve's realised return over
the following month (the steps up to the next reset). (i) rho = Spearman correlation of sigma
with |next-month return|; (ii) the next-month mean return over sigma terciles: Sharpe-like
ratio of the low-sigma tercile minus the high-sigma tercile (mean / sd within tercile, x
sqrt(12)). *Supports "own-vol's timing value is the cause"* if COM8's rho exceeds REST21's
with t >= 2 (or its tercile gap does) and CCY4's is below REST21's, and the cross-series
correlation of rho (or the tercile gap) with G_RND over the 33 series is negative (more
forecastable vol, costlier override) with |corr| >= 0.3.

**T9 the override in the phase.** Per series, at resets inside phase windows: mean override
(1 - twin share) of the 0.66 plain book, and realised sleeve sd over phase-reset months
divided by realised sd over other held reset months. *Supports "the lean adds share where vol
is high"* if COM8's override and its phase-vol ratio both exceed REST21's with t >= 2.

## Reading rules (fixed)

- Each candidate gets one label per group: *supports*, *not supported*, or *mixed* (some
  conditions met), by the rules above. Several can hold at once; none is "the" cause unless it
  also moves the gap halfway (T3, T4) or carries at least half of the quantity (T1, T5, T7).
- With 8 and 4 series, t >= 2 across series is a low bar; the SE ignores shared calendars. No
  label here is evidence for a trading rule.

## Not done (scope)

No new books, no new data, no change to phase definitions. N5 not in any group. Roll yield
untested (T6).

## Output

`research/lib/commodflip1.py` (pushed before its run), `research/results/commod-flip-1.md`
(+ `.json`), record `research/commod-flip-1.md`, `note` rows in `tries.md` (one per test and
group where a label is given), next-steps item 11 (f) note.
