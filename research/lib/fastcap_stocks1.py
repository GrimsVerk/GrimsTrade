"""fastcap-stocks-1: fastcap-1's fast cap and reshare-1's re-share timetable on single stock
markets, pooled. Card: research/cards/fastcap-stocks-1.md.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/fastcap_stocks1.py [--log]

Per market: fastcap-1's paper `tsmom12` sleeve on the index (bill rate 0), sigma52 and 10-day
EWMA forecasts, three books (`slow-d`, `fc-ewma10`, `rs-42`), each with a constant in-sample k
for a mean daily share of 0.66 (reshare-1's rule), fastcap-1's fast-crash windows from the
market's own index. Pooled over a set of markets: the mean per-market Sharpe difference with a
joint stationary block bootstrap of calendar days (the same days for every market), the summed
crash measures, and the count of markets with d > 0. `fastcap1.py`, `reshare1.py`,
`pooled1.py` are imported, not edited. Writes research/results/fastcap-stocks-1.md (+ .json);
`--log` appends the card's rows to research/tries.md (first run only).
"""

from __future__ import annotations

import csv
import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import reshare1 as rs  # noqa: E402

IDEA = "fastcap-stocks-1"
T = rs.T  # 0.66
N = rs.N_MAIN  # 42
WARM_DAYS = 371  # scored window starts on the first 1st at least this long after first invested
MIN_YEARS = 5.0
BLOCK, CHECK_BLOCK, DRAWS, SEED = 20.0, 260.0, 2000, 0
K4_MIN = 9  # of 23 test markets with d > 0
BOOKS = ("slow-d", "fc-ewma10", "rs-42")
PAIRS = (("fc-ewma10", "slow-d"), ("rs-42", "slow-d"), ("rs-42", "fc-ewma10"))
TESTED = ("fc-ewma10", "rs-42")
ETF_US = ("IWM", "VNQ")
ETF_X = ("EFA", "EEM")
RESEARCH = Path(__file__).resolve().parents[1]

Raw = tuple[str, str, list[date], np.ndarray]  # name, group, days, closes


# --- per market ---


def first_first(d: date) -> date:
    """The first 1st of a month on or after d."""
    if d.day == 1:
        return d
    return date(d.year + (d.month == 12), d.month % 12 + 1, 1)


def market_frame(
    name: str, days: Sequence[date], px: np.ndarray
) -> tuple[fc.Frame, np.ndarray, date] | None:
    """fastcap-1's paper sleeve on one index with the bill rate at 0 (excess = position x
    return), on a calendar grid; returns the frame, the index level on the grid and the
    sleeve's first invested day (None if never invested)."""
    tdays = list(days[1:])
    ret = [float(x) for x in px[1:] / px[:-1] - 1]
    ex_d, _rf, gross_f = fc.us_sleeve(tdays, ret, [0.0] * len(ret))
    start = next((d for d in tdays if gross_f(d) > 0), None)
    if start is None:
        return None
    end = min(tdays[-1], fc.LAST)
    grid = fc.cal_days(tdays[0], end)
    ex = np.array([ex_d.get(d, 0.0) for d in grid])
    fr = fc.Frame(name, grid, ex, np.zeros(len(grid)), np.array([gross_f(d) for d in grid]),
                  fc.sig52_series(ex_d, start, grid))  # fmt: skip
    fr.fast["ewma10"] = fc.ewma_sigma(ex, fr.idx(start), 10)
    level = fc.asof(tdays, np.cumprod(1 + np.array(ret)), grid)
    return fr, level, start


def scored_window(start: date, end: date) -> tuple[date, date] | None:
    a = first_first(start + timedelta(days=WARM_DAYS))
    if (end - a).days / 365.25 < MIN_YEARS:
        return None
    return a, end


