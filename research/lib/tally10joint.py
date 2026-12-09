"""Lane tally-10-joint: a joint simulation of tally-9's linked gates in place of the chained
Frechet bound. Card research/cards/tally-10-joint.md (pushed before any number). Post hoc,
descriptive; nothing re-scored, no verdict or count change.

Every gate keeps its own stored PS draws; only the pairing of draws across gates is chosen
(constrained re-pairing): each gate's surrogate doses are regenerated from its own stream, put
on tally-9's check-E cells, and a child gate's draws are assigned to the already placed tuples
by the permutation that brings the matched dose correlations closest to the real ones
(Hungarian). Marginals are exactly the gates' own.

    uv run python -I research/lib/tally10joint.py prep [node ...]  # regen, check R, cells
    uv run python -I research/lib/tally10joint.py match            # pairings, checks K / A
    uv run python -I research/lib/tally10joint.py report           # -> results/tally-10-joint.*

Cached files are untrusted downloads: run with `python -I`. Pure pieces tested offline in
tests/test_tally10joint.py.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tally2 as t2  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3630
TOL_R = 1e-8
A_MEAN, A_BAND, A_SHARE = 0.05, 0.10, 0.80

FIVE = t2.JOINT  # W53 W54 W55 W56 W59 (tally-2's J draws, one node "F5")
# the five's markets are ISO2 in their designs; tally-7 / tally-9's check E mapped only US / JP
ISO2_3 = {
    "AT": "AUT", "AU": "AUS", "BE": "BEL", "CA": "CAN", "CH": "CHE", "DE": "DEU", "DK": "DNK",
    "ES": "ESP", "FI": "FIN", "FR": "FRA", "GB": "GBR", "UK": "GBR", "IE": "IRL", "IT": "ITA",
    "JP": "JPN", "NL": "NLD", "NO": "NOR", "NZ": "NZL", "PT": "PRT", "SE": "SWE", "US": "USA",
    "KR": "KOR", "GR": "GRC", "LU": "LUX", "IS": "ISL", "HK": "HKG", "SG": "SGP", "ZA": "ZAF",
    "IL": "ISR", "MX": "MEX", "BR": "BRA", "CN": "CHN", "IN": "IND", "TW": "TWN", "PL": "POL",
}  # fmt: skip

# calendar class of each gate's dose: M monthly (month index), Q quarterly, A annual (JST cell)
CAL = {**dict.fromkeys(FIVE, "Q"), "W115": "Q", "R111": "M", "R117": "M", "W121": "M",
       "R106": "A", "W39": "A", "R106b": "A", "W64": "A", "W125": "A", "R53": "A",
       "R114": "M"}  # fmt: skip
NODE_OF = {**dict.fromkeys(FIVE, "F5")}

# card's edges (tally-7 / tally-8 / tally-9 bindings): (gate a, gate b)
EDGES_CARD: tuple[tuple[str, str], ...] = (
    ("W53", "W115"), ("W54", "W115"), ("W56", "W115"),  # tally-7
    ("W115", "R111"), ("W56", "W121"), ("R117", "R106"),  # tally-9 cross-calendar
    ("R111", "R117"), ("R106", "W39"), ("R106", "W64"), ("R106", "R106b"),  # tally-8
    ("W125", "R53"),  # tally-9 same calendar
)  # fmt: skip
# placement order: each node is matched to the tuples of the nodes placed before it
# post hoc (after #528 put R114 in the equity family; the card's gate set was fixed before):
# R114's bindings from tally-r114's check E, shown, not the headline
EDGES_R114: tuple[tuple[str, str], ...] = (
    ("R114", "R117"), ("R114", "R111"), ("R114", "W39"), ("R114", "R53"),
)  # fmt: skip
ORDER_MAIN = ("F5", "W115", "W121", "R111", "R117", "R106", "W39", "R106b", "W64")
ORDER_PAIR = ("W125", "R53")


def node(g: str) -> str:
    return NODE_OF.get(g, g)


# ------------------------------------------------------------------ pure pieces


def to_cells(grid: np.ndarray, mask: np.ndarray, isos: Sequence[str], offs: Sequence[int],
             months: int, need: int) -> tuple[list[tuple[str, int]], np.ndarray]:  # fmt: skip
    """Cells of a dose grid (G, M, S) or (G, M): column j is market isos[j], row i has period key
    i + offs[j]. months = 1: one cell per defined grid cell; months = 3 / 12: a monthly dose
    aggregated by when the outcome starts (tally9.to_period: month m -> cell (m + 1) // months - 1,
    mean over its defined months, at least `need`). Returns (keys, values (cells, S))."""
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
    """Rows of a and b on their common cells, grouped by market (markets with >= 2 common
    cells, as tally3.dict_corr); returns (rows a, rows b, market group id)."""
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
    """x (cells, S) minus its mean within each market group (per column)."""
    out = x.copy()
    for g in np.unique(gid):
        s = gid == g
        out[s] -= out[s].mean(axis=0, keepdims=True)
    return out


def corr_matrix(a: np.ndarray, b: np.ndarray, gid: np.ndarray) -> np.ndarray:
    """C[i, j] = pooled correlation of column i of a and column j of b on common cells, each
    market demeaned (tally3.dict_corr for every pair of draws)."""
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


def place(tuples: Mapping[str, np.ndarray], new: str, cmats: Mapping[str, np.ndarray],
          targets: Mapping[str, np.ndarray]) -> np.ndarray:  # fmt: skip
    """Draw of `new` for each tuple. cmats[p] (n, n): correlation of placed node p's draw i with
    new's draw j (summed over the edges between them); targets[p] (n,) the target per tuple.
    Cost of giving tuple t new's draw j: sum over p of |C_p[draw_p(t), j] - target_p(t)|."""
    n = next(iter(cmats.values())).shape[0]
    cost = np.zeros((n, n))
    for p, cm in cmats.items():
        cost += np.abs(cm[tuples[p]] - targets[p][:, None])
    return assign(cost)


