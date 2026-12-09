"""Lane tally-11-open: tally-9's equity readings (and J3) re-tallied without W50 and W53-W55, on
open-built inputs and draws only (research/cards/tally-11-open.md; card pushed before any number).
A post hoc re-reading forced by a data-custody rule (CoS 2026-12-09 08:55 and 13:27 UTC), not a
new test. Nothing re-scored, no verdict or count change.

W56 and W59 (the quarterly pair left of tally-2's joint five) get rebuilt draws: their designs are
built here from the open series alone (Dallas Fed IHPD releases, Ken French returns), without the
W53-W55 loaders, and drawn with tally-2's (J) and tally-joint-1's (J3) constructions on the pair.
Every other gate keeps its stored draws, traced first. Every run installs an audit hook that
fails on any P8-origin path (`guard`).

    uv run python -I research/lib/tally11open.py check            # designs, real t, dependence
    uv run python -I research/lib/tally11open.py run J W56 0 40    # J draws of one gate
    uv run python -I research/lib/tally11open.py run J3 W59 0 40   # J3 draws of one gate
    uv run python -I research/lib/tally11open.py trace             # draw files, origin, sha256
    uv run python -I research/lib/tally11open.py checkE            # check E on open doses
    uv run python -I research/lib/tally11open.py report            # -> results/tally-11-open.*

Cached files are untrusted downloads: run with `python -I`. Pure pieces tested offline in
tests/test_tally11open.py.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import sys
import time
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panelpower1 as pp  # noqa: E402
import tally2 as t2  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
LANE = "tally-11-open"
OUT = ("W50", "W53", "W54", "W55")  # "bound": custody, not evidence
PAIR = ("W56", "W59")  # rebuilt from the open series
GI2 = {"W56": 3, "W59": 4}  # tally-2's JOINT index (its IAAFT / nested S streams)
GIJ = {"W56": 3, "W59": 4}  # tally-joint-1's ALL index
RECORDED = {"W56": -2.238, "W59": -0.229}  # gate-null rows (W59 also tally-2's RECORDED_T)
RECORDED_ROWS = {"W56": 2615, "W59": 3030}  # gate-null rows; W56 also #541 section 3
SEED_J3 = 3625  # tally-joint-1's SEED
N_BATCH = 40
PREFIX = "q2"  # file prefix of the rebuilt draws (not a P8-derived name)

# ------------------------------------------------------------------ open-audit hook (pure rule)

# p8-slip-2's rule (#542, `snaps.p8_origin`): P8 copy folders, and cached files named after W50 or
# W53-W56; W59 added here (its only stored draws are joint with W53-W56).
P8_NAMED = re.compile(r"^(?:A-|dose-)?(W50|W53|W54|W55|W56|W59)(?:[-_.]|$)")
# cache folders whose every file holds the five or a P8 path (tally-2's joint draws), and the
# folders never walked or read
DENY_DIRS = ("tally-2", "quarantine", "private-ledger")
# single cached files holding pairs or curves with W50 / W53-W55
DENY_FILES = ("tally-9/check-E.json",)
# results whose curves hold the five
DENY_RESULTS = ("tally-1.json", "tally-2.json", "tally-joint-1.json")


class P8AuditError(RuntimeError):
    """A P8-origin path (or a file built from one) was about to be read."""


def denied(path: str, root: str, results: str, p8_names: Sequence[str]) -> str | None:
    """Why `path` may not be read in this lane, or None. root: the cache root; results: the
    repo's research/results folder; p8_names: P8's copy-folder names (`<P8>`, `<P8V>` and the
    registry's)."""
    ap = os.path.abspath(path)
    parts = Path(ap).parts
    if any(p == n or p.startswith(n + "-") for p in parts for n in p8_names):
        return "P8 copy folder"
    m = P8_NAMED.match(parts[-1]) if parts else None
    if m:
        return f"built from {m.group(1)}"
    rootp = os.path.abspath(root)
    if ap == rootp or ap.startswith(rootp + os.sep):
        rel = Path(os.path.relpath(ap, rootp))
        if rel.parts and rel.parts[0] in DENY_DIRS:
            return f"denied folder {rel.parts[0]}"
        if rel.as_posix() in DENY_FILES:
            return f"denied file {rel.as_posix()}"
    if os.path.dirname(ap) == os.path.abspath(results) and parts[-1] in DENY_RESULTS:
        return f"denied result {parts[-1]}"
    return None


OPENED: list[str] = []  # files and folders opened under the cache root (trace)
_INSTALLED: list[bool] = []


def p8_dir_names() -> list[str]:  # pragma: no cover - reads the private registry
    from grimstrade import privdata

    names = ["<P8>", "<P8V>"]
    for key in ("dir", "vintage_dir"):
        with contextlib.suppress(privdata.PrivateDataError):
            names.append(str(privdata.text("P8", key)))
    return names


def guard() -> None:  # pragma: no cover - installs a process-wide hook
    """Fail on any P8 path for the rest of the process; log every open under the cache root."""
    if _INSTALLED:
        return
    if os.environ.get("GRIMSTRADE_P8_REPRODUCE"):
        raise SystemExit("GRIMSTRADE_P8_REPRODUCE must be unset in this lane")
    import hhcredit1 as hc

    root = os.path.abspath(os.path.expanduser(str(hc.cache())))
    res = str(RESULTS)
    names = p8_dir_names()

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
            raise P8AuditError(f"tally-11-open audit: refused ({why})")
        ap = os.path.abspath(path)
        if ap.startswith(root + os.sep):
            OPENED.append(os.path.relpath(ap, root))

    sys.addaudithook(hook)
    _INSTALLED.append(True)


# ------------------------------------------------------------------ the pair (needs the cache)


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / LANE
    c.mkdir(parents=True, exist_ok=True)
    return c


def open_designs() -> tuple[dict[str, pp.Design], dict[str, Any]]:  # pragma: no cover
    """W56 and W59 as `panelcycle1.load_gates` + `paneldksize1.load_gate` build them, without the
    W53-W55 loaders. Returns (designs, info: own fit b / t / rows per gate)."""
    import gatenull5 as g5
    import hhcredit1 as hc
    import houseval1 as hv
    import paneldksize1 as pdk
    import wide34 as w34
    from wide25 import excess

    rets, _ = hc.load_rets(0)
    p18 = excess(hv.restrict(rets))
    dose56 = hc.demean(hv.doses(hv.load_releases()))
    rows56 = hc.base_rows(p18, dose56, hc.Spec(d0=hv.ROW_FIRST))
    rels = w34.load_rels()
    first = next(r for r in rels if r.name == hv.FIRST_RELEASE)
    dose59 = hc.demean(w34.doses(rels, first))
    rows59 = hc.base_rows(p18, dose59, hc.Spec())
    out: dict[str, pp.Design] = {}
    info: dict[str, Any] = {}
    for name, dose, rows in (("W56", dose56, rows56), ("W59", dose59, rows59)):
        p, grid, _ = pdk.build_panel(rows, dose, hc.LAGS, p18)
        b, t, n = hc.fit(rows, dose, hc.Spec())
        gi = pdk.GATES.index(name)
        d = pp.Design(name, p, grid, True, tuple(hc.SHIFTS), [pdk.SEED, gi, 1], Path("-"),
                      [pdk.SEED, gi, 4], None)  # fmt: skip
        d.real_t = float(g5.dk_t(d.p, 0, pp.row0(d, d.grid[:, :, None]))[1][0])
        out[name] = d
        info[name] = {"own_b": b, "own_t": t, "own_rows": n, "rows": int(len(p.y)),
                      "real_t": d.real_t, "q0": int(p.q0), "G": int(grid.shape[0]),
                      "markets": list(map(str, p.markets)),
                      "dose": {str(c): {str(k): float(v) for k, v in s.items()}
                               for c, s in dose.items()}}  # fmt: skip
    return out, info


class Pair:  # pragma: no cover - needs the cache
    """The pair on its own union calendar: tally-2's J batch and tally-joint-1's J3 cluster."""

    def __init__(self, designs: dict[str, pp.Design]) -> None:
        import tallyjoint1 as tj

        self.designs = designs
        q0 = {n: designs[n].p.q0 for n in PAIR}
        self.q0 = min(q0.values())
        self.offsets = [q0[n] - self.q0 for n in PAIR]
        cl = object.__new__(tj.Cluster)
        cl.kind = "Q"
        cl.names = list(PAIR)
        cl.designs = designs
        cl.seed = [t2.SEED, 1]  # tally-joint-1's quarterly union stream (tally-2's)
        cl.markets = {n: list(designs[n].p.markets) for n in PAIR}
        cl.q0 = self.q0
        cl.offsets = list(self.offsets)
        cl.g = max(o + designs[n].grid.shape[0] for o, n in zip(self.offsets, PAIR, strict=True))
        cl.union = sorted({m for v in cl.markets.values() for m in v})
        self.cluster = cl

    def batch(self, bi: int, variant: str, s: int = pp.BATCH) -> dict[str, np.ndarray]:
        if variant == "J":
            rng = np.random.default_rng([t2.SEED, 1, bi])
            ds = [self.designs[n] for n in PAIR]
            out = t2.joint_phase(rng, [d.grid for d in ds], [d.p.mask for d in ds],
                                 self.offsets, s)  # fmt: skip
            return dict(zip(PAIR, out, strict=True))
        if variant == "J3":
            res: dict[str, np.ndarray] = self.cluster.batch(bi, "J3", s)
            return res
        raise ValueError(variant)

    def on_union(self, name: str, x: np.ndarray) -> np.ndarray:
        out: np.ndarray = self.cluster.on_union(name, x)
        return out


def draw_file(name: str, variant: str, bi: int) -> Path:  # pragma: no cover - needs the cache
    return cache_dir() / f"{PREFIX}-{name}-{variant}-{bi:03d}.npz"


def run(variant: str, name: str, b0: int, b1: int) -> None:  # pragma: no cover
    """Batches b0 .. b1 - 1 of one gate: tally-2's (J) or tally-joint-1's (J3) seeds and fitter."""
    guard()
    ds, _ = open_designs()
    pr = Pair(ds)
    d = ds[name]
    seed, gi = (t2.SEED, GI2[name]) if variant == "J" else (SEED_J3, GIJ[name])
    sy = pp.sd_y(d)
    t0 = time.time()
    for bi in range(b0, b1):
        f = draw_file(name, variant, bi)
        if f.exists():
            continue
        dz = pr.batch(bi, variant)[name]
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in t2.R2])
        z = pp.batch_stats(d, dz, betas, np.random.default_rng([seed, gi, bi, 1]),
                           np.random.default_rng([seed, gi, bi, 2]), pp.N_IN)  # fmt: skip
        tmp = f.with_suffix(".tmp.npz")
        np.savez(tmp, betas=betas, sd_w=sw, **z)
        tmp.replace(f)
        print(f"{name} {variant} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_pair(variant: str) -> dict[str, dict[str, np.ndarray]]:  # pragma: no cover
    out = {}
    for n in PAIR:
        fs = sorted(cache_dir().glob(f"{PREFIX}-{n}-{variant}-[0-9][0-9][0-9].npz"))
        if len(fs) != N_BATCH:
            raise RuntimeError(f"{n} {variant}: {len(fs)} of {N_BATCH} batches")
        zs = [np.load(f) for f in fs]
        out[n] = {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
                  for k in zs[0].files}  # fmt: skip
    return out


def check() -> str:  # pragma: no cover - needs the cache
    """Before any rate: real t of the open designs against the record and the gates' own fit;
    rows; the pair's dose correlation kept by the J and J3 draws (first 200)."""
    guard()
    ds, info = open_designs()
    pr = Pair(ds)
    L = ["# tally-11-open: checks before any rate", "",
         "## Open designs of the pair (no W53-W55 loader called)", "",
         "| Gate | rows | own fit rows | recorded t | own fit t | design t (vectorised DK) | "
         "gap design / own | gap / record | ok |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---|"]  # fmt: skip
    ok_all = True
    for n in PAIR:
        v = info[n]
        g_own = abs(v["real_t"] - v["own_t"])
        g_rec = abs(v["real_t"] - RECORDED[n])
        rows_ok = RECORDED_ROWS.get(n, v["rows"]) == v["rows"] == v["own_rows"]
        ok = g_own < 1e-9 and g_rec < 1e-3 and rows_ok
        ok_all &= ok
        L.append(f"| {n} | {v['rows']:,} | {v['own_rows']:,} | {RECORDED[n]:+.3f} | "
                 f"{v['own_t']:+.6f} | {v['real_t']:+.6f} | {g_own:.1e} | {g_rec:.1e} | "
                 f"{'yes' if ok else 'NO'} |")  # fmt: skip
    real = {n: pr.on_union(n, ds[n].grid) for n in PAIR}
    rr = t2.pair_corr(real["W56"], real["W59"])
    L += [
        "",
        f"Union calendar of the pair: offsets {pr.offsets}, {pr.cluster.g} quarters, "
        f"{len(pr.cluster.union)} markets.",
        "",
        "## Dependence kept (pooled dose correlation W56-W59, real against the mean of the "
        "first 200 draws; abs diff <= 0.10)",
        "",
        "| Construction | real | draws mean | 5-95% | ok |",
        "|---|---:|---:|---|---|",
    ]
    dep = {}
    for variant in ("J", "J3"):
        dz: dict[str, list[np.ndarray]] = {n: [] for n in PAIR}
        for bi in range(8):
            b = pr.batch(bi, variant)
            for n in PAIR:
                dz[n].append(b[n])
        cz = {n: np.concatenate(v, axis=2) for n, v in dz.items()}
        sim = np.array([t2.pair_corr(pr.on_union("W56", cz["W56"][:, :, k]),
                                     pr.on_union("W59", cz["W59"][:, :, k]))
                        for k in range(cz["W56"].shape[2])])  # fmt: skip
        ok = abs(float(sim.mean()) - rr) <= 0.10
        ok_all &= ok
        dep[variant] = [rr, float(sim.mean())]
        L.append(f"| {variant} | {rr:+.3f} | {sim.mean():+.3f} | {np.quantile(sim, 0.05):+.2f} "
                 f"to {np.quantile(sim, 0.95):+.2f} | {'yes' if ok else 'NO'} |")  # fmt: skip
    L += ["", f"All pass: **{'yes' if ok_all else 'NO'}**.", ""]
    info2 = {n: {k: v for k, v in info[n].items() if k != "dose"} for n in PAIR}
    (cache_dir() / "check-ok.json").write_text(json.dumps(
        {"ok": ok_all, "info": info2, "dependence": dep, "offsets": pr.offsets,
         "g": pr.cluster.g}, default=float, indent=1))  # fmt: skip
    (cache_dir() / "doses-pair.json").write_text(json.dumps({n: info[n]["dose"] for n in PAIR}))
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ trace helpers


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def set_hash(hashes: Iterable[str]) -> str:
    """sha256 of the sorted per-file sha256 list (one hex per line)."""
    return hashlib.sha256("\n".join(sorted(hashes)).encode()).hexdigest()


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        txt = check()
        (RESULTS / f"{LANE}-check.md").write_text(txt)
        print(txt)
    elif cmd == "run":
        run(argv[1], argv[2], int(argv[3]), int(argv[4]))
    else:
        import tally11open_report as rep

        fn: Callable[[], Any] = getattr(rep, cmd)
        fn(*argv[1:])


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
