"""Lane si-swap-2 (research/cards/si-swap-2.md; card pushed before any number).

Descriptive only, no gate, no re-scoring: outcome-swap-1's outcome swap for W39, W41 and W41n.
Dose columns S (panel-snull-2's shared-phase draws, regenerated exactly and continued to 2,000),
SI (independent phases per market) and iid (iid normal cells), none demeaned by period (as the
three gates' doses), each against the real outcome (O0) and an iid outcome (O1: iid normal values
with each market's real SD, passed through the gate's own outcome construction). Controls real.

Imports (no copies): `panelsnull2` (gate loaders, S seed, grid helpers), `paneldksize1`
(`shared_phase`), `outcomeswap1` (`p2`, `mc_se`, `label`, `weak`, `iid_like`, `swap_y`),
`jstgates1`, `wide25`, `w41neg1`, `gatepower`. No download: cached files only (run with
`python -I`).

    uv run python -I research/lib/siswap2.py run W41      # one gate -> cache si-swap-2/W41.npz
    uv run python -I research/lib/siswap2.py report       # -> research/results/si-swap-2.md
"""

from __future__ import annotations

import json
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

import outcomeswap1 as os1  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2/-3)

OUT = HERE.parent / "results" / "si-swap-2.md"
LANE_SEED = 5064
N_DRAWS = 2000
N_REPRO = 1000
BATCH = 25
GATES = ("W39", "W41", "W41n")
S_RECORD = {"W39": 6.1, "W41": 5.0, "W41n": 8.9}  # panel-snull-2, 1,000 draws
# known designs (rates in %, draws): W38 w38-anatomy-2, W50 outcome-swap-1, W63 w63-si-1 fresh
KNOWN = {
    "W38": (18.8, 1000, 10.1, 1000),
    "W50": (11.0, 1000, 7.4, 1000),
    "W63": (10.42, 4000, 12.22, 4000),
}

Panel = dict[str, dict[int, float]]


# ------------------------------------------------------------------ pure helpers


def iid_cells(rng: np.random.Generator, mask: np.ndarray, s: int) -> np.ndarray:
    """(G, M, s) iid N(0, 1) at the defined cells, NaN elsewhere (not demeaned)."""
    x = rng.standard_normal((*mask.shape, s))
    x[~mask] = np.nan
    return x


def si_vs_s(s: float, n_s: int, si: float, n_si: int) -> str:
    """The card's per-design SI vs S comparison on the real outcome (rates in %)."""
    d = si - s
    se2 = 2 * math.sqrt(os1.mc_se(s, n_s) ** 2 + os1.mc_se(si, n_si) ** 2)
    if d > se2:
        return "SI > S"
    if d < -se2:
        return "S > SI"
    return "SI = S"


def lane_label(s_o0: float, s_o1: float, si_o0: float, n: int) -> tuple[str, str]:
    """(outcome-swap-1's label with its qualifier, the card's three-way label)."""
    lab = os1.label(s_o1, si_o0)
    wk = os1.weak(s_o0, s_o1, n)
    full = lab + (" (weak)" if wk else "")
    if wk or s_o0 < os1.LINE:
        return full, "unresolved"
    if lab.startswith("outcome-panel x common-timing"):
        return full, "common timing"
    return full, "not common timing"


def tally(verdicts: Mapping[str, str]) -> tuple[int, bool]:
    """(designs with 'SI > S', common = at least 3 of the 6)."""
    k = sum(v == "SI > S" for v in verdicts.values())
    return k, k >= 3


def boot_q95_diff(a: np.ndarray, b: np.ndarray, rng: np.random.Generator, n: int = 1000) -> float:
    """Bootstrap SE of q95(|a|) - q95(|b|) (independent resamples)."""
    aa, bb = np.abs(a), np.abs(b)
    out = [
        float(
            np.quantile(rng.choice(aa, len(aa)), 0.95) - np.quantile(rng.choice(bb, len(bb)), 0.95)
        )
        for _ in range(n)
    ]
    return float(np.std(out, ddof=1))