def fine_curves(passes: np.ndarray, grid: Sequence[float]) -> np.ndarray:
    """Per-draw fail curve on tally-2's fine grid: 1 - on_fine of pass booleans (R, N) ->
    (fine, N); its mean over draws is the gate's own fine fail curve exactly."""
    g = np.sqrt(np.asarray(grid, float))
    f = np.sqrt(np.asarray(t2.R_FINE, float))
    k = np.clip(np.searchsorted(g, f, side="right") - 1, 0, len(g) - 2)
    w = (f - g[k]) / (g[k + 1] - g[k])
    p = passes.astype(float)
    out: np.ndarray = 1.0 - ((1 - w)[:, None] * p[k] + w[:, None] * p[k + 1])
    return out


def carry_draws(q: np.ndarray, hm: Any) -> np.ndarray:
    """tally9.carry applied to every draw's fine curve (columns of q, fine x N)."""
    import tally9 as t9

    out = np.empty_like(q)
    for j in range(q.shape[1]):
        out[:, j] = t9.carry(q[:, j], hm)
    return out


# ------------------------------------------------------------------ cache


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-10-joint"
    c.mkdir(parents=True, exist_ok=True)
    return c


# ------------------------------------------------------------------ nodes (need the cache)


@dataclass
class NodeData:  # pragma: no cover - needs the cache
    name: str
    gates: tuple[str, ...]
    designs: dict[str, Any]
    batches: Callable[[], list[dict[str, np.ndarray]]]  # per batch: gate -> dz (G, M, s)
    draws: dict[str, dict[str, np.ndarray]]  # gate -> stored z
    grid: dict[str, tuple[float, ...]]  # gate -> r grid of its draws
    extra: dict[str, Any] = field(default_factory=dict)


