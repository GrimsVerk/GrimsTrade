"""The power desk's record: append-only, chained, on time, and never locked twice.

Offline: the desk's downloads and models are replaced by a small fake desk (`FAKES`); the two
real files under test, `power/live.py` and `power/battery.py`, are loaded with their heavy
imports stubbed.
"""

import hashlib
import importlib.util
import json
import os
import re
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
NIGHT = datetime(2030, 1, 9, 3, 17, tzinfo=UTC)  # the job starts
MORNING = datetime(2030, 1, 9, 7, 50, tzinfo=UTC)  # the forecast is made
D0 = DAY - timedelta(days=20)  # the fake weather caches start here

LIVE = '''
"""Fake desk: writes what live.py writes, with made-up numbers."""
import datetime as D, hashlib, json, os, sys
import numpy as np, pandas as pd, panel

if sys.argv[1] == "fetch":
    open("data/prices/x.npz", "w").close()
elif sys.argv[1] == "lock":
    assert os.path.exists("data/prices/x.npz"), "no prices"
    day = D.date.fromisoformat(sys.argv[2]); prev = day - D.timedelta(1)
    assert os.path.exists(f"wx/{prev:%Y%m%d}.npz"), "no weather"
    n = (day - D.date.fromisoformat(panel.D0)).days + 1
    panel.tables(pd.date_range(D.date.fromisoformat(panel.D0), day), new=n - 5)
    for f in panel.WX.values():
        assert len(np.load(f)["H"]) == n, "weather rows are missing"
    last = D.date.fromisoformat(json.load(open("state.json"))["days"][-1])
    more = (day - last).days
    for k in ("lear", "gbm"):
        O = np.load(f"all/{k}.npz")["O"]
        np.savez(f"all/{k}.npz", O=np.concatenate([O, np.full((more, 2, 1, 24), day.day + .1)]))
    trade = [0.] * 24; trade[3] = -1.; trade[18] = .88
    rec = dict(delivery=str(day), locked_at=f"{prev}T07:50:00Z",
               code=json.load(open("FROZEN.json"))["files"],
               lock_by=dict(AT=f"{prev}T10:00:00Z", CH=f"{prev}T08:50:00Z"),
               forecast=dict(AT=[1.] * 24, CH=[2.] * 24), trades=dict(AT=trade, CH=trade))
    s = json.dumps(rec); open(f"ledger/{day}.json", "w").write(s)
    h = hashlib.sha256(s.encode()).hexdigest(); c = "ledger/chain.txt"
    p = open(c).read().split()[-1] if os.path.exists(c) else "0"
    link = hashlib.sha256((p + h).encode()).hexdigest()
    open(c, "a").write(f"{day} {rec['locked_at']} {h} {link}\\n")
else:
    one = dict(err=dict(DESK=1.0449), pnl=dict(DESK=2.4321))
    days = [f[:10] for f in os.listdir("ledger")]
    json.dump({d: dict(AT=one, CH=one) for d in days}, open("settled.json", "w"))
'''
PANEL = f'''
import datetime as D, os
import numpy as np
D0 = "{D0}"
WX = dict(wx="data/wxfeat.npz", ec="data/wxec.npz")
def tables(days, new=None):
    for x, f in WX.items():
        old = np.load(f)["H"][:new]
        out = np.full((len(days), 2, 3), np.nan, "f4"); out[: len(old)] = old
        for i in range(len(old), len(days)):
            if os.path.exists(f"{{x}}/{{days[i] - D.timedelta(1):%Y%m%d}}.npz"):
                out[i] = days[i].toordinal()
        np.savez(f, H=out)
'''
LOADER = """
def ready(d): return True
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
    names = [*FAKES, "FROZEN.json", "SEALED.json"]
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
    (desk / "SEALED.json").write_text("{}")
    fingerprint(desk)
    last = DAY - timedelta(days=2)
    history = np.random.default_rng(1).normal(size=((last - date(2024, 10, 1)).days + 1, 2, 1, 24))
    for k in ("lear", "gbm"):
        np.savez(desk / f"all/{k}.npz", O=history)
    known = [D0 + timedelta(i) for i in range((last - D0).days + 1)]
    values = np.array([d.toordinal() for d in known], "f4")
    h = np.broadcast_to(values[:, None, None], (len(known), 2, 3))
    for name in ("wxfeat", "wxec"):
        np.savez(desk / f"data/{name}.npz", H=h)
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
    now = datetime.combine(day - timedelta(days=1), NIGHT.timetz())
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
    for file in ("data/wxfeat", "data/wxec"):
        rows = memory[file]["H"]
        assert rows.reshape(len(rows), -1)[:, 0].tolist() == expected
    # One day's file holds that day's rows, not the whole history.
    with np.load(trail / f"state/days/{DAY}.npz") as day_file:
        assert len(day_file["data/wxfeat:H"]) <= 5
        assert len(day_file["all/lear:O"]) == 2


def test_weather_that_cannot_be_fetched_again_does_not_erase_the_old_rows(
    trail: Path, desk: Path
) -> None:
    before = pt.restore(trail)["data/wxfeat"]["H"]
    now = at(NIGHT)
    old = "    if d.day == 9:"  # only the run of the night before the lock can be had
    (desk / "gfs.py").write_text(LOADER.replace("{x}", "wx").replace("    open", f"{old} open"))
    fingerprint(desk)
    assert pt.lock(trail, desk, now, lambda s: None)
    after = pt.restore(trail)["data/wxfeat"]["H"]
    assert np.array_equal(after[: len(before)], before)


def test_a_failed_attempt_is_tried_again_from_a_clean_copy(
    trail: Path, desk: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    results = iter([1, 0, 1, 0])  # the first try of `fetch` and the first of `lock` fail
    real = pt._python

    def flaky(work: Path, *args: str, limit: float | None = None) -> int:
        if args[0] == "live.py" and next(results):
            (work / "all/lear.npz").write_bytes(b"half written")
            return 1
        return real(work, *args, limit=limit)

    monkeypatch.setattr(pt, "_python", flaky)
    waits: list[float] = []
    assert pt.lock(trail, desk, at(NIGHT), waits.append)
    assert waits == [pt.RETRY, pt.RETRY]
    assert pt.verify(trail) == [DAY]


def test_no_lock_from_the_deadline_on(trail: Path, desk: Path) -> None:
    for hour in (10, 14):
        with pytest.raises(pt.TooLate):
            pt.lock(trail, desk, at(MORNING.replace(hour=hour, minute=0)))
    assert not (trail / "ledger").exists()


def test_attempts_stop_at_the_deadline(
    trail: Path, desk: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    limits: list[float] = []

    def fails(work: Path, *args: str, limit: float) -> int:
        limits.append(limit)
        return 1

    monkeypatch.setattr(pt, "_python", fails)
    clock = [NIGHT]

    def sleep(seconds: float) -> None:
        clock[0] += timedelta(seconds=seconds)

    with pytest.raises(pt.TooLate):
        pt.lock(trail, desk, lambda: clock[0], sleep)
    assert clock[0] < pt.deadline(DAY)
    # No step may run past the deadline either, however long it hangs.
    assert limits[0] == (pt.deadline(DAY) - NIGHT).total_seconds() and min(limits) > 0


def test_a_step_that_hangs_is_stopped(tmp_path: Path) -> None:
    assert pt._python(tmp_path, "-c", "import time; time.sleep(60)", limit=0.2) == 1


def test_the_deadline_follows_the_summer_clock() -> None:
    """12:00 in Brussels is 11:00 UTC in winter and 10:00 in summer, from 28 March 2027 on."""
    for day, expected in (
        (date(2027, 1, 15), "10:00"),
        (date(2027, 3, 28), "10:00"),  # sold on the last winter day
        (date(2027, 3, 29), "09:50"),
        (date(2027, 10, 31), "09:50"),
        (date(2027, 11, 1), "10:00"),
    ):
        assert f"{pt.deadline(day):%H:%M}" == expected, day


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


def test_a_start_too_early_for_githubs_job_limit_stops_at_once(trail: Path, desk: Path) -> None:
    evening, too_early = NIGHT - timedelta(hours=6), NIGHT.replace(hour=2, minute=59)
    for start in (evening, too_early):
        assert pt.plan(trail, at(start))["lock"] is False
    waits: list[float] = []
    assert not pt.lock(trail, desk, at(too_early), waits.append)
    assert not waits
    assert pt.plan(trail, at(NIGHT.replace(minute=0)))["lock"] is True
    # From the earliest start to the end of the patience with the weather, plus an hour of work,
    # stays inside the job's time limit in the workflow.
    from grimstrade import power_weather

    text = (ROOT / ".github/workflows/power.yml").read_text()
    limit = max(int(line.split(":")[1]) for line in text.splitlines() if "timeout-minutes" in line)
    longest = (power_weather.PATIENCE.hour + 0.5 - pt.EARLIEST.hour) * 60 + 10
    assert longest <= limit <= 360


def test_the_workflow_starts_often_and_lets_the_same_hours_through_as_the_keeper() -> None:
    text = (ROOT / ".github/workflows/power.yml").read_text()
    assert '- cron: "17 * * * *"' in text
    first, end = re.search(r'"\$hour" -ge (\d+) \] && \[ "\$hour" -lt (\d+) \]', text).groups()  # type: ignore[union-attr]
    assert (int(first), int(end)) == (pt.EARLIEST.hour, pt.DEADLINE.hour)


@pytest.mark.parametrize(
    ("start", "waited", "go"),
    [
        ("21:59", 0, "no"),
        ("22:00", 5 * 3600 + 60, "yes"),
        ("02:59", 120, "yes"),
        ("03:00", 0, "yes"),
        ("09:59", 0, "yes"),
        ("10:00", 0, "no"),
    ],
)
def test_a_start_in_the_evening_waits_for_the_night(
    tmp_path: Path, start: str, waited: int, go: str
) -> None:
    """Runs the workflow's own lines with a pretend clock."""
    text = (ROOT / ".github/workflows/power.yml").read_text()
    script = text.split("        run: |\n", 1)[1].split("\n\n", 1)[0]
    limit = int(text.split("timeout-minutes: ", 1)[1].split()[0])
    hour, minute = map(int, start.split(":"))
    fakes = f"""T={(hour * 60 + minute) * 60 + 86400 * 20000}
date() {{ command date -u -d "@$T" "${{@: -1}}"; }}
sleep() {{ T=$((T + $1)); echo "$1" > slept; }}
"""
    env = {"PATH": os.environ["PATH"], "GITHUB_OUTPUT": "out"}
    subprocess.run(["bash", "-ec", fakes + script], cwd=tmp_path, env=env, check=True)
    assert (tmp_path / "out").read_text() == f"go={go}\n"
    slept = tmp_path / "slept"
    assert (int(slept.read_text()) if slept.exists() else 0) == waited
    assert waited < limit * 60 - 300


