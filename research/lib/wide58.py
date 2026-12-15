"""Lane wide-58, gates W95 `vault-flow` and W96 `wage-cover` (card pushed before any number:
research/cards/wide-58.md).

W95: gold's next-month return ln(G(m+2) / G(m+1)) (datahub monthly average, W90's outcome) on
D(m) = ln(H(m-3) / H(m-15)), H = world official gold holdings in fine troy ounces (publisher B gold
`RGV_REVS`, country G001); controls c1, c12, v12; NW 2. Predicted b > 0.

W96: French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's timing) on
D(m) = ln s(m-1) minus the mean of ln s over m-120 .. m-1, s = wage and salary disbursements
(BEA A576RC) over BEA DPCERC monthly; controls c12, c1, rv; NW 2. Predicted b > 0. The gate read
P8 copies; since held-rows-rebuild-3 W96's wages and PCE come from BEA's own NIPA table 2.6
(same rows, same t), and their P8 copies are read only by that lane's flagged reproduction.
`main` still reads one P8 copy: the BLS labour share for shown cell 4 (via `p8sub`).

Gate machinery (ranks, nulls, dry-run head) comes from `wide55.py`; the fit from `wide28.fit`.

    DRY=1 uv run python -I research/lib/wide58.py   # dose heads, rho_k, regime lines, screens
    uv run python -I research/lib/wide58.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import math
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

import p8sub  # noqa: E402
from snaps import (  # noqa: E402
    FRENCH_PIN,
    p8path,
)
from wide27 import parse_factors  # noqa: E402
from wide28 import Spec, build, parse_daily  # noqa: E402
from wide55 import (  # noqa: E402
    GOLD_FILE,
    Gate,
    Rows,
    cell,
    dose_head,
    gold_rows,
    m_end,
    m_label,
    mi,
    parse_gold,
    px_month_rows,
    result_block,
    run_gate,
)

from grimstrade import privdata  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
SEED95, SEED96 = 5695, 5696
P8_WAGES = p8path("wide-58/<P8>/<P8>-BEA A576RC.csv")
P8_PCE = p8path("wide-58/<P8>/<P8>-BEA DPCERC monthly.csv")
P8_LSHARE = p8path("wide-58/<P8>/<P8>-PRS85006173.csv")
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
LAST_DOSE = mi(2025, 8)  # no dose month after the last gate row is read

# --- inputs ---


def parse_pubb(text: str, first: int = mi(1957, 1), last: int = LAST_DOSE) -> dict[int, float]:
    """Month index -> holdings (fine troy ounces, millions), monthly part of the series only."""
    csv.field_size_limit(10**7)
    out: dict[int, float] = {}
    for r in csv.DictReader(text.splitlines()):
        y, mo = r["TIME_PERIOD"].split("-M")
        k = mi(int(y), int(mo))
        if first <= k <= last and r["OBS_VALUE"] not in ("", "NaN"):
            out[k] = float(r["OBS_VALUE"])
    return out


def parse_p8_csv(text: str) -> dict[date, float]:
    out: dict[date, float] = {}
    for r in csv.reader(text.splitlines()[1:]):
        if len(r) == 2 and r[1] not in ("", "."):
            out[date.fromisoformat(r[0])] = float(r[1])
    return out


def monthly(series: Mapping[date, float], last: int = LAST_DOSE) -> dict[int, float]:
    return {mi(d.year, d.month): v for d, v in series.items() if mi(d.year, d.month) <= last}


# --- doses ---


def vault_dose(h: Mapping[int, float], newest: int = 3, span: int = 12) -> dict[int, float]:
    """D(m) = ln(H(m - newest) / H(m - newest - span))."""
    out = {}
    for m in range(min(h) + newest + span, LAST_DOSE + 1):
        a, b = h.get(m - newest), h.get(m - newest - span)
        if a and b:
            out[m] = math.log(a / b)
    return out


def wage_dose(share: Mapping[int, float], window: int = 120) -> dict[int, float]:
    """D(m) = ln s(m-1) minus the mean of ln s(u), u = m-window .. m-1."""
    ls = {k: math.log(v) for k, v in share.items() if v > 0}
    out = {}
    for m in range(min(ls) + window, LAST_DOSE + 1):
        win = [ls.get(u) for u in range(m - window, m)]
        if any(x is None for x in win):
            continue
        out[m] = ls[m - 1] - float(np.mean([x for x in win if x is not None]))
    return out


def wage_level(share: Mapping[int, float]) -> dict[int, float]:
    return {m + 1: math.log(v) for m, v in share.items() if m + 1 <= LAST_DOSE and v > 0}


def wage_change(share: Mapping[int, float]) -> dict[int, float]:
    return {
        m: math.log(share[m - 1] / share[m - 13])
        for m in range(min(share) + 13, LAST_DOSE + 1)
        if m - 1 in share and m - 13 in share
    }


def lshare_dose(q: Mapping[date, float]) -> dict[int, float]:
    """Quarterly labour share: latest quarter q whose end month is <= m - 2 (three months before
    the end of m+1), ln L(q) minus the mean of ln L over the 40 quarters ending q."""
    qs = sorted(q)
    ends = [mi(d.year, d.month) + 2 for d in qs]  # quarter's last month
    lq = [math.log(q[d]) for d in qs]
    out = {}
    for m in range(ends[0] + 2, LAST_DOSE + 1):
        i = max((j for j, e in enumerate(ends) if e <= m - 2), default=None)
        if i is None or i < 39:
            continue
        out[m] = lq[i] - float(np.mean(lq[i - 39 : i + 1]))
    return out


def keep(rows: Rows, lo: int, hi: int, drop: tuple[int, int] | None = None) -> Rows:
    return {
        m: v for m, v in rows.items() if lo <= m <= hi and not (drop and drop[0] <= m <= drop[1])
    }


def main() -> None:  # pragma: no cover - needs the cache
    from wide53 import yahoo

    from grimstrade.cache import cache_root

    root = cache_root()

    # ---- W95
    hw = parse_pubb((root / privdata.text("P13", "gold_world")).read_text())
    hc = parse_pubb((root / privdata.text("P13", "gold_countries")).read_text())
    d95 = vault_dose(hw)
    gold = parse_gold((root / GOLD_FILE).read_text())
    spec95 = Spec(h=1, lags=2, ctrl=("c1", "c12", "v12"), first=0, last=10**9)
    rows95 = gold_rows(gold, mi(1975, 1), mi(2025, 8))
    g95 = Gate("W95", "vault-flow", rows95, d95, SEED95, SHIFTS, spec95, 1, m_label,
               lambda m: m_end(m))  # fmt: skip
    head95 = [
        f"publisher B gold holdings World months {m_label(min(hw))} .. {m_label(max(hw))} "
        f"({len(hw)}); "
        f"countries-only (GX010) {len(hc)}",
        *dose_head(g95, (date(2000, 1, 1), date(2009, 1, 1)), ("c12", "v12")),
    ]

    # ---- W96
    # open copy since held-rows-rebuild-3 (cured: same rows, t equal): BEA NIPA table 2.6 lines 3
    # and 29 from bea-fetch-1's cache; the P8 copy (P8_WAGES, P8_PCE) is read only by that lane's
    # flagged reproduction (heldrebuild3.p8_design)
    from heldrebuild3 import w96_open

    wages_d, pce_d = w96_open()
    wages, pce = monthly(wages_d), monthly(pce_d)
    share = {k: wages[k] / pce[k] for k in wages if k in pce}
    d96 = wage_dose(share)
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    spec96 = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=mi(1977, 8), last=mi(2025, 8))
    rows96 = build(mkt, daily, spec96)
    g96 = Gate("W96", "wage-cover", rows96, d96, SEED96, SHIFTS, spec96, 1, m_label,
               lambda m: m_end(m + 1))  # fmt: skip
    head96 = [
        f"BEA NIPA 2.6 wages / PCE monthly months {m_label(min(share))} .. {m_label(max(share))} "
        f"({len(share)}); French Mkt-RF to {m_label(max(mkt))}",
        *dose_head(g96, (date(2001, 8, 1), date(2009, 1, 1)), ("c12", "rv")),
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# wide-58 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)", "",
               "## W95 `vault-flow`", "", *[f"- {x}" for x in head95], "",
               "## W96 `wage-cover`", "", *[f"- {x}" for x in head96], ""]  # fmt: skip
        (RESULTS / "wide-58-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    # ---- W95 real run
    r95 = run_gate(g95)
    c95: list[str] = []
    rows_h3 = gold_rows(gold, mi(1975, 1), mi(2025, 6), h=3)
    c95.append(f"1. horizon 3 months, NW 4: {cell(g95, rows_h3, spec=replace(spec95, lags=4))}")
    c95.append(f"2. no controls: {cell(g95, spec=replace(spec95, ctrl=()))}")
    c95.append(f"3. GX010 (countries only) as H: {cell(g95, dose=vault_dose(hc))}")
    c95.append(f"4. 3-month change as dose: {cell(g95, dose=vault_dose(hw, span=3))}")
    c95.append(
        f"5. rows 1975-1999: {cell(g95, keep(rows95, 0, mi(1999, 12)))}; rows 2000-2025: "
        f"{cell(g95, keep(rows95, mi(2000, 1), 10**9))}"
    )
    gld = yahoo(root, "GLD")
    rows_gld = px_month_rows(gld, mi(2005, 12), mi(2025, 9))
    c95.append(
        f"6. GLD 2005-12 .. 2025-09 (NW 1): {cell(g95, rows_gld, spec=replace(spec95, lags=1))}"
    )
    c95.append(f"7. one month less delay, ln(H(m-2)/H(m-14)): {cell(g95, dose=vault_dose(hw, 2))}")

    # ---- W96 real run
    r96 = run_gate(g96)
    c96: list[str] = []
    spec12 = replace(spec96, h=12, lags=12)
    c96.append(f"1. horizon 12 months, NW 12: {cell(g96, build(mkt, daily, spec12), spec=spec12)}")
    c96.append(f"2. level ln s(m-1) as dose: {cell(g96, dose=wage_level(share))}")
    c96.append(f"3. no controls: {cell(g96, spec=replace(spec96, ctrl=()))}")
    lsh = {
        d: v
        for d, v in parse_p8_csv(p8sub.read_copy(root, P8_LSHARE)).items()  # BLS
        if mi(d.year, d.month) + 2 <= LAST_DOSE
    }
    c96.append(f"4. BLS labour share, 40-quarter detrend: {cell(g96, dose=lshare_dose(lsh))}")
    c96.append(
        f"5. rows 1977-08 .. 2001-07: {cell(g96, keep(rows96, 0, mi(2001, 7)))}; rows 2001-08 .. "
        f"2025-08: {cell(g96, keep(rows96, mi(2001, 8), 10**9))}"
    )
    c96.append(
        f"6. without 2008-09 .. 2009-06: "
        f"{cell(g96, keep(rows96, 0, 10**9, (mi(2008, 9), mi(2009, 6))))}"
    )
    c96.append(f"7. trailing 60-month mean: {cell(g96, dose=wage_dose(share, 60))}")
    c96.append(f"8. 12-month change of ln s as dose: {cell(g96, dose=wage_change(share))}")

    for g, r, head, cells, fname in (
        (g95, r95, head95, c95, "vault-flow.md"),
        (g96, r96, head96, c96, "wage-cover.md"),
    ):
        out = [f"# {g.gid} `{g.name}` (wide-58; card research/cards/wide-58.md)", "",
               "Code `research/lib/wide58.py`, one real run. Inputs under `<cache>/wide-58/` "
               "(downloaded 2026-12-07) and cached datahub gold, French factors, Yahoo GLD "
               "(no new Yahoo request).", "",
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