def load_node(name: str) -> NodeData:  # pragma: no cover - needs the cache
    import panelpower1 as pp
    import tally5 as t5
    import tally6 as t6
    import tally7 as t7
    import tally8 as t8
    import tally9 as t9

    t6.use(t6.NEW)
    if name == "F5":
        jt = t2.Joint()
        z = {g: t2.load_joint(g, "J") for g in FIVE}
        n = min(v["t"].shape[1] for v in z.values())
        nb = math.ceil(n / pp.BATCH)
        return NodeData(name, FIVE, dict(jt.designs),
                        lambda: [jt.batch(bi, variant="J") for bi in range(nb)],
                        z, dict.fromkeys(FIVE, tuple(t2.R2)))  # fmt: skip
    if name in ("R106", "R111", "R117", "W121"):
        d = t8.load_new(name).design
        z = t8.load_draws(name)
        grid = tuple(t2.R2)
    elif name == "R114":
        import tallyr114 as tr

        rr = tr.build().r
        d = rr.d
        z = tr.load_draws()
        n = z["t"].shape[1]
        return NodeData(name, (name,), {name: d},
                        lambda: [{name: b} for b in pp.outer_batches(d, "PS", n)], {name: z},
                        {name: tuple(t2.R2)}, {"x0": rr.x0})  # fmt: skip
    elif name == "W125":
        d = t9.load_w125().design
        z = t9.load_draws()
        grid = tuple(t2.R2)
    elif name in ("W115", "R106b"):
        d = t7.load_new(name).design
        z = t7.load_draws(name)
        grid = tuple(t2.R2)
    elif name == "W39":
        d = pp.load("W39")
        z = t2.load_outside("W39")
        grid = tuple(t2.R1)
    elif name in ("R53", "W64"):
        d, _, _ = t5.added_source(name)
        z = t5.t3_like_draws(name)
        grid = tuple(t2.R2)
    else:
        raise KeyError(name)
    n = z["t"].shape[1]
    return NodeData(name, (name,), {name: d},
                    lambda: [{name: b} for b in pp.outer_batches(d, "PS", n)], {name: z},
                    {name: grid})  # fmt: skip


def real_dose_dicts() -> dict[str, dict[str, dict[int, float]]]:  # pragma: no cover
    import tally9_report as r9

    out = r9.all_doses()
    out["R114"] = r9.monthly_iso("R114")
    return out


def key_map(
    d: Any, real: Mapping[str, Mapping[int, float]], fix_iso2: bool
) -> tuple[list[str], list[int]]:  # pragma: no cover - needs the cache
    """Each grid column's market (as in tally-9's dose dict, or ISO3 if fix_iso2) and period
    offset, found by exact value match of the real grid with tally-9's real dose dict."""
    isos, offs = [], []
    for j, c in enumerate(d.p.markets):
        idx = np.flatnonzero(d.p.mask[:, j])
        g = d.grid[idx, j]
        hit = None
        for iso, s in real.items():
            for o in sorted({int(k) - int(idx[0]) for k in s}):
                vv = [s.get(int(i + o)) for i in idx]
                if any(v is None for v in vv):
                    continue
                if float(np.max(np.abs(np.array(vv, float) - g))) < 1e-9:
                    hit = (iso, o)
                    break
            if hit:
                break
        if hit is None:
            raise RuntimeError(f"column {c}: no exact match in the real dose dict")
        iso = hit[0]
        if fix_iso2 and len(iso) == 2:
            iso = ISO2_3[iso]
        isos.append(iso)
        offs.append(hit[1])
    return isos, offs


CLASSES = {"M": ("M",), "Q": ("Q",), "A": ("A",)}


def classes_needed(g: str, edges: Sequence[tuple[str, str]]) -> set[str]:
    """Cell classes a gate's dose must be put on for its edges: the coarser calendar of each
    pair (M < Q < A)."""
    rank = {"M": 0, "Q": 1, "A": 2}
    out = set()
    for a, b in edges:
        if g in (a, b):
            out.add(max(CAL[a], CAL[b], key=rank.__getitem__))
    return out


