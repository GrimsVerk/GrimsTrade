# desktop-seed-coin-only-1: the desktop store's seed copies only the coin series

**Verdict:**
- `desktop.seed` now copies only the collector's own coin series from the newest rescued GitHub
  store: `crypto-1h/{BTC-USD,ETH-USD}.csv`, `funding/PF_{XBTUSD,ETHUSD}.csv` and
  `open-interest/PF_{XBTUSD,ETHUSD}.csv` (`desktop.SEEDED`, built from `intraday.CRYPTO` and
  `PERPS`). It never copies `etf-1h/` (held P0 hours from the old price host) or the runner's
  `revisions.jsonl` (its ETF-hour lines); both stay in the rescues. Any other file of a rescue (a
  stray name) is not copied either. Links (after the inverting review of #606, which found a
  symlinked series folder or store followed): a file is copied only if it is a regular file with
  one hard link reached through no symbolic link (`src.resolve()` equals the resolved store plus
  its name; the store itself no link), into a destination folder that resolves inside the store;
  nothing is seeded if a target folder or file in the store is a link; `newest_rescue` never
  takes a symlinked entry or store. Delta check (race nit): each file is now opened once, step by
  step from the open store folder with O_NOFOLLOW (`_copy_one`), checked by `fstat` of the open
  file (regular, one hard link) and copied from that descriptor into a new file created with
  O_CREAT | O_EXCL | O_NOFOLLOW (never through a link, never overwriting); nothing is seeded when
  `base` itself is a link.
- The desktop collector writes revisions of stored coin rows to its own `coin-revisions.jsonl`
  (`desktop.COIN_REVISIONS`), a new open row in `p8audit.DESKTOP_STORE_TABLE`. So every file the
  desktop writer puts in `<cache root>/intraday-desktop/` is open: 6 coin series, `collect-log.jsonl`
  and `coin-revisions.jsonl` (tested under the hook).
- **The daily runner is not changed.** The one shared change is an optional keyword in
  `intraday.collect` (`revisions`, the log file's name) whose default is the old name; both runner
  calls in `run_daily` pass no such keyword, so the runner's store still gets `revisions.jsonl`
  (tested). `run_daily.py`, `daily.yml` and every workflow are untouched.

Meta lane `desktop-seed-coin-only-1`, 2026-12-15 (UTC), lead 4. A precondition for installing
the desktop timers. Follow-up of `research/intraday-origin-1.md` section 7 and the inverting review
of #600 (both recommended this change). Code and synthetic tests only: no file under the cache
root opened, no row read, no statistic, no download, no count change.

## 1. Why

- The desktop store is meant for RL work, and P0 rows may never feed a new feature or model.
- Once seeded, a P0 copy could never be deleted (owner data rule 1), only quarantined.
- `<cache root>/intraday-desktop/` does not exist yet (checked by existence only, nothing listed),
  so no seeded P0 copy needs handling: the change lands before the first seed.

## 2. The revisions log: why a new name

`intraday.collect` always wrote `<store>/revisions.jsonl` and read it to log each difference once.
Without the seed's copy the collector would start that file fresh with coin lines only, but the
store table classes `revisions.jsonl` P0 (the seed's mixed copy); the #600 review asked to keep
that row (stricter, costs nothing). Two options:
- no revisions log on the desktop: loses the record of coin rows the exchanges later show
  differently, which the RL work may want; rejected;
- a fresh coin-only log under its own name, classed open: chosen. The collector needs nothing
  from the GitHub-era log: the file only de-duplicates its own lines.

Coin collection is otherwise identical: the same series, requests, rows and run log. The only
visible effect of the fresh log: a coin difference already logged on GitHub, if the source still
shows it inside its re-fetch window (Coinbase: the last 24 stored hours; Kraken funding: 12
months; open interest: the last 24 stored hours), is logged once more in `coin-revisions.jsonl`
at the first run. The GitHub-era lines stay in the rescues.

The table keeps its P0 rows for `etf-1h/` and `revisions.jsonl` (now written by no code): a store
seeded by the old code elsewhere is still classed strictly.

## 3. Changes

| File | Change |
|---|---|
| `src/grimstrade/desktop.py` | `SEEDED`, `COIN_REVISIONS`; `seed` copies the `SEEDED` files only (regular, one hard link, no link on the path, none in the destination), returns the rescue's name only if something was copied; `collect` passes `revisions=COIN_REVISIONS`; module text |
| `src/grimstrade/intraday.py` | `collect(..., revisions=REVISIONS)`: the log's name, default unchanged |
| `research/lib/p8audit.py` | table row `coin-revisions.jsonl` open; writer texts of the P0 rows and the header updated |
| `docs/DECISIONS.md` | the 2026-12-15 entry's `revisions.jsonl` wording (no longer seeded or written) |
| `docs/data-sources.md` | the seed paragraph |
| `tests/test_intraday_origin.py` | see 4 |
| `tests/test_private_record.py` | the rescued-store test uses a collector series name (`BTC-USD.csv`; the old `XBTUSD.csv` is not a collector file and is no longer copied) |

## 4. Tests (synthetic stores in temporary folders, offline)

- `test_the_seed_copies_only_the_coin_series`: a rescued store with coin series, ETF hours, the
  runner's revisions log and a stray `crypto-1h/SOL-USD.csv`; the seed writes exactly the 6 coin
  files, byte-identical, no `etf-1h/`, no `revisions.jsonl`; the rescue is unchanged; no second
  seed into a non-empty store; a rescue with no coin series seeds nothing and creates no folder.
- `test_the_seed_follows_no_link` (review of #606): a symlinked `crypto-1h/` in the rescue (its
  coin files not copied, the plain folders are), a hard-linked coin file (not copied), a symlinked
  store and entry (`newest_rescue` takes the plain older one; seeding from the link copies
  nothing), a symlinked target folder in the store (nothing seeded, the outside folder unchanged).
- `test_the_seed_opens_each_file_once_through_no_link` (race): a source file and a series folder
  swapped for links just before their open, and a link planted at a destination just before its
  creation, are not followed (the outside file is unchanged); `base` itself a link seeds nothing.
- `test_every_file_the_desktop_collector_writes_is_open`: seed plus collect, then a second collect
  an hour later: no error, the stored BTC hour kept (`+0`) and its changed close logged once in
  `coin-revisions.jsonl`, ETH appended (`+1`), only keyless hosts asked; the written files are
  exactly the 6 coin series, `collect-log.jsonl` and `coin-revisions.jsonl`, each open under
  `DESKTOP_STORE_TABLE` and `classify`; under the hook every file and folder opens with no flag and
  nothing is refused.
- `test_the_runner_keeps_its_revisions_log_name`: `intraday.collect` without the keyword (the
  runner's call) still writes `revisions.jsonl`.
- `test_desktop_store_table`: `coin-revisions.jsonl` open; with a trailing newline, or inside a
  series folder, P2.

## 5. Follow-ups

- None needed for the timers from this side. Installing them stays the owner's machine setup.
