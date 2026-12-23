"""The keeper of the three-signal mix's paper record: one decision a day, written before its fill.

The mix holds perpetual coin contracts long and short in equal parts (`perpmix/README.md`). Its
files are fingerprinted, so everything about the record lives here. Pretend money only: nothing
here can place an order. The pattern is the power desk's (`power_trail.py`, branch
`claude/power-desk`).

The record is the `perp-trail` branch, checked out in a folder of its own:

- `ledger/DAY.json`: the fingerprint (SHA-256) of the weights decided on bars closed by 00:00 UTC
  of DAY, acted on from 12:00 and filled at 13:00; the names of the files read, and the
  fingerprints of the files and the code. The weights themselves only with PERP_WEIGHTS=public.
  `ledger/chain.txt`: one line per decision, `DAY TIME FILEHASH LINK`, where LINK =
  sha256(previous LINK + FILEHASH).
- `scores/DAY.json`: the result from 13:00 UTC on DAY to 13:00 the next day, once the bars are out,
  with funding rebuilt from the premium. A day without a decision keeps the last weights and is
  scored too, so missed days cost what they would cost.
  Scoring first computes the weights again from the same files and checks them against the
  fingerprint. If they stay different, the day is marked as not scored, with the reason.
- `final/DAY.json`: the same day with the funding rates the exchange published, once a month.

Nothing on the branch may change once committed, except that `ledger/chain.txt` grows. `verify`
checks that over the branch's whole history, and `publish` refuses to commit or push anything
else. A decision is pushed before its deadline or not at all: the time GitHub received the push is
the proof that it came before the fill. No downloaded number goes on the branch.

One day: the publisher releases yesterday's files between 07:26 and, on most days, 11:40 UTC. Any
start from EARLIEST on fetches everything older, waits for them, decides and pushes. On the days
they come too late there is no decision.

    python -m grimstrade.perp_trail COMMAND --trail perp-trail

`plan`, `verify`, `publish`, `report` and `start` need only the standard library; `lock` and
`score` need `perpmix/requirements.txt`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock
from pathlib import Path
from typing import TYPE_CHECKING, Any

from grimstrade import ledger

if TYPE_CHECKING:
    from grimstrade import perp_desk

BRANCH = "perp-trail"
CHAIN = "ledger/chain.txt"
ALLOWED = re.compile(r"README\.md|ledger/chain\.txt|(ledger|scores|final)/\d{4}-\d\d-\d\d\.json")
EARLIEST = clock(6)  # UTC. An earlier start would meet GitHub's 6-hour limit before the deadline
DEADLINE = clock(11, 55)  # UTC. The bar whose close is the fill opens at 12:00
FILL = clock(13)
RETRY = 300  # seconds between two looks at whether yesterday's files are out
GIVE_UP = timedelta(days=5)  # then a day whose weights cannot be confirmed is marked, not scored
FINAL_A_RUN = 5  # days scored again per run: each needs its weights computed anew
PUBLIC = "PERP_WEIGHTS"  # the one setting: "public" writes the weights into the record
MAX_SIZE = 1.0 + 1e-3  # the weights' absolute sum; each is rounded to 6 decimals
FROZEN = "FROZEN.json"
ELSEWHERE = {"perp_gym.py": Path(__file__).with_name("perp_gym.py")}  # frozen, but not in perpmix/

Clock = Callable[[], datetime]


class TrailError(Exception):
    pass


class Refused(TrailError):
    """The record or the mix's code is not what it should be. A person must look."""


class Unconfirmed(TrailError):
    """The weights of a decision cannot be computed again as they were."""


class TooLate(TrailError):
    """The fill bar is about to open: nothing is decided or pushed for that day any more."""


def utcnow() -> datetime:
    return datetime.now(UTC)


