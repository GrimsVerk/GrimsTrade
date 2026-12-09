# tally-calendar-adapters: R117 and W115 now use the same per-calendar adapter as R114, and both reproduce their gates exactly. R117 is weaker on this yardstick (power at r 1% 15.8%, was 18.1%), so R114 is now the stronger of the pair from r 2% up. The family readings are withheld under p8-exit-1 section 5.1

**Verdict: one yardstick for the three gates that re-scale their dose on every calendar; the
family readings are withheld. R117 and W115 now run on tally-r114's per-calendar adapter. Both
reproduce their gates exactly:**

- **R117:** t at k = 0 and all 40 calendars to 3e-15, rows equal, calendar rank 15 of 41 as in
  the record. On this yardstick it is weaker than tally-8 measured: power at r 1% 15.8% (was
  18.1%), at r 4% 40.2% (was 49.5%), size 3.4%.
- **W115:** to 2e-14, rank 2 of 41. Its power hardly changes: 15.3% at r 1%, was 15.5%.
- **The R114 / R117 pair** (bound, +0.57) is now measured on one yardstick. R114's pass rate is
  below R117's up to r 1.5% and above it from r 2% (+1.0, +5.2 and +7.3 points at r 2%, 3% and
  4%).

**The family readings are not published here.** These are tally-9's equity readings: common r,
J3, IR95, E-S2. Their code reads the cached draws and curves of W50 and of the joint five (W53-W56,
W59), and those were built from P8-origin files. That is excluded by p8-exit-1 section 5.1. A
reading was computed earlier in this lane (branch commit e1fcedff) and is withdrawn (see "p8-exit-1"
below). No number in this record comes from those paths.
Post hoc throughout. No gate, no count change. Bond not touched.**

