"""Lane panel-episodes-1 (research/cards/panel-episodes-1.md; card pushed before any number).

Descriptive only, no gate: are the leaning earlier-dose ("shifted") nulls of W53 `hh-credit`,
W54 `corp-credit` and W55 `house-price` carried by a few shared outcome episodes fixed on the
card from the literature? Per gate: base, drop all five episodes, drop one at a time; true b and
t and the 40 shifted t (k = 13..52) on the kept rows; a random pseudo-episode benchmark
(seed 5656, 200 draws); and the rho_k table (`panelnull`).

No download: cached P8 vintage files and French returns through `hhcredit1` / `gatenull5`
(imported, not edited). W55's dose is rebuilt from house-price-1's cached files; identical to
houseprice1.doses on main (#261 merged). The cached files are untrusted downloads: run with
`python -I`. One generator (SEED) is shared sequentially across the gates and benchmarks.

    uv run python -I research/lib/panelepisodes1.py   # -> results/panel-episodes-1.md
    uv run python -I research/lib/panelepisodes1.py posthoc  # shown after the run
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import hhcredit1 as hc  # noqa: E402
import panelnull as pn  # noqa: E402
from snaps import BIS_REAL_PROPERTY, HOUSE_PRICE_P8V_PIN, p8_guard, p8_series  # noqa: E402
from wide25 import mi  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 5656
N_DRAWS = 200
PSEUDO_YEARS = (1979, 2024)

EPISODES = (
    pn.Episode("E1 Nordic banking crises", ("FI", "NO", "SE"), mi(1990, 1), mi(1993, 12)),
    pn.Episode("E2 Japan bust", ("JP",), mi(1990, 1), mi(1998, 12)),
    pn.Episode("E3 Asian crisis", ("HK", "SG"), mi(1997, 1), mi(1998, 12)),
    pn.Episode("E4 Euro periphery", ("IE", "ES", "IT"), mi(2008, 1), mi(2012, 12)),
    pn.Episode("E5 GFC US/GB", ("US", "GB"), mi(2007, 1), mi(2009, 12)),
)

# W55 `house-price` (house-price-1, #261 merged): rebuilt from its cached files; identical to
# houseprice1.doses on main. BIS real residential property prices (P8 copy), 3-year 100 x log
# change.
W55_DIR = HOUSE_PRICE_P8V_PIN
W55_FIRST_VINTAGE = "2014-06-08"
W55_FIRST_D = hc.qi(2014, 2)


def window(d: int) -> tuple[int, int]:
    """Outcome months of decision quarter d (the twelve months after its end)."""
    m = hc.qend_month(d)
    return m + 1, m + hc.H


def _logs(s: Mapping[int, float]) -> hc.Series:
    return {q: 100.0 * math.log(v) for q, v in s.items() if v > 0}


def w55_dose_asknown(
    vint: Mapping[str, Mapping[int, float]], first: Mapping[int, float]
) -> dict[int, float]:
    """houseprice1.dose_asknown, rebuilt: from 2014Q2 the vintage of d's last day at its last
    quarter, before the first vintage at L = d - 3; x = 100 [ln P(L) - ln P(L - 12)]."""
    fl = _logs(first)
    out: dict[int, float] = {}
    for d in range(0, hc.LAST_D + 1):
        if d >= W55_FIRST_D:
            s = vint.get(hc.qend_date(d))
            v = hc.change(_logs(s), max(s)) if s else None
        else:
            last = d - hc.FALLBACK_LAG
            v = hc.change(fl, last) if fl and last <= max(fl) else None
        if v is not None:
            out[d] = v
    return out


def load_w55() -> tuple[hc.Dose, list[hc.Row], hc.Spec] | None:  # pragma: no cover - cache
    p8_guard(W55_DIR, "W55")  # P8-origin: reproduction of W55 only (p8-slip-2)
    folder = hc.cache() / W55_DIR
    if not folder.is_dir():
        return None
    x = {}
    for c in hc.MARKETS:
        v: dict[str, hc.Series] = {}
        for f in sorted(folder.glob(f"{p8_series(BIS_REAL_PROPERTY, c)}_*.csv")):
            v.update(hc.parse_vintages(f.read_text()))
        x[c] = w55_dose_asknown(v, v.get(W55_FIRST_VINTAGE, {}))
    dose = hc.demean(x)
    rets, _ = hc.load_rets(0)
    spec = hc.Spec()
    return dose, hc.base_rows(hc.excess(rets), dose, spec), spec


def load_w55_open() -> tuple[hc.Dose, list[hc.Row], hc.Spec]:  # pragma: no cover - cache
    """W55's design on the open BIS copy (p8-resource-2): one current vintage, so the dose is
    the latest-vintage cell's (100 x 3-year log change, L = d - 2), not the as-known dose."""
    hp = hc.p8r2.load_open("hp", hc.MARKETS)
    x = {c: hc.dose_fixed(_logs(s), 0, hc.LAST_D) for c, s in hp.items()}
    dose = hc.demean(x)
    rets, _ = hc.load_rets(0)
    spec = hc.Spec()
    return dose, hc.base_rows(hc.excess(rets), dose, spec), spec


