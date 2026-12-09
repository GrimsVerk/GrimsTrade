"""Lane gate-power-4: power rows for the open follow-ups of gate-power-3 (research/cards/
gate-power-4.md; card pushed before this script's first run). Post hoc, descriptive. Nothing
re-scored, no verdict or count change.

Two-way within-transformed gates (W121, W125-W128) remove country and period effects before the
DK fit, so the captured `dk_fit` call holds no market ids. Here the gate module's own row-level fit
(`fit(rows, ctrl, fe, ...)`, rows = (market, period, outcome, dose, controls)) is wrapped instead;
the true rows become a `gatenull5.Panel` whose projection holds the market AND the period dummies
(`TwoWayPanel`, an exact rank-checked two-way projection per shift), the shift family comes from
the gate's own calendar fits (`gatepower2.infer_shift`), and the draws are gate-power-2's
(`panelpower1`, shared-phase surrogates, planted partial R^2 r, seed [4417, crc32(gate)]),
computed shift by shift over all 1,000 draws (the same numbers as gate-power-2's batch order).

    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py capture <gid>
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py check
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py run <gid> b|d
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py run3 <gid> d   # W123 / R123
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py report

Cached inputs are untrusted downloads: run with `python -I`, under the P8 open-audit hook.
"""

from __future__ import annotations

import inspect
import json
import math
import pickle
import sys
import time
import zlib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gatenull5 as g5  # noqa: E402
import gatepower2 as gp2  # noqa: E402
from snaps import p8_guard  # noqa: E402

RESULTS = HERE.parent / "results"
DRAW_TAG = "v1"
RANK_TOL = 1e-10
CHUNK = 250  # draws per linear-algebra chunk inside one shift

# gate -> (module whose `fit` is wrapped, entry argv, module CTRL attr owner)
TWO_WAY: dict[str, tuple[str, list[str]]] = {
    "W121": ("partisanxc1", []),
    "W125": ("investratexc1", ["run"]),
    "W126": ("policyratexc1", []),
    "W127": ("turnoverxc2", ["run"]),
    "W128": ("topsharexc2", []),
}


# ------------------------------------------------------------------ pure pieces


def basis(z: np.ndarray, tol: float = RANK_TOL) -> np.ndarray:
    """Orthonormal basis of the column space of z (zero columns dropped; QR, and an SVD when
    the QR shows a rank deficiency)."""
    z = z[:, np.abs(z).sum(axis=0) > 0]
    if z.shape[1] == 0:
        return np.zeros((z.shape[0], 0))
    q, r = np.linalg.qr(z)
    d = np.abs(np.diag(r))
    if d.min() > tol * max(1.0, d.max()):
        return q
    u, s, _ = np.linalg.svd(z, full_matrices=False)
    out: np.ndarray = u[:, s > tol * s.max() * max(z.shape)]
    return out


def dummies(codes: np.ndarray, drop_first: bool) -> np.ndarray:
    """0/1 columns of the distinct values of `codes` (first, in sorted order, dropped if asked)."""
    u, inv = np.unique(codes, return_inverse=True)
    m = np.zeros((len(codes), len(u)))
    m[np.arange(len(codes)), inv] = 1.0
    return m[:, 1:] if drop_first else m


@dataclass
class TwoWayPanel(g5.Panel):
    """A `gatenull5.Panel` whose projection also holds period dummies (two-way effects)."""

    keep_subs: bool = True  # False: keep only k = 0 and the last shift built (big designs)
    dt: np.ndarray | None = None  # dose period per row when it is not the DK period (W127)
    keeps: dict[int, np.ndarray] | None = None  # rows of the gate's own calendar at each shift


_ORIG_SUB = g5.sub
_ORIG_DEFINED = g5.defined
_ORIG_ROW_VALUES = g5.row_values


def _dose_period(p: g5.Panel) -> np.ndarray:
    dt = getattr(p, "dt", None)
    return p.d if dt is None else dt


def defined_dt(p: g5.Panel, k: int) -> np.ndarray:
    """`gatenull5.defined` on the panel's dose period; at a shift whose rows the gate's own
    calendar fixed (`keeps`), exactly those rows."""
    keeps = getattr(p, "keeps", None)
    if keeps is not None and k in keeps:
        o = np.zeros(len(p.d), dtype=bool)
        o[keeps[k]] = True
        return o
    q = _dose_period(p) - k - p.q0
    ok = (q >= 0) & (q < p.mask.shape[0])
    out = np.zeros(len(p.d), dtype=bool)
    out[ok] = p.mask[q[ok], p.mk[ok]]
    return out


