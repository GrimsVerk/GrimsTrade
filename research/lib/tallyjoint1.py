"""Lane tally-joint-1: a joint draw of the failed panel gates that keeps every gate's surrogate a
shared-phase surrogate on its own span (research/cards/tally-joint-1.md; card pushed before this
script's first run). Post hoc, descriptive.

Construction J3 per cluster (quarterly W53 W54 W55 W56 W59; JST W38 W39 W41n):
1. tally-2's J2 union draw up to the inverse FFT (filled stack, one phase per union frequency);
2. per gate, that continuous draw restricted to the gate's own span and transformed on it; the
   gate's own phase at each own frequency is the common rotation bringing its own spectrum
   closest (least squares) to it: arg sum_m Xhat_m(k) conj(F_m(k));
3. `paneldksize1.shared_phase` on the gate's own grid with those phases.
J3s(h) (pre-stated fallback): step 1's union phases from a complex Gaussian white sequence
smoothed over h union bins.

Each gate then runs panel-power-1's PS fitter unchanged (`panelpower1.batch_stats`) and rule (d)
(`tally2.rule_d`). Nothing re-scored, no verdict or count change. Cached files are untrusted
downloads: run with `python -I`.

    uv run python -I research/lib/tallyjoint1.py check J3          # checks 1 and (a), 200 draws
    uv run python -I research/lib/tallyjoint1.py run W56 J3 0 40   # joint batches -> cache
    uv run python -I research/lib/tallyjoint1.py marg J3           # check (b), marginals only
    uv run python -I research/lib/tallyjoint1.py report J3         # -> results/tally-joint-1.*

Pure functions are tested offline in tests/test_tallyjoint1.py.
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panelpower1 as pp  # noqa: E402
import tally2 as t2  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3625
QUART = t2.JOINT  # W53 W54 W55 W56 W59
JST = ("W38", "W39", "W41n")
JST_MAIN = ("W38", "W39")  # of tally-2's eight
ALL = QUART + JST
NEED = {"W57": 1, "W50": 1}  # shifted rank needed; every other gate 2
R2 = t2.R2
R1 = pp.R_GRID
R_FINE = t2.R_FINE
LEVELS = (0.10, 0.05)
SHOW_R = (0.0, 0.005, 0.01, 0.02)
N_BOOT = 2000
TOL_A = 0.10
# tally-2's main / J2 / calibrated readings (results/tally-2.md)
TALLY2 = {"J main": (0.0061, 0.0081), "J2 main": (0.0061, 0.0083),
          "J2 main calibrated (post hoc)": (0.0067, 0.0091),
          "J main calibrated (post hoc)": (0.0065, 0.0089)}  # fmt: skip
TALLY3_NO_W41 = 0.0062  # tally-3 post hoc without W41 (calibrated 0.66%)


def need(name: str) -> int:
    return NEED.get(name, 2)


# ------------------------------------------------------------------ pure pieces


def phase_draw(grid: np.ndarray, mask: np.ndarray, th: np.ndarray, demeaned: bool) -> np.ndarray:
    """`paneldksize1.shared_phase` with given phases th (nf, 1, s) or (nf, s) in place of the
    uniform draws (th[0] and, for an even length, th[-1] are used as given)."""
    import paneldksize1 as pdk

    g, nm = grid.shape
    if th.ndim == 2:
        th = th[:, None, :]
    z = own_z(grid, mask)
    f = np.fft.rfft(z, axis=0)
    x = np.fft.irfft(f[:, :, None] * np.exp(1j * th), n=g, axis=0)
    s = th.shape[2]
    out = np.full((g, nm, s), np.nan)
    for m in range(nm):
        mk = np.flatnonzero(mask[:, m])
        if not len(mk):
            continue
        srt = np.sort(grid[mk, m])
        order = np.argsort(x[mk, m, :], axis=0)
        v = np.empty((len(mk), s))
        np.put_along_axis(v, order, np.broadcast_to(srt[:, None], (len(mk), s)), axis=0)
        out[mk, m, :] = v
    res: np.ndarray = pdk.demean(out, mask) if demeaned else out
    return res


def own_z(grid: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Each market minus its mean over its defined cells, zero where undefined (shared_phase's
    FFT input)."""
    z = np.zeros(grid.shape)
    for m in range(grid.shape[1]):
        mk = mask[:, m]
        if mk.any():
            z[mk, m] = grid[mk, m] - grid[mk, m].mean()
    return z


