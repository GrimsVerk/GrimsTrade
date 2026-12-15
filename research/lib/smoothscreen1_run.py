"""smooth-screen-1 runner: read every cached historical series, screen it, write the tables.

`uv run --with xlrd python research/lib/smoothscreen1_run.py` (cache root from
`GRIMSTRADE_DATA` or `research/macro.local.json`). Reads only; writes
`research/results/smooth-screen-1.md` and `.json` (statistics only, no levels or returns).
The statistics and classes are in `smoothscreen1.py` (card `cards/smooth-screen-1.md`).
"""

from __future__ import annotations

import io
import json
import math
import sys
import traceback
import zipfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import smoothscreen1 as ss  # noqa: E402
from snaps import (  # noqa: E402
    DAMODARAN_PIN,
    DATA_LONG3_YAHOO_PIN,
    DATA_LONG4_FRENCH_PIN,
    DATA_LONG4_P8V_PIN,
    FRENCH_GSY_PIN,
    FRENCH_PIN,
    INSURE2_RAW_PIN,
    PUBA_SHARES,
    SHILLER_PIN,
    YAHOO_1D_PIN,
    p1_file,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8_key,
    p8_label_country,
    p8_series,
    p10_label,
    p15_file,
)

RESULTS = HERE.parent / "results"
LAST_YM = 2025 * 12 + 9  # 2025-10: nothing later is screened (held-out year from 2025-11-11)
LAST_DAY = date(2025, 10, 31)


def cache_root() -> Path:
    import os

    env = os.environ.get("GRIMSTRADE_DATA")
    if env:
        return Path(env).expanduser()
    cfg = HERE.parent / "macro.local.json"
    if cfg.exists():
        return Path(json.loads(cfg.read_text())["cache_root"]).expanduser()
    return Path("~/data/grimstrade").expanduser()


def ym(y: int, m: int) -> int:
    return y * 12 + m - 1


def ym_str(k: int) -> str:
    return f"{k // 12}-{k % 12 + 1:02d}"


# ------------------------------------------------------------------ items


@dataclass
class Item:
    """One series. ``data`` maps a period index (ym for monthly, year for annual, position for
    daily) to a level (kind price/yield) or to a simple return (kind return)."""

    group: str
    name: str
    freq: str  # M, A, D
    kind: str  # price, yield, return
    data: dict[int, float]
    periods: list[tuple[str, int, int]] = field(default_factory=list)
    refs: list[tuple[str, bool]] = field(default_factory=list)  # (item key, point-sampled?)
    note: str = ""
    days: list[date] | None = None  # daily items: the date of each position

    @property
    def key(self) -> str:
        return f"{self.group}|{self.name}|{self.freq}"


def xdict(it: Item) -> dict[int, float]:
    """Changes at each index (from index - 1), card definitions."""
    d = it.data
    out: dict[int, float] = {}
    for t, v in d.items():
        if it.kind == "return":
            if v > -1:
                out[t] = math.log1p(v)
            continue
        if t - 1 not in d:
            continue
        p = d[t - 1]
        if it.kind == "price":
            if v > 0 and p > 0:
                out[t] = math.log(v / p)
        else:
            out[t] = v - p
    return out


def month_end(days: list[date], px: Iterable[float]) -> dict[int, float]:
    out: dict[int, float] = {}
    for d, p in zip(days, px, strict=True):
        if d <= LAST_DAY and p is not None and np.isfinite(p) and p > 0:
            out[ym(d.year, d.month)] = float(p)  # last observation of the month wins
    return out


def daily_item(group: str, name: str, days: list[date], px: Iterable[float], **kw: Any) -> Item:
    pairs = [
        (d, float(p))
        for d, p in zip(days, px, strict=True)
        if d <= LAST_DAY and p is not None and np.isfinite(p) and p > 0
    ]
    return Item(
        group,
        name,
        "D",
        "price",
        {i: p for i, (_, p) in enumerate(pairs)},
        days=[d for d, _ in pairs],
        **kw,
    )


def cut(d: dict[int, float], lo: int | None = None, hi: int | None = None) -> dict[int, float]:
    return {k: v for k, v in d.items() if (lo is None or k >= lo) and (hi is None or k <= hi)}


# ------------------------------------------------------------------ loaders (one per group)


