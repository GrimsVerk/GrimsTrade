"""Lane gate-power-cure-1: W82 (wide-51) on an open copy of its unemployment vintages.

Card: research/cards/gate-power-cure-1.md (pushed before any number). The open copy is the
Philadelphia Fed Real-Time Data Set's unemployment rate, quarterly vintages (`rucQvMd.xlsx`, pinned
as `snaps.GPCURE1_RTDS_UR_PIN`). Each column `RUCyyQq` is one vintage, dated the 15th of the middle
month of its quarter; its real-time period runs to the day before the next vintage. The result is
a `wide51.Vint`, so wide-51's own dose, rows and fit code run unchanged.

Reproduction check (card step 1): W82's t on the open copy against the recorded t; the recorded
rows come from one re-run on the P8 path, which needs `GRIMSTRADE_P8_REPRODUCE=W82` (reader
`wide51`). Only counts and t's are written; no P8 value is printed.

    GRIMSTRADE_P8_REPRODUCE=W82 uv run python -I research/lib/gpcure1.py
"""

from __future__ import annotations

import json
import math
import re
import sys
import zipfile
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import GPCURE1_RTDS_UR_PIN  # noqa: E402
from wide27 import mi  # noqa: E402

RTDS_UR_FILE = f"{GPCURE1_RTDS_UR_PIN}/rucQvMd.xlsx"
RESULTS = HERE.parent / "results"
# W82's recorded true fit (gate-power-2's capture of wide-51; record +0.43, 176 rows)
T_RECORDED = 0.4254265723420973
N_RECORDED = 176
TOL = 1e-10
VINTAGE_DAY = 15
_COL = re.compile(r"^RUC(\d{2})Q([1-4])$")


def parse_rtds_q(rows: Sequence[Sequence[object]]) -> dict[date, dict[int, float]]:
    """RTDS quarterly-vintage sheet (first row DATE, RUCyyQq ...; first column `YYYY:MM`) ->
    {vintage day: {observation month index: value}}. A vintage is dated the 15th of the middle
    month of its quarter; only numeric cells count."""
    cols: dict[int, date] = {}
    for i, c in enumerate(rows[0] if rows else ()):
        mt = _COL.match(str(c).strip())
        if mt:
            yy, q = int(mt.group(1)), int(mt.group(2))
            year = 1900 + yy if yy >= 47 else 2000 + yy
            cols[i] = date(year, 3 * q - 1, VINTAGE_DAY)
    out: dict[date, dict[int, float]] = {v: {} for v in cols.values()}
    for r in rows[1:]:
        if not r or ":" not in str(r[0]):
            continue
        y, m = str(r[0]).split(":")
        ref = mi(int(y), int(m.lstrip("M")))
        for i, v in cols.items():
            if i < len(r):
                x = r[i]
                if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x):
                    out[v][ref] = float(x)
    return {v: d for v, d in out.items() if d}


def to_vint(vint: Mapping[date, Mapping[int, float]]) -> Any:
    """{vintage day: {obs: value}} -> `wide51.Vint` with real-time periods [day, next day - 1]."""
    from wide51 import INF_DAY, Vint

    vs = sorted(vint)
    month, value, start, end = [], [], [], []
    for i, v in enumerate(vs):
        e = (vs[i + 1] - timedelta(days=1)).toordinal() if i + 1 < len(vs) else INF_DAY
        for obs, x in sorted(vint[v].items()):
            month.append(obs)
            value.append(x)
            start.append(v.toordinal())
            end.append(e)
    return Vint(
        np.array(month, dtype=int),
        np.array(value),
        np.array(start, dtype=int),
        np.array(end, dtype=int),
    )


def load_open_ur(root: Path) -> Any:  # pragma: no cover - needs the cache
    from datawide2 import read_xlsx_rows

    return to_vint(parse_rtds_q(read_xlsx_rows(root / RTDS_UR_FILE)))


def load_p8_ur(root: Path) -> Any:  # pragma: no cover - needs the cache and the flag
    """W82's recorded input on its P8 path (reproduction only; refused without the flag)."""
    from snaps import p8_guard, p8path
    from wide51 import parse_vint

    f = p8_guard(root / p8path("<P8>/api/vintages/BLS LNS14000000.json"), reader="wide51")
    return parse_vint(json.loads(f.read_text()))


