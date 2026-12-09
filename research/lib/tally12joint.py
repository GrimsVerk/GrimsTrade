"""Lane tally-12-joint: a joint simulation of the linked gates on tally-11-open's open gate set
(W50, W53-W55 out), in place of the chained Frechet bound. Card research/cards/tally-12-joint.md
(pushed before any number). Post hoc, descriptive; nothing re-scored, no verdict or count change.

The redo of the withdrawn tally-10-joint: every gate keeps its own stored draws; only the pairing
of draws across gates is chosen (constrained re-pairing). Each gate's surrogate doses are
regenerated from its own stream, put on check-E cells keyed by ISO3 market (every two-letter code
mapped, not only US / JP), and a new node's draws are assigned to the placed tuples by the
permutation that brings the matched dose correlations closest to the real ones (Hungarian). Real
doses are rebuilt here, without `tally9_report.all_doses` (which builds W50 and the five).

    uv run python -I research/lib/tally12joint.py checkE          # corrected check E -> edges
    uv run python -I research/lib/tally12joint.py prep [node ...]  # regen, check R, cells
    uv run python -I research/lib/tally12joint.py match            # pairings, checks K / A
    uv run python -I research/lib/tally12joint.py report           # -> results/tally-12-joint.*

Every command installs the lane's audit hook first (`guard`). Cached files are untrusted
downloads: run with `python -I`. Pure pieces tested offline in tests/test_tally12joint.py.
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tally2 as t2  # noqa: E402
import tally9 as t9  # noqa: E402
import tally11open as to  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
LANE = "tally-12-joint"
SEED = 3640
TOL_R = 1e-8
A_MEAN, A_BAND, A_SHARE = 0.05, 0.10, 0.80
BIND_RHO, BIND_N = 0.20, 30  # tally-7's check E rule (t8.combine)

# every two-letter market code met in the gate set's designs and dose dicts -> ISO3
ISO2_3 = {
    "AT": "AUT", "AU": "AUS", "BE": "BEL", "BG": "BGR", "CA": "CAN", "CH": "CHE", "CY": "CYP",
    "CZ": "CZE", "DE": "DEU", "DK": "DNK", "EE": "EST", "EL": "GRC", "GR": "GRC", "ES": "ESP",
    "FI": "FIN", "FR": "FRA", "GB": "GBR", "UK": "GBR", "HR": "HRV", "HU": "HUN", "IE": "IRL",
    "IT": "ITA", "JP": "JPN", "LT": "LTU", "LU": "LUX", "LV": "LVA", "MT": "MLT", "NL": "NLD",
    "NO": "NOR", "NZ": "NZL", "PL": "POL", "PT": "PRT", "RO": "ROU", "RS": "SRB", "SE": "SWE",
    "SI": "SVN", "SK": "SVK", "TR": "TUR", "US": "USA", "KR": "KOR", "IS": "ISL", "HK": "HKG",
    "SG": "SGP", "ZA": "ZAF", "IL": "ISR", "MX": "MEX", "BR": "BRA", "CN": "CHN", "IN": "IND",
    "TW": "TWN", "CL": "CHL", "RU": "RUS", "PK": "PAK",
}  # fmt: skip

# calendar class of each gate's dose: M monthly, Q quarterly (lendstd1's qi), A annual (JST cell)
CAL = {"W56": "Q", "W59": "Q", "W115": "Q", "R111": "M", "R117": "M", "W121": "M", "R114": "M",
       "R106": "A", "W39": "A", "W38": "A", "R106b": "A", "W64": "A", "W125": "A",
       "R53": "A"}  # fmt: skip
PAIR = to.PAIR
MONTHLY = ("R111", "R117", "W121", "R114")

# tally-11-open's bindings among in-set gates (its check E and tally-8's stored ones), gate level
EDGES_T11: tuple[tuple[str, str], ...] = (
    ("W56", "W115"),  # tally-7's fixed factor min(F2, W115)
    ("W115", "R111"), ("W56", "W121"), ("R111", "R117"), ("R117", "R106"),
    ("R114", "R117"), ("R114", "R111"), ("R114", "W39"), ("R114", "R53"),
    ("R106", "W39"), ("R106", "W64"), ("R106", "R106b"), ("W125", "R53"),
)  # fmt: skip

# Part A (PS / J draws) and Part B (J3 draws): node of each gate and placement order
NODE_A = {"W56": "F2", "W59": "F2"}
ORDER_A = ("F2", "W115", "W121", "R111", "R117", "R114", "R106", "W39", "R106b", "W64", "R53",
           "W125")  # fmt: skip
NODE_B = {"W56": "Q3", "W59": "Q3", "W38": "JST3", "W39": "JST3"}
ORDERS_B = (("JST3", "R106", "R106b", "R117", "R114"), ("Q3", "W121"))
NODE_GATES = {"F2": PAIR, "Q3": PAIR, "JST3": ("W38", "W39")}


def iso3(c: str) -> str:
    """Any market code of the gate set -> ISO3 (three-letter codes upper-cased, as tally8.iso3)."""
    c = str(c)
    if len(c) == 3 and c.isalpha():
        return c.upper()
    if c in ISO2_3:
        return ISO2_3[c]
    raise KeyError(f"market code {c!r} has no ISO3 entry")


def by_iso3(d: Mapping[str, Mapping[int, float]], shift: int = 0) -> dict[str, dict[int, float]]:
    out: dict[str, dict[int, float]] = {}
    for c, s in d.items():
        k = iso3(c)
        if k in out:
            raise ValueError(f"two codes map to {k}")
        out[k] = {int(p) + shift: float(v) for p, v in s.items()}
    return out


def gates_of(nd: str) -> tuple[str, ...]:
    return tuple(NODE_GATES.get(nd, (nd,)))


def node_of(g: str, part: Mapping[str, str]) -> str:
    return part.get(g, g)


def is_bound(rho: float, n: int) -> bool:
    return math.isfinite(rho) and abs(rho) >= BIND_RHO and n >= BIND_N


# ------------------------------------------------------------------ pure pieces


def key_offsets(
    markets: Sequence[str],
    mask: np.ndarray,
    grid: np.ndarray,
    real: Mapping[str, Mapping[int, float]],
) -> tuple[list[str], list[int]]:
    """Each grid column's ISO3 market (by its own name) and the one period offset o with
    real[iso][i + o] == grid[i, j] on every defined cell i (exact to 1e-9)."""
    isos, offs = [], []
    for j, c in enumerate(markets):
        iso = iso3(str(c))
        s = real.get(iso)
        if s is None:
            raise KeyError(f"column {c} ({iso}): no real dose")
        idx = np.flatnonzero(mask[:, j])
        g = grid[idx, j]
        hits = []
        for o in sorted({int(k) - int(idx[0]) for k in s}):
            vv = [s.get(int(i + o)) for i in idx]
            if any(v is None for v in vv):
                continue
            if float(np.max(np.abs(np.array(vv, float) - g))) < 1e-9:
                hits.append(o)
        if len(hits) != 1:
            raise RuntimeError(f"column {c} ({iso}): {len(hits)} exact offsets")
        isos.append(iso)
        offs.append(hits[0])
    return isos, offs


def to_cells(grid: np.ndarray, mask: np.ndarray, isos: Sequence[str], offs: Sequence[int],
             months: int, need: int) -> tuple[list[tuple[str, int]], np.ndarray]:  # fmt: skip
    """Cells of a dose grid (G, M, S) or (G, M): column j is market isos[j], row i has period
    i + offs[j]. months 1: one cell per defined grid cell; 3 / 12: a monthly dose put on the
    quarter / year in which its outcome starts (tally9.to_period: month m -> (m + 1) // months -
    1), mean over its defined months, at least `need`. Returns (keys, values (cells, S))."""
    g3 = grid if grid.ndim == 3 else grid[:, :, None]
    keys: list[tuple[str, int]] = []
    vals: list[np.ndarray] = []
    for j, c in enumerate(isos):
        idx = np.flatnonzero(mask[:, j])
        if not len(idx):
            continue
        per = idx + offs[j]
        if months == 1:
            for i, p in zip(idx, per, strict=True):
                keys.append((c, int(p)))
                vals.append(g3[i, j, :])
            continue
        cell = (per + 1) // months - 1
        for p in np.unique(cell):
            sel = idx[cell == p]
            if len(sel) >= need:
                keys.append((c, int(p)))
                vals.append(g3[sel, j, :].mean(axis=0))
    v = np.vstack(vals) if vals else np.zeros((0, g3.shape[2]))
    return keys, v


def common(ka: Sequence[tuple[str, int]], kb: Sequence[tuple[str, int]]
           ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:  # fmt: skip
    """Rows of a and b on their common cells, markets with >= 2 common cells (tally3.dict_corr);
    returns (rows a, rows b, market group id)."""
    ib = {k: i for i, k in enumerate(kb)}
    by: dict[str, list[tuple[int, int]]] = {}
    for i, k in enumerate(ka):
        j = ib.get(k)
        if j is not None:
            by.setdefault(k[0], []).append((i, j))
    ra, rb, gid = [], [], []
    for gi, c in enumerate(sorted(by)):
        if len(by[c]) < 2:
            continue
        for i, j in by[c]:
            ra.append(i)
            rb.append(j)
            gid.append(gi)
    return np.array(ra, int), np.array(rb, int), np.array(gid, int)


def demean_groups(x: np.ndarray, gid: np.ndarray) -> np.ndarray:
    out = x.copy()
    for g in np.unique(gid):
        s = gid == g
        out[s] -= out[s].mean(axis=0, keepdims=True)
    return out


def corr_matrix(a: np.ndarray, b: np.ndarray, gid: np.ndarray) -> np.ndarray:
    """C[i, j] = pooled correlation of column i of a and column j of b, each market demeaned."""
    xa, xb = demean_groups(a, gid), demean_groups(b, gid)
    na = np.sqrt((xa * xa).sum(axis=0))
    nb = np.sqrt((xb * xb).sum(axis=0))
    out: np.ndarray = (xa.T @ xb) / np.outer(na, nb)
    return out


def assign(cost: np.ndarray) -> np.ndarray:
    """Permutation col[i] minimising sum cost[i, col[i]] (Hungarian)."""
    from scipy.optimize import linear_sum_assignment

    r, c = linear_sum_assignment(cost)
    out = np.empty(cost.shape[0], int)
    out[r] = c
    return out


def place(tuples: Mapping[str, np.ndarray], cmats: Sequence[tuple[str, np.ndarray, float]],
          n: int) -> np.ndarray:  # fmt: skip
    """Draw of a new node for each tuple. cmats: (placed node p, C (n, n) of p's draw i with the
    new node's draw j, target rho). Cost of giving tuple t draw j: sum |C[draw_p(t), j] - rho|."""
    cost = np.zeros((n, n))
    for p, cm, rho in cmats:
        cost += np.abs(cm[tuples[p]] - rho)
    return assign(cost)


def fine_curves(passes: np.ndarray, grid: Sequence[float]) -> np.ndarray:
    """Per-draw fail curve on tally-2's fine grid: 1 - on_fine of pass booleans (R, N) -> (fine,
    N); its mean over draws is the gate's own fine fail curve exactly."""
    g = np.sqrt(np.asarray(grid, float))
    f = np.sqrt(np.asarray(t2.R_FINE, float))
    k = np.clip(np.searchsorted(g, f, side="right") - 1, 0, len(g) - 2)
    w = (f - g[k]) / (g[k + 1] - g[k])
    p = passes.astype(float)
    out: np.ndarray = 1.0 - ((1 - w)[:, None] * p[k] + w[:, None] * p[k + 1])
    return out


def carry_draws(q: np.ndarray, hm: Any) -> np.ndarray:
    """tally9.carry applied to every draw's fine curve (columns of q)."""
    out = np.empty_like(q)
    for j in range(q.shape[1]):
        out[:, j] = t9.carry(q[:, j], hm)
    return out


def joint_curve(members: Sequence[str], per: Mapping[str, np.ndarray],
                tup: Mapping[str, np.ndarray], idx: np.ndarray | None = None
                ) -> np.ndarray:  # fmt: skip
    """Mean over tuples of the product of the members' per-draw curves (grid x draws)."""
    n = len(next(iter(tup.values())))
    ix = np.arange(n) if idx is None else idx
    prod: np.ndarray | None = None
    for m in members:
        v = per[m][:, np.asarray(tup[m])[ix]]
        prod = v if prod is None else prod * v
    if prod is None:
        return np.ones(next(iter(per.values())).shape[0])
    out: np.ndarray = prod.mean(axis=1)
    return out


def subcomponents(members: Sequence[str], edges: Sequence[tuple[str, str]]) -> list[list[str]]:
    """Connected parts of `members` under `edges` (node level), in members' order."""
    par = {m: m for m in members}

    def root(x: str) -> str:
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for a, b in edges:
        if a in par and b in par:
            par[root(a)] = root(b)
    out: dict[str, list[str]] = {}
    for m in members:
        out.setdefault(root(m), []).append(m)
    return list(out.values())


def bound_inner(members: Sequence[str], failed: Sequence[tuple[str, str]],
                passed: Sequence[tuple[str, str]]
                ) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:  # fmt: skip
    """Review fix (post hoc): a failed edge whose two ends sit in one part joined by passed edges
    would stay inside a joint curve, not bounded. Every passed edge at an end of such an edge is
    chained as well, repeated until no failed edge lies inside a part. Returns (chained edges,
    passed edges kept); unchanged when no failed edge is inside a part."""
    fl = [(a, b) for a, b in failed if a in members and b in members]
    ps = [(a, b) for a, b in passed if a in members and b in members]
    while True:
        where = {m: i for i, part in enumerate(subcomponents(members, ps)) for m in part}
        inner = [(a, b) for a, b in fl if where[a] == where[b]]
        if not inner:
            return fl, ps
        ends = {x for e in inner for x in e}
        dem = [e for e in ps if e[0] in ends or e[1] in ends]
        ps = [e for e in ps if e not in dem]
        fl = fl + dem


def component_curve(members: Sequence[str], per: Mapping[str, np.ndarray],
                    tup: Mapping[str, np.ndarray], failed: Sequence[tuple[str, str]] = (),
                    passed: Sequence[tuple[str, str]] | None = None,
                    idx: np.ndarray | None = None) -> np.ndarray:  # fmt: skip
    """The linked component's fail curve. No failed edge: the joint curve of all members. With
    failed edges (post hoc variant): the parts joined by passed edges keep their joint curve
    (same tuples), and the parts are chained over the failed edges by tally-9's Frechet rule
    (`tally9.add_gate`), in members' order. A failed edge inside a passed part is bounded too
    (`bound_inner`, review fix)."""
    if not failed:
        return joint_curve(members, per, tup, idx)
    failed, pe = bound_inner(members, failed, list(passed or []))
    parts = subcomponents(members, pe)
    q: dict[str, np.ndarray] = {}
    groups: dict[str, tuple[str, ...]] = {}
    top: list[Any] = []
    for i, part in enumerate(parts):
        nm = f"part{i}"
        q[nm] = joint_curve(part, per, tup, idx)
        groups[nm] = tuple(part)
        partners = {b if a in part else a for a, b in failed if (a in part) != (b in part)}
        top = t9.add_gate(top, nm, partners, groups)
    return t9.evaluate(("prod", top), q)


# ------------------------------------------------------------------ audit hook

EXTRA_DENY_DIRS = ("tally-10-joint",)  # the withdrawn lane's cache (built on P8 paths)
OPENED: list[str] = []
_INSTALLED: list[bool] = []


def denied(path: str, root: str, results: str, p8_names: Sequence[str]) -> str | None:
    """tally-11-open's rule (P8 copy folders, files named after W50 / W53-W56 / W59 other than
    the rebuilt `q2-` files, tally-2/, tally-9's check-E.json, results holding the five) plus the
    withdrawn tally-10-joint cache."""
    why = to.denied(path, root, results, p8_names)
    if why is not None:
        return why
    ap, rootp = os.path.abspath(path), os.path.abspath(root)
    if ap.startswith(rootp + os.sep):
        rel = Path(os.path.relpath(ap, rootp))
        if rel.parts and rel.parts[0] in EXTRA_DENY_DIRS:
            return f"denied folder {rel.parts[0]}"
    if Path(ap).name.startswith(("tally-10-joint", "tally10joint")):
        return "withdrawn tally-10-joint file"
    return None


def guard() -> None:  # pragma: no cover - installs a process-wide hook
    """Fail on any refused path for the rest of the process; log every open under the cache."""
    if _INSTALLED:
        return
    if os.environ.get("GRIMSTRADE_P8_REPRODUCE"):
        raise SystemExit("GRIMSTRADE_P8_REPRODUCE must be unset in this lane")
    import hhcredit1 as hc

    root = os.path.abspath(os.path.expanduser(str(hc.cache())))
    res = str(RESULTS)
    names = to.p8_dir_names()

    def hook(event: str, args: tuple[Any, ...]) -> None:
        if event not in ("open", "os.listdir", "os.scandir") or not args:
            return
        a = args[0]
        if a is None or isinstance(a, int):
            return
        try:
            path = os.fsdecode(os.fspath(a))
        except TypeError:
            return
        why = denied(path, root, res, names)
        if why is not None:
            raise to.P8AuditError(f"tally-12-joint audit: refused ({why})")
        ap = os.path.abspath(path)
        if ap.startswith(root + os.sep):
            OPENED.append(os.path.relpath(ap, root))

    sys.addaudithook(hook)
    _INSTALLED.append(True)


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / LANE
    c.mkdir(parents=True, exist_ok=True)
    return c


# ------------------------------------------------------------------ real doses (open loaders)


def real_doses() -> dict[str, dict[str, dict[int, float]]]:  # pragma: no cover - needs the cache
    """Every in-set gate's real dose keyed by ISO3 market, without tally9_report.all_doses:
    annual on the JST cell, monthly on the month index, quarterly on lendstd1's qi."""
    import hhcredit1_r53 as r53
    import tally3 as t3
    import tally5 as t5
    import tally7 as t7
    import tally8 as t8

    out: dict[str, dict[str, dict[int, float]]] = {}
    for n in ("W38", "W39", "W41n"):
        out[n] = by_iso3(t7.jst_dose(n))
    out["R106b"] = by_iso3(t7.load_r106b().extra["dose"])
    out["R53"] = by_iso3(t5.src_r53().dose, r53.LAG - 1)
    out["W64"] = by_iso3(t5.src_w64().dose, -1)
    out["W41"] = by_iso3(t3.source("W41").dose)
    for n in ("R106", *MONTHLY):
        d = json.loads((t8.cache_dir() / f"dose-{n}.json").read_text())
        out[n] = by_iso3(d)
    w = json.loads((t9.cache_dir() / "dose-W125.json").read_text())
    out["W125"] = by_iso3(w, 1)
    t7.set_quarter_offset()
    ds, _ = to.open_designs()
    for n in PAIR:
        d0 = ds[n]
        out[n] = {iso3(c): {t7.to_qi(int(d0.p.q0 + i)): v for i, v in s.items()}
                  for c, s in t7._cols(d0).items()}  # fmt: skip
    out["W115"] = by_iso3(t7.load_w115().extra["dose"])
    return out


def edge_dicts(a: str, b: str, ds: Mapping[str, Any]) -> tuple[Any, Any]:  # pragma: no cover
    """The two doses on the edge's coarser calendar (tally-9's main aggregation)."""
    rank = {"M": 0, "Q": 1, "A": 2}
    cls = max(CAL[a], CAL[b], key=rank.__getitem__)

    def on(g: str) -> Any:
        if CAL[g] == "M" and cls == "Q":
            return t9.to_period(ds[g], 3, 3)
        if CAL[g] == "M" and cls == "A":
            return t9.to_period(ds[g], 12, 9)
        return ds[g]

    return on(a), on(b)


def check_e() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Check E on the ISO3-keyed open doses: every edge of tally-11-open, every monthly gate and
    W115 against W56 / W59; tally-11-open's recorded value beside it. Edges of this lane = bound
    in tally-11-open or here."""
    import tally3 as t3

    guard()
    ds = real_doses()
    rec = json.loads((to.cache_dir() / "check-E-open.json").read_text())
    rec8 = json.loads((RESULTS / "tally-8.json").read_text()).get("check_E", {})
    pairs = list(EDGES_T11)
    for m in (*MONTHLY, "W115"):
        for p in PAIR:
            if (m, p) not in pairs and (p, m) not in pairs:
                pairs.append((p, m))
    out: dict[str, Any] = {}
    for a, b in pairs:
        da, db = edge_dicts(a, b, ds)
        rho, n = t3.dict_corr(da, db)
        r11 = rec.get(f"{a}~{b}") or rec.get(f"{b}~{a}") or rec8.get(f"{a}~{b}") \
            or rec8.get(f"{b}~{a}")  # fmt: skip
        out[f"{a}~{b}"] = {"rho": rho, "n": n, "bound": is_bound(rho, n),
                           "t11_rho": r11["rho"] if r11 else None,
                           "t11_n": r11["n"] if r11 else None,
                           "t11_edge": (a, b) in EDGES_T11}  # fmt: skip
    edges = [k.split("~") for k, v in out.items() if v["t11_edge"] or v["bound"]]
    res = {"check_E": out, "edges": edges, "codes": {g: sorted(d) for g, d in ds.items()}}
    (cache_dir() / "check-E-iso3.json").write_text(json.dumps(res, default=float, indent=1))
    return res


def lane_edges() -> list[tuple[str, str]]:  # pragma: no cover - needs the cache
    js = json.loads((cache_dir() / "check-E-iso3.json").read_text())
    return [(str(a), str(b)) for a, b in js["edges"]]


# ------------------------------------------------------------------ nodes (need the cache)


@dataclass
class NodeData:  # pragma: no cover - needs the cache
    name: str
    gates: tuple[str, ...]
    designs: dict[str, Any]
    batches: Callable[[], Any]  # iterable of dicts gate -> dz (G, M, s)
    draws: dict[str, dict[str, np.ndarray]]  # gate -> stored z
    origin: dict[str, str]  # gate -> stored draws' cache glob
    x0: dict[str, Callable[[np.ndarray], np.ndarray]] = field(default_factory=dict)


def load_node(name: str) -> NodeData:  # pragma: no cover - needs the cache
    import panelpower1 as pp
    import tally5 as t5
    import tally6 as t6
    import tally7 as t7
    import tally8 as t8
    import tallycaladapt as tca
    import tallyjoint1 as tj
    import tallyr114 as tr

    t6.use(t6.NEW)
    if name in ("F2", "Q3"):
        ds, _ = to.open_designs()
        pr = to.Pair(ds)
        v = "J" if name == "F2" else "J3"
        z = to.load_pair(v)
        return NodeData(name, PAIR, dict(ds),
                        lambda: (pr.batch(bi, v) for bi in range(to.N_BATCH)), z,
                        {g: f"{to.LANE}/q2-{g}-{v}-NNN.npz" for g in PAIR})  # fmt: skip
    if name == "JST3":
        cl = tj.Cluster("J")
        gs = ("W38", "W39")
        z = {g: tj.load_joint(g, "J3") for g in gs}
        nb = math.ceil(min(v["t"].shape[1] for v in z.values()) / pp.BATCH)
        return NodeData(name, gs, {g: cl.designs[g] for g in gs},
                        lambda: (cl.batch(bi, "J3") for bi in range(nb)), z,
                        {g: f"tally-joint-1/{g}-J3-NNN.npz" for g in gs})  # fmt: skip
    x0: dict[str, Callable[[np.ndarray], np.ndarray]] = {}
    if name in ("R106", "R111", "W121"):
        d = t8.load_new(name).design
        z, og = t8.load_draws(name), f"tally-8/{name}-NNN.npz"
    elif name in ("R117", "W115"):
        r = tca.BUILD[name]().r
        d, z, og = r.d, tca.load_draws(name), f"tally-calendar-adapters/{name}-NNN.npz"
        x0[name] = r.x0
    elif name == "R114":
        r = tr.build().r
        d, z, og = r.d, tr.load_draws(), "tally-r114/R114-NNN.npz"
        x0[name] = r.x0
    elif name == "R106b":
        d, z, og = t7.load_new(name).design, t7.load_draws(name), "tally-7/R106b-NNN.npz"
    elif name == "W125":
        d, z, og = t9.load_w125().design, t9.load_draws(), "tally-9/W125-NNN.npz"
    elif name == "W39":
        d, z, og = pp.load("W39"), t2.load_outside("W39"), "panel-power-1/W39-PS-NNN.npz"
    elif name in ("R53", "W64"):
        d, nn, src = t5.added_source(name)
        z, og = t5.t3_like_draws(name), f"tally-5/{name}-NNN.npz"
        nb = math.ceil(nn / pp.BATCH)
        return NodeData(name, (name,), {name: d},
                        lambda: ({name: src(bi)} for bi in range(nb)), {name: z},
                        {name: og})  # fmt: skip
    else:
        raise KeyError(name)
    n = z["t"].shape[1]
    return NodeData(name, (name,), {name: d},
                    lambda: ({name: b} for b in pp.outer_batches(d, "PS", n)), {name: z},
                    {name: og}, x0)  # fmt: skip


def classes_needed(g: str, edges: Sequence[tuple[str, str]]) -> set[str]:
    rank = {"M": 0, "Q": 1, "A": 2}
    return {max(CAL[a], CAL[b], key=rank.__getitem__) for a, b in edges if g in (a, b)}


def months_of(own: str, cls: str) -> tuple[int, int]:
    if own == "M" and cls == "Q":
        return 3, 3
    if own == "M" and cls == "A":
        return 12, 9
    if own != cls:
        raise ValueError(f"cannot put a {own} dose on {cls} cells")
    return 1, 1


def prep(name: str) -> str:  # pragma: no cover - needs the cache
    """Regenerate a node's surrogate doses, check R, save cell values per needed class."""
    import panelpower1 as pp

    guard()
    edges = lane_edges()
    nd = load_node(name)
    real = real_doses()
    info: dict[str, Any] = {"n": {}, "R": {}, "keys": {}, "origin": nd.origin, "markets": {}}
    arrays: dict[str, np.ndarray] = {}
    dzs: dict[str, list[np.ndarray]] = {g: [] for g in nd.gates}
    for b in nd.batches():
        for g in nd.gates:
            dzs[g].append(b[g])
    for g in nd.gates:
        d = nd.designs[g]
        z = nd.draws[g]
        n = int(z["t"].shape[1])
        dz = np.concatenate(dzs[g], axis=2)[:, :, :n]
        if dz.shape[2] != n:
            raise RuntimeError(f"{g}: {dz.shape[2]} regenerated of {n} stored")
        w0 = pp.row0(d, dz)
        xx = nd.x0[g](dz) if g in nd.x0 else w0
        t0 = pp.dk_lin(d.p, 0, xx, w0).t(np.zeros((1, w0.shape[1])))[0]
        info["n"][g] = n
        info["R"][g] = float(np.nanmax(np.abs(t0 - z["t"][0, :n])))
        isos, offs = key_offsets(list(map(str, d.p.markets)), d.p.mask, d.grid, real[g])
        info["markets"][g] = isos
        for cls in sorted(classes_needed(g, edges)):
            months, need = months_of(CAL[g], cls)
            tag = f"{g}|{cls}"
            k, v = to_cells(dz, d.p.mask, isos, offs, months, need)
            kr, vr = to_cells(d.grid, d.p.mask, isos, offs, months, need)
            if kr != k:
                raise RuntimeError(f"{tag}: real and surrogate cells differ")
            info["keys"][tag] = k
            arrays[tag] = v
            arrays[tag + "|real"] = vr[:, 0]
    info["opened"] = sorted({"/".join(Path(x).parts[:2]) for x in OPENED})
    np.savez(cache_dir() / f"prep-{name}.npz", **arrays)
    (cache_dir() / f"prep-{name}.json").write_text(json.dumps(info))
    return json.dumps({"node": name, "n": info["n"], "R": info["R"]})


def load_prep(name: str) -> tuple[dict[str, Any], dict[str, np.ndarray]]:  # pragma: no cover
    info = json.loads((cache_dir() / f"prep-{name}.json").read_text())
    info["keys"] = {k: [tuple(x) for x in v] for k, v in info["keys"].items()}
    z = np.load(cache_dir() / f"prep-{name}.npz")
    return info, {k: z[k] for k in z.files}


def edge_class(a: str, b: str) -> str:
    rank = {"M": 0, "Q": 1, "A": 2}
    return max(CAL[a], CAL[b], key=rank.__getitem__)


def edge_corr(a: str, b: str, pa: Any, pb: Any, n: int) -> tuple[np.ndarray, float, int]:
    """(C (n, n) over draws of a x draws of b, real rho, common cells) on the edge's class."""
    cls = edge_class(a, b)
    ia, za = pa
    ib, zb = pb
    ta, tb = f"{a}|{cls}", f"{b}|{cls}"
    ra, rb, gid = common(ia["keys"][ta], ib["keys"][tb])
    if len(ra) == 0:
        return np.zeros((n, n)), math.nan, 0
    va, vb = za[ta][ra][:, :n], zb[tb][rb][:, :n]
    real = corr_matrix(za[ta + "|real"][ra][:, None], zb[tb + "|real"][rb][:, None], gid)[0, 0]
    return corr_matrix(va, vb, gid), float(real), int(len(ra))


def match(
    tag: str, orders: Sequence[Sequence[str]], part: Mapping[str, str], randomise: bool = False
) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Joint tuples: each order's first node keeps draw order 0..n-1; every later node is placed
    against all earlier nodes it shares an edge with. randomise: a random permutation (check I)."""
    guard()
    nodes = [nn for o in orders for nn in o]
    preps = {nn: load_prep(nn) for nn in nodes}
    n = min(min(p[0]["n"].values()) for p in preps.values())
    edges = [(a, b) for a, b in lane_edges()
             if node_of(a, part) in nodes and node_of(b, part) in nodes]  # fmt: skip
    cm = {e: edge_corr(e[0], e[1], preps[node_of(e[0], part)], preps[node_of(e[1], part)], n)
          for e in edges}  # fmt: skip
    rng = np.random.default_rng([SEED, 1])
    tuples: dict[str, np.ndarray] = {}
    for order in orders:
        tuples[order[0]] = np.arange(n)
        for new in order[1:]:
            if randomise:
                tuples[new] = rng.permutation(n)
                continue
            cms = []
            for (a, b), (c, rho, _) in cm.items():
                na, nb = node_of(a, part), node_of(b, part)
                if nb == new and na in tuples:
                    cms.append((na, c, rho))
                elif na == new and nb in tuples:
                    cms.append((nb, c.T, rho))
            if not cms:
                raise RuntimeError(f"{new}: no edge to a placed node")
            tuples[new] = place(tuples, cms, n)
    out: dict[str, Any] = {"n": n, "tuples": {k: v.tolist() for k, v in tuples.items()},
                           "edges": {}}  # fmt: skip
    rr = np.random.default_rng([SEED, 2]).permutation(n)
    for (a, b), (c, rho, cells) in cm.items():
        got = c[tuples[node_of(a, part)], tuples[node_of(b, part)]]
        rnd = c[np.arange(n), rr]
        out["edges"][f"{a}~{b}"] = {
            "rho": rho, "cells": cells, "mean": float(got.mean()),
            "q05": float(np.quantile(got, 0.05)), "q95": float(np.quantile(got, 0.95)),
            "share_band": float(np.mean(np.abs(got - rho) <= A_BAND)),
            "rand_mean": float(rnd.mean()), "rand_sd": float(rnd.std()),
            "max_reach": float(c.max() if rho >= 0 else c.min()),
            "A": bool(abs(got.mean() - rho) <= A_MEAN
                      and np.mean(np.abs(got - rho) <= A_BAND) >= A_SHARE),
        }  # fmt: skip
    (cache_dir() / f"match-{tag}.json").write_text(json.dumps(out))
    return out


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "checkE":
        res = check_e()
        for k, v in res["check_E"].items():
            print(k, json.dumps(v, default=float))
        print("edges", res["edges"])
    elif cmd == "prep":
        nodes = argv[1:] or (*ORDER_A, "JST3", "Q3")
        for nn in nodes:
            print(prep(nn), flush=True)
    elif cmd == "match":
        for tag, orders, part, rnd in (("A", (ORDER_A,), NODE_A, False),
                                       ("A-random", (ORDER_A,), NODE_A, True),
                                       ("B", ORDERS_B, NODE_B, False),
                                       ("B-random", ORDERS_B, NODE_B, True)):  # fmt: skip
            m = match(tag, orders, part, rnd)
            if not rnd:
                print(tag, json.dumps(m["edges"], indent=1))
    else:
        import tally12joint_report as rep

        fn: Callable[[], Any] = getattr(rep, cmd)
        fn(*argv[1:])


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
