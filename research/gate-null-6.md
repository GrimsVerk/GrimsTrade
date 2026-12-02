# gate-null-6: a W58-like lean is ordinary for crisis-dominated weekly doses; the rank rule keeps its size; a regime flag for every dry run

Lane `gate-null-6` (2026-12-02, UTC; DEEPER methods lane). Methodology study: no strategy, no
backtest, no new gate, no new verdict, no count change. One convention followed from it: the run
lead adopted Part B's dry-run line for new single-series gates (descriptive only; see "Adopted"
below). Card:
[`cards/gate-null-6.md`](cards/gate-null-6.md) (pushed before any number, e3e2543). Code:
`research/lib/gatenull6.py` (`real`, `calib`, `sim1`/`simreport`: Part A; `flags`: Part B),
`research/lib/gatenull6_rows.py` (the older gates' rows, Part B), tests
`tests/test_gatenull6.py` (7, offline; the vectorised statistic equals `wide11_events.ols_dk`,
the gates' own fit core, to 1e-8, shifts included). Numbers: `results/gate-null-6-real.md`,
`results/gate-null-6-calib.md`, `results/gate-null-6-sim.md`, `results/gate-null-6-flags.md`.
No download: W58's cached NY Fed file and TLT bars, and each older gate's own cached inputs.

**Questions** (next-steps Lane queue 15(c) and 13(a)). (A) W58 `settlement-fails` (weekly,
lag-1 acf 0.68, so its surrogate family was shown only) had a shifted null that leaned toward
its predicted sign: median -0.30, five of 40 shifted t at or below -2 (k 95-105). How often does
that happen under no effect for a crisis-dominated weekly dose below the 0.8 "both" line, and
what is the current rule's false-pass rate for such doses? (B) #248's cheap diagnostic as a
function and a descriptive table over the single-series gates.

## Answer in six lines

1. **The W58-like lean is ordinary.** Under no effect, at least 5 of 40 shifted t past -2 occurs
   in **14.9%** of nulls when the real W58 dose is resampled with random timing (IAAFT, cell R)
   and in **8.8-12.7%** of the six spike cells (2 or 5 episodes, acf 0.55-0.78); together with a
   median <= -0.30 in 10.8% (R) and 3.5-4.7% (spike cells). Even Gaussian doses without spikes
   show it in 4.7-9.8%. Card: ordinary (>= 5% in R and in all six spike cells).
2. **The current rule keeps its size for such doses.** Shifted-only false passes, mean of the two
   signs: **3.7% in R**, 2.9-4.3% in the spike cells (largest single sign 4.7%), 3.0-3.8% for
   Gaussian doses; "both" with IAAFT 2.3-3.3%. Card: **not material** (line 5.9% / 7.3%), so
   **no threshold change is proposed**. Power of "both" against shifted-only at R^2 1%: about
   5 points lower (R 45.7 / 47.0 against 50.5 / 52.5; E2-68 48.4 / 49.2 against 53.5 / 54.4).
3. **Informative by the card's rule, in the reassuring direction: a lean makes a false pass
   rarer** (R 0.7% against 4.1%). P(pass | lean toward the predicted sign) 0.0-1.6% against
   3.0-5.2% without a lean. Partly
   mechanical: with five placebos past -2, rank <= 2 needs a true t beyond the fourth of them.
4. **Where W58's lean comes from (cell P, not a pure null).** One episode pinned at the real
   dose's autumn-2008 spike (2008-09-24), the rest random: the true t centres at **+1.03**
   (5/95% -0.02 / +2.09; W58 +1.16) and the shifted t at k 95-105 average -0.46 to -1.78 (W58
   -1.63 to -2.44); the lean toward b < 0 occurs in 24.1% of draws, toward b > 0 in 5.0%. A
   fails spike in the 2008 crisis, against TLT's rally then and its fall two years later, makes
   both W58's wrong-sign t and its leaning null without any effect. That cell favours b > 0
   (rank-only 16.4%, shifted-only false passes 5.1% for b > 0, 0.0% for b < 0).
5. **Part B: 6 of 18 computable single-series gates are flagged** (predicted sign on the side a
   post-2009 shift in dose and outcome alone would favour): W26, W29, W33, W35, W44, W49. All six
   failed. Of the three single-series kill-only passes, W32 (Delta_x +0.01) and W36 (-0.21, just
   under the 0.25 line, on the favoured side) are not flagged and W45 is n/a (5 rows before
   2009). W58 is not flagged (Delta_x -0.11, outcome -0.08).
6. **No verdict changes**; W58 stays dead (wrong sign). Adopted after review (run lead 2): the
   dry-run line for new single-series gates, descriptive only.

## Part A: crisis-dominated weekly doses against W58's real outcome

Outcome fixed at W58's 1,021 gate weeks (2004-03-17 .. 2025-10-01; TLT 4-week log return from
the first bar >= w + 9 days, four past-return controls, NW 4 by week). The vectorised statistic
reproduces `wide33b.fit`: b +0.3715, t +1.1569, and the 40 shifted t to 1.6e-15; shifted median
-0.30, 5 of 40 at or below -2, dose acf +0.683, top 5% of dose weeks 45.4% of its variance.

Doses: synthetic, placed on the real dose's 1,348 dates, so every shifted calendar drops the
same rows as W58's: L = AR(1) background (phi_b) + M episodes A exp(-(t - t_j)/8 weeks) at
uniform random weeks; x = L minus its trailing 52-week mean (W58's transform). Calibrated on
dose features only, before any t (500 draws per grid point):

| Cell | M | phi_b | A | mean acf1 | top-5% share |
|---|---:|---:|---:|---:|---:|
| G-55 / G-68 / G-78 | 0 | 0.56 / 0.69 / 0.79 | - | 0.555 / 0.685 / 0.781 | 27.7% |
| E2-55 / E2-68 / E2-78 | 2 | 0.375 / 0.581 / 0.737 | 10 | 0.552 / 0.682 / 0.779 | 46.2-46.8% |
| E5-55 / E5-68 / E5-78 | 5 | 0.334 / 0.554 / 0.724 | 7 | 0.550 / 0.678 / 0.780 | 45.2-45.4% |
| R | the real dose, IAAFT with fresh random timing | | | 0.68 | 45.4% |
| P | E2-68 with episode 1 starting 2008-09-24 | | | 0.69 | |

2,000 null simulations per cell; per simulation the true t, the 40 shifted t (k 27..105 odd)
and 40 IAAFT surrogates of that dose (batched IAAFT, up to 100 rounds: the Gaussian batches
stopped at 60-84 rounds; the spike, R and P batches and all four power cells ran to the
100-round cap). Seed 6006.

To regenerate: `gatenull6.py sim1 <cell> <dir>` for each of the 15 cells (G-55, G-68, G-78,
E2-55, E2-68, E2-78, E5-55, E5-68, E5-78, R, P, R-pow-, R-pow+, E2-68-pow-, E2-68-pow+; about
7 minutes per 2,000-simulation cell on one core), then `gatenull6.py simreport <dir>`, which
writes `results/gate-null-6-sim.md` (all tables below, including cell P's).

| Cell | shifted median: mean (5/95%) | lean 5 of 40 past 2: toward b<0 / b>0 | + median beyond 0.30 | shifted-only false passes b<0 / b>0 (mean) | both | P(pass given lean) vs not, b<0 |
|---|---|---|---|---|---|---|
| G-55 | -0.01 (-0.42 / +0.42) | 4.7 / 5.2 | 1.4 / 1.4 | 2.9 / 3.1 (3.0) | 2.2 / 2.5 | 1.1 vs 3.0 |
| G-68 | +0.00 (-0.48 / +0.49) | 6.2 / 7.4 | 1.6 / 3.1 | 4.0 / 2.9 (3.4) | 3.1 / 2.4 | 0.8 vs 4.2 |
| G-78 | -0.02 (-0.57 / +0.55) | 9.8 / 10.3 | 4.0 / 3.8 | 4.2 / 3.4 (3.8) | 3.2 / 2.7 | 0.0 vs 4.6 |
| E2-55 | -0.00 (-0.52 / +0.52) | 8.8 / 8.3 | 3.5 / 3.4 | 4.3 / 3.5 (3.9) | 3.8 / 2.9 | 0.0 vs 4.7 |
| E2-68 | -0.02 (-0.54 / +0.51) | 10.7 / 9.8 | 4.3 / 3.5 | 3.9 / 4.7 (4.3) | 2.9 / 3.5 | 1.4 vs 4.1 |
| E2-78 | -0.01 (-0.60 / +0.58) | 12.7 / 10.7 | 4.7 / 4.3 | 3.5 / 3.6 (3.6) | 2.6 / 2.9 | 0.4 vs 3.9 |
| E5-55 | -0.01 (-0.55 / +0.54) | 10.1 / 8.8 | 4.0 / 3.6 | 4.0 / 3.5 (3.8) | 3.7 / 2.9 | 1.0 vs 4.3 |
| E5-68 | -0.01 (-0.57 / +0.53) | 9.9 / 8.6 | 4.1 / 3.8 | 3.0 / 2.8 (2.9) | 2.5 / 2.1 | 1.0 vs 3.2 |
| E5-78 | -0.01 (-0.59 / +0.57) | 12.5 / 11.3 | 4.4 / 4.1 | 3.5 / 3.7 (3.6) | 2.9 / 2.7 | 1.6 vs 3.8 |
| **R** | +0.00 (-0.85 / +0.86) | **14.9 / 12.2** | **10.8 / 8.5** | **3.6 / 3.8 (3.7)** | 2.8 / 2.8 | 0.7 vs 4.1 |
| P (not a null) | -0.23 (-0.70 / +0.23) | 24.1 / 5.0 | 12.2 / 0.4 | 0.0 / 5.1 (2.6) | 0.0 / 4.1 | 0.0 vs 0.0 |

All rates in %. With 2,000 simulations the SE of a 4% rate is about 0.45 points, of a 10% rate
about 0.7. Full table (family SD, true-t spread, rank-only, the b > 0 conditionals):
`results/gate-null-6-sim.md`.

- **Lean**: ordinary by the card (R 14.9%, all six spike cells 8.8-12.7%). It rises with acf
  (G 4.7 -> 9.8%, E2 8.8 -> 12.7%), and spikes add 2.7-5.4 points at the same acf. The real dose,
  resampled, leans most: its shifted median's 5/95% band is -0.85 / +0.86, against about
  -0.55 / +0.55 for the synthetic doses, because its few extreme weeks (2003, 2008, 2009,
  2011) are fewer and larger than the generator's.
- **Size**: not material. The true t of these doses is a little wide (SD 1.13-1.24, 7-11% past
  |2|), and the shifted family is about as wide (SD 1.05-1.16), so the rank keeps the rule near or
  below nominal. The rank-only rate is 4.9-10.2% (R 10.2 / 9.3): the t >= 2 condition does the
  work, as #207 found for persistent doses.
- **Lean as a signal**: by the card's letter informative (R: 0.7% against 4.1%, a gap of 3.4
  points and a factor of 6), but in the reassuring direction: under the null a lean toward the
  predicted sign makes a pass rarer, not likelier, as gate-null-5 found for panel doses.
- **Power (threshold question only)**: effect planted so the dose explains 1% of the outcome's
  variance, 1,000 simulations per sign: R shifted-only 50.5 / 52.5%, "both" 45.7 / 47.0%;
  E2-68 53.5 / 54.4% against 48.4 / 49.2%: "both" costs about 5 points in both. Since the
  current rule is not material, no threshold change is proposed whatever these say.
- **Cell P** (reported, not counted): pinning one episode at the 2008-09 spike makes the shifted
  calendars at k 95-105 (about two years later, autumn 2010, when TLT fell) lean toward b < 0
  in about a quarter of draws (3 or more of k 95-105 past -2: 23.1%, against 1.2-3.6% in the
  null cells, R 3.2%; this k-window count was added after the card, as a description; table
  "Cell P" in `results/gate-null-6-sim.md`), and moves the true t to about +1 (median +1.03,
  5/95% -0.02 / +2.09; mean shifted t at k 95..105 -0.46 to -1.78). W58's pattern is what its
  2008 spike does to this outcome. The rule's
  error in P is on the b > 0 side (5.1%), which W58 did not predict.

## Part B: the regime-shift flag over the single-series gates

`gatenull6.regime_flag(dates, dose, y, sign)` and `gatenull6.dry_run_line(gid, flag, sign)`:
Delta_x and Delta_y are the dose's and the outcome's post-2008 mean shifts on the gate rows (in
SD), r_break = p (1 - p) Delta_x Delta_y, favoured sign = sign(Delta_x Delta_y); FLAG when the
predicted sign is the favoured one, |Delta_x| >= 0.25 and |Delta_y| >= 0.10; n/a with fewer than
24 rows a side. 22 gates rebuilt with their own modules, each reproducing its stored t to two
decimals (W25 and W26 on unadjusted closes, as their run used; with today's adjusted bars they
give -1.04 and -0.52); W19 and W20 not rebuilt (their files sit only in old worktrees; all
their rows are after 2009, so n/a either way). Out by the card: sparse event doses (W31, W37, W40, W18), W21 and W34
(one side of 2009 only), and the panel gates (W38, W39, W41, W41n, W50, W53-W57, and W59 from wide-34,
merged during this lane).

| Gate | rows pre / post | Delta_x | Delta_y | r_break | favoured / predicted | flag | stored |
|---|---|---:|---:|---:|:-:|---|---|
| W22, W23, W24 | 0 / all | - | - | - | - / + | n/a | fail |
| W25 `act-haven` | 418 / 1748 | +0.71 | -0.13 | -0.014 | - / + | - | fail (wrong sign) |
| W26 `failure-premium` | 469 / 875 | +0.37 | +0.23 | +0.019 | + / + | **FLAG** | fail (wrong sign) |
| W27 `congress-workload` | 778 / 875 | +0.03 | +0.14 | +0.001 | + / + | - | fail |
| W28 `refund-runoff` | 104 / 2895 | -0.62 | +0.33 | -0.007 | - / + | - | fail |
| W29 `temperature-premium` | 193 / 200 | +0.45 | +0.20 | +0.022 | + / + | **FLAG** | fail (t +1.63) |
| W30 `outbreak-premium` | 208 / 874 | +0.02 | +0.33 | +0.001 | + / + | - | fail |
| W32 `drought-inflation` | 78 / 198 | +0.01 | -0.18 | -0.000 | - / - | - | PASS, killed by R32 |
| W33 `margin-susceptibles` | 528 / 201 | +0.29 | +0.14 | +0.008 | + / + | **FLAG** | fail |
| W35 `solar-max-recession` | 1656 / 175 | -0.61 | +0.11 | -0.006 | - / - | **FLAG** | fail |
| W36 `grid-load-premium` | 420 / 199 | -0.21 | +0.17 | -0.008 | - / - | - (under 0.25) | PASS, killed by R36 |
| W43 `drought-food-margin` | 588 / 198 | -0.23 | -0.14 | +0.006 | + / - | - | fail |
| W44 `revision-noise` | 228 / 199 | +0.70 | +0.35 | +0.061 | + / + | **FLAG** | fail |
| W45 `arms-fear` | 5 / 177 | - | - | - | - / + | n/a | PASS, killed by R45 |
| W46 `ipo-heat` | 216 / 189 | +0.12 | +0.55 | +0.016 | + / - | - | fail |
| W47 `payout-ratio` | 216 / 174 | +0.03 | +0.49 | +0.003 | + / + | - | fail |
| W48 `inventory-build` | 216 / 187 | +0.07 | +0.51 | +0.009 | + / - | - | fail |
| W49 `bank-births` | 216 / 186 | -0.42 | +0.49 | -0.051 | - / - | **FLAG** | fail |
| W51 `card-credit` | 216 / 190 | +0.26 | +0.56 | +0.036 | + / - | - | fail |
| W58 `settlement-fails` | 251 / 770 | -0.11 | -0.08 | +0.002 | + / - | - | fail (wrong sign) |

- Six flags among 18 computable gates; every flagged gate failed. The read-off the card asked
  for: of the single-series kill-only passes, none was flagged (W32's dose has no post-2008
  shift; W36's is -0.21, on the favoured side but under the line; W45 is n/a). So the
  single-series passes in this record are not explained by a shared post-2009 break, and the
  flag would not have caught them; with three passes this is a count, not a test.
- r_break is small everywhere (|r| <= 0.061, W44): the flag marks the side a break favours, not
  a size. gate-null-4's simulation is what says a 0.5-1 SD shift matters for slow monthly doses.
- Multi-asset gates (W22-W25, W28) pool their assets' rows; W33's dose is its tested interaction
  F(m) x s(m); W27's is the count (the session dummy is a control).

**Adopted** (run lead 2, 2026-12-02, after the review of #272; without owner review because
nobody was available, the owner may reverse it; `docs/DECISIONS.md`, `protocol.md`): every new
single-series gate (card committed after #272 merges) prints `gatenull6.dry_run_line` in its dry
run and shows it on the record next to the verdict. Descriptive only: it never changes a verdict,
and the verdict rules are unchanged. Old gates are not re-run.

## What this changes in the record

Nothing in any verdict or count. It answers 15(c): a W58-like lean in a weekly crisis dose's
shifted null is ordinary (about 1 in 7 for W58's own dose with random timing) and harmless for
size; the 0.8 "both" threshold need not drop for crisis-dominated doses (the current rule stays
at 2.9-4.3% there). For W58 itself the lean and the wrong-sign t are reproduced by where its 2008
spike sits against TLT's 2008-2010 path (cell P). It answers 13(a)'s diagnostic half: the
function exists, the table is above, and the dry-run line is adopted for new single-series gates. The other half of 13(a), a placebo family that keeps the
outcome's regime alignment, is not built here.

## Guess against result

The card guessed the lean ordinary for E2/R (8-15%: found 8.8-12.7% and 14.9%) and uncommon for
G (found 4.7-9.8%: ordinary for G too at acf 0.68-0.78); the current rule near nominal (found 2.9-
4.3%, a little below the guessed 5-7% for spike doses); "both" 3-4% (found 2.3-3.3%) at a power
cost of 2-4 points (found about 5 in R); the lean not informative for a pass (by the card's
letter it is informative, in the reassuring direction); a handful of Part B flags (six) and W58
not flagged (right).

## Limits

- One outcome (W58's TLT rows) and one spike shape (exponential, tau 8 weeks, positive only); the
  generator's extreme weeks are less extreme than the real dose's (R leans more than every E
  cell).
- Cell P pins one date; it shows what the 2008 alignment does, not how likely such an alignment
  is for a fails-like series (fails do spike in crises, so it is not rare).
- Part B: the 2009-01 cut and the 0.25 / 0.10 lines are gate-null-4's guess, not estimated; Delta_y
  is the raw outcome's shift, not net of controls. W19 and W20 not rebuilt.
- IAAFT surrogates were batched (50 doses x 40); the stopping rule (no rank change anywhere in the
  batch) stops later than per-series stopping would. Spike, R and P batches hit the 100-round cap
  (as gatenull2's per-series IAAFT can), so their surrogates match the spectrum to the cap's
  precision, not to convergence.
