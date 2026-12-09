"""Lane wide-60, gates W99 `bank-safe-share` and W100 `noncore-funding` (card pushed before any
number: research/cards/wide-60.md).

Both: French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's timing); controls
c12, c1, rv; NW 2; D(m) = ln x(m) minus the mean of ln x over m-120 .. m-1 (H.8, all commercial
banks, P8 today's series).

W99: x = H.8 B1003NCBAM / (H.8 B1002NCBAM + H.8 B1020NCBAM); predicted b > 0; rows 1965-08 ..
2025-08.
W100: x = (LTD + BOR) / (DEP + BOR); predicted b < 0; rows 1991-08 .. 2025-08.

    DRY=1 uv run python -I research/lib/wide60.py   # dose heads, rho_k, regime lines, screens
    uv run python -I research/lib/wide60.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import math
import os
import re
import sys
import zipfile
from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import p8sub  # noqa: E402
from snaps import (  # noqa: E402
    FRENCH_PIN,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8_id,
    p8path,
)
from wide27 import mi, parse_factors  # noqa: E402
from wide28 import Spec, build, parse_daily  # noqa: E402
from wide55 import Gate, cell, dose_head, m_end, m_label, result_block, run_gate  # noqa: E402
from wide58 import keep, monthly, parse_p8_csv  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
SEED99, SEED100 = 5699, 5700
P8 = p8path("wide-60/<P8>/2026-12-07")
P8V = p8path("wide-60/<P8V>/2026-12-07")
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
LAST_DOSE = mi(2025, 8)  # no dose month after the last gate row is read
ROWS99 = (mi(1965, 8), mi(2025, 8))
ROWS100 = (mi(1991, 8), mi(2025, 8))
AK_FIRST = mi(2000, 1)  # first row with a P8 vintage (dated 2000-02-29)
CRISIS = (mi(2008, 9), mi(2009, 6))
WIN = 120
BOR_UNIT = 1e-3  # P8 serves borrowings in USD millions, the other H.8 series in billions
STALE = 1  # as known: the vintage's newest month must be m or m-1

Series = dict[int, float]
Vintages = dict[int, Series]  # vintage month -> {observation month: value}
Combine = Callable[[Mapping[str, float]], float | None]

# --- doses ---


def safe_share(v: Mapping[str, float]) -> float | None:
    """W99: Treasury and agency securities over bank credit."""
    try:
        return v["H.8 B1003NCBAM"] / (v["H.8 B1002NCBAM"] + v["H.8 B1020NCBAM"])
    except (KeyError, ZeroDivisionError):
        return None


def all_sec_share(v: Mapping[str, float]) -> float | None:
    """W99 cell 3: all securities over bank credit."""
    try:
        return v["H.8 B1002NCBAM"] / (v["H.8 B1002NCBAM"] + v["H.8 B1020NCBAM"])
    except (KeyError, ZeroDivisionError):
        return None


def noncore_share(v: Mapping[str, float]) -> float | None:
    """W100: (large time deposits + borrowings) / (deposits + borrowings)."""
    try:
        bor = v["H.8 B3094NCBAM"] * BOR_UNIT
        return (v["H.8 B1072NCBAM"] + bor) / (v["H.8 B1058NCBAM"] + bor)
    except (KeyError, ZeroDivisionError):
        return None


def ltd_share(v: Mapping[str, float]) -> float | None:
    """W100 cell 3: large time deposits over deposits."""
    try:
        return v["H.8 B1072NCBAM"] / v["H.8 B1058NCBAM"]
    except (KeyError, ZeroDivisionError):
        return None


def combine(parts: Mapping[str, Series], f: Combine) -> Series:
    """Month -> f of the parts' values that month (months where every part is present)."""
    months = set.intersection(*(set(s) for s in parts.values()))
    out = {}
    for m in sorted(months):
        x = f({k: s[m] for k, s in parts.items()})
        if x is not None and x > 0:
            out[m] = x
    return out


def gap_at(x: Mapping[int, float], m: int, win: int = WIN) -> float | None:
    """ln x(m) minus the mean of ln x over m-win .. m-1 (all win+1 months present)."""
    xs = [x.get(m - j) for j in range(win + 1)]
    if any(v is None or v <= 0 for v in xs):
        return None
    ls = np.log(np.array([float(v) for v in xs if v is not None]))
    return float(ls[0] - ls[1:].mean())


def gap_dose(x: Mapping[int, float], win: int = WIN, last: int = LAST_DOSE) -> Series:
    out = {}
    for m in range(min(x), last + 1):
        g = gap_at(x, m, win)
        if g is not None:
            out[m] = g
    return out


