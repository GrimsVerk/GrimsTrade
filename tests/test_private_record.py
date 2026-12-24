"""data-exit-2: private record mode end to end, offline, synthetic answers only (a placeholder
host stands in for private data source P2; no real P2 row is used anywhere).

A switch day in public mode, then a week of daily runs with the market-data secret set, each
committed like the daily job does (run, `publish.split`, `publish.guard`, commit). Checks: nothing
downloaded is ever committed after the switch day; the public state, reports, decisions and
problem lines hold no number from which a close can be recovered (and the same attack does
recover it in public mode); the desktop rebuild of the private ledger matches the runner's
keyed digest; revisions show as problem lines without numbers.
"""

import json
import os
import re
import subprocess
from collections.abc import Callable, Iterator
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from grimstrade import data, desktop, ledger, marketdata, publish, rates, run_daily, sources

SECRET = "KEYID123:SECRETXYZ"
SALT = "5a17" * 16  # a fake salt secret (PRIVATE_SALT_KEY), 64 hex digits
HOST = "p2.example.invalid"
CONFIG = {
    "daily": f"https://{HOST}/bars/{{symbol}}?tf=day&start={{start}}&end={{end}}",
    "dividends": f"https://{HOST}/distributions?symbol={{symbol}}&start={{start}}&end={{end}}",
    "key_header": "X-Key-Id",
    "secret_header": "X-Secret-Key",
    "dividends_field": "items",
}
DAY0 = date(2026, 10, 1)
DAYS = [DAY0 + timedelta(days=i) for i in range(60)]
SWITCH = datetime(2026, 11, 2, 22, 30, tzinfo=UTC)
PRIVATE_RUNS = [SWITCH + timedelta(days=n) for n in range(1, 9)]
PAYOUT = ("TLT", date(2026, 11, 5), 0.3137)
RATE = 3.87


def etf_bar(i: int, bump: float = 0.0) -> tuple[float, float, float, float]:
    """Distinctive prices (no round numbers that could match text by chance)."""
    o = round(437.13 + 1.37 * i + bump, 2)
    return o, round(o + 2.11, 2), round(o - 1.93, 2), round(o + 0.71, 2)


def crypto_bar(i: int) -> tuple[float, float, float, float]:
    o = round(61234.56 + 97.31 * i, 2)
    return o, round(o + 211.17, 2), round(o - 193.29, 2), round(o + 71.43, 2)


def market(revised: dict[date, float] | None = None) -> Callable[[str], bytes]:
    """Yahoo-shaped answers for the switch day's public run, P2-shaped ones (placeholder host)
    after it, the Treasury at RATE, Kraken for crypto. `revised`: P2 bars moved by an amount."""
    revised = revised or {}
    sessions = [d for d in DAYS if d.weekday() < 5]
    i_of = {d: i for i, d in enumerate(DAYS)}

    def get(url: str) -> bytes:
        if "yahoo" in url and "events=div" in url:
            return json.dumps({"chart": {"result": [{"meta": {}}], "error": None}}).encode()
        if "yahoo" in url and "events=history" in url:
            ts = [int(datetime(d.year, d.month, d.day, 14, 30, tzinfo=UTC).timestamp())
                  for d in sessions]  # fmt: skip
            bars = [etf_bar(i_of[d]) for d in sessions]
            quote = {
                k: [b[j] for b in bars] for j, k in enumerate(("open", "high", "low", "close"))
            }
            quote["volume"] = [1000] * len(sessions)
            result = {"timestamp": ts, "indicators": {"quote": [quote]}}
            return json.dumps({"chart": {"result": [result], "error": None}}).encode()
        if url.startswith(f"https://{HOST}/bars/"):
            rows = []
            for d in sessions:
                o, h, lo, c = etf_bar(i_of[d], revised.get(d, 0.0))
                rows.append({"t": f"{d}T05:00:00Z", "o": o, "h": h, "l": lo, "c": c, "v": 1000})
            return json.dumps({"bars": rows, "next_page_token": None}).encode()
        if url.startswith(f"https://{HOST}/distributions"):
            sym = url.split("symbol=")[1].split("&")[0]
            pay = [{"symbol": sym, "rate": PAYOUT[2], "ex_date": PAYOUT[1].isoformat()}]
            return json.dumps({"items": {"cash": pay if sym == PAYOUT[0] else []}}).encode()
        if url.startswith("https://home.treasury.gov/"):
            lines = [f"{d:%m/%d/%Y},{RATE:.2f}" for d in reversed(sessions)]
            return "\n".join(['Date,"13 WEEKS BANK DISCOUNT"', *lines]).encode()
        if "kraken" in url:
            krows: list[list[object]] = []
            for i, d in enumerate(DAYS):
                t = int(datetime(d.year, d.month, d.day, tzinfo=UTC).timestamp())
                o, h, lo, c = crypto_bar(i)
                krows.append([t, str(o), str(h), str(lo), str(c), "0", "10", 1])
            body = {"error": [], "result": {"PAIR": krows, "last": krows[-1][0]}}
            return json.dumps(body).encode()
        raise OSError("blocked")

    return get


