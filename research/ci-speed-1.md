# ci-speed-1: the five slow audit-data tests (2026-12-09)

Test-speed work, the WIDER follow-up of `research/ci-health-1.md`. There is no strategy statistic, no
card and no gate. Only test code changed: `tests/conftest.py`, `tests/test_audit_data.py`,
`tests/test_stats.py`. Nothing under `src/` and no workflow changed, so the runner and the paper
trail are untouched and the daily dry run does not apply.

## 1. Where the time went

`--durations=30` on the offline baseline (section 3) put the five `run_daily.run` tests in
`tests/test_audit_data.py` at 209, 141, 140, 139 and 69 s (699 s of the 1,078 s run). A cProfile
of one of them (`test_a_runs_problems_are_kept_in_the_record`, 163 s under the profiler) showed
162.8 s, more than 99%, inside `ledger._visible_research`:

- The tests call `run_daily.run(tmp_path, now, get)` with the default `repo=Path(".")`, the real
  checkout. One daily run asks for the research tally nine times: `record_research` once, and
  `count_tries` / `research_sharpes` / `total_tries` from the scoreboard, backtest and weekly pages.
- Each reading parses `research/tries.md`, the register and `research/ideas.md` from the working
  tree and from every local and remote branch (about 980 refs in this clone; CI checks out with
  `fetch-depth: 0`, so it reads every branch too): about 425 texts and 460 git calls per reading,
  about 18 s each here. The result is the same all nine times, and the same in every test of the
  module, because none of them touches the checkout.

This is also why the suite grows every day: every new branch and every new `tries.md` row makes
each of these readings slower.

## 2. The change

`tests/conftest.py` gets an opt-in, module-scoped fixture `research_memo` that wraps
`ledger._visible_research` with a memo keyed on everything that function reads:

- the bytes of `research/tries.md`, `research/register/tries.jsonl` and `research/ideas.md` in the
  working tree (or that each is absent);
- `git for-each-ref --format='%(refname) %(objectname) %(symref)'` over the same ref prefixes the
  function reads (`refs/heads`, `refs/remotes`), with the same `--no-replace-objects` git;
- the resolved repo path.

Git objects cannot change under their ids, so equal keys mean equal inputs; a changed file, a new
branch or a moved branch is read afresh. Each caller gets its own copy of the dict.
`tests/test_audit_data.py` opts in with `pytestmark = pytest.mark.usefixtures("research_memo")`.

Why no check is weaker: every assertion in the module is unchanged and runs on the same inputs.
The tally is still computed in full from the real checkout (once per module, by the first test
that needs it), and every later run gets exactly the value a fresh reading would return. No test
was marked slow, skipped or narrowed. A new test,
`tests/test_stats.py::test_the_test_memo_of_the_research_tally_reads_every_change`, checks the
memo itself on a scratch git repo: a new branch, a branch moved to a new commit, a new, changed
and deleted working-tree file each force a new reading, an unchanged state does not, and callers
get copies.

Not chosen: caching inside `ledger.py` itself. It would speed the daily runner and every other
caller too, but it is a runner change (dry run with network, fresh review), and a process-wide
cache in the runner needs more thought than this lane's budget. Listed as a follow-up.

## 3. Timings (offline, one process, no `local.toml`, loopback up)

`unshare -rn` with `ip link set lo up`, `uv run --offline pytest -q -p no:cacheprovider
--durations=30`, as in ci-health-1. Wall time from the shell. Other lanes ran on the machine at
the same time, and during part of the baseline run this lane also ran its profiling (one extra
process), so the baseline is a little pessimistic.

