"""vol-reset-1: own-vol sizing of the `tsmom12` sleeve with daily, weekly or monthly resets,
everything else equal. Card: research/cards/vol-reset-1.md.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/volreset1.py

Frames (the six, US 1926-2025), the sigma52 estimator, the overlay, crash windows and measures
come from fastcap-1 (`fastcap1.py`); the 41 markets, their `tsmom12` and the pooled bootstrap
from pooled-1 (`pooled1.py`, `pooled1_core.py`); the T = 0.66 constant-k rule from reshare-1.
All imported, none edited. New here: decision masks per reset frequency, a session sigma52
(vectorised, same definition as `pooled1_core.sigma52` at the decision session's close), and the
pooled frequency contrast. `main` appends the card's rows to `tries.md` (first run only) and
writes `research/results/vol-reset-1.md` (+ `.json`). Nothing after 2025-10-31 is read.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import reshare1 as rs  # noqa: E402

IDEA = "vol-reset-1"
T = rs.T  # 0.66
FREQS = ("d", "w", "m")
# setting: (band, cost, expanding k)
SETTINGS: dict[str, tuple[float, float, bool]] = {
    "": (fc.BAND, fc.COST, False),
    "-c15": (fc.BAND, 0.0015, False),
    "-c30": (fc.BAND, 0.0030, False),
    "-b0": (0.0, fc.COST, False),
    "-x": (fc.BAND, fc.COST, True),
}
POOLED_SETTINGS = ("", "-c15", "-c30", "-b0")


# --- decision masks ---


def day_masks(days: Sequence[date]) -> dict[str, np.ndarray]:
    """Calendar-day frames: every day, Fridays, the 1st of each month."""
    return {
        "d": np.ones(len(days), dtype=bool),
        "w": np.array([d.weekday() == 4 for d in days]),
        "m": np.array([d.day == 1 for d in days]),
    }


def session_masks(d: np.ndarray) -> dict[str, np.ndarray]:
    """Session ordinals: every session, the last session of each Monday-Sunday week, the
    first session of each month."""
    n = len(d)
    wk = (d.astype(np.int64) - 1) // 7  # ordinal 1 (0001-01-01) is a Monday
    w = np.ones(n, dtype=bool)
    w[:-1] = wk[1:] != wk[:-1]
    mon = np.array([date.fromordinal(int(o)).year * 12 + date.fromordinal(int(o)).month
                    for o in d])  # fmt: skip
    m = np.zeros(n, dtype=bool)
    m[1:] = mon[1:] != mon[:-1]
    return {"d": np.ones(n, dtype=bool), "w": w, "m": m}


def session_sigma52(d: np.ndarray, x: np.ndarray, start: int) -> np.ndarray:
    """sigma52 known at the close of each session j: std (ddof 1) x sqrt 52 of the sums of x
    over the 52 complete Monday-Sunday weeks ending on or before d[j] (weeks without sessions
    count 0); nan unless the first of those weeks starts on or after d[start]."""
    o = d.astype(np.int64)
    wk = (o - 1) // 7
    w0 = int(wk[0])
    sums = np.zeros(int(wk[-1]) - w0 + 1)
    np.add.at(sums, wk[start:] - w0, x[start:])
    # last complete week at session j: its own week if d[j] is a Sunday, else the one before
    last = wk - w0 - np.where((o - 1) % 7 == 6, 0, 1)
    c1 = np.concatenate([[0.0], np.cumsum(sums)])
    c2 = np.concatenate([[0.0], np.cumsum(sums * sums)])
    out = np.full(len(d), np.nan)
    first_ok = int(wk[start]) - w0 + (0 if (int(o[start]) - 1) % 7 == 0 else 1)
    ok = (last - 51 >= first_ok) & (last >= 0)
    hi = last[ok] + 1
    lo = hi - 52
    s1 = c1[hi] - c1[lo]
    s2 = c2[hi] - c2[lo]
    var = np.maximum((s2 - s1 * s1 / 52) / 51, 0.0)
    out[ok] = np.sqrt(var) * math.sqrt(52)
    return out


def book(
    ex: np.ndarray, gross: np.ndarray, sigma: np.ndarray, k: float | np.ndarray,
    mask: np.ndarray, band: float, cost: float, warm: float | None = None,
) -> fc.Book:  # fmt: skip
    """min(1, k / sigma) decided on mask days, applied two steps later (fastcap-1's LAG),
    through fastcap-1's overlay."""
    return fc.overlay(ex, gross, fc.plan(sigma, k, mask, fc.LAG, warm), band, cost)


def matched(
    ex: np.ndarray, gross: np.ndarray, sigma: np.ndarray, mask: np.ndarray, win: slice,
    band: float, cost: float,
) -> tuple[float, fc.Book]:  # fmt: skip
    """Constant k with mean daily share T over `win` (reshare-1's rule)."""

    def build(k: float) -> fc.Book:
        return book(ex, gross, sigma, k, mask, band, cost)

    return rs.match(build, win)


# --- frames (the six, US) ---


@dataclass
class Result:
    books: dict[str, dict[str, dict[str, object]]] = field(default_factory=dict)
    diffs: dict[str, dict[str, dict[str, float]]] = field(default_factory=dict)
    k: dict[str, dict[str, float]] = field(default_factory=dict)
    wins: dict[str, tuple[str, str]] = field(default_factory=dict)
    pooled: dict[str, object] = field(default_factory=dict)


def run_frame(
    fr: fc.Frame, key: str, win: tuple[date, date], deciding: Sequence[fc.Window],
    shown: Sequence[fc.Window], res: Result,
) -> None:  # fmt: skip
    days = fr.days
    sl = fr.sl(*win)
    masks = day_masks(days)
    every = masks["d"]
    kx = fc.expanding_k(days, fr.sig52, every)
    books: dict[str, fc.Book] = {}
    ks: dict[str, float] = {}
    for st, (band, cost, expanding) in SETTINGS.items():
        for f in FREQS:
            name = f"ov-{f}{st}"
            if expanding:
                books[name] = book(fr.ex, fr.gross, fr.sig52, kx, masks[f], band, cost, fc.TARGET)
            else:
                ks[name], books[name] = matched(fr.ex, fr.gross, fr.sig52, masks[f], sl, band, cost)
    books["own_vol_70"] = fc.overlay(fr.ex, fr.gross, fc.frozen_ownvol(days, fr.sig52), 0.0)
    res.wins[key] = (str(win[0]), str(win[1]))
    res.k[key] = ks
    calm = fc.calm_mask(fr, win, list(deciding) + list(shown))
    res.books[key] = {n: fc.measures(fr, b, win, deciding, shown, calm) for n, b in books.items()}
    for m in res.books[key].values():
        m.pop("windows")
    e = {n: b.ex[sl] for n, b in books.items()}
    pairs = []
    for st in SETTINGS:
        pairs += [(f"ov-d{st}", f"ov-m{st}"), (f"ov-w{st}", f"ov-m{st}"),
                  (f"ov-d{st}", f"ov-w{st}")]  # fmt: skip
    pairs += [("ov-d", "own_vol_70"), ("ov-m-x", "own_vol_70"), ("ov-m", "ov-m-x")]
    res.diffs[key] = {f"{a} - {b}": fc.sharpe_diff(e[a], e[b]) for a, b in pairs}


# --- pooled-41 ---


def market_books(
    d: np.ndarray, x: np.ndarray, g: np.ndarray, start: int
) -> tuple[int, dict[str, fc.Book], dict[str, float]]:
    """Own-vol books on one market's `tsmom12` session returns x (gross g, scored from session
    `start`): returns the first scored session (sigma52 known + LAG) and the books."""
    sig = session_sigma52(d, x, start)
    fin = np.flatnonzero(np.isfinite(sig))
    s0 = int(fin[0]) + fc.LAG
    win = slice(s0, len(d))
    masks = session_masks(d)
    ex = np.where(np.arange(len(d)) >= start, x, 0.0)
    books: dict[str, fc.Book] = {}
    ks: dict[str, float] = {}
    for st in POOLED_SETTINGS:
        band, cost, _ = SETTINGS[st]
        for f in FREQS:
            name = f"ov-{f}{st}"
            ks[name], books[name] = matched(ex, g, sig, masks[f], win, band, cost)
    return s0, books, ks


def pooled_run(markets: list[object]) -> dict[str, object]:
    import pooled1 as p1
    import pooled1_core as pc

    out_m: list[pc.Market] = []
    rows: list[dict[str, object]] = []
    for mk in markets:
        assert isinstance(mk, pc.Market)
        s0, bk, ks = market_books(mk.d, mk.daily["tsmom12"], mk.pos["tsmom12"], mk.start)
        nm = pc.Market(mk.name, mk.group, mk.d, mk.px, s0)
        for n, b in bk.items():
            nm.daily[n] = b.ex
        out_m.append(nm)
        yrs = (int(mk.d[-1]) - int(mk.d[s0])) / 365.25
        st = {}
        for n, b in bk.items():
            f, w = pc.weekly(mk.d, b.ex, s0)
            eq = np.cumprod(1 + w)
            st[n] = {
                "sharpe": pc.sharpe(w),
                "total": float(eq[-1] - 1),
                "mdd": float((1 - eq / np.maximum.accumulate(eq)).max()),
                "turnover": float(b.traded[s0:].sum() / yrs),
                "share": float(b.share[s0:].mean()),
            }
        rows.append({"name": mk.name, "group": mk.group,
                     "from": str(date.fromordinal(int(mk.d[s0]))),
                     "to": str(date.fromordinal(int(mk.d[-1]))), "stats": st, "k": ks})  # fmt: skip
    res: dict[str, object] = {"markets": rows, "contrasts": {}}
    groups = np.array([m.group for m in out_m])
    sets = {"all": np.ones(len(out_m), bool), **{g: groups == g for g in p1.GROUPS}}
    for st in POOLED_SETTINGS:
        rules = [f"ov-m{st}", f"ov-d{st}", f"ov-w{st}"]
        p = pc.panel(out_m, rules)
        bt = pc.bootstrap(p, sets, p1.BLOCK, p1.DRAWS, p1.SEED)
        sel = p.cal < p1.PRE.toordinal()
        pre_mask = (~np.isnan(p.R[0][:, sel])).sum(-1) >= p1.PRE_MIN_WEEKS
        bt_pre = pc.bootstrap(p, {"pre": pre_mask}, p1.BLOCK, p1.DRAWS, p1.SEED, sel=sel)
        for v, r in enumerate(rules[1:]):
            c = {s: vars(pc.pooled(bt, s, v)) for s in sets}
            c["pre1994"] = vars(pc.pooled(bt_pre, "pre", v))
            c["pre1994"]["markets"] = int(pre_mask.sum())
            res["contrasts"][f"{r} - {rules[0]}"] = c  # type: ignore[index]
    return res


# --- verdict, logging, report ---


def verdict(res: Result, a: str = "ov-d", b: str = "ov-m") -> dict[str, bool]:
    """Card pass rule: True = the condition holds (a pass needs all three)."""
    us = res.diffs["us US-A"][f"{a} - {b}"]
    pl = res.pooled["contrasts"][f"{a} - {b}"]["all"]  # type: ignore[index]
    six = res.diffs["six S"][f"{a} - {b}"]
    return {
        "P1": us["d"] / us["se"] >= 1,
        "P2": float(pl["z"]) >= 1,
        "P3": six["d"] > 0,
    }


def kind(name: str) -> str:
    return "baseline" if name == "ov-m" else "robustness"


def tries_rows(res: Result) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    rows = []
    for key, books in res.books.items():
        a, b = res.wins[key]
        for name, m in books.items():
            if name in ("ov-d", "own_vol_70"):
                continue  # reshare-1's slow-d and fastcap-1's own_vol_70: tie-backs, logged there
            rows.append(
                f"| {now} | {IDEA} | {name}@{key.replace(' ', '-')} | {kind(name)} | train "
                f"| {a} | {b} | {m['sharpe']:.2f} | {m['total']:+.1%} | {m['mdd']:.1%} | "
                f"{m['turnover']:.2f} |\n"
            )
    mk = res.pooled["markets"]
    assert isinstance(mk, list)
    first = min(r["from"] for r in mk)
    last = max(r["to"] for r in mk)
    con = res.pooled["contrasts"]
    assert isinstance(con, dict)
    for st in POOLED_SETTINGS:
        for f in FREQS:
            n = f"ov-{f}{st}"
            sh = float(np.mean([r["stats"][n]["sharpe"] for r in mk]))
            note = ""
            if f != "m":
                c = con[f"{n} - ov-m{st}"]["all"]
                note = (f" (pooled dSharpe vs ov-m{st} {c['D']:+.3f}, SE {c['se']:.3f}, "
                        f"z {c['z']:+.2f}; weekly Sharpe)")  # fmt: skip
            kd = "variant" if n in ("ov-d", "ov-w") else ("baseline" if n == "ov-m" else
                                                           "robustness")  # fmt: skip
            rows.append(f"| {now} | {IDEA} | {n}@pooled-41{note} | {kd} | train | {first} | "
                        f"{last} | {sh:.2f} | - | - | - |\n")  # fmt: skip
    for r in mk:
        for n in ("ov-d", "ov-w", "ov-m"):
            s = r["stats"][n]
            rows.append(f"| {now} | {IDEA} | {n}@{r['group']}-{r['name']} | robustness | train | "
                        f"{r['from']} | {r['to']} | {s['sharpe']:.2f} | {s['total']:+.1%} | "
                        f"{s['mdd']:.1%} | {s['turnover']:.2f} |\n")  # fmt: skip
    return rows


def fmt_report(res: Result) -> str:
    out = [
        "# vol-reset-1: own-vol reset frequency on `tsmom12` (tables)",
        "",
        "Card: `cards/vol-reset-1.md`. Written by `lib/volreset1.py`. Books: the `tsmom12` "
        "sleeve x min(1, k / sigma52) + bills, decided daily (`ov-d`), on Fridays / the last "
        "session of the week (`ov-w`) or on the 1st / first session of the month (`ov-m`), "
        "applied two steps later, band 0.05, 5 bps a reset; k constant in-sample for a mean "
        f"daily share of {T} (except `-x`: expanding k aiming at 0.70). `-c15`/`-c30`: 15/30 bps "
        "a reset; `-b0`: no band. d = paired stationary bootstrap (block 20, 2,000 draws) on "
        "frames; pooled D = mean per-market weekly Sharpe difference, joint 52-week block "
        "bootstrap (pooled-1).",
        "",
    ]
    for key, books in res.books.items():
        a, b = res.wins[key]
        out += [f"## {key}: {a}..{b}", "",
                "| Book | Share | Sharpe | Growth/yr | MDD | Crash loss | Crash + rebound | "
                "Calm excess/yr | Turnover/yr | Resets/yr | Cost/yr |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
        for n, m in books.items():
            out.append(
                f"| {n} | {m['share']:.3f} | {m['sharpe']:.3f} | {m['cagr']:.1%} | "
                f"{m['mdd']:.1%} | {m['crash_loss']:+.3f} | {m['crash_rebound']:+.3f} | "
                f"{m['calm_mean']:+.2%} | {m['turnover']:.2f} | {m['resets']:.1f} | "
                f"{m['cost']:.3%} |"
            )
        out += ["", "| Sharpe difference | d | SE | d/SE | p |", "|---|---:|---:|---:|---:|"]
        for pair, dd in res.diffs[key].items():
            out.append(f"| {pair} | {dd['d']:+.3f} | {dd['se']:.3f} | "
                       f"{dd['d'] / dd['se']:+.2f} | {dd['p']:.3f} |")  # fmt: skip
        out += ["", "k: " + ", ".join(f"{n} {v:.4f}" for n, v in res.k[key].items()), ""]
    con = res.pooled["contrasts"]
    assert isinstance(con, dict)
    out += ["## pooled-41", "", "| Contrast | Set | D | SE | z | markets > 0 | n |",
            "|---|---|---:|---:|---:|---:|---:|"]  # fmt: skip
    for c, sets in con.items():
        for s, p in sets.items():
            out.append(f"| {c} | {s} | {p['D']:+.4f} | {p['se']:.4f} | {p['z']:+.2f} | "
                       f"{p['n_pos']} | {p['n']} |")  # fmt: skip
    mk = res.pooled["markets"]
    assert isinstance(mk, list)
    out += ["", "Per market (weekly Sharpe; turnover a year):", "",
            "| Market | Group | From | ov-d | ov-w | ov-m | d - m | Turnover d / w / m |",
            "|---|---|---|---:|---:|---:|---:|---|"]  # fmt: skip
    for r in mk:
        s = r["stats"]
        out.append(
            f"| {r['name']} | {r['group']} | {r['from']} | {s['ov-d']['sharpe']:.3f} | "
            f"{s['ov-w']['sharpe']:.3f} | {s['ov-m']['sharpe']:.3f} | "
            f"{s['ov-d']['sharpe'] - s['ov-m']['sharpe']:+.3f} | {s['ov-d']['turnover']:.2f} / "
            f"{s['ov-w']['turnover']:.2f} / {s['ov-m']['turnover']:.2f} |"
        )
    mean_t = {n: float(np.mean([r["stats"][n]["turnover"] for r in mk])) for n in
              ("ov-d", "ov-w", "ov-m")}  # fmt: skip
    out += ["", "Mean turnover a year: " + ", ".join(f"{n} {v:.2f}" for n, v in mean_t.items())]
    out += ["", "## Verdict (card pass rule; True = holds)", ""]
    for a in ("ov-d", "ov-w"):
        out.append(f"- {a} - ov-m: {verdict(res, a)}")
    return "\n".join(out) + "\n"


def main() -> None:
    import harness
    import pooled1 as p1
    import pooled1_core as pc

    res = Result()
    fr6, _ = fc.six()
    run_frame(fr6, "six S", (date(1997, 2, 1), fc.LAST), fc.F6, fc.SHOWN, res)
    print("six done", flush=True)
    fru, level = fc.us()
    allw = fc.fast_falls(fru.days, level)
    for key, win in (("us US-A", (date(1930, 7, 1), date(1993, 12, 31))),
                     ("us US-B", (date(1994, 1, 1), fc.LAST))):  # fmt: skip
        ws = [w for w in allw if w[1] >= win[0] and w[2] + timedelta(days=fc.REBOUND) <= win[1]]
        run_frame(fru, key, win, ws, (), res)
        print(key, "done", flush=True)
    raw = p1.load_all()
    markets: list[object] = []
    for name, grp, days, px in raw:
        d = np.array([x.toordinal() for x in days])
        markets.append(pc.run_market(name, grp, d, px))
    print("markets built", flush=True)
    res.pooled = pooled_run(markets)
    res_dir = harness.RESEARCH / "results"
    (res_dir / "vol-reset-1.md").write_text(fmt_report(res))
    dump = {"books": res.books, "diffs": res.diffs, "k": res.k, "wins": res.wins,
            "pooled": res.pooled,
            "verdict": {a: verdict(res, a) for a in ("ov-d", "ov-w")}}  # fmt: skip
    (res_dir / "vol-reset-1.json").write_text(json.dumps(dump, indent=1) + "\n")
    if f"| {IDEA} | ov-d@pooled-41" not in harness.TRIES.read_text():
        with harness.TRIES.open("a") as fh:
            fh.writelines(tries_rows(res))
        print("logged tries rows")
    print(fmt_report(res))


if __name__ == "__main__":
    main()
