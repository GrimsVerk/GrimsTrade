"""Lane tally-r114: R114 enters the equity family through an adapter that re-scales per
calendar (the gate's own design inside the PS draws). Card research/cards/tally-r114.md (pushed
before any number). Post hoc, descriptive; nothing re-scored, no verdict or count change.

tally-8 dropped R114 at its check: its fitter shifted a dose scaled once at k = 0, while the gate
z-scores the dose and its controls within country on each calendar's own rows. Here each
calendar s is fitted on the gate's own rows R_s with the gate's own basis (z controls within
country on R_s, country dummies), and every fitted dose column is z-scored within country on
the fit's own rows (k = 0, the 40 calendars, the IAAFT surrogates, the nested S draws), as the
gate's own fit and its own S null do. The planted term is the surrogate dose at the row's own
month (lag 0, not re-scaled), 0 where that dose is undefined.

    uv run python -I research/lib/tallyr114.py check     # adapter + check E -> results
    uv run python -I research/lib/tallyr114.py checkx    # cross-calendar check E (reading B)
    uv run python -I research/lib/tallyr114.py run 0 3   # 1,000 PS draws (part 0 of 3)
    uv run python -I research/lib/tallyr114.py a         # per-draw check A0
    uv run python -I research/lib/tallyr114.py report    # -> results/tally-r114.md / .json

Cached files are untrusted downloads: run with `python -I`. Pure pieces tested offline in
tests/test_tallyr114.py.
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import paneldksize1 as pdk  # noqa: E402
import panelpower1 as pp  # noqa: E402
import tally2 as t2  # noqa: E402
import tally3 as t3  # noqa: E402
import tally8 as t8  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
NAME = "R114"
SEED = t8.SEED  # 3628
GI = t8.GI[NAME]  # 24, reserved by tally-8's card and never used
TOL = 1e-10
N_DRAWS = 1000


# ------------------------------------------------------------------ pure pieces


def zscore_cols(x: np.ndarray, grp: np.ndarray) -> np.ndarray:
    """Columns of x (n, J) z-scored within each group of grp (n,) (ddof 1; 0 where a group's SD
    is 0 or it has one row): sentimenteu1.zscore_within per column, vectorised."""
    out = np.empty_like(x, dtype=float)
    for g in np.unique(grp):
        ix = grp == g
        v = x[ix]
        if ix.sum() > 1:
            sd = v.std(axis=0, ddof=1)
            out[ix] = np.where(sd > 0, (v - v.mean(axis=0)) / np.where(sd > 0, sd, 1.0), 0.0)
        else:
            out[ix] = 0.0
    return out


def plant_at(p: g5.Panel, dz: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """The planted dose at each kept row's own period (lag 0) from dz (G, M, S); 0 where the
    period is off the grid or the dose is undefined there (NaN)."""
    gi = p.d[keep] - p.q0
    ok = (gi >= 0) & (gi < dz.shape[0])
    out = np.zeros((len(keep), dz.shape[2]))
    out[ok] = dz[gi[ok], p.mk[keep][ok]]
    out[np.isnan(out)] = 0.0
    return out


@dataclass
class Rescaled:
    """The extended fitter's pieces: the base design d (k = 0 rows), the union panel u whose
    `sub[s]` holds each calendar's own rows and basis, and the re-scaling hook."""

    d: pp.Design
    u: g5.Panel
    shifts: tuple[int, ...]
    rescale: bool = True
    grp0: np.ndarray = field(default_factory=lambda: np.zeros(0, int))

    def scale(self, x: np.ndarray, grp: np.ndarray) -> np.ndarray:
        return zscore_cols(x, grp) if self.rescale else x

    def x0(self, dz: np.ndarray) -> np.ndarray:
        return self.scale(pp.row0(self.d, dz), self.grp0)

    def xs(self, dz: np.ndarray, s: int) -> np.ndarray:
        keep = g5.sub(self.u, s).keep
        return self.scale(g5.row_values(self.u, dz, s), self.u.mk[keep])

    def ws(self, dz: np.ndarray, s: int) -> np.ndarray:
        return plant_at(self.u, dz, g5.sub(self.u, s).keep)


