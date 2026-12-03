"""Lane dk-bspec-1: which feature of B's spectrum makes the DK t oversized on W73's design
(research/cards/dk-bspec-1.md; card pushed before this script's first run).

Each null dose replaces W73's common dose B on W73's real rows (21 French markets' USD log
excess over m+1..m+12, controls, market dummies, DK 18) and only the DK t at the real alignment
is kept. Dose cells: S (shared-phase surrogate of B, rank-remapped), G (Gaussian
phase-randomised surrogate with B's periodogram), A1 / A2 / A24 (Yule-Walker AR(p) on B's acf),
GL / GH (G on the low / high Fourier bins only), FD (ARFIMA(0, d, 0), GPH d), U (AR(1) 0.99).
iid-outcome control cells S, G, A1, A24.

Methods study only: no strategy, no gate, no verdict change. Cached files are untrusted: run
with `python -I`.

    uv run python -I research/lib/dkbspec1.py run      # -> cache npz + results/dk-bspec-1.md

Pure functions are tested offline in tests/test_dkbspec1.py.
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import commondosesize1 as c  # noqa: E402
import wide45 as w  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
CELLS = ("S", "G", "A1", "A2", "A24", "GL", "GH", "FD", "U")
IID_CELLS = ("S", "G", "A1", "A24")
N = 10_000
DOSE_SEED = 7900
IID_SEED = 7950
LOW_BINS = 8  # j = 1..8 of 486: periods >= 60.75 months
U_PHI = 0.99
FD_BURN = 2000
D_CAP = 0.49
CHUNK = 250
LINE = 6.5
NOM2 = 4.55
LAGS = (1, 2, 12, 24, 36, 60)


# --- dose generators (grid x n) ---


def phase_surrogates(
    x: np.ndarray, rng: np.random.Generator, n: int, keep: np.ndarray | None = None
) -> np.ndarray:
    """(len(x), n) Gaussian phase-randomised surrogates with x's FFT amplitudes (mean removed);
    `keep` (bool over rfft bins) zeroes the amplitudes of the other bins."""
    g = len(x)
    amp = np.abs(np.fft.rfft(x - x.mean()))
    amp[0] = 0.0
    if keep is not None:
        amp = np.where(keep, amp, 0.0)
    ph = rng.uniform(0.0, 2 * math.pi, (len(amp), n))
    f = amp[:, None] * np.exp(1j * ph)
    if g % 2 == 0:  # Nyquist bin real
        f[-1] = amp[-1] * np.sign(np.cos(ph[-1]))
    return np.fft.irfft(f, n=g, axis=0)


def band(g: int, lo: int, hi: int) -> np.ndarray:
    """Bool over rfft bins of a length-g series: True for lo <= j <= hi."""
    j = np.arange(g // 2 + 1)
    return (j >= lo) & (j <= hi)


def acf_vec(x: np.ndarray, lags: int) -> np.ndarray:
    """Sample acf at lags 1..lags (mean removed, biased denominator, as `wide45.acf`)."""
    y = x - x.mean()
    d = y @ y
    return np.array([y[k:] @ y[:-k] / d for k in range(1, lags + 1)])


def yule_walker(r: np.ndarray) -> np.ndarray:
    """AR(p) coefficients from acf r[0..p-1] = lags 1..p."""
    p = len(r)
    full = np.r_[1.0, r]
    toe = np.array([[full[abs(i - j)] for j in range(p)] for i in range(p)])
    return np.linalg.solve(toe, r)


def ar_sim(rng: np.random.Generator, a: np.ndarray, g: int, n: int, burn: int = 1000) -> np.ndarray:
    """(g, n) AR(p) paths with coefficients a after `burn` steps."""
    p = len(a)
    e = rng.standard_normal((g + burn, n))
    x = np.zeros((g + burn, n))
    for t in range(g + burn):
        acc = e[t].copy()
        for k in range(1, min(p, t) + 1):
            acc += a[k - 1] * x[t - k]
        x[t] = acc
    return x[burn:]


def gph(x: np.ndarray, m: int) -> float:
    """GPH log-periodogram estimate of d on bins 1..m."""
    g = len(x)
    i = np.abs(np.fft.rfft(x - x.mean())) ** 2
    om = 2 * math.pi * np.arange(1, m + 1) / g
    reg = -np.log(4 * np.sin(om / 2) ** 2)
    yy = np.log(i[1 : m + 1])
    rc = reg - reg.mean()
    return float(rc @ (yy - yy.mean()) / (rc @ rc))


def fd_weights(d: float, k: int) -> np.ndarray:
    """MA(inf) weights of (1 - L)^-d, psi_0..psi_k."""
    psi = np.empty(k + 1)
    psi[0] = 1.0
    for j in range(1, k + 1):
        psi[j] = psi[j - 1] * (j - 1 + d) / j
    return psi


def fd_sim(rng: np.random.Generator, d: float, g: int, n: int, burn: int = FD_BURN) -> np.ndarray:
    """(g, n) ARFIMA(0, d, 0) by the truncated MA(inf) (burn lags)."""
    psi = fd_weights(d, burn)
    L = 2 * (g + burn)
    fp = np.fft.rfft(psi, L)[:, None]
    parts = []
    for j in range(0, n, 1000):
        e = rng.standard_normal((g + burn, min(1000, n - j)))
        conv = np.fft.irfft(np.fft.rfft(e, L, axis=0) * fp, L, axis=0)
        parts.append(conv[burn : burn + g])
    return np.concatenate(parts, axis=1)


# --- spectra for the nu diagnostic ---


def ar_spec(a: np.ndarray, om: np.ndarray) -> np.ndarray:
    k = np.arange(1, len(a) + 1)
    return 1.0 / np.abs(1 - np.exp(-1j * np.outer(om, k)) @ a) ** 2


def nu(fd: np.ndarray, iu: np.ndarray) -> float:
    """Effective number of frequencies of the dose x outcome cross product."""
    p = fd * iu
    return float(p.sum() ** 2 / (p @ p))


# --- fits ---


def bt_y(kf: c.KFit, dg: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(b, DK t) of dose column s against outcome column s (rows x S), Z partialled out."""
    d = dg[kf.gi]
    dr = d - kf.z @ (kf.zinv @ (kf.z.T @ d))
    yr = y - kf.z @ (kf.zinv @ (kf.z.T @ y))
    sxx = np.einsum("ns,ns->s", dr, dr)
    b = np.einsum("ns,ns->s", dr, yr) / sxx
    u = dr * (yr - dr * b[None, :])
    h = np.zeros((kf.nper, dg.shape[1]))
    h[kf.pidx] = np.add.reduceat(u, kf.starts, axis=0)
    meat = np.einsum("ts,ts->s", h, h)
    for lag in range(1, kf.lags + 1):
        meat += 2.0 * (1 - lag / (kf.lags + 1)) * np.einsum("ts,ts->s", h[lag:], h[:-lag])
    return b, b / np.sqrt(meat / sxx**2)


