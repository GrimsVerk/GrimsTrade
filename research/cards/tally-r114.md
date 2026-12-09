# Card tally-r114: R114 enters the equity family through an adapter that re-scales per calendar (the gate's own design inside the PS draws); the equity readings re-read

Lane `tally-r114` (2026-12-09, UTC; follow-up of tally-8 / tally-9, descriptive; brief from
desktop lead 2). **Card written and pushed before any number of this lane is computed.** No
strategy, no new gate, **nothing re-scored, no verdict or count change, no mechanism
resurrected, nothing adopted. Post hoc by construction:** R114 is a known fail and the tally is
a descriptive reading of a run of known fails, never a test of any mechanism.

Known before the card (records only, no number of this lane): tally-1 to tally-8 and their
headlines (tally-8: equity common r without W41 0.35% (0.43% without R111), J3 0.51%, equity IR
0.223 (eleven) / 0.193 (with additions); bond unchanged); tally-8's check file (R114's adapter on
the k = 0 scale reproduces the gate's k = 0 fit, t -2.098655, 2,864 rows; its own re-scaled
calendars differ from the k = 0-scaled ones by up to 0.62 in t, median 0.14; real-t rank 1 of 41
on its own calendars, 4 of 41 on the k = 0 scale, so dropped by the rank-side rule; its own
calendars use 1,438 row-calendar instances, over the 40, that the k = 0 rows lack); tally-9 (PR
#519, not merged when this card is written: W125 enters, horizon map, cross-calendar check E,
generic Frechet chain; its readings as printed in its record); R114's record
(`sentiment-eu-rep-1.md`: t -2.10, rank 1 of 41, killed W114 on the joint-null condition).

## Family entry (tally-7's rules, unchanged; decided here)

The rules (tally-8 card): **failed panel gates** (pooled over several markets, Driscoll-Kraay t
by period) **with a one-period-return-type outcome whose design loads into the PS fitter**,
split by asset class; single-market and day / week / event panels out; passes under their own
rule out; replications enter like gates; J3 needs a one-year return outcome.

R114 (#480): 16 EC survey countries, JKP 12-month USD return (mean monthly return over m+1 ..
m+12), four controls, z within country, country dummies, DK 12 by month; FAIL. By these rules
it is **equity, rule (d), and joins J3** (tally-8's card table said the same). tally-8 dropped
it only at the check, because its fitter shifted a dose scaled once at k = 0 while the gate
re-scales the dose (and its controls) within country on each calendar's own rows.

**Decision: R114 enters if and only if the new adapter passes every check below.** "Loads into
the PS fitter" is met with one stated extension: `panelpower1.batch_stats`'s steps unchanged,
plus (i) each calendar s fitted on its own rows with its own basis (the gate's own
`sentimenteu1.design` on `sentimenteurep1.gate_rows(shift = s)`: controls z within country on
those rows, country dummies), and (ii) a re-scaling hook that z-scores every fitted dose column
within country on the fit's own rows (k = 0, the 40 calendars, the IAAFT surrogates and the
nested S draws), exactly as the gate's own fit and its own S null do. With the identity hook and
the k = 0 rows for every calendar the extended fitter equals `panelpower1.batch_stats` (offline
test). **Only R114 uses the extension.** R117 and the other z-within-country gates keep their
stored draws on the k = 0 scale (tally-8: their rank sides agreed; "do not redo"); that is a
stated inconsistency, listed as a follow-up, not changed here.

## The adapter (before any power number)

- Base design: tally-8's `_sentiment("R114")` (rows k = 12 at shift 0, R_0; the dose grid is
  the dose z-scored within country over R_0, `tally8.zdose`; captured controls and dummies;
  predicted b < 0, **no flip**; S draw not demeaned).
- Calendar s in `sentimenteurep1.SHIFTS` (25..103): rows R_s = `gate_rows(inp, shift = s)` (the
  union of all R_s and R_0 held as one row table); basis Q_s from the gate's own design on R_s
  (z controls within country on R_s, country dummies); dose column = grid value at (country,
  m - s), z-scored within country on R_s; DK 12 by month on R_s.
- **Planted term:** the surrogate dose at the row's own month m (lag 0, not re-scaled), as in
  every tally. On rows of R_s whose own-month dose is undefined (outside the dose grid or masked;
  these are the rows R_0 lacks) the planted term is **0** (no dose, no planted effect; the real
  outcome alone). Slope beta from the k = 0 rows as for every gate (`beta_for`, residual SD of
  the outcome and of the planted dose on R_0).

