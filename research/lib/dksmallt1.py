"""Lane dk-smallt-1 (research/cards/dk-smallt-1.md; card pushed before any number).

Descriptive only, no gate, no re-scoring. Small-T corrections for the panel gates' Driscoll-
Kraay t, simulated on W38's and W39's designs (JST annual, 2 DK lags, T 30 / 88 outcome years)
and W53's for contrast (BIS quarterly, 6 lags, T 187): (a) fixed-b Bartlett critical values
(`grimstrade.forward._ref`, Kiefer-Vogelsang with a Student-t approximation; and the fixed-b
asymptotic value by simulation), (b) t with T - 1 or T - k degrees of freedom, (c) a restricted
wild bootstrap clustered by period (Rademacher, B = 399, bootstrap-t on the DK t). Size under
S (shared-phase of the gate's own dose) and iid doses against iid, AR(1) and the real outcome;
power at a planted effect of 2.8 null SDs of b; and the S-null kill condition (nested S of each
draw's own dose) on top.

Imports (no copies): `paneldksize1` (shared_phase, load_gate), `panelsnull2` (load_gate,
dose_grid, pooled_corr, seeds), `gatenull5` (Panel, sub, dk_t, row_values), `paneltdrop1`
(capture_design), `hhcredit1` (cache), `grimstrade.forward` (_ref, t_ppf). No download:
cached inputs only (untrusted downloads: run with `python -I`).

    uv run python -I research/lib/dksmallt1.py real          # reproduction + critical values
    uv run python -I research/lib/dksmallt1.py run W38       # cells -> cache npz
    uv run python -I research/lib/dksmallt1.py report        # -> research/results/dk-smallt-1.md
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import gatenull5 as g5  # noqa: E402
import paneldksize1 as pdk  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

from grimstrade import forward  # noqa: E402

RESULTS = HERE.parent / "results"
LANE_SEED = 3811
DESIGNS = ("W38", "W39", "W53")
N_DRAWS = 2000
N_NEST = 500
N_NEST_S = 399
B_BOOT = 399
DELTA = 2.8
AR_RHO = 0.5
S_BATCH = 25  # the earlier lanes' S batch size (needed to regenerate their draws)
REPRO_TOL = 1e-6  # rebuilt t vs the gate's own fit
REC_TOL = 5e-5  # vs the records, given to 4 decimals
RECORDS = {"W38": (-1.8753, 355), "W39": (0.1734, 1285), "W53": (-2.7122, 3114)}
S_TOL = 1e-8
LEAK = 0.95
KEEP, MIS, CONS = 6.0, 7.3, 3.5  # size line (%), 2,000 draws
KEEP_N, MIS_N = 7.0, 8.0  # nested cells, 500 draws
COST = 5.0  # power-cost line (points)
TESTS = ("t2", "z", "FB", "FBs", "T1", "Tk", "WB")
CORRECTIONS = ("FB", "T1", "Tk", "WB")
CELLS = ("S-O1", "S-O2", "S-O0", "I-O1", "I-O2", "I-O0")
SYNTH = ("S-O1", "S-O2", "I-O1", "I-O2")


# ------------------------------------------------------------------ critical values


def fixed_b_cv(t_periods: int, lags: int) -> float:
    """Fixed-b Bartlett 97.5% critical value of |t| from `forward._ref` (bandwidth lags + 1,
    b = (lags + 1) / T, Student-t approximation)."""
    c, nu = forward._ref(t_periods, lags)
    return forward.t_ppf(0.975, nu) / math.sqrt(c)


def t_cv(df: float) -> float:
    return forward.t_ppf(0.975, df)


def fixed_b_sim(
    b: float, rng: np.random.Generator, n: int = 1000, paths: int = 100_000, batch: int = 5000
) -> float:
    """Fixed-b asymptotic 97.5% |t| by simulation: iid N(0, 1) scores of length n, mean
    removed, Bartlett weights 1 - j / M for j < M = round(b n)."""
    m = max(1, round(b * n))
    w = 1 - np.arange(m) / m
    w[1:] *= 2
    out = []
    for a in range(0, paths, batch):
        e = rng.standard_normal((min(batch, paths - a), n))
        d = e - e.mean(axis=1, keepdims=True)
        f = np.fft.rfft(d, 2 * n, axis=1)
        ac = np.fft.irfft(f * np.conj(f), 2 * n, axis=1)[:, :m] / n
        lrv = ac @ w
        out.append(np.abs(e.sum(axis=1)) / np.sqrt(n * lrv))
    return float(np.quantile(np.concatenate(out), 0.95))


# ------------------------------------------------------------------ the wild bootstrap


def onehot(p0: np.ndarray, g: int) -> np.ndarray:
    out = np.zeros((len(p0), g))
    out[np.arange(len(p0)), p0] = 1.0
    return out


def wild_t(
    xt: np.ndarray, u: np.ndarray, q: np.ndarray, pm: np.ndarray, lags: int, w: np.ndarray
) -> np.ndarray:
    """DK t* of the restricted wild bootstrap y* = Z gamma + u * w[period] for each column of w
    (G, B), by Frisch-Waugh: xt the dose residualised on Z (= q's span), u the outcome's
    residual on Z, pm the (n, G) period one-hot. Equals `gatenull5.dk_t` on each y*."""
    g = pm.T @ (xt * u)
    h = pm.T @ (xt * xt)
    sxx = float(xt @ xt)
    c = pm.T @ (xt[:, None] * q)  # (G, k)
    d = (u[:, None] * q).T @ pm  # (k, G)
    bs = (g @ w) / sxx
    s = g[:, None] * w - c @ (d @ w) - h[:, None] * bs[None, :]
    v = (s * s).sum(axis=0)
    for lag in range(1, lags + 1):
        v += 2 * (1 - lag / (lags + 1)) * (s[lag:] * s[:-lag]).sum(axis=0)
    out: np.ndarray = bs * sxx / np.sqrt(v)
    return out


def rademacher(rng: np.random.Generator, g: int, b: int) -> np.ndarray:
    return rng.integers(0, 2, (g, b)) * 2.0 - 1.0


# ------------------------------------------------------------------ outcomes


def ar1_rows(
    rng: np.random.Generator, p0: np.ndarray, mk: np.ndarray, g: int, nm: int, s: int, rho: float
) -> np.ndarray:
    """(n, s): per-market AR(1) on the period grid (stationary start, unit innovations),
    independent across markets, read at each row's (period, market)."""
    e = rng.standard_normal((g, nm, s))
    u = np.empty_like(e)
    u[0] = e[0] / math.sqrt(1 - rho * rho)
    for t in range(1, g):
        u[t] = rho * u[t - 1] + e[t]
    out: np.ndarray = u[p0, mk]
    return out


# ------------------------------------------------------------------ reading rules


def size_label(rate: float, nested: bool = False) -> str:
    keep, mis = (KEEP_N, MIS_N) if nested else (KEEP, MIS)
    if rate <= CONS and not nested:
        return "conservative"
    if rate <= keep:
        return "keeps"
    if rate >= mis:
        return "mis-sized"
    return "edge"


def keeps(rate: float, nested: bool = False) -> bool:
    return size_label(rate, nested) in ("keeps", "conservative")


def best_correction(size: dict[str, dict[str, float]], power: dict[str, dict[str, float]]) -> str:
    """size[cell][test], power[cell][test] in %: the correction keeping size in the most
    synthetic cells, ties by mean power over them."""

    def key(tst: str) -> tuple[int, float]:
        k = sum(keeps(size[c][tst]) for c in SYNTH)
        return k, float(np.mean([power[c][tst] for c in SYNTH]))

    return max(CORRECTIONS, key=key)


def sk_needed(size: dict[str, dict[str, float]], best: str) -> str:
    """The card's rule: is the S-null kill condition still needed on top of `best`?"""
    if any(size_label(size[c][best]) == "mis-sized" for c in ("S-O0", "S-O2")):
        return "yes"
    if all(keeps(size[c][best]) for c in ("S-O1", "S-O2", "S-O0")):
        return "no"
    return "partly"


def mc_se(p: float, n: int) -> float:
    q = p / 100
    return 100 * math.sqrt(max(q * (1 - q), 0.0) / n)


# ------------------------------------------------------------------ designs (need the cache)


@dataclass
class Design:
    name: str
    idx: int
    p: g5.Panel
    grid: np.ndarray  # (Gd, M) real dose, NaN where undefined (row_values reads it)
    demeaned: bool
    s_seed: list[int]
    s_file: Path
    nondummy: int
    fit_t: float = math.nan  # the gate's own fit
    real_t: float = math.nan  # gatenull5.dk_t on the design

    def reproduces(self) -> bool:
        rt, rn = RECORDS[self.name]
        return (
            abs(self.fit_t - self.real_t) < REPRO_TOL
            and abs(self.real_t - rt) < REC_TOL
            and len(self.sub.keep) == rn
        )

    @property
    def sub(self) -> g5.Sub:
        return g5.sub(self.p, 0)

    @property
    def t_periods(self) -> int:
        return len(np.unique(self.sub.p0))

    def cvs(self) -> dict[str, float]:
        tp, lg = self.t_periods, self.p.lags
        return {
            "t2": 2.0,
            "z": 1.959964,
            "FB": fixed_b_cv(tp, lg),
            "FBs": fixed_b_sim((lg + 1) / tp, np.random.default_rng([LANE_SEED, 9])),
            "T1": t_cv(tp - 1),
            "Tk": t_cv(tp - self.nondummy - 1),
        }


def load_design(name: str) -> Design:  # pragma: no cover - needs the cache
    import panelsnull2 as ps2

    if name == "W53":
        gp = pdk.load_gate("W53")
        sf = ps2.cache_dir().parent / "panel-dk-size-1" / "W53-S.npz"
        d = Design(name, 2, gp.p, gp.grid, True, [pdk.SEED, 0, 1], sf, 3, gp.real_t)
        d.real_t = float(g5.dk_t(d.p, 0, g5.row_values(d.p, gp.grid[:, :, None], 0))[1][0])
        return d
    import paneltdrop1 as pt

    g = ps2.load_gate(name)
    res: list[Any] = []
    x, y, j = pt.capture_design(lambda: res.append(g.fit(g.rows, g.dose, 0)))
    mk_, p0, grid, mask = ps2.dose_grid(g.dose)
    rows = [(str(i), int(t1)) for i, t1 in g.rows if int(t1) - 1 in g.dose.get(i, {})]
    if len(rows) != len(x) or j != 0:
        raise RuntimeError("row bookkeeping mismatch")
    mi = {c: k for k, c in enumerate(mk_)}
    n_dum = len({i for i, _ in rows})
    nctrl = x.shape[1] - 1 - n_dum
    p = g5.Panel(
        markets=list(mk_),
        mk=np.array([mi[i] for i, _ in rows]),
        d=np.array([t1 - 1 for _, t1 in rows]),
        y=y.copy(),
        ctrl=x[:, 1 : 1 + nctrl].copy(),
        lags=2,
        q0=p0,
        mask=mask,
    )
    if not np.allclose(g5.row_values(p, grid[:, :, None], 0)[:, 0], x[:, 0], atol=0, rtol=0):
        raise RuntimeError("dose grid does not give the design's dose column")
    gi = ps2.GATES.index(name)
    d = Design(name, DESIGNS.index(name), p, grid, False, [ps2.SEED, gi, 1],
               ps2.cache_dir() / f"{name}-S.npz", 1 + nctrl, float(res[0][1]))  # fmt: skip
    d.real_t = float(g5.dk_t(p, 0, x[:, :1])[1][0])
    return d


def s_doses(d: Design, n: int) -> np.ndarray:  # pragma: no cover - needs the cache
    """(Gd, M, n) S draws on the earlier lanes' stream (batches of 25)."""
    rng = np.random.default_rng(d.s_seed)
    xs = [
        pdk.shared_phase(rng, d.grid, d.p.mask, min(S_BATCH, n - a), demeaned=d.demeaned)
        for a in range(0, n, S_BATCH)
    ]
    return np.concatenate(xs, axis=2)


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "dk-smallt-1"
    c.mkdir(parents=True, exist_ok=True)
    return c


def real_report() -> str:  # pragma: no cover - needs the cache
    lines = [
        f"# dk-smallt-1: reproduction and critical values (before any cell), "
        f"{datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "| Design | record t / rows | gate's own fit t | rebuilt t (gatenull5.dk_t) | rows | "
        "reproduces | first 1,000 S t = stored (max abs diff) | T | G (grid) | L | b | t2 | FB | "
        "FBs | T1 | Tk |",
        "|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name in DESIGNS:
        d = load_design(name)
        ok = d.reproduces()
        x = s_doses(d, 1000)
        _, t = g5.dk_t(d.p, 0, g5.row_values(d.p, x, 0))
        st = np.load(p8_guard(d.s_file))["t"]
        diff = float(np.max(np.abs(t - st)))
        cv = d.cvs()
        b = (d.p.lags + 1) / d.t_periods
        lines.append(
            f"| {name} | {RECORDS[name][0]:+.4f} / {RECORDS[name][1]:,} | {d.fit_t:+.6f} | "
            f"{d.real_t:+.6f} | "
            f"{len(d.sub.keep):,} | **{'yes' if ok else 'NO'}** | "
            f"**{'yes' if diff < S_TOL else 'NO'}** ({diff:.1e}) | {d.t_periods} | {d.sub.np_} | "
            f"{d.p.lags} | {b:.3f} | 2.000 | {cv['FB']:.3f} | {cv['FBs']:.3f} | {cv['T1']:.3f} | "
            f"{cv['Tk']:.3f} |"
        )
    lines += [
        "",
        f"Reproduces: rebuilt t = the gate's own fit within {REPRO_TOL:g}, = the 4-decimal record "
        f"within {REC_TOL:g}, rows exact. T: periods with "
        "rows (used for b and the degrees of freedom); G: the calendar grid the DK lags run on "
        "(empty periods are zero scores). FB: `forward._ref` fixed-b (Student-t approximation); "
        "FBs: fixed-b asymptotic by simulation (100,000 paths of 1,000). T1: t_{T-1}; Tk: "
        "t_{T-k}, k = non-dummy columns + 1.",
    ]
    return "\n".join(lines) + "\n"


def run(name: str) -> None:  # pragma: no cover - needs the cache
    d = load_design(name)
    if not d.reproduces():
        print(f"{name}: does not reproduce: no cells (card)")
        return
    import panelsnull2 as ps2

    p, sb = d.p, d.sub
    n, q, lags = len(sb.keep), sb.q, p.lags
    pm = onehot(sb.p0, sb.np_)
    t0 = time.time()
    xs = s_doses(d, N_DRAWS)
    _, ts_chk = g5.dk_t(p, 0, g5.row_values(p, xs[:, :, :1000], 0))
    if float(np.max(np.abs(ts_chk - np.load(p8_guard(d.s_file))["t"]))) >= S_TOL:
        print(f"{name}: S draws do not regenerate: no cells (card)")
        return
    corr = ps2.pooled_corr(xs, d.grid, p.mask)
    leak = np.abs(corr) >= LEAK
    doses = {"S": g5.row_values(p, xs, 0), "I": None}
    doses["I"] = np.random.default_rng([LANE_SEED, d.idx, 1]).standard_normal((n, N_DRAWS))
    y_real = p.y[sb.keep]
    outs = {
        "O1": np.random.default_rng([LANE_SEED, d.idx, 2]).standard_normal((n, N_DRAWS)),
        "O2": ar1_rows(
            np.random.default_rng([LANE_SEED, d.idx, 3]),
            sb.p0,
            p.mk[sb.keep],
            sb.np_,
            p.mask.shape[1],
            N_DRAWS,
            AR_RHO,
        ),  # fmt: skip
        "O0": np.repeat(y_real[:, None], N_DRAWS, axis=1),
    }
    save: dict[str, np.ndarray] = {"corr": corr, "leak": leak}
    for ci, cell in enumerate(CELLS):
        dn, on = cell.split("-")
        x, y = doses[dn], outs[on]
        assert x is not None
        b0, t0_ = g5.dk_t(p, 0, x, y)
        beta = DELTA * float(np.std(b0, ddof=1))
        b1, t1 = g5.dk_t(p, 0, x, y + beta * x)
        xt = x - q @ (q.T @ x)
        u0 = y - q @ (q.T @ y)
        rng_w = np.random.default_rng([LANE_SEED, d.idx, ci, 4])
        wb0 = np.empty(N_DRAWS)
        wb1 = np.empty(N_DRAWS)
        for j in range(N_DRAWS):
            w = rademacher(rng_w, sb.np_, B_BOOT)
            wb0[j] = np.quantile(np.abs(wild_t(xt[:, j], u0[:, j], q, pm, lags, w)), 0.95)
            u1 = u0[:, j] + beta * xt[:, j]
            wb1[j] = np.quantile(np.abs(wild_t(xt[:, j], u1, q, pm, lags, w)), 0.95)
        part = {"b0": b0, "t0": t0_, "t1": t1, "wb0": wb0, "wb1": wb1, "beta": np.array(beta)}
        save.update({f"{cell}/{k}": v for k, v in part.items()})
        if dn == "S":
            rng_n = np.random.default_rng([LANE_SEED, d.idx, ci, 5])
            sk0 = np.empty(N_NEST)
            sk1 = np.empty(N_NEST)
            for j in range(N_NEST):
                gj = np.where(p.mask, xs[:, :, j], np.nan)
                ns = pdk.shared_phase(rng_n, gj, p.mask, N_NEST_S, demeaned=d.demeaned)
                xn = g5.row_values(p, ns, 0)
                yj = np.repeat(y[:, j : j + 1], N_NEST_S, axis=1)
                sk0[j] = np.quantile(np.abs(g5.dk_t(p, 0, xn, yj)[1]), 0.95)
                yj = yj + beta * x[:, j : j + 1]
                sk1[j] = np.quantile(np.abs(g5.dk_t(p, 0, xn, yj)[1]), 0.95)
            save.update({f"{cell}/sk0": sk0, f"{cell}/sk1": sk1})
        print(f"{name} {cell} {time.time() - t0:.0f}s", flush=True)
    np.savez(cache_dir() / f"{name}.npz", **save)


# ------------------------------------------------------------------ report


def rejections(t: np.ndarray, cvs: dict[str, float], wb: np.ndarray) -> dict[str, float]:
    """Rejection rate (%) of each test for t (draws,), fixed critical values and per-draw
    bootstrap critical values wb."""
    a = np.abs(t)
    out = {k: 100 * float((a >= v).mean()) for k, v in cvs.items()}
    out["WB"] = 100 * float((a > wb).mean())
    return out


def cell_stats(z: Any, cell: str, cvs: dict[str, float]) -> dict[str, Any]:
    t0, t1 = z[f"{cell}/t0"], z[f"{cell}/t1"]
    size = rejections(t0, cvs, z[f"{cell}/wb0"])
    power = rejections(t1, cvs, z[f"{cell}/wb1"])
    q95 = float(np.quantile(np.abs(t0), 0.95))
    power["SA"] = 100 * float((np.abs(t1) > q95).mean())
    out = {"size": size, "power": power, "q95": q95, "sd": float(np.std(t0, ddof=1))}
    if f"{cell}/sk0" in z.files:
        out["sk0"], out["sk1"] = z[f"{cell}/sk0"], z[f"{cell}/sk1"]
    return out


def f1(v: float) -> str:
    return f"{v:.1f}"


def report() -> str:  # pragma: no cover - needs the cache
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    L = [
        f"# dk-smallt-1: size and power of small-T corrections for the DK t, {now} UTC",
        "",
        f"{N_DRAWS:,} draws per cell (Monte Carlo SE 0.49 points at 5%); nested S cells "
        f"{N_NEST} draws x {N_NEST_S} surrogates. Two-sided, nominal 5%. Size labels (card): "
        f"keeps <= {KEEP}, edge, mis-sized >= {MIS}, conservative <= {CONS}. Power at beta = "
        f"{DELTA} x the cell's null SD of b (a test knowing that SD: 80%); SA = size-adjusted "
        "(|t| above the cell's own null 95% |t|).",
        "",
    ]
    summary = []
    for name in DESIGNS:
        f = cache_dir() / f"{name}.npz"
        if not f.exists():
            L += [f"## {name}: not run", ""]
            continue
        d = load_design(name)
        cvs = d.cvs()
        z = np.load(p8_guard(f))
        st = {c: cell_stats(z, c, cvs) for c in CELLS}
        corr = z["corr"]
        L += [
            f"## {name} (T {d.t_periods}, L {d.p.lags}, b {(d.p.lags + 1) / d.t_periods:.3f}; "
            f"critical |t|: t2 2.000, FB {cvs['FB']:.3f}, FBs {cvs['FBs']:.3f}, T1 "
            f"{cvs['T1']:.3f}, Tk {cvs['Tk']:.3f})",
            "",
            f"Alignment check (S draws vs the real dose, pooled within-market correlation): "
            f"median {np.median(corr):+.3f}, max abs {np.max(np.abs(corr)):.3f}; draws with abs "
            f"corr >= {LEAK}: {int(z['leak'].sum())} (none dropped if 0).",
            "",
            "Size (% rejecting under the null; bold: mis-sized, >= 7.3%):",
            "",
            "| cell | t2 | z | FB | FBs | T1 | Tk | WB | null SD of t | null 95% abs t |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for c in CELLS:
            s = st[c]["size"]
            cells = []
            for k in TESTS:
                v = f1(s[k])
                lab = size_label(s[k])
                cells.append(f"**{v}**" if lab == "mis-sized" else v)
            L.append(f"| {c} | " + " | ".join(cells) + f" | {st[c]['sd']:.2f} | "
                     f"{st[c]['q95']:.2f} |")  # fmt: skip
        L += [
            "",
            "Power (% at the planted effect) and size-adjusted power SA:",
            "",
            "| cell | t2 | z | FB | FBs | T1 | Tk | WB | SA |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for c in CELLS:
            pw = st[c]["power"]
            L.append(f"| {c} | " + " | ".join(f1(pw[k]) for k in (*TESTS, "SA")) + " |")
        size = {c: st[c]["size"] for c in CELLS}
        power = {c: st[c]["power"] for c in CELLS}
        best = best_correction(size, power)
        verdict = sk_needed(size, best)
        nk = {k: sum(keeps(size[c][k]) for c in SYNTH) for k in CORRECTIONS}
        L += [
            "",
            "Corrections keeping size in the four synthetic cells: "
            + ", ".join(f"{k} {nk[k]} of 4" for k in CORRECTIONS)
            + f". **Best correction: {best}**; its labels: "
            + ", ".join(f"{c} {size_label(size[c][best])}" for c in CELLS)
            + ".",
            "",
            "Power minus SA, points (card: a cost when SA is more than 5 points above a correction "
            "that keeps size; a positive value in a cell where the test is oversized is size, not "
            "power): "
            + "; ".join(
                f"{k}: "
                + ", ".join(
                    f"{c} {power[c][k] - power[c]['SA']:+.1f}"
                    + (
                        " (cost)"
                        if keeps(size[c][k]) and power[c]["SA"] - power[c][k] > COST
                        else ""
                    )  # fmt: skip
                    for c in SYNTH
                )
                for k in CORRECTIONS
            )
            + ".",
            "",
            "Nested S cells (first 500 draws): S-null kill condition SK alone and with the best "
            "correction (size %, power %):",
            "",
            f"| cell | {best} size (500) | SK size | {best} AND SK size | {best} power | SK "
            f"power | {best} AND SK power | cost of SK on top |",
            "|---|---:|---:|---:|---:|---:|---:|---|",
        ]
        nested_cost = {}
        for c in ("S-O1", "S-O2", "S-O0"):
            s = st[c]
            t0 = np.abs(z[f"{c}/t0"][:N_NEST])
            t1 = np.abs(z[f"{c}/t1"][:N_NEST])
            if best == "WB":
                r0, r1 = t0 > z[f"{c}/wb0"][:N_NEST], t1 > z[f"{c}/wb1"][:N_NEST]
            else:
                r0, r1 = t0 >= cvs[best], t1 >= cvs[best]
            k0, k1 = t0 > s["sk0"], t1 > s["sk1"]
            vals = [100 * float(v.mean()) for v in (r0, k0, r0 & k0, r1, k1, r1 & k1)]
            cost = vals[3] - vals[5]
            nested_cost[c] = cost
            L.append(
                f"| {c} | {f1(vals[0])} | {f1(vals[1])} ({size_label(vals[1], True)}) | "
                f"{f1(vals[2])} | {f1(vals[3])} | {f1(vals[4])} | {f1(vals[5])} | "
                f"{cost:+.1f}{' (over the line)' if cost > COST else ''} |"
            )
        L += [
            "",
            f"**Is the S-null kill condition still needed on top of {best}? {verdict}** (card: "
            "yes if the best correction is mis-sized in S-O0 or S-O2; no if it keeps size in "
            "all three S cells; else partly).",
            "",
        ]
        summary.append((name, best, verdict, size, power, nested_cost))
    L += ["## Summary", "", "| design | best | S-O0 | S-O2 | S-O1 | I-O1 | I-O2 | SK needed |",
          "|---|---|---:|---:|---:|---:|---:|---|"]  # fmt: skip
    for name, best, verdict, size, _, _ in summary:
        L.append(
            f"| {name} | {best} | "
            + " | ".join(f1(size[c][best]) for c in ("S-O0", "S-O2", "S-O1", "I-O1", "I-O2"))
            + f" | {verdict} |"
        )
    return "\n".join(L) + "\n"


def eff_periods(xt: np.ndarray, pm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per column of xt (n, s): (1 / sum of squared period shares of sum xt^2, largest period
    share): how many periods carry the dose's leverage after the controls (post hoc)."""
    h = pm.T @ (xt * xt)
    h = h / h.sum(axis=0)
    return 1 / (h * h).sum(axis=0), h.max(axis=0)


def posthoc_report() -> str:  # pragma: no cover - needs the cache
    """Post hoc (after the card's run, not carded): leverage concentration by period."""
    lines = [
        f"# dk-smallt-1: post hoc diagnostic (after the card's run, not carded), "
        f"{datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Effective periods = 1 / sum_t h_t^2, h_t = period t's share of sum x~^2 (the dose after "
        "controls and dummies); a few heavy periods make the DK variance rest on few scores, "
        "the usual small-cluster problem. Medians over the 2,000 draws (10% / 90% in brackets).",
        "",
        "| Design | T | real dose: eff. periods / top share | S: eff. periods | S: top share | "
        "I: eff. periods | I: top share |",
        "|---|---:|---|---|---|---|---|",
    ]
    for name in DESIGNS:
        d = load_design(name)
        sb = d.sub
        q, pm = sb.q, onehot(sb.p0, sb.np_)
        xr = g5.row_values(d.p, d.grid[:, :, None], 0)
        xs = g5.row_values(d.p, s_doses(d, N_DRAWS), 0)
        xi = np.random.default_rng([LANE_SEED, d.idx, 1]).standard_normal(xs.shape)

        def res(x: np.ndarray, q: np.ndarray = q) -> np.ndarray:
            out: np.ndarray = x - q @ (q.T @ x)
            return out

        er, tr = eff_periods(res(xr), pm)
        es, ts = eff_periods(res(xs), pm)
        ei, ti = eff_periods(res(xi), pm)

        def m(v: np.ndarray, k: int = 1) -> str:
            a, b, c = np.quantile(v, [0.5, 0.1, 0.9])
            return f"{a:.{k}f} ({b:.{k}f} / {c:.{k}f})"

        lines.append(
            f"| {name} | {d.t_periods} | {er[0]:.1f} / {tr[0]:.2f} | {m(es)} | {m(ts, 2)} | "
            f"{m(ei)} | {m(ti, 2)} |"
        )
    lines += [
        "",
        "## FBe: fixed-b with b = (L + 1) / effective periods of each draw's own dose",
        "",
        "Post hoc variant (not carded): the critical value of FB with T replaced by the draw's "
        "effective periods (the dose's leverage spread, above; needs no outcome). Size and power "
        "(%) on the card's draws; FB and SA from the card's run beside it.",
        "",
        "| Design | cell | FBe size | FB size | FBe power | FB power | SA | median FBe cv |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name in DESIGNS:
        f = cache_dir() / f"{name}.npz"
        if not f.exists():
            continue
        d = load_design(name)
        z = np.load(p8_guard(f))
        cvs = d.cvs()
        sb = d.sub
        q, pm = sb.q, onehot(sb.p0, sb.np_)
        xs = g5.row_values(d.p, s_doses(d, N_DRAWS), 0)
        xi = np.random.default_rng([LANE_SEED, d.idx, 1]).standard_normal(xs.shape)
        eff = {
            "S": eff_periods(xs - q @ (q.T @ xs), pm)[0],
            "I": eff_periods(xi - q @ (q.T @ xi), pm)[0],
        }
        er = eff_periods(
            (lambda x: x - q @ (q.T @ x))(g5.row_values(d.p, d.grid[:, :, None], 0)), pm
        )[0][0]
        for c in CELLS:
            cv = np.array([fixed_b_cv(float(e), d.p.lags) for e in eff[c[0]]])
            st = cell_stats(z, c, cvs)
            fs = 100 * float((np.abs(z[f"{c}/t0"]) >= cv).mean())
            fp = 100 * float((np.abs(z[f"{c}/t1"]) >= cv).mean())
            lines.append(
                f"| {name} | {c} | {fs:.1f} | {st['size']['FB']:.1f} | {fp:.1f} | "
                f"{st['power']['FB']:.1f} | {st['power']['SA']:.1f} | {np.median(cv):.3f} |"
            )
        lines.append(
            f"| {name} | real dose | eff. periods {er:.1f} -> FBe cv "
            f"{fixed_b_cv(float(er), d.p.lags):.3f} | | | | | |"
        )
    lines += [
        "",
        "## Partial alignment of S draws with the real dose in the real-outcome cells (S-O0)",
        "",
        "Post hoc (found in review, not carded): the card dropped only draws with abs corr >= "
        f"{LEAK}. Rates (%) on S-O0 draws whose pooled correlation with the real dose is below "
        "a cut; SK on the first 500 draws.",
        "",
        "| Design | corr(t, corr) | abs corr >= 0.5 | cut | draws | t2 | FB | WB | SK (draws) |",
        "|---|---:|---:|---|---:|---:|---:|---:|---|",
    ]
    for name in DESIGNS:
        f = cache_dir() / f"{name}.npz"
        if not f.exists():
            continue
        d = load_design(name)
        z = np.load(p8_guard(f))
        c, t = z["corr"], z["S-O0/t0"]
        a, wb, sk = np.abs(t), z["S-O0/wb0"], z["S-O0/sk0"]
        fb = d.cvs()["FB"]
        rho = float(np.corrcoef(t, c)[0, 1])
        for cut in (1.01, 0.5, 0.3):
            k = np.abs(c) < cut
            kn = k[:N_NEST]
            lines.append(
                f"| {name} | {rho:+.2f} | {int((np.abs(c) >= 0.5).sum())} | "
                f"{'all' if cut > 1 else f'< {cut}'} | {int(k.sum())} | "
                f"{100 * (a[k] >= 2).mean():.1f} | {100 * (a[k] >= fb).mean():.1f} | "
                f"{100 * (a[k] > wb[k]).mean():.1f} | "
                f"{100 * (a[:N_NEST][kn] > sk[kn]).mean():.1f} ({int(kn.sum())}) |"
            )
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "real":
        (RESULTS / "dk-smallt-1-real.md").write_text(real_report())
    elif argv[0] == "run":
        run(argv[1])
    elif argv[0] == "posthoc":
        (RESULTS / "dk-smallt-1-posthoc.md").write_text(posthoc_report())
    elif argv[0] == "report":
        (RESULTS / "dk-smallt-1.md").write_text(report())
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
