"""Deflated Sharpe and the count of strategies tried (the record's plus the research lane's)."""

import dataclasses
import json
import math
import subprocess
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from grimstrade import ledger, report, stats
from grimstrade.gym import Result
from grimstrade.stats import Moments


def test_matches_the_papers_worked_example() -> None:
    # Bailey & López de Prado 2014, section 4: annualised SR 2.5 over 5 years of daily returns,
    # skew -3, kurtosis 10, 100 trials whose annualised Sharpes have variance 0.5.
    var = 0.5 / 250
    assert stats.expected_max_sharpe(100, var) == pytest.approx(0.1132, abs=1e-4)
    m = Moments(1250, 2.5 / math.sqrt(250), -3, 10)
    assert stats.deflated_sharpe(m, 100, var) == pytest.approx(0.9004, abs=1e-4)


def test_more_tries_raise_the_bar() -> None:
    m = Moments(500, 0.08, 0.0, 3.0)
    one, ten, thousand = (stats.deflated_sharpe(m, n, 1 / 500) for n in (1, 10, 1000))
    assert one > ten > thousand
    assert stats.expected_max_sharpe(1, 1 / 500) == 0.0
    assert one == pytest.approx(stats.probabilistic_sharpe(m, 0.0))


def test_fat_left_tails_lower_confidence() -> None:
    normal = Moments(500, 0.08, 0.0, 3.0)
    crashy = Moments(500, 0.08, -2.0, 12.0)
    assert stats.probabilistic_sharpe(crashy, 0.0) < stats.probabilistic_sharpe(normal, 0.0)


def test_moments_of_a_symmetric_series() -> None:
    m = stats.moments([0.01, -0.01, 0.02, -0.02] * 10)
    assert m is not None
    assert m.sharpe == pytest.approx(0.0) and m.skew == pytest.approx(0.0)
    assert stats.moments([0.01] * 5) is None


def equity_result(daily: list[float]) -> Result:
    eq, e = [], 10_000.0
    d0 = date(2026, 1, 1)
    for i, r in enumerate([0.0, *daily]):
        e *= 1 + r
        eq.append((d0 + timedelta(days=i), e))
    return Result(cash=0, positions={}, equity=eq)


def test_deflate_needs_thirty_days_and_penalises_tries() -> None:
    good = report.score("good", equity_result([0.004, -0.002] * 100))
    short = report.score("short", equity_result([0.004, -0.002] * 10))
    few, many = (report.deflate([good, short], report.Trials(n)) for n in (2, 200))
    assert few[1].dsr is None
    assert few[0].dsr is not None and many[0].dsr is not None
    assert few[0].dsr > many[0].dsr


# --- counting the research lane's tries ---


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


TRIES_V1 = """# Tries

| date | idea | variant | period |
|---|---|---|---|
| 2026-11-12 | kelly | half kelly | train |
| 2026-11-12 | kelly | half kelly | held-out |
| 2026-11-12 | hmm | 2 states | train |
"""


def test_research_tries_counts_distinct_variants_across_branches(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    assert ledger.research_tries(tmp_path) == 0
    (tmp_path / "research").mkdir()
    (tmp_path / "research" / "tries.md").write_text(TRIES_V1)
    # The held-out check of a variant is not a new try.
    assert ledger.research_tries(tmp_path) == 2
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "v1")
    git(tmp_path, "checkout", "-qb", "research-1")
    tries_v2 = TRIES_V1 + "| 2026-11-13 | tda | h1 | train |\n"
    (tmp_path / "research" / "tries.md").write_text(tries_v2)
    git(tmp_path, "commit", "-qam", "v2")
    git(tmp_path, "checkout", "-q", "main")
    # main's working tree has 2; the research-1 branch adds a third.
    assert ledger.research_tries(tmp_path) == 3


def test_research_ideas_count_when_tries_are_not_logged(tmp_path: Path) -> None:
    (tmp_path / "research").mkdir()
    (tmp_path / "research" / "ideas.md").write_text(
        "| idea | status |\n|---|---|\n| kelly | dead: costs |\n| hmm | testing |\n| tda | new |\n"
    )
    assert ledger.research_tries(tmp_path) == 2
    ledger.register_try(tmp_path, "x", "", datetime(2026, 11, 12, tzinfo=UTC))
    assert ledger.total_tries(tmp_path, tmp_path) == 3


