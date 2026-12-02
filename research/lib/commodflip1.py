"""commod-flip-1: why the re-entry phase gap flips sign on commodities (COM8) and the commodity
currencies (CCY4), and why the re-entry lean loses on COM8. Descriptive only.
Card: research/cards/commod-flip-1.md. Data, sleeve, phases and books: #276 / #279 unchanged
(`reentrylean1`, `reentrylean1_b`, `results/reentry-placebo-1.json`).

    GRIMSTRADE_DATA=<cache root> uv run --with xlrd python -I research/lib/commodflip1.py run

Writes research/results/commod-flip-1.{md,json}; `rows <stamp>` also prints tries.md rows.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reentrylean1 as rl  # noqa: E402

IDEA = "commod-flip-1"
CCY4 = ("FX-CAD", "FX-AUD", "FX-NZD", "FX-NOK")
FX9 = ("FX-JPY", "FX-GBP", "FX-CHF", "FX-CAD", "FX-AUD", "FX-NZD", "FX-SEK", "FX-NOK", "FX-EUR")
GROUPS = ("COM8", "CCY4", "REST21")
ENERGY = ("PPI-crude", "PPI-natgas", "PPI-coal")
# Kilian (2008) exogenous oil supply disruptions, plus Libya 2011 and Russia 2022 (card)
SHOCKS = ((1956, 11), (1973, 10), (1978, 11), (1980, 10), (1990, 8), (2002, 12), (2003, 3),
          (2011, 2), (2022, 2))  # fmt: skip
AGE_BINS = ("0-6", "6-12", "12-24", "24+")
PEAK_DAYS, JUMP_DAYS, JUMP_Z = 730, 91, 2.0


def group_of(name: str, g: str) -> str:
    if g == "COM8":
        return "COM8"
    if name in CCY4:
        return "CCY4"
    if g in ("P4", "B21"):
        return "REST21"
    return g  # N5: shown only


# --------------------------------------------------------------------------- episodes


def starts_daily(o: np.ndarray, held: np.ndarray) -> list[int]:
    """Step index where each re-entry phase starts (first step on or after the re-entry
    week's Monday), by `rl.daily_window`'s rules."""
    o = o.astype(np.int64)
    wk = (o - 1) // 7
    w0 = int(wk[0])
    nw = int(wk[-1]) - w0 + 1
    inv = np.zeros(nw, dtype=bool)
    inv[(wk - w0)[held]] = True
    first = 0 if (int(o[0]) - 1) % 7 == 0 else 1
    out, flat = [], 0
    for w in range(first, nw):
        if inv[w]:
            if flat >= rl.FLAT_WEEKS:
                out.append(int(np.searchsorted(o, (w0 + w) * 7 + 1)))
            flat = 0
        else:
            flat += 1
    return out


def starts_monthly(held: np.ndarray) -> list[int]:
    out, flat = [], 0
    for t in range(len(held)):
        if held[t]:
            if flat >= rl.FLAT_MONTHS:
                out.append(t)
            flat = 0
        else:
            flat += 1
    return out


def mask_from(o: np.ndarray, starts: Sequence[int], monthly: bool) -> np.ndarray:
    m = np.zeros(len(o), dtype=bool)
    for t in starts:
        if monthly:
            m[t : t + rl.PHASE_MONTHS] = True
        else:
            mon = int(o[t]) - (int(o[t]) - 1) % 7  # the re-entry week's Monday
            m |= (o >= mon) & (o < mon + rl.PHASE_DAYS)
    return m


@dataclass
class Ep:
    """One series' sleeve with its re-entries. ep: index of the most recent re-entry at each
    step (-1 before the first); age in days since it (monthly: months x 30.4375)."""

    name: str
    group: str
    ann: float
    monthly: bool
    o: np.ndarray
    x: np.ndarray
    held: np.ndarray
    window: np.ndarray
    bh: np.ndarray
    starts: list[int]
    ep: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=np.int64))
    age: np.ndarray = field(default_factory=lambda: np.zeros(0))
    spot: np.ndarray | None = None  # FX: spot return of the asset per step
    seg: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=np.int64))


def segment_starts(s: rl.Series, seg_bounds: Sequence[int], monthly: bool) -> list[int]:
    """Re-entry starts of a (possibly concatenated) series, found segment by segment."""
    out: list[int] = []
    for a, b in zip(seg_bounds[:-1], seg_bounds[1:], strict=True):
        h = s.held[a:b]
        st = starts_monthly(h) if monthly else starts_daily(s.o[a:b], h)
        out += [a + t for t in st]
    return out


def make_ep(s: rl.Series, seg_bounds: Sequence[int]) -> Ep:
    monthly = s.ann == 12.0
    st = segment_starts(s, seg_bounds, monthly)
    m = np.zeros(len(s.o), dtype=bool)
    for a, b in zip(seg_bounds[:-1], seg_bounds[1:], strict=True):
        m[a:b] = mask_from(s.o[a:b], [t - a for t in st if a <= t < b], monthly)
    assert (m == s.window).all(), f"{s.name}: phase mask not reproduced"
    assert len(st) == s.reentries, f"{s.name}: re-entry count not reproduced"
    n = len(s.o)
    ep = np.full(n, -1, dtype=np.int64)
    seg = np.zeros(n, dtype=np.int64)
    for k, (a, b) in enumerate(zip(seg_bounds[:-1], seg_bounds[1:], strict=True)):
        seg[a:b] = k
        for i, t in enumerate(st):  # an episode does not run into the next segment
            if a <= t < b:
                ep[t:b] = i
    age = np.full(n, np.nan)
    ok = ep >= 0
    if monthly:
        idx = np.arange(n)
        age[ok] = (idx[ok] - np.array(st)[ep[ok]]) * 30.4375
    else:
        age[ok] = s.o[ok] - s.o[np.array(st)[ep[ok]]]
    return Ep(s.name, s.group, s.ann, monthly, s.o, s.x, s.held, s.window, s.bh, st, ep, age,
              None, seg)  # fmt: skip


# --------------------------------------------------------------------------- loading


def load_eps() -> list[Ep]:
    """#276's test A series (P4 / N5 segments concatenated) with episode data; FX spot."""
    import e4indep1 as ei
    import long_bond
    import pooled2 as p2

    root = long_bond.cache_root()
    out: list[Ep] = []
    for specs, grp in ((ei.PRIMARY, "P4"), (ei.SECONDARY, "N5")):
        by: dict[str, list[rl.Series]] = {}
        for sp in specs:
            for sg in ei.load_segs(root, sp):
                if ei.scored(sg) < ei.MIN_SCORED:
                    continue
                by.setdefault(sp.market, []).append(
                    rl.from_monthly(sp.market, grp, sg.months, np.array(sg.r), sg.gap, ei.COST)
                )
        for parts in by.values():
            bounds = [0, *np.cumsum([len(p.o) for p in parts]).tolist()]
            out.append(make_ep(rl.concat(parts), bounds))
    for spec in p2.load_nonequity():
        cost = p2.COST[spec.cls]
        g = "B21" if spec.group in p2.JUDGED else spec.group
        if spec.freq == "w":
            assert spec.d is not None and spec.px_ret is not None and spec.av is not None
            s = rl.from_daily(spec.name, g, spec.d, spec.px_ret, spec.av, cost)
            e = make_ep(s, [0, len(s.o)])
            if spec.name in FX9:
                assert spec.px_sig is not None
                ps = spec.px_sig
                n0 = len(ps) - len(s.o)
                e.spot = ps[n0:] / ps[n0 - 1 : -1] - 1.0
        else:
            assert spec.months is not None and spec.r_ret is not None
            s = rl.from_monthly(spec.name, g, spec.months, spec.r_ret, spec.gap, cost)
            e = make_ep(s, [0, len(s.o)])
            if spec.name in FX9:
                assert spec.r_sig is not None
                e.spot = np.asarray(spec.r_sig)[len(spec.r_sig) - len(s.o) :]
        out.append(e)
    return out


# --------------------------------------------------------------------------- per-series tests


def sr(v: np.ndarray, ann: float) -> float:
    if len(v) < 3:
        return math.nan
    sd = float(v.std(ddof=1))
    return float(v.mean() / sd * math.sqrt(ann)) if sd > 0 else math.nan


def t1(e: Ep) -> dict[str, float]:
    ph, ot = e.held & e.window, e.held & ~e.window
    mp, mo = float(e.x[ph].mean()), float(e.x[ot].mean())
    sp, so = float(e.x[ph].std(ddof=1)), float(e.x[ot].std(ddof=1))
    a = sr(e.x[ph], e.ann) - sr(e.x[ot], e.ann)
    a_mean = (mp - mo) / so * math.sqrt(e.ann)
    return {"a": a, "a_mean": a_mean, "a_vol": a - a_mean, "log_vol_ratio": math.log(sp / so)}


def t2(e: Ep) -> dict[str, float]:
    inv = e.held & (e.ep >= 0)
    edges = (0.0, 182.0, 365.0, 730.0, math.inf)
    s_all = sr(e.x[inv], e.ann)
    out: dict[str, float] = {"S_all": s_all}
    for k, nm in enumerate(AGE_BINS):
        b = inv & (e.age >= edges[k]) & (e.age < edges[k + 1])
        out[f"S_{nm}"] = sr(e.x[b], e.ann) - s_all
        out[f"n_{nm}"] = float(b.sum())
    out["S_12+"] = sr(e.x[inv & (e.age >= 365.0)], e.ann) - s_all
    whip, runs = [], []
    for t in e.starts:
        seg_end = int(np.flatnonzero(e.seg == e.seg[t])[-1]) + 1
        if e.monthly:
            win = np.arange(t, min(t + rl.PHASE_MONTHS, seg_end))
        else:
            mon = int(e.o[t]) - (int(e.o[t]) - 1) % 7
            win = np.arange(t, seg_end)[e.o[t:seg_end] < mon + rl.PHASE_DAYS]
        # the re-entry week may start with flat days before the first held day
        first_held = t + int(np.argmax(e.held[t:seg_end]))
        w2 = win[win >= first_held]
        whip.append(bool((~e.held[w2]).any()))
        flat = np.flatnonzero(~e.held[first_held:seg_end])
        end = first_held + int(flat[0]) if len(flat) else seg_end - 1
        days = (end - first_held) * 30.4375 if e.monthly else float(e.o[end] - e.o[first_held])
        runs.append(days / 30.4375)
    out["whipsaw"] = float(np.mean(whip))
    out["run_median_m"] = float(np.median(runs))
    return out


def levels_before(e: Ep) -> np.ndarray:
    """Asset level at each step's start (product of bh over earlier steps of its segment)."""
    lv = np.ones(len(e.bh))
    for k in np.unique(e.seg):
        idx = np.flatnonzero(e.seg == k)
        c = np.cumprod(1.0 + e.bh[idx])
        lv[idx] = np.concatenate([[1.0], c[:-1]])
    return lv


def episode_marks(e: Ep) -> dict[str, np.ndarray]:
    """Per re-entry: run-up u, recovery f, jump score j, re-entry ordinal."""
    lv = levels_before(e)
    asd = float(e.bh.std(ddof=1) * math.sqrt(e.ann))
    u, f, j = [], [], []
    for t in e.starts:
        sg = e.seg == e.seg[t]
        if e.monthly:
            lo = max(int(np.flatnonzero(sg)[0]), t - 24)
            j0 = max(int(np.flatnonzero(sg)[0]), t - 3)
        else:
            sidx = np.flatnonzero(sg)
            lo = int(sidx[np.searchsorted(e.o[sidx], e.o[t] - PEAK_DAYS)])
            j0 = int(sidx[np.searchsorted(e.o[sidx], e.o[t] - JUMP_DAYS)])
        seg_lv = lv[lo : t + 1]
        pk = lo + int(np.argmax(seg_lv))
        tr = pk + int(np.argmin(lv[pk : t + 1]))
        L_re, L_pk, L_tr = lv[t], lv[pk], lv[tr]
        u.append(math.log(L_re / L_tr) / asd)
        f.append((L_re - L_tr) / (L_pk - L_tr) if L_pk > L_tr else math.nan)
        j.append(math.log(L_re / lv[j0]) / (asd * math.sqrt(0.25)))
    return {"u": np.array(u), "f": np.array(f), "j": np.array(j),
            "o": e.o[np.array(e.starts, dtype=np.int64)]}  # fmt: skip


def g_of(e: Ep, keep: np.ndarray) -> float:
    """(mean sleeve return on phase invested steps of the kept re-entries - other invested
    mean) / invested sd x sqrt(ann); nan if no kept phase step."""
    inv = e.held
    sd = float(e.x[inv].std(ddof=1))
    mo = float(e.x[inv & ~e.window].mean())
    ph = inv & e.window & (e.ep >= 0)
    sel = ph.copy()
    sel[ph] = keep[e.ep[ph]]
    if sel.sum() == 0:
        return math.nan
    return (float(e.x[sel].mean()) - mo) / sd * math.sqrt(e.ann)


def t34(e: Ep) -> dict[str, float]:
    mk = episode_marks(e)
    n = len(e.starts)
    allk = np.ones(n, dtype=bool)
    u = mk["u"]
    hi = u > np.median(u)
    jump = mk["j"] >= JUMP_Z
    out = {
        "g_raw": g_of(e, allk),
        "u_mean": float(u.mean()),
        "f_mean": float(np.nanmean(mk["f"])),
        "g_hi": g_of(e, hi),
        "g_lo": g_of(e, ~hi),
        "jump_share": float(jump.mean()),
        "n_jump": float(jump.sum()),
        "g_jump": g_of(e, jump) if jump.any() else math.nan,
        "g_nonjump": g_of(e, ~jump) if (~jump).any() else math.nan,
    }
    out["hi_minus_lo"] = out["g_hi"] - out["g_lo"]
    out["jump_minus_non"] = out["g_jump"] - out["g_nonjump"]
    if e.name in ENERGY:
        sh = np.array([date(y, m, 1).toordinal() for y, m in SHOCKS])
        dt = mk["o"][:, None] - sh[None, :]
        near = ((dt >= 0) & (dt < 365)).any(axis=1)
        out["n_shock"] = float(near.sum())
        out["g_shock"] = g_of(e, near) if near.any() else math.nan
        out["g_noshock"] = g_of(e, ~near) if (~near).any() else math.nan
        out["shock_dates"] = ";".join(  # type: ignore[assignment]
            date.fromordinal(int(v)).isoformat()[:7] for v in mk["o"][near]
        )
    return out


def t5(e: Ep) -> dict[str, float]:
    assert e.spot is not None
    inv = e.held
    sd = float(e.x[inv].std(ddof=1))
    tot = e.bh  # excess return of the asset per step
    carry = (1.0 + tot) / (1.0 + e.spot) - 1.0
    ph, ot = inv & e.window, inv & ~e.window
    k = math.sqrt(e.ann) / sd

    def gap(v: np.ndarray) -> float:
        return (float(v[ph].mean()) - float(v[ot].mean())) * k

    return {
        "g_raw": (float(e.x[ph].mean()) - float(e.x[ot].mean())) * k,
        "g_spot": gap(e.spot),
        "g_carry": gap(carry),
        "carry_ann_phase": float(carry[ph].mean() * e.ann),
        "carry_ann_other": float(carry[ot].mean() * e.ann),
    }


# --------------------------------------------------------------------------- part B


def t89() -> dict[str, dict[str, float]]:
    """T8 (vol forecastability, return per risk by sigma tercile) and T9 (override in the
    phase), per series, from #276's test-B sleeves and the plain rule-X 0.66 book."""
    import reentrylean1_b as rb

    out: dict[str, dict[str, float]] = {}
    for parts in rb.load():
        sig_l, R_l, ph_l, ov_l = [], [], [], []
        for p in parts:
            kx = rb.k_rule_x(p.o, p.reset, p.sigma, rb.TARGET)
            _, sh = rb.book(p, kx, False)
            rs = np.flatnonzero(p.reset)
            ends = [*rs[1:], len(p.x)]
            for t, t1_ in zip(rs, ends, strict=True):
                if not (p.g[t] > 0):
                    continue
                R = float(np.prod(1.0 + p.x[t:t1_]) - 1.0)
                sg = p.sigma[t]
                R_l.append(R)
                sig_l.append(sg)
                ph_l.append(bool(p.window[t]))
                ov_l.append(1.0 - float(sh[t]))
        sig, R = np.array(sig_l), np.array(R_l)
        ph, ov = np.array(ph_l), np.array(ov_l)
        ok = np.isfinite(sig) & (sig > 0)
        row: dict[str, float] = {}
        rs_ = _spearman(sig[ok], np.abs(R[ok]))
        row["rho"] = rs_
        q = np.quantile(sig[ok], [1 / 3, 2 / 3])
        lo, hi = R[ok][sig[ok] <= q[0]], R[ok][sig[ok] > q[1]]
        row["tercile_gap"] = sr(lo, 12.0) - sr(hi, 12.0)
        row["vol_hi_over_lo"] = float(hi.std(ddof=1) / lo.std(ddof=1))
        row["override_phase"] = float(ov[ph].mean()) if ph.any() else math.nan
        row["override_other"] = float(ov[~ph].mean())
        row["phase_vol_ratio"] = float(R[ph].std(ddof=1) / R[~ph].std(ddof=1))
        row["n_resets"] = float(len(R))
        out[parts[0].name] = row
    return out


def _spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra = np.argsort(np.argsort(a)).astype(float)
    rb_ = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb_)[0, 1])


