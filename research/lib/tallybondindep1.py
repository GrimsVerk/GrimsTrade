"""Lane tally-bond-indep-1, part A and the comparison (research/cards/tally-bond-indep-1.md; card
pushed before this script's first run). Post hoc, descriptive.

A is the existing (fixed) code path, unchanged in every seed: `tally3.run_bond("W70", "J2", ..)`
pointed at the cache folder `tally-bond-indep-1/codepath/`. B is `tallybondindep1_indep.py`.
The report compares A, B, tally-6's stored W70 J2 summaries and tally-3's mirror-side ones draw
by draw, checks the six bond adapters' sides against the gate-null table, describes the real
W70 on both sides, and re-tallies the bond J2 headline with B's fresh tally pieces.

    uv run python -I research/lib/tallybondindep1.py codepath 0 40   # A -> cache
    uv run python -I research/lib/tallybondindep1.py report          # -> results/

Nothing re-scored, no verdict or count change. Cached files are untrusted downloads: run with
`python -I`. Pure pieces tested offline in tests/test_tallybondindep1.py.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tallybondindep1_indep as ind  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2/-3)

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
GATE_NULL = HERE.parent / "gate-null.md"
LANE = "tally-bond-indep-1"
BOND = ("W63", "W66", "W70", "W76", "R76", "W78")
SHOW = (0.0, 0.005, 0.01, 0.02, 0.04)
KEYS = ("b", "t", "rS", "rI", "s95")


# ------------------------------------------------------------------ pure pieces


def record_side(text: str, name: str) -> tuple[int, float]:
    """(predicted sign, record t) of a gate from its gate-null.md row: the row whose first cell
    starts with the gate's name, read from 't <value> (predicted > 0)' or '< 0'."""
    for line in text.splitlines():
        cells = line.split("|")
        if len(cells) < 3:
            continue
        first = cells[1].strip()
        if not re.match(rf"{re.escape(name)}\b", first):
            continue
        m = re.search(r"\bt ([+-]?\d+\.\d+) \(predicted ([<>]) 0\)", line)
        if m:
            return (1 if m.group(2) == ">" else -1), float(m.group(1))
    raise KeyError(name)


def side_ok(adapter_t: float, pred: int, rec_t: float) -> bool:
    """The fitter's predicted side is negative: the adapter's real t must carry the sign of
    -(predicted sign x record t)."""
    return math.copysign(1.0, adapter_t) == -math.copysign(1.0, pred * rec_t)


