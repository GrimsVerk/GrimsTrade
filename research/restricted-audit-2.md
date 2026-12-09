# restricted-audit-2: the open audit covers P0, P2 and the key files, not only P8

**Verdict:**
- The permanent open-audit hook of p8-audit-ci (`research/lib/p8audit.py`, #551) now refuses,
  in every pytest session (CI included) and every lane run started through it:
  - **P0** (held, frozen, reproduction only): every open or listing under the held copy
    `<cache root>/p0-held/`, under the eleven in-place P0 folders its manifest marks "held in
    place" (read from the manifest at install, 13 folder paths), the ETF hours in the intraday
    stores rescued from GitHub's cache, and a worktree's old `research/data/{bars,adj}/`,
    unless `GRIMSTRADE_P0_REPRODUCE` names a gate or replication recorded before the ruling
    (W1-W111, R1-R111) or a lane that read the held versions (ideas-1, eu-1..eu-8,
    diversifier-1, breadth-book-1).
  - **P2** (plain code only): P2's row folder (the private registry's `[P2] minute_base`), the
    desktop's private ledger (`<cache root>/private-ledger/`) and the daily table built from P2
    rows (`derived/micro-1/`), with **no flag at all**.
  - **Key files**: the market-data key file, its endpoint config and the private-mode salt
    (paths from local.toml) and `~/.config/grimstrade/`, with no flag at all.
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
- **P10 is not covered and needs a ruling**: no public custody record makes it reproduction-only
  or lists the records allowed to read it; it is left out until the CoS rules (section below).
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
  root -> source and label), `PATTERNS` (the rescued ETF hours) and a few absolute paths (the
  old bar folders of this worktree, the key files). The private registry's P2 folder and the P0
  manifest's in-place folders are read once at install, never inside the hook.
- Messages and the record name no path, folder, series, value or machine: `<P0 held copy>`,
  `<P0 held in place>`, `<P0 rescued ETF hours>`, `<P0 old lane copy>`, `<P2 rows>`,
  `<private ledger>`, `<table built from P2 rows>`, `<key or salt file>`; P8 as before.
- A refusal is recorded even when the code swallows it; conftest fails the test, or the session
  when it happened outside every test; a lane run exits 3 (1 when the error is not caught).
- `snaps.py` gains `P0_REPRODUCE_ENV`, `P0_LAST_GATE` (111: the last gate on main's
  `gate-null.md` at the ruling, commit d25102a9, 2026-12-08 17:02 UTC), `P0_LANES`, `p0_allowed`.
- The module keeps its name `p8audit.py`, so the command already in the lane briefs
  (`uv run python -I research/lib/p8audit.py <script> [args]`) covers all four sources.
- Cost: the fast path is the same string-prefix test with a few more prefixes (cache root, two
  old bar folders, the key folder and files); only paths under them are classified.

## Coverage by P-id

| P-id | Public custody rule | Covered | How |
|---|---|---|---|
| P8 | retired, reproduction only (p8-exit-1, p8-slip-2) | yes (since #551) | unchanged |
| P0 | held, frozen, reproduction only (CoS 2026-12-08 17:02) | yes | held copy, 13 in-place folders, rescued ETF hours, old lane copies; `GRIMSTRADE_P0_REPRODUCE` |
| P2 | plain code only, no agent reads P2 rows (CoS 2026-12-08 05:55) | yes | row folder, private ledger, P2-built table; no flag |
| P14 | patent counts: "no open copy, stay quarantined" (DECISIONS) | yes, through P8 | held only as P8 copies and W50's P8-built caches |
| P9 | retired; 0 rows ever stored (DECISIONS) | nothing to cover | no file on disk |
| P10 | "frozen" only in triage notes; the lane ruling allows held files while a live book depends on them | **no** | no reproduction-only ruling in the public custody records and no list of allowed records; needs a CoS ruling first |
| P1, P7, P11, P13, P15, P19 | private but in use (statistics only, licence limits) | no (not restricted to reproduction) | nothing to enforce by path |

## Not covered, and why

- **P10**: see the table; a one-line `ORIGINS` entry and a flag once the CoS rules it
  reproduction-only (its folders are in the private registry, `[P10] index_dir`, `ratio_dir`).
- **P0 outside the cache root and this worktree**: old copies in *other* lane worktrees'
  `research/data/{bars,adj}/` (93 worktrees; each run watches only its own) and anything a lane
  copied elsewhere. Their reads go through `harness.bar_dirs`, which prefers the held copy.
- **P2-trained model artefacts**: none found on disk under a known name; the CoS ruling (nothing
  from micro-1, rl-3, ann-1 re-run on P2) has no file to point at beyond `derived/micro-1/`.
- **The desktop jobs and the runner** never load the hook (by design: plain code may read P2).
- Limits shared with #551: native readers that bypass Python's `open` (pyarrow, polars) raise no
  audit event; a symlink from outside the root into it is not followed; a bare name under a
  `dir_fd` is taken relative to the working directory.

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
> P8-origin paths unless `GRIMSTRADE_P8_REPRODUCE` names an allowed gate; P0 paths (the held
> copy, the in-place folders, rescued ETF hours, old `research/data/{bars,adj}`) unless
> `GRIMSTRADE_P0_REPRODUCE` names the gate (W1-W111, R1-R111) or held-version lane being re-run;
> and P2 rows, the private ledger, the P2-built table and the key files always (no flag). A
> refusal means the run is not a reproduction or read something it must not: stop and report it.
> Set a flag only to re-run that gate and check its recorded number.

## Files

- `research/lib/p8audit.py`: the table (`SOURCES`, `ORIGINS`, `PATTERNS`), `classify`, new error
  classes, `watching(root, origins)`.
- `research/lib/snaps.py`: P0 flag, `P0_LAST_GATE`, `P0_LANES`, `p0_allowed`.
- `tests/test_restricted_audit.py` (new, offline): P0 paths and listings with and without the
  flag, manifest in-place folders, P2 paths refused whatever the flags, a swallowed P2 refusal,
  key files, old lane bar folders, the table, a lane run.
- `research/lib/combo2_cash.py`, `combo2_cofall.py`: the bill rates are read on first use, not at
  import (the one refusal the full suite found).
- `tests/conftest.py`, `tests/test_p8audit.py`, `tests/test_live_universe.py`: wording, the
  lane-run summary line, the import-all check unsets the P0 flag too.
