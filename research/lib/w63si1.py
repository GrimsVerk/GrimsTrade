"""Lane w63-si-1 (research/cards/w63-si-1.md; card pushed before any number).

Descriptive only, no gate, no re-scoring. On W63's design: dose columns S, SI, iid (each 5,000
draws, the first 1,000 of each are outcome-swap-1's exactly) against the real outcome (O0),
outcome-swap-1's iid raw outcome (O1, continued), and three relative-level synthetic outcomes run
through W63's own m+3..m+14 window: O1r iid, O2 AR(1) matched to each market's lag-1 acf, O3 a
phase-randomised surrogate of each market's real monthly relative series (every acf lag kept).
The controls stay the real ones.

Imports (no copies): `outcomeswap1`, `panelsnull2`, `paneldksize1`, `inflmemxc1`, `hhcredit1`.
No download: cached files only (untrusted downloads: run with `python -I`).

    uv run python -I research/lib/w63si1.py          # -> research/results/w63-si-1.md
    uv run python -I research/lib/w63si1.py posthoc  # -> results/w63-si-1-posthoc.md
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import outcomeswap1 as os1  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2/-3)

OUT = HERE.parent / "results" / "w63-si-1.md"
N_DRAWS = 5000
CHUNK = 1000  # outcome-swap-1 drew 1,000 per call: chunks of 1,000 continue its streams
FRESH = 1000  # Q1 reads draws FRESH + 1 .. N_DRAWS
LANE = (6363, 63)
B_BOOT = 1000
LINE = 10.0
DOSES = ("S", "SI", "iid")
OUTS = ("O0", "O1", "O1r", "O2", "O3")
CHECK = {"SI_O0": 13.0, "S_O1": 9.3}  # outcome-swap-1, draws 1-1,000

p2 = os1.p2
mc_se = os1.mc_se


# ------------------------------------------------------------------ pure helpers


def acf(x: np.ndarray, lag: int) -> float:
    """Lag-`lag` autocorrelation of a 1-D series (demeaned, full-sample variance)."""
    v = np.asarray(x, dtype=float) - float(np.mean(x))
    return float((v[lag:] * v[:-lag]).sum() / (v * v).sum())


def iid_paths(rng: np.random.Generator, sd: float, t: int, n: int) -> np.ndarray:
    """(n, t) iid N(0, sd)."""
    out: np.ndarray = rng.normal(0.0, sd, (n, t))
    return out


def ar1_paths(rng: np.random.Generator, phi: float, sd: float, t: int, n: int) -> np.ndarray:
    """(n, t) Gaussian AR(1) with stationary SD `sd`, start from the stationary law."""
    e = rng.standard_normal((n, t))
    x = np.empty((n, t))
    x[:, 0] = sd * e[:, 0]
    s_e = sd * math.sqrt(max(1.0 - phi * phi, 0.0))
    for k in range(1, t):
        x[:, k] = phi * x[:, k - 1] + s_e * e[:, k]
    return x


def spectral_paths(rng: np.random.Generator, x: np.ndarray, n: int) -> np.ndarray:
    """(n, t) phase-randomised Fourier surrogates of x (demeaned): same periodogram, so every
    circular autocovariance and the SD are kept; one random phase per frequency and draw."""
    v = np.asarray(x, dtype=float) - float(np.mean(x))
    t = len(v)
    f = np.fft.rfft(v)
    th = rng.uniform(0, 2 * np.pi, (n, len(f)))
    th[:, 0] = 0.0
    if t % 2 == 0:
        th[:, -1] = 0.0
    out: np.ndarray = np.fft.irfft(f[None, :] * np.exp(1j * th), n=t, axis=1)
    return out


def joint_spectral_paths(
    rng: np.random.Generator, x: np.ndarray, n: int, shared: bool = True
) -> np.ndarray:
    """(n, t, m) phase-randomised surrogates of the columns of x (t, m), each demeaned. shared:
    one random phase per frequency and draw for all columns (every auto- and cross-covariance,
    same-period and lead-lag, kept); else one per column (only the autocovariances kept)."""
    v = np.asarray(x, dtype=float) - np.asarray(x, dtype=float).mean(axis=0)
    t, m = v.shape
    f = np.fft.rfft(v, axis=0)  # (nf, m)
    th = rng.uniform(0, 2 * np.pi, (n, f.shape[0], 1 if shared else m))
    th[:, 0] = 0.0
    if t % 2 == 0:
        th[:, -1] = 0.0
    out: np.ndarray = np.fft.irfft(f[None, :, :] * np.exp(1j * th), n=t, axis=1)
    return out


def window_sums(paths: np.ndarray, k0: int, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """(n, rows) sums of paths (n, t), whose column 0 is month k0, over months a .. b."""
    cs = np.concatenate([np.zeros((paths.shape[0], 1)), np.cumsum(paths, axis=1)], axis=1)
    out: np.ndarray = cs[:, b - k0 + 1] - cs[:, a - k0]
    return out


def boot_q_se(rng: np.random.Generator, t: np.ndarray, q: float = 0.95, b: int = B_BOOT) -> float:
    """Bootstrap SE of the q quantile of |t| (b resamples)."""
    a = np.abs(np.asarray(t, dtype=float))
    a = a[np.isfinite(a)]
    idx = rng.integers(0, len(a), (b, len(a)))
    return float(np.quantile(a[idx], q, axis=1).std(ddof=1))


def clear_line(n: int) -> float:
    """'Clearly over' the line: 10% + 2 SE at 10% with n draws."""
    return LINE + 2 * mc_se(LINE, n)


def q1(
    s_fresh: float,
    si_fresh: float,
    n_fresh: int,
    q_s: float,
    q_si: float,
    q_se_diff: float,
) -> str:
    """The card's Q1 label from the fresh-draw rates (in %) and the all-draw 95% |t|'s."""
    se = math.sqrt(mc_se(s_fresh, n_fresh) ** 2 + mc_se(si_fresh, n_fresh) ** 2)
    d = si_fresh - s_fresh
    if abs(d) < 2 * se:
        return "SI = S"
    if d <= -2 * se:
        return "S stricter"
    if q_si - q_s >= 2 * q_se_diff:
        return "SI stricter"
    return "SI stricter in rate only"


def _mean_se(r: Mapping[str, float], cells: Sequence[str], n: int) -> tuple[float, float]:
    vals = [r[c] for c in cells]
    se = math.sqrt(sum(mc_se(v, n) ** 2 for v in vals)) / len(vals)
    return sum(vals) / len(vals), se


def q2(r: Mapping[str, float], n: int) -> tuple[str, str]:
    """(label, outcome column read) from the all-draw rates r['S_O3'] etc. (in %)."""
    cl = clear_line(n)
    pm = {o: _mean_se(r, (f"S_{o}", f"SI_{o}"), n) for o in ("O1r", "O2", "O3", "O0")}
    x = "O2" if pm["O2"][0] > pm["O3"][0] else "O3"
    (p, sp), (p1, s1), (p0, s0) = pm[x], pm["O1r"], pm["O0"]

    def lifts(o: str) -> bool:
        return pm[o][0] - p1 >= 2 * math.hypot(pm[o][1], s1)

    # the card's order: the source first, then 'any outcome', then 'not the source', else
    # 'unresolved'; the lift test uses the pooled S/SI mean, as the card's 'P exceeds the mean'
    if r[f"S_{x}"] >= cl and r[f"SI_{x}"] >= cl and r[f"iid_{x}"] < LINE and lifts(x):
        full = abs(p - p0) < 2 * math.hypot(sp, s0)
        tail = "(fully)" if full else "(partly; the real path adds)"
        return f"persistent dose x persistent outcome: the source {tail}", x
    if r["iid_O3"] >= cl and r["iid_O2"] >= cl:
        return "dose x persistence of any outcome", x
    if not lifts("O2") and not lifts("O3"):
        return "not the source; the real path", x
    return "unresolved", x


def q3(q1_label: str, q2_label: str, si_x: float, s_x: float) -> str:
    """The card's Q3 reading."""
    if q1_label == "SI stricter" and q2_label.startswith("persistent") and si_x - s_x >= 0:
        return "favours proposing an SI kill line beside S for W63-type designs"
    if q1_label in ("SI = S", "S stricter"):
        return "no SI line (S's line suffices on this design)"
    if q1_label == "SI stricter":
        return "SI premium tied to the real path; no design rule"
    return "no SI line proposed (SI stricter in rate only)"