TRIES_REAL = """# Tries

- `period`: `train` or `heldout`.
- `kind`: `variant`, `baseline`, `robustness`.

| UTC time | Idea | Variant | Kind | Period | From | To | Sharpe | Return | Max DD | Turnover/yr |
|---|---|---|---|---|---|---|---:|---:|---:|---:|
| 11-12T01:00 | kelly | full | variant | train | 2020 | 2023 | 0.9 | 1 | 1 | 1 |

| 11-12T01:05 | kelly | half | variant | train | 2020 | 2023 | 0.5 | 1 | 1 | 1 |
| 11-12T01:06 | kelly | half | variant | heldout | 2024 | 2025 | -2.0 | 1 | 1 | 1 |
| 11-12T01:07 | kelly | buy-hold | baseline | train | 2020 | 2023 | 3.0 | 1 | 1 | 1 |
"""

IDEAS_REAL = """# Ideas

Status: `new`, `testing`, `live`, `dead`.

| Idea | Field | Status | Card | Note |
|---|---|---|---|---|
| kelly | sizing | dead | k.md | costs |
| hmm | regimes | rejected: costs | h.md | |
| tda | topology | killed | t.md | |
| lstm | ml | new | | |
"""


def _research(tmp_path: Path, tries: str = TRIES_REAL, ideas: str = IDEAS_REAL) -> None:
    (tmp_path / "research").mkdir(exist_ok=True)
    (tmp_path / "research" / "tries.md").write_text(tries)
    (tmp_path / "research" / "ideas.md").write_text(ideas)


def test_research_tries_on_the_real_file_layout(tmp_path: Path) -> None:
    _research(tmp_path)
    # Variants (kelly full, half, buy-hold; a blank line inside the table loses none, bullets are
    # not tries) plus tested ideas without a logged variant (hmm, tda; any status but `new`).
    assert ledger.research_tries(tmp_path) == 3 + 2


def test_research_tries_reads_main_too(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    _research(tmp_path)
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "research merged")
    git(tmp_path, "checkout", "-qb", "m1")
    git(tmp_path, "rm", "-rq", "research")
    git(tmp_path, "commit", "-qm", "a branch without research/")
    assert ledger.research_tries(tmp_path) == 5


def test_recorded_research_tries_survive_a_deleted_branch(tmp_path: Path) -> None:
    repo, root = tmp_path / "repo", tmp_path / "trail"
    repo.mkdir()
    _research(repo)
    assert ledger.total_tries(root, repo) == 5
    assert not (root / ledger.RESEARCH_FLOOR).exists()  # counting is read-only
    now = datetime(2026, 11, 12, 22, 30, tzinfo=UTC)
    assert ledger.record_research(root, repo, now) == 6  # kelly is in both files: counted once
    assert ledger.record_research(root, repo, now) == 0
    # The branch is deleted; another logs different tries. Both sets count.
    other = TRIES_REAL.replace("kelly", "carry")
    _research(repo, tries=other, ideas="")
    assert ledger.research_tries(repo) == 3
    assert ledger.research_tries(repo, root) == 5 + 3
    assert sorted(ledger.research_sharpes(repo, root)) == [0.5, 0.5, 0.9, 0.9]
    ledger.record_research(root, repo, now)
    assert ledger.check_append_only(root / ledger.RESEARCH_FLOOR) == 0


def _branch_with_tries(
    repo: Path, branch: str, tries: str, path: str = "research/tries.md"
) -> None:
    """Commit `tries` at `path` on a new branch `branch` off main, then go back to main."""
    git(repo, "checkout", "-q", "main")
    git(repo, "checkout", "-qb", branch)
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(tries)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", f"tries on {branch}")
    git(repo, "checkout", "-q", "main")


