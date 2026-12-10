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

**Minor slip: one reproduction-only re-run outside the card and p8-exit-1's letter, no new value (digits equal W100's recorded cells).** **CoS ruling (2026-12-09 23:36 UTC): confirmed, minor slip, no new value**: the re-run of two cells was outside the card and the rule, its digits equal the recorded ones, nothing moves; this one slip sentence in the record, no private note; the guard to W100 stays. Dates from git: the rule is p8-exit-1's (#406, merged 2026-12-08 10:21 UTC);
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

p8-exit-1 (DECISIONS 2026-12-08 (3); `research/p8-exit-1.md` section 5, item 2) allowed exactly
one kind of read after the rule: "a re-source checker that compares a replacement from the
publisher with the cached copy, as reproduction proof" (`p8exit1_check.py` named as the first such
checker). h8-cell-1's card (6dbcc104) read P8 "for comparisons 1 and 2 only" under that use. The
input and dose matches are those comparisons: allowed, pre-declared on the card (the "older
months" row describes how far P8's later revisions moved old months, more than pass or fail, but
it is still a replacement-versus-copy statistic). The **re-run of cells 2 and 2c on the P8
vintages** is not: it is outside the card, and p8-exit-1 says "no new gate, replication or re-run
on them" (section 5, item 1). The 2026-12-09 08:55 line, which allows reading to re-run a gate and
check its recorded number, applies forward only, so it does not cover a 2026-12-08 read; and
p8-slip-2 treated pre-08:55 reproductions from P8 as slips (tally-joint-2's rebuilt real t). Harm:
none in content, the re-run gives W100's recorded cells digit for digit, and the archive cells'
first rows taken from the P8 dose equal the recorded rows. (A first version of this section said
"no slip"; corrected at the lead's review of #580.) The code now reads the P8 vintages only with
`GRIMSTRADE_P8_REPRODUCE=W100`.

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

**Amendment to step C.2 (before any step C run; 23:03 UTC).** A dry look at the static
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

Note on running: step C was run by a scratch driver with the same module list, arguments and
file handling as the committed `research/lib/p8gap3_stepc.py` (committed after the run; it calls
`p8audit.py` with the running interpreter instead of `uv run python`). The step A / B outputs of
W59 were written to gate-power-custody's audit folder before the folder copy was taken; after
review they were moved out to `<cache>/p8-gap-3/audit/moved-from-gate-power-custody/` (copies
also in `<cache>/p8-gap-3/audit/`), so that folder again holds only gate-power-custody's files.

## 4. W59: result

| Step | Run (as-run tree `5c810d8e`, under `p8audit.py`, flag unset) | Exit | Result |
|---|---|---:|---|
| A | `gpcustody_audit.py <tree> wide34 --gates W59 --check gate-power-2` | 3 | stopped by the hook at the first P8-origin open, after 0 recorded fit calls and 62 cache files opened (the IHPD releases and French files); W59's true fit not reached |
| B | the same with `--rebuild` (W59's gate lines only) | 0 | 0 P8-origin opens or listings; true fit at call 0, t equal to gate-power-2's within 1e-6; 40 later same-design calls (K 40); 82 calls in all |

Reading (code path, `wide34.main` as run): the dose (IHPD real disposable income releases), the
outcome and controls (French files) and the rows are built first; the P8 open is the next line,
`cc.load_vintages(hp.P8V_DIR, hp.sid)`, W55's P8 vintages for the dry-run line "corr with W55's
dose", which feeds no fit. So under the fixed rule W59 is **untouched**: no P8 value reaches its
design, its recorded power figures stand, it stays in every aggregate. Its capture run did read
P8 copies after #406, so it joins `snaps.GP2_UNTOUCHED_P8_RUN` (W58, **W59**, W91, W95, W98-W101,
W108): `p8_guard` now refuses its cached gate-power-2 draws and design without
`GRIMSTRADE_P8_REPRODUCE=W59` (tests in `tests/test_p8guard.py`).

**Aggregates: no change** (re-run of the existing code under the hook, flag unset, nothing
written): `gpcure1.py --aggregates` and `gpcustody_recompute.py` print before = after =
gate-power-2 65 kept rows, median rule (b) power at r 1% 46.3%, expected passes 30.7; all 84
kept rows 41.5%, expected passes at r 1% 38.6. `results/` unchanged.

## 5. Step C: the other kept rows

56 runs of step A (all 62 kept rows of gate-power-2 and -3 that no audit had covered, by capture
module; `<cache>/p8-gap-3/stepC-summary.json`), flag unset, under `p8audit.py`: **every run exited
0, with no P8-origin open or listing at all** (the hook refuses both and makes the run exit 3).
Each row's true fit was found among the recorded calls, except where the run records no fit
calls: beige-book-tone-1 (W124), fed-record-tone-1 (W120), fed-text-1 (W110), policy-surprise-1 /
-2 (W105, W109) and spread-unseen-1 (W79) are time-series gates whose fit function this audit does
not wrap; their runs went to the end (6 to 512 cache files opened) without touching a P8-origin
path, which settles them the same way. Eleven runs stop at 400 recorded calls, as their stored
captures did (gate-power-2 / -3 stop at the same limit), so nothing after that point ran in the
capture either.

The rows covered: R53, W107, W38, W39, W116, R106b, W106, W111, R111, W113, W41n, W22, W23, W24,
W25, W26, W28, W29, W30, W35, W40, W41, W18, W43, W44, W45, R45, W46, W47, W49, W57, W62, W65,
W68, W69, W71, W72, W75, W77, W84, W85, W88, W89, W93, W103, W104 (gate-power-2) and W64, W114,
R64, R106, W124, W112, W117, R117, W120, W110, W118, W105, W109, W79, W122, R114 (gate-power-3): 46 + 16 = 62, which with the 22 audited by #550, p8-slip-2 and sections 4 and 6 here makes the 84 kept rows.
Together with #550's audit (32 rows and three checks), p8-slip-2 (W56) and W59 here, every kept
row of both lanes has now had a run-time audit. **No other row is affected**; hook-replay-1's
list of capture modules that stop at a P8 guard today maps only to rows already audited, held,
withdrawn or P8-built, apart from W59 and W33 (section 6).

## 6. W33 (lead's addition after the #572 review)

#550 lists W33 "untouched (the run read the p8sub copies)", but on today's tree `parkedgates1`
stops at `p8_guard` at call 50, before W33's fit (hook-replay-1). Same audit:

| Run (under `p8audit.py`, flag unset) | Exit | Result |
|---|---:|---|
| as-run tree `5c810d8e` | 0 | 140 calls to the end, no P8-origin open or listing; W32, R32, W33 true fits at calls 0, 28, 50 (within 1e-6) |
| today's tree, after the fix below | 0 | the same 140 calls and true fits; no P8 touch |

Cause of today's stop: a labels-3 regression in `parkedgates1._read`. `snaps.p8path` now names
a copy by its own id (from the private registry), while `p8sub.COPY_LAST` is keyed by public key,
so the four re-sourced series (Z.1 for W33; H.15 and BLS CPI for R32) missed the lookup and fell
through to the raw-copy path, which the guard refuses. In CI, without the registry, the names
agree, so no test saw it. Fixed by mapping the file name back with `snaps.p8_key`; test
`tests/test_parkedgates1.py` (made-up ids). **W33 (and W32, R32) stay untouched**; their capture
read no P8-origin file, so their draws are not refused and no aggregate changes.

## 7. Corrections to hook-replay-1's record (lead's review of #572)

#572 merged during this lane; the same three lines are now a dated note at the end of
`research/hook-replay-1.md`:
1. The h8-cell-1 refusal exited **1** (the hook's `P8AuditError` was not caught, so the script
   failed), not 3 (its run log: exit 1, one refusal).
2. tally-11-open's replay also rewrote `doses-pair.json` and `manifest-read.jsonl` in its cache
   folder (deterministic); the three files the record names are byte-identical to the #545
   reviewer's pre-replay copies.
3. Of the 28 stored gate-power-2 captures with no fit call, `wide10_mint`, `wide8_catclaims` and
   `wide8_geomag` failed on missing lane data files, and `parcarry1`, `wide47` and `zccurve1gate`
   now stop at `p8_guard`; none has fit calls, so no number moves.

## 8. Files and counts

- Code: `research/lib/h8cell1.py` (`p8_vintages`, guarded), `research/lib/snaps.py`
  (W59 in `GP2_UNTOUCHED_P8_RUN`), `research/lib/gpcustody_audit.py` (`--rebuild W59`),
  `research/lib/parkedgates1.py` (`_read` key fix), `research/lib/p8gap3_stepc.py` (step C).
- Tests: `tests/test_h8cell1.py`, `tests/test_p8guard.py`, `tests/test_parkedgates1.py`.
- Cache (never committed): `<cache>/p8-gap-3/` (audit JSONs, the step C summary, a copy of
  gate-power-custody's audit folder taken before step C, whose files were restored after each run).
- One note row in `research/tries.md`. **No count change**, no gate, no statistic beyond the
  re-run of the existing recompute (unchanged).

## Follow-ups

- Labels-3 class of bug: any other reader that strips
  `p8path(...)` prefixes and looks the remainder up by public key (a grep of `removeprefix(p8path`
  found only `parkedgates1`; worth a test that runs with a fake registry).
