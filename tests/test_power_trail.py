"""The power desk's record: append-only, chained, on time, and never locked twice.

Offline: the desk's downloads and models are replaced by a small fake desk (`FAKES`); the two
real files under test, `power/live.py` and `power/battery.py`, are loaded with their heavy
imports stubbed.
"""

import gzip
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import numpy as np
import pytest

from grimstrade import power_trail as pt

ROOT = Path(__file__).resolve().parents[1]
DAY = date(2030, 1, 10)
MORNING = datetime(2030, 1, 9, 9, 22, tzinfo=UTC)
D0 = DAY - timedelta(days=20)  # the fake weather caches start here

LIVE = '''
"""Fake desk: writes what live.py writes, with made-up numbers."""
import datetime as D, hashlib, json, os, sys
import numpy as np, panel

if sys.argv[1] == "lock":
    day = D.date.fromisoformat(sys.argv[2]); prev = day - D.timedelta(1)
    n = (day - D.date.fromisoformat(panel.D0)).days + 1
    for x in ("wx", "ec"):
        open(f"{x}/{prev:%Y%m%d}.npz", "w").close()
    new = [day - D.timedelta(i) for i in range(4, -1, -1)]
    H, G = panel.weather(new)
    for f, r in (("wxfeat", dict(H=H, G=G)), ("wxec", dict(H=panel.weather2(new)))):
        c = dict(np.load(f"data/{f}.npz"))
        np.savez(f"data/{f}.npz", **{k: np.concatenate([c[k][:n - 5], r[k]]) for k in c})
        assert len(np.load(f"data/{f}.npz")["H"]) == n, "weather rows are missing"
    last = D.date.fromisoformat(json.load(open("state.json"))["days"][-1])
    more = (day - last).days
    for k in ("lear", "gbm"):
        O = np.load(f"all/{k}.npz")["O"]
        np.savez(f"all/{k}.npz", O=np.concatenate([O, np.full((more, 2, 1, 24), day.day + .1)]))
    trade = [0.] * 24; trade[3] = -1.; trade[18] = .88
    rec = dict(delivery=str(day), locked_at=f"{prev}T09:40:00Z",
               code=json.load(open("FROZEN.json"))["files"],
               forecast=dict(AT=[1.] * 24, BE=[2.] * 24), trades=dict(AT=trade, BE=trade))
    s = json.dumps(rec); open(f"ledger/{day}.json", "w").write(s)
    h = hashlib.sha256(s.encode()).hexdigest(); c = "ledger/chain.txt"
    p = open(c).read().split()[-1] if os.path.exists(c) else "0"
    link = hashlib.sha256((p + h).encode()).hexdigest()
    open(c, "a").write(f"{day} {rec['locked_at']} {h} {link}\\n")
else:
    one = dict(real=[5.] * 24, err=dict(DESK=1.), pnl=dict(DESK=2.))
    days = [f[:10] for f in os.listdir("ledger")]
    json.dump({d: dict(AT=one) for d in days}, open("settled.json", "w"))
'''
PANEL = f'''
import datetime as D, os
import numpy as np
D0 = "{D0}"
def rows(days, x, shape):
    out = np.full((len(days), *shape), np.nan, "f4")
    for i, d in enumerate(days):
        d = D.date(d.year, d.month, d.day)
        if os.path.exists(f"{{x}}/{{d - D.timedelta(1):%Y%m%d}}.npz"): out[i] = d.toordinal()
    return out
def weather(days): return rows(days, "wx", (2, 3)), rows(days, "wx", (4,))
def weather2(days): return rows(days, "ec", (2, 3))
'''
LOADER = """
def day(d):
    open(f"{x}/{d:%Y%m%d}.npz", "w").close()
"""
PANDAS = """
import datetime as D
def date_range(a, b): return [a + D.timedelta(i) for i in range((b - a).days + 1)]
"""
FAKES = {
    "live.py": LIVE,
    "panel.py": PANEL,
    "gfs.py": LOADER.replace("{x}", "wx"),
    "ecmwf.py": LOADER.replace("{x}", "ec"),
    "pandas.py": PANDAS,
    "RULES.md": "rules\n",
}


def fingerprint(desk: Path) -> None:
    names = [*FAKES, "FROZEN.json"]
    lines = [f"{hashlib.sha256((desk / n).read_bytes()).hexdigest()}  {n}\n" for n in names]
    (desk / "SHA256SUMS").write_text("".join(lines))


