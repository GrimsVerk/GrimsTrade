"""fred-resource-1: do the primary-source files reproduce the cached FRED copies? (statistics only)

    uv run python research/lib/fredresource1_check.py [--json OUT]

For every FRED copy of a public-domain US series named in `COPIES` (read-only, under the
transition rule of DECISIONS 2026-12-08), loads the same FRED id from its publisher via
`fredsub.load` and compares, up to the FRED file's last date: dates in both, dates on one side
only, number of dates whose values differ by more than 1e-9, the largest absolute and relative
differences with their dates. Prints a Markdown table; never prints a data row. The FRED copies
are kept, not used for new work; this check documents the provenance of the replacements (the
table in `research/fred-resource-1.md` comes from this script).
"""

from __future__ import annotations

import csv
import io
import json
import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import fredsub  # noqa: E402
from fredexit1_check import read_fred  # noqa: E402
from snaps import DATA_LONG3_ALFRED_PIN, DATA_LONG4_ALFRED_PIN, PARKED_GATES_FRED_PIN  # noqa: E402

TOL = 1e-9
API = "fred/api/latest/{sid}/2026-11-13.json"  # FRED API copies (backfill, 2026-11-13)
COPIES: list[tuple[str, list[str]]] = [
    (API, ["DFF", "DGS10", "DGS2", "DGS30", "DGS3MO", "FEDFUNDS", "T10Y2Y", "T10Y3M", "WALCL",
           "M2SL", "DTWEXBGS", "INDPRO", "CPIAUCSL", "PAYEMS", "DCOILWTICO"]),
    (DATA_LONG3_ALFRED_PIN + "/{sid}.csv",
     ["DGS1", "DGS2", "DGS5", "DGS7", "DGS10", "DGS20", "DGS30", "DTB3", "GS1", "GS2", "GS5",
      "GS7", "GS10", "GS20", "GS30", "TB3MS", "DEXJPUS", "DEXUSUK", "DEXSZUS", "DEXCAUS",
      "DEXUSEU", "DEXUSAL", "DEXUSNZ", "DEXSDUS", "DEXNOUS", "PPIACO", "WPU01", "WPU012",
      "WPU0121", "WPU013", "WPU0211", "WPU051", "WPU0531", "WPU0561", "WPU10", "WPU101",
      "WPU102", "WPU1022", "DCOILWTICO"]),
    (DATA_LONG4_ALFRED_PIN + "/{sid}.csv", ["CPIAUCNS"]),
    (PARKED_GATES_FRED_PIN + "/{sid}.csv",
     ["BOGZ1FL663067003Q", "BOGZ1LM893064105Q", "DGS10", "CPIUFDSL"]),
    ("wide-58/fred/fred-{sid}.csv", ["PRS85006173"]),
    ("wide-60/fred/2026-12-07/{sid}.csv",
     ["INVEST", "USGSEC", "LOANS", "LTDACBM027SBOG", "DPSACBM027SBOG", "H8B3094NCBAM"]),
    ("wide-35/fred/2026-12-02/{sid}.csv", ["ICSA", "ICNSA"]),
    ("wide-59/fred/2026-12-07/{sid}.csv", ["HOUST", "PERMIT"]),
    # the newest vintage column (2025-11-30) of wide-32's last ALFRED file
    ("wide-32/alfred/2026-12-02/{sid}_2024-12-31_2025-11-30.csv", ["REVOLSL"]),
]  # fmt: skip


def read_copy_file(path: Path) -> dict[date, float]:
    """A FRED copy; for a multi-column alfredgraph CSV, its newest vintage (last column)."""
    head = path.read_text().split("\n", 1)[0].split(",")
    if path.suffix == ".json" or len(head) <= 2:
        return read_fred(path)
    out: dict[date, float] = {}
    for r in csv.reader(io.StringIO(path.read_text())):
        if r and r[0] != head[0] and r[-1] not in (".", ""):
            out[date.fromisoformat(r[0])] = float(r[-1])
    return out


def compare(fred: dict[date, float], prim: dict[date, float]) -> dict[str, object]:
    """Statistics of a FRED copy against the primary series, up to the FRED copy's last date."""
    last = max(fred)
    p = {d: v for d, v in prim.items() if min(fred) <= d <= last}
    both = sorted(fred.keys() & p.keys())
    out: dict[str, object] = {
        "fred_first": str(min(fred)), "fred_last": str(last),
        "prim_first": str(min(prim)) if prim else "", "prim_last": str(max(prim)) if prim else "",
        "both": len(both), "fred_only": len(fred.keys() - p.keys()),
        "prim_only": len(p.keys() - fred.keys()),
    }  # fmt: skip
    n_diff, mabs, dabs, mrel, drel = 0, 0.0, "", 0.0, ""
    for d in both:
        a = abs(fred[d] - p[d])
        if a > TOL:
            n_diff += 1
        if a > mabs:
            mabs, dabs = a, str(d)
        r = a / abs(fred[d]) if fred[d] else (0.0 if a == 0 else math.inf)
        if r > mrel:
            mrel, drel = r, str(d)
    first_diff = next((str(d) for d in both if abs(fred[d] - p[d]) > TOL), "")
    out.update(n_diff=n_diff, max_abs=mabs, max_abs_date=dabs, max_rel=mrel, max_rel_date=drel,
               first_diff=first_diff)  # fmt: skip
    return out


def main(argv: list[str]) -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    rows = []
    for pattern, ids in COPIES:
        for sid in ids:
            path = root / pattern.format(sid=sid)
            if not path.exists():
                rows.append({"copy": pattern.format(sid=sid), "sid": sid, "error": "no FRED copy"})
                continue
            try:
                prim = fredsub.load(sid, root)
            except Exception as e:  # noqa: BLE001 - report and go on
                rows.append({"copy": pattern.format(sid=sid), "sid": sid, "error": repr(e)[:120]})
                continue
            rows.append({"copy": pattern.format(sid=sid), "sid": sid,
                         **compare(read_copy_file(path), prim)})  # fmt: skip
    head = ("FRED copy | FRED id | FRED first | FRED last | Both | FRED only | Primary only | "
            "Differ | Max abs (date) | Max rel (date)")  # fmt: skip
    print(f"| {head} |\n|---|---|---|---|---:|---:|---:|---:|---|---|")
    for r in rows:
        folder = str(r["copy"]).split("/")[0]
        if "error" in r:
            print(f"| `{folder}` | {r['sid']} | - | - | - | - | - | - | {r['error']} | - |")
            continue
        print(
            f"| `{folder}` | {r['sid']} | {r['fred_first']} | {r['fred_last']} | {r['both']} | "
            f"{r['fred_only']} | {r['prim_only']} | {r['n_diff']} | "
            f"{r['max_abs']:.6g} ({r['max_abs_date'] or '-'}) | "
            f"{r['max_rel']:.3g} ({r['max_rel_date'] or '-'}) |"
        )
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