def fit41n(d: Panel, dy: Panel, z: Mapping[str, Mapping[int, float]], rows: Sequence[Any],
           lags: int) -> float:  # fmt: skip
    """W41n's fit (`w41neg1.fit` at k = 0) with the outcome 100 dy(i, t+1) from `dy` and the
    controls d(i, t), d(i, t-2..t) from the real `d`: DK t of the dose."""
    import gatepower as gp

    rs = [(i, t1) for i, t1 in rows if t1 - 1 in z.get(i, {})]
    isos = sorted({i for i, _ in rs})
    cols = []
    for i, t1 in rs:
        t = t1 - 1
        cols.append(
            [z[i][t], d[i][t], d[i][t - 2] + d[i][t - 1] + d[i][t]]
            + [1.0 if i == c else 0.0 for c in isos]
        )
    yy = np.array([100.0 * dy[i][t1] for i, t1 in rs])
    per = np.array([t1 for _, t1 in rs])
    return float(gp.dk_fit(np.array(cols), yy, per, lags, 0)[1])


# ------------------------------------------------------------------ gates (need the cache)


def adapter(
    name: str, g: Any
) -> tuple[
    Callable[[np.random.Generator], Any], Callable[[Any, Any], float], float
]:  # pragma: no cover
    """(draw one O1 outcome, fit(O1 outcome or None for real, dose) -> t, construction check:
    max abs difference of the construction on the real panel against the rows' outcome / t)."""
    rows = list(g.rows)
    if name == "W39":
        import jstgates1 as jg

        jst = jg.load_jst()
        y = jg.excess(jst["eq_tr"], jst["bill_rate"])
        hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
        _, w39 = jg.gates(jst)
        des = jg.Design(rows, jst["eq_dp"], jst["crisisJST"])
        kept = {
            i: {t: v for t, v in s.items() if not jg.dropped(i, t, hyper.get(i, frozenset()))}
            for i, s in y.items()
            if i in w39.countries
        }

        def fit39(o: Any, dz: Any) -> float:
            return float(jg.stat(des, y, dz, 0, rows=rows, out_y=o if o is not None else kept).t)

        chk = abs(fit39(None, g.dose) - g.fit(rows, g.dose, 0)[1])
        return (lambda r: os1.iid_like(r, kept)), fit39, chk
    if name == "W41":
        import wide25 as w25

        spec = w25.Spec()
        logs: Panel = {
            c: {k: math.log1p(v) for k, v in s.items()} for c, s in w25.load_rets(0).items()
        }

        def f41(lg: Panel) -> list[float]:
            e = w25.excess({c: {k: math.expm1(v) for k, v in s.items()} for c, s in lg.items()})
            return [w25.wsum(e[r[0]], r[1] + 1, r[1] + spec.h) for r in rows]

        y0 = np.array([float(r[2]) for r in rows])
        chk = float(np.max(np.abs(np.array(f41(logs)) - y0)))

        def fit41(o: Any, dz: Any) -> float:
            return float(w25.fit(rows if o is None else o, dz, spec, 0)[1])

        return (lambda r: os1.swap_y(rows, f41(os1.iid_like(r, logs)))), fit41, chk
    if name == "W41n":
        import jstgates1 as jg
        import w41neg1 as wn

        jst = jg.load_jst()
        xr = jg.excess(jst["eq_tr"], jst["bill_rate"])
        hyper = {i: jg.hyper_years(jst["cpi"].get(i, {})) for i in wn.COUNTRIES}
        x = {
            i: {t: v for t, v in xr.get(i, {}).items() if not jg.dropped(i, t, hyper[i])}
            for i in wn.COUNTRIES
        }
        d = wn.demean(x, wn.COUNTRIES)

        def fitn(o: Any, dz: Any) -> float:
            return fit41n(d, d if o is None else o, dz, rows, wn.LAGS)

        chk = abs(fitn(None, g.dose) - g.fit(rows, g.dose, 0)[1])
        return (lambda r: wn.demean(os1.iid_like(r, x), wn.COUNTRIES)), fitn, chk
    raise KeyError(name)


def scratch() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    p = hc.cache() / "si-swap-2"
    p.mkdir(parents=True, exist_ok=True)
    return p


