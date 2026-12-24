"""The mix's paper record: append-only, chained, on time, never decided twice; and the frozen code
reads what it should. Offline: a made-up publisher serves random walks for 40 contracts.

The tests that run the frozen files need pandas (`perpmix/requirements.txt`), which is not among
the repo's packages: they are skipped without it."""

import hashlib
import io
import json
import re
import shutil
import subprocess
import zipfile
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from grimstrade import ledger
from grimstrade import perp_desk as pd
from grimstrade import perp_trail as pt

ROOT = Path(__file__).resolve().parents[1]
DESK = ROOT / "perpmix"
DAY = date(2026, 10, 20)
WORKFLOW = (ROOT / ".github/workflows/perp.yml").read_text()


def at(day: date, hour: int, minute: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=UTC)


class Clock:
    def __init__(self, start: datetime) -> None:
        self.t = start

    def __call__(self) -> datetime:
        return self.t

    def sleep(self, seconds: float) -> None:
        self.t += timedelta(seconds=seconds)


class Publisher:
    """Answers like the archive: hourly random walks since 1 September 2026, out at 09:00."""

    names = [f"C{i:02d}USDT" for i in range(39)] + ["BTCUSDT", "XAUUSDT", "GONEUSDT"]

    def __init__(self, clock: Clock, out: float = 9.0) -> None:
        self.clock, self.out, self.asked = clock, out, set[str]()
        self.never: Callable[[str, date], bool] = lambda name, day: False  # files that never come
        rng = np.random.default_rng(7)
        shape = (len(self.names), 24 * 90)
        self.move = rng.normal(0, 0.01, shape)
        self.price = 100 * np.exp(np.cumsum(self.move, axis=1))
        self.usd = rng.uniform(1e6, 2e6, shape) * (1 + np.arange(len(self.names)))[:, None]
        self.buy = self.usd * rng.uniform(0.4, 0.6, shape)
        self.premium = rng.normal(0, 1e-3, (len(self.names), 1)) + rng.normal(0, 1e-4, shape)
        self.usd[-1] = 0  # delisted long ago, but it still gets files

    def __call__(self, url: str) -> bytes | None:
        self.asked.add(url)
        if "delimiter" in url:
            rows = "".join(
                f"<CommonPrefixes><Prefix>x/{n}/</Prefix></CommonPrefixes>" for n in self.names
            )
            return rows.encode()
        found = re.search(r"/(\w+)/(\w+USDT)/(?:1h/)?\w+-\w+-([\d-]+)\.zip$", url)
        assert found, url
        kind, name, when = found[1], found[2], found[3]
        if len(when) == 7:
            return None  # no monthly file in this archive
        day = date.fromisoformat(when)
        if self.never(name, day):
            return None
        if self.clock() < at(day + timedelta(days=1), 0) + timedelta(hours=self.out):
            return None
        j, first = self.names.index(name), (day - date(2026, 9, 1)).days * 24
        if first < 0:
            return None
        lines = []
        for h in range(first, first + 24):
            t = int(at(date(2026, 9, 1), 0).timestamp() + 3600 * h) * 1000
            p, v = self.price[j, h], self.usd[j, h]
            if kind == "premiumIndexKlines":
                p, v = self.premium[j, h], 0.0
            lines.append(f"{t},{p},{p},{p},{p},{v / 100},{t},{v},5,{v / 200},{self.buy[j, h]},0")
        body = io.BytesIO()
        with zipfile.ZipFile(body, "w") as z:
            z.writestr("x.csv", "\n".join(lines))
        return body.getvalue()


