"""Lane outcome-swap-1 (research/cards/outcome-swap-1.md; card pushed before any number).

Descriptive only, no gate, no re-scoring: w38-anatomy-2's outcome swap for W50 and W63. Dose
columns S (panel-snull-2's shared-phase draws, regenerated exactly), SI (independent phases per
market) and iid (iid normal cells, demeaned by period), each against the real outcome (O0) and an
iid outcome (O1: iid normal monthly returns with each market's real SD, passed through the gate's
own outcome construction). The controls stay the real ones.

Imports (no copies): `panelsnull2` (gate loaders, S seed, grid helpers), `paneldksize1`
(`shared_phase`, `demean`), `patentgate1`, `inflmemxc1`, `wide25`. No download: cached files
only (untrusted downloads: run with `python -I`).

    uv run python -I research/lib/outcomeswap1.py          # -> research/results/outcome-swap-1.md
    uv run python -I research/lib/outcomeswap1.py posthoc  # -> results/outcome-swap-1-posthoc.md
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2/-3)

OUT = HERE.parent / "results" / "outcome-swap-1.md"
LANE_SEED = 5063
N_DRAWS = 1000
LINE = 10.0  # % P(|t| >= 2): oversized at or above
CLEAR = 10.95  # clearly over: more than one MC SE (1,000 draws) above the line
GATES = ("W50", "W63")
S_RECORD = {"W50": 11.0, "W63": 11.0}  # panel-snull-2

Panel = dict[str, dict[int, float]]


# ------------------------------------------------------------------ pure helpers


def p2(ts: np.ndarray) -> float:
    """P(|t| >= 2) in % over the finite t's."""
    a = np.asarray(ts, dtype=float)
    a = a[np.isfinite(a)]
    return 100.0 * float((np.abs(a) >= 2).mean())


def mc_se(p: float, n: int) -> float:
    q = p / 100
    return 100 * math.sqrt(max(q * (1 - q), 0.0) / n)


def label(s_o1: float, si_o0: float) -> str:
    """The card's label from S x O1 and SI x O0 (both in %)."""
    if s_o1 >= LINE:
        return "dose driven"
    if si_o0 >= CLEAR:
        return "outcome-panel driven, not common timing"
    return "outcome-panel x common-timing driven, like W38"


def weak(s_o0: float, s_o1: float, n: int) -> bool:
    """The card's qualifier: S x O0 minus S x O1 below 2 SE of the difference."""
    se = math.sqrt(mc_se(s_o0, n) ** 2 + mc_se(s_o1, n) ** 2)
    return s_o0 - s_o1 < 2 * se


def iid_dose(rng: np.random.Generator, mask: np.ndarray, s: int) -> np.ndarray:
    """(G, M, s) iid N(0, 1) at the defined cells, NaN elsewhere, demeaned by period."""
    g, m = mask.shape
    x = rng.standard_normal((g, m, s))
    x[~mask] = np.nan
    mu = np.nanmean(np.where(mask[:, :, None], x, np.nan), axis=1, keepdims=True)
    out: np.ndarray = np.where(mask[:, :, None], x - mu, np.nan)
    return out


def iid_like(rng: np.random.Generator, e: Mapping[str, Mapping[int, float]]) -> Panel:
    """Per market, iid N(0, SD of its real values) on its real defined periods (sorted keys)."""
    out: Panel = {}
    for c in sorted(e):
        ks = sorted(e[c])
        if not ks:
            out[c] = {}
            continue
        sd = float(np.std([e[c][k] for k in ks]))
        v = rng.normal(0.0, sd, len(ks))
        out[c] = {k: float(x) for k, x in zip(ks, v, strict=True)}
    return out


def swap_y(rows: Sequence[Sequence[Any]], ys: Sequence[float]) -> list[tuple[Any, ...]]:
    """Rows with the outcome (index 2) replaced, everything else kept."""
    return [(r[0], r[1], float(y), *r[3:]) for r, y in zip(rows, ys, strict=True)]


# ------------------------------------------------------------------ gates (need the cache)


def outcome_maker(
    name: str,
) -> tuple[Callable[[Panel, Sequence[Any]], list[float]], Panel]:  # pragma: no cover
    """(f(monthly panel) -> the gate's outcome per row, the real monthly panel) for the gate's
    own outcome construction."""
    if name == "W50":
        import patentgate1 as pg
        import wide25 as w25

        spec = pg.Spec()
        raw = pg.load_rets(0)
        logs: Panel = {c: {k: math.log1p(v) for k, v in s.items()} for c, s in raw.items()}

        def f50(lg: Panel, rows: Sequence[Any]) -> list[float]:
            e = w25.excess({c: {k: math.expm1(v) for k, v in s.items()} for c, s in lg.items()})
            out = []
            for r in rows:
                m = pg.entry(r[1], spec)
                out.append(w25.wsum(e[r[0]], m, m + spec.h - 1))
            return out

        return f50, logs
    if name == "W63":
        import inflmemxc1 as im

        _, ex, _, _ = im.load()
        real = {c: ex[c] for c in im.GATE}

        def f63(e: Panel, rows: Sequence[Any]) -> list[float]:
            r = im.relative(e, im.GATE)
            return [im.wsum(r[row[0]], *im.window(row[1])) for row in rows]

        return f63, real
    raise KeyError(name)


