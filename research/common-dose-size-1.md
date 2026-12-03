# common-dose-size-1: W73's full rule keeps its size on its own design (false passes 1.6-2.1%, nested S); the DK t alone is oversized for doses with B's spectrum, the shifted family alone for every slow common dose

Methods lane `common-dose-size-1`, 2026-12-03 (UTC; DEEPER, simulation, descriptive). Branch
`common-dose-size-1` (from `main` 3985b0c), PR #317. next-steps 16(m1), from wide-45 (#311).
Research only: no strategy, no gate, **no verdict or count change, nothing adopted**. No new
download (W73's cached ALFRED vintages and French returns).

Card [`cards/common-dose-size-1.md`](cards/common-dose-size-1.md) pushed before any number
(7acadf4); code `research/lib/commondosesize1.py` and offline tests
`tests/test_commondosesize1.py` pushed before the first run (1aef815). Tables:
[`results/common-dose-size-1.md`](results/common-dose-size-1.md); reproduction check:
[`results/common-dose-size-1-real.md`](results/common-dose-size-1-real.md).

## Question

W73 (wide-45) was the first panel gate with one common, non-demeaned dose under the #284
convention: B(m) the same for all 21 French markets, the outcome each market's absolute USD
excess over m+1..m+12, market dummies, DK t with 18 lags. It passed kill-only (t +3.42, ranks
1/41 and 1/41, above the S null's 95% |t| 2.93) and was killed by R73; its shifted null leaned
+1.46 and its S null had 20.9% of draws past |2|. How often does W73's **full rule** pass on
W73's own rows when the dose has no link to the outcome, and is the lean ordinary?

## Method

- **Reproduction (before any draw):** W73's design rebuilt with `wide45`'s own functions:
  9,691 rows, b +21.061851, t +3.419069; the batched fitter (Frisch-Waugh on the fixed controls
  and dummies, `gatepower.dk_fit`'s DK sums) equals `wide45.fit` to 1.3e-13 at k = 0, 13, 33, 52
  and on 5 S draws; W73's S null rebuilt exactly (seed 7374: 95% |t| 2.9289, 20.9% past |2|),
  shifted median +1.462, acf1 +0.9603, acf12 +0.3417.
- **Null doses (each replaces B; built on the 486-month filled grid, fitted on B's 482 defined
  months):** S = shared-phase surrogates of B (`wide45.s_doses`), I = IAAFT surrogates of B
  (`wide45.iaaft_doses`), A1 = AR(1) with phi 0.960 (B's lag-1 acf), A12 = AR(1) with phi
  0.342^(1/12) = 0.915 (B's lag-12 acf). 1,000 draws per cell.
- **Per draw, W73's whole procedure with the null dose as B:** b and t; the 40 earlier-dose
  calendars k = 13..52 (W73's row sets); 40 IAAFT surrogates of the null dose (gating when its
  acf1 >= 0.8: true for 100% of draws in every cell); the S kill **nested**: 1,000 shared-phase
  draws of the null dose itself and their 95% |t| (the card's N_IN = 1,000 held: the timing
  check gave about 0.11 s per draw). Rule `wide45.passes`. Shortcut beside: the S kill at W73's
  fixed 2.93. About 1.1 million fits per cell; 4 cells ran in parallel in about 110 s each
  (RSS under 0.2 GB each).
- **MC SE** of a rate at 1,000 draws: 0.69 points at 5%, 0.82 at 7.3% (printed beside every
  rate). **Alignment check:** r0 = corr(null dose, B) at the real alignment; leak-free rates on
  draws with |r0| <= 0.10.

## Result (predicted side b > 0; % with MC SE; all / leak-free)

| Rate | S (B's phases) | I (IAAFT of B) | A1 (AR 0.960) | A12 (AR 0.915) |
|---|---|---|---|---|
| t >= 2 | 9.8 (0.9) / 10.3 | **11.8 (1.0)** / 13.0 | 5.2 (0.7) / 4.0 | 4.3 (0.6) / 5.0 |
| abs t >= 2 | 18.8 / 17.7 | 21.3 / 20.6 | 9.6 / 7.2 | 9.5 / 9.6 |
| shifted rank <= 2 alone | **19.7** / 22.7 | **21.6** / 23.9 | **24.7** / 23.8 | **16.9** / 18.4 |
| IAAFT rank <= 2 alone | 4.7 / 3.7 | 4.9 / 4.3 | 6.0 / 5.4 | 4.2 / 4.8 |
| S kill alone (t > own S 95%) | 2.2 / 1.7 | 2.9 / 2.7 | 2.7 / 2.2 | 2.3 / 2.4 |
| t + shifted | **8.1 (0.9)** / 8.3 | **9.3 (0.9)** / 9.6 | 4.7 / 3.8 | 3.8 / 4.4 |
| t + IAAFT | 4.4 / 3.7 | 4.7 / 4.0 | 3.0 / 2.2 | 3.1 / 3.3 |
| t + both ranks (kill-only without S) | 3.6 (0.6) / 3.3 | 3.9 (0.6) / 2.7 | 2.8 (0.5) / 2.0 | 2.8 (0.5) / 2.8 |
| **full rule, nested S** | **1.6 (0.4)** / 1.3 | **2.1 (0.5)** / 1.3 | **2.0 (0.4)** / 1.3 | **1.9 (0.4)** / 2.0 |
| full rule, S 95% fixed 2.93 | 2.3 (0.5) / 1.7 | 2.5 (0.5) / 2.0 | 0.7 (0.3) / 0.7 | 0.6 (0.2) / 0.4 |
| mirrored b < 0: full rule, nested S | 2.2 / 1.0 | 1.8 / 1.0 | 1.4 / 1.6 | 2.3 / 1.5 |

Leak-free draws: 300 (S), 301 (I), 446 (A1), 457 (A12).

| Cell | S 95% abs t across draws (median [5%, 95%]) | share > 2.93 | shifted median per draw (median [5%, 95%]) | share >= +1.46 (all / leak-free) |
|---|---|---:|---|---:|
| S | 3.04 [2.84, 3.23] | 81.5% | +0.06 [-1.61, +1.80] | 11.4% / 9.3% |
| I | 3.06 [2.92, 3.22] | 93.4% | +0.02 [-1.60, +1.76] | 9.0% / 7.3% |
| A1 | 2.13 [1.54, 2.89] | 4.0% | -0.04 [-1.32, +1.19] | 2.3% / 0.4% |
| A12 | 2.31 [1.75, 2.90] | 4.4% | +0.02 [-1.33, +1.35] | 4.3% / 2.0% |

Nested minus fixed (full rule, paired, points): S -0.7 (SE 0.26), I -0.4 (0.20), A1 +1.3
(0.39), A12 +1.3 (0.36); the mirrored side alike (-0.5, -0.3, +1.1, +1.3). The SE of the
difference is paired over the same draws (chosen after the run; the card did not fix it). With
the per-rate MC SEs only A1 and A12 differ by more than 2 SE (S 1.1, I 0.6).

Alignment: r0 SD 0.24 (S, I), 0.17/0.16 (A1/A12); |r0| > 0.3 in 22-23% of S/I draws and 5-7% of
AR draws; no draw with r0 > 0.8, no near-rotation (best circular shift within +-24 months with
corr > 0.8); corr(r0, t) +0.38 (S, I), +0.19/+0.28 (A1/A12). Full rule among |r0| > 0.3: S 1.8%,
I 3.5% (n 217, 227); shifted median per draw among |r0| > 0.3: +0.29 (S), +0.13 (I).

Post hoc (after the card's run, not a card label): t + shifted + nested S kill, the rule a
common-dose gate would face with acf1 < 0.8 (IAAFT shown only): S 2.1%, I 2.6%, A1 2.4%, A12
2.2% (leak-free 1.3-2.4%).

## Reading (by the card's rule)

1. **W73's full rule keeps its size on its own design** (card label; its rate is below the
   nominal 5%, about 2%): nested false-pass rate 1.6% (S), 2.1%
   (I), 2.0% (A1), 1.9% (A12), leak-free 1.3-2.0%, far below the 7.3% line and below the
   nominal 5%; the mirrored side alike (1.4-2.3%). Without the S kill ("t + both ranks", the
   pre-#284 kill-only rule) 2.8-3.9%, also sized. The rule is not mis-sized on this design.
2. **Components:** the DK t alone is oversized for doses with B's own spectrum (one-sided 9.8% S,
   11.8% I; two-sided 19-21%, as W73's S null showed) but not for AR(1) doses with B's lag-1 or
   lag-12 acf (4.3-5.2%). The shifted family alone is far oversized for every slow common dose
   (17-25% for rank <= 2 of 41): likely because the 40 calendars k = 13..52 are a smooth wave in
   k, so they hold only a few independent values. With the t condition the shifted family is still oversized on
   S/I doses (8.1%, 9.3%); IAAFT rank alone keeps nominal size (4.2-6.0%) and "t + IAAFT" is
   sized (3.0-4.7%). The S kill alone is about the one-sided 2.5% it should be (2.2-2.9%).
3. **Nested vs shortcut:** S -0.7, I -0.4, A1 and A12 +1.3 points (paired SE 0.26 / 0.20 /
   0.39 / 0.36). The SE of the difference is paired over the same draws (chosen after the run;
   the card did not fix it). With the per-rate MC SEs only A1 and A12 differ by more than 2 SE
   (S 1.1, I 0.6). For doses with B's spectrum the S 95% |t| is typically 3.04-3.06 (W73's 2.93
   is at its 18th/7th percentile), so a fixed 2.93 is the looser kill there; for AR doses their
   own S 95% is about 2.1-2.3, so the fixed 2.93 is stricter (0.6-0.7%). The S kill's width is a
   property of the dose's spectrum against this outcome, which is why it must be re-estimated
   per dose (the #284 convention already does so for a real gate).
4. **The lean (+1.46) is ordinary under nulls with B's spectrum** (S: 11.4% of draws lean at
   least as far, 95% of per-draw medians +1.80; I: 9.0%, +1.76; leak-free 9.3% / 7.3%) **and
   unusual under AR(1) nulls** (2.3% / 4.3%, 95% +1.19 / +1.35). The shifted null of a common
   dose against one real world outcome is a slow wave whose offset depends on the dose's
   spectrum; a lean of this size is what B-like doses produce by chance on these rows.
5. **Alignment:** surrogates of B keep a moderate chance alignment with B (r0 SD 0.24, no
   near-copies); t rises with r0 (corr +0.38), and the full rule's rate is 1.3% among leak-free
   draws versus 1.8-3.5% among |r0| > 0.3. All-draw minus leak-free is +0.3 (S) and +0.8 (I),
   but also +0.7 (A1) and -0.1 (A12), whose doses are independent of B by construction, so the
   gap is within what conditioning on |r0| does anyway (subset MC SE 0.5-0.7). By the card's
   straddle rule no label moves (all and leak-free rates are both below 7.3% in every cell); if
   alignment inflates anything it is the S/I full-rule rates, so the reading is conservative.

**No verdict or count change:** W73 stays killed by R73; this lane adds no gate or mechanism
(counts as on `main` after W76, #316: 127 mechanisms, 29 tested by a strategy, none passed;
74 gates, five kill-only passes; bar 0.00079).

## Proposed, not adopted

- For a common-dose panel gate, the shifted family adds little: alone it passes 17-25% of nulls
  and with t 4-9%. If a future common-dose gate has acf1 < 0.8 (IAAFT shown only), the rule
  "t + shifted" would be oversized for B-like spectra (8-9%), but with the nested S kill it is
  sized (2.1-2.6%, post hoc). So: keep the S kill mandatory for common doses (it already is
  under #284); no other change proposed. The full rule keeps its size (card label); its rate is
  below the nominal 5% (about 2%); its power cost is not measured here (see follow-ups).

## Limits

- One design (W73's rows); one real outcome, so the rates are conditional on it (MC SE covers
  the dose draws, not the outcome's own sampling variance).
- S and I doses are built from the real B and stay partly aligned with it (r0 SD 0.24); W73's
  real t is +3.42, so aligned draws inherit part of that association. Leak-free rates are shown
  beside; the AR cells carry the reading without that issue.
- AR(1) Gaussian doses do not reproduce B's bounded, stepwise share shape or its fast acf
  decay jointly (A1 matches lag 1, A12 lag 12).
- Size only. No planted-signal power cells, so the cost of the S kill and of the conjunction is
  unknown.

## Do not redo

The size of W73's full rule (t >= 2, shifted rank <= 2/41 k = 13..52, IAAFT rank <= 2/41, nested
S kill) on W73's own 9,691 rows with S, IAAFT and AR(1) (phi 0.960 / 0.915) null doses, 1,000
draws each, nested S 1,000.

## Follow-ups (not run)

- DEEPER: power of the full rule versus "t + IAAFT" and "t + IAAFT + S" on W73's design
  (planted signal beta x z(m) in every market's outcome, 1x and 0.5x W73's b per SD), to price
  the S kill and the shifted family for common doses.
- DEEPER: why the DK t is oversized for B-spectrum doses but not for AR(1) doses with the same
  lag-1 or lag-12 acf (spectral shape of B versus the outcome's own low-frequency power; a cell
  with AR(2) doses matched to B's first 24 acf lags would separate it).
- WIDER: the same size grid on a second common-dose world design (another real world outcome,
  e.g. the equal-weight world series with NW, W73's cell 3), to see whether the 1.6-2.1% holds
  off W73's rows.
