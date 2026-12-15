"""Lane held-rows-cure-4: cure check for held rows W97 and W102 on BEA's release-archive files.

Card: research/cards/held-rows-cure-4.md (pushed before any number). Each gate's own design
(through `heldrebuild3.design_w97` / `design_w102`, unchanged) is re-run with its two BEA inputs
read from three release-archive workbooks the CoS fetched by hand (values to the million):

1. NIPA 2026Q3 second estimate (2026-11-25), section 2, sheet T20405-A: W97's housing and total
   PCE, annual;
2. the same release, section 3, sheet T30905-Q: W102's gross government investment, quarterly;
3. Fixed Assets annual update of 2025-09-26, section 7, sheet FAAt701-A: W102's government net
   capital stock, yearend.

Cured if and only if the same row months come out and |t - t_recorded| < 1e-10.

    uv run --with openpyxl python -I research/lib/p8audit.py research/lib/heldcure4.py open
    # only if a row is not cured: one flagged look per gate, counts only
    GRIMSTRADE_P8_REPRODUCE=W97 uv run --with openpyxl python -I research/lib/p8audit.py \
        research/lib/heldcure4.py p8 W97
    # only for cured rows: power capture, draws, aggregates
    ... heldcure4.py design | draw <gid> b|d | report
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Iterable, Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

RESULTS = HERE.parent / "results"
LANE = "held-rows-cure-4"
BAR = 1e-10
DIR = "manual-2026-12-15/bea-histdata"  # under the cache root
GIDS = ("W97", "W102")
MILLIONS_TO_BILLIONS = 1000.0  # the P8 copies of the NIPA lines were in billions

# card, "The three files": local name, sha256, sheet (used in this order)
FILES = {
    1: ("NIPA_2026Q3_Second_November-25-2026_Section2all_xls.xlsx",
        "2c6816e9810aa272d81ded2291c9a0f17df23b3fd95b665fa9efb3b4067cc447", "T20405-A"),
    2: ("NIPA_2026Q3_Second_November-25-2026_Section3all_xls.xlsx",
        "86657cdb1cc48f172e910db529dade2cfa9a12bf50ac243f4d841ca573a6b46a", "T30905-Q"),
    3: ("FA_2024_AnnualUpdate_September-26-2025_Section7all_xls.xlsx",
        "e67f534560f111575d5314bab8fe4d62dd696c2e49f421eaa2fa73f25dea12ae", "FAAt701-A"),
}  # fmt: skip

# card, "Which row and vintage stands in": (file, line, label, BEA code, divisor)
LINES: dict[str, tuple[tuple[int, str, str, str, float], ...]] = {
    "W97": (
        (1, "50", "Housing", "DHSGRC", MILLIONS_TO_BILLIONS),
        (1, "1", "Personal consumption expenditures", "DPCERC", MILLIONS_TO_BILLIONS),
    ),
    "W102": (
        (2, "3", "Gross investment\\2\\", "A782RC", MILLIONS_TO_BILLIONS),
        (3, "1", "Government fixed assets \\1\\", "k1gtotl1es00", 1.0),
    ),
}


# ------------------------------------------------------------------ pure pieces


def line_series(rows: Iterable[Sequence[Any]], line: str, label: str, code: str) -> dict[str, int]:
    """One table line of a BEA section workbook sheet as {period label: whole millions}.

    The header row starts with 'Line' and carries the period labels from the fourth column on;
    a data row is (line number, label, BEA code, values...). The label and code must match;
    every value must be a whole number (cells marked '.....' or empty are skipped)."""
    periods: list[str] | None = None
    for r in rows:
        if not r:
            continue
        if r[0] == "Line":
            periods = [str(p) for p in r[3:]]
            continue
        if periods is None or str(r[0]).strip() != line:
            continue
        got_label, got_code = str(r[1]).strip(), str(r[2]).strip()
        if (got_label, got_code) != (label, code):
            raise ValueError(f"line {line}: {got_label!r} {got_code!r}, not {label!r} {code!r}")
        out: dict[str, int] = {}
        for p, v in zip(periods, r[3:], strict=False):
            if v is None or isinstance(v, str):
                continue
            if isinstance(v, bool) or not float(v).is_integer():
                raise ValueError(f"line {line} {p}: not a whole number of millions")
            out[p] = int(v)
        return out
    raise ValueError(f"line {line} not found")


def scaled(s: Mapping[str, int], divisor: float) -> dict[date, float]:
    """Period label -> first day of the period (the P8 CSVs' dating), value / divisor."""
    from heldrebuild3 import period_date

    return {period_date(p): v / divisor for p, v in s.items()}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def row_set(rows: Mapping[int, Any], dose: Mapping[int, float]) -> list[int]:
    return sorted(m for m in rows if m in dose)


def dose_diff(
    a: Mapping[int, float], b: Mapping[int, float], rows: Sequence[int]
) -> dict[str, Any]:
    d = [abs(a[m] - b[m]) for m in rows if m in a and m in b]
    return {
        "dose_differ": sum(1 for x in d if x > 1e-12),
        "dose_max_abs_diff": float(f"{max(d):.3g}") if d else None,
    }


# ------------------------------------------------------------------ inputs (need the cache)


def _root() -> Path:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    return cache_root()


def checked_file(n: int) -> Path:  # pragma: no cover - needs the files
    name, digest, _ = FILES[n]
    p = _root() / DIR / name
    if sha256(p) != digest:
        raise SystemExit(f"{name}: sha256 differs from the card's")
    return p


def archive_series(gid: str) -> list[dict[date, float]]:  # pragma: no cover - needs the files
    """The gate's two inputs from the archive files, dated and in the P8 copies' units.

    Needs openpyxl, which is not a project dependency (pyproject / uv.lock feed the runner):
    callers (this script, `wide59.main`, `wide61.main`) run with `uv run --with openpyxl`."""
    import openpyxl

    out = []
    for n, line, label, code, div in LINES[gid]:
        wb = openpyxl.load_workbook(checked_file(n), read_only=True, data_only=True)
        try:
            s = line_series(wb[FILES[n][2]].iter_rows(values_only=True), line, label, code)
        finally:
            wb.close()
        out.append(scaled(s, div))
    return out


def cure_design(gid: str, mkt: Any, daily: Any) -> Any:  # pragma: no cover - needs the files
    import heldrebuild3 as h3

    a, b = archive_series(gid)
    return (h3.design_w97 if gid == "W97" else h3.design_w102)(a, b, mkt, daily)


def recorded(gid: str) -> dict[str, Any]:
    import heldrebuild3 as h3

    return h3.recorded(gid)


# ------------------------------------------------------------------ cured rows: power (card, #589)

CURED = ("W97", "W102")  # same rows, t gap 0.0 (results/held-rows-cure-4-open.json)
SIGN = {"W97": -1, "W102": 1}  # the gates' predicted sides
SOURCE = {
    "W97": "open copy, held-rows-cure-4 (BEA release-archive files, NIPA 2026-11-25)",
    "W102": "open copy, held-rows-cure-4 (BEA release-archive files, NIPA 2026-11-25 / "
    "Fixed Assets 2025-09-26)",
}


def _as_lane(lane: str) -> Any:  # pragma: no cover - needs the cache
    """`heldrebuild3`'s capture / draw / load steps, pointed at `lane`'s cache folder."""
    import heldrebuild3 as h3

    h3.LANE = lane
    return h3


def power_design(gid: str) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """`heldrebuild3.power_design`'s steps on the archive files: `heldrebuild1.capture` (the
    dk_fit wrapper), then `gatepower2.build` unchanged."""
    import pickle

    import gatepower2 as gp2
    import heldrebuild1 as h1
    from wide59 import SHIFTS

    h3 = _as_lane(LANE)
    h1._block_network()
    mkt, daily = h3.market(_root())
    ds = cure_design(gid, mkt, daily)
    sign = SIGN[gid]
    calls = h1.capture(h1.Spec(gid, ds.rows, ds.dose, ds.spec, SHIFTS, sign, SOURCE[gid]))
    b = gp2.build(gid, calls[0], calls, sign)
    (h3.lane_cache("designs") / f"{gid}.pkl").write_bytes(pickle.dumps(b))
    return {
        "gid": gid, "source": SOURCE[gid], "sign": sign, "t": b.t_capture,
        "t_adapter": b.t_adapter, "n": b.n, "T": b.periods, "M": b.markets, "lags": b.lags,
        "K": len(b.shifts), "shifts": list(b.shifts), "n_eff": b.n_eff,
        "note": "; ".join([b.shift_note, *b.notes]).strip("; ") or "ok",
        "placebo_gap": b.placebo_check, "pmin": int(b.panel.d.min()),
        "pmax": int(b.panel.d.max()),
    }  # fmt: skip


def power_report() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Each cured row's figures against the recorded ones, and gate-power-2's aggregates: before
    = #589's after (#550's kept rows plus W96's open row), after = the same plus these rows."""
    import gpcustody_recompute as gc
    import heldrebuild1 as h1

    def figures(lane: str, gid: str, designs: Mapping[str, Any]) -> dict[str, Any]:
        h3 = _as_lane(lane)
        zb, zd = h3.load_draws(gid, "b"), h3.load_draws(gid, "d")
        if zb is None or zd is None:
            raise SystemExit(f"{lane} {gid}: draws incomplete")
        return dict(h1.row_figures(designs[gid], zb, zd))

    d96 = json.loads((RESULTS / "held-rows-rebuild-3-power.json").read_text())["designs"]
    w96 = figures("held-rows-rebuild-3", "W96", d96)
    designs = json.loads((RESULTS / f"{LANE}-power.json").read_text())["designs"]
    gp2_rows = gc.rows_of(RESULTS / "gate-power.json")
    gp3_rows = gc.rows_of(RESULTS / "gate-power-3.json")
    out_ = set(gc.P8_SLIP3) | set(gc.HELD) | set(gc.WITHDRAWN)
    kept2 = [g for g in gp2_rows if g["gid"] not in out_] + [w96]
    kept3 = [g for g in gp3_rows if g["gid"] not in out_]
    rec = {g["gid"]: g for g in gp2_rows}
    keys = ("t", "n", "K", "n_eff", "placebo_gap", "pmin", "pmax", "main_rule", "main", "d",
            "class", "r50", "r80", "ir")  # fmt: skip
    cured, rows = [], {}
    for gid in CURED:
        f = figures(LANE, gid, designs)
        rows[gid] = {
            "open": {k: f.get(k) for k in keys},
            "recorded": {k: rec[gid].get(k) for k in keys},
        }
        cured.append(f)
    return {
        "rows": rows,
        "gate_power_2": {"before": gc.summary(kept2), "after": gc.summary(kept2 + cured)},
        "all": {"before": gc.summary(kept2 + kept3), "after": gc.summary(kept2 + kept3 + cured)},
    }


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    import heldrebuild3 as h3
    from wide27 import ym

    mode = argv[0] if argv else ""
    root = _root()
    mkt, daily = h3.market(root)
    if mode == "open":
        for n in FILES:  # card order; refuses a file whose sha256 differs
            checked_file(n)
        out: dict[str, Any] = {"files": {FILES[n][0]: FILES[n][1] for n in FILES}}
        for gid in GIDS:
            ds = cure_design(gid, mkt, daily)
            r = h3._short(ds.run())
            rec = recorded(gid)
            rows = row_set(ds.rows, ds.dose)
            ref = h3.open_design(gid, mkt, daily)  # held-rows-rebuild-3's open run (rows = P8's)
            rows_ref = row_set(ref.rows, ref.dose)
            gap = abs(r["t"] - rec["t"])
            same_rows = rows == rows_ref and len(rows) == rec["n"] and r["n"] == rec["n"]
            r.update({
                "rows_first": ym(rows[0]), "rows_last": ym(rows[-1]),
                "t_recorded": rec["t"], "n_recorded": rec["n"], "gap": gap,
                "rows_equal_rebuild3_open": rows == rows_ref,
                "same_rows": same_rows, "cured": bool(same_rows and gap < BAR),
                "vs_rebuild3_open_dose": dose_diff(ds.dose, ref.dose, rows),
            })  # fmt: skip
            out[gid] = r
            print(gid, r)
        (RESULTS / f"{LANE}-open.json").write_text(json.dumps(out, indent=1) + "\n")
        return
    if mode == "p8":
        gid = argv[1]
        from wide28 import fit

        ds8, ds = h3.p8_design(gid, mkt, daily), cure_design(gid, mkt, daily)
        t8 = fit(ds8.rows, ds8.dose, ds8.spec)[1]
        rerun_gap = abs(t8 - recorded(gid)["t"])
        if rerun_gap >= BAR:
            raise SystemExit(f"{gid}: P8 re-run does not reproduce the recorded t")
        rows8, rows = row_set(ds8.rows, ds8.dose), row_set(ds.rows, ds.dose)
        res = {
            "rerun_reproduces_recorded": True,
            "rows_equal": rows8 == rows,
            **dose_diff(ds.dose, ds8.dose, rows),
        }
        print(gid, res)
        p = RESULTS / f"{LANE}-p8.json"
        allres = json.loads(p.read_text()) if p.exists() else {}
        allres[gid] = res
        p.write_text(json.dumps(allres, indent=1, sort_keys=True) + "\n")
        return
    if mode == "design":
        p = RESULTS / f"{LANE}-power.json"
        res = {"designs": {gid: power_design(gid) for gid in CURED}}
        p.write_text(json.dumps(res, indent=1) + "\n")
        print(json.dumps(res["designs"], indent=1))
        return
    if mode == "draw":
        _as_lane(LANE).draw(argv[1], argv[2])
        return
    if mode == "report":
        p = RESULTS / f"{LANE}-power.json"
        res = {"designs": json.loads(p.read_text())["designs"], **power_report()}
        p.write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(json.dumps({k: v for k, v in res.items() if k != "designs"}, indent=1, default=float))
        return
    raise SystemExit("usage: heldcure4.py open | p8 <gid> | design | draw <gid> b|d | report")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
