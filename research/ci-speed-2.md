# ci-speed-2: the next slow tests (2026-12-09)

Test-speed work, the WIDER follow-up of `research/ci-speed-1.md` (#543). There is no strategy
statistic, no card and no gate. Only test code changed: `tests/conftest.py`,
`tests/test_audit_ledger.py`, `tests/test_audit_stats.py`, `tests/test_private_publish.py`,
`tests/test_leak_lp.py`, `tests/test_cache_picks.py`, `tests/test_stats.py`. Nothing under `src/`
and no workflow changed, so the runner and the paper trail are untouched and the daily dry run
does not apply. No test was marked slow, skipped or narrowed, and no assertion changed.

## 1. The audit modules: `research_memo`

`tests/test_audit_ledger.py` and `tests/test_audit_stats.py` render the scoreboard with the default
`repo=Path(".")`, so each render read the real checkout's research tally (every branch). Both now
opt in with `pytestmark = pytest.mark.usefixtures("research_memo")`.

`research_memo` itself now keeps one memo for the whole session instead of one per module. The
memo was already keyed on everything the tally reads (the three research files' bytes and every
ref with its object id), so a session-wide memo returns exactly what a fresh reading would: a
changed file or ref is read afresh. The patch is still applied only while an opted-in module runs.
With it, `test_audit_data.py`, `test_audit_ledger.py` and `test_audit_stats.py` share one reading
(about 10 s) instead of one or more each.

## 2. The private-mode trails: profile, then a backtest memo

The brief asked to share the synthetic trail builds. Profiling showed they cannot be shared as
trails, and that the trail runs are not where the time goes:

- The three trails of `test_private_publish.py` (`trails`) differ on purpose (base prices, prices
  nudged by a cent, other ETF prices after the switch), and `test_leak_lp.py`'s `record` switches
  on another day (2026-09-26, not 2026-11-26) and runs weekly. No two builds are the same record.
  `test_a_book_that_reads_an_etf_once_stays_commitment_only` builds its own trail with another
  live set. None of them can take another's trail, even as a copy, without changing its input.
- A cProfile of that last test (one build, 31.8 s under the profiler) put 25.9 s (81%) in
  `report.render_backtest`, run once per build: the public-mode switch day renders the backtest
  page, which replays every live strategy day by day over the whole synthetic history
  (`gym.backtest`). Of that, 21.4 s is `data.visible_history`, which filters every bar of every
  symbol for each decision day (46 million `close_time` calls). The 14 private runs, split, guard
  and git commits take the remaining 6 s. `test_leak_lp.py`'s `record` (38.9 s under the
  profiler) has the same shape: 22.3 s in the switch day's one backtest render.

What the builds do share is the early part of that replay: all records hold the same seeded
pre-switch bars, and each switch-day replay starts on the same day. So the change memoizes
`gym.backtest` for these modules (`memo_backtest`, opt-in fixture `backtest_memo` in
`tests/conftest.py`, one memo for the session):

- `gym.backtest` decides day `d` from `strategy(visible_history(history, t_d, universe))`, and the
  live strategies are pure functions of that history. The bars visible at an earlier `t_d` are the
  bars visible at a later `t_e` filtered by their close time, in the same order. So if two
  histories show the same bars at `t_e`, every decision up to day `e` is the same.
- The memo keys on the strategy object, the start day, the symbols with their asset classes,
  `gym.DECIDE_AT` and `data.ETF_CLOSE_UTC`. For an earlier answer under the same key it compares
  the visible bars at the last shared day, bar for bar, reuses the decisions up to that day and
  computes the remaining days with the real `gym.backtest`. Anything else (an earlier bar moved, a
  missing bar, another symbol set, strategy or start) is computed afresh. Callers get copies.
- A new test, `tests/test_stats.py::test_the_test_memo_of_the_backtest_reuses_only_decisions_that_cannot_differ`,
  checks on synthetic bars that every answer equals a fresh `gym.backtest` and that only the days
  that cannot be reused are replayed: a repeat, a longer record, a shorter question, a moved early
  bar, a missing bar (reused exactly up to the day before it closed), another strategy, start or
  symbol set, an empty range, and that callers get copies.

The memo is not active in any other module (patched in only while an opted-in module runs), and
it does not touch `pricesource.decide`, the private-mode read log of the daily decisions: the
backtest page is rendered only in public mode, outside it.

