"""invest-rescore-1: invest-1's rules without Shiller's interpolated 10-year yield (pre 1953-04).

Card: research/cards/invest-rescore-1.md. Record: research/invest-rescore-1.md.

Run: GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/investrescore1.py [--no-log]
Appends `robustness` rows to research/tries.md and writes research/results/invest-rescore-1.md.
Every number goes through research/lib/invest1.py unchanged (load, signals, rules, simulate,
pval); only the data input (`y`, the 10-year yield, and `B`, the bond return) is replaced.
"""

from __future__ import annotations

import sys
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import invest1 as inv  # noqa: E402

RESEARCH = Path(__file__).resolve().parents[1]
TRIES = RESEARCH / "tries.md"
RESULTS = RESEARCH / "results" / "invest-rescore-1.md"
IDEA = "invest-rescore-1"

K53 = inv.mi(1953, 4)  # first month of Shiller's real monthly 10-year yield (before: interpolated)
NAN = float("nan")


# ---------------------------------------------------------------- data inputs (the only change)


def post53(raw: inv.Raw) -> inv.Raw:
    """(a) No yield before 1953-04; bond returns from 1953-05."""
    y = raw.y.copy()
    y[:K53] = NAN
    return replace(raw, y=y, B=inv.bond_returns(y))


def jan_points(raw: inv.Raw, lag12: bool = False) -> inv.Raw:
    """(b) Before 1953-04 the yield is the January point of the year, known from that January's
    decision on (lag12: known only from the December decision of the same year). Bonds earn the
    T-bill rate for return months through 1953-04 (no clean monthly bond return is cached)."""
    y = raw.y.copy()
    for i in range(K53):
        year, month = divmod(i, 12)  # month 0 = January
        src = inv.mi(inv.Y0 + year, 1)
        if lag12 and month < 11:
            src -= 12
        y[i] = raw.y[src] if src >= 0 else NAN
    B = inv.bond_returns(y)
    B[: K53 + 1] = raw.rf[: K53 + 1]
    return replace(raw, y=y, B=B)


def orig_bills(raw: inv.Raw) -> inv.Raw:
    """Control for (b), descriptive and not logged: invest-1's interpolated yields in the
    signals, but bonds earn the T-bill rate through 1953-04 as in (b). Separates (b)'s two
    changes: taking the bond sleeve out before 1953 vs de-interpolating the yields."""
    B = raw.B.copy()
    B[: K53 + 1] = raw.rf[: K53 + 1]
    return replace(raw, B=B)


# ---------------------------------------------------------------- scoring

TRAIN = (inv.mi(1927, 1), inv.mi(1989, 12))
TRAIN53 = (inv.mi(1953, 5), inv.mi(1989, 12))
OOS = inv.PERIODS["oos"]
RULES = {**inv.BASELINES, **inv.VARIANTS}
KINDS = {k: "baseline" for k in inv.BASELINES} | {k: "variant" for k in inv.VARIANTS}
TRAIN_DECADES = [d for d in inv.DECADES if d[1] <= 1989]
SPLIT = [("1927-01..1953-04", inv.mi(1927, 1), K53), ("1953-05..1989-12", K53 + 1, TRAIN[1])]

NO_LOG = "--no-log" in sys.argv


def log_try(variant: str, period: str, run: inv.Run) -> None:
    if NO_LOG:
        return
    last = run.first + len(run.ret) - 1
    row = (
        f"| {datetime.now(UTC):%Y-%m-%d %H:%M} | {IDEA} | {variant} | robustness | {period} | "
        f"{inv.ym(run.first)} | {inv.ym(last)} | {inv.sharpe_m(run.excess):.2f} | "
        f"{np.prod(1 + run.ret) - 1:+.1%} | {inv.max_dd(run.ret):.1%} | {run.turnover:.2f} |\n"
    )
    with TRIES.open("a") as f:
        f.write(row)


def score(
    raw: inv.Raw, window: tuple[int, int], scheme: str, period: str, log: bool
) -> tuple[list[str], dict[str, dict[str, float]], dict[str, inv.Run]]:
    g = inv.signals(raw)
    a, b = window
    runs = {}
    for k, f in RULES.items():
        ws, wb = f(g)
        runs[k] = inv.simulate(ws, wb, raw.S, raw.B, raw.rf, a, b)
        if log:
            log_try(f"{k} @{scheme}", period, runs[k])
    base, trend = runs["6040"], runs["tsmom12-m"]
    decs = [d for d in TRAIN_DECADES if inv.mi(d[1], 12) >= a] if period == "train" else []
    lines = [
        f"### {scheme}, {period} ({inv.ym(a)} .. {inv.ym(b)})",
        "",
        "| Rule | Kind | Sharpe | vs 6040 | p | vs tsmom12-m | p | Max DD | Turnover/yr"
        + (f" | decades ahead of 6040 (of {len(decs)})" if decs else "")
        + " |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|" + ("---:|" if decs else ""),
    ]
    stats: dict[str, dict[str, float]] = {}
    for k, r in runs.items():
        sh = inv.sharpe_m(r.excess)
        d6 = sh - inv.sharpe_m(base.excess)
        dt = sh - inv.sharpe_m(trend.excess)
        p6 = inv.pval(r.excess, base.excess) if k != "6040" else NAN
        pt = inv.pval(r.excess, trend.excess) if k != "tsmom12-m" else NAN
        ahead = 0
        for lo_y, hi_y in decs:
            lo, hi = max(inv.mi(lo_y, 1), a), inv.mi(hi_y, 12)
            ahead += inv.sharpe_m(inv.sub(r, lo, hi)) > inv.sharpe_m(inv.sub(base, lo, hi))
        stats[k] = {"sh": sh, "d6": d6, "p6": p6, "dt": dt, "pt": pt, "dd": inv.max_dd(r.ret)}
        lines.append(
            f"| {k} | {KINDS[k]} | {sh:.2f} | {d6:+.2f} | {p6:.3f} | {dt:+.2f} | {pt:.3f} | "
            f"{inv.max_dd(r.ret):.1%} | {r.turnover:.2f}" + (f" | {ahead}" if decs else "") + " |"
        )
    return lines + [""], stats, runs


