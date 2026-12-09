"""Lane gate-power-3: the gate-power table for the gates gate-power-2 could not re-run, and the
gates merged since (research/cards/gate-power-3.md; card pushed before this script's first run).
Post hoc, descriptive. Nothing re-scored, no verdict or count change.

Reuses `gatepower2` unchanged (record match, `build`, draws, rules, report pieces) with two
extensions, both checked by reproducing the captured t within 1e-6:

- **own statistic**: the capture also wraps a gate's own fit function (`OWN_FITS`: an HC1 OLS, an
  own Newey-West), and the adapter computes every t (k = 0, shifts, draws) with that function on
  the design with the dose column replaced and y + beta w, instead of the DK formula;
- **two-way designs**: a design with a full set of period dummies (which hold the constant) and
  first-dropped market dummies is split into markets plus period-dummy controls (one period
  dummy dropped so the projection has full rank).

    uv run python -I research/lib/gatepower3.py capture <module> [argv ...]  # -> cache pickle
    uv run python -I research/lib/gatepower3.py check                        # reproduction table
    uv run python -I research/lib/gatepower3.py run <gate> b|d               # draws -> cache
    uv run python -I research/lib/gatepower3.py report                       # append + json

Cached inputs are untrusted downloads: run with `python -I`.
"""

from __future__ import annotations

import json
import math
import pickle
import runpy
import sys
import time
import zlib
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gatepower2 as gp2  # noqa: E402

RESULTS = HERE.parent / "results"
SPLIT_ONE_WAY = gp2.split_columns  # gate-power-2's market split, unchanged
DRAW_TAG = "v1"

# own fit functions wrapped by the capture: (module, function) -> shim kind
OWN_FITS: dict[tuple[str, str], str] = {
    ("polsurp1", "ols_hc1"): "hc1",
    ("spreadunseen1", "nw"): "nw0",
}
# modules that own a wrapped fit: imported and their entry called (same branch as `__main__`)
OWNER_ENTRY: dict[str, Callable[[Any, list[str]], None]] = {
    "polsurp1": lambda m, argv: m._main(argv),
    "spreadunseen1": lambda m, argv: m.main(argv[1] if len(argv) > 1 else "dry"),
}


# ------------------------------------------------------------------ pure pieces


def hc1_t(x: np.ndarray, y: np.ndarray, j: int) -> tuple[float, float]:
    """(b, HC1 t) of column j in OLS y ~ x (x holds the constant): polsurp1.ols_hc1's formula."""
    n, k = x.shape
    xtx = np.linalg.inv(x.T @ x)
    beta = xtx @ x.T @ y
    e = y - x @ beta
    meat = (x * e[:, None] ** 2).T @ x
    v = xtx @ meat @ xtx * n / (n - k)
    return float(beta[j]), float(beta[j] / math.sqrt(v[j, j]))


def split_two_way(
    x: np.ndarray, j: int, per: np.ndarray | None = None
) -> tuple[np.ndarray, list[int]] | None:
    """gatepower2.split_columns, extended to two-way designs: if that finds no market structure
    and the period dummies (0/1 columns each inside one period) sum to one on every row (they
    hold the constant), the other 0/1 columns that are at most one per row are first-dropped
    market dummies (rows with none are market 0); controls = the period dummies but the first,
    plus the non-binary columns other than the dose."""
    base = SPLIT_ONE_WAY(x, j, per)
    if base is not None or per is None:
        return base
    n, k = x.shape
    others = [c for c in range(k) if c != j]
    binc = [c for c in others if gp2.is_binary(x[:, c]) and x[:, c].any()]
    perd = [c for c in binc if len(np.unique(per[x[:, c] == 1.0])) == 1 and not x[:, c].all()]
    if not perd or not np.all(x[:, perd].sum(axis=1) == 1.0):
        return None
    rest = [c for c in binc if c not in perd]
    if rest and not np.all(x[:, rest].sum(axis=1) <= 1.0):
        return None
    mk = (
        np.where(x[:, rest].any(axis=1), np.argmax(x[:, rest], axis=1) + 1, 0)
        if rest
        else np.zeros(n, dtype=int)
    )
    ctrl = [c for c in others if c not in binc] + perd[1:]
    return mk.astype(int), ctrl


def refit_fn(kind: str) -> Callable[[np.ndarray, np.ndarray, np.ndarray, int, int], tuple]:
    """(b, t) of column j from (x, y, period, lags, j) with the gate's own statistic."""
    if kind == "hc1":
        return lambda x, y, p, lags, j: hc1_t(x, y, j)
    if kind == "nw0":
        import spreadunseen1 as su

        def f(x: np.ndarray, y: np.ndarray, p: np.ndarray, lags: int, j: int) -> tuple:
            if j != 0:
                raise ValueError("spreadunseen1.nw reports column 0")
            return su.nw(y, x, p, lags)

        return f
    raise ValueError(kind)