def git(cwd: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


@pytest.fixture
def stamp(monkeypatch: pytest.MonkeyPatch) -> Callable[[datetime], None]:
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_NAME", "t")
        monkeypatch.setenv(f"GIT_{who}_EMAIL", "t@example.com")

    def set_date(t: datetime) -> None:
        for who in ("AUTHOR", "COMMITTER"):
            monkeypatch.setenv(f"GIT_{who}_DATE", t.isoformat())

    set_date(at(DAY, 1))
    return set_date


@pytest.fixture
def trail(tmp_path: Path, stamp: Callable[[datetime], None]) -> Path:
    git(tmp_path, "init", "-q", "--bare", "hub.git")
    trail = tmp_path / "trail"
    git(tmp_path, "init", "-q", "-b", pt.BRANCH, "trail")
    git(trail, "remote", "add", "origin", str(tmp_path / "hub.git"))
    pt.start(trail)
    assert pt.publish(trail, "start", Clock(at(DAY, 1)))
    return trail


def decision(trail: Path, day: date, written: datetime | None = None) -> None:
    """Writes a decision the way `lock` does, with made-up weights."""
    when = ledger.iso(written or at(day, 9, 30))
    w = {f"C{i:02d}": 0.01 if i % 2 else -0.01 for i in range(40)}
    record = {"decision": str(day), "written": when, "weights_sha256": pt.weights_sha(w)}
    content = pt._write(trail / f"ledger/{day}.json", record | {"weights": w})
    digest = hashlib.sha256(content).hexdigest()
    chain = trail / pt.CHAIN
    before = chain.read_text().split()[-1] if chain.exists() else "0"
    link = hashlib.sha256((before + digest).encode()).hexdigest()
    with chain.open("a") as f:
        f.write(f"{day} {when} {digest} {link}\n")


# The record


def test_a_decision_reaches_the_branch_and_verifies(trail: Path) -> None:
    decision(trail, DAY)
    assert pt.publish(trail, "decide", Clock(at(DAY, 9, 31)))
    assert not pt.publish(trail, "decide", Clock(at(DAY, 9, 32)))
    assert pt.verify(trail) == [DAY]
    assert f"ledger/{DAY}.json" in git(trail, "ls-tree", "-r", "--name-only", "origin/perp-trail")


def test_a_late_decision_is_never_pushed(trail: Path) -> None:
    decision(trail, DAY)
    with pytest.raises(pt.TooLate):
        pt.publish(trail, "decide", Clock(at(DAY, 11, 55)))
    assert "ledger" not in git(trail, "ls-tree", "-r", "--name-only", "origin/perp-trail")


def test_a_push_that_fails_until_the_deadline_is_taken_back(trail: Path) -> None:
    decision(trail, DAY)
    git(trail, "remote", "set-url", "origin", str(trail / "nowhere"))
    clock = Clock(at(DAY, 11, 54) + timedelta(seconds=57))
    with pytest.raises(pt.TooLate):
        pt.publish(trail, "decide", clock, clock.sleep)
    assert "ledger" not in git(trail, "ls-tree", "-r", "--name-only", "HEAD")


def test_a_decision_written_or_committed_late_is_refused(
    trail: Path, stamp: Callable[[datetime], None]
) -> None:
    decision(trail, DAY, written=at(DAY, 11, 55))
    with pytest.raises(pt.Refused, match="deadline"):
        pt.verify(trail)
    shutil.rmtree(trail / "ledger")
    decision(trail, DAY)
    stamp(at(DAY, 12))
    pt.publish(trail, "decide", Clock(at(DAY, 9, 31)))  # a runner whose clock is wrong
    with pytest.raises(pt.Refused, match="after its deadline"):
        pt.verify(trail)


@pytest.mark.parametrize("harm", ["edit", "remove", "chain", "stranger", "unchained"])
def test_nothing_on_the_branch_may_change(trail: Path, harm: str) -> None:
    decision(trail, DAY)
    pt.publish(trail, "decide", Clock(at(DAY, 9, 31)))
    file = trail / f"ledger/{DAY}.json"
    if harm == "edit":
        file.write_text(file.read_text().replace("0.01", "0.02", 1))
    elif harm == "remove":
        file.unlink()
    elif harm == "chain":
        (trail / pt.CHAIN).write_text("")
    elif harm == "stranger":
        (trail / "prices.csv").write_text("1")
    else:
        (trail / f"ledger/{DAY + timedelta(days=1)}.json").write_text("{}")
    with pytest.raises(pt.Refused):
        pt.publish(trail, "harm", Clock(at(DAY, 9, 40)))


def test_a_rewrite_hidden_in_an_older_commit_is_found(trail: Path) -> None:
    decision(trail, DAY)
    pt.publish(trail, "decide", Clock(at(DAY, 9, 31)))
    good = (trail / "README.md").read_text()
    for text in ("changed", good):
        (trail / "README.md").write_text(text)
        git(trail, "commit", "-aqm", "sneaky")
    with pytest.raises(pt.Refused, match="changed or removed"):
        pt.verify(trail)


def test_a_second_start_at_the_same_time_cannot_replace_the_first(
    trail: Path, tmp_path: Path
) -> None:
    git(tmp_path, "clone", "-q", str(tmp_path / "hub.git"), "-b", pt.BRANCH, "second")
    decision(trail, DAY)
    decision(tmp_path / "second", DAY, written=at(DAY, 9, 45))
    clock = Clock(at(DAY, 9, 46))
    pt.publish(trail, "decide", clock)
    with pytest.raises(pt.TrailError, match="push failed"):
        pt.publish(tmp_path / "second", "decide", clock, clock.sleep)
    kept = git(trail, "show", f"origin/{pt.BRANCH}:ledger/{DAY}.json")
    assert kept == (trail / f"ledger/{DAY}.json").read_text()


def test_a_decision_committed_before_its_data_is_refused(trail: Path) -> None:
    tomorrow = DAY + timedelta(days=1)
    decision(trail, tomorrow)  # claims to be written tomorrow; the commit is from today
    pt.publish(trail, "decide", Clock(at(DAY, 9, 31)))
    with pytest.raises(pt.Refused, match="before its data"):
        pt.verify(trail)


def test_plan(trail: Path) -> None:
    assert pt.plan(trail, Clock(at(DAY, 5, 59))) == {"lock": False, "score": False}
    assert pt.plan(trail, Clock(at(DAY, 6))) == {"lock": True, "score": False}
    assert pt.plan(trail, Clock(at(DAY, 11, 55))) == {"lock": False, "score": False}
    decision(trail, DAY)
    assert pt.plan(trail, Clock(at(DAY, 9))) == {"lock": False, "score": False}
    assert pt.plan(trail, Clock(at(DAY + timedelta(days=2), 6))) == {"lock": True, "score": True}


def test_a_day_without_a_decision_keeps_the_last_weights(trail: Path) -> None:
    decision(trail, DAY)
    later = DAY + timedelta(days=3)
    assert pt.open_days(trail, later) == [DAY, DAY + timedelta(days=1)]
    assert pt.held(trail, later) == DAY
    assert pt.held(trail, DAY - timedelta(days=1)) is None


# The mix's code


def test_the_repo_holds_exactly_the_frozen_files(tmp_path: Path) -> None:
    assert len(pt.check_code(DESK)) == 7
    copy = tmp_path / "perpmix"
    shutil.copytree(DESK, copy, ignore=shutil.ignore_patterns("__pycache__"))
    (copy / "more.py").write_text("")
    with pytest.raises(pt.Refused, match="not frozen"):
        pt.check_code(copy)
    (copy / "more.py").unlink()
    (copy / "ev.py").write_text((copy / "ev.py").read_text() + "\n")
    with pytest.raises(pt.Refused, match="changed since"):
        pt.check_code(copy)


def test_impossible_weights_are_named() -> None:
    fine = {f"C{i}": 0.01 if i % 2 else -0.01 for i in range(40)}
    assert pt.weights_fault(fine) is None
    assert pt.weights_fault({"A": 0.5, "B": -0.5})
    assert pt.weights_fault(fine | {"C0": float("nan")})
    assert pt.weights_fault({k: v * 10 for k, v in fine.items()})
    assert pt.weights_fault(fine | {"C0": 0.05})


# The whole day, with the frozen code


def run_day(trail: Path, clock: Clock, publisher: Publisher, public: bool = True) -> dict[str, Any]:
    pytest.importorskip("pandas")
    assert pt.lock(trail, DESK, clock, clock.sleep, publisher, public=public)
    day = clock().date()
    record: dict[str, Any] = json.loads((trail / f"ledger/{day}.json").read_text())
    return record


def test_a_day_waits_decides_and_is_scored(trail: Path) -> None:
    clock = Clock(at(DAY, 6, 10))
    publisher = Publisher(clock)
    record = run_day(trail, clock, publisher)
    assert at(DAY, 9) <= clock() <= at(DAY, 9, 5)  # it waited for yesterday's files
    weights = record["weights"]
    assert 30 <= len(weights) <= 40
    assert "XAUUSDT" not in weights and "GONEUSDT" not in weights  # metal; delisted
    assert abs(sum(weights.values())) < 1e-4
    assert record["inputs"]["missing"] == [] and record["inputs"]["holes"] == []
    text = (trail / f"ledger/{DAY}.json").read_text()
    assert f"{publisher.price[0, 24 * 48]:.4f}"[:7] not in text
    assert pt.publish(trail, "decide", clock)
    assert not pt.lock(trail, DESK, clock, clock.sleep, publisher)  # never twice
    # no file of a later day was asked for
    assert not [u for u in publisher.asked if f"{DAY}.zip" in u]

    clock.t = at(DAY + timedelta(days=2), 9, 30)
    assert pt.score(trail, DESK, clock, publisher) == [f"scores/{DAY}.json"]
    got = json.loads((trail / f"scores/{DAY}.json").read_text())
    # by hand: bars closing 14:00 on DAY to 13:00 the next day, without costs and small drift
    names, first = publisher.names, ((DAY - date(2026, 9, 1)).days) * 24 + 13
    w = np.array([weights.get(n, 0.0) for n in names])
    p = publisher.price
    rough = float((w * (p[:, first + 23] / p[:, first - 1] - 1)).sum())
    assert got["price"] == pytest.approx(rough, abs=2e-3)
    assert got["traded"] == pytest.approx(np.abs(w).sum(), rel=0.2)  # the first day buys it all
    assert got["cost"] == pytest.approx(-1e-3 * got["traded"], rel=1e-3)
    assert got["net"] == pytest.approx(got["price"] + got["funding"] + got["cost"], abs=1e-6)
    assert pt.publish(trail, "score", clock)
    assert pt.score(trail, DESK, clock, publisher) == []  # written once


def test_a_fingerprint_is_enough_to_score_the_day(trail: Path, tmp_path: Path) -> None:
    """No weights in the record; the score is the one public weights give. A file the publisher
    still owed at the decision, and brings later, is not read when the weights are computed again.
    Every file is asked for once per run."""
    clock = Clock(at(DAY, 9, 30))
    publisher = Publisher(clock)
    hole = DAY - timedelta(days=12)
    publisher.never = lambda name, day: day == hole and clock() < at(DAY + timedelta(days=1), 5)
    (tmp_path / "b").mkdir()
    git(tmp_path / "b", "init", "-q", ".")
    known = run_day(tmp_path / "b", clock, publisher)["weights"]
    record = run_day(trail, clock, publisher, public=False)
    text = (trail / f"ledger/{DAY}.json").read_text()
    assert "weights" not in record and record["contracts"] == len(known)
    assert record["weights_sha256"] == pt.weights_sha(known)
    assert not any(f"{abs(w):.6f}" in text for w in known.values())
    assert record["inputs"]["holes"] == [f"klines {hole}"]

    clock.t = at(DAY + timedelta(days=2), 9, 30)
    calls: list[str] = []

    def get(url: str) -> bytes | None:
        calls.append(url)
        return publisher(url)

    store = tmp_path / "store"
    store.mkdir()
    assert pt.score(trail, DESK, clock, get, store) == [f"scores/{DAY}.json"]
    assert len(calls) == len(set(calls))
    pt.score(tmp_path / "b", DESK, clock, publisher)
    mine, theirs = ((t / f"scores/{DAY}.json").read_text() for t in (trail, tmp_path / "b"))
    assert mine == theirs


def test_a_day_whose_files_were_changed_is_marked_and_not_scored(trail: Path) -> None:
    clock = Clock(at(DAY, 9, 30))
    publisher = Publisher(clock)
    run_day(trail, clock, publisher, public=False)
    before = (DAY - date(2026, 9, 1)).days * 24 - 30
    publisher.usd[3, before] *= 3  # the publisher corrects one hour of one contract
    publisher.buy[3, before] *= 1.5
    clock.t = at(DAY + timedelta(days=2), 9, 30)
    assert pt.score(trail, DESK, clock, publisher) == []  # it may still be put right: try again
    clock.t = at(DAY + timedelta(days=5), 9, 30)
    new = pt.score(trail, DESK, clock, publisher)
    assert new[0] == f"scores/{DAY}.json"
    entry = json.loads((trail / new[0]).read_text())
    assert "publisher changed files" in entry["not_scored"] and "net" not in entry
    assert "not scored, weights not confirmed: 1 days" in pt.report(trail)


def test_weights_that_do_not_match_their_fingerprint_are_refused(trail: Path) -> None:
    decision(trail, DAY)
    file, chain = trail / f"ledger/{DAY}.json", trail / pt.CHAIN
    old = hashlib.sha256(file.read_bytes()).hexdigest()
    file.write_text(file.read_text().replace("0.01", "0.02", 1))
    new = hashlib.sha256(file.read_bytes()).hexdigest()
    day, when, _, _ = chain.read_text().split()
    chain.write_text(f"{day} {when} {new} {hashlib.sha256(('0' + new).encode()).hexdigest()}\n")
    assert old != new
    with pytest.raises(pt.Refused, match="do not match their fingerprint"):
        pt.check_chain(trail)


def test_the_decision_does_not_depend_on_anything_later(trail: Path, tmp_path: Path) -> None:
    clock = Clock(at(DAY, 9, 30))
    one = run_day(trail, clock, Publisher(clock))["weights"]
    other = Publisher(clock)
    cut = (DAY - date(2026, 9, 1)).days * 24
    other.price[:, cut:] *= 3
    other.usd[:, cut:] *= 5
    (tmp_path / "b").mkdir()
    git(tmp_path / "b", "init", "-q", ".")
    assert run_day(tmp_path / "b", clock, other)["weights"] == one


def test_files_that_come_too_late_mean_no_decision(trail: Path) -> None:
    pytest.importorskip("pandas")
    clock = Clock(at(DAY, 6, 10))
    with pytest.raises(pt.TooLate, match="not out"):
        pt.lock(trail, DESK, clock, clock.sleep, Publisher(clock, out=11.99))
    assert not (trail / "ledger").exists()
    with pytest.raises(pt.TooLate):
        pt.lock(trail, DESK, Clock(at(DAY, 11, 55)), clock.sleep, Publisher(clock))
    assert not pt.lock(trail, DESK, Clock(at(DAY, 5)), clock.sleep, Publisher(clock))


def test_a_job_that_gets_ready_after_the_deadline_writes_nothing(trail: Path) -> None:
    pytest.importorskip("pandas")
    ticks = iter([at(DAY, 11, 50)] * 4)  # until the files are there; then it takes 6 minutes

    def slow() -> datetime:
        return next(ticks, at(DAY, 11, 56))

    with pytest.raises(pt.TooLate, match="ready after"):
        pt.lock(trail, DESK, slow, lambda s: None, Publisher(Clock(at(DAY, 11, 50))))
    assert not (trail / "ledger").exists()


def test_a_delisted_contract_and_a_missing_older_day_do_not_stop_it(trail: Path) -> None:
    clock = Clock(at(DAY, 9, 30))
    publisher = Publisher(clock)
    gone, hole = DAY - timedelta(days=1), DAY - timedelta(days=12)
    # C00 has no file from yesterday on; on another day only Bitcoin's file came
    publisher.never = lambda name, day: (
        (name == "C00USDT" and day >= gone) or (day == hole and name != "BTCUSDT")
    )
    record = run_day(trail, clock, publisher)
    assert record["inputs"]["missing"] == ["C00USDT"]
    assert record["inputs"]["holes"] == [f"klines {hole}"]
    assert clock() == at(DAY, 9, 35)  # it looked twice before it accepted the missing file
    assert "C00USDT" in record["weights"]  # its last week's books, as frozen
    pt.publish(trail, "decide", clock)
    clock.t = at(DAY + timedelta(days=2), 9, 30)
    assert pt.score(trail, DESK, clock, publisher) == [f"scores/{DAY}.json"]
    # the dead contract could not be bought
    held = sum(abs(w) for c, w in record["weights"].items() if c != "C00USDT")
    assert json.loads((trail / f"scores/{DAY}.json").read_text())["traded"] < held * 1.1


def test_most_files_missing_yesterday_means_waiting(trail: Path) -> None:
    pytest.importorskip("pandas")
    clock = Clock(at(DAY, 9, 30))
    publisher = Publisher(clock)
    publisher.never = lambda name, day: day >= DAY - timedelta(days=1) and name < "C10"
    with pytest.raises(pt.TooLate, match="not out"):
        pt.lock(trail, DESK, clock, clock.sleep, publisher)


def test_a_refusal_by_the_publisher_stops_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    requests = pytest.importorskip("requests")
    calls = []

    class Answer:
        status_code = 451

    def get(self: object, url: str, timeout: float) -> Answer:
        calls.append(url)
        return Answer()

    monkeypatch.setattr(requests.Session, "get", get)
    with pytest.raises(pd.Blocked, match="451"):
        pd.fetcher()("https://example.com/x")
    assert len(calls) == 1


# The workflow


def test_the_workflow_is_off_has_no_secret_and_no_way_to_store_downloads() -> None:
    assert "if: vars.PERP_TRAIL == 'on'" in WORKFLOW
    assert "secrets." not in WORKFLOW
    assert WORKFLOW.count("PERP_WEIGHTS: ${{ vars.PERP_WEIGHTS }}") == 1  # the one setting
    assert "actions/cache" not in WORKFLOW and "upload-artifact" not in WORKFLOW
    assert "paper-trail" not in WORKFLOW.split("\non:")[1]
    hours = re.search(r'-ge (\d+) \] && \[ "\$hour" -lt (\d+)', WORKFLOW)
    assert hours and int(hours[1]) == pt.EARLIEST.hour and int(hours[2]) == pt.DEADLINE.hour + 1
