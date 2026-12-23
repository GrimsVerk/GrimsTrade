"""Runs the frozen three-signal mix (`perpmix/`) on freshly downloaded files. Pretend money only.

The mix's files are byte-for-byte copies, checked against `perpmix/FROZEN.json`, and are run as they
are, in a throwaway folder. This module only brings them what they read:

- hourly bars of every perpetual contract from September 2026 on, from the publisher's public
  archive (data.binance.vision, credit "Binance Vision"): one file a month for finished months, one
  file a day for the current month. Contracts named as stocks, metals or currencies are left out:
  the mix may not hold them. So are contracts that stopped trading more than 9 days ago.
- in place of everything older, `perpmix/history.json`: hours traded and USD volume since listing,
  split into weekends and weekdays, up to 31 August 2026. The mix uses older bars for that alone.
- funding: the published rate where the monthly file is out, else rebuilt from the daily premium
  files with the exchange's formula (`perpmix/extend.py`).

Nothing downloaded outlives the folder. A refusal by the publisher (HTTP 401, 403, 451) stops the
run at once: it is never worked around.

Needs `perpmix/requirements.txt`. The keeper of the record is `perp_trail.py`.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import zipfile
from collections.abc import Callable, Iterable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np

SITE = "https://data.binance.vision/"
LISTING = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"  # the same archive's index
ROOT = "data/futures/um"
T0 = date(2019, 12, 1)  # first bar of the frozen code's arrays (extend.py, `t0`)
WORKERS = 16
BACK = 9  # days: the longest look back of a book that still holds a contract, and of funding
LATE_FILES = 0.05  # share of contracts that may lack yesterday's file (they were delisted)
SIDE_COST = 5e-4  # half spread, share of price; the fee is another 5e-4 (0.10% in all, as frozen)

Get = Callable[[str], bytes | None]  # an address; None when there is no such file


class DeskError(RuntimeError):
    pass


class Blocked(DeskError):
    """The publisher refuses this machine. Not to be worked around."""


class NotOut(DeskError):
    """A file that is needed has not been published yet."""


def fetcher() -> Get:
    requests = importlib.import_module("requests")  # only in the desk's own environment
    local = threading.local()

    def get(url: str) -> bytes | None:
        error = ""
        for attempt in range(6):
            try:
                if not hasattr(local, "session"):
                    local.session = requests.Session()
                r = local.session.get(url, timeout=30)
                if r.status_code == 200:
                    return bytes(r.content)
                if r.status_code == 404:
                    return None
                if r.status_code in (401, 403, 451):
                    raise Blocked(f"the publisher refuses this machine: HTTP {r.status_code}")
                error = f"HTTP {r.status_code}"
            except requests.RequestException as e:
                error = type(e).__name__
                local.__dict__.pop("session", None)
            time.sleep(1.5**attempt)
        raise DeskError(f"download failed ({error}): {url.rsplit('/', 1)[-1]}")

    return get


def _month(day: date, back: int = 0) -> str:
    n = day.year * 12 + day.month - 1 - back
    return f"{n // 12}-{n % 12 + 1:02d}"


def _between(first: date, last: date) -> list[date]:
    return [first + timedelta(i) for i in range((last - first).days + 1)]


def _hour(day: date) -> int:
    return (day - T0).days * 24


def _epoch(day: date, hour: int = 0) -> int:
    return int(datetime(day.year, day.month, day.day, hour, tzinfo=UTC).timestamp())


@dataclass
class Files:
    """Downloads into one folder, under the names `extend.py` reads. Never fetches one twice.
    `store`: a folder shared by several of these, so that one run asks for each file once."""

    folder: Path
    get: Get
    store: Path | None = None
    digests: dict[str, str] = field(default_factory=dict)
    absent: set[str] = field(default_factory=set)

    def fetch(self, kind: str, contract: str, when: str, again: bool = False) -> bool:
        """`when` is a month (YYYY-MM) or a day. False if the publisher has no such file."""
        tag = "fundingRate" if kind == "fundingRate" else "1h"
        name = f"{contract}-{tag}-{when}.zip"
        key = f"{kind}__{name}"
        if key in self.digests:
            return True
        if key in self.absent and not again:
            return False
        middle = "" if kind == "fundingRate" else "1h/"
        span = "monthly" if len(when) == 7 else "daily"
        path = f"{ROOT}/{span}/{kind}/{contract}/{middle}{name}"
        kept = self.store / key if self.store else None
        if kept and kept.exists():
            body: bytes | None = kept.read_bytes()
        else:
            body = self.get(SITE + urllib.parse.quote(path))
        if body is None:
            self.absent.add(key)
            return False
        if kept and not kept.exists():
            part = kept.with_name(f"{kept.name}.{threading.get_ident()}")
            part.write_bytes(body)
            part.replace(kept)  # whole or not at all
        (self.folder / key).write_bytes(body)
        self.digests[key] = hashlib.sha256(body).hexdigest()
        return True

    def fetch_all(self, jobs: Iterable[tuple[str, str, str]], again: bool = False) -> list[bool]:
        with ThreadPoolExecutor(WORKERS) as pool:
            return list(pool.map(lambda j: self.fetch(j[0], j[1], j[2], again), jobs))

    def traded(self, contract: str, day: date) -> bool:
        """Whether there were trades that day (fetches its bars)."""
        if not self.fetch("klines", contract, day.isoformat()):
            return False
        with zipfile.ZipFile(self.folder / f"klines__{contract}-1h-{day}.zip") as z:
            rows = z.read(z.namelist()[0]).decode().splitlines()
        return any(float(row.split(",")[5]) > 0 for row in rows if row[:1].isdigit())

    def keep(self, contracts: set[str]) -> None:
        """Forget the files of all other contracts."""
        for key in [k for k in self.digests if k.split("__")[1].split("-")[0] not in contracts]:
            (self.folder / key).unlink()
            del self.digests[key]

    def names(self) -> dict[str, list[list[str]]]:
        """Which files were read, without anything from inside them: per kind, pairs of (months and
        days, contracts that have exactly those), each a line of words."""
        spans: dict[str, dict[str, list[str]]] = {}
        for key in self.digests:
            kind, rest = key.removesuffix(".zip").split("__", 1)
            contract, _, when = rest.split("-", 2)
            spans.setdefault(kind, {}).setdefault(contract, []).append(when)
        found: dict[str, list[list[str]]] = {}
        for kind, whens in sorted(spans.items()):
            groups: dict[str, list[str]] = {}
            for contract, own in sorted(whens.items()):
                groups.setdefault(" ".join(sorted(own)), []).append(contract)
            found[kind] = [[when, " ".join(same)] for when, same in sorted(groups.items())]
        return found

    def fingerprint(self) -> str:
        """One hash over the names and hashes of every file read."""
        lines = "".join(f"{v}  {k}\n" for k, v in sorted(self.digests.items()))
        return hashlib.sha256(lines.encode()).hexdigest()


def listed(get: Get) -> list[str]:
    """Every USDT perpetual the publisher has ever had daily bars for."""
    prefix, marker, names = f"{ROOT}/daily/klines/", "", []
    while True:
        query = urllib.parse.urlencode({"delimiter": "/", "prefix": prefix, "marker": marker})
        page = (get(f"{LISTING}?{query}") or b"").decode()
        found = re.findall(r"<CommonPrefixes><Prefix>([^<]*)", page)
        names += [p.split("/")[-2] for p in found]
        if "<IsTruncated>true" not in page or not found:
            break
        marker = found[-1]
    return sorted(n for n in names if n.endswith("USDT"))


def load(desk: Path, name: str) -> ModuleType:
    """A frozen file as a module."""
    spec = importlib.util.spec_from_file_location(f"perpmix_{name}", desk / f"{name}.py")
    if spec is None or spec.loader is None:
        raise DeskError(f"perpmix/{name}.py cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@dataclass
class Night:
    """What one decision reads. `prepare` can run before yesterday's files are out."""

    files: Files
    decision: date
    contracts: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)  # contracts that lack a file of yesterday
    holes: list[str] = field(default_factory=list)  # older days the publisher has not released

    @property
    def last(self) -> date:
        return self.decision - timedelta(days=1)

    def prepare(self, desk: Path, until: date) -> None:
        """Everything but yesterday's files."""
        f = self.files
        out = load(desk, "tradfi").is_tradfi
        names = [c for c in listed(f.get) if not out(c)]
        recent = [self.last - timedelta(days=n) for n in range(1, BACK)]

        probe = "BTCUSDT" if "BTCUSDT" in names else names[0]
        there = [d for d in recent if f.fetch("klines", probe, d.isoformat())]

        def alive(contract: str) -> bool:  # delisted contracts keep getting files without trades
            return any(f.traded(contract, d) for d in {*there[:1], *there[-1:]})

        with ThreadPoolExecutor(WORKERS) as pool:
            self.contracts = [c for c, ok in zip(names, pool.map(alive, names), strict=True) if ok]
        if not self.contracts:
            raise DeskError("the publisher lists no contract that trades")
        f.keep(set(self.contracts))

        def bars(contract: str) -> None:
            first = until + timedelta(days=1)
            while first < self.last:
                following = (first.replace(day=1) + timedelta(days=32)).replace(day=1)
                whole = following <= self.decision  # a finished month: one file, once it is out
                if not (whole and f.fetch("klines", contract, _month(first))):
                    for day in _between(first, min(following, self.last) - timedelta(days=1)):
                        f.fetch("klines", contract, day.isoformat())
                first = following

        with ThreadPoolExecutor(WORKERS) as pool:
            list(pool.map(bars, self.contracts))
        before = _between(self.last - timedelta(days=BACK - 1), self.last - timedelta(days=1))
        f.fetch_all(
            ("premiumIndexKlines", c, d.isoformat()) for c in self.contracts for d in before
        )
        self._funding([_month(self.last, n) for n in (2, 1, 0)])
        older = _between(until + timedelta(days=1), self.last - timedelta(days=1))
        self.holes = [*self._holes("klines", older), *self._holes("premiumIndexKlines", before)]

    def _holes(self, kind: str, days: list[date]) -> list[str]:
        """The days that more than a few contracts lack, though they have an earlier one."""
        have = self.files.digests
        seen: set[str] = set()
        holes = []
        for day in days:
            whens = (day, _month(day))
            on = {
                c for c in self.contracts if any(f"{kind}__{c}-1h-{w}.zip" in have for w in whens)
            }
            if not on or len(seen - on) > LATE_FILES * len(seen):
                holes.append(f"{kind} {day}")
            seen |= on
        return holes

    def _funding(self, months: list[str]) -> None:
        """The published rates of these months, as far as they are out."""
        for month in months:
            first = "BTCUSDT" if "BTCUSDT" in self.contracts else self.contracts[0]
            if self.files.fetch("fundingRate", first, month, again=True):
                self.files.fetch_all(
                    (("fundingRate", c, month) for c in self.contracts), again=True
                )

    def _before(self, kind: str) -> list[str]:
        """The contracts with such a file on the newest day before yesterday that is out."""
        for n in range(1, BACK):
            day = (self.last - timedelta(days=n)).isoformat()
            on = [c for c in self.contracts if f"{kind}__{c}-1h-{day}.zip" in self.files.digests]
            if len(on) > len(self.contracts) / 2:
                return on
        raise NotOut("no recent day is complete")

    def finish(self) -> bool:
        """Fetch yesterday's files. False while the publisher has not released them all. A few may
        stay away because the contract was delisted: accepted when nothing changed since the last
        call."""
        day = self.last.isoformat()
        kinds = ("premiumIndexKlines", "klines")
        first = [k for k in self.contracts if k == "BTCUSDT"] or self.contracts[:1]
        if not all(self.files.fetch(k, c, day, again=True) for k in kinds for c in first):
            return False
        self._funding([_month(self.last)])  # on the 1st it comes out while we wait
        gone: set[str] = set()
        for kind in kinds:
            due = self._before(kind)
            got = self.files.fetch_all(((kind, c, day) for c in due), again=True)
            gone |= {c for c, ok in zip(due, got, strict=True) if not ok}
        before, self.missing = self.missing, sorted(gone)
        settled = not gone or sorted(gone) == before  # the same as at the last look
        return settled and len(gone) <= LATE_FILES * len(self.contracts)