def _table(*rows: str) -> str:
    head = "| UTC time | Idea | Variant | Kind | Period | From | To | Sharpe |\n"
    head += "|---|---|---|---|---|---|---|---:|\n"
    return head + "".join(
        f"| 2026-11-14 01:00 | {r} | variant | train | 2020 | 2023 | 0.7 |\n" for r in rows
    )


def test_the_test_memo_of_the_research_tally_reads_every_change(tmp_path: Path) -> None:
    """ci-speed-1: `research_memo` (tests/conftest.py) hands the daily-run tests one reading of
    the research tally per repo state. It must read afresh whenever any input changes: a
    working-tree file, a new branch, a branch moved to another commit, a deleted file."""
    from conftest import memo_research

    calls: list[Path] = []

    def real(repo: Path) -> dict[ledger.Key, float | None]:
        calls.append(repo)
        return ledger._visible_research(repo)

    visible = memo_research(real)
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "start")
    assert visible(tmp_path) == {} and visible(tmp_path) == {} and len(calls) == 1
    _branch_with_tries(tmp_path, "lane-1", _table("lane"))  # a new branch
    assert set(visible(tmp_path)) == {("lane", "variant")} and len(calls) == 2
    git(tmp_path, "checkout", "-q", "lane-1")  # the same branch moved to a new commit
    (tmp_path / "research" / "tries.md").write_text(_table("moved"))
    git(tmp_path, "commit", "-qam", "moved")
    git(tmp_path, "checkout", "-q", "main")
    got = visible(tmp_path)
    assert set(got) == {("moved", "variant")} and len(calls) == 3
    got.clear()  # each caller gets its own copy
    assert visible(tmp_path) and len(calls) == 3
    (tmp_path / "research").mkdir()
    (tmp_path / "research" / "tries.md").write_text(_table("tree"))  # a working-tree file
    assert ("tree", "variant") in visible(tmp_path) and len(calls) == 4
    (tmp_path / "research" / "tries.md").write_text(_table("tree2"))  # changed in place
    assert ("tree2", "variant") in visible(tmp_path) and len(calls) == 5
    (tmp_path / "research" / "tries.md").unlink()  # deleted: back to an earlier state
    assert set(visible(tmp_path)) == {("moved", "variant")} and len(calls) == 5
    assert visible(tmp_path) == real(tmp_path)


