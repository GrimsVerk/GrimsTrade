# Card combine-xc-1: is a combination of four failed country-panel doses stronger than the best single one? (post hoc, descriptive, no gate)

Lane `combine-xc-1`, 2026-12-09 UTC, branch `combine-xc-1` (from `main` 24681687). Written and
pushed **before any outcome statistic of this lane was computed or read**: no return, no
dose-outcome number. Read before this card: the four parents' records, cards and code, and the
dose-only design output of this lane (`research/results/combine-xc-1-design.md`, from
`research/lib/combinexc1.py design`: rows, markets, months, dose correlations and N_eff, no
return value shown; the JKP returns were parsed only to decide which rows have their controls
present). Every parent's recorded result (t, rank, null percentile) was known before this card,
as the brief says.

**Status: POST HOC and DESCRIPTIVE.** Every year used here has already been read by at least
one parent. This lane can neither pass nor count as a gate: no W id, no mechanism, no change to
N, the bars or any verdict. Its rows in `tries.md` are `robustness` rows labelled post hoc.

## Question

Forecast-combination theory (Rapach, Strauss and Zhou 2010, RFS) says many weak predictors that
each fail alone can be useful together. Our country-panel gates on open data have each failed.
If the combination of their doses is **no stronger than the best single dose** on the same rows,
"no signal" is the better reading of the family than "many small signals". If it is clearly
stronger, the "many small signals" reading survives and a pre-registered combination on future
years may be worth a card.

## Components (doses as each parent's card defined them)

| Gate | Dose (known at the end of dose month m) | Predicted sign of the return | Inputs (cache, origin) |
|---|---|---|---|
| W121 (partisan-xc-1, PX1) | left share of the cabinet in office at the end of m (`partisanxc1.monthly`, `left_share`), 18 developed markets, dose months to 2022-12 | + | `wide-25/parlgov/2026-11-25/view_cabinet.csv` (ParlGov development version, CC0 release terms) |
| W126 (policy-rate-xc-1, PRX1) | BIS policy rate at the end of m more than 0.25 points above m - 6 (`policyratexc1_step1.hike`; euro members on the euro-area rate after joining) | - | `policy-rate-xc-1/2026-12-09/files/WS_CBPOL_csv_flat.zip` (BIS, open, cite BIS) |
| W127 (turnover-xc-2, TX1) | the as-known, year-demeaned turnover change of W127's gate key (m, R, t) (`turnoverxc2.build`: first-published WDI turnover, ln TR minus its own 5-year mean, minus the as-known same-year cross-market mean), held over the dose months whose outcome month falls in R | - | `turnover-xc-1/2026-12-09/api/` (World Bank WDI and WDI archives, CC BY 4.0) |
| W128 (top-share-xc-2, TS1) | the top 1% income share's deviation from its trailing mean in data year T - 3, from the series W128's step A chose per JKP market (pre-tax with WID quality >= 4, or fiscal; real data points only), held over the dose months whose outcome month falls in T | - | `top-share-xc-1/2026-12-09/wid/` (WID, open) |

Outcome and JKP presence: JKP country market returns, USD, value-weighted capped, monthly
(`snaps.DW3_JKP_PIN`, data-wide-3; CC BY-NC 4.0, statistics only, no row printed or committed).

**Not one of them is P8-origin, P0 or held**: W50, W53-W55 and every P8-origin design are out, as
the brief says. The `design` run under `research/lib/p8audit.py` exited 0 (no refusal); the
`run` will be run the same way and its exit code recorded.

**Deviations from the parents, fixed here:**

1. **One frame, one outcome.** The parents differ in outcome and horizon (W121: French dollar
   returns over m+1..m+12; W126: JKP return of m+1; W127 and W128: annual JKP returns). Here
   every component uses the same rows and the same outcome: the JKP USD return of month m + 1
   (n_stocks >= 10), with market and month effects, as W126. Annual doses are held over the
   twelve dose months whose outcome month falls in their outcome year, so each annual dose meets
   exactly the outcome months its parent used. For W121 the outcome is JKP, not French, and one
   month, not twelve: so each component's t here is **not** its parent's t, and the comparison
   is made only on this lane's rows (each component alone vs the combination, same rows, same
   specification).
2. **W128 is not restricted to its untouched keys.** W128 asked about the years the 2017 paper
   did not use; this lane asks a different question, and the untouched restriction would leave
   almost no common rows with W121. The JKP outcomes of those years were read already by W126
   (1996-2025, 57 markets) and W127. Stated as a limit.
3. **Common controls:** own return over m-11..m (c12), own return of m (c1), ln realised
   variance from daily returns over m-2..m (rv): the controls the parents share in some form.
   W126's rate-level control and W121's dividend-yield control are dropped (each is specific to
   one component). W126 alone on these rows is therefore not W126's specification.
4. W114 / R114 / W117 (EC survey confidence) are **not** included: the brief makes them optional
   ("only if the overlap allows"), their mechanism already has two failed replications, and
   adding them would cut frame A to European markets from 2006. Listed as a follow-up.

## Frames (fixed from the design counts, before any outcome)