def split_lines(scheme: str, runs: dict[str, inv.Run]) -> list[str]:
    """Descriptive (not logged): the train gains before and after 1953-04 inside one run."""
    out = [f"### {scheme}: train split at 1953-04 (descriptive, not logged)", "",
           "| Rule | " + " | ".join(f"{n}: vs 6040 | p | vs tsmom12-m | p" for n, _, _ in SPLIT)
           + " |", "|---|" + "---:|" * 8]  # fmt: skip
    for k in ("ecy-tilt", "ecy-trend", "real-tilt", "term-tilt", "cape-tilt", "tsmom12-m"):
        cells = []
        for _, lo, hi in SPLIT:
            r, b6, bt = (inv.sub(runs[x], lo, hi) for x in (k, "6040", "tsmom12-m"))
            d6 = inv.sharpe_m(r) - inv.sharpe_m(b6)
            dt = inv.sharpe_m(r) - inv.sharpe_m(bt)
            pt = inv.pval(r, bt) if k != "tsmom12-m" else NAN
            cells.append(f"{d6:+.2f} | {inv.pval(r, b6):.3f} | {dt:+.2f} | {pt:.3f}")
        out.append(f"| {k} | " + " | ".join(cells) + " |")
    return out + [""]


def main() -> None:
    raw = inv.load()
    schemes = [
        # (name, data, window, log)
        ("orig", raw, TRAIN, False),  # invest-1 as published: reproduction check, not logged
        ("orig-bills", orig_bills(raw), TRAIN, False),  # control for (b): bills only, not logged
        ("post53", post53(raw), TRAIN53, True),
        ("orig-win53", raw, TRAIN53, True),
        ("jan-points", jan_points(raw), TRAIN, True),
        ("jan-points-lag12", jan_points(raw, lag12=True), TRAIN, True),
    ]
    out = [
        "# invest-rescore-1 results (generated by `research/lib/investrescore1.py`; card in "
        "`cards/invest-rescore-1.md`)",
        "",
        f"Generated {datetime.now(UTC):%Y-%m-%d %H:%M} UTC. invest-1's functions unchanged; only "
        "the 10-year yield and bond return inputs differ. Monthly; Sharpe in excess of T-bills "
        "x sqrt(12); p = one-sided paired stationary bootstrap (block 24 months, 2,000 draws, "
        "seed 0); 10 bps per side. `orig` = invest-1's inputs (reproduces its table; not "
        "logged). `orig-bills` = `orig`'s interpolated yields, but bonds earn T-bills through "
        "1953-04 as in `jan-points` (control for (b); descriptive, not logged).",
        "",
        "## Train",
        "",
    ]
    summary: dict[tuple[str, str], dict[str, dict[str, float]]] = {}
    split_runs: dict[str, dict[str, inv.Run]] = {}
    for name, data, window, log in schemes:
        lines, st, runs = score(data, window, name, "train", log)
        out += lines
        summary[name, "train"] = st
        if window == TRAIN:
            split_runs[name] = runs
    out += ["## OOS under the rescored inputs (percentile history changes only)", ""]
    for name, data in (("post53", post53(raw)), ("jan-points", jan_points(raw))):
        lines, st, _ = score(data, OOS, name, "oos", True)
        out += lines
        summary[name, "oos"] = st
    out += ["## Train split at 1953-04", ""]
    for name, runs in split_runs.items():
        out += split_lines(name, runs)
    out += ["## Key rows", "", "| Scheme | Period | ecy-trend vs tsmom12-m | p | ecy-trend vs 6040 "
            "| p | ecy-tilt vs 6040 | p |", "|---|---|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for (name, period), st in summary.items():
        et, ei = st["ecy-trend"], st["ecy-tilt"]
        out.append(f"| {name} | {period} | {et['dt']:+.2f} | {et['pt']:.3f} | {et['d6']:+.2f} | "
                   f"{et['p6']:.3f} | {ei['d6']:+.2f} | {ei['p6']:.3f} |")  # fmt: skip
    RESULTS.write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