**Checks** (any failure drops R114 again, reason in the record): (1) the adapter's k = 0 dose
column equals the gate's design column; (2) adapter t at k = 0 equals `sentimenteu1.fit` on R_0
to **1e-10** and the record (-2.10) to its rounding, rows 2,864; (3) **each of the 40 calendars**:
adapter t equals the gate's own `fit(gate_rows(shift = s))` to **1e-10** with equal rows; (4)
real-t rank on the adapter's calendars equals the rank on the gate's own (1 of 41); side check:
adapter t on the fitter's side = -(predicted sign x record t) = -2.10 to rounding; (5) on the
real dose the re-scaled IAAFT / S paths equal the gate's own `s_null` re-z-scoring on a few
draws (same surrogate in, same t out, 1e-10).

## Draws

PS cell, rule (d) (need 2 of 41), grid {0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4}%, **1,000
draws**, nested S 1,000, IAAFT 40 x 30, batches of 25. **SEED 3628, gate index 24** (reserved by
tally-8's card for R114 and never used: outer [3628, 24, 1], IAAFT [3628, 24, batch, 1], nested
S [3628, 24, batch, 2]). Cache `tally-r114/` (computed per-draw summaries only). Per-draw V on
tally-4's own-lag map with the re-scaled k = 0 dose (per year 12; check A0 against the cached t
at r 0 and r 1%). Every other gate keeps its stored draws exactly. At most 3 worker processes,
BLAS threads 1. Size at r 0 printed; above 6% is named.

## Dependence (check E, tally-8's, before any rate)

Real pooled dose correlation on common (market, month) cells (`tally3.dict_corr`, ISO3 codes),
R114's k = 0-scaled dose (`tally-8/dose-R114.json`) against **R111, R117, W121 and W41** (same
calendar, monthly). **|rho| >= 0.20 on >= 30 cells binds.** Bound new gates are merged with any
group they touch (union of bound pairs) and enter by the Frechet minimum of their curves; a bound
old gate (W41) is handled as tally-8's links (min(product of the old factors present, q_R114)).
A pattern the code does not handle stops the report until it is written.

## Readings

**A (main, the headline of this lane): tally-8's readings with R114.** Baseline first: this
lane's code without R114 must reproduce every tally-8 "new" value (`results/tally-8.json`) to
1e-6 (tally-8's own tolerance), and the IR curves exactly, else nothing is reported until
explained. Then every reading in tally-8's change table with R114 added: common r (without W41,
the headline; without W41 and without R111, post hoc; as carded; calibrated; E-S2, R114 in the
monthly bounded group), J3 main and S1 x R106b x the one-year new gates (R114 one of them),
tally-2's calibrated eight the same way, the equity IR readings (eleven, with additions, without
W41, with additions without W41, E-S2). **Monte Carlo error:** 2,000 resamples of R114's draws,
the rest fixed (5% / median / 95%). **Leave one out** (25% line) on both IR headline readings.
"A headline moves" = more than 10%, or a change in SUMMARY's quoted rounding (as tally-8).

**B (secondary): tally-9's readings with R114**, by tally-9's own code and rules: R114's
horizon map is the identity (one-year outcome); its cross-calendar check E against the quarterly
and annual gates by tally-9's aggregation (outcome-start aligned, same binding line); R114 added
last to tally-9's generic Frechet order. Baseline: tally-9's code without R114 reproduces its
`results/tally-9.json` values with gap 0. If #519 is merged before the readings step, this
branch merges `origin/main`; if not, it merges `origin/tally-9` at a named head (stated in the
record; the PR then carries tally-9's commits until #519 merges). If tally-9's code cannot take
one more gate without rewriting its combination, B is not computed and is listed as a
follow-up (stated).

Bond: no new gate; not re-read.

## Guesses (before any number)

- The adapter reproduces every calendar to under 1e-12; real-t rank 1 of 41 on both.
- Power at r 1% 20-35%, r50 above 1.5%; size at r 0 at most 5%; IR at r 1% about 0.4.
- Check E: R114-R117 bound (|rho| above 0.5); R114-R111 bound (Greek months, as R111-R117);
  R114-W121 and R114-W41 share no market or under 30 cells.
- So R114 joins the R111 / R117 minimum, where R111's curve is the lowest in r: the common-r
  readings do not move (0 change); J3 (no R111; R114 and R117 one minimum) tightens by 0-8%; the
  IR readings move by under 3%. No headline moves by more than 10%.
- B: R114 binds into tally-9's chain across calendars (via R106, as R117 did) and changes
  nothing there.

## Tests (offline)

`tests/test_tallyr114.py`: the extended fitter with the identity hook and k = 0 rows equals
`panelpower1.batch_stats` on a toy panel (every output); per-calendar z within country equals
`sentimenteu1.zscore_within` / `design` on toy rows; the planted term is 0 on rows without an
own-month dose; the group / link combination on toy curves (union of bound pairs, min with the
old product).

## Record

`research/tally-r114.md` (plain verdict line, proposed SUMMARY wording if a headline moves),
`results/tally-r114-check.md`, `results/tally-r114.md` / `.json`, one `note` row in `tries.md`
(eleven cells), a DONE line in `next-steps.md`. No gate row, no count change.
