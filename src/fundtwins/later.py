"""Scores the pairs the first sealed check could not score, and no others.

Usage: python -m fundtwins.later --data DIR --sealed DIR --before RESULT.json [RESULT.json ...]

The rule and the code are those of ``sealed`` untouched. That code is shown a folder in which the
pair lists hold only names that every earlier result lists as missing. A pair scored before is
never looked at again. Only the holder of the sealed folder runs this.

On a fresh machine the frozen lists are gone. This option then stands in for them and for the first
result; the file holds the rows still to be scored, copied from them:
``--waiting research/results/fund-twins-waiting.json``
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from fundtwins import sealed

# First 16 characters of SHA-256, as frozen on 2026-12-23 before the first check.
FROZEN = {
    "pairs.csv": "c53c399f7244e91b",
    "rivals.csv": "6022f8ad1515d462",
    "backwards.json": "e59bc2dd73c33c7c",
}
WAITING = "8662df51d839eaa3"  # the same for research/results/fund-twins-waiting.json
COUNTED = "counted pairs"
EVERY = "every share class"
RIVAL = "rival, same funds: cheapest in the group"
Result = Mapping[str, Mapping[str, Any]]


def name_of(line: str) -> str:
    """The pair in a line such as "A to B: wobble 0.22, copy minus original -0.15"."""
    return line.rpartition(": wobble ")[0]


def check_frozen(data: Path, frozen: Mapping[str, str]) -> None:
    for f, want in frozen.items():
        got = hashlib.sha256((data / f).read_bytes()).hexdigest()[:16]
        if got != want:
            raise SystemExit(f"{f} has changed since it was frozen: {got}, not {want}")


def waiting(before: Sequence[Result], part: str) -> set[str]:
    """Pairs that every earlier result calls missing."""
    left = set(before[0][part]["missing"])
    for b in before[1:]:
        left &= set(b[part]["missing"])
    return left


def pick(path: Path, names: set[str], only_counted: bool) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if not only_counted or r["counted"] == "1"]
    rows = [r for r in rows if r["name"] in names]
    if len(rows) != len(names) or len({r["name"] for r in rows}) != len(names):
        raise SystemExit(f"{path.name}: the names to score do not match one pair each")
    return rows


def put(path: Path, rows: Sequence[Mapping[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["id", "twin", "name", "grade", "fee", "twin_fee", "over", "counted"])
        w.writeheader()
        w.writerows(rows)


def unpack(path: Path, folder: Path) -> Result:
    """Writes the rows still to be scored into ``folder`` and returns the first result."""
    body = path.read_bytes()
    if hashlib.sha256(body).hexdigest()[:16] != WAITING:
        raise SystemExit(f"{path.name} has changed since it was written")
    d = json.loads(body)
    put(folder / "pairs.csv", d["pairs"])
    put(folder / "rivals.csv", d["rivals"])
    (folder / "backwards.json").write_text(json.dumps(d["backwards"]))
    first: Result = d["first_result"]
    return first


def run(
    data: Path, shut: Path, before: Sequence[Result], lists: Path | None = None
) -> dict[str, Any]:
    """``lists`` is the folder of the frozen lists, ``data`` unless they were unpacked elsewhere."""
    lists = lists or data
    every = pick(lists / "pairs.csv", waiting(before, EVERY), only_counted=False)
    rival = pick(lists / "rivals.csv", waiting(before, RIVAL), only_counted=True)
    if {r["name"] for r in every if r["counted"] == "1"} != waiting(before, COUNTED):
        raise SystemExit("the earlier results do not agree on which counted pairs are missing")
    with tempfile.TemporaryDirectory() as tmp:
        view = Path(tmp)
        for d in ("nport", "rr", "trusts"):
            (view / d).symlink_to((data / d).resolve())
        (view / "backwards.json").symlink_to((lists / "backwards.json").resolve())
        put(view / "pairs.csv", every)
        put(view / "rivals.csv", rival)
        new: dict[str, Any] = dict(sealed.run(view, shut))
    new["all checks together"] = {}
    for part in (COUNTED, EVERY, RIVAL):
        n = new[part]["scored"] + sum(b[part]["scored"] for b in before)
        ok = new[part]["passed"] + sum(b[part]["passed"] for b in before)
        new["all checks together"][part] = {
            "scored": n,
            "passed": ok,
            "missing": len(new[part]["missing"]),
            "verdict": "pass" if n and n - ok <= n * sealed.MAX_FAIL else "fail",
        }
    return new


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--sealed", type=Path, required=True)
    ap.add_argument("--before", type=Path, nargs="+", default=[])
    ap.add_argument("--waiting", type=Path)
    a = ap.parse_args(argv)
    before = [json.loads(p.read_text(encoding="utf-8")) for p in a.before]
    if a.waiting:
        with tempfile.TemporaryDirectory() as tmp:
            first = unpack(a.waiting, Path(tmp))
            print(json.dumps(run(a.data, a.sealed, [first, *before], Path(tmp)), indent=1))
        return
    if not before:
        ap.error("give --before or --waiting")
    check_frozen(a.data, FROZEN)
    print(json.dumps(run(a.data, a.sealed, before), indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
