"""Lane held-rows-p8look-1: why W97's and W102's P8 copies differ from BEA's current table.

Card: research/cards/held-rows-p8look-1.md (pushed before any P8 value was read). Diagnosis
only: each gate's P8 copy is compared value by value with bea-fetch-1's cached BEA table over the
periods that feed the gate's dose. No gate statistic (no fit, t or rank) is computed. Only
summary statistics leave the script (counts, largest differences, ratios, decimal places, dates);
no P8 value is printed or stored.

    GRIMSTRADE_P8_REPRODUCE=W97 uv run python -I research/lib/p8audit.py \
        research/lib/heldp8look1.py W97
    GRIMSTRADE_P8_REPRODUCE=W102 uv run python -I research/lib/p8audit.py \
        research/lib/heldp8look1.py W102
"""

from __future__ import annotations

import csv
import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

RESULTS = HERE.parent / "results"
LANE = "held-rows-p8look-1"
EQ = 1e-9  # equal values

# ------------------------------------------------------------------ pure pieces


def decimals(text: str) -> int:
    """Decimal places written in a number's text ('1,234.50' -> 2, '17' -> 0)."""
    s = text.replace(",", "").strip()
    return len(s.split(".", 1)[1]) if "." in s else 0


def parse_csv_text(text: str) -> dict[date, tuple[float, int]]:
    """A P8 graph CSV (header, then date,value) as {date: (value, decimal places)}; the same rows
    `wide58.parse_p8_csv` keeps."""
    out: dict[date, tuple[float, int]] = {}
    for r in csv.reader(text.splitlines()[1:]):
        if len(r) == 2 and r[1] not in ("", "."):
            out[date.fromisoformat(r[0])] = (float(r[1]), decimals(r[1]))
    return out


def decade(k: Any) -> str:
    y = k.year if isinstance(k, date) else int(k)
    return f"{y // 10 * 10}s"


def compare(
    copy: Mapping[Any, tuple[float, int]],
    bea: Mapping[Any, tuple[float, int]],
    keys: Sequence[Any],
    scale: float = 1.0,
) -> dict[str, Any]:
    """Copy against BEA (BEA x `scale`) on `keys`: counts, largest differences, rounding test,
    ratios and differing count by decade. Summary statistics only."""
    ks = [k for k in keys if k in copy and k in bea]
    missing = [k for k in keys if k not in copy or k not in bea]
    diff, beyond, ratios = [], [], []
    by_dec: dict[str, int] = {}
    by_dec_beyond: dict[str, int] = {}
    dc = sorted({copy[k][1] for k in ks})
    db = sorted({bea[k][1] for k in ks})
    rounded_eq = 0  # the copy rounded to BEA's own decimals (in BEA's units) equals BEA
    for k in ks:
        c, dcp = copy[k]
        b, dbe = bea[k]
        if abs(round(c / scale, dbe) - b) <= EQ * max(1.0, abs(b)):
            rounded_eq += 1
        b *= scale
        d = c - b
        if b:
            ratios.append(c / b)
        if abs(d) <= EQ * max(1.0, abs(b)):
            continue
        diff.append((k, d, abs(d) / abs(b) if b else math.inf))
        by_dec[decade(k)] = by_dec.get(decade(k), 0) + 1
        # half a unit of the coarser side's last decimal (BEA's unit scaled into copy units)
        unit = max(10.0**-dcp, 10.0**-dbe * scale)
        if abs(d) > 0.5 * unit + 1e-9:
            beyond.append(k)
            by_dec_beyond[decade(k)] = by_dec_beyond.get(decade(k), 0) + 1

    def lab(k: Any) -> str:
        return k.isoformat() if isinstance(k, date) else str(k)

    return {
        "compared": len(ks),
        "missing": len(missing),
        "equal": len(ks) - len(diff),
        "differ": len(diff),
        "max_abs_diff": max((abs(d) for _, d, _ in diff), default=0.0),
        "max_rel_diff": max((r for _, _, r in diff), default=0.0),
        "first_differ": lab(diff[0][0]) if diff else None,
        "last_differ": lab(diff[-1][0]) if diff else None,
        "copy_above": sum(1 for _, d, _ in diff if d > 0),
        "copy_decimals": dc,
        "bea_decimals": db,
        "beyond_half_unit": len(beyond),
        "copy_rounded_equals_bea": rounded_eq,
        "first_beyond": lab(beyond[0]) if beyond else None,
        "last_beyond": lab(beyond[-1]) if beyond else None,
        "ratio_median": statistics.median(ratios) if ratios else None,
        "ratio_min": min(ratios) if ratios else None,
        "ratio_max": max(ratios) if ratios else None,
        "differ_by_decade": by_dec,
        "beyond_by_decade": by_dec_beyond,
    }


