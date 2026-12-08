"""bsv-turnover-1: measured turnover of rebuilt P4-style books, and the re-score of
bsv-bar-1's `trend-plus-styles-ew` with it.

    uv run python -I research/lib/bsvturnover1.py            # measure, re-score, write results
    uv run python -I research/lib/bsvturnover1.py --log      # the same, and append the tries rows

Card: research/cards/bsv-turnover-1.md (fixed before any number). Rebuilt books mirror the
construction of private dataset P4's paper (appendix A.II; named by its registry id only) on
instrument-level files: Yahoo index closes (existing cached files, read as they are), the
zc-curve-1 central-bank curves, the World Bank Pink Sheet (CC BY 4.0) and the Board's H.10.
No FRED/ALFRED file, no module of fred-exit-1's section 5 list, no network. Licensed data:
statistics only are printed or written, never a raw row.

Pure functions (signals, weights, turnover, drags) are tested offline in
tests/test_bsvturnover1.py on synthetic numbers.
"""

from __future__ import annotations

import json
import math
import re
import sys
import zipfile
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))
import bsvbar1 as b  # noqa: E402
from snaps import INSURE2_RAW_PIN, SHILLER_PIN, YAHOO_1D_PIN  # noqa: E402

IDEA = "bsv-turnover-1"
LAST = 2016 * 12 + 11  # 2016-12, P4's end
SPLIT = 1981 * 12  # 1981-01
VOL_WIN, VOL_MIN = 36, 24
BETA_WIN, BETA_MIN = 36, 24
BOOK_WIN, BOOK_MIN = 120, 36
TARGET_VOL = 0.10
BOOK_VOL_FLOOR = 0.01
VOL_FLOOR, BETA_FLOOR = 0.025, 0.25
SEAS_YEARS, SEAS_MIN = 20, 10
VALUE_LO, VALUE_HI, VALUE_MIN = 54, 66, 10
WARMUP = 12
PICK_Z = 4.72
MECH_Z = 3.19  # 0.10 / 138, main after #411 (3.19 also at 139)

RESULT_MD = REPO / "research" / "results" / "bsv-turnover-1.md"
RESULT_JSON = REPO / "research" / "results" / "bsv-turnover-1.json"

EQ_FILES = (
    "AEX", "AORD", "ATX", "BFX", "BSESN", "BVSP", "FCHI", "FTSE", "FTSEMIB.MI", "GDAXI",
    "GSPTSE", "HSI", "IBEX", "JKSE", "KLSE", "KS11", "MXX", "N225", "NZ50", "OMX", "SSMI",
    "STI", "TA125.TA", "TWII",
)  # fmt: skip
FI_COUNTRIES = ("US", "GB", "CA", "CH", "JP", "SE", "NO", "DE")
COM_NAMES = (
    "Crude oil, Brent", "Crude oil, WTI", "Natural gas, US", "Cocoa", "Coffee, Arabica",
    "Coffee, Robusta", "Soybeans", "Soybean oil", "Soybean meal", "Maize", "Wheat, US SRW",
    "Wheat, US HRW", "Rice, Thai 5%", "Sugar, world", "Cotton, A Index", "Beef", "Aluminum",
    "Copper", "Lead", "Tin", "Nickel", "Zinc", "Gold", "Platinum", "Silver",
)  # fmt: skip
# H.10 daily series: code -> (series suffix, USD per unit of the currency?)
FX_SERIES = {
    "AUD": ("RXI$US_N.B.AL", True), "EUR": ("RXI$US_N.B.EU", True),
    "NZD": ("RXI$US_N.B.NZ", True), "GBP": ("RXI$US_N.B.UK", True),
    "CAD": ("RXI_N.B.CA", False), "CHF": ("RXI_N.B.SZ", False), "DKK": ("RXI_N.B.DN", False),
    "JPY": ("RXI_N.B.JA", False), "NOK": ("RXI_N.B.NO", False), "SEK": ("RXI_N.B.SD", False),
}  # fmt: skip


class Panel:
    """Monthly panel: months (contiguous month indices), returns R (T x N, NaN missing) and
    optional level matrices (prices or yields) aligned with R."""

    def __init__(
        self, months: np.ndarray, names: Sequence[str], r: np.ndarray, **levels: np.ndarray
    ) -> None:
        self.months = months
        self.names = list(names)
        self.r = r
        self.levels = levels


