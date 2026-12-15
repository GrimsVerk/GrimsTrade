# p8-audit-ci: a permanent open audit for P8-origin paths

**Verdict:**
- Every test session, CI included, now runs under an audit hook (`research/lib/p8audit.py`) that
  refuses to open or list a P8-origin path unless `GRIMSTRADE_P8_REPRODUCE` names a gate allowed
  for it. A refusal fails the test even when the code under test swallows the error. Lane
  scripts run under the same hook with `uv run python -I research/lib/p8audit.py <script> [args]`.
- No static search is needed any more to show that a run read no P8 copy: the run itself fails.
- **Findings:** the full suite (3,000+ tests) on this desktop, real cache root, flag unset, ran
  under the hook with no refusal: no test opens a P8-origin path, so no test needed a flag. The
  import-everything test (`tests/test_live_universe.py`, every research/lib module imported in a
  fresh process) now also runs under the hook and passes: importing any module reads no P8 path.
  The two reproduction checks (bond-resource-1, p8-resource-2) run under the hook with their
  flags and reproduce their recorded t to 12 decimals.

Meta lane `p8-audit-ci`, 2026-12-09 (UTC), PR #551. Brief: CoS 14:25 UTC. No statistic computed,
nothing re-scored, no count change, no download.

## The hook

- **Events.** `open` (every file open: `open`, `io.open`, `os.open`, `Path.read_*`, `np.load`,
  imports), `os.listdir` and `os.scandir` (so `Path.iterdir`, `Path.glob`, `glob.glob`, `os.walk`).
- **The P8 test** is `snaps.p8_origin`, the one `snaps.p8_guard` uses: the `<P8>` / `<P8V>`
  folders, the registry's folder names for P8's copies, and the gated cache file names (W50,
  W53-W55, the bond family W63/W66/W70/W76/W78/R76, W56's and W74's P8-built caches).
- **Which gates the flag may name** (`snaps.p8_allowed`): for a draw or design built from P8 data,
  the gate it is named after; for raw P8 copies, any gate that reads them through a guarded
  reader (`snaps.P8_DIRECT_GATES`, the ids the readers pass to `p8_guard`, plus every
  `P8_READERS` set). The hook sees the path, not the reader, so it is the coarse backstop;
  `p8_guard` at the reader stays the narrow check. `tests/test_p8audit.py` keeps
  `P8_DIRECT_GATES` in step with the call sites, so the hook never refuses a reproduction that
  `p8_guard` allows.
- **Cost.** Audit hooks cannot be removed, so the hook returns at once unless the event is one of
  the three and the path, made absolute and normalised, starts with the cache root (from
  `local.toml`, as written and resolved), or holds the `<P8` placeholder in a path with a folder
  (what `snaps.p8path` leaves without the private registry, as in CI). Only then is
  `p8_origin` called. The hook holds its own copy of `snaps` and reads the registry once, at
  install, never inside the hook.
- **Messages and the record** never name a private folder, a series or the machine: raw copies
  show as `<P8 copies>`, a built file by its file name only; the traceback names the reader.
- **Path forms** (review, 2026-12-09): `str`, `bytes` and `pathlib` paths, relative paths, `.`,
  `//`, and a `..` that leads into the root from outside it are normalised before the root test; a
  symlink inside the root (to a P8 folder or a P8-built file) is tested by its target (`realpath`,
  paid only by paths under the root). Case variants of P8 names are other (missing) paths on this
  file system; the cache holds none and no symlinks (checked, counts only).
- **Session end.** A refusal swallowed outside every test's window (collection, a module- or
  session-scoped fixture) fails the session (`pytest_sessionfinish`) and is listed in the summary.
- **Limits.** A bare file name opened relative to a directory descriptor (`dir_fd`, as
  `shutil.rmtree` and `os.fwalk` do) is taken relative to the working directory; no reader in
  research/lib opens that way. A symlink outside the root that points into it is not followed
  (`realpath` on every open would cost about 10 microseconds each). Files opened by native code
  without Python's `open` (pyarrow, polars) raise no audit event; every P8-origin file in the cache
  is `.csv`, `.json`, `.html`, `.txt` or `.npz`, all read through Python's `open`.

## Where it runs

- **Tests:** `tests/conftest.py` loads `p8audit` (outside `sys.modules`, so the per-module unload
  of research code keeps it) and installs it when conftest loads, before any test module is
  collected. An autouse fixture fails the test if the hook refused anything during it. A test of
  the hook itself takes its refusals off the record with `p8audit.expected()`.
- **CI** has no P8 copies, no registry and no `local.toml`: the hook is installed all the same
  and watches the `<P8` placeholder paths; `tests/test_p8audit.py` adds a temporary root
  (`p8audit.watching`) and proves that synthetic P8-origin paths (placeholder folders, a
  registry-style folder name, the gated cache names) are refused without the flag and with a
  wrong gate, and open with the right one; listings too; a swallowed refusal is still recorded.
