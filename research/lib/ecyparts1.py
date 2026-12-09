"""ecy-parts-1: which input carries ecy-trend's train edge over tsmom12-m?

Card: research/cards/ecy-parts-1.md. Record: research/ecy-parts-1.md.

Run: GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/ecyparts1.py [--no-log]
Appends rows to research/tries.md and writes research/results/ecy-parts-1.md. Every number goes
through research/lib/invest1.py unchanged (load, signals, pctile, _on, simulate, pval); the two
data schemes of invest-rescore-1 (PR #250) are re-implemented here to the same definition (a test
checks they equal investrescore1's), and the run stops before logging anything if they do not
reproduce its ecy-trend rows.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import invest1 as inv  # noqa: E402

RESEARCH = Path(__file__).resolve().parents[1]
TRIES = RESEARCH / "tries.md"
RESULTS = RESEARCH / "results" / "ecy-parts-1.md"
IDEA = "ecy-parts-1"

K53 = inv.mi(1953, 4)  # first month of Shiller's real monthly 10-year yield (before: interpolated)
NAN = float("nan")
TRAIN = (inv.mi(1927, 1), inv.mi(1989, 12))
TRAIN53 = (inv.mi(1953, 5), inv.mi(1989, 12))
OOS = inv.PERIODS["oos"]
SPLIT = [("1927-01..1953-04", TRAIN[0], K53), ("1953-05..1989-12", K53 + 1, TRAIN[1])]

Weights = tuple[np.ndarray, np.ndarray]


# ---------------------------------------------------------------- data schemes (as PR #250)


def post53(raw: inv.Raw) -> inv.Raw:
    """(a) No yield before 1953-04; bond returns from 1953-05."""
    y = raw.y.copy()
    y[:K53] = NAN
    return replace(raw, y=y, B=inv.bond_returns(y))


def jan_points(raw: inv.Raw) -> inv.Raw:
    """(b) Before 1953-04 the yield is the January point of its year (known from that January's
    decision on); bonds earn the T-bill rate for return months through 1953-04."""
    y = raw.y.copy()
    for i in range(K53):
        y[i] = raw.y[(i // 12) * 12]
    B = inv.bond_returns(y)
    B[: K53 + 1] = raw.rf[: K53 + 1]
    return replace(raw, y=y, B=B)


def bills_before53(raw: inv.Raw) -> inv.Raw:
    """Lead's control: the given yields, bond returns = T-bill through return month 1953-04."""
    B = raw.B.copy()
    B[: K53 + 1] = raw.rf[: K53 + 1]
    return replace(raw, B=B)


def bills_only(raw: inv.Raw) -> inv.Raw:
    """Bond returns = T-bill in every month (stocks/cash only; signals unchanged)."""
    return replace(raw, B=raw.rf.copy())


# ---------------------------------------------------------------- the parts of ecy


def parts(raw: inv.Raw) -> dict[str, np.ndarray]:
    """ey, y, infl10 exactly as invest1.signals builds ecy = ey - (y - infl10)."""
    cpi_l = inv.shift(raw.CPI, inv.LAG_CPI)
    infl10 = (cpi_l / inv.shift(cpi_l, 120)) ** 0.1 - 1
    return {"ey": inv.signals(raw)["ey"], "y": raw.y, "infl10": infl10}


def ablated_signal(raw: inv.Raw, name: str) -> np.ndarray:
    """The ranked signal of an ablation: frozen inputs drop out (a constant does not change a
    rank); NaN wherever the full ecy is NaN, so the tilt switches on in the same month."""
    p = parts(raw)
    full = p["ey"] - (p["y"] - p["infl10"])
    sig = {
        "full": full,
        "no-cape": -p["y"] + p["infl10"],
        "no-infl": p["ey"] - p["y"],
        "no-yield": p["ey"] + p["infl10"],
    }[name]
    return np.where(np.isnan(full), NAN, sig)


def tilt_weights(sig: np.ndarray) -> Weights:
    s = 0.6 + 0.6 * (inv.pctile(sig) - 0.5)
    return s, 1 - s