def t7() -> dict[str, dict[str, float]]:
    per = json.loads((rl.RESEARCH / "results" / "reentry-placebo-1.json").read_text())["per"]
    out = {}
    for nm, r in per.items():
        out[nm] = {
            "d66": r["d66"],
            "exposure": r["d66"] - r["G_RE"],
            "G_RE": r["G_RE"],
            "G_RND": r["G_RND"],
            "Q_RND": r["Q_RND"],
            "G_DEP": r["G_DEP"],
        }
    return out


# --------------------------------------------------------------------------- aggregation


def welch(a: Sequence[float], b: Sequence[float]) -> dict[str, float]:
    x = np.array([v for v in a if math.isfinite(v)])
    y = np.array([v for v in b if math.isfinite(v)])
    d = float(x.mean() - y.mean())
    se = math.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
    return {"g": float(x.mean()), "rest": float(y.mean()), "diff": d, "se": se,
            "t": d / se if se > 0 else math.nan, "n": float(len(x))}  # fmt: skip


def one_sample(v: Sequence[float]) -> dict[str, float]:
    x = np.array([u for u in v if math.isfinite(u)])
    se = float(x.std(ddof=1) / math.sqrt(len(x)))
    return {"mean": float(x.mean()), "se": se, "t": float(x.mean()) / se, "n": float(len(x))}


