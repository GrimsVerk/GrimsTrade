"""Lane tally-joint-2: compare the original J3s8 numbers (tally-joint-1, W41n mirror side), the
existing code path (A, fixed) and the independent implementation (B) (research/cards/
tally-joint-2.md). The B readings use only `tallyjoint2_indep`'s fresh rule (d) and tally on
stored per-draw summaries; the A readings use tally-joint-1's report code. Run through
`tallyjoint2.py report`.
"""

from __future__ import annotations

import json
import math
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tallyjoint2 as tj2  # noqa: E402
import tallyjoint2_indep as ind  # noqa: E402

QUART = ("W53", "W54", "W55", "W56", "W59")
JST = ("W38", "W39", "W41n")
R1 = (0.0, 0.0025, 0.005, 0.01, 0.02, 0.04)  # the own runs' grid
NEED = {"W57": 1, "W50": 1}
# predicted sign of b and record t, from research/gate-null.md (W38: cards/jst-gates-1.md)
RECORD = {"W38": (-1, -1.88), "W39": (-1, 0.17), "W41n": (-1, -1.27), "W53": (-1, -2.71),
          "W54": (-1, -1.20), "W55": (-1, -1.37), "W56": (-1, -2.24), "W59": (-1, -0.23),
          "W57": (-1, 1.91), "W50": (+1, 0.39)}  # fmt: skip
SHOW = (0.0, 0.005, 0.01, 0.02)


def need(n: str) -> int:
    return NEED.get(n, 2)


def fresh_d(z: dict[str, np.ndarray], n: str) -> np.ndarray:
    """Fresh rule (d) on an adapter's stored summary: the adapters put every gate's predicted
    side on the negative side (checked in the side table), so side -1 here."""
    return ind.rule_d_of(z, -1, need(n))