def batch_stats(
    r: Rescaled, dz: np.ndarray, betas: np.ndarray, rng_i: np.random.Generator,
    rng_s: np.random.Generator, n_in: int,
) -> dict[str, np.ndarray]:  # fmt: skip
    """panelpower1.batch_stats with the calendars on their own rows / basis and every fitted
    dose column re-scaled within country on the fit's rows. With rescale off and every
    calendar's rows and basis taken from the base panel it equals panelpower1.batch_stats."""
    d = r.d
    p = d.p
    s = dz.shape[2]
    nr = betas.shape[0]
    w0 = pp.row0(d, dz)
    x0 = r.x0(dz)
    l0 = pp.dk_lin(p, 0, x0, w0)
    t0 = l0.t(betas)
    b0 = l0.coef(betas)
    sh = np.empty((nr, s, len(r.shifts)))
    for i, k in enumerate(r.shifts):
        lk = pp.dk_lin(r.u, k, r.xs(dz, k), r.ws(dz, k))
        sh[:, :, i] = lk.t(betas)
    out = {
        "b": b0,
        "t": t0,
        "rS": pp.rank_pred(t0, sh),
        "rI": np.zeros((nr, s), dtype=int),
        "s95": np.full((nr, s), np.nan),
        "rP": np.zeros((nr, s), dtype=int),
    }
    passes = (b0 < 0) & (t0 <= -2.0)
    need = np.flatnonzero(passes.any(axis=0))
    if len(need):
        sur = pdk.surrogate_rows(rng_i, p, dz[:, :, need], pp.N_SURR, pp.IAAFT_ROUNDS)
        keep = g5.sub(p, 0).keep
        xs = r.scale(sur[keep].reshape(len(keep), len(need) * pp.N_SURR), r.grp0)
        li = pp.dk_lin(p, 0, xs, np.repeat(w0[:, need], pp.N_SURR, axis=1))
        bt = np.repeat(betas[:, need], pp.N_SURR, axis=1)
        ti = li.t(bt).reshape(nr, len(need), pp.N_SURR)
        out["rI"][:, need] = pp.rank_pred(t0[:, need], ti)
        for j in need:
            gj = np.where(p.mask, dz[:, :, j], np.nan)
            ns = pdk.shared_phase(rng_s, gj, p.mask, n_in, demeaned=d.demeaned)
            ln = pp.dk_lin(p, 0, r.x0(ns), w0[:, j : j + 1])
            tn = ln.t(betas[:, j : j + 1])
            out["s95"][:, j] = np.quantile(np.abs(tn), 0.95, axis=1)
            out["rP"][:, j] = pp.rank_pred(t0[:, j], tn[:, : pp.N_SURR])
    return out


def base_as_rescaled(d: pp.Design) -> Rescaled:
    """The unchanged fitter as a Rescaled (identity hook, calendars on the base panel)."""
    return Rescaled(d, d.p, tuple(d.shifts), rescale=False, grp0=d.p.mk[g5.sub(d.p, 0).keep])


# ------------------------------------------------------------------ the adapter (needs the cache)


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-r114"
    c.mkdir(parents=True, exist_ok=True)
    return c


@dataclass
class Built:
    r: Rescaled
    own_t: list[float]  # the gate's own fit per calendar
    own_n: list[int]
    fit_t: float
    fit_n: int
    x_design0: np.ndarray  # the gate's own k = 0 design
    y0: np.ndarray
    per0: np.ndarray
    extra_rows: int


