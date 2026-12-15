"""Lane gate-power-5: the R1-scale power columns with the cured rows W97 and W102 added.

Card: research/cards/gate-power-5.md (pushed before any number). power-floor-1's steps for W96's
open copy, unchanged, on held-rows-cure-4's open-copy designs (`<cache>/held-rows-cure-4/designs/
<id>.pkl`): 20,000 pooled draws (`powerfloor1.draws_row`), the synthetic floor c_syn
(`powerfloor1.syn_row`, 100,000 null draws), R1 figures (`gatepower4.r1_figures`). Then
power-floor-1's 73-row R1 aggregate and gate-power-4's per-row aggregate line (91 rows), before
and after the two rows. Post hoc: nothing re-scored, no verdict or count change.

    uv run --with openpyxl python -I research/lib/p8audit.py research/lib/gatepower5.py draws
    uv run --with openpyxl python -I research/lib/p8audit.py research/lib/gatepower5.py fine W97
    uv run --with openpyxl python -I research/lib/p8audit.py research/lib/gatepower5.py report
    # -> research/results/gate-power-5.json / .md

The pickles hold the designs, so no archive file and no P8 copy is opened; `--with openpyxl`
follows held-rows-cure-4's run note. Per-design outputs stay in `<cache>/gate-power-5/`.
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # one BLAS thread per worker (CPU cap)

import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
from collections.abc import Mapping, Sequence  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import powerfloor1 as pf  # noqa: E402
import powerscale1 as ps  # noqa: E402

RESULTS = HERE.parent / "results"
LANE = "gate-power-5"
CURED = ("W97", "W102")
SRC = "held-rows-cure-4"  # the lane whose open-copy designs and per-row rows are used
TARGETS = pf.TARGETS


# ------------------------------------------------------------------ pure pieces


def deciding_rows(rec: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """power-floor-1's deciding set from its recorded JSON: coarse rows that reproduced, with the
    fine-grid figures where `deciding_grid` says fine."""
    out = {}
    for g, v in rec["rows"].items():
        if not v["repro_ok"]:
            continue
        row = dict(v)
        if rec["deciding_grid"].get(g) == "fine":
            row.update({k: rec["fine"][g][k] for k in ("a_low", "b_low", "c_low")})
            row["grid"] = "fine"
        out[g] = row
    return out


def first_step(fig: Mapping[str, Any], target: float = 0.3) -> bool:
    """power-floor-1's rule: IR 0.30 inside the first coarse step on either reading."""
    return bool(fig["ir"][1] > target or ("dir_ir" in fig and fig["dir_ir"][1] > target))


def same_json(a: Any, b: Any) -> bool:
    """Equal after a JSON round trip (NaN equal to NaN)."""

    def dump(x: Any) -> str:
        return json.dumps(x, sort_keys=True, default=float)

    return dump(json.loads(dump(a))) == dump(json.loads(dump(b)))


def headline(agg: Mapping[str, Any]) -> dict[str, Any]:
    """The SUMMARY figures: rows, rule (c) median and expected passes at IR 0.30 and 0.15."""
    c30, c15 = agg["0.3"]["c"], agg["0.15"]["c"]
    return {"n": agg["n"], "median_0.3": c30["median"], "median_0.15": c15["median"],
            "expected_0.3": c30["expected"], "expected_0.15": c15["expected"],
            "ge50_0.3": c30["ge50"]}  # fmt: skip


def printed(h: Mapping[str, Any]) -> tuple[str, str, str]:
    """At SUMMARY's printed precision: median 0.1 point, expected passes 0.1."""
    return (f"{100 * h['median_0.3']:.1f}", f"{100 * h['median_0.15']:.1f}",
            f"{h['expected_0.3']:.1f}")  # fmt: skip


# ------------------------------------------------------------------ cache jobs


def design_info(gid: str) -> dict[str, Any]:
    d: dict[str, Any] = json.loads((RESULTS / f"{SRC}-power.json").read_text())["designs"][gid]
    return d


def recorded_bar_family(gid: str) -> list[float]:
    gates = json.loads((RESULTS / "gate-power.json").read_text())["gates"]
    seq = gates.values() if isinstance(gates, dict) else gates
    rec = next(g for g in seq if g["gid"] == gid)
    return [rec["bar_family"][2], rec["bar_family"][4]]  # r 1% and 4%