| Tree | Result | Wall |
|---|---|---:|
| df71247c (main f09d5037 plus this lane's handoff line) | 2883 passed, 3 skipped, 7 xfailed | 1,078 s (17:58) |
| b4fc14c1 (this change) | 2884 passed, 3 skipped, 7 xfailed (the one extra pass is the new memo test) | 361 s (6:01) |
| 4ce04079 (this change merged with main e12af99b) | 2885 passed, 3 skipped, 7 xfailed (main added one test meanwhile) | 373 s (6:13) |

`tests/test_audit_data.py` alone: 641 s before (an earlier lone run), 13.5 s after; the first
test pays the one reading (11.4 s), the other four run-based tests take 0.4-0.5 s each.
The whole suite: 1,078 s to 361 s (-717 s, -67%). On CI, where pytest took 26.4 min on e6af11a3,
the same share would bring pytest to roughly 9 min; that is an estimate, not a measured CI run.
The next ten slowest durations in the after run are those of section 4, within a few percent.

## 4. The next ten slowest tests (baseline durations; not changed here)

| s | Test | What could be done |
|---:|---|---|
| 65.6 | `test_private_publish.py::test_only_coin_only_books_publish_more_than_a_commitment` (setup, module fixture `trails`) | Three synthetic trails of 14 daily runs each, built once per module; profile first, then share one build with `test_leak_lp.py` (session scope) or cut runs where a test only needs part of December. |
| 39.8 | `test_audit_ledger.py::test_a_strategy_changed_under_its_name_is_flagged` | Two `report.render` calls with the default `repo=Path(".")`: the real checkout's research tally again. Opt the module into `research_memo`, or pass an empty repo where the test is not about the tally. |
| 21.5 | `test_leak_lp.py::test_the_public_set_bounds_no_p2_return` (setup, module fixture `record`) | Weekly private-mode runs to January; same as the first row: profile, then share the built record across modules. |
| 20.8 | `test_audit_stats.py::test_the_scoreboard_counts_days_a_strategy_never_decided_on` | `report.render` on the real checkout's tally: `research_memo`. |
| 20.1 | `test_audit_stats.py::test_the_scoreboard_says_how_fresh_each_assets_data_is` | `report.render` and `weekly.render` on the real checkout's tally: `research_memo`. |
| 19.9 | `test_audit_ledger.py::test_a_backdated_decision_is_not_credited` | `report.render` on the real checkout's tally: `research_memo`. |
| 18.0 | `test_private_publish.py::test_a_book_that_reads_an_etf_once_stays_commitment_only` | Builds its own 14-run trail; profile the run itself (no real-repo reading: `code` is an empty folder). |
| 12.2 | `test_golden_simulate.py::test_every_live_strategy_replays_exactly_as_recorded_on_synthetic_data` | A full replay of every live strategy; the check is the replay, so little to gain short of profiling `gym.simulate`. |
| 9.1 | `test_golden_simulate.py::test_every_live_strategy_replays_exactly_as_recorded_on_the_paper_trail` | Same, on the real paper trail; inherent to the check. |
| 6.0 | `test_cache_picks.py::test_pinned_snapshots_are_named_once` | Both tests in the file parse every scanned `.py` file with `ast` again: share `_sources()` through a module-scoped cache (5.3 s saved). |

The four rows marked `research_memo` add up to about 100 s and need only the one-line `pytestmark`
used here; they were left alone as the brief asked.

## Follow-ups

- WIDER: opt `tests/test_audit_ledger.py` and `tests/test_audit_stats.py` into `research_memo`
  (about 100 s), and any other module whose tests render a page or run the daily job on the real
  checkout.
- WIDER: share the synthetic private-mode trails of `test_private_publish.py` and
  `test_leak_lp.py` (about 105 s of setup and one test) after profiling them.
- DEEPER: a memo of the research tally inside `ledger.py` itself (same key), which would also make
  the daily runner's nine readings one. Runner change: needs the dry run and a fresh review.
- DEEPER: the tally reads every branch (about 980 refs here) on every reading; the register
  (`research/register/tries.jsonl`) was built to keep tries from gone branches, so reading only
  branches not yet in the register could bound the cost. A design question for the lead, not a
  test change.
