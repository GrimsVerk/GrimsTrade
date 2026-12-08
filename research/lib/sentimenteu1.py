# ruff: noqa: E501
"""Lane sentiment-eu-1: out-of-sample replication of Schmeling (2009) on the years his sample
never saw (card: research/cards/sentiment-eu-1.md, pushed before any number of the test).

Claim (Schmeling 2009, JEF 16(3); working paper Hannover DP 407, 2008, eq. (3), Table 4 A):
a country's consumer confidence predicts LOWER average raw local-currency market returns over
the next k months, pooled with country fixed effects, slopes common, all right-hand-side
variables standardized, controls Psi = annual CPI inflation, annual industrial-production
growth, term spread, dividend yield, detrended (6 months) short rate. Sample 1985-01..2005-12.

Here: the 12 countries whose confidence index he took from DG ECFIN (AT BE DK FI FR DE IE IT
NL ES SE UK), French's international country files (value-weighted Mkt, local currency, as his
footnote 7), Eurostat controls; gating dose months 2006-01 .. (2025-12 - k).

Only cached files are read; no network. Inputs (all open):
  <cache>/sentiment-eu-1/2026-12-08/ecfin/consumer_total_sa_nace2.zip   (DG ECFIN, CC BY 4.0)
  <cache>/inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip
  <cache>/sentiment-eu-1/2026-12-08/eurostat/...                      (Eurostat, CC BY 4.0)
  <cache>/data-long-4/french/2026-11-24/F-F_International_Countries*.zip (Ken French)

    uv run python -I research/lib/sentimenteu1.py cover   # coverage only (spans, counts)
    DRY=1 uv run python -I research/lib/sentimenteu1.py   # dry run: dose checks, no fit
    uv run python -I research/lib/sentimenteu1.py         # the one real run -> results/
"""

from __future__ import annotations

import contextlib
import csv
import io
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

# (EC code, French file, Eurostat geo of the short rate) in the card's order
COUNTRIES: tuple[tuple[str, str, str], ...] = (
    ("AT", "Austria.Dat", "EA"), ("BE", "Belgium.Dat", "EA"), ("DK", "Denmark.Dat", "DK"),
    ("FI", "Finland.Dat", "EA"), ("FR", "France.Dat", "EA"), ("DE", "Germany.Dat", "EA"),
    ("IE", "Ireland.Dat", "EA"), ("IT", "Italy.Dat", "EA"), ("NL", "Nethrlnd.Dat", "EA"),
    ("ES", "Spain.Dat", "EA"), ("SE", "Sweden.Dat", "SE"), ("UK", "UK.Dat", "UK"),
)  # fmt: skip
CODES = tuple(c for c, _, _ in COUNTRIES)
EURO_FROM = 1999 * 12  # 1999-01: euro members' short rate = the euro area's 3-month rate

Mon = dict[int, float]


def mi(y: int, m: int) -> int:
    return 12 * y + m - 1


def m_label(m: int) -> str:
    y, mo = divmod(m, 12)
    return f"{y}-{mo + 1:02d}"


# ------------------------------------------------------------------ parsers (pure)

_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _colnum(ref: str) -> int:
    g = re.match(r"([A-Z]+)", ref)
    if g is None:
        raise ValueError(ref)
    c = 0
    for ch in g.group(1):
        c = c * 26 + ord(ch) - 64
    return c


def excel_month(serial: float) -> int:
    """Excel day serial (1900 system) -> month index."""
    d = date(1899, 12, 30) + timedelta(days=int(serial))
    return mi(d.year, d.month)


def parse_sheet(sheet_xml: bytes, shared: Sequence[str]) -> dict[str, Mon]:
    """A DG ECFIN series sheet (row 1: series names from column B on; column A: Excel dates)
    -> {series name: {month: value}}; empty and non-numeric cells skipped."""
    head: dict[int, str] = {}
    out: dict[str, Mon] = {}
    for i, r in enumerate(ET.fromstring(sheet_xml).iter(_NS + "row")):
        cells: dict[int, str] = {}
        for c in r.iter(_NS + "c"):
            v = c.find(_NS + "v")
            if v is None or v.text is None:
                continue
            cells[_colnum(c.get("r") or "")] = shared[int(v.text)] if c.get("t") == "s" else v.text
        if i == 0:
            head = {k: v for k, v in cells.items() if k > 1}
            out = {h: {} for h in head.values()}
            continue
        try:
            m = excel_month(float(cells.get(1, "")))
        except ValueError:
            continue
        for k, h in head.items():
            s = cells.get(k)
            if s is None:
                continue
            with contextlib.suppress(ValueError):
                out[h][m] = float(s)
    return out