- **Lane scripts:** `uv run python -I research/lib/p8audit.py <script.py> [args]`, or
  `... p8audit.py -m <module> [args]`, or `... p8audit.py -c <code> [args]` (the code runs as
  `__main__`). A run that refused anything exits 3 and lists the refusals (redacted) on stderr,
  even when the script caught the error.
- **Subprocesses** do not inherit an audit hook. Tests that start Python run pytest (conftest
  installs the hook), a fixed runner script, or the import-everything check, which now starts
  through `p8audit.py -c`.
- **The daily runner** never installs it: nothing under `src/` imports research code, and
  `test_daily_runner_never_loads_the_hook` imports `grimstrade.run_daily` and `grimstrade.publish`
  in a fresh process and finds no module loaded from `research/`. The runner is untouched.

### Wording for lane-common (for the lead)

> P8 OPEN AUDIT (p8-audit-ci, #551): every pytest session runs under `research/lib/p8audit.py`;
> a test that opens or lists a P8-origin path without `GRIMSTRADE_P8_REPRODUCE` naming an allowed
> gate fails. Run every lane script that touches the cache under the hook:
> `uv run python -I research/lib/p8audit.py research/lib/<script>.py [args]`. A refusal means a
> reader skipped `snaps.p8_guard` or the run is not a reproduction: stop and report it; set the
> flag only to re-run that gate and check its recorded number.

## Reproduction paths with the flag

Run under the hook on this desktop, 2026-12-09 ~14:40 UTC, flag set as each check documents:

| Check | Command | Result under the hook |
|---|---|---|
| bond-resource-1 | `uv run python -I research/lib/p8audit.py research/lib/bondres1_check.py W63 W74` (the check sets the flag per gate itself) | W63 -0.697463387871, 2461 rows; W74 +0.543913475919, 1636 rows (also with every P8 read failing): equal to the record |
| p8-resource-2 | `GRIMSTRADE_P8_REPRODUCE=W50,W53,W54,W55,W56 uv run python -I research/lib/p8audit.py research/lib/p8resource2_check.py` | W50 +0.392313497017 (534), W53 -2.712228933248 (3114), W54 -1.200999349127 (3077), W55 -1.367272543435 (2500), W56 -2.237795940432 (2615): equal to the record; the rewritten results file differed only in its run time and was not committed |
| tests that set the flag | `tests/test_p8guard.py`, `tests/test_p8sub.py`, `tests/test_p8audit.py` | pass |

Both checks are reproductions under the CoS ruling of 2026-12-09 08:55 UTC (read only to re-run
the gate and check its recorded number). Only statistics were looked at.
Operational note: a fresh lane worktree also needs the gitignored `research/macro.local.json`
(copied from another worktree) for the bond check; `local.toml` alone is not enough.

## Full suite locally, real cache root, flag unset

`uv run pytest -q -p no:cacheprovider` with `GRIMSTRADE_P8_REPRODUCE` unset, on this desktop
(`local.toml` with the real cache root and the private registry present), one process:

- Before merging main: 3,003 passed, 7 xfailed, 0 refusals.
- After merging main (final head): **3,005 passed, 7 xfailed, 0 refusals** (4 min 7 s; the
  hook costs about 0.4 microseconds per open outside the cache root and 2.4 under it).
- A counting plugin in the same run (a second audit hook, scratch only, counts only) saw **509
  opens or listings under the cache root, none of them P8-origin**: the session hook was
  exercised on the real cache and never had to refuse.
- No test needed a flag; no reproduction test was changed.
- Review timing (same desktop, one process each, back to back): the full suite took 251.2 s with
  the hook and 252.9 s with the install skipped (scratch switch, not committed): no measurable
  cost. Per call: about 0.2-0.3 microseconds for a path outside the root, 0.8 for a relative one,
  about 11 under the root (now including `realpath`).

So nothing in the test suite reads P8 copies or P8-built caches today, and from now on a test
that does fails at once.

## Follow-ups

- Lead: put the "Wording for lane-common" paragraph into the lane brief, so lane runs that touch
  the cache start through `p8audit.py`.
- The gate-power / tally capture scripts that run other lanes' code (p8-slip-3's follow-up) can
  simply be run under the hook instead of being gated path by path.
- WIDER: other quarantined sources (P0 held price bars, P10) could use the same hook with their
  own path test; not done here.

## Files

- `research/lib/p8audit.py` (new): the hook, `install`, `watching`, `expected`, the lane runner.
- `research/lib/snaps.py`: `P8_DIRECT_GATES`, `p8_allowed`.
- `tests/conftest.py`: installs the hook; per-test check; `p8audit` fixture.
- `tests/test_p8audit.py` (new).
