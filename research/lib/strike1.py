"""Lane strike-idleness-1, gate W108 `strike-idleness` (card pushed before any number:
research/cards/strike-idleness-1.md).

French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's timing); controls c12, c1,
rv; NW 2; predicted b > 0.

D(m) = ln(1 + I12(m)) minus the mean of ln(1 + A(Y)) over the ten years Y0-9 .. Y0; I12(m) = BLS
WSU001 days idle (thousands) summed over months m-12 .. m-1; A(Y) = WSU001's annual value; Y0 the
largest year with February of Y+1 <= m. Rows 1990-08 .. 2025-08.

Source: U.S. Bureau of Labor Statistics, work stoppages flat files (download.bls.gov), retrieved
2026-12-08. BLS.gov cannot vouch for the data or analyses derived from these data after the data
have been retrieved from BLS.gov.

    DRY=1 uv run python -I research/lib/strike1.py   # dose head, rho_k, regime lines, screen
    uv run python -I research/lib/strike1.py         # the one real run -> results/
"""

from __future__ import annotations

import json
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

from snaps import (  # noqa: E402
    FRENCH_PIN,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8path,
)
from wide27 import mi, parse_factors  # noqa: E402
from wide28 import Spec, build, parse_daily  # noqa: E402
from wide55 import Gate, cell, dose_head, m_end, m_label, result_block, run_gate  # noqa: E402
from wide58 import keep  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
SEED = 5708
WS = "strike-idleness-1/bls-ws/2026-12-08/ws.data.1.AllData"
UNEMPLOYMENT = p8path("<P8>/api/latest/BLS LNS14000000/2026-11-13.json")
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
LAST_DOSE = mi(2025, 8)  # no dose row after the last gate row
ROWS = (mi(1990, 8), mi(2025, 8))
ROWS_LONG = (mi(1966, 9), mi(2025, 8))
HALF = mi(2008, 2)
WIN_Y = 10

Series = dict[str, dict[int, float]]


def parse_ws(text: str) -> tuple[Series, dict[str, dict[int, float]]]:
    """(monthly {series: {month index: value}}, annual {series: {year: value}}) of a BLS
    `ws.data.1.AllData` file. Blank or non-numeric values are skipped."""
    mon: Series = {}
    ann: dict[str, dict[int, float]] = {}
    for line in text.splitlines()[1:]:
        p = [x.strip() for x in line.split("\t")]
        if len(p) < 4 or not p[2].startswith("M"):
            continue
        try:
            y, per, v = int(p[1]), int(p[2][1:]), float(p[3])
        except ValueError:
            continue
        if per == 13:
            ann.setdefault(p[0], {})[y] = v
        elif 1 <= per <= 12:
            mon.setdefault(p[0], {})[mi(y, per)] = v
    return mon, ann


def latest_year(m: int) -> int:
    """Y0: the largest year Y whose annual figure is out by row m (February of Y+1 <= m)."""
    return (m - 1) // 12 - 1  # mi(Y+1, 2) = 12 * (Y+1) + 1 <= m


def base(ann: Mapping[int, float], y0: int, span: int = WIN_Y, skip: int = 0) -> float | None:
    """Mean of ln(1 + A(Y)) over the `span` years ending at y0 - skip."""
    ys = [ann.get(y) for y in range(y0 - skip - span + 1, y0 - skip + 1)]
    if any(v is None or v < 0 for v in ys):
        return None
    return float(np.mean([math.log1p(v) for v in ys if v is not None]))


def idle_dose(
    mon: Mapping[int, float], ann: Mapping[int, float], newest: int = 1, last: int = LAST_DOSE
) -> dict[int, float]:
    """D(m) = ln(1 + sum of mon over m-11-newest .. m-newest) minus `base` at Y0(m); contiguous."""
    out: dict[int, float] = {}
    for m in range(min(mon) + 11 + newest, last + 1):
        xs = [mon.get(m - newest - j) for j in range(12)]
        b = base(ann, latest_year(m))
        if any(x is None or x < 0 for x in xs) or b is None:
            if out:
                break
            continue
        out[m] = math.log1p(sum(x for x in xs if x is not None)) - b
    return out


def annual_dose(ann: Mapping[int, float], last: int = LAST_DOSE) -> dict[int, float]:
    """Cell 7: D_A(m) = ln(1 + A(Y0)) minus the mean of ln(1 + A) over Y0-10 .. Y0-1 (a step)."""
    out: dict[int, float] = {}
    for m in range(mi(min(ann) + 1, 2), last + 1):
        y0 = latest_year(m)
        b = base(ann, y0, skip=1)
        if y0 in ann and b is not None and ann[y0] >= 0:
            out[m] = math.log1p(ann[y0]) - b
    return out