def read_xlsx_sheet(blob: bytes, sheet_name: str) -> dict[str, Mon]:  # pragma: no cover
    x = zipfile.ZipFile(io.BytesIO(blob))
    shared = [
        "".join(t.text or "" for t in si.iter(_NS + "t"))
        for si in ET.fromstring(x.read("xl/sharedStrings.xml")).iter(_NS + "si")
    ]
    wb = ET.fromstring(x.read("xl/workbook.xml"))
    names = [s.get("name") for s in wb.iter(_NS + "sheet")]
    return parse_sheet(x.read(f"xl/worksheets/sheet{names.index(sheet_name) + 1}.xml"), shared)


def parse_french_block(text: str, title: str) -> Mon:
    """The monthly `Mkt` column of the block whose title line contains `title` (e.g.
    'Value-Weight Local  Returns      All 4 Data Items Not Reqd'), in %; -99.99 dropped."""
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if title in ln)
    out: Mon = {}
    for ln in lines[start + 3 :]:
        p = ln.split()
        if not p or not re.fullmatch(r"\d{6}", p[0]):
            break
        v = float(p[1])
        if v > -99:
            out[mi(int(p[0][:4]), int(p[0][4:]))] = v
    return out


LOCAL = "Value-Weight Local  Returns      All 4 Data Items Not Reqd"
DOLLAR = "Value-Weight Dollar Returns      All 4 Data Items Not Reqd"


def parse_eurostat(lines: Iterable[str]) -> dict[str, Mon]:
    """Eurostat SDMX-CSV -> {geo: {month: value}}."""
    out: dict[str, Mon] = {}
    for row in csv.DictReader(lines):
        v = row.get("OBS_VALUE", "")
        if not v:
            continue
        y, mo = row["TIME_PERIOD"].split("-")
        out.setdefault(row["geo"], {})[mi(int(y), int(mo))] = float(v)
    return out


# ------------------------------------------------------------------ inputs (cache)


def cache_root() -> Path:  # pragma: no cover
    from grimstrade.cache import cache_root as cr

    return Path(cr())


def load_inputs() -> dict[str, object]:  # pragma: no cover - needs the cache
    root = cache_root()
    own = root / "sentiment-eu-1/2026-12-08"
    z = zipfile.ZipFile(own / "ecfin/consumer_total_sa_nace2.zip")
    cons = read_xlsx_sheet(z.read(z.namelist()[0]), "CONSUMER MONTHLY")
    zm = zipfile.ZipFile(root / "inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip")
    main = read_xlsx_sheet(zm.read("main_indicators_nace2.xlsx"), "MONTHLY")
    from snaps import DATA_LONG4_FRENCH_PIN

    fr = root / DATA_LONG4_FRENCH_PIN
    zw = zipfile.ZipFile(fr / "F-F_International_Countries.zip")
    zo = zipfile.ZipFile(fr / "F-F_International_Countries_Wout_Div.zip")
    ret_l, ret_lx, ret_d = {}, {}, {}
    for cc, f, _ in COUNTRIES:
        tw = zw.read(f).decode("latin1")
        ret_l[cc] = parse_french_block(tw, LOCAL)
        ret_d[cc] = parse_french_block(tw, DOLLAR)
        ret_lx[cc] = parse_french_block(zo.read(f).decode("latin1"), LOCAL)
    es = own / "eurostat"

    def es_file(p: Path) -> dict[str, Mon]:
        return parse_eurostat(p.read_text().splitlines())

    hicp = es_file(es / "prc_hicp_manr.csv")
    lt = es_file(es / "irt_lt_mcby_m.csv")
    ip: dict[str, Mon] = {}
    st: dict[str, Mon] = {}
    for p in sorted((es / "sts_inpr_m").glob("*.csv")):
        ip.update(es_file(p))
    for p in sorted((es / "irt_st_m").glob("*.csv")):
        st.update(es_file(p))
    return {
        "cons": cons, "main": main, "ret_l": ret_l, "ret_lx": ret_lx, "ret_d": ret_d,
        "hicp": hicp, "lt": lt, "ip": ip, "st": st,
    }  # fmt: skip