def deadline(day: date) -> datetime:
    """No decision of `day` is made or pushed from this moment on."""
    return datetime.combine(day, DEADLINE, UTC)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _git(cwd: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-c", "core.quotepath=off", *args], cwd=cwd, capture_output=True, text=True
    )
    if done.returncode:
        raise TrailError(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout


def weights_sha(weights: dict[str, float]) -> str:
    """The fingerprint of a decision's weights, as rounded to 6 decimals."""
    lines = "".join(f"{c} {w:.6f}\n" for c, w in sorted(weights.items()))
    return _sha(lines.encode())


def _days(folder: Path) -> list[date]:
    return sorted(date.fromisoformat(p.stem) for p in folder.glob("????-??-??.json"))


def _write(path: Path, record: dict[str, Any]) -> bytes:
    """Write a new file; refuses to replace one."""
    path.parent.mkdir(exist_ok=True)
    content = (json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n").encode()
    try:
        with path.open("xb") as f:
            f.write(content)
    except FileExistsError as e:
        raise Refused(f"{path.parent.name}/{path.name} exists already") from e
    return content


# The record: append-only, chained, on time.


def check_chain(trail: Path) -> list[date]:
    """The decided days in order. Raises Refused unless every decision matches its line in the
    chain, each line links to the one before, and each was made in its own window."""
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
        name, written, digest, linked = fields
        day = date.fromisoformat(name)
        file = trail / "ledger" / f"{name}.json"
        if not file.is_file():
            raise Refused(f"{CHAIN} line {n}: ledger/{name}.json is missing")
        content = file.read_bytes()
        if _sha(content) != digest:
            raise Refused(f"ledger/{name}.json is not the file that was written")
        link = _sha((link + digest).encode())
        if link != linked:
            raise Refused(f"{CHAIN} line {n}: does not follow from the line before")
        record = json.loads(content)
        if (record["decision"], record["written"]) != (name, written):
            raise Refused(f"ledger/{name}.json: day or time differs from {CHAIN}")
        if not datetime.combine(day, clock(), UTC) < ledger.parse_time(written) < deadline(day):
            raise Refused(f"ledger/{name}.json was not written between its data and its deadline")
        if "weights" in record and weights_sha(record["weights"]) != record["weights_sha256"]:
            raise Refused(f"ledger/{name}.json: the weights do not match their fingerprint")
        if days and day <= days[-1]:
            raise Refused(f"{CHAIN} line {n}: {name} does not come after {days[-1]}")
        days.append(day)
    if days != _days(trail / "ledger"):
        raise Refused(f"ledger/ holds a decision that is not in {CHAIN}")
    return days


def check_history(trail: Path) -> None:
    """Raise Refused if any commit on the branch changed or removed a file (the chain may grow),
    holds a file that does not belong, or brought a decision after its deadline."""
    if _git(trail, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise Refused("a shallow clone: the branch's whole history is needed to check it")
    try:
        _git(trail, "rev-parse", "--verify", "-q", "HEAD")
    except TrailError:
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
                if made < datetime.combine(day, clock(), UTC):
                    raise Refused(f"{name} was committed before its data existed ({made})")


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
    """Commit what is new and push it. False if there was nothing new. A new decision is refused
    from its deadline on, also between two attempts to push."""
    new = check_new(trail)  # before the history check: it reads the chain on disk
    verify(trail)
    if not new:
        return False
    due = [deadline(date.fromisoformat(Path(p).stem)) for p in new if p.startswith("ledger/2")]

    def on_time() -> None:
        if due and now() >= min(due):
            raise TooLate("the deadline has passed: this decision stays out of the record")

    on_time()
    _git(trail, "commit", "-q", "-m", message)
    if not push:
        return True
    for wait in (2, 4, 8, 16, 0):
        try:
            _git(trail, "push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}")
            return True
        except TrailError as e:
            failed = e
        sleep(wait)
        try:
            on_time()
        except TooLate:
            _git(trail, "reset", "-q", "--soft", "HEAD~1")
            raise
    raise failed


# The mix: exactly the frozen files.


def check_code(desk: Path) -> dict[str, str]:
    """Name and fingerprint of every frozen file. Raises Refused if one differs or one was added."""
    frozen: dict[str, str] = json.loads((desk / FROZEN).read_text())["files"]
    extra = sorted({p.name for p in desk.glob("*.py")} - frozen.keys())
    if extra:
        raise Refused(f"{desk.name}/ holds code that was not frozen: {extra}")
    for name, digest in frozen.items():
        path = ELSEWHERE.get(name, desk / name)
        if not path.is_file() or _sha(path.read_bytes()) != digest:
            raise Refused(f"{name} changed since the freeze")
    return frozen


def weights_fault(weights: dict[str, float]) -> str | None:
    """Why these weights cannot be a decision of the mix."""
    if len(weights) < 30:
        return f"only {len(weights)} contracts"
    if not all(math.isfinite(w) for w in weights.values()):
        return "a weight is not a number"
    size, net = sum(map(abs, weights.values())), sum(weights.values())
    if not 0.05 < size <= MAX_SIZE:
        return f"the size is {size:.2f} of the capital"
    return f"long and short differ by {net:.4f}" if abs(net) > 1e-3 else None


def lock(
    trail: Path,
    desk: Path,
    now: Clock = utcnow,
    sleep: Callable[[float], None] = time.sleep,
    get: perp_desk.Get | None = None,
    store: Path | None = None,
    public: bool = False,
) -> bool:
    """Decide today into the trail's folder (`publish` then commits it). False if there is nothing
    to do: decided already, or too early. Waits for yesterday's files until the deadline. `public`
    writes the weights into the record, not only their fingerprint."""
    from grimstrade import perp_desk as pd

    day = now().date()
    if day in verify(trail):
        print(f"{day} is decided already: nothing to do")
        return False
    if now() >= deadline(day):
        raise TooLate(f"no decision for {day}: it is past {DEADLINE:%H:%M} UTC")
    if now().time() < EARLIEST:
        print(f"too early for {day}: a start before {EARLIEST:%H:%M} UTC cannot wait long enough")
        return False
    code = check_code(desk)
    history = desk / "history.json"
    until = date.fromisoformat(json.loads(history.read_text())["until"])
    with tempfile.TemporaryDirectory() as top:
        work = Path(top)
        (work / "files").mkdir()
        night = pd.Night(pd.Files(work / "files", get or pd.fetcher(), store), day)
        night.prepare(desk, until)
        print(f"{len(night.contracts)} contracts, {len(night.files.digests)} files", flush=True)
        while not night.finish():
            if deadline(day) - now() <= timedelta(seconds=RETRY):
                raise TooLate(f"no decision for {day}: yesterday's files are not out")
            sleep(RETRY)
        print(f"yesterday's files are there at {now():%H:%M} UTC", flush=True)
        weights = pd.decide(work, desk, night)
        inputs = {
            "files": len(night.files.digests),
            "sha256": night.files.fingerprint(),
            "history": _sha(history.read_bytes()),
            "missing": night.missing,
            "holes": night.holes,
            "names": night.files.names(),
        }
    if fault := weights_fault(weights):
        raise Refused(f"impossible decision: {fault}")
    ready = now()  # read once: what is checked is what is written down
    if ready >= deadline(day):
        raise TooLate(f"no decision for {day}: it was ready after {DEADLINE:%H:%M} UTC")
    written = ledger.iso(ready)
    record = {
        "decision": day.isoformat(),
        "written": written,
        "fill": ledger.iso(datetime.combine(day, FILL, UTC)),
        "contracts": len(weights),
        "weights_sha256": weights_sha(weights),
        "inputs": inputs,
        "code": code,
    }
    if public:
        record["weights"] = weights
    digest = _sha(_write(trail / "ledger" / f"{day}.json", record))
    chain = trail / CHAIN
    before = chain.read_text().split()[-1] if chain.exists() else "0"
    with chain.open("a") as f:
        f.write(f"{day} {written} {digest} {_sha((before + digest).encode())}\n")
    check_chain(trail)
    print(f"{day}: {len(weights)} contracts, decided at {written}")
    return True


# Scores: a separate step, written once.


def open_days(trail: Path, today: date, folder: str = "scores") -> list[date]:
    """Days since the first decision whose bars should be out and that have no score yet."""
    decided, done = _days(trail / "ledger"), set(_days(trail / folder))
    if not decided:
        return []
    days = (today - timedelta(days=2) - decided[0]).days + 1
    return [d for i in range(days) if (d := decided[0] + timedelta(days=i)) not in done]


def held(trail: Path, day: date) -> date | None:
    """The newest decision of `day` or before."""
    return max((d for d in _days(trail / "ledger") if d <= day), default=None)


def weights_of(
    trail: Path, desk: Path, decision: date, get: perp_desk.Get, store: Path | None
) -> dict[str, float]:
    """The weights of a decision: from the record if they are public, else computed again from the
    frozen code and the same files. Raises Unconfirmed unless they match their fingerprint."""
    from grimstrade import perp_desk as pd

    record = json.loads((trail / f"ledger/{decision}.json").read_text())
    if "weights" in record:
        return {k: float(v) for k, v in record["weights"].items()}
    inputs = record["inputs"]
    same = record["code"] == check_code(desk)
    if not same or inputs["history"] != _sha((desk / "history.json").read_bytes()):
        raise Unconfirmed(f"the decision of {decision} was made with other code than is here now")
    with tempfile.TemporaryDirectory() as top:
        work = Path(top)
        (work / "files").mkdir()
        night = pd.replay(pd.Files(work / "files", get, store), decision, inputs["names"])
        files = night.files.fingerprint() == inputs["sha256"]
        try:
            weights = pd.decide(work, desk, night)
        except pd.DeskError:
            if files:
                raise
            weights = {}
    if weights_sha(weights) == record["weights_sha256"]:
        return weights
    raise Unconfirmed(
        f"the weights decided on {decision} cannot be confirmed: "
        + ("the same files give others now" if files else "the publisher changed files since")
    )


def score(
    trail: Path,
    desk: Path,
    now: Clock = utcnow,
    get: perp_desk.Get | None = None,
    store: Path | None = None,
) -> list[str]:
    """Score every open day whose files are out, one new file per day, written once. Then some of
    the days whose published funding has come out since. Returns the new paths."""
    from grimstrade import perp_desk as pd

    verify(trail)
    check_code(desk)
    get = get or pd.fetcher()
    known: dict[date, dict[str, float] | Unconfirmed] = {}

    def weights(day: date) -> dict[str, float]:
        decision = held(trail, day)
        if decision is None:
            return {}
        if decision not in known:
            try:
                known[decision] = weights_of(trail, desk, decision, get, store)
            except Unconfirmed as e:
                known[decision] = e
        found = known[decision]
        if isinstance(found, Unconfirmed):
            raise found
        return found

    new: list[str] = []
    for folder in ("scores", "final"):
        with tempfile.TemporaryDirectory() as top:
            work = Path(top)
            (work / "files").mkdir()
            files = pd.Files(work / "files", get, store)
            final = folder == "final"
            todo = open_days(trail, now().date(), folder)
            if final:
                todo = [d for d in todo if pd.funding_out(files, d)][:FINAL_A_RUN]
            days: list[tuple[date, dict[str, float], dict[str, float]]] = []
            entries: dict[date, dict[str, Any]] = {}
            for day in todo:
                try:
                    days.append((day, weights(day - timedelta(days=1)), weights(day)))
                except Unconfirmed as e:
                    print(f"{day}: {e}")
                    if now().date() - day >= GIVE_UP:
                        entries[day] = {"not_scored": str(e)}
            for day, result in (
                pd.score(work, desk, files, days, published=final) if days else {}
            ).items():
                entries[day] = {k: round(v, 8) for k, v in result.items()}
            for day, entry in sorted(entries.items()):
                head = {"day": str(day), "decision": str(held(trail, day))}
                stamp = {"scored": ledger.iso(now())}
                _write(trail / folder / f"{day}.json", {**head, **stamp, **entry})
                new.append(f"{folder}/{day}.json")
    return new


def plan(trail: Path, now: Clock = utcnow) -> dict[str, bool]:
    """What this run has to do, before anything is installed."""
    decided = verify(trail)
    today = now().date()
    in_time = now().time() >= EARLIEST and now() < deadline(today)
    return {
        "lock": today not in decided and in_time,
        "score": bool(open_days(trail, today)),
    }


def report(trail: Path) -> str:
    """The record in a few lines."""
    decided = verify(trail)
    nets, without = [], 0
    for day in _days(trail / "scores"):
        paths = [trail / f"{folder}/{day}.json" for folder in ("final", "scores")]
        found = [json.loads(p.read_text()) for p in paths if p.exists()]
        net = next((float(x["net"]) for x in found if "net" in x), None)
        if net is None:
            without += 1
        else:
            nets.append(net)
    lines = [f"the record holds: {len(decided)} decisions, {len(nets)} scored days"]
    if without:
        lines.append(f"not scored, weights not confirmed: {without} days")
    if len(nets) > 1 and (spread := statistics.stdev(nets)) > 0:
        ratio = statistics.fmean(nets) / spread * 365**0.5
        error = (365 / len(nets)) ** 0.5
        lines.append(f"return for risk, yearly: {ratio:.2f} give or take {error:.2f}")
        lines.append(f"sum of the days' results: {sum(nets):+.2%} of the capital")
    return "\n".join(lines)


TRAIL_README = """# The three-signal mix's paper record

Written by the workflow `perp.yml` on `main`. Paper only: pretend money, no orders.
Append-only: no file here changes once committed, except that `ledger/chain.txt` grows.
What each folder holds: `src/grimstrade/perp_trail.py` on `main`. To check the whole record:

    git clone https://github.com/GrimsVerk/GrimsTrade && cd GrimsTrade
    git worktree add perp-trail origin/perp-trail
    uv run python -m grimstrade.perp_trail verify --trail perp-trail

A day's weights are given as a fingerprint. It proves that nothing was changed later; it does not
hide them: anyone can run the public code on the public files and get the same weights.

Not advice, not a signal service, not for sale. Weights and scores are our own calculations
from the public archive of Binance Vision (data.binance.vision, CC BY-NC-SA 4.0), which has no part
in this project and does not endorse it. No downloaded number is published here. The files on this
branch may be shared under the same licence: https://creativecommons.org/licenses/by-nc-sa/4.0/
"""


def start(trail: Path) -> None:
    """The first file of a new record. The branch itself is made and pushed by a person."""
    if any(p.name != ".git" for p in trail.iterdir()):
        raise Refused("the record exists already")
    (trail / "README.md").write_text(TRAIL_README)


def main(argv: Sequence[str] | None = None) -> int:
    commands = ("plan", "lock", "score", "publish", "verify", "report", "start")
    parser = argparse.ArgumentParser(prog="grimstrade.perp_trail", description="Paper record")
    parser.add_argument("command", choices=commands)
    parser.add_argument("--trail", type=Path, required=True, help=f"checkout of {BRANCH}")
    parser.add_argument("--desk", type=Path, default=Path("perpmix"), help="the mix's folder")
    parser.add_argument("--store", type=Path, help="lock, score: keep downloads here for the run")
    parser.add_argument("--message", default="Mix run")
    parser.add_argument("--no-push", action="store_true", help="publish: commit only")
    args = parser.parse_args(argv)
    trail, desk = args.trail.resolve(), args.desk.resolve()
    store: Path | None = args.store and args.store.resolve()
    if store:
        store.mkdir(parents=True, exist_ok=True)
    try:
        if args.command == "plan":
            for job, needed in plan(trail).items():
                print(f"{job}={'yes' if needed else 'no'}")
        elif args.command == "lock":
            lock(trail, desk, store=store, public=os.environ.get(PUBLIC) == "public")
        elif args.command == "score":
            print("scored:", ", ".join(score(trail, desk, store=store)) or "nothing")
        elif args.command == "publish":
            message = f"{args.message} {utcnow():%Y-%m-%dT%H:%MZ}"
            print("published" if publish(trail, message, push=not args.no_push) else "nothing new")
        elif args.command == "start":
            start(trail)
        else:
            print(report(trail))
    except (TrailError, RuntimeError) as e:  # RuntimeError: perp_desk's own errors
        print(f"::error::{e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
