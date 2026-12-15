"""Lane gate-power-2: per-gate power table (research/cards/gate-power-2.md; card pushed before this
script's first run). Post hoc, descriptive. Nothing re-scored, no verdict or count change.

Step 1 (`gatepower2_capture.py`) records every gate's own fit calls. This module finds each gate's
true call by its record t, turns it into a `gatenull5.Panel` (markets from the market-dummy
columns, controls the other columns), recovers the gate's own shift family from its placebo calls
and rebuilds the dose grid, then runs the tally lanes' planted-effect method unchanged
(`panelpower1`: shared-phase surrogates of the gate's own dose, real outcome as noise, planted
partial R^2 r on the predicted side; gates predicted positive get y -> -y).

    uv run python -I research/lib/gatepower2.py check            # reproduction table
    uv run python -I research/lib/gatepower2.py run W45 b        # rule (b) draws -> cache
    uv run python -I research/lib/gatepower2.py run W45 d        # rule (d) draws -> cache
    uv run python -I research/lib/gatepower2.py report           # results/gate-power.md / .json

Pure pieces are tested offline in tests/test_gatepower2.py. Cached files are untrusted downloads:
run with `python -I`.
"""

from __future__ import annotations

import json
import math
import pickle
import statistics
import sys
import time
import zlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = HERE.parent / "results"
SEED = 4417
R_GRID = (0.0, 0.005, 0.01, 0.02, 0.04)
N_DRAWS = 1000
BATCH = 25
REC_TOL = 0.0051  # two-decimal record
LOOSE_TOL = 0.05
FIT_TOL = 1e-6
MIN_SHIFTS = 20
DRAW_TAG = "v2"  # cache folder version (v1: before the most-shifts choice of the true fit)
SHIFT_TOL = 0.01  # adapter t at a recovered shift must match the gate's own placebo t
BAR_FAMILY = 3.19  # one-sided normal p 0.10 / 141
BAR_PICK = 4.78


# ------------------------------------------------------------------ pure pieces


def is_binary(c: np.ndarray) -> bool:
    return bool(np.all((c == 0.0) | (c == 1.0)))


def split_columns(
    x: np.ndarray, j: int, per: np.ndarray | None = None
) -> tuple[np.ndarray, list[int]] | None:
    """(market index per row, control column indices) from a design with dose column j; markets
    are the 0/1 columns that partition the rows (a constant column is one market), or a constant
    plus 0/1 columns that are at most one per row (the rows with none are one more market).
    None if no market structure is found (no constant and no partition). With `per`, a 0/1
    column whose rows all share one period is a period dummy and stays a control."""
    n, k = x.shape
    others = [c for c in range(k) if c != j]
    binc = [c for c in others if is_binary(x[:, c]) and x[:, c].any()]
    if per is not None:
        binc = [c for c in binc if len(np.unique(per[x[:, c] == 1.0])) > 1 or x[:, c].all()]
    if binc:
        s = x[:, binc].sum(axis=1)
        if np.all(s == 1.0):
            mk = np.argmax(x[:, binc], axis=1)
            return mk.astype(int), [c for c in others if c not in binc]
    const = [c for c in binc if np.all(x[:, c] == 1.0)]
    if const:
        rest = [c for c in binc if c not in const]
        # keep only the 0/1 columns that are at most one per row with the others: market dummies
        if rest and np.all(x[:, rest].sum(axis=1) <= 1.0):
            mk = np.where(x[:, rest].any(axis=1), np.argmax(x[:, rest], axis=1) + 1, 0)
            return mk.astype(int), [c for c in others if c not in const and c not in rest]
        return np.zeros(n, dtype=int), [c for c in others if c not in const]
    return None


