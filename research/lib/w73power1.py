"""Lane w73-power-1: power of W73's full rule vs "t + IAAFT" and "t + IAAFT + S" on W73's own
design, with planted common links (research/cards/w73-power-1.md; card pushed before this
script's first run).

Every row (market i, month m) of every fit gets y' = y + beta x D(m), D the planted dose on W73's
filled grid at the row's own month; the rule is re-run with D as the dose, exactly as in
common-dose-size-1 (#317), whose machinery, outer doses and seeds are reused. beta_tau = tau x
se_B, se_B = W73's real DK SE of b. Cells PS / PI: D = #317's S / IAAFT outer doses (1,000
draws). Cell PB: D = the real B, after removing W73's observed fit (y0 = y - b_hat x B(m)).

Methods study only: no strategy, no gate, no verdict change. Cached files are untrusted: run
with `python -I`.

    uv run python -I research/lib/w73power1.py time PS      # timing, 5 draws, no rates
    uv run python -I research/lib/w73power1.py run PS 1000  # draws -> cache npz
    uv run python -I research/lib/w73power1.py pb           # anchor on the real B
    uv run python -I research/lib/w73power1.py report       # -> results/
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import commondosesize1 as cds  # noqa: E402
import wide45 as w  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
B_HAT = 21.061851
T_HAT = 3.419069
SE_B = B_HAT / T_HAT
TAUS = (0.0, 1.0, 2.0, 3.0, 4.0)
PB_TAUS = tuple(x / 4 for x in range(25)) + (T_HAT,)
CELL_OF = {"PS": "S", "PI": "I"}
KEYS = ("b", "t", "shift", "iaaft", "s95")


# --- planting ---


def resid(kf: cds.KFit, v: np.ndarray) -> np.ndarray:
    """v (n,) or (n, S) residualised on the fit's controls and dummies."""
    return v - kf.z @ (kf.zinv @ (kf.z.T @ v))


def row_grid(kf: cds.KFit, k: int, ngrid: int) -> np.ndarray:
    """Grid index of each row's own month (the grid is contiguous: month m - k sits at gi)."""
    g = kf.gi + k
    if g.max() >= ngrid:
        raise ValueError("row month beyond the dose grid")
    return g


def planted(kf: cds.KFit, k: int, dgrid: np.ndarray, beta: float) -> cds.KFit:
    """The fit with y' = y + beta x D(row month); 100 y scale as `kfit` (y in fractions)."""
    d = dgrid[row_grid(kf, k, len(dgrid))]
    return replace(kf, yr=kf.yr + beta * resid(kf, d))


# --- per-draw rule under each tau ---


def draw_power(
    k0: cds.KFit,
    ks: Sequence[cds.KFit],
    months: Sequence[int],
    d: np.ndarray,
    betas: Sequence[float],
    i_seed: int,
    s_seed: int,
    n_in: int,
) -> dict[str, np.ndarray]:
    """W73's whole rule for one planted dose d (grid,) at each beta (rows of the output)."""
    nb = len(betas)
    out = {
        "b": np.empty(nb),
        "t": np.empty(nb),
        "shift": np.empty((nb, len(ks))),
        "iaaft": np.empty((nb, w.N_SURR)),
        "s95": np.empty(nb),
    }
    dd = cds.as_dict(months, d)
    sur = w.iaaft_doses(dd, months, w.N_SURR, i_seed)
    sg = np.array([[x[m] for x in sur] for m in months])
    sx = w.s_doses(dd, months, n_in, s_seed)
    col = d[:, None]
    for j, beta in enumerate(betas):
        k0p = planted(k0, 0, d, beta)
        b, t = cds.bt(k0p, col)
        out["b"][j], out["t"][j] = b[0], t[0]
        for n, (k, kf) in enumerate(zip(w.SHIFTS, ks, strict=True)):
            out["shift"][j, n] = cds.bt(planted(kf, k, d, beta), col)[1][0]
        out["iaaft"][j] = cds.bt(k0p, sg)[1]
        out["s95"][j] = w.s95(cds.bt_chunked(k0p, sx)[1].tolist())
    return out


def rules(d: Mapping[str, np.ndarray], acf1: np.ndarray) -> dict[str, np.ndarray]:
    """Boolean per draw (predicted side) of each reported rule; `wide45.passes` for the full."""
    t = d["t"]
    tok = (d["b"] > 0) & (t >= 2)
    rs = cds.ranks(t, d["shift"], 1) <= 2
    ri = (cds.ranks(t, d["iaaft"], 1) <= 2) | (acf1 < 0.8)
    sk = t > d["s95"]
    return {
        "(a) t >= 2 alone": tok,
        "(b) t + IAAFT": tok & ri,
        "(c) t + IAAFT + S": tok & ri & sk,
        "(d) t + both ranks": tok & rs & ri,
        "(e) full rule": tok & rs & ri & sk,
        "(f) t + shifted": tok & rs,
        "(g) S kill alone": sk,
    }