def build() -> Built:  # pragma: no cover - needs the cache
    """tally-8's base design for R114 plus the union panel of every calendar's own rows."""
    import sentimenteu1 as s1
    import sentimenteurep1 as mod

    inp = mod.Inputs()
    rows0 = mod.gate_rows(inp, shift=0)
    zd = t8.zdose(inp.dose, rows0)
    res: list[tuple[float, float, int]] = []
    cap = t3.capture(lambda: res.append(s1.fit(rows0, mod.CTRL, 12)))
    cells = [(str(r[0]), int(r[1])) for r in rows0]
    p, grid = t3.panel_from_capture(cap, cells, zd, t8.FLIP[NAME])
    d = t8._design(NAME, p, grid, mod.SHIFTS)
    x0, y0, per0 = s1.design(rows0, mod.CTRL)
    # union of every calendar's own rows
    cal_rows = {s: mod.gate_rows(inp, shift=s) for s in mod.SHIFTS}
    index: dict[tuple[str, int], int] = {}
    ys: list[float] = []
    for rr in [rows0, *cal_rows.values()]:
        for r in rr:
            key = (str(r[0]), int(r[1]))
            if key not in index:
                index[key] = len(ys)
                ys.append(float(r[2]))
            elif ys[index[key]] != float(r[2]):
                raise RuntimeError(f"outcome of {key} differs between calendars")
    keys = sorted(index, key=lambda k: index[k])
    mi = {c: j for j, c in enumerate(p.markets)}
    u = g5.Panel(markets=p.markets, mk=np.array([mi[c] for c, _ in keys]),
                 d=np.array([m for _, m in keys]),
                 y=t8.FLIP[NAME] * np.array(ys), ctrl=np.zeros((len(keys), 0)), lags=12,
                 q0=p.q0, mask=p.mask)  # fmt: skip
    own_t, own_n = [], []
    set0 = {(str(r[0]), int(r[1])) for r in rows0}
    extra = 0
    for s, rr in cal_rows.items():
        xs, _, ps = s1.design(rr, mod.CTRL)
        keep = np.array([index[(str(r[0]), int(r[1]))] for r in rr])
        q, _ = np.linalg.qr(xs[:, 1:])
        p0 = ps - ps.min()
        u.sub[s] = g5.Sub(keep=keep, q=q, p0=p0, np_=int(p0.max()) + 1)
        _, tt, nn = s1.fit(rr, mod.CTRL, 12)
        own_t.append(float(tt))
        own_n.append(int(nn))
        extra += sum((str(r[0]), int(r[1])) not in set0 for r in rr)
    r = Rescaled(d, u, tuple(mod.SHIFTS), True, p.mk[g5.sub(p, 0).keep])
    return Built(r, own_t, own_n, float(res[0][1]), int(res[0][2]), x0, y0, per0, extra)


def real_t(b: Built) -> tuple[float, list[float], list[int]]:  # pragma: no cover
    """Adapter t at k = 0 and on every calendar for the real dose (fitter orientation)."""
    r = b.r
    g = r.d.grid[:, :, None]
    t0 = float(g5.dk_t(r.d.p, 0, r.x0(g))[1][0])
    ts, ns = [], []
    for s in r.shifts:
        ts.append(float(g5.dk_t(r.u, s, r.xs(g, s))[1][0]))
        ns.append(len(g5.sub(r.u, s).keep))
    return t0, ts, ns


