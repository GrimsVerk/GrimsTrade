"""eng-divwire-1: the distribution check's lines in the daily run (never a stop), and the dividend
correction path (`corrections/dividends.csv` on main -> `data/dividends.csv` on the record, once,
with a dated line in `ledger/corrections.jsonl`). Fixture records only; no network."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from test_run_daily import fake_market

from grimstrade import corrections, data, divcheck, ledger, run_daily
from grimstrade.data import Dividend

NOW = datetime(2026, 12, 8, 0, 0, tzinfo=UTC)
HEADER = "symbol,ex_date,amount,pay_date,source,accessed,reason\n"
URL = "https://issuer.example/tlt"


def weekdays(start: date, end: date) -> list[date]:
    out, d = [], start
    while d <= end:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


SESSIONS = weekdays(date(2023, 1, 2), date(2025, 6, 30))


def first_sessions() -> list[Dividend]:
    """A monthly payer on the first session of each month but January."""
    firsts: dict[tuple[int, int], date] = {}
    for d in SESSIONS:
        firsts.setdefault((d.year, d.month), d)
    return [Dividend(d, 0.3) for (y, m), d in sorted(firsts.items()) if m != 1]


def write_record(
    root: Path, divs: dict[str, list[Dividend]], sessions: list[date] = SESSIONS
) -> None:
    bars = root / "data" / "bars"
    bars.mkdir(parents=True, exist_ok=True)
    rows = "".join(f"{d},90,91,89,90,1000\n" for d in sessions)
    for sym in divs:
        (bars / f"{sym}.csv").write_text("date,open,high,low,close,volume\n" + rows)
    lines = [f"{s},{d.ex_date},{d.amount}" for s, ds in divs.items() for d in ds]
    (root / "data" / "dividends.csv").write_text(
        "symbol,ex_date,amount\n" + "\n".join(lines) + "\n"
    )


def write_corrections(repo: Path, *rows: str) -> None:
    (repo / "corrections").mkdir(parents=True, exist_ok=True)
    (repo / corrections.DIVIDENDS).write_text(HEADER + "".join(r + "\n" for r in rows))


# --- 1. the check's lines ---


def test_lines_ok_missing_young_and_unreadable(tmp_path: Path) -> None:
    ok = tmp_path / "ok"
    write_record(ok, {"TLT": first_sessions()})
    lines = divcheck.run_lines(ok)
    assert lines[-1].startswith("distribution check: exit 0; 0 warning(s), 0 note(s); 1 ticker")
    assert len(lines) == 1

    gap = tmp_path / "gap"
    write_record(gap, {"TLT": [d for d in first_sessions() if d.ex_date != date(2025, 3, 3)]})
    lines = divcheck.run_lines(gap)
    assert lines[0].startswith(f"{divcheck.WARNING} TLT 2025-03 MISSING: expected on session 1")
    assert lines[-1].startswith("distribution check: exit 1; 1 warning(s), 0 note(s)")

    # A young ETF (fewer than 4 stored distributions): exit 3, shown as a NOTE, not a warning.
    young = tmp_path / "young"
    write_record(young, {"TLT": first_sessions(), "QQQ": first_sessions()[-3:]})
    lines = divcheck.run_lines(young)
    assert [ln for ln in lines if ln.startswith(divcheck.WARNING)] == []
    assert f"{divcheck.NOTE} QQQ stores 3 distribution(s), fewer than 4" in lines[0]
    assert lines[-1].startswith("distribution check: exit 3; 0 warning(s), 1 note(s)")

    # A paying ETF with enough history that cannot be checked is a warning (exit 3 too).
    odd = tmp_path / "odd"
    scattered = [Dividend(d, 0.3) for d in SESSIONS[::37]]
    write_record(odd, {"TLT": first_sessions(), "QQQ": scattered})
    lines = divcheck.run_lines(odd)
    assert any(ln.startswith(f"{divcheck.WARNING} QQQ not checked: irregular") for ln in lines)
    assert lines[-1].startswith("distribution check: exit 3; 1 warning(s)")

    bad = tmp_path / "bad"
    write_record(bad, {"TLT": first_sessions()})
    (bad / data.DIVIDENDS).write_text("symbol,ex_date,amount\nTLT,2025-06-02\n")
    lines = divcheck.run_lines(bad)
    assert lines[0].startswith(f"{divcheck.WARNING} could not read the record")
    assert lines[-1] == "distribution check: exit 2 (could not read the record)"


def _one_run(root: Path, repo: Path) -> list[str]:
    return run_daily.run(root, datetime(2026, 11, 2, 22, 30, tzinfo=UTC), fake_market, repo)


@pytest.mark.parametrize("outcome", ["missing", "raises", "ok"])
def test_the_run_goes_on_and_its_exit_code_is_unchanged_whatever_the_check_finds(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    outcome: str,
) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    if outcome == "missing":
        found = divcheck.Finding((2026, 10), "missing", "expected on session 1; 50% off")
        report = divcheck.TickerReport("TLT", True, "monthly", [found])
        monkeypatch.setattr(divcheck, "check_root", lambda root, grace=3: [report])
    elif outcome == "raises":

        def boom(root: Path, grace: int = 3) -> list[divcheck.TickerReport]:
            raise RuntimeError("check broke")

        monkeypatch.setattr(divcheck, "check_root", boom)
    assert _one_run(tmp_path, tmp_path) == []  # no problem line: the run would exit 0
    out = capsys.readouterr().out
    assert {r["strategy"] for r in ledger.decisions(tmp_path)}  # it went on to decide
    assert (tmp_path / "reports" / "scoreboard.md").exists()
    if outcome == "missing":
        assert f"{divcheck.WARNING} TLT 2026-10 MISSING: expected on session 1; 50% off" in out
        assert "::warning title=Distribution check::TLT 2026-10 MISSING: expected on " in out
        assert "50%25 off" in out  # escaped for the annotation
        assert "distribution check: exit 1; 1 warning(s)" in out
    elif outcome == "raises":
        assert "could not read the record (RuntimeError('check broke'))" in out
        assert "::warning title=Distribution check::could not read the record" in out
    else:
        assert "distribution check: exit 0; 0 warning(s), 0 note(s)" in out
        assert "::warning" not in out


def test_run_lines_raising_does_not_stop_the_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def boom(root: Path, grace: int = 3) -> list[str]:
        raise RuntimeError("worse")

    monkeypatch.setattr(divcheck, "run_lines", boom)
    assert _one_run(tmp_path, tmp_path) == []
    assert "the check raised RuntimeError('worse')" in capsys.readouterr().out


# --- 2. the correction path ---


def test_a_correction_is_stored_once_with_a_dated_note(tmp_path: Path) -> None:
    root, repo = tmp_path / "trail", tmp_path / "repo"
    divs = [d for d in first_sessions() if d.ex_date != date(2025, 3, 3)]
    write_record(root, {"TLT": divs})
    write_corrections(repo, f'TLT,2025-03-03,0.325283,2025-03-06,{URL},2025-03-10,"why, here"')
    lines: list[str] = []
    assert corrections.apply_dividends(root, repo, NOW, lines.append) == []
    stored = data.load_dividends(root)["TLT"]
    assert Dividend(date(2025, 3, 3), 0.325283) in stored and len(stored) == len(divs) + 1
    assert (root / data.DIVIDENDS).read_text().endswith("TLT,2025-03-03,0.325283\n")
    (note,) = ledger.corrections(root)
    assert note == {
        "time": "2026-12-08T00:00:00Z", "kind": "dividend", "symbol": "TLT",
        "ex_date": "2025-03-03", "amount": 0.325283, "pay_date": "2025-03-06", "source": URL,
        "accessed": "2025-03-10", "reason": "why, here", "file": "corrections/dividends.csv",
        "outcome": "stored",
    }  # fmt: skip
    assert lines == ["TLT: correction 2025-03-03 amount 0.325283: stored"]
    assert [ln for ln in divcheck.run_lines(root) if "MISSING" in ln] == []
    # Applied once: the next run writes nothing.
    before = ((root / data.DIVIDENDS).read_text(), (root / ledger.CORRECTIONS).read_text())
    assert corrections.apply_dividends(root, repo, NOW + timedelta(days=1), lines.append) == []
    after = ((root / data.DIVIDENDS).read_text(), (root / ledger.CORRECTIONS).read_text())
    assert after == before and len(lines) == 1


def test_a_stored_row_is_never_rewritten(tmp_path: Path) -> None:
    root, repo = tmp_path / "trail", tmp_path / "repo"
    write_record(root, {"TLT": first_sessions()})  # 2025-03-03 stored at 0.3
    write_corrections(repo, f"TLT,2025-03-03,0.325283,2025-03-06,{URL},2025-03-10,")
    before = (root / data.DIVIDENDS).read_text()
    assert corrections.apply_dividends(root, repo, NOW, lambda s: None) == []
    assert (root / data.DIVIDENDS).read_text() == before
    (note,) = ledger.corrections(root)
    assert note["outcome"] == "not stored: a row for that day exists (amount 0.3)"


def test_a_correction_waits_for_its_bar_and_refused_ones_are_problems(tmp_path: Path) -> None:
    root, repo = tmp_path / "trail", tmp_path / "repo"
    write_record(root, {"TLT": first_sessions()})
    write_corrections(
        repo,
        f"TLT,2025-07-01,0.3,2025-07-07,{URL},2025-07-02,after the newest bar",
        f"TLT,2025-03-08,0.3,2025-03-12,{URL},2025-03-10,a Saturday",
        f"TLT,2025-04-15,50,2025-04-18,{URL},2025-04-16,far too large",
    )
    problems = corrections.apply_dividends(root, repo, NOW, lambda s: None)
    assert len(problems) == 2
    assert problems[0].startswith("correction TLT 2025-03-08: TLT 2025-03-08: a dividend on a day")
    assert "over 10% of the previous close" in problems[1]
    notes = ledger.corrections(root)
    assert [n["ex_date"] for n in notes] == ["2025-03-08", "2025-04-15"]  # 07-01 waits
    assert all(n["outcome"].startswith("not stored: ") for n in notes)
    assert len(data.load_dividends(root)["TLT"]) == len(first_sessions())
    # Once its bar is stored, the waiting one goes in.
    july = weekdays(date(2025, 7, 1), date(2025, 7, 3))
    with (root / "data" / "bars" / "TLT.csv").open("a") as f:
        f.write("".join(f"{d},90,91,89,90,1000\n" for d in july))
    assert corrections.apply_dividends(root, repo, NOW, lambda s: None) == []
    assert ledger.corrections(root)[-1]["outcome"] == "stored"


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("symbol,ex_date,amount\nTLT,2025-03-03,0.3\n", "the header is"),
        (HEADER + "TLT,2025-03-03,0.3\n", "not 7 fields"),
        (HEADER + f"BTC,2025-03-03,0.3,2025-03-06,{URL},2025-03-10,\n", "not an ETF"),
        (HEADER + f"TLT,03/03/2025,0.3,2025-03-06,{URL},2025-03-10,\n", "Invalid isoformat"),
        (HEADER + f"TLT,2025-03-03,-1,2025-03-06,{URL},2025-03-10,\n", "not a positive"),
        (HEADER + "TLT,2025-03-03,0.3,2025-03-06, ,2025-03-10,\n", "no source"),
        (HEADER + f"TLT,2025-03-03,0.3,2025-03-06,{URL},2025-03-10,\n" * 2, "a second correction"),
    ],
)
def test_a_malformed_file_is_a_problem_line_and_nothing_is_applied(
    tmp_path: Path, text: str, error: str
) -> None:
    root, repo = tmp_path / "trail", tmp_path / "repo"
    write_record(root, {"TLT": [d for d in first_sessions() if d.ex_date != date(2025, 3, 3)]})
    (repo / "corrections").mkdir(parents=True)
    (repo / corrections.DIVIDENDS).write_text(text)
    before = (root / data.DIVIDENDS).read_text()
    (problem,) = corrections.apply_dividends(root, repo, NOW, lambda s: None)
    assert problem.startswith("corrections: ") and error in problem
    assert (root / data.DIVIDENDS).read_text() == before
    assert ledger.corrections(root) == []


def test_the_runner_applies_a_correction_and_checks_the_note_file(tmp_path: Path) -> None:
    root, repo = tmp_path / "trail", tmp_path / "repo"
    write_corrections(repo, f"TLT,2026-10-15,0.3,2026-10-20,{URL},2026-10-16,missing at source")
    assert _one_run(root, repo) == []
    assert data.load_dividends(root)["TLT"] == [Dividend(date(2026, 10, 15), 0.3)]
    assert [n["outcome"] for n in ledger.corrections(root)] == ["stored"]
    # The note file is record: a line cut short is refused before anything is written.
    with (root / ledger.CORRECTIONS).open("a") as f:
        f.write('{"time": "cut')
    with pytest.raises(ledger.LedgerTampered, match="corrections.jsonl line 2"):
        run_daily.check_record(root, datetime(2026, 11, 3, 22, 30, tzinfo=UTC))


def test_the_committed_corrections_parse_and_name_their_source() -> None:
    repo = Path(__file__).resolve().parents[1]
    rows = corrections.load_dividends(repo)
    assert rows, "corrections/dividends.csv is empty"
    for r in rows:
        # The source says in words where the fact was read (a link only if its terms allow).
        assert len(r["source"].split()) >= 3 and r["accessed"] >= r["ex_date"]
    tlt = [r for r in rows if r["symbol"] == "TLT" and r["ex_date"] == date(2026, 12, 1)]
    assert tlt and tlt[0]["amount"] == 0.325283 and tlt[0]["pay_date"] == date(2026, 12, 4)
    assert json.dumps([str(r) for r in rows])  # plain values only