def _load_built(gid: str) -> tuple[Any, str]:  # pragma: no cover - needs the cache
    """Only held-rows-cure-4's open-copy pickles; any other id is refused."""
    import pickle

    if gid not in CURED:
        raise SystemExit(f"{gid}: not a row of this lane")
    f = pf.cache_dir().parent / SRC / "designs" / f"{gid}.pkl"
    return pickle.loads(f.read_bytes()), ""


def _years_of(gid: str) -> float:  # pragma: no cover - needs the cache
    import gatepower2 as gp2

    return float(gp2.years_of(design_info(gid)))


def _as_lane() -> None:  # pragma: no cover - needs the cache
    """powerfloor1's jobs pointed at this lane's cache and the two open-copy designs."""
    pf.LANE = LANE
    pf.load_built = _load_built
    pf.years_of = _years_of


def r1_row(gid: str) -> dict[str, Any] | None:  # pragma: no cover - needs the cache
    fw, fs = pf.cache_dir("pooled") / f"{gid}.npz", pf.cache_dir("syn") / f"{gid}.json"
    if not (fw.exists() and fs.exists()):
        return None
    z = np.load(fw)
    syn = json.loads(fs.read_text())
    tp = -z["t"]
    fig = pf.figures(tp, z["sharpe"], float(z["years"]), float(syn["c_syn"]))
    recd = recorded_bar_family(gid)
    rep = pf.repro_counts(tp, (3, 5))
    ok = all(pf.same_count(a, b) for a, b in zip(rep, recd, strict=True))
    d = design_info(gid)
    fig.update({"set": "cured", "years": float(z["years"]), "rows": d["n"], "M": d["M"],
                "syn": syn, "repro": rep, "recorded": recd, "repro_ok": ok,
                "grid": "coarse", "first_step": first_step(fig)})  # fmt: skip
    ff = pf.cache_dir("fine") / f"{gid}.npz"
    if ff.exists():
        zf = np.load(ff)
        tf = -zf["t"]
        null_ok = bool(np.allclose(tf[0], tp[0], rtol=1e-9, atol=0, equal_nan=True))
        gaps = [(r, pf.t_gap(tf[pf.R_FINE.index(r)], tp[ps.R_GRID.index(r)]))
                for r in pf.SHARED_R]  # fmt: skip
        fok = null_ok and all(g <= 1e-9 for _, g in gaps)
        ffig = pf.figures(tf, zf["sharpe"], float(zf["years"]), float(syn["c_syn"]))
        fig["fine"] = {"repro_ok": fok, "t_rel_gap": gaps,
                       **{f"{r}_low": ffig[f"{r}_low"] for r in "abc"}}  # fmt: skip
        if fok:
            fig.update({f"{r}_low": ffig[f"{r}_low"] for r in "abc"})
            fig["grid"] = "fine"
    return fig


def gp4_line() -> dict[str, Any]:  # pragma: no cover - reads results only
    """gate-power-4's per-row aggregate line: kept_prev() plus its six rows (recorded), then
    the same plus the two cured rows' open-copy rows (held-rows-cure-4)."""
    import gatepower4 as gp4

    rec = json.loads((RESULTS / "gate-power-4.json").read_text())
    prev = [*gp4.kept_prev(), *rec["gates"]]
    js = json.loads((RESULTS / f"{SRC}-power.json").read_text())["rows"]
    cured = [{**js[g]["open"], "gid": g} for g in CURED]
    before = gp4.aggregate(prev)
    return {"before": before, "after": gp4.aggregate([*prev, *cured]),
            "before_equals_recorded": same_json(before, rec["aggregate_with_gate_power_4"]),
            "ids_before": sorted(g["gid"] for g in prev)}  # fmt: skip