def classify(st: Mapping[str, Any]) -> str:
    """The card's decision rule for one series, on `compare`'s statistics (the aggregation and
    stale readings also need the extra checks; this gives the first-pass label)."""
    if st["differ"] == 0:
        return "identical"
    lo, hi = st["ratio_min"], st["ratio_max"]
    if lo is not None and hi is not None and hi - lo < 1e-6 and abs(st["ratio_median"] - 1) > 1e-6:
        return "scale"
    if st["beyond_half_unit"] == 0:
        return "rounding"
    return "beyond rounding"


# ------------------------------------------------------------------ inputs (need the cache)


def bea_line(stem: str, line: str) -> tuple[str, dict[str, tuple[float, int]]]:  # pragma: no cover
    """One line of a cached BEA table as (label, {period: (value, decimal places)})."""
    import beafetch1
    from heldrebuild3 import BEA, _root

    t = beafetch1.table_of((_root() / BEA / f"{stem}.json").read_bytes())
    ps = beafetch1.periods(t)
    nh = beafetch1._int_or_none(t.get("Number_Of_Header_Rows")) or 1
    for r in t["Data_Rows"][nh:]:
        if len(r) >= 3 and r[0]["CV"].strip() == line:
            out = {}
            for p, c in zip(ps, r[2:], strict=True):
                v = beafetch1.number(c["CV"])
                if v is not None:
                    out[p] = (v, decimals(c["CV"]))
            return r[1]["CV"].strip(), out
    raise KeyError(f"{stem} line {line}")


def bea_all(stem: str) -> dict[str, dict[str, tuple[float, int]]]:  # pragma: no cover - cache
    import beafetch1
    from heldrebuild3 import BEA, _root

    t = beafetch1.table_of((_root() / BEA / f"{stem}.json").read_bytes())
    return {ln: bea_line(stem, ln)[1] for ln, _, _, _ in beafetch1.lines(t) if ln}


def dated(s: Mapping[str, tuple[float, int]]) -> dict[date, tuple[float, int]]:
    from heldrebuild3 import period_date

    return {period_date(p): v for p, v in s.items()}


def best_line(copy: Mapping[date, tuple[float, int]], stem: str, keys: Sequence[date],
              scale: float = 1.0) -> dict[str, Any]:  # fmt: skip  # pragma: no cover
    """The line of BEA table `stem` with the most points within half a unit of the copy."""
    best: dict[str, Any] = {}
    for ln, s in bea_all(stem).items():
        st = compare(copy, dated(s), keys, scale)
        if st["compared"] == 0:
            continue
        ok = st["compared"] - st["beyond_half_unit"]
        if not best or ok > best["within_half_unit"]:
            best = {"line": ln, "within_half_unit": ok, "compared": st["compared"],
                    "equal": st["equal"]}  # fmt: skip
    return best


def quarterly_mean(q: Mapping[str, tuple[float, int]]) -> dict[str, tuple[float, int]]:
    """Annual mean of four quarterly values (years with all four), BEA's decimals kept."""
    ys: dict[str, list[tuple[float, int]]] = {}
    for p, v in q.items():
        ys.setdefault(p.split("Q")[0], []).append(v)
    return {
        y: (sum(x for x, _ in v) / 4, max(d for _, d in v)) for y, v in ys.items() if len(v) == 4
    }


# ------------------------------------------------------------------ the two gates


