# restricted-audit-2: the open audit covers P0, P10, P2 and the key files, not only P8

**Verdict:**
- The permanent open-audit hook of p8-audit-ci (`research/lib/p8audit.py`, #551) now refuses,
  in every pytest session (CI included) and every lane run started through it:
  - **P0** (held, frozen, reproduction only): every open or listing under the held copy
    `<cache root>/p0-held/`, under the eleven in-place P0 folders its manifest marks "held in
    place" (read from the manifest at install, 13 folder paths) and a worktree's old
    `research/data/{bars,adj}/`, unless `GRIMSTRADE_P0_REPRODUCE` names one of the 116 gates and
    replications run before the ruling (`snaps.P0_RECORDS`, a frozen set; derivation below) or a
    lane that read the held versions (ideas-1, eu-1..eu-8, diversifier-1, breadth-book-1).
  - **P0 written by the daily runner** (CoS ruling 2026-12-09 23:25 UTC; the runner only ever ran
    on the old price host): the ETF and index bars, bill rates and revisions log of any copy of
    the runner's record (paper-trail clones, replays), the intraday ETF hours wherever a store was
    copied, and the rescued archives holding them; these open only for a replay or reconciliation
    of that run (`snaps.P0_RUNNER_RECORDS`: reconcile-reuse-1, runner-faults-2, review-444,
    data-exit-2), never for a gate's flag. Coin bars in the same folders stay open.
  - **P10** (CoS ruling 2026-12-09 23:20 UTC: held, frozen, reproduction only, exactly like P0;
    its files and anything built from them may be read only to re-run a recorded gate or lane and
    check its recorded number; no new test, feature or reading; never re-fetched): its snapshot
    folders and its sub-folders in lanes' raw folders (paths from the private registry), unless
    `GRIMSTRADE_P10_REPRODUCE` names one of the 18 records that read P10 before the ruling
    (`snaps.P10_RECORDS`).
  - **P2** (plain code only): P2's row folder (the private registry's `[P2] minute_base`), the
    desktop's private ledger (`<cache root>/private-ledger/`) and the daily table built from P2
    rows (`derived/micro-1/`), the desktop's hourly store (`intraday-desktop/`, written by a desktop
    job that holds the private feed's key: P2 by the 23:25 ruling) and two dry-run copies whose
    writer is not established (P2 until it is; private custody note), with **no flag at all**.
  - **Key files**: the market-data key file, its endpoint config and the private-mode salt
    (paths from local.toml), `~/.config/grimstrade/`, and the key pair and wrapped keys rescued
    with the GitHub cache entries, with no flag at all.
- **P0 reproduction still works behind the flag**: W27/W28 (`wide15.py`) and the gate-null-2
  rescores of W20 and W25 re-run under the hook from a fresh worktree with the flag and rewrite
  their committed result files byte-identically; without the flag W27's run stops at its first
  bar read.
