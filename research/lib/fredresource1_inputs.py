"""fred-resource-1: are the switched shared loaders' outputs the same as from the FRED copies?

    uv run python research/lib/fredresource1_inputs.py

Builds each loader's output twice, once from the primary sources (`fredsub`, the new path) and once
from the retired FRED copies (the old path, by emptying `fredsub.COPY_LAST` for the run), and
compares them. Statistics only: counts of items and of unequal items, the largest difference.
Gate inputs checked (no gate is re-run or re-scored):

- W33 `margin-susceptibles` (parked-gates-1): Z.1 receivables and market value -> the dose
  `susceptible_dose` and its 3- and 6-month known versions.
- R32 (parked-gates-1b): DGS10 month-end yields and CPIUFDSL, as the gate parses them.
- pooled-2 (`pooled2.load_bonds`, `load_fx_daily`): the US bond and G10 FX specs every pooled-2
  rule test reads (ts-carry family W76/W78/W79, R76 and the other pooled-2 rows).
Plus the other switched loaders: every data-long-3 id (`long_x_build.alfred`), data-long-4
CPIAUCNS, `macro.py`'s DFF / DGS10 / T10Y2Y features, `combo2_longrun.dgs10`.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import fredsub  # noqa: E402


@contextmanager
def old_path() -> Iterator[None]:
    """Route the switched loaders back to the FRED copies for the duration."""
    saved = {k: dict(v) for k, v in fredsub.COPY_LAST.items()}
    files = dict(fredsub.COPY_FILES)
    for v in fredsub.COPY_LAST.values():
        v.clear()
    fredsub.COPY_FILES.clear()
    try:
        yield
    finally:
        for k, v in saved.items():
            fredsub.COPY_LAST[k].update(v)
        fredsub.COPY_FILES.update(files)


def flat(x: Any) -> list[Any]:
    """Flatten nested lists/tuples/dicts/arrays/Steps into a list of leaves (for comparison)."""
    import numpy as np

    if isinstance(x, dict):
        return [y for k in sorted(x, key=str) for y in [k, *flat(x[k])]]
    if isinstance(x, (list, tuple)):
        return [y for e in x for y in flat(e)]
    if isinstance(x, np.ndarray):
        return [float(v) for v in x.ravel()]
    if hasattr(x, "__dict__") and not isinstance(x, (int, float, str)):
        return [y for k in sorted(vars(x)) for y in [k, *flat(vars(x)[k])]]
    return [x]


def diff(a: Any, b: Any) -> tuple[int, int, float]:
    """(leaves, unequal leaves, max abs difference among numeric leaves); NaN == NaN."""
    fa, fb = flat(a), flat(b)
    if len(fa) != len(fb):
        return max(len(fa), len(fb)), abs(len(fa) - len(fb)), math.inf
    n_bad, mx = 0, 0.0
    for x, y in zip(fa, fb, strict=True):
        if isinstance(x, float) and isinstance(y, float):
            if math.isnan(x) and math.isnan(y):
                continue
            if x != y:
                n_bad += 1
                mx = max(mx, abs(x - y))
        elif x != y:
            n_bad += 1
    return len(fa), n_bad, mx


def check(name: str, fn: Callable[[], Any]) -> str:
    new = fn()
    with old_path():
        old = fn()
    n, bad, mx = diff(new, old)
    return f"| {name} | {n} | {bad} | {mx:.3g} |"


def main() -> None:  # pragma: no cover - needs the cache
    import long_macro_build as lmb
    import long_x_build as lb
    import parkedgates1 as pg
    import parkedgates1_events as ev
    import pooled2

    rows = ["| Loader output | Leaves | Unequal | Max abs diff |", "|---|---:|---:|---:|"]

    def w33() -> Any:
        recv = ev.parse_fred(pg._read(f"fred/{pg.SNAP}/{pg.RECV}.csv"), pg.LAST)
        mv = ev.parse_fred(pg._read(f"fred/{pg.SNAP}/{pg.MV}.csv"), pg.LAST)
        sq = ev.susceptible_dose(recv, mv)
        return [recv, mv, sq, ev.monthly_known(sq, 3), ev.monthly_known(sq, 6)]

    def r32() -> Any:
        ye = ev.month_end_values(
            ev.parse_fred_daily(pg._read(f"fred/{pg.SNAP}/{pg.DGS10}.csv"), pg.LAST)
        )
        cpi = ev.parse_fred_monthly(pg._read(f"fred/{pg.SNAP}/{pg.FOOD}.csv"), pg.LAST)
        return [ye, cpi]

    rows.append(check("W33 inputs (Z.1 receivables, market value, dose, known 3/6 m)", w33))
    rows.append(check("R32 inputs (DGS10 month-end, CPIUFDSL)", r32))
    rows.append(check("pooled-2 `load_bonds()`", pooled2.load_bonds))
    rows.append(check("pooled-2 `load_fx_daily()`", pooled2.load_fx_daily))
    ids = sorted(fredsub.COPY_LAST["data-long-3"])
    same = []
    for i in ids:
        r = check(f"`long_x_build.alfred('{i}')`", lambda i=i: lb.alfred(i))
        if r.split("|")[3].strip() == "0":
            same.append(i)
        else:
            rows.append(r)
    rows.append(f"| `long_x_build.alfred`, the other {len(same)} ids | - | 0 | 0 |")
    rows.append(check("`long_x_build.panel()`", lb.panel))
    rows.append(check("data-long-4 `alfred4('CPIAUCNS')`", lambda: lmb.alfred4("CPIAUCNS")))

    from wide58 import parse_fred_csv

    from grimstrade.cache import cache_root

    root = cache_root()
    for rel in [r for r in fredsub.COPY_FILES if r.startswith("wide-")]:
        rows.append(check(f"`read_copy` {rel} (parsed)", lambda rel=rel: parse_fred_csv(
            fredsub.read_copy(root, rel))))  # fmt: skip

    import macro

    api_ids = sorted(fredsub.COPY_LAST["fred-api"])  # taken before old_path() empties it

    def mac() -> Any:
        return [macro.market_records(s) for s in api_ids]

    rows.append(check("`macro.market_records`, every id in COPY_LAST fred-api", mac))

    import combo2_longrun

    def combo2_old() -> Any:  # the code combo2_longrun.dgs10 had before the switch
        import json

        from snaps import latest_dated

        path = latest_dated(combo2_longrun.ROOT / "fred" / "api" / "latest" / "DGS10", ".json")
        out = {}
        for o in json.loads(path.read_text())["observations"]:
            if o["value"] not in (".", ""):
                d = date.fromisoformat(o["date"])
                out[(d.year, d.month)] = float(o["value"]) / 100
        return out

    n, bad, mx = diff(combo2_longrun.dgs10(), combo2_old())
    rows.append(f"| `combo2_longrun.dgs10()` | {n} | {bad} | {mx:.3g} |")
    print("\n".join(rows))


if __name__ == "__main__":  # pragma: no cover
    main()