def counted(wins: Sequence[fc.Window], win: tuple[date, date]) -> list[fc.Window]:
    """Windows whose peak lies in the scored window and whose trough + 91 is inside it."""
    return [w for w in wins if win[0] <= w[1] <= win[1]
            and w[2] + timedelta(days=fc.REBOUND) <= win[1]]  # fmt: skip


def build_books(
    fr: fc.Frame, win: tuple[date, date]
) -> tuple[dict[str, fc.Book], dict[str, float]]:
    """The three books, each with a constant in-sample k for a mean share T over `win`."""
    sl = fr.sl(*win)
    wk = np.array([d.weekday() < 5 for d in fr.days])
    sf, ss = fr.fast["ewma10"], fr.sig52

    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(fr.ex, fr.gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

    books: dict[str, fc.Book] = {}
    ks, books["slow-d"] = rs.match(lambda k: ov(rs.share(k, ss)), sl)
    kf, books["fc-ewma10"] = rs.match(lambda k: ov(rs.share(k, sf)), sl)

    def build(c: float) -> fc.Book:
        return ov(rs.reshare_targets(rs.share(c * kf, sf), rs.share(c * ks, ss), wk, N).target)

    c, books["rs-42"] = rs.match(build, sl)
    return books, {"slow-d": ks, "fc-ewma10": kf, "rs-42 scale": c}


@dataclass
class Market:
    name: str
    group: str
    win: tuple[date, date]
    wins: list[fc.Window]
    m: dict[str, dict[str, object]]  # book -> fastcap1.measures
    d: dict[str, dict[str, float]]  # "a - b" -> sharpe_diff
    k: dict[str, float]
    ex: dict[str, np.ndarray]  # book -> excess on the scored window
    days0: date  # first scored day


def run_market(name: str, group: str, days: Sequence[date], px: np.ndarray) -> Market | None:
    got = market_frame(name, days, px)
    if got is None:
        return None
    fr, level, start = got
    win = scored_window(start, fr.days[-1])
    if win is None:
        return None
    wins = counted(fc.fast_falls(fr.days, level), win)
    books, k = build_books(fr, win)
    calm = fc.calm_mask(fr, win, wins)
    m = {n: fc.measures(fr, b, win, wins, (), calm) for n, b in books.items()}
    sl = fr.sl(*win)
    e = {n: b.ex[sl] for n, b in books.items()}
    d = {f"{a} - {b}": fc.sharpe_diff(e[a], e[b]) for a, b in PAIRS}
    return Market(name, group, win, wins, m, d, k, e, win[0])


# --- pooling ---


def joint_sharpes(
    xs: Sequence[np.ndarray], offs: Sequence[int], n: int, idx: np.ndarray
) -> np.ndarray:
    """Sharpe (365) of each series on the resampled common-grid days `idx` (series j covers grid
    days offs[j] .. offs[j] + len - 1; days outside are skipped)."""
    out = np.full(len(xs), np.nan)
    for j, (x, o) in enumerate(zip(xs, offs, strict=True)):
        p = idx - o
        p = p[(p >= 0) & (p < len(x))]
        if len(p) < 3:
            continue
        v = x[p]
        sd = v.std(ddof=1)
        if sd > 0:
            out[j] = v.mean() / sd * math.sqrt(365)
    return out


def pooled_se(
    a: Sequence[np.ndarray], b: Sequence[np.ndarray], offs: Sequence[int], n: int,
    block: float = BLOCK, draws: int = DRAWS, seed: int = SEED,
) -> tuple[float, np.ndarray]:  # fmt: skip
    """Joint stationary block bootstrap of the common grid (same days for every market): SE of
    the mean over markets of Sharpe(a_j) - Sharpe(b_j); also returns the draws."""
    rng = np.random.default_rng(seed)
    out = np.empty(draws)
    for r in range(draws):
        idx = fc.stationary_idx(n, block, rng)
        out[r] = np.nanmean(joint_sharpes(a, offs, n, idx) - joint_sharpes(b, offs, n, idx))
    return float(out.std(ddof=1)), out


def pooled_kills(
    loss_v: float, loss_t: float, cr_v: float, cr_t: float, d: float, se: float, pos: int,
    k4_min: int,
) -> dict[str, bool]:  # fmt: skip
    """Card's pooled kill rule: True = the condition kills."""
    return {
        "K1": loss_t <= 0 or loss_v > 0.75 * loss_t,
        "K2": cr_v < cr_t,
        "K3": d / se < -1,
        "K4": pos < k4_min,
    }


def pool(ms: Sequence[Market], k4_min: int, check: bool = True) -> dict[str, object]:
    g0 = min(m.days0 for m in ms)
    offs = [(m.days0 - g0).days for m in ms]
    n = max(o + len(m.ex["slow-d"]) for o, m in zip(offs, ms, strict=True))
    out: dict[str, object] = {"markets": len(ms), "first": str(g0),
                              "last": str(max(m.win[1] for m in ms))}  # fmt: skip
    pairs: dict[str, dict[str, float]] = {}
    for a, b in PAIRS:
        key = f"{a} - {b}"
        ds = np.array([m.d[key]["d"] for m in ms])
        se, _ = pooled_se([m.ex[a] for m in ms], [m.ex[b] for m in ms], offs, n)
        row = {"D": float(ds.mean()), "se": se, "pos": int((ds > 0).sum()),
               "median": float(np.median(ds))}  # fmt: skip
        if check:
            row["se_260"], _ = pooled_se([m.ex[a] for m in ms], [m.ex[b] for m in ms], offs, n,
                                         block=CHECK_BLOCK)  # fmt: skip
        pairs[key] = row
    out["pairs"] = pairs
    sums = {
        bk: {
            "crash_loss": sum(float(m.m[bk]["crash_loss"]) for m in ms),  # type: ignore[arg-type]
            "crash_rebound": sum(float(m.m[bk]["crash_rebound"]) for m in ms),  # type: ignore[arg-type]
            "calm_mean": float(np.nanmean([float(m.m[bk]["calm_mean"]) for m in ms])),  # type: ignore[arg-type]
            "sharpe": float(np.mean([float(m.m[bk]["sharpe"]) for m in ms])),  # type: ignore[arg-type]
            "share": float(np.mean([float(m.m[bk]["share"]) for m in ms])),  # type: ignore[arg-type]
            "turnover": float(np.mean([float(m.m[bk]["turnover"]) for m in ms])),  # type: ignore[arg-type]
            "total": float(np.median([float(m.m[bk]["total"]) for m in ms])),  # type: ignore[arg-type]
            "mdd": float(np.median([float(m.m[bk]["mdd"]) for m in ms])),  # type: ignore[arg-type]
        }
        for bk in BOOKS
    }
    out["sums"] = sums
    out["windows"] = sum(len(m.wins) for m in ms)
    kills = {}
    for v in TESTED:
        p = pairs[f"{v} - slow-d"]
        kills[v] = pooled_kills(sums[v]["crash_loss"], sums["slow-d"]["crash_loss"],
                                sums[v]["crash_rebound"], sums["slow-d"]["crash_rebound"],
                                p["D"], p["se"], int(p["pos"]), k4_min)  # fmt: skip
    out["kills"] = kills
    out["alone"] = {
        v: sum(1 for m in ms if not any(fc.verdict(m.m[v], m.m["slow-d"],
                                                   m.d[f"{v} - slow-d"]).values()))
        for v in TESTED
    }  # fmt: skip
    return out


# --- data ---


def load_etf(sym: str) -> Raw:
    import harness  # the held bar copy (P0, reproduction only)

    days, px = [], []
    with harness.bar_path(sym, "adj").open(newline="") as f:
        for row in csv.DictReader(f):
            d = date.fromisoformat(row["date"])
            if d > fc.LAST:
                break
            days.append(d)
            px.append(float(row["close"]))
    return sym, "ETF", days, np.array(px)


def load_sets() -> dict[str, list[Raw]]:
    import pooled1 as p1

    idx = p1.load_indices()
    return {
        "dev13": [r for r in idx if r[1] == "DEV13"],
        "wide10": [r for r in idx if r[1] == "WIDE10"],
        "us10": p1.load_us10(),
        "etf-us": [load_etf(s) for s in ETF_US],
        "efa-eem": [load_etf(s) for s in ETF_X],
    }


# --- report ---


def tries_rows(sets: dict[str, dict[str, object]]) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    rows = []
    for key, p in sets.items():
        for bk in BOOKS:
            s = p["sums"][bk]  # type: ignore[index]
            if key == "nonus23":
                kind = "baseline" if bk == "slow-d" else "variant"
            else:
                kind = "robustness"
            rows.append(
                f"| {now} | {IDEA} | {bk}@{key} | {kind} | train | {p['first']} | {p['last']} | "
                f"{s['sharpe']:.2f} | {s['total']:+.1%} | {s['mdd']:.1%} | {s['turnover']:.2f} |\n"
            )
    return rows


def fmt(res: dict[str, object]) -> str:
    sets: dict[str, dict[str, object]] = res["sets"]  # type: ignore[assignment]
    mk: dict[str, list[dict[str, object]]] = res["markets"]  # type: ignore[assignment]
    out = [
        "# fastcap-stocks-1: fast cap and re-share on single stock markets (tables)",
        "",
        "Card: `cards/fastcap-stocks-1.md`. Written by `lib/fastcap_stocks1.py` (fastcap-1's "
        "sleeve, forecasts, overlay, windows and measures; reshare-1's state machine and k rule). "
        "Per market: paper `tsmom12` on the index (cash at 0), books `slow-d` (sigma52 own-vol), "
        "`fc-ewma10` (10-day EWMA cap), `rs-42` (fast cap + 42-weekday re-share), lag 2, band "
        f"0.05, 5 bps a reset, each with a constant in-sample k for a mean daily share of {T}. "
        "D = mean per-market Sharpe difference; SE = joint stationary block bootstrap of calendar "
        "days (mean block 20; 260 as a check), 2,000 draws. Crash measures summed over every "
        "market's own fast-crash windows (15% below the 92-day high). Pos = markets with d > 0; "
        "alone = markets that pass K1-K3 on their own.",
        "",
        "## Pooled",
        "",
        "| Set | Markets | Windows | Pair | D | SE (20) | D/SE | SE (260) | Median d | Pos |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for key, p in sets.items():
        for pair, r in p["pairs"].items():  # type: ignore[attr-defined]
            s260 = f"{r['se_260']:.3f}" if "se_260" in r else "-"
            out.append(f"| {key} | {p['markets']} | {p['windows']} | {pair} | {r['D']:+.3f} | "
                       f"{r['se']:.3f} | {r['D'] / r['se']:+.2f} | {s260} | {r['median']:+.3f} | "
                       f"{r['pos']} |")  # fmt: skip
    out += ["", "| Set | Book | Mean share | Mean Sharpe | Crash loss (sum) | Crash + rebound "
            "(sum) | Calm excess/yr (mean) | Turnover/yr | Median MDD |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for key, p in sets.items():
        for bk in BOOKS:
            s = p["sums"][bk]  # type: ignore[index]
            out.append(f"| {key} | {bk} | {s['share']:.3f} | {s['sharpe']:.3f} | "
                       f"{s['crash_loss']:+.3f} | {s['crash_rebound']:+.3f} | "
                       f"{s['calm_mean']:+.2%} | {s['turnover']:.2f} | "
                       f"{s['mdd']:.1%} |")  # fmt: skip
    out += [
        "",
        "| Set | Book | K1 | K2 | K3 | K4 | Alone (K1-K3) |",
        "|---|---|---|---|---|---|---:|",
    ]
    for key, p in sets.items():
        for v, kl in p["kills"].items():  # type: ignore[attr-defined]
            out.append(f"| {key} | {v} | {kl['K1']} | {kl['K2']} | {kl['K3']} | {kl['K4']} | "
                       f"{p['alone'][v]} of {p['markets']} |")  # type: ignore[index]  # fmt: skip
    out += ["", "## Per market", "",
            "| Set | Market | Scored | Windows | d fc-slow (SE) | d rs-slow (SE) | d rs-fc (SE) | "
            "Crash loss slow / fc / rs | Crash + rebound slow / fc / rs | Calm/yr slow / fc / rs |",
            "|---|---|---|---:|---:|---:|---:|---|---|---|"]  # fmt: skip
    for key, rows in mk.items():
        for r in rows:
            m = r["m"]  # type: ignore[index]
            dd = r["d"]  # type: ignore[index]

            def c(k: str, m: dict = m) -> str:  # type: ignore[type-arg]
                return " / ".join(f"{float(m[b][k]):+.3f}" for b in BOOKS)

            cm = " / ".join(f"{float(m[b]['calm_mean']):+.1%}" for b in BOOKS)
            ds = " | ".join(f"{dd[f'{a} - {b}']['d']:+.3f} ({dd[f'{a} - {b}']['se']:.3f})"
                            for a, b in PAIRS)  # fmt: skip
            out.append(f"| {key} | {r['name']} | {r['win'][0]}..{r['win'][1]} | {r['nwin']} | "
                       f"{ds} | {c('crash_loss')} | {c('crash_rebound')} | {cm} |")  # type: ignore[index]  # fmt: skip
    if res.get("dropped"):
        out += [
            "",
            "Dropped (never invested or under 5 scored years): " + ", ".join(res["dropped"]),
        ]  # type: ignore[arg-type]
    return "\n".join(out) + "\n"


def main() -> None:
    raw = load_sets()
    markets: dict[str, list[Market]] = {}
    dropped: list[str] = []
    for key, rows in raw.items():
        markets[key] = []
        for name, grp, days, px in rows:
            m = run_market(name, grp, days, px)
            if m is None:
                dropped.append(f"{name} ({key})")
                continue
            markets[key].append(m)
            print(f"{key} {name} {m.win[0]}..{m.win[1]} windows {len(m.wins)} "
                  f"d fc {m.d['fc-ewma10 - slow-d']['d']:+.3f} "
                  f"rs {m.d['rs-42 - slow-d']['d']:+.3f}",
                  flush=True)  # fmt: skip
    test = markets["dev13"] + markets["wide10"]
    sets: dict[str, dict[str, object]] = {"nonus23": pool(test, K4_MIN)}
    for key in ("dev13", "wide10", "us10", "etf-us", "efa-eem"):
        ms = markets[key]
        if ms:
            sets[key] = pool(ms, math.ceil(K4_MIN / 23 * len(ms)), check=False)
    mk = {
        key: [{"name": m.name, "win": (str(m.win[0]), str(m.win[1])), "nwin": len(m.wins),
               "wins": [(n, str(a), str(z)) for n, a, z in m.wins], "m": m.m, "d": m.d, "k": m.k}
              for m in ms]
        for key, ms in markets.items()
    }  # fmt: skip
    res: dict[str, object] = {"sets": sets, "markets": mk, "dropped": dropped}
    rd = RESEARCH / "results"
    (rd / f"{IDEA}.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    (rd / f"{IDEA}.md").write_text(fmt(res))
    if "--log" in sys.argv:
        tries = RESEARCH / "tries.md"
        if f"| {IDEA} | rs-42@nonus23 |" not in tries.read_text():
            with tries.open("a") as fh:
                fh.writelines(tries_rows(sets))
            print("logged tries rows")
    print(fmt(res))


if __name__ == "__main__":
    main()
