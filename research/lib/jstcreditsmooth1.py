"""Lane jst-credit-smooth-1: is the persistence of JST credit to GDP real, or interpolation?

Descriptive (card `research/cards/jst-credit-smooth-1.md`, pushed before any number). Compares
JST R6 bank credit (`tloans`, `thh`, `tbus`) over `gdp` with BIS credit to GDP from all lenders
(households plus non-financial corporations, P8 copies, cached by hh-credit-1 /
corp-credit-1), and finds near-linear (benchmark-interpolated) stretches in the JST series.
No gate, no verdict change.

    uv run python -I research/lib/jstcreditsmooth1.py   # -> results/jst-credit-smooth.md

Writes statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import smoothscreen1 as ss  # noqa: E402
from snaps import (  # noqa: E402
    BIS_CORP_CREDIT,
    BIS_HH_CREDIT,
    HH_CREDIT_P8_PIN,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8_series,
    p8path,
)

OUT = HERE.parent / "results" / "jst-credit-smooth.md"

W65 = ("AUS", "CAN", "CHE", "DEU", "DNK", "FIN", "GBR", "ITA", "JPN", "NOR", "SWE", "USA")
EXTRA = ("BEL", "ESP", "FRA", "IRL", "NLD")
ISO2 = {
    "AUS": "AU", "CAN": "CA", "CHE": "CH", "DEU": "DE", "DNK": "DK", "FIN": "FI", "GBR": "GB",
    "ITA": "IT", "JPN": "JP", "NOR": "NO", "SWE": "SE", "USA": "US", "BEL": "BE", "ESP": "ES",
    "FRA": "FR", "IRL": "IE", "NLD": "NL",
}  # fmt: skip
PERIODS = ((1881, 1913), (1914, 1949), (1950, 1984), (1985, 2017))
REL_TOL = 0.001  # 0.1% of the level / ratio, or 0.001 in logs
MAX_DEC = 6
MIN_RUN = 2  # near-linear years in a row -> a linear stretch (>= 4 points on one line)
INTERP_SHARE = 0.25
CORR_MIN = 0.6
MIN_CH = ss.MIN_CHANGES_ANNUAL  # 20
TOUCH_RESTS, TOUCH_PART = 0.25, 0.05
MAX_GAP = 6  # wide-38's bridge
JST_END = 2020

Series = dict[int, float]
Panel = dict[str, Series]


# --- linearity ---


def decimals(text: str) -> int:
    """Decimal places of a stored number's text (capped at MAX_DEC; exponent form -> MAX_DEC)."""
    t = text.strip()
    if "e" in t.lower():
        return MAX_DEC
    if "." not in t:
        return 0
    return min(len(t.split(".", 1)[1].rstrip("0")), MAX_DEC)


def second_diff(z: Mapping[int, float]) -> Series:
    """D2(t) = z(t+1) - 2 z(t) + z(t-1) where all three years exist."""
    return {t: z[t + 1] - 2 * z[t] + z[t - 1] for t in z if t - 1 in z and t + 1 in z}


def near_linear(z: Mapping[int, float], tol: Callable[[int], float]) -> set[int]:
    return {t for t, d in second_diff(z).items() if abs(d) <= tol(t)}


def runs(years: Iterable[int]) -> list[tuple[int, int]]:
    """Maximal runs of consecutive years, as (first, last)."""
    out: list[tuple[int, int]] = []
    for y in sorted(set(years)):
        if out and y == out[-1][1] + 1:
            out[-1] = (out[-1][0], y)
        else:
            out.append((y, y))
    return out


def stretch_years(near: Iterable[int], min_run: int = MIN_RUN) -> set[int]:
    """Interpolated years: near-linear years inside runs of at least `min_run`."""
    return {y for a, b in runs(near) if b - a + 1 >= min_run for y in range(a, b + 1)}