@pytest.fixture
def desk(tmp_path: Path) -> Path:
    desk = tmp_path / "desk"
    for folder in ("all", "data"):
        (desk / folder).mkdir(parents=True)
    for name, text in FAKES.items():
        (desk / name).write_text(text)
    frozen = {"panel.py": hashlib.sha256(PANEL.encode()).hexdigest()}
    (desk / "FROZEN.json").write_text(json.dumps({"files": frozen}))
    fingerprint(desk)
    last = DAY - timedelta(days=2)
    history = np.random.default_rng(1).normal(size=((last - date(2024, 10, 1)).days + 1, 2, 1, 24))
    for k in ("lear", "gbm"):
        np.savez(desk / f"all/{k}.npz", O=history)
    known = [D0 + timedelta(i) for i in range((last - D0).days + 1)]
    values = np.array([d.toordinal() for d in known], "f4")
    h = np.broadcast_to(values[:, None, None], (len(known), 2, 3))
    np.savez(desk / "data/wxfeat.npz", H=h, G=np.broadcast_to(values[:, None], (len(known), 4)))
    np.savez(desk / "data/wxec.npz", H=h)
    (desk / "data/ne50.json").write_text("{}")
    return desk


def git(cwd: Path, *args: str, when: datetime = MORNING) -> str:
    stamp = when.isoformat()
    env = {**os.environ, "GIT_COMMITTER_DATE": stamp, "GIT_AUTHOR_DATE": stamp}
    done = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


