"""calm-drag-2: are fast-volatility spikes outside crashes false alarms, and does the 12-month
trend state tell them apart? Card: research/cards/calm-drag-2.md.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/calmdrag2.py [--log]

Part A (descriptive): per stock market, the `tsmom12` sleeve's forward 1-, 3- and 6-month log
return (and 3-month forward vol) after spike days (10-day EWMA / sigma52 >= 1.5) against
non-spike days, split by the trend state at D (12-month index log return / the index's 52-week
sigma, weak below 0.5), on calm days (hindsight label) and on all days; pooled over markets with a
joint calendar-day block bootstrap. Part B (the one test): a fast cap that fires only when a
spike meets a weak trend (`gc-ewma10`) against slow own-vol (`slow-d`), reshare-1's constant k,
plus an expanding-k sensitivity. `fastcap1.py`, `reshare1.py`, `fastcap_stocks1.py`,
`pooled1.py` are imported, not edited. Writes research/results/calm-drag-2.md (+ .json);
`--log` appends the card's rows to research/tries.md (first run only).
"""

from __future__ import annotations

import json
import math
import sys
import warnings
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import fastcap_stocks1 as fs  # noqa: E402
import reshare1 as rs  # noqa: E402

IDEA = "calm-drag-2"
T = rs.T  # 0.66
SPIKE = 1.5
WEAK = 0.5
HORIZONS = (30, 91, 182)
VOL_H = 91
MIN_DAYS = 20
DESC_BLOCK, DESC_DRAWS = 365.0, 1000
G1_Z = 1.28
K_MIN = 9  # of 23
WARM_K = 365
BOOKS = ("slow-d", "gc-ewma10", "sc-ewma10", "fc-ewma10", "slow-d-x", "gc-ewma10-x")
PAIRS = (
    ("gc-ewma10", "slow-d"),
    ("gc-ewma10-x", "slow-d-x"),
    ("sc-ewma10", "slow-d"),
    ("fc-ewma10", "slow-d"),
    ("gc-ewma10", "fc-ewma10"),
)
CELLS = ("all", "weak", "strong")
RESEARCH = Path(__file__).resolve().parents[1]


# --- signals (data through D) ---


def index_sigma52(days: Sequence[date], px: np.ndarray, grid: Sequence[date]) -> np.ndarray:
    """The index's own 52-week sigma on the grid (`fastcap1.sig52_series` on its returns)."""
    tdays = list(days[1:])
    ret = px[1:] / px[:-1] - 1
    return fc.sig52_series(dict(zip(tdays, ret.tolist(), strict=True)), tdays[0], grid)


