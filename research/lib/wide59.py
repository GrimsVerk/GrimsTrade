"""Lane wide-59, gates W97 `shelter-share` and W98 `starts-gap` (card pushed before any number:
research/cards/wide-59.md).

Both: French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's timing); controls
c12, c1, rv; NW 2; predicted b < 0.

W97: D(m) = ln s(Y(m)), s = PCE housing / total PCE (P8 annual BEA DHSGRC annual / BEA DPCERC
annual), Y(m) the
largest year Y with June of Y+1 <= m. Rows 1947-01 .. 2025-08. The gate read P8 copies; since
held-rows-cure-4 W97's housing and total PCE come from BEA's release-archive file (NIPA section
2, 2026-11-25, millions; same rows, same t), their P8 copies are read only by flagged
reproductions, and `main` still reads P8 copies for W97's shown cells 4 and 6.

W98: in the Philadelphia Fed real-time vintage labelled m+1, L = the last observed month (<= m,
>= m-2); D(m) = ln mean S(L-2..L) minus the mean of ln S over L-122 .. L-3. Rows 1981-08 ..
2025-08.

    DRY=1 uv run python -I research/lib/wide59.py   # dose heads, rho_k, regime lines, screens
    uv run python -I research/lib/wide59.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import re
import sys
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import p8sub  # noqa: E402
from snaps import FRENCH_PIN, p8path  # noqa: E402
from wide27 import mi, parse_factors  # noqa: E402
from wide28 import Spec, build, parse_daily  # noqa: E402
from wide55 import Gate, cell, dose_head, m_end, m_label, result_block, run_gate  # noqa: E402
from wide58 import keep, monthly, parse_p8_csv  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
SEED97, SEED98 = 5697, 5698
P8 = p8path("wide-59/<P8>/2026-12-07")
PHIL = "wide-59/phil/2026-12-07/hstartsMvMd.xlsx"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
LAST_DOSE = mi(2025, 8)  # no dose month after the last gate row is read
ROWS97 = (mi(1947, 1), mi(2025, 8))
ROWS98 = (mi(1981, 8), mi(2025, 8))
ROWS98_LONG = (mi(1977, 10), mi(2025, 8))
RT_FIRST = mi(1973, 1)  # first row of W98's real-time dose (vintage 1973-02)
STALE = 2
WIN = 120

Vintages = dict[int, dict[int, float]]

# --- W97 ---


def annual(series: Mapping[date, float]) -> dict[int, float]:
    return {d.year: v for d, v in series.items()}


def shelter_dose(
    share: Mapping[int, float], lag_month: int = 6, detrend: int = 0
) -> dict[int, float]:
    """D(m) = ln s(Y) with Y the largest year whose (Y+1, lag_month) <= m; with detrend > 0, minus
    the mean of ln s over Y-detrend .. Y-1."""
    ls = {y: math.log(v) for y, v in share.items() if v > 0}
    out = {}
    for m in range(mi(min(ls) + 1, lag_month), LAST_DOSE + 1):
        y = (m - lag_month + 1) // 12 - 1  # mi(y, mo) = 12 * y + mo - 1
        if y not in ls:
            continue
        if detrend:
            win = [ls.get(u) for u in range(y - detrend, y)]
            if any(x is None for x in win):
                continue
            out[m] = ls[y] - float(np.mean([x for x in win if x is not None]))
        else:
            out[m] = ls[y]
    return out


def quarterly_dose(q: Mapping[date, float]) -> dict[int, float]:
    """ln of the latest quarter whose last month is <= m - 2 (three months before entry)."""
    qs = sorted(q)
    ends = [mi(d.year, d.month) + 2 for d in qs]
    out = {}
    for m in range(ends[0] + 2, LAST_DOSE + 1):
        i = max((j for j, e in enumerate(ends) if e <= m - 2), default=None)
        if i is not None and q[qs[i]] > 0:
            out[m] = math.log(q[qs[i]])
    return out


# --- W98 ---

_VCOL = re.compile(r"^HSTARTS(\d{2})M(\d{1,2})$")


def vintage_month(col: object) -> int | None:
    """`HSTARTS68M2` -> month index of 1968-02; two-digit years 60-99 are 19xx, else 20xx."""
    m = _VCOL.match(str(col))
    if not m:
        return None
    yy, mm = int(m.group(1)), int(m.group(2))
    return mi(1900 + yy if yy >= 60 else 2000 + yy, mm)


def parse_vintages(rows: Sequence[Sequence[object]]) -> Vintages:
    cols = {i: vintage_month(c) for i, c in enumerate(rows[0])}
    out: Vintages = {v: {} for v in cols.values() if v is not None}
    for r in rows[1:]:
        if not r or ":" not in str(r[0]):
            continue
        y, mo = str(r[0]).split(":")
        ref = mi(int(y), int(mo.lstrip("M")))
        for i, v in cols.items():
            if v is None or i >= len(r):
                continue
            x = r[i]
            if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(x):
                out[v][ref] = float(x)
    return out


def gap_at(r: Mapping[int, float], last: int, win: int = WIN) -> float | None:
    """ln mean S(last-2..last) minus the mean of ln S over last-win-2 .. last-3."""
    xs = [r.get(last - j) for j in range(win + 3)]
    if any(x is None or x <= 0 for x in xs):
        return None
    v = [float(x) for x in xs if x is not None]
    return math.log(float(np.mean(v[:3]))) - float(np.mean(np.log(v[3:])))


def change_at(r: Mapping[int, float], last: int) -> float | None:
    a = [r.get(last - j) for j in range(3)]
    b = [r.get(last - 12 - j) for j in range(3)]
    if any(x is None or x <= 0 for x in a + b):
        return None
    return math.log(
        float(np.mean([x for x in a if x is not None]))
        / float(np.mean([x for x in b if x is not None]))
    )


def last_obs(r: Mapping[int, float], m: int) -> int | None:
    obs = [j for j in r if j <= m]
    if not obs:
        return None
    last = max(obs)
    return last if last >= m - STALE else None


def asknown(vint: Vintages, first: int = RT_FIRST, change: bool = False) -> dict[int, float]:
    """Row m -> the dose from the vintage labelled m+1 (contiguous rows only)."""
    out: dict[int, float] = {}
    for m in range(first, LAST_DOSE + 1):
        r = vint.get(m + 1)
        last = last_obs(r, m) if r else None
        x = None
        if last is not None and r is not None:
            x = change_at(r, last) if change else gap_at(r, last)
        if x is None:
            if out:
                break
            continue
        out[m] = x
    return out


def today_gap(s: Mapping[int, float]) -> dict[int, float]:
    """The same dose on today's series, newest month m."""
    out = {}
    for m in range(min(s), LAST_DOSE + 1):
        x = gap_at(s, m)
        if x is not None:
            out[m] = x
    return out