def cell(
    rows: Sequence[hc.Row], dose: hc.Dose, spec: hc.Spec
) -> tuple[float, float, int, list[float]]:
    """(b, t, rows, shifted t's) on the given rows."""
    b, t, n = hc.fit(rows, dose, spec)
    ts = [hc.fit(rows, dose, spec, k)[1] for k in hc.SHIFTS]
    return b, t, n, ts


def drop(rows: Sequence[hc.Row], eps: Sequence[pn.Episode]) -> list[hc.Row]:
    return pn.drop_episodes(rows, eps, window)  # type: ignore[return-value]


def fall(base_med: float, med: float) -> float:
    """Move of the shifted median toward zero (positive = toward zero)."""
    return abs(base_med) - abs(med)


def bench(
    rows: Sequence[hc.Row],
    dose: hc.Dose,
    spec: hc.Spec,
    eps: Sequence[pn.Episode],
    base_med: float,
    base_t: float,
    rng: np.random.Generator,
) -> tuple[list[float], list[float], list[int]]:
    """Random pseudo-episode drops of the same shape: (median falls, true-t moves, rows)."""
    falls, dts, ns = [], [], []
    for _ in range(N_DRAWS):
        pe = pn.pseudo_episodes(rng, eps, list(hc.MARKETS), *PSEUDO_YEARS)
        _, t, n, ts = cell(drop(rows, pe), dose, spec)
        falls.append(fall(base_med, float(np.median(ts))))
        dts.append(t - base_t)
        ns.append(n)
    return falls, dts, ns