def load_shiller(root: Path) -> list[Item]:
    import xlrd  # type: ignore[import-untyped]

    sh = xlrd.open_workbook(str(root / SHILLER_PIN / "ie_data.xls")).sheet_by_name("Data")
    p: dict[int, float] = {}
    tr: dict[int, float] = {}
    gs: dict[int, float] = {}
    bond: dict[int, float] = {}
    rows = [sh.row_values(i) for i in range(sh.nrows)]
    divs: dict[int, float] = {}
    for v in rows:
        if not isinstance(v[0], float) or not isinstance(v[1], float):
            continue
        y = int(v[0])
        mo = round((v[0] - y) * 100)
        if not 1 <= mo <= 12:
            continue
        k = ym(y, mo)
        if k > LAST_YM or v[1] <= 0:
            continue
        p[k] = float(v[1])
        if isinstance(v[2], float):
            divs[k] = float(v[2])
        if isinstance(v[6], float):
            gs[k] = float(v[6])
        if len(v) > 17 and isinstance(v[17], float):
            bond[k] = float(v[17]) - 1.0  # gross monthly bond return -> simple return
    for k in p:
        if k - 1 in p and k in divs:
            tr[k] = (p[k] + divs[k] / 12) / p[k - 1] - 1
    cut_c = ym(1925, 12)
    cut_g = ym(1953, 3)
    return [
        Item(
            "Shiller",
            "S&P composite price P",
            "M",
            "price",
            p,
            [
                ("1871-1925 Cowles", ym(1871, 2), cut_c),
                ("1926- S&P monthly avg", cut_c + 1, LAST_YM),
            ],
            [("Schwert|Dow Jones month-end|M", True), ("French US|Market (Mkt-RF+RF)|M", True)],
        ),
        Item(
            "Shiller",
            "total return (P+D/12)",
            "M",
            "return",
            tr,
            [("1871-1925", ym(1871, 2), cut_c), ("1926-", cut_c + 1, LAST_YM)],
        ),
        Item(
            "Shiller",
            "10-year long rate",
            "M",
            "yield",
            gs,
            [("1871-1953-03", ym(1871, 2), cut_g), ("1953-04-", cut_g + 1, LAST_YM)],
        ),
        Item(
            "Shiller",
            "monthly bond return",
            "M",
            "return",
            bond,
            [("1871-1953-03", ym(1871, 2), cut_g), ("1953-04-", cut_g + 1, LAST_YM)],
            note="'Monthly Total Bond Returns' (gross; label t = return t to t+1, data-long-2)",
        ),
    ]


def load_schwert(root: Path) -> list[Item]:
    import csv

    lev: dict[int, float] = {}
    with (root / "stale-checks-1/schwert-appendix-1884-1926.csv").open(newline="") as fh:
        for r in csv.DictReader(fh):
            keys = list(r)
            y, m, v = int(r[keys[0]]), int(r[keys[1]]), r[keys[2]]
            if v.strip():
                lev[ym(y, m)] = float(v)
    return [
        Item(
            "Schwert",
            "Dow Jones month-end",
            "M",
            "price",
            lev,
            [("1885-1925", ym(1885, 3), ym(1925, 12))],
            note="stale-checks-1 transcription of Schwert (1990) appendix; point reference",
        )
    ]


P15_SERIES = {  # publisher D (private dataset P15), chapter XI
    "US railroad stock price index, smoothed (P15 b)": (
        "US railroads (Macaulay)",
        [("1857-1870", 1857, 1870), ("1871-1929", 1871, 1929)],
    ),
    "US common stock index (P15 e)": (
        "US NYSE common stocks (Frickey)",
        [("1902-1923", 1902, 1923)],
    ),
    "GB industrial share index (P15 f)": (
        "GB industrial shares (end month)",
        [("1867-1914", 1867, 1914)],
    ),
    "GB industrial share index, second segment (P15 g)": (
        "GB industrials 1919-24 (end month, mid-month 1923-)",
        [("1919-1924", 1919, 1924)],
    ),
    "GB industrial share index, third segment (P15 h)": (
        "GB industrials 1925-34 (mid-month)",
        [("1925-1934", 1925, 1934)],
    ),
    "DE stock price index (P15 i)": (
        "DE stock prices 1870-1913",
        [("1870-1889", 1870, 1889), ("1890-1913", 1890, 1913)],
    ),
    "DE stock price index, later basket (P15 j)": (
        "DE stock prices 1924-35",
        [("1924-1935", 1924, 1935)],
    ),
    "FR stock price index (P15 k)": (
        "FR stock prices",
        [("1898-1914", 1898, 1914), ("1919-1939", 1919, 1939)],
    ),
    "US all-common-stock index (P15 l)": (
        "US Cowles / S&P all common",
        [("1871-1925", 1871, 1925), ("1926-1956", 1926, 1956)],
    ),
}


def load_p15(root: Path) -> list[Item]:
    import e4indep1_data as ed

    out = []
    for sid, (name, pers) in P15_SERIES.items():
        f = root / ed.rect_dir() / f"{p15_file(sid)}.dat"
        if not f.exists():
            continue
        d = ed.parse_p15(f.read_text())
        refs: list[tuple[str, bool]] = []
        if sid in (
            "US railroad stock price index, smoothed (P15 b)",
            "US all-common-stock index (P15 l)",
            "US common stock index (P15 e)",
        ):
            refs = [
                ("Schwert|Dow Jones month-end|M", True),
                ("Shiller|S&P composite price P|M", False),
            ]
        if sid == "GB industrial share index (P15 f)":
            refs = [("BoE|share index (spliced)|M", False)]
        out.append(
            Item(
                "publisher D ch. XI",
                f"{sid} {name}",
                "M",
                "price",
                d,
                [(lab, ym(a, 1), ym(b, 12)) for lab, a, b in pers],
                refs,
            )
        )
    return out