def max_gap(a: np.ndarray, b: np.ndarray) -> float:
    """Largest abs difference where both are finite; inf if the NaN patterns differ."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if not np.array_equal(np.isnan(a), np.isnan(b)):
        return math.inf
    ok = ~np.isnan(a)
    return float(np.max(np.abs(a[ok] - b[ok]))) if ok.any() else 0.0


def rates_at(p: np.ndarray, show: Sequence[float] = SHOW) -> list[float]:
    return [100.0 * float(p[ind.R_GRID.index(r)].mean()) for r in show]


# ------------------------------------------------------------------ cache (needs the cache)


def cache_root() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    return Path(hc.cache())


def load_dir(d: Path, tag: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    fs = sorted(d.glob(f"{tag}-[0-9][0-9][0-9].npz"))
    zs = [np.load(p8_guard(f)) for f in fs]
    if not zs:
        return {}
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def codepath(b0: int, b1: int) -> None:  # pragma: no cover - needs the cache
    import tally3 as t3

    t3.CACHE_NAME = f"{LANE}/codepath"
    d = t3.cache_dir()
    ok = d / "check-ok.json"
    if not ok.exists():  # tally-6's adapter check result (all six bond gates pass S3)
        shutil.copyfile(cache_root() / "tally-6" / "check-ok.json", ok)
    t3.run_bond("W70", "J2", b0, b1)


# ------------------------------------------------------------------ report (needs the cache)


def sides() -> list[dict[str, Any]]:  # pragma: no cover - needs the cache
    import tally3 as t3

    text = GATE_NULL.read_text()
    out = []
    for n in BOND:
        pred, rec_t = record_side(text, n)
        g = t3.load(n)
        out.append(
            {
                "gate": n,
                "pred": pred,
                "record_t": rec_t,
                "adapter_t": g.design.real_t,
                "own_fit_t": g.fit_t,
                "side_ok": side_ok(g.design.real_t, pred, rec_t),
            }
        )
    return out


def real_both_sides() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """The real W70 (r 0) under B's fresh pieces on side +1 and -1: t condition, shifted rank."""
    g = ind.load_gate()
    b, t, n = ind.fit_real(g, 0)
    plac = np.array([ind.fit_real(g, k)[1] for k in ind.SHIFTS_W70])
    out: dict[str, Any] = {"b": b, "t": t, "rows": n}
    for s in (1, -1):
        out[f"side {s:+d}"] = {
            "t_cond": bool(s * b > 0 and s * t >= 2.0),
            "shift_rank": int(ind.beyond(np.array(t), plac, s)),
        }
    return out


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    root = cache_root()
    za = load_dir(root / LANE / "codepath", "W70-J2")
    zb = load_dir(root / LANE / "indep", "W70-J2")
    z6 = load_dir(root / "tally-6", "W70-J2")
    z3 = load_dir(root / "tally-3", "W70-J2")
    n = za["t"].shape[1]
    js: dict[str, Any] = {"draws": n, "r_grid": list(ind.R_GRID)}
    # A against tally-6's stored run (A re-run check)
    js["A_vs_tally6"] = {k: max_gap(za[k], z6[k]) for k in (*KEYS, "betas", "sd_w")}
    # B against A: B is in the gate's orientation, A in the fitter's (predicted side negative)
    js["B_dose_gap"] = float(np.max(zb["dose_gap"]))
    js["B_dose_nan_same"] = bool(np.all(zb["dose_nan_same"]))
    js["B_vs_A"] = {
        "b (B + A)": max_gap(zb["b"], -za["b"]), "t (B + A)": max_gap(zb["t"], -za["t"]),
        "betas (B + A)": max_gap(zb["betas"], -za["betas"]),
        "sd_d": max_gap(zb["sd_d"], za["sd_w"]),
        "rS cells differing": int((zb["rS"] != za["rS"]).sum()),
        "rI cells differing": int((zb["rI"] != za["rI"]).sum()),
        "s95 computed cells differing": int((np.isnan(zb["s95"]) != np.isnan(za["s95"])).sum()),
        "s95": max_gap(np.where(np.isnan(za["s95"]), np.nan, zb["s95"]), za["s95"]),
    }  # fmt: skip
    pa = ind.rule_d_of(za, -1, ind.RANK_NEED)  # A on the fitter's side
    pb = ind.rule_d_of(zb, ind.SIDE_W70, ind.RANK_NEED)
    p3 = ind.rule_d_of(z3, -1, ind.RANK_NEED)  # tally-3's mirror-side run, fitter's side
    js["B_vs_A"]["rule (d) booleans differing"] = int((pa != pb).sum())
    js["B_vs_A"]["rule (d) booleans"] = int(pa.size)
    js["A_vs_tally3"] = {"t at r 0 (A + tally-3)": max_gap(za["t"][0], -z3["t"][0]),
                         "betas": max_gap(za["betas"], z3["betas"]),
                         "sd_w": max_gap(za["sd_w"], z3["sd_w"])}  # fmt: skip
    js["power"] = {"B": rates_at(pb), "A": rates_at(pa), "tally-3 mirror": rates_at(p3)}
    js["real"] = real_both_sides()
    js["sides"] = sides()
    # fresh tally of the bond J2 headline: W70 from B, the other five from tally-6's summaries
    # through B's rule (d) on the fitter's side (their adapters' sides checked above)
    passes = [pb]
    for nm in BOND:
        if nm == "W70":
            continue
        z = load_dir(root / "tally-6", f"{nm}-J2")
        passes.append(ind.rule_d_of(z, -1, ind.RANK_NEED))
    f = ind.to_fine(list(ind.all_fail_share(passes)), ind.R_GRID)
    fl = [float(v) for v in f]
    js["tally"] = {"r90": ind.first_under(fl, 0.10), "r95": ind.first_under(fl, 0.05),
                   "tally-6 r90": 0.0137, "tally-6 r95": 0.0173}  # fmt: skip
    return render(js), js