def level_dose(x: Mapping[int, float], last: int = LAST_DOSE) -> Series:
    return {m: math.log(v) for m, v in x.items() if m <= last and v > 0}


# --- P8 vintage, as known ---

_ACOL = re.compile(r"^(.+)_(\d{4})(\d{2})(\d{2})$")


def parse_p8v(text: str) -> dict[str, Vintages]:
    """P8 vintage CSV (columns SID_YYYYMMDD) -> {sid: {vintage month: {obs month: value}}}."""
    rows = list(csv.reader(text.splitlines()))
    head = rows[0]
    cols: dict[int, tuple[str, int]] = {}
    for i, c in enumerate(head[1:], start=1):
        mt = _ACOL.match(c)
        if mt:
            cols[i] = (mt.group(1), mi(int(mt.group(2)), int(mt.group(3))))
    out: dict[str, Vintages] = {}
    for sid, v in cols.values():
        out.setdefault(sid, {}).setdefault(v, {})
    for r in rows[1:]:
        if not r:
            continue
        d = date.fromisoformat(r[0])
        ref = mi(d.year, d.month)
        for i, (sid, v) in cols.items():
            if i < len(r) and r[i] not in ("", "."):
                out[sid][v][ref] = float(r[i])
    return out


def asknown(vint: Mapping[str, Vintages], f: Combine, first: int = AK_FIRST,
            last: int = LAST_DOSE) -> Series:  # fmt: skip
    """Row m -> the gap dose computed inside the vintage of month m+1 (dated its last day), at
    its newest month L (m or m-1)."""
    out = {}
    for m in range(first, last + 1):
        parts = {sid: v.get(m + 1) for sid, v in vint.items()}
        if any(not p for p in parts.values()):
            continue
        x = combine({k: p for k, p in parts.items() if p}, f)
        obs = [j for j in x if j <= m]
        if not obs or max(obs) < m - STALE:
            continue
        g = gap_at(x, max(obs))
        if g is not None:
            out[m] = g
    return out


