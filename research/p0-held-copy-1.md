# p0-held-copy-1: one held, dated copy of the P0 bars; the harness reads it; the host is barred

Lane p0-held-copy-1, 2026-12-08. Engineering and data custody, not a test: no statistic, no
card, no tries row; `gate-null.md` and the counts are unchanged.

CoS ruling (2026-12-08, 17:02 UTC): the daily bars that research fetched from the old price host
into the gitignored `research/data/{bars,adj}/` of the lane worktrees are **private dataset P0**:
held, frozen, **reproduction only** (re-run and verify past gates); never used for a new test,
gate, feature or re-score; never re-fetched (no request to that host at all). This lane closes
gap 1 of `research/replicate-old-1.md`: those bars could be read only from old lane worktrees.

## Verdict

- Every copy was inventoried (93 worktrees, 5,756 files, metadata and sha256 only; no row was
  read). They hold **197 file names in 243 distinct versions**. One read-only copy of each
  version now sits under `<cache root>/p0-held/` (124 MB) with a sha256 manifest. Originals
  untouched, nothing deleted.
- `research/lib/harness.py` now reads the held copy through a new `[p0] held_dir` key in
  `local.toml`, falls back to the old `research/data/`, and otherwise fails with "P0 is held,
  frozen, reproduction only; set [p0] held_dir".
- The documented rebuild (`research/lib/fetch.py`) and the five other research fetchers that
  asked the old host now refuse before any request: "barred; use the held copy (P0, reproduction
  only)". Tested offline.
- **W27 (and W28) re-run from a fresh worktree on the held copy: byte-identical** to
  `research/results/` (both 88-line files, same sha256 as main), in a network namespace with no
  network and no `research/data/` folder.

## Inventory (step 1)

Scope: `research/data/{bars,adj}/` of every worktree under `grimstrade-lanes/` and the main clone
(the main clone has none). Script (scratch, not committed): per file name, size, sha256, mtime
and the worktree's `fetched.txt` stamp. The full list is `<cache root>/p0-held/inventory-2026-12-08.jsonl`
(one line per copy; it holds machine paths, so it stays in the cache). One worktree
(`replicate-old-1`) links its `research/data` to the `wide-15` worktree; its files are counted there.

| Group | Names | Versions | Written by | Copies | Where |
|---|---:|---:|---|---:|---|
| The documented rebuild (`fetch.py`): 21 ETFs raw and adjusted, 4 price indexes, the bill rate, 8 coins | 55 | 101 | `fetch.py`, two runs on 2026-11-13 | 81-87 per name | almost every lane worktree |
| Euro-listed funds and dollar twins converted to euros (eu-1, eu-2) | 72 | 72 | `eu1_data.py`, `eu2_data.py`, 2026-11-18 | 13-14 | eu-1..eu-8, register-2/3, summary-4, breadth-*, seasonal-1 |
| Two mutual funds (diversifier-1) | 4 | 4 | `diversifier1.py`, 2026-11-18 | 1 | diversifier-1 |
| Wider ETF set and coin-data conversions (breadth-book-1) | 66 | 66 | `bbook1.py prep`, 2026-11-24 | 3 | breadth-book-1, breadth-anatomy-1, seasonal-1 |

Two versions of the same file exist only in the rebuild group: the 46 ETF and index files
(the 8 coin files and the bill rate are identical in both runs). Version **A** is the run stamped
2026-11-13 01:38:39 UTC; version **B** the run stamped 05:43:05 UTC. B is held by one worktree
only (`ideas`); every other worktree holds A, including every copy written later (mtimes up to
2026-11-25). The two differ by a few bytes per file (a few late rows, since the second run had a
later "now"); no row was compared.

## The held copy (step 2)

`<cache root>/p0-held/`, files mode 0444, folders 0555, copied with `shutil.copy2` (mtime kept)
and each copy's sha256 checked against its source:

| Folder | Files | What |
|---|---:|---|
| `2026-11-13T0138Z/` | 55 | version A of the rebuild group (complete: ETFs, indexes, bill rate, coins) |
| `2026-11-13T0543Z/` | 46 | version B: only the 46 files that differ from A |
| `2026-11-18/` | 76 | eu-1/eu-2 and diversifier-1 files |
| `2026-11-24/` | 66 | breadth-book-1 files |
| `manifest.jsonl` | 243 lines | path, sha256, bytes, version, origin, writer, source worktree, source mtime, `fetched.txt` stamp, number of identical copies, status "held, frozen, reproduction only" |

