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
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py pooled [ids...]  # R1
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py report <day>

Cached inputs are untrusted downloads: run with `python -I`, under the P8 open-audit hook.
"""

from __future__ import annotations

import inspect
import json
import math
import pickle
import statistics
import sys
import time
import zlib
from collections.abc import Mapping, Sequence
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
    """Orthonormal basis of the column space of z (zero columns dropped; a Householder
    factorisation, with a rank-revealing fallback when its diagonal shows dependent columns)."""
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
    period_fe: bool = True  # False: market dummies only (W115: market-specific control slopes)
    rescale: bool = False  # True: each market's dose divided by its SD on the kept rows (W115)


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
    if getattr(p, "rescale", False):
        out = rescale_by_market(out, p.mk[s.keep])
    return out


def rescale_by_market(x: np.ndarray, mk: np.ndarray) -> np.ndarray:
    """Each market's rows of every column divided by their SD (ddof 1): `lendstd1.scale`."""
    out = np.array(x, float)
    for m in np.unique(mk):
        r = mk == m
        out[r] = out[r] / np.std(out[r], axis=0, ddof=1)
    return out


def planted_rows_dt(p: g5.Panel, dz: np.ndarray, k: int) -> np.ndarray:
    """`panelpower1.planted_rows` on the panel's dose period. With `rescale` the planted dose is
    the dose as the gate enters it at k = 0 (each market divided by its SD on the true rows),
    so the planted slope's scale matches `beta_for`'s SD of the k = 0 dose."""
    s = g5.sub(p, k)
    dp = _dose_period(p)
    out: np.ndarray = dz[dp[s.keep] - p.q0, p.mk[s.keep]]
    if getattr(p, "rescale", False):
        s0 = g5.sub(p, 0)
        v0 = dz[dp[s0.keep] - p.q0, p.mk[s0.keep]]
        mk0, mkk = p.mk[s0.keep], p.mk[s.keep]
        out = np.array(out, float)
        for m in np.unique(mkk):
            out[mkk == m] /= np.std(v0[mk0 == m], axis=0, ddof=1)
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
        fe = [dummies(mk, False)] + ([dummies(dd, True)] if p.period_fe else [])
        z = np.column_stack([p.ctrl[keep], *fe])
        q = basis(z)
        p0 = dd - dd.min()
        p.sub[k] = g5.Sub(keep=keep, q=q, p0=p0, np_=int(p0.max()) + 1)
    return p.sub[k]


# module-level: gatenull5.dk_t and panelpower1 use these for every panel; each is the original
# for a panel without a separate dose period
g5.sub = sub_two_way
g5.defined = defined_dt
g5.row_values = row_values_dt


def surrogate_rows_dt(
    rng: np.random.Generator, p: g5.Panel, dz: np.ndarray, m: int, rounds: int
) -> np.ndarray:  # pragma: no cover - rule (d) runs only
    """`paneldksize1.surrogate_rows` on the panel's dose period (same IAAFT draws)."""
    import gatenull6

    n, s = len(p.d), dz.shape[2]
    dp = _dose_period(p)
    out = np.empty((n, s, m))
    for j in range(p.mask.shape[1]):
        rows = np.flatnonzero(p.mk == j)
        if not len(rows):
            continue
        idx = np.flatnonzero(p.mask[:, j])
        pos = np.searchsorted(idx, dp[rows] - p.q0)
        sur, _ = gatenull6.iaaft_batch(rng, dz[idx, j, :], m, rounds)
        out[rows] = sur[pos]
    return out


def _patch_pp() -> None:
    import paneldksize1 as pdk
    import panelpower1 as pp

    pp.planted_rows = planted_rows_dt
    pdk.surrogate_rows = surrogate_rows_dt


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


# ------------------------------------------------------------------ W115 (lendstd1)


def capture_w115() -> None:  # pragma: no cover - needs the cache
    """lendstd1.real's gate lines (rows, scaled dose, fit, calendars) through the module's own
    functions; the bootstrap and shown cells are not run."""
    import gatepower2_capture as cap

    cap._block_network()
    import lendstd1 as ls

    dt = ls.load()
    rw = ls.gate_rows(dt)
    x = ls.scale(rw, rw.x)
    b, t = ls.fit(rw, x)
    ts = ls.calendars(rw, dt.dose)
    d = {"country": rw.country, "slot": rw.slot, "raw": rw.x, "x": x, "y": rw.y,
         "c12": rw.c12, "rv": rw.rv, "t": t, "ts": ts, "shifts": list(ls.SHIFTS),
         "lags": ls.LAGS, "dose": {int(c): {int(q): float(v) for q, v in dd.items()}
                                   for c, dd in dt.dose.items()}}  # fmt: skip
    with (cache_dir("capture") / "W115.pkl").open("wb") as f:
        pickle.dump(d, f)
    print(f"W115: t {t:+.4f}, {len(ts)} calendars", file=sys.__stdout__)


