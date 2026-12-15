"""Lane wide-61, gates W101 `invest-rate` and W102 `public-capital` (card pushed before any number:
research/cards/wide-61.md).

Both: French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's timing); controls
c12, c1, rv; NW 2.

W101 (predicted b < 0): in the latest Philadelphia Fed real-time quarterly vintage dated no later
than the middle of m+1 (vintage YYQn dated the middle of the quarter's second month), r(j) =
ln(RINVBF / ROUTPUT); L the last quarter in both (>= vintage quarter - 2); D(m) = r(L) minus the
mean of r over L-40 .. L-1. Rows 1974-05 .. 2025-08.

W102 (predicted b > 0): s(q) = gross government investment (P8 BEA A782RC quarterly) / government
net
stock of year(q) - 1 (BEA government net capital stock annual); q usable at m if its last month <=
m-1 and m >= October of
year(q); D(m) = ln s(latest usable q). Rows 1956-05 .. 2025-08. The gate read P8 copies; since
held-rows-cure-4 W102's investment and stock come from BEA's release-archive files (NIPA section
3, 2026-11-25; Fixed Assets section 7, 2025-09-26; millions; same rows, same t), their P8 copies
are read only by flagged reproductions; `main` still reads P8 copies for W101's cells.

    DRY=1 uv run python -I research/lib/wide61.py   # dose heads, rho_k, regime lines, screens
    uv run python -I research/lib/wide61.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import re
import sys
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import (  # noqa: E402
    FRENCH_PIN,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8path,
)
from wide27 import mi, parse_factors  # noqa: E402
from wide28 import Spec, build, parse_daily  # noqa: E402
from wide55 import Gate, cell, dose_head, m_end, m_label, result_block, run_gate  # noqa: E402
from wide58 import keep, parse_p8_csv  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
SEED101, SEED102 = 5701, 5702
P8 = p8path("wide-61/<P8>/2026-12-07")
PHIL = "wide-61/phil/2026-12-07"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
LAST_DOSE = mi(2025, 8)  # no dose month after the last gate row is read
ROWS101 = (mi(1974, 5), mi(2025, 8))
ROWS102 = (mi(1956, 5), mi(2025, 8))
WINQ = 40  # quarters in the trailing window (ten years)
STALE_Q = 2
STOCK_MONTH = 10  # the stock of year Y is used from October of Y+1

Q = dict[int, float]  # quarter index (4 * year + quarter - 1) -> value
Vintages = dict[int, Q]  # vintage quarter index -> its series

# --- quarters and vintages ---


def qi(y: int, q: int) -> int:
    return 4 * y + q - 1


def q_last_month(j: int) -> int:
    """Month index of the last month of quarter j."""
    return mi(j // 4, 3 * (j % 4) + 3)


def vintage_mid_month(v: int) -> int:
    """Vintage YYQn is dated the middle of the quarter's second month."""
    return mi(v // 4, 3 * (v % 4) + 2)


_VCOL = re.compile(r"^[A-Za-z]+(\d{2})Q([1-4])$")


def vintage_q(col: object) -> int | None:
    """`rinvbf65Q4` -> quarter index of 1965Q4; two-digit years 60-99 are 19xx, else 20xx."""
    m = _VCOL.match(str(col))
    if not m:
        return None
    yy, q = int(m.group(1)), int(m.group(2))
    return qi(1900 + yy if yy >= 60 else 2000 + yy, q)


def parse_vintages(rows: Sequence[Sequence[object]]) -> Vintages:
    cols = {i: vintage_q(c) for i, c in enumerate(rows[0])}
    out: Vintages = {v: {} for v in cols.values() if v is not None}
    for r in rows[1:]:
        if not r or ":Q" not in str(r[0]):
            continue
        y, q = str(r[0]).split(":Q")
        ref = qi(int(y), int(q))
        for i, v in cols.items():
            if v is None or i >= len(r):
                continue
            x = r[i]
            if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(x):
                out[v][ref] = float(x)
    return out


def vintage_for_row(vints: Sequence[int], m: int) -> int | None:
    """The latest vintage dated no later than the middle of month m+1."""
    ok = [v for v in vints if vintage_mid_month(v) <= m + 1]
    return max(ok) if ok else None


def gap_q(r: Mapping[int, float], last: int, win: int = WINQ) -> float | None:
    """r(last) minus the mean of r over last-win .. last-1 (r already in logs)."""
    xs = [r.get(last - j) for j in range(win + 1)]
    if any(x is None for x in xs):
        return None
    v = [float(x) for x in xs if x is not None]
    return v[0] - float(np.mean(v[1:]))


def log_ratio(a: Mapping[int, float], b: Mapping[int, float]) -> Q:
    return {j: math.log(a[j] / b[j]) for j in a if j in b and a[j] > 0 and b[j] > 0}


def invest_asknown(
    inv: Vintages, out_v: Vintages, growth: bool = False, last_dose: int = LAST_DOSE
) -> dict[int, float]:
    """W101's dose by row month (contiguous from the first defined row); with growth, the
    four-quarter log growth of investment instead."""
    vints = sorted(set(inv) & set(out_v))
    res: dict[int, float] = {}
    first = vintage_mid_month(vints[0]) - 1
    for m in range(first, last_dose + 1):
        v = vintage_for_row(vints, m)
        x = None
        if v is not None:
            common = set(inv[v]) & set(out_v[v])
            last = max(common) if common else None
            if last is not None and last >= v - STALE_Q:
                if growth:
                    a, b = inv[v].get(last), inv[v].get(last - 4)
                    x = math.log(a / b) if a and b and a > 0 and b > 0 else None
                else:
                    x = gap_q(log_ratio(inv[v], out_v[v]), last)
        if x is None:
            if res:
                break
            continue
        res[m] = x
    return res


def latest_usable(qs: Sequence[int], m: int, stock: bool) -> int | None:
    """Latest quarter whose last month is <= m-1 (and, with stock, m >= October of its year)."""
    ok = [j for j in qs if q_last_month(j) <= m - 1 and (not stock or m >= mi(j // 4, STOCK_MONTH))]
    return max(ok) if ok else None


def quarter_dose(
    s: Mapping[int, float], stock: bool, transform: Callable[[int], float | None] | None = None,
    last_dose: int = LAST_DOSE,
) -> dict[int, float]:  # fmt: skip
    """D(m) = ln s(q*) (or transform(q*)), q* the latest usable quarter."""
    qs = sorted(s)
    out = {}
    for m in range(q_last_month(qs[0]) + 1, last_dose + 1):
        j = latest_usable(qs, m, stock)
        if j is None:
            continue
        x = transform(j) if transform else (math.log(s[j]) if s[j] > 0 else None)
        if x is not None:
            out[m] = x
    return out


def rate_over_stock(flow: Mapping[int, float], stock: Mapping[int, float]) -> Q:
    """s(q) = flow(q) / stock(year(q) - 1)."""
    return {j: v / stock[j // 4 - 1] for j, v in flow.items() if (j // 4 - 1) in stock}


def to_q(series: Mapping[date, float]) -> Q:
    return {qi(d.year, (d.month - 1) // 3 + 1): v for d, v in series.items()}


def detrended(lr: Mapping[int, float]) -> Callable[[int], float | None]:
    return lambda j: gap_q(lr, j)


def main() -> None:  # pragma: no cover - needs the cache
    from datawide2 import read_xlsx_rows

    from grimstrade.cache import cache_root

    root = cache_root()

    def p8(sid: str) -> dict[date, float]:
        return parse_p8_csv(p8_guard(root / p8path(f"{P8}/{sid}.csv"), reader="wide61").read_text())

    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    # ---- W101
    inv = parse_vintages([r for r in read_xlsx_rows(root / f"{PHIL}/rinvbfQvQd.xlsx") if r])
    outp = parse_vintages([r for r in read_xlsx_rows(root / f"{PHIL}/routputQvQd.xlsx") if r])
    d101 = invest_asknown(inv, outp)
    spec101 = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS101[0], last=ROWS101[1])
    rows101 = build(mkt, daily, spec101)
    g101 = Gate("W101", "invest-rate", rows101, d101, SEED101, SHIFTS, spec101, -1, m_label,
                lambda m: m_end(m + 1))  # fmt: skip
    head101 = [
        f"RTDSM vintages {min(inv) // 4}Q{min(inv) % 4 + 1} .. {max(inv) // 4}Q{max(inv) % 4 + 1} "
        f"({len(inv)}); real-time dose rows {m_label(min(d101))} .. {m_label(max(d101))}",
        *dose_head(g101, (date(2000, 1, 1), date(2009, 1, 1)), ("c12", "rv")),
    ]

    # ---- W102
    # held-rows-cure-4: W102's investment and stock from BEA's release-archive files (NIPA
    # 2026-11-25, Fixed Assets 2025-09-26, to the million; same rows, same t)
    # needs openpyxl, not a project dependency: run with `uv run --with openpyxl`
    from heldcure4 import archive_series

    gi_s, kg_s = archive_series("W102")
    gi, kg = to_q(gi_s), {d.year: v for d, v in kg_s.items()}
    s102 = rate_over_stock(gi, kg)
    d102 = quarter_dose(s102, stock=True)
    spec102 = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS102[0], last=ROWS102[1])
    rows102 = build(mkt, daily, spec102)
    g102 = Gate("W102", "public-capital", rows102, d102, SEED102, SHIFTS, spec102, +1, m_label,
                lambda m: m_end(m + 1))  # fmt: skip
    head102 = [
        f"P8 government investment quarters {len(gi)}, stock years {min(kg)} .. {max(kg)}; "
        f"dose rows {m_label(min(d102))} .. {m_label(max(d102))}",
        *dose_head(g102, (date(1991, 1, 1), date(2009, 1, 1)), ("c12", "rv")),
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# wide-61 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)", "",
               "## W101 `invest-rate`", "", *[f"- {x}" for x in head101], "",
               "## W102 `public-capital`", "", *[f"- {x}" for x in head102], ""]  # fmt: skip
        (RESULTS / "wide-61-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    # ---- W101 real run
    r101 = run_gate(g101)
    c101: list[str] = []
    spec12 = replace(spec101, h=12, lags=12)
    c101.append(
        f"1. horizon 12 months, NW 12: {cell(g101, build(mkt, daily, spec12), spec=spec12)}"
    )
    nonres_inv, gdp = to_q(p8("BEA A008RC quarterly")), to_q(p8("BEA A191RC quarterly"))
    kp = {d.year: v for d, v in p8("BEA private nonresidential net capital stock annual").items()}
    ik = quarter_dose(rate_over_stock(nonres_inv, kp), stock=True)
    c101.append(f"2. Cochrane's level ln(BEA A008RC quarterly / private nonresidential stock of "
                "the year before), "
                f"today's: {cell(g101, dose=ik)}")  # fmt: skip
    lr_nom = log_ratio(nonres_inv, gdp)
    c101.append("3. today's nominal ln(BEA A008RC quarterly / BEA A191RC quarterly) minus its "
                "previous 40 quarters: "
                f"{cell(g101, dose=quarter_dose(lr_nom, False, detrended(lr_nom)))}")  # fmt: skip
    c101.append(f"4. no controls: {cell(g101, spec=replace(spec101, ctrl=()))}")
    c101.append(
        f"5. rows 1974-05 .. 1999-12: {cell(g101, keep(rows101, 0, mi(1999, 12)))}; rows 2000-01 "
        f".. 2025-08: {cell(g101, keep(rows101, mi(2000, 1), 10**9))}"
    )
    c101.append(
        f"6. without 2008-09 .. 2009-06: "
        f"{cell(g101, keep(rows101, 0, 10**9, (mi(2008, 9), mi(2009, 6))))}"
    )
    c101.append(f"7. as-known four-quarter investment growth: "
                f"{cell(g101, dose=invest_asknown(inv, outp, growth=True))}")  # fmt: skip
    vn = max(set(inv) & set(outp))
    lr_new = log_ratio(inv[vn], outp[vn])
    c101.append(f"8. newest vintage (today's real series): "
                f"{cell(g101, dose=quarter_dose(lr_new, False, detrended(lr_new)))}")  # fmt: skip

    # ---- W102 real run
    r102 = run_gate(g102)
    c102: list[str] = []
    spec12b = replace(spec102, h=12, lags=12)
    c102.append(
        f"1. horizon 12 months, NW 12: {cell(g102, build(mkt, daily, spec12b), spec=spec12b)}"
    )
    ls102 = {j: math.log(v) for j, v in s102.items() if v > 0}
    c102.append(f"2. detrended (minus the previous 40 quarters): "
                f"{cell(g102, dose=quarter_dose(s102, True, detrended(ls102)))}")  # fmt: skip
    c102.append(f"3. no controls: {cell(g102, spec=replace(spec102, ctrl=()))}")
    c102.append(
        f"4. rows 1956-05 .. 2010-12: {cell(g102, keep(rows102, 0, mi(2010, 12)))}; rows 2011-01 "
        f".. 2025-08: {cell(g102, keep(rows102, mi(2011, 1), 10**9))}"
    )
    c102.append(f"5. rows 1996-01 .. 2025-08: {cell(g102, keep(rows102, mi(1996, 1), 10**9))}")
    c102.append(
        f"6. without 2008-09 .. 2009-06: "
        f"{cell(g102, keep(rows102, 0, 10**9, (mi(2008, 9), mi(2009, 6))))}"
    )
    gy = {j: gi[j] / gdp[j] for j in gi if j in gdp}
    c102.append(f"7. ln(government investment / GDP): {cell(g102, dose=quarter_dose(gy, False))}")
    c102.append(
        f"8. W101's rows 1974-05 .. 2025-08: {cell(g102, keep(rows102, ROWS101[0], 10**9))}"
    )

    for g, r, head, cells, fname in (
        (g101, r101, head101, c101, "invest-rate.md"),
        (g102, r102, head102, c102, "public-capital.md"),
    ):
        out = [f"# {g.gid} `{g.name}` (wide-61; card research/cards/wide-61.md)", "",
               "Code `research/lib/wide61.py`, one real run. Inputs under `<cache>/wide-61/` "
               "(downloaded 2026-12-07) and cached French factors (no Yahoo file).", "",
               "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
               "## Gate", "", *[f"- {x}" for x in result_block(g, r)], "",
               "## Shown cells (not gating)", "", *[f"- {x}" for x in cells], "",
               "Earlier-dose t's: " + ", ".join(
                   f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
               ""]  # fmt: skip
        (RESULTS / fname).write_text("\n".join(out))
        print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