def test_the_test_memo_parses_the_research_tally_once_with_the_same_result(tmp_path: Path) -> None:
    """ci-speed-3: `parse_once` (tests/conftest.py, used by `research_memo`) parses each distinct
    line and applies each distinct row once. Its tally must equal the real one key for key, Sharpe
    for Sharpe and in the same order, on texts built to break it: repeated rows on several
    branches, a key logged first without a Sharpe and later with one, the same line under two
    different headers, a row split by a literal bar, a video link, the register and ideas.md.
    Afterwards `ledger`'s own functions are back."""
    from conftest import parse_once

    head = "| UTC time | Idea | Variant | Kind | Period | From | To | Sharpe | Return | DD | T |\n"
    head += "|---|---|---|---|---|---|---|---:|---:|---:|---:|\n"

    def row(idea: str, variant: str, sharpe: str, kind: str = "variant") -> str:
        return f"| 2026-11-14 01:00 | {idea} | {variant} | {kind} | train | 2020 | 2023 | {sharpe} | 1% | 2% | 3 |\n"  # noqa: E501

    other_head = "| Idea | Sharpe | Variant |\n|---|---|---|\n"  # same line, other cells
    shared = row("a", "v1", "n/a") + row("b", "v2", "0.4") + row("a", "v1", "n/a")
    video = row("c", "see https://youtu.be/xyz", "0.2")
    split = "| 2026-11-14 01:00 | d | x | y | variant | train | 2020 | 2023 | 0.3 | 1% | 2% | 3 |\n"
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "start")
    _branch_with_tries(tmp_path, "lane-1", head + shared + video)
    _branch_with_tries(tmp_path, "lane-2", head + shared + row("a", "v1", "0.9") + split)
    _branch_with_tries(
        tmp_path, "lane-3", other_head + "| a | 0.5 | v1 |\n" + row("q", "v", "0.8") + head + shared
    )
    _branch_with_tries(tmp_path, "lane-7", head + row("q", "v", "0.8"))
    _branch_with_tries(tmp_path, "lane-4", head + row("b", "v2", "0.4", "baseline") + shared)
    register = [
        {"idea": "a", "variant": "v1", "sharpe": 0.6, "line": row("a", "v1", "0.6")},
        {"idea": "e", "variant": "w", "sharpe": None, "line": row("e", "w", "")},
        {"idea": "e", "variant": "w", "sharpe": 0.1, "line": row("e", "w", "0.1")},
        {"idea": "d", "variant": "x", "sharpe": 0.3, "line": split},
    ]
    _branch_with_tries(
        tmp_path, "lane-5", "".join(json.dumps(r) + "\n" for r in register),
        "research/register/tries.jsonl",
    )  # fmt: skip
    ideas = "| Idea | Status |\n|---|---|\n| a | tested |\n| f | new |\n| g | dead |\n"
    _branch_with_tries(tmp_path, "lane-6", ideas, "research/ideas.md")
    (tmp_path / "research").mkdir()
    (tmp_path / "research" / "tries.md").write_text(head + row("z", "tree", "0.1") + shared)

    real = ledger._visible_research(tmp_path)
    all_rows = ledger._variant_rows(tmp_path)
    functions = (ledger._cells, ledger._is_separator, ledger.opaque_variant, ledger._variant_rows)
    with parse_once():
        fast = ledger._visible_research(tmp_path)
        assert len(ledger._variant_rows(tmp_path)) < len(all_rows)  # repeats were dropped
    assert list(fast.items()) == list(real.items())
    assert (ledger._cells, ledger._is_separator, ledger.opaque_variant, ledger._variant_rows) == (
        functions
    )
    # The cases are really there: a key logged without a Sharpe and elsewhere with one, one line
    # read under two headers, the split row keyed by its whole line, a video id, ideas.
    assert real[("a", "v1")] is not None and real[("b", "v2")] == 0.4 and ("z", "tree") in real
    assert real[("q", "v")] == 0.8  # and under the 3-cell header, a row keyed by its whole line:
    assert real[("2026-11-14 01:00", row("q", "v", "0.8").strip().lower())] is None
    assert ("d", split.strip().lower()) in real
    assert any(k[1] and k[1].startswith(ledger.OPAQUE_PREFIX) for k in real)
    assert ("g", None) in real and ("f", None) not in real and real[("e", "w")] == 0.1


