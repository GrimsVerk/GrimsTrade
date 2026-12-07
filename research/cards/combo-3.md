# Card: combo-3 (fixed 2026-12-07 ~11:05 UTC, before any number of this test)

Record and diagnosis: [`../combo-3.md`](../combo-3.md), step 1. **What had been seen:** every
committed record the diagnosis cites, above all `results/deep-1-atlas.md` (full-train,
including section 2b, from which the threshold below is taken), combo-1's map and blends,
combo-2, wide-19's `cred-xs` (+0.047, z 0.95). No breadth-switched book and no own-vol overlay
on anything but `tsmom12` has been computed by this lane or, as far as `tries.md` shows, by
any other.

## The two combinations (no free parameter; nothing fitted on the test period)

Shared definitions, all from the protocol: an asset is eligible once it has a year of bars
(252 ETF, 365 crypto); trend = 365-calendar-day return above zero (`tsmom12`'s signal);
decisions on Fridays (`common.weekly`), weights repeated on other days; fills, costs (gym
defaults: 30 bps a side crypto, 2 bps ETFs) and the 1% band from `gym.simulate`, unchanged.

**A `bw-ew` (breadth switch: `tsmom12` <-> equal weight).** Each Friday, breadth b = share of
eligible assets in trend. If b > 1/3: hold every eligible asset at an equal slot 1/n (equal
weight). Else (b <= 1/3): `tsmom12` (equal slots, held only while in trend). The threshold is
the atlas's "off" boundary ("a third or less"), not tuned; no other value is run.

**B `bw-ov` (A under own-vol).** A's book scaled by own-vol with the rule of the live
`own_vol_70` (risk-menu-3's no-look-ahead form): sigma_m = sample std of the 52 complete
Monday-Sunday weekly sums of A's own daily gym returns up to the day before the 1st of month
m, x sqrt 52 (unknown until all 52 weeks lie after A's first invested day); on each 1st, k
solves mean(min(1, k / sigma)) = 0.70 over every monthly sigma known by then (expanding
window); share = min(1, k / sigma_m); 0.70 during the warm-up (fewer than 24 sigmas, or sigma_m
unknown); a sigma of 0 keeps the previous share. Weights = share x A's weights; rest cash.

Why these are not the earlier combinations: combo-1 and deep-1 blend sleeves at fixed or
fitted shares in every state (A switches by state, holding one book at a time); deep-1's
`switch` learned which model to use per state (here the map is fixed by the diagnosis);
`cred-xs` switches equal weight <-> all cash on the average drift (A keeps `tsmom12`'s in-trend
assets in the bear and triggers on breadth); `hedge-pair` and the fastcap line put own-vol only
on `tsmom12` (B puts it on a book that holds more in rebounds, the place own-vol fails).

## Twins

- A: `tsmom12` (the simpler rule; already logged baseline, re-scored with `log=False`).
- B: own-vol with exactly B's rule applied to `tsmom12` (the research form of `own_vol_70`,
  rebuilt here, logged once as `baseline` per set), so both sides use the same k rule and
  target (protocol's own-vol convention, rule X family: expanding k, one-year+ warm-up).
- Also shown, not twins: equal weight (bar 5), and for B also `tsmom12`.

## Readings

Primary (protocol): cash earns 0, Sharpe against 0. Second reading, carded as binding too
(diversifier-1's lesson, because A holds more than its twin): idle cash earns the 13-week
T-bill in the gym (`harness.bill_rates()`) and Sharpe is taken above that bill rate. A pass
needs both readings.

## Train bar (each combination on its own; all must hold)

Six assets, decisions 1994-02-01..2025-11-09.

1. **Project bar:** d = Sharpe(book) - Sharpe(twin), SE from the paired stationary bootstrap
   (block 20 days, 2,000 draws), z = d / SE >= **4.72** (`register/BAR.md`, rows through
   2026-12-07 08:16: N 1,178, measured N_eff 534; Bonferroni p <= 9.4e-05). Family bar of the
   combination line (deep-1 3, combo-1 2, combo-2 1, hedge-books-1 2, diversifier-1 1, this
   card 2 = 11 picks: one-sided p < 0.10 / 11 = 0.0091) is looser and only reported.
2. **Eras:** 1994-99 has one eligible asset (SPY), so A equals `tsmom12` there by
   construction; the book must be ahead of its twin in at least 3 of the other 4 eras
   (2000-09, 2010-16, 2017-21, 2022-25).
3. **Insurance kept (the reason `tsmom12` is live):** worst drawdown not more than 5 points
   deeper than the twin's, AND total return inside each of the two slow stock bears (dot-com
   bust 2000-03-24..2002-10-09, 2008 crisis 2007-10-09..2009-03-09) not more than 5 points
   below the twin's.
4. **Out of universe** (rule rerun unchanged: 8 other ETFs, 6 other coins, 4 indexes as one
   portfolio): d > 0 in at least 2 of 3 sets.
5. Sharpe above equal weight's (six assets).
6. Since 2003-01-01 not behind the twin.

Reported, not bars: stress-window returns (seven protocol windows) and the 182 days after
each (deep-1's rebound table), worst 12 months, average exposure, turnover, share of Fridays in
each breadth state, correlation of A with `cred-xs` (re-scored with `log=False` if the script
reproduces its logged Sharpe 1.09; otherwise omitted and said so), and where A gains and loses
by asset class.

## Kill rules

- d <= 0 on either reading: dead (no further discussion of a near miss beyond the numbers).
- Bar 3 fails: dead even if bar 1 passed (a higher Sharpe bought by giving up the slow-bear
  insurance is not a combination of strengths).
- Any other bar fails: fails the card; reported as a fail, no rescue variant in this lane.
- **Held-out year** (2025-11-11..2026-11-09): looked at once, only for a combination that
  passes every train bar, and passes there if not behind its twin. Otherwise unspent.

## Tries (logged by `lib/harness.py`)

- `variant` (idea `combo-3`): `bw-ew`, `bw-ov` on the six (2 rows; these are the picks).
- `baseline`: `ov-tsmom12` on the six and on each out-of-universe set (4 rows).
- `robustness`: both books on the three out-of-universe sets (6), both books and both twins
  with T-bill cash on the six (4; `tsmom12` with bills is re-scored if already logged, else
  logged here as `robustness`).
- Re-scores of already logged configurations (`tsmom12`, equal weight on every set) use
  `log=False`.

One script, `lib/combo3.py`, committed before its logged run; one logged run. If the run
crashes before finishing, the fix is noted and the run repeated; rows already written stay.