Origin per file (manifest `origin`): 151 are P0 as fetched, 58 P0 converted from cached
responses (breadth-book-1), 16 P0 converted with the quarantined euro reference rate, 2 exchange
coin bars converted with that rate, 8 exchange coin bars (open, held beside P0 because the
harness reads them from the same folder) and 8 coin-data conversions (open). The coin files are
not P0, but they are held, frozen and read the same way so a re-run needs one folder only.

### Which past gates used which version

| Version | Used by |
|---|---|
| A (`2026-11-13T0138Z`) | every gate whose driver reads the bars (harness `load_history`/`bill_rates` or `research/data` directly). Checked against the worktrees still on disk: wide-1, wide-6..wide-13, wide-15..wide-21, weather-1/2, parked-gates-1, gate-power hold A. wide-22, wide-23, wide-33, gate-null-2 and gate-null-6 have no worktree left; A is inferred (B never left the `ideas` worktree, and every copy made after 2026-11-13 05:43 UTC is A). W27/W28 re-ran byte-identical on A (below). |
| B (`2026-11-13T0543Z`) | only lane ideas-1 (2026-11-13, finished 05:53 UTC, ten minutes after its own re-fetch): the train tries of its eight cards. No gate (the first W gates are from 2026-11-18). To re-run ideas-1, put `"p0-held/2026-11-13T0543Z"` first in `held_dir`, then the A folder. |
| `2026-11-18`, `2026-11-24` | the eu-* lanes, diversifier-1 and breadth-book-1 (one version each). |

## The harness (step 3)

`harness.bar_dirs()` returns the folders the bars are read from:

1. `[p0] held_dir` in `local.toml`: one path or a list; a relative path is relative to the cache
   root; for each symbol the first folder that has its file wins (so a version folder can be
   followed by the extras folders). A folder without `bars/` or `adj/` fails clearly.
2. Without the key: the old `research/data/` of the worktree, if it has `bars/` (unchanged
   behaviour for lanes that still have it).
3. Neither: `FileNotFoundError` "P0 is held, frozen, reproduction only; set [p0] held_dir ...".

`load_history` and `bill_rates` read through it, with the same checks as
`grimstrade.data.load` (header, field count, increasing dates, no ETF bar on a weekend).
Outputs, `runs/` and `rl/` are still written under `research/data/` (`harness.DATA`).
`local.toml.example` documents the key with a placeholder. The setting that reproduces the gates:

    [p0]
    held_dir = ["p0-held/2026-11-13T0138Z", "p0-held/2026-11-18", "p0-held/2026-11-24"]

The runner (`src/grimstrade`, `.github`) is not touched: the harness lives in `research/lib`, and
the live runner still reads its own source and keeps its own code until it switches.

## The guard (step 4)

`research/lib/p0held.py`: `refuse(url)` raises `P0HeldError` for the old host's registrable
domain and every subdomain (matched by the SHA-256 of the domain, as `p8exit` does) and lets
other hosts through; `refuse_rebuild()` always raises. `fetch.py` calls `refuse_rebuild()` at the
top of `main()` and `yahoo_all()` (before any request, also before the coin requests, so no
partial rebuild can overwrite anything) and `refuse(url)` in `get()`. The other research
fetchers that asked the host call `refuse(url)` in their request function: `eu1_data.py` (and
through it `eu2_data.py`), `survey5_fetch.py`, `fetch_insure2.py`, `fetch_insure3.py`,
`long_x_fetch.py`. `diversifier1.py` goes through `fetch.yahoo_all` and is covered.
`eu1_data.fetch()` (without `fx_only`) and `eu2_data.fetch()` also call `refuse_rebuild()` first (review): their loops swallow a failed ticker and then stamp a new `raw-<date>` folder, which `newest_raw()` would pick over the cached one, so they must refuse before any folder, request or stamp. `reversal3rd1_fetch.py` already made no request. Not covered (not research, or the runner):
`src/grimstrade/sources.py`, `src/grimstrade/intraday.py` (live runner), `scripts/snapshot_rolling.py`,
`scripts/backfill/small.py`: see follow-ups.

## Other cache folders: P0 too (lead's call, 2026-12-08)