def panel_from(
    series: Mapping[str, Mapping[int, float]], **levels: Mapping[str, Mapping[int, float]]
) -> Panel:
    """Stack {name: {month: return}} (and level dicts) on the contiguous month range,
    cut at LAST."""
    allm = [m for s in series.values() for m in s if m <= LAST]
    months = np.arange(min(allm), max(allm) + 1)
    names = sorted(series)
    pos = {int(m): k for k, m in enumerate(months)}

    def mat(src: Mapping[str, Mapping[int, float]]) -> np.ndarray:
        x = np.full((len(months), len(names)), np.nan)
        for j, n in enumerate(names):
            for m, v in src.get(n, {}).items():
                if m in pos and v is not None and math.isfinite(v):
                    x[pos[m], j] = v
        return x

    return Panel(months, names, mat(series), **{k: mat(v) for k, v in levels.items()})


# ------------------------------------------------------------------ signals (pure)


def rolling_vol(r: np.ndarray, win: int = VOL_WIN, mn: int = VOL_MIN) -> np.ndarray:
    """Annual SD of the last `win` monthly returns ending at t (at least `mn`)."""
    t_, n = r.shape
    out = np.full((t_, n), np.nan)
    for t in range(t_):
        w = r[max(0, t - win + 1) : t + 1]
        for i in range(n):
            x = w[:, i][np.isfinite(w[:, i])]
            if len(x) >= mn:
                out[t, i] = float(np.std(x, ddof=1)) * math.sqrt(12)
    return out


def past_return(r: np.ndarray, skip: int = 1, length: int = 11) -> np.ndarray:
    """Compounded return over months t-skip-length+1 .. t-skip (all present). 12-1: skip 1,
    length 11 (months t-11..t-1); 12-0: skip 0, length 12."""
    t_, n = r.shape
    lg = np.log1p(r)
    out = np.full((t_, n), np.nan)
    for t in range(skip + length - 1, t_):
        w = lg[t - skip - length + 1 : t - skip + 1]
        ok = np.isfinite(w).all(axis=0)
        out[t, ok] = np.expm1(w[:, ok].sum(axis=0))
    return out


def seasonal_signal(r: np.ndarray, years: int = SEAS_YEARS, mn: int = SEAS_MIN) -> np.ndarray:
    """Mean return in the calendar month of t+1 over years -1..-years (at least `mn` present)."""
    t_, n = r.shape
    out = np.full((t_, n), np.nan)
    for t in range(t_):
        idx = [t + 1 - 12 * k for k in range(1, years + 1) if t + 1 - 12 * k >= 0]
        if len(idx) < mn:
            continue
        w = r[idx]
        cnt = np.isfinite(w).sum(axis=0)
        s = np.nansum(np.where(np.isfinite(w), w, 0.0), axis=0)
        out[t] = np.where(cnt >= mn, s / np.maximum(cnt, 1), np.nan)
    return out


def betas(r: np.ndarray, win: int = BETA_WIN, mn: int = BETA_MIN) -> np.ndarray:
    """OLS beta of each instrument on the equal-weight class mean over the last `win` months."""
    t_, n = r.shape
    cnt = np.isfinite(r).sum(axis=1)
    mkt = np.where(
        cnt > 0, np.nansum(np.where(np.isfinite(r), r, 0.0), axis=1) / np.maximum(cnt, 1), np.nan
    )
    out = np.full((t_, n), np.nan)
    for t in range(t_):
        lo = max(0, t - win + 1)
        mw = mkt[lo : t + 1]
        for i in range(n):
            x = r[lo : t + 1, i]
            ok = np.isfinite(x) & np.isfinite(mw)
            if ok.sum() >= mn:
                v = float(np.var(mw[ok], ddof=1))
                if v > 0:
                    out[t, i] = float(np.cov(x[ok], mw[ok], ddof=1)[0, 1]) / v
    return out