def gap_series(u: Mapping[int, float], last: int = LAST_DOSE) -> dict[int, float]:
    """Cell 8: unemployment of m-1 minus its mean over m-120 .. m-1."""
    out = {}
    for m in range(min(u) + 120, last + 1):
        xs = [u.get(m - j) for j in range(1, 121)]
        if all(x is not None for x in xs):
            out[m] = float(xs[0]) - float(np.mean([x for x in xs if x is not None]))  # type: ignore[arg-type]
    return out


def residualise(d: Mapping[int, float], z: Mapping[int, float]) -> dict[int, float]:
    """Residual of one full-sample OLS of d on z and a constant (common months)."""
    ms = sorted(m for m in d if m in z)
    x = np.column_stack([np.ones(len(ms)), [z[m] for m in ms]])
    y = np.array([d[m] for m in ms])
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    r = y - x @ beta
    return {m: float(v) for m, v in zip(ms, r, strict=True)}


def parse_unemp(text: str) -> dict[int, float]:
    out = {}
    for o in json.loads(text)["observations"]:
        if o["value"] not in (".", ""):
            y, mo = int(o["date"][:4]), int(o["date"][5:7])
            out[mi(y, mo)] = float(o["value"])
    return out


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    mon, ann = parse_ws((root / WS).read_text())
    idle_m, idle_a = mon["WSU001"], ann["WSU001"]
    d = idle_dose(idle_m, idle_a)
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])
    rows = build(mkt, daily, spec)
    g = Gate("W108", "strike-idleness", rows, d, SEED, SHIFTS, spec, +1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip
    head = [
        f"BLS WSU001 monthly {m_label(min(idle_m))} .. {m_label(max(idle_m))} ({len(idle_m)}), "
        f"annual {min(idle_a)} .. {max(idle_a)} ({len(idle_a)}); French Mkt-RF to "
        f"{m_label(max(mkt))}",
        *dose_head(g, (date(2008, 2, 1), date(2009, 1, 1)), ("c12", "rv")),
    ]
    RESULTS.mkdir(exist_ok=True)
    if DRY:
        title = "# strike-idleness-1 dry run (dose, nulls, regime lines, screen; no fit)"
        out = [title, "", "## W108 `strike-idleness`", "", *[f"- {x}" for x in head], ""]
        (RESULTS / "strike-idleness-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    r = run_gate(g)
    c: list[str] = []
    spec12 = replace(spec, h=12, lags=12)
    c.append(f"1. horizon 12 months, NW 12: {cell(g, build(mkt, daily, spec12), spec=spec12)}")
    c.append(
        f"2. workers involved (WSU010): {cell(g, dose=idle_dose(mon['WSU010'], ann['WSU010']))}"
    )
    c.append(f"3. no controls: {cell(g, spec=replace(spec, ctrl=()))}")
    c.append(f"4. newest month m: {cell(g, dose=idle_dose(idle_m, idle_a, newest=0))}")
    c.append(
        f"5. rows 1990-08 .. 2008-01: {cell(g, keep(rows, 0, HALF - 1))}; rows 2008-02 .. "
        f"2025-08: {cell(g, keep(rows, HALF, 10**9))}"
    )
    c.append(
        f"6. without 2008-09 .. 2009-06: "
        f"{cell(g, keep(rows, 0, 10**9, (mi(2008, 9), mi(2009, 6))))}"
    )
    spec_l = replace(spec, first=ROWS_LONG[0], last=ROWS_LONG[1])
    c.append(
        f"7. annual step dose, rows 1966-09 .. 2025-08: "
        f"{cell(g, build(mkt, daily, spec_l), dose=annual_dose(idle_a), spec=spec_l)}"
    )
    gap = gap_series(parse_unemp(p8_guard(root / UNEMPLOYMENT, "W108").read_text()))
    c.append(f"8. residual on the unemployment gap: {cell(g, dose=residualise(d, gap))}")

    out = ["# W108 `strike-idleness` (strike-idleness-1; card research/cards/strike-idleness-1.md)",
           "", "Code `research/lib/strike1.py`, one real run. Inputs: BLS work stoppages flat "
           "files under `<cache>/strike-idleness-1/` (retrieved 2026-12-08; source U.S. Bureau "
           "of Labor Statistics; BLS.gov cannot vouch for the data or analyses derived from "
           "these data after the data have been retrieved from BLS.gov), cached French factors "
           "and P8 BLS LNS14000000 (no Yahoo file).", "",
           "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
           "## Gate", "", *[f"- {x}" for x in result_block(g, r)], "",
           "## Shown cells (not gating)", "", *[f"- {x}" for x in c], "",
           "Earlier-dose t's: " + ", ".join(
               f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
           ""]  # fmt: skip
    (RESULTS / "strike-idleness.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
