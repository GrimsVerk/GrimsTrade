"""The power desk's keeper: runs the desk in `power/` and writes its record, append-only.

The desk forecasts Europe's day-ahead power prices and plans a paper battery (`power/README.md`).
Its files are fingerprinted, so everything about the record lives here instead. Paper only.

The record is the `power-trail` branch, checked out in a folder of its own:

- `ledger/DAY.json`: the forecast, battery plan and rival forecasts for delivery day DAY, exactly
  as `live.py lock` wrote them. `ledger/chain.txt`: one line per lock, `DAY TIME FILEHASH LINK`,
  where LINK = sha256(previous LINK + FILEHASH).
- `settled/DAY.json`: errors and paper profit per price zone once the real prices are out. A zone
  whose own auction was about to close when the forecast was committed is named as late, not
  scored.
- `state/base/`: what the models remember, as it was on the first day; `state/days/DAY.npz`: only
  the rows that DAY's lock added or changed (about 0.1 MB). Base plus days gives back the arrays
  bit for bit, so the branch grows by one small file a day, not by a copy of everything.

Nothing on the branch may change once committed, except that `ledger/chain.txt` grows. `verify`
checks that over the branch's whole history, and `publish` refuses to commit or push anything
else. A forecast is pushed before its deadline or not at all: the time GitHub received the push is
the proof that it came before the auction.

One night: any start from EARLIEST on fetches the prices, waits for the weather (out at 07:34 UTC),
forecasts and pushes before 08:00. GitHub ends a job after 6 hours, so an earlier start stops at
once and leaves the night to the next one; the workflow starts every hour, and a start from 22:00
on waits for EARLIEST in a small job of its own.

    python -m grimstrade.power_trail COMMAND --trail power-trail

`plan`, `verify` and `publish` need only the standard library; `seed`, `lock` and `settle`
need the desk's packages (`power/requirements.txt`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Iterable, Sequence
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock
from pathlib import Path
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

from grimstrade import ledger

if TYPE_CHECKING:
    import numpy as np
    from numpy.typing import NDArray

    Arrays = dict[str, dict[str, NDArray[np.generic]]]  # file ("all/lear") -> name in it -> array

BRANCH = "power-trail"
CHAIN = "ledger/chain.txt"
ALLOWED = re.compile(
    r"README\.md|ledger/chain\.txt|(ledger|settled)/\d{4}-\d\d-\d\d\.json"
    r"|state/base/(all|data)/\w+\.npz|state/base/base\.json"
    r"|state/days/\d{4}-\d\d-\d\d\.npz"
)
DEADLINE = clock(10)  # UTC on the day before delivery, at the latest
AUCTION = clock(12)  # Brussels time: the common European auction closes (10:00 UTC in summer)
MARGIN = timedelta(minutes=10)
EARLIEST = clock(3)  # UTC. An earlier start would meet GitHub's 6-hour limit before it is done
RETRY = 90  # seconds between attempts: a price server or a download that failed
FROZEN, SEALED = "FROZEN.json", "SEALED.json"
GIVE_UP = timedelta(days=7)  # then a day is settled without the zones still missing
WEATHER = ("data/wxfeat", "data/wxec")
BATTERY_MWH, BATTERY_MW, LEG = 2.0, 1.0, 0.88**0.5  # power/battery.py: 88% there and back
ROUNDING = 0.02  # MWh: 24 hourly amounts, each rounded to 0.001

Clock = Callable[[], datetime]


class PowerError(Exception):
    pass


class Refused(PowerError):
    """The record or the desk's code is not what it should be. A person must look."""


class TooLate(PowerError):
    """The auction may be closed: nothing is locked or pushed for that day any more."""


def utcnow() -> datetime:
    return datetime.now(UTC)