Every response ever fetched from the old price host is P0, wherever it lies: the bars held here
and the eleven other cache folders with raw responses of the same host (daily and hourly
snapshot folders and several lanes' raw downloads) alike. The same rules hold for all of it:
held, frozen, reproduction only, never re-fetched, never named beyond what the repo already
says until the runner's naming pass. The eleven folders stay where they are (downloaded data is
never deleted or moved for this); they are not in `p0-held/manifest.jsonl` yet, and a later lane
may add their sha256 lines to it.

## Manifest lines for two replicate-old-1 inputs (step 5)

Appended to `<cache root>/manifest.jsonl` (hashes only, `fetched_at` = file mtime, no row read):

| Path | Bytes | sha256 |
|---|---:|---|
| `wide-28/nics/2026-11-26/nics-firearm-background-checks.csv` | 1,249,714 | `ae0476f1bfe0df28582c8a3a6aecedda4ce0e9ad779cb875971611344533cfd6` (equals the hash in `cards/wide-28.md`) |
| `treasury/tic-wide-56/s1_globl.txt` | 3,212,186 | `6ac22414083e85968d18fc2aea5c5f69fdb8eb4bad522fa17713c9c9190a8733` (no earlier hash; W89's exact re-run in replicate-old-1 vouches for it) |

## W27 re-run from a fresh worktree (step 6)

A new detached worktree of this branch (commit 326e081f), no `research/data/`, a `local.toml`
with only the private folder, the cache root and the `held_dir` above, and
`research/macro.local.json` copied from its `.example` (replicate-old-1 gap 2). Run:
`unshare -rn .venv/bin/python -I research/lib/wide15.py` (no network in the namespace; BLAS
threads 2). Exit 0 in 2.3 s; it rewrote both result files, and both are byte-identical to the
committed ones (sha256 prefixes `1cd95a72be80bc5a` congress-workload, `3d2927c9d829c743`
refund-runoff, the same on main), so `git status` stayed clean. W27's headline is unchanged
(b -0.009% per unit, t -0.19, 1,653 rows).

## Tests

- `tests/test_p0held.py` (10, offline: `urlopen` fails the test if called): `fetch.main()`,
  `fetch.yahoo_all()` and `fetch.get()` refuse with the barred message; the four other fetchers'
  `get()` refuse; the guard matches the host and its subdomains only; `bar_dirs` resolves a list
  relative to the cache root and a single absolute path, fails clearly on a missing folder, falls
  back to `research/data/`, and fails clearly with neither; `load_history` takes the first
  folder with a file, `adj/` over `bars/`, keeps the train cut, and names a missing symbol.
- `tests/test_wide16.py::test_train_loader_stops_at_the_cut` now writes a temporary held folder
  instead of patching `data.load_all`, which the harness no longer calls.
- ruff, ruff format, mypy clean. `tests/test_no_downloaded_data.py::test_no_private_source_named`
  fails locally on main too (it reads the private registry, whose newer patterns hit older files;
  none of the hits is in a file this lane wrote); CI has no registry.

## Follow-ups

- Eight libs read `research/data/{bars,adj}` directly, not through the harness: `eu1_check`,
  `eu2_data`, `fastcap_stocks1`, `lstrend2_run`, `pooled1`, `rulecspeed1`, `wide8_turn`,
  `idea_survey4_carry` (`bbook1`, `diversifier1`, `eu1_data` only write there). And
  `gatenull2_rescore_a` points `harness.DATA` at a folder, which `held_dir` now overrides for
  the bars. To re-run one of those, point it at `harness.bar_dirs()` first.
- Eleven other cache folders hold raw responses from the same host (daily and hourly snapshot
  folders and several lanes' raw downloads). They are outside `research/data` and outside this
  copy.
- The scripts and runner code listed under step 4 still name and call the host; they follow the
  runner switch and its naming pass.
- The private registry has no P0 entry yet (host, held folder, versions): CoS.

DONE 2026-12-08 p0-held-copy-1: 243 versions of 197 bar files held read-only under
`<cache root>/p0-held/` (A 2026-11-13T0138Z for every gate, B only ideas-1), manifest with sha256;
harness reads `[p0] held_dir`; old-host fetchers barred (tested offline); W27/W28 byte-identical
from a fresh worktree on the held copy; NICS and TIC S hashed into the cache manifest.