def test_the_test_memo_of_the_backtest_reuses_only_decisions_that_cannot_differ() -> None:
    """ci-speed-2: `backtest_memo` (tests/conftest.py) reuses earlier decisions of a strategy only
    for days whose visible bars are the same bar for bar; every answer equals a fresh
    `gym.backtest`, and only the days it could not reuse are replayed."""
    from conftest import memo_backtest

    from grimstrade import gym
    from grimstrade.data import Bar, History, Universe

    calls: list[tuple[date, date]] = []

    def real(
        strategy: gym.Strategy,
        history: History,
        start: date,
        end: date,
        universe: Universe | None = None,
    ) -> list[gym.Decision]:
        calls.append((start, end))
        return gym.backtest(strategy, history, start, end, universe)

    def decide(h: History) -> tuple[dict[str, float], str]:
        return {s: sum(b.close for b in bars) for s, bars in h.items()}, "sums"

    def other(h: History) -> tuple[dict[str, float], str]:
        return {s: float(len(bars)) for s, bars in h.items()}, "counts"

    d0 = date(2026, 1, 1)

    def bars(days: int, etf_days: bool, bump: tuple[int, float] = (-1, 0.0)) -> list[Bar]:
        out = []
        for i in range(days):
            d = d0 + timedelta(days=i)
            if etf_days and d.weekday() >= 5:
                continue
            c = 100.0 + i + (bump[1] if i == bump[0] else 0.0)
            out.append(Bar(d, c, c, c, c, 1.0))
        return out

    def hist(days: int, bump: tuple[int, float] = (-1, 0.0)) -> dict[str, list[Bar]]:
        return {"BTC": bars(days, False, bump), "SPY": bars(days, True)}

    memo = memo_backtest(real)
    first, last = d0 + timedelta(days=5), d0 + timedelta(days=40)
    h40, h70 = hist(41), hist(71)
    end70 = d0 + timedelta(days=70)

    def same(
        strategy: gym.Strategy,
        history: History,
        start: date,
        end: date,
        want_calls: list[tuple[date, date]],
    ) -> list[gym.Decision]:
        calls.clear()
        got = memo(strategy, history, start, end)
        assert calls == want_calls
        assert got == gym.backtest(strategy, history, start, end)
        return got

    same(decide, h40, first, last, [(first, last)])
    got = same(decide, h40, first, last, [])  # the same question: nothing replayed
    got[0].weights.clear()  # each caller gets its own copy
    same(decide, h40, first, last, [])
    # A longer record with the same early bars: only the new days are replayed.
    same(decide, h70, first, end70, [(last + timedelta(days=1), end70)])
    same(decide, h70, first, d0 + timedelta(days=20), [])  # a shorter question: all reused
    # One early bar moved: the bars seen differ, so everything is replayed.
    same(decide, hist(71, (10, 0.5)), first, end70, [(first, end70)])
    # A missing bar: the days decided before it closed are reused (the shorter question above
    # ended on day 20, when the bar of day 20 had not closed), the rest replayed.
    gap = hist(71)
    del gap["BTC"][20]
    same(decide, gap, first, end70, [(d0 + timedelta(days=21), end70)])
    gap = hist(71)
    del gap["BTC"][10]
    same(decide, gap, first, end70, [(first, end70)])
    same(other, h70, first, end70, [(first, end70)])  # another strategy
    later = first + timedelta(days=1)
    same(decide, h70, later, end70, [(later, end70)])  # another start
    same(decide, {"BTC": h70["BTC"]}, first, end70, [(first, end70)])  # another symbol set
    assert same(decide, h70, last, first, [(last, first)]) == []  # an empty range: as `real`
    # Review of #548: a bar equal in close but not in another field is a different bar.
    other_volume = hist(71)
    other_volume["BTC"][10] = dataclasses.replace(other_volume["BTC"][10], volume=2.0)
    same(decide, other_volume, first, end70, [(first, end70)])
    # An empty range asks no asset class, as `gym.backtest` (a symbol outside the universe).
    calls.clear()
    assert memo(decide, {"NOT_LISTED": []}, last, first) == []


def test_research_tries_read_every_branch_whatever_its_name(tmp_path: Path) -> None:
    """dsr-1 (2026-11-18): the count read only `main` and `research-*` branches, so lanes named
    `carry-2`, `eu-4`, ... after 2026-11-13 were never counted (307 tries seen, 2,811 logged)."""
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "start")
    _branch_with_tries(tmp_path, "carry-2", _table("carry | band", "carry | flat"))
    # A lane pushed by another machine: only its remote-tracking branch is here.
    _branch_with_tries(tmp_path, "eu-4", _table("eu | top3"))
    git(tmp_path, "update-ref", "refs/remotes/origin/eu-4", "eu-4")
    git(tmp_path, "branch", "-qD", "eu-4")
    git(tmp_path, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/eu-4")
    assert not (tmp_path / "research").exists()  # main's working tree has no research/
    assert ledger.research_tries(tmp_path) == 3
    assert sorted(ledger.research_sharpes(tmp_path)) == [0.7, 0.7, 0.7]


def test_a_branch_with_a_non_utf8_tries_file_does_not_stop_the_count(tmp_path: Path) -> None:
    """Every branch is read, so one stray byte on any of them must not stop the daily run."""
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "start")
    _branch_with_tries(tmp_path, "carry-2", _table("carry | band"))
    git(tmp_path, "checkout", "-q", "-b", "stray", "main")
    (tmp_path / "research").mkdir(exist_ok=True)
    (tmp_path / "research" / "tries.md").write_bytes(b"\xff\xfe not utf-8\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "stray")
    git(tmp_path, "checkout", "-q", "main")
    assert ledger.research_tries(tmp_path) == 1


def test_the_record_branch_is_not_a_research_branch(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "start")
    _branch_with_tries(tmp_path, "paper-trail", _table("planted | x"))
    git(tmp_path, "update-ref", "refs/remotes/origin/paper-trail", "paper-trail")
    assert ledger.research_refs(tmp_path) == ["refs/heads/main"]
    assert ledger.research_tries(tmp_path) == 0


def test_the_committed_register_counts_its_tries(tmp_path: Path) -> None:
    """`research/register/tries.jsonl` (written by `grimstrade.register`) keeps tries whose
    branch is gone; the count reads it like a tries table, on every branch."""
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "start")

    def line(variant: str, kind: str, sharpe: str) -> str:
        return (
            f'{{"idea": "gone", "variant": "{variant}", "kind": "{kind}", "period": "train", '
            f'"sharpe": {sharpe}}}'
        )

    register = "\n".join(
        [
            line("a", "variant", "0.4"),
            line("a", "variant", "0.4"),
            line("b", "robustness", "9"),
            line("c", "variant", "null"),
            "not json",
            "[1, 2]",
        ]
    )
    _branch_with_tries(tmp_path, "register-1", register + "\n", ledger.RESEARCH_REGISTER)
    assert ledger.research_tries(tmp_path) == 3  # a, b, c: the same (idea, variant) once
    assert ledger.research_sharpes(tmp_path) == [0.4]  # train variants only, as for tables