def build_w115(d: Mapping[str, Any], sign: int) -> gp2.Built:
    """W115's design: market intercepts and market-specific c12 / rv slopes, no period effects,
    the dose rescaled per market on each shift's rows, as lendstd1.fit / calendars."""
    mk = np.asarray(d["country"], int)
    per = np.asarray(d["slot"], np.int64)
    ms = sorted(set(mk.tolist()))
    ctrl = np.column_stack([(mk == m) * np.asarray(d[c], float) for m in ms for c in ("c12", "rv")])
    dose = d["dose"]
    q0 = min(min(v) for v in dose.values())
    q1 = max(max(v) for v in dose.values())
    grid = np.full((q1 - q0 + 1, len(ms)), np.nan)
    for m in ms:
        for q, v in dose[m].items():
            grid[q - q0, m] = v
    flip = -1 if sign > 0 else 1
    panel = TwoWayPanel(markets=[str(m) for m in ms], mk=mk, d=per,
                        y=flip * np.asarray(d["y"], float), ctrl=ctrl, lags=int(d["lags"]),
                        q0=int(q0), mask=~np.isnan(grid), period_fe=False,
                        rescale=True)  # fmt: skip
    x0 = g5.row_values(panel, grid[:, :, None], 0)
    if len(x0) != len(per) or not np.allclose(x0[:, 0], d["x"], rtol=1e-12, atol=1e-12):
        raise RuntimeError("dose grid does not give the gate's scaled dose")
    t_ad = float(g5.dk_t(panel, 0, x0)[1][0]) * flip
    if not abs(t_ad - d["t"]) <= gp2.FIT_TOL * max(1.0, abs(d["t"])):
        raise RuntimeError(f"adapter t {t_ad:+.6f} != gate t {d['t']:+.6f}")
    good, worst = [], 0.0
    for k, tk in zip(d["shifts"], d["ts"], strict=True):
        xk = g5.row_values(panel, grid[:, :, None], k)
        tk_ad = float(g5.dk_t(panel, k, xk)[1][0]) * flip
        if abs(tk_ad - tk) <= gp2.SHIFT_TOL:
            good.append(int(k))
            worst = max(worst, abs(tk_ad - tk))
    note = "" if len(good) >= gp2.MIN_SHIFTS else f"only {len(good)} shifts recovered"
    ne = 0.0
    for m in ms:
        rr = np.flatnonzero(mk == m)
        v = gp2.n_eff_series(np.asarray(d["raw"])[rr][np.argsort(per[rr])])
        ne += v if math.isfinite(v) else 0.0
    return gp2.Built("W115", panel, grid, False, tuple(good), flip, float(d["t"]), t_ad,
                     len(per), len(set(per.tolist())), len(ms), int(d["lags"]), ne, note,
                     worst)  # fmt: skip


STAT = {"W115": "DK, own design (market slopes, rescaled dose)"}
# The own-statistic adapters for W19, W31, W37 and weather-2 were removed on 2026-12-15 (CoS
# ruling: a power simulation on held old-host (P0) rows is a new computation, not a
# reproduction; those rows stay out of the power tables unless an open route exists).


def records() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = json.loads((RESULTS / "gate-power-4-records.json").read_text())
    return out


def load(gid: str) -> tuple[gp2.Built | None, str]:  # pragma: no cover - needs the cache
    rec = records()[gid]
    f = cache_dir("capture") / f"{gid}.pkl"
    if not f.exists():
        return None, "no capture file"
    d = pickle.loads(f.read_bytes())
    if gid == "W115":
        if abs(d["t"] - rec["t"]) > gp2.REC_TOL:
            return None, f"gate t {d['t']:+.4f} is not the record t {rec['t']:+.2f}"
        try:
            return build_w115(d, rec["sign"]), ""
        except (RuntimeError, np.linalg.LinAlgError, ValueError) as e:
            return None, f"adapter: {e}"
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
                     "note": st, "stat": STAT.get(gid, "DK, two-way (row adapter)"),
                     "demeaned": b.demeaned,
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


# ------------------------------------------------------------------ report

HELD = ("W48", "W51", "W73", "R73", "W82", "W83", "W90", "W96", "W97", "W102", "R99", "W63",
        "W66", "W78")  # gate-power-custody's held rows (out of every aggregate)  # fmt: skip
WITHDRAWN = ("R36", "W50", "W53", "W54", "W55")
IR_TARGETS = (0.15, 0.30, 0.50)
ANALYTIC_IR30 = {"W125": 0.83, "W126": 0.759, "W127": 0.536}  # the gates' cards, before any number
RULE_D3 = ("W123", "R123")  # rule (d) for gate-power-3's rows (its rule (b) rows stand)