def corr(a: Sequence[float], b: Sequence[float]) -> float:
    x, y = np.array(a), np.array(b)
    ok = np.isfinite(x) & np.isfinite(y)
    return float(np.corrcoef(x[ok], y[ok])[0, 1])


def run() -> dict[str, Any]:
    eps = load_eps()
    per: dict[str, dict[str, Any]] = {}
    for e in eps:
        row: dict[str, Any] = {"group": group_of(e.name, e.group), "reentries": len(e.starts)}
        row.update(t1(e))
        row.update(t2(e))
        row.update(t34(e))
        if e.spot is not None:
            row["t5"] = t5(e)
        per[e.name] = row
    # reproduction: a and g_raw against #276's results
    a276 = json.loads((rl.RESEARCH / "results" / "reentry-lean-1.json").read_text())["per"]
    for nm, r in per.items():
        assert abs(r["a"] - a276[nm]["a"]) < 1e-9, (nm, r["a"], a276[nm]["a"])
        assert abs(r["g_raw"] - a276[nm]["g_raw"]) < 1e-9, (nm, r["g_raw"], a276[nm]["g_raw"])
    b = t89()
    c = t7()
    for nm in per:
        per[nm].update(b[nm])
        per[nm].update(c[nm])
    return {"per": per, "summary": summarise(per)}


