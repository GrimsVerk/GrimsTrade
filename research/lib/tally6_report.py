"""Report of lane tally-6 (research/cards/tally-6.md): per-gate power on the correct side against
tally-3's mirror side on the same draws, dose skew, and every tally-3 / tally-4 / tally-5 /
tally-joint-1 headline re-read on the new draws by its own report code.

    uv run python -I research/lib/tally6.py report    # -> results/tally-6.md / .json

Each reading is computed three ways: as stored in the record's JSON, recomputed by the same code
on the old (mirror-side) draws (baseline: must equal the stored value), and on the new draws.
"""

from __future__ import annotations

import json
import math
import shutil
import tempfile
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

import numpy as np
import tally2 as t2
import tally3 as t3
import tally6 as t6

HEAD_KEYS = ("r90", "r95", "IR90", "IR95", "ir95")


def leaves(d: Any, path: str = "") -> Iterator[tuple[str, float]]:
    """(path, value) of every finite-or-inf numeric leaf under a key in HEAD_KEYS."""
    if isinstance(d, Mapping):
        for k, v in d.items():
            p = f"{path}/{k}" if path else str(k)
            if k in HEAD_KEYS and isinstance(v, int | float):
                yield p, float(v)
            else:
                yield from leaves(v, p)


def compare(stored: Any, old: Any, new: Any) -> list[dict[str, Any]]:
    """Rows (path, stored, old recomputed, new, relative change new / old - 1)."""
    so, oo, nn = dict(leaves(stored)), dict(leaves(old)), dict(leaves(new))
    out = []
    for p, v in nn.items():
        o = oo.get(p, math.nan)
        out.append({"path": p, "stored": so.get(p, math.nan), "old": o, "new": v,
                    "rel": t6.rel(v, o)})  # fmt: skip
    return out


def fmt(x: float, ir: bool) -> str:
    if math.isnan(x):
        return "-"
    if math.isinf(x):
        return "not reached" if ir else "> 4%"
    return f"{x:.3f}" if ir else f"{100 * x:.2f}%"


def frel(x: float) -> str:
    return "-" if math.isnan(x) else f"{100 * x:+.1f}%"


# ------------------------------------------------------------------ the readings (need the cache)


def with_results(files: Mapping[str, Any], fn: Callable[[Path], Any]) -> Any:  # pragma: no cover
    """Run fn(tmp) with a temporary results folder holding the given JSON objects (and tally-2's
    stored JSON), so a report reads the inputs of the side it is re-read on."""
    tmp = Path(tempfile.mkdtemp(prefix="tally6-"))
    try:
        shutil.copy(t3.RESULTS / "tally-2.json", tmp / "tally-2.json")
        for k, v in files.items():
            (tmp / k).write_text(json.dumps(v, default=_js))
        return fn(tmp)
    finally:
        shutil.rmtree(tmp)


def _js(x: Any) -> Any:
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, np.generic):
        return x.item()
    return str(x)


def norm(js: Any) -> Any:  # pragma: no cover - needs the cache
    out: Any = json.loads(json.dumps(js, default=_js))
    return out


def read_side(side: str) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """tally-3, tally-4, tally-5 and tally-joint-1 readings on one side's draws."""
    import tally3_report as r3
    import tally4 as t4
    import tally5 as t5
    import tallyjoint1 as tj

    t6.use(side)
    _, js3 = r3.report()
    js3 = norm(js3)

    def run4(tmp: Path) -> Any:
        t4.RESULTS = tmp
        return norm(t4.report()[1])

    js4 = with_results({"tally-3.json": js3}, run4)

    def run5(tmp: Path) -> Any:
        t5.RESULTS = tmp
        return norm(t5.report()[1])

    js5 = with_results({"tally-4.json": js4}, run5)
    lj, lo = tj.load_joint, tj.load_own
    if side == t6.NEW:
        tj.load_joint = lambda n, v: (t6.load_npz(t6.NEW, f"{n}-{v}") if n == "W41n"  # type: ignore[assignment]
                                      else lj(n, v))  # fmt: skip
        tj.load_own = lambda n: ((t6.load_npz(t6.NEW, f"{n}-PS"), t2.R2)  # type: ignore[assignment]
                                 if n in ("W41n", "W50") else lo(n))  # fmt: skip
    try:
        jsj = norm(tj.report("J3")[1])
    finally:
        tj.load_joint, tj.load_own = lj, lo  # type: ignore[assignment]
    return {"tally-3": js3, "tally-4": js4, "tally-5": js5, "tally-joint-1": {"J3": jsj}}