def check() -> str:  # pragma: no cover - needs the cache
    """Checks 1-5 (card) and check E -> cache check-ok.json and results/tally-r114-check.md."""
    from gatepower import dk_fit

    b = build()
    r = b.r
    p = r.d.p
    flip = t8.FLIP[NAME]
    rec_t, _ = t8.RECORD[NAME]
    pred = t8.PRED[NAME]
    # (1) dose column
    g = r.d.grid[:, :, None]
    c1 = float(np.max(np.abs(r.x0(g)[:, 0] - b.x_design0[:, 0])))
    # (2) k = 0
    t0, ts, ns = real_t(b)
    gap0 = abs(flip * t0 - b.fit_t)
    n0 = len(g5.sub(p, 0).keep)
    # (3) calendars
    gaps = [abs(flip * a - o) for a, o in zip(ts, b.own_t, strict=True)]
    rows_ok = ns == b.own_n
    gap_cal = float(np.nanmax(gaps))

    # (4) rank on the predicted side (record orientation = fitter's x flip; R114 flip 1)
    def rank(tt: Sequence[float], t_real: float) -> int:
        return int(1 + sum(1 for x in tt if x * pred > t_real * pred))

    r_ad = rank([flip * x for x in ts], flip * t0)
    r_own = rank(b.own_t, b.fit_t)
    side_exp = -(pred * rec_t)
    side_ok = abs(t0 - side_exp) <= t3.REC_TOL + 1e-9
    rec_ok = abs(flip * t0 - rec_t) <= t3.REC_TOL + 1e-9
    # (5) the gate's own S-null re-z-scoring against the hook, on 5 shared-phase paths
    rng = np.random.default_rng([SEED, GI, 77])
    sur = pdk.shared_phase(rng, r.d.grid, p.mask, 5, demeaned=False)
    keep0 = g5.sub(p, 0).keep
    gate_t = []
    cs = [p.markets[m] for m in p.mk[keep0]]
    import sentimenteu1 as s1

    for j in range(5):
        xx = b.x_design0.copy()
        xx[:, 0] = s1.zscore_within(pp.row0(r.d, sur[:, :, j : j + 1])[:, 0], cs)
        gate_t.append(dk_fit(xx, b.y0, b.per0, 12, 0)[1])
    hook_t = flip * g5.dk_t(p, 0, r.x0(sur))[1]
    c5 = float(np.max(np.abs(np.array(gate_t) - hook_t)))
    ok = (c1 < TOL and gap0 < TOL and n0 == b.fit_n == 2864 and rec_ok and gap_cal < TOL
          and rows_ok and r_ad == r_own and side_ok and c5 < TOL)  # fmt: skip
    info: dict[str, Any] = {
        "dose_col_gap": c1, "k0_gap": gap0, "adapter_t": flip * t0, "fit_t": b.fit_t,
        "rows0": n0, "cal_gap": gap_cal, "cal_rows_ok": bool(rows_ok), "rank_adapter": r_ad,
        "rank_own": r_own, "side": t0, "side_exp": side_exp, "side_ok": bool(side_ok),
        "snull_gap": c5, "extra_rows": b.extra_rows, "rows_cal": ns, "own_t": b.own_t,
        "ok": bool(ok),
    }  # fmt: skip
    # check E (tally-8's, same calendar, monthly)
    t8c = t8.cache_dir()
    dose = {n: json.loads((t8c / f"dose-{n}.json").read_text()) for n in
            ("R114", "R111", "R117", "W121")}  # fmt: skip
    dose = {n: {c: {int(k): v for k, v in s.items()} for c, s in dd.items()}
            for n, dd in dose.items()}  # fmt: skip
    w41 = t8.by_iso3(t3.source("W41").dose)
    ce = {}
    for o, do in (("R111", dose["R111"]), ("R117", dose["R117"]), ("W121", dose["W121"]),
                  ("W41", w41)):  # fmt: skip
        rho, n = t3.dict_corr(dose["R114"], do)
        ce[f"R114~{o}"] = {"rho": rho, "n": n, "how": t8.combine(rho, n)}
    info["check_E"] = ce
    (cache_dir() / "check-ok.json").write_text(json.dumps(info, default=float))
    return check_md(info)


def check_md(ck: dict[str, Any]) -> str:
    L = ["# tally-r114: checks (before any rate)", "",
         "Card `research/cards/tally-r114.md`. R114's adapter with each calendar on its own rows "
         "and basis and every fitted dose re-scaled within country on the fit's rows.", "",
         "| Check | value | needed | ok |", "|---|---|---|---|",
         f"| 1 dose column vs the gate's design | {ck['dose_col_gap']:.1e} | < 1e-10 | "
         f"{'yes' if ck['dose_col_gap'] < TOL else 'NO'} |",
         f"| 2 t at k = 0: adapter / own fit | {ck['adapter_t']:+.6f} / {ck['fit_t']:+.6f} (gap "
         f"{ck['k0_gap']:.1e}); rows {ck['rows0']:,} | < 1e-10; 2,864; record -2.10 | "
         f"{'yes' if ck['k0_gap'] < TOL else 'NO'} |",
         f"| 3 the 40 calendars: largest gap to the gate's own fit | {ck['cal_gap']:.1e}; rows "
         f"equal: {'yes' if ck['cal_rows_ok'] else 'NO'} | < 1e-10, equal | "
         f"{'yes' if ck['cal_gap'] < TOL and ck['cal_rows_ok'] else 'NO'} |",
         f"| 4 real-t rank of 41: adapter / own | {ck['rank_adapter']} / {ck['rank_own']} | equal "
         f"| {'yes' if ck['rank_adapter'] == ck['rank_own'] else 'NO'} |",
         f"| 4 side check: adapter t (fitter side) / expected | {ck['side']:+.3f} / "
         f"{ck['side_exp']:+.2f} | equal to rounding | {'yes' if ck['side_ok'] else 'NO'} |",
         f"| 5 hook vs the gate's own S-null re-z-scoring (5 paths) | {ck['snull_gap']:.1e} | "
         f"< 1e-10 | {'yes' if ck['snull_gap'] < TOL else 'NO'} |",
         "", f"Row-calendar instances outside the k = 0 rows (over the 40): {ck['extra_rows']:,} "
         "(planted term 0 there, card).", "",
         f"**R114 {'passes every check and enters' if ck['ok'] else 'FAILS a check: dropped'}.**",
         "", "## Check E (tally-8's, same calendar, monthly)", "",
         "| New gate | with | rho | common cells | combination (abs(rho) >= 0.20 on >= 30 cells: "
         "bound) |", "|---|---|---:|---:|---|"]  # fmt: skip
    for k, v in ck.get("check_E", {}).items():
        a, b = k.split("~")
        L.append(f"| {a} | {b} | {v['rho']:+.3f} | {v['n']} | {v['how']} |")
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ draws (need the cache)