def uniform_phases(rng: np.random.Generator, g: int, s: int) -> np.ndarray:
    """One phase per frequency of a length-g series, s draws, as shared_phase draws them."""
    nf = g // 2 + 1
    th = rng.uniform(0, 2 * np.pi, (nf, 1, s))
    th[0] = 0.0
    if g % 2 == 0:
        th[-1] = 0.0
    return th


def smooth_phases(rng: np.random.Generator, g: int, s: int, h: float) -> np.ndarray:
    """J3s(h): arg of a complex Gaussian white sequence over the nf frequencies, smoothed with a
    Gaussian kernel of SD h bins (reflected at the ends); 0 at frequency 0 and Nyquist."""
    nf = g // 2 + 1
    w = rng.normal(size=(nf, s)) + 1j * rng.normal(size=(nf, s))
    half = int(math.ceil(4 * h))
    ker = np.exp(-0.5 * (np.arange(-half, half + 1) / h) ** 2)
    pad = np.pad(w, ((half, half), (0, 0)), mode="reflect")
    sm = np.stack([np.convolve(pad[:, j], ker, mode="valid") for j in range(s)], axis=1)
    th = np.angle(sm)[:, None, :]
    th[0] = 0.0
    if g % 2 == 0:
        th[-1] = 0.0
    return th


def union_series(z: np.ndarray, th: np.ndarray) -> np.ndarray:
    """Step 1: the stacked (G, C) input with phases th (nf, 1, s) -> continuous (G, C, s)."""
    f = np.fft.rfft(z, axis=0)
    out: np.ndarray = np.fft.irfft(f[:, :, None] * np.exp(1j * th), n=z.shape[0], axis=0)
    return out


def own_phase(xr: np.ndarray, z: np.ndarray) -> np.ndarray:
    """Step 2: xr (G_i, M_i, s) the union draw on the gate's span and columns, z (G_i, M_i) its
    own shared_phase input; phases (nf_i, 1, s) = arg sum_m Xhat_m conj(F_m), 0 at frequency 0
    and Nyquist."""
    g = z.shape[0]
    xh = np.fft.rfft(xr, axis=0)
    f = np.fft.rfft(z, axis=0)
    th = np.angle((xh * np.conj(f)[:, :, None]).sum(axis=1))[:, None, :]
    th[0] = 0.0
    if g % 2 == 0:
        th[-1] = 0.0
    out: np.ndarray = th
    return out


def j3(
    th_union: np.ndarray, grids: Sequence[np.ndarray], masks: Sequence[np.ndarray],
    offsets: Sequence[int], z_stack: np.ndarray, demeaned: Sequence[bool],
) -> list[np.ndarray]:  # fmt: skip
    """The J3 draw of every gate of a cluster from union phases th_union (nf, 1, s) and the
    stacked (filled or zero-filled) union input z_stack (G, sum M)."""
    x = union_series(z_stack, th_union)
    c0 = np.cumsum([0, *[gr.shape[1] for gr in grids]])
    out = []
    for i, (gr, mk, o, dm) in enumerate(zip(grids, masks, offsets, demeaned, strict=True)):
        gi, nm = gr.shape
        xr = x[o : o + gi, c0[i] : c0[i] + nm, :]
        th = own_phase(xr, own_z(gr, mk))
        out.append(phase_draw(gr, mk, th, dm))
    return out


def marg_z(a: float, na: int, b: float, nb: int) -> float:
    """z of a difference of two binomial rates (SE from both)."""
    se = math.sqrt(a * (1 - a) / na + b * (1 - b) / nb)
    return (a - b) / se if se > 0 else 0.0


def b_pass(zs: Sequence[float]) -> tuple[bool, int, float]:
    """Check (b): every abs z <= 3 and the count of abs z > 2 at most 0.05 n + 2 SD."""
    n = len(zs)
    k = int(sum(abs(z) > 2 for z in zs))
    lim = 0.0455 * n + 2 * math.sqrt(n * 0.0455 * 0.9545)
    return all(abs(z) <= 3 for z in zs) and k <= lim, k, lim


