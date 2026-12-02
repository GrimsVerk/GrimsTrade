# conformal-1: size `tsmom12` so an adaptive-conformal bound on next week's loss stays under a cap

Lane `conformal-1`, card written 2026-12-02 ~13:05 UTC **before any conformal number was computed
in this lane** (no calibration run, no trial run). Seen before writing: the published own-vol
records (`risk-menu.md`, `results/risk-menu-3.json` incl. its k range 0.068..0.110 and last k
0.084 at 70%, `ownvol-anatomy-1.md`, `ownvol-indep-1.md`, SUMMARY) and the data spans. `grep -il
conformal research/` finds nothing before this lane: the idea is new to the record. Research
only: fake money, cached keyless data (no download), no change to the gym, the daily runner, the
scoreboard, the workflows, the live strategies or the `own_vol_70` paper book. Nothing after
2025-10-31 is read (the held-out year is not touched).

## Question

`own_vol_70` (#135) sizes `tsmom12` by a volatility forecast (share = min(1, k / sigma52)).
Volatility forecasts fail in fast crashes (SUMMARY: "it fails in fast crashes of three months or
less"). Adaptive conformal inference (ACI; Gibbs and Candes 2021, "Adaptive conformal inference
under distribution shift") gives an upper bound on next week's loss with no distributional model
and raises its quantile online after misses. **Hypothesis: sizing so that the ACI upper bound on
next week's sleeve loss, times the share, stays under a fixed cap gives fewer cap breaches and a
shallower worst drawdown than own-vol at the same average exposure, with no worse Sharpe.** One
pre-specified hypothesis, one direction. A pass is **description only**: no live change, and any
pick must clear `research/register/BAR.md` (now N_eff 510, z >= 4.70), which a risk dial with a
Sharpe edge near zero cannot.

## Data

- **The six (deciding):** the `tsmom12` sleeve on SPY, QQQ, TLT, GLD, BTC, ETH exactly as
  risk-menu-3 built it (`lstrend2_run.tsmom12_sleeve()`: gym fills at the next open, gym costs,
  dividend-adjusted bars, daily excess return over the 13-week T-bill on calendar days). Price
  cache copied from the ownvol-anatomy-1 worktree (git-ignored `research/data/`, 32 MB).
- **US market (confirmation):** Ken French's daily market (F-F factors daily, cache snapshot
  `french/2026-11-12`; total return = Mkt-RF + RF, bills = RF), 1926-07-01..2025-10-31, the
  series insure-1 / trend-1926 used. A paper `tsmom12` sleeve: on each Friday's close (the last
  session on or before the Friday) hold the market if its total-return index is above its level
  365 calendar days earlier (last session on or before), else bills; the position applies from
  the next session (an index has no usable open; protocol caveat: a fill at the signal's own
  close, the same for every book); 2 bps a side on each flip. Daily excess = position x
  (market - RF) - cost. **US-A, 1929..1993: deciding for confirmation** (no overlap in time with
  the six). **US-B, 1994-01-01..2025-10-31:** shown, not deciding (same calendar as the six).

## Rules (all books are `tsmom12` sleeve x share + bills; risk-menu's overlay)

The share is set at a reset from information through the day before the reset (risk-menu
convention: information through D, new share from D + 1's daily return; for coins that is the
next open, for ETFs it includes the overnight gap, the same for every book), drifts with the
sleeve between resets, and each reset costs 5 bps on the traded notional (|change of share| x
sleeve gross), as `riskmenu_run.mix`. My overlay must reproduce `riskmenu3_run.vt_expanding`
exactly on the six (a test).