def paired(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """(100 x mean(x - y), its SE in points) over the same draws."""
    df = x.astype(float) - y.astype(float)
    return 100 * float(df.mean()), 100 * float(df.std(ddof=1)) / math.sqrt(len(df))


def first_stable(passes: Sequence[bool], taus: Sequence[float]) -> float:
    """Smallest tau from which the rule passes at every larger tau on the grid (nan if none)."""
    best = math.nan
    for p, tau in sorted(zip(passes, taus, strict=True), key=lambda x: -x[1]):
        if not p:
            break
        best = tau
    return best


# --- data, run, report ---


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    p = w.cache() / "w73-power-1"
    p.mkdir(parents=True, exist_ok=True)
    return p


def run(cell: str, n: int, tag: str = "") -> None:  # pragma: no cover - needs the cache
    ds = cds.design()
    if ds.months != list(range(ds.months[0], ds.months[0] + len(ds.months))):
        raise ValueError("grid not contiguous")
    base = CELL_OF[cell]
    ci = cds.CELLS.index(base)
    dg = cds.outer_doses(ds, base, cds.N_OUT)[:, :n]
    bvec = np.array([ds.bfill[m] for m in ds.months])
    betas = [tau * SE_B for tau in TAUS]
    store: dict[str, list[np.ndarray]] = {k: [] for k in KEYS}
    acf1, r0 = np.empty(n), np.empty(n)
    t0 = time.time()
    path = cache_dir() / f"{cell}{tag}_nin{cds.N_IN}.npz"
    for j in range(n):
        o = draw_power(ds.k0, ds.ks, ds.months, dg[:, j], betas,
                       cds.IN_I_SEED + 10_000 * ci + j, cds.IN_S_SEED + 10_000 * ci + j,
                       cds.N_IN)  # fmt: skip
        for k in KEYS:
            store[k].append(o[k])
        acf1[j] = w.acf(cds.as_dict(ds.months, dg[:, j]), ds.months, 1)
        r0[j] = cds.corr_on(dg[:, j], bvec, ds.mask)
        if (j + 1) % 25 == 0 or j + 1 == n:
            if not tag:
                arr = {k: np.stack(v, axis=1) for k, v in store.items()}  # (tau, draw, ...)
                np.savez(path, acf1=acf1[: j + 1], r0=r0[: j + 1], **arr)
            print(f"{cell}: {j + 1}/{n} draws, {time.time() - t0:.0f} s", flush=True)


def pb() -> str:  # pragma: no cover - needs the cache
    """Anchor: the real B, W73's observed fit removed, then beta_tau x B planted."""
    ds = cds.design()
    bvec = np.array([ds.bfill[m] for m in ds.months])
    betas = [tau * SE_B - B_HAT for tau in PB_TAUS]
    sx = w.s_doses(ds.bfill, ds.months, w.N_S, w.S_SEED)
    sur = w.iaaft_doses(ds.bfill, ds.months, w.N_SURR, w.SEED)
    sg = np.array([[x[m] for x in sur] for m in ds.months])
    acf1 = w.acf(ds.bfill, ds.months, 1)
    col = bvec[:, None]
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# w73-power-1 cell PB: the real B, W73's fit removed, beta_tau x B planted ({now} "
             "UTC)", "", f"se_B {SE_B:.4f}; W73's seeds (IAAFT {w.SEED}, S {w.S_SEED}, "
             f"{w.N_S} draws); acf1 {acf1:+.4f}.", "",
             "| tau | b | t | shifted rank | IAAFT rank | S 95% abs t | (a) | (b) | (c) | (d) | "
             "(e) full |", "|---:|---:|---:|---:|---:|---:|---|---|---|---|---|"]  # fmt: skip
    res: dict[str, list[bool]] = {}
    for tau, beta in zip(PB_TAUS, betas, strict=True):
        k0p = planted(ds.k0, 0, bvec, beta)
        b, t = cds.bt(k0p, col)
        sh = np.array([cds.bt(planted(kf, k, bvec, beta), col)[1][0]
                       for k, kf in zip(w.SHIFTS, ds.ks, strict=True)])  # fmt: skip
        it = cds.bt(k0p, sg)[1]
        s95 = w.s95(cds.bt_chunked(k0p, sx)[1].tolist())
        d = {"b": b, "t": t, "shift": sh[None], "iaaft": it[None], "s95": np.array([s95])}
        r = rules(d, np.array([acf1]))
        for k, v in r.items():
            res.setdefault(k, []).append(bool(v[0]))
        rk_s = int(cds.ranks(t, sh[None], 1)[0])
        rk_i = int(cds.ranks(t, it[None], 1)[0])
        yn = ["yes" if bool(r[k][0]) else "no" for k in list(r)[:5]]
        lines.append(f"| {tau:.3f} | {b[0]:+.3f} | {t[0]:+.3f} | {rk_s} | {rk_i} | {s95:.3f} | "
                     + " | ".join(yn) + " |")  # fmt: skip
    lines += ["", "Smallest tau on the grid from which each rule passes at every larger tau:", ""]
    for k, v in res.items():
        lines.append(f"- {k}: {first_stable(v, PB_TAUS):.2f}")
    text = "\n".join(lines) + "\n"
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "w73-power-1-pb.md").write_text(text)
    return text


