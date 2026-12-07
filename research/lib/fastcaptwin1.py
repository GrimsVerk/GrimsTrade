"""fastcap-twin-1: a share-matched rule-X slow twin for fastcap-nonstock-1's fast cap.
Card: research/cards/fastcap-twin-1.md.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/fastcaptwin1.py [--log]

Per market of #347's `ns26`: fastcap-nonstock-1's sleeve, forecasts, overlay, scored window and
crash calendar (unchanged); a grid of rule-X books (targets 0.30 .. 0.99) for `sigma52` and
`ewma10`; the twin = the mix of the two adjacent grid books whose mean daily shares bracket the
book's (reentry-placebo-1's twin). Pooled with fastcap_stocks1.pooled_se. fastcap1,
fastcap_stocks1, fastcap_nonstock1, kfair1, reshare1 and pooled2 are imported, not edited.
Writes research/results/fastcap-twin-1.md (+ .json); `--log` appends the card's tries rows.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import fastcap_nonstock1 as fn  # noqa: E402
import fastcap_stocks1 as fs  # noqa: E402
import kfair1 as kf  # noqa: E402
import reshare1 as rs  # noqa: E402

IDEA = "fastcap-twin-1"
T = fn.T  # 0.66
GRID = tuple(round(0.30 + 0.01 * i, 2) for i in range(70))  # 0.30 .. 0.99
LATE_YEARS = 2
RESEARCH = Path(__file__).resolve().parents[1]
CLASSES = ("usb3", "fx8", "egb3", "com12")


# --- k for many targets at once (numerically equal to fastcap1.solve_k per target) ---


def solve_k_many(sig_sorted: np.ndarray, targets: np.ndarray) -> np.ndarray:
    """For each target, fastcap1.solve_k's bisection (bracket 0..10, 60 steps) on
    mean(min(1, k / sigma)), with the mean taken from sorted sigmas and suffix sums of 1 / sigma."""
    n = len(sig_sorted)
    inv_suffix = np.concatenate([np.cumsum((1.0 / sig_sorted)[::-1])[::-1], [0.0]])
    lo = np.zeros(len(targets))
    hi = np.full(len(targets), 10.0)
    for _ in range(60):
        k = (lo + hi) / 2
        j = np.searchsorted(sig_sorted, k, side="right")  # sigmas <= k give share 1
        f = (j + k * inv_suffix[j]) / n
        below = f < targets
        lo = np.where(below, k, lo)
        hi = np.where(below, hi, k)
    out: np.ndarray = (lo + hi) / 2
    return out


def expanding_k_x_many(
    ords: np.ndarray, sigma: np.ndarray, targets: Sequence[float], warm_days: int = kf.WARM_DAYS
) -> np.ndarray:
    """kfair1.expanding_k_x for every target: array [targets, steps]."""
    tg = np.asarray(targets, dtype=float)
    ok = np.isfinite(sigma) & (sigma > 0)
    vals = sigma[ok]
    before = np.concatenate([[0], np.cumsum(ok)[:-1]])
    first = np.flatnonzero(ok)
    k = np.full((len(tg), len(ords)), np.nan)
    if len(first) == 0:
        return k
    f0 = int(ords[first[0]])
    cur = np.full(len(tg), np.nan)
    ms = kf.month_start(ords)
    last_b = -1
    for i in range(len(ords)):
        if ms[i] and before[i] > 0 and int(ords[i]) - f0 >= warm_days:
            b = int(before[i])
            if b != last_b:
                cur = solve_k_many(np.sort(vals[:b]), tg)
                last_b = b
        k[:, i] = cur
    return k


# --- books ---


def mix(a: fc.Book, b: fc.Book, w: float) -> fc.Book:
    """(1 - w) a + w b, every array mixed with the same weight."""
    return fc.Book(
        (1 - w) * a.ex + w * b.ex,
        (1 - w) * a.share + w * b.share,
        (1 - w) * a.traded + w * b.traded,
        (1 - w) * a.cost + w * b.cost,
    )


def twin_of(
    grid: Sequence[fc.Book], shares: np.ndarray, share: float
) -> tuple[fc.Book, float, bool]:
    """reentry-placebo-1's twin: the mix of the first adjacent pair of grid books whose mean
    shares bracket `share`; the nearest grid book (flagged) if none does. Returns the book, the
    weight position on the grid (j + w) and the flag."""
    for j in range(len(shares) - 1):
        a, b = shares[j], shares[j + 1]
        if min(a, b) <= share <= max(a, b) and a != b:
            w = float((share - a) / (b - a))
            return mix(grid[j], grid[j + 1], w), j + w, False
    j = int(np.argmin(np.abs(shares - share)))
    return grid[j], float(j), True


@dataclass
class Mkt:
    name: str
    group: str
    win: tuple[date, date]
    late: tuple[date, date]
    ex: dict[str, np.ndarray]  # book -> excess over the scored window
    exl: dict[str, np.ndarray]  # book -> excess over the late window
    m: dict[str, dict[str, Any]]  # book -> fastcap1.measures (scored window)
    ml: dict[str, dict[str, Any]]  # book -> measures over the late window (no crash windows)
    d: dict[str, dict[str, float]]  # pair -> sharpe_diff (scored window)
    dl: dict[str, dict[str, float]]
    info: dict[str, Any]


PAIRS = {
    "fc - slow-sm": ("fc-ewma10", "slow-sm"),
    "fc - slow-d": ("fc-ewma10", "slow-d"),
    "slow-d - slow-sm": ("slow-d", "slow-sm"),
    "fc-sm - slow-d": ("fc-sm", "slow-d"),
    "rs - slow-smrs": ("rs-42", "slow-smrs"),
    "rs - slow-d": ("rs-42", "slow-d"),
    "fc-C - slow-C": ("fc-ewma10-C", "slow-d-C"),
}
LATE_PAIRS = ("fc - slow-sm", "fc - slow-d", "fc-C - slow-C", "slow-d - slow-sm")


def late_window(win: tuple[date, date]) -> tuple[date, date]:
    a = win[0]
    return date(a.year + LATE_YEARS, a.month, a.day), win[1]


def run_market(name: str, grp: str, days: list[date], px: np.ndarray) -> Mkt | None:
    got = fs.market_frame(name, days, px)
    if got is None:
        return None
    fr, level, start = got
    win = fs.scored_window(start, fr.days[-1])
    if win is None:
        return None
    _sig_m, drop = fn.own_drop(days, px, win)
    wins = fs.counted(fc.fast_falls(fr.days, level, drop=drop), win)
    calm = fc.calm_mask(fr, win, wins)
    o = kf.ords_of(fr.days)
    wk = np.array([d.weekday() < 5 for d in fr.days])
    sf, ss = fr.fast["ewma10"], fr.sig52
    sl = fr.sl(*win)

    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(fr.ex, fr.gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

    # #347's rule-X books, built exactly as fastcap_nonstock1.run_market does
    shs = kf.x_share(kf.expanding_k_x(o, ss, T), ss, T)
    shf = kf.x_share(kf.expanding_k_x(o, sf, T), sf, T)
    books: dict[str, fc.Book] = {
        "slow-d": ov(shs),
        "fc-ewma10": ov(shf),
        "rs-42": ov(rs.reshare_targets(shf, shs, wk, fs.N).target),
    }
    bc, _ = fs.build_books(fr, win)
    books["slow-d-C"], books["fc-ewma10-C"] = bc["slow-d"], bc["fc-ewma10"]
    # grids
    ks = expanding_k_x_many(o, ss, GRID)
    kfst = expanding_k_x_many(o, sf, GRID)
    gs = [ov(kf.x_share(ks[i], ss, t)) for i, t in enumerate(GRID)]
    gf = [ov(kf.x_share(kfst[i], sf, t)) for i, t in enumerate(GRID)]
    i66 = GRID.index(T)
    rep = {"slow": fc.sharpe(gs[i66].ex[sl]) - fc.sharpe(books["slow-d"].ex[sl]),
           "fast": fc.sharpe(gf[i66].ex[sl]) - fc.sharpe(books["fc-ewma10"].ex[sl])}  # fmt: skip
    sh_s = np.array([b.share[sl].mean() for b in gs])
    sh_f = np.array([b.share[sl].mean() for b in gf])
    share = {k: float(b.share[sl].mean()) for k, b in books.items()}
    books["slow-sm"], pos_sm, flag_sm = twin_of(gs, sh_s, share["fc-ewma10"])
    books["slow-smrs"], pos_rs, flag_rs = twin_of(gs, sh_s, share["rs-42"])
    books["fc-sm"], pos_fc, flag_fc = twin_of(gf, sh_f, share["slow-d"])
    late = late_window(win)
    sll = fr.sl(*late)
    nocalm = np.zeros(len(fr.days), dtype=bool)
    m = {k: fc.measures(fr, b, win, wins, (), calm) for k, b in books.items()}
    for v in m.values():
        v.pop("windows", None)
    ml = {k: fc.measures(fr, b, late, [], (), nocalm) for k, b in books.items()}
    for v in ml.values():
        v.pop("windows", None)
    ex = {k: b.ex[sl] for k, b in books.items()}
    exl = {k: b.ex[sll] for k, b in books.items()}
    d = {p: fc.sharpe_diff(ex[a], ex[b]) for p, (a, b) in PAIRS.items()}
    dl = {p: fc.sharpe_diff(exl[PAIRS[p][0]], exl[PAIRS[p][1]]) for p in LATE_PAIRS}
    info = {
        "rep": rep, "nwin": len(wins), "share": share,
        "twin_target": {"slow-sm": GRID[0] + 0.01 * pos_sm, "slow-smrs": GRID[0] + 0.01 * pos_rs,
                        "fc-sm": GRID[0] + 0.01 * pos_fc},
        "flag": {"slow-sm": flag_sm, "slow-smrs": flag_rs, "fc-sm": flag_fc},
        "twin_share": {"slow-sm": float(books["slow-sm"].share[sl].mean()),
                       "slow-smrs": float(books["slow-smrs"].share[sl].mean()),
                       "fc-sm": float(books["fc-sm"].share[sl].mean())},
        "grid_slow": {"share": sh_s.tolist(),
                      "sharpe": [fc.sharpe(b.ex[sl]) for b in gs]},
        "late_years": (late[1] - late[0]).days / 365.25,
    }  # fmt: skip
    return Mkt(name, grp, win, late, ex, exl, m, ml, d, dl, info)


# --- pooling ---


def pooled(
    ms: Sequence[Mkt], a: str, b: str, late: bool = False, check: bool = False
) -> dict[str, float]:
    starts = [mk.late[0] if late else mk.win[0] for mk in ms]
    xs = [mk.exl if late else mk.ex for mk in ms]
    g0 = min(starts)
    offs = [(s - g0).days for s in starts]
    n = max(o + len(x[a]) for o, x in zip(offs, xs, strict=True))
    ds = np.array([fc.sharpe(x[a]) - fc.sharpe(x[b]) for x in xs])
    se, _ = fs.pooled_se([x[a] for x in xs], [x[b] for x in xs], offs, n)
    out = {"D": float(ds.mean()), "se": se, "z": float(ds.mean() / se), "pos": int((ds > 0).sum()),
           "median": float(np.median(ds)), "n": len(ms)}  # fmt: skip
    if check:
        out["se_260"], _ = fs.pooled_se([x[a] for x in xs], [x[b] for x in xs], offs, n,
                                        block=fs.CHECK_BLOCK)  # fmt: skip
    return out


def reading(dm: dict[str, float], s: dict[str, float]) -> str:
    """Card's readings: real cost / holds less / fragile, not share."""
    if dm["D"] / dm["se"] < -1:
        return "real cost"
    if s["D"] / s["se"] >= 1:
        return "holds less"
    return "fragile, not share"


