"""Lane tally-calendar-adapters: R117 and W115 on tally-r114's per-calendar adapter (one
yardstick for the z-within-country gates). Card research/cards/tally-calendar-adapters.md
(pushed before any number). Post hoc, descriptive; nothing re-scored, no verdict or count change.

R117 (ecindustryrep1) is R114's build with the gate's module swapped: each calendar on its own
rows (`rows_of(shift = s)`) and basis (controls z within country on those rows), every fitted
dose column z-scored within country on the fit's rows. W115 (lendstd1) keeps tally-7's base
panel (its calendars are subsets of the k = 0 rows with the same controls); only the dose column
is re-scaled per fit (the gate divides by the country SD on each calendar's rows; the country
mean is absorbed by the country intercepts). Seeds are each gate's earlier ones (R117 tally-8's,
W115 tally-7's), so the draws are paired with the stored ones: the change is the adapter alone.

    uv run python -I research/lib/tallycaladapt.py check            # checks 1-5 -> results
    uv run python -I research/lib/tallycaladapt.py run R117 0 3     # 1,000 PS draws (part 0 of 3)
    uv run python -I research/lib/tallycaladapt.py a R117           # per-draw V, check A0
    uv run python -I research/lib/tallycaladapt.py report           # -> results/*.md / .json

Cached files are untrusted downloads: run with `python -I`. Pure pieces tested offline in
tests/test_tallycaladapt.py.
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import paneldksize1 as pdk  # noqa: E402
import panelpower1 as pp  # noqa: E402
import tally2 as t2  # noqa: E402
import tally3 as t3  # noqa: E402
import tally7 as t7  # noqa: E402
import tally8 as t8  # noqa: E402
import tallyr114 as tr  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
LANE = "tally-calendar-adapters"
GATES = ("R117", "W115")
SEED = {"R117": t8.SEED, "W115": t7.SEED}  # 3628 / 3627: each gate's earlier seed (paired)
GI = {"R117": t8.GI["R117"], "W115": t7.GI["W115"]}  # 25 / 20
PER_YEAR = {"R117": 12, "W115": 4}
RECORD = {"R117": (t8.RECORD["R117"][0], 2873, 15), "W115": (t7.RECORD["W115"][0], 243, 2)}
PRED = {"R117": t8.PRED["R117"], "W115": t7.PRED["W115"]}  # both -1 (b < 0 predicted)
FLIP = {"R117": t8.FLIP["R117"], "W115": t7.FLIP["W115"]}  # both 1
TOL = 1e-10
N_DRAWS = 1000


# ------------------------------------------------------------------ pure pieces


def rank_pred_side(ts: Sequence[float], t_real: float, pred: int) -> int:
    """tally-8's rank of the real t among the calendars on the predicted side (strictly more
    extreme calendars count; R117's record convention)."""
    return int(1 + sum(1 for x in ts if math.isfinite(x) and x * pred > t_real * pred))


def rank_low(ts: Sequence[float], t_real: float) -> int:
    """lendstd1.rank_low: most negative = 1, ties count against the real t (W115's record)."""
    return int(1 + sum(1 for x in ts if x <= t_real))


def rel_change(new: float, old: float) -> float:
    """Relative change new / old - 1 (0 when both are equal, NaN when old is 0 or not finite)."""
    if new == old:
        return 0.0
    if not (math.isfinite(new) and math.isfinite(old)) or old == 0:
        return math.nan
    return new / old - 1.0


def moves(new: float, old: float, digits: int) -> bool:
    """The card's "a headline moves": more than 10%, or a change in the quoted rounding."""
    c = rel_change(new, old)
    if math.isfinite(c) and abs(c) > 0.10:
        return True
    return round(new, digits) != round(old, digits)


# ------------------------------------------------------------------ adapters (need the cache)


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / LANE
    c.mkdir(parents=True, exist_ok=True)
    return c


@dataclass
class Built:
    name: str
    r: tr.Rescaled
    own_t: list[float]  # the gate's own t per calendar (its own code, fitter orientation)
    own_n: list[int]
    fit_t: float
    fit_n: int
    x_design0: np.ndarray  # the gate's own k = 0 dose column
    gate_snull: Callable[[np.ndarray], np.ndarray]  # (n0, J) surrogate rows -> gate's own t
    extra_rows: int