def waiting(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, start: datetime, ready: dict[str, datetime]
) -> tuple[list[str], datetime]:
    """`power_weather.wait` for DAY with each model out at its own time. Returns what came, when."""
    from grimstrade import power_weather

    clock = [start]

    def sleep(seconds: float) -> None:
        clock[0] += timedelta(seconds=seconds)
        assert clock[0] < start + timedelta(days=1), "waits for ever"

    def loader(name: str, folder: str) -> SimpleNamespace:
        def is_out(run: date) -> bool:
            if clock[0].minute % 7 == 3:
                raise OSError("lost connection")
            return clock[0] >= ready[name]

        def fetch(run: date) -> None:
            assert run == DAY - timedelta(days=1)
            (tmp_path / folder / f"{run:%Y%m%d}.npz").touch()

        (tmp_path / folder).mkdir(exist_ok=True)
        return SimpleNamespace(ready=is_out, day=fetch)

    for folder, name in power_weather.MODELS.items():
        monkeypatch.setitem(sys.modules, name, loader(name, folder))
    monkeypatch.chdir(tmp_path)
    return power_weather.wait(DAY, lambda: clock[0], sleep), clock[0]


def test_the_wait_ends_when_both_weather_models_are_out(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    out = {"gfs": NIGHT.replace(hour=4), "ecmwf": NIGHT.replace(hour=7, minute=34)}
    came, when = waiting(monkeypatch, tmp_path, NIGHT, out)
    assert came == ["gfs", "ecmwf"]
    assert out["ecmwf"] <= when <= out["ecmwf"] + timedelta(minutes=1)


def test_after_a_while_one_weather_model_is_enough_but_never_none(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from grimstrade.power_weather import PATIENCE

    never = NIGHT + timedelta(days=9)
    patience = datetime.combine(NIGHT.date(), PATIENCE, UTC)
    came, when = waiting(monkeypatch, tmp_path, NIGHT, {"gfs": NIGHT, "ecmwf": never})
    assert came == ["gfs"] and timedelta(0) <= when - patience <= timedelta(minutes=1)
    (tmp_path / "late").mkdir()
    out = {"gfs": patience + timedelta(minutes=20), "ecmwf": never}
    came, when = waiting(monkeypatch, tmp_path / "late", NIGHT, out)
    assert came == ["gfs"] and when >= out["gfs"]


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
    for name, why in (("SEALED", "sealed test comes before"), ("FROZEN", "not frozen yet")):
        kept = [x for x in sums.read_text().splitlines(True) if name not in x]
        sums.write_text("".join(kept))
        with pytest.raises(pt.Refused, match="without a fingerprint"):
            lock(trail, desk)
        (desk / f"{name}.json").unlink()
        with pytest.raises(pt.Refused, match=why):
            lock(trail, desk)


def test_a_day_is_scored_once_and_waits_for_missing_zones(locked: Path, desk: Path) -> None:
    same_day = datetime.combine(DAY, MORNING.timetz())
    (desk / "live.py").write_text(LIVE.replace("dict(AT=one, CH=one)", "dict(AT=one)"))
    fingerprint(desk)
    assert pt.settle(locked, desk, at(MORNING)) == []  # tomorrow is not over
    assert pt.settle(locked, desk, at(same_day)) == []  # no price for CH yet
    assert pt.settle(locked, desk, at(same_day + pt.GIVE_UP)) == [DAY]
    entry = json.loads((locked / f"settled/{DAY}.json").read_text())
    assert entry["missing"] == ["CH"] and entry["late"] == []
    assert entry["zones"] == {"AT": {"err": {"DESK": 1.0}, "pnl": {"DESK": 2.0}}}
    assert pt.publish(locked, "Settle", at(same_day + pt.GIVE_UP))
    assert pt.settle(locked, desk, at(same_day + pt.GIVE_UP)) == []


def test_a_zone_whose_auction_was_closing_is_named_late_and_not_scored(
    trail: Path, desk: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lock(trail, desk)
    committed = MORNING.replace(hour=8, minute=55)  # Switzerland's last moment was 08:50
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_DATE", committed.isoformat())
    pt.publish(trail, "Lock", at(committed))
    assert pt.settle(trail, desk, at(MORNING + timedelta(days=1))) == [DAY]
    entry = json.loads((trail / f"settled/{DAY}.json").read_text())
    assert entry["late"] == ["CH"] and list(entry["zones"]) == ["AT"]


def test_power_holds_exactly_the_files_that_were_copied() -> None:
    sums = (ROOT / "power/SHA256SUMS").read_text().splitlines()
    names = [line.split("  ", 1)[1] for line in sums]
    assert {"live.py", "entsoe.py", "masks.json", "RULES.md"} <= set(names)
    assert {p.name for g in ("*.py", "*.json") for p in (ROOT / "power").glob(g)} <= set(names)
    for line in sums:
        digest, name = line.split("  ", 1)
        assert hashlib.sha256((ROOT / "power" / name).read_bytes()).hexdigest() == digest, name


def test_the_workflow_only_ever_names_its_own_branch() -> None:
    text = (ROOT / ".github/workflows/power.yml").read_text()
    code = "\n".join(line.split(" #")[0] for line in text.splitlines() if line.strip()[:1] != "#")
    assert "paper-trail" not in code
    # One secret, the price key, and only as an environment variable of the steps that need it.
    uses = [line.strip() for line in code.splitlines() if "secrets." in line]
    assert uses == ["ENTSOE_TOKEN: ${{ secrets.ENTSOE_TOKEN }}"] * 2
    assert "refs/heads/power-trail" in code
    for line in code.splitlines():
        if "uses:" in line:
            assert len(line.split("@")[1].strip()) == 40, line  # pinned to a commit


PARTS = ("forecast", "trades", "rivals")


def load(name: str, monkeypatch: pytest.MonkeyPatch, **stubs: Any) -> ModuleType:
    """A real file from power/ with its heavy imports replaced."""
    for heavy, stub in stubs.items():
        monkeypatch.setitem(sys.modules, heavy, stub)
    spec = importlib.util.spec_from_file_location(f"power_{name}", ROOT / f"power/{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_last_step_in_parts_equals_the_last_step_in_one_go(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The refits do not depend on each other, so long runs share them out. The trees are replaced
    by something that still depends on every training row, every input and the seed."""

    class Data:
        def __init__(self, x: Any, y: Any, weight: Any, **more: Any) -> None:
            self.x, self.y, self.weight = x, y, weight

    def train(settings: dict[str, Any], data: Data, trees: int) -> SimpleNamespace:
        level = float((data.y * data.weight).sum() / data.weight.sum()) + settings["seed"] / 100

        def predict(x: Any, **more: Any) -> Any:
            return level + 0.01 * np.nan_to_num(x).sum(1) / (1 + abs(np.nan_to_num(x)).max())

        return SimpleNamespace(predict=predict)

    stub = SimpleNamespace(Dataset=Data, train=train)
    stack = load("stack", monkeypatch, lightgbm=stub)
    r, days, zones, start = np.random.default_rng(0), 110, 3, 10
    prices = r.normal(50, 20, (start + days, zones, 24))
    inputs = {
        "P": prices,
        "Pf": prices,
        "W": r.normal(0, 1, (start + days, zones, 3, 24)),
        "nb": [[1, 2], [0], [0, 1]],
        "dow": np.arange(start + days) % 7,
        "hol": np.zeros((start + days, zones)),
    }
    members = prices[start:] + r.normal(0, 5, (4, days, zones, 24))
    mix = members.mean(0)
    whole = stack.run(members, inputs, start, mix)
    assert not np.allclose(whole[60:], mix[60:]) and np.array_equal(whole[:60], mix[:60])
    parts = [stack.run(members, inputs, start, mix, part=(q, 3)) for q in range(3)]
    made = np.stack([np.isfinite(x).all((1, 2)) for x in parts])
    assert (made[:, :60].all()) and (made[:, 60:].sum(0) == 1).all()  # each day once
    joined = parts[0].copy()
    for x in parts[1:]:
        joined = np.where(np.isfinite(joined), joined, x)
    assert np.array_equal(joined, whole)


def test_live_itself_refuses_from_the_same_deadline(monkeypatch: pytest.MonkeyPatch) -> None:
    live = load("live", monkeypatch, zones=load("zones", monkeypatch))

    class Reached(Exception):
        pass

    def fetch(day: str) -> None:
        raise Reached

    monkeypatch.setattr(live, "fetch", fetch)
    monkeypatch.setattr(live, "now", lambda: pt.deadline(DAY) - timedelta(minutes=1))
    with pytest.raises(AssertionError, match="sealed test"):
        live.lock(str(DAY))
    monkeypatch.setattr(live, "opened", lambda: None)
    with pytest.raises(Reached):
        live.lock(str(DAY))
    monkeypatch.setattr(live, "now", lambda: pt.deadline(DAY))
    with pytest.raises(AssertionError, match="too late"):
        live.lock(str(DAY))


def test_live_asks_again_only_for_zones_that_still_lack_prices(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The night's first load may take an hour. Before the forecast nothing of it is asked twice,
    and a price server that fails then does not cost the night."""
    zones = load("zones", monkeypatch)
    there = set(zones.ZONES) - {"CH"}
    calls: list[Any] = []
    broken = False

    class EntsoeError(Exception):
        pass

    def fake_load(first: date, last: date, zones: Any = None, **_: Any) -> None:
        calls.append(zones)
        if zones and broken:
            there.update(zones[:-1])
            raise EntsoeError("down")
        there.update(zones or ())

    def table(first: date, last: date, **_: Any) -> tuple[Any, None]:
        return np.array([[[1.0 if z in there else np.nan] * 24 for z in zones.ZONES]]), None

    fake = SimpleNamespace(load=fake_load, table=table, EntsoeError=EntsoeError, hide=str)
    live = load("live", monkeypatch, zones=zones, entsoe=fake)
    assert set(live.fetch(str(DAY))) == set(zones.ZONES)
    assert calls == [None, ["CH"]]
    assert set(live.fetch(str(DAY))) == set(zones.ZONES)
    assert calls == [None, ["CH"], None]

    broken = True
    there -= {"AT", "NL"}  # AT comes back before the server fails
    assert set(live.fetch(str(DAY))) == set(zones.ZONES) - {"NL"}
    monkeypatch.setattr(fake, "table", lambda *a, **k: (np.full((1, 43, 24), np.nan), None))
    with pytest.raises(EntsoeError):
        live.fetch(str(DAY))


def test_the_packages_are_the_ones_the_models_were_tested_with() -> None:
    """Without pyarrow, pandas hands the dates over in a form the forecasters refuse to read. No
    file imports it, so a list made from the imports leaves it out: the first night failed on it."""
    text = (ROOT / "power/requirements.txt").read_text()
    for package in ("pyarrow==27.0.0", "pandas==3.0.5", "numpy==2.5.3"):
        assert f"\n{package} " in text


def test_live_leaves_out_each_zone_from_its_own_closing_time_on(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    live = load("live", monkeypatch, zones=load("zones", monkeypatch))
    monkeypatch.chdir(tmp_path)
    for name in ("FROZEN.json", "SEALED.json"):
        (tmp_path / name).write_text('{"files": {}}')
    monkeypatch.setattr(live, "fetch", lambda day: ["DE", "CH", "MK"])
    summer = date(2030, 7, 10)

    def forecast(day: str, have: list[str], folder: str) -> dict[str, Any]:
        by = {z: f"{live.lock_by(z, summer):%Y-%m-%dT%H:%M:%SZ}" for z in have}
        return {"lock_by": by, "skipped": [], **{k: dict.fromkeys(have, 0) for k in PARTS}}

    monkeypatch.setattr(live, "forecast", forecast)
    for hour, minute, zones in ((7, 45, "DE CH MK"), (7, 55, "DE CH"), (9, 30, "DE")):
        moment = datetime(2030, 7, 9, hour, minute, tzinfo=UTC)
        monkeypatch.setattr(live, "now", lambda t=moment: t)
        live.lock(str(summer))
        file = tmp_path / f"ledger/{summer}.json"
        record = json.loads(file.read_text())
        for part in (*PARTS, "lock_by"):
            assert record[part].keys() == set(zones.split())
        assert set(record["late"]) == {"DE", "CH", "MK"} - set(zones.split())
        file.unlink()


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