def trend(w: Weights, g: dict[str, np.ndarray]) -> Weights:
    return w[0] * inv._on(g["mom_s"]), w[1] * inv._on(g["mom_b"])


def ablation(raw: inv.Raw, name: str) -> Weights:
    """Weights of ecy-trend with one part frozen or removed (card table)."""
    g = inv.signals(raw)
    if name == "no-trend":
        return tilt_weights(ablated_signal(raw, "full"))
    if name == "no-value":
        return trend((np.full(inv.N, 0.6), np.full(inv.N, 0.4)), g)
    return trend(tilt_weights(ablated_signal(raw, name)), g)


def cape_infl_trend(raw: inv.Raw) -> Weights:
    """The one simplified rule: tilt on p(ey + infl10) (own full history), trend overlay."""
    p = parts(raw)
    return trend(tilt_weights(p["ey"] + p["infl10"]), inv.signals(raw))


# ---------------------------------------------------------------- scoring

NO_LOG = "--no-log" in sys.argv
PENDING: list[str] = []  # rows are written together at the end, so a crash logs nothing twice


def log_try(variant: str, kind: str, period: str, run: inv.Run) -> None:
    last = run.first + len(run.ret) - 1
    row = (
        f"| {datetime.now(UTC):%Y-%m-%d %H:%M} | {IDEA} | {variant} | {kind} | {period} | "
        f"{inv.ym(run.first)} | {inv.ym(last)} | {inv.sharpe_m(run.excess):.2f} | "
        f"{np.prod(1 + run.ret) - 1:+.1%} | {inv.max_dd(run.ret):.1%} | {run.turnover:.2f} |\n"
    )
    PENDING.append(row)


def flush_rows() -> None:
    if NO_LOG:
        return
    with TRIES.open("a") as f:
        f.writelines(PENDING)


def run_of(raw: inv.Raw, w: Weights, window: tuple[int, int]) -> inv.Run:
    return inv.simulate(w[0], w[1], raw.S, raw.B, raw.rf, *window)


def versus(a: inv.Run, b: inv.Run) -> tuple[float, float]:
    """Excess-Sharpe gain of a over b and invest-1's one-sided bootstrap p."""
    return inv.sharpe_m(a.excess) - inv.sharpe_m(b.excess), inv.pval(a.excess, b.excess)


def classify(g: float, gx: float, px: float) -> str:
    """Card: carries if g_X <= g/2 and p_X > 0.10; adds nothing if g_X >= 0.8 g."""
    if gx <= g / 2 and px > 0.10:
        return "carries"
    if gx >= 0.8 * g:
        return "adds nothing"
    return "partly"


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra = np.argsort(np.argsort(a))
    rb = np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


ABLATIONS = ["no-cape", "no-infl", "no-yield", "no-trend", "no-value", "bills-only"]
REPRO = {"jan-points": (0.11, 0.001), "post53": (0.06, 0.099), "orig": (0.09, 0.002)}