def load_boe(root: Path) -> list[Item]:
    import insure1709 as i17
    import insurebonds1 as ib

    ids = [
        i17.SHARES,
        i17.CONSOL,
        "monthly-corporate-bond-yields-1854-2015",
        "usd-gbp-exchange-rate",
        "medium-term-10-year-bond-yield",
    ]
    c = i17.read_csv(root / i17.CSV_REL, ids, last=LAST_YM)
    d = i17.load(root)
    ps = i17.periods(d.splice, d.neal_end)
    sh_p = [(p.label, max(p.lo, ym(1709, 5)), p.hi) for p in ps if p.series == "shares"]
    sh_p += [
        ("1867-1907", ym(1867, 1), ym(1907, 12)),
        ("1908-1963", ym(1908, 1), ym(1963, 12)),
        ("1964-2016", ym(1964, 1), ym(2016, 12)),
    ]
    cons_p = [(p.label, p.lo, p.hi) for p in ps if p.series == "consols"]
    bd = ib.load(root)
    cp, _ = ib.consol_periods(bd.runs)
    cons_p += [(p.label, max(p.lo, ym(1867, 1)), p.hi) for p in cp]
    cons_p += [("1927-2016", ym(1927, 1), ym(2016, 12))]
    usd = {k: v for k, v in c["usd-gbp-exchange-rate"].items() if k != ym(1857, 10)}
    return [
        Item("BoE", "share index (spliced)", "M", "price", c[i17.SHARES], sh_p),
        Item("BoE", "consol yield", "M", "yield", c[i17.CONSOL], cons_p),
        Item(
            "BoE",
            "corporate bond yield",
            "M",
            "yield",
            c["monthly-corporate-bond-yields-1854-2015"],
            [("1854-1913", ym(1854, 2), ym(1913, 12)), ("1914-2016", ym(1914, 1), ym(2016, 12))],
        ),
        Item(
            "BoE",
            "USD per GBP",
            "M",
            "price",
            usd,
            [
                ("1791-1913", ym(1791, 2), ym(1913, 12)),
                ("1914-1971", ym(1914, 1), ym(1971, 12)),
                ("1972-2016", ym(1972, 1), ym(2016, 12)),
            ],
            note="1857-10 left out (data error, #224)",
        ),
        Item(
            "BoE",
            "10-year gilt yield",
            "M",
            "yield",
            c["medium-term-10-year-bond-yield"],
            [("1935-2016", ym(1935, 2), ym(2016, 12))],
        ),
    ]


def load_norges(root: Path) -> list[Item]:
    import datawide2 as dw
    import insurebonds1 as ib

    out = []
    rows = dw.read_xlsx_rows(root / "jst-autocorr-2/nb/stockprices.xlsx", 1)
    st = dict(dw.parse_labelled_columns(rows, 1))
    out.append(
        Item(
            "Norges Bank",
            "stock index, total",
            "M",
            "price",
            st,
            [("1914-1920", ym(1914, 2), ym(1920, 12)), ("1921-2001", ym(1921, 1), ym(2001, 12))],
        )
    )
    bd = ib.load(root)
    out.append(
        Item(
            "Norges Bank",
            "govt bond yield (A4)",
            "M",
            "yield",
            bd.nor_y,
            [(p.label, max(p.lo, ib.NOR_LO + 1), p.hi) for p in ib.NOR_PERIODS],
        )
    )
    p = root / "data-wide-2/probe"
    f1 = dw.read_xlsx_rows(p / "nb-fx.xlsx", "p1_c7_Table_A1")
    lon = {m: 1 / v for m, v in dw.parse_labelled_columns(f1, dw.find_col(f1, "LONDON")) if v}
    f2 = dw.read_xlsx_rows(p / "nb-fx.xlsx", "p1_c7_Table_A2")
    usd = {m: 1 / v for m, v in dw.parse_labelled_columns(f2, dw.find_col(f2, "USD")) if v}
    out.append(
        Item(
            "Norges Bank",
            "NOK in GBP (Oslo)",
            "M",
            "price",
            lon,
            [("1819-1914", ym(1819, 5), ym(1914, 12)), ("1915-", ym(1915, 1), LAST_YM)],
        )
    )
    out.append(
        Item(
            "Norges Bank",
            "NOK in USD",
            "M",
            "price",
            usd,
            [("1914-1970", ym(1914, 10), ym(1970, 12)), ("1971-", ym(1971, 1), LAST_YM)],
        )
    )
    return out