# ------------------------------------------------------------------ capture


def cache_dir(sub: str = "") -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / "gate-power-3" / sub if sub else cache_root() / "gate-power-3"
    c.mkdir(parents=True, exist_ok=True)
    return c


def capture(module: str, argv: list[str]) -> None:  # pragma: no cover - needs the cache
    """gatepower2_capture.run, with the own fits of OWN_FITS wrapped as well (same order list)."""
    import gatepower2_capture as cap

    out = cache_dir("capture")
    sink = out.parent / "sink" / module
    sink.mkdir(parents=True, exist_ok=True)
    cap._block_network()
    cap._redirect_writes(sink)
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    import gatepower as gpw
    import wide11_events as e11

    calls: list[dict[str, Any]] = []
    o_dk, o_ols = gpw.dk_fit, e11.ols_dk

    def note(c: dict[str, Any]) -> None:
        calls.append(c)
        if len(calls) >= cap.MAX_CALLS:
            raise cap.Enough

    def dk(x: np.ndarray, y: np.ndarray, period: np.ndarray, lags: int, j: int) -> Any:
        res = o_dk(x, y, period, lags, j)
        note({"f": "dk", "x": np.array(x, float), "y": np.array(y, float),
              "p": np.asarray(period), "lags": int(lags), "j": int(j),
              "b": float(res[0]), "t": float(res[1])})  # fmt: skip
        return res

    def ols(cols: Any, y: np.ndarray, week: np.ndarray, lags: int) -> Any:
        res = o_ols(cols, y, week, lags)
        note({"f": "ols", "x": np.column_stack([np.asarray(c, float) for c in cols]),
              "y": np.array(y, float), "p": np.asarray(week), "lags": int(lags),
              "j": -1, "bs": np.asarray(res[0]), "ts": np.asarray(res[1])})  # fmt: skip
        return res

    gpw.dk_fit = dk  # type: ignore[assignment]
    e11.ols_dk = ols  # type: ignore[assignment]
    for (mod, fn), kind in OWN_FITS.items():
        m = __import__(mod)
        orig = getattr(m, fn)
        setattr(m, fn, _own_wrapper(orig, kind, f"{mod}.{fn}", note))
    t0 = time.time()
    err = ""
    sys.argv = [module, *argv]
    try:
        if module in OWNER_ENTRY:  # run as `__main__` it would redefine the wrapped fit
            OWNER_ENTRY[module](__import__(module), [module, *argv])
        else:
            runpy.run_module(module, run_name="__main__", alter_sys=True)
    except cap.Enough:
        err = "stopped at MAX_CALLS"
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a gate's failure is data here
        err = f"{type(e).__name__}: {str(e)[:300]}"
    tag = "_".join([module, *argv]).replace("/", "-")
    with (out / f"{tag}.pkl").open("wb") as f:
        pickle.dump({"module": module, "argv": argv, "calls": calls, "err": err,
                     "secs": time.time() - t0}, f)  # fmt: skip
    print(f"{tag}: {len(calls)} calls, {time.time() - t0:.0f}s, {err or 'ok'}", file=sys.__stdout__)


def _own_wrapper(
    orig: Callable[..., Any], kind: str, name: str, note: Callable[[dict[str, Any]], None]
) -> Callable[..., Any]:  # pragma: no cover - needs a gate run
    def hc1(y: Any, x: Any, z: Any = None) -> Any:
        res = orig(y, x, z)
        yy = np.asarray(y, float)
        cols = [np.ones(len(yy)), np.asarray(x, float)]
        if z is not None:
            cols += [np.asarray(c, float) for c in np.atleast_2d(np.asarray(z).T)]
        note({"f": "own", "own": kind, "name": name, "x": np.column_stack(cols), "y": yy,
              "p": np.arange(len(yy)), "lags": 0, "j": 1, "b": float(res[0]),
              "t": float(res[1])})  # fmt: skip
        return res

    def nw0(y: Any, x: Any, period: Any, lags: int = -1) -> Any:
        res = orig(y, x, period, lags) if lags >= 0 else orig(y, x, period)
        if lags < 0:
            import spreadunseen1 as su

            lags = su.LAGS
        note({"f": "own", "own": kind, "name": name, "x": np.array(x, float),
              "y": np.array(y, float), "p": np.asarray(period), "lags": int(lags), "j": 0,
              "b": float(res[0]), "t": float(res[1])})  # fmt: skip
        return res

    return {"hc1": hc1, "nw0": nw0}[kind]


# ------------------------------------------------------------------ records and load


def records() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = json.loads(
        (RESULTS / "gate-power-3-records.json").read_text()
    )
    return out