def deadline(day: date) -> datetime:
    """No forecast for delivery day `day` is locked or pushed from this moment on."""
    before = day - timedelta(days=1)
    auction = datetime.combine(before, AUCTION, ZoneInfo("Europe/Brussels")).astimezone(UTC)
    return min(datetime.combine(before, DEADLINE, UTC), auction - MARGIN)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _git(cwd: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-c", "core.quotepath=off", *args], cwd=cwd, capture_output=True, text=True
    )
    if done.returncode:
        raise PowerError(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout


def _days(folder: Path, suffix: str = ".json") -> list[date]:
    found = folder.glob("????-??-??" + suffix)
    return sorted(date.fromisoformat(p.name.removesuffix(suffix)) for p in found)


# The record: append-only, chained, on time.


def check_chain(trail: Path) -> list[date]:
    """The locked days in order. Raises Refused unless every forecast file matches its line in the
    chain, each line links to the one before, and each lock was made before its deadline."""
    path = trail / CHAIN
    text = path.read_text() if path.exists() else ""
    if text and not text.endswith("\n"):
        raise Refused(f"{CHAIN}: the last line is cut short")
    link = "0"
    days: list[date] = []
    for n, line in enumerate(text.splitlines(), 1):
        fields = line.split(" ")
        if len(fields) != 4:
            raise Refused(f"{CHAIN} line {n}: not four fields")
        name, locked_at, digest, linked = fields
        day = date.fromisoformat(name)
        file = trail / "ledger" / f"{name}.json"
        if not file.is_file():
            raise Refused(f"{CHAIN} line {n}: ledger/{name}.json is missing")
        content = file.read_bytes()
        if _sha(content) != digest:
            raise Refused(f"ledger/{name}.json is not the file that was locked")
        link = _sha((link + digest).encode())
        if link != linked:
            raise Refused(f"{CHAIN} line {n}: does not follow from the line before")
        record = json.loads(content)
        if (record["delivery"], record["locked_at"]) != (name, locked_at):
            raise Refused(f"ledger/{name}.json: day or time differs from {CHAIN}")
        if ledger.parse_time(locked_at) >= deadline(day):
            raise Refused(f"ledger/{name}.json was locked after the deadline")
        if days and day <= days[-1]:
            raise Refused(f"{CHAIN} line {n}: {name} does not come after {days[-1]}")
        days.append(day)
    if days != _days(trail / "ledger"):
        raise Refused(f"ledger/ holds a forecast that is not in {CHAIN}")
    return days


def check_history(trail: Path) -> None:
    """Raise Refused if any commit on the branch changed or removed a file (the chain may grow),
    holds a file that does not belong, or brought a forecast after its deadline."""
    if _git(trail, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise Refused("a shallow clone: the branch's whole history is needed to check it")
    try:
        _git(trail, "rev-parse", "--verify", "-q", "HEAD")
    except PowerError:
        return  # a new branch without a commit yet
    try:
        ledger.check_append_only(trail / CHAIN)
    except ledger.LedgerTampered as e:
        raise Refused(str(e)) from e
    log = _git(trail, "log", "-m", "--root", "--no-renames", "--name-status", "--format=%x01%ct")
    for commit in log.split("\x01")[1:]:
        stamp, *changes = [line for line in commit.splitlines() if line]
        made = datetime.fromtimestamp(int(stamp), UTC)
        for change in changes:
            status, name = change.split("\t")
            _allow(status, name)
            if status == "A" and (found := re.fullmatch(r"ledger/([\d-]+)\.json", name)):
                day = date.fromisoformat(found[1])
                if made >= deadline(day):
                    raise Refused(f"{name} was committed after its deadline ({made})")


def _allow(status: str, name: str) -> None:
    if not ALLOWED.fullmatch(name):
        raise Refused(f"{name} does not belong on {BRANCH}")
    if status != "A" and not (status == "M" and name == CHAIN):
        raise Refused(f"{name} was changed or removed after it was committed ({status})")


def check_new(trail: Path) -> list[str]:
    """Stage everything in the working folder and return the new paths. Raises Refused if that
    would change or remove anything committed, or add a file that does not belong."""
    _git(trail, "add", "-A", "--force")
    paths = []
    for line in _git(trail, "diff", "--cached", "--no-renames", "--name-status").splitlines():
        status, name = line.split("\t")
        _allow(status, name)
        if (trail / name).is_symlink():
            raise Refused(f"{name} is a link")
        paths.append(name)
    return paths


def verify(trail: Path) -> list[date]:
    check_history(trail)
    return check_chain(trail)


def publish(
    trail: Path,
    message: str,
    now: Clock = utcnow,
    sleep: Callable[[float], None] = time.sleep,
    push: bool = True,
) -> bool:
    """Commit what is new and push it. False if there was nothing new. A new forecast is refused
    from its deadline on, also between two attempts to push."""
    new = check_new(trail)  # before the history check: it reads the chain on disk
    verify(trail)
    if not new:
        return False
    due = [deadline(date.fromisoformat(Path(p).stem)) for p in new if p.startswith("ledger/2")]

    def on_time() -> None:
        if due and now() >= min(due):
            raise TooLate("the deadline has passed: this forecast stays out of the record")

    on_time()
    _git(trail, "commit", "-q", "-m", message)
    if not push:
        return True
    for wait in (2, 4, 8, 16, 0):
        try:
            _git(trail, "push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}")
            return True
        except PowerError as e:
            failed = e
        sleep(wait)
        try:
            on_time()
        except TooLate:
            _git(trail, "reset", "-q", "--soft", "HEAD~1")
            raise
    raise failed


# The desk's code: exactly the files that were frozen.


def check_code(desk: Path) -> list[str]:
    """The fingerprinted files' names. Raises Refused unless each matches SHA256SUMS, nothing was
    added, the models' own freeze (FROZEN.json) exists and agrees, and the sealed test is done:
    the live desk reads prices of the sealed year, so not one live day may come before it."""
    sums = {}
    for line in (desk / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        sums[name] = digest
    extra = sorted({p.name for g in ("*.py", "*.json") for p in desk.glob(g)} - sums.keys())
    if extra:
        raise Refused(f"power/ holds files without a fingerprint: {extra}")
    for name, digest in sums.items():
        if not (desk / name).is_file() or _sha((desk / name).read_bytes()) != digest:
            raise Refused(f"power/{name} is not the file that was copied from the desk")
    if FROZEN not in sums:
        raise Refused(f"power/{FROZEN} is missing: the models are not frozen yet")
    if SEALED not in sums:
        raise Refused(f"power/{SEALED} is missing: the sealed test comes before the first live day")
    frozen = json.loads((desk / FROZEN).read_text())["files"]
    changed = sorted(name for name, digest in frozen.items() if sums.get(name) != digest)
    if changed:
        raise Refused(f"changed after the freeze: {changed}")
    return list(sums)


# The models' memory: one base, then one small file a day.


def _load(path: Path) -> dict[str, NDArray[np.generic]]:
    import numpy as np

    with np.load(path) as z:
        return {k: z[k] for k in z.files}


def _save(path: Path, arrays: dict[str, Any]) -> None:
    import numpy as np

    if path.exists():
        raise Refused(f"{path.name} exists already")
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)


def delta(
    before: NDArray[np.generic], after: NDArray[np.generic], keep: bool = False
) -> tuple[NDArray[np.intp], NDArray[np.generic]]:
    """Which rows (days) `after` adds or changes, and those rows. `keep`: an old row that lost
    numbers (a weather file that could not be fetched again) is not a change: the old row stays."""
    import numpy as np

    if after.shape[1:] != before.shape[1:] or after.dtype != before.dtype or len(after) == 0:
        raise Refused(f"the models' memory changed shape: {before.shape} to {after.shape}")
    rows = []
    for i in range(len(after)):
        if i < len(before):
            if np.array_equal(before[i], after[i], equal_nan=True):
                continue
            if keep and np.isfinite(after[i]).sum() < np.isfinite(before[i]).sum():
                continue
        rows.append(i)
    index = np.array(rows, dtype=np.intp)
    return index, after[index]


def restore(trail: Path) -> Arrays:
    """The models' memory as the last lock left it."""
    import numpy as np

    base = trail / "state/base"
    arrays: Arrays = {
        p.relative_to(base).with_suffix("").as_posix(): _load(p)
        for p in sorted(base.glob("*/*.npz"))
    }
    if not arrays:
        raise Refused(f"no state/base on {BRANCH}: seed it first")
    for path in sorted((trail / "state/days").glob("*.npz")):
        rows = _load(path)
        for file, inside in arrays.items():
            for name, old in inside.items():
                index, new = rows[f"{file}:{name}:i"], rows[f"{file}:{name}"]
                size = max(len(old), int(index.max()) + 1 if len(index) else 0)
                grown = np.empty((size, *old.shape[1:]), old.dtype)
                grown[: len(old)] = old
                grown[index] = new
                if set(range(len(old), size)) - set(index.tolist()):
                    raise Refused(f"{path.name}: {file} skips days")
                inside[name] = grown
    return arrays


def _last(trail: Path) -> date:
    """The last delivery day the experts' history covers."""
    days = _days(trail / "state/days", ".npz")
    if days:
        return days[-1]
    return date.fromisoformat(json.loads((trail / "state/base/base.json").read_text())["last"])


def seed(trail: Path, desk: Path) -> date:
    """Write the first files of a new record from the desk's working folder: its history up to
    `last`. Nothing the desk may have locked by itself is taken over: nobody saw it in time."""
    if (trail / "state").exists() or (trail / "ledger").exists():
        raise Refused("the record exists already")
    files = [*sorted((desk / "all").glob("*.npz")), *(desk / f"{w}.npz" for w in WEATHER)]
    lengths = set()
    for path in files:
        arrays = _load(path)
        if path.parent.name == "all":
            arrays = {"O": arrays["O"]}
            lengths.add(len(arrays["O"]))
        _save(trail / "state/base" / path.parent.name / path.name, arrays)
    if len(lengths) != 1:
        raise Refused(f"the experts' histories differ in length: {sorted(lengths)}")
    last = date(2024, 10, 1) + timedelta(lengths.pop() - 1)  # 2024-10-01: first day in all/
    (trail / "state/base/base.json").write_text(json.dumps({"last": last.isoformat()}) + "\n")
    (trail / "README.md").write_text(TRAIL_README)
    return last


# The desk's two jobs, each in a throwaway folder.


def _work_folder(work: Path, desk: Path, names: Iterable[str]) -> None:
    for name in names:
        shutil.copyfile(desk / name, work / name)
    for folder in ("ledger", "data", "all", "live"):
        (work / folder).mkdir()


def _python(work: Path, *args: str, limit: float | None = None) -> int:
    """Exit code; 1 when it ran longer than `limit` seconds and was stopped."""
    env = {**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1])}
    try:
        return subprocess.run([sys.executable, *args], cwd=work, env=env, timeout=limit).returncode
    except subprocess.TimeoutExpired:
        print(f"stopped after {limit:.0f} s: {' '.join(args)}", flush=True)
        return 1


