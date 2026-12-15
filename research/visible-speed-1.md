# visible-speed-1: the backtest's visible bars by bisect (2026-12-09)

Runner change, the DEEPER follow-up of `research/ci-speed-2.md` (#548). There is no strategy
statistic, no card and no gate. Code changed: `src/grimstrade/data.py` (new `VisibleHistory`)
and `src/grimstrade/gym.py` (`backtest` uses it). New tests: `tests/test_visible_speed.py`.
Nothing a run publishes changes (section 3).

## 1. The change

`gym.backtest` decided each day from `visible_history(history, t, universe)`, which calls
`close_time` on every bar of every symbol for every decision day: a replay cost days x bars
Python calls (ci-speed-2 counted 46 million `close_time` calls in one test build).

`data.VisibleHistory(history, universe)` computes each symbol's close times once. `at(t)` then
returns, per symbol, the first `bisect_right(close times, t)` bars. `gym.backtest` builds one
`VisibleHistory` per call (only when `start <= end`) and calls `at` per day. `data.visible` and
`data.visible_history` are unchanged; the other callers (runner, reconcile, publish, report
warm-up, research libs) still use them, one call each per line or run.

Why the slice is the filter, bar for bar:

- `close_time(c, d)` depends only on the asset class and the bar's date. If a symbol's close
  times never fall along its list (non-decreasing, ties allowed), the bars with close time `<= t`
  are exactly a prefix of the list, and `bisect_right` finds its end: ties at `t` are included,
  as the filter's `<=` includes them. Same Bar objects, same order.
- A symbol whose close times fall somewhere along the list (unsorted input) keeps the old filter
  (`visible`) for every day, so unsorted input behaves exactly as before. Whether a list is in
  order is checked once per symbol per backtest, on the close times themselves (not on dates).
- Each symbol's bars are copied into a plain `list` once, at the start, and each `at` returns a
  fresh slice of that copy (a plain `list`, as the filter's list comprehension gave), so a
  strategy that changes its input cannot change later days. Fresh review (2026-12-09): the first
  version sliced the caller's Sequence itself, so a `deque` (a registered Sequence that cannot be
  sliced) raised `TypeError` where the filter worked; the copy fixes it (a test covers it). No
  caller passed one: `data.load_all` gives lists.
- Errors: a symbol missing from the universe raises the same `KeyError` as before, on the first
  decision day's lookup; with no decision day (`start > end`) neither version looks it up.
- Stored bars are always in strictly increasing date order (`data.load` refuses anything else),
  so the runner and the backtest page always take the bisect path.
- One difference no caller relies on: `backtest` reads `history` once at its start, so a change
  made to the history's lists while the backtest runs (by a strategy holding a reference to them)
  is no longer seen (also not an insert at the front: the copy is taken at the start). No
  strategy or caller does this; the strategies get copies. The daily runner loads the history
  (`data.load_all`) and then calls `report.render_backtest` in one thread, public mode only;
  nothing writes to those lists during the call.

The slice copies the visible prefix (C-speed, no per-bar Python call), so the Python work per
day is now symbols x log(bars); the copying is still days x bars bytes, far below the old cost.

## 2. Proof of equality (tests)

`tests/test_visible_speed.py` (seeded randomness only):

- 180 random histories (three shapes: sorted, one adjacent swap, shuffled), 0-5 symbols each,
  asset classes crypto, ETF and an unknown class (timed like an ETF), 0-120 bars with ties
  (the same day again), gaps of 2-8 days, NaN, zero, negative and huge prices, NaN volume, empty
  lists, tuples and list subclasses. Each is asked at every close time present, one second either
  side of each, every decision time and ETF close in range, and times before and after all bars:
  `VisibleHistory.at(t)` equals both `data.visible_history` and a frozen copy of the old filter,
  object for object, as a plain list.
- Every live strategy (`LIVE`, 12 books) over 226 days of a synthetic 6-symbol history with
  missing bars (past its last bar too): the new `gym.backtest` and a frozen copy of the old loop
  give equal decisions (compared by `repr`, so NaN weights count), and every strategy sees the
  same bars every day.
- Fresh lists per call, a strategy that clears its input, the default universe, and the
  `KeyError` / empty-range behaviour.
- The tests catch the obvious wrong versions: without the order check (2 of 7 fail), with
  `bisect_left` (ties at `t` dropped; 3 fail), and returning a tuple's slice as a tuple (3 fail).
- The existing golden digests (`tests/test_golden_simulate.py`, every live strategy on synthetic
  data and on the paper trail) are unchanged and pass.

## 3. Daily dry run (offline, two states)

`replay3.sh` is built around #502/#507 (states S2 = +#502, S3 = +#507 and a register step), so a
two-state cut of it was used (same harness, prep, trails and `check_record`; lead's scratch,
`visible-speed-1-replay2.sh`): a fresh copy of paper-trail at the run's parent, the run's new
bars served from its committed files, network refused by the kernel (`unshare -rn`), clock fixed
at the run's last decision line, `GITHUB_SHA` fixed, each state run alone.

Run replayed: paper-trail c46dfbdf (daily run 2026-12-09 06:58Z; parent afa9f9a2; the run used
code e6af11a3). S1 = main 66c8ef84, S2 = this branch 4e2ac1ec, S1b = S1 again (control).

| Rule | Result |
|---|---|
| R0 control: S1 == S1b | PASS |
| R1 S2 == S1 byte for byte: the 20 files of the trail, stdout, stderr, problems | PASS |
| R4 `check_record` passes on both records | PASS |
| R5 counts equal (research N 5971, scoreboard N 5983, 678 sharpes, same digest) | PASS |
| `reports/backtest.md` (4,082 bytes) | identical |

Wall time of one run (the whole `run_daily.run`, offline, other lanes on the machine):

| State | Wall |
|---|---:|
| S1 main | 70.3 s |
| S1b main again | 73.0 s |
| S2 this branch | 60.0 s |

All 12 live backtests over the stored bars (3,452 bars, 728 days; what the backtest page
replays), same trail and venv: main 8.5 s and 9.2 s, this branch 1.4 s, equal results.

## 4. Test suite timing

Offline (`unshare -rn`, loopback up), one process, `uv run --offline pytest -q -p no:cacheprovider
--durations=40`, no `local.toml`; other lanes ran on the machine.

| Tree | Result | pytest | Wall |
|---|---|---:|---:|
| main 66c8ef84 | 2986 passed, 3 skipped, 7 xfailed | 221.6 s | 228 s |
| this branch 4e2ac1ec (with the 7 new tests) | 2993 passed, 3 skipped, 7 xfailed | 178.0 s | 184 s |

Per test (main to branch): `test_leak_lp.py` `record` setup 19.7 to 10.9 s;
`test_golden_simulate.py` synthetic 13.2 to 4.0 s, paper trail 8.6 to 3.1 s;
`test_private_publish.py` `trails` setup 30.6 to 26.8 s (mostly its 42 daily runs). The new
tests take about 7 s of the branch's time.

## 5. Re-check on the 15 Dec main (runner-slot prep, 2026-12-15)

The branch merged `origin/main` a62ed8a4 (#570). Since the reviewed head 3a78384a, main changed
one file under `src/` (`rates.py`, #522 log-guard-1: an unreadable answer is described, not
quoted) and nothing under `.github/`; `tests/conftest.py` gained the ci-speed-3 parse memo of
`ledger` (no `gym` or `data` code). #502 and #507 were already in the reviewed base. No change
touches `gym.backtest`, `data.visible*` or their callers. Three comments in
`tests/test_visible_speed.py` were reworded because the private-name guard now matches a word
in them; no code changed.

Two-state replay (section 3's script; one change: the snapshot's paper-trail ref is set to the
run's parent, because the main clone first fetched that commit after the run's clock) of
paper-trail 8b86da90 (daily run 2026-12-14T10:08Z; parent 230540ff; the run used code
88607ba2), clock 2026-12-14T10:06:01Z. S1 = main a62ed8a4, S2 = this branch b5d2a06f, S1b = S1
again. That run was in private mode, so its ETF bars are not in the trail; the replay (public
mode, no secrets) gets the two crypto series and refuses every other request, the same 9
problems in every state.

| Rule | Result |
|---|---|
| R0 control: S1 == S1b | PASS |
| R1 S2 == S1 byte for byte: the 20 files of the trail, stdout, stderr, problems | PASS |
| R4 `check_record` passes on both records | PASS |
| R5 counts equal (research N 6074, scoreboard N 6086, 678 sharpes, same digest) | PASS |
| `reports/backtest.md` (4,083 bytes) | identical |

Wall time of one replayed run (a full test suite ran beside it): S1 84.3 s, S1b 93.7 s, S2
81.4 s.

Daily dry run as documented (`run_daily --root <copy of paper-trail>`, then `--intraday`): a
fresh copy of paper-trail at 8b86da90, clock fixed at 2026-12-15T10:06:00Z, no secrets, inside
`unshare -rn` (every request refused), the same frozen refs for both. Main and this branch:
same exit codes (1 for the daily step, every fetch failed; 0 for intraday), stdout, stderr and
all 20 trail files byte-identical (`ledger/research_tries.jsonl`, `reports/backtest.md`,
`reports/scoreboard.md`, `reports/weekly.md` and `ledger/problems.jsonl` written), intraday
folder identical (empty). Daily step wall time: main 96.0 s, branch 80.2 s.

The 12 live backtests over the stored bars (3,474 bars, 733 days), twice each: main 9.49 s and
8.86 s, this branch 1.53 s and 1.46 s, same result digest.

## 6. Prep 2026-12-15 lead 4 (runner-prep-1): replay of the 15 Dec run

The branch merged `origin/main` 5eb2e15d (merge fed2e38e; conflicts only in the append-only
`next-steps.md` and `research/tries.md`, main's lines first). Since section 5's main a62ed8a4,
main changed `ledger.py`, `redactions.py`, `register.py` and `run_daily.py` under `src/` (#538
register-redact-3) and nothing under `.github/`; none of it touches `gym.backtest`, `data.visible*`
or their callers.

Two-state replay (section 5's script, unchanged) of paper-trail a92e72ff (daily run
2026-12-15T16:11Z, run 49585194022; parent 8b86da90; the run used code ae08b6db), clock
2026-12-15T16:08:37Z. S1 = main 5eb2e15d, S2 = this branch fed2e38e, S1b = S1 again. This run
finished before #538 merged, so it is not the stage-3 run; main's code applies the stage-3
migration in the replay, in every state alike ("77 keys replaced by opaque ids, 8 idea names" in
S1, S1b and S2). 5 problems in every state.

| Rule | Result |
|---|---|
| R0 control: S1 == S1b | PASS |
| R1 S2 == S1 byte for byte: the 20 files of the trail, stdout, stderr, problems | PASS |
| R4 `check_record` passes on both records | PASS |
| R5 counts equal (research N 6098, scoreboard N 6110, 678 sharpes, same digest) | PASS |
| `reports/backtest.md` (4,083 bytes) | identical |

Wall time of one replayed run (a test suite ran beside it): S1 91.0 s, S1b 92.9 s, S2 82.2 s.

Checks on fed2e38e (offline, one process, guard ran, not skipped): 3451 passed, 7 xfailed
(235.8 s); ruff, ruff format --check, mypy green.

Still needed at the slot: a fresh review, and the replay again on whatever daily run is latest
then (the 16 Dec run, the first after #538, if nothing else has run).

## Follow-ups

- WIDER: `reconcile.check_lines`, `research/lib/reconcile1.py` and `latecron1.py` call
  `visible_history` once per ledger line on the full history; with many lines they could share a
  `VisibleHistory` too (small today: a run checks its own few lines).
- The ci-speed-2 test memo of `gym.backtest` (`tests/conftest.py`) still compares visible bars
  with `data.visible`; with the backtest this fast it may no longer pay for itself. Measure before
  removing.