def kept_rows(rows: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """Rows of an earlier result file that enter the aggregates (custody's kept set)."""
    return [g for g in rows if g.get("main") and g["gid"] not in HELD + WITHDRAWN]


def aggregate(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """gate-power-2's aggregates: n, median main-rule power per r, classes, expected passes."""
    k = len(gp2.R_GRID)
    return {
        "n": len(rows),
        "median": [statistics.median(g["main"][i] for g in rows) for i in range(k)],
        "expected": [sum(g["main"][i] for g in rows) for i in range(k)],
        "classes": {
            c: sum(1 for g in rows if g["class"] == c)
            for c in ("realistic", "moderate", "large only")
        },  # fmt: skip
        "size_above_6": sum(1 for g in rows if g["main"][0] > 0.06),
    }


def report() -> tuple[list[dict[str, Any]], dict[str, Any]]:  # pragma: no cover - needs cache
    import gatepower3 as gp3

    info = json.loads((cache_dir() / "check.json").read_text())
    out = []
    for gid, rec in records().items():
        g = info.get(gid)
        z = load_draws(gid, "b") if g and g["ok"] else None
        if z is None:
            continue
        k = int(g["K"])
        need = gp2.need_of(k)
        main_rule = "b" if k >= gp2.MIN_SHIFTS else "a"
        rr = gp2.gate_rates(z, k, need)
        pw = rr[main_rule]
        zd = load_draws(gid, "d")
        dd = gp2.rule_d_rates(zd, k, need) if zd is not None else None
        yrs = gp2.years_of(g)
        ir = gp2.ir_at(z, yrs)
        out.append({**g, "gid": gid, "need": need, "main_rule": main_rule, **rr, "d": dd,
                    "class": gp2.classify(pw[2], pw[4]), "r50": gp2.r_at(pw, 0.5),
                    "r80": gp2.r_at(pw, 0.8), "years": yrs, "ir": ir, "main": pw,
                    "ir_power": {str(v): gp3.ir_power(pw, ir, v) for v in IR_TARGETS},
                    "record_note": rec["note"]})  # fmt: skip
    g3 = {g["gid"]: g for g in json.loads((RESULTS / "gate-power-3.json").read_text())["gates"]}
    d3: dict[str, list[float] | None] = {}
    for gid in RULE_D3:
        zd = load_draws(gid, "d")
        if zd is None or gid not in g3:
            d3[gid] = None
            continue
        k = int(g3[gid]["K"])
        d3[gid] = gp2.rule_d_rates(zd, k, int(g3[gid]["need"]))
    return out, d3


SCALES = (
    "**Scales (CoS ruling, power-calib-1 #575: the guard scale is the pooled per-period "
    "portfolio IR).**",
    "",
    "- Power columns `size r 0` .. `4%`, `rule (d)`, `t >= 3.19` and the rule (d) table: **per "
    "row** (planted partial R^2 r of each row of the gate's own design). Not an IR. A fixed r is "
    "a far larger pooled effect on designs with many rows per year (W126's 17,445 "
    "market-months, the daily W123 / R123), so **these columns "
    "overstate power on the pooled scale**; they are comparable across gate-power-2 / -3 / -4, "
    "not with a guard.",
    "- `IR at 1%` and the post hoc IR table: **pooled** (tally-4's yardstick, the mean planted t "
    "shift over sqrt(years) = the per-year Sharpe of the whole pooled position; power-calib-1 "
    "reads it as the pooled scale). Interpolated linearly on the r grid; where the target IR "
    "lies below the r 0.5% point (IR at 1% above about 0.6: W126, W127) the reading is coarse "
    "and, the power curve being S-shaped, likely low.",
    "- The cards' analytic powers (last column of the IR table): **per market** (IR of one "
    "market's position, the formula P = Phi(IR sqrt(N_eff) / 1.08 - z)); not on the pooled "
    "scale and not comparable with the simulated columns at the same number (power-calib-1: "
    "on an R106-shaped panel the pooled IR is 2.37 x the per-market IR).",
)


def section_md(rows: Sequence[dict[str, Any]], d3: Mapping[str, Any],
               prev: Sequence[Mapping[str, Any]],
               not_run: Sequence[tuple[str, str, str]], day: str) -> str:  # fmt: skip
    """The appended section: table, rule (d) for W123 / R123, summary, aggregate line, IR."""
    n = len(rows)
    nb = sum(1 for g in rows if g["main_rule"] == "b")
    own = aggregate(rows) if rows else None
    allr = aggregate([*prev, *rows])
    cls = {c: [g["gid"] for g in rows if g["class"] == c]
           for c in ("realistic", "moderate", "large only")}  # fmt: skip
    fmt_r = ", ".join
    md = [
        "",
        f"## gate-power-4 ({day}): two-way designs W121, W125-W128; rule (d) for W123 / R123",
        "",
        "Lane `gate-power-4` (card `research/cards/gate-power-4.md`, pushed before any number;",
        "record `research/gate-power-4.md`). Appended; every part above is unchanged. Same",
        "method, columns and reading as gate-power-2; generated by `research/lib/gatepower4.py`.",
        "Two-way gates: the gate's own row-level fit is wrapped, its true rows become a panel",
        "whose projection holds market and period dummies (exact two-way), and each recovered",
        "shift uses the rows of the gate's own calendar at that shift. Every capture and draw",
        "ran under the P8 open-audit hook (no refusal).",
        "",
        f"### Table ({n} gates; {nb} with the full rule (b), {n - nb} rule (a) only)",
        "",
        gp2_size_flagged(rows),
        "",
        *SCALES,
        "",
        "Record notes: " + "; ".join(f"{g['gid']} {g['record_note']}" for g in rows) + ".",
        "",
        "### Rule (d) for W123 and R123 (gate-power-3's rule (b) rows stand)",
        "",
        "| Gate | rule (d) r 0 | 0.5% | 1% | 2% | 4% |",
        "|---|---:|---:|---:|---:|---:|",
        *[
            f"| {g} | "
            + (
                " | ".join(gp2.pct(v) for v in d3[g])
                if d3.get(g)
                else "not finished in this lane | | | |"
            )
            + " |"
            for g in RULE_D3
        ],  # fmt: skip
        "",
        RULE_D_NOT_RUN,
        "",
        "### Summary (this lane's rows)",
        "",
        f"- Realistic ({len(cls['realistic'])}): {fmt_r(cls['realistic']) or '-'}.",
        f"- Moderate ({len(cls['moderate'])}): {fmt_r(cls['moderate']) or '-'}.",
        f"- Large only ({len(cls['large only'])}): {fmt_r(cls['large only']) or '-'}.",
    ]
    if own:
        md += [
            f"- Median main-rule power at r 1%: {gp2.pct(own['median'][2])}%.",
            "- Expected passes (sum of the main-rule power), this lane's rows: "
            + ", ".join(
                f"r {100 * r:g}%: {e:.1f}" for r, e in zip(gp2.R_GRID, own["expected"], strict=True)
            )  # fmt: skip
            + ". Observed: none of these gates passed its own gate.",
        ]
    md += [
        f"- **With gate-power-4 rows** (all kept rows of gate-power-2, -3 and -4: {allr['n']} "
        f"gates; held and withdrawn rows out, as gate-power-custody; W96 back in on its open "
        f"copy, held-rows-rebuild-3 #589): median main-rule power at "
        f"r 1% {gp2.pct(allr['median'][2])}%; classes realistic / moderate / large only "
        f"{allr['classes']['realistic']} / {allr['classes']['moderate']} / "
        f"{allr['classes']['large only']}; expected passes "
        + " / ".join(f"{e:.1f}" for e in allr["expected"])
        + " at r 0 / 0.5 / 1 / 2 / 4%; size above 6% at r 0 on "
        f"{allr['size_above_6']} rows.",
        "",
        "### Post hoc: the kill-only main rule at a pooled annual IR (tally-4's mean-t "
        "yardstick; an upper bound, not the guard's reading: see the R1 subsection below)",
        "",
        "| Gate | power at pooled IR 0.15 | 0.30 | 0.50 | card's analytic power at per-market "
        "IR 0.30 |",
        "|---|---:|---:|---:|---:|",
        *[
            f"| {g['gid']} | "
            + " | ".join(
                gp2.pct(g["ir_power"][str(v)]) if math.isfinite(g["ir_power"][str(v)]) else "-"
                for v in IR_TARGETS
            )
            + f" | {gp2.pct(ANALYTIC_IR30[g['gid']]) if g['gid'] in ANALYTIC_IR30 else '-'} |"
            for g in rows
        ],
        "",
        "### Not run in gate-power-4, and why",
        "",
        "| Gate | lane | reason |",
        "|---|---|---|",
        *[f"| {g} | {lane} | {why} |" for g, lane, why in not_run],
        "",
    ]
    return "\n".join(md)


def gp2_size_flagged(rows: Sequence[dict[str, Any]]) -> str:
    import gatepower3 as gp3

    return gp3.size_flagged(gp2.table_md(rows), rows)


_P0 = (
    "its outcome rows are the held price bars (P0, reproduction only); CoS ruling: a power "
    "simulation on held P0 rows is a new computation, not a reproduction, so the row stays out "
    "unless an open route exists"
)
NOT_RUN: list[tuple[str, str, str]] = [
    ("weather-2", "weather-2", "its outcome is a cached price file of the old price host (held "
     "price bars, P0); CoS ruling as for W19 (an adapter and draws made before the ruling was "
     "applied were removed from the code on 2026-12-15 and are held in the cache, unused; no "
     "figure is reported)"),
    ("W19", "wide-9", _P0),
    ("W31", "wide-20", _P0),
    ("W37", "wide-23", _P0),
    ("seasonal-20y", "survey-7", _P0),
    ("W3, W16", "wide-6, wide-8", "card: held price bars (P0), wide-6 rules OLS"),
    ("ann-1", "ann-1", "a two-sample Welch test of event windows: no dose column to plant on"),
    ("critical-slowing, W12", "wide-6, wide-7", "the record gives no regression t"),
    ("W13, W14, W15, W17, weather-1", "wide-7, wide-8, wide-9, weather-1",
     "the record gives no predicted side (no side to plant an effect on; not guessed)"),
    ("held rows", "-", "W48, W51, W63, W66, W73, R73, W78, W82, W83, W90, W97, W102, R99: "
     "the held-rows lanes own them (#561, #589); W96 was cured by held-rows-rebuild-3 (#589) "
     "and is back in the aggregate line on its open copy"),
    ("R36, W50, W53-W55", "-", "withdrawn (P8-origin)"),
]  # fmt: skip
RULE_D_NOT_RUN = (
    "Rule (d) is not run for W126 (cost: 17,445 rows with month effects, an estimated 40-60 "
    "minutes on the one worker; its rule (b) power is 100% from r 0.5%, so rule (d) would add "
    "little) nor for W115 (own design, gate-power-3's rule for own-statistic rows)."
)


CURED_FROM = "held-rows-rebuild-3-power.json"  # #589: W96 cured on BEA's own table


def cured_rows() -> list[dict[str, Any]]:
    """Held rows cured on an open copy (held-rows-rebuild-3, #589): their open-copy rows, which
    enter the aggregates in place of the held P8-built rows (W96: equal in every figure)."""
    import heldrebuild3 as h3

    js = json.loads((RESULTS / CURED_FROM).read_text())["rows"]
    return [{**js[g]["open"], "gid": g, "src": h3.SOURCE[g]} for g in h3.CURED]


def kept_prev() -> list[Mapping[str, Any]]:
    """Custody's kept rows of gate-power-2 and -3 plus the cured rows (85 on 2026-12-15)."""
    return [
        *kept_rows(json.loads((RESULTS / "gate-power.json").read_text())["gates"]),
        *kept_rows(json.loads((RESULTS / "gate-power-3.json").read_text())["gates"]),
        *cured_rows(),
    ]


SECTION_HEAD = "\n## gate-power-4 ("


def replace_section(text: str, new: str) -> str:
    """This lane's section of gate-power.md replaced (it is the file's last section, not yet on
    main); every part above it unchanged."""
    i = text.find(SECTION_HEAD)
    if i < 0:
        return text + new
    if "\n## " in text[i + len(SECTION_HEAD) :]:
        raise RuntimeError("another section follows gate-power-4's: append instead")
    return text[:i] + new


def write_results(day: str) -> str:  # pragma: no cover - needs the cache
    rows, d3 = report()
    pooled = pooled_report(rows)
    prev = kept_prev()
    text = section_md(rows, d3, prev, NOT_RUN, day) + pooled_md(pooled)
    f = RESULTS / "gate-power.md"
    f.write_text(replace_section(f.read_text(), text))
    js = {"gates": rows, "rule_d_w123_r123": d3, "not_run": NOT_RUN,
          "aggregate_this_lane": aggregate(rows) if rows else None,
          "aggregate_with_gate_power_4": aggregate([*prev, *rows]),
          "aggregate_cured_in": [g["gid"] for g in cured_rows()],
          "r_grid": list(gp2.R_GRID), "r1_pooled": pooled}  # fmt: skip
    (RESULTS / "gate-power-4.json").write_text(json.dumps(js, indent=1, default=str) + "\n")
    return text


# ------------------------------------------------------------------ R1 pooled scale (2026-12-15)
# Card amendment 2026-12-15: powerscale1's method on this lane's six rows (20,000 shared-phase
# draws, true-position t, mean-t and direct-Sharpe pooled per-year IR, the lower counts), the
# critical values (a) 3.209, (b) the real-null c_own, (c) R1's max(c_own, c_syn) with c_syn =
# powercalib1.design_power's null critical value on the design's own dose grid.

POOLED_DRAWS = 20_000  # powerscale1.N_NULL
SYN_NULL = 100_000  # R1 (b): at least 100,000 null draws for a guard
SYN_IR_DRAWS = 50  # design_power's IR-0 draws, made before its null draws (same rng order)
WORKERS = 3


def syn_crit(
    dose: np.ndarray, ppy: int, lags: int, effects: str, null_draws: int,
    seed: int | None = None, draws: int = SYN_IR_DRAWS, batch: int = 50,
) -> tuple[float, int]:  # fmt: skip
    """`powercalib1.design_power(dose, ppy, lags, effects, irs=(0.0,), draws=draws,
    null_draws=null_draws)["null_crit"]`, computed with an exact dummy projection instead of
    alternating projections (same rng order, same noise, same DK t without a small-sample
    factor); fast enough for 100,000 draws on 17,000-row two-way grids. (crit, draws)."""
    import powercalib1 as pc

    x = np.asarray(dose, dtype=float)
    mask = np.isfinite(x)
    tt, mm = x.shape
    rng = np.random.default_rng([pc.SEED if seed is None else seed, tt, mm])
    cell = pc.Cell("helper", 0.40, 0.0, None, 0.0, 0.5)
    pc.synth_noise(rng, tt, mm, 100, cell, ppy)  # design_power's noise SD (no effect on t)
    for start in range(0, draws, batch):  # design_power's IR draws (rng order only)
        pc.synth_noise(rng, tt, mm, min(batch, draws - start), cell, ppy)
    ti, mi = np.nonzero(mask)
    fe = [dummies(mi, False)] + ([dummies(ti, True)] if effects == "two-way" else [])
    if effects not in ("two-way", "market"):
        raise ValueError(f"effects: {effects!r}")
    q = basis(np.column_stack(fe))
    z = x[ti, mi] - q @ (q.T @ x[ti, mi])
    sxx = float(z @ z)
    out = []
    for start in range(0, null_draws, batch):
        s = min(batch, null_draws - start)
        e = pc.synth_noise(rng, tt, mm, s, cell, ppy)[ti, mi, :]
        e = e - q @ (q.T @ e)
        b = (z @ e) / sxx
        g = np.zeros((tt, s))
        np.add.at(g, ti, z[:, None] * (e - z[:, None] * b[None, :]))
        v = (g * g).sum(axis=0)
        for lag in range(1, lags + 1):
            v = v + 2 * (1 - lag / (lags + 1)) * (g[lag:] * g[:-lag]).sum(axis=0)
        out.append(np.where(v > 0, b * sxx / np.sqrt(np.where(v > 0, v, 1.0)), np.nan))
    tn = np.concatenate(out)
    return float(np.quantile(tn, 1 - 0.10 / pc.MECHANISMS)), int(tn.size)


def dose_grid(p: g5.Panel, x0: np.ndarray) -> np.ndarray:
    """(DK periods, markets) grid of the true rows' entering dose at k = 0; NaN elsewhere."""
    s0 = g5.sub(p, 0)
    out = np.full((s0.np_, len(p.markets)), np.nan)
    out[s0.p0, p.mk[s0.keep]] = x0
    return out


def r1_figures(tp: np.ndarray, sharpe: np.ndarray | None, years: float, c_syn: float,
               targets: Sequence[float] = (0.15, 0.30)) -> dict[str, Any]:  # fmt: skip
    """powerscale1.row_figures plus rule (c) at R1's critical value max(c_own, c_syn), the
    direct-Sharpe readings and, per rule, the lower of the two powers."""
    import powerscale1 as ps

    f = ps.row_figures(tp, years)
    c_r1 = max(f["c_own"], c_syn) if math.isfinite(c_syn) else f["c_own"]
    rc = ps.pass_rates(tp, c_r1)
    f.update({"c_syn": c_syn, "c_r1": c_r1, "rates_c": rc,
              "c": {str(v): ps.at_ir(rc, f["ir"], v) for v in targets}})  # fmt: skip
    if sharpe is not None:
        f["dir_ir"] = ps.direct_ir(sharpe)
    for rule in ("a", "b", "c"):
        rates = f["rates_" + rule]
        if "dir_ir" in f:
            f[rule + "_dir"] = {str(v): ps.at_ir(rates, f["dir_ir"], v) for v in targets}
        f[rule + "_low"] = {
            str(v): ps.lower(f[rule][str(v)], f.get(rule + "_dir", {}).get(str(v), math.nan))
            for v in targets
        }  # fmt: skip
    return f


def _pp(v: float) -> str:
    return gp2.pct(v) if math.isfinite(v) else "-"


def pooled_md(out: Mapping[str, Any]) -> str:  # pragma: no cover - formatting
    """The R1 subsection of this lane's section (card amendment 2026-12-15)."""
    import powercalib1 as pc

    rows, agg = out["rows"], out["aggregates"]
    md = [
        "### R1 reading (card amendment 2026-12-15): pooled per-year IR, simulated, lower of "
        "mean-t and direct Sharpe",
        "",
        "CoS ruling R1 (`docs/DECISIONS.md`, with its dated note): power at a pooled per-year IR "
        "(the annual Sharpe of the gate's whole pooled position), by simulation of the design, "
        "read on both the mean-t yardstick (mean t shift / sqrt(years)) and the direct Sharpe of "
        "the implied portfolio (equal weight per period); per row the **lower** power counts. "
        "Method `powerscale1`'s, unchanged: 20,000 shared-phase draws of each design (the first "
        "1,000 are this lane's draws; reproduction column), the real outcome as noise, the "
        "true-position t only (no rank, no #284 condition). Critical values: (a) the bar "
        f"{pc.Z:.3f}; (b) c_own, the design's real-null (1 - 0.10/150) quantile of the 20,000 "
        "null draws (about 13 draws beyond it: noisy); (c) **R1's value, the larger of c_own "
        "and c_syn**, c_syn = `powercalib1.design_power`'s null critical value on the design's "
        "own dose grid (true rows at k = 0; two-way effects, market effects only for W115; the "
        "gate's lags; synthetic noise, never an outcome; controls not carried), by an exact "
        "dummy projection that equals design_power draw for draw (offline test). Power in %; "
        "'-' = the target IR is not reached on the r grid (up to r 16%).",
        "",
        "| Gate | rows | years | c_own | c_syn (null draws) | R1 value | mean-t IR at r 1% | "
        "direct IR at r 1% | (a) bar, lower: 0.15 / 0.30 | (b) c_own, lower: 0.15 / 0.30 | "
        "**(c) R1, lower: 0.15 / 0.30** | repro (3.19 at r 1% / 4%: new vs recorded) |",
        "|" + "---|" * 12,
    ]
    for gid, r in rows.items():
        syn = r["syn"]
        md.append(
            f"| {gid} | {r['rows']:,} | {r['years']:.1f} | {r['c_own']:.2f} | "
            f"{r['c_syn']:.2f} ({syn['draws']:,}) | {r['c_r1']:.2f} | {r['ir'][3]:.2f} | "
            f"{r['dir_ir'][3]:.2f} | {_pp(r['a_low']['0.15'])} / {_pp(r['a_low']['0.3'])} | "
            f"{_pp(r['b_low']['0.15'])} / {_pp(r['b_low']['0.3'])} | "
            f"**{_pp(r['c_low']['0.15'])} / {_pp(r['c_low']['0.3'])}** | "
            f"{_pp(r['repro'][0])} / {_pp(r['repro'][1])} vs {_pp(r['recorded'][0])} / "
            f"{_pp(r['recorded'][1])}{'' if r['repro_ok'] else ' FAILED'} |"
        )
    md += [
        "",
        "Mean-t and direct readings before taking the lower (power in %, IR 0.30): "
        + "; ".join(
            f"{g} (a) {_pp(r['a']['0.3'])} / {_pp(r['a_dir']['0.3'])}, "
            f"(c) {_pp(r['c']['0.3'])} / {_pp(r['c_dir']['0.3'])}"
            for g, r in rows.items()
        )
        + ".",
        "",
        "Aggregates on the lower reading (rows reaching the IR / rows >= 50% / median / "
        "expected passes):",
        "",
        "| set | rows | IR | (a) bar | (b) c_own | (c) R1 value |",
        "|---|---:|---:|---|---|---|",
    ]
    for part, label in (("this_lane", "gate-power-4"),
                        ("with_psr1", "with power-scale-recompute-1's rows")):  # fmt: skip
        a = agg[part]
        for v in (0.15, 0.30):
            x = a[str(v)]
            cells = [
                f"{x[c]['reaching']} / {x[c]['ge50']} / {_pp(x[c]['median'])} / "
                f"{x[c]['expected']:.1f}"
                if c in x
                else "- (no c_syn)"
                for c in ("a_low", "b_low", "c_low")
            ]
            md.append(f"| {label} | {a['n']} | {v:.2f} | " + " | ".join(cells) + " |")
    md += [
        "",
        "power-scale-recompute-1's rows are read as recorded (`results/power-scale-recompute-1"
        ".json`, rows whose reproduction passed); they have no c_syn, so the R1-value column is "
        "this lane's rows only. W96 (cured, #589) has no pooled draws and is not in these sets. "
        f"Reproduction failed: {', '.join(out['failed_repro']) or 'none'}.",
        "",
    ]
    return "\n".join(md)


def _info(gid: str) -> dict[str, Any]:  # pragma: no cover - needs the cache
    out: dict[str, Any] = json.loads((cache_dir() / "check.json").read_text())[gid]
    return out


def pooled_row(gid: str) -> str:  # pragma: no cover - needs the cache
    """20,000 shared-phase draws: true-position t and the implied portfolio's annual Sharpe."""
    import panelpower1 as pp
    import powerscale1 as ps

    _patch_pp()
    f = cache_dir("pooled") / f"{gid}.npz"
    if f.exists():
        return f"{gid}: pooled cached"
    b, why = load(gid)
    if b is None:
        return f"{gid}: not built ({why})"
    d = gp2.design_of(b)
    sy = pp.sd_y(d)
    s0 = g5.sub(d.p, 0)
    y = d.p.y[s0.keep]
    years = gp2.years_of(_info(gid))
    ppy = len(np.unique(s0.p0)) / years
    multi = b.markets > 1
    t0 = time.time()
    ts, shs = [], []
    done = 0
    for dz in ps.batches(d, POOLED_DRAWS):
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in ps.R_GRID])
        ts.append(pp.dk_lin(d.p, 0, w0, w0).t(betas))
        xt = w0 - s0.q @ (s0.q.T @ w0)  # predicted side is b < 0: the portfolio is -x~
        shs.append(ps.direct_sharpe(xt, -y, w0, s0.p0, s0.np_, -betas, multi, ppy))
        done += dz.shape[2]
        if done >= POOLED_DRAWS:
            break
    np.savez(f, t=np.concatenate(ts, axis=1), sharpe=np.concatenate(shs, axis=1),
             n=POOLED_DRAWS, years=years, ppy=ppy)  # fmt: skip
    return f"{gid}: pooled {done} draws {time.time() - t0:.0f}s"