def transforms(
    x: Mapping[int, float], den: Mapping[int, float] | None, u: float, tol: float = REL_TOL
) -> dict[str, set[int]]:
    """Interpolated years per transform: level, ln and (with `den`) ratio x / den."""
    lv = {y: v for y, v in x.items()}
    out = {"level": stretch_years(near_linear(lv, lambda t: max(tol * abs(lv[t]), 2 * u)))}
    ln = {y: math.log(v) for y, v in x.items() if v > 0}
    out["ln"] = stretch_years(near_linear(ln, lambda t: tol))
    if den is not None:
        r = {y: v / den[y] for y, v in x.items() if den.get(y, 0.0) > 0}
        out["ratio"] = stretch_years(near_linear(r, lambda t: tol * abs(r[t])))
    return out


def union(d: Mapping[str, set[int]]) -> set[int]:
    return set().union(*d.values()) if d else set()


def share_in(years: set[int], have: Iterable[int], a: int, b: int) -> tuple[float, int]:
    """Share of the years a..b with a value (`have`) that are in `years`; and that count."""
    h = [y for y in have if a <= y <= b]
    if not h:
        return float("nan"), 0
    return sum(1 for y in h if y in years) / len(h), len(h)


# --- BIS ---


def annual_q4(q: Mapping[int, float]) -> Series:
    """Year -> Q4 value (quarter index y * 4 + 3)."""
    return {d // 4: v for d, v in q.items() if d % 4 == 3}


def annual_mean(q: Mapping[int, float]) -> Series:
    ys = {d // 4 for d in q}
    return {
        y: sum(q[y * 4 + k] for k in range(4)) / 4
        for y in ys
        if all(y * 4 + k in q for k in range(4))
    }


def add(a: Mapping[int, float], b: Mapping[int, float]) -> Series:
    return {k: a[k] + b[k] for k in a if k in b}


# --- screen and agreement ---


def window(s: Mapping[int, float], years: Sequence[int]) -> np.ndarray:
    return np.array([s.get(y, math.nan) for y in years], dtype=float)


@dataclass
class Scr:
    cls: str
    flags: list[str]
    acf1: float
    n: int

    def __str__(self) -> str:
        if self.cls == "short":
            return f"short ({self.n})"
        return f"{self.cls} ({' '.join(self.flags) or '-'}; acf1 {self.acf1:+.2f}; n {self.n})"


def screen(levels: np.ndarray) -> Scr:
    s = ss.screen(levels, "price", annual=True)
    cls, fl = ss.classify(s)
    return Scr(cls, fl, s.acf1.rho, s.n)


def matched(j: Mapping[int, float], b: Mapping[int, float], a: int, z: int) -> tuple[Scr, Scr]:
    """Screens of JST and BIS levels on the same years in a-1..z (both present)."""
    ys = [y for y in range(a - 1, z + 1) if y in j and y in b]
    full = list(range(a - 1, z + 1))
    keep = set(ys)
    jj = {y: j[y] for y in keep}
    bb = {y: b[y] for y in keep}
    return screen(window(jj, full)), screen(window(bb, full))


def logch(s: Mapping[int, float]) -> Series:
    return {y: math.log(s[y] / s[y - 1]) for y in s if y - 1 in s and s[y] > 0 and s[y - 1] > 0}


def _corr(pairs: list[tuple[float, float]]) -> float:
    if len(pairs) < 3:
        return float("nan")
    a = np.array(pairs)
    return float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])


@dataclass
class Agree:
    n_lev: int
    c_lev: float
    n_ch: int
    c_ch: float
    sd_ratio: float
    c_lead: float  # corr(J(t), B(t+1))
    c_lag: float  # corr(J(t), B(t-1))
    acf_j: float
    acf_b: float
    first: int
    last: int


def acf1(x: Mapping[int, float]) -> float:
    return _corr([(x[y], x[y - 1]) for y in x if y - 1 in x])