# ------------------------------------------------------------------ clusters (need the cache)


class Cluster:  # pragma: no cover - needs the cache
    """Gates of one shared-outcome cluster on their union calendar."""

    def __init__(self, kind: str) -> None:
        self.kind = kind
        if kind == "Q":
            jt = t2.Joint()
            self.names = list(QUART)
            self.designs = {n: jt.designs[n] for n in QUART}
            self.seed = [t2.SEED, 1]  # tally-2's union stream (J3's step 1 = J2's draw)
        else:
            import tally1 as t1
            import tally3 as t3

            self.names = list(JST)
            self.designs = {"W38": t1.load("W38"), "W39": t1.load("W39"),
                            "W41n": t3.load("W41n").design}  # fmt: skip
            self.seed = [SEED, 50]
        self.markets = {n: list(self.designs[n].p.markets) for n in self.names}
        q0 = {n: self.designs[n].p.q0 for n in self.names}
        self.q0 = min(q0.values())
        self.offsets = [q0[n] - self.q0 for n in self.names]
        self.g = max(o + self.designs[n].grid.shape[0]
                     for o, n in zip(self.offsets, self.names, strict=True))  # fmt: skip
        self.union = sorted({m for v in self.markets.values() for m in v})

    def grids(self) -> list[np.ndarray]:
        return [self.designs[n].grid for n in self.names]

    def masks(self) -> list[np.ndarray]:
        return [self.designs[n].p.mask for n in self.names]

    def on_union(self, name: str, x: np.ndarray) -> np.ndarray:
        d = self.designs[name]
        z = np.full((self.g, len(self.union)), np.nan)
        o = self.offsets[self.names.index(name)]
        for j, m in enumerate(self.markets[name]):
            z[o : o + d.grid.shape[0], self.union.index(m)] = np.where(
                d.p.mask[:, j], x[:, j], np.nan
            )
        return z

    def real_corr(self) -> np.ndarray:
        real = {n: self.on_union(n, self.designs[n].grid) for n in self.names}
        k = len(self.names)
        c = np.eye(k)
        for i, a in enumerate(self.names):
            for j, b in enumerate(self.names):
                if i < j:
                    r = t2.pair_corr(real[a], real[b])
                    c[i, j] = c[j, i] = r if math.isfinite(r) else 0.0
        return c

    def filled(self) -> np.ndarray:
        if not hasattr(self, "_filled"):
            z, dfd = t2.stack(self.grids(), self.masks(), self.offsets)
            cg = [i for i, n in enumerate(self.names) for _ in self.markets[n]]
            cm = [m for n in self.names for m in self.markets[n]]
            self._filled = t2.fill_stack(z, dfd, cg, cm, self.real_corr())
        out: np.ndarray = self._filled
        return out

    def batch(self, bi: int, variant: str, s: int = pp.BATCH) -> dict[str, np.ndarray]:
        rng = np.random.default_rng([*self.seed, bi])
        if variant == "J3":
            th = uniform_phases(rng, self.g, s)
        elif variant.startswith("J3s"):
            th = smooth_phases(np.random.default_rng([SEED, 60, int(variant[3:]), bi]), self.g,
                               s, float(variant[3:]))  # fmt: skip
        else:
            raise ValueError(variant)
        dm = [self.designs[n].demeaned for n in self.names]
        out = j3(th, self.grids(), self.masks(), self.offsets, self.filled(), dm)
        return dict(zip(self.names, out, strict=True))


def cluster_of(name: str) -> str:
    return "Q" if name in QUART else "J"


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-joint-1"
    c.mkdir(parents=True, exist_ok=True)
    return c