def members(per: dict[str, Any], g: str) -> list[str]:
    return [n for n, r in per.items() if r["group"] == g]


def summarise(per: dict[str, Any]) -> dict[str, Any]:
    rest = members(per, "REST21")
    core = [n for n, r in per.items() if r["group"] in GROUPS]
    S: dict[str, Any] = {}
    keys = ("a", "a_mean", "a_vol", "log_vol_ratio", "S_0-6", "S_6-12", "S_12-24", "S_24+",
            "S_12+", "whipsaw", "run_median_m", "g_raw", "u_mean", "f_mean", "g_hi", "g_lo",
            "jump_share", "g_jump", "g_nonjump", "rho", "tercile_gap", "vol_hi_over_lo",
            "override_phase", "override_other", "phase_vol_ratio", "d66", "exposure", "G_RE",
            "G_RND", "Q_RND", "G_DEP")  # fmt: skip
    for g in ("COM8", "CCY4"):
        mem = members(per, g)
        S[g] = {k: welch([per[n][k] for n in mem], [per[n][k] for n in rest]) for k in keys}
    S["REST21_means"] = {k: float(np.nanmean([per[n][k] for n in rest])) for k in keys}
    S["pooled33"] = {
        "hi_minus_lo": one_sample([per[n]["hi_minus_lo"] for n in core]),
        "jump_minus_non": one_sample([per[n]["jump_minus_non"] for n in core]),
    }
    S["corr33"] = {
        "d66~G_RND": corr([per[n]["d66"] for n in core], [per[n]["G_RND"] for n in core]),
        "d66~a": corr([per[n]["d66"] for n in core], [per[n]["a"] for n in core]),
        "rho~G_RND": corr([per[n]["rho"] for n in core], [per[n]["G_RND"] for n in core]),
        "tercile_gap~G_RND": corr(
            [per[n]["tercile_gap"] for n in core], [per[n]["G_RND"] for n in core]
        ),
    }
    fx = [n for n in per if "t5" in per[n]]
    S["t5"] = {
        g: {k: float(np.mean([per[n]["t5"][k] for n in fx if per[n]["group"] == g]))
            for k in ("g_raw", "g_spot", "g_carry", "carry_ann_phase", "carry_ann_other")}
        for g in ("CCY4", "REST21")
    }  # fmt: skip
    S["labels"] = labels(S)
    return S