def readings(pq: dict[str, np.ndarray], pj: dict[str, np.ndarray],
             po: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:  # fmt: skip
    """Every J3s8 reading of tally-joint-1, fresh. pq, pj: (R, N) booleans on the joint draws;
    po: own-run booleans (W38, W39, W57 on R1; W50 on R_GRID)."""
    g2 = ind.R_GRID
    f5 = ind.to_fine(ind.all_fail_share([pq[n] for n in QUART]), g2)
    f5i = ind.to_fine(np.prod([ind.fail_rate(pq[n]) for n in QUART], axis=0), g2)
    fj = ind.to_fine(ind.all_fail_share([pj["W38"], pj["W39"]]), g2)
    fj3 = ind.to_fine(ind.all_fail_share([pj[n] for n in JST]), g2)
    fji = ind.to_fine(ind.fail_rate(pj["W38"]) * ind.fail_rate(pj["W39"]), g2)
    q = {n: ind.to_fine(ind.fail_rate(v), g2 if n == "W50" else R1) for n, v in po.items()}
    cv = {
        "main": f5 * fj * q["W57"],
        "five joint, W38 / W39 own runs independent": f5 * q["W38"] * q["W39"] * q["W57"],
        "S1: W57 bounded with the five": np.minimum(f5, q["W57"]) * fj,
        "reference: all eight independent (J3 marginals)": f5i * fji * q["W57"],
        "the five alone, joint": f5,
        "the five alone, independent": f5i,
        "W38 / W39, joint": fj,
        "side (post hoc set): without W41, W41n in the JST draw, W50 independent":
            f5 * fj3 * q["W57"] * q["W50"],
    }  # fmt: skip
    fi = [ind.FINE.index(r) for r in SHOW]
    return {k: {"F": [float(f[i]) for i in fi], "r90": ind.first_under(f, 0.10),
                "r95": ind.first_under(f, 0.05)} for k, f in cv.items()}  # fmt: skip


def pct(r: float) -> str:
    return "> 4%" if math.isinf(r) else f"{100 * r:.2f}%"


def main() -> None:  # pragma: no cover - needs the cache
    import hhcredit1 as hc
    import tally1 as t1
    import tally2 as t2
    import tally3 as t3
    import tallyjoint1 as tj

    root = hc.cache()
    old_dir = root / "tally-joint-1"
    a = tj2.load_npz(tj2.cache("codepath"), "W41n-J3s8")
    b = tj2.load_npz(tj2.cache("indep"), "W41n-J3s8")
    o = tj2.load_npz(old_dir, "W41n-J3s8")
    own_new = tj2.load_npz(root / "tally-6", "W41n-PS")
    own_old = tj2.load_npz(root / "tally-3", "W41n-PS")
    n = a["t"].shape[1]
    js: dict[str, Any] = {"n": n}
    L = [f"# tally-joint-2: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-joint-2.md`. W41n's J3s8 joint draws (tally-joint-1's "
         "fallback variant) on the correct side: the original (tally-joint-1, mirror side), "
         "A (tally-joint-1's code after tally-6's fix, same seeds) and B (independent "
         "implementation, `research/lib/tallyjoint2_indep.py`). Descriptive, post hoc.",
         ""]  # fmt: skip

    # --- 1. same draws
    gap_dose = float(b["dose_gap"].max())
    nan_same = bool(b["dose_nan_same"].all())
    ab = {k: float(np.nanmax(np.abs(a[k] - b[k]))) for k in ("b", "t", "s95")}
    ab_int = {k: int((a[k] != b[k]).sum()) for k in ("rS", "rI")}
    s95_nan = bool(np.array_equal(np.isnan(a["s95"]), np.isnan(b["s95"])))
    ab["betas"] = float(np.max(np.abs(a["betas"] - b["betas"])))
    ab["sd_w"] = float(np.max(np.abs(a["sd_w"] - b["sd_d"])))
    ao = {"t0_negated": float(np.max(np.abs(a["t"][0] + o["t"][0]))),
          "sd_w": float(np.max(np.abs(a["sd_w"] - o["sd_w"]))),
          "betas": float(np.max(np.abs(a["betas"] - o["betas"])))}  # fmt: skip
    pa = t2.rule_d(a, 2)  # A's own rule code
    pb = ind.rule_d_of(b, ind.SIDE_W41N, 2)  # B on the gate's own side
    po_ = t2.rule_d(o, 2)
    dis = int((pa != pb).sum())
    js["same"] = {"dose_gap": gap_dose, "nan_same": nan_same, "A_vs_B": ab, "A_vs_B_int": ab_int,
                  "s95_nan_same": s95_nan, "A_vs_orig": ao, "bool_disagree": dis}  # fmt: skip
    L += ["## 1. Same draws, three ways", "",
          "| Comparison | quantity | largest gap / count |", "|---|---|---:|",
          f"| B's rebuilt outer dose vs A's (40 batches) | max abs gap; NaN pattern same | "
          f"{gap_dose:.1e}; {'yes' if nan_same else 'NO'} |",
          f"| B vs A | b, t (all r, all draws) | {ab['b']:.1e}, {ab['t']:.1e} |",
          f"| B vs A | planted slopes, residual SD of the drawn dose | {ab['betas']:.1e}, "
          f"{ab['sd_w']:.1e} |",
          f"| B vs A | shifted rank, IAAFT rank: cells differing | {ab_int['rS']}, "
          f"{ab_int['rI']} |",
          f"| B vs A | nested S 95% abs t (where computed); computed in the same cells | "
          f"{ab['s95']:.1e}; {'yes' if s95_nan else 'NO'} |",
          f"| B vs A | rule (d) booleans differing (of {pa.size:,}) | {dis} |",
          f"| A vs original | t at r 0: max abs(A + original) | {ao['t0_negated']:.1e} |",
          f"| A vs original | residual SD of the drawn dose, planted slopes | {ao['sd_w']:.1e}, "
          f"{ao['betas']:.1e} |", ""]  # fmt: skip

    # --- 2. side table (independent of the adapters' flip code)
    L += ["## 2. Side check of every gate in the readings", "",
          "Each loaded adapter's real t must equal -(predicted sign) x (record t): the "
          "adapters put the predicted side on the negative side, where the fitter plants.", "",
          "| Gate | predicted b | record t | expected adapter t | loaded adapter t | ok |",
          "|---|---|---:|---:|---:|---|"]  # fmt: skip
    real: dict[str, float] = {}
    for k in ("Q", "J"):
        cl = tj.Cluster(k)
        for nm in cl.names:
            real[nm] = float(cl.designs[nm].real_t)
    real["W57"] = float(t1.load("W57").real_t)
    real["W50"] = float(t3.load("W50").design.real_t)
    side_ok = True
    for nm, (s, rt) in RECORD.items():
        ex = -s * rt
        ok = abs(real[nm] - ex) < 0.006
        side_ok &= ok
        L.append(f"| {nm} | {'< 0' if s < 0 else '> 0'} | {rt:+.2f} | {ex:+.2f} | "
                 f"{real[nm]:+.3f} | {'yes' if ok else 'NO'} |")  # fmt: skip
    js["side"] = {"ok": side_ok, "real": real}
    L.append("")

    # --- 3. W41n's J3s8 power, three ways, and its own run
    L += ["## 3. W41n rule (d) power (%), J3s8 joint draws", "",
          "| Draws | " + " | ".join(f"r {100 * r:g}%" for r in ind.R_GRID) + " |",
          "|---|" + "---:|" * len(ind.R_GRID)]  # fmt: skip
    for lab, p in (("original (mirror side)", po_), ("A (code path, fixed)", pa),
                   ("B (independent)", pb)):  # fmt: skip
        L.append(f"| {lab} | " + " | ".join(f"{100 * x:.1f}" for x in p.mean(axis=1)) + " |")
        js[f"power {lab}"] = (100 * p.mean(axis=1)).tolist()
    for lab, z in (("own PS run, mirror (tally-3)", own_old), ("own PS run, correct (tally-6)",
                                                                own_new)):  # fmt: skip
        p = ind.rule_d_of(z, -1, 2)
        L.append(f"| {lab} | " + " | ".join(f"{100 * x:.1f}" for x in p.mean(axis=1)) + " |")
        js[f"power {lab}"] = (100 * p.mean(axis=1)).tolist()
    i1 = ind.R_GRID.index(0.01)
    d1 = 100 * (pb[i1].mean() - po_[i1].mean())
    disc = float(np.sum(pb[i1] & ~po_[i1]) + np.sum(~pb[i1] & po_[i1]))
    se1 = 100 * math.sqrt(max(disc - n * (d1 / 100) ** 2, 0.0)) / n
    zb = []
    for r in R1:
        x, y = pb[ind.R_GRID.index(r)].mean(), ind.rule_d_of(own_new, -1, 2)[
            ind.R_GRID.index(r)].mean()  # fmt: skip
        se = math.sqrt(x * (1 - x) / n + y * (1 - y) / own_new["t"].shape[1])
        zb.append((x - y) / se if se > 0 else 0.0)
    js["paired_r1"] = [d1, se1]
    js["check_b_W41n_z"] = zb
    L += ["", f"Correct minus mirror side at r 1% (same draws): {d1:+.1f} points (paired MC SE "
          f"{se1:.1f}). Check (b) row of W41n on the correct side (B against the corrected own "
          "run), z at r " + ", ".join(f"{100 * r:g}%" for r in R1) + ": "
          + ", ".join(f"{z:+.1f}" for z in zb) + ".", ""]  # fmt: skip

    # --- 4. readings: original, A, B
    stored = json.loads((tj.RESULTS / "tally-joint-1.json").read_text())["J3s8"]["readings"]
    ra = tj2.report_path()["readings"]
    cj = {nm: tj.load_joint(nm, "J3s8") for nm in (*QUART, "W38", "W39")}
    pq = {nm: fresh_d(cj[nm], nm) for nm in QUART}
    pj = {"W38": fresh_d(cj["W38"], "W38"), "W39": fresh_d(cj["W39"], "W39"), "W41n": pb}
    own = {"W38": tj2.load_npz(root / "tally-1", "W38-PS"),
           "W39": tj2.load_npz(root / "panel-power-1", "W39-PS"),
           "W57": tj2.load_npz(root / "tally-1", "W57-PS"),
           "W50": tj2.load_npz(root / "tally-6", "W50-PS")}  # fmt: skip
    po = {nm: fresh_d(z, nm) for nm, z in own.items()}
    rb = readings(pq, pj, po)
    # B with W41n's ORIGINAL mirror draws and W50's mirror own run: reproduces the original?
    pj_m = {**pj, "W41n": po_}
    po_m = {**po, "W50": fresh_d(tj2.load_npz(root / "tally-3", "W50-PS"), "W50")}
    rbm = readings(pq, pj_m, po_m)
    js["readings"] = {"original": stored, "A": ra, "B": rb, "B on the original draws": rbm}
    L += ["## 4. J3s8 readings: original, A, B (r90 / r95)", "",
          "| Reading | original | B on the original draws | A | **B** | r95 change |",
          "|---|---|---|---|---|---:|"]  # fmt: skip
    for k in stored:
        so, sa, sb, sm = stored[k], ra[k], rb[k], rbm[k]
        ch = sb["r95"] / so["r95"] - 1 if math.isfinite(sb["r95"]) else math.nan
        L.append(f"| {k} | {pct(so['r90'])} / {pct(so['r95'])} | {pct(sm['r90'])} / "
                 f"{pct(sm['r95'])} | {pct(sa['r90'])} / {pct(sa['r95'])} | "
                 f"**{pct(sb['r90'])} / {pct(sb['r95'])}** | {100 * ch:+.1f}% |")  # fmt: skip
    L += ["", "F at r 0 / 0.5 / 1 / 2%, side reading: original "
          + " / ".join(f"{x:.4f}" for x in stored[SIDE]["F"]) + "; B "
          + " / ".join(f"{x:.4f}" for x in rb[SIDE]["F"]) + ".", ""]  # fmt: skip
    jf = {lab: ind.all_fail_share([p["W38"], p["W39"], p["W41n"]]).tolist()
          for lab, p in (("original", pj_m), ("B", pj))}  # fmt: skip
    js["W38 / W39 / W41n joint"] = jf
    L += ["W38 / W39 / W41n all fail, joint (r grid " + ", ".join(f"{100 * r:g}%" for r in
          ind.R_GRID) + "): original " + " / ".join(f"{x:.3f}" for x in jf["original"])
          + "; B " + " / ".join(f"{x:.3f}" for x in jf["B"]) + ".", ""]  # fmt: skip
    (tj2.RESULTS / "tally-joint-2.md").write_text("\n".join(L) + "\n")
    (tj2.RESULTS / "tally-joint-2.json").write_text(json.dumps(js, indent=1, default=float) + "\n")
    print("\n".join(L))


SIDE = "side (post hoc set): without W41, W41n in the JST draw, W50 independent"