def battery_fault(plan: Sequence[float]) -> str | None:
    """Why this plan (MWh per hour, + sells, - buys) is impossible for the paper battery."""
    if len(plan) != 24 or not all(math.isfinite(x) for x in plan):
        return "not 24 numbers"
    stored = charged = 0.0
    for hour, x in enumerate(plan):
        if abs(x) > BATTERY_MW + ROUNDING:
            return f"more than {BATTERY_MW:g} MW in hour {hour}"
        stored += -x * LEG if x < 0 else -x / LEG
        charged += -x * LEG if x < 0 else 0.0
        if not -ROUNDING <= stored <= BATTERY_MWH + ROUNDING:
            return f"{stored:.2f} MWh stored after hour {hour}"
    if charged > BATTERY_MWH + ROUNDING:
        return "more than one full cycle"
    return None if stored <= ROUNDING else "not empty at midnight"


def _check_record(record: dict[str, Any], frozen: dict[str, str]) -> None:
    if record["code"] != frozen:
        raise Refused("the forecast names other code than power/FROZEN.json")
    zones = record["forecast"].keys()
    if not zones or zones != record["trades"].keys() or zones != record["lock_by"].keys():
        raise Refused("the forecast is empty, or lacks a battery plan or a closing time somewhere")
    for zone, plan in record["trades"].items():
        prices = record["forecast"][zone]
        if len(prices) != 24 or not all(math.isfinite(x) for x in prices):
            raise Refused(f"{zone}: the forecast is not 24 numbers")
        if fault := battery_fault(plan):
            raise Refused(f"{zone}: impossible battery plan ({fault})")