def syn_row(gid: str, null_draws: int = SYN_NULL) -> str:  # pragma: no cover - needs the cache
    """c_syn on the design's own dose grid (dose only: synthetic noise, no outcome)."""
    f = cache_dir("pooled") / f"{gid}-syn.json"
    if f.exists():
        return f"{gid}: syn cached"
    b, why = load(gid)
    if b is None:
        return f"{gid}: not built ({why})"
    p = b.panel
    x0 = g5.row_values(p, b.grid[:, :, None], 0)[:, 0]
    grid = dose_grid(p, x0)
    years = gp2.years_of(_info(gid))
    ppy = max(1, round(g5.sub(p, 0).np_ / years))
    effects = "two-way" if getattr(p, "period_fe", True) else "market"
    t0 = time.time()
    c, n = syn_crit(grid, ppy, int(b.lags), effects, null_draws)
    f.write_text(json.dumps({"c_syn": c, "draws": n, "effects": effects, "ppy": ppy,
                             "lags": int(b.lags), "cells": int(np.isfinite(grid).sum()),
                             "secs": time.time() - t0}, indent=1))  # fmt: skip
    return f"{gid}: c_syn {c:.3f} ({n} draws, {effects}) {time.time() - t0:.0f}s"


def _pjob(a: tuple[str, str]) -> str:  # pragma: no cover - needs the cache
    try:
        return pooled_row(a[0]) if a[1] == "pooled" else syn_row(a[0])
    except Exception as e:  # noqa: BLE001 - one row's failure is reported, the rest run
        return f"{a[0]} {a[1]}: ERROR {type(e).__name__}: {e}"


