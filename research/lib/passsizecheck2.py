"""pass-size-check-2: the two rows pass-size-check-1 (#625) left "not simulated (time)".

Card: research/cards/pass-size-check-1.md (#625, unchanged): same noise cells, same flag rule,
same form. Methods only: synthetic worlds shaped by each pass's recorded design; no data file is
loaded; no gate, no verdict, no count change.

Rows:
- jointnull: p1-joint-null-1's bond reading (p1-bonds-1's design, d 20%): the larger of the
  JAR1 and JBB p of the timing gap G < 0.05 (#456's bond rule, G only), with the record's own
  code (`p1jointnull1.draw`).
- railway: p1-railway-issuer-1's timing condition on 311 synthetic segments (46,400 scored
  months, two eras around the 1914-1916 exchange closure, d 20%): the larger of the AR(1) and
  3-month stationary-bootstrap p < 0.05 and rule S above fixed S (as #625's p1-bonds-1 row);
  with RAIL_JOINT=1 the joint p (JAR1, JBB) < 0.05 is also recorded per world.

Run: `uv run python -I research/lib/p8audit.py research/lib/passsizecheck2.py <row> <worlds>
[<workers>]`; null worlds per null from P1_NULL_WORLDS (default 100); results JSON under
PASS_SIZE_OUT. `... passsizecheck2.py falls railway <sd>` prints fall counts only (calibration).
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # one BLAS thread per worker (CPU cap)

import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections.abc import Sequence  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import passsizecheck1 as ps1  # noqa: E402

# --- designs ---------------------------------------------------------------------------------

WARM = 13  # 12-month signal, one-month lag: the run starts 13 months before the first scored

# p1-railway-issuer-1 (record): 311 segments of 223 issuers, 46,400 issuer-months 1870-1926;
# London closed after 1914-07, segments restart 1916-03. Era B holds the restarted segments
# (311 - 223 = 88 extra segments, taken as 90 here); the spans are a design guess from these
# counts, not the record's spans (no file is loaded).
RAIL_SEGS, RAIL_SCORED, RAIL_B = 311, 46_400, 90
RAIL_ERAS = ((ps1.ym(1869, 1), ps1.ym(1914, 7)), (ps1.ym(1916, 3), ps1.ym(1926, 12)))
RAIL_SD = 0.022  # monthly log sd; set from fall counts only (calibration), see the record
RAIL_D = 0.20  # the record's rung


def rail_design() -> list[tuple[int, int]]:
    """311 (first run month, scored length) pairs: 90 restarted segments in era B (scored 60-117
    months), 221 in era A with the rest of the 46,400 months; starts spread evenly per era."""
    (a0, a1), (b0, b1) = RAIL_ERAS
    nb_max = b1 - b0 + 1 - WARM
    lb = np.round(np.linspace(60, nb_max, RAIL_B)).astype(int)
    na = RAIL_SEGS - RAIL_B
    mean_a = (RAIL_SCORED - int(lb.sum())) / na
    la = np.round(np.linspace(40, 2 * mean_a - 40, na)).astype(int)
    la[-1] += RAIL_SCORED - int(lb.sum()) - int(la.sum())
    rng = np.random.default_rng(54321)
    out: list[tuple[int, int]] = []
    for lens, (e0, e1) in ((la, RAIL_ERAS[0]), (lb, RAIL_ERAS[1])):
        lens = lens.copy()
        rng.shuffle(lens)
        span = e1 - e0 + 1
        for j, n in enumerate(lens):
            room = span - (int(n) + WARM)
            if room < 0:
                raise AssertionError("segment longer than its era")
            out.append((e0 + int(round(room * j / (len(lens) - 1))), int(n)))
    return out


def joint_design() -> list[tuple[int, int]]:
    """p1-bonds-1's design as #625 built it (54 segments, 10,795 scored months)."""
    return ps1.p1_design()


# --- one world -------------------------------------------------------------------------------


def build_segs(
    rng: np.random.Generator, cell: ps1.Cell, design: Sequence[tuple[int, int]], sd: float
) -> list[Any]:
    """Synthetic segments with the record's own builder; noise over the whole calendar, common
    share 0.40 across segments in the same month (as #625)."""
    import insure1709 as i17

    first = min(m0 for m0, _ in design)
    last = max(m0 + n + WARM - 1 for m0, n in design)
    noise = ps1.panel_noise(rng, last - first + 1, len(design), cell, 12)
    segs = []
    for j, (m0, n) in enumerate(design):
        full = n + WARM
        x = ps1.P1_MU + sd * noise[m0 - first : m0 - first + full - 1, j]
        months = list(range(m0, m0 + full))
        r_all = np.concatenate([[np.nan], np.expm1(x)])
        s = i17.build_seg(f"S{j}", months, r_all, 0)
        if s is None:
            continue
        s.warm = s.months[0] - months[0]  # type: ignore[attr-defined]
        s.xall = x  # type: ignore[attr-defined]
        segs.append(s)
    return segs