def _prepare(trail: Path, desk: Path, names: list[str], raw: Path, work: Path) -> Arrays:
    """A work folder as the desk's own, with the memory the last lock left. Downloads go to `raw`,
    which outlives the attempt. Returns the memory."""
    import numpy as np

    _work_folder(work, desk, names)
    for name, link in (("wx", "wx"), ("ec", "ec"), ("prices", "data/prices")):
        (raw / name).mkdir(exist_ok=True)
        (work / link).symlink_to(raw / name, target_is_directory=True)
    memory = restore(trail)
    for file, arrays in memory.items():
        np.savez(work / f"{file}.npz", **arrays)  # type: ignore[arg-type]
    (work / "state.json").write_text(json.dumps({"days": [_last(trail).isoformat()]}))
    if (trail / CHAIN).exists():
        shutil.copyfile(trail / CHAIN, work / CHAIN)
    return memory


def _attempt(
    trail: Path, desk: Path, names: list[str], day: date, raw: Path, work: Path, limit: float
) -> bool:
    """One `live.py lock` on a fresh copy of the memory; True once its result is in the trail."""
    before = _prepare(trail, desk, names, raw, work)
    if _python(work, "-m", "grimstrade.power_weather", "catchup", day.isoformat(), limit=limit):
        return False
    if _python(work, "live.py", "lock", day.isoformat(), limit=limit):
        return False

    result = work / "ledger" / f"{day}.json"
    _check_record(json.loads(result.read_text()), json.loads((desk / FROZEN).read_text())["files"])
    rows: dict[str, Any] = {}
    for file, arrays in before.items():
        after = _load(work / f"{file}.npz")
        for name, old in arrays.items():
            index, new = delta(old, after[name], keep=file in WEATHER)
            rows[f"{file}:{name}:i"], rows[f"{file}:{name}"] = index, new
    (trail / "ledger").mkdir(exist_ok=True)
    _save(trail / "state/days" / f"{day}.npz", rows)
    shutil.copyfile(result, trail / "ledger" / result.name)
    shutil.copyfile(work / CHAIN, trail / CHAIN)
    return True