def corr_on(a: Mapping[int, float], b: Mapping[int, float]) -> tuple[float, int]:
    ks = sorted(set(a) & set(b))
    if len(ks) < 3:
        return math.nan, len(ks)
    return float(np.corrcoef([a[k] for k in ks], [b[k] for k in ks])[0, 1]), len(ks)


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()

    def p8(sid: str) -> Series:
        # p8-resource-1: the Board's H.8 package (equal to the P8 copy on every month)
        return monthly(parse_p8_csv(p8sub.read_copy(root, f"{P8}/{sid}.csv")), 10**9)

    vint: dict[str, Vintages] = {}
    for p in sorted(p8_guard(root / P8V, reader="wide60").glob("*.csv")):
        for sid, v in parse_p8v(p.read_text()).items():
            vint.setdefault(sid, {}).update(v)  # keyed by P8's own id (file header)

    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    safe_ids, nc_ids = (
        ("H.8 B1002NCBAM", "H.8 B1003NCBAM", "H.8 B1020NCBAM"),
        ("H.8 B1072NCBAM", "H.8 B1058NCBAM", "H.8 B3094NCBAM"),
    )
    p99 = {s: p8(s) for s in safe_ids}
    p100 = {s: p8(s) for s in nc_ids}
    x99, x100 = combine(p99, safe_share), combine(p100, noncore_share)
    d99, d100 = gap_dose(x99), gap_dose(x100)
    ak99 = asknown({s: vint[p8_id(s)] for s in safe_ids}, safe_share)
    ak100 = asknown({s: vint[p8_id(s)] for s in nc_ids}, noncore_share)
    ak100b = asknown({s: vint[p8_id(s)] for s in nc_ids[:2]}, ltd_share)  # vintages from 2012-08

    spec99 = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS99[0], last=ROWS99[1])
    rows99 = build(mkt, daily, spec99)
    g99 = Gate("W99", "bank-safe-share", rows99, d99, SEED99, SHIFTS, spec99, +1, m_label,
               lambda m: m_end(m + 1))  # fmt: skip
    spec100 = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS100[0], last=ROWS100[1])
    rows100 = build(mkt, daily, spec100)
    g100 = Gate("W100", "noncore-funding", rows100, d100, SEED100, SHIFTS, spec100, -1, m_label,
                lambda m: m_end(m + 1))  # fmt: skip

    def ak_line(ak: Series, d: Series) -> str:
        c, n = corr_on(ak, d)
        return (f"as-known dose (P8 vintage, vintage of m+1): rows {m_label(min(ak))} .. "
                f"{m_label(max(ak))} ({len(ak)}); corr with today's dose {c:+.3f} on {n} shared "
                f"months")  # fmt: skip

    vlab = sorted(vint[p8_id("H.8 B1002NCBAM")])
    head99 = [
        f"P8 H.8 x months {m_label(min(x99))} .. {m_label(max(x99))} ({len(x99)}); P8 vintage "
        f"vintages {m_label(vlab[0])} .. {m_label(vlab[-1])} ({len(vlab)}); French Mkt-RF to "
        f"{m_label(max(mkt))}",
        *dose_head(g99, (date(1995, 8, 1), date(2009, 1, 1)), ("c12", "rv")),
        ak_line(ak99, d99),
    ]
    head100 = [
        f"P8 H.8 x months {m_label(min(x100))} .. {m_label(max(x100))} ({len(x100)})",
        *dose_head(g100, (date(2008, 8, 1), date(2009, 1, 1)), ("c12", "rv")),
        ak_line(ak100, d100),
        "large time deposits / deposits "
        + ak_line(ak100b, gap_dose(combine({s: p100[s] for s in nc_ids[:2]}, ltd_share))),
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# wide-60 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)", "",
               "## W99 `bank-safe-share`", "", *[f"- {x}" for x in head99], "",
               "## W100 `noncore-funding`", "", *[f"- {x}" for x in head100], ""]  # fmt: skip
        (RESULTS / "wide-60-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    def cells(g: Gate, rows: dict, spec: Spec, ak: Series, alt: Series, alt_name: str,
              x: Series, cut: int, ak_alt: Series | None = None) -> list[str]:  # fmt: skip
        c: list[str] = []
        s12 = replace(spec, h=12, lags=12)
        c.append(f"1. horizon 12 months, NW 12: {cell(g, build(mkt, daily, s12), spec=s12)}")
        rak = keep(rows, min(ak), 10**9)
        c.append(f"2. as known (P8 vintages), rows {m_label(min(ak))} on: {cell(g, rak, dose=ak)}; "
                 f"2b. today's dose, same rows: {cell(g, rak)}")  # fmt: skip
        if ak_alt:
            ra = keep(rows, min(ak_alt), 10**9)
            c.append(f"2c. {alt_name} as known (P8 vintages), rows {m_label(min(ak_alt))} on: "
                     f"{cell(g, ra, dose=ak_alt)}; today's {alt_name}, same rows: "
                     f"{cell(g, ra, dose=gap_dose(alt))}")  # fmt: skip
        c.append(f"3. {alt_name}: {cell(g, dose=gap_dose(alt))}")
        c.append(f"4. no controls: {cell(g, spec=replace(spec, ctrl=()))}")
        c.append(
            f"5. rows {m_label(spec.first)} .. {m_label(cut - 1)}: "
            f"{cell(g, keep(rows, 0, cut - 1))}"
            f"; rows {m_label(cut)} .. {m_label(spec.last)}: {cell(g, keep(rows, cut, 10**9))}"
        )
        c.append(f"6. without 2008-09 .. 2009-06: {cell(g, keep(rows, 0, 10**9, CRISIS))}")
        c.append(f"7. level ln x(m): {cell(g, dose=level_dose(x))}")
        return c

    r99 = run_gate(g99)
    c99 = cells(g99, rows99, spec99, ak99, combine(p99, all_sec_share),
                "all securities / bank credit", x99, mi(1995, 8))  # fmt: skip
    r100 = run_gate(g100)
    c100 = cells(g100, rows100, spec100, ak100, combine(p100, ltd_share),
                 "large time deposits / deposits", x100, mi(2008, 8), ak100b)  # fmt: skip

    for g, r, head, cs, fname in (
        (g99, r99, head99, c99, "bank-safe-share.md"),
        (g100, r100, head100, c100, "noncore-funding.md"),
    ):
        out = [f"# {g.gid} `{g.name}` (wide-60; card research/cards/wide-60.md)", "",
               "Code `research/lib/wide60.py`, one real run. Inputs under `<cache>/wide-60/` "
               "(downloaded 2026-12-07) and cached French factors (no Yahoo file).", "",
               "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
               "## Gate", "", *[f"- {x}" for x in result_block(g, r)], "",
               "## Shown cells (not gating)", "", *[f"- {x}" for x in cs], "",
               "Earlier-dose t's: " + ", ".join(
                   f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
               ""]  # fmt: skip
        (RESULTS / fname).write_text("\n".join(out))
        print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