def check(variant: str) -> str:  # pragma: no cover - needs the cache
    """Check 1 (real t) and check (a) (dose correlations, first 200 joint draws)."""
    j2 = json.loads((pp.cache_dir().parent / "tally-2" / "check-pairs-J2.json").read_text())
    L = [f"## Variant {variant}: checks 1 and (a), {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "### Check 1: real t of each loaded design", "",
         "| Design | rows | calendar offset | own span | real t | expected |",
         "|---|---:|---:|---:|---:|---|"]  # fmt: skip
    # W41n: -1.273 since tally-6 (2026-12-08) fixed tally-3's flip (it was +1.273, mirror side)
    expect = {**t2.RECORDED_T, "W38": -1.875, "W41n": -1.273}
    ok_all = True
    rows_a = []
    pairs: dict[str, list[float]] = {}
    for kind in ("Q", "J"):
        cl = Cluster(kind)
        for n, o in zip(cl.names, cl.offsets, strict=True):
            d = cl.designs[n]
            ex = expect.get(n)
            ok = ex is None or abs(d.real_t - ex) < 1e-3
            ok_all &= bool(ok)
            L.append(f"| {n} | {len(d.p.y):,} | {o} | {d.grid.shape[0]} | {d.real_t:+.4f} | "
                     f"{'-' if ex is None else f'{ex:+.3f}'} {'ok' if ok else 'NO'} |")  # fmt: skip
        real = {n: cl.on_union(n, cl.designs[n].grid) for n in cl.names}
        dz: dict[str, list[np.ndarray]] = {n: [] for n in cl.names}
        for bi in range(8):
            b = cl.batch(bi, variant)
            for n in cl.names:
                dz[n].append(b[n])
        dd = {n: np.concatenate(v, axis=2) for n, v in dz.items()}
        for i, a in enumerate(cl.names):
            for b_ in cl.names[i + 1 :]:
                ra, rb = real[a], real[b_]
                common = int((~np.isnan(ra) & ~np.isnan(rb)).sum())
                if common < 200:
                    rows_a.append(f"| {a}-{b_} | {common} | - | - | - | - | n/a (< 200 cells) |")
                    continue
                rr = t2.pair_corr(ra, rb)
                sim = np.array([t2.pair_corr(cl.on_union(a, dd[a][:, :, k]),
                                             cl.on_union(b_, dd[b_][:, :, k]))
                                for k in range(dd[a].shape[2])])  # fmt: skip
                ok = abs(sim.mean() - rr) <= TOL_A
                ok_all &= bool(ok)
                pairs[f"{a}-{b_}"] = [rr, float(sim.mean())]
                j2m = j2.get(f"{a}-{b_}", [math.nan, math.nan])[1]
                rows_a.append(f"| {a}-{b_} | {common:,} | {rr:+.3f} | {sim.mean():+.3f} | "
                              f"{np.quantile(sim, 0.05):+.2f} to {np.quantile(sim, 0.95):+.2f} | "
                              f"{'-' if math.isnan(j2m) else f'{j2m:+.3f}'} | "
                              f"{'yes' if ok else 'NO'} |")  # fmt: skip
    L += ["", "### Check (a): pooled dose correlation, real against the mean of 200 joint draws",
          "", f"| Pair | common cells | real | {variant} mean | 5-95% | tally-2 J2 mean | "
          f"within {TOL_A} |", "|---|---:|---:|---:|---|---:|---|", *rows_a,
          "", f"Checks 1 and (a) pass: **{'yes' if ok_all else 'NO'}**.", ""]  # fmt: skip
    (cache_dir() / f"check-a-{variant}.json").write_text(json.dumps({"ok": bool(ok_all), **pairs}))
    return "\n".join(L) + "\n"


