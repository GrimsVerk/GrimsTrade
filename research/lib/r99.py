"""Lane r99-1, gate R99: replication of W99 `bank-safe-share` on Canada (card pushed before any
number: research/cards/r99-1.md).

Canada's market excess return of month m+2 (row m enters at the end of m+1, W99's timing) on
D(m) = ln x(m) minus the mean of ln x over m-120 .. m-1 (wide60.gap_dose, unchanged), x =
Government of Canada securities / total Canadian-dollar assets, chartered banks, month-end (Bank
of Canada C3). Outcome: French international `Canada.Dat` value-weight local market return minus
the Canadian bill rate of the month before / 12 (publisher B on P8, then BoC V122531). Controls
c12, c1, rv (rv from the three monthly squared excess returns: no keyless daily index); NW 2;
gate rows m <= 2008-12; predicted b > 0. Machinery wide28.build / fit and wide55.Gate /
run_gate, unchanged.

    DRY=1 uv run python -I research/lib/r99.py   # dose heads, rho_k, regime lines, screens
    uv run python -I research/lib/r99.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import os
import sys
import zipfile
from collections.abc import Mapping
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import (  # noqa: E402
    FRENCH_PIN,
    PUBB_TBILL,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8_label,
    p8path,
)
from wide27 import mi  # noqa: E402
from wide28 import Spec, build, fit, parse_daily  # noqa: E402
from wide55 import Gate, cell, dose_head, m_end, m_label, result_block, run_gate  # noqa: E402
from wide58 import keep, parse_p8_csv  # noqa: E402
from wide60 import combine, gap_dose, level_dose  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months (W99's)
SEED = 5799
C3 = "r99-1/boc/C3_MONTHLY.csv"
TB_BOC = "r99-1/boc/V122531.csv"
TB_PUBB = p8path(f"r99-1/<P8>/{p8_label(PUBB_TBILL, 'CA')}.csv")
INTL = "r99-1/french/F-F_International_Countries.zip"
DAILY_US = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
GATE_LAST = mi(2008, 12)  # gate rows m <= 2008-12; the gate's dose ends there too
LAST = mi(2025, 8)  # no dose month after W99's last row
LOCAL_BLOCK = "Value-Weight Local  Returns      All 4 Data Items Not Reqd"

Series = dict[int, float]

# --- parsers ---


def parse_valet(text: str) -> dict[str, Series]:
    """Bank of Canada Valet CSV (group or series) -> {series id: {month: value}}."""
    lines = text.lstrip("﻿").splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.strip().strip('"') == "OBSERVATIONS")
    rows = list(csv.reader(lines[i + 1 :]))
    head = rows[0]
    out: dict[str, Series] = {c: {} for c in head[1:]}
    for r in rows[1:]:
        if not r or not r[0][:4].isdigit():
            continue
        d = date.fromisoformat(r[0])
        for j, c in enumerate(head[1:], start=1):
            if j < len(r) and r[j].strip() not in ("", "."):
                out[c][mi(d.year, d.month)] = float(r[j])
    return out


def parse_local_mkt(text: str, block: str = LOCAL_BLOCK) -> Series:
    """French international country file -> {month: Mkt (%)} from the first (monthly) block
    whose title line contains `block`; stops at the block's first blank line."""
    out: Series = {}
    on = False
    for line in io.StringIO(text):
        if not on:
            on = block in line
            continue
        parts = line.split()
        if not parts:
            if out:
                break
            continue
        if len(parts[0]) == 6 and parts[0].isdigit():
            v = float(parts[1])
            if v > -99.0:  # French's missing code is -99.99
                out[mi(int(parts[0][:4]), int(parts[0][4:]))] = v
    return out


def bill_rate(pubb: Mapping[int, float], boc: Mapping[int, float]) -> Series:
    """Canadian T-bill rate (% a year): publisher B where present, BoC V122531 for later months."""
    last_pubb = max(pubb)
    out = dict(pubb)
    out.update({m: v for m, v in boc.items() if m > last_pubb})
    return out


def excess(mkt: Mapping[int, float], bill: Mapping[int, float]) -> Series:
    """Local market return minus the bill of the month before / 12 (%)."""
    return {m: r - bill[m - 1] / 12.0 for m, r in mkt.items() if (m - 1) in bill}


def gov_share(v: Mapping[str, float]) -> float | None:
    """R99: Government of Canada securities / total Canadian-dollar assets."""
    try:
        return v["V37324"] / v["V36885"]
    except (KeyError, ZeroDivisionError):
        return None


def gov_credit_share(v: Mapping[str, float]) -> float | None:
    """Cell 2: Government of Canada securities / (C$ securities + total loans)."""
    try:
        return v["V37324"] / (v["V53006710"] + v["V36905"] + v["V53006714"])
    except (KeyError, ZeroDivisionError):
        return None