def calls_of(tag: str) -> tuple[list[gp2.Call], str, dict[int, str]]:  # pragma: no cover
    """Calls of one capture (this lane's cache first, then gate-power-2's), own-fit kinds by
    call position."""
    f = cache_dir("capture") / f"{tag}.pkl"
    if not f.exists():
        f = gp2.cache_dir("capture") / f"{tag}.pkl"
    if not f.exists():
        return [], "no capture file", {}
    d = pickle.loads(f.read_bytes())
    out: list[gp2.Call] = []
    kinds: dict[int, str] = {}
    for i, c in enumerate(d["calls"]):
        x, y, p = c["x"], c["y"], np.asarray(c["p"])
        ok = ~(np.isnan(x).any(axis=1) | np.isnan(y))
        x, y, p = x[ok], y[ok], p[ok]
        if c["f"] in ("dk", "own"):
            out.append(gp2.Call(x, y, p, c["lags"], c["j"], c["t"], tag, i))
            if c["f"] == "own":
                kinds[i] = c["own"]
        else:
            for jj, tj in enumerate(c["ts"]):
                if math.isfinite(tj) and not np.all(x[:, jj] == x[0, jj]):
                    out.append(gp2.Call(x, y, p, c["lags"], jj, float(tj), tag, i))
    return out, d["err"], kinds


@contextmanager
def own_stat(kind: str | None, x_true: np.ndarray, j: int) -> Iterator[None]:
    """Inside, gatenull5.dk_t computes the gate's own statistic on the true design's rows (dose
    column replaced, y as given): `build`'s reproduction and placebo checks then test it."""
    import gatenull5 as g5

    if kind is None:
        yield
        return
    f = refit_fn(kind)
    orig = g5.dk_t

    def dk_t(p: Any, k: int, x: np.ndarray, y: np.ndarray | None = None) -> tuple:
        s = g5.sub(p, k)
        xb = x_true[s.keep].copy()
        bs, ts = [], []
        for c in range(x.shape[1]):
            xb[:, j] = x[:, c]
            yy = p.y[s.keep] if y is None else y[:, c]
            b, t = f(xb, yy, p.d[s.keep], p.lags, j)
            bs.append(b)
            ts.append(t)
        return np.array(bs), np.array(ts)

    g5.dk_t = dk_t
    try:
        yield
    finally:
        g5.dk_t = orig


def load(gid: str) -> tuple[Any, str, str | None, Any]:  # pragma: no cover - needs the cache
    """(Built or None, reason, own kind or None, true call)."""
    rec = records()[gid]
    if rec["t"] is None or rec["sign"] is None:
        return None, "record gives no regression t or no predicted side", None, None
    allc: list[gp2.Call] = []
    kinds: dict[tuple[str, int], str] = {}
    errs = []
    for tag in rec["tags"]:
        cs, err, kd = calls_of(tag)
        allc += cs
        kinds.update({(tag, i): v for i, v in kd.items()})
        if err:
            errs.append(f"{tag}: {err}")
    if not allc:
        return None, "no fit call captured (" + "; ".join(errs or ["-"]) + ")", None, None
    cands = gp2.find_true(allc, rec["t"])
    if not cands:
        near = sorted({round(c.t, 2) for c in allc[:80]}, key=lambda v: abs(v - rec["t"]))[:3]
        why = f"record t {rec['t']:+.2f} not among the captured fits (nearest {near})"
        return None, why, None, None
    gp2.split_columns = split_two_way  # two-way extension (falls back to the original first)
    best = None
    best_kind: str | None = None
    best_true = None
    errs2: list[str] = []
    for true in cands:
        kind = kinds.get((true.module, true.idx))
        same = [
            c for c in allc
            if c.module == true.module and kinds.get((c.module, c.idx)) == kind
        ]  # fmt: skip
        try:
            with own_stat(kind, true.x, true.j):
                b = gp2.build(gid, true, same, rec["sign"])
        except (RuntimeError, np.linalg.LinAlgError, ValueError) as e:
            errs2.append(str(e))
            continue
        if best is None or len(b.shifts) > len(best.shifts):
            best, best_kind, best_true = b, kind, true
    if best is None:
        return None, f"adapter: {errs2[0]}", None, None
    return best, "", best_kind, best_true


# ------------------------------------------------------------------ draws