def load_snb(root: Path) -> list[Item]:
    import datawide2 as dw
    import xlrd

    bk = xlrd.open_workbook(str(root / "data-wide-2/probe/snb-histz_km.xls"))

    def snb(sheet: str, col: int = 1) -> dict[int, float]:
        s = bk.sheet_by_name(sheet)
        return dict(dw.parse_labelled_columns([s.row_values(i) for i in range(s.nrows)], col))

    return [
        Item("SNB", "equity index 1924-1968", "M", "price", snb("T 8.1 p.m."), [("all", 0, 10**6)]),
        Item(
            "SNB",
            "SBC equity index 1959-1997",
            "M",
            "price",
            snb("T 8.3 p.m."),
            [("all", 0, 10**6)],
        ),
        Item(
            "SNB",
            "bond price index 1943-1981",
            "M",
            "price",
            snb("T 10.2 p.m."),
            [("all", 0, 10**6)],
        ),
    ]


def load_aqr(root: Path) -> list[Item]:
    import datawide2 as dw

    rows = dw.read_xlsx_rows(root / "data-wide-2/probe/aqr-comlr-monthly.xlsx", 0)
    out = []
    head = None
    for r in rows[:40]:
        if r and any(isinstance(c, str) and "Excess" in c for c in r):
            head = r
            break
    cols = {1: "EW excess return"}
    if head is not None:
        cols = {j: str(c) for j, c in enumerate(head) if j > 0 and isinstance(c, str) and c.strip()}
    for j, lab in cols.items():
        try:
            m = dw.parse_aqr_comlr(rows, col=j)
        except Exception:  # noqa: BLE001 - a column that is not a return series
            continue
        if len(m.months) < 100:
            continue
        lev = dict(zip(m.months, m.level, strict=True))
        out.append(
            Item(
                "AQR",
                f"commodities: {lab.strip()[:60]}",
                "M",
                "price",
                lev,
                [("1877-1912", ym(1877, 3), ym(1912, 12)), ("1913-", ym(1913, 1), LAST_YM)],
                [("PPI|BLS WPU00000000 all commodities|M", True)] if "xcess" in lab else [],
            )
        )
    return out


def load_gold(root: Path) -> list[Item]:
    import long_gold as lg

    s = lg.load(lg.latest(root))
    lev = {ym(d.year, d.month): p for d, p in s}
    return [
        Item(
            "datahub",
            "gold USD monthly",
            "M",
            "price",
            lev,
            [("1833-1970", ym(1833, 2), ym(1970, 12)), ("1971-", ym(1971, 1), LAST_YM)],
            [("Yahoo|GLD|M", True)],
        )
    ]


# The daily raw series `load_long_x` screens, with their declared kind (yield: first
# differences; price: log changes). Declared, not inferred from an id (p8-treasury-prefix-1: the
# old test on P8's Treasury prefix stopped matching once labels-3 renamed the 10-year key).
DAILY_RAW = {
    "H.15 RIFLGFCY10_N.B": "yield",
    "H.10 RXI_N.B.JA": "price",
    "H.10 RXI$US_N.B.UK": "price",
}
# Their group label: the rows come from the Board's H.15 and H.10 files (p8-resource-1), equal to
# the P8 vintage copies they were first read from (p8-treasury-prefix-2 relabels "P8 vintage").
DAILY_RAW_GROUP = "Board H.15/H.10"


def load_long_x(root: Path) -> list[Item]:
    import long_x as lx
    import long_x_build as lb

    out = []
    for e in lb.panel():
        rd = {ym(d.year, d.month): r for d, r in e.returns if ym(d.year, d.month) <= LAST_YM}
        refs: list[tuple[str, bool]] = []
        if e.name == "UST10-avg":
            refs = [("data-long-3|UST10|M", True)]
        out.append(
            Item(
                "data-long-3",
                e.name,
                "M",
                "return",
                rd,
                [("all", 0, 10**6)],
                refs,
                note=e.source + ("; averaged" if e.averaged else ""),
            )
        )
    # raw inputs: PPI all commodities as a level (reference for AQR), daily WTI
    ppi = lx.consecutive(lb.p8v("BLS WPU00000000"))
    out.append(
        Item(
            "PPI",
            "BLS WPU00000000 all commodities",
            "M",
            "price",
            {ym(d.year, d.month): v for d, v in ppi},
            [("1913-", ym(1913, 2), LAST_YM)],
            note="BLS mid-month point price",
        )
    )
    w = lb.p8v("EIA RWTC")
    days, vals = [d for d, _ in w], [v for _, v in w]
    out.append(daily_item("P8 vintage", "EIA RWTC WTI daily", days, vals))
    for sid, kind in DAILY_RAW.items():
        s = lb.p8v(sid)
        out.append(
            Item(
                DAILY_RAW_GROUP,
                f"{sid} daily (level)",
                "D",
                kind,
                {i: v for i, (_, v) in enumerate([x for x in s if x[0] <= LAST_DAY])},
                days=[d for d, _ in s if d <= LAST_DAY],
            )
        )
    return out