def reversal(
    level: np.ndarray, log: bool, lo: int = VALUE_LO, hi: int = VALUE_HI, mn: int = VALUE_MIN
) -> np.ndarray:
    """Value as 5-year reversal: log: -(log P(t) - log mean P(t-hi..t-lo)); else
    y(t) - mean y(t-hi..t-lo) (a yield that rose is cheap)."""
    t_, n = level.shape
    out = np.full((t_, n), np.nan)
    for t in range(hi, t_):
        w = level[t - hi : t - lo + 1]
        cnt = np.isfinite(w).sum(axis=0)
        mean = np.nansum(np.where(np.isfinite(w), w, 0.0), axis=0) / np.maximum(cnt, 1)
        cur = level[t]
        with np.errstate(divide="ignore", invalid="ignore"):
            v = -(np.log(cur) - np.log(mean)) if log else cur - mean
        out[t] = np.where((cnt >= mn) & np.isfinite(cur), v, np.nan)
    return out


# ------------------------------------------------------------------ books (pure)


def ranks(x: np.ndarray) -> np.ndarray:
    """Ranks 1..N with ties averaged."""
    order = np.argsort(x, kind="mergesort")
    rk = np.empty(len(x))
    rk[order] = np.arange(1, len(x) + 1, dtype=float)
    for v in np.unique(x):
        m = x == v
        if m.sum() > 1:
            rk[m] = rk[m].mean()
    return rk


def positions(sig: np.ndarray, size: np.ndarray, kind: str) -> np.ndarray:
    """Unscaled positions (P4's paper, A.II). kind 'sign' (trend), 'rank' (cross-sectional, long the
    high signal), 'bab' (rank of minus beta, sized by the beta). `size` is the volatility (or
    beta) matrix; it is floored per month at max(10% quantile, VOL_FLOOR / BETA_FLOOR)."""
    t_, n = sig.shape
    out = np.zeros((t_, n))
    floor_abs = BETA_FLOOR if kind == "bab" else VOL_FLOOR
    for t in range(t_):
        ok = np.isfinite(sig[t]) & np.isfinite(size[t])
        k = int(ok.sum())
        if k == 0 or (kind != "sign" and k < 2):
            continue
        sz = size[t, ok]
        fl = max(float(np.quantile(sz, 0.10)), floor_abs)
        sz = np.maximum(sz, fl)
        if kind == "sign":
            s = np.sign(sig[t, ok])
        else:
            s = ranks(sig[t, ok]) - (k + 1) / 2.0
            if kind == "bab":
                s = -s
            tot = float(np.abs(s).sum())
            if tot == 0:
                continue
            s = s / tot * k
        out[t, ok] = s / sz
    return out