def run_gate(name: str, L: list[str]) -> dict[str, Any]:  # pragma: no cover - needs the cache
    import paneldksize1 as pdk
    import panelsnull2 as ps2

    t_start = time.time()
    g = ps2.load_gate(name)
    gi = ps2.GATES.index(name)
    mk, p0, grid, mask = ps2.dose_grid(g.dose)
    rows = list(g.rows)
    _, t0, n0 = g.fit(rows, g.dose, 0)
    # S, regenerated exactly as panelsnull2.run
    rng_d = np.random.default_rng([ps2.SEED, gi, 1])
    xs = [
        pdk.shared_phase(rng_d, grid, mask, min(ps2.BATCH, N_DRAWS - a), demeaned=g.demeaned)
        for a in range(0, N_DRAWS, ps2.BATCH)
    ]
    s_doses = ps2.grid_doses(mk, p0, np.concatenate(xs, axis=2), mask)
    ts_s = np.array([g.fit(rows, d, 0)[1] for d in s_doses])
    stored = np.load(p8_guard(ps2.cache_dir() / f"{name}-S.npz"))["t"]
    same = bool(np.allclose(ts_s, stored, rtol=0, atol=1e-12))
    ps = p2(ts_s)
    # outcome construction check: the real monthly panel through f gives the rows' y
    f, real = outcome_maker(name)
    yr = np.array(f(real, rows))
    y0 = np.array([float(r[2]) for r in rows])
    ycheck = float(np.max(np.abs(yr - y0)))
    L += [
        f"## {name}\n",
        f"Record: t {t0:+.4f}, rows {n0:,}. Reproduction: S x O0 P(|t| >= 2) {ps:.1f}% "
        f"(panel-snull-2 {S_RECORD[name]}%); regenerated t's equal the stored ones: "
        f"**{'yes' if same else 'NO'}**. Outcome construction on the real monthly panel "
        f"reproduces the rows' outcome: max abs difference {ycheck:.1e}.\n",
    ]
    if not same or abs(ps - S_RECORD[name]) > 0.05 or ycheck > 1e-9:
        L.append("Not reproduced: no cell run (card).\n")
        return {"ok": False}
    si_doses = ps2.grid_doses(
        mk,
        p0,
        pdk.shared_phase(
            np.random.default_rng([LANE_SEED, gi, 1]),
            grid,
            mask,
            N_DRAWS,
            demeaned=True,
            shared=False,
        ),  # fmt: skip
        mask,
    )
    iid_doses = ps2.grid_doses(
        mk, p0, iid_dose(np.random.default_rng([LANE_SEED, gi, 4]), mask, N_DRAWS), mask
    )
    rng_o = np.random.default_rng([LANE_SEED, gi, 2])
    o1_rows = [swap_y(rows, f(iid_like(rng_o, real), rows)) for _ in range(N_DRAWS)]
    cols = {"S": s_doses, "SI": si_doses, "iid": iid_doses}
    res: dict[tuple[str, str], np.ndarray] = {("S", "O0"): ts_s}
    for dn, dd in cols.items():
        if dn != "S":
            res[(dn, "O0")] = np.array([g.fit(rows, d, 0)[1] for d in dd])
        res[(dn, "O1")] = np.array([g.fit(o, d, 0)[1] for d, o in zip(dd, o1_rows, strict=True)])
    L += [
        "| dose \\ outcome | O0 real: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | "
        "95% abs t | O1 iid: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t |",
        "|---|---|---|---:|---:|---|---|---:|---:|",
    ]
    rates: dict[tuple[str, str], float] = {}
    for dn in cols:
        cells = []
        for o in ("O0", "O1"):
            t = res[(dn, o)]
            t = t[np.isfinite(t)]
            p = p2(t)
            rates[(dn, o)] = p
            bold = "**" if p >= LINE else ""
            cells.append(
                f"{bold}{p:.1f}{bold} ({mc_se(p, len(t)):.1f}) | "
                f"{100 * float((t <= -2).mean()):.1f} / {100 * float((t >= 2).mean()):.1f} | "
                f"{t.std(ddof=1):.2f} | {float(np.quantile(np.abs(t), 0.95)):.2f}"
            )
        L.append(f"| {dn} | " + " | ".join(cells) + " |")
    lab = label(rates[("S", "O1")], rates[("SI", "O0")])
    wk = weak(rates[("S", "O0")], rates[("S", "O1")], N_DRAWS)
    full = lab + (" (weak)" if wk else "")
    L += [
        "",
        f"R1 (S x O1 >= {LINE:.0f}%): {'yes' if rates[('S', 'O1')] >= LINE else 'no'} "
        f"({rates[('S', 'O1')]:.1f}%). R2 (SI x O0 >= {CLEAR}%): "
        f"{'yes' if rates[('SI', 'O0')] >= CLEAR else 'no'} ({rates[('SI', 'O0')]:.1f}%). "
        f"S x O0 minus S x O1: {rates[('S', 'O0')] - rates[('S', 'O1')]:+.1f} points (weak if "
        f"below 2 SE of the difference): **{'weak' if wk else 'not weak'}**. Floor (iid x O1, "
        f"shown): {rates[('iid', 'O1')]:.1f}%.\n",
        f'**Card\'s label for {name}: "{full}".** Run time {time.time() - t_start:.0f} s.\n',
    ]
    return {"ok": True, "rates": rates, "label": full}


