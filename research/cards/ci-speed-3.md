# ci-speed-3: the offline suite after the open-audit hook (card, 2026-12-09)

Lane `ci-speed-3` (ENG, test-only speed; follow-up of `research/ci-speed-1.md` and
`research/ci-speed-2.md`). No strategy, no gate, no research statistic: the only numbers are test
timings and pass counts. Card written after the baseline timing and two profiles below, before any
change to a test.

## Baseline (written before any change)

Tree a4904462 (main 24681687 plus this lane's handoff line), offline as in ci-speed-1/-2
(`unshare -rn`, loopback up, `uv run --offline pytest -q -p no:cacheprovider --durations=40`), one
process, no `local.toml` (as on CI), other lanes running on the machine:
**3072 passed, 3 skipped, 7 xfailed in 244.6 s (wall 253 s)**.

Largest durations: `test_private_publish.py` `trails` setup 32.0 s; `test_audit_data.py::
test_a_revised_bar_is_reported` 21.5 s (the session's one reading of the research tally, the
`research_memo` of ci-speed-1/-2); `test_leak_lp.py` `record` setup 20.1 s;
`test_golden_simulate.py` two replays 11.8 s and 8.7 s; then nothing above 4.7 s.

The replay costs (`trails`, `record`, golden simulate: about 73 s) sit in `data.visible` inside
`gym.backtest`; open PR #552 (visible-speed-1) changes that in `src/` and is not overlapped here.

One reading of the research tally, profiled alone on this checkout (1,047 refs): 24.5 s, of which
git calls 1.7 s; `_table_rows` 12.7 s over 565 distinct `research/tries.md` texts (3.3 million
table lines); the per-row loop of `_visible_research` with `opaque_variant` about 8 s over 1.8
million rows. So the cost is re-parsing the same rows once per branch version, not reading the
branches.

The open-audit hook (`research/lib/p8audit.py`), timed alone without a `local.toml`: 0.19 us per
audited absolute path outside a watched root, 0.95 us per relative path; an `open` plus `close`
costs about 3.3 us. A whole-suite profile (one process) measures its share.

## What may change

- `tests/conftest.py`: the internals of the opt-in `research_memo` (and of the `backtest_memo` if
  the profile shows a cheap exact gain), and new opt-in fixtures of the same kind.
- Test modules' own fixtures (scope, shared builds) where the profile shows a repeated build of
  the same input.
- New tests of every memo against the real function.

## What must not change

- No assertion, skip, mark or narrowed input; passed counts equal (plus the new memo tests).
- The tally is computed by `ledger._visible_research` itself from every branch: the memo may only
  avoid work whose result is provably equal (same keys, same Sharpes, same key order).
  **Bounding by the register is out**: reading only branches missing from the register changes
  which rows are read (rows logged after the last regeneration, rows rewritten since, the order
  of first appearance), so it cannot be shown equal; and the profile puts the branch reads at 1.7
  of 24.5 s. Rule used instead: identical rows are parsed and applied once (a repeated identical
  row cannot change `_visible_research`'s result: same key and Sharpe, the key already placed).
- The hook's coverage: every audited `open` / `os.listdir` / `os.scandir` is still checked, a
  refused P8-origin open still fails its test (per-test check and session check unchanged). A
  cached path decision is allowed only if the whole-suite profile puts the hook above 2% of the
  suite, and only for a decision that cannot depend on anything but the path string, the watched
  roots and the reproduction flag (all three in the key); otherwise the hook is left as it is.
- Nothing under `src/`, no workflow, no `research/lib` change; pytest without `-n`.

## Pass rule

After: the same offline command, same machine, one process: equal passed counts (plus new tests),
wall time lower than the baseline, every memo covered by a test that compares it with the real
function on cases built to break it. Reported with the machine-load caveat of ci-speed-1/-2.