def f(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


def gate_report(
    name: str, data: tuple[hc.Dose, list[hc.Row], hc.Spec], rng: np.random.Generator
) -> tuple[list[str], dict[str, float]]:  # pragma: no cover - needs the cache
    dose, rows, spec = data
    out = [f"## {name}", ""]
    b0, t0, n0, ts0 = cell(rows, dose, spec)
    fam0 = pn.family(t0, ts0)
    cells: list[tuple[str, Sequence[pn.Episode]]] = [("Base", ()), ("Drop all five", EPISODES)]
    cells += [(f"Drop {e.name}", (e,)) for e in EPISODES]
    out += [
        "| Cell | rows | b | true t | shifted median | SD | 5/95% | lean (SDs) | rank of 41 |"
        " median move to 0 |",
        "|---|---:|---:|---:|---:|---:|---|---:|---:|---:|",
    ]
    res: dict[str, tuple[float, float, float]] = {}
    for label, eps in cells:
        rr = drop(rows, eps) if eps else rows
        b, t, n, ts = cell(rr, dose, spec)
        fm = pn.family(t, ts)
        mv = fall(fam0.median, fm.median)
        res[label] = (fm.median, t, mv)
        out.append(
            f"| {label} | {n} | {f(b, 3)} | {f(t)} | {f(fm.median)} | {fm.sd:.2f} | "
            f"{f(fm.q05)} / {f(fm.q95)} | {f(fm.lean)} | {fm.rank_low} | {f(mv)} |"
        )
    out.append("")
    # benchmark: drop-all and the single episode that moves the median most toward zero
    med_all, t_all, mv_all = res["Drop all five"]
    falls, dts, ns = bench(rows, dose, spec, EPISODES, fam0.median, t0, rng)
    p_all = pn.percentile(mv_all, falls)
    p_tall = pn.percentile(t_all - t0, dts)
    best = max(EPISODES, key=lambda e: res[f"Drop {e.name}"][2])
    med_b, t_b, mv_b = res[f"Drop {best.name}"]
    falls1, dts1, ns1 = bench(rows, dose, spec, (best,), fam0.median, t0, rng)
    p_b = pn.percentile(mv_b, falls1)
    p_tb = pn.percentile(t_b - t0, dts1)
    half = 0.5 * abs(fam0.median)
    out += [
        f"Random pseudo-episodes (seed {SEED}, {N_DRAWS} draws each; same number of markets and "
        f"years per episode, start year within {PSEUDO_YEARS[0]}-{PSEUDO_YEARS[1]}):",
        "",
        f"- Drop all five: median move to 0 {f(mv_all)} (half-way = {half:.2f}); random drops "
        f"5/50/95% {f(float(np.quantile(falls, 0.05)))} / {f(float(np.median(falls)))} / "
        f"{f(float(np.quantile(falls, 0.95)))} (rows dropped median "
        f"{n0 - int(np.median(ns))}, real {n0 - len(drop(rows, EPISODES))}); real at percentile "
        f"{p_all:.0f}. True t move {f(t_all - t0)}; random 5/50/95% "
        f"{f(float(np.quantile(dts, 0.05)))} / {f(float(np.median(dts)))} / "
        f"{f(float(np.quantile(dts, 0.95)))}; real at percentile {p_tall:.0f}.",
        f"- Largest single episode, {best.name}: median move {f(mv_b)}; random 5/50/95% "
        f"{f(float(np.quantile(falls1, 0.05)))} / {f(float(np.median(falls1)))} / "
        f"{f(float(np.quantile(falls1, 0.95)))} (rows dropped median "
        f"{n0 - int(np.median(ns1))}, real {n0 - len(drop(rows, (best,)))}); percentile "
        f"{p_b:.0f}. True t move {f(t_b - t0)}; percentile {p_tb:.0f}.",
    ]
    carried_all = mv_all >= half and p_all > 90
    carried_one = mv_b >= half and p_b > 90
    verdict = (
        "carried by the shared episodes"
        if carried_all
        else ("not carried" if not carried_one else "drop-all not carried")
    )
    if carried_one:
        verdict += f"; carried by one episode ({best.name})"
    out += ["", f"Reading (card's rule): **{verdict}**.", ""]
    # rho_k
    rt = pn.rho_table(rows, dose, hc.SHIFTS)
    out += [
        f"### rho_k for {name} (true t {f(t0)})",
        "",
        "| k | t_k | rho_k pooled | rho_k within-market | rows |",
        "|---:|---:|---:|---:|---:|",
    ]
    for r, tk in zip(rt, ts0, strict=True):
        out.append(f"| {r.k} | {f(tk)} | {f(r.pooled)} | {f(r.within)} | {r.n} |")
    pooled = np.array([r.pooled for r in rt])
    within = np.array([r.within for r in rt])
    tk = np.array(ts0)
    out += [
        "",
        f"corr(t_k, rho_k x t_0) over the 40 shifts: pooled "
        f"{f(float(np.corrcoef(pooled * t0, tk)[0, 1]))}, within-market "
        f"{f(float(np.corrcoef(within * t0, tk)[0, 1]))}.",
        "",
    ]
    summ = {
        "t0": t0,
        "b0": b0,
        "n0": n0,
        "med0": fam0.median,
        "sd0": fam0.sd,
        "rank0": fam0.rank_low,
        "med_all": med_all,
        "t_all": t_all,
        "p_all": p_all,
    }
    return out, summ


CHECKS: dict[str, tuple[float, float, int]] = {
    "W53": (-2.71, -0.91, 3114),
    "W54": (-1.20, -1.21, 0),
    "W55": (-1.37, -0.74, 2500),
}


def reproduced(name: str, s: Mapping[str, float]) -> bool:
    t, med, n = CHECKS[name]
    return abs(s["t0"] - t) < 0.006 and abs(s["med0"] - med) < 0.006 and (n == 0 or s["n0"] == n)


def main() -> None:  # pragma: no cover - needs the cache
    rng = np.random.default_rng(SEED)
    lines = [f"# panel-episodes-1, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    lines += ["Episodes (card): " + "; ".join(
        f"{e.name}: {', '.join(e.markets)} {e.first // 12}-{e.last // 12}" for e in EPISODES
    ) + ".", ""]  # fmt: skip
    loaders: list[tuple[str, Callable[[], tuple[hc.Dose, list[hc.Row], hc.Spec] | None]]] = [
        ("W53", g5.load_real),
        ("W54", g5.load_w54),
        ("W55", load_w55),
    ]
    for name, load in loaders:
        data = load()
        if data is None:
            lines += [f"## {name}", "", "Cached inputs not found: skipped.", ""]
            continue
        out, s = gate_report(name, data, rng)
        ok = reproduced(name, s)
        lines += out
        lines.append(
            f"Reproduction of {name}'s record: {'yes' if ok else 'NO'} (t {f(s['t0'])}, shifted "
            f"median {f(s['med0'])}, SD {s['sd0']:.2f}, rank {int(s['rank0'])}, rows "
            f"{int(s['n0'])})."
        )
        lines.append("")
        print(name, "done", flush=True)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "panel-episodes-1.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


