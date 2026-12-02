"""kfair-1: how much an in-sample constant k flatters own-vol books and their comparisons (a
methods check). Card: research/cards/kfair-1.md.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/kfair1.py [--log]

Rule C (one constant k per book solved over the scored window, as the lanes ran it) against rule
X (k re-solved at the first step of each calendar month from the book's own past sigmas, one
year of warm-up at the target share). `expanding_k_x` is the only new rule; it works on calendar
grids and on session arrays. Everything else (frames, forecasts, overlays, windows, measures,
kill and pass rules, pooled bootstraps) is imported from `fastcap1.py`, `reshare1.py`,
`conformal1.py`, `volreset1.py`, `fastcap_stocks1.py`, `pooled1.py` and `pooled1_core.py`, none
edited. Writes research/results/kfair-1.md (+ .json); `--log` appends the card's rows to
research/tries.md (first run only). Nothing after 2025-10-31 is read.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import reshare1 as rs  # noqa: E402

IDEA = "kfair-1"
WARM_DAYS = 365  # calendar days of the book's own finite sigma before its first k
T66 = rs.T  # 0.66: reshare-1, vol-reset-1, fastcap-stocks-1
T70 = fc.TARGET  # 0.70: fastcap-1's fast books
DRAWS, BLOCK, SEED = fc.DRAWS, fc.BLOCK, fc.SEED
RESEARCH = Path(__file__).resolve().parents[1]
US_A = (date(1930, 7, 1), date(1993, 12, 31))
SIX = (date(1997, 2, 1), fc.LAST)


# --- rule X ---


def month_start(ords: np.ndarray) -> np.ndarray:
    """True at the first step of each calendar month in a sorted array of day ordinals (and at
    step 0)."""
    ym = np.array(
        [(date.fromordinal(int(o)).year * 12 + date.fromordinal(int(o)).month) for o in ords]
    )
    out = np.ones(len(ords), dtype=bool)
    out[1:] = ym[1:] != ym[:-1]
    return out


def expanding_k_x(
    ords: np.ndarray, sigma: np.ndarray, target: float, warm_days: int = WARM_DAYS
) -> np.ndarray:
    """Rule X: k per step, re-solved at the first step of each month with fastcap-1's `solve_k`
    on every finite, positive sigma at earlier steps; nan until the re-solve date is at least
    `warm_days` after the first finite sigma; held between re-solves."""
    ok = np.isfinite(sigma) & (sigma > 0)
    vals = sigma[ok]
    before = np.concatenate([[0], np.cumsum(ok)[:-1]])  # finite sigmas at steps < i
    first = np.flatnonzero(ok)
    k = np.full(len(ords), np.nan)
    if len(first) == 0:
        return k
    f0 = int(ords[first[0]])
    cur = math.nan
    ms = month_start(ords)
    for i in range(len(ords)):
        if ms[i] and before[i] > 0 and int(ords[i]) - f0 >= warm_days:
            cur = fc.solve_k(vals[: before[i]], target)
        k[i] = cur
    return k


def x_share(k: np.ndarray, sigma: np.ndarray, target: float) -> np.ndarray:
    """min(1, k / sigma); `target` where k is not yet solved; nan where sigma is missing."""
    good = np.isfinite(sigma) & (sigma > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = np.where(np.isfinite(k), np.minimum(1.0, k / sigma), target)
    out: np.ndarray = np.where(good, s, np.nan)
    return out


def ords_of(days: Sequence[date]) -> np.ndarray:
    return np.array([d.toordinal() for d in days], dtype=np.int64)


# --- bootstrap of Sharpe combinations ---


def boot_combos(
    series: dict[str, np.ndarray],
    combos: dict[str, dict[str, float]],
    draws: int = DRAWS,
    block: float = BLOCK,
    seed: int = SEED,
) -> dict[str, dict[str, float]]:
    """Point value and SE (sd over paired stationary-bootstrap draws, fastcap-1's draws) of
    linear combinations of Sharpe ratios, e.g. {"flat": {"aC": 1, "bC": -1, "aX": -1, "bX": 1}}.
    With one combo {a: 1, b: -1} this is fastcap-1's `sharpe_diff` (same draws, same SE)."""
    names = list(series)
    n = len(next(iter(series.values())))
    rng = np.random.default_rng(seed)
    sh = np.empty((draws, len(names)))
    for r in range(draws):
        i = fc.stationary_idx(n, block, rng)
        sh[r] = [fc.sharpe(series[x][i]) for x in names]
    point = np.array([fc.sharpe(series[x]) for x in names])
    out = {}
    for c, w in combos.items():
        wv = np.array([w.get(x, 0.0) for x in names])
        dr = sh @ wv
        out[c] = {"d": float(point @ wv), "se": float(dr.std(ddof=1))}
    return out


def pair_combos(a_c: str, b_c: str, a_x: str, b_x: str) -> dict[str, dict[str, float]]:
    """d under C, d under X, and their gap (C minus X: the flattery of the difference)."""
    flat: dict[str, float] = {}
    for name, w in ((a_c, 1.0), (b_c, -1.0), (a_x, -1.0), (b_x, 1.0)):
        flat[name] = flat.get(name, 0.0) + w  # a book shared by both rules cancels
    return {"dC": {a_c: 1, b_c: -1}, "dX": {a_x: 1, b_x: -1}, "flat": flat}


# --- frames: fastcap-1, reshare-1, vol-reset-1 on the six and US-A ---


def frame_books(
    fr: fc.Frame, win: tuple[date, date], with_range: bool
) -> tuple[dict[str, fc.Book], dict[str, float]]:
    """Every rule-C book the lanes ran (rebuilt) and its rule-X counterpart on one frame."""
    import volreset1 as vr

    days = fr.days
    o = ords_of(days)
    sl = fr.sl(*win)
    every = np.ones(len(days), dtype=bool)
    wk = np.array([d.weekday() < 5 for d in days])
    masks = vr.day_masks(days)
    ss, sf = fr.sig52, fr.fast["ewma10"]
    fcs = {"ewma10": sf} | ({"range10": fr.fast["range10"]} if with_range else {})

    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(fr.ex, fr.gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

    b: dict[str, fc.Book] = {}
    k: dict[str, float] = {}
    # fastcap-1: fast books X at 0.70 (the lane's own), twin C matched to their share
    for f, sig in fcs.items():
        name = f"fc-{f}"
        kx = fc.expanding_k(days, sig, every)  # fastcap-1's own k (= expanding_k_x at 0.70)
        b[f"{name} X70"] = fc.overlay(
            fr.ex, fr.gross, fc.plan(sig, kx, every, fc.LAG), fc.BAND, fc.COST
        )
        sh = float(b[f"{name} X70"].share[sl].mean())

        def build(kk: float) -> fc.Book:
            return fc.overlay(
                fr.ex, fr.gross, fc.plan(ss, kk, every, fc.LAG, None), fc.BAND, fc.COST
            )

        k[f"slow@{name} C"], b[f"slow@{name} C"] = fc.match_k(build, sl, sh)
        b[f"{name} C66"] = rs.match(lambda kk, sig=sig: ov(rs.share(kk, sig)), sl)[1]
        b[f"{name} X66"] = ov(x_share(expanding_k_x(o, sig, T66), sig, T66))
    kxs70 = expanding_k_x(o, ss, T70)
    b["slow X70"] = ov(x_share(kxs70, ss, T70))
    # reshare-1: all C at 0.66 (rs-42 a C scale on both k's) against all X at 0.66
    ks, b["slow-d C66"] = rs.match(lambda kk: ov(rs.share(kk, ss)), sl)
    kf = rs.match(lambda kk: ov(rs.share(kk, sf)), sl)[0]
    k["slow-d C66"], k["fc-ewma10 C66"] = ks, kf

    def build_rs(c: float) -> fc.Book:
        return ov(
            rs.reshare_targets(rs.share(c * kf, sf), rs.share(c * ks, ss), wk, rs.N_MAIN).target
        )

    k["rs-42 C66 scale"], b["rs-42 C66"] = rs.match(build_rs, sl)
    kxs, kxf = expanding_k_x(o, ss, T66), expanding_k_x(o, sf, T66)
    b["slow-d X66"] = ov(x_share(kxs, ss, T66))
    b["rs-42 X66"] = ov(
        rs.reshare_targets(x_share(kxf, sf, T66), x_share(kxs, ss, T66), wk, rs.N_MAIN).target
    )
    # vol-reset-1: weekly and monthly resets (daily = slow-d), C and X at 0.66
    for f in ("w", "m"):
        k[f"ov-{f} C66"], b[f"ov-{f} C66"] = vr.matched(
            fr.ex, fr.gross, ss, masks[f], sl, fc.BAND, fc.COST
        )
        b[f"ov-{f} X66"] = vr.book(fr.ex, fr.gross, ss, kxs, masks[f], fc.BAND, fc.COST, T66)
    return b, k


def frame_pairs(with_range: bool) -> dict[str, tuple[tuple[str, str], tuple[str, str]]]:
    """Lane pair -> ((book, twin) as the lane ran it, (book, twin) under X)."""
    fs = ["ewma10"] + (["range10"] if with_range else [])
    out = {}
    for f in fs:
        out[f"fastcap-1 fc-{f}"] = ((f"fc-{f} X70", f"slow@fc-{f} C"), (f"fc-{f} X70", "slow X70"))
    out["fastcap-1 fc-ewma10, all C (review run)"] = (
        ("fc-ewma10 C66", "slow-d C66"),
        ("fc-ewma10 X66", "slow-d X66"),
    )
    out["reshare-1 rs-42"] = (("rs-42 C66", "slow-d C66"), ("rs-42 X66", "slow-d X66"))
    out["reshare-1 fc-ewma10"] = (("fc-ewma10 C66", "slow-d C66"), ("fc-ewma10 X66", "slow-d X66"))
    out["vol-reset-1 ov-d - ov-m"] = (("slow-d C66", "ov-m C66"), ("slow-d X66", "ov-m X66"))
    out["vol-reset-1 ov-w - ov-m"] = (("ov-w C66", "ov-m C66"), ("ov-w X66", "ov-m X66"))
    return out


OWN = (  # (a): book type -> (C book, X book) at the same target
    ("slow-d (sigma52 daily)", "slow-d C66", "slow-d X66"),
    ("ov-w (sigma52 weekly)", "ov-w C66", "ov-w X66"),
    ("ov-m (sigma52 monthly)", "ov-m C66", "ov-m X66"),
    ("fc-ewma10", "fc-ewma10 C66", "fc-ewma10 X66"),
    ("fc-range10", "fc-range10 C66", "fc-range10 X66"),
    ("rs-42", "rs-42 C66", "rs-42 X66"),
    ("sigma52 daily, fastcap-1's twin", "slow@fc-ewma10 C", "slow X70"),
)


def run_frame(
    fr: fc.Frame,
    key: str,
    win: tuple[date, date],
    deciding: Sequence[fc.Window],
    shown: Sequence[fc.Window],
    with_range: bool,
) -> dict[str, object]:
    books, k = frame_books(fr, win, with_range)
    calm = fc.calm_mask(fr, win, list(deciding) + list(shown))
    m = {n: fc.measures(fr, b, win, deciding, shown, calm) for n, b in books.items()}
    for v in m.values():
        v.pop("windows")
        v["loss_per_share"] = float(v["crash_loss"]) / float(v["share"])  # type: ignore[arg-type]
    sl = fr.sl(*win)
    e = {n: b.ex[sl] for n, b in books.items()}
    combos: dict[str, dict[str, float]] = {}
    pairs = frame_pairs(with_range)
    for lane, ((ac, bc), (ax, bx)) in pairs.items():
        for c, w in pair_combos(ac, bc, ax, bx).items():
            combos[f"{lane}|{c}"] = w
    for name, c_book, x_book in OWN:
        if c_book in e and x_book in e:
            combos[f"own {name}"] = {c_book: 1, x_book: -1}
    bt = boot_combos(e, combos)
    kills = {}
    for lane, ((ac, bc), (ax, bx)) in pairs.items():
        if lane.startswith(("fastcap-1", "reshare-1")):
            kills[lane] = {
                "C": fc.verdict(m[ac], m[bc], bt[f"{lane}|dC"]),
                "X": fc.verdict(m[ax], m[bx], bt[f"{lane}|dX"]),
            }
    print(key, "done", flush=True)
    return {
        "win": [str(win[0]), str(win[1])],
        "books": m,
        "boot": bt,
        "kills": kills,
        "k": k,
        "windows": len(deciding),
    }


# --- conformal-1 ---


def conformal_x_plan(
    sigma: Callable[[date], float],
    fridays: Sequence[date],
    kx: dict[date, float],
    target: float,
    lag: int = 1,
) -> dict[date, float | None]:
    """conformal-1's weekly own-vol plan with k by decision day (rule X; `target` in warm-up)."""
    out: dict[date, float | None] = {}
    for d in fridays:
        sg = sigma(d)
        if not (math.isfinite(sg) and sg > 0):
            out[d + timedelta(days=lag)] = None
            continue
        kk = kx[d]
        out[d + timedelta(days=lag)] = min(1.0, kk / sg) if math.isfinite(kk) else target
    return out


def run_conformal(dt: object, key: str, w: tuple[date, date] | None) -> dict[str, object]:
    import conformal1 as cf

    assert isinstance(dt, cf.Data)
    fr = cf.fridays(dt.first, cf.LAST)
    a, g, lag = cf.SETTINGS["aci-main"]
    plan, weeks, _ = cf.conformal_plan(dt.ex, dt.sigma, fr, a, g, cf.CAP, lag)
    ov = cf.ownvol_frozen_plan(dt.sigma, dt.first, cf.LAST)
    s0 = cf.first_common(weeks, ov, dt.sigma)
    win = w if w is not None and w[0] >= s0 else (s0, w[1] if w else cf.LAST)
    aci = cf.overlay(dt.ex, dt.gross, plan, dt.first, cf.LAST)
    sh = cf.mean_share(aci, win)
    kc, twin_c = cf.match_k(dt.ex, dt.gross, dt.sigma, fr, dt.first, win, sh, lag)
    grid = cf.cal_days(dt.first, cf.LAST)
    sig = np.array([dt.sigma(d) for d in grid])
    kx_arr = expanding_k_x(ords_of(grid), sig, sh)
    kx = dict(zip(grid, kx_arr.tolist(), strict=True))
    twin_x = cf.overlay(
        dt.ex, dt.gross, conformal_x_plan(dt.sigma, fr, kx, sh, lag), dt.first, cf.LAST
    )
    books = {"aci-main": aci, "ownvol-w C": twin_c, "ownvol-w X": twin_x}
    m = {n: cf.measures(b, dt.rf, win) for n, b in books.items()}
    e = {n: cf.arr(b.ex, win) for n, b in books.items()}
    combos = {
        "dC": {"aci-main": 1, "ownvol-w C": -1},
        "dX": {"aci-main": 1, "ownvol-w X": -1},
        "flat": {"ownvol-w X": 1, "ownvol-w C": -1},  # dC - dX
        "own ownvol-w (sigma52 weekly)": {"ownvol-w C": 1, "ownvol-w X": -1},
    }
    bt = boot_combos(e, combos)

    def kill(twin: str, d: dict[str, float]) -> dict[str, bool]:
        return {
            "K1": m["aci-main"]["breaches"] > 0.8 * m[twin]["breaches"],
            "K2": m["aci-main"]["mdd"] > m[twin]["mdd"] - 0.01,
            "K3": d["d"] / d["se"] < -1,
        }

    print(key, "done", flush=True)
    return {
        "win": [str(win[0]), str(win[1])],
        "target": sh,
        "k_c": kc,
        "books": m,
        "boot": bt,
        "kills": {"C": kill("ownvol-w C", bt["dC"]), "X": kill("ownvol-w X", bt["dX"])},
    }


# --- pooled-41 (vol-reset-1's P2) on session data ---


def pooled41() -> dict[str, object]:
    import pooled1 as p1
    import pooled1_core as pc
    import volreset1 as vr

    rules = ["ov-m C66", "ov-d C66", "ov-w C66", "ov-m X66", "ov-d X66", "ov-w X66"]
    out_m: list[pc.Market] = []
    rows = []
    for name, grp, days, px in p1.load_all():
        d = np.array([x.toordinal() for x in days])
        mk = pc.run_market(name, grp, d, px)
        x, g, start = mk.daily["tsmom12"], mk.pos["tsmom12"], mk.start
        sig = vr.session_sigma52(d, x, start)
        s0 = int(np.flatnonzero(np.isfinite(sig))[0]) + fc.LAG
        win = slice(s0, len(d))
        masks = vr.session_masks(d)
        ex = np.where(np.arange(len(d)) >= start, x, 0.0)
        kx = expanding_k_x(d, sig, T66)
        nm = pc.Market(name, grp, d, px, s0)
        st = {}
        for f in ("m", "d", "w"):
            _, bc = vr.matched(ex, g, sig, masks[f], win, fc.BAND, fc.COST)
            bx = vr.book(ex, g, sig, kx, masks[f], fc.BAND, fc.COST, T66)
            for tag, bk in (("C66", bc), ("X66", bx)):
                nm.daily[f"ov-{f} {tag}"] = bk.ex
                _, wr = pc.weekly(d, bk.ex, s0)
                st[f"ov-{f} {tag}"] = {
                    "sharpe": pc.sharpe(wr),
                    "share": float(bk.share[s0:].mean()),
                    "turnover": float(bk.traded[s0:].sum() / ((int(d[-1]) - int(d[s0])) / 365.25)),
                }
        out_m.append(nm)
        rows.append(
            {"name": name, "group": grp, "from": str(date.fromordinal(int(d[s0]))), "stats": st}
        )
    print("pooled-41 books done", flush=True)
    p = pc.panel(out_m, rules)
    sets = {"all": np.ones(len(out_m), bool)}
    bt = pc.bootstrap(p, sets, p1.BLOCK, p1.DRAWS, p1.SEED)
    # bt.d[v] / bt.draws[0, v]: rule v+1 minus ov-m C66, mean over markets
    v = {r: i - 1 for i, r in enumerate(rules)}

    def comb(w: dict[str, float]) -> dict[str, float]:
        pt = sum(c * np.nanmean(bt.d[v[r]]) for r, c in w.items() if v[r] >= 0)
        dr = sum(c * bt.draws[0, v[r]] for r, c in w.items() if v[r] >= 0)
        se = float(np.nanstd(dr, ddof=1))
        return {"D": float(pt), "se": se, "z": float(pt) / se if se > 0 else 0.0}

    con = {
        "ov-d - ov-m|dC": comb({"ov-d C66": 1}),
        "ov-d - ov-m|dX": comb({"ov-d X66": 1, "ov-m X66": -1}),
        "ov-d - ov-m|flat": comb({"ov-d C66": 1, "ov-d X66": -1, "ov-m X66": 1}),
        "ov-w - ov-m|dC": comb({"ov-w C66": 1}),
        "ov-w - ov-m|dX": comb({"ov-w X66": 1, "ov-m X66": -1}),
        "ov-w - ov-m|flat": comb({"ov-w C66": 1, "ov-w X66": -1, "ov-m X66": 1}),
        "own ov-m": comb({"ov-m X66": -1}),
        "own ov-d": comb({"ov-d C66": 1, "ov-d X66": -1}),
        "own ov-w": comb({"ov-w C66": 1, "ov-w X66": -1}),
    }
    pos = {}
    for c in ("ov-d", "ov-w"):
        pos[f"{c} C"] = sum(
            1 for r in rows if r["stats"][f"{c} C66"]["sharpe"] > r["stats"]["ov-m C66"]["sharpe"]
        )  # type: ignore[index]
        pos[f"{c} X"] = sum(
            1 for r in rows if r["stats"][f"{c} X66"]["sharpe"] > r["stats"]["ov-m X66"]["sharpe"]
        )  # type: ignore[index]
    return {"markets": rows, "contrasts": con, "pos": pos, "n": len(rows)}


# --- fastcap-stocks-1's 23 non-US markets ---


def nonus23() -> dict[str, object]:
    import fastcap_stocks1 as fs

    raw = fs.load_sets()
    cm: list[fs.Market] = []
    xm: list[fs.Market] = []
    per = []
    for name, grp, days, px in raw["dev13"] + raw["wide10"]:
        got = fs.market_frame(name, days, px)
        assert got is not None
        fr, level, start = got
        win = fs.scored_window(start, fr.days[-1])
        assert win is not None
        wins = fs.counted(fc.fast_falls(fr.days, level), win)
        bc, kc = fs.build_books(fr, win)
        o = ords_of(fr.days)
        wk = np.array([d.weekday() < 5 for d in fr.days])
        sf, ss = fr.fast["ewma10"], fr.sig52

        def ov(target: np.ndarray, fr: fc.Frame = fr) -> fc.Book:
            return fc.overlay(fr.ex, fr.gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

        shs, shf = (
            x_share(expanding_k_x(o, ss, T66), ss, T66),
            x_share(expanding_k_x(o, sf, T66), sf, T66),
        )
        bx = {
            "slow-d": ov(shs),
            "fc-ewma10": ov(shf),
            "rs-42": ov(rs.reshare_targets(shf, shs, wk, fs.N).target),
        }
        calm = fc.calm_mask(fr, win, wins)
        sl = fr.sl(*win)
        for books, dest in ((bc, cm), (bx, xm)):
            m = {n: fc.measures(fr, b, win, wins, (), calm) for n, b in books.items()}
            e = {n: b.ex[sl] for n, b in books.items()}
            d = {f"{a} - {b}": fc.sharpe_diff(e[a], e[b]) for a, b in fs.PAIRS}
            dest.append(fs.Market(name, grp, win, wins, m, d, kc, e, win[0]))
        per.append(
            {
                "name": name,
                "group": grp,
                "win": [str(win[0]), str(win[1])],
                "C": {
                    n: {"sharpe": cm[-1].m[n]["sharpe"], "share": cm[-1].m[n]["share"]}
                    for n in fs.BOOKS
                },
                "X": {
                    n: {"sharpe": xm[-1].m[n]["sharpe"], "share": xm[-1].m[n]["share"]}
                    for n in fs.BOOKS
                },
                "dC": {p: cm[-1].d[p]["d"] for p in cm[-1].d},
                "dX": {p: xm[-1].d[p]["d"] for p in xm[-1].d},
            }
        )
        print("nonus23", name, flush=True)
    pc_ = fs.pool(cm, fs.K4_MIN, check=False)
    px_ = fs.pool(xm, fs.K4_MIN, check=False)
    # joint bootstrap of the flattery (same draws for every market, fastcap-stocks-1's scheme)
    g0 = min(m.days0 for m in cm)
    offs = [(m.days0 - g0).days for m in cm]
    n = max(o + len(m.ex["slow-d"]) for o, m in zip(offs, cm, strict=True))
    rng = np.random.default_rng(fs.SEED)
    names = [f"{b} {t}" for t in ("C", "X") for b in fs.BOOKS]
    xs = {f"{b} C": [m.ex[b] for m in cm] for b in fs.BOOKS} | {
        f"{b} X": [m.ex[b] for m in xm] for b in fs.BOOKS
    }
    point = {nm: np.array([fc.sharpe(x) for x in xs[nm]]) for nm in names}
    draws = {nm: np.empty((fs.DRAWS, len(cm))) for nm in names}
    for r in range(fs.DRAWS):
        idx = fc.stationary_idx(n, fs.BLOCK, rng)
        for nm in names:
            draws[nm][r] = fs.joint_sharpes(xs[nm], offs, n, idx)

    def comb(w: dict[str, float]) -> dict[str, float]:
        pt = float(np.mean(sum(c * point[k] for k, c in w.items())))  # type: ignore[arg-type]
        dr = np.nanmean(sum(c * draws[k] for k, c in w.items()), axis=1)  # type: ignore[arg-type]
        se = float(dr.std(ddof=1))
        return {"D": pt, "se": se, "z": pt / se if se > 0 else 0.0}

    flat = {}
    for a, b in (("fc-ewma10", "slow-d"), ("rs-42", "slow-d")):
        flat[f"{a} - {b}"] = comb({f"{a} C": 1, f"{b} C": -1, f"{a} X": -1, f"{b} X": 1})
    for b in fs.BOOKS:
        flat[f"own {b}"] = comb({f"{b} C": 1, f"{b} X": -1})
    return {"C": pc_, "X": px_, "flat": flat, "markets": per}


# --- report, log ---


def fmt_report(res: dict[str, object]) -> str:  # noqa: C901
    out = [
        "# kfair-1: in-sample constant k (C) against expanding k (X), a methods check (tables)",
        "",
        "Card: `cards/kfair-1.md`. Written by `lib/kfair1.py`. C = one k per book solved over the "
        "scored window (the lanes' rule, rebuilt); X = k re-solved on the first step of each "
        "month from the book's own earlier sigmas, one year of warm-up at the target. Suffix = "
        "target mean share (66 = 0.66, 70 = 0.70). d = book minus twin; flat = d(C) - d(X); own "
        "= Sharpe(C) - Sharpe(X); SE = sd of 2,000 paired stationary-bootstrap draws (block 20 "
        "days), all combinations from the same draws. Pooled: lanes' joint bootstraps.",
        "",
    ]
    frames: dict[str, dict[str, object]] = res["frames"]  # type: ignore[assignment]
    for key, f in frames.items():
        bk: dict[str, dict[str, float]] = f["books"]  # type: ignore[assignment]
        bt: dict[str, dict[str, float]] = f["boot"]  # type: ignore[assignment]
        out += [
            f"## {key}: {f['win'][0]}..{f['win'][1]} ({f['windows']} deciding windows)",  # type: ignore[index]
            "",
            "| Book | Share | Sharpe | MDD | Crash loss | Loss / share | Crash + "
            "rebound | Calm excess/yr | Turnover/yr |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for n, m in bk.items():
            out.append(
                f"| {n} | {m['share']:.3f} | {m['sharpe']:.3f} | {m['mdd']:.1%} | "
                f"{m['crash_loss']:+.3f} | {m['loss_per_share']:+.3f} | "
                f"{m['crash_rebound']:+.3f} | {m['calm_mean']:+.2%} | "
                f"{m['turnover']:.2f} |"
            )
        out += ["", "| Combination | Value | SE | Value/SE |", "|---|---:|---:|---:|"]
        for c, v in bt.items():
            out.append(f"| {c} | {v['d']:+.4f} | {v['se']:.4f} | {v['d'] / v['se']:+.2f} |")
        out += ["", "| Pair (True kills) | Rule | K1 | K2 | K3 |", "|---|---|---|---|---|"]
        for lane, kk in f["kills"].items():  # type: ignore[attr-defined]
            for r, v in kk.items():
                out.append(f"| {lane} | {r} | {v['K1']} | {v['K2']} | {v['K3']} |")
        out += ["", "k: " + ", ".join(f"{n} {v:.4f}" for n, v in f["k"].items()), ""]  # type: ignore[attr-defined]
    conf: dict[str, dict[str, object]] = res["conformal"]  # type: ignore[assignment]
    out += [
        "## conformal-1 (aci-main against the weekly own-vol twin)",
        "",
        "| Data | Window | Target | Book | Share | Sharpe | MDD | Breaches |",
        "|---|---|---:|---|---:|---:|---:|---:|",
    ]
    for key, c in conf.items():
        for n, m in c["books"].items():  # type: ignore[attr-defined]
            out.append(
                f"| {key} | {c['win'][0]}..{c['win'][1]} | {c['target']:.3f} | {n} | "  # type: ignore[index]
                f"{m['share']:.3f} | {m['sharpe']:.3f} | {m['mdd']:.1%} | "
                f"{m['breaches']} |"
            )
    out += ["", "| Data | Combination | Value | SE |", "|---|---|---:|---:|"]
    for key, c in conf.items():
        for cn, v in c["boot"].items():  # type: ignore[attr-defined]
            out.append(f"| {key} | {cn} | {v['d']:+.4f} | {v['se']:.4f} |")
    out += ["", "| Data | Rule | K1 | K2 | K3 |", "|---|---|---|---|---|"]
    for key, c in conf.items():
        for r, v in c["kills"].items():  # type: ignore[attr-defined]
            out.append(f"| {key} | {r} | {v['K1']} | {v['K2']} | {v['K3']} |")
    p41: dict[str, object] = res["pooled41"]  # type: ignore[assignment]
    out += [
        "",
        f"## pooled-41 (vol-reset-1's P2; {p41['n']} markets, session data)",
        "",
        "| Contrast | D | SE | z |",
        "|---|---:|---:|---:|",
    ]
    for c, v in p41["contrasts"].items():  # type: ignore[attr-defined]
        out.append(f"| {c} | {v['D']:+.4f} | {v['se']:.4f} | {v['z']:+.2f} |")
    out += [
        "",
        "Markets ahead of ov-m: " + ", ".join(f"{k} {v}" for k, v in p41["pos"].items()),  # type: ignore[attr-defined]
        "",
        "| Market | Group | From | ov-m C / X | ov-d C / X | ov-w C / X | Share ov-m C / X |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in p41["markets"]:  # type: ignore[attr-defined]
        s = r["stats"]
        out.append(
            f"| {r['name']} | {r['group']} | {r['from']} | "
            + " | ".join(
                f"{s[f'ov-{f} C66']['sharpe']:.3f} / {s[f'ov-{f} X66']['sharpe']:.3f}"
                for f in ("m", "d", "w")
            )
            + f" | {s['ov-m C66']['share']:.3f} / {s['ov-m X66']['share']:.3f} |"
        )
    nu: dict[str, object] = res["nonus23"]  # type: ignore[assignment]
    out += [
        "",
        "## nonus23 (fastcap-stocks-1's K1-K4)",
        "",
        "| Rule | Pair | D | SE | D/SE | Pos | Median d |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in ("C", "X"):
        for pair, v in nu[r]["pairs"].items():  # type: ignore[index]
            out.append(
                f"| {r} | {pair} | {v['D']:+.4f} | {v['se']:.4f} | "
                f"{v['D'] / v['se']:+.2f} | {v['pos']} | {v['median']:+.4f} |"
            )
    out += [
        "",
        "| Rule | Book | Mean share | Mean Sharpe | Crash loss | Crash + rebound | Calm/yr |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in ("C", "X"):
        for b, s in nu[r]["sums"].items():  # type: ignore[index]
            out.append(
                f"| {r} | {b} | {s['share']:.3f} | {s['sharpe']:.3f} | "
                f"{s['crash_loss']:.2f} | {s['crash_rebound']:+.2f} | "
                f"{s['calm_mean']:+.2%} |"
            )
    out += [
        "",
        "| Rule | Book (True kills) | K1 | K2 | K3 | K4 | Alone |",
        "|---|---|---|---|---|---|---:|",
    ]
    for r in ("C", "X"):
        for b, kl in nu[r]["kills"].items():  # type: ignore[index]
            out.append(
                f"| {r} | {b} | {kl['K1']} | {kl['K2']} | {kl['K3']} | {kl['K4']} | "
                f"{nu[r]['alone'][b]} |"
            )  # type: ignore[index]
    out += ["", "| Flattery (C minus X) | D | SE | z |", "|---|---:|---:|---:|"]
    for c, v in nu["flat"].items():  # type: ignore[attr-defined]
        out.append(f"| {c} | {v['D']:+.4f} | {v['se']:.4f} | {v['z']:+.2f} |")
    return "\n".join(out) + "\n"


def tries_rows(res: dict[str, object]) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    rows = []
    frames: dict[str, dict[str, object]] = res["frames"]  # type: ignore[assignment]
    for key, f in frames.items():
        a, b = f["win"]  # type: ignore[misc]
        for n, m in f["books"].items():  # type: ignore[attr-defined]
            if " X" not in n or n in ("fc-ewma10 X70", "fc-range10 X70"):
                continue  # rule-C books and fastcap-1's own X70 books are the lanes' rows
            rows.append(
                f"| {now} | {IDEA} | {n.replace(' ', '-')}@{key.replace(' ', '-')} "
                f"(methods check) | robustness | train | {a} | {b} | {m['sharpe']:.2f} | "
                f"{m['total']:+.1%} | {m['mdd']:.1%} | {m['turnover']:.2f} |\n"
            )
    conf: dict[str, dict[str, object]] = res["conformal"]  # type: ignore[assignment]
    for key, c in conf.items():
        m = c["books"]["ownvol-w X"]  # type: ignore[index]
        a, b = c["win"]  # type: ignore[misc]
        rows.append(
            f"| {now} | {IDEA} | ownvol-w-X@{key.replace(' ', '-')} (methods check, "
            f"conformal-1 twin) | robustness | train | {a} | {b} | {m['sharpe']:.2f} | "
            f"{m['total']:+.1%} | {m['mdd']:.1%} | {m['turnover']:.2f} |\n"
        )
    p41: dict[str, object] = res["pooled41"]  # type: ignore[assignment]
    mk = p41["markets"]
    first = min(r["from"] for r in mk)  # type: ignore[attr-defined]
    for f in ("d", "w", "m"):
        sh = float(np.mean([r["stats"][f"ov-{f} X66"]["sharpe"] for r in mk]))  # type: ignore[attr-defined]
        rows.append(
            f"| {now} | {IDEA} | ov-{f}-X66@pooled-41 (methods check; mean per-market "
            f"weekly Sharpe) | robustness | train | {first} | {fc.LAST} | {sh:.2f} | - | "
            f"- | - |\n"
        )
    nu: dict[str, object] = res["nonus23"]  # type: ignore[assignment]
    sx = nu["X"]  # type: ignore[index]
    for bk, s in sx["sums"].items():  # type: ignore[index]
        rows.append(
            f"| {now} | {IDEA} | {bk}-X66@nonus23 (methods check; mean per-market "
            f"Sharpe, median total and MDD) | robustness | train | {sx['first']} | "
            f"{sx['last']} | {s['sharpe']:.2f} | {s['total']:+.1%} | {s['mdd']:.1%} | "
            f"{s['turnover']:.2f} |\n"
        )
    return rows


def main() -> None:
    import conformal1 as cf

    res: dict[str, object] = {"frames": {}, "conformal": {}}
    frames: dict[str, object] = res["frames"]  # type: ignore[assignment]
    fr6, _ = fc.six()
    frames["six S"] = run_frame(fr6, "six S", SIX, fc.F6, fc.SHOWN, True)
    fru, level = fc.us()
    allw = fc.fast_falls(fru.days, level)
    ws = [w for w in allw if w[1] >= US_A[0] and w[2] + timedelta(days=fc.REBOUND) <= US_A[1]]
    frames["us US-A"] = run_frame(fru, "us US-A", US_A, ws, (), False)
    conf: dict[str, object] = res["conformal"]  # type: ignore[assignment]
    conf["six S"] = run_conformal(cf.six(), "conformal six", None)
    conf["us US-A"] = run_conformal(cf.us(), "conformal US-A", (date(1929, 1, 1), US_A[1]))
    res["pooled41"] = pooled41()
    res["nonus23"] = nonus23()
    rd = RESEARCH / "results"
    (rd / f"{IDEA}.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    (rd / f"{IDEA}.md").write_text(fmt_report(res))
    if "--log" in sys.argv:
        tries = RESEARCH / "tries.md"
        if f"| {IDEA} | slow-d-X66@six-S" not in tries.read_text():
            with tries.open("a") as fh:
                fh.writelines(tries_rows(res))
            print("logged tries rows")
    print(fmt_report(res))


if __name__ == "__main__":
    main()
