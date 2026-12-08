# Card tally-5: the IR map robust to the DK lag choice (DEEPER), and W64, R64, W74, R53 added to the IR tally (WIDER)

Lane `tally-5` (2026-12-07, UTC; DEEPER + WIDER meta lane, descriptive; tally-4's (#383)
follow-ups). **Card written and pushed before any number of this lane is computed.** No strategy,
no new gate, **nothing re-scored, no verdict or count change, no mechanism resurrected, nothing
adopted. Post hoc by construction:** every gate in the tally is a known fail, the yardstick was
chosen after tally-3, and the robustness maps are chosen after tally-4's readings were seen.

Known before the card (records only, no new number): tally-4's map and tallies (equity eleven
IR95 0.262, IR90 0.220, E-S1 / E-S2 0.326 / 0.355, without W41 0.288, leave one out largest W39
+20%; bond six J2 0.393, independent 0.419), and the gate-null records of W64, R64, W74, R53 (all
fails; W64 and R64 gated on calendar-year permutations, R53 on per-country IAAFT, none of the
three with shifted calendars; W74 on 40 earlier-dose calendars, IAAFT and the shared-phase S
kill).

## Questions

- **A (DEEPER).** tally-4's map IR_g(r) = delta_g(r) / sqrt(Y_g) measures delta with each gate's
  own finite-lag Bartlett DK long-run variance, which can understate it for slow doses on
  overlapping outcomes. How do each gate's IR and the equity / bond IR95s move when the long-run
  variance in delta is estimated (A1) with a longer Bartlett window and (A2, A3) from
  non-overlapping block sums of the position's period returns?
- **B (WIDER).** With W64, R64, R53 (equity) and W74 (bond, W66's dose) added, which common IR do
  the failed panels rule out at 95%, and does any single gate carry the reading?

## A: the robust maps (fixed now)

At k = 0 the planted term is the regressor, so per draw t(0) - t(r) = beta_r sxx / sqrt(V), with
V the long-run variance of the period sums g_p of the score (dose net of controls times the
residual), unchanged by beta (tally-4: delta on the sqrt line to 4e-16). So a different V changes
each draw's planted shift by sqrt(V_gate / V_alt), exactly:

  delta_alt(r) = mean over draws of (t(0) - t(r)) x sqrt(V_gate / V_alt).

Per draw this needs the drawn dose: **every cached draw is regenerated** from its stored seed
(tally-1's W38 / W57 and panel-power-1's W39 PS cells, tally-2's J joint batches, tally-3's PS
cells and J2 joint batches), and **check A0** (before any robust number): the regenerated draws'
own-lag V reproduces every cached t at r 0 and at r 1% within 1e-8 (a gate that fails is named
and keeps tally-4's map in every robust reading).

- **A1, longer Bartlett window:** Bartlett lags 2L + 1 (window doubled from L + 1 to 2(L + 1)),
  L the gate's own DK lags (W50: 1 -> 3; JST gates 2 -> 5; quarterly five 4 -> 9 as their own L
  is; W41 6 -> 13; bond 18 -> 37).
- **A2, non-overlapping annual position returns:** V = sum over calendar years of (sum of g_p in
  the year)^2: the variance of the position's non-overlapping annual P&L (blocks of 12 months, 4
  quarters, 1 year from the first DK period of the k = 0 sample; a last partial block counts).
  For annual gates this is the no-lag variance (shorter than their own window; shown, not used
  for the proposal below).
- **A3, non-overlapping blocks covering the DK window:** as A2 with blocks of the smallest whole
  number of years >= L + 1 periods (annual gates with L 2: 3-year blocks, L 1: 2-year; bond L 18:
  2-year blocks; W41 L 6 and the quarterly five: 1 year).
- Per gate: V_alt / V_gate (median over draws), the number of blocks (A2 / A3), IR at r 1% and the
  single-gate IR95 on each map. Every tally of tally-4 (equity main, E-S1 / E-S2, without W41,
  leave one out; bond J2, independent) is re-read on A1, A2, A3; pass booleans per draw are
  unchanged (rule (d) as stored), only the r each IR maps to moves.
- **Few blocks:** delta is a mean of 1 / sqrt(V) over draws, so a V from few blocks (n_B) is
  biased up by about 1 + 3 / (4 n_B); n_B is reported and a gate with n_B < 10 is named.
- **Proposal rule (the lead decides):** if A1 and A3 each move the equity and the bond IR95 by
  less than 10% (relative), propose keeping tally-4's map as the headline and citing the A1 / A3
  range beside it. Otherwise propose A1 (one change to the gate's own estimator, no few-block
  bias) as the headline, with tally-4's and A3's readings beside it. A2 is shown, not proposed.

## B: the four additions (fixed now)