def trend_m(level: np.ndarray, s52: np.ndarray) -> np.ndarray:
    """m(D) = ln(level(D) / level(D - 365)) / s52(D) on a calendar grid; nan where missing."""
    m = np.full(len(level), np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        m[365:] = np.log(level[365:] / level[:-365]) / s52[365:]
    m[~np.isfinite(m)] = np.nan
    return m


@dataclass
class Flags:
    valid: np.ndarray  # both sleeve forecasts and m finite
    spike: np.ndarray
    weak: np.ndarray
    gate: np.ndarray  # spike & weak


def flags(ewma: np.ndarray, sig52: np.ndarray, m: np.ndarray) -> Flags:
    with np.errstate(divide="ignore", invalid="ignore"):
        r = ewma / sig52
    valid = np.isfinite(r) & (sig52 > 0) & np.isfinite(m)
    spike = valid & (r >= SPIKE)
    weak = valid & (m < WEAK)
    return Flags(valid, spike, weak, spike & weak)


def gated_sigma(sig52: np.ndarray, ewma: np.ndarray, gate: np.ndarray) -> np.ndarray:
    """ewma10 on gate days, sigma52 elsewhere."""
    out: np.ndarray = np.where(gate, ewma, sig52)
    return out


def forward(ex: np.ndarray, h: int) -> np.ndarray:
    """F_h(D) = sum of log(1 + ex) over D + 2 .. D + 1 + h (nan where it runs off the end)."""
    c = np.concatenate([[0.0], np.cumsum(np.log1p(ex))])
    out = np.full(len(ex), np.nan)
    n = len(ex) - (h + 1)
    if n > 0:
        out[:n] = c[h + 2 : h + 2 + n] - c[2 : 2 + n]
    return out


def forward_vol(ex: np.ndarray, h: int = VOL_H) -> np.ndarray:
    """sd (ddof 1) of ex over D + 2 .. D + 1 + h, times sqrt(365)."""
    c1 = np.concatenate([[0.0], np.cumsum(ex)])
    c2 = np.concatenate([[0.0], np.cumsum(ex * ex)])
    out = np.full(len(ex), np.nan)
    n = len(ex) - (h + 1)
    if n > 0:
        s1 = c1[h + 2 : h + 2 + n] - c1[2 : 2 + n]
        s2 = c2[h + 2 : h + 2 + n] - c2[2 : 2 + n]
        var = np.maximum((s2 - s1 * s1 / h) / (h - 1), 0.0)
        out[:n] = np.sqrt(var * 365)
    return out


def expanding_k(days: Sequence[date], sigma: np.ndarray, target: float = T) -> np.ndarray:
    """k per day, re-solved on each 1st from every finite positive sigma before that day; nan
    until WARM_K such values exist."""
    k = np.full(len(days), np.nan)
    seen: list[float] = []
    cur = math.nan
    for i, d in enumerate(days):
        if d.day == 1 and len(seen) >= WARM_K:
            cur = fc.solve_k(np.array(seen), target)
        k[i] = cur
        s = sigma[i]
        if math.isfinite(s) and s > 0:
            seen.append(float(s))
    return k


def expanding_target(k: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """min(1, k / sigma) where k exists, T before; nan where sigma is missing."""
    ok = np.isfinite(sigma) & (sigma > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = np.where(np.isfinite(k), np.minimum(1.0, k / sigma), T)
    out: np.ndarray = np.where(ok, x, np.nan)
    return out


# --- Part A: groups ---


@dataclass
class Pop:
    ords: np.ndarray  # date ordinal of each day D
    F: np.ndarray  # len(HORIZONS) x n
    V: np.ndarray
    spike: np.ndarray
    weak: np.ndarray


def group_means(p: Pop, rows: np.ndarray | None = None) -> dict[str, np.ndarray]:
    """Mean F (per horizon) and V in each group; nan for an empty group."""
    F, V, s, w = p.F, p.V, p.spike, p.weak
    if rows is not None:
        F, V, s, w = F[:, rows], V[rows], s[rows], w[rows]
    masks = {"spike": s, "non": ~s, "spike&weak": s & w, "non&weak": ~s & w,
             "spike&strong": s & ~w, "non&strong": ~s & ~w}  # fmt: skip
    out = {}
    for g, mk in masks.items():
        if mk.any():
            out[g] = np.append(F[:, mk].mean(axis=1), V[mk].mean())
        else:
            out[g] = np.full(len(HORIZONS) + 1, np.nan)
    return out


def counts(p: Pop) -> dict[str, int]:
    s, w = p.spike, p.weak
    return {"spike": int(s.sum()), "non": int((~s).sum()), "spike&weak": int((s & w).sum()),
            "non&weak": int((~s & w).sum()), "spike&strong": int((s & ~w).sum()),
            "non&strong": int((~s & ~w).sum())}  # fmt: skip


def eligible(c: dict[str, int]) -> dict[str, bool]:
    e = {
        "all": min(c["spike"], c["non"]) >= MIN_DAYS,
        "weak": min(c["spike&weak"], c["non&weak"]) >= MIN_DAYS,
        "strong": min(c["spike&strong"], c["non&strong"]) >= MIN_DAYS,
    }
    e["inter"] = e["weak"] and e["strong"]
    return e


def diffs(g: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Spike - non-spike (F per horizon, then V) overall, within weak, within strong; and the
    interaction (within weak - within strong)."""
    d = {
        "all": g["spike"] - g["non"],
        "weak": g["spike&weak"] - g["non&weak"],
        "strong": g["spike&strong"] - g["non&strong"],
    }
    d["inter"] = d["weak"] - d["strong"]
    return d


def pooled_desc(
    pops: Sequence[Pop], draws: int = DESC_DRAWS, block: float = DESC_BLOCK, seed: int = 0
) -> dict[str, dict[str, object]]:
    """Equal-weight mean over eligible markets of each per-market difference; SE by a joint
    stationary block bootstrap of calendar days (same resampled days for every market)."""
    elig = [eligible(counts(p)) for p in pops]
    point = [diffs(group_means(p)) for p in pops]
    keys = ("all", "weak", "strong", "inter")
    out: dict[str, dict[str, object]] = {}
    for key in keys:
        vals = np.array([pt[key] for pt, e in zip(point, elig, strict=True) if e[key]])
        out[key] = {
            "n": len(vals),
            "D": vals.mean(axis=0) if len(vals) else np.full(len(HORIZONS) + 1, np.nan),
            "neg": (vals < 0).sum(axis=0) if len(vals) else np.zeros(len(HORIZONS) + 1),
        }
    g0 = min(int(p.ords.min()) for p in pops)
    n = max(int(p.ords.max()) for p in pops) - g0 + 1
    look = []
    for p in pops:
        lk = np.full(n, -1)
        lk[p.ords - g0] = np.arange(len(p.ords))
        look.append(lk)
    rng = np.random.default_rng(seed)
    boot = {key: np.full((draws, len(HORIZONS) + 1), np.nan) for key in keys}
    for r in range(draws):
        idx = fc.stationary_idx(n, block, rng)
        per = []
        for p, lk in zip(pops, look, strict=True):
            rows = lk[idx]
            per.append(diffs(group_means(p, rows[rows >= 0])))
        for key in keys:
            v = [pt[key] for pt, e in zip(per, elig, strict=True) if e[key]]
            if v:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    boot[key][r] = np.nanmean(np.array(v), axis=0)
    for key in keys:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            out[key]["se"] = np.nanstd(boot[key], axis=0, ddof=1)
    return out


def pooled_groups(pops: Sequence[Pop]) -> dict[str, np.ndarray]:
    """Mean over markets of each group's mean (markets with >= MIN_DAYS in the group)."""
    out = {}
    gs = [group_means(p) for p in pops]
    cs = [counts(p) for p in pops]
    for g in gs[0]:
        v = [x[g] for x, c in zip(gs, cs, strict=True) if c[g] >= MIN_DAYS]
        out[g] = np.array(v).mean(axis=0) if v else np.full(len(HORIZONS) + 1, np.nan)
    return out


# --- per market ---


@dataclass
class Market:
    name: str
    group: str
    win: tuple[date, date]
    wins: list[fc.Window]
    m: dict[str, dict[str, object]]
    d: dict[str, dict[str, float]]
    k: dict[str, float]
    ex: dict[str, np.ndarray]
    days0: date
    pops: dict[str, Pop]
    gate_share: float
    spike_share: float


def run_market(name: str, group: str, days: Sequence[date], px: np.ndarray) -> Market | None:
    got = fs.market_frame(name, days, px)
    if got is None:
        return None
    fr, level, start = got
    win = fs.scored_window(start, fr.days[-1])
    if win is None:
        return None
    wins = fs.counted(fc.fast_falls(fr.days, level), win)
    calm = fc.calm_mask(fr, win, wins)
    ew, s52 = fr.fast["ewma10"], fr.sig52
    fl = flags(ew, s52, trend_m(level, index_sigma52(days, px, fr.days)))
    sl = fr.sl(*win)

    # Part A populations
    F = np.array([forward(fr.ex, h) for h in HORIZONS])
    V = forward_vol(fr.ex)
    i = np.arange(len(fr.days))
    base = (i >= sl.start) & (i + max(HORIZONS) + 1 < sl.stop) & (fr.gross > 0) & fl.valid
    o0 = fr.days[0].toordinal()
    pops = {}
    for key, mk in (("calm", base & calm), ("all", base)):
        j = np.flatnonzero(mk)
        pops[key] = Pop(o0 + j, F[:, j], V[j], fl.spike[j], fl.weak[j])

    # Part B books
    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(fr.ex, fr.gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

    sg = gated_sigma(s52, ew, fl.gate)
    ssc = gated_sigma(s52, ew, fl.spike)
    books: dict[str, fc.Book] = {}
    k: dict[str, float] = {}
    for bk, sig in (("slow-d", s52), ("gc-ewma10", sg), ("sc-ewma10", ssc), ("fc-ewma10", ew)):
        k[bk], books[bk] = rs.match(lambda kk, sig=sig: ov(rs.share(kk, sig)), sl)
    for bk, sig in (("slow-d-x", s52), ("gc-ewma10-x", sg)):
        books[bk] = ov(expanding_target(expanding_k(fr.days, sig), sig))
    m = {n: fc.measures(fr, b, win, wins, (), calm) for n, b in books.items()}
    e = {n: b.ex[sl] for n, b in books.items()}
    d = {f"{a} - {b}": fc.sharpe_diff(e[a], e[b]) for a, b in PAIRS}
    return Market(name, group, win, wins, m, d, k, e, win[0], pops,
                  float(fl.gate[sl].mean()), float(fl.spike[sl].mean()))  # fmt: skip


# --- Part B pooling and kill rule ---


def kills(d: float, se: float, pos: int, cr_v: float, cr_t: float, k_min: int) -> dict[str, bool]:
    """Card's kill rule: True = the condition kills."""
    return {"G1": not d / se >= G1_Z, "G2": pos < k_min, "G3": cr_v < cr_t}


def pool(ms: Sequence[Market], k_min: int, check: bool = False) -> dict[str, object]:
    g0 = min(m.days0 for m in ms)
    offs = [(m.days0 - g0).days for m in ms]
    n = max(o + len(m.ex["slow-d"]) for o, m in zip(offs, ms, strict=True))
    out: dict[str, object] = {"markets": len(ms), "first": str(g0),
                              "last": str(max(m.win[1] for m in ms)),
                              "windows": sum(len(m.wins) for m in ms)}  # fmt: skip
    pairs: dict[str, dict[str, float]] = {}
    for a, b in PAIRS:
        key = f"{a} - {b}"
        ds = np.array([m.d[key]["d"] for m in ms])
        se, _ = fs.pooled_se([m.ex[a] for m in ms], [m.ex[b] for m in ms], offs, n)
        row = {"D": float(ds.mean()), "se": se, "pos": int((ds > 0).sum()),
               "median": float(np.median(ds))}  # fmt: skip
        if check and key == "gc-ewma10 - slow-d":
            row["se_260"], _ = fs.pooled_se([m.ex[a] for m in ms], [m.ex[b] for m in ms], offs,
                                            n, block=fs.CHECK_BLOCK)  # fmt: skip
        pairs[key] = row
    out["pairs"] = pairs

    def f(m: Market, bk: str, key: str) -> float:
        return float(m.m[bk][key])  # type: ignore[arg-type]

    out["sums"] = {
        bk: {
            "crash_loss": sum(f(m, bk, "crash_loss") for m in ms),
            "crash_rebound": sum(f(m, bk, "crash_rebound") for m in ms),
            "calm_mean": float(np.nanmean([f(m, bk, "calm_mean") for m in ms])),
            "sharpe": float(np.mean([f(m, bk, "sharpe") for m in ms])),
            "share": float(np.mean([f(m, bk, "share") for m in ms])),
            "turnover": float(np.mean([f(m, bk, "turnover") for m in ms])),
            "total": float(np.median([f(m, bk, "total") for m in ms])),
            "mdd": float(np.median([f(m, bk, "mdd") for m in ms])),
        }
        for bk in BOOKS
    }
    sums: dict[str, dict[str, float]] = out["sums"]  # type: ignore[assignment]
    p = pairs["gc-ewma10 - slow-d"]
    out["kills"] = kills(p["D"], p["se"], int(p["pos"]), sums["gc-ewma10"]["crash_rebound"],
                         sums["slow-d"]["crash_rebound"], k_min)  # fmt: skip
    out["gate_share"] = float(np.mean([m.gate_share for m in ms]))
    out["spike_share"] = float(np.mean([m.spike_share for m in ms]))
    return out


# --- report ---


def tries_rows(sets: dict[str, dict[str, object]], desc: dict[str, object]) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    rows = []
    kinds = {"gc-ewma10": "variant", "slow-d": "baseline", "fc-ewma10": "note",
             "sc-ewma10": "note", "gc-ewma10-x": "robustness",
             "slow-d-x": "robustness"}  # fmt: skip
    for key, p in sets.items():
        for bk in BOOKS:
            if key != "nonus23" and bk not in ("gc-ewma10", "slow-d"):
                continue
            kind = kinds[bk] if key == "nonus23" else "robustness"
            s = p["sums"][bk]  # type: ignore[index]
            label = f"{bk}@{key}"
            if kind == "note":
                label += " (reference, not selectable)"
            rows.append(
                f"| {now} | {IDEA} | {label} | {kind} | train | {p['first']} | {p['last']} | "
                f"{s['sharpe']:.2f} | {s['total']:+.1%} | {s['mdd']:.1%} | {s['turnover']:.2f} |\n"
            )
    a = sets["nonus23"]
    for pop in ("calm", "all"):
        r = desc[f"nonus23-{pop}"]["diff"]["all"]  # type: ignore[index]
        txt = ", ".join(f"{h}d {r['D'][j]:+.2%} (SE {r['se'][j]:.2%})"
                        for j, h in enumerate(HORIZONS))  # fmt: skip
        rows.append(
            f"| {now} | {IDEA} | descriptive (not a try): A-{pop}, nonus23, sleeve forward "
            f"return after spike minus non-spike days: {txt} (research/calm-drag-2.md) | note | "
            f"train | {a['first']} | {a['last']} | - | - | - | - |\n"
        )
    return rows


def pct(x: float) -> str:
    return f"{x:+.2%}" if math.isfinite(x) else "-"


def fmt(res: dict[str, object]) -> str:
    sets: dict[str, dict[str, object]] = res["sets"]  # type: ignore[assignment]
    desc: dict[str, dict[str, object]] = res["desc"]  # type: ignore[assignment]
    mk: dict[str, list[dict[str, object]]] = res["markets"]  # type: ignore[assignment]
    hz = " | ".join(f"F{h}" for h in HORIZONS)
    out = [
        "# calm-drag-2: spikes, trend state and a trend-gated fast cap (tables)",
        "",
        "Card: `cards/calm-drag-2.md`. Written by `lib/calmdrag2.py` (fastcap-stocks-1's "
        "per-market frame, fastcap-1's forecasts, overlay, windows and measures, reshare-1's "
        "k rule). Spike: "
        f"sleeve ewma10 / sigma52 >= {SPIKE}; weak trend: 12-month index log return / index "
        f"sigma52 < {WEAK}. F_h = sleeve log return over D + 2 .. D + 1 + h; V = 91-day forward "
        "vol (annualised). Part A pooled = equal-weight mean over markets with >= 20 days in both "
        "groups; SE by a joint stationary bootstrap of calendar days (mean block 365, 1,000 "
        "draws). Neg = markets with a negative difference.",
        "",
        "## Part A: forward return after spike days minus non-spike days (pooled)",
        "",
        f"| Set | Population | Cell | Markets | {hz} | V | Neg (F30 / F91 / F182) |",
        "|---|---|---|---:|" + "---:|" * (len(HORIZONS) + 1) + "---|",
    ]
    for key, dd in desc.items():
        st, pop = key.rsplit("-", 1)
        for cell, r in dd["diff"].items():  # type: ignore[attr-defined]
            vals = " | ".join(f"{pct(r['D'][j])} ({r['se'][j]:.2%})"
                              for j in range(len(HORIZONS) + 1))  # fmt: skip
            neg = " / ".join(str(int(r["neg"][j])) for j in range(len(HORIZONS)))
            out.append(f"| {st} | {pop} | {cell} | {r['n']} | {vals} | {neg} |")
    out += ["", "## Part A: group means (mean over markets of each group's mean)", "",
            f"| Set | Population | Group | {hz} | V |",
            "|---|---|---|" + "---:|" * (len(HORIZONS) + 1)]  # fmt: skip
    for key, dd in desc.items():
        st, pop = key.rsplit("-", 1)
        for g, v in dd["groups"].items():  # type: ignore[attr-defined]
            out.append(f"| {st} | {pop} | {g} | " + " | ".join(pct(x) for x in v) + " |")
    out += [
        "",
        "## Part B: pooled Sharpe differences",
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
    out += ["", "| Set | G1 | G2 | G3 | Spike share of scored days | Gate share |",
            "|---|---|---|---|---:|---:|"]  # fmt: skip
    for key, p in sets.items():
        kl = p["kills"]
        out.append(f"| {key} | {kl['G1']} | {kl['G2']} | {kl['G3']} | "  # type: ignore[index]
                   f"{p['spike_share']:.1%} | {p['gate_share']:.1%} |")  # fmt: skip
    out += ["", "## Per market", "",
            "| Set | Market | Scored | Windows | Spike / gate share | Spike days calm (weak) | "
            "Calm F91 spike - non (weak / strong) | d gc-slow (SE) | d gc-x - slow-x | "
            "d sc-slow | d fc-slow | Calm/yr slow / gc / fc |",
            "|---|---|---|---:|---|---|---|---:|---:|---:|---:|---|"]  # fmt: skip
    for key, rows in mk.items():
        for r in rows:
            m, dd = r["m"], r["d"]  # type: ignore[index]
            cm = " / ".join(f"{float(m[b]['calm_mean']):+.1%}"  # type: ignore[index]
                            for b in ("slow-d", "gc-ewma10", "fc-ewma10"))  # fmt: skip
            c = r["calm_counts"]  # type: ignore[index]
            df = r["calm_diff"]  # type: ignore[index]
            out.append(
                f"| {key} | {r['name']} | {r['win'][0]}..{r['win'][1]} | {r['nwin']} | "  # type: ignore[index]
                f"{r['spike_share']:.1%} / {r['gate_share']:.1%} | {c['spike']} "  # type: ignore[index]
                f"({c['spike&weak']}) | {pct(df['all'][1])} ({pct(df['weak'][1])} / "
                f"{pct(df['strong'][1])}) | {dd['gc-ewma10 - slow-d']['d']:+.3f} "
                f"({dd['gc-ewma10 - slow-d']['se']:.3f}) | "
                f"{dd['gc-ewma10-x - slow-d-x']['d']:+.3f} | "
                f"{dd['sc-ewma10 - slow-d']['d']:+.3f} | {dd['fc-ewma10 - slow-d']['d']:+.3f} | "
                f"{cm} |"
            )
    if res.get("dropped"):
        out += ["", "Dropped (never invested or under 5 scored years): "
                + ", ".join(res["dropped"])]  # type: ignore[arg-type]  # fmt: skip
    return "\n".join(out) + "\n"


def jsonable(x: object) -> object:
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return [jsonable(v) for v in x.tolist()]
    if isinstance(x, (np.floating, float)):
        return float(x) if math.isfinite(float(x)) else None
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, date):
        return str(x)
    return x


def main() -> None:
    import pooled1 as p1

    idx = p1.load_indices()
    raw = {"dev13": [r for r in idx if r[1] == "DEV13"],
           "wide10": [r for r in idx if r[1] == "WIDE10"], "us10": p1.load_us10()}  # fmt: skip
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
            print(f"{key} {name} {m.win[0]}..{m.win[1]} spike {m.spike_share:.1%} gate "
                  f"{m.gate_share:.1%} d gc {m.d['gc-ewma10 - slow-d']['d']:+.3f} "
                  f"fc {m.d['fc-ewma10 - slow-d']['d']:+.3f}", flush=True)  # fmt: skip
    test = markets["dev13"] + markets["wide10"]
    desc: dict[str, object] = {}
    for st, ms in (("nonus23", test), ("us10", markets["us10"])):
        for pop in ("calm", "all"):
            ps = [m.pops[pop] for m in ms]
            desc[f"{st}-{pop}"] = {"diff": pooled_desc(ps), "groups": pooled_groups(ps)}
            print(f"desc {st}-{pop} done", flush=True)
    sets: dict[str, dict[str, object]] = {"nonus23": pool(test, K_MIN, check=True)}
    for key in ("dev13", "wide10", "us10"):
        sets[key] = pool(markets[key], math.ceil(K_MIN / 23 * len(markets[key])))
    mk = {
        key: [{"name": m.name, "win": (str(m.win[0]), str(m.win[1])), "nwin": len(m.wins),
               "m": {b: {k: v for k, v in x.items() if k != "windows"} for b, x in m.m.items()},
               "d": m.d, "k": m.k, "spike_share": m.spike_share, "gate_share": m.gate_share,
               "calm_counts": counts(m.pops["calm"]),
               "calm_diff": diffs(group_means(m.pops["calm"])),
               "all_diff": diffs(group_means(m.pops["all"]))}
              for m in ms]
        for key, ms in markets.items()
    }  # fmt: skip
    res: dict[str, object] = {"sets": sets, "desc": desc, "markets": mk, "dropped": dropped}
    rd = RESEARCH / "results"
    (rd / f"{IDEA}.json").write_text(json.dumps(jsonable(res), indent=1) + "\n")
    (rd / f"{IDEA}.md").write_text(fmt(res))
    if "--log" in sys.argv:
        tries = RESEARCH / "tries.md"
        if f"| {IDEA} | gc-ewma10@nonus23 |" not in tries.read_text():
            with tries.open("a") as fh:
                fh.writelines(tries_rows(sets, desc))
            print("logged tries rows")
    print(fmt(res))


if __name__ == "__main__":
    main()
