# fastcap-1: a fast, daily risk forecast as a loss cap on `tsmom12`, against slow own-vol

Lane `fastcap-1` (DEEPER), card written 2026-12-02 ~13:20 UTC **before any number of this lane
was computed** (no trial run of any rule below). Seen before writing: conformal-1 (PR #251, its
record and card: the adaptive-conformal cap is own-vol in disguise; its 52-week forecast missed
21-38% of fast-crash weeks and rose only after the trough), `ownvol-anatomy-1.md`,
`risk-menu.md` (incl. risk-menu-3's expanding k), `vol-timing.md`, `vol-target` (card and
result), SUMMARY, and the S&P 500 index closes around the crash dates below (to fix peak and
trough days; no strategy number). Research only: fake money, cached keyless data (no download),
no change to the gym, the daily runner, the scoreboard, the workflows, the live strategies or the
`own_vol_70` paper book. Nothing after 2025-10-31 is read; the held-out year is not touched.

## What was tried before, and what is new here

- `vol-target` (t40/t25, 2026-11-12): a 20-day RMS volatility cap per asset on **equal
  weight** (buy and hold), weekly reset, an absolute 40%/25% target, against equal weight. Not
  on the `tsmom12` sleeve, not matched to own-vol, no crash-window test.
- `trend-vol` (tv40): per-asset 60-bar-half-life EWMA cap inside trend; slow.
- `vol-timing`, risk-menu (#110), pooled-1/2, ownvol-indep-1, ownvol-anatomy-1: own-vol on the
  sleeve with the **slow** 52-week forecast, monthly reset. conformal-1: the same forecast,
  weekly, with a conformal quantile.
- `vol-calm`, `vol-shift` (idea, untested), `vol-echo`, `turbulence`: on/off switches, not sizing.
- Re-entry rules #94, #96, #103: change the trend signal, not the size.

**Untested, and this lane's question:** the `tsmom12` sleeve sized **daily** by a **fast**
forecast of the sleeve's own next-day risk (a 10-day-half-life EWMA of its daily returns, or a
range-based estimator from the six's daily open/high/low/close), against the slow own-vol at the
**same average exposure**, scored **inside fast crashes** and on the calm-market and turnover
cost it pays for that.

A "loss cap" at a daily horizon with a fixed normal quantile (share = min(1, C / (z x daily
sigma))) is the same rule as a daily volatility target (share = min(1, k / sigma), k = C x
sqrt(365) / z), so the cap is expressed through k. **No conformal layer**: conformal-1 found
the conformal quantile moved little around the forecast (sd of log q 0.17; ACI against static
d -0.002, SE 0.021); with k solved for a fixed mean exposure a near-constant multiplier changes
nothing, so the card does not justify it. The question is the forecast's speed.

## Hypothesis

A fast forecast cuts the share within days of a fast crash's first large losses, while the
52-week forecast barely moves. **Hypothesis: at the same mean exposure, the fast-sized sleeve
loses at least a quarter less than slow own-vol inside the fixed fast-crash windows, does not
give that back in the three months after each trough, and keeps Sharpe within one SE.** One
direction. A pass is **description only**: no live change, and any pick would have to clear
`research/register/BAR.md` (N_eff 510, z >= 4.70), which a risk dial cannot.

## Data

- **The six (deciding):** the `tsmom12` sleeve on SPY, QQQ, TLT, GLD, BTC, ETH as risk-menu-3
  and conformal-1 built it (`lstrend2_run.tsmom12_sleeve()`: gym fills at the next open, gym
  costs, dividend-adjusted bars, daily excess over the 13-week bill on calendar days). Price
  cache copied from the conformal-1 worktree (git-ignored `research/data/`, 32 MB).
  OHLC for the range forecast: `research/data/adj/<ETF>.csv` (adjusted OHLC) for SPY, QQQ, TLT,
  GLD; `research/data/bars/<coin>.csv` for BTC, ETH.
- **US market (confirmation, EWMA only; no high/low):** Ken French's daily market (F-F factors
  daily, cache snapshot `french/2026-11-12`; total return = Mkt-RF + RF), the same paper
  `tsmom12` sleeve as conformal-1 (`conformal1.us_sleeve`, copied: Friday close vs 365 days
  earlier, position from the next session, 2 bps a side on each flip). **US-A,
  1930-07-01..1993-12-31: deciding for confirmation** (no overlap with the six).
  **US-B, 1994-01-01..2025-10-31:** shown, not deciding.

## Forecasts (all use data through day D only)

