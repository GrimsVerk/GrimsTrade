"""p8-resource-2 reproduction check (research/p8-resource-2.md; card cards/p8-resource-2.md).

For W50 and W53-W56: the recorded gate t recomputed with the gates' own code from the inputs
their runs read (P8 copies for W50 and W53-W55, read here only for this reproduction under
GRIMSTRADE_P8_REPRODUCE; the Dallas Fed IHPD release files for W56), and what the open copy
gives. Statistics only: no raw row or value is printed.

    GRIMSTRADE_P8_REPRODUCE=W50,W53,W54,W55,W56 uv run python -I research/lib/p8resource2_check.py
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpcredit1 as cc  # noqa: E402
import hhcredit1 as h  # noqa: E402
import houseprice1 as hp  # noqa: E402
import p8resource2 as p8r2  # noqa: E402
from wide25 import excess  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
TOL = 1e-10

# Recorded gate numbers (research/gate-null.md rows and research/results/<name>.md).
RECORDED = {
    "W50": ("patent-surge", 0.39, 534),
    "W53": ("hh-credit", -2.71, 3114),
    "W54": ("corp-credit", -1.20, 3077),
    "W55": ("house-price", -1.37, 2500),
    "W56": ("house-value", -2.24, 2615),
}
# Recorded "Latest-vintage dose (2025-11-30), L = d - 2" cells (results/<name>.md; shown).
RECORDED_LATEST = {"W53": (-2.70, 3128), "W54": (-1.67, 3092), "W55": (-1.81, 3537)}


def compare(p8: Mapping[str, Mapping[int, float]], op: Mapping[str, Mapping[int, float]]) -> dict:
    """Value-level comparison of two {market: {quarter: value}} copies over the P8 copy's span
    per market: quarters in both, only in P8, only in the open copy, differing (> 1e-9), the
    largest absolute and relative gap (market and quarter), markets with any difference."""
    both = p8only = oponly = differ = 0
    mabs = mrel = 0.0
    at_abs = at_rel = "-"
    mk: set[str] = set()
    for c, s in p8.items():
        o = op.get(c, {})
        if not s:
            continue
        lo, hi = min(s), max(s)
        for q in range(lo, hi + 1):
            a, b = s.get(q), o.get(q)
            if a is None and b is None:
                continue
            if a is None:
                oponly += 1
                continue
            if b is None:
                p8only += 1
                continue
            both += 1
            g = abs(a - b)
            if g > 1e-9:
                differ += 1
                mk.add(c)
            if g > mabs:
                mabs, at_abs = g, f"{c} {h.qs(q)}"
            r = g / abs(a) if a else 0.0
            if r > mrel:
                mrel, at_rel = r, f"{c} {h.qs(q)}"
    return {
        "both": both,
        "p8only": p8only,
        "oponly": oponly,
        "differ": differ,
        "max_abs": mabs,
        "at_abs": at_abs,
        "max_rel": mrel,
        "at_rel": at_rel,
        "markets": len(mk),
    }


def latest_cell(series: Mapping[str, Mapping[int, float]], logs: bool) -> tuple[float, float, int]:
    """(b, t, rows) of the shown latest-vintage cell: one copy, L = d - 2, gate spec."""
    f: Callable[[Mapping[int, float]], Mapping[int, float]] = hp.logs if logs else dict
    dl = h.demean({c: h.dose_fixed(f(series.get(c, {})), 0, h.LAST_D) for c in h.MARKETS})
    rets, _ = h.load_rets(0)
    e = excess(rets)
    spec = h.Spec()
    return h.fit(h.base_rows(e, dl, spec), dl, spec)


def open_on_calendar(
    vint: Mapping[str, Mapping[str, Mapping[int, float]]],
    op: Mapping[str, Mapping[int, float]],
    first_d: int,
    first_vintage: str,
    logs: bool,
) -> h.Dose:
    """The gate's as-known dose with P8's values replaced by the open copy's: for d >= first_d
    the change ends at the last quarter of P8's vintage dated d's last day, before first_d at
    L = d - 3; a cell is kept only where that P8 vintage held both ends of the change (P8 gives
    the calendar and coverage only, the values are the open copy's). Isolates value revisions."""
    f: Callable[[Mapping[int, float]], Mapping[int, float]] = hp.logs if logs else dict
    x: dict[str, dict[int, float]] = {}
    for c in h.MARKETS:
        o = f(op.get(c, {}))
        first = vint[c].get(first_vintage, {})
        xs: dict[int, float] = {}
        for d in range(0, h.LAST_D + 1):
            if d >= first_d:
                s = vint[c].get(h.qend_date(d), {})
                last = max(s) if s else None
            else:
                s, last = first, d - h.FALLBACK_LAG
            v = None
            if last is not None and last in s and last - h.WINDOW in s:
                v = h.change(o, last)
            if v is not None:
                xs[d] = v
        x[c] = xs
    return h.demean(x)


def gate_bis(gate: str) -> dict:  # pragma: no cover - needs the cache
    """W53, W54, W55: the gate from P8's vintages, the latest-vintage cell from P8's 2025-11-30
    vintage and from the open BIS copy, and the value comparison of those two copies."""
    kind = {"W53": "hh", "W54": "corp", "W55": "hp"}[gate]
    if gate == "W53":
        vint = h.load_vintages()
        dose = h.demean(cc.doses(vint))
    elif gate == "W54":
        vint = cc.load_vintages(cc.P8V_DIR, cc.sid)
        dose = h.demean(cc.doses(vint))
    else:
        vint = cc.load_vintages(hp.P8V_DIR, hp.sid)
        dose = h.demean(hp.doses(vint))
    rets, _ = h.load_rets(0)
    spec = h.Spec()
    rows = h.base_rows(excess(rets), dose, spec)
    b, t, n = h.fit(rows, dose, spec)
    p8_latest = {c: vint[c].get(h.LATEST, {}) for c in h.MARKETS}
    op = p8r2.load_open(kind, h.MARKETS)
    logs = kind == "hp"
    first_d, first_v = (hp.FIRST_D, hp.FIRST_VINTAGE) if logs else (h.FIRST_D, h.FIRST_VINTAGE)
    dc = open_on_calendar(vint, op, first_d, first_v, logs)
    oc = h.fit(h.base_rows(excess(rets), dc, spec), dc, spec)
    lp = latest_cell(p8_latest, logs)
    lo = latest_cell(op, logs)
    nv = sum(len(v) for v in vint.values())
    cmp = compare(p8_latest, op)
    return {"t": t, "b": b, "n": n, "lp": lp, "lo": lo, "oc": oc, "cmp": cmp, "nv": nv}


def gate_w56() -> dict:  # pragma: no cover - needs the cache
    import houseval1 as hv

    rels = hv.load_releases()
    dose = h.demean(hv.doses(rels))
    rets, _ = h.load_rets(0)
    e = excess(hv.restrict(rets))
    spec = h.Spec(d0=hv.ROW_FIRST)
    rows = h.base_rows(e, dose, spec)
    b, t, n = h.fit(rows, dose, spec)
    return {"t": t, "b": b, "n": n, "releases": len(rels)}


def gate_w50() -> dict:  # pragma: no cover - needs the cache
    import patentgate1 as pg

    counts = pg.load_counts()
    dose = pg.demean(pg.growth(counts))
    spec = pg.Spec()
    rows = pg.base_rows(excess(pg.load_rets(0)), dose, spec)
    b, t, n = pg.fit(rows, dose, spec)
    return {"t": t, "b": b, "n": n}


def rounds_to(t: float, rec: float) -> bool:
    return f"{t:+.2f}" == f"{rec:+.2f}"


def g(v: float) -> str:
    return "nan" if math.isnan(v) else f"{v:+.12f}"


def main() -> None:  # pragma: no cover - needs the cache
    out = [
        f"# p8-resource-2 reproduction check, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Statistics only. t to 12 decimals; 'recorded' is the gate-null row (2 decimals).",
        "",
        "## Gates recomputed from the inputs their runs read",
        "",
        "| Gate | input read | t (this run) | rows | recorded t, rows | matches record |",
        "|---|---|---:|---:|---|---|",
    ]
    res: dict[str, dict] = {}
    for gate in ("W50", "W53", "W54", "W55", "W56"):
        if gate == "W50":
            r, src = gate_w50(), "P8 copies (reproduction flag)"
        elif gate == "W56":
            r, src = gate_w56(), "Dallas Fed IHPD release files (open)"
        else:
            r, src = gate_bis(gate), "P8 vintages (reproduction flag)"
        res[gate] = r
        _, rt, rn = RECORDED[gate]
        ok = rounds_to(r["t"], rt) and r["n"] == rn
        out.append(
            f"| {gate} `{RECORDED[gate][0]}` | {src} | {g(r['t'])} | {r['n']} | {rt:+.2f}, {rn} | "
            f"{'yes' if ok else 'NO'} |"
        )
    out += [
        "",
        "## Open BIS copy (W53-W55)",
        "",
        "Gate design with the open copy's values on the gate's own as-known calendar (P8's",
        "vintage end quarters; the open file is one current vintage, so this is not the gate):",
        "",
        "| Gate | gate t (P8 vintages), rows | open values on the calendar t, rows | gap t |",
        "|---|---|---|---:|",
    ]
    for gate in ("W53", "W54", "W55"):
        r = res[gate]
        _, to, no = r["oc"]
        out.append(f"| {gate} | {g(r['t'])}, {r['n']} | {g(to)}, {no} | {abs(to - r['t']):.3g} |")
    out += [
        "",
        "Latest-vintage cell (shown in each gate's results, not gating): one copy, L = d - 2.",
        "",
        "| Gate | recorded cell t, rows | P8 2025-11-30 t, rows | open BIS t, rows | gap t |",
        "|---|---|---|---|---:|",
    ]
    for gate in ("W53", "W54", "W55"):
        r = res[gate]
        (_, tp, np_), (_, to, no) = r["lp"], r["lo"]
        rt, rn = RECORDED_LATEST[gate]
        out.append(
            f"| {gate} | {rt:+.2f}, {rn} | {g(tp)}, {np_} | {g(to)}, {no} | {abs(to - tp):.3g} |"
        )
    out += [
        "",
        "Values, P8 2025-11-30 vintage against the open copy, over each market's P8 span:",
        "",
        "| Gate | series | quarters in both | P8 only | open only | differ (> 1e-9) | markets "
        "differing | max abs gap (where) | max rel gap (where) |",
        "|---|---|---:|---:|---:|---:|---:|---|---|",
    ]
    label = {"W53": "household credit, % GDP", "W54": "corporate credit, % GDP"}
    label["W55"] = "real residential property prices, 2010 = 100"
    for gate in ("W53", "W54", "W55"):
        c = res[gate]["cmp"]
        out.append(
            f"| {gate} | {label[gate]} | {c['both']} | {c['p8only']} | {c['oponly']} | "
            f"{c['differ']} | {c['markets']} | {c['max_abs']:.3g} ({c['at_abs']}) | "
            f"{c['max_rel']:.3g} ({c['at_rel']}) |"
        )
    out += [
        "",
        "P8 vintages read per gate (market-vintage pairs): "
        + ", ".join(f"{k} {res[k]['nv']}" for k in ("W53", "W54", "W55"))
        + f". W56 IHPD releases read: {res['W56']['releases']}.",
        "",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "p8-resource-2.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