Lane `tally-calendar-adapters`, 2026-12-09 (UTC). DEEPER follow-up of tally-r114 (#528).
Descriptive and **post hoc by construction**. Desktop cache. Branch `tally-calendar-adapters`
(from `main` 108b75ea, `origin/main` merged before ready). PR #540. Research only: no strategy,
no new gate, **nothing re-scored, no verdict or count change, no mechanism resurrected, nothing
adopted**. No download (0 bytes, no network). The new per-draw summaries (80 batches, a few MB)
and small JSON files are in the local cache (`tally-calendar-adapters/`). The stored tally-7 /
tally-8 draws are left untouched.

- Card [`cards/tally-calendar-adapters.md`](cards/tally-calendar-adapters.md), pushed before
  any number (bfd53f50).
- Code:
  - `research/lib/tallycaladapt.py`: the R117 build on the union of its calendars' own rows,
    the W115 build on its base panel, the checks, the draws and check A0.
  - `research/lib/tallycaladapt_report.py`: per-gate power only, plus the list of cache files
    it reads.
  - Offline tests: `tests/test_tallycaladapt.py` (5).
- Checks: [`results/tally-calendar-adapters-check.md`](results/tally-calendar-adapters-check.md)
  (before any rate). Tables: [`results/tally-calendar-adapters.md`](results/tally-calendar-adapters.md);
  every number is in `results/tally-calendar-adapters.json`.
- Compute: 3 processes x 1 BLAS thread. R117's 1,000 PS draws took about 3 min over 2 processes;
  W115's took 15 s.

## In plain words

Three gates (R114, R117, W115) z-score the dose again on every comparison calendar. Until now
only R114 was simulated that way. The other two were simulated with a dose scaled once, so the
tied pair R114 / R117 was measured with two different rulers. This lane gives all three the same
ruler. R117 turns out weaker than we thought, especially at large effects, and R114 is now the
stronger of the pair at large effects. This lane does not say how the tally's family numbers
move: that calculation needs gates built from data we may no longer use, so it waits.

## Checks (before any rate; all pass)

| Check | R117 | W115 |
|---|---|---|
| 1 dose column against the gate's design | 8.9e-16 | 0 (within-country deviations; see below) |
| 2 t at k = 0: adapter / own fit; rows | -2.024825 / -2.024825 (1.8e-15); 2,873 | -1.314568 / -1.314568 (2.9e-15); 243 |
| 3 the 40 calendars: largest gap to the gate's own calendar t; rows equal | 2.7e-15; yes | 2.0e-14; yes |
| 4 calendar rank of 41: adapter / own / record | 15 / 15 / 15 | 2 / 2 / 2 |
| 5 hook against the gate's own null re-scaling (5 paths) | 4.0e-15 | 1.0e-14 |
| check A0 (per-draw t at r 0 and r 1% recomputed) | 0 / 0 | 0 / 0 |

**Found at the check (not foreseen in the card's wording of check 1):** W115's gate divides its
dose by the country SD and does not remove the country mean; the hook z-scores. The card already
said the country intercepts absorb the mean. So check 1 compares the within-country deviations.
Checks 2, 3 and 5 compare t directly, and they agree to 2e-14. Neither gate's calendars use rows
outside its k = 0 rows, so the planted term is never set to 0.

Each gate's draws use its own earlier seeds (R117: SEED 3628, gate index 25; W115: 3627 / 20).
The surrogate doses are therefore the same as in the stored draws, and the change comes from the
adapter alone.

## Result: power on one yardstick (rule (d), %, 1,000 PS draws)

| Gate | adapter | r 0 | r 0.5% | r 1% | r 2% | r 4% | r50 | IR at r 1% |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| R117 | k = 0 scale (tally-8) | 2.9 | 11.6 | 18.1 | 29.7 | 49.5 | > 4% | 0.400 |
| R117 | **per calendar** | 3.4 | 10.5 | **15.8** | 24.7 | 40.2 | > 4% | 0.358 |
| W115 | k = 0 scale (tally-7) | 2.0 | 10.1 | 15.5 | 30.3 | 57.3 | 3.45% | 0.255 |
| W115 | **per calendar** | 2.0 | 10.3 | **15.3** | 30.5 | 57.8 | 3.43% | 0.255 |
| R114 | per calendar (tally-r114) | 1.8 | 8.7 | 14.2 | 25.7 | 47.5 | > 4% | 0.330 |

**R114 minus R117 pass rate**, in points, on the tally grid (r 0, 0.25, 0.5, 0.75, 1, 1.25,
1.5, 2, 3, 4%):

- against R117 on the old adapter: -1.1, -3.2, -2.9, -3.8, -3.9, -4.8, -4.9, -4.0, -2.7, -2.0
  (R114 below everywhere, as tally-r114 found);
- against R117 per calendar: -1.6, -3.0, -1.8, -1.3, -1.6, -1.4, -0.7, **+1.0, +5.2, +7.3**.

## p8-exit-1 (coordinator's data rule, received mid-lane): provenance of every number

**What is withheld.** Every family reading: tally-9's common r, J3, IR95 and E-S2, with R114 in
as tally-r114's reading B, with and without the adapted gates. It also covers their Monte Carlo
error, leave one out and the "bound" sensitivity. These pieces read W50's and the joint five's
cached per-draw summaries (tally-1 / tally-2 / tally-5 / tally-6 / tally-joint-1 caches, the
`F5` curve in `results/tally-2.json`), which were built from P8-origin files. Under p8-exit-1
section 5.1 that is excluded.

- The reading was computed on this branch in e1fcedff. It showed no change: every reading moved
  by 0.
- It is withdrawn in the commit that adds this record: the results files, the note row in
  `tries.md` and the code that computed it (`World`, `ir_q`, `p8_pairs` in the earlier
  `tallycaladapt_report.py`).
- It is not a reading of this lane, and SUMMARY should not quote it.

**What stays, and where every number in this PR comes from:**

1. **Checks** (`results/tally-calendar-adapters-check.md`, the cache's `check-ok.json`). These
   are written by `tallycaladapt.check_gate` (research/lib/tallycaladapt.py:212), which builds
   each gate only from that gate's own inputs:
   - R117: `build_r117` (tallycaladapt.py:113) imports `ecindustryrep1` (line 116) and
     `sentimenteu1`.
   - W115: `build_w115` (tallycaladapt.py:176) imports `lendstd1` (line 179) and
     `tally7.load_w115` (research/lib/tally7.py:236, which imports `lendstd1` at line 237).
   - An open-audit hook on this path saw only the cache folders sentiment-eu-1, sentiment-eu-rep-1,
     inputs-wide-1, lending-standards-1, the JKP market-return files, the factor file and the
     private registry (for config paths). No P8-origin folder (hh-credit-1, corp-credit-1,
     house-price-1, patent-gate-1, data-long-3/4, wide-*, ...) was opened.
   - `tallycaladapt.cache_dir` imports `hhcredit1` only for its cache-root function
     (research/lib/hhcredit1.py:343, an environment / home path). It reads no file.
2. **The new draws:** `tallycaladapt.run` (tallycaladapt.py:308), outer batches at line 318.
   Check A0 comes from `run_a` (line 346). Both use the same builds as the checks.
3. **The per-gate tables:** `tallycaladapt_report.report` (research/lib/tallycaladapt_report.py:67)
   reads only the files in `READS` (line 33), through `tc.passes` (tallycaladapt.py:370) and
   `stored` (tallycaladapt_report.py:55). An open-audit hook on the full report run confirmed
   this list exactly. Every file read:

| cache folder | files | written by | built from |
|---|---|---|---|
| `tally-calendar-adapters/` | `check-ok.json`; `R117-000..039.npz`, `W115-000..039.npz`; `A-R117.npz`, `A-W115.npz` | this lane (`check`, `run`, `a`) | R117's and W115's own inputs (above) |
| `tally-8/` | `R117-000..039.npz`, `A-R117.npz` | tally-8 (#505): `tally8.run` (research/lib/tally8.py:670) on `load_r117` (line 430) -> `_sentiment` (line 381, imports `ecindustryrep1` at line 393) | R117's own inputs |
| `tally-7/` | `W115-000..039.npz`, `A-W115.npz` | tally-7: `tally7.run` (research/lib/tally7.py:447) on `load_w115` (line 236) | W115's own inputs |
| `tally-r114/` | `R114-000..039.npz`, `A-R114.npz` | tally-r114 (#528): `tallyr114.run` (research/lib/tallyr114.py:348) on `build` (line 182, imports `sentimenteurep1` at line 185) | R114's own inputs |

None of these paths rebuilds a W50 or W53-W56 design, and none reads their cached draws.

## Reading (post hoc)

1. The yardstick mismatch that tally-r114 named is gone at the gate level. R114, R117 and W115
   are now all simulated the way their gates run.
2. Re-scaling each calendar costs R117 power at large r: -9 points at r 4%, as it did for R114.
   A dose z-scored on every calendar's own rows makes the earlier-dose comparison harder. W115's
   calendars barely differ from its k = 0-scaled ones (gap 0.041 at most in tally-7), so its
   power barely moves.
3. On one yardstick, R117 is the stronger gate of the R114 / R117 pair below r 2% and R114 the
   stronger from r 2% up. Any minimum or joint combination of the pair should use these curves.
4. **Proposed for SUMMARY (the lead decides):** no tally number changes from this lane. One
   sentence for the tally paragraph: "R114, R117 and W115, the gates that re-scale their dose
   on every calendar, now have PS draws on the per-calendar adapter (tally-r114,
   tally-calendar-adapters). On that yardstick R117's power at r 1% is 15.8% (18.1% before), and
   R114 is the stronger of the pair from r 2%. The family readings with these draws wait for a
   version without the P8-origin gates (p8-exit-1)."

## Guess against result

- Adapters reproduce to under 1e-12, ranks 15 / 2 of 41 on both: **right** (3e-15 / 2e-14;
  15 / 2).
- W115's power changes by under 1 point at every r: **right** (largest change +0.5 at r 4%).
- R117's power at r 1% between 13% and 20%: **right** (15.8%).
- R114 at or below R117 at most grid points but not at every one: **right** (above at r 2%, 3%,
  4%).
- Family-reading guesses: **not checked** (withheld).

## Limits

- Post hoc in every sense: known fails, and a yardstick choice made after earlier results.
- No family reading. The lane's main question (do the readings move once R117 and W115 are on
  one yardstick?) stays open until the tallies have a version without W50 and W53-W56.
- Inherits the earlier tallies' limits: rule (d) as one yardstick, the PS error model, a lag-0
  linear plant, and a grid that stops at 4% (R117's and R114's r50 are above it).

## Do not redo

R117's and W115's 1,000 PS draws on the per-calendar adapter (seeds as stated) and their checks.

## Follow-ups (not run)

- **After the p8-exit-1 rebuild of the tallies** (a version without W50 / W53-W56, or with those
  gates rebuilt from primary sources): re-read the equity readings with this lane's R117 and W115
  draws (cache `tally-calendar-adapters/`) in place of the stored tally-7 / tally-8 ones.
- **tally-10-joint** (stopped under the same rule): when it resumes, use these draws.

## Rows in `tries.md`

One `note` row (the adapters, their checks and both gates' power; family readings withheld under
p8-exit-1). It does not count as a try of a strategy or gate. No gate row, no count change. An
earlier note row of this lane that quoted the withheld readings was removed before merge. It
had never reached `main`.
