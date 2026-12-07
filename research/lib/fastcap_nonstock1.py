"""fastcap-nonstock-1: fastcap-1's fast cap and reshare-1's re-share timetable on single bond, FX
and commodity markets, pooled, each market with its own volatility-scaled crash calendar.
Card: research/cards/fastcap-nonstock-1.md.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/fastcap_nonstock1.py [--log]

Per market: fastcap_stocks1's sleeve, forecasts and books; rule X (kfair1.expanding_k_x, target
0.66) as the headline, rule C (fastcap_stocks1.build_books) as a labelled check; crash windows by
fastcap1.fast_falls with the drop scaled to the market's own volatility (0.15 x sigma_m / 0.16).
Pooled with fastcap_stocks1.pool (joint stationary bootstrap); K1/K2 judged per unit of mean
share. fastcap1, reshare1, kfair1, fastcap_stocks1 and pooled2 are imported, not edited.
Writes research/results/fastcap-nonstock-1.md (+ .json); `--log` appends the card's tries rows.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from datetime import UTC, date, datetime
from math import comb
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import fastcap_stocks1 as fs  # noqa: E402
import kfair1 as kf  # noqa: E402
import reshare1 as rs  # noqa: E402

IDEA = "fastcap-nonstock-1"
T = 0.66
DROP_REF, VOL_REF = fc.US_DROP, 0.16  # drop_m = 0.15 x sigma_m / 0.16
ANN_SESS = 252.0
BOOKS = fs.BOOKS
TESTED = fs.TESTED
EGB3 = ("IBGS", "IBGM", "IBGL")
COM12 = ("GLD", "SLV", "PPLT", "PALL", "USO", "UNG", "UGA", "CPER", "CORN", "WEAT", "SOYB",
         "CANE")  # fmt: skip
BASKETS = ("DBC", "DBA", "DBB", "BNO")
US_ETF = ("SHY", "IEF", "TLT", "LQD")
TEST_GROUPS = ("usb3", "fx8", "egb3", "com12")
RESEARCH = Path(__file__).resolve().parents[1]

Raw = tuple[str, str, list[date], np.ndarray]


def k4_min(n: int) -> int:
    """Card: the largest k with binomial(n, 0.5) P(X <= k) <= 0.05, plus 2 (23 -> 9, 26 -> 10)."""
    c, tail = 0.0, -1
    for k in range(n + 1):
        c += comb(n, k) / 2**n
        if c > 0.05:
            break
        tail = k
    return tail + 2


def own_drop(days: Sequence[date], px: np.ndarray, win: tuple[date, date]) -> tuple[float, float]:
    """sigma_m (sd of daily log changes on trading days inside the scored window, x sqrt(252))
    and the scaled drop 0.15 x sigma_m / 0.16."""
    d = np.array([win[0] <= x <= win[1] for x in days])
    lr = np.diff(np.log(px))[d[1:]]
    sig = float(lr.std(ddof=1) * math.sqrt(ANN_SESS))
    return sig, DROP_REF * sig / VOL_REF


def per_share_sums(ms: Sequence[fs.Market]) -> dict[str, dict[str, float]]:
    """Card's exposure statement: each market's crash loss and crash + rebound over that book's
    mean daily share, summed over markets."""
    out: dict[str, dict[str, float]] = {}
    for bk in BOOKS:
        loss = cr = 0.0
        for m in ms:
            s = float(m.m[bk]["share"])  # type: ignore[arg-type]
            if s > 0:
                loss += float(m.m[bk]["crash_loss"]) / s  # type: ignore[arg-type]
                cr += float(m.m[bk]["crash_rebound"]) / s  # type: ignore[arg-type]
        out[bk] = {"crash_loss": loss, "crash_rebound": cr}
    return out


def judged(ms: Sequence[fs.Market], k4: int, check: bool) -> dict[str, Any]:
    """fastcap_stocks1.pool plus the card's per-share K1/K2 (the pool's raw kills kept as
    `kills_raw`)."""
    p: dict[str, Any] = fs.pool(ms, k4, check=check)
    ps = per_share_sums(ms)
    p["per_share"] = ps
    p["kills_raw"] = p["kills"]
    p["k4_min"] = k4
    kills = {}
    for v in TESTED:
        r = p["pairs"][f"{v} - slow-d"]
        kills[v] = fs.pooled_kills(ps[v]["crash_loss"], ps["slow-d"]["crash_loss"],
                                   ps[v]["crash_rebound"], ps["slow-d"]["crash_rebound"],
                                   r["D"], r["se"], int(r["pos"]), k4)  # fmt: skip
    p["kills"] = kills
    p["dead"] = {v: any(kills[v].values()) for v in TESTED}
    return p


def run_market(name: str, grp: str, days: list[date], px: np.ndarray) -> dict[str, Any] | None:
    got = fs.market_frame(name, days, px)
    if got is None:
        return None
    fr, level, start = got
    win = fs.scored_window(start, fr.days[-1])
    if win is None:
        return None
    sig_m, drop = own_drop(days, px, win)
    wins = fs.counted(fc.fast_falls(fr.days, level, drop=drop), win)
    wins15 = fs.counted(fc.fast_falls(fr.days, level), win)
    bc, kc = fs.build_books(fr, win)
    o = kf.ords_of(fr.days)
    wk = np.array([d.weekday() < 5 for d in fr.days])
    sf, ss = fr.fast["ewma10"], fr.sig52

    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(fr.ex, fr.gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

    shs = kf.x_share(kf.expanding_k_x(o, ss, T), ss, T)
    shf = kf.x_share(kf.expanding_k_x(o, sf, T), sf, T)
    bx = {"slow-d": ov(shs), "fc-ewma10": ov(shf),
          "rs-42": ov(rs.reshare_targets(shf, shs, wk, fs.N).target)}  # fmt: skip
    plain = ov(np.ones(len(fr.days)))
    calm = fc.calm_mask(fr, win, wins)
    calm15 = fc.calm_mask(fr, win, wins15)
    sl = fr.sl(*win)
    out: dict[str, Any] = {"name": name, "group": grp, "win": win, "sigma": sig_m, "drop": drop,
                           "wins": wins, "wins15": wins15}  # fmt: skip
    for tag, books in (("C", bc), ("X", bx)):
        m = {n: fc.measures(fr, b, win, wins, (), calm) for n, b in books.items()}
        e = {n: b.ex[sl] for n, b in books.items()}
        d = {f"{a} - {b}": fc.sharpe_diff(e[a], e[b]) for a, b in fs.PAIRS}
        out[tag] = fs.Market(name, grp, win, wins, m, d, kc, e, win[0])
        m15 = {n: fc.measures(fr, b, win, wins15, (), calm15) for n, b in books.items()}
        out[tag + "15"] = fs.Market(name, grp, win, wins15, m15, d, kc, e, win[0])
    out["plain"] = fc.measures(fr, plain, win, wins, (), calm)
    return out


# --- data ---


def _spec_raw(s: Any, grp: str) -> Raw:
    days = [date.fromordinal(int(x)) for x in s.d]
    keep = [i for i, d in enumerate(days) if d <= fc.LAST]
    return s.name, grp, [days[i] for i in keep], np.asarray(s.px_ret)[keep]


def load_sets() -> dict[str, list[Raw]]:
    import pooled2 as p2

    def etfs(syms: Sequence[str], grp: str) -> list[Raw]:
        return [(r[0], grp, r[2], r[3]) for r in (fs.load_etf(s) for s in syms)]

    return {
        "usb3": [_spec_raw(s, "usb3") for s in p2.load_bonds()],
        "fx8": [_spec_raw(s, "fx8") for s in p2.load_fx_daily()],
        "egb3": etfs(EGB3, "egb3"),
        "com12": etfs(COM12, "com12"),
        "baskets": etfs(BASKETS, "baskets"),
        "us-etf": etfs(US_ETF, "us-etf"),
    }


# --- report ---


def tries_rows(sets: dict[str, dict[str, Any]]) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    rows = []

    def row(name: str, kind: str, p: dict[str, Any], s: dict[str, float]) -> str:
        return (f"| {now} | {IDEA} | {name} | {kind} | train | {p['first']} | {p['last']} | "
                f"{s['sharpe']:.2f} | {s['total']:+.1%} | {s['mdd']:.1%} | "
                f"{s['turnover']:.2f} |\n")  # fmt: skip

    for key, p in sets.items():
        for bk in BOOKS:
            kind = ("baseline" if bk == "slow-d" else "variant") if key == "ns26" else "robustness"
            rows.append(row(f"{bk}{'-C' if key.endswith('-C') else ''}@{key.removesuffix('-C')}",
                            kind, p, p["sums"][bk]))  # fmt: skip
        if key == "ns26":
            rows.append(row("plain@ns26", "robustness", p, p["plain"]))
    return rows


def _f(x: Any, fmt: str) -> str:
    return format(float(x), fmt)


def fmt_report(res: dict[str, Any]) -> str:  # noqa: C901
    sets: dict[str, dict[str, Any]] = res["sets"]
    out = [
        "# fastcap-nonstock-1: fast cap and re-share on single bond, FX and commodity markets "
        "(tables)",
        "",
        "Card: `cards/fastcap-nonstock-1.md`. Written by `lib/fastcap_nonstock1.py` "
        "(fastcap_stocks1's sleeve, books, pooling; kfair1's rule X; own crash calendar with drop "
        "0.15 x sigma_m / 0.16). Rule X headline (target 0.66); `-C` = rule C check; `-15` = the "
        "unscaled 15% calendar (crash rows only). K1/K2 judged per unit of mean share; raw sums "
        "beside. Pos = markets with d > 0.",
        "",
        "## Pooled differences",
        "",
        "| Set | Markets | Windows | Pair | D | SE (20) | D/SE | SE (260) | Median d | Pos |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for key, p in sets.items():
        if key.endswith("-15"):
            continue
        for pair, r in p["pairs"].items():
            s260 = f"{r['se_260']:.3f}" if "se_260" in r else "-"
            out.append(f"| {key} | {p['markets']} | {p['windows']} | {pair} | {r['D']:+.3f} | "
                       f"{r['se']:.3f} | {r['D'] / r['se']:+.2f} | {s260} | {r['median']:+.3f} | "
                       f"{r['pos']} |")  # fmt: skip
    out += ["", "## Books", "",
            "| Set | Book | Mean share | Mean Sharpe | Crash loss per share (sum) | Crash + "
            "rebound per share (sum) | Crash loss raw | Crash + rebound raw | Calm excess/yr | "
            "Turnover/yr | Median MDD |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for key, p in sets.items():
        for bk in BOOKS:
            s, q = p["sums"][bk], p["per_share"][bk]
            out.append(f"| {key} | {bk} | {s['share']:.3f} | {s['sharpe']:.3f} | "
                       f"{q['crash_loss']:+.3f} | {q['crash_rebound']:+.3f} | "
                       f"{s['crash_loss']:+.3f} | {s['crash_rebound']:+.3f} | "
                       f"{s['calm_mean']:+.2%} | {s['turnover']:.2f} | "
                       f"{s['mdd']:.1%} |")  # fmt: skip
        if "plain" in p:
            s = p["plain"]
            out.append(f"| {key} | plain | {s['share']:.3f} | {s['sharpe']:.3f} | | | "
                       f"{s['crash_loss']:+.3f} | {s['crash_rebound']:+.3f} | "
                       f"{s['calm_mean']:+.2%} | {s['turnover']:.2f} | "
                       f"{s['mdd']:.1%} |")  # fmt: skip
    out += ["", "## Kill conditions (True = kills)", "",
            "| Set | Book | K1 per share (ratio) | K2 per share | K3 | K4 (pos / min) | Dead | "
            "K1 raw (ratio) | K2 raw | Alone (K1-K3, raw) |",
            "|---|---|---|---|---|---|---|---|---|---:|"]  # fmt: skip
    for key, p in sets.items():
        for v in TESTED:
            kl, kr = p["kills"][v], p["kills_raw"][v]
            q, s = p["per_share"], p["sums"]
            r1 = q[v]["crash_loss"] / q["slow-d"]["crash_loss"] if q["slow-d"]["crash_loss"] else 0
            r2 = s[v]["crash_loss"] / s["slow-d"]["crash_loss"] if s["slow-d"]["crash_loss"] else 0
            pos = p["pairs"][f"{v} - slow-d"]["pos"]
            out.append(f"| {key} | {v} | {kl['K1']} ({r1:.2f}) | {kl['K2']} | {kl['K3']} | "
                       f"{kl['K4']} ({pos} / {p['k4_min']}) | {p['dead'][v]} | {kr['K1']} "
                       f"({r2:.2f}) | {kr['K2']} | "
                       f"{p['alone'][v]} of {p['markets']} |")  # fmt: skip
    out += ["", "## Per market (rule X; C beside)", "",
            "| Set | Market | Scored | sigma_m | Drop | Windows (15%) | d fc-slow X (SE) | "
            "d rs-slow X (SE) | d fc-slow C | d rs-slow C | Share slow / fc / rs X | "
            "Crash loss slow / fc / rs X | Crash + rebound slow / fc / rs X | Calm/yr slow / fc / "
            "rs X |",
            "|---|---|---|---:|---:|---|---:|---:|---:|---:|---|---|---|---|"]  # fmt: skip
    for r in res["markets"]:
        mx, dx, dc = r["mX"], r["dX"], r["dC"]

        def c(k: str, f: str, m: dict[str, Any] = mx) -> str:
            return " / ".join(_f(m[b][k], f) for b in BOOKS)

        out.append(
            f"| {r['set']} | {r['name']} | {r['win'][0]}..{r['win'][1]} | {r['sigma']:.3f} | "
            f"{r['drop']:.3f} | {r['nwin']} ({r['nwin15']}) | "
            f"{dx['fc-ewma10 - slow-d']['d']:+.3f} ({dx['fc-ewma10 - slow-d']['se']:.3f}) | "
            f"{dx['rs-42 - slow-d']['d']:+.3f} ({dx['rs-42 - slow-d']['se']:.3f}) | "
            f"{dc['fc-ewma10 - slow-d']['d']:+.3f} | {dc['rs-42 - slow-d']['d']:+.3f} | "
            f"{c('share', '.2f')} | {c('crash_loss', '+.3f')} | {c('crash_rebound', '+.3f')} | "
            f"{c('calm_mean', '+.1%')} |"
        )
    if res.get("dropped"):
        out += ["", "Dropped (never invested or under 5 scored years): "
                + ", ".join(res["dropped"])]  # fmt: skip
    return "\n".join(out) + "\n"


def main() -> None:
    raw = load_sets()
    per: dict[str, list[dict[str, Any]]] = {}
    dropped: list[str] = []
    for key, rows in raw.items():
        per[key] = []
        for name, grp, days, px in rows:
            r = run_market(name, grp, days, px)
            if r is None:
                dropped.append(f"{name} ({key})")
                continue
            per[key].append(r)
            print(f"{key} {name} {r['win'][0]}..{r['win'][1]} sigma {r['sigma']:.3f} "
                  f"windows {len(r['wins'])}", flush=True)  # fmt: skip
    test = [r for g in TEST_GROUPS for r in per[g]]
    k4 = k4_min(len(test))
    sets: dict[str, dict[str, Any]] = {}
    sets["ns26"] = judged([r["X"] for r in test], k4, check=True)
    sets["ns26"]["plain"] = {
        "share": 1.0,
        **{k: float(np.mean([float(r["plain"][k]) for r in test]))
           for k in ("sharpe", "turnover", "calm_mean")},
        **{k: float(np.median([float(r["plain"][k]) for r in test])) for k in ("total", "mdd")},
        **{k: float(sum(float(r["plain"][k]) for r in test))
           for k in ("crash_loss", "crash_rebound")},
    }  # fmt: skip
    sets["ns26-C"] = judged([r["C"] for r in test], k4, check=False)
    sets["ns26-15"] = judged([r["X15"] for r in test], k4, check=False)
    for key in (*TEST_GROUPS, "baskets", "us-etf"):
        ms = [r["X"] for r in per[key]]
        if ms:
            sets[key] = judged(ms, k4_min(len(ms)), check=False)
    bonds = [r["X"] for r in per["usb3"] + per["egb3"]]
    sets["bonds6"] = judged(bonds, k4_min(len(bonds)), check=False)
    mk = [
        {"set": key, "name": r["name"], "win": (str(r["win"][0]), str(r["win"][1])),
         "sigma": r["sigma"], "drop": r["drop"], "nwin": len(r["wins"]),
         "nwin15": len(r["wins15"]), "wins": [(n, str(a), str(z)) for n, a, z in r["wins"]],
         "mX": r["X"].m, "mC": r["C"].m, "dX": r["X"].d, "dC": r["C"].d, "plain": r["plain"]}
        for key, rows in per.items() for r in rows
    ]  # fmt: skip
    res: dict[str, Any] = {"sets": sets, "markets": mk, "dropped": dropped, "k4_min": k4}
    rd = RESEARCH / "results"
    (rd / f"{IDEA}.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    (rd / f"{IDEA}.md").write_text(fmt_report(res))
    if "--log" in sys.argv:
        tries = RESEARCH / "tries.md"
        if f"| {IDEA} | rs-42@ns26 |" not in tries.read_text():
            logged = {k: v for k, v in sets.items() if not k.endswith("-15") and k != "bonds6"}
            with tries.open("a") as fh:
                fh.writelines(tries_rows(logged))
            print("logged tries rows")
    print(fmt_report(res))


if __name__ == "__main__":
    main()