def row_values_dt(p: g5.Panel, dz: np.ndarray, k: int) -> np.ndarray:
    """`gatenull5.row_values` on the panel's dose period."""
    s = g5.sub(p, k)
    out: np.ndarray = dz[_dose_period(p)[s.keep] - k - p.q0, p.mk[s.keep]]
    return out


def planted_rows_dt(p: g5.Panel, dz: np.ndarray, k: int) -> np.ndarray:
    """`panelpower1.planted_rows` on the panel's dose period."""
    s = g5.sub(p, k)
    out: np.ndarray = dz[_dose_period(p)[s.keep] - p.q0, p.mk[s.keep]]
    return out


def sub_two_way(p: g5.Panel, k: int) -> g5.Sub:
    """`gatenull5.sub`, with period dummies in the projection for a TwoWayPanel."""
    if not isinstance(p, TwoWayPanel):
        return _ORIG_SUB(p, k)
    if k not in p.sub:
        if not p.keep_subs:
            for kk in [kk for kk in p.sub if kk != 0]:
                del p.sub[kk]
        keep = np.flatnonzero(defined_dt(p, k))
        mk = p.mk[keep]
        dd = p.d[keep]
        z = np.column_stack([p.ctrl[keep], dummies(mk, False), dummies(dd, True)])
        q = basis(z)
        p0 = dd - dd.min()
        p.sub[k] = g5.Sub(keep=keep, q=q, p0=p0, np_=int(p0.max()) + 1)
    return p.sub[k]


# module-level: gatenull5.dk_t and panelpower1 use these for every panel; each is the original
# for a panel without a separate dose period
g5.sub = sub_two_way
g5.defined = defined_dt
g5.row_values = row_values_dt


def _patch_pp() -> None:
    import panelpower1 as pp

    pp.planted_rows = planted_rows_dt


def rows_arrays(rows: Sequence[tuple[Any, ...]], ctrl: Sequence[str]) -> dict[str, np.ndarray]:
    """Row tuples (market, period, y, dose, controls dict) -> arrays."""
    return {
        "m": np.array([str(r[0]) for r in rows]),
        "p": np.array([int(r[1]) for r in rows], dtype=np.int64),
        "y": np.array([float(r[2]) for r in rows]),
        "d": np.array([float(r[3]) for r in rows]),
        "c": np.array([[float(r[4][k]) for k in ctrl] for r in rows]).reshape(len(rows), len(ctrl)),
        "dt": np.array([int(r[4].get("t", r[1])) for r in rows], dtype=np.int64),
    }


@dataclass
class RowCall:
    """One captured call of a gate's row-level fit."""

    m: np.ndarray
    p: np.ndarray
    y: np.ndarray
    d: np.ndarray
    c: np.ndarray
    args: tuple[Any, ...]  # (ctrl, fe, lags, trend) as bound
    t: float
    idx: int
    dt: np.ndarray | None = None  # dose period per row (the row's own "t" control, else period)


