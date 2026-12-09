"""rulec-speed-1: how much rule C (one in-sample constant k) flatters an own-vol book over rule X
(k re-solved monthly from the book's own past sigmas), by forecast speed and series length, on
synthetic series with and without a planted edge. Card: research/cards/rulec-speed-1.md.

    uv run python -I research/lib/rulecspeed1.py [--draws N] [--workers 4] [--log] [--time]

Books are fastcap-nonstock-1's (#347), built with its imported, unchanged code: the `tsmom12`
paper sleeve (`fastcap_stocks1.market_frame`), rule C (`fastcap_stocks1.build_books`,
`reshare1.match`) and rule X (`kfair1.expanding_k_x` + `kfair1.x_share`, `rs-42` from the two X
shares as in `fastcap_nonstock1.run_market`), at a mean daily share of 0.66. Extra speeds:
EWMA half-lives 21 and 63 days. Writes research/results/rulec-speed-1.md (+ .json); `--log`
appends the card's eight `note` rows to research/tries.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import fastcap_stocks1 as fs  # noqa: E402
import kfair1 as kf  # noqa: E402
import reshare1 as rs  # noqa: E402

IDEA = "rulec-speed-1"
T = 0.66
SEED = 20261207
VOL = 0.25  # long-run annual volatility of the synthetic series (sessions x sqrt(252))
GA, GB, NU = 0.05, 0.94, 5.0  # GARCH(1,1) alpha, beta; Student t df
SLOW_HL, SLOW_SD = 252.0, 0.30  # slow log-vol factor: half-life (sessions), stationary SD
LENGTHS = (10, 13, 16, 19, 30, 50)  # scored years (series start L + 2.1 years before the end)
EDGES = {"null": 0.0, "planted": 0.3}
DGPS = ("iid", "garch", "garch-slow")
ETFS = ("CANE", "CORN", "CPER", "SOYB")
SPEEDS = {"fc-ewma10": 10.0, "ew21": 21.0, "ew63": 63.0}  # EWMA half-life in calendar days
BOOKS = ("fc-ewma10", "ew21", "ew63", "slow-d", "rs-42")
FASTER = ("fc-ewma10", "ew21", "ew63", "rs-42")
MATERIAL = 0.013  # half of kfair-1's largest same-rule gap (0.026)
RESEARCH = Path(__file__).resolve().parents[1]
END = fc.LAST


# --- series ---


def weekdays(start: date, end: date) -> list[date]:
    out, d = [], start
    while d <= end:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def sim_returns(dgp: str, n: int, sr: float, rng: np.random.Generator) -> np.ndarray:
    """n daily simple returns mu + sigma_t z_t (card's DGP table); mu = sr x VOL / 252."""
    var_d = VOL**2 / 252
    mu = sr * VOL / 252
    if dgp == "iid":
        return mu + math.sqrt(var_d) * rng.standard_normal(n)
    z = rng.standard_t(NU, n) / math.sqrt(NU / (NU - 2))
    omega = var_d * (1 - GA - GB)
    h = np.empty(n)
    v = var_d
    for t in range(n):
        h[t] = v
        e = math.sqrt(v) * z[t]
        v = omega + GA * e * e + GB * v
    sig = np.sqrt(h)
    if dgp == "garch-slow":
        phi = 0.5 ** (1 / SLOW_HL)
        e = rng.standard_normal(n) * SLOW_SD * math.sqrt(1 - phi * phi)
        g = np.empty(n)
        g0 = rng.standard_normal() * SLOW_SD
        for t in range(n):
            g0 = phi * g0 + e[t] if t else g0
            g[t] = g0
        sig = sig * np.exp(g - SLOW_SD**2)
    elif dgp != "garch":
        raise ValueError(dgp)
    out: np.ndarray = mu + sig * z
    return out


def synthetic(
    dgp: str, years: int, sr: float, rng: np.random.Generator
) -> tuple[list[date], np.ndarray]:
    start = END - timedelta(days=round((years + 2.1) * 365.25))
    days = weekdays(start, END)
    r = sim_returns(dgp, len(days) - 1, sr, rng)
    px = np.concatenate([[1.0], np.cumprod(1 + r)])
    return days, px


def load_close(sym: str) -> tuple[list[date], np.ndarray]:
    import harness  # the held bar copy (P0, reproduction only)

    days, px = [], []
    with harness.bar_path(sym, "adj").open(newline="") as f:
        for row in csv.DictReader(f):
            d = date.fromisoformat(row["date"])
            if d > END:
                break
            days.append(d)
            px.append(float(row["close"]))
    return days, np.array(px)


def signed_real(
    days: list[date], px: np.ndarray, sr: float, rng: np.random.Generator
) -> tuple[list[date], np.ndarray]:
    """The ETF's absolute demeaned returns with i.i.d. random signs, plus mu = sr x its own
    session volatility x sqrt(252) / 252."""
    r = px[1:] / px[:-1] - 1
    a = np.abs(r - r.mean())
    mu = sr * float(r.std(ddof=1)) * math.sqrt(252) / 252
    s = np.where(rng.random(len(a)) < 0.5, -1.0, 1.0)
    out = mu + s * a
    return days, np.concatenate([[1.0], np.cumprod(1 + out)])


# --- books ---


def books(days: Sequence[date], px: np.ndarray) -> dict[str, Any] | None:
    """Every book under rule C and rule X on one series; None if no 5-year scored window."""
    got = fs.market_frame("syn", list(days), px)
    if got is None:
        return None
    fr, _level, start = got
    win = fs.scored_window(start, fr.days[-1])
    if win is None:
        return None
    sl = fr.sl(*win)
    for name, hl in SPEEDS.items():
        if name != "fc-ewma10":
            fr.fast[name] = fc.ewma_sigma(fr.ex, fr.idx(start), hl)
    o = kf.ords_of(fr.days)
    wk = np.array([d.weekday() < 5 for d in fr.days])

    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(fr.ex, fr.gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

    bc, _k = fs.build_books(fr, win)
    for name in ("ew21", "ew63"):
        sig = fr.fast[name]

        def build(k: float, s: np.ndarray = sig) -> fc.Book:
            return ov(rs.share(k, s))

        bc[name] = rs.match(build, sl)[1]
    sigs = {"slow-d": fr.sig52, "fc-ewma10": fr.fast["ewma10"], "ew21": fr.fast["ew21"],
            "ew63": fr.fast["ew63"]}  # fmt: skip
    shx = {n: kf.x_share(kf.expanding_k_x(o, s, T), s, T) for n, s in sigs.items()}
    bx = {n: ov(s) for n, s in shx.items()}
    bx["rs-42"] = ov(rs.reshare_targets(shx["fc-ewma10"], shx["slow-d"], wk, fs.N).target)
    years = (win[1] - win[0]).days / 365.25
    out: dict[str, Any] = {"years": years}
    for tag, bk in (("C", bc), ("X", bx)):
        out[tag] = {n: fc.sharpe(bk[n].ex[sl]) for n in BOOKS}
        out[tag + "share"] = {n: float(bk[n].share[sl].mean()) for n in BOOKS}
    return out


def flattery(res: dict[str, Any]) -> dict[str, float]:
    """F_b = S_C - S_X per book; G_b = F_b - F_slow-d per faster book."""
    f = {n: res["C"][n] - res["X"][n] for n in BOOKS}
    out = {f"F {n}": f[n] for n in BOOKS}
    out.update({f"G {n}": f[n] - f["slow-d"] for n in FASTER})
    out.update({f"shareX {n}": res["Xshare"][n] for n in BOOKS})
    out.update({f"S_X {n}": res["X"][n] for n in BOOKS})
    out["years"] = res["years"]
    return out


# --- cells ---


def cell_list(draws: int) -> list[tuple[str, str, int | str, int]]:
    """(dgp, edge, length or ETF, draws) in a fixed order."""
    out: list[tuple[str, str, int | str, int]] = []
    for dgp in DGPS:
        for edge in EDGES:
            for ln in LENGTHS:
                out.append((dgp, edge, ln, max(draws // 2, 1) if dgp == "iid" else draws))
    for edge in EDGES:
        for sym in ETFS:
            out.append(("real4", edge, sym, draws))
    return out


def one(job: tuple[int, int, str, str, int | str]) -> dict[str, float] | None:
    ci, di, dgp, edge, ln = job
    ss = np.random.SeedSequence([SEED, ci, di])
    rng = np.random.default_rng(ss)
    sr = EDGES[edge]
    if dgp == "real4":
        d0, p0 = load_close(str(ln))
        days, px = signed_real(d0, p0, sr, rng)
    else:
        days, px = synthetic(dgp, int(ln), sr, rng)
    res = books(days, px)
    return None if res is None else flattery(res)


def summarise(rows: Sequence[dict[str, float]]) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for key in rows[0]:
        v = np.array([r[key] for r in rows])
        v = v[np.isfinite(v)]
        n = len(v)
        sd = float(v.std(ddof=1)) if n > 1 else math.nan
        out[key] = {
            "n": n, "mean": float(v.mean()), "sd": sd, "se": sd / math.sqrt(n),
            "p5": float(np.percentile(v, 5)), "p50": float(np.percentile(v, 50)),
            "p95": float(np.percentile(v, 95)),
        }  # fmt: skip
    return out


def real_gaps() -> dict[str, dict[str, float]]:
    """#347's published per-market C and X Sharpe for the four ETFs (results JSON)."""
    res = json.loads((RESEARCH / "results" / "fastcap-nonstock-1.json").read_text())
    out: dict[str, dict[str, float]] = {}
    for m in res["markets"]:
        if m["name"] in ETFS and m["set"] == "com12":
            f = {
                b: m["mC"][b]["sharpe"] - m["mX"][b]["sharpe"]
                for b in ("fc-ewma10", "slow-d", "rs-42")
            }
            a, b = (date.fromisoformat(x) for x in m["win"])
            out[m["name"]] = {
                "years": (b - a).days / 365.25, "F fc-ewma10": f["fc-ewma10"],
                "F slow-d": f["slow-d"], "G fc-ewma10": f["fc-ewma10"] - f["slow-d"],
                "G rs-42": f["rs-42"] - f["slow-d"],
            }  # fmt: skip
    return out


def pct_of(x: float, v: np.ndarray) -> float:
    return float((v < x).mean() * 100)


# --- report ---


def _c(s: dict[str, float]) -> str:
    return f"{s['mean']:+.3f} ({s['se']:.3f})"


def material(s: dict[str, float]) -> bool:
    return s["mean"] > MATERIAL and s["mean"] > 2 * s["se"]


def fmt(res: dict[str, Any]) -> str:  # noqa: C901
    L = [f"# {IDEA}: tables", "",
         f"Generated {res['generated']} by `research/lib/rulecspeed1.py` ({res['draws']} draws a "
         f"cell, `iid` {max(res['draws'] // 2, 1)}). Card: `research/cards/rulec-speed-1.md`. "
         "F = Sharpe under rule C minus rule X of the same book (own flattery); G = F of the "
         "book minus F of `slow-d` (change of d = book - `slow-d` from X to C). Mean (SE of the "
         f"mean); material = mean > {MATERIAL} and > 2 SE (bold).", ""]  # fmt: skip
    cells = res["cells"]
    for dgp in DGPS:
        for edge in EDGES:
            L += [
                f"## {dgp}, {edge} edge",
                "",
                "| Scored years (mean) | kept | F fc-ewma10 | F ew21 | F ew63 | F slow-d "
                "| F rs-42 "
                "| G fc-ewma10 | SD G fc | 5% / 95% G fc | G ew21 | G ew63 | G rs-42 "
                "| X share fc / slow |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|",
            ]
            for ln in LENGTHS:
                c = cells[f"{dgp}|{edge}|{ln}"]
                s = c["stats"]

                def b(k: str, s: dict[str, Any] = s) -> str:
                    t = _c(s[k])
                    return f"**{t}**" if material(s[k]) else t

                g = s["G fc-ewma10"]
                L.append(
                    f"| {ln} ({s['years']['mean']:.1f}) | {c['kept']}/{c['draws']} "
                    f"| {b('F fc-ewma10')} | {b('F ew21')} | {b('F ew63')} | {b('F slow-d')} "
                    f"| {b('F rs-42')} | {b('G fc-ewma10')} | {g['sd']:.3f} "
                    f"| {g['p5']:+.3f} / {g['p95']:+.3f} | {b('G ew21')} | {b('G ew63')} "
                    f"| {b('G rs-42')} | {s['shareX fc-ewma10']['mean']:.3f} / "
                    f"{s['shareX slow-d']['mean']:.3f} |"
                )
            L.append("")
    L += ["## real4: the four ETFs' own volatility paths, random signs", "",
          "| ETF | edge | scored years | F fc-ewma10 | F slow-d | G fc-ewma10 | SD G | 5% / 95% G "
          "| G rs-42 | real (#347) F fc / F slow / G fc | real G percentile |",
          "|---|---|---:|---:|---:|---:|---:|---|---:|---|---:|"]  # fmt: skip
    for edge in EDGES:
        for sym in ETFS:
            c = cells[f"real4|{edge}|{sym}"]
            s = c["stats"]
            g = s["G fc-ewma10"]
            rg = res["real"][sym]
            L.append(
                f"| {sym} | {edge} | {s['years']['mean']:.1f} | {_c(s['F fc-ewma10'])} "
                f"| {_c(s['F slow-d'])} | {_c(g)} | {g['sd']:.3f} | {g['p5']:+.3f} / "
                f"{g['p95']:+.3f} | {_c(s['G rs-42'])} | {rg['F fc-ewma10']:+.3f} / "
                f"{rg['F slow-d']:+.3f} / {rg['G fc-ewma10']:+.3f} | {c['real_pct']:.0f} |"
            )
    L.append("")
    return "\n".join(L)


def tries_rows(res: dict[str, Any]) -> list[str]:
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")
    rows = []
    for dgp in (*DGPS, "real4"):
        for edge in EDGES:
            keys = [f"{dgp}|{edge}|{x}" for x in (ETFS if dgp == "real4" else LENGTHS)]
            parts = []
            for k in keys:
                s = res["cells"][k]["stats"]
                lab = k.split("|")[2]
                parts.append(
                    f"{lab}: F fc {s['F fc-ewma10']['mean']:+.3f} slow {s['F slow-d']['mean']:+.3f}"
                    f" G {s['G fc-ewma10']['mean']:+.3f} sd {s['G fc-ewma10']['sd']:.3f}"
                )
            n = res["cells"][keys[0]]["draws"]
            txt = (f"methods study (synthetic {dgp}, {edge} edge, {n} draws a cell; rule C minus "
                   f"rule X own Sharpe F and pair G = F fc-ewma10 - F slow-d, T 0.66): "
                   + "; ".join(parts))  # fmt: skip
            rows.append(f"| {now} | {IDEA} | {txt} | note | train | - | - | - | - | - | - |")
    return rows


def run(draws: int, workers: int, limit: int | None = None) -> dict[str, Any]:
    cells = cell_list(draws)
    jobs = [(ci, di, dgp, edge, ln) for ci, (dgp, edge, ln, n) in enumerate(cells)
            for di in range(n if limit is None else min(n, limit))]  # fmt: skip
    with ProcessPoolExecutor(max_workers=workers) as ex:
        outs = list(ex.map(one, jobs, chunksize=4))
    by: dict[int, list[dict[str, float]]] = {}
    for (ci, *_), o in zip(jobs, outs, strict=True):
        if o is not None:
            by.setdefault(ci, []).append(o)
    real = real_gaps()
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    res: dict[str, Any] = {"draws": draws, "cells": {}, "real": real, "generated": now}
    for ci, (dgp, edge, ln, n) in enumerate(cells):
        rows = by.get(ci, [])
        c: dict[str, Any] = {"draws": n if limit is None else min(n, limit), "kept": len(rows),
                             "stats": summarise(rows) if rows else {}}  # fmt: skip
        if dgp == "real4" and rows:
            c["real_pct"] = pct_of(real[str(ln)]["G fc-ewma10"],
                                   np.array([r["G fc-ewma10"] for r in rows]))  # fmt: skip
        res["cells"][f"{dgp}|{edge}|{ln}"] = c
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=200)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--log", action="store_true")
    ap.add_argument("--time", action="store_true", help="time a few series; print no Sharpe")
    a = ap.parse_args()
    if a.time:
        rng = np.random.default_rng(1)
        for ln in (10, 50):
            t0 = time.time()
            days, px = synthetic("garch-slow", ln, 0.0, rng)
            books(days, px)
            print(f"{ln} years: {time.time() - t0:.2f} s")
        return
    res = run(a.draws, a.workers)
    (RESEARCH / "results" / f"{IDEA}.json").write_text(json.dumps(res, indent=1))
    (RESEARCH / "results" / f"{IDEA}.md").write_text(fmt(res))
    if a.log:
        with (RESEARCH / "tries.md").open("a") as f:
            f.write("\n".join(tries_rows(res)) + "\n")
    print(fmt(res))


if __name__ == "__main__":
    main()
