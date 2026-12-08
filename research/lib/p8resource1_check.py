"""p8-resource-1: do the primary-source files reproduce the cached P8 copies? (statistics only)

    uv run python research/lib/p8resource1_check.py [--json OUT]

For every P8 copy of a public-domain US series named in `COPIES` (read-only, under the
transition rule of DECISIONS 2026-12-08), loads the same P8 id from its publisher via
`p8sub.load` and compares, up to the P8 file's last date: dates in both, dates on one side
only, number of dates whose values differ by more than 1e-9, the largest absolute and relative
differences with their dates. Prints a Markdown table; never prints a data row. The P8 copies
are kept, not used for new work; this check documents the provenance of the replacements (the
table in `research/p8-resource-1.md` comes from this script).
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

import p8sub  # noqa: E402
from p8exit1_check import read_p8  # noqa: E402
from snaps import (  # noqa: E402
    DATA_LONG3_P8V_PIN,
    DATA_LONG4_P8V_PIN,
    PARKED_GATES_P8_PIN,
    p8path,  # noqa: E402
)

TOL = 1e-9
API = p8path("<P8>/api/latest/{sid}/2026-11-13.json")  # P8 API copies (backfill, 2026-11-13)
COPIES: list[tuple[str, list[str]]] = [
    (
        API,
        [
            "H.15 RIFSPFF_N.D",
            "H.15 RIFLGFCY10_N.B",
            "H.15 RIFLGFCY02_N.B",
            "H.15 RIFLGFCY30_N.B",
            "H.15 RIFLGFCM03_N.B",
            "H.15 RIFSPFF_N.M",
            "H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B",
            "H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B",
            "H.4.1 RESPPMA_N.WW",
            "H.6 M2.M",
            "H.10 JRXWTFB_N.B",
            "G.17 IP.B50001.S",
            "BLS CUSR0000SA0",
            "BLS CES0000000001",
            "EIA RWTC",
        ],
    ),
    (
        DATA_LONG3_P8V_PIN + "/{sid}.csv",
        [
            "H.15 RIFLGFCY01_N.B",
            "H.15 RIFLGFCY02_N.B",
            "H.15 RIFLGFCY05_N.B",
            "H.15 RIFLGFCY07_N.B",
            "H.15 RIFLGFCY10_N.B",
            "H.15 RIFLGFCY20_N.B",
            "H.15 RIFLGFCY30_N.B",
            "H.15 RIFSGFSM03_N.B",
            "H.15 RIFLGFCY01_N.M",
            "H.15 RIFLGFCY02_N.M",
            "H.15 RIFLGFCY05_N.M",
            "H.15 RIFLGFCY07_N.M",
            "H.15 RIFLGFCY10_N.M",
            "H.15 RIFLGFCY20_N.M",
            "H.15 RIFLGFCY30_N.M",
            "H.15 RIFSGFSM03_N.M",
            "H.10 RXI_N.B.JA",
            "H.10 RXI$US_N.B.UK",
            "H.10 RXI_N.B.SZ",
            "H.10 RXI_N.B.CA",
            "H.10 RXI$US_N.B.EU",
            "H.10 RXI$US_N.B.AL",
            "H.10 RXI$US_N.B.NZ",
            "H.10 RXI_N.B.SD",
            "H.10 RXI_N.B.NO",
            "BLS WPU00000000",
            "WPU01",
            "WPU012",
            "WPU0121",
            "WPU013",
            "WPU0211",
            "WPU051",
            "WPU0531",
            "WPU0561",
            "WPU10",
            "WPU101",
            "WPU102",
            "WPU1022",
            "EIA RWTC",
        ],
    ),
    (DATA_LONG4_P8V_PIN + "/{sid}.csv", ["BLS CUUR0000SA0"]),
    (
        PARKED_GATES_P8_PIN + "/{sid}.csv",
        ["Z.1 FL663067003.Q", "Z.1 LM893064105.Q", "H.15 RIFLGFCY10_N.B", "BLS CUSR0000SAF1"],
    ),
    (p8path("wide-58/<P8>/<P8>-{sid}.csv"), ["PRS85006173"]),
    (
        p8path("wide-60/<P8>/2026-12-07/{sid}.csv"),
        [
            "H.8 B1002NCBAM",
            "H.8 B1003NCBAM",
            "H.8 B1020NCBAM",
            "H.8 B1072NCBAM",
            "H.8 B1058NCBAM",
            "H.8 B3094NCBAM",
        ],
    ),
    (
        p8path("wide-35/<P8>/2026-12-02/{sid}.csv"),
        ["ETA 539 initial claims SA", "ETA 539 initial claims NSA"],
    ),
    (
        p8path("wide-59/<P8>/2026-12-07/{sid}.csv"),
        ["Census NRC starts total SAAR", "Census NRC permits total SAAR"],
    ),
    # the newest vintage column (2025-11-30) of wide-32's last P8 vintage file
    (p8path("wide-32/<P8V>/2026-12-02/{sid}_2024-12-31_2025-11-30.csv"), ["G.19 DTCTLR.M"]),
]


def read_copy_file(path: Path) -> dict[date, float]:
    """A P8 copy; for a multi-column P8 vintage CSV, its newest vintage (last column)."""
    head = path.read_text().split("\n", 1)[0].split(",")
    if path.suffix == ".json" or len(head) <= 2:
        return read_p8(path)
    out: dict[date, float] = {}
    for r in csv.reader(io.StringIO(path.read_text())):
        if r and r[0] != head[0] and r[-1] not in (".", ""):
            out[date.fromisoformat(r[0])] = float(r[-1])
    return out


def compare(p8: dict[date, float], prim: dict[date, float]) -> dict[str, object]:
    """Statistics of a P8 copy against the primary series, up to the P8 copy's last date."""
    last = max(p8)
    p = {d: v for d, v in prim.items() if min(p8) <= d <= last}
    both = sorted(p8.keys() & p.keys())
    out: dict[str, object] = {
        "p8_first": str(min(p8)), "p8_last": str(last),
        "prim_first": str(min(prim)) if prim else "", "prim_last": str(max(prim)) if prim else "",
        "both": len(both), "p8_only": len(p8.keys() - p.keys()),
        "prim_only": len(p.keys() - p8.keys()),
    }  # fmt: skip
    n_diff, mabs, dabs, mrel, drel = 0, 0.0, "", 0.0, ""
    for d in both:
        a = abs(p8[d] - p[d])
        if a > TOL:
            n_diff += 1
        if a > mabs:
            mabs, dabs = a, str(d)
        r = a / abs(p8[d]) if p8[d] else (0.0 if a == 0 else math.inf)
        if r > mrel:
            mrel, drel = r, str(d)
    first_diff = next((str(d) for d in both if abs(p8[d] - p[d]) > TOL), "")
    out.update(n_diff=n_diff, max_abs=mabs, max_abs_date=dabs, max_rel=mrel, max_rel_date=drel,
               first_diff=first_diff)  # fmt: skip
    return out