def book_sums(ms: Sequence[Mkt], bk: str, late: bool = False) -> dict[str, float]:
    mm = [mk.ml[bk] if late else mk.m[bk] for mk in ms]
    return {
        "share": float(np.mean([x["share"] for x in mm])),
        "sharpe": float(np.mean([x["sharpe"] for x in mm])),
        "total": float(np.median([x["total"] for x in mm])),
        "mdd": float(np.median([x["mdd"] for x in mm])),
        "turnover": float(np.mean([x["turnover"] for x in mm])),
        "crash_loss": float(sum(x["crash_loss"] for x in mm)),
        "crash_rebound": float(sum(x["crash_rebound"] for x in mm)),
        "calm_mean": float(np.nanmean([x["calm_mean"] for x in mm])) if not late else math.nan,
    }


# --- run ---


def load_ns26() -> list[fn.Raw]:
    raw = fn.load_sets()
    return [r for g in fn.TEST_GROUPS for r in raw[g]]


def analyse(ms: list[Mkt]) -> dict[str, Any]:
    res: dict[str, Any] = {}
    full = {
        p: pooled(ms, a, b, check=p in ("fc - slow-sm", "fc - slow-d"))
        for p, (a, b) in PAIRS.items()
    }
    res["ns26"] = full
    res["reading"] = reading(full["fc - slow-sm"], full["slow-d - slow-sm"])
    gap = full["fc-C - slow-C"]["D"] - full["fc - slow-d"]["D"]
    res["gap_CX"] = gap
    res["share_part_of_gap"] = full["slow-d - slow-sm"]["D"] / gap if gap else math.nan
    res["late"] = {p: pooled(ms, *PAIRS[p], late=True) for p in LATE_PAIRS}
    res["late_gap_CX"] = res["late"]["fc-C - slow-C"]["D"] - res["late"]["fc - slow-d"]["D"]
    classes: dict[str, Any] = {}
    sets = {c: [mk for mk in ms if mk.group == c] for c in CLASSES}
    sets["bonds6"] = sets["usb3"] + sets["egb3"]
    for c, sub in sets.items():
        cp = ("fc - slow-sm", "fc - slow-d", "slow-d - slow-sm", "fc-C - slow-C")
        classes[c] = {p: pooled(sub, *PAIRS[p]) for p in cp}
        classes[c]["sums"] = {bk: book_sums(sub, bk) for bk in ("fc-ewma10", "slow-sm", "slow-d")}
    res["classes"] = classes
    bks = ("slow-d", "slow-sm", "fc-ewma10", "fc-sm", "rs-42", "slow-smrs", "slow-d-C",
           "fc-ewma10-C")  # fmt: skip
    res["sums"] = {bk: book_sums(ms, bk) for bk in bks}
    res["sums_late"] = {bk: book_sums(ms, bk, late=True) for bk in
                        ("slow-d", "slow-sm", "fc-ewma10", "slow-d-C", "fc-ewma10-C")}  # fmt: skip
    cs = res["sums"]
    res["crash"] = {
        f"{v} vs {t}": {"ratio": cs[v]["crash_loss"] / cs[t]["crash_loss"],
            "cr_book": cs[v]["crash_rebound"], "cr_twin": cs[t]["crash_rebound"]}
        for v, t in (("fc-ewma10", "slow-sm"), ("fc-ewma10", "slow-d"), ("rs-42", "slow-smrs"),
                     ("fc-sm", "slow-d"))
    }  # fmt: skip
    gsh = np.array([mk.info["grid_slow"]["share"] for mk in ms])
    gsr = np.array([mk.info["grid_slow"]["sharpe"] for mk in ms])
    res["grid_curve"] = [
        {"target": t, "share": float(gsh[:, i].mean()), "sharpe": float(gsr[:, i].mean())}
        for i, t in enumerate(GRID)
    ]
    res["flags"] = [f"{mk.name} {k}" for mk in ms for k, v in mk.info["flag"].items() if v]
    res["short_late"] = [mk.name for mk in ms if mk.info["late_years"] < fs.MIN_YEARS]
    return res