def pooled_draws(ids: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    import multiprocessing as mp

    gids = list(ids) or list(records())
    todo = [(g, k) for g in gids for k in ("pooled", "syn")]
    with mp.get_context("fork").Pool(WORKERS, maxtasksperchild=1) as pool:
        for msg in pool.imap_unordered(_pjob, todo):
            print(msg, flush=True)


def pooled_report(gates: Sequence[Mapping[str, Any]]) -> dict[str, Any]:  # pragma: no cover
    import powerscale1 as ps

    rec = {g["gid"]: g for g in gates}
    rows: dict[str, Any] = {}
    for gid in records():
        f = cache_dir("pooled") / f"{gid}.npz"
        fs = cache_dir("pooled") / f"{gid}-syn.json"
        if gid not in rec or not f.exists():
            continue
        z = np.load(p8_guard(f))
        syn = json.loads(fs.read_text()) if fs.exists() else {"c_syn": math.nan, "draws": 0}
        tp = -z["t"]
        fig = r1_figures(tp, z["sharpe"], float(z["years"]), float(syn["c_syn"]))
        first = tp[:, :1000]
        rep = [float((np.nan_to_num(first[i], nan=-np.inf) >= ps.OLD_BAR).mean()) for i in (3, 5)]
        recd = [rec[gid]["bar_family"][2], rec[gid]["bar_family"][4]]
        fig.update({"years": float(z["years"]), "n_draws": int(z["n"]), "syn": syn,
                    "repro": rep, "recorded": recd,
                    "repro_ok": all(round(a * 1000) == round(b * 1000)  # exact count
                                    for a, b in zip(rep, recd, strict=True)),
                    "M": rec[gid]["M"], "rows": rec[gid]["n"]})  # fmt: skip
        rows[gid] = fig
    ok = [v for v in rows.values() if v["repro_ok"]]
    psr = json.loads((RESULTS / "power-scale-recompute-1.json").read_text())["rows"]
    agg: dict[str, Any] = {"this_lane": {"n": len(ok)}, "with_psr1": {}}
    for v in ps.IR_TARGETS:
        k = str(v)
        agg["this_lane"][k] = {f"{r}_low": ps.aggregate([x[f"{r}_low"][k] for x in ok])
                               for r in ("a", "b", "c")}  # fmt: skip
        both = [x for x in psr.values() if x.get("repro_ok") and "a_low" in x]
        agg["with_psr1"]["n"] = len(both) + len(ok)
        agg["with_psr1"][k] = {
            f"{r}_low": ps.aggregate([x[f"{r}_low"][k] for x in [*both, *ok]]) for r in ("a", "b")
        }  # fmt: skip
    return {"rows": rows, "aggregates": agg,
            "failed_repro": sorted(g for g, v in rows.items() if not v["repro_ok"])}  # fmt: skip


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "capture":
        if argv[1] == "W115":
            capture_w115()
        else:
            capture(argv[1])
    elif argv[0] == "check":
        print(check())
    elif argv[0] == "run":
        run(argv[1], argv[2])
    elif argv[0] == "run3":
        run3(argv[1], argv[2])
    elif argv[0] == "pooled":
        pooled_draws(argv[1:])
    elif argv[0] == "report":
        print(write_results(argv[1]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