def main() -> None:
    raw = inv.load()
    ways: dict[str, tuple[inv.Raw, tuple[int, int]]] = {
        "jan-points": (jan_points(raw), TRAIN),
        "post53": (post53(raw), TRAIN53),
    }
    tsm: Callable[[inv.Raw], Weights] = lambda r: inv.tsmom12(inv.signals(r))  # noqa: E731
    out = [
        "# ecy-parts-1 results (generated by `research/lib/ecyparts1.py`; card in "
        "`cards/ecy-parts-1.md`)",
        "",
        f"Generated {datetime.now(UTC):%Y-%m-%d %H:%M} UTC. invest-1's functions unchanged. "
        "Monthly; Sharpe in excess of T-bills x sqrt(12); gain = excess Sharpe minus "
        "`tsmom12-m`'s on the same data; p = one-sided paired stationary bootstrap (block 24 "
        "months, 2,000 draws, seed 0); 10 bps per side.",
        "",
    ]
    # reproduction check first: nothing is logged unless invest-1 / #250 rows come back
    base: dict[str, tuple[float, float, inv.Run, inv.Run]] = {}
    for name, (data, win) in {**ways, "orig": (raw, TRAIN)}.items():
        full = run_of(data, inv.ecy_trend(inv.signals(data)), win)
        t = run_of(data, tsm(data), win)
        g, p = versus(full, t)
        want = REPRO[name]
        if round(g, 2) != want[0] or abs(p - want[1]) > 0.0015:
            raise SystemExit(f"reproduction failed for {name}: {g:+.3f} p {p:.3f}, want {want}")
        base[name] = (g, p, full, t)
    out += ["## Reproduction (not logged)", "", "| Scheme | ecy-trend vs tsmom12-m | p |",
            "|---|---:|---:|"]  # fmt: skip
    out += [f"| {k} | {v[0]:+.3f} | {v[1]:.3f} |" for k, v in base.items()]
    out.append("")

    # ablations, both ways
    out += ["## Ablations (train; ecy-trend with one part frozen, against tsmom12-m)", "",
            "| Way | Ablation | Sharpe | tsmom12-m | gain | p | gain / full | class | Max DD |",
            "|---|---|---:|---:|---:|---:|---:|---|---:|"]  # fmt: skip
    res: dict[tuple[str, str], tuple[float, float, str]] = {}
    for way, (data, win) in ways.items():
        g0, p0, full, t0 = base[way]
        out.append(f"| {way} | full | {inv.sharpe_m(full.excess):.2f} | "
                   f"{inv.sharpe_m(t0.excess):.2f} | {g0:+.3f} | {p0:.3f} | 1.00 | - | "
                   f"{inv.max_dd(full.ret):.1%} |")  # fmt: skip
        for ab in ABLATIONS:
            if ab == "bills-only":
                d = bills_only(data)
                r = run_of(d, inv.ecy_trend(inv.signals(d)), win)
                t = run_of(d, tsm(d), win)
                log_try(f"tsmom12-m bills-only @{way}", "robustness", "train", t)
            else:
                r, t = run_of(data, ablation(data, ab), win), t0
            log_try(f"ecy-trend {ab} @{way}", "robustness", "train", r)
            gx, px = versus(r, t)
            cls = classify(g0, gx, px)
            res[way, ab] = (gx, px, cls)
            out.append(f"| {way} | {ab} | {inv.sharpe_m(r.excess):.2f} | "
                       f"{inv.sharpe_m(t.excess):.2f} | {gx:+.3f} | {px:.3f} | {gx / g0:.2f} | "
                       f"{cls} | {inv.max_dd(r.ret):.1%} |")  # fmt: skip
    out += ["", "| Ablation | (b) jan-points | (a) post53 | overall |", "|---|---|---|---|"]
    overall: dict[str, str] = {}
    for ab in ABLATIONS:
        cb, ca = res["jan-points", ab][2], res["post53", ab][2]
        overall[ab] = cb if cb == ca else "mixed"
        out.append(f"| {ab} | {cb} | {ca} | {overall[ab]} |")
    out.append("")

    # bond-sleeve 2x2 before 1953 (whole train)
    jan = ways["jan-points"][0]
    cells = {
        "orig": raw,
        "orig-bills53": bills_before53(raw),
        "jan-bonds53": replace(jan, B=raw.B.copy()),
        "jan-points": jan,
    }
    out += ["## Bond sleeve before 1953 (2x2, whole train 1927-01..1989-12)", "",
            "| Cell | yields pre-1953 | bonds pre-1953 | gain | p | "
            + " | ".join(f"{n} gain | p" for n, _, _ in SPLIT) + " |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    gains: dict[str, float] = {}
    for name, d in cells.items():
        r = run_of(d, inv.ecy_trend(inv.signals(d)), TRAIN)
        t = run_of(d, tsm(d), TRAIN)
        if name in ("orig-bills53", "jan-bonds53"):
            log_try(f"ecy-trend @{name}", "robustness", "train", r)
        gx, px = versus(r, t)
        gains[name] = gx
        sp = []
        for _, lo, hi in SPLIT:
            a, b = inv.sub(r, lo, hi), inv.sub(t, lo, hi)
            sp.append(f"{inv.sharpe_m(a) - inv.sharpe_m(b):+.3f} | {inv.pval(a, b):.3f}")
        yl = "interpolated" if name.startswith("orig") else "January points"
        bl = "bills" if name in ("orig-bills53", "jan-points") else "interpolated"
        out.append(f"| {name} | {yl} | {bl} | {gx:+.3f} | {px:.3f} | " + " | ".join(sp) + " |")
    d_all = gains["jan-points"] - gains["orig"]
    share = (gains["orig-bills53"] - gains["orig"]) / d_all if d_all else NAN
    out += ["", f"Share of the orig -> (b) change due to the bond sleeve: {share:.2f} "
            f"(orig {gains['orig']:+.3f}, orig-bills53 {gains['orig-bills53']:+.3f}, "
            f"jan-points {gains['jan-points']:+.3f}).", ""]  # fmt: skip

    # descriptive: rank correlations and the tilt x trend 2x2
    out += [
        "## Descriptive (not logged)",
        "",
        "Spearman correlation of p(full ecy) with p(ablated signal), decision months of the "
        "train window:",
        "",
        "| Way | no-cape | no-infl | no-yield |",
        "|---|---:|---:|---:|",
    ]
    for way, (data, (a, b)) in ways.items():
        pf = inv.pctile(ablated_signal(data, "full"))[a - 1 : b]
        cs = [spearman(pf, inv.pctile(ablated_signal(data, k))[a - 1 : b])
              for k in ("no-cape", "no-infl", "no-yield")]  # fmt: skip
        out.append(f"| {way} | " + " | ".join(f"{c:.2f}" for c in cs) + " |")
    out += ["", "Tilt x trend (gain of the ecy tilt over its untilted base):", "",
            "| Way | ecy-tilt vs 6040 | p | ecy-trend vs no-value (60/40 in trend) | p | "
            "no-value vs tsmom12-m | p |", "|---|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for way, (data, win) in ways.items():
        g = inv.signals(data)
        tilt = run_of(data, inv.VARIANTS["ecy-tilt"](g), win)
        b6 = run_of(data, inv.BASELINES["6040"](g), win)
        nv = run_of(data, ablation(data, "no-value"), win)
        _, _, full, t0 = base[way]
        c = [versus(tilt, b6), versus(full, nv), versus(nv, t0)]
        out.append(f"| {way} | " + " | ".join(f"{x:+.3f} | {y:.3f}" for x, y in c) + " |")
    out.append("")

    # the one simplified rule
    out += ["## cape-infl-trend (the one pre-declared simplified rule)", "",
            "| Period | Sharpe | tsmom12-m | gain | p | ecy-trend gain (same data) | Max DD |",
            "|---|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    simp = [("train (b) jan-points", jan, TRAIN, "train", "@jan-points"),
            ("train (a) post53", ways["post53"][0], TRAIN53, "train", "@post53"),
            ("OOS 1990-2025, invest-1 inputs", raw, OOS, "oos", "")]  # fmt: skip
    for label, d, win, period, tag in simp:
        r = run_of(d, cape_infl_trend(d), win)
        t = run_of(d, tsm(d), win)
        e = run_of(d, inv.ecy_trend(inv.signals(d)), win)
        log_try(f"cape-infl-trend {tag}".strip(), "variant", period, r)
        gx, px = versus(r, t)
        ge, pe = versus(e, t)
        out.append(f"| {label} | {inv.sharpe_m(r.excess):.2f} | {inv.sharpe_m(t.excess):.2f} | "
                   f"{gx:+.3f} | {px:.3f} | {ge:+.3f} (p {pe:.3f}) | "
                   f"{inv.max_dd(r.ret):.1%} |")  # fmt: skip
    out += ["", "## Card verdicts", ""]
    out += [f"- {ab}: {overall[ab]}" for ab in ABLATIONS]
    RESULTS.write_text("\n".join(out) + "\n")
    flush_rows()
    print("\n".join(out))


if __name__ == "__main__":
    main()
