# Card shift-wave-2: on panel DK designs with an own-normed dose (W39, W55, W56), is the shifted rank mis-sized, does the own-norm step change that, and does the full adopted panel rule keep its size?

Lane `shift-wave-2` (2026-12-07, UTC; DEEPER methods lane, desktop; simulation). Follow-up of
shift-wave-1 (#339): "the same paired study on a panel DK design with an own-normed dose (W39,
W55, W56)". Methodology study: no strategy, no backtest, no new gate, **no verdict changes, no
count change, nothing adopted**; anything below is proposed at most (rule changes are the
owner's open decisions). **Card written and pushed before any simulation result of this lane is
computed.**

## Question

shift-wave-1 showed on single-series designs (W80, W51; Newey-West t) that the shifted rank
alone (rank <= 2 of 41 earlier-dose calendars) passes 9.8-17.4% of null doses with a memory of a
year or more, that the 60-month own-norm step makes it smaller than for the same raw series as a
level, that the step makes the offset family of a trending series wave only partly, and that
"both" (t >= 2, shifted rank and IAAFT rank) keeps its size at 1.5-3.8%. The panel gates' rule
is different: a Driscoll-Kraay (DK) t on a cross-country panel with market dummies, the shifted
and per-market IAAFT ranks, and for gates carded after #284 a kill condition from a
shared-phase (S) null of the gate's own dose. On the real rows of three panel gates whose dose
is a raw series put through an own-norm step:

1. Is the shifted rank alone mis-sized for null doses, by how much, and does the gate's
   own-norm step make it better or worse (paired, same raw draws)?
2. What is the size of t >= 2 (DK) on the predicted side, of t with the shifted rank, of t with
   both ranks, and of the **full adopted panel rule** (both ranks plus the #284 S-null kill)?
3. Does the own-norm step make the wave in k of the shifted family on a panel design, and where
   do the three gates' real shifted families sit in the null?

## The three designs (real rows, outcome, controls, DK lags and shifts; only the dose is replaced)

| Gate | panel | own-norm step (the gate's own) | after the step | DK lags | shifts | predicted side |
|---|---|---|---|---:|---|---|
| W39 `bank-capital-premium` (jst-gates-1, #210) | JST annual, 16 countries, 1,285 rows, outcome years 1925-2020 (no 1939-1946) | lev(t) minus the mean of lev(t-10..t-1) | z per country; not demeaned by year | 2 | k = 5..44 years | b < 0 |
| W55 `house-price` (house-price-1, #261) | 21 markets, quarterly, 2,500 rows, d 1978Q1-2024Q3 | 3-year log change: r(q) minus r(q-12) | demeaned across markets by quarter | 6 | k = 13..52 quarters | b < 0 |
| W56 `house-value` (house-value-1, #265) | 18 markets, quarterly, 2,615 rows, d 1985Q3-2024Q3 | gap to the trailing ten-year mean: r(q) minus the mean of r(q-39..q) | demeaned across markets by quarter | 6 | k = 13..52 quarters | b < 0 |

The designs are taken from the loaders that reproduced them in the earlier methods lanes:
`dksmallt1.load_design("W39")` (a `gatenull5.Panel` of W39's rows; reproduction t +0.1734,
1,285 rows) and `paneldksize1.load_gate("W55" / "W56")` (t -1.37 / -2.24, 2,500 / 2,615 rows);
statistic `gatenull5.dk_t` (Frisch-Waugh on controls and market dummies, DK by period),
imported, not edited. W55's step is a difference, not a trailing-mean gap: it is the gate's own
step and is used as such (the shifted placebo of a differenced dose is the closest panel
analogue to W80's; the record says which gate drives any difference).

**Code check before any draw (else that gate stops):** on the real dose, `gatenull5.dk_t` at
k = 0 and at **all 40 shifts** must equal the gate's own fit to 1e-6 (W39: `jstgates1.stat` via
`panelsnull2.load_gate`; W55 / W56: `hhcredit1.fit` at shift k) and reproduce the records' t and
shifted ranks (W39 19 of 41; W55 5 of 41 from the predicted side; W56 11 of 41). The first
1,000 draws of the S arm (below) must regenerate the earlier lanes' stored S t to 1e-8
(panel-snull-2 `W39-S.npz`; panel-dk-size-1 `W55-S.npz`, `W56-S.npz`).

## Null doses (no link to the outcome by construction)

A raw series r(i, period), independent across markets for the synthetic generators, is drawn on
the gate's period grid extended back by the step's window (10 years, 12 quarters, 40 quarters).
Two arms from the **same** raw draw (paired):

- **N (own-norm)**: the gate's own step applied to r, then the gate's own after-step (z per
  country over its defined years for W39; demeaned across markets by period for W55 / W56).
- **L (level)**: r itself, with the same after-step.

Both are read only where the real dose is defined (the real mask, including W56's 2012Q2-2013Q3
gap and each market's start), so rows and shifts are those of the gate.

Raw generators, memories matched in calendar time to shift-wave-1's monthly arms:

| Generator | monthly phi in shift-wave-1 | quarterly phi (W55, W56) | annual phi (W39) |
|---|---|---:|---:|
| WN white noise | 0 | 0 | 0 |
| A96 Gaussian AR(1), stationary start | 0.96 | 0.885 (0.96^3) | 0.613 (0.96^12) |
| A99 Gaussian AR(1), stationary start | 0.99 | 0.970 (0.99^3) | 0.886 (0.99^12) |
| RW Gaussian random walk, started at 0 at the extended grid's start | 1 | 1 | 1 |

Plus one direct arm per gate:

- **S**: #284's shared-phase surrogates of the gate's **real dose** (`paneldksize1.shared_phase`:
  each market's values kept, one random phase per frequency common to all markets, demeaned by
  period where the gate's dose is, i.e. W55 / W56 yes, W39 no), on the earlier lanes' seed
  streams (W39 `[1442, 1, 1]`, W55 `[7474, 2, 1]`, W56 `[7474, 3, 1]`, batches of 25). Not paired
  (no raw series); it keeps the real dose's cross-market timing, which the independent synthetic
  arms do not.

Cell-arms: 4 generators x 2 arms + S = 9 per gate, **27** in all.

## Per draw

- b and DK t at the true calendar; the 40 shifted t (the gate's shifts, each on the rows the
  gate keeps at that shift); the rank of the true t among the 41 from the predicted side (b < 0:
  from the bottom) and from the mirror side.
- **Wave statistics** of the 40 shifted t in order of k (shift-wave-1's `wave_stats`): A (SD),
  R1 (lag-1 autocorrelation along k), LF (share of the two lowest harmonics), **WA = A x
  sqrt(LF)** (primary).
- **Nested IAAFT rank** (the "both" rule's second family; `paneldksize1.surrogate_rows`, 40
  IAAFT surrogates of each market's null dose over its defined periods, independent across
  markets, <= 30 rounds, as the gates did): computed for every draw with abs t >= 2 (the only
  draws where it can matter for the rules below).
- **Nested S-null kill** (#284 / DECISIONS 2026-12-02): **400** shared-phase surrogates of the
  draw's own null dose (same function and demeaning as the gate), the 95% quantile of their
  abs t; the draw passes the kill condition if its abs t exceeds it. Computed for every draw that
  passes t, the shifted rank and the IAAFT rank on either side (the only draws where it can
  matter). DECISIONS uses 1,000 S draws per gate; 400 per nested draw is a compute cut, stated
  here (dk-smallt-1 used 399).

## Rules measured (rates in % of draws, predicted side; the mirror side beside)

- **R** shifted rank alone: rank <= 2 of 41 (nominal 2/41 = 4.88%).
- **T** t-only: b < 0 and t <= -2 (DK). Beside: P(abs t >= 2) and the 95% abs t.
- **TR** t and the shifted rank.
- **TB** t and both ranks (shifted, IAAFT).
- **FULL** the full adopted panel rule: TB and abs t above the nested S 95% quantile.
  W39's own extra conditions (both halves b < 0, no-suspect years b < 0, returns-side bootstrap
  p) are left out: W39's FULL is an upper bound (as in panel-snull-2).

## Draws, seeds, precision (fixed now)

- **2,000 draws per cell-arm**; N and L of a generator share the raw draws.
  MC SE of a rate: 0.48 points at 4.9%, 0.58 at 7.3%, 0.80 at 15%; paired SE of N minus L shown.
- Seeds: raw series `numpy.random.default_rng([8102, gate, generator])` (gate 0/1/2 = W39 / W55
  / W56; generator 0..3 = WN / A96 / A99 / RW), batches of 25 in order; nested IAAFT
  `[8102, gate, generator, arm, 1]` per batch (arm 0 N, 1 L, 2 S; S arm generator 4); nested S
  `[8102, gate, generator, arm, 2, draw]`.
- Checkpoints: one npz per gate and cell-arm in the local cache (`shift-wave-2/`), written as
  each finishes; a rerun skips finished cell-arms. CPU only, one or two worker processes.
- One run. If it would take more than about 45 minutes of wall time, cut in this order (never
  draws per cell): the WN cells, then the A96 cells; the record says which.

## Reading rules (fixed now)

1. **Shifted rank mis-sized** in a cell-arm if R > 7.3% (1.5 x nominal, gate-null-2's line);
   **clearly** if R minus 2 MC SE > 7.3%. The own-norm step **improves / worsens** R in a
   generator if the paired difference N minus L is beyond 2 paired SE.
2. **Rule sized**: the panel lanes' line, a false-pass rate <= 5.9% on the predicted side (#284's
   card). Read for T, TR, TB and FULL in every cell-arm.
3. **What would propose a rule change (fixed now):** FULL over 5.9% with FULL minus 2 MC SE
   above 4.88% in **any** N or S cell-arm of any of the three gates (the arms that look like a
   real own-normed dose), or in an L arm of A96 / A99 (persistent level doses). Then the lane
   proposes, as an open decision for the owner, that panel gates with such doses need a gating
   family that keeps the dose's memory and timing (#284's open proposal 2, S surrogates as the
   gating family, or a nested S threshold from the raw series), named with the cells that
   failed.
   **What would not:** FULL <= 5.9% (or within 2 MC SE of 4.88%) in all those cells. Then no
   rule change is proposed, however mis-sized R, T, TR or TB are; if TB is over the line where
   FULL is not, the record says the #284 kill condition does the work on these doses (supports
   keeping it; no change). A mis-sized R alone never proposes anything (the panel rule never
   uses R alone).
4. **"The own-norm step makes the wave"**, read on WA in the persistent generators A99 and RW
   (the gates' raw series are of this kind) on each gate, with the ratio of medians N / L and the
   paired share P(WA_N > WA_L): **yes** if ratio >= 1.25 and paired share >= 65% in all six
   gate-generators and no WN or A96 level arm has a median WA within 20% of the same gate's A99
   / RW N arms; **no** if ratio <= 1.10 in all six; **partly** otherwise (shift-wave-1's rule on
   the panel).
5. **The real families**: each gate's real shifted family (its 40 t's) gets WA, A, LF, R1 and
   their percentiles in the S arm and the A99-N and RW-N arms (descriptive; all three gates stay
   failed).
6. Whatever the outcome: descriptive, **nothing is re-scored, no verdict or count changes, no
   rule is adopted here**.

## Guess (before any number)

- S arm reproduces #284 and panel-snull-2: P(abs t >= 2) about 6% (W39), 17% (W55), 35% (W56).
- Synthetic arms (independent markets): T 3-7%, P(abs t >= 2) 7-14% (#284's SI 8.8-14.4%).
- R mis-sized in every A99 / RW cell-arm (10-25%), N lower than L for RW (the step improves it),
  WN near nominal (5-7%) on the quarterly designs.
- TB under 5.9% in the synthetic arms; over it for W56's S arm (#284: 10.3%); FULL <= 3% in every
  cell-arm, so **no rule change** (60%).
- Rule 4: partly (70%).