def build_two_way(gid: str, true: RowCall, calls: Sequence[RowCall], sign: int,
                  keep_subs: bool = True) -> gp2.Built:  # fmt: skip
    """gatepower2.build for a two-way gate captured at the row level."""
    markets = sorted(set(true.m.tolist()))
    mi = {c: i for i, c in enumerate(markets)}
    mk = np.array([mi[c] for c in true.m.tolist()])
    per = true.p
    dper = per if true.dt is None else true.dt
    sep = not np.array_equal(dper, per)
    cells = list(zip(mk.tolist(), per.tolist(), strict=True))
    if len(set(cells)) != len(cells):
        raise RuntimeError("more than one row per (market, period)")
    dcells = list(zip(mk.tolist(), dper.tolist(), strict=True))
    if len(set(dcells)) != len(dcells):
        raise RuntimeError("more than one row per (market, dose period)")
    known: dict[tuple[int, int], float] = {c: float(v) for c, v in zip(dcells, true.d, strict=True)}
    row_y = {c: float(v) for c, v in zip(cells, true.y, strict=True)}
    row_i = {c: i for i, c in enumerate(cells)}
    keeps: dict[int, np.ndarray] = {}
    shifts: list[int] = []
    pl_t: list[tuple[int, float]] = []
    for c in calls:
        if c is true or c.args != true.args or c.idx <= true.idx:
            continue
        if any(x not in mi for x in set(c.m.tolist())):
            continue
        cl2 = list(zip([mi[x] for x in c.m.tolist()], c.p.tolist(), strict=True))
        if not all(cc in row_y and row_y[cc] == float(v) for cc, v in zip(cl2, c.y, strict=True)):
            continue  # another outcome or sample: not a calendar of this fit
        if len(cl2) < 10:
            continue
        idx = np.array(sorted(row_i[cc] for cc in cl2))
        cdt = c.p if c.dt is None else c.dt
        cl2 = list(zip([mi[x] for x in c.m.tolist()], cdt.tolist(), strict=True))
        k = gp2.infer_shift(known, cl2, c.d)
        if k is None or k == 0 or k in shifts:
            continue
        if any(
            (w := known.get((cc[0], cc[1] - k))) is not None and w != float(v)
            for cc, v in zip(cl2, c.d, strict=True)
        ):
            continue
        for cc, v in zip(cl2, c.d, strict=True):
            known.setdefault((cc[0], cc[1] - k), float(v))
        shifts.append(k)
        keeps[k] = idx
        pl_t.append((k, c.t))
    nm = len(markets)
    q0 = min(p for _, p in known)
    q1 = max(p for _, p in known)
    grid = np.full((q1 - q0 + 1, nm), np.nan)
    for (m, p), v in known.items():
        grid[p - q0, m] = v
    mask = ~np.isnan(grid)
    flip = -1 if sign > 0 else 1
    panel = TwoWayPanel(markets=markets, mk=mk, d=per, y=flip * true.y, ctrl=true.c.copy(),
                        lags=int(true.args[2]), q0=int(q0), mask=mask,
                        keep_subs=keep_subs, dt=dper.copy() if sep else None,
                        keeps=keeps)  # fmt: skip
    x0 = g5.row_values(panel, grid[:, :, None], 0)
    if len(x0) != len(true.y) or not np.array_equal(x0[:, 0], true.d):
        raise RuntimeError("dose grid does not give the captured dose column")
    t_ad = float(g5.dk_t(panel, 0, x0)[1][0]) * flip
    if not abs(t_ad - true.t) <= gp2.FIT_TOL * max(1.0, abs(true.t)):
        raise RuntimeError(f"adapter t {t_ad:+.6f} != captured {true.t:+.6f}")
    worst = 0.0
    good: list[int] = []
    for k, tk in pl_t:
        xk = g5.row_values(panel, grid[:, :, None], k)
        tk_ad = float(g5.dk_t(panel, k, xk)[1][0]) * flip
        if abs(tk_ad - tk) <= gp2.SHIFT_TOL:
            good.append(k)
            worst = max(worst, abs(tk_ad - tk))
    found = len(shifts)
    demeaned = False
    if nm > 1:
        sums = np.nansum(grid, axis=1)
        cnt = mask.sum(axis=1)
        demeaned = bool(np.all(np.abs(sums[cnt > 1]) < 1e-9 * max(1.0, np.nanmax(np.abs(grid)))))
    note = "" if len(good) >= gp2.MIN_SHIFTS else f"only {len(good)} shifts recovered"
    if found > len(good):
        note = (note + f"; {found - len(good)} calendar fits dropped (t off by > "
                f"{gp2.SHIFT_TOL})").strip("; ")  # fmt: skip
    ne = 0.0
    for m in range(nm):
        rr = np.flatnonzero(mk == m)
        if len(rr) > 2:
            v = gp2.n_eff_series(true.d[rr][np.argsort(dper[rr])])
            ne += v if math.isfinite(v) else 0.0  # a constant dose adds nothing within market
    return gp2.Built(gid, panel, grid, demeaned, tuple(good), flip, true.t, t_ad, len(true.y),
                     len(set(per.tolist())), nm, int(true.args[2]), ne, note, worst)  # fmt: skip


def stats_b_all(d: Any, dz: np.ndarray, betas: np.ndarray, chunk: int = CHUNK) -> dict[str, Any]:
    """gatepower2.stats_b over all draws at once, shifts outer (one projection per shift)."""
    import panelpower1 as pp

    _patch_pp()
    p = d.p
    nr, s = betas.shape[0], dz.shape[2]

    def t_at(k: int) -> tuple[np.ndarray, np.ndarray]:
        tt = np.empty((nr, s))
        bb = np.empty((nr, s))
        for a in range(0, s, chunk):
            sl = slice(a, min(s, a + chunk))
            dzc = dz[:, :, sl]
            xk = g5.row_values(p, dzc, k)
            wk = pp.planted_rows(p, dzc, k)
            lk = pp.dk_lin(p, k, xk, wk)
            tt[:, sl] = lk.t(betas[:, sl])
            bb[:, sl] = lk.coef(betas[:, sl])
        return bb, tt

    b0, t0 = t_at(0)
    sh = np.empty((nr, s, len(d.shifts)))
    for i, k in enumerate(d.shifts):
        sh[:, :, i] = t_at(k)[1]
    return {"b": b0, "t": t0, "rS": pp.rank_pred(t0, sh)}