# ------------------------------------------------------------------ the run (needs the cache)


def run() -> str:  # pragma: no cover - needs the cache
    import hhcredit1 as hc
    import inflmemxc1 as im
    import paneldksize1 as pdk
    import panelsnull2 as ps2

    t_start = time.time()
    name = "W63"
    gi = ps2.GATES.index(name)
    g = ps2.load_gate(name)
    mk, p0, grid, mask = ps2.dose_grid(g.dose)
    rows = list(g.rows)
    _, t0, n0 = g.fit(rows, g.dose, 0)
    f63, real = os1.outcome_maker(name)
    yr = np.array(f63(real, rows))
    y0 = np.array([float(r[2]) for r in rows])
    ycheck = float(np.max(np.abs(yr - y0)))
    rel = im.relative(real, im.GATE)
    # per-market real relative arrays (contiguous, checked) and row index arrays
    ser: dict[str, tuple[int, np.ndarray]] = {}
    for c in im.GATE:
        ks = sorted(rel[c])
        assert ks[-1] - ks[0] + 1 == len(ks), c
        ser[c] = (ks[0], np.array([rel[c][k] for k in ks]))
    rix = {c: np.array([j for j, r in enumerate(rows) if r[0] == c]) for c in im.GATE}
    wins = {c: np.array([im.window(int(rows[j][1])) for j in rix[c]]) for c in im.GATE}
    # check: window sums of the real arrays give the rows' y
    yw = np.empty(len(rows))
    for c in im.GATE:
        k0, x = ser[c]
        yw[rix[c]] = window_sums(x[None, :], k0, wins[c][:, 0], wins[c][:, 1])[0]
    wcheck = float(np.max(np.abs(yw - y0)))
    phi = {c: acf(ser[c][1], 1) for c in im.GATE}
    sd = {c: float(np.std(ser[c][1])) for c in im.GATE}

    rng_s = np.random.default_rng([ps2.SEED, gi, 1])
    rng_si = np.random.default_rng([os1.LANE_SEED, gi, 1])
    rng_iid = np.random.default_rng([os1.LANE_SEED, gi, 4])
    rng_o1 = np.random.default_rng([os1.LANE_SEED, gi, 2])
    rng_syn = {o: np.random.default_rng([*LANE, k]) for k, o in enumerate(("O1r", "O2", "O3"), 1)}
    ts = {(d, o): np.full(N_DRAWS, np.nan) for d in DOSES for o in OUTS}
    ydiag: dict[str, list[np.ndarray]] = {o: [] for o in ("O1r", "O2", "O3")}
    stored = np.load(p8_guard(ps2.cache_dir() / f"{name}-S.npz"))["t"]
    lines_ok: list[str] = []
    for a in range(0, N_DRAWS, CHUNK):
        n = CHUNK
        xs = [
            pdk.shared_phase(rng_s, grid, mask, ps2.BATCH, demeaned=g.demeaned)
            for _ in range(n // ps2.BATCH)
        ]
        xd = {
            "S": np.concatenate(xs, axis=2),
            "SI": pdk.shared_phase(rng_si, grid, mask, n, demeaned=True, shared=False),
            "iid": os1.iid_dose(rng_iid, mask, n),
        }
        ys: dict[str, np.ndarray] = {
            "O1": np.array([f63(os1.iid_like(rng_o1, real), rows) for _ in range(n)])
        }
        for o in ("O1r", "O2", "O3"):
            y = np.empty((n, len(rows)))
            for c in im.GATE:
                k0, x = ser[c]
                if o == "O1r":
                    pth = iid_paths(rng_syn[o], sd[c], len(x), n)
                elif o == "O2":
                    pth = ar1_paths(rng_syn[o], phi[c], sd[c], len(x), n)
                else:
                    pth = spectral_paths(rng_syn[o], x, n)
                y[:, rix[c]] = window_sums(pth, k0, wins[c][:, 0], wins[c][:, 1])
            ys[o] = y
            ydiag[o].append(y[::50])
        for s0 in range(0, n, 100):  # dose dicts 100 at a time (memory)
            dd = {d: ps2.grid_doses(mk, p0, xd[d][:, :, s0 : s0 + 100], mask) for d in DOSES}
            for jj in range(len(dd["S"])):
                j = s0 + jj
                for o in OUTS:
                    rr = rows if o == "O0" else os1.swap_y(rows, ys[o][j])
                    for d in DOSES:
                        ts[(d, o)][a + j] = g.fit(rr, dd[d][jj], 0)[1]
        if a == 0:
            same = bool(np.allclose(ts[("S", "O0")][:CHUNK], stored, rtol=0, atol=1e-12))
            si0 = p2(ts[("SI", "O0")][:CHUNK])
            so1 = p2(ts[("S", "O1")][:CHUNK])
            lines_ok = [
                f"Record: t {t0:+.4f}, rows {n0:,}. Checks on draws 1-1,000: S x O0 t's equal "
                f"panel-snull-2's stored t's to 1e-12: **{'yes' if same else 'NO'}** "
                f"({p2(ts[('S', 'O0')][:CHUNK]):.1f}%); SI x O0 {si0:.1f}% (outcome-swap-1 "
                f"{CHECK['SI_O0']}%); S x O1 {so1:.1f}% (outcome-swap-1 {CHECK['S_O1']}%). "
                f"Outcome construction on the real panel: max abs difference {ycheck:.1e}; "
                f"relative-level window sums of the real series: {wcheck:.1e}.",
            ]
            print(lines_ok[0], flush=True)
            if (
                not same
                or abs(si0 - CHECK["SI_O0"]) > 0.05
                or abs(so1 - CHECK["S_O1"]) > 0.05
                or ycheck > 1e-9
                or wcheck > 1e-9
            ):
                return "\n".join([*lines_ok, "", "Not reproduced: no cell read (card)."]) + "\n"
        print(f"{a + n}/{N_DRAWS} {time.time() - t_start:.0f}s", flush=True)
    cdir = hc.cache() / "w63-si-1"
    cdir.mkdir(parents=True, exist_ok=True)
    keys = [f"{d}_{o}" for d in DOSES for o in OUTS]
    np.savez(cdir / "W63-t.npz", t=np.array([ts[(d, o)] for d in DOSES for o in OUTS]),
             keys=np.array(keys))  # fmt: skip

    # ---- table
    rng_b = np.random.default_rng([*LANE, 9])
    r: dict[str, float] = {}
    qv: dict[str, float] = {}
    qse: dict[str, float] = {}
    L = [
        f"# w63-si-1: SI vs S and persistent synthetic outcomes on W63's design, "
        f"{datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Card: `research/cards/w63-si-1.md`. 5,000 draws per cell; draw j of each dose column "
        "meets outcome draw j. Bold: oversized (>= 10%). Controls real in every cell. "
        "Descriptive only: no gate re-scored.",
        "",
        *lines_ok,
        "",
        "| dose | outcome | P(abs t >= 2) % (MC SE) | P(t <= -2) / P(t >= 2) | SD t | "
        "95% abs t (boot SE) |",
        "|---|---|---|---|---:|---|",
    ]
    for d in DOSES:
        for o in OUTS:
            t = ts[(d, o)]
            t = t[np.isfinite(t)]
            p = p2(t)
            k = f"{d}_{o}"
            r[k] = p
            qv[k] = float(np.quantile(np.abs(t), 0.95))
            qse[k] = boot_q_se(rng_b, t)
            bold = "**" if p >= LINE else ""
            L.append(
                f"| {d} | {o} | {bold}{p:.1f}{bold} ({mc_se(p, len(t)):.2f}) | "
                f"{100 * float((t <= -2).mean()):.1f} / {100 * float((t >= 2).mean()):.1f} | "
                f"{t.std(ddof=1):.2f} | {qv[k]:.2f} ({qse[k]:.3f}) |"
            )
    nf = N_DRAWS - FRESH
    sf = p2(ts[("S", "O0")][FRESH:])
    sif = p2(ts[("SI", "O0")][FRESH:])
    qd = math.hypot(qse["S_O0"], qse["SI_O0"])
    l1 = q1(sf, sif, nf, qv["S_O0"], qv["SI_O0"], qd)
    l2, xcol = q2(r, N_DRAWS)
    l3 = q3(l1, l2, r["SI_O3"], r["S_O3"])  # card: SI x O3 minus S x O3
    sed = math.hypot(mc_se(sf, nf), mc_se(sif, nf))
    L += [
        "",
        f"Fresh draws 1,001-5,000 (n {nf:,}): S x O0 {sf:.2f}%, SI x O0 {sif:.2f}%; D = "
        f"{sif - sf:+.2f} points, 2 SE of the difference {2 * sed:.2f}. Draws 1-1,000: S "
        f"{p2(ts[('S', 'O0')][:FRESH]):.1f}%, SI {p2(ts[('SI', 'O0')][:FRESH]):.1f}%. "
        f"95% abs t (all 5,000): S {qv['S_O0']:.3f}, SI {qv['SI_O0']:.3f}, difference "
        f"{qv['SI_O0'] - qv['S_O0']:+.3f}, 2 boot SE {2 * qd:.3f}.",
        "",
        f"**Q1: {l1}.**",
        "",
        f"**Q2 (column read {xcol}; clearly over = {clear_line(N_DRAWS):.2f}%): {l2}.**",
        "",
        f"**Q3: {l3}.**",
        "",
        "## Diagnostics (carded, shown, not read)",
        "",
        "| market | months | phi (acf 1) | acf 3 | acf 6 | acf 12 | acf 24 | SD % |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c in im.GATE:
        x = ser[c][1]
        L.append(
            f"| {c} | {len(x)} | {phi[c]:+.3f} | {acf(x, 3):+.3f} | {acf(x, 6):+.3f} | "
            f"{acf(x, 12):+.3f} | {acf(x, 24):+.3f} | {sd[c]:.2f} |"
        )

    def pooled(y: np.ndarray, lag: int) -> float:
        num = den = 0.0
        for c in im.GATE:
            ms = np.array([int(rows[j][1]) for j in rix[c]])
            v = y[rix[c]] - y[rix[c]].mean()
            pos = {m: i for i, m in enumerate(ms)}
            for i, m in enumerate(ms):
                if m + lag in pos:
                    num += v[i] * v[pos[m + lag]]
            den += float((v * v).sum())
        return num / den

    L += [
        "",
        "Pooled acf of the 12-month window outcome over the rows (O0 the real; synthetic: median "
        "over every 50th draw):",
        "",
        "| outcome | lag 1 | lag 12 | lag 24 |",
        "|---|---:|---:|---:|",
        f"| O0 | {pooled(y0, 1):+.3f} | {pooled(y0, 12):+.3f} | {pooled(y0, 24):+.3f} |",
    ]
    for o in ("O1r", "O2", "O3"):
        yy = np.concatenate(ydiag[o])
        cells = [float(np.median([pooled(v, lag) for v in yy])) for lag in (1, 12, 24)]
        L.append(f"| {o} | " + " | ".join(f"{v:+.3f}" for v in cells) + " |")
    L += ["", f"Run time {time.time() - t_start:.0f} s on one core."]
    return "\n".join(L) + "\n"


def posthoc() -> str:  # pragma: no cover - needs the cache
    """Post hoc (after the card's run; not carded). On the common span of the seven real monthly
    relative series (the latest first month to the latest last month; CH padded one month with
    its mean): O3c independent phases per
    market (O3 on the common span) and O4 one shared phase per frequency for all markets (keeps the
    real cross-market auto- and cross-covariances, random timing against the dose). The same dose
    draws as the card's run (same streams, 5,000 each)."""
    import inflmemxc1 as im
    import paneldksize1 as pdk
    import panelsnull2 as ps2

    t_start = time.time()
    gi = ps2.GATES.index("W63")
    g = ps2.load_gate("W63")
    mk, p0, grid, mask = ps2.dose_grid(g.dose)
    rows = list(g.rows)
    _, real = os1.outcome_maker("W63")
    rel = im.relative(real, im.GATE)
    k0 = max(min(rel[c]) for c in im.GATE)
    k1 = max(max(rel[c]) for c in im.GATE)
    mu = {c: float(np.mean(list(rel[c].values()))) for c in im.GATE}
    pads = sum(k not in rel[c] for c in im.GATE for k in range(k0, k1 + 1))
    # a market missing a month of the span (CH ends one month early) gets its own mean there
    xm = np.array([[rel[c].get(k, mu[c]) for c in im.GATE] for k in range(k0, k1 + 1)])
    rix = {c: np.array([j for j, r in enumerate(rows) if r[0] == c]) for c in im.GATE}
    wins = {c: np.array([im.window(int(rows[j][1])) for j in rix[c]]) for c in im.GATE}
    assert all(wins[c].min() >= k0 and wins[c].max() <= k1 for c in im.GATE)
    rng_s = np.random.default_rng([ps2.SEED, gi, 1])
    rng_si = np.random.default_rng([os1.LANE_SEED, gi, 1])
    rng_iid = np.random.default_rng([os1.LANE_SEED, gi, 4])
    rng_o = {"O3c": np.random.default_rng([*LANE, 4]), "O4": np.random.default_rng([*LANE, 5])}
    outs = ("O3c", "O4")
    ts = {(d, o): np.full(N_DRAWS, np.nan) for d in DOSES for o in outs}
    for a in range(0, N_DRAWS, CHUNK):
        n = CHUNK
        xs = [
            pdk.shared_phase(rng_s, grid, mask, ps2.BATCH, demeaned=g.demeaned)
            for _ in range(n // ps2.BATCH)
        ]
        xd = {
            "S": np.concatenate(xs, axis=2),
            "SI": pdk.shared_phase(rng_si, grid, mask, n, demeaned=True, shared=False),
            "iid": os1.iid_dose(rng_iid, mask, n),
        }
        ys = {}
        for o in outs:
            pth = joint_spectral_paths(rng_o[o], xm, n, shared=o == "O4")
            y = np.empty((n, len(rows)))
            for j, c in enumerate(im.GATE):
                y[:, rix[c]] = window_sums(pth[:, :, j], k0, wins[c][:, 0], wins[c][:, 1])
            ys[o] = y
        for s0 in range(0, n, 100):
            dd = {d: ps2.grid_doses(mk, p0, xd[d][:, :, s0 : s0 + 100], mask) for d in DOSES}
            for jj in range(len(dd["S"])):
                for o in outs:
                    rr = os1.swap_y(rows, ys[o][s0 + jj])
                    for d in DOSES:
                        ts[(d, o)][a + s0 + jj] = g.fit(rr, dd[d][jj], 0)[1]
        print(f"posthoc {a + n}/{N_DRAWS} {time.time() - t_start:.0f}s", flush=True)
    rng_b = np.random.default_rng([*LANE, 19])
    L = [
        f"# w63-si-1: post hoc outcome cells, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Post hoc (after the card's run; not carded). Common span of the seven real monthly "
        f"relative series: months {k0 // 12}-{k0 % 12 + 1:02d} to {k1 // 12}-{k1 % 12 + 1:02d} "
        f"({k1 - k0 + 1} months; every row's window inside; {pads} market-month(s) missing in "
        "the span padded with the market's mean, never inside one of its rows' windows). O3c: "
        "independent phases per market "
        "(O3 on this span). O4: one shared phase per frequency for all seven markets (keeps every "
        "real cross-market auto- and cross-covariance; random timing against the dose). Same "
        "dose draws as the card's run. 5,000 draws per cell; controls real.",
        "",
        "| dose | outcome | P(abs t >= 2) % (MC SE) | P(t <= -2) / P(t >= 2) | SD t | "
        "95% abs t (boot SE) |",
        "|---|---|---|---|---:|---|",
    ]
    for d in DOSES:
        for o in outs:
            t = ts[(d, o)]
            t = t[np.isfinite(t)]
            p = p2(t)
            bold = "**" if p >= LINE else ""
            L.append(
                f"| {d} | {o} | {bold}{p:.1f}{bold} ({mc_se(p, len(t)):.2f}) | "
                f"{100 * float((t <= -2).mean()):.1f} / {100 * float((t >= 2).mean()):.1f} | "
                f"{t.std(ddof=1):.2f} | {float(np.quantile(np.abs(t), 0.95)):.2f} "
                f"({boot_q_se(rng_b, t):.3f}) |"
            )
    L += ["", f"Run time {time.time() - t_start:.0f} s on one core."]
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if list(argv) == ["posthoc"]:
        txt = posthoc()
        (OUT.parent / "w63-si-1-posthoc.md").write_text(txt)
        print(txt)
        return
    txt = run()
    OUT.write_text(txt)
    print(txt)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