def posthoc() -> str:  # pragma: no cover - needs the cache
    """Post hoc (after the card's run; not carded): dose-only diagnostics of S and SI, no fit:
    pooled within-market acf (`paneldksize1.pooled_acf`) and mean pairwise cross-market
    correlation (every 50th draw), median over draws, against the real dose."""
    import paneldksize1 as pdk
    import panelsnull2 as ps2

    def mpc(x: np.ndarray, mask: np.ndarray) -> float:
        out = []
        for j in range(0, x.shape[2], 50):
            v = x[:, :, j]
            c = []
            for a in range(v.shape[1]):
                for b in range(a + 1, v.shape[1]):
                    k = mask[:, a] & mask[:, b]
                    if k.sum() > 10:
                        c.append(float(np.corrcoef(v[k, a], v[k, b])[0, 1]))
            out.append(float(np.mean(c)))
        return float(np.median(out))

    L = [
        f"# outcome-swap-1: post hoc dose diagnostics, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Post hoc (after the card's run; not carded). Medians over 1,000 draws (pairwise "
        "correlation: every 50th draw). Doses demeaned by period, so the mean pairwise "
        "correlation sits near -1/(M - 1) in every column.",
        "",
        "| gate | statistic | real dose | S | SI |",
        "|---|---|---:|---:|---:|",
    ]
    for name, lags in (("W50", (1, 2)), ("W63", (1, 12, 36))):
        g = ps2.load_gate(name)
        gi = ps2.GATES.index(name)
        mk, p0, grid, mask = ps2.dose_grid(g.dose)
        rng = np.random.default_rng([ps2.SEED, gi, 1])
        s = np.concatenate(
            [pdk.shared_phase(rng, grid, mask, ps2.BATCH, demeaned=True) for _ in range(40)],
            axis=2,
        )
        si = pdk.shared_phase(
            np.random.default_rng([LANE_SEED, gi, 1]), grid, mask, N_DRAWS, demeaned=True,
            shared=False,
        )  # fmt: skip
        for lag in lags:
            r = float(pdk.pooled_acf(grid[:, :, None], mask, lag)[0])
            L.append(
                f"| {name} | pooled acf lag {lag} | {r:+.3f} | "
                f"{float(np.median(pdk.pooled_acf(s, mask, lag))):+.3f} | "
                f"{float(np.median(pdk.pooled_acf(si, mask, lag))):+.3f} |"
            )
        L.append(
            f"| {name} | mean pairwise corr | {mpc(grid[:, :, None], mask):+.3f} | "
            f"{mpc(s, mask):+.3f} | {mpc(si, mask):+.3f} |"
        )
    return "\n".join(L) + "\n"


def main() -> None:  # pragma: no cover - needs the cache
    if sys.argv[1:] == ["posthoc"]:
        txt = posthoc()
        (OUT.parent / "outcome-swap-1-posthoc.md").write_text(txt)
        print(txt)
        return
    L = [
        f"# outcome-swap-1: the outcome swap for W50 and W63, {datetime.now(UTC):%Y-%m-%d %H:%M} "
        "UTC",
        "",
        "Card: `research/cards/outcome-swap-1.md`. 1,000 draws per cell; draw j of each dose "
        "column meets outcome draw j of O1. Bold: oversized (>= 10%). Controls real in every "
        "cell. Descriptive only: no gate re-scored.",
        "",
    ]
    out = {}
    for name in GATES:
        out[name] = run_gate(name, L)
        print("\n".join(L[-6:]), flush=True)
    OUT.write_text("\n".join(L) + "\n")
    print(OUT)


if __name__ == "__main__":  # pragma: no cover
    main()
