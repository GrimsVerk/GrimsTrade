# replicate-old-1: do six older gate records reproduce from their committed code and the cache?

Lane replicate-old-1, 2026-12-08. A reproducibility audit, not a test: no statistic is decided
here, so there is no card and no tries row, and `gate-null.md` is not edited.

## Verdict

**All six gates reproduce exactly.** Every committed result file was regenerated line for line
from the committed driver and the cached inputs, offline: every b, t, rank, n, placebo spread and
shown cell. Two numbers in the records came from hand runs with no committed code path (W45's
R45 on phase surrogates, W38's post hoc dose lags). Rebuilt from the drivers' own functions, both
match too. No difference was found, so none could change a verdict.

The weak point is not the numbers. It is what a fresh machine needs to run the code at all (see
"What a re-run needs").

## Method

- Driver: `research/lib/replicateold1.py` (`run`, then `compare`). Each gate's own `main()` runs
  in a fresh subprocess (`python -I`), one at a time, with BLAS threads capped at 2. Its output
  folder is redirected to `<cache_root>/replicate-old-1/out/<gate>/`, and every HTTP(S) proxy
  points at a dead local port, so a hidden download would have failed the run. No run failed.
- `compare` checks each re-run file line by line against the committed file in
  `research/results/`. "Exact" means every line is identical. "Rounding" would mean only numbers
  differ, each by at most one unit of its last printed digit. Anything else is "differs". It also
  hashes the cached inputs against `<cache_root>/manifest.jsonl`. Output:
  `research/results/replicate-old-1.md` (statistics only).
- W91: `wide55.main` also runs W90, which reads quarantined P8 vintages. The driver therefore
  runs only the W91 half of `wide55.main`, re-assembled statement for statement from wide55's own
  functions. P8 was not read.

## Gates chosen

The brief asked for two gates from each period, spread over time, with code and cache still
present and no private dataset among the inputs. Two drivers also produce a sibling gate (W28,
W39), and those were checked too.

| Period | Gate | Record (date) | Driver | Inputs |
|---|---|---|---|---|
| before W40 | W27 `congress-workload` (+ W28 `refund-runoff`) | `wide-15.md` (2026-11-24) | `wide15.py` | Voteview roll calls, Treasury DTS refunds, cached Yahoo-origin daily bars (read as they are, no request) |
| before W40 | W38 `consumption-cycle` (+ W39 `bank-capital-premium`) | `jst-gates-1.md` (2026-11-25) | `jstgates1.py` | JST R6 (CC BY-NC-SA 4.0; statistics only) |
| W40-W80 | W45 `arms-fear` (+ R45) | `wide-28.md` (2026-11-26) | `wide28.py` | FBI NICS checks, Ken French factors |
| W40-W80 | W47 `payout-ratio` | `wide-30.md` (2026-11-26) | `wide30.py` | Shiller ie_data, Ken French factors |
| W80-W100 | W89 `foreign-tide` | `wide-56.md` (2026-12-07) | `wide56.py` | Treasury TIC S, Ken French factors |
| W80-W100 | W91 `duration-sink` | `wide-55.md` (2026-12-07) | `wide55.py` (W91 half) | Board H.4.1, Treasury MSPD, cached Yahoo-origin TLT/IEF (read as they are) |

These were passed over because their drivers read a private source: W80-W83, W90 and W99-W102
(P8 vintages); W86-W88 and W93 (P10); W95-W98 (P8 copies); W32/R32/W33 (P8 copies through
`p8sub`). This was a choice for this audit. Whether those still run was not tested.

## Results

| Gate | Headline in the record | Re-run | Status |
|---|---|---|---|
| W27 | b -0.009% per unit, t -0.19, 1,653 rows; rank 25 of 41; placebo SD 1.08, 5% past \|t\| 2 | same | exact (88 lines) |
| W28 | `refund-runoff.md`, every line | same | exact (88 lines) |
| W38 | b -0.0236, DK t -1.88, 355 rows, shift rank 3 of 21; phase rank 4; dose of t-1: t -0.57 | same | exact (58 lines) |
| W38 post hoc | lags 2 and 3: t -0.04, -0.10 (record text only; reviewer's hand run) | k 2: t -0.04; k 3: t -0.10 (rebuilt with `jstgates1.stat`) | matches |
| W39 | b +0.0023, t +0.17, shift rank 19 of 41; phase rank 28 | same | exact |
| W45 | b +10.177%, t +3.50, 182 rows; ranks 2 of 41 (shifted) and 2 of 41 (IAAFT); end gap 4.46; shifted SD 1.95, 40% past \|t\| 2; IAAFT SD 1.52; R45 b +4.947, t +0.54, 101 rows, IAAFT rank 13 | same | exact (all 32 code lines) |
| W45 hand note | R45 on 40 phase surrogates (seed 2745): rank 17 of 41; `gate-null.md`: phase surrogates would have ranked the gate 1 | rank 17; gate rank 1 (rebuilt from wide28's pieces) | matches |
| W47 | b +2.437%, t +0.80, 390 rows; ranks 18 and 20 of 41; acf1 0.990, end gap 1.02; without 2008-07..2010-06 t -0.62 | same | exact (28 lines) |
| W89 | b -10.639% per unit, t -1.11, 448 rows; ranks 38 (shifted, median -0.30, SD 0.81) and 36 (IAAFT) of 41; phase 33; acf1 0.915, end gap 2.21 | same | exact (44 lines) |
| W91 | b -0.00293, t -1.88, 1,084 rows; rank 10 of 41 shifted (median -1.53); IAAFT 2, phase 3; before 2015 t +0.47, from 2015 -4.13 | same | exact (33 lines) |

All the headline numbers in the `gate-null.md` count sections and verdict rows for these gates
match the result files (checked by hand against the lines quoted above).

## Code drift and data revisions

- Code drift: none with any effect. Five of the drivers were edited after their records:
  `wide28.py`, `wide30.py` and `wide56.py` by eng-pins-1 (cache folder names moved into
  `snaps`), `wide55.py` and `wide53.py` by the P8 relabel (names only), and `jstautocorr2.py` by
  the private-id rename. Every output stayed byte-identical.
- Data revisions: none can reach these gates. Every input is a dated, write-once snapshot.
  Ten of the twelve distinct hashed inputs match their `manifest.jsonl` entries (the five MSPD
  pages were counted, not hashed). Two have no manifest entry: the
  NICS file (`wide-28/nics/2026-11-26/`) and the TIC S file (`treasury/tic-wide-56/`), so their
  integrity is shown only by the exact re-run, not by a hash. A re-download today would differ for
  TIC (revised monthly), French and Shiller, but no re-download was needed.
- Missing cache: none.

## What a re-run needs (gaps, not differences)

1. **W27/W28 cannot run from a fresh clone.** `harness.load_history` reads
   `research/data/bars` and `research/data/adj` (gitignored, Yahoo-origin) inside the worktree,
   not the cache root. The current main clone has no `research/data`, and the documented way to
   make it (`research/lib/fetch.py`) would call a Yahoo host, which is no longer allowed. This
   audit linked `research/data` to the wide-15 lane worktree's own copy and read it as it is.
   Any gate built on `harness.load_history` has the same weakness. Suggested fix (not done here):
   a dated copy of those bars under the cache root with manifest lines, and `harness` reading it
   from there.
2. `jstgates1.py` and `wide55.py` need `research/macro.local.json` (gitignored, copied from the
   `.example`). A lane worktree lacks it until someone copies it, and the failure message says
   so.
3. Two record numbers came from hand runs with no committed code: W45's R45 phase-surrogate
   paragraph, appended by hand to `results/arms-fear.md`, and W38's lags 2-3 line. Both are now
   rebuilt by `replicateold1.py` (`run_r45_phase`, `run_w38_lags`), and both matched.
4. NICS and TIC snapshots have no `manifest.jsonl` line (see above).

## Finding for the lead

None changes a verdict. The one item worth a lane is gap 1: the older daily-bar gates rely on
gitignored Yahoo-origin copies scattered across lane worktrees. They are reproducible today only
because those worktrees still exist.