def rate(x: np.ndarray) -> tuple[float, float]:
    p = float(x.mean())
    return 100 * p, 100 * math.sqrt(p * (1 - p) / len(x))


def closure(
    r: np.ndarray, a1: np.ndarray, ref: np.ndarray, reps: int = 1000
) -> tuple[float, float]:
    """g = (mean r - mean a1) / (mean ref - mean a1) and its bootstrap SE over draws."""
    rng = np.random.default_rng(0)

    def g(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> float:
        return float((x.mean() - y.mean()) / (z.mean() - y.mean()))

    bs = [
        g(rng.choice(r, len(r)), rng.choice(a1, len(a1)), rng.choice(ref, len(ref)))
        for _ in range(reps)
    ]
    return g(r, a1, ref), float(np.std(bs, ddof=1))


# --- run ---


class Models:
    def __init__(self, bg: np.ndarray) -> None:
        self.bg = bg
        self.g = len(bg)
        r = acf_vec(bg, 24)
        self.phi1 = float(r[0])
        self.a2 = yule_walker(r[:2])
        self.a24 = yule_walker(r)
        self.d = min(gph(bg, int(math.floor(self.g**0.5))), D_CAP)
        self.lo = band(self.g, 1, LOW_BINS)
        self.hi = band(self.g, LOW_BINS + 1, self.g // 2)

    def doses(self, ds: c.Design, cell: str, n: int) -> np.ndarray:
        rng = np.random.default_rng(DOSE_SEED + CELLS.index(cell))
        if cell == "S":
            return w.s_doses(ds.bfill, ds.months, n, DOSE_SEED + CELLS.index(cell))
        if cell == "G":
            return phase_surrogates(self.bg, rng, n)
        if cell == "GL":
            return phase_surrogates(self.bg, rng, n, self.lo)
        if cell == "GH":
            return phase_surrogates(self.bg, rng, n, self.hi)
        if cell == "A1":
            return c.ar1(rng, self.g, self.phi1, n)
        if cell == "A2":
            return ar_sim(rng, self.a2, self.g, n)
        if cell == "A24":
            return ar_sim(rng, self.a24, self.g, n)
        if cell == "FD":
            return fd_sim(rng, self.d, self.g, n)
        if cell == "U":
            return c.ar1(rng, self.g, U_PHI, n)
        raise ValueError(cell)

    def spec(self, cell: str, om: np.ndarray, j: np.ndarray) -> np.ndarray:
        per = np.abs(np.fft.rfft(self.bg - self.bg.mean())) ** 2
        if cell in ("S", "G"):
            return per[j]
        if cell == "GL":
            return np.where(self.lo, per, 0.0)[j]
        if cell == "GH":
            return np.where(self.hi, per, 0.0)[j]
        if cell == "A1":
            return ar_spec(np.array([self.phi1]), om)
        if cell == "A2":
            return ar_spec(self.a2, om)
        if cell == "A24":
            return ar_spec(self.a24, om)
        if cell == "FD":
            return np.abs(2 * np.sin(om / 2)) ** (-2 * self.d)
        if cell == "U":
            return ar_spec(np.array([U_PHI]), om)
        raise ValueError(cell)


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    p = w.cache() / "dk-bspec-1"
    p.mkdir(parents=True, exist_ok=True)
    return p


def fit_cell(
    ds: c.Design, dg: np.ndarray, bvec: np.ndarray, iid_seed: int | None
) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    bs, ts, r0 = [], [], []
    rng = np.random.default_rng(iid_seed) if iid_seed is not None else None
    for j in range(0, dg.shape[1], CHUNK):
        part = dg[:, j : j + CHUNK]
        if rng is None:
            b, t = c.bt(ds.k0, part)
        else:
            y = rng.standard_normal((len(ds.k0.gi), part.shape[1]))
            b, t = bt_y(ds.k0, part, y)
        bs.append(b)
        ts.append(t)
        m = ds.mask
        pm = part[m] - part[m].mean(axis=0)
        bm = bvec[m] - bvec[m].mean()
        r0.append((bm @ pm) / np.sqrt((bm @ bm) * np.einsum("ns,ns->s", pm, pm)))
    return {"b": np.concatenate(bs), "t": np.concatenate(ts), "r0": np.concatenate(r0)}


def run() -> str:  # pragma: no cover - needs the cache
    t0 = time.time()
    ds = c.design()
    bg = np.array([ds.bfill[m] for m in ds.months])
    fb, ft = c.bt(ds.k0, bg[:, None])
    mod = Models(bg)
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    out = [f"# dk-bspec-1: DK t size on W73's design by dose spectrum ({now} UTC)", ""]
    out.append(
        f"Reproduction: rows {len(ds.rows)}, grid {len(ds.months)}, real B b {fb[0]:+.6f} "
        f"t {ft[0]:+.6f} (W73: +21.06, +3.42). Models: acf1 {mod.phi1:.4f}; AR(2) "
        f"{np.round(mod.a2, 4).tolist()}; AR(24) sum of coefficients {mod.a24.sum():.4f}, max "
        f"root modulus {np.abs(np.roots(np.r_[1, -mod.a24])).max():.4f}; GPH d (bins 1..22) "
        f"{mod.d:.4f} (cap {D_CAP}); GL bins 1..{LOW_BINS}, share of B's variance in them "
        f"{_share(bg, mod.lo):.3f}. {N} draws per cell."
    )
    if abs(fb[0] - 21.061851) > 1e-4 or abs(ft[0] - 3.419069) > 1e-4:
        raise SystemExit("\n".join(out) + "\nREPRODUCTION FAIL")
    bvec = bg
    res: dict[str, dict[str, np.ndarray]] = {}
    acfs: dict[str, np.ndarray] = {}
    for cell in CELLS:
        dg = mod.doses(ds, cell, N)
        acfs[cell] = np.mean([acf_vec(dg[:, s], 60) for s in range(200)], axis=0)
        res[cell] = fit_cell(ds, dg, bvec, None)
        if cell in IID_CELLS:
            res[cell + "-iid"] = fit_cell(ds, dg, bvec, IID_SEED + CELLS.index(cell))
        print(f"{cell}: {time.time() - t0:.0f} s", flush=True)
    np.savez(
        cache_dir() / "draws.npz", **{f"{k}:{f}": v for k, d in res.items() for f, v in d.items()}
    )
    # nu diagnostic: real outcome's monthly sum of residualised y
    kf = ds.k0
    h0 = np.zeros(kf.nper)
    h0[kf.pidx] = np.add.reduceat(kf.yr, kf.starts)
    gu = kf.nper
    jj = np.arange(1, gu // 2 + 1)
    iu = np.abs(np.fft.rfft(h0 - h0.mean()))[jj] ** 2
    om = 2 * math.pi * jj / gu
    same = gu == mod.g
    out += ["", f"Outcome grid {gu} months (same as the dose grid: {same}).", ""]
    out += [
        "| Cell | outcome | abs t >= 2 | t >= 2, b > 0 | t <= -2 | 95% abs t | r0 SD | "
        "gap closure g (SE) | nu |",
        "|---|---|---:|---:|---:|---:|---:|---|---:|",
    ]
    a1 = np.abs(res["A1"]["t"]) >= 2
    ref = np.abs(res["G"]["t"]) >= 2
    for key, d in res.items():
        t = d["t"]
        x2 = np.abs(t) >= 2
        r2, s2 = rate(x2)
        rp, sp = rate((t >= 2) & (d["b"] > 0))
        rn, sn = rate(t <= -2)
        cell = key.removesuffix("-iid")
        gtxt = ""
        if not key.endswith("-iid") and cell not in ("A1", "G"):
            gv, gs = closure(x2, a1, ref)
            gtxt = f"{gv:+.2f} ({gs:.2f})"
        ntxt = ""
        if not key.endswith("-iid") and (same or cell not in ("S", "G", "GL", "GH")):
            ntxt = f"{nu(mod.spec(cell, om, jj), iu):.1f}"
        out.append(
            f"| {cell} | {'iid' if key.endswith('-iid') else 'real'} | {r2:.2f} ({s2:.2f}) | "
            f"{rp:.2f} ({sp:.2f}) | {rn:.2f} ({sn:.2f}) | {np.quantile(np.abs(t), 0.95):.2f} | "
            f"{d['r0'].std(ddof=1):.3f} | {gtxt} | {ntxt} |"
        )
    s = res["S"]
    lf = np.abs(s["r0"]) <= 0.10
    out += [
        "",
        f"S leak-free (abs r0 <= 0.10, {int(lf.sum())} draws): abs t >= 2 "
        f"{rate(np.abs(s['t'][lf]) >= 2)[0]:.2f} ({rate(np.abs(s['t'][lf]) >= 2)[1]:.2f}), "
        f"t >= 2 b > 0 {rate((s['t'][lf] >= 2) & (s['b'][lf] > 0))[0]:.2f}. "
        f"G leak-free ({int((np.abs(res['G']['r0']) <= 0.1).sum())} draws): abs t >= 2 "
        f"{rate(np.abs(res['G']['t'][np.abs(res['G']['r0']) <= 0.1]) >= 2)[0]:.2f}.",
        "",
        f"S minus G (abs t >= 2): {rate(np.abs(s['t']) >= 2)[0] - rate(ref)[0]:+.2f} points "
        f"(SE {math.hypot(rate(np.abs(s['t']) >= 2)[1], rate(ref)[1]):.2f}).",
        "",
        "## acf of the dose models (mean over 200 draws) beside B",
        "",
        "| Series | " + " | ".join(f"lag {k}" for k in LAGS) + " |",
        "|---|" + "---:|" * len(LAGS),
    ]
    rb = acf_vec(bg, 60)
    out.append("| B | " + " | ".join(f"{rb[k - 1]:+.3f}" for k in LAGS) + " |")
    for cell, a in acfs.items():
        out.append(f"| {cell} | " + " | ".join(f"{a[k - 1]:+.3f}" for k in LAGS) + " |")
    out += ["", f"Run time {time.time() - t0:.0f} s.", ""]
    text = "\n".join(out)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "dk-bspec-1.md").write_text(text + "\n")
    return text


def _share(x: np.ndarray, keep: np.ndarray) -> float:
    p = np.abs(np.fft.rfft(x - x.mean())) ** 2
    p[0] = 0
    if len(x) % 2 == 0:
        p[1:-1] *= 2
    else:
        p[1:] *= 2
    return float(p[keep].sum() / p.sum())


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv and argv[0] == "run":
        print(run())
    elif argv and argv[0] == "posthoc":
        print(posthoc())


# --- post hoc (after the card's run; not card labels) ---


def fejer(n: int, lags: int) -> np.ndarray:
    """Spectral weights over circular bin offsets of the Bartlett lag window (sum 1)."""
    k = np.arange(n)
    lw = np.arange(1, lags + 1)
    wts = 1 - lw / (lags + 1)
    return (1 + 2 * np.cos(2 * math.pi * np.outer(k, lw) / n) @ wts) / n


def ratio(p: np.ndarray, iu2: np.ndarray, iu2s: np.ndarray) -> np.ndarray:
    """R = sum_j P_j I_U(j) / sum_j P_j smoothed I_U(j), per column of p (bins x S)."""
    return (iu2 @ p) / (iu2s @ p)


def complex_gauss(amp2: np.ndarray, rng: np.random.Generator, g: int, n: int) -> np.ndarray:
    """(g, n) Gaussian series whose expected periodogram is amp2 (rfft bins, mean bin 0)."""
    z = (rng.standard_normal((len(amp2), n)) + 1j * rng.standard_normal((len(amp2), n))) / 2**0.5
    f = np.sqrt(amp2)[:, None] * z
    f[0] = 0
    if g % 2 == 0:
        f[-1] = f[-1].real * 2**0.5
    return np.fft.irfft(f, n=g, axis=0)


def posthoc() -> str:  # pragma: no cover - needs the cache
    ds = c.design()
    bg = np.array([ds.bfill[m] for m in ds.months])
    mod = Models(bg)
    g = mod.g
    kf = ds.k0
    h0 = np.zeros(kf.nper)
    h0[kf.pidx] = np.add.reduceat(kf.yr, kf.starts)
    full = np.abs(np.fft.fft(h0 - h0.mean())) ** 2
    sm = np.real(np.fft.ifft(np.fft.fft(full) * np.fft.fft(fejer(g, kf.lags))))
    nb = g // 2 + 1
    iu2, iu2s = full[:nb], sm[:nb]
    per = np.abs(np.fft.rfft(bg - bg.mean())) ** 2
    per[0] = 0
    out = ["# dk-bspec-1 post hoc (after the card's run; not card labels)", ""]
    out.append(
        "R = sum_j P_j I_U(j) / sum_j P_j Ibar_U(j): dose power P_j against the real outcome's "
        "periodogram I_U (monthly sum of residualised y) and its Bartlett(18)-smoothed version "
        "Ibar_U (what DK's long-run variance sees near each dose frequency, ignoring the "
        "partialling of the dose on controls and dummies). sqrt(R) approximates the SD of the "
        "DK t when the dose's phases are random. Per-draw R from each draw's own periodogram "
        "(first 2,000 draws of each cell, same seeds as the card's run)."
    )
    out += ["", f"Real B: R {ratio(per[:, None], iu2, iu2s)[0]:.2f}.", ""]
    out += [
        "| Cell | draws | abs t >= 2 | SD of t | median R [5%, 95%] "
        "| sqrt(mean R) | corr(R, t^2) |",
        "|---|---:|---:|---:|---|---:|---:|",
    ]
    cells: dict[str, np.ndarray] = {}
    for cell in CELLS:
        cells[cell] = mod.doses(ds, cell, N)[:, :2000]
    rng = np.random.default_rng(8100)
    cells["GR (B periodogram x exp(1))"] = complex_gauss(per, rng, g, 10_000)
    rng = np.random.default_rng(8200)
    blocks = []
    for _ in range(20):
        other = ar_sim(rng, mod.a24, g, 1)[:, 0]
        blocks.append(phase_surrogates(other, rng, 500))
    cells["GO (fixed amplitudes of 20 AR(24) draws, 500 each)"] = np.concatenate(blocks, axis=1)
    for name, dg in cells.items():
        b, t = c.bt_chunked(kf, dg)
        p = np.abs(np.fft.rfft(dg - dg.mean(axis=0), axis=0)) ** 2
        p[0] = 0
        r = ratio(p, iu2, iu2s)
        q = np.quantile(r, [0.05, 0.5, 0.95])
        cr = np.corrcoef(r, t**2)[0, 1] if r.std() > 1e-9 else math.nan
        r2, s2 = rate(np.abs(t) >= 2)
        out.append(
            f"| {name} | {dg.shape[1]} | {r2:.2f} ({s2:.2f}) | {t.std(ddof=1):.2f} | "
            f"{q[1]:.2f} [{q[0]:.2f}, {q[2]:.2f}] | {math.sqrt(r.mean()):.2f} | {cr:+.2f} |"
        )
    # where B's power sits against the outcome's excess over its smooth version
    top = np.argsort(per)[::-1][:8]
    out += ["", "B's eight largest periodogram bins (share of B's power; I_U / Ibar_U there):", ""]
    out.append(
        ", ".join(
            f"j {j} ({g / j:.0f} m): {per[j] / per.sum():.3f}; {iu2[j] / iu2s[j]:.2f}" for j in top
        )
    )
    out.append("")
    text = "\n".join(out)
    (RESULTS / "dk-bspec-1-posthoc.md").write_text(text + "\n")
    return text


if __name__ == "__main__":
    main(sys.argv[1:])