def build_r117() -> Built:  # pragma: no cover - needs the cache
    """tally-8's base design for R117 plus the union panel of every calendar's own rows
    (tallyr114.build with ecindustryrep1)."""
    import ecindustryrep1 as mod
    import sentimenteu1 as s1
    from gatepower import dk_fit

    name = "R117"
    inp = mod.Inputs()
    rows0 = mod.rows_of(inp, shift=0)
    zd = t8.zdose(inp.dose, rows0)
    res: list[tuple[float, float, int]] = []
    cap = t3.capture(lambda: res.append(s1.fit(rows0, mod.CTRL, 12)))
    cells = [(str(r[0]), int(r[1])) for r in rows0]
    p, grid = t3.panel_from_capture(cap, cells, zd, FLIP[name])
    d = t8._design(name, p, grid, mod.SHIFTS)
    x0, y0, per0 = s1.design(rows0, mod.CTRL)
    cal_rows = {s: mod.rows_of(inp, shift=s) for s in mod.SHIFTS}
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
                 y=FLIP[name] * np.array(ys), ctrl=np.zeros((len(keys), 0)), lags=12,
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
    r = tr.Rescaled(d, u, tuple(mod.SHIFTS), True, p.mk[g5.sub(p, 0).keep])
    cs = [str(rw[0]) for rw in rows0]

    def gate_snull(xr: np.ndarray) -> np.ndarray:
        """ecindustryrep1.s_null's refit: the dose column z within country (zscore_within)."""
        out = []
        for j in range(xr.shape[1]):
            xx = x0.copy()
            xx[:, 0] = s1.zscore_within(xr[:, j], cs)
            out.append(dk_fit(xx, y0, per0, 12, 0)[1])
        return np.array(out)

    return Built(name, r, own_t, own_n, float(res[0][1]), int(res[0][2]), x0[:, 0], gate_snull,
                 extra)  # fmt: skip


def build_w115() -> Built:  # pragma: no cover - needs the cache
    """tally-7's W115 design; its calendars on the base panel (subsets of the k = 0 rows, the
    same controls), every fitted dose column re-scaled within country on the fit's rows."""
    import lendstd1 as ls

    g = t7.load_w115()
    d = g.design
    p = d.p
    dt = ls.load()
    rw = ls.gate_rows(dt)
    x0 = ls.scale(rw, rw.x)
    own_t = [float(x) for x in ls.calendars(rw, dt.dose)]
    own_n = [int(np.isfinite(ls.shifted_dose(rw, dt.dose, k)).sum()) for k in ls.SHIFTS]
    r = tr.Rescaled(d, p, tuple(ls.SHIFTS), True, p.mk[g5.sub(p, 0).keep])

    def gate_snull(xr: np.ndarray) -> np.ndarray:
        """lendstd1's own scaling of a dose column on the k = 0 rows (scale), then its fit."""
        return np.array([ls.fit(rw, ls.scale(rw, xr[:, j]))[1] for j in range(xr.shape[1])])

    return Built("W115", r, own_t, own_n, float(g.fit_t), int(g.fit_n), x0, gate_snull, 0)


BUILD = {"R117": build_r117, "W115": build_w115}


def real_t(b: Built) -> tuple[float, list[float], list[int]]:  # pragma: no cover
    r = b.r
    g = r.d.grid[:, :, None]
    t0 = float(g5.dk_t(r.d.p, 0, r.x0(g))[1][0])
    ts, ns = [], []
    for s in r.shifts:
        ts.append(float(g5.dk_t(r.u, s, r.xs(g, s))[1][0]))
        ns.append(len(g5.sub(r.u, s).keep))
    return t0, ts, ns