def as_daily(e: Mapping[int, float]) -> dict[int, list[float]]:
    """Each month's single excess return as build()'s 'daily' list: rv = ln of the sum of the
    squared monthly excess returns of m-1, m, m+1."""
    return {m: [v] for m, v in e.items()}


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    c3 = parse_valet((root / C3).read_text(encoding="utf-8-sig"))
    tb_boc = parse_valet((root / TB_BOC).read_text(encoding="utf-8-sig"))["V122531"]
    tb_pubb = {mi(d.year, d.month): v for d, v in
              parse_p8_csv(p8_guard(root / TB_PUBB, "R99").read_text()).items()}  # fmt: skip
    with zipfile.ZipFile(root / INTL) as z:
        mkt = parse_local_mkt(z.read("Canada.Dat").decode("latin-1"))
    with zipfile.ZipFile(root / DAILY_US) as z:
        daily_us = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    bill = bill_rate(tb_pubb, tb_boc)
    e = excess(mkt, bill)
    daily = as_daily(e)
    x = combine({k: c3[k] for k in ("V37324", "V36885")}, gov_share)
    x2 = combine({k: c3[k] for k in ("V37324", "V53006710", "V36905", "V53006714")},
                 gov_credit_share)  # fmt: skip
    d_gate = gap_dose(x, last=GATE_LAST)
    d_all = gap_dose(x, last=LAST)

    first = min(e)
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=first, last=GATE_LAST)
    rows = build(e, daily, spec)
    g = Gate("R99", "bank-safe-share (Canada)", rows, d_gate, SEED, SHIFTS, spec, +1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip
    spec_all = replace(spec, last=max(d_all))
    rows_all = build(e, daily, spec_all)
    g_all = replace(g, rows=rows_all, dose=d_all, spec=spec_all)

    used = sorted(m for m in rows if m in d_gate)
    used_all = sorted(m for m in rows_all if m in d_all)
    head = [
        f"C3 x months {m_label(min(x))} .. {m_label(max(x))} ({len(x)}); credit-denominator x "
        f"{m_label(min(x2))} .. {m_label(max(x2))} ({len(x2)}); local Mkt {m_label(min(mkt))} .. "
        f"{m_label(max(mkt))} ({len(mkt)}); bill publisher B {m_label(min(tb_pubb))} .. "
        f"{m_label(max(tb_pubb))}, BoC V122531 {m_label(min(tb_boc))} .. {m_label(max(tb_boc))}",
        f"gate rows with a dose: {m_label(used[0])} .. {m_label(used[-1])} ({len(used)}); all "
        f"rows with a dose: {m_label(used_all[0])} .. {m_label(used_all[-1])} ({len(used_all)})",
        "gate (rows <= 2008-12, dose to 2008-12):",
        *dose_head(g, (m_end(used[len(used) // 2]),), ("c12", "rv")),
        "all rows (dose to 2025-08; shown):",
        *dose_head(g_all, (date(2009, 1, 1),), ("c12", "rv")),
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# r99-1 dry run (R99 doses, nulls, regime lines, screens; no dose-outcome fit)",
               "", *[f"- {h}" for h in head], ""]  # fmt: skip
        (RESULTS / "r99-1-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    r = run_gate(g)
    s12 = replace(spec, h=12, lags=12)
    post = keep(rows_all, mi(2009, 1), 10**9)
    ts_post = [fit(post, d_all, spec_all, k)[1] for k in SHIFTS]
    t_post = fit(post, d_all, spec_all)[1]
    r_post = 1 + sum(1 for t in ts_post if t > t_post)
    cells = [
        f"1. horizon 12 months, NW 12: {cell(g, build(e, daily, s12), spec=s12)}",
        f"2. Government of Canada securities / (C$ securities + loans), gate rows where its "
        f"dose exists: {cell(g, dose=gap_dose(x2, last=GATE_LAST))}",
        f"3. no controls: {cell(g, spec=replace(spec, ctrl=()))}",
        f"4. rv from the US French daily Mkt-RF: {cell(g, build(e, daily_us, spec))}",
        f"5. rows 2009-01 .. last (post-2008): {cell(g_all, post)}, rank of t {r_post} of 41 "
        f"earlier-dose calendars (most positive = 1); all rows: {cell(g_all)}",
        "6. dose lagged one more month, D(m-1): "
        + "b {:+.4f}, t {:+.2f}, n {}".format(*fit(rows, d_gate, spec, 1)),
        f"7. level ln x(m): {cell(g, dose=level_dose(x, last=GATE_LAST))}",
    ]
    out = ["# R99 `bank-safe-share` on Canada (r99-1; card research/cards/r99-1.md)", "",
           "Code `research/lib/r99.py`, one real run. Inputs under `<cache>/r99-1/` "
           "(Bank of Canada Valet, P8 publisher B bill, French international countries; "
           "downloaded "
           "2026-12-07/08) and the cached US French daily factors (cell 4). No Yahoo file.", "",
           "## Dry run (as pushed before the real run)", "", *[f"- {h}" for h in head], "",
           "## Gate (rows <= 2008-12)", "", *[f"- {h}" for h in result_block(g, r)], "",
           "## Shown cells (not gating)", "", *[f"- {c}" for c in cells], "",
           "Earlier-dose t's: " + ", ".join(
               f"{k}: {t:+.2f}" for k, t in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
           "",
           "Post-2008 earlier-dose t's: " + ", ".join(
               f"{k}: {t:+.2f}" for k, t in zip(SHIFTS, ts_post, strict=True)),
           ""]  # fmt: skip
    (RESULTS / "r99-bank-safe-share-canada.md").write_text("\n".join(out))
    print("\n".join(out))
    print("dose sd", float(np.std([d_gate[m] for m in used], ddof=1)))


if __name__ == "__main__":  # pragma: no cover
    main()
