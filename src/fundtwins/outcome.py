"""Puts the results of the sealed check on the page: which copies held up, failed or still wait.

Usage: python -m fundtwins.outcome --data DIR --out DIR --results RESULT.json [LATER.json ...]
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from fundtwins.later import COUNTED, EVERY, RIVAL, Result, name_of
from fundtwins.sealed import MAX_LAG, MAX_TE
from fundtwins.site import money


def reason(line: str, dearer: bool) -> str:
    """Why a copy failed, in words."""
    te, gap = line.rpartition(": wobble ")[2].split(", copy minus original ")
    why = []
    if dearer:
        why.append("its fee is no longer lower")
    if float(te) > MAX_TE:
        why.append(f"it wobbled {float(te):.1f}% around the original")
    if float(gap) < -MAX_LAG:
        why.append(f"it returned {-float(gap):.2f} points less")
    return " and ".join(why)


def standing(results: Sequence[Result], part: str) -> dict[str, tuple[str, str]]:
    """pair: ("pass" or "fail" or "wait", why). Pairs named nowhere in the lists passed."""
    out = {}
    for r in results:
        dear = set(r[part]["fee_lost"])
        for line in r[part]["failed"]:
            n = name_of(line)
            out[n] = ("fail", reason(line, n in dear))
    for n in results[-1][part]["missing"]:
        out[n] = ("wait", "")
    return out


def total(results: Sequence[Result], part: str) -> tuple[int, int, int]:
    """Scored, passed, still missing, over all checks."""
    return (
        sum(r[part]["scored"] for r in results),
        sum(r[part]["passed"] for r in results),
        len(results[-1][part]["missing"]),
    )


def words(
    results: Sequence[Result], pairs: Sequence[Mapping[str, str]], meta: Mapping[str, Any]
) -> dict[str, Any]:
    state = standing(results, COUNTED)
    sums = {"pass": 0.0, "fail": 0.0, "wait": 0.0}
    for p in pairs:
        if p["counted"] == "1":
            sums[state.get(p["name"], ("pass", ""))[0]] += float(p["over"])
    n, ok, wait = total(results, COUNTED)
    rn, rok, _ = total(results, RIVAL)
    failed = [k for k, v in state.items() if v[0] == "fail"]
    named = "; ".join(f"{' '.join(k.split())}, because {state[k][1]}" for k in sorted(failed))
    how = [h for h in meta["how"] if h[0] not in ("Still practice", "The test")]
    how.append(
        ["The test", "The copies were named with filings up to 30 June 2025. The year after that "
         "was kept aside unread and scored once. Many rules had been changed after seeing earlier "
         "results, and every change is listed with the code. None was changed after this test, but "
         "faults in the returns were put right after it; the tested list stayed as it was. The luck "
         "verdicts are not part of it: they have not been tested on later years."]
    )  # fmt: skip
    return {
        "line": "Verdicts, fees and fund sizes are as of 30 June 2025. The copies were then tested "
        "on the following year.",
        "top": f"{money(sums['pass'])} a year in fees that a tested copy would save",
        "topnote": f"{ok} near-copies held up in the test year. Another {wait}, worth "
        f"{money(sums['wait'])} a year, still wait for filings that are not out yet. "
        f"{n - ok} did not hold up and are left out of both sums. Every fund counts once, at its "
        "cheapest share class. Not all of it is waste: selling can trigger tax, and big traders "
        "pay for easy trading.",
        "testh": f"{ok} of {n} copies held up in a year they had never seen",
        "test": [
            ["Our copies", n, ok, n - ok, wait],
            ["Cheapest fund in the same group", rn, rok, rn - rok, total(results, RIVAL)[2]],
        ],
        "testnote": f"July 2025 to June 2026. Up to one failure in ten was allowed; ours failed "
        f"{100 * (n - ok) / n:.0f}%. {wait} more copies could not be scored, so this is not the "
        "last word. The two rows do not hold the same funds.",
        "testfail": f"Did not hold up: {named}.",
        "how": how,
        "held": {k: round(v) for k, v in sums.items()},
    }


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True, nargs="+")
    a = ap.parse_args(argv)
    results = [json.loads(p.read_text(encoding="utf-8")) for p in a.results]
    with (a.data / "pairs.csv").open(encoding="utf-8", newline="") as f:
        pairs = list(csv.DictReader(f))
    state = standing(results, EVERY)
    of = {p["id"]: state.get(p["name"], ("pass", "")) for p in pairs}
    meta = json.loads((a.out / "meta.json").read_text(encoding="utf-8"))
    rows = [x.split("\t") for x in (a.out / "funds.csv").read_text("utf-8").splitlines()]
    head = [c for c in rows[0] if c not in ("test", "tnote")]
    lines = ["\t".join([*head, "test", "tnote"])]
    twin = head.index("twin")
    for r in rows[1:]:
        # a copy named only since the test was never in it
        mark = of.get(r[0], ("new", "") if r[twin] else ("", ""))
        lines.append("\t".join([*r[: len(head)], *mark]))
    (a.out / "funds.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    meta |= words(results, pairs, meta)
    (a.out / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(meta["top"], meta["topnote"], meta["testh"], meta["testnote"], meta["testfail"], sep="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