def w97() -> dict[str, Any]:  # pragma: no cover - P8, flagged
    import p8sub
    import wide59
    from heldrebuild3 import _root

    root = _root()
    copies = [parse_csv_text(p8sub.read_copy(root, f"{wide59.P8}/{s}.csv"))
              for s in ("BEA DHSGRC annual", "BEA DPCERC annual")]  # fmt: skip
    # the years feeding rows 1947-01 .. 2025-08 (wide59.shelter_dose: lag month 6)
    years = sorted({(m - 6 + 1) // 12 - 1 for m in range(wide59.ROWS97[0], wide59.ROWS97[1] + 1)})
    keys = [date(y, 1, 1) for y in years]
    out: dict[str, Any] = {"gate": "W97", "years": [years[0], years[-1], len(years)]}
    names = ("housing", "pce")
    lines = (("nipa-2.4.5-a", "50"), ("nipa-2.4.5-a", "1"))
    qlines = (("nipa-2.4.5-q", "50"), ("nipa-2.4.5-q", "1"))
    for nm, c, (stem, ln), (qs, ql) in zip(names, copies, lines, qlines, strict=True):
        lab, s = bea_line(stem, ln)
        st = compare(c, dated(s), keys)
        st.update(label=lab, bea=f"{stem} line {ln}", diagnosis=classify(st))
        st["whole_overlap"] = compare(c, dated(s), sorted(c))
        st["copy_span"] = [min(c).year, max(c).year, len(c)]
        _, qv = bea_line(qs, ql)
        qm = quarterly_mean(qv)
        qkeys = [k for k in keys if str(k.year) in qm]
        st["vs_quarterly_mean"] = compare(c, dated(qm), qkeys)
        st["best_line_2.4.5_annual"] = best_line(c, "nipa-2.4.5-a", keys)
        out[nm] = st
    # the share the dose takes the log of: copy vs BEA, largest |ln| gap and its year
    hc, pc = copies
    _, hb = bea_line(*lines[0])
    _, pb = bea_line(*lines[1])
    gaps = []
    for k in keys:
        y = str(k.year)
        if k in hc and k in pc and y in hb and y in pb:
            gaps.append(
                (abs(math.log(hc[k][0] / pc[k][0]) - math.log(hb[y][0] / pb[y][0])), k.year)
            )
    out["ln_share_gap"] = {"max": max(gaps)[0], "year_of_max": max(gaps)[1],
                           "n_above_1e-12": sum(1 for g, _ in gaps if g > 1e-12)}  # fmt: skip
    return out


def w102() -> dict[str, Any]:  # pragma: no cover - P8, flagged
    import wide61
    from heldrebuild3 import STOCK_SCALE, _root
    from snaps import p8_guard, p8path

    root = _root()
    names = ("BEA A782RC quarterly", "BEA government net capital stock annual")
    gi, kg = [parse_csv_text(p8_guard(root / p8path(f"{wide61.P8}/{s}.csv"),
                                      reader="wide61").read_text()) for s in names]  # fmt: skip
    # quarters q* and stock years feeding rows 1956-05 .. 2025-08 (wide61.quarter_dose, stock)
    giq = {wide61.qi(d.year, (d.month - 1) // 3 + 1): d for d in gi}
    kgy = {d.year for d in kg}
    qs = sorted(j for j in giq if (j // 4 - 1) in kgy)
    used_q: set[int] = set()
    for m in range(wide61.ROWS102[0], wide61.ROWS102[1] + 1):
        j = wide61.latest_usable(qs, m, True)
        if j is not None:
            used_q.add(j)
    qkeys = sorted(giq[j] for j in used_q)
    ykeys = sorted(date(j // 4 - 1, 1, 1) for j in used_q)
    ykeys = sorted(set(ykeys))
    out: dict[str, Any] = {"gate": "W102", "quarters": [qkeys[0].isoformat(), qkeys[-1].isoformat(),
                                                         len(qkeys)],
                           "stock_years": [ykeys[0].year, ykeys[-1].year, len(ykeys)]}  # fmt: skip
    for nm, c, stem, ln, keys, sc in (
        ("investment", gi, "nipa-3.9.5-q", "3", qkeys, 1.0),
        ("stock", kg, "fa-7.1-a", "1", ykeys, STOCK_SCALE),
    ):
        lab, s = bea_line(stem, ln)
        st = compare(c, dated(s), keys, sc)
        st.update(label=lab, bea=f"{stem} line {ln}", scale=sc, diagnosis=classify(st))
        st["whole_overlap"] = compare(c, dated(s), sorted(c), sc)
        st["copy_span"] = [min(c).isoformat(), max(c).isoformat(), len(c)]
        st["best_line"] = best_line(c, stem, keys, sc)
        out[nm] = st
    return out


def sig3(x: Any) -> Any:
    """Every float in a result rounded to 3 significant figures (lead's call on #603: no single
    P8 point can be rebuilt from a stored extreme, ratio or difference); ints, strings and None
    unchanged."""
    if isinstance(x, dict):
        return {k: sig3(v) for k, v in x.items()}
    if isinstance(x, list):
        return [sig3(v) for v in x]
    if isinstance(x, float) and math.isfinite(x) and x != 0.0:
        return float(f"{x:.3g}")
    return x


def write(gid: str, res: Mapping[str, Any]) -> None:  # pragma: no cover - writes results
    """The output step: the gate's statistics, rounded by `sig3`, into the results file."""
    p = RESULTS / f"{LANE}.json"
    allr = json.loads(p.read_text()) if p.exists() else {}
    allr[gid] = sig3(dict(res))
    p.write_text(json.dumps(allr, indent=1, sort_keys=True) + "\n")


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache and the flag
    """`W97` / `W102`: the flagged comparison (P8 read). `render`: re-write the stored results
    through the output step (`sig3`) without reading any P8 copy."""
    gid = argv[0] if argv else ""
    if gid == "render":
        p = RESULTS / f"{LANE}.json"
        for g, res in json.loads(p.read_text()).items():
            write(g, res)
        return
    if gid not in ("W97", "W102"):
        raise SystemExit("usage: heldp8look1.py W97 | W102 | render")
    write(gid, w97() if gid == "W97" else w102())
    print(json.dumps(json.loads((RESULTS / f"{LANE}.json").read_text())[gid], indent=1))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