def test_misshapen_tries_rows_are_keyed_on_their_whole_line(tmp_path: Path) -> None:
    """eng-ci-3 (2026-12-07): fourteen panel-tdrop-1 rows had a literal `|` in their Variant
    cell (`|t_true|`) and were equal up to it, so the count read them as ONE (idea, variant).
    A row with more cells than its table's header is keyed on its whole line; well-formed rows,
    and rows with fewer cells (no bar can cause those), keep their (idea, variant) keys (the
    held-out repeat of kelly half is still no new try)."""
    bad = "| 11-12T02:00 | drops | halving: s*t <= |t_true|/2, W{} | variant | train | 2020 | 2023 "
    bad += "|  | 1 | 1 | 1 |\n"
    short = "| 11-12T03:00 | short | one | variant | train |\n"  # five cells, fewer than eleven
    tries = TRIES_REAL + bad.format(53) + bad.format(56) + bad.format(56) + short
    _research(tmp_path, tries=tries, ideas="")
    # kelly full, half, buy-hold, the two distinct misshapen rows (the repeat counts once), and
    # the short row under its own (idea, variant).
    assert ("short", "one") in ledger._visible_research(tmp_path)
    assert ledger.research_tries(tmp_path) == 3 + 2 + 1
    # The register keeps each row's whole line; its misshapen rows are keyed the same way, so a
    # row in both the table and the register is one try, not two.
    register = "\n".join(
        json.dumps({"idea": "drops", "variant": "halving: s*t <=", "line": bad.format(n).strip()})
        for n in (53, 56, 57)
    )
    (tmp_path / ledger.RESEARCH_REGISTER).parent.mkdir(parents=True)
    (tmp_path / ledger.RESEARCH_REGISTER).write_text(register + "\n")
    assert ledger.research_tries(tmp_path) == 3 + 3 + 1


def test_research_sharpes_are_train_variants_only(tmp_path: Path) -> None:
    _research(tmp_path)
    assert sorted(ledger.research_sharpes(tmp_path)) == [0.5, 0.9]


def test_non_finite_research_sharpes_are_ignored(tmp_path: Path) -> None:
    tries = TRIES_REAL.replace("| 0.9 |", "| inf |").replace("| 0.5 |", "| nan |")
    _research(tmp_path, tries=tries)
    assert ledger.research_sharpes(tmp_path) == []
    assert ledger.research_tries(tmp_path) == 5


def test_research_sharpes_widen_the_luck_benchmark() -> None:
    good = report.score("good", equity_result([0.004, -0.002] * 100))
    alone = report.deflate([good], report.Trials(50))[0].dsr
    spread = report.deflate([good], report.Trials(50, (-3.0, 0.0, 3.0)))[0].dsr
    assert alone is not None and spread is not None and spread < alone
