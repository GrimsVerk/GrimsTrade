# p8-gap-3: custody fix for hook-replay-1's two findings (h8-cell-1's unguarded P8 read; W59's gate-power-2 row)

Meta lane `p8-gap-3`, 2026-12-09 (UTC), custody fix (no card: the brief's call; the audit method
below was committed and pushed before the audit ran). Findings from hook-replay-1 (#572, section 4,
items 0 and 2). No new statistic, no gate, nothing re-scored, no download. Every cache-touching
run under the open-audit hook (`research/lib/p8audit.py`), one process at a time.

## 1. h8-cell-1: the P8 vintage read now goes through the guard

`research/lib/h8cell1.py`'s `main` listed and read wide-60's P8 vintage folder with no
`snaps.p8_guard` call (hook-replay-1: refused by the hook, exit 3). The read is now
`h8cell1.p8_vintages(root)`, which calls `p8_guard(root / wide60.P8V, "W100")` before the folder is
listed. W100 is the gate h8-cell-1 re-runs (its card and record: W100's shown as-known cells 2 and
2c; `snaps.P8_DIRECT_GATES` already holds W100 for dose-rebuild-1's reader). Tests:
`tests/test_h8cell1.py` (refused with the flag unset, or naming W99 or W53; read with W100).

Replay under the hook (`uv run python -I research/lib/p8audit.py research/lib/h8cell1.py`):

| Flag | Exit | Hook refusals | Result |
|---|---:|---:|---|
| unset | 1 | 0 | stopped by the reader's own guard (`P8QuarantineError`, "set GRIMSTRADE_P8_REPRODUCE to name W100") before the folder is listed |
| `W100` | 0 | 0 | `results/h8-cell-1.md` rewritten byte-identical (sha256 `ad511b2e...`): every recorded P8 comparison and both cells reproduce |

## 2. Did h8-cell-1 compute a new number from P8-origin files after the rule?

**No slip.** Dates from git: the rule is p8-exit-1's (#406, merged 2026-12-08 10:21 UTC);
h8-cell-1's card was pushed 16:51 UTC, its code 16:53-16:54, its only results commit 17:16 UTC
(`5fdf4dc3`; the later commits 22:07 and 22:21 change labels only), merged 22:08 UTC (#454). So
its P8 reads came after the rule. What it computed from them:

| Figure in `results/h8-cell-1.md` / the record | From P8? | Kind |
|---|---|---|
| input match (pairs, equal at 0.1 bn, largest relative difference and where) | yes | comparison of the Board's archive (the publisher's replacement) with the cached copy |
| dose match, cells 2 and 2c (corr, largest and mean absolute difference) | yes | the same comparison, one step on |
| "re-run on P8 vintages" of cells 2 and 2c | yes | reproduces W100's recorded cells digit for digit (no new value) |
| first rows of the archive cells (2019-07, 2012-07) | taken from the P8 dose's first month | equal to the recorded cell rows |
| archive cells 2 / 2b / 2c (b, t, n) | no (Board archive, Board H.8 package, French files) | the lane's new numbers, open inputs |

p8-exit-1 (DECISIONS 2026-12-08 (3); `research/p8-exit-1.md` section 5, item 2) allowed exactly one kind of read after
the rule: "a re-source checker that compares a replacement from the publisher with the cached
copy, as reproduction proof" (`p8exit1_check.py` named as the first such checker). h8-cell-1 is a
re-sourcing lane (its card: data compliance, replace W100's shown cells' P8 vintages by the
Board's own archive), and every figure it drew from P8 is that comparison or a reproduction of a
recorded W100 number; under the 2026-12-09 08:55 line the same reads are a W100 reproduction.
So nothing goes to a private note and no slip sentence is needed. One reservation for the lead:
the "older months" row (how far P8's later revisions moved old months) says more about the copy
than pass or fail; it is still a replacement-versus-copy statistic, and the code now reads it
only with `GRIMSTRADE_P8_REPRODUCE=W100`.

## 3. W59 and the other gate-power rows: audit method (written before the audit ran)

**Question.** gate-power-2's kept row W59 (wide-34) was captured by running `wide34` as
`__main__`; hook-replay-1 found that the module now stops at `p8_guard` on raw P8 copies before
its first fit, and #550's list of 32 audited rows does not name W59.

**Step A (as-run audit).** `research/lib/gpcustody_audit.py` unchanged in method: the as-run
checkout of gate-power-2's captures (`5c810d8e`, the detached tree `gpc-old-5c810d8e`), module
`wide34`, `--gates W59 --check gate-power-2`, in a fresh process, network blocked, repo writes to
a sink, at most 400 recorded fit calls, its own hook blocking every P8-origin open before a byte
is read; run under `p8audit.py` too (lane rule). Under `p8audit.py` the permanent hook fires first
and stops the run at the first P8-origin open OR listing (stricter than gate-power-custody's
hook, which only noted listings), so: W59's true fit (t within 1e-6 of gate-power-2's
`check.json`, its row count) found among the recorded calls = reached before the first P8 touch;
not found and the run stopped by a P8 refusal = not reached before it. Kept per call: t, rows,
columns, lags, dose column only.

**Step B (rebuild alone), only if step A stops before W59's fit.** As #550's review did for W95
and W98-W101: build W59's gate from the as-run module's own lines for that gate only
(`wide34.main` from `load_rels` to the gate's fits: true fit, earlier-dose shifts, surrogates,
smoothing-safe fit), leaving out the lines that serve no fit (the dry-run counts and the shown
correlation with W55's dose), under the same blocking hook and `p8audit.py`. Code: a `W59` branch
in `gpcustody_audit.rebuild`.

**Decision rule (fixed here).** The row's draws read P8-origin data if a P8-origin value can
reach W59's own design (dose, rows, outcome, controls) — i.e. the rebuild opens a P8-origin path,
or does not reproduce the true-fit t within 1e-6. Then: W59 is **held** (gate-power-custody's
treatment: figures kept with the mark, out of every aggregate), added to
`gpcustody_recompute.HELD` and `snaps.GP2_HELD`, and the aggregates are recomputed once with
`gpcustody_recompute.py` (before = gate-power-custody's after: 65 rows, median rule (b) power at
r 1% 46.3%; 84 rows 41.5%; expected passes at r 1% over all rows 38.6). Otherwise (rebuild
reproduces with 0 P8 opens, the P8 open in step A fed another gate's input or a shown cell):
**untouched** as W91, W95 and W98-W101 were; its recorded power figures stand, no aggregate
changes, and because the capture run read P8 copies after #406, W59 joins
`snaps.GP2_UNTOUCHED_P8_RUN` so `p8_guard` refuses its cached gate-power-2 draws and design
(gate-power-cure-1's ruling for that class).

**Step C (scan of the other rows; no numbers).** For every row of gate-power-2 and gate-power-3
(their lanes' capture modules, `gatepower2.MODULES` / `gatepower3`):
1. hook-replay-1's re-captures under the hook on today's tree (`<cache>/hook-replay-1/runs.jsonl`,
   last run per stored capture): a module whose re-capture stopped at a P8 guard before or between
   its fits is a candidate.
2. Drift between the as-run trees (`5c810d8e`, `02cc8680`) and today's: for each capture module
   that re-captured cleanly, its local imports (transitive, as-run tree) are intersected with the
   `research/lib` files changed since; any changed data-read line (a P8 path, `read_copy`, a
   loader) makes it a candidate.
3. A candidate row that is not on #550's audit list (32 rows plus W74, W36, R123), not in
   `GP2_HELD` / `GP2_UNTOUCHED_P8_RUN` / held / withdrawn, and not a P8-built gate (W50, W53-W56,
   the bond gates) gets steps A and B and the same decision rule.

**Amendment to step C.2 (before any step C run; 23:2x UTC).** A dry look at the static
intersection (no data read) flags nearly every capture module: shared readers (`snaps`, `p8sub`,
`macro`, `long_x`, ...) gained guard and label lines since the capture commits, so the
intersection cannot separate a changed data path from an added guard. Replaced by the run-time
check itself, which is cheap (hook-replay-1's re-captures took 206 s in all): **step A for every
kept row of gate-power-2 and -3 not already audited** (#550's list, W56 by p8-slip-2, W59 here),
grouped by capture module (all kept rows of the module's lane passed as `--gates`), on the as-run
tree of the capture (`5c810d8e` for gate-power-2's captures and for gate-power-3's rows taken from
them: W114, R64, R106; `02cc8680` for gate-power-3's own captures, with each capture's stored
argv), under `p8audit.py`. A row is clean when its true fit is found among the recorded calls of
a run that the hook either never stopped or stopped only after it (the hook stops the run at the
first P8-origin open or listing; a run that exits 3 but continues past a swallowed refusal is
checked by hand). A row not found before a P8 stop goes to step B and the decision rule.
