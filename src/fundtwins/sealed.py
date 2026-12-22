"""The one-time check on the sealed year. Only the holder of the sealed folder runs this, once.

Usage: python -m fundtwins.sealed --data DIR --sealed DIR

A pair passes when the copy, over the twelve sealed months, wobbled at most 1.5% a year around the
original, returned no less than the original minus 0.5 points, and still charged less at the
newest prospectus. The claim fails when more than one pair in ten fails. Pairs without all twelve
months are listed apart and never counted as a pass.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

from fundtwins import panel, tables
from fundtwins.assemble import METALS, fees, quarterly
from fundtwins.pipeline import CUT

MAX_TE = 1.5
MAX_LAG = 0.5
MAX_FAIL = 0.10


def score(
    pairs: Sequence[Mapping[str, str]],
    returns: Mapping[str, Mapping[int, float]],
    fee: Mapping[str, float],
    first: int,
) -> dict[str, object]:
    ok: list[str] = []
    bad: list[str] = []
    gone: list[str] = []
    dear: list[str] = []
    for p in pairs:
        a, b = returns.get(p["id"], {}), returns.get(p["twin"], {})
        step = 3 if p["id"] in METALS else 1
        when = range(first + step - 1, first + 12, step)
        if not all(m in a and m in b for m in when):
            gone.append(p["name"])
            continue
        d = np.array([b[m] - a[m] for m in when])
        te = float(d.std(ddof=1) * np.sqrt(12 / step))
        old = fee.get(p["id"], float(p["fee"]))
        new = fee.get(p["twin"], float(p["twin_fee"]))
        if new >= old:
            dear.append(p["name"])
        good = te <= MAX_TE and float(d.sum()) >= -MAX_LAG and new < old
        line = f"{p['name']}: wobble {te:.2f}, copy minus original {d.sum():+.2f}"
        (ok if good else bad).append(line)
    n = len(ok) + len(bad)
    return {
        "pairs": len(pairs),
        "scored": n,
        "passed": len(ok),
        "failed": bad,
        "fee_lost": dear,
        "missing": gone,
        "verdict": "pass" if n and len(bad) <= n * MAX_FAIL else "fail",
        "months": f"{tables.month_name(first)} to {tables.month_name(first + 11)}",
    }


def run(data: Path, sealed: Path) -> dict[str, dict[str, object]]:
    cut = tables.month(CUT)
    assert cut is not None
    paths = sorted((sealed / "nport").glob("*_return.csv"))
    # filings that straddle the cut-off have months on both sides, needed to put them in order
    raw, ends = panel.read([*sorted((data / "nport").glob("*_return.csv"))[-6:], *paths])
    known = data / "backwards.json"
    swapped = set(json.loads(known.read_text())) if known.exists() else set()
    series: dict[str, dict[str, dict[int, float]]] = defaultdict(dict)
    for path in paths:
        with path.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                c = r["class"] or r["series"]
                if c in raw and c not in series[r["series"]]:
                    months = raw[c]
                    if r["series"] in swapped:
                        months = panel.swap(months, ends[c])
                    series[r["series"]][c] = panel.clean(months)
    fee = {**fees(data), **fees(sealed)}
    returns: dict[str, dict[int, float]] = {}
    for classes in series.values():
        full = {c: r for c, r in classes.items() if r}
        if full:
            returns |= panel.align(full, fee)[0]
    for tick in METALS:
        got = quarterly([data / "trusts" / f"{tick}.csv", sealed / "trusts" / f"{tick}.csv"])
        returns[tick] = got
    with (data / "pairs.csv").open(encoding="utf-8", newline="") as f:
        pairs = list(csv.DictReader(f))
    after = fees(sealed)
    counted = [p for p in pairs if p["counted"] == "1"]
    out = {
        "counted pairs": score(counted, returns, after, cut + 1),
        "every share class": score(pairs, returns, after, cut + 1),
    }
    if (data / "rivals.csv").exists():
        with (data / "rivals.csv").open(encoding="utf-8", newline="") as f:
            rival = [r for r in csv.DictReader(f) if r["counted"] == "1"]
        out["rival, same funds: cheapest in the group"] = score(rival, returns, after, cut + 1)
    return out


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--sealed", type=Path, required=True)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.data, a.sealed), indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