# ------------------------------------------------------------------ capture


def cache_dir(sub: str = "") -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / "gate-power-4" / sub if sub else cache_root() / "gate-power-4"
    c.mkdir(parents=True, exist_ok=True)
    return c


class Enough(Exception):
    """Raised when the gate enters its joint null (`fit_many`): the calendars are done."""


def capture(gid: str) -> None:  # pragma: no cover - needs the cache
    import gatepower2_capture as cap

    module, argv = TWO_WAY[gid]
    out = cache_dir("capture")
    sink = out.parent / "sink" / module
    sink.mkdir(parents=True, exist_ok=True)
    cap._block_network()
    cap._redirect_writes(sink)
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    m = __import__(module)
    orig = m.fit
    sig = inspect.signature(orig)
    calls: list[dict[str, Any]] = []

    def fit(*a: Any, **k: Any) -> Any:
        res = orig(*a, **k)
        ba = sig.bind(*a, **k)
        ba.apply_defaults()
        ar = dict(ba.arguments)
        rows = ar.pop("rows")
        ctrl = tuple(ar.get("ctrl", m.CTRL))
        args = (
            ctrl,
            ar.get("fe", "both"),
            int(ar.get("lags", m.LAGS)),
            bool(ar.get("trend", False)),
        )
        if len(rows) >= 10:
            calls.append({"rows": rows_arrays(rows, ctrl), "args": args, "t": float(res.t)})
        return res

    def stop(*_a: Any, **_k: Any) -> Any:
        raise Enough

    m.fit = fit
    m.fit_many = stop
    t0 = time.time()
    err = ""
    sys.argv = [module, *argv]
    try:
        if module == "partisanxc1":
            m.main([])
        elif module in ("investratexc1", "turnoverxc2"):
            m.main([module, *argv])
        else:
            m.main()
    except Enough:
        err = ""
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a gate's failure is data here
        err = f"{type(e).__name__}: {str(e)[:300]}"
    with (out / f"{gid}.pkl").open("wb") as f:
        pickle.dump({"gid": gid, "module": module, "calls": calls, "err": err,
                     "secs": time.time() - t0}, f)  # fmt: skip
    print(f"{gid}: {len(calls)} fit calls, {time.time() - t0:.0f}s, {err or 'ok'}",
          file=sys.__stdout__)  # fmt: skip


def records() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = json.loads((RESULTS / "gate-power-4-records.json").read_text())
    return out


def load(gid: str) -> tuple[gp2.Built | None, str]:  # pragma: no cover - needs the cache
    rec = records()[gid]
    f = cache_dir("capture") / f"{gid}.pkl"
    if not f.exists():
        return None, "no capture file"
    d = pickle.loads(f.read_bytes())
    if d["err"]:
        return None, f"capture stopped: {d['err']}"
    calls = [RowCall(**{k: v for k, v in c["rows"].items()}, args=tuple(c["args"]), t=c["t"],
                     idx=i) for i, c in enumerate(d["calls"])]  # fmt: skip
    mod = __import__(TWO_WAY[gid][0])
    want = (tuple(mod.CTRL), "both", int(mod.LAGS), False)
    cands = [c for c in calls if c.args == want and abs(c.t - rec["t"]) <= gp2.REC_TOL]
    if not cands:
        near = sorted({round(c.t, 2) for c in calls[:20]}, key=lambda v: abs(v - rec["t"]))[:3]
        return None, f"record t {rec['t']:+.2f} not among the captured fits (nearest {near})"
    big = len(cands[0].y) > 4000
    try:
        b = build_two_way(gid, cands[0], calls, rec["sign"], keep_subs=not big)
    except (RuntimeError, np.linalg.LinAlgError, ValueError) as e:
        return None, f"adapter: {e}"
    return b, ""