- **`ewma10`**: v_D = lambda v_{D-1} + (1 - lambda) x_D^2 on calendar days (x = the sleeve's
  daily excess return; weekends carry the coins' returns or 0), lambda = 0.5^(1/10)
  (half-life 10 calendar days), started at the mean of the first 30 squares; sigma = sqrt(365 v).
- **`range10`** (six only): per asset, the Garman-Klass estimator with the overnight gap
  (Yang-Zhang's extension): g_t = ln(O_t / C_{t-1})^2 + 0.5 ln(H_t / L_t)^2 - (2 ln 2 - 1)
  ln(C_t / O_t)^2 on the asset's own trading days, EWMA half-life 10 of the asset's own days,
  annualised x 252 (ETFs) or x 365 (coins). Correlations: EWMA (half-life 60 calendar days) of
  daily log close returns on calendar days (0 on an ETF's non-trading days). Sleeve sigma =
  sqrt(w' S w), S_ij = rho_ij s_i s_j, w = the gym's target weights decided on D.
- **`sigma52`** (the slow twin's forecast): own-vol's own forecast (`Sleeve.sigma`: weekly sums
  over the last 52 complete Monday-Sunday weeks, sd x sqrt 52).
- Robustness speeds (shown only): `ewma5`, `ewma21` (half-life 5 and 21 calendar days).

## Rules (all books: `tsmom12` sleeve x share + bills; conformal-1's overlay)

- **Daily books** (`fc-*` and the twin): on each day D, target = min(1, k / sigma(D)); the
  new share applies from D + lag's return (**lag 2, deciding**: information through D's close,
  a fill on D + 1, its first full day D + 2; lag 1, the risk-menu convention, is optimistic for
  the ETFs by the overnight gap and shown as robustness). The share is reset only if
  |target - drifted share| > **0.05** (a no-trade band; same for every daily book), else it
  drifts. Each reset costs **5 bps** on |change| x sleeve gross (riskmenu_run.mix's cost).
- **k of the fast books (no look-ahead):** re-solved on each 1st of a month from every daily
  sigma of that forecast seen so far, so that mean(min(1, k / sigma)) = **0.70** (own_vol_70's
  target, risk-menu-3's expanding rule); share 0.70 until 365 sigmas exist.
- **Selectable variants (two; both `variant` rows):** `fc-ewma10` (**main**) and `fc-range10`.
- **The deciding twin, `slow-d@<variant>`:** sigma52 on the same daily schedule, band, lag and
  cost, k solved (bisection) so its mean daily share over the scored window equals the
  variant's realised mean share. **In-sample matching, disclosed**: it uses the window, which
  can only help the twin.
- **Shown only:** `fixed@<variant>` (that share, reset every Friday); `own_vol_70` (frozen
  research form, monthly, risk-menu-3's `vt_expanding`); `fc-ewma10-w` (the fast forecast,
  reset only on Fridays: separates forecast speed from reset frequency, with its own weekly
  sigma52 twin); `fc-ewma10-lag1`, `fc-ewma10-noband`, `fc-ewma10-c15` (15 bps a reset),
  `fc-ewma5`, `fc-ewma21`, each with its own matched daily sigma52 twin.

## Windows

- **Six, S = 1997-02-01..2025-10-31** (conformal-1's S; every forecast past warm-up).
- **Fast crashes on the six (deciding set F6, S&P 500 closes, peak to first trough, each
  three months or less):** 1998-07-17..1998-08-31; 2008-09-19..2008-11-20;
  2011-07-07..2011-08-08; 2018-01-26..2018-02-08; 2020-02-19..2020-03-23. (1987 lies before the
  six's data.) Shown, not deciding: 2018-09-20..2018-12-24 (95 days); the protocol's slow
  windows 2008 crisis (2007-10-09..2009-03-09) and 2022 rate shock (2022-01-03..2022-10-12; 282
  days, not fast).
- **Rebound** of each fast window: trough + 1 .. trough + 91 days.
- **US fast crashes (rule, fixed now; no list was computed before this card):** on the French
  market total-return index, every day t whose level is at least 15% below the maximum of the
  preceding 92 calendar days opens or extends an episode; peak = the day of that maximum,
  trough = the episode's lowest day; overlapping episodes merge (earliest peak, lowest trough).
  Applied to US-A and US-B; the resulting lists are printed in the record (1987-10 should be
  one).
- **Calm days**: days in the window outside every fast-crash window (deciding and shown) and
  its rebound, and outside the two slow windows.

## Measures (per book and window)

Mean daily share; Sharpe on daily excess (365 convention); Sharpe difference d against the twin
(paired stationary bootstrap, mean block 20 days, 2,000 draws, seed 0; SE = sd of draws);
growth a year; worst drawdown; turnover a year (traded notional at resets) and cost a year;
**crash loss** = minus the summed log growth (excess + bills) over the fast-crash windows;
**crash + rebound** = summed log growth from each peak to trough + 91; per window: log growth,
share on the peak day, first day the share falls below half of it, and the part of the
window's sleeve loss taken before that day; **calm drag** = (mean daily excess of the variant
minus the twin on calm days) x 365.

## Kill rule and pass (decided on the six, window S, each variant against its own twin)

A variant is **dead** if any of these holds:

- **K1** (cuts crash loss): its F6 crash loss is not at most 0.75 x the twin's (at least 25%
  smaller). If the twin's F6 crash loss is <= 0 there is nothing to cut: K1 fails.
- **K2** (does not give it back): its F6 crash + rebound log growth is below the twin's.
- **K3** (Sharpe): d / SE < -1 against the twin over S.

If `fc-ewma10` survives on the six, US-A is checked with K1, K2 and K3 (its rule windows, its
own matched twin): all hold -> **"pass, description only"**; otherwise **"six only, not
confirmed"**. `fc-range10` has no US check (no high/low): at best "six only". Two selectable
variants: a pass of either is reported as one of two tries. Robustness books, US-B, `fixed`,
`own_vol_70` are shown, never deciding and never a reason to change the verdict. Five windows
from one history carry no standard error; the 25% margin is set so that a near tie fails.

## Counting (`tries.md`)

Two `variant` rows (`fc-ewma10@six-S`, `fc-range10@six-S`). `baseline` rows on the six: each
twin, each `fixed`, `own_vol_70` re-scored on S. `robustness` rows: the six robustness books
and their twins, and every US-A and US-B book. Appended when the run computes them (first run
only).

## Tests (offline, synthetic)

- EWMA and range estimators on known inputs (constant returns, a known high/low); the range
  estimator is never negative.
- No look-ahead: changing returns or bars dated after D leaves every share through D + lag - 1
  unchanged.
- The band keeps the share when the target moves less than 0.05; shares stay in [0, 1].
- The crash-window rule finds a planted 20% fall inside 30 days and ignores a 20% fall spread
  over a year.
