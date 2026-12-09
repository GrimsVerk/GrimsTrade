# p8-audit-ci: a permanent open audit for P8-origin paths

**Verdict:**
- Every test session, CI included, now runs under an audit hook (`research/lib/p8audit.py`) that
  refuses to open or list a P8-origin path unless `GRIMSTRADE_P8_REPRODUCE` names a gate allowed
  for it. A refusal fails the test even when the code under test swallows the error. Lane
  scripts run under the same hook with `uv run python -I research/lib/p8audit.py <script> [args]`.
- No static search is needed any more to show that a run read no P8 copy: the run itself fails.
- FINDINGS_PLACEHOLDER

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
- **Limit.** A bare file name opened relative to a directory descriptor (`dir_fd`, as
  `shutil.rmtree` and `os.fwalk` do) is taken relative to the working directory; no reader in
  research/lib opens that way.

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
- **Lane scripts:** `uv run python -I research/lib/p8audit.py <script.py> [args]` or
  `uv run python -I research/lib/p8audit.py -m <module> [args]` (the script runs as `__main__`).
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

BYPASS_PLACEHOLDER

## Full suite locally, real cache root, flag unset

SUITE_PLACEHOLDER

## Files

- `research/lib/p8audit.py` (new): the hook, `install`, `watching`, `expected`, the lane runner.
- `research/lib/snaps.py`: `P8_DIRECT_GATES`, `p8_allowed`.
- `tests/conftest.py`: installs the hook; per-test check; `p8audit` fixture.
- `tests/test_p8audit.py` (new).