def load_puba_shares(root: Path) -> list[Item]:
    import long_x as lx

    out = []
    folder = p8_guard(root / DATA_LONG4_P8V_PIN, reader="smoothscreen1_run")
    for f in sorted(folder.glob(p8_series(PUBA_SHARES, "*") + ".csv")):
        cc = p8_label_country(PUBA_SHARES, p8_key(f.stem))
        if cc is None:
            raise ValueError(f"not a share index copy: {f.name}")
        s = lx.parse_p8v(f.read_text())
        lev = {ym(d.year, d.month): v for d, v in s}
        out.append(
            Item(
                "publisher A",
                f"share prices {cc} (monthly avg)",
                "M",
                "price",
                lev,
                [("all", 0, LAST_YM)],
                [(f"French intl|{cc} market (local)|M", True)],
            )
        )
    return out


def load_french_intl(root: Path) -> list[Item]:
    import long_macro as lm

    data = lm.read_french_zip(root / DATA_LONG4_FRENCH_PIN / "F-F_International_Countries.zip")
    out = []
    for cc, d in sorted(data.items()):
        m: Any = d["monthly"]
        s = m[("Local", "Not Reqd")]["Mkt"]
        rd = {ym(x.year, x.month): r / 100.0 for x, r in s if ym(x.year, x.month) <= LAST_YM}
        out.append(
            Item("French intl", f"{cc} market (local)", "M", "return", rd, [("all", 0, LAST_YM)])
        )
    return out


def _french_rows(z: Path, member_hint: str = "") -> tuple[list[str], dict[int, list[float]]]:
    """First data block of a French CSV zip: (column names, {yyyymm or yyyymmdd: values})."""
    with zipfile.ZipFile(z) as zz:
        name = [n for n in zz.namelist() if member_hint in n][0]
        text = zz.read(name).decode("latin-1")
    head: list[str] = []
    out: dict[int, list[float]] = {}
    started = False
    prev = ""
    for line in io.StringIO(text):
        p = [c.strip() for c in line.split(",")]
        if p and p[0].isdigit() and len(p[0]) in (6, 8):
            if not started:
                head = [c for c in prev.split(",")][1:]
                head = [c.strip() for c in head]
                started = True
            vals = []
            for c in p[1:]:
                try:
                    v = float(c)
                except ValueError:
                    v = float("nan")
                vals.append(np.nan if v <= -99.99 else v)
            out[int(p[0])] = vals
        elif started:
            break
        if line.strip():
            prev = line
    return head, out