def lock(
    trail: Path,
    desk: Path,
    now: Clock = utcnow,
    sleep: Callable[[float], None] = time.sleep,
) -> bool:
    """Lock tomorrow into the trail's folder (`publish` then commits it). False if there was
    nothing to do: locked already, or too early in the night. Fetches the prices and the older
    weather at once, waits for last night's weather, then forecasts. Every step is tried again
    until the deadline."""
    day = now().date() + timedelta(days=1)
    if day in verify(trail):
        print(f"{day} is locked already: nothing to do")
        return False
    if now() >= deadline(day):
        raise TooLate(f"no forecast for {day}: it is past {deadline(day):%H:%M} UTC")
    if now().time() < EARLIEST:
        print(f"too early for {day}: a start before {EARLIEST:%H:%M} UTC cannot wait long enough")
        return False
    names = check_code(desk)

    def left() -> float:
        return (deadline(day) - now()).total_seconds()

    with tempfile.TemporaryDirectory() as top:
        raw = Path(top)

        def until(what: str, step: Callable[[Path], bool]) -> None:
            for n in range(1, 1000):
                work = raw / f"{what}{n}"
                work.mkdir()
                if step(work):
                    return
                shutil.rmtree(work)
                if left() <= RETRY:
                    break
                print(f"{what}: attempt {n} failed, next one in {RETRY} s", flush=True)
                sleep(RETRY)
            raise TooLate(f"no forecast for {day}: {what} failed until {deadline(day):%H:%M} UTC")

        def night(work: Path) -> bool:
            _prepare(trail, desk, names, raw, work)
            text = day.isoformat()
            return not (
                _python(work, "live.py", "fetch", text, limit=left())
                or _python(work, "-m", "grimstrade.power_weather", "catchup", text, limit=left())
                or _python(work, "-m", "grimstrade.power_weather", "wait", text, limit=left())
            )

        until("prices and weather", night)
        until("forecast", lambda work: _attempt(trail, desk, names, day, raw, work, left()))
        check_chain(trail)
        print(f"{day} locked at {now():%H:%M} UTC")
    return True


def open_days(trail: Path, today: date) -> list[date]:
    """Locked days up to today without a score."""
    done = set(_days(trail / "settled"))
    return [d for d in _days(trail / "ledger") if d <= today and d not in done]


def committed(trail: Path, name: str) -> datetime:
    """When a file came onto the branch."""
    stamp = _git(trail, "log", "--diff-filter=A", "--format=%ct", "--", name).split()
    if not stamp:
        raise Refused(f"{name} is not committed yet")
    return datetime.fromtimestamp(int(stamp[-1]), UTC)


def blunt(scores: dict[str, dict[str, float]]) -> dict[str, dict[str, float]]:
    """Errors to 0.1 euro per MWh, profits to whole euros. The forecasts and plans are public, so
    exact scores of several forecasts (and of zones that clear at one price) are equations for the
    real hourly prices, which belong to the exchanges. A review solved them to the cent."""
    return {
        "err": {k: round(v, 1) for k, v in scores["err"].items()},
        "pnl": {k: round(v) + 0.0 for k, v in scores["pnl"].items()},
    }