def report() -> dict[str, Any]:  # pragma: no cover - needs the cache
    _as_lane()
    rec = json.loads((RESULTS / "power-floor-1.json").read_text())
    before = deciding_rows(rec)
    agg_before = pf.aggregate_r1(before)
    ok_before = same_json(agg_before, rec["aggregates"]["all"])
    new = {g: r for g in CURED if (r := r1_row(g)) is not None}
    added = {g: v for g, v in new.items() if v["repro_ok"]}
    agg_after = pf.aggregate_r1({**before, **added})
    hb, ha = headline(agg_before), headline(agg_after)
    out = {
        "rows": new, "added": sorted(added), "missing": [g for g in CURED if g not in new],
        "r1": {"before": agg_before, "after": agg_after, "before_equals_recorded": ok_before,
               "headline_before": hb, "headline_after": ha,
               "printed_before": printed(hb), "printed_after": printed(ha),
               "summary_moves": printed(hb) != printed(ha)},
        "gate_power_4": gp4_line(),
    }  # fmt: skip
    (RESULTS / f"{LANE}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    (RESULTS / f"{LANE}.md").write_text(report_md(out))
    return out


def _p(v: float) -> str:
    return f"{100 * v:.1f}" if math.isfinite(v) else "-"


def report_md(out: Mapping[str, Any]) -> str:  # pragma: no cover - formatting
    r1, g4 = out["r1"], out["gate_power_4"]
    L = [
        "# gate-power-5: R1-scale power columns with the cured rows W97 and W102",
        "",
        "Lane `gate-power-5` (card `research/cards/gate-power-5.md`). Post hoc; no count change. "
        "Power in %, lower of the mean-t and direct-Sharpe readings, pooled per-year IR. "
        "(a) bar 3.209; (b) c_own (real null, 20,000 draws); (c) R1's value max(c_own, c_syn), "
        "c_syn from 100,000 synthetic null draws.",
        "",
        "## The two rows",
        "",
        "| Gate | rows | years | c_own | c_syn | R1 value | IR at r 1%: mean-t / direct | "
        "(a) 0.15 / 0.30 | (b) 0.15 / 0.30 | **(c) 0.15 / 0.30** | grid | repro (r 1%, 4%) |",
        "|---|---:|---:|---:|---:|---:|---|---|---|---|---|---|",
    ]
    for g, v in out["rows"].items():
        L.append(
            f"| {g} | {v['rows']} | {v['years']:.1f} | {v['c_own']:.2f} | {v['c_syn']:.2f} | "
            f"{v['c_r1']:.2f} | {v['ir'][3]:.2f} / {v['dir_ir'][3]:.2f} | "
            + " | ".join(f"{_p(v[f'{r}_low']['0.15'])} / {_p(v[f'{r}_low']['0.3'])}" for r in "abc")
            + f" | {v['grid']} | {v['repro']} = {v['recorded']}: "
            f"{'ok' if v['repro_ok'] else 'FAIL'} |"
        )
    L += [
        "",
        "## R1 aggregate (power-floor-1's deciding set), before and after",
        "",
        f"Before equals power-floor-1's recorded aggregate: {r1['before_equals_recorded']}.",
        "",
        "| | IR | rule | rows | rows >= 50% | median | expected passes |",
        "|---|---:|---|---:|---:|---:|---:|",
    ]
    for side in ("before", "after"):
        a = r1[side]
        for k in TARGETS:
            for r in "abc":
                x = a[k][r]
                L.append(f"| {side} | {k} | ({r}) | {a['n']} | {x['ge50']} | "
                         f"{_p(x['median'])} | {x['expected']:.2f} |")  # fmt: skip
    L += [
        "",
        f"- Floor binds (after): {len(r1['after']['floor_binds'])} of {r1['after']['n']}; "
        f"classes {r1['after']['classes']}.",
        f"- SUMMARY figures (median 0.30 / 0.15, expected passes 0.30): before "
        f"{' / '.join(r1['printed_before'])}, after {' / '.join(r1['printed_after'])}; "
        f"moves at printed precision: {r1['summary_moves']}.",
        "",
        "## gate-power-4's per-row aggregate line (per-row r scale; overstates pooled power)",
        "",
        f"Before equals gate-power-4's recorded line: {g4['before_equals_recorded']}.",
        "",
        "| | rows | median main-rule power at r 0 / 0.5 / 1 / 2 / 4% | expected passes "
        "r 0 / 0.5 / 1 / 2 / 4% | realistic / moderate / large only | size > 6% |",
        "|---|---:|---|---|---|---:|",
    ]
    for side in ("before", "after"):
        a = g4[side]
        cl = a["classes"]
        L.append(
            f"| {side} | {a['n']} | " + " / ".join(_p(m) for m in a["median"])
            + " | " + " / ".join(f"{e:.2f}" for e in a["expected"])
            + f" | {cl['realistic']} / {cl['moderate']} / {cl['large only']} | "
            f"{a['size_above_6']} |"
        )  # fmt: skip
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    _as_lane()
    if argv and argv[0] == "draws":
        pf.run_jobs([*((g, "w96") for g in CURED), *((g, "syn") for g in CURED)])
    elif argv and argv[0] == "fine":
        pf.run_jobs([(g, "fine") for g in argv[1:]])
    elif argv and argv[0] == "report":
        out = report()
        print(json.dumps({k: out[k] for k in ("added", "missing")}))
        print(report_md(out))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
