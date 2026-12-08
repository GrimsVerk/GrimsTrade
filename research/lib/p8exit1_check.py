"""p8-exit-1: do the cached P8 copies of H.15 series equal the Board's own release file?

    uv run python research/lib/p8exit1_check.py

Reads the P8-origin files named below (read-only; the re-source checker that the quarantine
in DECISIONS 2026-12-08 allows) and the H.15 release zip `fed-h15/2026-12-08/` (`fedh15.py`).
For each pair: days in both, days in only one (up to the P8 file's last day), and the largest
absolute difference. A gate that read only these series reproduces exactly from H.15 when every
common value is equal and no P8-only day falls in its window. Prints a Markdown table.
"""

from __future__ import annotations

import csv
import io
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import fedh15  # noqa: E402
from snaps import DATA_LONG3_P8V_PIN, PARKED_GATES_P8_PIN, p8path  # noqa: E402

H15_SNAP = "2026-12-08"
API = p8path("<P8>/api/latest/{sid}/2026-11-13.json")  # P8 API copies of 2026-11-13 (backfill)
LONG3 = DATA_LONG3_P8V_PIN + "/{sid}.csv"  # P8 vintage 2025-11-10 (data-long-3)
PG = PARKED_GATES_P8_PIN + "/{sid}.csv"  # P8 graph CSV copies (parked-gates-1)
PAIRS = [
    (
        API,
        [
            "H.15 RIFLGFCY10_N.B",
            "H.15 RIFLGFCY02_N.B",
            "H.15 RIFLGFCY30_N.B",
            "H.15 RIFLGFCM03_N.B",
            "H.15 RIFSPFF_N.D",
        ],
    ),
    (
        LONG3,
        [
            "H.15 RIFLGFCY01_N.B",
            "H.15 RIFLGFCY02_N.B",
            "H.15 RIFLGFCY05_N.B",
            "H.15 RIFLGFCY07_N.B",
            "H.15 RIFLGFCY10_N.B",
            "H.15 RIFLGFCY20_N.B",
            "H.15 RIFLGFCY30_N.B",
            "H.15 RIFSGFSM03_N.B",
        ],
    ),
    (
        LONG3,
        [
            "H.15 RIFLGFCY01_N.M",
            "H.15 RIFLGFCY02_N.M",
            "H.15 RIFLGFCY05_N.M",
            "H.15 RIFLGFCY07_N.M",
            "H.15 RIFLGFCY10_N.M",
            "H.15 RIFLGFCY20_N.M",
            "H.15 RIFLGFCY30_N.M",
            "H.15 RIFSGFSM03_N.M",
        ],
    ),
    (PG, ["H.15 RIFLGFCY10_N.B"]),
]


def read_p8(path: Path) -> dict[date, float]:
    """{day: value} from a P8 API JSON or a P8 graph/vintage CSV; '.' and blanks dropped."""
    text = path.read_text()
    out: dict[date, float] = {}
    if path.suffix == ".json":
        for o in json.loads(text)["observations"]:
            if o["value"] not in (".", ""):
                out[date.fromisoformat(o["date"])] = float(o["value"])
        return out
    rows = csv.reader(io.StringIO(text))
    next(rows)
    for r in rows:
        if len(r) >= 2 and r[1] not in (".", ""):
            out[date.fromisoformat(r[0])] = float(r[1])
    return out


def compare(p8: dict[date, float], h15: dict[date, float]) -> tuple[int, int, int, float]:
    """(days in both, P8-only days, H.15-only days up to P8's last day, max |difference|)."""
    last = max(p8)
    h = {d: v for d, v in h15.items() if d <= last}
    both = p8.keys() & h.keys()
    diff = max((abs(p8[d] - h[d]) for d in both), default=float("nan"))
    return len(both), len(p8.keys() - h.keys()), len(h.keys() - p8.keys()), diff


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    head = "P8 copy | Series | H.15 name | First | Last | Both | P8 only | H.15 only | Max diff"
    print(f"| {head} |")
    print("|---|---|---|---|---|---:|---:|---:|---:|")
    for pattern, ids in PAIRS:
        h15 = fedh15.load(root, H15_SNAP, ids)
        for sid in ids:
            p8 = read_p8(root / p8path(pattern.format(sid=sid)))
            n, fo, ho, mx = compare(p8, h15[sid])
            print(
                f"| `{pattern.split('/')[0]}` | {sid} | {fedh15.P8_TO_H15[sid]} | {min(p8)} | "
                f"{max(p8)} | {n} | {fo} | {ho} | {mx:.4f} |"
            )


if __name__ == "__main__":  # pragma: no cover
    main()