def check_gate(name: str) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Checks 1-5 of the card for one gate."""
    b = BUILD[name]()
    r = b.r
    p = r.d.p
    flip = FLIP[name]
    rec_t, rec_n, rec_rank = RECORD[name]
    pred = PRED[name]
    g = r.d.grid[:, :, None]
    x_gate = b.x_design0
    if name == "W115":  # the gate divides by the country SD; the hook also removes the country
        # mean, which the country intercepts absorb (card): compare within-country deviations
        x_gate = tr.zscore_cols(x_gate[:, None], r.grp0)[:, 0]
    c1 = float(np.max(np.abs(r.x0(g)[:, 0] - x_gate)))
    t0, ts, ns = real_t(b)
    gap0 = abs(flip * t0 - b.fit_t)
    n0 = len(g5.sub(p, 0).keep)
    gaps = [abs(flip * a - o) for a, o in zip(ts, b.own_t, strict=True)
            if math.isfinite(a) or math.isfinite(o)]  # fmt: skip
    gap_cal = float(np.nanmax(gaps))
    rows_ok = ns == b.own_n
    ad = [flip * x for x in ts]
    if name == "W115":
        r_ad, r_own = rank_low(ad, flip * t0), rank_low(b.own_t, b.fit_t)
    else:
        r_ad, r_own = rank_pred_side(ad, flip * t0, pred), rank_pred_side(b.own_t, b.fit_t, pred)
    side_exp = -(pred * rec_t)
    side_ok = abs(t0 - side_exp) <= t3.REC_TOL + 1e-9
    rec_ok = abs(flip * t0 - rec_t) <= t3.REC_TOL + 1e-9
    rng = np.random.default_rng([SEED[name], GI[name], 77])
    sur = pdk.shared_phase(rng, r.d.grid, p.mask, 5, demeaned=False)
    xr = pp.row0(r.d, sur)
    c5 = float(np.max(np.abs(b.gate_snull(xr) - flip * g5.dk_t(p, 0, r.x0(sur))[1])))
    ok = (c1 < TOL and gap0 < TOL and n0 == b.fit_n == rec_n and rec_ok and gap_cal < TOL
          and rows_ok and r_ad == r_own == rec_rank and side_ok and c5 < TOL)  # fmt: skip
    return {"name": name, "dose_col_gap": c1, "k0_gap": gap0, "adapter_t": flip * t0,
            "fit_t": b.fit_t, "rows0": n0, "rec_rows": rec_n, "rec_t": rec_t, "cal_gap": gap_cal,
            "cal_rows_ok": bool(rows_ok), "rank_adapter": r_ad, "rank_own": r_own,
            "rank_record": rec_rank, "side": t0, "side_exp": side_exp, "side_ok": bool(side_ok),
            "snull_gap": c5, "extra_rows": b.extra_rows, "rows_cal": ns, "own_t": b.own_t,
            "adapter_cal_t": ad, "ok": bool(ok)}  # fmt: skip


def check() -> str:  # pragma: no cover - needs the cache
    info = {n: check_gate(n) for n in GATES}
    (cache_dir() / "check-ok.json").write_text(json.dumps(info, default=float))
    return check_md(info)


def check_md(info: dict[str, Any]) -> str:
    L = ["# tally-calendar-adapters: checks (before any rate)", "",
         "Card `research/cards/tally-calendar-adapters.md`. Each gate on tally-r114's per-calendar "
         "adapter: every calendar on the gate's own rows and basis, every fitted dose column "
         "re-scaled within country on the fit's rows.", "",
         "| Check | R117 | W115 | needed |", "|---|---|---|---|"]  # fmt: skip

    def yn(x: bool) -> str:
        return "yes" if x else "NO"

    def row(lab: str, f: Callable[[dict[str, Any]], str], need: str) -> None:
        L.append(f"| {lab} | " + " | ".join(f(info[n]) for n in GATES) + f" | {need} |")

    row("1 dose column vs the gate's design", lambda c: f"{c['dose_col_gap']:.1e} "
        f"({yn(c['dose_col_gap'] < TOL)})", "< 1e-10")  # fmt: skip
    row("2 t at k = 0: adapter / own fit (gap); rows", lambda c: f"{c['adapter_t']:+.6f} / "
        f"{c['fit_t']:+.6f} ({c['k0_gap']:.1e}); {c['rows0']:,} ({yn(c['k0_gap'] < TOL)})",
        "< 1e-10; rows 2,873 / 243")  # fmt: skip
    row("2 record t (rounding)", lambda c: f"{c['rec_t']:+.2f}", "to rounding")
    row("3 the 40 calendars: largest gap to the gate's own calendar t; rows equal",
        lambda c: f"{c['cal_gap']:.1e}; {yn(c['cal_rows_ok'])}", "< 1e-10, equal")  # fmt: skip
    row("4 real-t calendar rank of 41: adapter / own / record", lambda c: f"{c['rank_adapter']} / "
        f"{c['rank_own']} / {c['rank_record']}", "equal")  # fmt: skip
    row("4 side check: adapter t (fitter side) / expected", lambda c: f"{c['side']:+.3f} / "
        f"{c['side_exp']:+.2f} ({yn(c['side_ok'])})", "equal to rounding")  # fmt: skip
    row("5 hook vs the gate's own null re-scaling (5 paths)", lambda c: f"{c['snull_gap']:.1e} "
        f"({yn(c['snull_gap'] < TOL)})", "< 1e-10")  # fmt: skip
    row("row-calendar instances outside the k = 0 rows (over the 40)",
        lambda c: f"{c['extra_rows']:,}", "planted term 0 there")  # fmt: skip
    L += [
        "",
        "Found at the check (not foreseen in the card's check 1 wording): W115's gate "
        "divides its dose by the country SD without removing the country mean, "
        "the hook z-scores; check 1 compares the within-country deviations (the country "
        "intercepts absorb the mean, as the card says; checks 2, 3 and 5 compare t directly).",
        "",
    ]
    for n in GATES:
        ok_txt = "passes every check and goes on the per-calendar adapter"
        bad_txt = "FAILS a check: stays on its stored draws"
        L.append(f"**{n} {ok_txt if info[n]['ok'] else bad_txt}.**")
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ draws (need the cache)


def run(name: str, part: int = 0, parts: int = 1) -> None:  # pragma: no cover - needs the cache
    ck = json.loads((cache_dir() / "check-ok.json").read_text())
    if not ck[name]["ok"]:
        raise SystemExit(f"{name} did not pass its checks")
    r = BUILD[name]().r
    d = r.d
    sd, gi = SEED[name], GI[name]
    if list(d.s_seed) != [sd, gi, 1]:
        raise SystemExit(f"{name}: design seed {d.s_seed} is not the earlier lane's")
    sy = pp.sd_y(d)
    bs = pp.outer_batches(d, "PS", N_DRAWS)
    t0 = time.time()
    for bi, dz in enumerate(bs):
        if bi % parts != part:
            continue
        f = cache_dir() / f"{name}-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(x, sy, sw) for x in t2.R2])
        z = tr.batch_stats(r, dz, betas, np.random.default_rng([sd, gi, bi, 1]),
                           np.random.default_rng([sd, gi, bi, 2]), pp.N_IN)  # fmt: skip
        tmp = f.with_suffix(".tmp.npz")
        np.savez(tmp, betas=betas, sd_w=sw, **z)
        tmp.rename(f)
        print(f"{name} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_draws(name: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    fs = sorted(cache_dir().glob(f"{name}-[0-9][0-9][0-9].npz"))
    if len(fs) != 40:
        raise RuntimeError(f"{name}: {len(fs)} of 40 batches")
    zs = [np.load(f) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def run_a(name: str) -> None:  # pragma: no cover - needs the cache
    """Check A0 (k = 0 t recomputed per draw at r 0 and r 1% equals the cached t) and the
    period count for the IR map."""
    r = BUILD[name]().r
    d = r.d
    bs = pp.outer_batches(d, "PS", N_DRAWS)
    z = load_draws(name)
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
    np.savez(cache_dir() / f"A-{name}.npz", gap0=gap0, gap1=gap1, lags=d.p.lags,
             per_year=PER_YEAR[name], n_periods=s.np_, distinct=len(np.unique(s.p0)),
             rows=len(s.keep))  # fmt: skip
    print(f"{name}: A0 gaps {gap0:.1e} / {gap1:.1e}", flush=True)


def passes(name: str) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """The adapted gate's draws in the form tally-7 / tally-8's new_passes give."""
    z = load_draws(name)
    a = np.load(cache_dir() / f"A-{name}.npz")
    return {"z": z, "passes": t2.rule_d(z, 2), "years": float(a["distinct"]) / PER_YEAR[name],
            "rows": int(a["rows"]), "A0": (float(a["gap0"]), float(a["gap1"]))}  # fmt: skip


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        md = check()
        (RESULTS / f"{LANE}-check.md").write_text(md)
        print(md)
    elif cmd == "run":
        run(argv[1], int(argv[2]) if len(argv) > 2 else 0, int(argv[3]) if len(argv) > 3 else 1)
    elif cmd == "a":
        run_a(argv[1])
    elif cmd == "report":
        import tallycaladapt_report as rr

        md, js = rr.report()
        (RESULTS / f"{LANE}.md").write_text(md)
        (RESULTS / f"{LANE}.json").write_text(json.dumps(js, indent=1, default=float))
        print(md)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
