"""Lane common-dose-size-1: the size of W73's full rule for a common (non-demeaned) world dose
on W73's own design (research/cards/common-dose-size-1.md; card pushed before this script's
first run).

W73 (wide-45): 21 French markets' USD log excess over m+1..m+12 on the common dose B(m), own
12/36-month controls, market dummies, Driscoll-Kraay t by month (18 lags). Full rule
(`wide45.passes`): b > 0, t >= 2, rank <= 2 of 41 earlier-dose calendars (k = 13..52), rank
<= 2 of 41 IAAFT surrogates (acf1 >= 0.8), t above the S null's 95% |t|. Here each null draw D
(S or IAAFT surrogates of B, or synthetic AR(1) doses) replaces B and the whole rule is re-run,
with the S kill nested (N_IN shared-phase draws of D itself). The real outcome is unchanged.

Methods study only: no strategy, no gate, no verdict change. Cached files are untrusted: run
with `python -I`.

    uv run python -I research/lib/commondosesize1.py real          # reproduction check
    uv run python -I research/lib/commondosesize1.py time S        # timing, 5 draws, no rates
    uv run python -I research/lib/commondosesize1.py run S 1000    # draws -> cache npz
    uv run python -I research/lib/commondosesize1.py report        # -> results/

Pure functions are tested offline in tests/test_commondosesize1.py.
"""

from __future__ import annotations

import math
import os
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wide45 as w  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
CELLS = ("S", "I", "A1", "A12")
N_OUT = 1000
N_IN = int(os.environ.get("N_IN", "1000"))
N_SURR = w.N_SURR
OUT_SEED = 7600
IN_S_SEED = 7_700_000
IN_I_SEED = 7_800_000
LEAK = 0.10
ROT = 24
REAL_T = 3.42
REAL_LEAN = 1.46
REAL_S95 = 2.93
LINE = 7.3
CHUNK = 250


# --- batched fit of a common dose (Frisch-Waugh + Driscoll-Kraay) ---


@dataclass(frozen=True)
class KFit:
    """The fixed part of `wide45.fit` at one shift k for a common dose on a month grid: rows
    (sorted by month) whose shifted month is a dose month, the grid index of each row's shifted
    dose, controls + dummies Z, y residualised on Z, and the DK period structure."""

    gi: np.ndarray  # (n,) grid index of month m - k per row
    z: np.ndarray  # (n, p)
    zinv: np.ndarray  # (p, p) inverse of Z'Z
    yr: np.ndarray  # (n,) 100 y residualised on Z
    starts: np.ndarray  # reduceat starts of each month's rows
    pidx: np.ndarray  # (T_present,) period index (month - first month) of each block
    nper: int
    lags: int


def kfit(
    rows: Sequence[w.Row], months: Sequence[int], dmonths: set[int], spec: w.Spec, k: int
) -> KFit:
    """Rows kept as `wide45.fit` keeps them for a common dose defined on `dmonths`."""
    pos = {m: j for j, m in enumerate(months)}
    keep = sorted((r for r in rows if r[1] - k in dmonths), key=lambda r: (r[1], r[0]))
    cs = sorted({r[0] for r in keep})
    ci = {c: j for j, c in enumerate(cs)}
    nc = 2 if spec.controls else 0
    nd = len(cs) if spec.dummies else 1
    z = np.zeros((len(keep), nc + nd))
    y = np.empty(len(keep))
    gi = np.empty(len(keep), dtype=int)
    per = np.empty(len(keep), dtype=int)
    for n, (i, m, yy, c12, c36) in enumerate(keep):
        if spec.controls:
            z[n, :2] = (c12, c36)
        z[n, nc + (ci[i] if spec.dummies else 0)] = 1.0
        y[n] = 100.0 * yy
        gi[n] = pos[m - k]
        per[n] = m
    zinv = np.linalg.inv(z.T @ z)
    yr = y - z @ (zinv @ (z.T @ y))
    starts = np.flatnonzero(np.r_[True, per[1:] != per[:-1]])
    p0 = per[starts] - per.min()
    return KFit(gi, z, zinv, yr, starts, p0, int(p0.max()) + 1, spec.lags)