def run_gate(name: str) -> None:  # pragma: no cover - needs the cache
    import paneldksize1 as pdk
    import panelsnull2 as ps2

    t_start = time.time()
    g = ps2.load_gate(name)
    assert not g.demeaned, name
    gi = ps2.GATES.index(name)
    mk, p0, grid, mask = ps2.dose_grid(g.dose)
    rows = list(g.rows)
    _, t0, n0 = g.fit(rows, g.dose, 0)
    draw_o1, fit, chk = adapter(name, g)
    info: dict[str, Any] = {"t0": t0, "n0": n0, "check": chk}
    rng_s = np.random.default_rng([ps2.SEED, gi, 1])
    rng_si = np.random.default_rng([LANE_SEED, gi, 1])
    rng_iid = np.random.default_rng([LANE_SEED, gi, 4])
    rng_o = np.random.default_rng([LANE_SEED, gi, 2])
    res: dict[str, list[float]] = {f"{d}_{o}": [] for d in ("S", "SI", "iid") for o in ("O0", "O1")}
    stored = np.load(p8_guard(ps2.cache_dir() / f"{name}-S.npz"))["t"]
    ok = chk <= 1e-9
    for a in range(0, N_DRAWS, BATCH):
        s = min(BATCH, N_DRAWS - a)
        cols = {
            "S": pdk.shared_phase(rng_s, grid, mask, s, demeaned=False),
            "SI": pdk.shared_phase(rng_si, grid, mask, s, demeaned=False, shared=False),
            "iid": iid_cells(rng_iid, mask, s),
        }
        doses = {k: ps2.grid_doses(mk, p0, v, mask) for k, v in cols.items()}
        for j in range(s):
            o1 = draw_o1(rng_o)
            for k, dd in doses.items():
                res[f"{k}_O0"].append(fit(None, dd[j]))
                res[f"{k}_O1"].append(fit(o1, dd[j]))
        if a + s == N_REPRO:
            ts = np.array(res["S_O0"])
            same = bool(np.allclose(ts, stored, rtol=0, atol=1e-12))
            ps = os1.p2(ts)
            info.update(repro_same=same, repro_p=ps)
            print(f"{name}: repro same {same}, S x O0 {ps:.1f}%, check {chk:.1e}", flush=True)
            if not same or abs(ps - S_RECORD[name]) > 0.05 or not ok:
                info["ok"] = False
                break
        if (a + s) % 250 == 0:
            print(f"{name} {a + s}/{N_DRAWS} {time.time() - t_start:.0f}s", flush=True)
    else:
        info["ok"] = ok
    info["seconds"] = time.time() - t_start
    np.savez(scratch() / f"{name}.npz", **{k: np.array(v) for k, v in res.items()})
    (scratch() / f"{name}.json").write_text(json.dumps(info))
    print(name, info, flush=True)