def p_ge(g: np.ndarray, obs: float) -> float:
    g = g[np.isfinite(g)]
    return float((g >= obs - 1e-12).mean()) if len(g) else math.nan


def world(
    rng: np.random.Generator,
    cell: ps1.Cell,
    design: Sequence[tuple[int, int]],
    sd: float,
    d: float,
    nulls: Sequence[str],
    null_worlds: int,
) -> dict[str, float]:
    import insure1709 as i17
    import p1bonds1 as pb
    import p1jointnull1 as pj
    import p1stocks1 as ys

    pb.WORLD_ROT = ps1.P1_ROT  # p1jointnull1 reads the same module attribute
    segs = build_segs(rng, cell, design, sd)
    prs = [i17.pairs_of(s.r, d, d) for s in segs]
    out: dict[str, float] = {"falls": float(sum(len(x) for x in prs))}
    if not any(prs):
        return out | {k: math.nan for k in nulls} | {"gap": math.nan, "above": 0.0, "clusters": 0.0}
    t = i17.timing(segs, prs, i17.offsets(segs, ps1.P1_ROT, rng))
    out["gap"] = float(t.gap)
    out["above"] = float(t.rule.s_mean[0] > t.fixed.s_mean[0])
    out["clusters"] = float(len(np.bincount(ys.cluster_ids(ys.spans_of(segs, prs)))))
    for kind in nulls:
        if kind in ("ar1", "bb"):
            g = pb.null_gaps(segs, d, kind, null_worlds, 0)
        else:
            run = pj.Run(kind, kind, segs, d, 0, False)
            g = np.array([w.g for w in pj.draw(run, kind, null_worlds)])
        out[kind] = p_ge(g, t.gap)
    return out


ROWS = {
    # row: (design, sd, d, nulls, pass rule)
    "jointnull": (joint_design, ps1.P1_SD, ps1.P1_D, ("jar1", "jbb")),
    "railway": (rail_design, RAIL_SD, RAIL_D, ("ar1", "bb")),
}


def passes(row: str, w: dict[str, float]) -> dict[str, int]:
    """The recorded pass conditions simulated, per world."""

    def lt(keys: Sequence[str]) -> bool:
        ps = [w.get(k, math.nan) for k in keys]
        return all(math.isfinite(p) for p in ps) and max(ps) < 0.05

    if row == "jointnull":
        return {"pass": int(lt(("jar1", "jbb")))}
    timing = lt(("ar1", "bb")) and w.get("above", 0.0) > 0
    out = {"pass": int(timing)}
    if "jar1" in w:
        out["pass_joint"] = int(timing and lt(("jar1", "jbb")))
    return out


def job(arg: tuple[str, str, int, int, int]) -> dict[str, object]:
    row, cname, worlds, null_worlds, seed = arg
    cell = next(c for c in ps1.CELLS if c.name == cname)
    design_f, sd, d, nulls = ROWS[row]
    if row == "railway" and os.environ.get("RAIL_JOINT") == "1":
        nulls = (*nulls, "jar1", "jbb")
    design = design_f()
    rng = np.random.default_rng(seed)
    ws = [world(rng, cell, design, sd, d, nulls, null_worlds) for _ in range(worlds)]
    out: dict[str, object] = {"worlds": len(ws), "rows": ws}
    for w in ws:
        for k, v in passes(row, w).items():
            out[k] = int(out.get(k, 0)) + v  # type: ignore[call-overload]
    return out