def months_of(own: str, cls: str) -> tuple[int, int]:
    if own == "M" and cls == "Q":
        return 3, 3
    if own == "M" and cls == "A":
        return 12, 9
    if own != cls:
        raise ValueError(f"cannot put a {own} dose on {cls} cells")
    return 1, 1


def prep(
    name: str, edges: Sequence[tuple[str, str]] = (*EDGES_CARD, *EDGES_R114)
) -> str:  # pragma: no cover - needs the cache
    """Regenerate a node's surrogate doses, check R, and save its cell values per needed class
    (ISO3-fixed keys and tally-9's keys) -> cache prep-<node>.npz / .json."""
    import panelpower1 as pp

    nd = load_node(name)
    real = real_dose_dicts()
    info: dict[str, Any] = {"n": {}, "R": {}, "keys": {}}
    arrays: dict[str, np.ndarray] = {}
    dzs: dict[str, list[np.ndarray]] = {g: [] for g in nd.gates}
    for b in nd.batches():
        for g in nd.gates:
            dzs[g].append(b[g])
    for g in nd.gates:
        d = nd.designs[g]
        z = nd.draws[g]
        n = z["t"].shape[1]
        dz = np.concatenate(dzs[g], axis=2)[:, :, :n]
        w0 = pp.row0(d, dz)
        x0 = nd.extra["x0"](dz) if "x0" in nd.extra else w0  # R114: re-scaled fitted dose
        t0 = pp.dk_lin(d.p, 0, x0, w0).t(np.zeros((1, w0.shape[1])))[0]
        gap = float(np.nanmax(np.abs(t0 - z["t"][0, :n])))
        info["n"][g] = int(n)
        info["R"][g] = gap
        for fix in (True, False):
            isos, offs = key_map(d, real[g], fix)
            for cls in classes_needed(g, edges):
                months, need = months_of(CAL[g], cls)
                tag = f"{g}|{cls}|{'iso3' if fix else 't9'}"
                k, v = to_cells(dz, d.p.mask, isos, offs, months, need)
                kr, vr = to_cells(d.grid, d.p.mask, isos, offs, months, need)
                if kr != k:
                    raise RuntimeError(f"{tag}: real and surrogate cells differ")
                info["keys"][tag] = k
                arrays[tag] = v
                arrays[tag + "|real"] = vr[:, 0]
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


def edge_corr(
    a: str, b: str, preps: Mapping[str, Any], keys: str = "iso3", n: int | None = None
) -> tuple[np.ndarray, float, int]:  # pragma: no cover - needs the cache
    """(C (n, n) over draws of a x draws of b, real rho, common cells) on the edge's class."""
    cls = edge_class(a, b)
    ia, za = preps[node(a)]
    ib, zb = preps[node(b)]
    ta, tb = f"{a}|{cls}|{keys}", f"{b}|{cls}|{keys}"
    ra, rb, gid = common(ia["keys"][ta], ib["keys"][tb])
    if len(ra) == 0:
        return np.full((1, 1), np.nan), math.nan, 0
    va, vb = za[ta][ra], zb[tb][rb]
    if n is not None:
        va, vb = va[:, :n], vb[:, :n]
    real = corr_matrix(za[ta + "|real"][ra][:, None], zb[tb + "|real"][rb][:, None], gid)[0, 0]
    return corr_matrix(va, vb, gid), float(real), int(len(ra))


