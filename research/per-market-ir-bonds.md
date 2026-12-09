# per-market-ir-bonds: blocked before any per-market number; the bond designs read retired P8 copies

**Status (2026-12-09, UTC): PARKED for the lead's call. No per-market number was computed.**
The card ([`cards/per-market-ir-bonds.md`](cards/per-market-ir-bonds.md), 5b38fa44) and the code
(`research/lib/permarketirbonds.py`, offline tests `tests/test_permarketirbonds.py`, d5fafe26)
are pushed. The first run stopped at loading the bond designs.

## What happened

- B_g needs each gate's real residualised dose **and outcome** (the card's yardstick). Every
  bond gate's outcome (W63, W66, W70, W76, R76, W78 and W74) is built through `long_x_build.p8v`
  from publisher A's monthly 10-year yields as held in the **retired P8 copy** (data-long-3's
  P8 vintage folder). `p8v` raises "retired P8 copy missing and not re-sourced".
- p8-exit-1 section 4, rule 1: "no new record, gate, replication, re-run, tally or lane reads a
  P8-origin file". p8-resource-1 re-sourced the US public-domain series only; publisher A's
  10-year yields are not re-sourced. So the lane did not point its config at the quarantined
  copies, and stops here.
- What did run (cached draws only, no P8 read): **Check P item 1 passes**. With B = 1 the
  lane's readings code reproduces the pooled bond readings with gap 0: J2 six IR95 / IR90
  0.401 / 0.352, with W74 0.380 / 0.338, six independent 0.429. Years used: 33.6 (W63, W66,
  W70), 33.7 (W76, R76), 28.7 (W78), 34.6 (W74).

## Ways on (the lead decides)

1. **A ruling** that a descriptive re-reading of the past gates' own designs counts as
   reproduction of recorded gates (as for the held P0 price bars: "reproduction only") and may
   read the quarantined copies. Then the run takes minutes (one process): set an absolute
   `private_dir` in the worktree's `local.toml` and run `permarketirbonds.py scales`, then
   `report`.
2. **Re-source** publisher A's monthly long-term government bond yields for the seven
   countries from an open route (publisher A is OPEN with attribution, hand download only; the
   Dallas Fed real-time database of publisher A's main indicators is OPEN), switch
   `long_x_build.p8v` for those ids, and prove the bond gates' recorded t's reproduce (card Check
   P item 2). A data lane, not this one.
3. **Drop** the bond per-market reading; the equity reading (#527) stands alone.

## Rows in `tries.md`

None: no reading was computed. No gate row, no count change.