- **Frame A (primary): all four components present.** 2,501 market-months, 18 developed
  markets, 216 months, dose months 2002-12 .. 2022-11. Dose correlations after market and month
  effects (signed): mean off-diagonal -0.041 (largest W121-W127 -0.171, W127-W128 +0.151);
  effective number of components 4.57 (about four independent doses). N_eff of the EW
  combination by the house rule 122 (mean-correlation) / 121 (participation ratio); single
  doses 41-121.
- **Frame B (secondary): W126, W127, W128** (without W121, which limits frame A to 18 markets).
  5,613 market-months, 43 markets, 276 months, dose months 1998-12 .. 2022-11; mean off-diagonal
  dose correlation +0.044; N_eff of the EW combination 291 / 227.

Rows: every component's dose at m, the three controls at m and the outcome of m + 1 present;
dose months 1996-01 .. 2025-09 (the frames end earlier because W121 and W127 do).

## Two fixed combinations

1. **EW (equal-weight mean of standardized doses):** each signed dose (dose x its predicted sign)
   divided by the SD of its market-and-month-demeaned values on the frame's rows (one constant
   per component), then the mean over the frame's components. Predicted b > 0.
2. **XW (expanding-window mean of per-gate forecasts, Rapach-Strauss-Zhou's mean combination):**
   for dose month m and each component k, b_k(m) = pooled OLS slope (no constant) of the
   month-demeaned outcome on the month-demeaned signed dose over the frame's rows whose outcome
   month is <= m (dose months <= m - 1); forecast = b_k(m) x (the signed dose at m minus its
   month mean); combination = mean over k. The first 60 dose months of the frame give no
   forecast (frame A: 1,766 rows with a forecast; frame B: 5,036). Predicted b > 0.

## Statistics (as the parents)

- Pooled OLS of the outcome (% a month) on the combined dose and the three controls, market and
  month effects by exact projection, **Driscoll-Kraay t by month, 12 Bartlett lags**
  (W121 / W126).
- **Earlier-dose calendars:** 40 shifts s = 25, 27, .., 103 months: every component's dose at
  m - s on the rows where all are present, the combination rebuilt on those rows (EW
  standardised on them; XW refitted with the shifted doses). Rank of the true t among the 41,
  most positive = 1.
- **#284 shared-phase null:** 1,000 shared-phase surrogates (`paneldksize1.shared_phase`, one
  random phase per frequency common to all markets, rank-remapped per market; seed 5661) of the
  combined dose on the frame's rows (for XW: of its forecast, a fitted series treated as a
  dose); the true t's percentile, the null's 95% quantile and 95% |t| quantile.
- **Each component alone** on the same rows, same controls and effects (signed so that the
  predicted direction is positive): b, DK t.
- Additive benchmark: t_add = (sum of the components' signed t) / sqrt(1' R 1), R the signed
  dose correlation matrix on the rows: roughly what the EW t would be if the components' signals
  simply added (an approximation; components differ in N_eff).
- Implied IR of the EW combination: t x 1.08 / sqrt(N_eff), with N_eff the smaller of the two
  design values (frame A 121, frame B 227), and its one-sided 95% upper bound
  (t + 1.645) x 1.08 / sqrt(N_eff).

## Reading rule (fixed now)

Let t_best = the largest signed t of a single component on the frame's rows. For each frame and
each combination:

- **"No signal" is the better reading** if the combination's signed t is **not above t_best**.
- **"Combination adds, but not beyond noise"** if it is above t_best but misses any of the
  parents' kill-only conditions read one-sided in the predicted direction: t >= 2, calendar rank
  <= 2 of 41, t above the null's 95% quantile and |t| above its 95% |t| quantile.
- **"Many small signals survives (post hoc)"** only if it is above t_best and meets all four.
  Even then nothing is counted or adopted: the follow-up would be a pre-registered combination
  on future years (a new card, its own gate).
- The primary reading is frame A, EW. Frame B and XW are shown and read by the same rule; where
  they disagree with the primary, the record says so and does not choose the stronger one.
- **Against the family tally (tally-11-open, equity IR95 0.249):** if every component carried a
  true IR of 0.249 in its predicted direction, a combination of about four nearly independent
  doses would carry a markedly larger IR (up to about 0.249 x sqrt(4.57) = 0.53 if they were
  fully independent and equally strong). The record states the EW combination's implied IR and
  its 95% upper bound against 0.249 and against 0.53: an upper bound below 0.53 says the family
  is not "each component at the tally's upper bound, all adding up"; an upper bound below 0.249
  says the combination itself is below the tally's upper bound. Descriptive only; it does not
  change the tally.

## Outputs

`research/results/combine-xc-1.md` (the one run), record `research/combine-xc-1.md`, `tries.md`
rows (kind `robustness`, variant cell starting "post hoc, descriptive, no gate"), next-steps
DONE entry with the WIDER follow-up (is a pre-registered combination on future years worth a
card?). One run; if the run fails for a mechanical reason, the fix and every output seen are
stated in the record.

## CPU

One process, BLAS threads 2 (cap: 2 worker processes).