def run(name: str, variant: str, b0: int, b1: int) -> None:  # pragma: no cover
    cl = Cluster(cluster_of(name))
    d = cl.designs[name]
    gi = ALL.index(name) + (0 if name in QUART else 50)
    sy = pp.sd_y(d)
    out = cache_dir()
    t0 = time.time()
    for bi in range(b0, b1):
        f = out / f"{name}-{variant}-{bi:03d}.npz"
        if f.exists():
            continue
        dz = cl.batch(bi, variant)[name]
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in R2])
        z = pp.batch_stats(d, dz, betas, np.random.default_rng([SEED, gi, bi, 1]),
                           np.random.default_rng([SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
        np.savez(f, betas=betas, sd_w=sw, **z)
        print(f"{name} {variant} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_npz(files: Sequence[Path]) -> dict[str, np.ndarray]:  # pragma: no cover
    zs = [np.load(p8_guard(f)) for f in files]
    if not zs:
        return {}
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def load_joint(name: str, variant: str) -> dict[str, np.ndarray]:  # pragma: no cover
    p8_guard(f"{name}-{variant}.npz")  # refuse P8-gate draws before touching the cache
    return load_npz(sorted(cache_dir().glob(f"{name}-{variant}-[0-9][0-9][0-9].npz")))


def load_own(name: str) -> tuple[dict[str, np.ndarray], tuple[float, ...]]:  # pragma: no cover
    """A gate's own PS run and its r grid: panel-power-1 (W39 W53 W55 W56), tally-1 (W38 W54 W57
    W59), tally-3 (W41n W50)."""
    root = cache_dir().parent
    if name in ("W39", "W53", "W55", "W56"):
        return pp.load_cell(name, "PS"), R1
    if name in ("W38", "W54", "W57", "W59"):
        return load_npz(sorted((root / "tally-1").glob(f"{name}-PS-[0-9][0-9][0-9].npz"))), R1
    return load_npz(sorted((root / "tally-3").glob(f"{name}-PS-[0-9][0-9][0-9].npz"))), R2


def marginals(variant: str) -> tuple[str, dict[str, Any]]:  # pragma: no cover
    """Check (b) and check 4 from per-gate marginals only (no all-fail share)."""
    L = [f"## Variant {variant}: checks (b) and 4 (per-gate marginals only), "
         f"{datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Rule (d) power (%) on the joint draws, own run in brackets, z of the difference "
         "(two binomials) after the slash.", "",
         "| Design | n joint / own | " + " | ".join(f"r {100 * r:g}%" for r in R1) + " |",
         "|---|---|" + "---:|" * len(R1)]  # fmt: skip
    zs_all: list[float] = []
    js: dict[str, Any] = {}
    size_ok = True
    for n in ALL:
        cj = load_joint(n, variant)
        co, grid_o = load_own(n)
        pj, po = t2.rule_d(cj, need(n)), t2.rule_d(co, need(n))
        nj, no = pj.shape[1], po.shape[1]
        cells, zs = [], []
        for r in R1:
            a, b = pj[R2.index(r)].mean(), po[grid_o.index(r)].mean()
            z = marg_z(a, nj, b, no)
            zs.append(z)
            cells.append(f"{100 * a:.1f} ({100 * b:.1f}) / {z:+.1f}")
        zs_all += zs
        size_ok &= bool(pj[0].mean() <= 0.05)
        js[n] = {"joint": (100 * pj.mean(axis=1)).tolist(), "z": zs, "n": [nj, no]}
        L.append(f"| {n} | {nj:,} / {no:,} | " + " | ".join(cells) + " |")
    ok, k, lim = b_pass(zs_all)
    L += [
        "",
        f"Check (b): {len(zs_all)} cells, max abs z {max(abs(z) for z in zs_all):.2f}, "
        f"{k} with abs z > 2 (limit {lim:.1f}): **{'pass' if ok else 'FAIL'}**. "
        f"Check 4 (size at r 0 <= 5% per gate): **{'pass' if size_ok else 'FAIL'}**.",
        "",
    ]
    js["check_b"] = {"ok": ok, "n_over_2": k, "limit": lim, "size_ok": size_ok}
    (cache_dir() / f"check-b-{variant}.json").write_text(json.dumps(js, default=float))
    return "\n".join(L) + "\n", js


# ------------------------------------------------------------------ the report


def all_fail(p: Mapping[str, np.ndarray], names: Sequence[str]) -> np.ndarray:
    allf = np.ones_like(p[names[0]], dtype=bool)
    for n in names:
        allf &= ~p[n]
    out: np.ndarray = allf.mean(axis=1)
    return out


def curves(pq: Mapping[str, np.ndarray], pjst: Mapping[str, np.ndarray],
           po: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:  # fmt: skip
    """F on the fine grid for every reading. pq / pjst: rule (d) booleans (len R2, N) of the
    joint clusters; po: own-run booleans of W38, W39 (grid R1), W57 (R1), W50 (R2)."""
    f5 = t2.on_fine(all_fail(pq, QUART), R2)
    f5i = t2.on_fine(np.prod([1 - pq[n].mean(axis=1) for n in QUART], axis=0), R2)
    fj = t2.on_fine(all_fail(pjst, JST_MAIN), R2)
    fj3 = t2.on_fine(all_fail(pjst, JST), R2)
    fji = t2.on_fine(np.prod([1 - pjst[n].mean(axis=1) for n in JST_MAIN], axis=0), R2)
    q = {n: 1 - t2.on_fine(po[n].mean(axis=1), R2 if n == "W50" else R1) for n in po}
    return {
        "main": f5 * fj * q["W57"],
        "five joint, W38 / W39 own runs independent": f5 * q["W38"] * q["W39"] * q["W57"],
        "S1: W57 bounded with the five": np.minimum(f5, q["W57"]) * fj,
        "reference: all eight independent (J3 marginals)": f5i * fji * q["W57"],
        "the five alone, joint": f5,
        "the five alone, independent": f5i,
        "W38 / W39, joint": fj,
        "side (post hoc set): without W41, W41n in the JST draw, W50 independent":
            f5 * fj3 * q["W57"] * q["W50"],
    }  # fmt: skip


def boot(pq: Mapping[str, np.ndarray], pjst: Mapping[str, np.ndarray],
         po: Mapping[str, np.ndarray]) -> dict[str, list[float]]:  # fmt: skip
    rng = np.random.default_rng([SEED, 99])
    nq, nj = pq[QUART[0]].shape[1], pjst[JST[0]].shape[1]
    res: dict[str, list[float]] = {"r90": [], "r95": []}
    for _ in range(N_BOOT):
        iq, ij = rng.integers(0, nq, nq), rng.integers(0, nj, nj)
        bq = {k: v[:, iq] for k, v in pq.items()}
        bj = {k: v[:, ij] for k, v in pjst.items()}
        bo = {k: v[:, rng.integers(0, v.shape[1], v.shape[1])] for k, v in po.items()}
        f = curves(bq, bj, bo)["main"]
        res["r90"].append(t2.first_below(f, 0.10))
        res["r95"].append(t2.first_below(f, 0.05))
    return {k: [float(np.quantile(v, q)) for q in (0.05, 0.5, 0.95)] for k, v in res.items()}


def report(variant: str) -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    cj = {n: load_joint(n, variant) for n in ALL}
    nmin = {k: min(cj[n]["t"].shape[1] for n in (QUART if k == "Q" else JST)) for k in "QJ"}
    cj = {n: {k: (v[:, : nmin[cluster_of(n)]] if v.ndim > 1 else v) for k, v in c.items()}
          for n, c in cj.items()}  # fmt: skip
    p = {n: t2.rule_d(c, need(n)) for n, c in cj.items()}
    pq = {n: p[n] for n in QUART}
    pjst = {n: p[n] for n in JST}
    po = {n: t2.rule_d(load_own(n)[0], need(n)) for n in ("W38", "W39", "W57", "W50")}
    cv = curves(pq, pjst, po)
    j: dict[str, Any] = {"variant": variant, "n": nmin, "r2": list(R2), "readings": {}}
    L = [f"# tally-joint-1: results ({variant}), {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         f"Card `research/cards/tally-joint-1.md`. {nmin['Q']:,} joint draws of the five "
         f"quarterly gates, {nmin['J']:,} of the JST gates (W38, W39, W41n), each gate a "
         "shared-phase surrogate on its own span with phases from a joint union draw (J3); "
         "panel-power-1's PS fitter, rule (d). Checks (a), (b), 4: "
         "`results/tally-joint-1-check.md`. No calibration anywhere.", "",
         "## The five and the JST pair: P(all fail | r), joint against independent", "",
         "| | " + " | ".join(f"r {100 * r:g}%" for r in R2) + " |",
         "|---|" + "---:|" * len(R2)]  # fmt: skip
    rows = (("F5 joint", all_fail(pq, QUART)),
            ("F5 independent", np.prod([1 - pq[n].mean(axis=1) for n in QUART], axis=0)),
            ("W38 / W39 joint", all_fail(pjst, JST_MAIN)),
            ("W38 / W39 independent",
             np.prod([1 - pjst[n].mean(axis=1) for n in JST_MAIN], axis=0)),
            ("W38 / W39 / W41n joint", all_fail(pjst, JST)))  # fmt: skip
    for lab, v in rows:
        L.append(f"| {lab} | " + " | ".join(f"{x:.4f}" for x in v) + " |")
        j[lab] = v.tolist()
    L += [
        "",
        "## Dependence across draws (correlation of t; pass (d) at r 1%)",
        "",
        "| Pair | t at r 0 | t at r 1% | pass at r 1% |",
        "|---|---:|---:|---:|",
    ]
    i1 = R2.index(0.01)
    j["dep"] = {}
    for grp in (QUART, JST):
        for a_i, a in enumerate(grp):
            for b in grp[a_i + 1 :]:
                c0 = float(np.corrcoef(cj[a]["t"][0], cj[b]["t"][0])[0, 1])
                c1 = float(np.corrcoef(cj[a]["t"][i1], cj[b]["t"][i1])[0, 1])
                cp = float(np.corrcoef(p[a][i1], p[b][i1])[0, 1])
                j["dep"][f"{a}-{b}"] = [c0, c1, cp]
                L.append(f"| {a}-{b} | {c0:+.2f} | {c1:+.2f} | {cp:+.2f} |")
    L += ["", "## F(r) and the common partial R^2 ruled out", "",
          "| Reading | " + " | ".join(f"r {100 * r:g}%" for r in SHOW_R) + " | r90 | r95 |",
          "|---|" + "---:|" * len(SHOW_R) + "---:|---:|"]  # fmt: skip
    for k, f in cv.items():
        vals = [float(f[R_FINE.index(r)]) for r in SHOW_R]
        r90, r95 = t2.first_below(f, 0.10), t2.first_below(f, 0.05)
        lab = f"**{k}: the five joint, W38 / W39 joint, W57 independent**" if k == "main" else k
        L.append(f"| {lab} | " + " | ".join(f"{x:.4f}" for x in vals)
                 + f" | {t2.fmt_r(r90)} | {t2.fmt_r(r95)} |")  # fmt: skip
        j["readings"][k] = {"F": vals, "r90": r90, "r95": r95}
    L += ["", "tally-2 for comparison (r90 / r95): " + "; ".join(
        f"{k} {100 * a:.2f} / {100 * b:.2f}%" for k, (a, b) in TALLY2.items())
        + f". tally-3 post hoc without W41: r95 {100 * TALLY3_NO_W41:.2f}%."]  # fmt: skip
    b = boot(pq, pjst, po)
    j["boot"] = b
    w = b["r95"][2] - b["r95"][0]
    L += [
        "",
        f"## MC error ({N_BOOT:,} bootstrap resamples, whole joint draws per cluster)",
        "",
        "| Reading | r90 5 / 50 / 95% | r95 5 / 50 / 95% | r95 width |",
        "|---|---|---|---:|",
        f"| main | {' / '.join(t2.fmt_r(x) for x in b['r90'])} | "
        f"{' / '.join(t2.fmt_r(x) for x in b['r95'])} | {100 * w:.2f} pts |",
        "",
        f"MC target (width <= 0.20 points): **{'met' if w <= 0.002 + 1e-12 else 'NOT met'}**.",
    ]
    j["target_met"] = bool(w <= 0.002 + 1e-12)
    return "\n".join(L) + "\n", j


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd, variant = argv[0], argv[1]
    chk = RESULTS / "tally-joint-1-check.md"
    if cmd == "check":
        text = check(variant)
        old = chk.read_text() if chk.exists() else "# tally-joint-1: checks before any rate\n\n"
        chk.write_text(old + text)
        print(text)
    elif cmd == "run":
        run(variant, argv[2], int(argv[3]), int(argv[4]))  # run NAME VARIANT b0 b1
    elif cmd == "marg":
        text, _ = marginals(variant)
        chk.write_text(chk.read_text() + "\n" + text)
        print(text)
    elif cmd == "report":
        texts, js = [], {}
        for v in variant.split(","):  # e.g. J3,J3s8
            text, js[v] = report(v)
            texts.append(text)
        (RESULTS / "tally-joint-1.md").write_text("\n".join(texts))
        (RESULTS / "tally-joint-1.json").write_text(json.dumps(js, indent=1, default=str) + "\n")
        print("\n".join(texts))
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