def run(part: int = 0, parts: int = 1) -> None:  # pragma: no cover - needs the cache
    ck = json.loads((cache_dir() / "check-ok.json").read_text())
    if not ck["ok"]:
        raise SystemExit("R114 did not pass its checks")
    r = build().r
    d = r.d
    sy = pp.sd_y(d)
    bs = pp.outer_batches(d, "PS", N_DRAWS)
    t0 = time.time()
    for bi, dz in enumerate(bs):
        if bi % parts != part:
            continue
        f = cache_dir() / f"{NAME}-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(x, sy, sw) for x in t2.R2])
        z = batch_stats(r, dz, betas, np.random.default_rng([SEED, GI, bi, 1]),
                        np.random.default_rng([SEED, GI, bi, 2]), pp.N_IN)  # fmt: skip
        tmp = f.with_suffix(".tmp.npz")
        np.savez(tmp, betas=betas, sd_w=sw, **z)
        tmp.rename(f)
        print(f"{NAME} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_draws() -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    fs = sorted(cache_dir().glob(f"{NAME}-[0-9][0-9][0-9].npz"))
    if len(fs) != 40:
        raise RuntimeError(f"{NAME}: {len(fs)} of 40 batches")
    zs = [np.load(f) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def run_a() -> None:  # pragma: no cover - needs the cache
    """Check A0: the k = 0 t recomputed per draw (re-scaled dose, planted own-month dose) at r
    0 and r 1% equals the cached t; the period count for the IR map (per year 12)."""
    r = build().r
    d = r.d
    bs = pp.outer_batches(d, "PS", N_DRAWS)
    z = load_draws()
    i1 = list(t2.R2).index(0.01)
    t0s, t1s = [], []
    for bi, dz in enumerate(bs):
        j = slice(bi * pp.BATCH, bi * pp.BATCH + dz.shape[2])
        lin = pp.dk_lin(d.p, 0, r.x0(dz), pp.row0(d, dz))
        t0s.append(lin.t(0.0))
        t1s.append(lin.t(z["betas"][i1, j]))
    tt0, tt1 = np.concatenate(t0s), np.concatenate(t1s)
    gap0 = float(np.nanmax(np.abs(tt0 - z["t"][0])))
    gap1 = float(np.nanmax(np.abs(tt1 - z["t"][i1])))
    s = g5.sub(d.p, 0)
    np.savez(cache_dir() / f"A-{NAME}.npz", gap0=gap0, gap1=gap1, lags=d.p.lags, per_year=12,
             n_periods=s.np_, distinct=len(np.unique(s.p0)), rows=len(s.keep))  # fmt: skip
    print(f"{NAME}: A0 gaps {gap0:.1e} / {gap1:.1e}", flush=True)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        md = check()
        (RESULTS / "tally-r114-check.md").write_text(md)
        print(md)
    elif cmd == "checkx":
        import tallyr114_report as rr

        md = rr.check_x()
        f = RESULTS / "tally-r114-check.md"
        f.write_text(f.read_text() + md)
        print(md)
    elif cmd == "run":
        run(int(argv[1]) if len(argv) > 1 else 0, int(argv[2]) if len(argv) > 2 else 1)
    elif cmd == "a":
        run_a()
    elif cmd == "report":
        import tallyr114_report as rr

        md, js = rr.report()
        (RESULTS / "tally-r114.md").write_text(md)
        (RESULTS / "tally-r114.json").write_text(json.dumps(js, indent=1, default=float))
        print(md)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
