"""Lane wide-62, gates W103 `profit-disagreement` and W104 `anxious-index` (card pushed before any
number: research/cards/wide-62.md).

Both: French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's timing); controls
c12, c1, rv; NW 2; predicted b > 0. The dose is a quarterly Survey of Professional Forecasters
value held as a monthly step: D(m) = the transform of the latest survey Q whose entry month
E(Q) <= m + 1, with E(Q) = the survey quarter's last month + 1 (E(1990Q2) = 1990-08, released
1990-08-31). Rows 1977-07 .. 2025-08.

W103: D = ln CPROF_D2(T+1) (interquartile range of next-quarter corporate-profit growth forecasts).
W104: D = RECESS2 (mean probability of negative real-output growth next quarter, the Anxious Index).

    DRY=1 uv run python -I research/lib/wide62.py   # dose heads, rho_k, regime lines, screens
    uv run python -I research/lib/wide62.py         # the one real run -> results/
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

from snaps import FRENCH_PIN, PHILLY_SPF_PIN  # noqa: E402
from wide27 import mi, parse_factors  # noqa: E402
from wide28 import Spec, build, parse_daily  # noqa: E402
from wide55 import Gate, cell, dose_head, m_end, m_label, result_block, run_gate  # noqa: E402
from wide58 import keep  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
SEED103, SEED104 = 5703, 5704
DISP = f"{PHILLY_SPF_PIN}/Dispersion_2.xlsx"  # wide-12's cache copy
PROB = "wide-62/spf/2026-12-07/prob.xlsx"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
LAST_DOSE = mi(2025, 8)  # no dose month after the last gate row is read
ROWS = (mi(1977, 7), mi(2025, 8))
SPLIT = mi(1990, 6)  # last row on ASA/NBER surveys (1990Q2 enters 1990-08: rows from 1990-07)
CRISIS = (mi(2008, 9), mi(2009, 6))
DETREND = 40  # surveys

Q = tuple[int, int]  # (year, quarter)
Surveys = dict[Q, float]

_QLAB = re.compile(r"^(\d{4})Q([1-4])$")


def entry_month(q: Q) -> int:
    """The month at whose end survey q is known: its last month + 1; 1990Q2 from 1990-08."""
    if q == (1990, 2):
        return mi(1990, 8)
    return mi(q[0], 3 * q[1]) + 1


def step_dose(s: Mapping[Q, float], last: int = LAST_DOSE) -> dict[int, float]:
    """Row m -> the value of the latest survey with entry_month <= m + 1 (row m enters at the end
    of m+1)."""
    qs = sorted(s)
    ent = [entry_month(q) for q in qs]
    out: dict[int, float] = {}
    i = -1
    for m in range(ent[0] - 1, last + 1):
        while i + 1 < len(qs) and ent[i + 1] <= m + 1:
            i += 1
        if i >= 0 and not math.isnan(s[qs[i]]):
            out[m] = s[qs[i]]
    return out


def detrend(s: Mapping[Q, float], n: int = DETREND) -> Surveys:
    """Each survey's value minus the mean of the n surveys before it (all n present)."""
    qs = sorted(s)
    out: Surveys = {}
    for j in range(n, len(qs)):
        out[qs[j]] = s[qs[j]] - float(np.mean([s[q] for q in qs[j - n : j]]))
    return out


def _num(x: object) -> float | None:
    if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(x):
        return float(x)
    return None


def parse_dispersion(rows: Sequence[Sequence[object]]) -> dict[str, Surveys]:
    """A Dispersion_2 sheet -> column name -> {(year, quarter): value}."""
    h = next(i for i, r in enumerate(rows) if r and str(r[0]).startswith("Survey_Date"))
    cols = [str(c) for c in rows[h]]
    out: dict[str, Surveys] = {c: {} for c in cols[1:]}
    for r in rows[h + 1 :]:
        mq = _QLAB.match(str(r[0]).strip()) if r else None
        if not mq:
            continue
        q = (int(mq.group(1)), int(mq.group(2)))
        for j, c in enumerate(cols[1:], start=1):
            v = _num(r[j]) if j < len(r) else None
            if v is not None:
                out[c][q] = v
    return out


def parse_prob(rows: Sequence[Sequence[object]]) -> dict[str, Surveys]:
    """prob.xlsx sheet RECESS -> column name -> {(year, quarter): value}."""
    cols = [str(c) for c in rows[0]]
    out: dict[str, Surveys] = {c: {} for c in cols[2:]}
    for r in rows[1:]:
        y, qq = (_num(r[0]), _num(r[1])) if len(r) > 1 else (None, None)
        if y is None or qq is None:
            continue
        for j, c in enumerate(cols[2:], start=2):
            v = _num(r[j]) if j < len(r) else None
            if v is not None:
                out[c][(int(y), int(qq))] = v
    return out


def qlab(q: Q) -> str:
    return f"{q[0]}Q{q[1]}"


def transform(s: Mapping[Q, float], f: Callable[[float], float]) -> Surveys:
    return {q: f(v) for q, v in s.items()}


def mean_of(cols: Sequence[Mapping[Q, float]]) -> Surveys:
    common = set(cols[0]).intersection(*cols[1:])
    return {q: float(np.mean([c[q] for c in cols])) for q in common}


def logit_pct(p: float) -> float:
    x = min(max(p / 100.0, 1e-4), 1 - 1e-4)
    return math.log(x / (1 - x))


