"""fred-exit-1: do the cached FRED copies of H.15 series equal the Board's own release file?

    uv run python research/lib/fredexit1_check.py

Reads the FRED-origin files named below (read-only; the re-source checker that the quarantine
in DECISIONS 2026-12-08 allows) and the H.15 release zip `fed-h15/2026-12-08/` (`fedh15.py`).
For each pair: days in both, days in only one (up to the FRED file's last day), and the largest
absolute difference. A gate that read only these series reproduces exactly from H.15 when every
common value is equal and no FRED-only day falls in its window. Prints a Markdown table.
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
from snaps import DATA_LONG3_ALFRED_PIN, FRED_DGS10_PIN, PARKED_GATES_FRED_PIN  # noqa: E402

H15_SNAP = "2026-12-08"
API = FRED_DGS10_PIN.replace("DGS10", "{sid}")  # FRED API copies of 2026-11-13 (backfill)
LONG3 = DATA_LONG3_ALFRED_PIN + "/{sid}.csv"  # ALFRED vintage 2025-11-10 (data-long-3)
PG = PARKED_GATES_FRED_PIN + "/{sid}.csv"  # fredgraph.csv copies (parked-gates-1)
PAIRS = [
    (API, ["DGS10", "DGS2", "DGS30", "DGS3MO", "DFF"]),
    (LONG3, ["DGS1", "DGS2", "DGS5", "DGS7", "DGS10", "DGS20", "DGS30", "DTB3"]),
    (LONG3, ["GS1", "GS2", "GS5", "GS7", "GS10", "GS20", "GS30", "TB3MS"]),
    (PG, ["DGS10"]),
]


def read_fred(path: Path) -> dict[date, float]:
    """{day: value} from a FRED API JSON or a fredgraph/alfredgraph CSV; '.' and blanks dropped."""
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


def compare(fred: dict[date, float], h15: dict[date, float]) -> tuple[int, int, int, float]:
    """(days in both, FRED-only days, H.15-only days up to FRED's last day, max |difference|)."""
    last = max(fred)
    h = {d: v for d, v in h15.items() if d <= last}
    both = fred.keys() & h.keys()
    diff = max((abs(fred[d] - h[d]) for d in both), default=float("nan"))
    return len(both), len(fred.keys() - h.keys()), len(h.keys() - fred.keys()), diff


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    head = "FRED copy | Series | H.15 name | First | Last | Both | FRED only | H.15 only | Max diff"
    print(f"| {head} |")
    print("|---|---|---|---|---|---:|---:|---:|---:|")
    for pattern, ids in PAIRS:
        h15 = fedh15.load(root, H15_SNAP, ids)
        for sid in ids:
            fred = read_fred(root / pattern.format(sid=sid))
            n, fo, ho, mx = compare(fred, h15[sid])
            print(
                f"| `{pattern.split('/')[0]}` | {sid} | {fedh15.FRED_TO_H15[sid]} | {min(fred)} | "
                f"{max(fred)} | {n} | {fo} | {ho} | {mx:.4f} |"
            )


if __name__ == "__main__":  # pragma: no cover
    main()