def market(root: Path) -> tuple[dict[int, float], dict[int, float], dict[int, list[float]]]:
    from wide28 import parse_daily
    from wide51 import DAILY, FACTORS, LAST, parse_monthly

    with zipfile.ZipFile(root / FACTORS) as z:  # pragma: no cover - needs the cache
        mkt, rf = parse_monthly(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:  # pragma: no cover
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"), LAST)
    return mkt, rf, daily


def w82_design(
    ur: Any, mkt: Mapping[int, float], rf: Mapping[int, float], daily: Mapping[int, list[float]]
) -> tuple[dict[int, float], dict[int, Any]]:
    """W82's dose and gate rows from a vintage set, exactly as `wide51.main` builds them."""
    from wide28 import build
    from wide51 import LAST, LAST_DOSE, SPEC82, asknown_dose, gap12, subset, trend_out

    out = {m: o for m in range(mi(1927, 7), LAST - 3) if (o := trend_out(mkt, rf, m)) is not None}
    u, lag_u, _ = asknown_dose(ur, mi(1949, 1), LAST_DOSE, gap12)
    rows = subset(build(mkt, daily, SPEC82), lambda m: out.get(m) == 1 and m in lag_u)
    return u, rows


def compare(
    u_open: Mapping[int, float],
    rows_open: Mapping[int, Any],
    u_rec: Mapping[int, float],
    rows_rec: Mapping[int, Any],
) -> dict[str, Any]:
    """Counts of the row and dose comparison (no values)."""
    from wide28 import fit
    from wide51 import SPEC82, month_end_day

    ro, rr = set(rows_open), set(rows_rec)
    common = sorted(ro & rr)
    first_open = mi(1965, 11)  # month of the first RTDS vintage (1965Q4, dated 1965-11-15)
    lost = sorted(rr - ro)
    diffs = [abs(u_open[m] - u_rec[m]) for m in common]
    _, t_common, n_common = fit({m: rows_open[m] for m in common}, u_open, SPEC82)
    return {
        "rows_common": len(common),
        "rows_only_open": len(ro - rr),
        "rows_only_recorded": len(rr - ro),
        "rows_only_recorded_before_first_open_vintage": sum(
            1 for m in lost if month_end_day(m + 1).toordinal() < date(1965, 11, 15).toordinal()
        ),
        "rows_only_recorded_from_first_open_vintage": sum(1 for m in lost if m + 1 >= first_open),
        "common_rows_dose_differs": sum(1 for d in diffs if d > 1e-12),
        "max_abs_dose_diff_common": max(diffs) if diffs else math.nan,
        "t_open_on_common_rows": t_common,
        "n_common_fit": n_common,
    }


def main() -> None:  # pragma: no cover - needs the cache
    from wide28 import fit
    from wide51 import SPEC82

    from grimstrade.cache import cache_root

    root = cache_root()
    mkt, rf, daily = market(root)
    ur_open = load_open_ur(root)
    u_open, rows_open = w82_design(ur_open, mkt, rf, daily)
    _, t_open, n_open = fit(rows_open, u_open, SPEC82)
    res: dict[str, Any] = {
        "open_file": RTDS_UR_FILE,
        "open_vintages": len(set(ur_open.start.tolist())),
        "open_first_vintage": ur_open.first_day().isoformat(),
        "t_recorded": T_RECORDED,
        "n_recorded": N_RECORDED,
        "t_open": t_open,
        "n_open": n_open,
        "gap_open_vs_recorded": abs(t_open - T_RECORDED),
    }
    ur_rec = load_p8_ur(root)
    u_rec, rows_rec = w82_design(ur_rec, mkt, rf, daily)
    _, t_rerun, n_rerun = fit(rows_rec, u_rec, SPEC82)
    res.update(
        {
            "t_p8_rerun": t_rerun,
            "n_p8_rerun": n_rerun,
            "p8_rerun_gap": abs(t_rerun - T_RECORDED),
            "p8_rerun_reproduces_record": abs(t_rerun - T_RECORDED) < TOL and n_rerun == N_RECORDED,
            **compare(u_open, rows_open, u_rec, rows_rec),
        }
    )
    res["reproduced"] = bool(
        res["p8_rerun_reproduces_record"]
        and set(rows_open) == set(rows_rec)
        and res["gap_open_vs_recorded"] < TOL
    )
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "gate-power-cure-1.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


# rows this lane brings back (card step 1): none, W82 does not reproduce on the open copy
CURED: tuple[str, ...] = ()


def aggregates() -> dict[str, Any]:
    """Before / after over gate-power-custody's kept rows: before = its held list as the branch
    holds it, after = the same with `CURED` back in. Headline figures only."""
    import gpcustody_recompute as gc

    gp2_rows = gc.rows_of(RESULTS / "gate-power.json")
    gp3_rows = gc.rows_of(RESULTS / "gate-power-3.json")
    base = set(gc.P8_SLIP3) | set(gc.WITHDRAWN)

    def head(held: set[str]) -> dict[str, Any]:
        out_ = base | held
        a = gc.summary([g for g in gp2_rows if g["gid"] not in out_])
        b = gc.summary([g for g in gp2_rows + gp3_rows if g["gid"] not in out_])
        return {
            "held": sorted(held),
            "gp2_rows": a["n"],
            "gp2_median_r1": a["median"][2],
            "gp2_expected_r1": a["expected"][2],
            "all_rows": b["n"],
            "all_median_r1": b["median"][2],
            "all_expected_r1": b["expected"][2],
        }

    held = set(gc.HELD)
    return {"cured": list(CURED), "before": head(held), "after": head(held - set(CURED))}


if __name__ == "__main__":
    if "--aggregates" in sys.argv:
        print(json.dumps(aggregates(), indent=1))
    else:
        main()