def with_ctrl(rows: Mapping[int, tuple[float, dict[str, float]]], name: str,
              dose: Mapping[int, float]) -> dict[int, tuple[float, dict[str, float]]]:  # fmt: skip
    """Rows with one more control (rows whose control is missing are dropped)."""
    return {m: (y, {**c, name: dose[m]}) for m, (y, c) in rows.items() if m in dose}


def main() -> None:  # pragma: no cover - needs the cache
    from datawide2 import read_xlsx_rows

    from grimstrade.cache import cache_root

    root = cache_root()
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    cprof = parse_dispersion([r for r in read_xlsx_rows(root / DISP, "CPROF") if r])
    rgdp = parse_dispersion([r for r in read_xlsx_rows(root / DISP, "RGDP") if r])
    rec = parse_prob([r for r in read_xlsx_rows(root / PROB, "RECESS") if r])
    c1 = cprof["CPROF_D2(T+1)"]
    r2 = rec["RECESS2"]

    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])
    rows = build(mkt, daily, spec)
    d103 = step_dose(transform(c1, math.log))
    d104 = step_dose(r2)
    g103 = Gate("W103", "profit-disagreement", rows, d103, SEED103, SHIFTS, spec, +1, m_label,
                lambda m: m_end(m + 1))  # fmt: skip
    g104 = Gate("W104", "anxious-index", rows, d104, SEED104, SHIFTS, spec, +1, m_label,
                lambda m: m_end(m + 1))  # fmt: skip
    cuts = (date(2001, 7, 1), date(2009, 1, 1))
    span = (
        f"SPF surveys {qlab(min(c1))} .. {qlab(max(c1))} ({len(c1)}); French Mkt-RF to "
        f"{m_label(max(mkt))}"
    )
    head103 = [span, *dose_head(g103, cuts, ("c12", "rv"))]
    head104 = [
        f"SPF RECESS2 surveys {qlab(min(r2))} .. {qlab(max(r2))} ({len(r2)})",
        *dose_head(g104, cuts, ("c12", "rv")),
        "corr(W103 dose, W104 dose) on gate rows "
        f"{np.corrcoef([d103[m] for m in rows], [d104[m] for m in rows])[0, 1]:+.3f}",
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# wide-62 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)", "",
               "## W103 `profit-disagreement`", "", *[f"- {x}" for x in head103], "",
               "## W104 `anxious-index`", "", *[f"- {x}" for x in head104], ""]  # fmt: skip
        (RESULTS / "wide-62-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    spec12 = replace(spec, h=12, lags=12)
    rows12 = build(mkt, daily, spec12)
    halves = (keep(rows, 0, SPLIT), keep(rows, SPLIT + 1, 10**9))
    no_crisis = keep(rows, 0, 10**9, CRISIS)

    # ---- W103 real run
    r103 = run_gate(g103)
    c103 = [
        f"1. horizon 12 months, NW 12: {cell(g103, rows12, spec=spec12)}",
        "2. ln RGDP_D2(T+1): "
        + cell(g103, dose=step_dose(transform(rgdp["RGDP_D2(T+1)"], math.log))),
        "3. ln mean CPROF_D2(T+1 .. T+3): "
        + cell(
            g103,
            dose=step_dose(
                transform(mean_of([cprof[f"CPROF_D2(T+{h})"] for h in (1, 2, 3)]), math.log)
            ),
        ),  # fmt: skip
        f"4. no controls: {cell(g103, spec=replace(spec, ctrl=()))}",
        f"5. rows 1977-07 .. 1990-06: {cell(g103, halves[0])}; rows 1990-07 .. 2025-08: "
        f"{cell(g103, halves[1])}",
        f"6. without 2008-09 .. 2009-06: {cell(g103, no_crisis)}",
        f"7. detrended (minus the previous 40 surveys): "
        f"{cell(g103, dose=step_dose(detrend(transform(c1, math.log))))}",
        "8. + W104's dose as a control: "
        + cell(g103, with_ctrl(rows, "anx", d104), spec=replace(spec, ctrl=(*spec.ctrl, "anx"))),
    ]

    # ---- W104 real run
    r104 = run_gate(g104)
    c104 = [
        f"1. horizon 12 months, NW 12: {cell(g104, rows12, spec=spec12)}",
        f"2. RECESS1: {cell(g104, dose=step_dose(rec['RECESS1']))}",
        "3. mean RECESS2 .. RECESS4: "
        + cell(g104, dose=step_dose(mean_of([rec[f"RECESS{h}"] for h in (2, 3, 4)]))),
        f"4. no controls: {cell(g104, spec=replace(spec, ctrl=()))}",
        f"5. rows 1977-07 .. 1990-06: {cell(g104, halves[0])}; rows 1990-07 .. 2025-08: "
        f"{cell(g104, halves[1])}",
        f"6. without 2008-09 .. 2009-06: {cell(g104, no_crisis)}",
        f"7. detrended (minus the previous 40 surveys): {cell(g104, dose=step_dose(detrend(r2)))}",
        f"8. logit of RECESS2 / 100: {cell(g104, dose=step_dose(transform(r2, logit_pct)))}",
    ]

    for g, r, head, cells, fname in (
        (g103, r103, head103, c103, "profit-disagreement.md"),
        (g104, r104, head104, c104, "anxious-index.md"),
    ):
        out = [f"# {g.gid} `{g.name}` (wide-62; card research/cards/wide-62.md)", "",
               "Code `research/lib/wide62.py`, one real run. Inputs: SPF files under "
               "`<cache>/philly-spf/2026-11-19/` and `<cache>/wide-62/` (downloaded 2026-12-07), "
               "cached French factors (no Yahoo file).", "",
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
