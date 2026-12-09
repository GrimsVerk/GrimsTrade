# ci-speed-3: the offline suite under the open-audit hook (2026-12-09)

Test-speed work, follow-up of `research/ci-speed-1.md` and `research/ci-speed-2.md`. Card:
`research/cards/ci-speed-3.md` (baseline and rules, pushed before any change). No strategy
statistic, no gate, no try. Only test code changed: `tests/conftest.py` and `tests/test_stats.py`.
Nothing under `src/`, no `research/lib` change, no workflow change: the runner, the paper trail and
the open-audit hook are untouched, so the daily dry run does not apply.

## 1. Where the time goes now

Baseline (card): main 24681687 plus the handoff line, offline, one process, no `local.toml`:
3072 passed, 3 skipped, 7 xfailed in 244.6 s. Largest: the private-mode trails (32.0 s), the
session's one research-tally reading (21.5 s), leak-lp's record (20.1 s), the two golden replays
(20.5 s). The replays sit in `data.visible` inside `gym.backtest`, which open PR #552
(visible-speed-1) changes in `src/`; not overlapped here.

**The open-audit hook is not a cost.** A scratch pytest plugin wrapped the installed hook's
`check` with a timer for one whole session (after collection): 241,561 audited paths, 0.11 s in
total (about 0.02 s of it the timer itself), under 0.05% of the suite. The card allowed a cached
path decision only above 2%; the hook is left exactly as it is (coverage unchanged: every audited
`open` / `os.listdir` / `os.scandir` is still checked and a refusal still fails its test).

**The research tally is.** One reading of `ledger._visible_research` on this checkout (1,047
refs), profiled: git calls 1.7 s of 24.5 s (under the profiler). The rest is parsing: 565 distinct
versions of `research/tries.md` (3.3 million table lines) through `_table_rows`, and 1.8 million
rows through the per-row loop and `opaque_variant`. Almost every line and row is a repeat: each
branch carries its own copy of the same append-only table.

## 2. The change: `parse_once`

ci-speed-1's DEEPER item proposed bounding the every-branch read with the register. Not done, as
the card set out: reading only branches missing from the register changes which rows are read
(rows logged since the last regeneration, rows rewritten since, the order keys first appear), so
it cannot be shown equal, and the branch reads are the small part anyway. Instead
`tests/conftest.py` gets a context manager `parse_once`, under which `memo_research` (the
`research_memo` fixture) takes its one real reading. While it runs:

- `ledger._cells` and `ledger._is_separator` are memoized per line (pure functions of their
  argument; `_table_rows`, their only caller, never changes the cells it gets);
- `ledger.opaque_variant` is memoized per (variant, stage) (pure);
- `ledger._variant_rows` drops a row equal in every cell to an earlier one. `_visible_research`
  sets `out[key]` from a row only while it is None; a repeated identical row has the same key and
  Sharpe and its key is already placed, so it changes nothing. First occurrences keep their order,
  so the keys come out in the same order.

Every text and every git read is still `ledger`'s own code on the real checkout. The patches are
removed when the block ends; outside the memo nothing changes.

Checks: a new test, `tests/test_stats.py::test_the_test_memo_parses_the_research_tally_once_with_the_same_result`,
builds a scratch repo with texts made to break it (the same rows on several branches, a key first
logged without a Sharpe and elsewhere with one, one line read under two different headers, a row
split by a literal bar, a video link, a register with a split row, ideas.md) and asserts the tally
under `parse_once` equals the real one key for key, Sharpe for Sharpe and in order, that rows were
really dropped, and that `ledger`'s functions are back afterwards. On the real checkout, with the
ref state checked unchanged before and after: 6,204 keys, equal including order.

## 3. Timings

The machine ran the 22:30 burst's other lanes throughout (load 10 to 20 on 24 threads), and those
lanes pushed and fetched, which moves refs in this shared clone; `research_memo` then (correctly)
reads the tally again. Wall times below are therefore noisy; the CPU time of one reading is the
clean measure.

One tally reading, alone, CPU seconds (process plus git children), three alternating rounds:

| | Round 1 | Round 2 | Round 3 |
|---|---:|---:|---:|
| real `_visible_research` | 10.76 | 11.00 | 10.56 |
| under `parse_once` | 4.81 | 5.54 | 5.54 |

About -51% per reading (about -5.5 s).

Whole suite, offline, one process, `--durations=40`:

| Tree | Result | Pytest time | Tally readings (duration of the test that paid) |
|---|---|---:|---|
| a4904462 (main 24681687 + handoff; card baseline) | 3072 passed, 3 skipped, 7 xfailed | 244.6 s | one: 21.5 s |
| 996aeeed (this change, before the merge; load 14-17) | 3073 passed (+1 new test) | 319.7 s | two (refs moved mid-run): 24.0 s, 17.3 s |
| e5ebb488 (main, back-to-back pair, run first; load up to 20) | 3090 passed, 3 skipped, 7 xfailed | 424.3 s | three (refs moved): 67.1 s, 25.9 s, 23.1 s |
| f6b5b1ed (this change merged with main e5ebb488, run second) | 3091 passed (+1 new test), 3 skipped, 7 xfailed | 293.9 s | one: 8.6 s |

Passed counts are equal up to the one new test in every pair. The suite-level gain on CI, where
refs do not move during a run, should be about one reading's saving, roughly 5 s of CPU per
session; the larger local gains above come mostly from re-reads during a busy night, each of which
is now about half as expensive. Neither is a measured CI run.

## 4. What is left

| s (baseline) | Test | Note |
|---:|---|---|
| 32.0 | `test_private_publish.py` `trails` | Switch-day replays and 42 daily runs: #552's `src` change. |
| 20.1 | `test_leak_lp.py` `record` | The one full switch-day replay: #552. |
| 11.8, 8.7 | `test_golden_simulate.py`, two replays | The check is the replay: #552. |
| about 5 | the one tally reading | Now mostly `_table_rows` walking 3.3 million lines once (2.8 s), git (1.7 s). |
| 4.7, 4.4, 4.2 | evo-2 calibration, forward kurtosis loop, cache-picks scan | Inherent to each check (91 plans; a bisection; one parse of every source file). |

## Follow-ups

- DEEPER (src, needs review and a dry run): the same `parse_once` rules inside `ledger` itself
  (per-line cells, duplicate rows dropped) would halve each of the daily runner's nine tally
  readings; better still, one memo per run (ci-speed-1's DEEPER item).
- DEEPER: `_table_rows` still walks every line of every branch version (3.3 million lines); a
  per-blob cache of parsed rows would need a store that persists between sessions (CI keeps
  none); not worth it at about 3 s.
- Local runs during a burst re-read the tally whenever another lane moves a ref; that is correct
  (the memo must see new refs) and now about half as costly.