def main(argv: list[str]) -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    rows = []
    for pattern, ids in COPIES:
        for sid in ids:
            path = root / p8path(pattern.format(sid=sid))
            if not path.exists():
                rows.append({"copy": pattern.format(sid=sid), "sid": sid, "error": "no P8 copy"})
                continue
            try:
                prim = p8sub.load(sid, root)
            except Exception as e:  # noqa: BLE001 - report and go on
                rows.append({"copy": pattern.format(sid=sid), "sid": sid, "error": repr(e)[:120]})
                continue
            rows.append({"copy": pattern.format(sid=sid), "sid": sid,
                         **compare(read_copy_file(path), prim)})  # fmt: skip
    head = ("P8 copy | P8 id | P8 first | P8 last | Both | P8 only | Primary only | "
            "Differ | Max abs (date) | Max rel (date)")  # fmt: skip
    print(f"| {head} |\n|---|---|---|---|---:|---:|---:|---:|---|---|")
    for r in rows:
        folder = str(r["copy"]).split("/")[0]
        if "error" in r:
            print(f"| `{folder}` | {r['sid']} | - | - | - | - | - | - | {r['error']} | - |")
            continue
        print(
            f"| `{folder}` | {r['sid']} | {r['p8_first']} | {r['p8_last']} | {r['both']} | "
            f"{r['p8_only']} | {r['prim_only']} | {r['n_diff']} | "
            f"{r['max_abs']:.6g} ({r['max_abs_date'] or '-'}) | "
            f"{r['max_rel']:.3g} ({r['max_rel_date'] or '-'}) |"
        )
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