- **`aci-main` (the conformal rule, the only selectable variant).** Decision every Friday D;
  new share from Saturday D + 1.
  - Forecast: v_D = sigma52(D) / sqrt(52), sigma52 = own-vol's own forecast
    (`lstrend2_run.Sleeve.sigma`: weekly sums over the last 52 complete Monday-Sunday weeks,
    sample sd x sqrt 52).
  - Score (revealed at D + 7): s_D = L_D / v_D, L_D = 1 - prod_{d = D+1..D+7} (1 + x_d), the
    sleeve's loss over the next week (excess of bills). No score where v_D is not finite or 0.
  - Calibration set at D: every score s_D' with D' + 7 <= D (expanding, from the sleeve's start).
  - ACI: q_D = the ceil((n + 1)(1 - a_D))-th smallest of the n scores (+inf if that rank > n,
    -inf if a_D >= 1); after each newly revealed score of a week whose bound was in force,
    a <- a + gamma (alpha - 1{s > q}). Start a = alpha.
  - Bound U_D = q_D x v_D (bound on the sleeve's next-week loss). Share = min(1, C / U_D) if
    U_D > 0, 1 if U_D <= 0, **0 if U_D = +inf** (ACI's infinite interval: cash).
  - Warm-up: share 0.70 (own-vol's warm-up share) until 52 scores exist; no a update before.
    If v_D is missing or 0, the share is kept (no reset).
  - **Settings, fixed here: target miss rate alpha = 0.10, step gamma = 0.005** (Gibbs and
    Candes' choice), **cap C = 1.5% weekly loss of the book (excess of bills)**. C is the
    normal 90% weekly loss at own-vol's published 70% k: 0.084 / sqrt 52 x 1.2816 = 1.49%
    (k from the whole train window: a look-ahead in the *level* only; the comparators are
    matched to the realised exposure, below).
- **Robustness settings (stated now, never selectable, shown only):** `aci-g02` (gamma 0.02,
  alpha 0.10) and `aci-a05` (gamma 0.005, alpha 0.05); C unchanged. `aci-main-lag2`: the main
  rule and its matched own-vol twin with the new share from D + 2 (one more day of delay).
- **Comparators** (each conformal setting gets its own, matched on the scored window):
  - `ownvol-w@s` (**the deciding twin**): weekly own-vol, share = min(1, k / sigma52(D)) on the
    same Fridays, same timing and costs, k solved (bisection) so the mean daily share over the
    scored window equals the conformal book's mean share s. Matching uses the window (look-ahead
    in the level), which can only help the twin. It isolates the conformal part: the same
    forecast, the same resets, only the adaptive quantile differs.
  - `fixed@s`: share s, reset every Friday.
  - `own_vol_70` (frozen research form, `vt-own 70% x` of risk-menu-3: monthly reset on the
    1st, expanding k for a 70% mean share, 24 monthly sigmas of warm-up) as is: the live book's
    form, exposure not matched, not deciding.
  - `aci-static` (gamma 0: split conformal on the expanding window, no adaptation): baseline,
    shows whether adaptation matters.

## Windows

- Six: **S = from the first 1st of a month on which both `aci-main` (52 scores) and
  `own_vol_70` (k solved) are past warm-up, to 2025-10-31** (expected about 1997-02).
- US-A: same start rule, to 1993-12-31. US-B: 1994-01-01..2025-10-31.

## Measures (per book and window)

- Mean daily share; Sharpe on daily excess returns (calendar days, 365 convention).
- Sharpe difference d against each comparator: paired stationary bootstrap of the daily excess
  series (mean block 20 days, 2,000 draws, seed 0), SE = sd of the draws, one-sided p.
- **Cap breaches**: Friday weeks D+1..D+7 inside the window whose compounded book excess loss is
  above C; count, rate (target for the conformal book: about alpha or less), most breaches in
  any 13 consecutive weeks.
- **Worst drawdown** of the total-return curve (excess + bills), worst week.
- Reset turnover (traded notional a year) and reset cost a year.
- Bound calibration (sleeve level): miss rate of U_D against alpha, overall and in fast-crash
  weeks, for `aci-main`, `aci-static` (and the robustness settings).
- Fast crashes (S&P 500 peak to trough within three months; fixed here): 1929-09-16..1929-11-13,
  1987-08-25..1987-10-19, 1990-07-16..1990-10-11, 1998-07-17..1998-10-08,
  2018-09-20..2018-12-24, 2020-02-19..2020-03-23; plus the protocol's 2008 crisis
  (2007-10-09..2009-03-09) and 2022 rate shock (2022-01-03..2022-10-12): each book's total
  return inside each window that its data cover, and breaches inside.

## Kill rule and pass (decided on the six, window S, `aci-main` against `ownvol-w@s`)

`aci-main` is **dead** if any of these holds:

- K1: its cap breaches are not at least 20% fewer than the twin's (count <= 0.8 x twin's).
- K2: its worst drawdown is not at least 1 point shallower than the twin's.
- K3: its Sharpe is worse by more than one SE (d / SE < -1).

If none holds on the six, US-A is checked with K1 and K2 (same rule, its own matched twin):
both hold -> **"pass, description only"**; otherwise **"six only, not confirmed"**. Robustness
settings, US-B, `own_vol_70` frozen and `fixed@s` are shown, never deciding and never a reason
to change the verdict. Sanity (not a test): `aci-main`'s sleeve-level miss rate must lie within
Gibbs and Candes' deterministic bound |miss - alpha| <= (max(a_1, 1 - a_1) + gamma) / (gamma T)
of alpha; outside it means a bug.

## Counting (`tries.md`)

One `variant` row (`aci-main` on the six, S). `baseline` rows on the six: `aci-static`,
`ownvol-w@s` and `fixed@s` for each conformal setting, `own_vol_70` frozen re-scored on S.
`robustness` rows: `aci-g02`, `aci-a05`, the lag-2 pair, and every US-A and US-B book. All rows
are appended when the run computes them (first run only).

## Tests (offline, synthetic)

- ACI hits its target miss rate on an iid series and on a regime-switching series (volatility
  jumps 4x for stretches): inside the deterministic bound, and the static (gamma 0) quantile
  misses the target on the regime-switching series.
- The overlay reproduces `riskmenu_run.mix` for monthly resets; shares never exceed 1 or go
  below 0; no share depends on a return dated on or after its reset (scrambling future returns
  leaves past shares unchanged).