def agree(j: Mapping[int, float], b: Mapping[int, float], a: int = 0, z: int = 9999) -> Agree:
    """Level and change agreement of JST and BIS credit to GDP (% of GDP) over years a..z."""
    ov = [y for y in sorted(j) if y in b and a <= y <= z]
    jc = {y: v for y, v in logch(j).items() if a <= y <= z}
    bc = {y: v for y, v in logch(b).items() if a <= y <= z}
    both = [y for y in jc if y in bc]
    sd_r = (
        float(np.std([jc[y] for y in both], ddof=1) / np.std([bc[y] for y in both], ddof=1))
        if len(both) > 2
        else float("nan")
    )
    return Agree(
        n_lev=len(ov),
        c_lev=_corr([(j[y], b[y]) for y in ov]),
        n_ch=len(both),
        c_ch=_corr([(jc[y], bc[y]) for y in both]),
        sd_ratio=sd_r,
        c_lead=_corr([(jc[y], bc[y + 1]) for y in jc if y + 1 in bc]),
        c_lag=_corr([(jc[y], bc[y - 1]) for y in jc if y - 1 in bc]),
        acf_j=acf1({y: jc[y] for y in both}),
        acf_b=acf1({y: bc[y] for y in both}),
        first=min(ov) if ov else 0,
        last=max(ov) if ov else 0,
    )


def label(share: float, js: Scr, bs: Scr, c_ch: float, wide38_smoothed: bool) -> str:
    """The card's per country-period label (first match wins; 'partly' is prefixed)."""
    if share >= INTERP_SHARE:
        return "interpolated"
    pre = "partly interpolated; " if share > 0 else ""
    if not (js.cls == "smoothed" or wide38_smoothed):
        return pre + "not smoothed"
    if bs.n < MIN_CH or js.n < MIN_CH:
        return pre + "undetermined"
    if bs.cls == "smoothed":
        return pre + (
            "real persistence" if c_ch >= CORR_MIN else "both persistent, series disagree"
        )
    if js.cls == "smoothed":
        return pre + "JST-specific smoothing"
    return pre + "not smoothed"


# --- gate consequence ---


def bridge(s: Mapping[int, float], max_gap: int = MAX_GAP) -> tuple[Series, set[int]]:
    """wide-38's bridge: linear fill of interior gaps of at most `max_gap` years; filled years."""
    ys = sorted(s)
    out: Series = dict(s)
    filled: set[int] = set()
    for a, b in zip(ys, ys[1:], strict=False):
        if 0 < b - a - 1 <= max_gap:
            for y in range(a + 1, b):
                out[y] = s[a] + (s[b] - s[a]) * (y - a) / (b - a)
                filled.add(y)
    return dict(sorted(out.items())), filled


def touch_share(cells: Sequence[tuple[str, Sequence[int]]], bad: Mapping[str, set[int]]) -> float:
    """Share of dose cells (country, years used) with any used year in `bad[country]`."""
    if not cells:
        return float("nan")
    hit = sum(1 for c, ys in cells if any(y in bad.get(c, set()) for y in ys))
    return hit / len(cells)


def touch_label(share: float) -> str:
    if share >= TOUCH_RESTS:
        return "rests on interpolated stretches"
    if share >= TOUCH_PART:
        return "partly"
    return "no"


# --- main ---


def _fmt(x: float, d: int = 2) -> str:
    return "n/a" if not np.isfinite(x) else f"{x:+.{d}f}"


def _pct(x: float) -> str:
    return "n/a" if not np.isfinite(x) else f"{100 * x:.0f}%"


def load_jst() -> tuple[dict[str, Panel], dict[str, dict[str, float]]]:  # pragma: no cover
    """{var: {iso: {year: value}}} and the rounding unit u per (var, iso)."""
    import long_macro_build as lmb
    import long_x as lx

    rows = lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1")
    head = list(rows[0])
    iy, ii = head.index("year"), head.index("iso")
    vs = ("tloans", "thh", "tbus", "gdp")
    idx = {v: head.index(v) for v in vs}
    p: dict[str, Panel] = {v: {} for v in vs}
    dec: dict[str, dict[str, int]] = {v: {} for v in vs}
    for r in rows[1:]:
        if len(r) <= ii or not r[iy]:
            continue
        y = int(float(r[iy]))
        if y > JST_END:
            continue
        for v, j in idx.items():
            x = r[j].strip() if j < len(r) else ""
            if x in ("", "NA"):
                continue
            p[v].setdefault(r[ii], {})[y] = float(x)
            dec[v][r[ii]] = max(dec[v].get(r[ii], 0), decimals(x))
    u = {v: {c: 10.0**-k if k < MAX_DEC else 0.0 for c, k in dec[v].items()} for v in vs}
    return p, u