BAND = tuple(range(25, 38))  # the leaning shifts of W53/W54 (gate-null-5)


def posthoc() -> None:  # pragma: no cover - needs the cache
    """Shown after the card's run (post hoc): mean t_k over the leaning band k 25..37 and the
    shifted median per cell, including all episodes but Japan."""
    lines = [f"# panel-episodes-1 post hoc, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    lines += [
        "| Gate | Cell | rows | true t | shifted median | mean t_k, k 25-37 |",
        "|---|---|---:|---:|---:|---:|",
    ]
    e2 = EPISODES[1]
    cells: list[tuple[str, Sequence[pn.Episode]]] = [
        ("Base", ()),
        ("Drop all five", EPISODES),
        ("Drop E2 Japan only", (e2,)),
        ("Drop E4 euro periphery only", (EPISODES[3],)),
        ("Drop all but E2", tuple(e for e in EPISODES if e is not e2)),
    ]
    for name, load in (("W53", g5.load_real), ("W54", g5.load_w54), ("W55", load_w55)):
        data = load()
        if data is None:
            continue
        dose, rows, spec = data
        for label, eps in cells:
            rr = drop(rows, eps) if eps else rows
            _, t, n, ts = cell(rr, dose, spec)
            band = float(np.mean([tk for k, tk in zip(hc.SHIFTS, ts, strict=True) if k in BAND]))
            lines.append(
                f"| {name} | {label} | {n} | {f(t)} | {f(float(np.median(ts)))} | {f(band)} |"
            )
    (RESULTS / "panel-episodes-1-posthoc.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if sys.argv[1:] == ["posthoc"]:
        posthoc()
    else:
        main()