def main() -> None:  # pragma: no cover - needs the cache
    from datawide2 import read_xlsx_rows

    from grimstrade.cache import cache_root

    root = cache_root()

    def p8(sid: str) -> dict[date, float]:
        # p8-resource-1: Census NRC starts total SAAR, Census NRC permits total SAAR from Census;
        # the BEA series still read the P8 copy
        return parse_p8_csv(p8sub.read_copy(root, f"{P8}/{sid}.csv"))

    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    # ---- W97
    # held-rows-cure-4: W97's housing and total PCE from BEA's release-archive file (NIPA
    # 2026-11-25, to the million; same rows, same t); the other BEA series still read P8 copies
    # needs openpyxl, not a project dependency: run with `uv run --with openpyxl`
    from heldcure4 import archive_series

    hous_s, pce_s = archive_series("W97")
    hous, hutl, pce = annual(hous_s), annual(p8("BEA DHUTRC annual")), annual(pce_s)
    share = {y: hous[y] / pce[y] for y in hous if y in pce}
    share_hu = {y: hutl[y] / pce[y] for y in hutl if y in pce}
    d97 = shelter_dose(share)
    spec97 = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS97[0], last=ROWS97[1])
    rows97 = build(mkt, daily, spec97)
    g97 = Gate("W97", "shelter-share", rows97, d97, SEED97, SHIFTS, spec97, -1, m_label,
               lambda m: m_end(m + 1))  # fmt: skip
    head97 = [
        f"P8 annual housing / PCE years {min(share)} .. {max(share)} ({len(share)}); French "
        f"Mkt-RF to {m_label(max(mkt))}",
        *dose_head(g97, (date(1986, 5, 1), date(2009, 1, 1)), ("c12", "rv")),
    ]

    # ---- W98
    xrows = [r for r in read_xlsx_rows(root / PHIL) if r]
    vint = parse_vintages(xrows)
    d98 = asknown(vint)
    spec98 = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS98[0], last=ROWS98[1])
    rows98 = build(mkt, daily, spec98)
    g98 = Gate("W98", "starts-gap", rows98, d98, SEED98, SHIFTS, spec98, -1, m_label,
               lambda m: m_end(m + 1))  # fmt: skip
    head98 = [
        f"RTDSM starts vintages {m_label(min(vint))} .. {m_label(max(vint))} ({len(vint)}); "
        f"real-time dose rows {m_label(min(d98))} .. {m_label(max(d98))}",
        *dose_head(g98, (date(2003, 8, 1), date(2009, 1, 1)), ("c12", "rv")),
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# wide-59 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)", "",
               "## W97 `shelter-share`", "", *[f"- {x}" for x in head97], "",
               "## W98 `starts-gap`", "", *[f"- {x}" for x in head98], ""]  # fmt: skip
        (RESULTS / "wide-59-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    # ---- W97 real run
    r97 = run_gate(g97)
    c97: list[str] = []
    spec12 = replace(spec97, h=12, lags=12)
    c97.append(f"1. horizon 12 months, NW 12: {cell(g97, build(mkt, daily, spec12), spec=spec12)}")
    c97.append(f"2. detrended (minus the previous ten years): "
               f"{cell(g97, dose=shelter_dose(share, detrend=10))}")  # fmt: skip
    c97.append(f"3. no controls: {cell(g97, spec=replace(spec97, ctrl=()))}")
    hq, pq = p8("BEA DHUTRC quarterly"), p8("BEA DPCERC quarterly")
    qshare = {d: hq[d] / pq[d] for d in hq if d in pq and mi(d.year, d.month) + 2 <= LAST_DOSE}
    c97.append(f"4. quarterly housing-and-utilities share (1959 on): "
               f"{cell(g97, dose=quarterly_dose(qshare))}")  # fmt: skip
    c97.append(
        f"5. rows 1947-01 .. 2001-12: {cell(g97, keep(rows97, 0, mi(2001, 12)))}; rows 2002-01 .. "
        f"2025-08: {cell(g97, keep(rows97, mi(2002, 1), 10**9))}"
    )
    c97.append(f"6. annual housing-and-utilities share: {cell(g97, dose=shelter_dose(share_hu))}")
    c97.append(
        f"7. without 2008-09 .. 2009-06: "
        f"{cell(g97, keep(rows97, 0, 10**9, (mi(2008, 9), mi(2009, 6))))}"
    )

    # ---- W98 real run
    r98 = run_gate(g98)
    c98: list[str] = []
    spec12b = replace(spec98, h=12, lags=12)
    c98.append(
        f"1. horizon 12 months, NW 12: {cell(g98, build(mkt, daily, spec12b), spec=spec12b)}"
    )
    starts, permit = (
        monthly(p8("Census NRC starts total SAAR")),
        monthly(p8("Census NRC permits total SAAR")),
    )
    c98.append(f"2. today's P8 Census NRC starts total SAAR: {cell(g98, dose=today_gap(starts))}")
    c98.append(f"3. today's P8 Census NRC permits total SAAR: {cell(g98, dose=today_gap(permit))}")
    c98.append(f"4. no controls: {cell(g98, spec=replace(spec98, ctrl=()))}")
    c98.append(
        f"5. rows 1981-08 .. 2003-07: {cell(g98, keep(rows98, 0, mi(2003, 7)))}; rows 2003-08 .. "
        f"2025-08: {cell(g98, keep(rows98, mi(2003, 8), 10**9))}"
    )
    c98.append(
        f"6. without 2008-09 .. 2009-06: "
        f"{cell(g98, keep(rows98, 0, 10**9, (mi(2008, 9), mi(2009, 6))))}"
    )
    c98.append(f"7. as-known 12-month change: {cell(g98, dose=asknown(vint, change=True))}")
    spec_l = replace(spec98, first=ROWS98_LONG[0], last=ROWS98_LONG[1])
    c98.append(
        f"8. today's Census NRC starts total SAAR, rows 1977-10 .. 2025-08: "
        f"{cell(g98, build(mkt, daily, spec_l), dose=today_gap(starts), spec=spec_l)}"
    )

    for g, r, head, cells, fname in (
        (g97, r97, head97, c97, "shelter-share.md"),
        (g98, r98, head98, c98, "starts-gap.md"),
    ):
        out = [f"# {g.gid} `{g.name}` (wide-59; card research/cards/wide-59.md)", "",
               "Code `research/lib/wide59.py`, one real run. Inputs under `<cache>/wide-59/` "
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