def stats_own(
    b: Any, kind: str, x_true: np.ndarray, j: int, dz: np.ndarray, betas: np.ndarray
) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    """stats_b with the gate's own statistic: b, t at k = 0 and the shifted rank."""
    import gatenull5 as g5
    import panelpower1 as pp

    f = refit_fn(kind)
    p = b.panel
    nr, s = betas.shape[0], dz.shape[2]

    def ts_at(k: int) -> tuple[np.ndarray, np.ndarray]:
        sk = g5.sub(p, k)
        xk = g5.row_values(p, dz, k)
        wk = pp.planted_rows(p, dz, k)
        xb = x_true[sk.keep].copy()
        yk = p.y[sk.keep]
        per = p.d[sk.keep]
        bb = np.empty((nr, s))
        tt = np.empty((nr, s))
        for c in range(s):
            xb[:, j] = xk[:, c]
            for r in range(nr):
                bb[r, c], tt[r, c] = f(xb, yk + betas[r, c] * wk[:, c], per, p.lags, j)
        return bb, tt

    b0, t0 = ts_at(0)
    sh = np.empty((nr, s, len(b.shifts)))
    for i, k in enumerate(b.shifts):
        sh[:, :, i] = ts_at(k)[1]
    return {"b": b0, "t": t0, "rS": pp.rank_pred(t0, sh)}


def run(gid: str, rule: str, n: int = gp2.N_DRAWS) -> None:  # pragma: no cover - needs the cache
    import panelpower1 as pp

    b, why, kind, true = load(gid)
    if b is None:
        raise SystemExit(f"{gid}: {why}")
    if kind is not None and rule != "b":
        raise SystemExit(f"{gid}: rule (d) is not run for own-statistic adapters (card)")
    d = gp2.design_of(b)
    gi = zlib.crc32(gid.encode())
    sy = pp.sd_y(d)
    out = cache_dir(f"draws-{rule}-{DRAW_TAG}")
    t0 = time.time()
    for bi, dz in enumerate(pp.outer_batches(d, "PS", n)):
        f = out / f"{gid}-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in gp2.R_GRID])
        if kind is not None:
            z = stats_own(b, kind, true.x, true.j, dz, betas)
        elif rule == "b":
            z = gp2.stats_b(d, dz, betas)
        else:
            z = pp.batch_stats(d, dz, betas, np.random.default_rng([gp2.SEED, gi, bi, 1]),
                               np.random.default_rng([gp2.SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
        np.savez(f, betas=betas, sd_w=sw, **z)
    print(f"{gid} rule {rule}: {n} draws {time.time() - t0:.0f}s", flush=True)


def load_draws(gid: str, rule: str) -> dict[str, np.ndarray] | None:  # pragma: no cover
    fs = sorted(cache_dir(f"draws-{rule}-{DRAW_TAG}").glob(f"{gid}-[0-9][0-9][0-9].npz"))
    if len(fs) * gp2.BATCH < gp2.N_DRAWS:
        return None
    zs = [np.load(f) for f in fs]
    return {
        k: np.concatenate([z[k] for z in zs], axis=1) for k in zs[0].files if k not in ("sd_w",)
    }


def check() -> str:  # pragma: no cover - needs the cache
    rows = ["| Gate | lane | record t | side | statistic | captured t | adapter t | N | T | M | "
            "lags | K | N_eff | placebo t gap | status |", "|" + "---|" * 15]  # fmt: skip
    info: dict[str, Any] = {}
    for gid, rec in records().items():
        b, why, kind, _ = load(gid)
        if b is None:
            rows.append(f"| {gid} | {rec['lane']} | {rec['t']} | {rec['sign']} | | | | | | | | "
                        f"| | | not re-run: {why} |")  # fmt: skip
            info[gid] = {"ok": False, "why": why, "lane": rec["lane"]}
            continue
        st = "; ".join([b.shift_note, *b.notes]).strip("; ") or "ok"
        stat = kind or "DK / NW (shared fit)"
        rows.append(f"| {gid} | {rec['lane']} | {rec['t']:+.2f} | {rec['sign']:+d} | {stat} | "
                    f"{b.t_capture:+.4f} | {b.t_adapter:+.4f} | {b.n} | {b.periods} | "
                    f"{b.markets} | {b.lags} | {len(b.shifts)} | {b.n_eff:.0f} | "
                    f"{b.placebo_check:.1e} | {st} |")  # fmt: skip
        info[gid] = {"ok": True, "lane": rec["lane"], "t": b.t_capture, "sign": rec["sign"],
                     "n": b.n, "T": b.periods, "M": b.markets, "lags": b.lags,
                     "K": len(b.shifts), "shifts": list(b.shifts), "n_eff": b.n_eff,
                     "note": st, "stat": stat, "demeaned": b.demeaned,
                     "placebo_gap": b.placebo_check, "pmin": int(b.panel.d.min()),
                     "pmax": int(b.panel.d.max())}  # fmt: skip
    (cache_dir() / "check.json").write_text(json.dumps(info, indent=1))
    return "\n".join(rows)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "capture":
        capture(argv[1], list(argv[2:]))
    elif argv[0] == "check":
        print(check())
    elif argv[0] == "run":
        run(argv[1], argv[2])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