def load_french_us(root: Path) -> list[Item]:
    out = []
    head, rows = _french_rows(root / FRENCH_PIN / "F-F_Research_Data_Factors_CSV.zip")
    im, irf = head.index("Mkt-RF"), head.index("RF")
    mk = {}
    for k, v in rows.items():
        y, m = divmod(k, 100)
        if ym(y, m) <= LAST_YM:
            mk[ym(y, m)] = (v[im] + v[irf]) / 100.0
    out.append(Item("French US", "Market (Mkt-RF+RF)", "M", "return", mk, [("1926-", 0, LAST_YM)]))
    for tag, f in (
        ("10", "10m/10_Industry_Portfolios_CSV.zip"),
        ("30", "30m/30_Industry_Portfolios_CSV.zip"),
        ("49", "49m/49_Industry_Portfolios_CSV.zip"),
    ):
        head, rows = _french_rows(root / FRENCH_GSY_PIN / f)
        for j, n in enumerate(head):
            rd = {}
            for k, v in rows.items():
                y, m = divmod(k, 100)
                if ym(y, m) <= LAST_YM and np.isfinite(v[j]):
                    rd[ym(y, m)] = v[j] / 100.0
            out.append(
                Item(
                    f"French US {tag} ind.",
                    n,
                    "M",
                    "return",
                    rd,
                    [("1926-1962", 0, ym(1962, 12)), ("1963-", ym(1963, 1), LAST_YM)],
                )
            )
    # daily: market and the 10 industries (insure-1, pooled-1)
    head, rows = _french_rows(root / FRENCH_PIN / "F-F_Research_Data_Factors_daily_CSV.zip")
    im, irf = head.index("Mkt-RF"), head.index("RF")
    days = sorted(k for k in rows if date(k // 10000, k // 100 % 100, k % 100) <= LAST_DAY)
    lev, cur = [], 1.0
    for k in days:
        cur *= 1 + (rows[k][im] + rows[k][irf]) / 100.0
        lev.append(cur)
    dd = [date(k // 10000, k // 100 % 100, k % 100) for k in days]
    out.append(daily_item("French US", "Market daily", dd, lev))
    head, rows = _french_rows(root / FRENCH_PIN / "10_Industry_Portfolios_daily_CSV.zip")
    days = sorted(k for k in rows if date(k // 10000, k // 100 % 100, k % 100) <= LAST_DAY)
    dd = [date(k // 10000, k // 100 % 100, k % 100) for k in days]
    for j, n in enumerate(head):
        cur, lev = 1.0, []
        for k in days:
            cur *= 1 + rows[k][j] / 100.0
            lev.append(cur)
        out.append(daily_item("French US 10 ind. daily", n, dd, lev))
    return out


def _yahoo_close(path: Path) -> tuple[list[date], list[float]]:
    from datetime import UTC, datetime

    res = json.loads(path.read_text())["chart"]["result"][0]
    q = res["indicators"]["quote"][0]["close"]
    days, px = [], []
    for t, c in zip(res["timestamp"], q, strict=True):
        d = datetime.fromtimestamp(t, UTC).date()
        if c is not None and d <= LAST_DAY:
            days.append(d)
            px.append(float(c))
    return days, px


def load_yahoo(root: Path) -> list[Item]:
    out = []
    seen = set()
    folders = [
        ("Yahoo", root / YAHOO_1D_PIN),
        ("Yahoo intl", root / INSURE2_RAW_PIN / "yahoo"),
        ("Yahoo", root / DATA_LONG3_YAHOO_PIN),
    ]
    for grp, folder in folders:
        if not folder.exists():
            continue
        for f in sorted(folder.glob("*.json")):
            name = p10_label(f.stem.lstrip("^"))  # P10's indices by their public label
            if name in seen:
                continue
            try:
                days, px = _yahoo_close(f)
            except (KeyError, IndexError, TypeError, ValueError):
                continue
            if len(days) < 300:
                continue
            seen.add(name)
            refs = [("French US|Market (Mkt-RF+RF)|M", True)] if name == "GSPC" else []
            out.append(daily_item(grp, name, days, px))
            out.append(
                Item(grp, name, "M", "price", month_end(days, px), [("all", 0, LAST_YM)], refs)
            )
    return out


def load_damodaran(root: Path) -> list[Item]:
    import xlrd

    sh = xlrd.open_workbook(str(root / DAMODARAN_PIN / "histretSP.xls")).sheet_by_name(
        "Returns by year"
    )
    head = sh.row_values(19)
    cols = {j: str(head[j]).strip() for j in range(1, 8)}
    data: dict[int, dict[int, float]] = {j: {} for j in cols}
    for i in range(20, sh.nrows):
        v = sh.row_values(i)
        if not isinstance(v[0], float) or not 1900 < v[0] < 2025:
            continue
        for j in cols:
            if isinstance(v[j], float):
                data[j][int(v[0])] = v[j]
    return [
        Item("Damodaran", cols[j][:40], "A", "return", data[j], [("1928-2024", 1928, 2024)])
        for j in cols
    ]


JST_VARS = ["eq_tr", "eq_capgain", "bond_tr", "housing_tr"]


def load_jst(root: Path) -> list[Item]:
    import long_macro as lm
    import long_x as lx

    rows = lx.xlsx_rows(root / "data-long-4/jst/JSTdatasetR6.xlsx", "Sheet1")
    data = lm.parse_jst(rows, JST_VARS)
    out = []
    for var in JST_VARS:
        for iso, s in sorted(data[var].items()):
            rd = {d.year: v for d, v in s}
            refs: list[tuple[str, bool]] = []
            if var == "eq_capgain" and iso == "USA":
                refs = [("Shiller|P Dec-Dec|A", False)]
            if var == "eq_capgain" and iso == "GBR":
                refs = [("BoE|share index Dec-Dec|A", False)]
            if var == "eq_capgain" and iso == "NOR":
                refs = [("Norges Bank|stock index Dec-Dec|A", True)]
            out.append(
                Item(
                    f"JST {var}",
                    iso,
                    "A",
                    "return",
                    rd,
                    [("1871-1965", 1871, 1965), ("1966-2020", 1966, 2020)],
                    refs,
                )
            )
    return out


def december(it: Item, group: str, name: str) -> Item:
    """Annual Dec-Dec level from a monthly level item (reference for JST)."""
    lev = {k // 12: v for k, v in it.data.items() if k % 12 == 11}
    return Item(group, name, "A", "price", lev, [("all", 0, 3000)])


def load_p1(root: Path) -> list[Item]:
    import datawide2 as dw
    import xlrd

    sh = xlrd.open_workbook(str(root / p1_file("spse_index"))).sheet_by_index(0)
    a = dw.parse_spse_nyse([sh.row_values(i) for i in range(sh.nrows)])
    ny = dw.parse_p1_nyse((root / p1_file("nyse_index")).read_text())
    note = "P1: screen statistic only (owner ruling on the terms pending)"
    return [
        Item(
            "P1",
            "NYSE 1815-1925 (P1)",
            "M",
            "price",
            dict(zip(ny.months, ny.level, strict=True)),
            [("1815-1870", ym(1815, 3), ym(1870, 12)), ("1871-1925", ym(1871, 1), ym(1925, 12))],
            [("Schwert|Dow Jones month-end|M", True)],
            note=note,
        ),
        Item(
            "P1",
            "NYSE (SPSE comparison, USD)",
            "M",
            "price",
            dict(zip(a[0].months, a[0].level, strict=True)),
            [("1865-1917", 0, 10**6)],
            note=note,
        ),
        Item(
            "P1",
            "St Petersburg SE (USD)",
            "M",
            "price",
            dict(zip(a[1].months, a[1].level, strict=True)),
            [("1865-1917", 0, 10**6)],
            note=note,
        ),
    ]


def load_pooled_indices(root: Path) -> list[Item]:
    """insure-2 / pooled-1 indices are read by load_yahoo; this adds nothing new."""
    return []


LOADERS: list[tuple[str, Callable[[Path], list[Item]]]] = [
    ("Shiller", load_shiller),
    ("Schwert", load_schwert),
    ("publisher D", load_p15),
    ("BoE", load_boe),
    ("Norges Bank", load_norges),
    ("SNB", load_snb),
    ("AQR", load_aqr),
    ("datahub gold", load_gold),
    ("data-long-3", load_long_x),
    ("publisher A", load_puba_shares),
    ("French intl", load_french_intl),
    ("French US", load_french_us),
    ("Yahoo", load_yahoo),
    ("Damodaran", load_damodaran),
    ("JST", load_jst),
    ("P1", load_p1),
]


# ------------------------------------------------------------------ screening


@dataclass
class Row:
    item: Item
    period: str
    lo: int
    hi: int
    s: ss.Screen
    cls: str
    flags: list[str]


def dense(d: dict[int, float], lo: int, hi: int) -> np.ndarray:
    a = np.full(hi - lo + 1, np.nan)
    for k, v in d.items():
        if lo <= k <= hi:
            a[k - lo] = v
    return a


def screen_item(it: Item, items: dict[str, Item], xcache: dict[str, dict[int, float]]) -> list[Row]:
    x = xcache.setdefault(it.key, xdict(it))
    if not x:
        return []
    out = []
    periods = it.periods or [("all", min(x), max(x))]
    if it.freq == "D":
        periods = [("all", 0, max(it.data))]
    for lab, lo, hi in periods:
        ks = [k for k in x if lo <= k <= hi]
        if not ks:
            continue
        a, b = min(ks), max(ks)
        xd = dense(x, a, b)
        lev = dense(it.data, a - 1, b) if it.kind != "return" else np.array([])
        s = ss.screen(lev, kind=it.kind, annual=it.freq == "A", x=xd)
        for rk, point in it.refs:
            ref = items.get(rk)
            if ref is None or ref.freq != it.freq:
                continue
            xr = xcache.setdefault(rk, xdict(ref))
            rr = ss.reference(xd, dense(xr, a, b), rk.split("|")[1], point)
            if rr.n >= ss.MIN_CHANGES or (it.freq == "A" and rr.n >= ss.MIN_CHANGES_ANNUAL):
                s.refs.append(rr)
        cls, fl = ss.classify(s)
        out.append(Row(it, lab, a, b, s, cls, fl))
    return out


def span(it: Item, a: int, b: int) -> str:
    if it.freq == "M":
        return f"{ym_str(a - (0 if it.kind == 'return' else 0))}..{ym_str(b)}"
    if it.freq == "A":
        return f"{a}..{b}"
    days = it.days or []
    return f"{days[a]}..{days[b]}" if days else ""


def f2(x: float, spec: str = "+.2f") -> str:
    return "-" if x is None or not np.isfinite(x) else format(x, spec)


def row_md(r: Row) -> str:
    s = r.s
    refs = "; ".join(
        f"{q.name}: {f2(q.c0)} / lead {f2(q.lead)} / lag {f2(q.lag)} (n {q.n})" for q in s.refs
    )
    step = "-" if not np.isfinite(s.step) else f"{s.step:.2f} ({s.step_base:.2f})"
    return (
        f"| {r.item.group} | {r.item.name} | {r.item.freq} | {r.period} "
        f"| {span(r.item, r.lo, r.hi)} "
        f"| {s.n} | {f2(s.acf1.rho)} [{f2(s.acf1.lo)}, {f2(s.acf1.hi)}] "
        f"| {f2(s.acf2.rho)} [{f2(s.acf2.lo)}, {f2(s.acf2.hi)}] "
        f"| {f2(s.vr[2][0], '.2f')} / {f2(s.vr[3][0], '.2f')} / {f2(s.vr[6][0], '.2f')} "
        f"| {f2(100 * s.zero, '.1f')} ({s.zrun}) | {step} | {'yes' if s.working else ''} "
        f"| {refs} | **{ss.LABEL[r.cls]}** | {','.join(r.flags)} |"
    )


HEAD = [
    "| Group | Series | F | Period | Span | n | acf(1) [95% CI] | acf(2) [95% CI] "
    "| VR 2 / 3 / 6 | Zero % (run) | Step (shuffled) | Working | Reference: corr / lead / lag "
    "| Class | Flags |",
    "|---|---|---|---|---|---:|---|---|---|---|---|---|---|---|---|",
]


def row_json(r: Row) -> dict[str, Any]:
    s = r.s

    def fl(x: float) -> float | None:
        return round(float(x), 4) if x is not None and np.isfinite(x) else None

    return {
        "group": r.item.group,
        "series": r.item.name,
        "freq": r.item.freq,
        "kind": r.item.kind,
        "period": r.period,
        "span": span(r.item, r.lo, r.hi),
        "n": s.n,
        "acf1": fl(s.acf1.rho),
        "acf1_se": fl(s.acf1.se),
        "acf2": fl(s.acf2.rho),
        "acf2_se": fl(s.acf2.se),
        "vr": {str(q): [fl(v), fl(z)] for q, (v, z) in s.vr.items()},
        "zero": fl(s.zero),
        "zero_run": s.zrun,
        "step": fl(s.step),
        "step_shuffled": fl(s.step_base),
        "sd": fl(s.sd),
        "working": s.working,
        "refs": [
            {
                "name": q.name,
                "point": q.point,
                "c0": fl(q.c0),
                "lead": fl(q.lead),
                "lag": fl(q.lag),
                "n": q.n,
            }
            for q in s.refs
        ],
        "class": r.cls,
        "flags": r.flags,
        "note": r.item.note,
    }


def main(argv: list[str]) -> None:
    root = cache_root()
    items: dict[str, Item] = {}
    errors: list[str] = []
    order: list[str] = []
    for name, fn in LOADERS:
        try:
            got = fn(root)
        except Exception as e:  # noqa: BLE001 - report the group and go on
            errors.append(f"{name}: {type(e).__name__}: {e}")
            traceback.print_exc()
            continue
        for it in got:
            items[it.key] = it
            order.append(it.key)
        print(f"{name}: {len(got)} series", file=sys.stderr)
    # annual Dec-Dec references for JST
    extra = [
        ("Shiller|S&P composite price P|M", "Shiller", "P Dec-Dec"),
        ("BoE|share index (spliced)|M", "BoE", "share index Dec-Dec"),
        ("Norges Bank|stock index, total|M", "Norges Bank", "stock index Dec-Dec"),
    ]
    for k, g, n in extra:
        if k in items:
            a = december(items[k], g, n)
            items[a.key] = a
    xcache: dict[str, dict[int, float]] = {}
    rows: list[Row] = []
    for k in order:
        rows += screen_item(items[k], items, xcache)
    RESULTS.mkdir(exist_ok=True)
    counts: dict[str, int] = {}
    for r in rows:
        counts[r.cls] = counts.get(r.cls, 0) + 1
    md = [
        "# smooth-screen-1: screen table",
        "",
        "Generated by `research/lib/smoothscreen1_run.py` (card `cards/smooth-screen-1.md`). "
        "Statistics only, no levels. Changes: log change (price), first difference (yield), "
        "log(1+r) (return). acf CI: heteroskedasticity-robust 95%. VR: Lo-MacKinlay, "
        "bias-corrected. Zero %: share of exactly-zero changes (longest run). Step: share of equal "
        "consecutive level steps (interpolation), shuffled baseline in brackets. Working: 0.25 "
        "inside acf(1)'s CI and 0 outside. Reference: corr(x_t, ref_t) / lead corr(x_t, "
        "ref_t+1) / lag corr(x_t+1, ref_t). Flags: 1a acf1>=0.5, 1b acf1>=0.3 & acf2>=0.2, "
        "1c VR6>=2, 1d step>=0.25 & >=3x shuffled, 1e lead vs point ref; 2 stale; 3a acf1>=0.1 "
        "with CI low>=0.05, 3b lag vs point ref.",
        "",
        "Counts: " + ", ".join(f"{ss.LABEL[c]} {counts.get(c, 0)}" for c in ss.CLASSES),
        "",
    ]
    if errors:
        md += ["Loader errors (group not screened):", ""] + [f"- {e}" for e in errors] + [""]
    md += HEAD + [row_md(r) for r in rows]
    (RESULTS / "smooth-screen-1.md").write_text("\n".join(md) + "\n")
    (RESULTS / "smooth-screen-1.json").write_text(
        json.dumps({"rows": [row_json(r) for r in rows], "errors": errors}, indent=1) + "\n"
    )
    print(f"{len(rows)} rows; {counts}; errors {len(errors)}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