**Adapters (before any power number).** Each gate's rows and dose are built by its own code
(copied from its `main` up to the rows: `wide37` W64, `reversal3rd1` R64, `affinetp1` W74,
`hhcredit1_r53` R53); the design is captured from the gate's own `gatepower.dk_fit` at k = 0
(tally-3's `capture`) and turned into a `gatenull5.Panel`. **Reproduction** (tally-3's checks
1-3): the adapter t at k = 0 equals the gate's own fit within 1e-8 and the record t within its
printed rounding; rows equal the record (W64 1,056, R64 175, W74 1,636, R53 415); at every one of
the gate's own shifted calendars (W74: k = 61..139 months, odd) the adapter t equals the gate's
own fit within 1e-8 with equal rows. **A gate that fails is dropped, with the reason**, before
any power number. R64 reads cached Yahoo files as they are (no request).

**Draws (new simulation; seeded, checkpointed per batch of 25; SEED 3625).**

- **W74 extends tally-3's joint bond draw:** its drawn dose is W66's drawn dose of the same J2
  batch (tally-3's stored seeds, same phases), restricted to W74's four countries and demeaned
  across them, on W74's months. Valid because demeaning across seven and then across four equals
  demeaning across four. **Check B1:** on the real data, that map of W66's real dose equals W74's
  own dose on every W74 cell within 1e-10, and W66's grid covers every W74 dose cell needed at
  k = 0 and every shift; if not, W74 gets its own PS draws (independent of the other bond gates)
  and the bond tally treats it as independent (named).
- **R53, W64, R64:** own PS cells (shared-phase surrogates of the gate's own dose, real outcome
  fixed), 1,000 draws each, independent of each other and of every other gate (by assumption, as
  tally-3's new gates; the bounds below cover the JST ones).
- Fit and rule as tally-3: planted lag-0 slope of partial R^2 r on the predicted side (W74
  predicted > 0, y -> -y; W64, R64, R53 predicted < 0), r grid tally-2's 0-4%, nested S 1,000,
  IAAFT 40 per market. **Rule (d)** for W74 (shifted rank <= 2 of 41). **Rule (d')** for R53, W64,
  R64, which have no shifted calendars in their gate runs: rule (d) without the shift condition
  (t, IAAFT rank <= 2 of 41, abs t above the nested S 95% line); W64 / R64's permutation null is
  replaced by per-market IAAFT, as tally-3 replaced W41's random months. (d') power is an upper
  bound on what the gate's own conditions plus a shift condition would give, so these three
  enter in a labelled reading.
- **IR map** as tally-4 (W74 12 periods a year; W64, R64, R53 1), and on A1 / A2 / A3.

**Readings (all post hoc):**

- **Equity:** tally-4's main (eleven) and **with additions** (eleven x R53 x W64 x R64,
  independent), IR90 / IR95, on tally-4's map and on the proposed robust map; E-S2 with
  additions (the JST gates W38, W39, W41n, W64, R53 and W41 bounded by their min, as tally-3's
  E-S2 group extended). Check E (reported only): real pooled dose correlation of the new JST
  pairs sharing a calendar (W64, R53 with W38, W39, W41n and each other).
- **Bond:** tally-4's J2 six and **with W74** (seven, J2 joint), IR90 / IR95, independent product
  beside it.
- **Leave one out**, with additions, equity and bond; **the 25% line:** a gate whose removal
  raises the with-additions IR95 by more than 25% (relative) is named as carrying it.
- Per new gate: rule (d) / (d') power at r 0 / 0.5 / 1 / 2 / 4%, mean t at r 0, IR at r 1%,
  single-gate IR95.

## What it would imply, and what not

A: whether tally-4's headline (equity 0.26, bond 0.39) depends on the DK lag choice, and which
map the headline should use (a proposal; the lead decides). B: whether the four panels left out
change the readings. Neither says anything about any one mechanism, effects that differ across
gates, or the day / week panels. **No past verdict changes, no count or rule changes; nothing is
adopted.**

## Guess (before any number)

A: the slow-dose bond gates' V rises most on A1 / A3 (V ratio 1.3-1.8, IR at r 1% down 15-25%),
the quarterly five and W41 move little (< 10%); equity IR95 falls by 5-10% (0.24-0.25), bond by
10-20% (0.32-0.35); so A1 proposed for bond, close call for equity. B: all four adapters
reproduce; W64 and R53 weak (rule (d') at r 1% 20-35%), R64 very weak (175 rows, < 15%), W74
weak (< 20%, a level outcome on a slow dose, DK 18); with additions the equity IR95 falls by
5-15%, bond by 0-5%; no gate carries either.

## Size and data

No download (0 bytes; no request to any Yahoo Finance host; R64's cached Yahoo files read as
they are). CPU only, at most 4 processes x 2 BLAS threads, < 3 GB RSS in all. New per-draw
summaries in the local cache (`tally-5/`, a few MB). Code `research/lib/tally5.py` (pure pieces
tested offline in `tests/test_tally5.py`), pushed before the first run. Record
`research/tally-5.md`; results `research/results/tally-5.md` and `.json`. Tries: `note` rows
only.
