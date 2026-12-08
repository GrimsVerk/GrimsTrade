# Card tally-6: tally-3's mirror-side plant fixed and re-run on the same draws (DEEPER)

Lane `tally-6` (2026-12-08, UTC; DEEPER meta lane, descriptive). Follow-up of tally-5 (#392) and
its reviewer. **Card written and pushed before any number of this lane is computed.** No strategy,
no new gate, **nothing re-scored, no verdict or count change, no mechanism resurrected, nothing
adopted. Post hoc by construction** (every gate is a known fail; the bug was found after the
readings were seen).

## The bug (known before the card, from code reading only)

`research/lib/tally3.py` states "gates predicted positive get y -> -y" (the PS fitter
`panelpower1.batch_stats` plants a negative slope and rule (d) asks b < 0, t <= -2: its negative
side is the predicted side). But `load()` passes `sign(name)` (+1 for W41, W50 and the six bond
gates, -1 for W41n) to `panel_from_capture` as the y flip, where flip = -1 negates y. So all nine
tally-3 gates (W41, W41n, W50, W63, W66, W70, W76, R76, W78) were planted and tested on the mirror
side of their prediction. tally-3's reproduction check multiplied the same sign back in
(`t_ad = s * d.real_t`), so it could not see it. tally-4 and tally-5 read tally-3's cached draws;
tally-joint-1 loads `tally3.load("W41n")` for its JST cluster (its W41n J3 draws are mirror side
too; its own check expects W41n's real t at +1.273, the mirror of the record -1.27).

## What this lane does

1. **Fix** (`tally3.py`): a pure `flip_of(name) = -sign(name)` used by `load()`; the reproduction
   check compares `-sign x adapter t` with the gate's own t (it fails on the old convention).
   tally-joint-1's expected W41n real t becomes -1.273 (dated comment). **Offline test that would
   have caught it:** a toy gate with a known positive effect, built through the same code path
   with `flip_of` of a predicted-positive gate name, must give an adapter t <= -2 with b < 0 (rule
   (d)'s side), and a toy gate with a negative effect under W41n's name the same; plus a test that
   planting on the fitter's side raises the share of draws on that side.
2. **Re-run on the same seeded draws, planted on the correct side.** tally-3's runs unchanged in
   every seed, batch, r grid, nested S (1,000), IAAFT and shifted calendars: equity PS 1,000 draws
   for W41, W41n, W50; the joint bond draw J2 (main) and J (paired), 1,000 joint draws each, for
   the six bond gates. New per-draw summaries go to a new cache folder `tally-6/` (tally-3's stay
   untouched). Also tally-joint-1's W41n J3 draws (its side reading), 1,000, same seeds, into
   `tally-6/`.
3. **Checks before any power number is read** (written to `results/tally-6-check.md`):
   - **S1 (same draws):** per draw, the new run's stored `sd_w` (residual SD of the drawn dose) and
     `betas` equal tally-3's exactly (gap < 1e-12), and the new t at r 0 equals minus tally-3's t
     at r 0 (gap < 1e-8): the dose draws are the same, only y's sign moved.
   - **S2 (planted shift unchanged):** t(0) - t(r) per draw equal in old and new runs (gap < 1e-8)
     at every r: at k = 0 the DK variance does not move with y's sign, so tally-4's IR map and
     tally-5's A ratios carry over unchanged and only the pass booleans move.
   - **S3 (fixed adapter reproduces):** for all nine gates, -sign x adapter t equals the gate's own
     fit t (1e-8) at k = 0 and every shifted calendar, rows equal.
   A gate failing S1 or S3 is named and its old numbers stay (no correction from it).
4. **Readings** (the same report code, pointed at the new cache; nothing else changed):
   tally-3's per-gate power table, equity readings (main as carded, without W41, E-S1 / E-S2,
   calibrated) and bond readings (J2 joint, independent product, J; S4 bootstrap); tally-4's
   per-gate single-gate IR95 and the equity (main, E-S1 / E-S2, without W41, leave one out) and
   bond IR95 / IR90; tally-5's equity-with-additions and bond-with-W74 IR95 on tally-4's map and
   on A1 / A2 / A3 (the A ratios reused: S2 shows they do not change); tally-joint-1's headline
   (J3 r95 for tally-2's eight; expected not to move: W41n's y does not enter W38 / W39's draws)
   and its side reading with W41n and W50. For each: old, new, relative change; **a move of more
   than 10% (relative) in any headline is said in the plain language at the top of the record.**
   Per gate: paired difference in rule (d) power (new - old) at r 0, 0.5, 1, 2, 4% with its
   paired Monte Carlo SE (sqrt of discordant share / n).
5. **The reviewer's point (dose skew):** per-market sample skewness of each distinct dose's real
   values over its defined periods (W41, W41n, W50, W63, W66 = W70, W76, R76, W78): min / median /
   max, and for W41 the event share. Shown beside each gate's paired power difference
   (descriptive; eight doses, no test). The prediction from the reviewer's argument: the mirror
   and the correct side have the same power in law where every market's marginal is symmetric;
   differences beyond Monte Carlo noise should sit with the skewed doses.

## Corrections in records (never edit history)

Every headline that changes gets a dated correction note appended at the end of the affected
record (`tally-3.md`, `tally-4.md`, `tally-5.md`, `tally-joint-1.md`), pointing to
`research/tally-6.md`. `tries.md`: `note` rows, append only, eleven cells. No count change.

## Guesses (before any number)

- S1-S3 pass for all nine gates.
- Bond gates (skew mild): paired power differences within about 2 MC SE at every r; bond J2 r95
  moves by less than 5% (1.66% stays 1.6-1.75%), bond IR95 0.393 / 0.376 by less than 5%.
- W41 (0/1 events, skew about 7.5): the largest move; on the correct side the planted positive
  effect lands on the events' upper tail, power at r 0.5-1% stays near 100%, size at r 0 may
  move by a point or two; W41's single-gate IR95 (0.671) moves by 5-20%.
- W41n (skew up to 4.1): moves by a few points at r 1%; W50: within noise.
- Equity headlines: tally-3 without W41 (0.62%) and tally-4 equity IR95 (0.262) move by less
  than 5%; tally-3 equity as carded (0.18%, W41-driven) by less than 10%.
- tally-joint-1 headline does not move; its side reading moves by less than 5%.
- No headline moves by more than 10%.

## Budget

CPU only, at most 4 processes x 2 BLAS threads, < 3 GB RSS in all; checkpointed batches. No
download, no network.