def replay(files: Files, decision: date, names: dict[str, list[list[str]]]) -> Night:
    """The same night again: exactly the files `names` lists, also if more are out by now."""
    jobs = [
        (kind, contract, when)
        for kind, groups in names.items()
        for whens, same in groups
        for contract in same.split(" ")
        for when in whens.split(" ")
    ]
    files.fetch_all(jobs)
    return Night(files, decision, sorted({c for kind, c, _ in jobs if kind == "klines"}))


def _run(work: Path, *args: str) -> None:
    done = subprocess.run([sys.executable, *args], cwd=work, capture_output=True, text=True)
    if done.returncode:
        raise DeskError(f"{args[0]} failed: {done.stderr.strip()[-800:]}")


def panel(
    work: Path,
    desk: Path,
    contracts: Sequence[str],
    files: Files,
    first: date,
    history: Path | None,
) -> Path:
    """The arrays the frozen code reads, made by the frozen `extend.py`: files from day `first` on
    and, before that, stand-in hours with the right counts and sums (or nothing at all)."""
    old, new = work / "old", work / "panel"
    old.mkdir()
    (old / "prem").mkdir()
    hours = _hour(first)
    volume = np.lib.format.open_memmap(old / "v.npy", "w+", "f4", (len(contracts), hours))
    if history is not None:
        weekend = (np.arange(hours) // 24 + 6) % 7 >= 5  # 2019-12-01 was a Sunday
        rows = json.loads(history.read_text())["contracts"]
        for j, c in enumerate(contracts):
            n_end, n_week, usd_end, usd_week = rows.get(c, (0, 0, 0, 0))
            for hour, n, usd in ((weekend, n_end, usd_end), (~weekend, n_week, usd_week)):
                if n:
                    volume[j, np.flatnonzero(hour)[:n]] = usd / n
    volume.flush()
    for name, kind in [(n, "f4") for n in ("o", "h", "l", "c", "n", "tb", "fu")] + [("fi", "i1")]:
        np.lib.format.open_memmap(old / f"{name}.npy", "w+", kind, (len(contracts), hours)).flush()
    for name in ("sym", "uni200"):
        (old / f"{name}.json").write_text(json.dumps(list(contracts)))
    _run(work, "code/extend.py", "old", str(files.folder), "panel", first.isoformat())
    if json.loads((new / "sym.json").read_text()) != list(contracts):
        raise DeskError("the arrays hold other contracts than were asked for")
    shutil.rmtree(old)
    return new


def _code(work: Path, desk: Path) -> None:
    (work / "code").mkdir()
    for path in desk.glob("*.py"):
        shutil.copyfile(path, work / "code" / path.name)


def decide(work: Path, desk: Path, night: Night) -> dict[str, float]:
    """Share of capital per contract, by the frozen code: decided on bars closed by 00:00 UTC of
    the decision day, to be filled at the close of its 12:00-13:00 bar."""
    _code(work, desk)
    history = desk / "history.json"
    first = date.fromisoformat(json.loads(history.read_text())["until"]) + timedelta(days=1)
    new = panel(work, desk, night.contracts, night.files, first, history)
    end = _hour(night.decision)
    t = np.load(new / "t.npy")
    if len(t) != end or int(t[-1]) + 3600 != _epoch(night.decision):
        raise DeskError("the bars do not end at the decision")
    # The frozen code needs hours after the last decision it reports, to score it: give it a day
    # without trades. Its features never read them (peek test, research/perp-learn-1.md).
    np.save(new / "t.npy", int(t[0]) + 3600 * np.arange(end + 24))
    for name in ("c", "v", "n", "tb", "fu"):
        x = np.load(new / f"{name}.npy", mmap_mode="r")
        fill = np.nan if name == "c" else 0
        y = np.lib.format.open_memmap(new / f"{name}_.npy", "w+", x.dtype.str, (len(x), end + 24))
        y[:, :end], y[:, end:] = x, fill
        y.flush()
        del x, y
        (new / f"{name}_.npy").replace(new / f"{name}.npy")
    _run(work, "code/features.py", "panel", "feat", "noext")
    ev, once = load(work / "code", "ev"), load(work / "code", "robust_once")
    data = ev.Data(str(work / "feat"))
    acted = once.once(data, ev.mix(data), 2)  # what the frozen policy holds, per 6-hour step
    row = np.flatnonzero(data.tg == _epoch(night.decision, 12))
    if len(row) != 1:
        raise DeskError("the frozen code reports no decision for this day")
    w = acted[row[0]]
    return {
        c: round(float(x), 6) for c, x in sorted(zip(data.sym, w, strict=True)) if abs(x) > 5e-7
    }


def funding_out(files: Files, day: date) -> bool:
    """Whether the published rates of the day after `day` (and so of `day`) are there."""
    after = day + timedelta(days=1)
    return all(files.fetch("fundingRate", "BTCUSDT", m) for m in {_month(day), _month(after)})


def score(
    work: Path,
    desk: Path,
    files: Files,
    days: Sequence[tuple[date, dict[str, float], dict[str, float]]],
    published: bool,
) -> dict[date, dict[str, float]]:
    """Result of each day: from 13:00 UTC to 13:00 UTC on the next day, as shares of the capital at
    the start. `days` holds (day, weights held before, weights from 13:00 on). Uses the simulator,
    costs and 6-hourly return to the decided weights of the frozen policy. `published`: funding
    from the monthly files only; else rebuilt from the premium. Days without files are left out."""
    from grimstrade import perp_gym as gym

    _code(work, desk)
    contracts = sorted({c for _, a, b in days for c in (*a, *b)})
    wanted = sorted({d + timedelta(days=n) for d, _, _ in days for n in (0, 1)})
    first = wanted[0] - timedelta(days=1)  # the funding formula looks back up to 8 hours
    span = [first, *wanted]
    months = sorted({_month(d) for d in span})
    if not published:  # only the last known interval between two payments
        months = [_month(wanted[-1], 2), _month(wanted[-1], 1)]
    jobs = [("fundingRate", c, m) for c in contracts for m in months]
    lack = {j[1] for j, ok in zip(jobs, files.fetch_all(jobs), strict=True) if not ok}
    files.fetch_all(("klines", c, d.isoformat()) for d in span for c in contracts)
    rebuild = lack if published else set(contracts)
    files.fetch_all(("premiumIndexKlines", c, d.isoformat()) for d in span for c in sorted(rebuild))
    kinds = ("klines",) if published else ("klines", "premiumIndexKlines")

    def out(d: date) -> bool:
        for k in kinds:
            there = sum(f"{k}__{c}-1h-{d}.zip" in files.digests for c in contracts)
            if there < (1 - LATE_FILES) * len(contracts):
                return False
        return True

    ready = [x for x in days if out(x[0]) and out(x[0] + timedelta(days=1))]
    if not contracts or not ready:
        return {}
    new = panel(work, desk, contracts, files, first, None)
    price = np.load(new / "c.npy", mmap_mode="r")
    funding = np.load(new / "fu.npy", mmap_mode="r")

    def weights(w: dict[str, float]) -> np.ndarray[Any, np.dtype[np.float64]]:
        return np.array([w.get(c, 0.0) for c in contracts])

    result = {}
    for day, before, after in ready:
        a = _hour(day) + 5  # the bar closing at 06:00; the last one closes at 13:00 a day later
        p = np.asarray(price[:, a : a + 32], dtype=float).T
        f = np.asarray(funding[:, a : a + 32], dtype=float).T
        market = gym.PerpMarket(p, f, np.full(p.shape, SIDE_COST), np.full(p.shape, 1e12), p * 0)
        orders = [(0, weights(before)), *((k, weights(after)) for k in (6, 12, 18, 24))]
        cash = 100_000.0
        r = gym.simulate(
            market,
            orders,
            cash,
            gym.PerpCosts(SIDE_COST, 0.0),
            gym.PerpRules(min_order=0.0, neutral=False, max_gross=1.02),
        )
        fill = 6  # simulated bars: 0 closes at 07:00, 6 at 13:00, 30 at 13:00 the next day
        start = float(r.equity[fill] + r.costs[fill])  # just before the trade at 13:00
        part = slice(fill + 1, fill + 25)
        result[day] = {
            "net": float(r.equity[fill + 24]) / start - 1,
            "price": float(r.price_pnl[part].sum()) / start,
            "funding": float(r.funding_pnl[part].sum()) / start,
            "cost": -float(r.costs[fill : fill + 25].sum()) / start,
            "traded": float(r.traded[fill : fill + 25].sum()) / start,
        }
    return result