def infer_shift(
    known: Mapping[tuple[int, int], float], rows: Sequence[tuple[int, int]], vals: np.ndarray,
    max_try: int = 40,
) -> int | None:  # fmt: skip
    """The k with known[(m, p - k)] == vals[i] for every row i = (m, p) whose (m, p - k) is known
    (at least 10 such rows, at least half of the rows); None if no single k fits."""
    by_val: dict[tuple[int, float], list[int]] = {}
    for (m, p), v in known.items():
        by_val.setdefault((m, v), []).append(p)
    votes: dict[int, int] = {}
    tried = 0
    step = max(1, len(rows) // (5 * max_try))
    for (m, p), v in list(zip(rows, vals, strict=True))[::step]:
        ps = by_val.get((m, float(v)))
        if ps is None or len(ps) > 50:
            continue
        for q in ps:
            votes[p - q] = votes.get(p - q, 0) + 1
        tried += 1
        if tried >= 5 * max_try:
            break
    if not votes:
        return None
    cand = sorted(votes, key=lambda k: (-votes[k], abs(k)))[:10]
    for k in cand:
        hit = tot = 0
        ok = True
        for (m, p), v in zip(rows, vals, strict=True):
            w = known.get((m, p - k))
            if w is None:
                continue
            tot += 1
            if w != float(v):
                ok = False
                break
            hit += 1
        if ok and hit >= 10 and hit >= len(rows) // 2:
            return k
    return None


def n_eff_series(v: np.ndarray) -> float:
    """N / (1 + 2 sum of the autocorrelations up to the first non-positive lag)."""
    n = len(v)
    if n < 3:
        return float(n)
    z = v - v.mean()
    den = float(z @ z)
    if den <= 0:
        return math.nan
    s = 0.0
    for lag in range(1, n // 2):
        a = float(z[lag:] @ z[:-lag]) / den
        if a <= 0:
            break
        s += a
    return n / (1 + 2 * s)


def need_of(k: int, own: int | None = None) -> int:
    if own is not None:
        return own
    return max(1, math.floor(0.05 * (k + 1)))


def rule_b(b: np.ndarray, t: np.ndarray, rs: np.ndarray, need: int) -> np.ndarray:
    """Fitter's negative side (the predicted side after the flip): b < 0, t <= -2, rank <= need."""
    out: np.ndarray = (b < 0) & (t <= -2.0) & (rs <= need)
    return out


def r_at(rates: Sequence[float], level: float, grid: Sequence[float] = R_GRID) -> float:
    """Smallest r with power >= level by linear interpolation on the grid; inf if not reached."""
    for i, (r, p) in enumerate(zip(grid, rates, strict=True)):
        if p >= level:
            if i == 0:
                return float(r)
            r0, p0 = grid[i - 1], rates[i - 1]
            return float(r0 + (level - p0) * (r - r0) / (p - p0)) if p > p0 else float(r)
    return math.inf


# ------------------------------------------------------------------ gates and records


@dataclass
class Rec:
    gid: str
    lane: str
    t: float | None
    sign: int | None
    modules: tuple[str, ...]
    note: str = ""


MODULES: dict[str, tuple[str, ...]] = {
    "ann-1": ("ann1_event",), "wide-6": ("wide6_csd", "wide6_lunar"),
    "wide-7": ("wide7_rmd", "wide7_festival", "wide7_washsale"),
    "wide-8": ("wide8_catclaims", "wide8_geomag"), "wide-9": ("wide9_fork", "wide9_enso"),
    "survey-7": ("survey7_season",), "wide-10": ("wide10_fedflow", "wide10_mint"),
    "wide-11": ("wide11_hp",), "wide-12": ("wide12_custody", "wide12_spf"),
    "wide-13": ("wide13",), "weather-1": ("weather1_hdd",), "weather-2": ("weather2_rev",),
    "wide-15": ("wide15",), "wide-17": ("wide17",), "wide-20": ("wide20",),
    "parked-gates-1": ("parkedgates1",), "panic-words-1": ("panicwords1",),
    "wide-21": ("wide21",), "wide-22": ("wide22",), "wide-23": ("wide23",),
    "jst-gates-1": ("jstgates1",), "wide-24": ("wide24",), "wide-25": ("wide25",),
    "wide-26": ("wide26", "wide26_w18"), "wide-27": ("wide27",), "w41-neg-1": ("w41neg1",),
    "wide-28": ("wide28",), "wide-29": ("wide29",), "wide-30": ("wide30",),
    "wide-31": ("wide31_w48", "wide31_w49"), "patent-gate-1": ("patentgate1",),
    "wide-32": ("wide32",), "hh-credit-1": ("hhcredit1", "hhcredit1_r53"),
    "corp-credit-1": ("corpcredit1",), "house-price-1": ("houseprice1",),
    "house-value-1": ("houseval1",), "wide-33": ("wide33", "wide33b"), "wide-34": ("wide34",),
    "wide-35": ("wide35",), "wide-36": ("wide36",), "infl-memory-xc-1": ("inflmemxc1",),
    "wide-37": ("wide37",), "wide-38": ("wide38",), "wide-39": ("wide39",),
    "wide-41": ("wide41",), "wide-42": ("wide42",), "zc-curve-1": ("zccurve1gate",),
    "wide-43": ("wide43",), "wide-44": ("wide44",), "wide-45": ("wide45",),
    "affine-tp-1": ("affinetp1",), "wide-46": ("wide46",), "wide-47": ("wide47",),
    "par-carry-1": ("parcarry1",), "wide-48": ("wide48",), "tp-rt-gate-1": ("tprtgate1",),
    "spread-unseen-1": ("spreadunseen1",), "reversal-3rd-1": ("reversal3rd1",),
    "survey-mfg-1": ("surveymfg1",), "lending-standards-1": ("lendstd1",),
    "maturity-wall-1": ("maturitywall1",), "wide-49": ("wide49",), "wide-50": ("wide50",),
    "wide-51": ("wide51",), "wide-52": ("wide52",), "wide-53": ("wide53",),
    "wide-54": ("wide54",), "wide-55": ("wide55",), "wide-56": ("wide56",),
    "wide-57": ("wide57",), "wide-58": ("wide58",), "wide-59": ("wide59",),
    "wide-60": ("wide60",), "wide-61": ("wide61",), "wide-62": ("wide62",), "r99-1": ("r99",),
    "money-growth-1": ("moneygrowth1",), "insider-tell-1": ("insidertell1",),
    "strike-idleness-1": ("strike1",), "policy-surprise-1": ("polsurp1",),
    "policy-surprise-2": ("polsurp2",), "fed-text-1": ("fedtext1",),
    "news-uncertainty-1": ("newsunc1",), "r111-1": ("r111",), "money-asknown-1": ("moneyasknown1",),
}  # fmt: skip

# Record corrections where the automatic gate-null.md reading picks the wrong number or side
# (read by hand from the gate's row / section / record; listed in the results' check table).
RECORD_FIX: dict[str, tuple[float | None, int | None]] = {}


def records() -> dict[str, Rec]:
    raw = json.loads((RESULTS / "gate-power-2-records.json").read_text())
    out = {}
    for gid, (lane, t, sg) in raw.items():
        t, sg = RECORD_FIX.get(gid, (t, sg))
        out[gid] = Rec(gid, lane, t, sg, MODULES.get(lane, ()))
    return out


# ------------------------------------------------------------------ capture -> design


@dataclass
class Call:
    x: np.ndarray
    y: np.ndarray
    p: np.ndarray
    lags: int
    j: int
    t: float
    module: str
    idx: int


def calls_of(module: str, cdir: Path) -> tuple[list[Call], str]:
    f = cdir / f"{module}.pkl"
    if not f.exists():
        return [], "no capture file"
    d = pickle.loads(f.read_bytes())
    out = []
    for i, c in enumerate(d["calls"]):
        x, y, p = c["x"], c["y"], c["p"]
        ok = ~(np.isnan(x).any(axis=1) | np.isnan(y))
        x, y, p = x[ok], y[ok], np.asarray(p)[ok]
        if c["f"] == "dk":
            out.append(Call(x, y, p, c["lags"], c["j"], c["t"], module, i))
        else:
            for jj, tj in enumerate(c["ts"]):
                if math.isfinite(tj) and not np.all(x[:, jj] == x[0, jj]):  # not a constant
                    out.append(Call(x, y, p, c["lags"], jj, float(tj), module, i))
    return out, d["err"]


def first_of_outcome(calls: Sequence[Call]) -> set[int]:
    """Positions of the calls that are the first with their outcome vector (a gate's true fit
    comes before its placebos, which reuse its outcome rows)."""
    seen: set[tuple[str, int, float]] = set()
    out: set[int] = set()
    for i, c in enumerate(calls):
        key = (c.module, len(c.y), round(float(c.y.sum()), 8))
        if key not in seen:
            seen.add(key)
            out.add(i)
    return out


def find_true(calls: Sequence[Call], t_rec: float, limit: int = 6) -> list[Call]:
    """Calls whose t matches the record (two-decimal rounding), those that open a new outcome
    first, then in call order; at most `limit`."""
    first = first_of_outcome(calls)
    hits = [i for i, c in enumerate(calls) if abs(c.t - t_rec) <= REC_TOL]
    order = [i for i in hits if i in first] + [i for i in hits if i not in first]
    return [calls[i] for i in order[:limit]]


@dataclass
class Built:
    gid: str
    panel: Any
    grid: np.ndarray
    demeaned: bool
    shifts: tuple[int, ...]
    flip: int
    t_capture: float
    t_adapter: float
    n: int
    periods: int
    markets: int
    lags: int
    n_eff: float
    shift_note: str
    placebo_check: float
    notes: list[str] = field(default_factory=list)


def build(gid: str, true: Call, calls: Sequence[Call], sign: int) -> Built:
    import gatenull5 as g5

    x, y, per = true.x, true.y, true.p.astype(np.int64)
    keep_cols = x.any(axis=0)
    if not keep_cols[true.j]:
        raise RuntimeError("dose column is all zero")
    sp = split_columns(x, true.j, per)
    if sp is None:
        raise RuntimeError("no constant / market dummies in the design")
    mk, ctrl_cols = sp
    ctrl_cols = [c for c in ctrl_cols if keep_cols[c]]
    cells = list(zip(mk.tolist(), per.tolist(), strict=True))
    if len(set(cells)) != len(cells):
        raise RuntimeError("more than one row per (market, period): not a panel of one dose")
    dose = x[:, true.j]
    known: dict[tuple[int, int], float] = {c: float(v) for c, v in zip(cells, dose, strict=True)}
    row_y = {c: float(v) for c, v in zip(cells, y, strict=True)}
    shifts: list[int] = []
    pl_t: list[tuple[int, float, Call]] = []
    for c in calls:
        if c is true or c.x.shape[1] != x.shape[1] or c.j != true.j or c.lags != true.lags:
            continue
        sp2 = split_columns(c.x, c.j, c.p.astype(np.int64))
        if sp2 is None:
            continue
        mk2 = sp2[0]
        cl2 = list(zip(mk2.tolist(), c.p.astype(np.int64).tolist(), strict=True))
        same_y = [row_y[cc] == float(v) for cc, v in zip(cl2, c.y, strict=True) if cc in row_y]
        if len(same_y) < 10 or not all(same_y):
            continue  # another outcome or sample: not a placebo of this fit
        k = infer_shift(known, cl2, c.x[:, c.j])
        if k is None or k == 0 or k in shifts:
            continue
        clash = False
        for cc, v in zip(cl2, c.x[:, c.j], strict=True):
            key = (cc[0], cc[1] - k)
            w = known.get(key)
            if w is not None and w != float(v):
                clash = True
                break
        if clash:
            continue
        for cc, v in zip(cl2, c.x[:, c.j], strict=True):
            known.setdefault((cc[0], cc[1] - k), float(v))
        shifts.append(k)
        pl_t.append((k, c.t, c))
    nm = int(mk.max()) + 1
    q0 = min(p for _, p in known)
    q1 = max(p for _, p in known)
    grid = np.full((q1 - q0 + 1, nm), np.nan)
    for (m, p), v in known.items():
        grid[p - q0, m] = v
    mask = ~np.isnan(grid)
    ctrl = x[:, ctrl_cols] if ctrl_cols else np.zeros((len(y), 0))
    flip = -1 if sign > 0 else 1
    panel = g5.Panel(markets=[str(i) for i in range(nm)], mk=mk, d=per, y=flip * y,
                     ctrl=ctrl.copy(), lags=int(true.lags), q0=int(q0), mask=mask)  # fmt: skip
    x0 = g5.row_values(panel, grid[:, :, None], 0)
    if not np.array_equal(x0[:, 0], dose[g5.sub(panel, 0).keep]):
        raise RuntimeError("dose grid does not give the captured dose column")
    t_ad = float(g5.dk_t(panel, 0, x0)[1][0]) * flip
    if not abs(t_ad - true.t) <= FIT_TOL * max(1.0, abs(true.t)):
        raise RuntimeError(f"adapter t {t_ad:+.6f} != captured {true.t:+.6f}")
    worst = 0.0
    good: list[int] = []
    for k, tk, _c in pl_t:
        xk = g5.row_values(panel, grid[:, :, None], k)
        tk_ad = float(g5.dk_t(panel, k, xk)[1][0]) * flip
        if abs(tk_ad - tk) <= SHIFT_TOL:
            good.append(k)
            worst = max(worst, abs(tk_ad - tk))
    found = len(shifts)
    shifts = good
    demeaned = False
    if nm > 1:
        sums = np.nansum(grid, axis=1)
        cnt = mask.sum(axis=1)
        demeaned = bool(np.all(np.abs(sums[cnt > 1]) < 1e-9 * max(1.0, np.nanmax(np.abs(grid)))))
    note = "" if len(shifts) >= MIN_SHIFTS else f"only {len(shifts)} shifts recovered"
    if found > len(shifts):
        note = (
            note + f"; {found - len(shifts)} placebo fits dropped (t off by > {SHIFT_TOL})"
        ).strip("; ")
    ne = 0.0
    for m in range(nm):
        rows = np.flatnonzero(mk == m)
        if len(rows) > 2:
            o = np.argsort(per[rows])
            ne += n_eff_series(dose[rows][o])
    return Built(gid, panel, grid, demeaned, tuple(shifts), flip, true.t, t_ad, len(y),
                 len(set(per.tolist())), nm, int(true.lags), ne, note, worst)  # fmt: skip


# ------------------------------------------------------------------ runs (need the cache)


def cache_dir(sub: str = "") -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / "gate-power-2" / sub if sub else cache_root() / "gate-power-2"
    c.mkdir(parents=True, exist_ok=True)
    return c


def load(gid: str) -> tuple[Built | None, str]:  # pragma: no cover - needs the cache
    p8_guard(Path("gate-power-2") / gid)  # P8-built designs (p8-slip-3): refused before the cache
    rec = records()[gid]
    if rec.t is None or rec.sign is None:
        return None, "record gives no regression t or no predicted side"
    if not rec.modules:
        return None, "no module mapped"
    cdir = cache_dir("capture")
    allc: list[Call] = []
    errs = []
    for m in rec.modules:
        cs, err = calls_of(m, cdir)
        allc += cs
        if err:
            errs.append(f"{m}: {err}")
    if not allc:
        return None, "no shared-fit call captured (" + "; ".join(
            errs or ["statistic not dk_fit / ols_dk"]
        ) + ")"
    cands = find_true(allc, rec.t)
    if not cands:
        near = sorted({round(c.t, 2) for c in allc[:60]}, key=lambda v: abs(v - rec.t))[:3]
        return None, f"record t {rec.t:+.2f} not among the captured fits (nearest {near})"
    best: Built | None = None
    best_i = 0
    errs: list[str] = []
    for ci, true in enumerate(
        cands
    ):  # the true fit is the matching call with the largest own placebo family
        same = [c for c in allc if c.module == true.module]
        try:
            b = build(gid, true, same, rec.sign)
        except RuntimeError as e:
            errs.append(str(e))
            continue
        if best is None or len(b.shifts) > len(best.shifts):
            best = b
            best_i = ci
    if best is None:
        return None, f"adapter: {errs[0]}"
    if best_i > 0:
        best.notes.append(f"{len(cands)} fits match the record t; the one with most shifts used")
    return best, ""


def design_of(b: Built) -> Any:  # pragma: no cover - needs the cache
    import panelpower1 as pp

    gi = zlib.crc32(b.gid.encode())
    return pp.Design(b.gid, b.panel, b.grid, b.demeaned, b.shifts, [SEED, gi, 1], Path("-"),
                     [SEED, gi, 4], None)  # fmt: skip


def stats_b(d: Any, dz: np.ndarray, betas: np.ndarray) -> dict[str, np.ndarray]:
    """batch_stats' first part (b, t at k = 0, shifted rank), without the IAAFT / nested S."""
    import gatenull5 as g5
    import panelpower1 as pp

    p = d.p
    w0 = pp.row0(d, dz)
    l0 = pp.dk_lin(p, 0, w0, w0)
    t0 = l0.t(betas)
    b0 = l0.coef(betas)
    sh = np.empty((betas.shape[0], dz.shape[2], len(d.shifts)))
    for i, k in enumerate(d.shifts):
        lk = pp.dk_lin(p, k, g5.row_values(p, dz, k), pp.planted_rows(p, dz, k))
        sh[:, :, i] = lk.t(betas)
    return {"b": b0, "t": t0, "rS": pp.rank_pred(t0, sh)}


def run(gid: str, rule: str, n: int = N_DRAWS) -> None:  # pragma: no cover - needs the cache
    import panelpower1 as pp

    b, why = load(gid)
    if b is None:
        raise SystemExit(f"{gid}: {why}")
    d = design_of(b)
    if rule.endswith("-dm"):  # diagnostic: surrogate dose demeaned by period, as tally-1 / -2
        d.demeaned = True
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
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in R_GRID])
        if rule.startswith("b"):
            z = stats_b(d, dz, betas)
        else:
            z = pp.batch_stats(d, dz, betas, np.random.default_rng([SEED, gi, bi, 1]),
                               np.random.default_rng([SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
        np.savez(f, betas=betas, sd_w=sw, **z)
    print(f"{gid} rule {rule}: {n} draws {time.time() - t0:.0f}s", flush=True)


def load_draws(gid: str, rule: str) -> dict[str, np.ndarray] | None:  # pragma: no cover
    fs = sorted(cache_dir(f"draws-{rule}-{DRAW_TAG}").glob(f"{gid}-[0-9][0-9][0-9].npz"))
    if len(fs) * BATCH < N_DRAWS:
        return None
    zs = [np.load(p8_guard(f)) for f in fs]
    return {
        k: np.concatenate([z[k] for z in zs], axis=1) for k in zs[0].files if k not in ("sd_w",)
    }


def gate_ids() -> list[str]:
    return list(records())


def check() -> str:  # pragma: no cover - needs the cache
    rows = ["| Gate | lane | record t | side | captured t | adapter t | N | T | M | lags | K | "
            "demeaned | N_eff | placebo t gap | status |", "|" + "---|" * 15]  # fmt: skip
    info: dict[str, Any] = {}
    for gid in gate_ids():
        rec = records()[gid]
        b, why = load(gid)
        if b is None:
            rows.append(f"| {gid} | {rec.lane} | {rec.t} | {rec.sign} | | | | | | | | | | | "
                        f"not re-run: {why} |")  # fmt: skip
            info[gid] = {"ok": False, "why": why, "lane": rec.lane}
            continue
        st = "; ".join([b.shift_note, *b.notes]).strip("; ") or "ok"
        rows.append(f"| {gid} | {rec.lane} | {rec.t:+.2f} | {rec.sign:+d} | {b.t_capture:+.4f} | "
                    f"{b.t_adapter:+.4f} | {b.n} | {b.periods} | {b.markets} | {b.lags} | "
                    f"{len(b.shifts)} | {'yes' if b.demeaned else 'no'} | {b.n_eff:.0f} | "
                    f"{b.placebo_check:.1e} | {st} |")  # fmt: skip
        info[gid] = {"ok": True, "lane": rec.lane, "t": b.t_capture, "sign": rec.sign, "n": b.n,
                     "T": b.periods, "M": b.markets, "lags": b.lags, "K": len(b.shifts),
                     "shifts": list(b.shifts), "n_eff": b.n_eff, "note": st,
                     "demeaned": b.demeaned, "placebo_gap": b.placebo_check,
                     "pmin": int(b.panel.d.min()), "pmax": int(b.panel.d.max())}  # fmt: skip
    (cache_dir() / "check.json").write_text(json.dumps(info, indent=1))
    return "\n".join(rows)


# ------------------------------------------------------------------ report

OWN_NEED = {"W38": 1, "W50": 1, "W57": 1, "W41n": 2}  # the gates' own shifted-rank need
# tally lanes' rule (d) power at r = 1% (%, corrected side: tally-1 for W38-W59, tally-6 for the
# rest), for check 2 of the card
TALLY_D1 = {
    "W38": 23.7, "W39": 54.5, "W53": 35.8, "W54": 39.1, "W55": 43.2, "W56": 31.5, "W57": 44.7,
    "W59": 53.8, "W41": 100.0, "W41n": 27.6, "W50": 44.6, "W63": 36.1, "W66": 22.9, "W70": 23.3,
    "W76": 16.1, "R76": 19.3, "W78": 14.6,
}  # fmt: skip
KILL_ONLY_PASSES = ("W32", "W36", "W45", "W53", "W73", "W99", "W111")
# rows shown but not used in the reading (the fit-capture rule took a neighbouring fit)
NOT_USED = {
    "W39": "the true fit matched by its two-decimal t is a neighbouring fit (351 rows, 6 of the "
    "gate's 21 shifts); tally-1's rule (d) 54.5% at r 1% stands",
}


def classify(p1: float, p4: float) -> str:
    """Card's reading: 'realistic' if power at r 1% >= 50%, 'large only' if power at r 4% < 80%,
    else 'moderate'."""
    if p1 >= 0.5:
        return "realistic"
    if p4 < 0.8:
        return "large only"
    return "moderate"


def gate_rates(z: Mapping[str, np.ndarray], k: int, need: int) -> dict[str, list[float]]:
    """Per r: rule (a), rule (b), bar shares; z on the fitter's negative side, (R, S) arrays."""
    a = (z["b"] < 0) & (z["t"] <= -2.0)
    b = a & (z["rS"] <= need) if k else a
    return {
        "a": a.mean(axis=1).tolist(),
        "b": b.mean(axis=1).tolist(),
        "bar_family": (z["t"] <= -BAR_FAMILY).mean(axis=1).tolist(),
        "bar_pick": (z["t"] <= -BAR_PICK).mean(axis=1).tolist(),
    }


def rule_d_rates(z: Mapping[str, np.ndarray], k: int, need: int) -> list[float]:
    tt = (z["b"] < 0) & (z["t"] <= -2.0)
    sh = z["rS"] <= need if k else np.ones_like(tt)
    ia = (z["rI"] >= 1) & (z["rI"] <= 2)
    sk = np.abs(z["t"]) > np.where(np.isnan(z["s95"]), np.inf, z["s95"])
    out: list[float] = (tt & sh & ia & sk).mean(axis=1).tolist()
    return out


def pct(v: float) -> str:
    return f"{100 * v:.1f}"


def rfmt(r: float) -> str:
    return "> 4%" if not math.isfinite(r) else f"{100 * r:.2f}%"


def years_of(g: Mapping[str, Any]) -> float:
    """Years spanned by the gate's DK periods: annual, quarterly or monthly indexes (12 y + m),
    day ordinals, else weekly (lags 4 week indexes); NaN if none fits."""
    a, b = int(g["pmin"]), int(g["pmax"])
    if a >= 1700 and b <= 2100:
        return float(b - a + 1)
    if a >= 6800 and b <= 8500:
        return (b - a + 1) / 4
    if a >= 20400 and b <= 25300:
        return (b - a + 1) / 12
    if a > 700000:
        return (b - a + 1) / 365.25
    if int(g["lags"]) == 4:
        return (b - a + 1) / 52.18
    return math.nan


def ir_at(z: Mapping[str, np.ndarray], years: float) -> list[float]:
    """tally-4's yardstick, post hoc: the mean planted shift of the t on the predicted side (paired
    within draws, against r 0) over sqrt(years)."""
    mt = z["t"].mean(axis=1)
    return [float(-(m - mt[0]) / math.sqrt(years)) if years > 0 else math.nan for m in mt]


def report() -> tuple[list[dict[str, Any]], list[tuple[str, str, str]]]:  # pragma: no cover
    info = json.loads((cache_dir() / "check.json").read_text())
    recs = records()
    out, skipped = [], []
    for gid in gate_ids():
        g = info.get(gid)
        if not g or not g["ok"]:
            skipped.append((gid, recs[gid].lane, (g or {}).get("why", "not checked")))
            continue
        z = load_draws(gid, "b")
        if z is None:
            skipped.append((gid, g["lane"], "rule (b) draws not finished"))
            continue
        k = int(g["K"])
        need = need_of(k, OWN_NEED.get(gid))
        main_rule = "b" if k >= MIN_SHIFTS else "a"
        rr = gate_rates(z, k, need)
        pw = rr[main_rule]
        if rr["a"][4] <= rr["a"][0] + 0.01:
            why = "adapter degenerate: rule (a) power at r 4% not above its size"
            skipped.append((gid, g["lane"], why))
            continue
        zd = load_draws(gid, "d")
        dd = rule_d_rates(zd, k, need) if zd is not None else None
        yrs = years_of(g)
        out.append({**g, "gid": gid, "need": need, "main_rule": main_rule, **rr, "d": dd,
                    "class": classify(pw[2], pw[4]), "r50": r_at(pw, 0.5), "r80": r_at(pw, 0.8),
                    "years": yrs, "ir": ir_at(z, yrs), "main": pw})  # fmt: skip
    return out, skipped


def table_md(rows: Sequence[Mapping[str, Any]]) -> str:
    head = (
        "| Gate | lane | N | T | M | N_eff | K/need | size r 0 | 0.5% | 1% | 2% | 4% "
        "| rule (d) r 0 / 1% / 4% | t >= 3.19 at 1% / 4% | IR at 1% | r50 | r80 | class |"
    )
    lines = [head, "|" + "---|" * 18]
    for g in rows:
        pw, dd = g["main"], g["d"]
        fam = f"{g['K']}/{g['need']}" if g["K"] else "none"
        flag = "" if g["main_rule"] == "b" else " (a)"
        ir = g["ir"][2]
        lines.append(
            f"| {g['gid']} | {g['lane']} | {g['n']:,} | {g['T']} | {g['M']} | "
            + (f"{g['n_eff']:.0f}" if math.isfinite(g["n_eff"]) else "-")
            + f" | {fam} | "
            + " | ".join(pct(v) for v in pw)
            + f"{flag} | "
            + (" / ".join(pct(dd[i]) for i in (0, 2, 4)) if dd else "-")
            + " | "
            + f"{pct(g['bar_family'][2])} / {pct(g['bar_family'][4])} | "
            + (f"{ir:.2f}" if math.isfinite(ir) else "-")
            + f" | {rfmt(g['r50'])} | {rfmt(g['r80'])} | {g['class']}"
            + ("; **not used** (see Summary)" if g["gid"] in NOT_USED else "")
            + " |"
        )
    return "\n".join(lines)


HEADER = """\
# gate-power-2: per-gate power table

Lane `gate-power-2` (card `research/cards/gate-power-2.md`, pushed before any number; record
`research/gate-power-2.md`). Post hoc, descriptive: nothing re-scored, no verdict or count
change. Generated by `research/lib/gatepower2.py` from the per-draw caches.

Method in one line: each gate's own code was re-run offline with its shared fit wrapped; the
true fit (matched to the record t) became a `gatenull5.Panel`; its shift family was recovered
from its own placebo fits; then the tally lanes' planted-effect draw (`panelpower1`: shared-
phase surrogates of the gate's own dose, real outcome as noise, planted partial R^2 r on the
predicted side), 1,000 draws per r, the same draws for every r, seed [4417, crc32(gate)].

Columns: N rows, T DK periods, M markets, N_eff of the dose (summed over markets), K recovered
shifts / rank needed. Power columns (%): **rule (b)** = predicted side, |t| >= 2, shifted rank
<= need (an upper bound on each gate's own rule); `(a)` = fewer than 20 shifts recovered, so
rule (a) only (predicted side, |t| >= 2; a looser upper bound). Rule (d) = tally rule (b) +
IAAFT rank <= 2 of 41 + |t| above the nested-S 95% line (`-` = not run / not finished).
t >= 3.19: share of draws whose predicted-side t reaches the family bar's one-sided normal
value (optimistic: the DK t is oversized). IR at 1% (post hoc, tally-4's yardstick): mean
planted t shift over sqrt(years). r50 / r80: smallest r with 50% / 80% power (interpolated).
Class (card): realistic = power at r 1% >= 50%; large only = power at r 4% < 80%; else moderate.

"""


def plain_reason(why: str) -> str:
    """A skip reason without machine paths, in words."""
    if "zc-curve-1" in why and "No such file" in why:
        return (
            "an input file of the zero-curve set was quarantined on 2026-12-08 (its host "
            "refuses scripted access: kept, not used), so the gate's code stops"
        )
    if "F-F_Research_Data_Factors" in why and "No such file" in why:
        return (
            "the gate's pinned French factor snapshot (2026-12-07, cloud run) is not in this cache"
        )
    if "zero-size array" in why:
        return "the gate's code stops on the held price bars (empty dose window)"
    if "no constant / market dummies" in why:
        return "design with year fixed effects (two-way), not a one-dose panel the adapter can hold"
    if "statistic not dk_fit / ols_dk" in why:
        return ("own statistic (HC1 OLS, own Newey-West or event-window test), not the shared DK / "
                "NW fit the capture wraps; not adapted in this lane")  # fmt: skip
    return str(why).replace(str(Path.home()), "~")


def write_results() -> str:  # pragma: no cover - needs the cache
    rows, skipped = report()
    skipped = [(g, lane, plain_reason(w)) for g, lane, w in skipped]
    n = len(rows)
    cls = {
        c: [g["gid"] for g in rows if g["class"] == c]
        for c in ("realistic", "moderate", "large only")
    }
    exp = [sum(g["main"][i] for g in rows) for i in range(len(R_GRID))]
    used = [g for g in rows if g["gid"] not in NOT_USED]
    med_all = statistics.median(g["main"][2] for g in rows)
    med_used = statistics.median(g["main"][2] for g in used)
    exp_used = sum(g["main"][2] for g in used)
    nb = sum(1 for g in rows if g["main_rule"] == "b")
    kop = [g for g in KILL_ONLY_PASSES if any(r["gid"] == g for r in rows)]
    tal = [(g["gid"], g["d"][2] if g["d"] else math.nan, TALLY_D1[g["gid"]]) for g in rows
           if g["gid"] in TALLY_D1]  # fmt: skip
    md = [
        HEADER,
        f"## Table ({n} gates re-run; {nb} with the full rule (b), {n - nb} rule (a) only)",
        "",
        table_md(rows),
        "",
        "## Summary",
        "",
        f"- Realistic ({len(cls['realistic'])}): {', '.join(cls['realistic'])}.",
        f"- Moderate ({len(cls['moderate'])}): {', '.join(cls['moderate'])}.",
        f"- Large only ({len(cls['large only'])}): {', '.join(cls['large only'])}.",
        "- Expected number of gate passes (sum of the main-rule power over the re-run gates) if",
        "  every one had the same true effect: "
        + ", ".join(f"r {100 * r:g}%: {e:.1f}" for r, e in zip(R_GRID, exp, strict=True))
        + ".",
        f"- Observed among these {n}: {len(kop)} kill-only passes ({', '.join(kop)}), all later",
        "  killed by a replication or the next condition; zero real passes.",
        *[f"- **{g} not used**: {why}." for g, why in NOT_USED.items()],
        "- The counts, classes and sums above still include the not-used rows; without them the",
        f"  median main-rule power at r 1% is {pct(med_used)}% (with: {pct(med_all)}%) and the",
        f"  expected passes at r 1% {exp_used:.1f} (with: {exp[2]:.1f}); no reading changes.",
        "",
        "## Check 2: rule (d) power at r 1% against the tally lanes (%)",
        "",
        "| Gate | this lane | tally lane |",
        "|---|---:|---:|",
        *[f"| {g} | {pct(a) if math.isfinite(a) else '-'} | {b:.1f} |" for g, a, b in tal],
        "",
        "## Not re-run here, and why",
        "",
        "| Gate | lane | reason |",
        "|---|---|---|",
        *[f"| {g} | {lane} | {why} |" for g, lane, why in skipped],
        "",
    ]
    text = "\n".join(md)
    (RESULTS / "gate-power.md").write_text(text)
    js = {"gates": rows, "skipped": skipped, "expected_passes": exp, "r_grid": list(R_GRID)}
    (RESULTS / "gate-power.json").write_text(json.dumps(js, indent=1, default=str))
    return text


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "check":
        print(check())
    elif argv[0] == "run":
        run(argv[1], argv[2])
    elif argv[0] == "report":
        print(write_results()[:3000])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