Effect: `test_leak_lp.py` runs first (alphabetical) and pays its replay in full (setup 19.7 s to
19.4 s). The first trail of `test_private_publish.py` then replays only the days after
2026-09-25, and the two other trails and the single-book test replay nothing new (their switch
days show the same bars): `trails` 61.6 s to 30.4 s, the single-book test 16.7 s to 4.0 s.

## 3. `test_cache_picks.py`

`_sources()` (read and `ast.parse` every `.py` under `src/` and `research/`) is now
`functools.cache`d and returns a tuple; both scans only read the trees. The second scan drops from
4.7 s to 1.5 s (the rest is its own tree walk).

## 4. Timings (offline, one process, no `local.toml`, loopback up)

`unshare -rn` with `ip link set lo up`, `uv run --offline pytest -q -p no:cacheprovider
--durations=40`, as in ci-speed-1. Wall time from the shell. Other lanes ran on the machine at the
same time; during the baseline this lane also ran two profiling runs (one extra process each).

| Tree | Result | Wall |
|---|---|---:|
| c08d46c1 (main 68238dab plus this lane's handoff line) | 2943 passed, 3 skipped, 7 xfailed | 377 s (6:17) |
| 66b7f5f7 (this change) | 2944 passed, 3 skipped, 7 xfailed (the one extra pass is the new memo test) | 221 s (3:41) |
| 10e1da2e (with the record; `git merge origin/main` was a no-op, main still 68238dab) | 2944 passed, 3 skipped, 7 xfailed | 221 s (3:41) |

The whole suite: 377 s to 221 s (-156 s, -41%). Per test (baseline to after):

| Test | Before | After |
|---|---:|---:|
| `test_private_publish.py` `trails` setup | 61.6 | 30.4 |
| `test_audit_ledger.py::test_a_strategy_changed_under_its_name_is_flagged` | 37.2 | <0.8 |
| `test_audit_data.py::test_a_revised_bar_is_reported` (pays the one tally reading) | 28.6 | 10.1 |
| `test_leak_lp.py` `record` setup | 19.7 | 19.4 |
| `test_audit_stats.py::test_the_scoreboard_says_how_fresh_each_assets_data_is` | 18.6 | <0.8 |
| `test_audit_stats.py::test_the_scoreboard_counts_days_a_strategy_never_decided_on` | 18.5 | <0.8 |
| `test_audit_ledger.py::test_a_backdated_decision_is_not_credited` | 18.4 | <0.8 |
| `test_private_publish.py::test_a_book_that_reads_an_etf_once_stays_commitment_only` | 16.7 | 4.0 |
| `test_cache_picks.py::test_pinned_snapshots_are_named_once` | 4.7 | 1.5 |

("<0.8": below the 40th-slowest duration of the after run.) The tally reading itself was 28.6 s in
the baseline's first test and 10.1 s after; that difference is machine load between the runs, not
this change. On CI (one process, every branch fetched) the same tests should shrink in the same
proportion; that is an estimate, not a measured CI run.

`tests/test_live_universe.py`: the brief expected it to fail locally since #542 (`macro` reads a
P8 path at import time). It passed in all three runs here, because this worktree has no
`local.toml`, as on CI; it fails only with a lane `local.toml` that names the P8 path. Not
touched here (lane p8-slip-3 fixes it).

## 5. What is left (after durations)

| s | Test | Note |
|---:|---|---|
| 30.4 | `test_private_publish.py` `trails` | Mostly the two months of replay beyond leak-lp's switch day plus 42 daily runs. |
| 19.4 | `test_leak_lp.py` `record` | The one full switch-day replay (about 17 s) every later module reuses. |
| 11.3, 8.4 | `test_golden_simulate.py`, two replays | Same `visible_history` cost: the check is the replay. |
| 10.1 | `test_audit_data.py::test_a_revised_bar_is_reported` | The session's one reading of the research tally. |

## Follow-ups

- DEEPER: `data.visible` filters every bar of the history for each decision day, so a backtest is
  days x bars; bars are sorted by date, so a `bisect` on the close time (or one forward pass in
  `gym.backtest`) would make the replay linear. It would cut the leak-lp, private-publish and
  golden-simulate replays (about 60 s of the 221 s) and the daily runner's own backtest page. A
  `src/` change: needs a fresh review and the daily dry run.
- DEEPER (from ci-speed-1, still open): a tally memo inside `ledger.py`, and bounding the
  every-branch read with the register.