def settle(trail: Path, desk: Path, now: Clock = utcnow) -> list[date]:
    """Score every open day whose prices are out, one new file per day, written once. A day waits
    for missing zones for GIVE_UP. A zone whose auction was about to close when the forecast was
    committed is named as late and left out. The real prices themselves are never stored, and the
    scores are rounded so that they do not give them away (`blunt`)."""
    verify(trail)
    today = now().date()
    todo = open_days(trail, today)
    if not todo:
        return []
    with tempfile.TemporaryDirectory() as top:
        work = Path(top)
        _work_folder(work, desk, check_code(desk))
        for day in todo:  # only these: scoring every past day again would take longer every day
            shutil.copyfile(trail / f"ledger/{day}.json", work / f"ledger/{day}.json")
        if _python(work, "live.py", "settle"):
            raise PowerError("live.py settle failed")
        scores = json.loads((work / "settled.json").read_text())
    done = []
    for day in todo:
        zones = scores.get(day.isoformat(), {})
        record = json.loads((trail / f"ledger/{day}.json").read_text())
        came = committed(trail, f"ledger/{day}.json")
        late = sorted(z for z, t in record["lock_by"].items() if came >= ledger.parse_time(t))
        missing = sorted(record["forecast"].keys() - zones.keys())
        if not zones or (missing and today - day < GIVE_UP):
            print(f"{day}: prices still missing for {', '.join(missing)}")
            continue
        entry = {
            "delivery": day.isoformat(),
            "settled_at": ledger.iso(now()),
            "missing": missing,
            "late": late,
            "zones": {k: blunt(v) for k, v in sorted(zones.items()) if k not in late},
        }
        (trail / "settled").mkdir(exist_ok=True)
        with (trail / f"settled/{day}.json").open("x") as f:
            f.write(json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n")
        done.append(day)
    return done


def plan(trail: Path, now: Clock = utcnow) -> dict[str, bool]:
    """What this run has to do, before anything is installed."""
    locked = verify(trail)
    today = now().date()
    tomorrow = today + timedelta(days=1)
    in_time = now().time() >= EARLIEST and now() < deadline(tomorrow)
    return {
        "lock": tomorrow not in locked and in_time,
        "settle": bool(open_days(trail, today)),
    }


TRAIL_README = """# Power desk record

Written by the workflow `power.yml` on `main`. Paper only: fake money, no orders.
Append-only: no file here changes once committed, except that `ledger/chain.txt` grows.
Errors are rounded to 0.1 euro per MWh and profits to whole euros on purpose: exact ones would give
the real prices away, which are not ours to publish.
What each folder holds: `src/grimstrade/power_trail.py` on `main`. To check the whole record:

    git clone https://github.com/GrimsVerk/GrimsTrade && cd GrimsTrade
    git worktree add power-trail origin/power-trail
    uv run python -m grimstrade.power_trail verify --trail power-trail

Sources: day-ahead prices from the ENTSO-E Transparency Platform, used to forecast and to score and
not published here (they belong to the power exchanges); weather from NOAA GFS (public domain) and
ECMWF open data (CC BY 4.0), averaged per price zone by us.
"""


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="grimstrade.power_trail", description="Power desk keeper")
    parser.add_argument("command", choices=("plan", "lock", "settle", "publish", "verify", "seed"))
    parser.add_argument("--trail", type=Path, required=True, help="checkout of power-trail")
    parser.add_argument("--desk", type=Path, default=Path("power"), help="the desk's folder")
    parser.add_argument("--message", default="Power desk run")
    parser.add_argument("--no-push", action="store_true", help="publish: commit only")
    args = parser.parse_args(argv)
    trail, desk = args.trail.resolve(), args.desk.resolve()
    try:
        if args.command == "plan":
            for job, needed in plan(trail).items():
                print(f"{job}={'yes' if needed else 'no'}")
        elif args.command == "lock":
            lock(trail, desk)
        elif args.command == "settle":
            print("settled:", ", ".join(map(str, settle(trail, desk))) or "nothing")
        elif args.command == "publish":
            message = f"{args.message} {utcnow():%Y-%m-%dT%H:%MZ}"
            print("published" if publish(trail, message, push=not args.no_push) else "nothing new")
        elif args.command == "verify":
            print(f"the record holds: {len(verify(trail))} locked days, nothing changed")
        else:
            print(f"seeded with the history up to {seed(trail, desk)}")
    except PowerError as e:
        print(f"::error::{e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