def bt(kf: KFit, dg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(b, DK t) of the dose columns dg (grid x S), each fitted alone with Z."""
    d = dg[kf.gi]  # (n, S)
    dr = d - kf.z @ (kf.zinv @ (kf.z.T @ d))
    sxx = np.einsum("ns,ns->s", dr, dr)
    b = (dr.T @ kf.yr) / sxx
    u = dr * (kf.yr[:, None] - dr * b[None, :])
    h = np.zeros((kf.nper, dg.shape[1]))
    h[kf.pidx] = np.add.reduceat(u, kf.starts, axis=0)
    meat = np.einsum("ts,ts->s", h, h)
    for lag in range(1, kf.lags + 1):
        meat += 2.0 * (1 - lag / (kf.lags + 1)) * np.einsum("ts,ts->s", h[lag:], h[:-lag])
    t = b / np.sqrt(meat / sxx**2)
    return b, t


def bt_chunked(kf: KFit, dg: np.ndarray, chunk: int = CHUNK) -> tuple[np.ndarray, np.ndarray]:
    parts = [bt(kf, dg[:, j : j + chunk]) for j in range(0, dg.shape[1], chunk)]
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


# --- null doses and checks ---


def ar1(rng: np.random.Generator, n: int, phi: float, s: int) -> np.ndarray:
    """(n, s) Gaussian AR(1) with unit marginal SD, stationary start."""
    e = rng.standard_normal((n, s))
    x = np.empty((n, s))
    x[0] = e[0]
    c = math.sqrt(1 - phi**2)
    for j in range(1, n):
        x[j] = phi * x[j - 1] + c * e[j]
    return x


def corr_on(a: np.ndarray, b: np.ndarray, mask: np.ndarray) -> float:
    return float(np.corrcoef(a[mask], b[mask])[0, 1])


def best_rotation(d: np.ndarray, b: np.ndarray, mask: np.ndarray, width: int = ROT) -> float:
    """Largest corr(roll(d, s), b) over s in -width..width (circular on the grid), on mask."""
    return max(corr_on(np.roll(d, s), b, mask) for s in range(-width, width + 1))


def as_dict(months: Sequence[int], x: np.ndarray) -> dict[int, float]:
    return dict(zip(months, x.tolist(), strict=True))


@dataclass(frozen=True)
class Design:
    months: list[int]  # filled grid
    bfill: dict[int, float]
    b: dict[int, float]  # defined months only (gate span)
    mask: np.ndarray  # grid months where B is defined
    k0: KFit
    ks: list[KFit]
    rows: list[w.Row]


def draw_stats(
    ds: Design, dg: np.ndarray, ci: int, j0: int, bvec: np.ndarray
) -> dict[str, np.ndarray]:
    """W73's whole rule for each outer dose column of dg (grid x S); draw index j0 + column."""
    s = dg.shape[1]
    out: dict[str, np.ndarray] = {
        "b": np.empty(s),
        "t": np.empty(s),
        "shift": np.empty((s, len(ds.ks))),
        "iaaft": np.empty((s, N_SURR)),
        "s95": np.empty(s),
        "smed": np.empty(s),
        "acf1": np.empty(s),
        "r0": np.empty(s),
        "rot": np.empty(s),
    }
    b, t = bt(ds.k0, dg)
    out["b"], out["t"] = b, t
    for n, kf in enumerate(ds.ks):
        out["shift"][:, n] = bt(kf, dg)[1]
    for c in range(s):
        j = j0 + c
        dd = as_dict(ds.months, dg[:, c])
        sur = w.iaaft_doses(dd, ds.months, N_SURR, IN_I_SEED + 10_000 * ci + j)
        sg = np.array([[x[m] for x in sur] for m in ds.months])
        out["iaaft"][c] = bt(ds.k0, sg)[1]
        sx = w.s_doses(dd, ds.months, N_IN, IN_S_SEED + 10_000 * ci + j)
        st = bt_chunked(ds.k0, sx)[1]
        out["s95"][c] = w.s95(st.tolist())
        out["smed"][c] = float(np.median(st))
        out["acf1"][c] = w.acf(dd, ds.months, 1)
        out["r0"][c] = corr_on(dg[:, c], bvec, ds.mask)
        out["rot"][c] = best_rotation(dg[:, c], bvec, ds.mask)
    return out


def outer_doses(ds: Design, cell: str, n: int) -> np.ndarray:
    """(grid, n) outer null doses of a cell."""
    ci = CELLS.index(cell)
    seed = OUT_SEED + ci
    if cell == "S":
        return w.s_doses(ds.bfill, ds.months, n, seed)
    if cell == "I":
        sur = w.iaaft_doses(ds.bfill, ds.months, n, seed)
        return np.array([[x[m] for x in sur] for m in ds.months])
    lag = 1 if cell == "A1" else 12
    phi = w.acf(ds.bfill, ds.months, lag) ** (1.0 / lag)
    return ar1(np.random.default_rng(seed), len(ds.months), phi, n)


# --- rule rates from stored draws ---


def ranks(t: np.ndarray, plac: np.ndarray, sign: int) -> np.ndarray:
    """`wide45.rank_high` on the predicted side (sign +1) or the mirrored side (-1)."""
    return 1 + (sign * plac > sign * t[:, None]).sum(axis=1)


def components(d: Mapping[str, np.ndarray], sign: int, s_fixed: float) -> dict[str, np.ndarray]:
    """Boolean per draw for each reported condition (the full rule mirrors `wide45.passes`)."""
    t = sign * d["t"]
    tok = (sign * d["b"] > 0) & (t >= 2)
    rs = ranks(d["t"], d["shift"], sign) <= 2
    gate_i = d["acf1"] >= 0.8
    ri = ranks(d["t"], d["iaaft"], sign) <= 2
    ri_g = ri | ~gate_i
    sk = t > d["s95"]
    return {
        "t >= 2": tok,
        "|t| >= 2": np.abs(d["t"]) >= 2,
        "shifted rank alone": rs,
        "IAAFT rank alone": ri,
        "S kill alone": sk,
        "t + shifted": tok & rs,
        "t + IAAFT": tok & ri_g,
        "t + both ranks": tok & rs & ri_g,
        "full rule (nested S)": tok & rs & ri_g & sk,
        "full rule (S 95% fixed)": tok & rs & ri_g & (t > s_fixed),
    }


def rate(x: np.ndarray) -> tuple[float, float]:
    n = len(x)
    p = float(x.mean()) if n else math.nan
    return 100 * p, 100 * math.sqrt(p * (1 - p) / n) if n else math.nan


# --- data, run, report ---


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    p = w.cache() / "common-dose-size-1"
    p.mkdir(parents=True, exist_ok=True)
    return p


def design() -> Design:  # pragma: no cover - needs the cache
    vint = {c: w.load(w.hur_id(c)) for c in w.ECON}
    b, _ = w.prevalence(w.gate_flags(vint))
    bfill, months = w.filled(b, w.GATE_FIRST, w.GATE_LAST)
    if min(b) != months[0]:
        raise ValueError("B defined before the filled grid: placebo rows would differ")
    rets, rf = w.hh.load_rets(0)
    eu = w.hh.usd_excess(rets, rf)
    spec = w.Spec()
    rows = w.base_rows(eu, w.common(b), spec)
    bdef = {m: v for m, v in b.items() if m in bfill}
    dm = set(bdef)
    mask = np.array([m in dm for m in months])
    return Design(
        months,
        bfill,
        bdef,
        mask,
        kfit(rows, months, dm, spec, 0),
        [kfit(rows, months, dm, spec, k) for k in w.SHIFTS],
        rows,
    )


def real() -> str:  # pragma: no cover - needs the cache
    """Reproduction check against `wide45.fit` and W73's published numbers."""
    ds = design()
    spec = w.Spec()
    dose = w.common(ds.b)
    bg = np.array([[ds.bfill[m]] for m in ds.months])
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# common-dose-size-1 reproduction check, {now} UTC", ""]
    nd = int(ds.mask.sum())
    lines.append(f"Rows {len(ds.rows)}, grid {len(ds.months)} months, defined {nd}.")
    worst = 0.0
    for k, kf in [(0, ds.k0)] + [(k, ds.ks[w.SHIFTS.index(k)]) for k in (13, 33, 52)]:
        rb, rt, rn = w.fit(ds.rows, dose, spec, k)
        fb, ft = bt(kf, bg)
        worst = max(worst, abs(rb - fb[0]), abs(rt - ft[0]))
        lines.append(f"k {k}: wide45.fit b {rb:+.6f} t {rt:+.6f} rows {rn}; batched b "
                     f"{fb[0]:+.6f} t {ft[0]:+.6f} rows {len(kf.gi)}")  # fmt: skip
    sx = w.s_doses(ds.bfill, ds.months, w.N_S, w.S_SEED)
    for j in range(5):
        sd = w.common(w.only(as_dict(ds.months, sx[:, j]), ds.b))
        rb, rt, _ = w.fit(ds.rows, sd, spec)
        fb, ft = bt(ds.k0, sx[:, j : j + 1])
        worst = max(worst, abs(rb - fb[0]), abs(rt - ft[0]))
    st = bt_chunked(ds.k0, sx)[1]
    shift_t = np.array([bt(kf, bg)[1][0] for kf in ds.ks])
    ok = worst < 1e-6
    lines += [
        f"Largest |diff| (b, t) over k 0/13/33/52 and 5 S draws: {worst:.2e}: "
        f"{'OK' if ok else 'FAIL'}.",
        f"W73's S null (seed {w.S_SEED}, {w.N_S} draws) rebuilt: 95% |t| {w.s95(st.tolist()):.4f}, "
        f"P(|t| >= 2) {100 * float(np.mean(np.abs(st) >= 2)):.1f}%; shifted median "
        f"{float(np.median(shift_t)):+.3f}; acf1 {w.acf(ds.bfill, ds.months, 1):+.4f}, acf12 "
        f"{w.acf(ds.bfill, ds.months, 12):+.4f}.",
    ]
    if not ok:
        raise SystemExit("\n".join(lines))
    return "\n".join(lines)


def run(cell: str, n: int, tag: str = "") -> None:  # pragma: no cover - needs the cache
    ds = design()
    ci = CELLS.index(cell)
    dg = outer_doses(ds, cell, N_OUT)[:, :n]
    bvec = np.array([ds.bfill[m] for m in ds.months])
    path = cache_dir() / f"{cell}{tag}_nin{N_IN}.npz"
    parts: list[dict[str, np.ndarray]] = []
    t0 = time.time()
    block = 20
    for j0 in range(0, n, block):
        parts.append(draw_stats(ds, dg[:, j0 : j0 + block], ci, j0, bvec))
        done = min(j0 + block, n)
        merged = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
        if not tag:
            np.savez(path, **merged)
        print(f"{cell}: {done}/{n} draws, {time.time() - t0:.0f} s", flush=True)


def fq(x: np.ndarray, d: int = 2) -> str:
    q = np.quantile(x, [0.05, 0.5, 0.95])
    return f"{q[1]:+.{d}f} [{q[0]:+.{d}f}, {q[2]:+.{d}f}]"


def report() -> str:  # pragma: no cover - needs the cache
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# common-dose-size-1: size of W73's full rule on its own design ({now} UTC)", ""]
    lines += [
        "Null doses replace W73's B on W73's real rows (9,691 market-months, 21 markets, DK 18);",
        f"per draw the whole rule is re-run, the S kill nested ({N_IN} shared-phase draws of the "
        "null dose itself). Rates in % with MC SE; predicted side b > 0 unless marked. "
        f"Leak-free: draws with abs(r0) <= {LEAK:.2f}, r0 = corr(null dose, real B) at the real "
        "alignment.",
        "",
    ]
    data = {}
    for cell in CELLS:
        p = cache_dir() / f"{cell}_nin{N_IN}.npz"
        if p.exists():
            data[cell] = dict(np.load(p))
    names = list(components(next(iter(data.values())), 1, REAL_S95))
    hdr = "| Rate | " + " | ".join(f"{c} all | {c} leak-free" for c in data) + " |"
    lines += [hdr, "|---|" + "---:|---:|" * len(data)]
    for nm in names:
        cells = []
        for d in data.values():
            comp = components(d, 1, REAL_S95)[nm]
            lf = np.abs(d["r0"]) <= LEAK
            for x in (comp, comp[lf]):
                r, se = rate(x)
                cells.append(f"{r:.1f} ({se:.1f})")
        lines.append(f"| {nm} | " + " | ".join(cells) + " |")
    for nm in ("t + both ranks", "full rule (nested S)", "full rule (S 95% fixed)"):
        cells = []
        for d in data.values():
            comp = components(d, -1, REAL_S95)[nm]
            lf = np.abs(d["r0"]) <= LEAK
            cells += [f"{rate(x)[0]:.1f} ({rate(x)[1]:.1f})" for x in (comp, comp[lf])]
        lines.append(f"| mirrored b < 0: {nm} | " + " | ".join(cells) + " |")
    lines += ["", "## Per-cell distributions (median [5%, 95%])", ""]
    lines += [
        "| Cell | draws | leak-free | IAAFT gates | true t | S 95% abs t | share S95 > 2.93 | "
        "shifted median | share >= +1.46 | leak-free: shifted 95% / share >= +1.46 | "
        "IAAFT median | S median |",
        "|---|---:|---:|---:|---|---|---:|---|---:|---|---|---|",
    ]
    for cell, d in data.items():
        lf = np.abs(d["r0"]) <= LEAK
        sm = np.median(d["shift"], axis=1)
        im = np.median(d["iaaft"], axis=1)
        lines.append(
            f"| {cell} | {len(d['t'])} | {int(lf.sum())} | {100 * np.mean(d['acf1'] >= 0.8):.1f}% "
            f"| {fq(d['t'])} | {fq(d['s95'])} | {100 * np.mean(d['s95'] > REAL_S95):.1f}% | "
            f"{fq(sm)} | {100 * np.mean(sm >= REAL_LEAN):.1f}% | "
            f"{np.quantile(sm[lf], 0.95):+.2f} / {100 * np.mean(sm[lf] >= REAL_LEAN):.1f}% | "
            f"{fq(im)} | {fq(d['smed'])} |"
        )
    lines += [
        "",
        "Full rule, nested S minus S 95% fixed at 2.93 (points, SE). The SE of the difference "
        "is paired over the same draws (chosen after the run; the card did not fix it). With the "
        "per-rate MC SEs only A1 and A12 differ by more than 2 SE (S 1.1, I 0.6).",
    ]
    for cell, d in data.items():
        for sign in (1, -1):
            cp = components(d, sign, REAL_S95)
            df = cp["full rule (nested S)"].astype(float) - cp["full rule (S 95% fixed)"]
            se = 100 * df.std(ddof=1) / math.sqrt(len(df))
            lines.append(f"- {cell} {'b > 0' if sign > 0 else 'b < 0'}: "
                         f"{100 * df.mean():+.1f} (SE {se:.2f})")  # fmt: skip
    lines += [
        "",
        "Post hoc (after the card's run): t + shifted + S kill (nested), the rule a common-dose "
        "gate would face with acf1 < 0.8 (IAAFT shown only), b > 0, all / leak-free:",
    ]
    for cell, d in data.items():
        cp = components(d, 1, REAL_S95)
        x = cp["t + shifted"] & cp["S kill alone"]
        lf = np.abs(d["r0"]) <= LEAK
        (ra, sa), (rl, sl) = rate(x), rate(x[lf])
        lines.append(f"- {cell}: {ra:.1f} ({sa:.1f}) / {rl:.1f} ({sl:.1f})")
    lines += ["", "## Alignment check (r0 = corr(null dose, real B) at the real alignment)", ""]
    lines += [
        "| Cell | r0 SD | abs r0 > 0.3 | r0 > 0.8 | near-rotation (+-24 m, > 0.8) | corr(r0, t) | "
        "full nested: abs r0 <= 0.1 / > 0.1 / > 0.3 | shifted median: abs r0 <= 0.1 / > 0.3 |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for cell, d in data.items():
        r0 = d["r0"]
        full = components(d, 1, REAL_S95)["full rule (nested S)"]
        sm = np.median(d["shift"], axis=1)
        a = np.abs(r0)
        sub = [rate(full[m])[0] for m in (a <= LEAK, a > LEAK, a > 0.3)]
        lines.append(
            f"| {cell} | {r0.std(ddof=1):.3f} | {100 * np.mean(a > 0.3):.1f}% | "
            f"{100 * np.mean(r0 > 0.8):.1f}% | {100 * np.mean(d['rot'] > 0.8):.1f}% | "
            f"{np.corrcoef(r0, d['t'])[0, 1]:+.2f} | "
            + " / ".join(f"{v:.1f}" for v in sub)
            + f" (n {int((a > 0.3).sum())} > 0.3) | {np.median(sm[a <= LEAK]):+.2f} / "
            f"{(np.median(sm[a > 0.3]) if (a > 0.3).any() else math.nan):+.2f} |"
        )
    lines.append("")
    text = "\n".join(lines)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "common-dose-size-1.md").write_text(text + "\n")
    return text


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "real":
        txt = real()
        (RESULTS / "common-dose-size-1-real.md").write_text(txt + "\n")
        print(txt)
    elif argv[0] == "time":
        t0 = time.time()
        run(argv[1], 5, tag="_timing")
        print(f"timing: 5 draws {time.time() - t0:.1f} s (no rates)")
    elif argv[0] == "run":
        run(argv[1], int(argv[2]))
    elif argv[0] == "report":
        print(report())


if __name__ == "__main__":
    main(sys.argv[1:])