def match(
    edges: Sequence[tuple[str, str]],
    orders: Sequence[Sequence[str]],
    tag: str,
    spread: bool = False,
) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Joint tuples: for each order, its first node keeps draw order 0..n-1; every later node is
    placed against all earlier nodes it shares an edge with. spread: target per tuple = real
    rho + a centred draw of the edge's random-pair correlation (card sensitivity)."""
    nodes = {nn for o in orders for nn in o}
    preps = {nn: load_prep(nn) for nn in nodes}
    n = min(min(p[0]["n"].values()) for p in preps.values())
    rng = np.random.default_rng([SEED, 1 if spread else 0])
    out: dict[str, Any] = {"n": n, "tuples": {}, "edges": {}}
    cm: dict[tuple[str, str], tuple[np.ndarray, float, int]] = {}
    for a, b in edges:
        cm[(a, b)] = edge_corr(a, b, preps, n=n)
    tuples: dict[str, np.ndarray] = {}
    for order in orders:
        if order[0] not in tuples:
            tuples[order[0]] = np.arange(n)
        for new in order[1:]:
            cost = np.zeros((n, n))
            for (a, b), (c, rho, _) in cm.items():
                if node(b) == new and node(a) in tuples:
                    p, cc = node(a), c
                elif node(a) == new and node(b) in tuples:
                    p, cc = node(b), c.T
                else:
                    continue
                tv = np.full(n, rho)
                if spread:
                    eps = cc[np.arange(n), rng.permutation(n)]
                    tv = tv + (eps - float(np.nanmean(cc)))
                cost += np.abs(cc[tuples[p]] - tv[:, None])
            if not cost.any():
                raise RuntimeError(f"{new}: no edge to a placed node")
            tuples[new] = assign(cost)  # tuple t gets draw col[t] of the new node
    out["tuples"] = {k: v.tolist() for k, v in tuples.items()}
    for (a, b), (c, rho, cells) in cm.items():
        ta = np.array(out["tuples"][node(a)])
        tb = np.array(out["tuples"][node(b)])
        got = c[ta, tb]
        rnd = c[np.arange(n), np.random.default_rng([SEED, 2]).permutation(n)]
        out["edges"][f"{a}~{b}"] = {
            "rho": rho, "cells": cells, "mean": float(got.mean()),
            "q05": float(np.quantile(got, 0.05)), "q95": float(np.quantile(got, 0.95)),
            "share_band": float(np.mean(np.abs(got - rho) <= A_BAND)),
            "rand_mean": float(rnd.mean()), "rand_sd": float(rnd.std()),
            "A": bool(abs(got.mean() - rho) <= A_MEAN and np.mean(np.abs(got - rho) <= A_BAND)
                      >= A_SHARE),
        }  # fmt: skip
    (cache_dir() / f"match-{tag}.json").write_text(json.dumps(out))
    return out


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    # p8-exit-1 §5.1 (lead 2026-12-09): this code rebuilds the joint five's and W50's designs
    # from P8-origin files (tally2.Joint, tally9_report.all_doses). Do not run it as it stands;
    # a redo must drop W50 / W53-W56 from the joint draws, check E and correlations first.
    raise SystemExit(
        f"tally10joint {argv[:1]}: blocked under p8-exit-1 §5.1 (reads P8-origin files)"
    )
    cmd = argv[0]
    if cmd == "prep":
        for nn in argv[1:] or (*ORDER_MAIN, *ORDER_PAIR):
            print(prep(nn), flush=True)
    elif cmd == "match":
        which = argv[1:] or ["main", "spread", "r114"]
        for tag in which:
            if tag == "r114":
                m = match((*EDGES_CARD, *EDGES_R114), (ORDER_MAIN, (*ORDER_PAIR, "R114")), tag)
            else:
                m = match(EDGES_CARD, (ORDER_MAIN, ORDER_PAIR), tag, tag == "spread")
            print(tag, json.dumps(m["edges"], indent=1))
    elif cmd == "report":
        import tally10joint_report as rj

        md, js = rj.report()
        (RESULTS / "tally-10-joint-check.md").write_text(rj.check_md(js, js["prep"]))
        (RESULTS / "tally-10-joint.md").write_text(md)
        (RESULTS / "tally-10-joint.json").write_text(json.dumps(js, indent=1, default=float))
        print(md)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