def report() -> str:  # pragma: no cover - needs the cache
    L = [
        f"# si-swap-2: the outcome swap for W39, W41, W41n, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Card: `research/cards/si-swap-2.md`. 2,000 draws per cell (S draws 1-1,000 are "
        "panel-snull-2's); draw j of each dose column meets O1 draw j. Bold: oversized (>= 10%). "
        "Controls real in every cell. Doses not demeaned (as the gates'). Descriptive only.",
        "",
    ]
    verdicts: dict[str, str] = {}
    for k, (s, ns, si, nsi) in KNOWN.items():
        verdicts[k] = si_vs_s(s, ns, si, nsi)
    rng_b = np.random.default_rng([LANE_SEED, 99])
    summary = []
    for name in GATES:
        info = json.loads((scratch() / f"{name}.json").read_text())
        z = np.load(scratch() / f"{name}.npz")
        L += [
            f"## {name}\n",
            f"Record: t {info['t0']:+.4f}, rows {info['n0']:,}. Reproduction: S x O0 "
            "draws 1-1,000 "
            f"{info.get('repro_p', float('nan')):.1f}% (panel-snull-2 {S_RECORD[name]}%); equal to "
            f"the stored t's: **{'yes' if info.get('repro_same') else 'NO'}**. Outcome "
            f"construction check (max abs difference): {info['check']:.1e}. "
            f"Run time {info['seconds']:.0f} s.\n",
        ]
        if not info.get("ok"):
            L.append("Not reproduced: no cell read (card).\n")
            continue
        L += [
            "| dose \\ outcome | O0 real: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | "
            "95% abs t | O1 iid: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t |",
            "|---|---|---|---:|---:|---|---|---:|---:|",
        ]
        rates: dict[str, float] = {}
        q95: dict[str, float] = {}
        n = N_DRAWS
        for dn in ("S", "SI", "iid"):
            cells = []
            for o in ("O0", "O1"):
                t = z[f"{dn}_{o}"]
                t = t[np.isfinite(t)]
                n = min(n, len(t))
                p = os1.p2(t)
                rates[f"{dn}_{o}"] = p
                q95[f"{dn}_{o}"] = float(np.quantile(np.abs(t), 0.95))
                bold = "**" if p >= os1.LINE else ""
                cells.append(
                    f"{bold}{p:.1f}{bold} ({os1.mc_se(p, len(t)):.1f}) | "
                    f"{100 * float((t <= -2).mean()):.1f} / {100 * float((t >= 2).mean()):.1f} | "
                    f"{t.std(ddof=1):.2f} | {q95[f'{dn}_{o}']:.2f}"
                )
            L.append(f"| {dn} | " + " | ".join(cells) + " |")
        full, lane = lane_label(rates["S_O0"], rates["S_O1"], rates["SI_O0"], n)
        v = si_vs_s(rates["S_O0"], n, rates["SI_O0"], n)
        verdicts[name] = v
        qd = q95["SI_O0"] - q95["S_O0"]
        qse = boot_q95_diff(
            z["SI_O0"][np.isfinite(z["SI_O0"])], z["S_O0"][np.isfinite(z["S_O0"])], rng_b
        )
        L += [
            "",
            f"R1 (S x O1 >= 10%): {'yes' if rates['S_O1'] >= os1.LINE else 'no'} "
            f"({rates['S_O1']:.1f}%). R2 (SI x O0 >= {os1.CLEAR}%): "
            f"{'yes' if rates['SI_O0'] >= os1.CLEAR else 'no'} ({rates['SI_O0']:.1f}%). "
            f"S x O0 minus S x O1: {rates['S_O0'] - rates['S_O1']:+.1f} points. Floor (iid x O1, "
            f"shown): {rates['iid_O1']:.1f}%.\n",
            f"**outcome-swap-1 label: \"{full}\"; lane label: '{lane}'.** SI vs S on the real "
            f"outcome: SI {rates['SI_O0']:.1f}% vs S {rates['S_O0']:.1f}%: **{v}**; 95% abs t SI "
            f"{q95['SI_O0']:.2f} vs S {q95['S_O0']:.2f} (difference {qd:+.2f}, bootstrap SE "
            f"{qse:.2f}; shown).\n",
        ]
        summary.append(
            f"| {name} | {rates['S_O0']:.1f} | {rates['SI_O0']:.1f} | {rates['iid_O0']:.1f} | "
            f"{rates['S_O1']:.1f} | {rates['SI_O1']:.1f} | {rates['iid_O1']:.1f} | {lane} | {v} |"
        )
    k, common = tally(verdicts)
    L += [
        "## Summary and tally\n",
        "| gate | S x O0 | SI x O0 | iid x O0 | S x O1 | SI x O1 | iid x O1 | lane label "
        "| SI vs S |",
        "|---|---:|---:|---:|---:|---:|---:|---|---|",
        *summary,
        "",
        "SI vs S per design (card's rule, 2 SE of the unpaired difference): "
        + "; ".join(f"{a} {b}" for a, b in verdicts.items())
        + f". **'SI > S' in {k} of {len(verdicts)}: {'common' if common else 'not common'}** "
        "(common = at least 3 of 6).\n",
    ]
    return "\n".join(L) + "\n"


def main() -> None:  # pragma: no cover - needs the cache
    if sys.argv[1:2] == ["run"]:
        for name in sys.argv[2:]:
            run_gate(name)
        return
    if sys.argv[1:] == ["report"]:
        txt = report()
        OUT.write_text(txt)
        print(txt)
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main()