@pytest.fixture
def trail(tmp_path: Path, desk: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A seeded record with a bare repository as its GitHub, and commits dated in MORNING."""
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_NAME", "t")
        monkeypatch.setenv(f"GIT_{who}_EMAIL", "t@example.com")
        monkeypatch.setenv(f"GIT_{who}_DATE", MORNING.isoformat())
    git(tmp_path, "init", "-q", "--bare", "hub.git")
    trail = tmp_path / "trail"
    git(tmp_path, "init", "-q", "-b", pt.BRANCH, "trail")
    git(trail, "remote", "add", "origin", str(tmp_path / "hub.git"))
    pt.seed(trail, desk)
    assert pt.publish(trail, "seed", at(MORNING))
    return trail


def at(*times: datetime) -> Callable[[], datetime]:
    """A clock that shows each time once, then stays on the last."""
    left = list(times)
    return lambda: left.pop(0) if len(left) > 1 else left[0]


def lock(trail: Path, desk: Path, day: date = DAY) -> bool:
    now = datetime.combine(day - timedelta(days=1), MORNING.timetz())
    return pt.lock(trail, desk, at(now), lambda s: None)


def hub_files(trail: Path) -> list[str]:
    return git(trail.parent / "hub.git", "ls-tree", "-r", "--name-only", pt.BRANCH).split()


def test_a_day_is_locked_pushed_and_never_locked_twice(trail: Path, desk: Path) -> None:
    assert pt.plan(trail, at(MORNING)) == {"lock": True, "settle": False}
    assert lock(trail, desk)
    assert pt.publish(trail, "Lock", at(MORNING))
    assert f"ledger/{DAY}.json" in hub_files(trail)
    head = git(trail, "rev-parse", "HEAD")

    assert pt.plan(trail, at(MORNING)) == {"lock": False, "settle": False}
    (desk / "live.py").write_text("raise SystemExit('must not run again')")
    assert not lock(trail, desk)
    assert not pt.publish(trail, "Lock", at(MORNING))
    assert git(trail, "rev-parse", "HEAD") == head


def test_the_memory_comes_back_bit_for_bit_also_after_missed_days(trail: Path, desk: Path) -> None:
    lock(trail, desk)
    later = DAY + timedelta(days=9)  # more missed days than live.py can bridge by itself
    lock(trail, desk, later)
    memory = pt.restore(trail)
    base = np.load(desk / "all/lear.npz")["O"]
    history = memory["all/lear"]["O"]
    assert len(history) == (later - date(2024, 10, 1)).days + 1
    assert np.array_equal(history[: len(base)], base)
    assert (history[len(base) : len(base) + 2] == DAY.day + 0.1).all()
    assert (history[len(base) + 2 :] == later.day + 0.1).all()
    expected = [(D0 + timedelta(i)).toordinal() for i in range((later - D0).days + 1)]
    for file, name in (("data/wxfeat", "H"), ("data/wxfeat", "G"), ("data/wxec", "H")):
        rows = memory[file][name]
        assert rows.reshape(len(rows), -1)[:, 0].tolist() == expected
    # One day's file holds that day's rows, not the whole history.
    with np.load(trail / f"state/days/{DAY}.npz") as day_file:
        assert len(day_file["data/wxfeat:H"]) <= 5
        assert len(day_file["all/lear:O"]) == 2


def test_weather_that_cannot_be_fetched_again_does_not_erase_the_old_rows(
    trail: Path, desk: Path
) -> None:
    before = pt.restore(trail)["data/wxfeat"]["H"]
    now = at(MORNING)
    (desk / "gfs.py").write_text("def day(d): pass\n")
    fingerprint(desk)
    assert pt.lock(trail, desk, now, lambda s: None)
    after = pt.restore(trail)["data/wxfeat"]["H"]
    assert np.array_equal(after[: len(before)], before)


def test_a_failed_attempt_is_tried_again_from_a_clean_copy(
    trail: Path, desk: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    results = iter([1, 0])  # the first `live.py lock` fails after the weather step
    real = pt._python

    def flaky(work: Path, *args: str) -> int:
        if args[0] == "live.py" and next(results):
            (work / "all/lear.npz").write_bytes(b"half written")
            return 1
        return real(work, *args)

    monkeypatch.setattr(pt, "_python", flaky)
    waits: list[float] = []
    assert pt.lock(trail, desk, at(MORNING), waits.append)
    assert waits == [pt.RETRY]
    assert pt.verify(trail) == [DAY]


def test_no_lock_from_the_deadline_on(trail: Path, desk: Path) -> None:
    for hour in (10, 14):
        with pytest.raises(pt.TooLate):
            pt.lock(trail, desk, at(MORNING.replace(hour=hour, minute=0)))
    assert not (trail / "ledger").exists()


def test_attempts_stop_at_the_deadline(
    trail: Path, desk: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(pt, "_python", lambda work, *args: 1)
    clock = [MORNING]

    def sleep(seconds: float) -> None:
        clock[0] += timedelta(seconds=seconds)

    with pytest.raises(pt.TooLate):
        pt.lock(trail, desk, lambda: clock[0], sleep)
    assert clock[0] < pt.deadline(DAY)


def test_a_forecast_locked_in_time_but_pushed_late_stays_out(trail: Path, desk: Path) -> None:
    lock(trail, desk)
    with pytest.raises(pt.TooLate):
        pt.publish(trail, "Lock", at(pt.deadline(DAY)))
    assert f"ledger/{DAY}.json" not in hub_files(trail)
    # The deadline passes while the push keeps failing.
    git(trail, "remote", "set-url", "origin", str(trail.parent / "nowhere"))
    with pytest.raises(pt.TooLate):
        pt.publish(trail, "Lock", at(MORNING, pt.deadline(DAY)), lambda s: None)
    assert git(trail, "rev-list", "--count", "HEAD").strip() == "1"


def test_a_run_that_starts_early_waits_only_a_short_time(trail: Path, desk: Path) -> None:
    waits: list[float] = []
    night = MORNING.replace(hour=2)
    assert not pt.lock(trail, desk, at(night), waits.append)
    assert pt.plan(trail, at(night))["lock"] is False
    assert pt.lock(trail, desk, at(MORNING.replace(minute=0)), waits.append)
    assert waits == [17 * 60]


@pytest.fixture
def locked(trail: Path, desk: Path) -> Path:
    lock(trail, desk)
    pt.publish(trail, "Lock", at(MORNING))
    return trail


def test_the_guard_refuses_every_change_to_a_committed_file(locked: Path) -> None:
    state = f"state/days/{DAY}.npz"
    for name in (f"ledger/{DAY}.json", state, "state/base/all/lear.npz", "README.md"):
        original = (locked / name).read_bytes()
        for damage in (original + b" ", None):
            if damage is None:
                (locked / name).unlink()
            else:
                (locked / name).write_bytes(damage)
            with pytest.raises(pt.Refused):
                pt.publish(locked, "x", at(MORNING))
            (locked / name).write_bytes(original)
    assert not pt.publish(locked, "x", at(MORNING))  # everything back: nothing to say


def test_the_guard_refuses_files_that_do_not_belong(locked: Path) -> None:
    (locked / "ledger/notes.txt").write_text("hello")
    with pytest.raises(pt.Refused, match="does not belong"):
        pt.publish(locked, "x", at(MORNING))


def test_a_change_already_committed_to_the_branch_is_found(locked: Path) -> None:
    file = locked / f"ledger/{DAY}.json"
    original = file.read_bytes()
    file.write_bytes(original + b" ")
    git(locked, "commit", "-qam", "edit")
    file.write_bytes(original)
    git(locked, "commit", "-qam", "put it back: today's files look right again")
    pt.check_chain(locked)
    with pytest.raises(pt.Refused, match="changed or removed"):
        pt.verify(locked)


def test_a_forecast_committed_after_its_deadline_is_found(trail: Path, desk: Path) -> None:
    lock(trail, desk)
    git(trail, "add", "-A")
    git(trail, "commit", "-qm", "late", when=pt.deadline(DAY))
    with pytest.raises(pt.Refused, match="after its deadline"):
        pt.verify(trail)


def test_the_chain_ties_every_forecast_to_the_ones_before(trail: Path, desk: Path) -> None:
    days = [DAY, DAY + timedelta(days=1), DAY + timedelta(days=2)]
    for day in days:
        lock(trail, desk, day)
    assert pt.check_chain(trail) == days
    chain = trail / pt.CHAIN
    good = chain.read_text()
    first, second, third = good.splitlines(keepends=True)

    def edited(old: str, new: str) -> str:
        """Day two's file changed and its own hash in the chain made to fit."""
        file = trail / f"ledger/{days[1]}.json"
        file.write_text(file.read_text().replace(old, new))
        fields = second.split(" ")
        fields[2] = hashlib.sha256(file.read_bytes()).hexdigest()
        return first + " ".join(fields) + third

    for bad in (first + third, second + first + third, first + second, good[:-1], first + good):
        chain.write_text(bad)
        with pytest.raises(pt.Refused):
            pt.check_chain(trail)
    chain.write_text(edited("[1.0,", "[9.0,"))
    with pytest.raises(pt.Refused):
        pt.check_chain(trail)


def test_changed_or_unfrozen_code_does_not_run(trail: Path, desk: Path) -> None:
    (desk / "extra.py").write_text("")
    with pytest.raises(pt.Refused, match="without a fingerprint"):
        lock(trail, desk)
    (desk / "extra.py").unlink()
    (desk / "RULES.md").write_text("other rules\n")
    with pytest.raises(pt.Refused, match=r"RULES\.md"):
        lock(trail, desk)
    fingerprint(desk)
    (desk / "panel.py").write_text(PANEL + "# faster\n")
    fingerprint(desk)
    with pytest.raises(pt.Refused, match="after the freeze"):
        lock(trail, desk)
    sums = desk / "SHA256SUMS"
    sums.write_text("".join(x for x in sums.read_text().splitlines(True) if "FROZEN" not in x))
    with pytest.raises(pt.Refused, match="not frozen yet"):
        lock(trail, desk)


def test_a_day_is_scored_once_and_waits_for_missing_countries(locked: Path, desk: Path) -> None:
    same_day = datetime.combine(DAY, MORNING.timetz())
    assert pt.settle(locked, desk, at(MORNING)) == []  # tomorrow is not over
    assert pt.settle(locked, desk, at(same_day)) == []  # the fake has no price for BE
    assert pt.settle(locked, desk, at(same_day + pt.GIVE_UP)) == [DAY]
    entry = json.loads((locked / f"settled/{DAY}.json").read_text())
    assert entry["missing"] == ["BE"]
    assert entry["countries"] == {"AT": {"err": {"DESK": 1.0}, "pnl": {"DESK": 2.0}}}
    assert pt.publish(locked, "Settle", at(same_day + pt.GIVE_UP))
    assert pt.settle(locked, desk, at(same_day + pt.GIVE_UP)) == []


def test_power_holds_exactly_the_files_that_were_copied() -> None:
    sums = (ROOT / "power/SHA256SUMS").read_text().splitlines()
    names = [line.split("  ", 1)[1] for line in sums]
    assert {"live.py", "battery.py", "RULES.md"} <= set(names)
    assert {p.name for p in (ROOT / "power").glob("*.py")} <= set(names)
    for line in sums:
        digest, name = line.split("  ", 1)
        assert hashlib.sha256((ROOT / "power" / name).read_bytes()).hexdigest() == digest, name


def test_the_workflow_only_ever_names_its_own_branch() -> None:
    text = (ROOT / ".github/workflows/power.yml").read_text()
    code = "\n".join(line.split(" #")[0] for line in text.splitlines() if line.strip()[:1] != "#")
    assert "paper-trail" not in code and "secrets." not in code
    assert "refs/heads/power-trail" in code
    for line in code.splitlines():
        if "uses:" in line:
            assert len(line.split("@")[1].strip()) == 40, line  # pinned to a commit


def load(name: str, monkeypatch: pytest.MonkeyPatch, **stubs: Any) -> ModuleType:
    """A real file from power/ with its heavy imports replaced."""
    for heavy, stub in stubs.items():
        monkeypatch.setitem(sys.modules, heavy, stub)
    spec = importlib.util.spec_from_file_location(f"power_{name}", ROOT / f"power/{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_live_itself_refuses_from_the_same_deadline(monkeypatch: pytest.MonkeyPatch) -> None:
    ours = ("panel", "gfs", "ecmwf", "experts", "desk", "feats", "battery", "pandas", "requests")
    names = ("experts", "clean", "final", "published", "frame", "load")
    desk_names = {k: None for k in names}
    live = load("live", monkeypatch, **{k: SimpleNamespace(**desk_names) for k in ours})

    class Reached(Exception):
        pass

    def download() -> None:
        raise Reached

    monkeypatch.setattr(live, "ember", download)
    for clock, expected in (
        (pt.deadline(DAY) - timedelta(seconds=1), Reached),
        (pt.deadline(DAY), AssertionError),
    ):
        fake = SimpleNamespace(now=lambda tz, t=clock: t, combine=datetime.combine)
        times = SimpleNamespace(datetime=fake, date=date, timedelta=timedelta, UTC=UTC)
        times.time = type(pt.DEADLINE)
        monkeypatch.setattr(live, "D", times)
        with pytest.raises(expected):
            live.lock(str(DAY))


def test_the_battery_never_breaks_its_limits(monkeypatch: pytest.MonkeyPatch) -> None:
    numba = SimpleNamespace(njit=lambda **k: lambda f: f, int32=np.int32)
    battery = load("battery", monkeypatch, numba=numba)
    rng = np.random.default_rng(7)
    spiky = np.where(rng.random(24) < 0.2, 900.0, -400.0)
    traded = []
    for prices in (rng.normal(80, 60, 24), spiky, np.full(24, 50.0)):
        plan = battery.schedule(prices)
        assert pt.battery_fault([round(float(x), 3) for x in plan]) is None
        traded.append(float(abs(plan).sum()))
    assert traded[0] > 1 and traded[1] > 1 and traded[2] == 0


@pytest.mark.parametrize(
    ("hours", "fault"),
    [
        ({3: -1.5}, "MW"),
        ({3: 0.5}, "stored"),  # sells what it does not have
        ({1: -1, 2: -1, 3: -1}, "stored"),  # 2.8 MWh in a 2 MWh battery
        ({1: -1}, "not empty"),
        ({1: -1, 2: 0.88, 3: -1, 4: 0.88, 5: -1, 6: 0.88}, "cycle"),
        ({}, None),
        ({1: -1, 2: 0.88}, None),
    ],
)
def test_an_impossible_battery_plan_is_named(hours: dict[int, float], fault: str | None) -> None:
    found = pt.battery_fault([hours.get(h, 0.0) for h in range(24)])
    assert (found is None) if fault is None else (found is not None and fault in found)


def test_a_forecast_with_an_impossible_plan_is_not_recorded(trail: Path, desk: Path) -> None:
    (desk / "live.py").write_text(LIVE.replace("trade[18] = .88", "trade[18] = .99"))
    fingerprint(desk)
    with pytest.raises(pt.Refused, match="impossible battery plan"):
        lock(trail, desk)
    assert not (trail / "ledger").exists()


def test_seeding_never_replaces_a_record(trail: Path, desk: Path) -> None:
    with pytest.raises(pt.Refused, match="exists already"):
        pt.seed(trail, desk)
    assert gzip.decompress((trail / "state/base/data/ne50.json.gz").read_bytes()) == b"{}"
