"""Lane held-rows-rebuild-2: coverage of the Dallas Fed real-time OECD unemployment files.

Prints metadata only (sheet names, number of vintage columns, first and last vintage, first and
last observation period); no data value. Reads the files fetched by `heldrebuild2_fetch.py`
under `<cache>/held-rows-rebuild-2/<SNAP>/dallasfed-oecd/`.

    uv run python -I research/lib/p8audit.py research/lib/heldrebuild2.py
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Sequence
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from heldrebuild2_fetch import BASE, DALLAS_FILES  # noqa: E402

YM = tuple[int, int]


def _num(x: object) -> float | None:
    if isinstance(x, bool):
        return None
    if isinstance(x, int | float):
        return float(x)
    return None


def coverage(grid: Sequence[Sequence[object]], to_ym: Callable[[float], YM]) -> dict[str, object]:
    """Vintage and observation span of one Dallas Fed sheet (row-major cell values).

    Data rows: column B a period number (1-4 quarter or 1-12 month), column C the year; the row
    just above the first data row holds each issue's date (a spreadsheet date number) from
    column D on. An observation period counts only if some vintage has a number for it. Returns
    counts and spans, no values."""
    first = next(
        (
            r
            for r, row in enumerate(grid)
            if len(row) > 2
            and (p := _num(row[1])) is not None
            and 1 <= p <= 12
            and (y := _num(row[2])) is not None
            and y > 1900
        ),
        None,
    )
    if first is None:
        return {"vintages": 0}
    hdr = grid[first - 1]
    vints = sorted(
        {to_ym(d) for c in range(3, len(hdr)) if (d := _num(hdr[c])) is not None and d > 0}
    )
    periods = [
        (int(y), int(p))
        for row in grid[first:]
        if len(row) > 3
        and (p := _num(row[1])) is not None
        and (y := _num(row[2])) is not None
        and any(_num(v) is not None for v in row[3:])
    ]
    maxp = max(p for _, p in periods) if periods else 0
    return {
        "vintages": len(vints),
        "first_vintage": vints[0] if vints else None,
        "last_vintage": vints[-1] if vints else None,
        "freq": "monthly" if maxp > 4 else "quarterly",
        "first_period": min(periods) if periods else None,
        "last_period": max(periods) if periods else None,
    }


def main() -> None:  # pragma: no cover - reads the cache
    import xlrd

    from grimstrade.cache import cache_root

    base = cache_root() / BASE / "dallasfed-oecd"
    for name in DALLAS_FILES:
        f = base / name
        if not f.exists():
            print(f"{name}: not on disk")
            continue
        bk = xlrd.open_workbook(str(f))
        for sh in bk.sheets():
            grid = [sh.row_values(r) for r in range(sh.nrows)]
            cov = coverage(grid, lambda d, md=bk.datemode: xlrd.xldate_as_tuple(d, md)[:2])
            print(name, repr(sh.name), sh.nrows, "x", sh.ncols, cov, flush=True)


if __name__ == "__main__":
    main()
