"""p8-resource-1: are the switched shared loaders' outputs the same as from the P8 copies?

    uv run python research/lib/p8resource1_inputs.py

Builds each loader's output twice, once from the primary sources (`p8sub`, the new path) and once
from the retired P8 copies (the old path, by emptying `p8sub.COPY_LAST` for the run), and
compares them. Statistics only: counts of items and of unequal items, the largest difference.
Gate inputs checked (no gate is re-run or re-scored):

- W33 `margin-susceptibles` (parked-gates-1): Z.1 receivables and market value -> the dose
  `susceptible_dose` and its 3- and 6-month known versions.
- R32 (parked-gates-1b): H.15 RIFLGFCY10_N.B month-end yields and BLS CUSR0000SAF1, as the gate parses them.
- pooled-2 (`pooled2.load_bonds`, `load_fx_daily`): the US bond and G10 FX specs every pooled-2
  rule test reads (ts-carry family W76/W78/W79, R76 and the other pooled-2 rows).
Plus the other switched loaders: every data-long-3 id (`long_x_build.p8v`), data-long-4
BLS CUUR0000SA0, `macro.py`'s H.15 RIFSPFF_N.D / H.15 RIFLGFCY10_N.B / H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B features, `combo2_longrun.dgs10`.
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

import p8sub  # noqa: E402
from snaps import p8path  # noqa: E402


@contextmanager
def old_path() -> Iterator[None]:
    """Route the switched loaders back to the P8 copies for the duration."""
    saved = {k: dict(v) for k, v in p8sub.COPY_LAST.items()}
    files = dict(p8sub.COPY_FILES)
    for v in p8sub.COPY_LAST.values():
        v.clear()
    p8sub.COPY_FILES.clear()
    try:
        yield
    finally:
        for k, v in saved.items():
            p8sub.COPY_LAST[k].update(v)
        p8sub.COPY_FILES.update(files)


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
        recv = ev.parse_p8(pg._read(p8path(f"<P8>/{pg.SNAP}/{pg.RECV}.csv")), pg.LAST)
        mv = ev.parse_p8(pg._read(p8path(f"<P8>/{pg.SNAP}/{pg.MV}.csv")), pg.LAST)
        sq = ev.susceptible_dose(recv, mv)
        return [recv, mv, sq, ev.monthly_known(sq, 3), ev.monthly_known(sq, 6)]

    def r32() -> Any:
        ye = ev.month_end_values(
            ev.parse_p8_daily(pg._read(p8path(f"<P8>/{pg.SNAP}/{pg.UST10Y}.csv")), pg.LAST)
        )
        cpi = ev.parse_p8_monthly(pg._read(p8path(f"<P8>/{pg.SNAP}/{pg.FOOD}.csv")), pg.LAST)
        return [ye, cpi]

    rows.append(check("W33 inputs (Z.1 receivables, market value, dose, known 3/6 m)", w33))
    rows.append(check("R32 inputs (H.15 RIFLGFCY10_N.B month-end, BLS CUSR0000SAF1)", r32))
    rows.append(check("pooled-2 `load_bonds()`", pooled2.load_bonds))
    rows.append(check("pooled-2 `load_fx_daily()`", pooled2.load_fx_daily))
    ids = sorted(p8sub.COPY_LAST["data-long-3"])
    same = []
    for i in ids:
        r = check(f"`long_x_build.p8v('{i}')`", lambda i=i: lb.p8v(i))
        if r.split("|")[3].strip() == "0":
            same.append(i)
        else:
            rows.append(r)
    rows.append(f"| `long_x_build.p8v`, the other {len(same)} ids | - | 0 | 0 |")
    rows.append(check("`long_x_build.panel()`", lb.panel))
    rows.append(check("data-long-4 `p8v4('BLS CUUR0000SA0')`", lambda: lmb.p8v4("BLS CUUR0000SA0")))

    from wide58 import parse_p8_csv

    from grimstrade.cache import cache_root

    root = cache_root()
    for rel in [r for r in p8sub.COPY_FILES if r.startswith("wide-")]:
        rows.append(check(f"`read_copy` {rel} (parsed)", lambda rel=rel: parse_p8_csv(
            p8sub.read_copy(root, rel))))  # fmt: skip

    import macro

    api_ids = sorted(p8sub.COPY_LAST["p8-api"])  # taken before old_path() empties it

    def mac() -> Any:
        return [macro.market_records(s) for s in api_ids]

    rows.append(check("`macro.market_records`, every id in COPY_LAST p8-api", mac))

    import combo2_longrun

    def combo2_old() -> Any:  # the code combo2_longrun.dgs10 had before the switch
        import json

        from snaps import latest_dated

        path = latest_dated(
            combo2_longrun.ROOT / p8path("<P8>") / "api" / "latest" / "H.15 RIFLGFCY10_N.B", ".json"
        )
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