def tries_rows(ms: list[Mkt], res: dict[str, Any]) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    first = str(min(mk.win[0] for mk in ms))
    last = str(max(mk.win[1] for mk in ms))
    rows = []

    def row(name: str, s: dict[str, float], a: str = first) -> str:
        return (f"| {now} | {IDEA} | {name} | robustness | train | {a} | {last} | "
                f"{s['sharpe']:.2f} | {s['total']:+.1%} | {s['mdd']:.1%} | "
                f"{s['turnover']:.2f} |\n")  # fmt: skip

    for bk in ("slow-sm", "fc-sm", "slow-smrs"):
        rows.append(row(f"{bk}@ns26", res["sums"][bk]))
    for c in CLASSES:
        sub = [mk for mk in ms if mk.group == c]
        rows.append(
            row(f"slow-sm@{c}", book_sums(sub, "slow-sm"), str(min(mk.win[0] for mk in sub)))
        )
    lf = str(min(mk.late[0] for mk in ms))
    for bk in ("fc-ewma10", "slow-d", "fc-ewma10-C", "slow-d-C", "slow-sm"):
        rows.append(row(f"{bk}@ns26-late", res["sums_late"][bk], lf))
    return rows


def fmt(ms: list[Mkt], res: dict[str, Any]) -> str:
    def pr(r: dict[str, float]) -> str:
        return (f"{r['D']:+.3f} | {r['se']:.3f} | {r['z']:+.2f} | {r['median']:+.3f} | "
                f"{r['pos']}/{r['n']}")  # fmt: skip

    out = [
        "# fastcap-twin-1: share-matched rule-X twin for the fast cap on `ns26` (tables)",
        "",
        "Card: `cards/fastcap-twin-1.md`. Written by `lib/fastcaptwin1.py`. Rule X (target 0.66) "
        "unless `-C`. `slow-sm` = rule-X `slow-d` grid mixed to `fc-ewma10`'s mean daily share "
        "per market; `slow-smrs` = the same mixed to `rs-42`'s; `fc-sm` = rule-X `fc-ewma10` grid "
        "mixed to `slow-d`'s. SE: joint stationary block bootstrap (20 days, 2,000 draws, seed 0).",
        "",
        f"**Reading (card): {res['reading']}.** C-X gap of the pair {res['gap_CX']:+.3f}; "
        f"share part S = {res['ns26']['slow-d - slow-sm']['D']:+.3f} "
        f"({res['share_part_of_gap']:.0%} of the gap).",
        "",
        "## Pooled differences, ns26",
        "",
        "| Pair | D | SE | z | Median d | Pos |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for p, r in res["ns26"].items():
        out.append(f"| {p} | {pr(r)} |")
    r = res["ns26"]["fc - slow-sm"]
    out += ["", f"SE with the 260-day block: fc - slow-sm {r['se_260']:.3f}, fc - slow-d "
            f"{res['ns26']['fc - slow-d']['se_260']:.3f}.", "",
            "## First two scored years left out (`late`)", "",
            "| Pair | D | SE | z | Median d | Pos |", "|---|---:|---:|---:|---:|---:|"]  # fmt: skip
    for p, r in res["late"].items():
        out.append(f"| {p} | {pr(r)} |")
    out += ["", f"C-X gap, late: {res['late_gap_CX']:+.3f}. Markets with under 5 late years "
            f"(kept): {', '.join(res['short_late']) or 'none'}.", "", "## By class", "",
            "| Class | Pair | D | SE | z | Median d | Pos |",
            "|---|---|---:|---:|---:|---:|---:|"]  # fmt: skip
    for c, rr in res["classes"].items():
        for p, r in rr.items():
            if p != "sums":
                out.append(f"| {c} | {p} | {pr(r)} |")
    out += ["", "## Books, ns26 (mean share and Sharpe per market; crash sums raw)", "",
            "| Book | Mean share | Mean Sharpe | Crash loss | Crash + rebound | Calm/yr | "
            "Turnover/yr | Median MDD |",
            "|---|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for bk, s in res["sums"].items():
        out.append(f"| {bk} | {s['share']:.3f} | {s['sharpe']:.3f} | {s['crash_loss']:+.3f} | "
                   f"{s['crash_rebound']:+.3f} | {s['calm_mean']:+.2%} | {s['turnover']:.2f} | "
                   f"{s['mdd']:.1%} |")  # fmt: skip
    out += ["", "| Book vs twin | Crash loss ratio (raw) | Crash + rebound book | twin |",
            "|---|---:|---:|---:|"]  # fmt: skip
    for k, c in res["crash"].items():
        out.append(f"| {k} | {c['ratio']:.2f} | {c['cr_book']:+.3f} | {c['cr_twin']:+.3f} |")
    out += ["", "## Slow rule-X grid, pooled (mean over markets)", "",
            "| Target | Share | Sharpe |", "|---:|---:|---:|"]  # fmt: skip
    for g in res["grid_curve"][::5]:
        out.append(f"| {g['target']:.2f} | {g['share']:.3f} | {g['sharpe']:.3f} |")
    out += ["", "## Per market", "",
            "| Class | Market | Share fc / slow-d / rs | Twin target sm / smrs / fc-sm | "
            "d fc-slow-d | d fc-slow-sm (SE) | d slow-d - slow-sm | d fc-C - slow-C | "
            "d fc-sm - slow-d | late d fc-slow-d / fc-slow-sm / C |",
            "|---|---|---|---|---:|---:|---:|---:|---:|---|"]  # fmt: skip
    for mk in ms:
        sh, tt, d, dl = mk.info["share"], mk.info["twin_target"], mk.d, mk.dl
        out.append(
            f"| {mk.group} | {mk.name} | {sh['fc-ewma10']:.3f} / {sh['slow-d']:.3f} / "
            f"{sh['rs-42']:.3f} | "
            f"{tt['slow-sm']:.3f} / {tt['slow-smrs']:.3f} / {tt['fc-sm']:.3f} | "
            f"{d['fc - slow-d']['d']:+.3f} | {d['fc - slow-sm']['d']:+.3f} "
            f"({d['fc - slow-sm']['se']:.3f}) | "
            f"{d['slow-d - slow-sm']['d']:+.3f} | {d['fc-C - slow-C']['d']:+.3f} | "
            f"{d['fc-sm - slow-d']['d']:+.3f} | {dl['fc - slow-d']['d']:+.3f} / "
            f"{dl['fc - slow-sm']['d']:+.3f} / {dl['fc-C - slow-C']['d']:+.3f} |"
        )
    out += ["", f"Flagged (share outside the grid): {', '.join(res['flags']) or 'none'}."]
    return "\n".join(out) + "\n"


def main() -> None:
    prev = json.loads((RESEARCH / "results" / "fastcap-nonstock-1.json").read_text())
    pm = {r["name"]: r for r in prev["markets"] if r["set"] in fn.TEST_GROUPS}
    ms: list[Mkt] = []
    for name, grp, days, px in load_ns26():
        mk = run_market(name, grp, days, px)
        if mk is None:
            raise SystemExit(f"{name}: no scored window (card: all 26 kept)")
        p = pm[name]
        checks = [mk.info["rep"]["slow"], mk.info["rep"]["fast"],
                  mk.m["slow-d"]["sharpe"] - p["mX"]["slow-d"]["sharpe"],
                  mk.m["fc-ewma10"]["sharpe"] - p["mX"]["fc-ewma10"]["sharpe"],
                  mk.m["slow-d-C"]["sharpe"] - p["mC"]["slow-d"]["sharpe"],
                  mk.m["fc-ewma10-C"]["sharpe"] - p["mC"]["fc-ewma10"]["sharpe"]]  # fmt: skip
        if max(abs(x) for x in checks) > 1e-9:
            raise SystemExit(f"{name}: reproduction of #347 failed {checks}")
        ms.append(mk)
        print(f"{grp} {name} ok", flush=True)
    if len(ms) != 26:
        raise SystemExit(f"expected 26 markets, got {len(ms)}")
    res = analyse(ms)
    for k, ref in (("fc - slow-d", -0.06235915817483437),):
        if abs(res["ns26"][k]["D"] - ref) > 1e-9:
            raise SystemExit("pooled D_X does not reproduce #347")
    rd = RESEARCH / "results"
    per = [{"name": mk.name, "group": mk.group, "win": [str(x) for x in mk.win],
            "late": [str(x) for x in mk.late], "d": mk.d, "dl": mk.dl, "info": mk.info,
            "m": mk.m} for mk in ms]  # fmt: skip
    (rd / f"{IDEA}.json").write_text(
        json.dumps({"res": res, "markets": per}, indent=1, default=str) + "\n"
    )
    (rd / f"{IDEA}.md").write_text(fmt(ms, res))
    if "--log" in sys.argv:
        tries = RESEARCH / "tries.md"
        if f"| {IDEA} | slow-sm@ns26 |" not in tries.read_text():
            with tries.open("a") as fh:
                fh.writelines(tries_rows(ms, res))
            print("logged tries rows")
    print(fmt(ms, res))


if __name__ == "__main__":
    main()