def load_bis(kind: str) -> dict[str, dict[int, float]]:  # pragma: no cover
    """Quarterly BIS credit to GDP (% of GDP), kind 'H' or 'N', from the cached P8 files."""
    import hhcredit1 as h

    out: dict[str, dict[int, float]] = {}
    for iso, c2 in ISO2.items():
        if kind == "H":
            f = p8_guard(
                h.cache() / HH_CREDIT_P8_PIN / f"{p8_series(BIS_HH_CREDIT, c2)}.csv",
                reader="jstcreditsmooth1",
            )
        else:
            f = p8_guard(
                h.cache()
                / "corp-credit-1"
                / p8path("<P8>")
                / f"{p8_series(BIS_CORP_CREDIT, c2)}.csv",
                reader="jstcreditsmooth1",
            )
        if f.exists():
            out[iso] = h.parse_p8(f.read_text())
    return out


def main() -> None:  # pragma: no cover - needs the cache
    p, u = load_jst()
    gdp = p["gdp"]
    bq = {"H": load_bis("H"), "N": load_bis("N")}
    bq["P"] = {c: add(bq["H"][c], bq["N"][c]) for c in bq["H"] if c in bq["N"]}
    comp = {"tloans": "P", "thh": "H", "tbus": "N"}

    def jratio(v: str, c: str) -> Series:
        x, g = p[v].get(c, {}), gdp.get(c, {})
        return {y: 100 * x[y] / g[y] for y in x if g.get(y, 0) > 0 and x[y] > 0}

    interp: dict[str, dict[str, dict[str, set[int]]]] = {}
    for v in ("tloans", "thh", "tbus", "gdp"):
        interp[v] = {}
        for c in (*W65, *EXTRA):
            if c in p[v]:
                interp[v][c] = transforms(p[v][c], None if v == "gdp" else gdp[c], u[v][c])

    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    L = [
        f"# jst-credit-smooth-1 results (run {now} UTC)",
        "",
        "Card: `research/cards/jst-credit-smooth-1.md`. Code: `research/lib/jstcreditsmooth1.py`.",
        "JST R6 (CC BY-NC-SA 4.0): statistics only. BIS via P8 (cached 2026-12-02, latest",
        "vintage). Annual BIS = Q4 unless stated. Credit/GDP in % of GDP.",
        "",
        "## 1. Linearity: share of years that are interpolated years (near-linear runs >= 2)",
        "",
        f"tol {REL_TOL} relative (levels, ratio; level also >= 2 rounding units) or {REL_TOL} in",
        "logs. Cells: share (years with a value); transforms that fire in brackets "
        "(L level, G ln, R ratio).",
        "",
        "| Country | " + " | ".join(f"tloans {a}-{b}" for a, b in PERIODS) + " | gdp 1881-2017 |",
        "|---|" + "---|" * (len(PERIODS) + 1),
    ]
    tag = {"level": "L", "ln": "G", "ratio": "R"}
    shares: dict[tuple[str, int], float] = {}
    for c in W65:
        cells = []
        for a, b in PERIODS:
            d = interp["tloans"][c]
            sh, n = share_in(union(d), p["tloans"][c], a, b)
            shares[(c, a)] = sh if np.isfinite(sh) else 0.0
            fired = "".join(tag[k] for k, ys in d.items() if any(a <= y <= b for y in ys))
            cells.append(f"{_pct(sh)} ({n}){' [' + fired + ']' if fired else ''}")
        gs, gn = share_in(union(interp["gdp"][c]), gdp[c], 1881, 2017)
        L.append(f"| {c} | " + " | ".join(cells) + f" | {_pct(gs)} ({gn}) |")
    L += ["", "Interpolated stretches of tloans (years, transform):", ""]
    for c in W65:
        st = []
        for k, ys in interp["tloans"][c].items():
            st += [f"{a}-{b} {tag[k]}" if a != b else f"{a} {tag[k]}" for a, b in runs(ys)]
        L.append(f"- {c}: {', '.join(sorted(st)) or 'none'}")

    # chance baseline on BIS
    L += [
        "",
        "Chance baseline: the same statistic on BIS (H + N) annual Q4 credit to GDP (ratio and "
        "ln ratio), and on JST tloans/gdp's ratio and ln transforms over the same years.",
        "",
        "| Country | overlap | BIS share | JST (ratio, ln) share same years |",
        "|---|---|---:|---:|",
    ]
    for c in W65:
        b4 = annual_q4(bq["P"].get(c, {}))
        jr = jratio("tloans", c)
        ov = sorted(y for y in b4 if y in jr)
        if not ov:
            L.append(f"| {c} | none | n/a | n/a |")
            continue
        bt = union(transforms(b4, None, 0.0))  # b4 is already a ratio: level = ratio
        jt = union({k: s for k, s in interp["tloans"][c].items() if k in ("ln", "ratio")})
        bs, _ = share_in(bt, ov, ov[0], ov[-1])
        js, _ = share_in(jt, ov, ov[0], ov[-1])
        L.append(f"| {c} | {ov[0]}-{ov[-1]} | {_pct(bs)} | {_pct(js)} |")

    # 2. matched screens
    L += [
        "",
        "## 2. Screens: wide-38's (bridged, JST alone) and matched (same years, JST vs BIS)",
        "",
        "| Country | Period | wide-38 screen (bridged) | JST matched | BIS matched (Q4) | "
        "BIS matched (4-quarter mean) |",
        "|---|---|---|---|---|---|",
    ]
    labels: dict[tuple[str, int], str] = {}
    scr: dict[tuple[str, int], tuple[Scr, Scr, Scr]] = {}
    for c in W65:
        lr = {y: math.log(v) for y, v in jratio("tloans", c).items()}
        br, _ = bridge(lr)
        b4 = annual_q4(bq["P"].get(c, {}))
        bm = annual_mean(bq["P"].get(c, {}))
        jr = jratio("tloans", c)
        for a, b in PERIODS:
            w = screen(
                np.array([math.exp(br[y]) if y in br else math.nan for y in range(a - 1, b + 1)])
            )
            js, bs = matched(jr, b4, a, b)
            _, bms = matched(jr, bm, a, b)
            scr[(c, a)] = (w, js, bs)
            L.append(f"| {c} | {a}-{b} | {w} | {js} | {bs} | {bms} |")
    L += [
        "",
        "Whole overlap, matched years (card statistic 2's shown cell; added after review of #287):",
        "",
    ]
    for c in W65:
        b4 = annual_q4(bq["P"].get(c, {}))
        jr = jratio("tloans", c)
        ov = sorted(y for y in b4 if y in jr)
        jw, bw = matched(jr, b4, ov[0] + 1, ov[-1])
        L.append(f"- {c} {ov[0]}-{ov[-1]}: JST {jw}; BIS Q4 {bw}")

    # 3. agreement
    L += [
        "",
        "## 3. Agreement over the overlap (annual Q4; tloans vs BIS H + N)",
        "",
        "| Country | overlap | corr level | corr dln | SD ratio J/B | corr J(t),B(t+1) | "
        "corr J(t),B(t-1) | acf1 J | acf1 B | corr dln 1985-2017 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    ag: dict[str, Agree] = {}
    ag85: dict[str, Agree] = {}
    for c in W65:
        b4 = annual_q4(bq["P"].get(c, {}))
        jr = jratio("tloans", c)
        g = agree(jr, b4)
        g2 = agree(jr, b4, 1984, 2017)
        ag[c], ag85[c] = g, g2
        L.append(
            f"| {c} | {g.first}-{g.last} | {_fmt(g.c_lev)} | {_fmt(g.c_ch)} | "
            f"{g.sd_ratio:.2f} | {_fmt(g.c_lead)} | {_fmt(g.c_lag)} | {_fmt(g.acf_j)} | "
            f"{_fmt(g.acf_b)} | {_fmt(g2.c_ch)} |"
        )
    L += [
        "",
        "Shown: thh vs BIS H and tbus vs BIS N (17 countries with a cached BIS series).",
        "",
        "| Country | thh overlap | corr level | corr dln | acf1 J/B | tbus overlap | corr level | "
        "corr dln | acf1 J/B |",
        "|---|---|---:|---:|---|---|---:|---:|---|",
    ]
    for c in (*W65, *EXTRA):
        cells = []
        for v in ("thh", "tbus"):
            b4 = annual_q4(bq[comp[v]].get(c, {}))
            jr = jratio(v, c)
            if not b4 or not jr:
                cells.append("n/a | n/a | n/a | n/a")
                continue
            g = agree(jr, b4)
            cells.append(
                f"{g.first}-{g.last} | {_fmt(g.c_lev)} | {_fmt(g.c_ch)} | "
                f"{_fmt(g.acf_j)}/{_fmt(g.acf_b)}"
            )
        L.append(f"| {c} | " + " | ".join(cells) + " |")

    # labels per country-period
    L += [
        "",
        "## 4. Labels per country-period (card rules; change corr on the period's overlap)",
        "",
        "| Country | " + " | ".join(f"{a}-{b}" for a, b in PERIODS) + " |",
        "|---|" + "---|" * len(PERIODS),
    ]
    for c in W65:
        cells = []
        for a, b in PERIODS:
            w, js, bs = scr[(c, a)]
            cc = agree(jratio("tloans", c), annual_q4(bq["P"].get(c, {})), a - 1, b).c_ch
            lab = label(shares[(c, a)], js, bs, cc, w.cls == "smoothed")
            labels[(c, a)] = lab
            cells.append(lab + (f" (corr {_fmt(cc)})" if np.isfinite(cc) else ""))
        L.append(f"| {c} | " + " | ".join(cells) + " |")

    # 5. BIS quarterly native screen 1985-2017
    L += ["", "## 5. BIS (H + N) quarterly native screen, 1985Q1-2017Q4 (shown)", ""]
    for c in W65:
        q = bq["P"].get(c, {})
        ds = list(range(1984 * 4 + 3, 2017 * 4 + 4))
        s = ss.screen(window(q, ds), "price", annual=False)
        cls, fl = ss.classify(s)
        L.append(f"- {c}: {cls} ({' '.join(fl) or '-'}; acf1 {s.acf1.rho:+.2f}; n {s.n})")

    # 6. gate consequence
    import hhcredit1_r53 as r53
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    vars_ = ["eq_tr", "bill_rate", "cpi", "thh", "tbus", "gdp"]
    j = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), vars_)
    q = {v: {iso: {d.year: x for d, x in ser} for iso, ser in j[v].items()} for v in vars_}
    ex = jg.excess(q["eq_tr"], q["bill_rate"])
    clean: Panel = {}
    for iso, s in ex.items():
        hyper = jg.hyper_years(q["cpi"].get(iso, {}))
        clean[iso] = {y: v for y, v in s.items() if not jg.dropped(iso, y, hyper)}
    e = r53.relative(clean)
    L += ["", "## 6. Consequence: dose cells touching an interpolated year", ""]
    L += [
        "| Gate | series | cells | touch share | label | by country (share) |",
        "|---|---|---:|---:|---|---|",
    ]
    for gate, v in (("R53", "thh"), ("R54", "tbus")):
        import hhcredit1 as h

        dose = h.demean(r53.ratio_change(q[v], q["gdp"]))
        rows = r53.rows_for(e, dose)
        cells_ = [(r[0], (r[1], r[1] - 3)) for r in rows]
        bad: dict[str, set[int]] = {}
        for c in {r[0] for r in rows}:
            if c in p[v]:
                bad[c] = union(transforms(p[v][c], gdp[c], u[v][c]))
        sh = touch_share(cells_, bad)
        byc = []
        for c in sorted({r[0] for r in rows}):
            cs = [x for x in cells_ if x[0] == c]
            t = touch_share(cs, bad)
            if t > 0:
                byc.append(f"{c} {_pct(t)}")
        L.append(
            f"| {gate} | {v}/gdp, s and s-3 | {len(cells_)} | {_pct(sh)} | {touch_label(sh)} | "
            f"{', '.join(byc) or '-'} |"
        )
    for span in ((1952, 2017), (1910, 2017)):
        cells_ = []
        bad = {}
        for c in W65:
            lr = {y: math.log(v) for y, v in jratio("tloans", c).items()}
            br, filled = bridge(lr)
            bad[c] = union(interp["tloans"][c]) | filled
            cells_ += [
                (c, (t, t - 5)) for t in range(span[0], span[1] + 1) if t in br and t - 5 in br
            ]
        sh = touch_share(cells_, bad)
        only_i = touch_share(cells_, {c: union(interp["tloans"][c]) for c in W65})
        byc = []
        for c in W65:
            cs = [x for x in cells_ if x[0] == c]
            t = touch_share(cs, bad)
            if t > 0:
                byc.append(f"{c} {_pct(t)}")
        L.append(
            f"| W65 d(t) {span[0]}-{span[1]} | ln(tloans/gdp), t and t-5 (+ bridged years) | "
            f"{len(cells_)} | {_pct(sh)} (interp. only {_pct(only_i)}) | {touch_label(sh)} | "
            f"{', '.join(byc) or '-'} |"
        )
    # 6b. post hoc (review of #287): what the gates' doses actually read
    L += [
        "",
        "### 6b. Post hoc (review of #287): touches counted over what each dose actually reads",
        "",
        "The card's cells above count only a country's own values. W65's dose is one order "
        "parameter r(t) per year built from all 12 countries' phases, which read L(t-30..t) "
        "(5-year change, 10-year trend, 15-year SD window, one-year velocity); R53/R54's dose "
        "is demeaned across countries, so each cell reads every country's x at s (values at s "
        "and s-3). A touched value enters with weight about 1/N (1/12 in W65), and each "
        "stretch is 2 years, so a touch is a small share of the dose.",
        "",
        "| Gate | what is read | dose units | touched (interpolated) | touched (+ W65 bridged) |",
        "|---|---|---:|---:|---:|",
    ]
    bad_i = {c: union(interp["tloans"][c]) for c in W65}
    bad_b = {}
    for c in W65:
        _, filled = bridge({y: math.log(v) for y, v in jratio("tloans", c).items()})
        bad_b[c] = bad_i[c] | filled
    yrs = list(range(1952, 2018))
    ti = [t for t in yrs if any(y in bad_i[c] for c in W65 for y in range(t - 30, t + 1))]
    tb = [t for t in yrs if any(y in bad_b[c] for c in W65 for y in range(t - 30, t + 1))]
    L.append(
        f"| W65 | all 12 countries' L(t-30..t) | {len(yrs)} dose years | {len(ti)} "
        f"({_pct(len(ti) / len(yrs))}) | {len(tb)} ({_pct(len(tb) / len(yrs))}) |"
    )
    for gate, v in (("R53", "thh"), ("R54", "tbus")):
        xr = r53.ratio_change(q[v], q["gdp"])
        rows = r53.rows_for(e, h.demean(xr))
        bad_v = {c: union(transforms(p[v][c], gdp[c], u[v][c])) for c in xr if c in p[v]}
        hit = [
            r
            for r in rows
            if any(
                r[1] in xs and (r[1] in bad_v.get(c, set()) or r[1] - 3 in bad_v.get(c, set()))
                for c, xs in xr.items()
            )
        ]
        who = sorted(
            {
                c
                for r in hit
                for c, xs in xr.items()
                if r[1] in xs and (r[1] in bad_v.get(c, set()) or r[1] - 3 in bad_v.get(c, set()))
            }
        )
        L.append(
            f"| {gate} | every country's {v}/gdp at s and s-3 (demean) | {len(rows)} cells | "
            f"{len(hit)} ({_pct(len(hit) / len(rows))}; via {', '.join(who)}) | n/a |"
        )
    L += [
        "",
        "Interpolated years of thh and tbus (all transforms), 17 countries:",
        "",
    ]
    for v in ("thh", "tbus"):
        for c in (*W65, *EXTRA):
            if c not in p[v]:
                continue
            ys = union(transforms(p[v][c], gdp[c], u[v][c]))
            if ys:
                L.append(
                    f"- {v} {c}: "
                    + ", ".join(f"{a}-{b}" if a != b else str(a) for a, b in runs(ys))
                )
    # 7. post hoc diagnostics (after the first run; not on the card, not used for labels)
    L += [
        "",
        "## 7. Shown after the first run (post hoc, not on the card, not used for any label)",
        "",
        "(a) JST tloans/gdp screened **without** wide-38's bridge (gaps stay gaps):",
        "",
        "| Country | " + " | ".join(f"{a}-{b}" for a, b in PERIODS) + " |",
        "|---|" + "---|" * len(PERIODS),
    ]
    for c in W65:
        jr = jratio("tloans", c)
        cells = [str(screen(window(jr, list(range(a - 1, b + 1))))) for a, b in PERIODS]
        L.append(f"| {c} | " + " | ".join(cells) + " |")
    L += [
        "",
        "(b) Linearity sensitivity: share of tloans years in near-linear runs at looser "
        "tolerances (all periods 1881-2017).",
        "",
        "| Country | tol 0.1% | tol 0.5% | tol 1% | tol 1% on the BIS overlap, ratio only: BIS "
        "/ JST | tol 1%: stretches (all transforms) |",
        "|---|---:|---:|---:|---|---|",
    ]
    for c in W65:
        x = p["tloans"][c]
        cells = []
        for tl in (REL_TOL, 0.005, 0.01):
            d = transforms(x, gdp[c], u["tloans"][c], tl)
            cells.append(_pct(share_in(union(d), x, 1881, 2017)[0]))
        d1 = union(transforms(x, gdp[c], u["tloans"][c], 0.01))
        b4 = annual_q4(bq["P"].get(c, {}))
        jr = jratio("tloans", c)
        ov = sorted(y for y in b4 if y in jr)
        bsh = share_in(transforms(b4, None, 0.0, 0.01)["level"], ov, ov[0], ov[-1])[0]
        jsh = share_in(transforms(x, gdp[c], 0.0, 0.01)["ratio"], ov, ov[0], ov[-1])[0]
        txt = ", ".join(f"{a}-{b}" if a != b else str(a) for a, b in runs(d1))
        L.append(
            f"| {c} | " + " | ".join(cells) + f" | {ov[0]}-{ov[-1]}: {_pct(bsh)} / {_pct(jsh)} | "
            f"{txt or '-'} |"
        )
    bq_pm = {c: annual_mean(bq["P"].get(c, {})) for c in W65}
    L += [
        "",
        "(c) Timing: JST tloans/gdp annual log change against BIS Q4 and BIS 4-quarter mean, "
        "1985-2017 (does JST behave like a year-end or a year-average stock?).",
        "",
        "| Country | corr Q4 | corr 4q-mean | J(t),Q4(t+1) | J(t),Q4(t-1) | acf1 J | acf1 Q4 | "
        "acf1 mean |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c in W65:
        jr = jratio("tloans", c)
        g = agree(jr, annual_q4(bq["P"].get(c, {})), 1984, 2017)
        m = agree(jr, bq_pm[c], 1984, 2017)
        L.append(
            f"| {c} | {_fmt(g.c_ch)} | {_fmt(m.c_ch)} | {_fmt(g.c_lead)} | {_fmt(g.c_lag)} | "
            f"{_fmt(g.acf_j)} | {_fmt(g.acf_b)} | {_fmt(m.acf_b)} |"
        )
    OUT.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