@pytest.fixture(autouse=True)
def p2_config(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv(marketdata.CONFIG, json.dumps(CONFIG))
    monkeypatch.setattr(marketdata, "MIN_INTERVAL", 0.0)
    saved = dict(sources.HEADERS)
    yield
    sources.HEADERS.clear()
    sources.HEADERS.update(saved)


def git(repo: Path, at: datetime, *args: str) -> str:
    stamp = at.strftime("%Y-%m-%dT%H:%M:%SZ")
    env = {**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
    cmd = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
    out = subprocess.run([*cmd, *args], cwd=repo, check=True, capture_output=True, env=env)
    return out.stdout.decode()


def daily_job(trail: Path, code: Path, now: datetime, key: str | None,
              get: Callable[[str], bytes]) -> list[str]:  # fmt: skip
    """The daily job's steps: run, (private mode) split and guard, commit."""
    problems = run_daily.run(trail, now, get, code, key=key, salt=None if key is None else SALT)
    if key is not None:
        publish.split(trail, SALT)
        assert publish.guard(trail) == []
    git(trail, now + timedelta(minutes=1), "add", "-A")
    git(trail, now + timedelta(minutes=1), "commit", "-qm", f"Daily run {now:%Y-%m-%d}")
    return problems


@pytest.fixture
def record(tmp_path: Path) -> tuple[Path, Path]:
    """The switch day (public mode) and a week of private-mode runs, committed."""
    trail, code = tmp_path / "trail", tmp_path / "code"
    trail.mkdir()
    code.mkdir()
    git(trail, SWITCH, "init", "-q")
    assert daily_job(trail, code, SWITCH, None, market()) == []
    for now in PRIVATE_RUNS:
        assert daily_job(trail, code, now, SECRET, market()) == []
    return trail, code


def committed_after_switch(trail: Path) -> dict[str, str]:
    """Every file version committed after the switch day's commit: {path@commit: text}."""
    commits = git(trail, SWITCH, "rev-list", "--reverse", "HEAD").split()[1:]
    out = {}
    for c in commits:
        for path in git(
            trail, SWITCH, "diff-tree", "--no-commit-id", "--name-only", "-r", c
        ).split():
            out[f"{path}@{c[:7]}"] = git(trail, SWITCH, "show", f"{c}:{path}")
    return out


def true_numbers() -> set[float]:
    """Every downloaded number after the switch day: ETF and crypto prices, the bill rate, the
    distribution."""
    out = {RATE, PAYOUT[2]}
    for i, d in enumerate(DAYS):
        if d > SWITCH.date():
            out |= set(etf_bar(i)) | set(crypto_bar(i))
    return out


NUMBER = re.compile(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?![\w])")


def test_nothing_downloaded_is_committed_after_the_switch(record: tuple[Path, Path]) -> None:
    trail, _ = record
    changed = committed_after_switch(trail)
    touched = {k.split("@")[0] for k in changed}
    assert not touched & {p.as_posix() for p in publish.PRIVATE}
    assert {"data/digests/data__bars__SPY.csv.sha256", publish.STATE_DIGESTS.as_posix(),
            "ledger/decisions.jsonl", "state/portfolio.json",
            "reports/weekly.md"} <= touched  # fmt: skip
    # The digests list days, not prices; the rate digests keep when each rate was first seen.
    spy = (trail / publish.digest_path(data.bars_path(Path(), "SPY"))).read_text().splitlines()
    assert spy[0].split()[0] == "2026-11-03" and len(spy[0].split()) == 2
    rate_lines = (trail / publish.digest_path(rates.RATES)).read_text().splitlines()
    assert all(len(x.split()) == 3 for x in rate_lines)
    # The working copy is the branch: nothing re-fetched was left behind.
    assert git(trail, SWITCH, "status", "--porcelain") == ""


def test_a_close_cannot_be_recovered_from_the_public_record(record: tuple[Path, Path]) -> None:
    trail, _ = record
    # Attack 1 (#398's review): close = (equity - cash) / units of the buy-and-hold book.
    state = json.loads((trail / "state" / "portfolio.json").read_text())
    assert state["buy_hold_spy"].keys() == publish.PUBLIC_STATE_KEYS == {"marked_on"}
    # Attack 2: the closes a decision saw.
    assert all("prices" not in r for r in ledger.decisions(trail)[-len(state) :])
    # Attack 3: any number anywhere in what was committed after the switch day (state, reports,
    # decisions with their reasons, problem lines, the sources log, digests) that equals or comes
    # within 0.01% of a downloaded price, the rate or the distribution.
    truth = sorted(true_numbers())
    hits = []
    for where, text in committed_after_switch(trail).items():
        for tok in NUMBER.findall(text):
            x = float(tok.replace(",", ""))
            hits += [(where, tok) for t in truth if abs(x - t) <= 1e-4 * t]
    assert hits == []


def test_the_same_attack_recovers_the_close_in_public_mode(tmp_path: Path) -> None:
    """The attacker above works: without private mode the state gives the close to the cent."""
    trail, code = tmp_path / "trail", tmp_path / "code"
    trail.mkdir()
    code.mkdir()
    git(trail, SWITCH, "init", "-q")
    for n in range(4):
        daily_job(trail, code, SWITCH + timedelta(days=n), None, market())
    book = json.loads((trail / "state" / "portfolio.json").read_text())["buy_hold_spy"]
    close = (book["equity"] - book["cash"]) / book["positions"]["SPY"]
    day = date.fromisoformat(book["marked_on"])
    assert close == pytest.approx(etf_bar(DAYS.index(day))[3], abs=0.01)


def test_the_desktop_rebuild_matches_the_runner(record: tuple[Path, Path], tmp_path: Path) -> None:
    trail, code = record
    scratch = tmp_path / "scratch"
    git(tmp_path, SWITCH, "clone", "-q", str(trail), str(scratch))
    out = tmp_path / "private-ledger"
    entry = desktop.rebuild(scratch, SECRET, out, PRIVATE_RUNS[-1] + timedelta(hours=8),
                            market(), repo=code, salt=SALT)  # fmt: skip
    assert entry["state_matches_runner"] is True and entry["row_problems"] == []
    detailed = json.loads((out / "state.json").read_text())
    assert detailed["buy_hold_spy"]["positions"]["SPY"] > 0  # the private ledger has the detail
    assert "USD" in (out / "weekly.md").read_text()
    # A different salt secret (or tampered rows) does not match...
    other = desktop.rebuild(scratch, SECRET, tmp_path / "o", PRIVATE_RUNS[-1], market(), code,
                            salt="0f" * 32)  # fmt: skip
    assert other["state_matches_runner"] is False
    # ...while a rotated market-data key changes nothing (private-publish-3): the digests,
    # commitments and salts come from the salt secret alone.
    rotated = desktop.rebuild(scratch, "NEWKEY9:ROTATED", tmp_path / "r", PRIVATE_RUNS[-1],
                              market(), code, salt=SALT)  # fmt: skip
    assert rotated["state_matches_runner"] is True and rotated["row_problems"] == []
    assert rotated["unopened"] == []


def test_the_desktop_ledger_stays_in_the_cache_and_keeps_every_rebuilds_rows(
    record: tuple[Path, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review of #427: the ledger job commits and pushes nothing, ignores the user's git config
    (identity, URL rewrites to SSH, credential helpers), and never deletes a re-fetched row:
    each rebuild re-fetches into its own dated folder under the cache root, kept for good."""
    trail, code = record
    git(trail, SWITCH, "update-ref", f"refs/heads/{desktop.TRAIL_BRANCH}", "HEAD")
    hostile = tmp_path / "user.gitconfig"  # would send every fetch of the trail over SSH
    hostile.write_text(f'[url "ssh://git@host.invalid/x"]\n\tinsteadOf = {trail}\n')
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(hostile))
    calls: list[list[str]] = []
    real = subprocess.run

    def spy(cmd: list[str], *a: object, **k: object) -> object:
        calls.append(list(cmd))
        return real(cmd, *a, **k)  # type: ignore[call-overload]

    monkeypatch.setattr(subprocess, "run", spy)
    work = tmp_path / "cache" / desktop.LEDGER_DIR
    first = PRIVATE_RUNS[-1] + timedelta(hours=8)
    runs = []
    for now in (first, first + timedelta(days=1), first + timedelta(days=1)):
        run = desktop.record_checkout(work, str(trail), now)
        entry = desktop.rebuild(run, SECRET, work, now, market(), repo=code, salt=SALT)
        assert entry["state_matches_runner"] is True
        runs.append(run)
    assert len(set(runs)) == 3 and all(r.parent == work / "runs" for r in runs)
    assert runs[0].name == "2026-11-11T063000Z" and runs[2].name == "2026-11-12T063000Z.1"
    frozen = git(trail, SWITCH, "show", "HEAD:data/bars/SPY.csv")
    for run in runs:  # every rebuild's re-fetched rows are still there
        rows = (run / "data" / "bars" / "SPY.csv").read_text()
        assert rows.startswith(frozen) and len(rows) > len(frozen)
    assert json.loads((work / "state.json").read_text())["buy_hold_spy"]["positions"]["SPY"] > 0
    words = {w for c in calls for w in c}
    assert not words & {"push", "commit", "clean", "reset", "rm", "stash", "gc", "prune"}
    remote = [c for c in calls if {"fetch", "clone"} & set(c)]
    assert len(remote) == 6 and all("protocol.allow=never" in c for c in remote)


def test_the_record_is_read_over_https_never_ssh() -> None:
    want = "https://github.com/Owner/Repo.git"
    assert desktop.public_url("git@github.com:Owner/Repo.git") == want
    assert desktop.public_url("ssh://git@github.com/Owner/Repo.git") == want
    assert desktop.public_url(want) == want
    with pytest.raises(ValueError, match="never over SSH"):
        desktop.public_url("ssh://git@example.invalid/Owner/Repo.git")


def test_a_revised_bar_is_a_problem_line_without_numbers(record: tuple[Path, Path]) -> None:
    trail, code = record
    day = date(2026, 11, 5)
    now = PRIVATE_RUNS[-1] + timedelta(days=1)
    # The detail, as the desktop's private ledger gets it (`publish.compare`): file and day only.
    detail = publish.compare(trail, SALT)  # before the run: nothing revised yet
    assert detail == []
    problems = daily_job(trail, code, now, SECRET, market({day: 0.37}))
    # The public lines are generic (private-publish-3, ruling (b)): the instrument, no day.
    generic = {f"{s}: a data problem {publish.GENERIC_TAIL}" for s in ("SPY", "QQQ", "GLD", "TLT")}
    assert generic <= set(problems)
    assert not any(NUMBER.search(p) or "2026" in p for p in problems)
    # The revised version gets its own digest line (append-only), so the next run is quiet.
    spy = (trail / publish.digest_path(data.bars_path(Path(), "SPY"))).read_text()
    assert spy.count("2026-11-05 ") == 2
    again = daily_job(trail, code, now + timedelta(days=1), SECRET, market({day: 0.37}))
    assert not generic & set(again)


def test_without_the_secret_nothing_changes(tmp_path: Path) -> None:
    """Public mode keeps writing the full state and reports, and no digest file appears."""
    trail, code = tmp_path / "trail", tmp_path / "code"
    trail.mkdir()
    code.mkdir()
    git(trail, SWITCH, "init", "-q")
    daily_job(trail, code, SWITCH, None, market())
    daily_job(trail, code, SWITCH + timedelta(days=1), None, market())
    assert not (trail / publish.DIGESTS).exists() and not (trail / publish.STATE_DIGESTS).exists()
    state = json.loads((trail / "state" / "portfolio.json").read_text())
    assert {"cash", "equity", "positions"} <= state["buy_hold_spy"].keys()


def test_the_desktop_collector_logs_gaps_and_takes_no_etf_hours(tmp_path: Path) -> None:
    asked: list[str] = []

    def get(url: str) -> bytes:
        asked.append(url)
        raise OSError("blocked")

    first = datetime(2026, 12, 8, 6, 0, tzinfo=UTC)
    desktop.collect(tmp_path, first, get)
    entry = desktop.collect(tmp_path, first + timedelta(hours=5), get)
    assert entry["gap"]["hours"] == 5.0
    assert not any(k.startswith("etf-1h") for k in entry["results"])
    assert not any("yahoo" in u for u in asked)
    assert len((tmp_path / "collect-log.jsonl").read_text().splitlines()) == 2
    assert "gap" not in desktop.collect(tmp_path, first + timedelta(hours=6), get)


def test_local_key_files_in_either_shape(tmp_path: Path) -> None:
    (tmp_path / "cfg.json").write_text(json.dumps(CONFIG))
    (tmp_path / "a.env").write_text("SOMEVENDOR_KEY_ID=abc\nSOMEVENDOR_SECRET_KEY='xyz'\n")
    (tmp_path / "b.env").write_text(f"{marketdata.SECRET}=abc:xyz\n")
    (tmp_path / "salt.key").write_text(SALT)
    (tmp_path / "salt.key").chmod(0o600)
    for env in ("a.env", "b.env"):
        cfg = {"marketdata": {"env_file": env, "config_file": "cfg.json"},
               "private": {"salt_file": "salt.key"}}  # fmt: skip
        got = desktop.secrets_from(cfg, tmp_path)
        assert got[marketdata.SECRET] == "abc:xyz"
        assert json.loads(got[marketdata.CONFIG]) == CONFIG
    with pytest.raises(ValueError, match="missing") as bad:
        desktop.secrets_from({"marketdata": {"env_file": "a.env"}}, tmp_path)
    assert "xyz" not in str(bad.value)


def test_the_salt_secret_comes_from_its_own_private_file(tmp_path: Path) -> None:
    """private-publish-3: PRIVATE_SALT_KEY is read from `[private] salt_file` (mode 600), never
    derived from the market-data key; every failure names no value."""
    (tmp_path / "cfg.json").write_text(json.dumps(CONFIG))
    (tmp_path / "b.env").write_text(f"{marketdata.SECRET}=abc:xyz\n")
    salt = tmp_path / "salt.key"
    salt.write_text(SALT + "\n")
    salt.chmod(0o600)
    cfg = {"marketdata": {"env_file": "b.env", "config_file": "cfg.json"},
           "private": {"salt_file": "salt.key"}}  # fmt: skip
    got = desktop.secrets_from(cfg, tmp_path)
    assert got[publish.SALT_SECRET] == SALT and got[marketdata.SECRET] == "abc:xyz"
    salt.chmod(0o644)
    with pytest.raises(ValueError, match="readable by others") as bad:
        desktop.secrets_from(cfg, tmp_path)
    salt.chmod(0o600)
    salt.write_text("not-hex-and-short")
    with pytest.raises(ValueError, match="hex digits") as bad2:
        desktop.secrets_from(cfg, tmp_path)
    assert "not-hex" not in str(bad.value) + str(bad2.value)
    with pytest.raises(ValueError, match="salt_file is missing"):
        desktop.secrets_from({**cfg, "private": {}}, tmp_path)
    assert publish.salt_secret({}) is None
    assert publish.salt_secret({publish.SALT_SECRET: SALT.upper()}) == SALT


def test_the_first_collector_run_continues_the_newest_rescued_store(tmp_path: Path) -> None:
    for name in ("intraday-100-1", "intraday-200-1"):
        store = tmp_path / desktop.RESCUED / name / "store" / "crypto-1h"
        store.mkdir(parents=True)
        (store / "XBTUSD.csv").write_text(f"open_time,from {name}\n")
    rescued = desktop.newest_rescue(tmp_path)
    assert rescued is not None and rescued.parent.name == "intraday-200-1"
    base = tmp_path / "intraday-desktop"

    def get(url: str) -> bytes:
        raise OSError("blocked")

    now = datetime(2026, 12, 8, 6, 0, tzinfo=UTC)
    assert desktop.collect(base, now, get, rescued)["seeded_from"] == "intraday-200-1"
    assert "intraday-200-1" in (base / "crypto-1h" / "XBTUSD.csv").read_text()
    assert (rescued / "crypto-1h" / "XBTUSD.csv").exists()  # copied, never moved
    assert "seeded_from" not in desktop.collect(base, now + timedelta(hours=1), get, rescued)


# --- private-publish-3: close lines and generic failure lines ---


def test_a_book_that_leaves_live_gets_one_close_line_then_nothing(
    record: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    from grimstrade.strategies import DISCRETE, LIVE

    monkeypatch.delenv("GITHUB_SHA", raising=False)  # on GitHub each line also names the commit
    trail, code = record
    live = {k: v for k, v in LIVE.items() if k != "risk_parity"}
    monkeypatch.setattr(run_daily, "LIVE", live)
    now = PRIVATE_RUNS[-1] + timedelta(days=1)
    assert daily_job(trail, code, now, SECRET, market()) == []
    rows = [r for r in ledger.decisions(trail) if r["strategy"] == "risk_parity"]
    assert rows[-1]["kind"] == publish.CLOSE
    assert [r.get("kind") for r in rows].count(publish.CLOSE) == 1
    assert set(rows[-1]) == {"time", "strategy", "kind", "data_through", "commitment"}
    # The close commitment opens from the ledger alone (no prices needed: the branch's files
    # are back to their frozen state here) and pins the last decision.
    opened, unopened = publish.reopen(trail, SALT, data.load_all(trail), live, DISCRETE)
    assert not [u for u in unopened if "risk_parity" in u]
    assert opened[rows[-1]["commitment"]]["last"] == rows[-2]["commitment"]
    # Then nothing: later runs write no line for the closed book.
    assert daily_job(trail, code, now + timedelta(days=1), SECRET, market()) == []
    assert [r for r in ledger.decisions(trail) if r["strategy"] == "risk_parity"] == rows


def test_public_failure_lines_are_generic() -> None:
    from grimstrade.strategies import LIVE

    tail = publish.GENERIC_TAIL
    cases = {
        "reconcile risk_parity: state: 3 fills, the replay has 4": f"reconcile: a check of the "
        f"record failed {tail}",
        "ts_momentum: ZeroDivisionError at 0.53": f"ts_momentum: a problem with this book's "
        f"decision {tail}",
        "data/bars/SPY.csv: every re-fetched row differs from its digest": f"SPY: a data "
        f"problem {tail}",
        "SPY 2026-11-05: the source's row differs (digest differs)": f"SPY: a data problem {tail}",
        "TLT: dividends not fetched: p2: the request failed (HTTP 500)": f"TLT: a data problem "
        f"{tail}",
        "rates not fetched: treasury: HTTP 503": f"rates: a data problem {tail}",
        "Traceback (most recent call last):": f"a problem in the run {tail}",
    }
    for line, want in cases.items():
        assert publish.generic(line, LIVE) == want


def test_a_reconcile_failure_publishes_no_count(
    record: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ruling (b): the inverting review's case, "N fills, the replay has M", becomes a generic
    line in `ledger/problems.jsonl` and in the Actions log's failure stream."""
    from grimstrade import reconcile

    trail, code = record
    monkeypatch.setattr(reconcile, "check_state", lambda *a, **k: [
        "reconcile sixty_forty: state: 17 fills, the replay has 18"])  # fmt: skip
    problems = daily_job(trail, code, PRIVATE_RUNS[-1] + timedelta(days=1), SECRET, market())
    assert problems == [f"reconcile: a check of the record failed {publish.GENERIC_TAIL}"]
    last = json.loads((trail / ledger.PROBLEMS).read_text().splitlines()[-1])
    assert last["problems"] == problems
    import io

    sink = io.StringIO()
    from grimstrade.strategies import LIVE

    stream = publish.Generic(sink, LIVE)
    stream.write("FAILED reconcile sixty_forty: 17 fills, the replay has 18\nsixty_")
    stream.write("forty: FAILED weights 0.61\n")
    stream.flush()
    assert "17" not in sink.getvalue() and "0.61" not in sink.getvalue()


def test_no_record_is_open_while_the_books_decide(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Inverting review 3: the opened records (every book's weights) are module state a book
    could read without the price-source log seeing it; the run opens them only after every book
    has decided, so while a book decides there is none."""
    from grimstrade import pricesource
    from grimstrade.strategies import LIVE

    sizes: list[int] = []
    book = LIVE["buy_hold_btc"]

    def probe(h: data.History) -> tuple[dict[str, float], str]:
        if pricesource._CURRENT:  # deciding (not the replay's or the check's re-run)
            sizes.append(len(ledger._OPENED))
        return book(h)

    monkeypatch.setitem(LIVE, "buy_hold_btc", probe)  # the runner's own dict
    trail, code = tmp_path / "trail", tmp_path / "code"
    trail.mkdir()
    code.mkdir()
    git(trail, SWITCH, "init", "-q")
    assert daily_job(trail, code, SWITCH, None, market()) == []
    for now in PRIVATE_RUNS[:3]:
        assert daily_job(trail, code, now, SECRET, market()) == []
    assert len(sizes) >= 4 and set(sizes) == {0}  # two runs per decision, three decisions
    assert ledger._OPENED  # ...and opened afterwards, for the replay