def halfway(g_new: float, g_old: float, g_rest: float) -> bool:
    return (g_new - g_old) >= (g_rest - g_old) / 2


def labels(S: dict[str, Any]) -> dict[str, dict[str, str]]:
    L: dict[str, dict[str, str]] = {}
    gr = S["REST21_means"]["g_raw"]
    p33 = S["pooled33"]
    for g in ("COM8", "CCY4"):
        s = S[g]
        lab: dict[str, str] = {}
        c1 = [s["a_vol"]["g"] < 0, abs(s["a_vol"]["g"]) >= abs(s["a"]["g"]) / 2,
              s["log_vol_ratio"]["t"] >= 2]  # fmt: skip
        lab["T1 spike vol"] = _lab(c1)
        late = s["S_12+"]
        early = s["S_0-6"]
        if late["t"] >= 2 and abs(late["diff"]) > abs(early["diff"]):
            t2l = "supports late trends stronger"
        elif early["t"] <= -2 and abs(early["diff"]) > abs(late["diff"]):
            t2l = "supports re-entries weaker"
        else:
            t2l = "not supported (neither side t >= 2 and larger)"
        if s["whipsaw"]["t"] >= 2:
            t2l += "; false re-entries more common"
        lab["T2 trend age"] = t2l
        c3 = [s["u_mean"]["t"] >= 2, p33["hi_minus_lo"]["t"] <= -2]
        lab["T3 V-shape"] = _lab(c3) + (
            "; low-u only moves the gap halfway"
            if halfway(s["g_lo"]["g"], s["g_raw"]["g"], gr)
            else "; low-u only does not move the gap halfway"
        )
        c4 = [s["jump_share"]["t"] >= 2, p33["jump_minus_non"]["t"] <= -2,
              halfway(s["g_nonjump"]["g"], s["g_raw"]["g"], gr)]  # fmt: skip
        lab["T4 jump"] = _lab(c4)
        if g == "CCY4":
            t5_ = S["t5"]["CCY4"]
            lab["T5 carry"] = (
                "supports"
                if t5_["g_carry"] < 0 and abs(t5_["g_carry"]) >= abs(t5_["g_raw"]) / 2
                else "not supported (spot carries the gap)"
            )
        d, rnd = s["d66"]["g"], s["G_RND"]["g"]
        if g == "COM8":
            lab["T7 own-vol timing (QB)"] = (
                "supports" if rnd < 0 and abs(rnd) >= abs(d) / 2 and d < 0 else "not supported"
            )
        else:
            lab["T7 less own-vol (QC)"] = (
                "supports" if rnd > 0 and rnd >= d / 2 and d > 0 else "not supported"
            )
        c8a = s["rho"]["t"] >= 2 or s["tercile_gap"]["t"] >= 2
        c8b = s["rho"]["t"] <= -2 or s["tercile_gap"]["t"] <= -2
        cr = S["corr33"]
        c8c = cr["rho~G_RND"] <= -0.3 or cr["tercile_gap~G_RND"] <= -0.3
        lab["T8 vol forecastability"] = _lab([c8a if g == "COM8" else c8b, c8c])
        c9 = [s["override_phase"]["t"] >= 2, s["phase_vol_ratio"]["t"] >= 2]
        lab["T9 override where vol is high"] = _lab(c9)
        L[g] = lab
    return L