- **No false refusals after one fix**: the full suite with the real cache root and every flag
  unset gives 0 refusals under main's hook (3075 passed) and, after the fix below, 0 under the
  widened hook (3088 passed: main's tests plus the 13 new ones). The first widened run found one
  true positive: importing `combo2_cash` (and `combo2_cofall` through it) read the held P0 bill
  rates at import, so the import-all test refused two `<P0 held copy>` opens. The module now
  reads them on first use (`combo2_cash.rates()`, cached; same call, same arguments, so combo-2's
  numbers cannot change); nothing else in the suite touched a restricted path.
- The daily runner and the desktop jobs are untouched and never load the hook (nothing under
  `src/` imports research code; tested since #551). The desktop's ledger job is the only code that
  reads P2 rows from disk; it is plain code and needs no flag, so there is no gap to document on
  the runner side.

Meta lane `restricted-audit-2`, 2026-12-09 (UTC). No statistic computed, nothing re-scored, no
count change, no download. `src/` and the workflows untouched.

## Design (one table, same messages, same session check)

- `SOURCES` in `p8audit.py` is the one table: per source its error class, the flag that may open
  it (None: nothing may) and the test whether the records the flag names allow the path. P8's
  entry is the old behaviour unchanged (`snaps.p8_allowed`).
- Origins: P8 by `snaps.p8_origin` as before; the others by `ORIGINS` (folder under the cache
  root -> source and label), `PATTERNS` (by writer) and a few absolute paths (the
  old bar folders of this worktree, the key files). The private registry's P2 folder and the P0
  manifest's in-place folders are read once at install, never inside the hook.
- Messages and the record name no path, folder, series, value or machine: `<P0 held copy>`,
  `<P0 held in place>`, `<P0 old lane copy>`, `<P0 runner copy>`, `<P0 ETF hours>`,
  `<P10 held files>`, `<P2 rows>`, `<private ledger>`, `<desktop hourly store>`,
  `<table built from P2 rows>`, `<copy of unknown writer>`, `<key or salt file>`; P8 as before.
- A refusal is recorded even when the code swallows it; conftest fails the test, or the session
  when it happened outside every test; a lane run exits 3 (1 when the error is not caught).
- `snaps.py` gains `P0_REPRODUCE_ENV`, `P0_RECORDS` (frozen: the gates and replications run
  before the ruling, commit d25102a9, 2026-12-08 17:02 UTC), `P0_LANES`, `P0_RUNNER_RECORDS`,
  `p0_allowed(name, kind)`, and `P10_REPRODUCE_ENV`, `P10_RECORDS`, `p10_allowed`.
- Paths are classified by the code that wrote them, first match wins: key material rescued with
  the GitHub caches; copies of unknown writer (P2); the runner's ETF hours and revisions and the
  archives holding them; any copy of the runner's record (`data/bars/<non-coin>.csv`,
  `data/rates.csv`, `data/revisions.jsonl`). The coins come from `COINS` (the live universe's
  crypto symbols).
- The module keeps its name `p8audit.py`, so the command already in the lane briefs
  (`uv run python -I research/lib/p8audit.py <script> [args]`) covers all sources.
- Cost: the fast path is the same string-prefix test with a few more prefixes (cache root, two
  old bar folders, the key folder and files); only paths under them are classified.

## Coverage by P-id

| P-id | Public custody rule | Covered | How |
|---|---|---|---|
| P8 | retired, reproduction only (p8-exit-1, p8-slip-2) | yes (since #551) | unchanged |
| P0 | held, frozen, reproduction only (CoS 2026-12-08 17:02; runner copies 2026-12-09 23:25) | yes | held copy, 13 in-place folders, old lane copies (`P0_RECORDS`, `P0_LANES`); runner-written bars, rates, revisions, ETF hours (`P0_RUNNER_RECORDS`); `GRIMSTRADE_P0_REPRODUCE` |
| P2 | plain code only, no agent reads P2 rows (CoS 2026-12-08 05:55) | yes | row folder, private ledger, desktop hourly store, P2-built table, copies of unknown writer; no flag |
| P14 | patent counts: "no open copy, stay quarantined" (DECISIONS) | yes, through P8 | held only as P8 copies and W50's P8-built caches |
| P9 | retired; 0 rows ever stored (DECISIONS) | nothing to cover | no file on disk |
| P10 | held, frozen, reproduction only (CoS 2026-12-09 23:20) | yes | snapshot folders and lane sub-folders (private registry); `GRIMSTRADE_P10_REPRODUCE`, `P10_RECORDS` |
| P1, P7, P11, P13, P15, P19 | private but in use (statistics only, licence limits) | no (not restricted to reproduction) | nothing to enforce by path |

## Not covered, and why

- **The flags are not bound per gate or held version.** A name in `P0_RECORDS` opens every
  held P0 path (all versions, all in-place folders), a name in `P0_RUNNER_RECORDS` every
  runner-written copy, a name in `P10_RECORDS` every P10 path: a flag value opens all of that
  source's paths of its kind. Binding like P8's built files needs a gate -> file map that the
  records do not give (p0-held-copy-1 says only "every gate whose driver reads the bars" used
  version A). The split by writer (held vs runner) is the one binding made.
- **`P0_RECORDS` is "run before the ruling", not "read P0"**: the hook cannot tell which gates'
  drivers read a P0 bar (most read open data only); a gate that reads none simply never opens one.
- **Unaudited child processes**: a subprocess a script starts is not under the hook unless it is
  started through `p8audit.py` too (the import-all test does that; lane scripts with worker pools
  of `multiprocessing` fork inherit it, spawn does not).
- **A script that sets a flag itself** (`os.environ[...] = ...` before reading) passes the hook;
  review catches it, the hook cannot.
- **Key files**: only the files local.toml names (`[marketdata] env_file`, `config_file`,
  `[private] salt_file`), the key folder, and the rescued key material are watched; a key kept
  anywhere else is not.
- **`P0_LANES` excludes the pre-ruling train lanes** that read version A through the harness
  (intended: their tries are not gates; re-running them is no reproduction of a recorded gate).
- **Listing a mixed folder** (a trail copy's `data/bars/`, which holds coin bars too) is open;
  opening an ETF file in it is not.
- **P0 outside the cache root and this worktree**: old copies in *other* lane worktrees'
  `research/data/{bars,adj}/` (93 worktrees; each run watches only its own) and anything a lane
  copied elsewhere. Their reads go through `harness.bar_dirs`, which prefers the held copy.
- **P2-trained model artefacts**: none found on disk under a known name; the CoS ruling (nothing
  from micro-1, rl-3, ann-1 re-run on P2) has no file to point at beyond `derived/micro-1/`.
- **The desktop jobs and the runner** never load the hook (by design: plain code may read P2).
- **Not covered (ruling pending)**: none left. The runner and paper-trail bar copies the review
  listed (`reconcile-reuse-1/pt/data`, `runner-faults-2/trail3/data`,
  `research-data-held/2026-12-09-scratch/*/data/bars`) are classified by writer under the CoS
  ruling of 23:25 UTC (section "By writer").
- Limits shared with #551: native readers that bypass Python's `open` (pyarrow, polars) raise no
  audit event; a symlink from outside the root into it is not followed; a bare name under a
  `dir_fd` is taken relative to the working directory.

## Who may name what (frozen record sets)

- **`P0_RECORDS`** (116 ids): every gate and replication run before the P0 ruling (main at
  d25102a9, 2026-12-08 17:02 UTC). Gates: W1-W111 without the five ids that were never used (W42,
  W52, W67, W92, W94; `gate-null.md` at d25102a9: "Gate ids W92 and W94 are unused (held by the
  lead), as are W42, W52 and W67"), 106 ids. Replications: the ten with a recorded result in a
  `tries.md` row dated before the ruling: R32 (2026-11-25 01:10), R36 (11-25 21:15), R45 (11-26
  00:08), R53 (12-02 13:25), R73 (12-03 03:10), R76 (12-03 07:31), R64 (12-07 10:13), R99 (12-08
  00:30), R106 (12-08 00:50), R111 (12-08 10:32). Every other R id the records name before the
  ruling is "not run" (R37, R40, R41, R43, R44, R46-R51, R54-R63, R65, R66, R68, R69, R71, R72,
  R86-R90, R93, ...) or is not a gate replication (variant tags R1-R7 of xs-century-1 and
  vm-style-1).
- **`P0_LANES`** (unchanged): ideas-1, eu-1..eu-8, diversifier-1, breadth-book-1
  (p0-held-copy-1, "Which past gates used which version").
- **`P0_RUNNER_RECORDS`**: the lanes that made the runner copies on disk and replay or reconcile
  a recorded run with them: reconcile-reuse-1, runner-faults-2, review-444, data-exit-2.
- **`P10_RECORDS`** (18 ids): the gates and lanes whose code reads P10 files on main (callers of
  `snaps.p10_index`, `p10_ratio`, `p10_folder` and the modules importing them, code search
  2026-12-09): gates W86 and W87 (`wide53`), W88 (`wide54`), W93 (`wide57`); lanes info-1 and the
  screens built on its features (micro-1-screen, slow-1-screen, volume-1-screen, usd-1), insure-3
  and the lanes built on it (insure-4, calm-drag-1, gap-2002-1, asset-ledger-1), iv-call-1,
  step-dose-1, survey-6, smooth-screen-1. All ran before the ruling.

## By writer (CoS ruling 2026-12-09 23:25 UTC)

Classified from paths, the held scratch folder's note and `docs/data-sources.md` only (metadata, no
row read); counts of files per folder as the hook classifies them on this desktop:

| Folder | Writer | Hook |
|---|---|---|
| `reconcile-reuse-1/pt/data` | paper-trail clone, 2026-11-25 | 4 ETF bars, rates, revisions: P0 runner; 2 coin bars, sources and the rest: open |
| `runner-faults-2/trail3/data`, `runner-faults-2/intraday/etf-1h` | the runner in runner-faults-2's fault runs, 2026-11-25 | 6 P0 runner, 4 P0 ETF hours; coin bars, crypto hours, funding, open interest: open |
| `actions-cache-rescue/*/store`, `*/_rescue` | the runner's intraday step (GitHub cache) | 80 P0 ETF hours (ETF hours, revisions, store archives); 22 key files (key pair, wrapped AES keys); coin series and manifests: open |
| `research-data-held/2026-12-09-scratch/data-exit-2-dry/C2-desktop/data`, `.../review-444-opus/trail2-branch2/data` | dry runs on paper-trail clones with a dummy key and synthetic answers (data-exit-2), paper-trail clones (review-444) | 5 + 5 P0 runner; coin bars open |
| `research-data-held/2026-12-09-scratch/data-exit-1-{dry,rev}/private/data` | a private-mode dry run of data-exit-1; whether it used a real key is not recorded | 5 + 5 P2 (unknown writer; private custody note); coin bars and recorded open answers: open |
| `intraday-desktop/` (not on this desktop yet) | the desktop hourly collector | P2 |

## Reproduction with the flag (P0)

Fresh detached worktree of this branch (9d5aa60d), local.toml with the cache root and
`[p0] held_dir = ["p0-held/2026-11-13T0138Z", "p0-held/2026-11-18", "p0-held/2026-11-24"]`:

| Run | Result |
|---|---|
| `uv run python -I research/lib/p8audit.py research/lib/wide15.py` (flag unset) | stops at the first bar read: `P0AuditError ... <P0 held copy>`; 1 refusal |
| `GRIMSTRADE_P0_REPRODUCE=W27 uv run python -I research/lib/p8audit.py research/lib/wide15.py` | exit 0; `congress-workload.md` and `refund-runoff.md` rewritten byte-identical (sha256 prefixes `1cd95a72be80bc5a`, `3d2927c9d829c743`, as in p0-held-copy-1); `git status` clean |
| `GRIMSTRADE_P0_REPRODUCE=W20` / `=W25 uv run --with xlrd python -I research/lib/p8audit.py research/lib/gatenull2_rescore_a.py W20` / `W25` | exit 0; t +0.366 and -1.023 (stored 0.37, -1.02); both JSON files byte-identical to main |

## Full suite under the widened hook, real cache root, flags unset

One pytest process at a time (`uv run pytest -q -p no:cacheprovider`, no `-n`, BLAS threads 2),
base = a detached worktree of main 24681687 (main's P8-only hook), wide = this branch merged with
the same main. Wall times are noisy: other lanes shared the machine.

| Run | Code | Result | Refusals | Wall time |
|---|---|---|---|---|
| base1 | main | 3075 passed, 7 xfailed | 0 | 274 s |
| wide1 | branch before the combo-2 fix | 1 failed (import-all test: 2 `<P0 held copy>` refusals in `combo2_cash`, `combo2_cofall`), 3087 passed | 2 | 274 s |
| base2 | main | 3075 passed, 7 xfailed | 0 | 265 s |
| wide2 | branch a0e8623a | 3088 passed, 7 xfailed | 0 | 305 s |
| wide3 | branch a0e8623a | 3088 passed, 7 xfailed | 0 | 552 s (machine under load) |
| final | branch merged with main 4e6b277b (d3433ff7) | 3114 passed, 7 xfailed | 0 | 335 s |
| review | review fixes (frozen sets, writers, P10) merged with main (80f0bef9) | 3187 passed, 7 xfailed, guard test run (no skip) | 0 (no P0, P10 or P2 refusal) | 292 s |
| review2 | the same merged with main dbda9cba (13b6c708) | 3195 passed, 7 xfailed, no skip; ruff, format, mypy clean | 0 | 271 s |

Counted with a scratch plugin that wraps the hook's `check` (counts by origin only, prints no
path; not committed): the whole suite makes 615 opens or listings under watched paths, 522 of
them of open origin; the other 93 (P0 48, P8 36, P2 7, keys 2) all come from the hook's own
tests (`tests/test_restricted_audit.py`, `tests/test_p8audit.py`: synthetic roots, expected
refusals and flagged reproductions). Without those two files: 509 watched opens, all of open
origin, 0 P0, 0 P2, 0 P8, 0 key files (p8-audit-ci counted the same 509 cache-root opens). The
import-all subprocess is checked by its own exit code (0 refusals since the fix). The hook adds
no cost visible above the noise.

## Wording for lane-common (for the lead)

> OPEN AUDIT (p8-audit-ci #551, widened by restricted-audit-2): every pytest session and every
> lane run started with `uv run python -I research/lib/p8audit.py <script>.py [args]` refuses
> P8-origin paths unless `GRIMSTRADE_P8_REPRODUCE` names an allowed gate; held P0 paths (the held
> copy, the in-place folders, old `research/data/{bars,adj}`) unless `GRIMSTRADE_P0_REPRODUCE`
> names a gate or replication run before the P0 ruling or a held-version lane; P0 written by the
> daily runner (trail-copy ETF bars, rates, revisions, ETF hours) unless it names the replay or
> reconciliation of that run; P10 paths unless `GRIMSTRADE_P10_REPRODUCE` names a gate or lane
> that read P10 before its ruling; and P2 rows, the private ledger, the desktop hourly store, the
> P2-built table, copies of unknown writer and the key files always (no flag). A flag value opens
> all of that source's paths of its kind (it is not bound per gate). A refusal means the run is
> not a reproduction or read something it must not: stop and report it. Set a flag only to re-run
> that gate and check its recorded number, never inside the script itself; child processes are
> audited only when started through `p8audit.py`.

## Files

- `research/lib/p8audit.py`: the table (`SOURCES`, `ORIGINS`, `PATTERNS` by writer, P10 folders
  and lane sub-folder from the registry), `classify`, new error classes,
  `watching(root, origins, segments)`.
- `research/lib/snaps.py`: P0 flag, `P0_RECORDS` (frozen), `P0_LANES`, `P0_RUNNER_RECORDS`,
  `p0_allowed(name, kind)`; P10 flag, `P10_RECORDS`, `p10_allowed`.
- `tests/test_restricted_audit.py` (new, offline): P0 paths and listings with and without the
  flag, manifest in-place folders, P2 paths refused whatever the flags, a swallowed P2 refusal,
  key files, old lane bar folders, the table, a lane run; review fixes: runner-written P0 opens
  only for a replay record, coin bars and metadata beside it stay open, unknown writers and the
  desktop store are P2, rescued key material, P10 snapshot and lane folders (synthetic names).
- `research/lib/combo2_cash.py`, `combo2_cofall.py`: the bill rates are read on first use, not at
  import (the one refusal the full suite found).
- `tests/conftest.py`, `tests/test_p8audit.py`, `tests/test_live_universe.py`: wording, the
  lane-run summary line, the import-all check unsets the P0 flag too.
