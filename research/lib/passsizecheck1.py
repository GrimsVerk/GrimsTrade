"""pass-size-check-1: size of five recorded PASS rules under synthetic null noise with a slow part.

Card: research/cards/pass-size-check-1.md (pushed before any number). Methods only: synthetic
worlds shaped by each pass's recorded design; no data file is loaded (no outcome, no dose panel,
nothing from the cache); no gate, no verdict, no count change.

Rows: breadth-1 (IC t >= 3.0 and same sign in both halves), reentry-lean-1 (test A, z >= 1.645
on a joint circular 12-month block-bootstrap SE), p1-bonds-1 (timing condition: the larger of
the AR(1) and 3-month stationary-bootstrap null p < 0.05 and rule S above fixed S, with the
record's own code). Noise cells as #614 / #618: Gaussian, t(4), slow20 (stress), stale.

Run: `uv run python -I research/lib/p8audit.py research/lib/passsizecheck1.py <row> <worlds>
[<workers>]`, rows breadth, reentry, p1bonds; results JSON under the scratch dir given by
PASS_SIZE_OUT (default: current directory). Offline tests: tests/test_passsizecheck1.py.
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
from dataclasses import dataclass  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.signal import lfilter  # noqa: E402

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))


@dataclass(frozen=True)
class Cell:
    name: str
    df: float | None  # t innovations (None = Gaussian)
    slow: float  # variance share of the AR(1) part
    annual_ac: float  # the AR(1) part's autocorrelation over one year


CELLS = (
    Cell("Gaussian", None, 0.0, 0.5),
    Cell("t(4)", 4.0, 0.0, 0.5),
    Cell("slow20", None, 0.20, 0.5),
    Cell("stale", None, 0.60, 0.5**12),
)
STRESS = "slow20"
COMMON = 0.40
FLAG_RATIO = 2.0


def innov(rng: np.random.Generator, shape: tuple[int, ...], df: float | None) -> np.ndarray:
    if df is None:
        return rng.standard_normal(shape)
    return rng.standard_t(df, shape) / math.sqrt(df / (df - 2))


def unit_process(
    rng: np.random.Generator, shape: tuple[int, ...], cell: Cell, ppy: int
) -> np.ndarray:
    """Unit-variance noise along axis 0 (time): white plus a stationary AR(1) part with variance
    share `cell.slow` and per-step coefficient annual_ac ** (1 / ppy)."""
    white = innov(rng, shape, cell.df)
    if cell.slow <= 0:
        return white
    phi = cell.annual_ac ** (1.0 / ppy)
    e = innov(rng, shape, cell.df)
    z0 = rng.standard_normal(shape[1:])
    ar = lfilter([math.sqrt(1 - phi * phi)], [1.0, -phi], e, axis=0, zi=(phi * z0)[None, ...])[0]
    return math.sqrt(cell.slow) * ar + math.sqrt(1 - cell.slow) * white


def panel_noise(rng: np.random.Generator, t: int, n: int, cell: Cell, ppy: int) -> np.ndarray:
    """(t, n) unit-variance noise, common share COMMON across the n series of each step."""
    c = unit_process(rng, (t, 1), cell, ppy)
    u = unit_process(rng, (t, n), cell, ppy)
    return math.sqrt(COMMON) * c + math.sqrt(1 - COMMON) * u


# --- breadth-1: IC t >= 3.0 and the same sign in both halves -------------------------------

BR_N, BR_T, BR_PPY = 89, 345, 52
BR_SIGNAL_AC = (0.90, 0.98)
BR_T_PASS, BR_T2 = 3.0, 2.0


def ranks(a: np.ndarray) -> np.ndarray:
    return a.argsort(axis=-1).argsort(axis=-1).astype(float)


def ic_series(sig: np.ndarray, out: np.ndarray) -> np.ndarray:
    """Spearman correlation across the last axis, per date: (..., t)."""
    rs, ro = ranks(sig), ranks(out)
    rs -= rs.mean(axis=-1, keepdims=True)
    ro -= ro.mean(axis=-1, keepdims=True)
    return (rs * ro).sum(axis=-1) / np.sqrt((rs * rs).sum(axis=-1) * (ro * ro).sum(axis=-1))


def ic_pass(ic: np.ndarray, t_pass: float) -> np.ndarray:
    """Per world (rows of `ic`): t = mean / sd x sqrt(dates) >= t_pass and both halves > 0."""
    t = ic.shape[-1]
    tt = ic.mean(axis=-1) / ic.std(axis=-1, ddof=1) * math.sqrt(t)
    h = t // 2
    return (tt >= t_pass) & (ic[..., :h].mean(axis=-1) > 0) & (ic[..., h:].mean(axis=-1) > 0)


def breadth_job(arg: tuple[str, float, int, int]) -> dict[str, float]:
    cname, ac, worlds, seed = arg
    cell = next(c for c in CELLS if c.name == cname)
    rng = np.random.default_rng(seed)
    hit3 = hit2 = 0
    batch = 50
    done = 0
    phi = ac
    while done < worlds:
        b = min(batch, worlds - done)
        e = rng.standard_normal((BR_T, b * BR_N))
        z0 = rng.standard_normal(b * BR_N)
        sig = lfilter([math.sqrt(1 - phi * phi)], [1.0, -phi], e, axis=0, zi=(phi * z0)[None])[0]
        out = panel_noise(rng, BR_T, b * BR_N, cell, BR_PPY)
        sig = sig.reshape(BR_T, b, BR_N).transpose(1, 0, 2)
        out = out.reshape(BR_T, b, BR_N).transpose(1, 0, 2)
        # the common part is one series per batch: equal across a date's coins, it leaves the
        # ranks (and so the IC) unchanged
        ic = ic_series(sig, out)
        hit3 += int(ic_pass(ic, BR_T_PASS).sum())
        hit2 += int(ic_pass(ic, BR_T2).sum())
        done += b
    return {"worlds": worlds, "t3": hit3, "t2": hit2}


# --- reentry-lean-1 test A -----------------------------------------------------------------


def ym(y: int, m: int) -> int:
    return y * 12 + m - 1


# J25 spans (scored, from results/reentry-lean-1.md "Series"): design dates only
J25 = (
    ("US", (1872, 3), (1927, 6)),
    ("GB", (1868, 8), (1924, 12)),
    ("DE", (1871, 3), (1913, 12)),
    ("FR", (1900, 2), (1927, 6)),
    ("UST2", (1977, 6), (2025, 10)),
    ("UST10", (1963, 1), (2025, 10)),
    ("UST30", (1978, 2), (2025, 10)),
    ("GOV10-JP", (1990, 3), (2025, 9)),
    ("GOV10-GB", (1961, 3), (2025, 9)),
    ("GOV10-CH", (1973, 3), (2025, 8)),
    ("GOV10-CA", (1956, 3), (2025, 9)),
    ("GOV10-DE", (1957, 7), (2025, 9)),
    ("GOV10-AU", (1970, 9), (2025, 9)),
    ("GOV10-NZ", (1980, 12), (2025, 9)),
    ("GOV10-SE", (1988, 2), (2025, 9)),
    ("GOV10-NO", (1986, 3), (2025, 9)),
    ("FX-JPY", (1974, 3), (2025, 10)),
    ("FX-GBP", (1974, 3), (2025, 10)),
    ("FX-CHF", (1974, 3), (2025, 10)),
    ("FX-CAD", (1974, 3), (2025, 10)),
    ("FX-AUD", (1974, 3), (2025, 10)),
    ("FX-NZD", (1975, 1), (2025, 10)),
    ("FX-SEK", (1974, 3), (2025, 10)),
    ("FX-NOK", (1980, 2), (2025, 10)),
    ("FX-EUR", (1974, 5), (2025, 10)),
)
RE_SHARPE, RE_SD, RE_COST = 0.3, 0.04, 0.0002
RE_PHASE, RE_BLOCK, RE_BOOT, RE_Z = 6, 12, 200, 1.645
WARM = 13  # months of returns before the scored start (12-month signal, one-month lag)


def calendar() -> tuple[np.ndarray, list[tuple[int, int]]]:
    """One monthly calendar (union of the series' months incl. warm-up) and each series'
    (first scored, last) index into it."""
    lo = [ym(*a) for _, a, _ in J25]
    hi = [ym(*b) for _, _, b in J25]
    months = sorted({m for a, b in zip(lo, hi, strict=True) for m in range(a - WARM, b + 1)})
    pos = {m: i for i, m in enumerate(months)}
    return np.array(months), [(pos[a], pos[b]) for a, b in zip(lo, hi, strict=True)]


def sleeve(r: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """`tsmom12` long/flat on monthly simple returns `r` (warm-up included): the signal at the
    end of month k (12 returns k-11..k compound > 1) trades month k + 1. Returns (pos, net)
    over r's months; pos = nan where no signal."""
    lr = np.log1p(r)
    c = np.concatenate([[0.0], np.cumsum(lr)])
    pos = np.full(len(r), np.nan)
    for k in range(12, len(r)):
        pos[k] = 1.0 if c[k] - c[k - 12] > 0 else 0.0
    flips = np.abs(np.diff(np.nan_to_num(pos), prepend=0.0))
    net = np.nan_to_num(pos) * r - RE_COST * flips
    return pos, net


def phase_flags(pos: np.ndarray, start: int) -> tuple[np.ndarray, int]:
    """Re-entry = invested month after >= 1 flat month at or after `start`; phase = that month
    and the next 5. Returns (phase flag, number of re-entries)."""
    ph = np.zeros(len(pos), dtype=bool)
    n = 0
    for k in range(max(start, 1), len(pos)):
        if pos[k] == 1.0 and pos[k - 1] == 0.0 and k - 1 >= start:
            n += 1
            ph[k : k + RE_PHASE] = True
    return ph, n


def sharpe_from(s: np.ndarray) -> np.ndarray:
    """Annualised Sharpe from sums (..., 3) = (count, sum, sumsq); nan if count < 2."""
    n, a, q = s[..., 0], s[..., 1], s[..., 2]
    with np.errstate(divide="ignore", invalid="ignore"):
        mu = a / n
        var = (q - n * mu * mu) / (n - 1)
        out = mu / np.sqrt(var) * math.sqrt(12)
    ok = (n >= 2) & (var > 1e-9 * np.maximum(q / np.maximum(n, 1), 1e-300))
    return np.where(ok, out, np.nan)


def reentry_world(rng: np.random.Generator, cell: Cell) -> tuple[float, float]:
    """One null world: (D, bootstrap SE)."""
    months, idx = calendar()
    nm = len(months)
    noise = panel_noise(rng, nm, len(J25), cell, 12)
    mu = RE_SHARPE / math.sqrt(12) * RE_SD
    # per series, per calendar month: (phase count, sum, sumsq), (other count, sum, sumsq)
    stats = np.zeros((len(J25), nm, 2, 3))
    keep = []
    for j, (a, b) in enumerate(idx):
        lo = a - WARM
        r = np.expm1(mu + RE_SD * noise[lo : b + 1, j])
        pos, net = sleeve(r)
        ph, nre = phase_flags(pos, WARM)
        inv = pos == 1.0
        sc = np.arange(len(r)) >= WARM
        for g, f in ((0, inv & ph & sc), (1, inv & ~ph & sc)):
            v = np.where(f, net, 0.0)
            stats[j, lo : b + 1, g, 0] = f
            stats[j, lo : b + 1, g, 1] = v
            stats[j, lo : b + 1, g, 2] = v * v
        keep.append(nre >= 2)
    st = stats[np.array(keep)]
    if not len(st):
        return math.nan, math.nan
    tot = st.sum(axis=1)  # (J, 2, 3)
    a_i = sharpe_from(tot[:, 0]) - sharpe_from(tot[:, 1])
    d = float(np.nanmean(a_i))
    # joint circular 12-month blocks: per-block sums from every start month
    ext = np.concatenate([st, st[:, : RE_BLOCK - 1]], axis=1)
    cs = np.concatenate([np.zeros_like(ext[:, :1]), np.cumsum(ext, axis=1)], axis=1)
    blk = cs[:, RE_BLOCK : RE_BLOCK + nm] - cs[:, :nm]  # (J, nm, 2, 3)
    nb = math.ceil(nm / RE_BLOCK)
    ds = np.empty(RE_BOOT)
    for k in range(RE_BOOT):
        starts = rng.integers(nm, size=nb)
        t = blk[:, starts].sum(axis=1)
        ds[k] = np.nanmean(sharpe_from(t[:, 0]) - sharpe_from(t[:, 1]))
    return d, float(np.nanstd(ds, ddof=1))


def reentry_job(arg: tuple[str, int, int]) -> dict[str, float]:
    cname, worlds, seed = arg
    cell = next(c for c in CELLS if c.name == cname)
    rng = np.random.default_rng(seed)
    hit = n = 0
    for _ in range(worlds):
        d, se = reentry_world(rng, cell)
        if math.isfinite(d) and math.isfinite(se) and se > 0:
            n += 1
            hit += int(d / se >= RE_Z)
    return {"worlds": n, "pass": hit}


# --- p1-bonds-1 timing condition (the record's own code on synthetic segments) ---------------

# sd set so that falls at 20% are near the record's 41 (about 42 a world)
P1_SEGS, P1_SCORED, P1_SD, P1_MU = 54, 10_795, 0.025, 0.0
P1_FIRST, P1_LAST = ym(1869, 1), ym(1926, 12)
P1_D = 0.20  # the record's primary threshold (the ladder rule is not used: see the record)
P1_ROT = 50  # rotations per gap (the record: 1,000 observed, 200 per null world)


def p1_design() -> list[tuple[int, int]]:
    """Fixed design: 54 (first warm-up month, scored length) pairs, lengths 60-340 (mean ~200),
    starts spread evenly over the calendar so the segment ends by 1926-12."""
    lens = np.round(np.linspace(60, 2 * P1_SCORED / P1_SEGS - 60, P1_SEGS)).astype(int)
    rng = np.random.default_rng(12345)
    rng.shuffle(lens)
    out = []
    span = P1_LAST - P1_FIRST + 1
    for j, n in enumerate(lens):
        full = int(n) + 13
        room = span - full
        out.append((P1_FIRST + int(round(room * j / (P1_SEGS - 1))), int(n)))
    return out


def p1_world(rng: np.random.Generator, cell: Cell, null_worlds: int) -> dict[str, float]:
    import insure1709 as i17
    import p1bonds1 as pb

    pb.WORLD_ROT = P1_ROT
    design = p1_design()
    span = P1_LAST - P1_FIRST + 1
    noise = panel_noise(rng, span, P1_SEGS, cell, 12)
    segs = []
    for j, (m0, n) in enumerate(design):
        full = n + 13
        x = P1_MU + P1_SD * noise[m0 - P1_FIRST : m0 - P1_FIRST + full - 1, j]
        months = list(range(m0, m0 + full))
        r_all = np.concatenate([[np.nan], np.expm1(x)])
        s = i17.build_seg(f"S{j}", months, r_all, 0)
        if s is None:
            continue
        s.warm = s.months[0] - months[0]  # type: ignore[attr-defined]
        s.xall = x  # type: ignore[attr-defined]
        segs.append(s)
    d = P1_D
    prs = [i17.pairs_of(s.r, d, d) for s in segs]
    if not any(prs):
        return {"d": d, "falls": 0, "pass": 0, "p": math.nan}
    t = i17.timing(segs, prs, i17.offsets(segs, P1_ROT, rng))
    above = bool(t.rule.s_mean[0] > t.fixed.s_mean[0])
    ps = []
    for kind in ("ar1", "bb"):
        g = pb.null_gaps(segs, d, kind, null_worlds, 0)
        g = g[np.isfinite(g)]
        ps.append(float((g >= t.gap - 1e-12).mean()) if len(g) else math.nan)
    p = max(ps)
    ok = math.isfinite(p) and p < 0.05 and above
    return {"d": d, "falls": sum(len(x) for x in prs), "pass": int(ok), "p": p}


def p1_job(arg: tuple[str, int, int, int]) -> dict[str, float]:
    cname, worlds, null_worlds, seed = arg
    cell = next(c for c in CELLS if c.name == cname)
    rng = np.random.default_rng(seed)
    rows = [p1_world(rng, cell, null_worlds) for _ in range(worlds)]
    return {
        "worlds": len(rows),
        "pass": sum(int(r["pass"]) for r in rows),
        "falls": [int(r["falls"]) for r in rows],
        "p": [float(r["p"]) for r in rows],
    }


# --- driver ----------------------------------------------------------------------------------


def merge(parts: Sequence[dict[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    for p in parts:
        for k, v in p.items():
            if isinstance(v, list):
                out[k] = list(out.get(k, [])) + v  # type: ignore[arg-type]
            else:
                out[k] = float(out.get(k, 0)) + float(v)  # type: ignore[arg-type]
    return out


NOMINAL = {
    "breadth t3": 1 - 0.5 * (1 + math.erf(3.0 / math.sqrt(2))),
    "breadth t2": 1 - 0.5 * (1 + math.erf(2.0 / math.sqrt(2))),
    "reentry": 0.05,
    "p1bonds": 0.05,
}


def size_rows(outdir: Path) -> list[tuple[str, str, dict[str, tuple[float, float]]]]:
    """(row, condition, {cell: (size, binomial SE)}) from the result files."""
    out: list[tuple[str, str, dict[str, tuple[float, float]]]] = []

    def cellv(hits: float, n: float) -> tuple[float, float]:
        p = hits / n
        return p, math.sqrt(max(p * (1 - p), 0.25 / n) / n)

    f = outdir / "pass-size-check-1-breadth.json"
    if f.exists():
        d = json.loads(f.read_text())
        for ac in BR_SIGNAL_AC:
            for key, lab in (("t3", "breadth t3"), ("t2", "breadth t2")):
                out.append(
                    (
                        lab,
                        f"signal acf {ac}",
                        {
                            c.name: cellv(d[f"{c.name}|{ac}"][key], d[f"{c.name}|{ac}"]["worlds"])
                            for c in CELLS
                        },
                    )
                )
    for row in ("reentry", "p1bonds"):
        f = outdir / f"pass-size-check-1-{row}.json"
        if f.exists():
            d = json.loads(f.read_text())
            out.append(
                (row, "", {c.name: cellv(d[c.name]["pass"], d[c.name]["worlds"]) for c in CELLS})
            )
    return out


def report(outdir: Path) -> list[str]:
    lines = [
        "| row | condition | nominal | Gaussian | t(4) | stale | slow20 (stress) "
        "| x own Gaussian: t(4) / stale / slow20 | flagged (non-stress > 2 x nominal) |",
        "|---|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for lab, cond, v in size_rows(outdir):
        nom = NOMINAL[lab]
        g = v["Gaussian"][0]

        pc = {c: f"{100 * v[c][0]:.2f} ({100 * v[c][1]:.2f})" for c in v}
        rt = {c: (f"{v[c][0] / g:.1f}" if g > 0 else "-") for c in v}
        flag = any(v[c][0] > FLAG_RATIO * nom for c in ("Gaussian", "t(4)", "stale"))
        fl = "yes" if flag else "no"
        lines.append(
            f"| {lab} | {cond} | {100 * nom:.3f} | {pc['Gaussian']} | {pc['t(4)']} | {pc['stale']} "
            f"| {pc['slow20']} | {rt['t(4)']} / {rt['stale']} / {rt['slow20']} | {fl} |"
        )
    return lines


def main(argv: Sequence[str]) -> None:
    if argv[0] == "report":
        print("\n".join(report(Path(argv[1]))))
        return
    row, worlds = argv[0], int(argv[1])
    workers = int(argv[2]) if len(argv) > 2 else 3
    outdir = Path(os.environ.get("PASS_SIZE_OUT", "."))
    res: dict[str, object] = {}
    t0 = time.time()
    with Pool(workers) as pool:
        for ci, cell in enumerate(CELLS):
            if row == "breadth":
                for ai, ac in enumerate(BR_SIGNAL_AC):
                    w = [worlds // workers] * workers
                    args = [(cell.name, ac, w[i], 1000 * ci + 100 * ai + i) for i in range(workers)]
                    res[f"{cell.name}|{ac}"] = merge(pool.map(breadth_job, args))
            elif row == "reentry":
                w = [worlds // workers] * workers
                args2 = [(cell.name, w[i], 2000 + 10 * ci + i) for i in range(workers)]
                res[cell.name] = merge(pool.map(reentry_job, args2))
            elif row == "p1bonds":
                nw = int(os.environ.get("P1_NULL_WORLDS", "200"))
                w = [worlds // workers] * workers
                args3 = [(cell.name, w[i], nw, 3000 + 10 * ci + i) for i in range(workers)]
                res[cell.name] = merge(pool.map(p1_job, args3))
            print(f"{row} {cell.name} done {time.time() - t0:.0f}s", flush=True)
    (outdir / f"pass-size-check-1-{row}.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