def merge(parts: Sequence[dict[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for p in parts:
        for k, v in p.items():
            if isinstance(v, list):
                out[k] = list(out.get(k, [])) + v  # type: ignore[call-overload]
            else:
                out[k] = int(out.get(k, 0)) + int(v)  # type: ignore[call-overload]
    return out


def fall_counts(row: str, sd: float, n: int) -> list[tuple[int, int]]:
    """Calibration only: (falls, linked clusters) at the row's d in n Gaussian worlds."""
    import insure1709 as i17
    import p1stocks1 as ys

    design_f, _, d, _ = ROWS[row]
    design = design_f()
    rng = np.random.default_rng(99)
    out = []
    for _ in range(n):
        segs = build_segs(rng, ps1.CELLS[0], design, sd)
        prs = [i17.pairs_of(s.r, d, d) for s in segs]
        cl = len(np.bincount(ys.cluster_ids(ys.spans_of(segs, prs)))) if any(prs) else 0
        out.append((sum(len(x) for x in prs), cl))
    return out


# --- report ----------------------------------------------------------------------------------

LABELS = {
    ("jointnull", "pass"): "p1-joint-null-1 (bonds, p_J G < 0.05)",
    ("railway", "pass"): "p1-railway-issuer-1 (timing: AR1/BB p < 0.05, S above fixed)",
    ("railway", "pass_joint"): "p1-railway-issuer-1 (timing and joint p_J G < 0.05)",
}


def size_rows(
    outdir: Path, tags: Sequence[str] = ("",)
) -> list[tuple[str, dict[str, tuple[float, float]]]]:
    """Sizes per row and cell, counts pooled over the batches named by `tags`."""
    out = []
    for row in ("jointnull", "railway"):
        files = [outdir / f"pass-size-check-2-{row}{t}.json" for t in tags]
        if not all(f.exists() for f in files):
            continue
        ds = [json.loads(f.read_text()) for f in files]
        for key in ("pass", "pass_joint"):
            if all(key in d.get(c.name, {}) for d in ds for c in ps1.CELLS):
                v = {}
                for c in ps1.CELLS:
                    n = sum(d[c.name]["worlds"] for d in ds)
                    h = sum(d[c.name][key] for d in ds)
                    p = h / n
                    v[c.name] = (p, math.sqrt(max(p * (1 - p), 0.25 / n) / n))
                out.append((LABELS[(row, key)], v))
    return out


def report(outdir: Path, tags: Sequence[str] = ("",)) -> list[str]:
    nom = 0.05
    lines = [
        "| row | nominal | Gaussian | t(4) | stale | slow20 (stress) "
        "| x own Gaussian: t(4) / stale / slow20 | flagged (non-stress > 2 x nominal) |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for lab, v in size_rows(outdir, tags):
        g = v["Gaussian"][0]
        pc = {c: f"{100 * v[c][0]:.2f} ({100 * v[c][1]:.2f})" for c in v}
        rt = {c: (f"{v[c][0] / g:.1f}" if g > 0 else "-") for c in v}
        flag = any(v[c][0] > ps1.FLAG_RATIO * nom for c in ("Gaussian", "t(4)", "stale"))
        lines.append(
            f"| {lab} | {100 * nom:.3f} | {pc['Gaussian']} | {pc['t(4)']} | {pc['stale']} "
            f"| {pc['slow20']} | {rt['t(4)']} / {rt['stale']} / {rt['slow20']} "
            f"| {'yes' if flag else 'no'} |"
        )
    return lines


def main(argv: Sequence[str]) -> None:
    if argv[0] == "report":
        tags = argv[2].split(",") if len(argv) > 2 else [""]
        print("\n".join(report(Path(argv[1]), [t if t != "-" else "" for t in tags])))
        return
    if argv[0] == "falls":
        fc = fall_counts(argv[1], float(argv[2]), int(argv[3]) if len(argv) > 3 else 5)
        print(argv[1], argv[2], "falls, clusters:", fc)
        return
    row, worlds = argv[0], int(argv[1])
    workers = int(argv[2]) if len(argv) > 2 else 3
    nw = int(os.environ.get("P1_NULL_WORLDS", "100"))
    outdir = Path(os.environ.get("PASS_SIZE_OUT", "."))
    res: dict[str, object] = {}
    t0 = time.time()
    # PASS_SEED_OFFSET / PASS_SIZE_TAG: a later batch on fresh seeds in its own file
    seed0 = {"jointnull": 4000, "railway": 5000}[row] + int(os.environ.get("PASS_SEED_OFFSET", "0"))
    tag = os.environ.get("PASS_SIZE_TAG", "")
    with Pool(workers) as pool:
        for ci, cell in enumerate(ps1.CELLS):
            w = [worlds // workers] * workers
            args = [(row, cell.name, w[i], nw, seed0 + 10 * ci + i) for i in range(workers)]
            res[cell.name] = merge(pool.map(job, args))
            print(f"{row} {cell.name} done {time.time() - t0:.0f}s", flush=True)
            (outdir / f"pass-size-check-2-{row}{tag}.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