def fmt_r(r: float) -> str:
    return "> 4%" if not math.isfinite(r) else f"{100 * r:.2f}%"


def render(js: Mapping[str, Any]) -> str:
    L = ["# tally-bond-indep-1: results", "",
         "Post hoc, descriptive (card `cards/tally-bond-indep-1.md`). W70 on tally-3 / tally-6's "
         f"joint bond draw J2, {js['draws']:,} draws, rule (d). A = the fixed code path (fitter's "
         "orientation, predicted side negative); B = the independent implementation (gate's "
         "orientation, side +1 from the record).", "",
         "## Same draws", "", "| Comparison | largest gap / count |", "|---|---:|"]  # fmt: skip
    for k, v in js["A_vs_tally6"].items():
        L.append(f"| A against tally-6's stored run: {k} | {v:.1e} |")
    L.append(f"| B's rebuilt J2 dose against A's | {js['B_dose_gap']:.1e} (NaN pattern equal: "
             f"{'yes' if js['B_dose_nan_same'] else 'NO'}) |")  # fmt: skip
    for k, v in js["B_vs_A"].items():
        L.append(f"| B against A: {k} | {v if isinstance(v, int) else f'{v:.1e}'} |")
    for k, v in js["A_vs_tally3"].items():
        L.append(f"| A against tally-3 (mirror): {k} | {v:.1e} |")
    L += ["", "## W70's rule (d) power (%)", "",
          "| Draws | " + " | ".join(f"r {100 * r:g}%" for r in SHOW) + " |",
          "|---|" + "---:|" * len(SHOW)]  # fmt: skip
    for k, v in js["power"].items():
        L.append(f"| {k} | " + " | ".join(f"{x:.1f}" for x in v) + " |")
    r = js["real"]
    L += [
        "",
        "## The real W70 (r 0), B's fresh pieces",
        "",
        f"Fresh b {r['b']:+.4f}, t {r['t']:+.4f}, {r['rows']:,} rows.",
        "",
        "| Side | t condition (s b > 0, s t >= 2) | shifted rank of 41 |",
        "|---|---|---:|",
    ]
    for s in ("+1", "-1"):
        e = r[f"side {s}"]
        L.append(f"| {s} | {'met' if e['t_cond'] else 'not met'} | {e['shift_rank']} |")
    L += ["", "## Bond adapters' sides against gate-null.md", "",
          "| Gate | predicted | record t | gate's own fit t | adapter t (fitter) | side right |",
          "|---|---|---:|---:|---:|---|"]  # fmt: skip
    for e in js["sides"]:
        L.append(f"| {e['gate']} | {'> 0' if e['pred'] > 0 else '< 0'} | {e['record_t']:+.2f} | "
                 f"{e['own_fit_t']:+.4f} | {e['adapter_t']:+.4f} | "
                 f"{'yes' if e['side_ok'] else 'NO'} |")  # fmt: skip
    t = js["tally"]
    L += ["", "## Bond J2 joint headline, fresh tally", "",
          f"r90 {fmt_r(t['r90'])} (tally-6 {fmt_r(t['tally-6 r90'])}), "
          f"r95 {fmt_r(t['r95'])} (tally-6 {fmt_r(t['tally-6 r95'])}).", ""]  # fmt: skip
    return "\n".join(L)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "codepath":
        codepath(int(argv[1]), int(argv[2]))
    elif argv[0] == "report":
        md, js = report()
        (RESULTS / f"{LANE}.md").write_text(md)
        (RESULTS / f"{LANE}.json").write_text(json.dumps(js, indent=1))
        print(md)
    else:
        raise SystemExit(f"unknown command {argv[0]}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
