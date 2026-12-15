# intraday-origin-1: origin table for the desktop hourly store; gate-power-4's held P0 folder

**Verdict:**
- The open audit (`research/lib/p8audit.py`) no longer refuses the whole desktop hourly store
  `<cache root>/intraday-desktop/` as P2. It classes each file by the code that writes it
  (`DESKTOP_STORE_TABLE`, CoS ruling 2026-12-10, "Hand-over lead 3" in next-steps): the coin
  series and the collector's run log are **open**, the ETF hours and the revisions log that the
  first run copies from the rescued GitHub store are **P0** (runner kind: only a replay or
  reconciliation of the runner's record opens them), and **every other name is P2** with no flag:
  a file written with the private feed's key, or any writer not established.
- `gate-power-4/p0-held-2026-12-15/` (gate-power-4's draws and captures built on held P0 rows,
  moved aside by #570) is **P0 of a kind no flag opens** (`ORIGINS`, label `<P0 held power
  draws>`, kind `FROZEN`; lead's call on review); a pattern also takes any `p0-held-<date>/` folder
  a lane moves P0-built outputs into. Opens and listings are refused with every flag; checked on
  the real cache root (listing refused, exit 3; `gate-power-4/pooled/` open).
- Readers: no research code reads the desktop store, a rescued intraday store or the held P0
  folder. The only readers are plain code under `src/` (the desktop collector and the daily
  runner's own Actions-cache store), which never load the hook. **The daily runner is not
  touched** and needs no change.

Meta lane `intraday-origin-1`, 2026-12-15 (UTC). Custody, metadata only: classified from file
names, folder dates and the writer code; no file content opened, no row read or printed, no
statistic, no download, no count change. `src/` and the workflows untouched.

## 1. What is on disk (metadata only)

- `<cache root>/intraday-desktop/` does **not exist** (the desktop timers are not installed:
  `systemctl --user list-timers` shows none). No copy of a desktop store (a folder of that name or
  a `collect-log.jsonl`) exists anywhere under the cache root (search pruned at
  `private-ledger/`). So the table is prospective: it fixes the class of every file before the
  first run writes one.
- The first run's seed source: ten rescued GitHub cache entries
  `actions-cache-rescue/intraday-<run>-<attempt>/store/` (rescued 2026-12-08), each with the same
  names: `crypto-1h/{BTC-USD,ETH-USD}.csv`, `etf-1h/{SPY,QQQ,GLD,TLT}.csv`,
  `funding/PF_{XBTUSD,ETHUSD}.csv`, `open-interest/PF_{XBTUSD,ETHUSD}.csv`, `revisions.jsonl`.
  All were written by the daily runner's intraday step in public mode (private mode has never been
  switched on: the secrets are still an owner item), so none was written by a run holding the key.

## 2. The writer code

- `grimstrade.desktop.main(["intraday"])` reads only `[cache] root`; it never calls
  `secrets_from` or `salt_from` and sets no secret in its environment (test below). So the
  premise of the 2026-12-09 23:25 classing ("written by a desktop job that holds the private
  feed's key") does not hold for this job; the 2026-12-10 ruling replaces it.
- First run: `desktop.seed` copies the newest rescued store into the empty folder
  (`shutil.copytree`): coin series, ETF hours and the runner's revisions log.
- Every run: `intraday.collect(base, now, get, etf_hours=False)` asks only Coinbase and Kraken
  Futures (keyless; test below), appends coin hours, funding and open interest, and appends coin
  revision lines to `revisions.jsonl`; `desktop.collect` appends one line to `collect-log.jsonl`
  (time, per-series counts or errors, the seed's entry name, gaps). It never writes or reads
  `etf-1h/` after the seed.

## 3. The table (`p8audit.DESKTOP_STORE_TABLE`, first match wins)

| Path in the store | Writer | Class |
|---|---|---|
| the folder itself (listing) | its names are the collector's | open |
| `crypto-1h/`, `crypto-1h/{BTC-USD,ETH-USD}.csv` | seed copy, then the collector (Coinbase) | open (coin) |
| `funding/`, `open-interest/`, `.../PF_{XBTUSD,ETHUSD}.csv` | seed copy, then the collector (Kraken Futures) | open (coin) |
| `collect-log.jsonl` | the collector's run log | open |
| `etf-1h/` and everything under it | the first-run seed only (the runner's ETF hours from the old price host) | P0, runner kind |
| `revisions.jsonl` | the seed's copy of the runner's log (ETF hour revisions), then coin lines appended; mixed, so the stricter class | P0, runner kind |
| any other name (another coin, a temp file, a folder written with the private feed's key, ...) | not established | P2, no flag |

Counts by class for the files the writer code produces (a seeded first run): **7 open** (2 coin
hours, 2 funding, 2 open interest, the run log), **5 P0** (4 ETF hour files, the revisions log),
**0 P2** expected (P2 is the catch-all for any other name). On this desktop today: 0 files (the
store does not exist).

The test runs the real `desktop.collect` on a synthetic rescued store with synthetic exchange
answers and asserts that the set of files written equals the table's expected set, so a writer
change that adds a file name fails the test (the new name would be P2 until the table is
updated).

Note on the P0 kind: the seeded ETF hours and revisions log carry the label `<P0 ETF hours>`,
the same as the hours in the rescued stores, so they open only for `snaps.P0_RUNNER_RECORDS`
(a replay or reconciliation of the runner's record), never for a gate's flag.

## 4. gate-power-4's held folder

- `ORIGINS["gate-power-4/p0-held-2026-12-15"] = ("P0", "<P0 held power draws>")`, and in
  `PATTERNS` any `p0-held-<suffix>/` folder below the root (only this one exists today; the root's
  own `p0-held/` was already P0).
- Kind `FROZEN` (`FROZEN_LABELS`): no flag opens it, not W1-W111, not `P0_LANES`, not
  `gate-power-4`, `power-floor-1` or a runner record. The draws are a new computation made after
  the P0 ruling and are read by nothing; a later need takes a ruling (lead's call on the review of
  #600; the first version let pre-ruling records open it, as every held P0 path). No code on main
  reads it (gatepower4 and powerfloor1 read only
  `gate-power-4/{pooled,draws-b-v1,capture}/`; their globs stay inside `draws-*`).

## 4a. Review fixes (inverting review of be51c8b9: NO-BREAK)

- Whole-name matches: the table's rows use `re.fullmatch` (a `$` anchor also matched before a
  trailing newline, so `collect-log.jsonl\n` was open; no writer makes such names). Test rows
  with a trailing newline are P2 (P0 under `etf-1h/`).
- Inside the store, `classify` takes the stricter of the table and the general origin
  (`_origins`, `_segments`, `PATTERNS`; order: no flag > runner P0 > a reproduction flag > open).
  The private registry places nothing under the store today; this is defence in depth.
- Symlinks: every path under the root is also tested by its `realpath` target (under the root,
  or an absolute watched path such as the key folder) and the stricter class counts; before, the
  target was tested only when the link's own name was restricted-free, and an absolute target
  outside the root was not tested. Cost: one `realpath` per audited path under the root.
- The no-key test runs `desktop.main(["intraday"])` whole, with the real collector (fake exchange
  answers) and a config naming synthetic key, endpoint and salt files that the hook watches as
  key files: none is opened, `sources.HEADERS` stays empty, no secret enters the environment.
- `desktop.seed` is not changed here: the lead queues it as its own src lane, a precondition for
  installing the desktop timers.

## 5. Readers of intraday files on main

| Code | Reads | Status |
|---|---|---|
| `src/grimstrade/desktop.py` (`newest_rescue`, `seed`, `collect`) | lists `actions-cache-rescue/` (open), copies one rescued store incl. its P0 ETF hours and revisions log once; each run reads the store's `revisions.jsonl` (P0, mixed) to skip logged differences | plain desktop job, never under the hook; not changed (src). Follow-up below |
| `src/grimstrade/run_daily.py --intraday` (daily.yml) | its own Actions-cache store, ETF hours included in public mode | the runner itself; not affected, not touched |
| `scripts/snapshot_rolling.py` | writes its own Kraken open-interest snapshot; reads no store | open, no change |
| `research/lib/*`, `research/*.py` | none reads the desktop store, a rescued store or the held P0 folder (code search for the store names, `actions-cache-rescue`, `etf-1h`, `crypto-1h`, whole-root walks) | nothing to guard; the hook covers any later reader |
| tests | `test_private_record` collects into a temporary folder; `test_restricted_audit` and the new `test_intraday_origin` use synthetic roots | no change beyond the one parameter below |

## 6. Changes

- `research/lib/p8audit.py`: `DESKTOP_STORE`, `DESKTOP_STORE_TABLE`, `desktop_origin`; `classify`
  uses the table for paths in the store; `intraday-desktop` out of `ORIGINS`; the held P0 folder in
  `ORIGINS` and the `p0-held-<date>` pattern; docstring.
- `tests/test_intraday_origin.py` (new, 29 tests after the review fixes): the writer's run classed file by file, the
  table's rows, the coin names equal `intraday.CRYPTO` and `PERPS`, the `intraday` job reads no
  key, the held P0 folder refused without a valid flag (open, listing), its siblings open.
- `tests/test_restricted_audit.py`: the desktop-store P2 case is now a file outside the table
  (`intraday-desktop/keyed/SPY.csv`); the store's coin file is open by the 2026-12-10 ruling.

## 7. Follow-ups

- QUEUED BY THE LEAD as its own src lane (precondition for the timers): before the desktop timers are installed, make
  `desktop.seed` copy only the coin series (`crypto-1h/`, `funding/`, `open-interest/`) and not
  `etf-1h/` or `revisions.jsonl`. Then the desktop store never holds a P0 file, the collector
  never reads one, and the table's P0 rows stay empty. Small, but it changes a desktop job's
  behaviour, so not done in this lane.
- WIDER (low): a copy of the desktop store made elsewhere under the root (another folder name) is
  classed only by the generic patterns (`etf-1h/` P0; a bare `revisions.jsonl` open). Copies are
  not expected (the store lives in one place); a lane that copies it should class the copy.