def report() -> str:  # pragma: no cover - needs the cache
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# w73-power-1: power of W73's rule variants on its own design ({now} UTC)", ""]
    lines += [
        f"Planted y' = y + beta_tau x D(m), beta_tau = tau x se_B (se_B {SE_B:.4f}). Rates in % "
        "(MC SE); predicted side. Costs in points (paired SE over the same draws). Leak-free: "
        "abs(r0) <= 0.10.",
        "",
    ]
    for cell in CELL_OF:
        p = cache_dir() / f"{cell}_nin{cds.N_IN}.npz"
        if not p.exists():
            lines += [f"## {cell}: no draws", ""]
            continue
        z = dict(np.load(p))
        nd = len(z["acf1"])
        lf = np.abs(z["r0"]) <= cds.LEAK
        lines += [f"## {cell} ({nd} draws, leak-free {int(lf.sum())}, IAAFT gates "
                  f"{100 * np.mean(z['acf1'] >= 0.8):.1f}%, N_IN {cds.N_IN})", ""]  # fmt: skip
        per = []
        for ti in range(len(TAUS)):
            d = {k: z[k][ti] for k in KEYS}
            per.append((d, rules(d, z["acf1"])))
        names = list(per[0][1])
        lines += ["| Rule | " + " | ".join(f"tau {tau:g}" for tau in TAUS) + " |",
                  "|---|" + "---:|" * len(TAUS)]  # fmt: skip
        for nm in names:
            cells = [f"{cds.rate(r[nm])[0]:.1f} ({cds.rate(r[nm])[1]:.1f})" for _, r in per]
            lines.append(f"| {nm} | " + " | ".join(cells) + " |")
        for nm in ("(c) t + IAAFT + S", "(e) full rule"):
            cells = [f"{cds.rate(r[nm][lf])[0]:.1f}" for _, r in per]
            lines.append(f"| {nm}, leak-free | " + " | ".join(cells) + " |")
        costs = {
            "S cost (b) - (c)": ("(b) t + IAAFT", "(c) t + IAAFT + S"),
            "S cost (d) - (e)": ("(d) t + both ranks", "(e) full rule"),
            "shifted cost (c) - (e)": ("(c) t + IAAFT + S", "(e) full rule"),
            "IAAFT cost (a) - (b)": ("(a) t >= 2 alone", "(b) t + IAAFT"),
        }
        for nm, (x, y) in costs.items():
            cells = []
            for _, r in per:
                m, se = paired(r[x], r[y])
                cells.append(f"{m:+.1f} ({se:.1f})")
            lines.append(f"| {nm} | " + " | ".join(cells) + " |")
        lines.append("| mean k = 0 t | " + " | ".join(f"{d['t'].mean():+.2f}" for d, _ in per)
                     + " |")  # fmt: skip
        s95s = " | ".join(f"{np.median(d['s95']):.2f}" for d, _ in per)
        lines.append(f"| median S 95% abs t | {s95s} |")
        shs = " | ".join(f"{np.median(d['shift']):+.2f}" for d, _ in per)
        lines.append(f"| median shifted t | {shs} |")
        lines.append("")
        # reproduction of #317 at tau = 0
        q = cds.cache_dir() / f"{CELL_OF[cell]}_nin{cds.N_IN}.npz"
        if q.exists():
            o = dict(np.load(q))
            d0 = per[0][0]
            dt = max(float(np.abs(o["t"][:nd] - d0["t"]).max()),
                     float(np.abs(o["s95"][:nd] - d0["s95"]).max()),
                     float(np.abs(o["iaaft"][:nd] - d0["iaaft"]).max()),
                     float(np.abs(o["shift"][:nd] - d0["shift"]).max()))  # fmt: skip
            lines += [f"tau = 0 against #317's stored draws ({nd} draws): largest abs diff in t, "
                      f"S 95%, IAAFT t, shifted t {dt:.2e} ({'OK' if dt < 1e-9 else 'DIFFERS'}).",
                      ""]  # fmt: skip
    text = "\n".join(lines)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "w73-power-1.md").write_text(text + "\n")
    return text


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "time":
        t0 = time.time()
        run(argv[1], 5, tag="_timing")
        print(f"timing: 5 draws x {len(TAUS)} tau {time.time() - t0:.1f} s (no rates)")
    elif argv[0] == "run":
        run(argv[1], int(argv[2]))
    elif argv[0] == "pb":
        print(pb())
    elif argv[0] == "report":
        print(report())


if __name__ == "__main__":
    main(sys.argv[1:])