def span(d: Mapping[int, float]) -> str:
    if not d:
        return "none"
    ks = sorted(d)
    gaps = (ks[-1] - ks[0] + 1) - len(ks)
    return f"{m_label(ks[0])}..{m_label(ks[-1])} n{len(ks)}" + (f" gaps{gaps}" if gaps else "")


def coverage() -> str:  # pragma: no cover - needs the cache
    inp = load_inputs()
    cons: dict[str, Mon] = inp["cons"]  # type: ignore[assignment]
    main: dict[str, Mon] = inp["main"]  # type: ignore[assignment]
    out = ["| Country | Q2 | Q4 | Q7 | Q11 | CONS (published) | French local Mkt | HICP | IP | 10y | 3m |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for cc, _, stg in COUNTRIES:
        q = [span(cons.get(f"CONS.{cc}.TOT.{n}.BS.M", {})) for n in (2, 4, 7, 11)]
        cells = [
            *q,
            span(main.get(f"{cc}.CONS", {})),
            span(inp["ret_l"][cc]),  # type: ignore[index]
            span(inp["hicp"].get(cc, {})),  # type: ignore[attr-defined]
            span(inp["ip"].get(cc, {})),  # type: ignore[attr-defined]
            span(inp["lt"].get(cc, {})),  # type: ignore[attr-defined]
            span(inp["st"].get(stg, {})) + ("" if stg == cc else f" ({stg})"),  # type: ignore[attr-defined]
        ]
        out.append(f"| {cc} | " + " | ".join(cells) + " |")
    return "\n".join(out)


# ------------------------------------------------------------------ construction (pure)

FILLED: dict[str, tuple[int, int]] = {
    "IE": (mi(2023, 2), mi(2024, 7)),
    "ES": (mi(2024, 10), mi(2025, 4)),
}
CTRL = ("infl", "ipg", "term", "dp", "str")
GATE_FROM = mi(2006, 1)
RET_END = mi(2025, 12)
PAPER = (mi(1985, 1), mi(2005, 12))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars
N_S = 1000
SEED = 8112
SIGN = -1
PRIMARY = tuple(c for c in CODES if c != "UK")


def old_cci(q2: Mon, q4: Mon, q7: Mon, q11: Mon) -> Mon:
    """Pre-2019 DG ECFIN consumer confidence: (Q2 + Q4 - Q7 + Q11) / 4, months with all four."""
    return {m: (q2[m] + q4[m] - q7[m] + q11[m]) / 4 for m in q2 if m in q4 and m in q7 and m in q11}


def drop_filled(d: Mon, cc: str) -> Mon:
    if cc not in FILLED:
        return dict(d)
    a, b = FILLED[cc]
    return {m: v for m, v in d.items() if not a <= m <= b}


def fwd_mean(r: Mon, m: int, k: int) -> float | None:
    """(1/k) x sum of r over m+1 .. m+k, None unless all present."""
    v = [r.get(m + j) for j in range(1, k + 1)]
    if any(x is None for x in v):
        return None
    return sum(v) / k  # type: ignore[arg-type]


def controls_at(
    m: int, hicp: Mon, ip: Mon, lt: Mon, st: Mon, rw: Mon, rx: Mon
) -> dict[str, float] | None:
    """The paper's Psi as known at the end of month m (card): infl = HICP annual rate of m-1;
    ipg = 100 (IP(m-2)/IP(m-14) - 1); term = 10y(m) - 3m(m); dp = sum over m-11..m of
    (with-dividend minus without-dividend return); str = 3m(m) - mean 3m(m-6..m-1)."""
    need = [hicp.get(m - 1), ip.get(m - 2), ip.get(m - 14), lt.get(m), st.get(m)]
    need += [st.get(m - j) for j in range(1, 7)]
    need += [rw.get(m - j) for j in range(12)] + [rx.get(m - j) for j in range(12)]
    if any(x is None for x in need):
        return None
    return {
        "infl": hicp[m - 1],
        "ipg": 100.0 * (ip[m - 2] / ip[m - 14] - 1.0),
        "term": lt[m] - st[m],
        "dp": sum(rw[m - j] - rx[m - j] for j in range(12)),
        "str": st[m] - sum(st[m - j] for j in range(1, 7)) / 6.0,
    }


Row = tuple[str, int, float, float, dict[str, float]]  # country, month, y, dose, controls


def make_rows(
    doses: Mapping[str, Mon],
    rets: Mapping[str, Mon],
    ctrls: Mapping[str, Mapping[int, dict[str, float]]] | None,
    k: int,
    lo: int,
    hi_ret: int,
    countries: Sequence[str],
    shift: int = 0,
) -> list[Row]:
    """Rows (i, m): lo <= m, m + k <= hi_ret, dose(m - shift), outcome and (if ctrls) controls
    present."""
    out: list[Row] = []
    for cc in countries:
        d, r = doses.get(cc, {}), rets.get(cc, {})
        cm = ctrls.get(cc, {}) if ctrls is not None else None
        for m in range(lo, hi_ret - k + 1):
            dv = d.get(m - shift)
            if dv is None:
                continue
            y = fwd_mean(r, m, k)
            if y is None:
                continue
            cv: dict[str, float] = {}
            if cm is not None:
                c = cm.get(m)
                if c is None:
                    continue
                cv = c
            out.append((cc, m, y, dv, cv))
    return out


def zscore_within(vals: np.ndarray, groups: Sequence[str]) -> np.ndarray:
    out = np.empty_like(vals, dtype=float)
    g = np.array(groups)
    for c in sorted(set(groups)):
        ix = g == c
        v = vals[ix]
        sd = v.std(ddof=1) if ix.sum() > 1 else 0.0
        out[ix] = (v - v.mean()) / sd if sd > 0 else 0.0
    return out


def design(rows: Sequence[Row], ctrl: Sequence[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """X = [z dose, z controls..., country dummies], y, month; z within country."""
    cs = [r[0] for r in rows]
    cols = [zscore_within(np.array([r[3] for r in rows], float), cs)]
    for c in ctrl:
        cols.append(zscore_within(np.array([r[4][c] for r in rows], float), cs))
    locs = sorted(set(cs))
    for c in locs:
        cols.append(np.array([1.0 if x == c else 0.0 for x in cs]))
    x = np.column_stack(cols)
    return x, np.array([r[2] for r in rows], float), np.array([r[1] for r in rows])


def fit(rows: Sequence[Row], ctrl: Sequence[str], lags: int) -> tuple[float, float, int]:
    from gatepower import dk_fit

    if not rows:
        return math.nan, math.nan, 0
    x, y, p = design(rows, ctrl)
    b, t = dk_fit(x, y, p, lags, 0)
    return b, t, len(rows)


def participation(cols: Sequence[Mapping[int, float]], min_common: int = 24) -> float:
    """(sum lambda)^2 / sum lambda^2 of the pairwise correlation matrix of the series."""
    n = len(cols)
    c = np.eye(n)
    for i in range(n):
        for j in range(i + 1, n):
            ks = sorted(set(cols[i]) & set(cols[j]))
            if len(ks) >= min_common:
                c[i, j] = c[j, i] = float(
                    np.corrcoef([cols[i][k] for k in ks], [cols[j][k] for k in ks])[0, 1]
                )
    lam = np.clip(np.linalg.eigvalsh(c), 0, None)
    return float(lam.sum() ** 2 / (lam**2).sum())


def acf1(d: Mapping[int, float]) -> float:
    ks = [k for k in sorted(d) if k - 1 in d]
    if len(ks) < 3:
        return math.nan
    return float(np.corrcoef([d[k] for k in ks], [d[k - 1] for k in ks])[0, 1])


def neg_rank(t: float, others: Sequence[float]) -> int:
    return 1 + sum(1 for x in others if not math.isnan(x) and x < t)


# ------------------------------------------------------------------ the run (cache)

PAPER_T1 = {  # Table 1 of DP 407: market mu, sigma; confidence mu, sigma, rho(1)
    "AT": (1.40, 4.67, -1.36, 6.41, 0.91), "BE": (1.29, 5.09, -7.00, 9.53, 0.95),
    "DK": (1.06, 5.13, 5.38, 8.36, 0.95), "FI": (1.46, 8.97, 14.90, 3.84, 0.89),
    "FR": (1.23, 5.89, -18.60, 8.49, 0.94), "DE": (0.79, 6.16, -8.98, 8.79, 0.97),
    "IE": (1.33, 5.26, -3.87, 13.52, 0.97), "IT": (1.29, 7.09, -12.78, 7.06, 0.93),
    "NL": (1.11, 5.07, 4.02, 11.68, 0.97), "ES": (1.20, 5.75, -10.34, 8.96, 0.95),
    "SE": (1.29, 6.69, 7.39, 7.21, 0.94), "UK": (1.07, 4.64, -8.25, 7.81, 0.93),
}  # fmt: skip
PAPER_START = {"AT": mi(1996, 1), "DK": mi(1989, 1), "FI": mi(1995, 11), "DE": mi(1986, 1),
               "IE": mi(1991, 1), "ES": mi(1988, 1), "SE": mi(1995, 9)}  # fmt: skip


class Inputs:  # pragma: no cover - needs the cache
    def __init__(self) -> None:
        inp = load_inputs()
        cons: dict[str, Mon] = inp["cons"]  # type: ignore[assignment]
        main: dict[str, Mon] = inp["main"]  # type: ignore[assignment]
        self.raw_dose: dict[str, Mon] = {}
        self.pub_dose: dict[str, Mon] = {}
        for cc in CODES:
            q = [cons.get(f"CONS.{cc}.TOT.{n}.BS.M", {}) for n in (2, 4, 7, 11)]
            self.raw_dose[cc] = old_cci(*q)
            self.pub_dose[cc] = main.get(f"{cc}.CONS", {})
        self.dose = {c: drop_filled(d, c) for c, d in self.raw_dose.items()}
        self.pub = {c: drop_filled(d, c) for c, d in self.pub_dose.items()}
        self.ret_l: dict[str, Mon] = inp["ret_l"]  # type: ignore[assignment]
        self.ret_d: dict[str, Mon] = inp["ret_d"]  # type: ignore[assignment]
        ret_x: dict[str, Mon] = inp["ret_lx"]  # type: ignore[assignment]
        hicp: dict[str, Mon] = inp["hicp"]  # type: ignore[assignment]
        ip: dict[str, Mon] = inp["ip"]  # type: ignore[assignment]
        lt: dict[str, Mon] = inp["lt"]  # type: ignore[assignment]
        st: dict[str, Mon] = inp["st"]  # type: ignore[assignment]
        self.ctrl: dict[str, dict[int, dict[str, float]]] = {}
        self.dp_only: dict[str, dict[int, dict[str, float]]] = {}
        for cc, _, stg in COUNTRIES:
            s3 = st.get(stg, {})
            if stg == "EA":
                s3 = {m: v for m, v in s3.items() if m >= EURO_FROM}
            rw, rx = self.ret_l[cc], ret_x[cc]
            cm: dict[int, dict[str, float]] = {}
            dm: dict[int, dict[str, float]] = {}
            for m in range(mi(1985, 1), RET_END + 1):
                c = controls_at(m, hicp.get(cc, {}), ip.get(cc, {}), lt.get(cc, {}), s3, rw, rx)
                if c is not None:
                    cm[m] = c
                if all(rw.get(m - j) is not None and rx.get(m - j) is not None for j in range(12)):
                    dm[m] = {"dp": sum(rw[m - j] - rx[m - j] for j in range(12))}
            self.ctrl[cc] = cm
            self.dp_only[cc] = dm


def lags_for(k: int) -> int:
    return 2 if k == 1 else k


def gate_rows(
    inp: Inputs, k: int = 12, shift: int = 0, **kw: object
) -> list[Row]:  # pragma: no cover
    doses = kw.get("doses", inp.dose)
    rets = kw.get("rets", inp.ret_l)
    ctrls = kw.get("ctrls", inp.ctrl)
    countries = kw.get("countries", PRIMARY)
    lo = int(kw.get("lo", GATE_FROM))  # type: ignore[call-overload]
    hi = int(kw.get("hi", RET_END))  # type: ignore[call-overload]
    return make_rows(doses, rets, ctrls, k, lo, hi, countries, shift)  # type: ignore[arg-type]


def mean_series(rows: Sequence[Row]) -> tuple[list[date], list[float], list[float]]:
    """Cross-country means by month of the within-country z dose and of y (rule (b) input)."""
    cs = [r[0] for r in rows]
    z = zscore_within(np.array([r[3] for r in rows], float), cs)
    by: dict[int, list[tuple[float, float]]] = {}
    for r, zz in zip(rows, z, strict=True):
        by.setdefault(r[1], []).append((zz, r[2]))
    ms = sorted(by)
    xs = [float(np.mean([a for a, _ in by[m]])) for m in ms]
    ys = [float(np.mean([b for _, b in by[m]])) for m in ms]
    return [date(m // 12, m % 12 + 1, 1) for m in ms], xs, ys


def s_null(
    inp: Inputs, rows: Sequence[Row], k: int, draws: int = N_S
) -> np.ndarray:  # pragma: no cover
    """DK t of the primary fit with each country's dose replaced by a shared-phase surrogate
    (paneldksize1.shared_phase, demeaned=False) built on the gate months."""
    from gatepower import dk_fit
    from paneldksize1 import shared_phase

    m0, m1 = min(r[1] for r in rows), max(r[1] for r in rows)
    locs = sorted({r[0] for r in rows})
    g = m1 - m0 + 1
    grid = np.zeros((g, len(locs)))
    mask = np.zeros((g, len(locs)), bool)
    for j, c in enumerate(locs):
        for m in range(m0, m1 + 1):
            v = inp.dose[c].get(m)
            if v is not None:
                grid[m - m0, j], mask[m - m0, j] = v, True
    rng = np.random.default_rng(SEED)
    sur = shared_phase(rng, grid, mask, draws, demeaned=False)
    x, y, p = design(rows, CTRL)
    cs = [r[0] for r in rows]
    ri = np.array([r[1] - m0 for r in rows])
    ci = np.array([locs.index(c) for c in cs])
    out = np.empty(draws)
    for s in range(draws):
        xx = x.copy()
        xx[:, 0] = zscore_within(sur[ri, ci, s], cs)
        out[s] = dk_fit(xx, y, p, lags_for(k), 0)[1]
    return out


def f2(v: float) -> str:
    return "nan" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:+.2f}"


def dry(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6
    from gatepower import n_eff

    out = ["## Dry run (no fit of y on the dose)", ""]
    rows = gate_rows(inp)
    out.append(f"Primary rows (k = 12): {len(rows)}; months {m_label(min(r[1] for r in rows))} .. "
               f"{m_label(max(r[1] for r in rows))}")  # fmt: skip
    out += [
        "",
        "| Country | rows | first | last | dose acf1 (gate rows) | dose SD |",
        "|---|---:|---|---|---:|---:|",
    ]
    for c in PRIMARY:
        rc = [r for r in rows if r[0] == c]
        if not rc:
            out.append(f"| {c} | 0 | - | - | - | - |")
            continue
        d = {r[1]: r[3] for r in rc}
        out.append(f"| {c} | {len(rc)} | {m_label(rc[0][1])} | {m_label(rc[-1][1])} | "
                   f"{acf1(d):.3f} | {np.std(list(d.values()), ddof=1):.2f} |")  # fmt: skip
    out += ["", "Paper's Table 1 against the rebuilt inputs on the paper's months (start as Table 1, "
            "end 2005-12): market mean / SD (% a month), confidence mean / SD / acf1", "",
            "| Country | Mkt here | Mkt paper | conf here | conf paper |", "|---|---|---|---|---|"]  # fmt: skip
    for c in CODES:
        a = PAPER_START.get(c, mi(1985, 1))
        r = [v for m, v in inp.ret_l[c].items() if a <= m <= PAPER[1]]
        d = {m: v for m, v in inp.raw_dose[c].items() if a <= m <= PAPER[1]}
        pt = PAPER_T1[c]
        out.append(f"| {c} | {np.mean(r):.2f} / {np.std(r, ddof=1):.2f} | {pt[0]:.2f} / {pt[1]:.2f} | "
                   f"{np.mean(list(d.values())):.2f} / {np.std(list(d.values()), ddof=1):.2f} / {acf1(d):.2f} | "
                   f"{pt[2]:.2f} / {pt[3]:.2f} / {pt[4]:.2f} |")  # fmt: skip
    # effective N
    ycol = [{r[1]: r[2] for r in rows if r[0] == c} for c in PRIMARY]
    dcol = [{r[1]: r[3] for r in rows if r[0] == c} for c in PRIMARY]
    ycol = [d for d in ycol if d]
    dcol = [d for d in dcol if d]
    dates, xs, ys = mean_series(rows)
    pr_y, pr_d = participation(ycol), participation(dcol)
    nyears = len(dates) / 12
    out += ["", f"Participation ratio (effective countries): outcome y_12 {pr_y:.2f}, dose {pr_d:.2f} "
            f"(of {len(ycol)}); non-overlapping 12-month windows {nyears:.1f}; **effective N about "
            f"{nyears:.0f} x {pr_y:.1f} = {nyears * pr_y:.0f} country-years**; n_eff of the mean dose "
            f"(months) {n_eff(np.array(xs)):.1f}; pooled dose acf1 (mean series) {acf1(dict(enumerate(xs))):.3f}"]  # fmt: skip
    x, _, _ = design(rows, CTRL)
    cc = [float(np.corrcoef(x[:, 0], x[:, 1 + j])[0, 1]) for j in range(len(CTRL))]
    out.append(
        "corr(z dose, z control) on gate rows: "
        + ", ".join(f"{n} {v:+.2f}" for n, v in zip(CTRL, cc, strict=True))
    )
    sc = g6.regime_step_check(xs, ys, dates, SIGN, "monthly", 12)
    out += [
        "",
        "Rule (b) on the cross-country means (sq_both unknown in the dry run): "
        + g6.step_check_text(sc),
    ]
    return "\n".join(out)


def cell_line(name: str, b: float, t: float, n: int) -> str:
    return f"| {name} | {f2(b)} | {f2(2 * b)} | {f2(t)} | {n} |"


def run(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6

    out = ["## The run", ""]
    rows = gate_rows(inp)
    b, t, n = fit(rows, CTRL, 12)
    cal = [fit(gate_rows(inp, shift=s), CTRL, 12)[1] for s in SHIFTS]
    rk = neg_rank(t, cal)
    sn = s_null(inp, rows, 12)
    q05, q95a = float(np.quantile(sn, 0.05)), float(np.quantile(np.abs(sn), 0.95))
    pct = float(np.mean(sn <= t)) * 100
    dates, xs, ys = mean_series(rows)
    c1, c2, c3 = b < 0, t <= -2, rk <= 2
    c4 = t < q05 and abs(t) > q95a
    sq = c1 and c2 and c3 and c4
    sc = g6.regime_step_check(xs, ys, dates, SIGN, "monthly", 12, sq_both=sq)
    c5 = sc.verdict != g6.B_KILLS
    verdict = "PASS (kill-only)" if (sq and c5) else "FAIL"
    calnp = np.array(cal)
    out += [
        f"Primary (k = 12, 11 countries, five controls, dummies, DK 12 lags): **b {b:+.3f} % a month per SD "
        f"(paper's 2-SD units {2 * b:+.3f}; paper -0.26), t {t:+.2f}, {n} rows**.",
        f"Earlier-dose calendars s = 25..103: rank of t {rk} of 41 (most negative = 1); median {np.median(calnp):+.2f}, "
        f"5% {np.quantile(calnp, 0.05):+.2f}, 95% {np.quantile(calnp, 0.95):+.2f}.",
        f"Shared-phase joint S null (1,000, seed {SEED}): percentile of t {pct:.1f}%; 5% quantile {q05:+.2f}; "
        f"95% |t| {q95a:.2f}; P(|t| >= 2) {np.mean(np.abs(sn) >= 2):.3f}; median {np.median(sn):+.2f}.",
        g6.step_check_text(sc),
        "",
        f"Conditions: 1 b < 0 {c1}; 2 t <= -2 {c2}; 3 rank <= 2 {c3}; 4 S null {c4}; 5 rule (b) not killing {c5}.",
        f"**Verdict SE1: {verdict}.**",
        "",
        "### Shown cells (not gating)",
        "",
        "| Cell | b per SD | b per 2 SD | DK t | rows |",
        "|---|---:|---:|---:|---:|",
    ]
    for k in (1, 6, 24):
        out.append(cell_line(f"1: k = {k}", *fit(gate_rows(inp, k=k), CTRL, lags_for(k))))
    out.append(
        cell_line(
            "2: no controls, 12 countries",
            *fit(gate_rows(inp, ctrls=None, countries=CODES), (), 12),
        )
    )
    out.append(
        cell_line(
            "3: dividend yield only, 12 countries",
            *fit(gate_rows(inp, ctrls=inp.dp_only, countries=CODES), ("dp",), 12),
        )
    )
    out.append(
        cell_line(
            "4: published CONS (post-2019 definition)",
            *fit(gate_rows(inp, doses=inp.pub), CTRL, 12),
        )
    )
    out.append(
        cell_line("5: filled months kept", *fit(gate_rows(inp, doses=inp.raw_dose), CTRL, 12))
    )
    for k in (1, 6, 12, 24):
        out.append(cell_line(f"6a: paper years, no controls, 12 countries, k = {k}",
                             *fit(gate_rows(inp, k=k, ctrls=None, countries=CODES, lo=PAPER[0], hi=PAPER[1]), (), lags_for(k))))  # fmt: skip
    for k in (1, 6, 12, 24):
        out.append(cell_line(f"6b: paper years, all controls, k = {k}",
                             *fit(gate_rows(inp, k=k, countries=CODES, lo=PAPER[0], hi=PAPER[1]), CTRL, lags_for(k))))  # fmt: skip
    for lab, (a, z) in (("9: without 2008-01..2009-12", (mi(2008, 1), mi(2009, 12))),
                        ("9: without 2020-01..2021-12", (mi(2020, 1), mi(2021, 12)))):  # fmt: skip
        out.append(cell_line(lab, *fit([r for r in rows if not a <= r[1] <= z], CTRL, 12)))
    out.append(cell_line("10: dollar returns", *fit(gate_rows(inp, rets=inp.ret_d), CTRL, 12)))
    out.append(
        cell_line("11: rows from 2009-01", *fit([r for r in rows if r[1] >= mi(2009, 1)], CTRL, 12))
    )
    out += ["", "Cell 8, each country alone (k = 12, controls, constant, NW 12 lags):", "",
            "| Country | b per SD | t | rows | STEP | FLAG |", "|---|---:|---:|---:|---|---|"]  # fmt: skip
    neg = 0
    for c in PRIMARY:
        rc = [r for r in rows if r[0] == c]
        bb, tt, nn = fit(rc, CTRL, 12)
        neg += bb < 0
        ds = [date(r[1] // 12, r[1] % 12 + 1, 1) for r in rc]
        s1 = g6.regime_step_check([r[3] for r in rc], [r[2] for r in rc], ds, SIGN, "monthly", 12)
        out.append(
            f"| {c} | {f2(bb)} | {f2(tt)} | {nn} | {'yes' if s1.step else 'no'} | {'yes' if s1.flag else 'no'} |"
        )
    out.append(f"\nCountries with b < 0: {neg} of {len(PRIMARY)}.")
    return "\n".join(out)


def main() -> None:  # pragma: no cover
    inp = Inputs()
    text = dry(inp)
    print(text)
    if DRY:
        return
    res = run(inp)
    print(res)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "sentiment-eu-1.md").write_text(
        "# sentiment-eu-1: results (SE1, Schmeling 2009 out of sample)\n\n"
        "Card: `research/cards/sentiment-eu-1.md`. Code: `research/lib/sentimenteu1.py`. "
        "Statistics only; no data rows.\n\n" + text + "\n\n" + res + "\n"
    )


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:] == ["cover"]:
        print(coverage())
    else:
        main()