def check() -> str:  # pragma: no cover - needs the cache
    rows = ["| Gate | lane | record t | side | captured t | adapter t | N | T | M | lags | K | "
            "demeaned | N_eff | calendar t gap | status |", "|" + "---|" * 15]  # fmt: skip
    info: dict[str, Any] = {}
    for gid, rec in records().items():
        if gid not in TWO_WAY:
            continue
        b, why = load(gid)
        if b is None:
            rows.append(f"| {gid} | {rec['lane']} | {rec['t']} | {rec['sign']} | | | | | | | | "
                        f"| | | not re-run: {why} |")  # fmt: skip
            info[gid] = {"ok": False, "why": why, "lane": rec["lane"]}
            continue
        st = b.shift_note or "ok"
        rows.append(f"| {gid} | {rec['lane']} | {rec['t']:+.2f} | {rec['sign']:+d} | "
                    f"{b.t_capture:+.6f} | {b.t_adapter:+.6f} | {b.n} | {b.periods} | "
                    f"{b.markets} | {b.lags} | {len(b.shifts)} | "
                    f"{'yes' if b.demeaned else 'no'} | {b.n_eff:.0f} | "
                    f"{b.placebo_check:.1e} | {st} |")  # fmt: skip
        info[gid] = {"ok": True, "lane": rec["lane"], "t": b.t_capture, "sign": rec["sign"],
                     "n": b.n, "T": b.periods, "M": b.markets, "lags": b.lags,
                     "K": len(b.shifts), "shifts": list(b.shifts), "n_eff": b.n_eff,
                     "note": st, "stat": "DK, two-way (row adapter)", "demeaned": b.demeaned,
                     "placebo_gap": b.placebo_check, "pmin": int(b.panel.d.min()),
                     "pmax": int(b.panel.d.max())}  # fmt: skip
    old = cache_dir() / "check.json"
    prev = json.loads(old.read_text()) if old.exists() else {}
    prev.update(info)
    old.write_text(json.dumps(prev, indent=1))
    return "\n".join(rows)


# ------------------------------------------------------------------ draws


def run(gid: str, rule: str, n: int = gp2.N_DRAWS) -> None:  # pragma: no cover - needs the cache
    import panelpower1 as pp

    _patch_pp()
    b, why = load(gid)
    if b is None:
        raise SystemExit(f"{gid}: {why}")
    d = gp2.design_of(b)
    gi = zlib.crc32(gid.encode())
    sy = pp.sd_y(d)
    out = cache_dir(f"draws-{rule}-{DRAW_TAG}")
    t0 = time.time()
    dzs = pp.outer_batches(d, "PS", n)
    if rule == "b":
        dz = np.concatenate(dzs, axis=2)
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in gp2.R_GRID])
        z = stats_b_all(d, dz, betas)
        a = 0
        for bi, dzb in enumerate(dzs):
            s = dzb.shape[2]
            sl = slice(a, a + s)
            np.savez(out / f"{gid}-{bi:03d}.npz", betas=betas[:, sl], sd_w=sw[sl],
                     **{k: v[:, sl] for k, v in z.items()})  # fmt: skip
            a += s
    else:
        for bi, dz in enumerate(dzs):
            f = out / f"{gid}-{bi:03d}.npz"
            if f.exists():
                continue
            w0 = pp.row0(d, dz)
            sw = pp.resid_sd(d.p, w0)
            betas = np.vstack([pp.beta_for(r, sy, sw) for r in gp2.R_GRID])
            z2 = pp.batch_stats(d, dz, betas, np.random.default_rng([gp2.SEED, gi, bi, 1]),
                                np.random.default_rng([gp2.SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
            np.savez(f, betas=betas, sd_w=sw, **z2)
            print(f"{gid} d batch {bi} {time.time() - t0:.0f}s", flush=True)
    print(f"{gid} rule {rule}: {n} draws {time.time() - t0:.0f}s", flush=True)


def run3(gid: str, rule: str) -> None:  # pragma: no cover - needs the cache
    """gatepower3.run unchanged (its captures), draws written to this lane's cache."""
    import gatepower3 as gp3

    orig = gp3.cache_dir

    def cd(sub: str = "") -> Path:
        return cache_dir(sub) if sub.startswith("draws-") else orig(sub)

    gp3.cache_dir = cd  # type: ignore[assignment]
    gp3.run(gid, rule)


def load_draws(gid: str, rule: str) -> dict[str, np.ndarray] | None:  # pragma: no cover
    fs = sorted(cache_dir(f"draws-{rule}-{DRAW_TAG}").glob(f"{gid}-[0-9][0-9][0-9].npz"))
    if len(fs) * gp2.BATCH < gp2.N_DRAWS:
        return None
    zs = [np.load(p8_guard(f)) for f in fs]
    return {
        k: np.concatenate([z[k] for z in zs], axis=1) for k in zs[0].files if k not in ("sd_w",)
    }


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "capture":
        capture(argv[1])
    elif argv[0] == "check":
        print(check())
    elif argv[0] == "run":
        run(argv[1], argv[2])
    elif argv[0] == "run3":
        run3(argv[1], argv[2])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