def _lab(conds: Sequence[bool]) -> str:
    k = sum(bool(c) for c in conds)
    if k == len(conds):
        return "supports"
    return "not supported" if k == 0 else f"mixed ({k} of {len(conds)} conditions)"


# --------------------------------------------------------------------------- report


def f(v: float, p: int = 3) -> str:
    return "nan" if not math.isfinite(v) else f"{v:+.{p}f}"


def write(res: dict[str, Any]) -> str:
    S, per = res["summary"], res["per"]
    L = [
        "# commod-flip-1 results (generated by `research/lib/commodflip1.py run`; do not edit)",
        "",
        "All cells carded (research/cards/commod-flip-1.md) unless marked post hoc in the record.",
        "Contrast: group mean minus REST21 mean (P4 + B21 without CCY4), Welch SE across series",
        "(series as units; ignores shared calendars). Reproduction: a and g_raw equal #276's on",
        "every series to 1e-9.",
        "",
        "## Labels (card's reading rules)",
        "",
        "| Test | COM8 | CCY4 |",
        "|---|---|---|",
    ]
    tests = sorted(set(S["labels"]["COM8"]) | set(S["labels"]["CCY4"]))
    for t in tests:
        L.append(f"| {t} | {S['labels']['COM8'].get(t, '-')} | {S['labels']['CCY4'].get(t, '-')} |")
    L += ["", "## Group contrasts", ""]
    L += ["| Marker | COM8 (diff, t) | CCY4 (diff, t) | REST21 mean |", "|---|---|---|---:|"]
    for k in S["COM8"]:
        c, d = S["COM8"][k], S["CCY4"][k]
        L.append(
            f"| {k} | {f(c['g'])} ({f(c['diff'])}, t {f(c['t'], 2)}) | {f(d['g'])} "
            f"({f(d['diff'])}, t {f(d['t'], 2)}) | {f(S['REST21_means'][k])} |"
        )
    p = S["pooled33"]
    L += [
        "",
        "## Pooled over the 33 series (COM8 + CCY4 + REST21)",
        "",
        f"- T3 g_hi - g_lo (high minus low run-up): mean {f(p['hi_minus_lo']['mean'])} "
        f"(SE {p['hi_minus_lo']['se']:.3f}, t {f(p['hi_minus_lo']['t'], 2)}, "
        f"n {p['hi_minus_lo']['n']:.0f})",
        f"- T4 g_jump - g_nonjump: mean {f(p['jump_minus_non']['mean'])} "
        f"(SE {p['jump_minus_non']['se']:.3f}, t {f(p['jump_minus_non']['t'], 2)}, "
        f"n {p['jump_minus_non']['n']:.0f})",
        "- Correlations over 33: " + ", ".join(f"{k} {f(v, 2)}" for k, v in S["corr33"].items()),
        "",
        "## T5 FX carry split (g form, group means of FX series)",
        "",
        "| Group | g_raw | spot part | carry part | carry p.a. phase / other |",
        "|---|---:|---:|---:|---|",
    ]
    for g, t in S["t5"].items():
        L.append(
            f"| {g} (FX) | {f(t['g_raw'])} | {f(t['g_spot'])} | {f(t['g_carry'])} | "
            f"{t['carry_ann_phase']:+.2%} / {t['carry_ann_other']:+.2%} |"
        )
    L += [
        "",
        "## Series",
        "",
        "| Series | Grp | a | a_vol | S 0-6 | S 12+ | whip | run m | u | f | g hi / lo | jump sh "
        "| g jump / non | rho | terc gap | ovr ph / ot | ph vol | d66 | G_RND | Q_RND |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---:|---:|---|---:|---:|"
        "---:|---:|",
    ]
    for nm, r in per.items():
        L.append(
            f"| {nm} | {r['group']} | {f(r['a'], 2)} | {f(r['a_vol'], 2)} | {f(r['S_0-6'], 2)} | "
            f"{f(r['S_12+'], 2)} | {r['whipsaw']:.2f} | {r['run_median_m']:.0f} | "
            f"{r['u_mean']:.2f} | {r['f_mean']:.2f} | {f(r['g_hi'], 2)} / {f(r['g_lo'], 2)} | "
            f"{r['jump_share']:.2f} | {f(r['g_jump'], 2)} / {f(r['g_nonjump'], 2)} | "
            f"{f(r['rho'], 2)} | {f(r['tercile_gap'], 2)} | {r['override_phase']:.2f} / "
            f"{r['override_other']:.2f} | {r['phase_vol_ratio']:.2f} | {f(r['d66'])} | "
            f"{f(r['G_RND'])} | {f(r['Q_RND'])} |"
        )
    L += ["", "## Energy re-entries within 12 months after a dated oil supply shock (shown)", ""]
    L += ["| Series | n shock / all | dates | g shock | g other |", "|---|---|---|---:|---:|"]
    for nm in ENERGY:
        r = per[nm]
        L.append(
            f"| {nm} | {r['n_shock']:.0f} / {r['reentries']} | {r.get('shock_dates', '')} | "
            f"{f(r['g_shock'], 2)} | {f(r['g_noshock'], 2)} |"
        )
    text = "\n".join(L) + "\n"
    (rl.RESEARCH / "results" / f"{IDEA}.md").write_text(text)
    (rl.RESEARCH / "results" / f"{IDEA}.json").write_text(json.dumps(res, indent=1) + "\n")
    return text


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("run", "dry"):
        if sys.argv[1] == "dry":  # plumbing only: loads, reproduces windows, prints no statistic
            es = load_eps()
            print(len(es), "series loaded; windows reproduced")
            for e in es:
                assert len(e.starts) == len(set(e.starts))
        else:
            print(write(run()))