def scale_book(pos: np.ndarray, r: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Scale positions to TARGET_VOL ex ante: SD of the unscaled book's returns over the last
    BOOK_WIN months (at least BOOK_MIN), floored at BOOK_VOL_FLOOR. Returns (weights, live),
    live[t] True when the book has a weight at t."""
    t_, _ = pos.shape
    rr = np.where(np.isfinite(r), r, 0.0)
    u = np.full(t_, np.nan)
    u[1:] = (pos[:-1] * rr[1:]).sum(axis=1)
    has = np.abs(pos).sum(axis=1) > 0
    u[1:][~has[:-1]] = np.nan
    w = np.zeros_like(pos)
    live = np.zeros(t_, dtype=bool)
    for t in range(t_):
        if not has[t]:
            continue
        hist = u[max(1, t - BOOK_WIN + 1) : t + 1]
        hist = hist[np.isfinite(hist)]
        if len(hist) < BOOK_MIN:
            continue
        sd = max(float(np.std(hist, ddof=1)) * math.sqrt(12), BOOK_VOL_FLOOR)
        w[t] = pos[t] * TARGET_VOL / sd
        live[t] = True
    return w, live


def turnover(
    w: np.ndarray, live: np.ndarray, months: np.ndarray, warmup: int = WARMUP
) -> dict[str, float]:
    """T = 12 x sum |w(t) - w(t-1)| / sum |w(t)| over months t live at t and t-1, after the
    first `warmup` live months; also split at 1981-01 (by t)."""
    t_ = len(w)
    first = np.flatnonzero(live)
    out: dict[str, float] = {"T": math.nan, "T_pre1981": math.nan, "T_post1981": math.nan, "n": 0}
    if len(first) == 0:
        return out
    start = int(first[0]) + warmup
    use = np.zeros(t_, dtype=bool)
    for t in range(max(start, 1), t_):
        use[t] = live[t] and live[t - 1]
    dw = np.zeros(t_)
    dw[1:] = np.abs(w[1:] - w[:-1]).sum(axis=1)
    g = np.abs(w).sum(axis=1)

    def t_of(mask: np.ndarray) -> float:
        return (
            12.0 * float(dw[mask].sum()) / float(g[mask].sum()) if g[mask].sum() > 0 else math.nan
        )

    out["T"] = t_of(use)
    out["T_pre1981"] = (
        t_of(use & (months < SPLIT)) if (use & (months < SPLIT)).sum() >= 24 else math.nan
    )
    out["T_post1981"] = (
        t_of(use & (months >= SPLIT)) if (use & (months >= SPLIT)).sum() >= 24 else math.nan
    )
    out["n"] = int(use.sum())
    ms = months[use]
    out["first"] = int(ms[0]) if len(ms) else 0
    out["last"] = int(ms[-1]) if len(ms) else 0
    return out


def book_vol_per_gross(w: np.ndarray, live: np.ndarray, r: np.ndarray) -> float:
    """Annual SD of the book's return per unit of mean gross notional."""
    rr = np.where(np.isfinite(r), r, 0.0)
    br = (w[:-1] * rr[1:]).sum(axis=1)
    ok = live[:-1]
    g = np.abs(w[live]).sum(axis=1)
    if ok.sum() < 24 or g.mean() <= 0:
        return math.nan
    return float(np.std(br[ok], ddof=1)) * math.sqrt(12) / float(g.mean())


def measure(p: Panel, sig: np.ndarray, kind: str) -> dict[str, float]:
    size = betas(p.r) if kind == "bab" else rolling_vol(p.r)
    pos = positions(sig, size, kind)
    w, live = scale_book(pos, p.r)
    res = turnover(w, live, p.months)
    res["s_meas"] = book_vol_per_gross(w, live, p.r)
    res["n_instr"] = int((np.abs(w).sum(axis=0) > 0).sum())
    return res


# ------------------------------------------------------------------ drags (pure)


def t_table(
    measured: Mapping[tuple[str, str], float], prior_mult: float = 1.0
) -> dict[tuple[str, str], float]:
    """T per (factor, class): measured where present, else bsv-bar-1's prior (x prior_mult)."""
    out: dict[tuple[str, str], float] = {}
    for f in b.FACTORS:
        for c in b.CLASSES:
            v = measured.get((f, c))
            out[(f, c)] = (
                float(v) if v is not None and math.isfinite(v) else b.TURNOVER[f] * prior_mult
            )
    return out


def drag_sr(t: float, cls: str, month: int, s: Mapping[str, float] | None = None) -> float:
    """The card's ONE rule: Sharpe drag = T x c(class, era) / s(class) (bsv-bar-1's c, x4
    before 1981, and s)."""
    c = b.COST_MODERN[cls] * (b.EARLY_MULT if month < b.REPL_FIRST else 1.0)
    return t * c / (s or b.BOOK_VOL)[cls]


def class_drag(
    t: float, cls: str, x: np.ndarray, months: np.ndarray, s: Mapping[str, float] | None = None
) -> np.ndarray:
    sd = float(np.nanstd(x, ddof=1))
    d = np.array([drag_sr(t, cls, int(m), s) for m in months]) * sd / math.sqrt(12)
    return np.where(np.isfinite(x), d, np.nan)


# ------------------------------------------------------------------ loaders (need the cache)


def _root() -> Path:  # pragma: no cover - cache
    from grimstrade.cache import cache_root

    try:
        return cache_root()
    except (SystemExit, KeyError):
        return Path("~/data/grimstrade").expanduser()


def month_end_returns(daily: Mapping[date, float]) -> tuple[dict[int, float], dict[int, float]]:
    """(month-end level, month-to-month simple return) from daily levels."""
    last: dict[int, tuple[date, float]] = {}
    for d, v in daily.items():
        m = d.year * 12 + d.month - 1
        if m not in last or d > last[m][0]:
            last[m] = (d, v)
    lv = {m: v for m, (_, v) in sorted(last.items())}
    ret = {m: lv[m] / lv[m - 1] - 1.0 for m in lv if m - 1 in lv and lv[m - 1] > 0}
    return lv, ret


def _yahoo_daily(path: Path) -> dict[date, float]:  # pragma: no cover - cache
    res = json.loads(path.read_text())["chart"]["result"][0]
    off = int(res["meta"].get("gmtoffset") or 0)
    out: dict[date, float] = {}
    for ts, c in zip(res["timestamp"], res["indicators"]["quote"][0]["close"], strict=True):
        if c is not None and c > 0:
            out[datetime.fromtimestamp(ts + off, UTC).date()] = float(c)
    return out


def load_eq() -> Panel:  # pragma: no cover - cache
    root = _root()
    rets: dict[str, dict[int, float]] = {}
    for n in EQ_FILES:
        _, rets[n] = month_end_returns(_yahoo_daily(root / INSURE2_RAW_PIN / "yahoo" / f"{n}.json"))
    _, rets["GSPC"] = month_end_returns(_yahoo_daily(root / YAHOO_1D_PIN / "^GSPC.json"))
    return panel_from(rets)


def load_fi() -> Panel:  # pragma: no cover - cache
    import long_x as lx  # pure helper only (bond_step); no long_x panel is read
    import zccurve1 as zc

    rets: dict[str, dict[int, float]] = {}
    y10: dict[str, dict[int, float]] = {}
    slope: dict[str, dict[int, float]] = {}
    for cc in FI_COUNTRIES:
        kind, cur = zc.curve(cc)
        r: dict[int, float] = {}
        for m in sorted(cur):
            a, bb = cur.get(m - 1), cur[m]
            if a is None or 10.0 not in a or 10.0 not in bb:
                continue
            if kind == "zero":
                rl = zc.zero_return(a[10.0], bb.get(10.0 - zc.ONE, bb[10.0]), 10.0)
            else:
                rl = lx.bond_step(a[10.0], bb[10.0], 10.0, zc.ONE)
            shorts = sorted(k for k in a if k <= 1.0)
            rf = a[shorts[0]] / 100.0 / 12.0 if shorts else 0.0
            r[m] = rl - rf
        rets[cc] = r
        y10[cc] = {m: c[10.0] for m, c in cur.items() if 10.0 in c}
        slope[cc] = {m: c[10.0] - c[2.0] for m, c in cur.items() if 10.0 in c and 2.0 in c}
    return panel_from(rets, y10=y10, slope=slope)


def load_com() -> Panel:  # pragma: no cover - cache
    import datawide2

    rows = datawide2.read_xlsx_rows(
        _root() / "manual-2026-12-07/worldbank/CMO-Historical-Data-Monthly.xlsx", 1
    )
    hi = next(
        i for i, r in enumerate(rows) if r and any(str(x).strip() == "Copper" for x in r if x)
    )
    hdr = [str(x).replace("**", "").strip() if x is not None else "" for x in rows[hi]]
    col = {n: hdr.index(n) for n in COM_NAMES}
    px: dict[str, dict[int, float]] = {n: {} for n in COM_NAMES}
    for r in rows[hi + 1 :]:
        mt = re.fullmatch(r"(\d{4})M(\d{2})", str(r[0]).strip()) if r and r[0] is not None else None
        if not mt:
            continue
        m = int(mt.group(1)) * 12 + int(mt.group(2)) - 1
        for n, k in col.items():
            try:
                v = float(str(r[k]))
            except (TypeError, ValueError, IndexError):
                continue
            if v > 0:
                px[n][m] = v
    rets = {n: {m: s[m] / s[m - 1] - 1.0 for m in s if m - 1 in s} for n, s in px.items()}
    return panel_from(rets, px=px)


def load_fx() -> Panel:  # pragma: no cover - cache
    with zipfile.ZipFile(_root() / "fed-ddp/h10-2026-12-08/H10.zip") as z:
        text = z.read("H10_data.xml").decode("utf-8")
    rets: dict[str, dict[int, float]] = {}
    for code, (sid, usd_per) in FX_SERIES.items():
        i = text.index(f'SERIES_NAME="{sid}"')
        j = text.find("</kf:Series>", i)
        daily: dict[date, float] = {}
        for v, d in re.findall(r'OBS_VALUE="([^"]+)" TIME_PERIOD="(\d{4}-\d{2}-\d{2})"', text[i:j]):
            try:
                x = float(v)
            except ValueError:
                continue
            if x > 0:
                daily[date.fromisoformat(d)] = x if usd_per else 1.0 / x
        _, rets[code] = month_end_returns(daily)
    return panel_from(rets)


def load_shiller() -> Panel:  # pragma: no cover - cache
    import wide21_events as ev
    import xlrd  # type: ignore[import-untyped]

    sheet = xlrd.open_workbook(str(_root() / SHILLER_PIN / "ie_data.xls")).sheet_by_name("Data")
    sh = ev.parse_shiller((sheet.row_values(i) for i in range(sheet.nrows)), date(2016, 12, 31))
    p = {m: v for m, (v, _) in sh.items()}
    return panel_from({"US": {m: p[m] / p[m - 1] - 1.0 for m in p if m - 1 in p}})


# ------------------------------------------------------------------ run


def books(panels: Mapping[str, Panel]) -> dict[tuple[str, str], tuple[Panel, np.ndarray, str]]:
    """(factor, class) -> (panel, signal, kind): the card's rebuilt books."""
    out: dict[tuple[str, str], tuple[Panel, np.ndarray, str]] = {}
    for c, p in panels.items():
        out[("Trend", c)] = (p, past_return(p.r), "sign")
        out[("Momentum", c)] = (p, past_return(p.r), "rank")
        out[("Seasonal", c)] = (p, seasonal_signal(p.r), "rank")
        out[("BAB", c)] = (p, betas(p.r), "bab")
    out[("Value", "COM")] = (panels["COM"], reversal(panels["COM"].levels["px"], log=True), "rank")
    out[("Value", "FI")] = (panels["FI"], reversal(panels["FI"].levels["y10"], log=False), "rank")
    out[("Carry", "FI")] = (panels["FI"], panels["FI"].levels["slope"], "rank")
    return out


def rescore(
    months: np.ndarray,
    s: Mapping[tuple[str, str], np.ndarray],
    tt: Mapping[tuple[str, str], float],
    keys: Sequence[tuple[str, str]],
    book_s: Mapping[str, float] | None = None,
    mult: float = 1.0,
) -> dict[str, float]:  # pragma: no cover - needs the cache
    drags = {k: class_drag(tt[k], k[1], s[k], months, book_s) for k in tt}
    trends = [("Trend", c) for c in b.CLASSES]
    g, d = b.combine([s[k] for k in keys], [drags[k] for k in keys], "ew")
    tg, td = b.combine([s[k] for k in trends], [drags[k] for k in trends], "ew")
    a, c = g - mult * d, tg - mult * td
    ok = np.isfinite(a) & np.isfinite(c)
    idx = b.stationary_indices(int(ok.sum()), b.BOOT_DRAWS, b.BOOT_BLOCK, b.SEED)
    return b.compare(a, c, months, idx)


def bar_word(c: Mapping[str, float]) -> str:
    if c["z"] >= PICK_Z and c["d_new"] > 0 and c["d_repl"] > 0:
        return "clears the pick bar (not a pass: re-score of paper premia)"
    if c["z"] >= MECH_Z:
        return "near (clears the mechanism bar, not the pick bar)"
    return "fail (below the mechanism bar)"


def run(log: bool) -> None:  # pragma: no cover - needs the cache
    panels = {"EQ": load_eq(), "FI": load_fi(), "COM": load_com(), "FX": load_fx()}
    meas: dict[str, dict[str, float]] = {}
    for (f, c), (p, sig, kind) in books(panels).items():
        meas[f"{f} {c}"] = measure(p, sig, kind)
    trend120 = {
        c: measure(p, past_return(p.r, skip=0, length=12), "sign") for c, p in panels.items()
    }
    sp = load_shiller()
    shiller = measure(sp, past_return(sp.r), "sign")
    measured = {(k.split()[0], k.split()[1]): v["T"] for k, v in meas.items()}
    s_meas = {(k.split()[0], k.split()[1]): v["s_meas"] for k, v in meas.items()}

    months, s, _ = b.load()
    styles = [(f, c) for f in b.STYLES for c in b.CLASSES]
    trends = [("Trend", c) for c in b.CLASSES]
    no_seas = [(f, c) for f in b.STYLES if f != "Seasonal" for c in b.CLASSES]
    tt = t_table(measured)
    res: dict[str, object] = {"measured": meas, "trend_12_0": trend120, "shiller_us_trend": shiller}
    res["T_used"] = {f"{f} {c}": v for (f, c), v in tt.items()}
    main = {
        "trend-plus-styles-ew": rescore(months, s, tt, styles + trends),
        "trend-plus-styles-ew-no-seasonal": rescore(months, s, tt, no_seas + trends),
    }
    res["main"] = main
    res["gross"] = rescore(months, s, tt, styles + trends, mult=0.0)
    res["reproduce_priors"] = rescore(months, s, t_table({}), styles + trends)
    sens: dict[str, dict[str, float]] = {}
    for pm in (0.5, 2.0):
        sens[f"priors x{pm}"] = rescore(months, s, t_table(measured, pm), styles + trends)
    # s measured too: T / s_meas per rebuilt (f, c) at the class's c, priors elsewhere
    tt_s = {
        k: (
            tt[k] * b.BOOK_VOL[k[1]] / s_meas[k]
            if k in s_meas and math.isfinite(s_meas[k]) and s_meas[k] > 0
            else tt[k]
        )
        for k in tt
    }
    sens["s measured"] = rescore(months, s, tt_s, styles + trends)
    tt120 = dict(tt)
    for c in b.CLASSES:
        tt120[("Trend", c)] = trend120[c]["T"]
    sens["trend 12-0"] = rescore(months, s, tt120, styles + trends)
    res["sensitivity"] = sens

    def cross(target: float) -> float:
        lo, hi = 0.0, 8.0
        if rescore(months, s, tt, styles + trends, mult=lo)["z"] < target:
            return 0.0
        if rescore(months, s, tt, styles + trends, mult=hi)["z"] >= target:
            return hi
        for _ in range(16):
            mid = (lo + hi) / 2
            lo, hi = (
                (mid, hi)
                if rescore(months, s, tt, styles + trends, mult=mid)["z"] >= target
                else (lo, mid)
            )
        return (lo + hi) / 2

    res["breakeven_c_multiplier"] = {"pick": cross(PICK_Z), "mech": cross(MECH_Z)}
    RESULT_JSON.write_text(json.dumps(res, indent=1, default=float) + "\n")
    RESULT_MD.write_text(render(res))
    rows = tries_rows(res, datetime.now(UTC).strftime("%Y-%m-%d %H:%M"))
    if log:
        text = b.TRIES.read_text()
        if not text.endswith("\n"):
            text += "\n"
        b.TRIES.write_text(text + "\n".join(rows) + "\n")
    print("\n".join(rows))


def _f(x: float, nd: int = 2) -> str:
    return "-" if x is None or not math.isfinite(x) else f"{x:.{nd}f}"


def render(res: Mapping[str, object]) -> str:  # pragma: no cover - formatting
    meas = res["measured"]
    tused = res["T_used"]
    assert isinstance(meas, dict) and isinstance(tused, dict)
    lines = [
        "# bsv-turnover-1: results (generated by `research/lib/bsvturnover1.py`)",
        "",
        "Statistics only. Card `research/cards/bsv-turnover-1.md`; "
        "record `research/bsv-turnover-1.md`.",
        "",
        "## Turnover per factor-class (T = traded notional per unit gross per year)",
        "",
        "| Factor-class | Prior (bsv-bar-1) | Measured T | T before 1981 | T 1981- "
        "| s per gross (measured) | Instruments | Months | Span | Used |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|",
    ]
    for f in b.FACTORS:
        for c in b.CLASSES:
            k = f"{f} {c}"
            m = meas.get(k)
            if m:
                span = f"{b.ym_str(int(m['first']))}..{b.ym_str(int(m['last']))}" if m["n"] else "-"
                lines.append(
                    f"| {k} | {b.TURNOVER[f]:.0f} | {_f(m['T'])} | {_f(m['T_pre1981'])} | "
                    f"{_f(m['T_post1981'])} | {_f(100 * m['s_meas'], 1)}% | {m['n_instr']} | "
                    f"{m['n']} | {span} | {_f(tused[k])} |"
                )
            else:
                lines.append(
                    f"| {k} | {b.TURNOVER[f]:.0f} | not rebuilt | - | - | - | - | - | - | "
                    f"{_f(tused[k])} (prior) |"
                )
    t120 = res["trend_12_0"]
    sh = res["shiller_us_trend"]
    assert isinstance(t120, dict) and isinstance(sh, dict)
    lines += [
        "",
        "Trend at 12-0 (shown): " + ", ".join(f"{c} {_f(v['T'])}" for c, v in t120.items()) + ".",
        f"Century check, Shiller US stock price, trend 12-1 sign: T {_f(sh['T'])} "
        f"(before 1981 {_f(sh['T_pre1981'])}, 1981- {_f(sh['T_post1981'])}), {sh['n']} months.",
        "",
        "## Re-score (bsv-bar-1's statistic, measured T, c and s as bsv-bar-1's card)",
        "",
        "| Candidate vs trend-ew | SR cand | SR trend-ew | d | SE | z | d new | d repl | Bar |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    main = res["main"]
    assert isinstance(main, dict)
    for name, c in main.items():
        lab = name + (" (post hoc)" if "no-seasonal" in name else "")
        lines.append(
            f"| {lab} | {_f(c['sr_cand'])} | {_f(c['sr_comp'])} | {c['d']:+.2f} | {c['se']:.3f} | "
            f"{c['z']:+.2f} | {c['d_new']:+.2f} | {c['d_repl']:+.2f} | {bar_word(c)} |"
        )
    g = res["gross"]
    assert isinstance(g, dict)
    lines += [
        "",
        f"Gross (no costs): z {g['z']:+.2f}.",
        "",
        "## Sensitivities (shown, not deciding)",
        "",
    ]
    sens = res["sensitivity"]
    assert isinstance(sens, dict)
    for k, c in sens.items():
        lines.append(f"- {k}: d {c['d']:+.2f}, z {c['z']:+.2f}")
    be = res["breakeven_c_multiplier"]
    assert isinstance(be, dict)
    lines.append(
        f"- Break-even multiplier on c with the measured T: pick bar {be['pick']:.2f}x, "
        f"mechanism bar {be['mech']:.2f}x"
    )
    return "\n".join(lines) + "\n"


def tries_rows(res: Mapping[str, object], stamp: str) -> list[str]:
    """Eleven-cell `robustness` rows, no vertical bar inside a cell."""
    main = res["main"]
    be = res["breakeven_c_multiplier"]
    assert isinstance(main, dict) and isinstance(be, dict)
    rows = []
    for name, c in main.items():
        ph = "POST HOC " if "no-seasonal" in name else ""
        rows.append(
            f"| {stamp} | {IDEA} | {ph}{name} vs trend-ew, re-scored with measured turnover "
            f"(card; c and s as bsv-bar-1): d {c['d']:+.2f} SE {c['se']:.3f} z {c['z']:+.2f}; "
            f"d new sample {c['d_new']:+.2f}, replication {c['d_repl']:+.2f}; {bar_word(c)}; "
            f"re-score of an existing variant, N unchanged | robustness | train | "
            f"{b._date_first(int(c['first']))} | {b._date_last(int(c['last']))} | "
            f"{c['sr_cand']:.2f} | - | {100 * c['maxdd_cand']:.1f}% | - |"
        )
    rows.append(
        f"| {stamp} | {IDEA} | trend-plus-styles-ew vs trend-ew with measured turnover: "
        f"multiplier on c at which z falls to the pick bar 4.72: {be['pick']:.2f}x; to the "
        f"mechanism bar 3.19: {be['mech']:.2f}x | robustness | train | 1880-03-01 | 2016-12-31 "
        f"| - | - | - | - |"
    )
    for r in rows:
        assert r.count("|") == 12, r
    return rows


if __name__ == "__main__":  # pragma: no cover
    run(log="--log" in sys.argv[1:])