def per_gate() -> tuple[list[str], dict[str, Any]]:  # pragma: no cover - needs the cache
    L = ["## Per gate: rule (d) power, correct side (new) against the mirror side (tally-3), same "
         "draws", "",
         "Power in % at each r; the difference new - old in points with its paired Monte Carlo "
         "SE in brackets. Bond gates on the J2 joint draws.", "",
         "| Gate | r 0 old / new | r 0.5% old / new | **r 1% old / new** | r 2% old / new | "
         "r 4% old / new | largest abs diff / SE | r50 old / new | r95 old / new |",
         "|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    js: dict[str, Any] = {}
    for n in (*t3.EQUITY, *t3.BOND):
        tag = f"{n}-PS" if n in t3.EQUITY else f"{n}-J2"
        po = t2.rule_d(t6.load_npz(t6.OLD, tag), t3.need(n))
        pn = t2.rule_d(t6.load_npz(t6.NEW, tag), t3.need(n))
        m = min(po.shape[1], pn.shape[1])
        po, pn = po[:, :m], pn[:, :m]
        cells, zmax, g = [], 0.0, {}
        for r in t6.SHOW:
            i = t3.R2.index(r)
            d, se = t6.paired_diff(pn[i], po[i])
            z = abs(d) / se if se > 0 else 0.0
            zmax = max(zmax, z)
            g[str(r)] = {"old": float(po[i].mean()), "new": float(pn[i].mean()), "diff": d,
                         "se": se}  # fmt: skip
            c = (
                f"{100 * po[i].mean():.1f} / {100 * pn[i].mean():.1f} "
                f"({100 * d:+.1f}, {100 * se:.1f})"
            )
            cells.append(f"**{c}**" if r == 0.01 else c)
        ro, rn = list(po.mean(axis=1)), list(pn.mean(axis=1))
        r50 = (t3.r_level(ro, 0.5), t3.r_level(rn, 0.5))
        r95 = (t3.r_level(ro, 0.95), t3.r_level(rn, 0.95))
        js[n] = {"draws": m, "power": g, "max_z": zmax, "r50": r50, "r95": r95,
                 "rates_old": ro, "rates_new": rn}  # fmt: skip
        a50, a95 = (fmt(x, False) for x in r50), (fmt(x, False) for x in r95)
        L.append(f"| {n} | " + " | ".join(cells) + f" | {zmax:.1f} | {' / '.join(a50)} | "
                 f"{' / '.join(a95)} |")  # fmt: skip
    return L, js


def skews() -> tuple[list[str], dict[str, Any]]:  # pragma: no cover - needs the cache
    L = ["## Dose skew (the reviewer's point): per-market skewness of each dose's real values", "",
         "| Dose (gates) | markets | skew min | median | max | max abs | note |",
         "|---|---:|---:|---:|---:|---:|---|"]  # fmt: skip
    js: dict[str, Any] = {}
    doses = {"W41": ("W41",), "W41n": ("W41n",), "W50": ("W50",), "W63": ("W63",),
             "W66": ("W66", "W70"), "W76": ("W76",), "R76": ("R76",), "W78": ("W78",)}  # fmt: skip
    for k, gates in doses.items():
        d = t3.load(k).design
        s = np.array(t6.market_skews(d.grid, d.p.mask))
        f = s[np.isfinite(s)]
        note = ""
        if k == "W41":
            v = d.grid[d.p.mask]
            vals = sorted({float(x) for x in np.unique(v)})[:4]
            note = f"values {vals}, event share {np.mean(v != 0):.3f}"
        js[k] = {"gates": gates, "skews": s.tolist(), "min": float(f.min()),
                 "median": float(np.median(f)), "max": float(f.max()),
                 "max_abs": float(np.abs(f).max())}  # fmt: skip
        L.append(f"| {k} ({', '.join(gates)}) | {len(s)} | {f.min():+.2f} | {np.median(f):+.2f} | "
                 f"{f.max():+.2f} | {np.abs(f).max():.2f} | {note} |")  # fmt: skip
    return L, js


HEADLINES = {
    "tally-3": ("equity_readings/main (tally-2 J main x three new, independent)/r95",
                "equity_readings/main (tally-2 J main x three new, independent)/r90",
                "equity_readings/post hoc: without W41 (tally-2 J main x W41n x W50)/r95",
                "equity_readings/post hoc: without W41 (tally-2 J main x W41n x W50)/r90",
                "equity_readings/post hoc: without W41, calibrated/r95",
                "equity_readings/post hoc: without W41, E-S2 bounds/r95",
                "equity_readings/E-S2 bounds on tally-2's S2/r95",
                "bond_readings/J2/joint (counted)/r95", "bond_readings/J2/joint (counted)/r90",
                "bond_readings/J2/independent product of the same marginals/r95",
                "bond_readings/J/joint (counted)/r95"),
    "tally-4": ("equity/main: eleven gates, W41 in (J five x six independent)/IR95",
                "equity/main: eleven gates, W41 in (J five x six independent)/IR90",
                "equity/E-S1 bounds/IR95", "equity/E-S2 bounds/IR95",
                "equity/without W41 (J five x five independent)/IR95",
                "bond/J2 joint (counted)/IR95", "bond/J2 joint (counted)/IR90",
                "bond/independent product of the same marginals/IR95",
                "per_gate/W41/ir95"),
    "tally-5": ("maps/T4/equity with additions/IR95", "maps/T4/equity with additions/IR90",
                "maps/T4/equity with additions, E-S2/IR95",
                "maps/T4/equity with additions, without W41/IR95",
                "maps/T4/bond with W74/IR95", "maps/T4/bond with W74/IR90",
                "maps/A1/equity main (eleven)/IR95", "maps/A3/equity main (eleven)/IR95",
                "maps/A2/bond J2 six/IR95", "maps/A1/bond J2 six/IR95", "maps/A3/bond J2 six/IR95"),
    "tally-joint-1": ("J3/readings/main/r95", "J3/readings/main/r90",
                      "J3/readings/side (post hoc set): without W41, W41n in the JST draw, W50 "
                      "independent/r95"),
}  # fmt: skip


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    from datetime import UTC, datetime

    same = json.loads((t6.cache(t6.NEW) / "same.json").read_text())
    L = [f"# tally-6: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-6.md`. tally-3's runs re-run with every seed unchanged and y "
         "flipped to the stated convention (the gate's predicted side on the fitter's side). "
         "Checks S1-S3: `results/tally-6-check.md` (S1 / S2: "
         f"{sum(v['S1'] for v in same.values())} / {sum(v['S2'] for v in same.values())} of "
         f"{len(same)} draw sets pass).", ""]  # fmt: skip
    lp, jp = per_gate()
    ls, jsk = skews()
    L += lp + [""] + ls + [""]
    stored = {k: json.loads((t3.RESULTS / f"{k}.json").read_text())
              for k in ("tally-3", "tally-4", "tally-5")}  # fmt: skip
    stored["tally-joint-1"] = json.loads((t3.RESULTS / "tally-joint-1.json").read_text())
    old = read_side(t6.OLD)
    new = read_side(t6.NEW)
    t6.use(t6.NEW)
    js: dict[str, Any] = {"per_gate": jp, "skew": jsk, "same": same, "compare": {}}
    L += [
        "## Headlines: stored, recomputed on the old draws, on the new draws",
        "",
        "r readings as partial R^2, IR readings as annual IR. 'old' = the same report code on "
        "tally-3's mirror-side draws (equals 'stored' where the code is unchanged); change = "
        "new / old - 1. **Bold** = moves by more than 10%.",
        "",
        "| Record | Reading | stored | old | new | change |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for rec in HEADLINES:
        rows = compare(stored[rec], old[rec], new[rec])
        js["compare"][rec] = rows
        byp = {r["path"]: r for r in rows}
        for p in HEADLINES[rec]:
            r = byp.get(p)
            if r is None:
                L.append(f"| {rec} | {p} | missing | | | |")
                continue
            ir = p.split("/")[-1].lower().startswith("ir")
            big = math.isfinite(r["rel"]) and abs(r["rel"]) > 0.10
            ch = frel(r["rel"])
            L.append(f"| {rec} | {p} | {fmt(r['stored'], ir)} | {fmt(r['old'], ir)} | "
                     f"{fmt(r['new'], ir)} | {'**' + ch + '**' if big else ch} |")  # fmt: skip
    allr = [r for rows in js["compare"].values() for r in rows if math.isfinite(r["rel"])]
    big = [f"{rec}: {r['path']} ({frel(r['rel'])})" for rec, rows in js["compare"].items()
           for r in rows if math.isfinite(r["rel"]) and abs(r["rel"]) > 0.10]  # fmt: skip
    base = [r for rows in js["compare"].values() for r in rows
            if math.isfinite(r["stored"]) and math.isfinite(r["old"])]  # fmt: skip
    gap = max((abs(r["stored"] - r["old"]) for r in base), default=math.nan)
    js["n_readings"] = len(allr)
    js["moves_over_10pct"] = big
    js["baseline_max_gap"] = gap
    L += [
        "",
        f"All {len(allr)} r / IR readings of the four reports compared (JSON "
        f"`compare`): baseline (old recomputed against stored) largest gap {gap:.4g}; "
        f"readings moving by more than 10%: {len(big)}" + (": " + "; ".join(big) if big else "."),
    ]
    return "\n".join(L) + "\n", js
