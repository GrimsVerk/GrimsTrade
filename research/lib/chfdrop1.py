"""Lane chf-drop-1: leave-one-country-out refit of the inflation family W63 and W66 (descriptive,
no gate; card pushed before any number: research/cards/chf-drop-1.md).

How much of W63's (t -0.70) and W66's (t -1.59) wrong-side lean on the 7-country bond panel
comes from one country? Switzerland was flagged by w66-capital-1 (#296); every country is
dropped in turn so it is not singled out post hoc. Doses, outcome, rows, fit and nulls are the
gates' own code (`inflmemxc1`, `wide39`, `hhcredit1.surrogates`), imported unchanged; this
module only loops over country sets.

    uv run python -I research/lib/chfdrop1.py   # the one run -> results/chf-drop-1.md
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import inflmemxc1 as ix  # noqa: E402
import wide39 as w39  # noqa: E402

RESULTS = HERE.parent / "results"
FLAGGED = "CH"
N_SP = 1000
# (gate, IAAFT seed of the gate, shared-phase seed): W66's as wide-39, W63's S seed as #296's A
SEEDS = {"W63": (ix.SEED, 6870), "W66": (w39.SEED, w39.SEED_SP)}
PUBLISHED = {"W63": (-1.966, -0.70, 24, 29), "W66": (-6.236, -1.59, 40, 36)}

Panel = dict[str, dict[int, float]]


def panel_without(
    own: Mapping[str, Mapping[int, float]],
    ex: Mapping[str, Mapping[int, float]],
    drop: str | None,
    markets: Sequence[str] = ix.GATE,
) -> tuple[tuple[str, ...], Panel, Panel, list[ix.Row]]:
    """(markets, dose, relative outcome, gate rows) of the panel without `drop` (None: all),
    built exactly as the gates build theirs."""
    ms = tuple(c for c in markets if c != drop)
    dose = ix.demean(own, ms)
    rel = ix.relative(ex, ms)
    return ms, dose, rel, ix.rows_for(rel, dose, *ix.ROWS)


def fwl_contrib(
    rows: Sequence[ix.Row], dose: Mapping[str, Mapping[int, float]]
) -> tuple[float, dict[str, float]]:
    """(b, contribution of each country's rows to b) for y ~ D + c12 + c36 + country dummies:
    b = sum_i w_i y_i with w = x~ / (x~ . x~), x~ = D residualised on the rest (exact OLS)."""
    cs = sorted({r[0] for r in rows})
    z = np.zeros((len(rows), 2 + len(cs)))
    x = np.empty(len(rows))
    y = np.empty(len(rows))
    for n, (c, m, yy, c12, c36) in enumerate(rows):
        x[n] = dose[c][m]
        z[n, 0], z[n, 1] = c12, c36
        z[n, 2 + cs.index(c)] = 1.0
        y[n] = yy
    xr = x - z @ np.linalg.lstsq(z, x, rcond=None)[0]
    wts = xr / float(xr @ xr)
    out = {c: 0.0 for c in cs}
    for n, r in enumerate(rows):
        out[r[0]] += float(wts[n] * y[n])
    return float(wts @ y), out


def halfway(t_full: float, t_drop: float) -> bool:
    """True if t_drop is at least half-way from t_full to 0, or past 0 (card's rule)."""
    if math.isnan(t_drop):
        return False
    return t_drop >= t_full / 2 if t_full < 0 else t_drop <= t_full / 2


def reading(t_full: float, t_drop: Mapping[str, float], flagged: str = FLAGGED) -> str:
    """The card's reading for one dose from the leave-one-country-out t's."""
    moved = sorted(c for c, t in t_drop.items() if halfway(t_full, t))
    others = [c for c in moved if c != flagged]
    if flagged in moved and not others:
        return f"{flagged} carries the lean"
    if flagged in moved:
        return f"shared ({', '.join(moved)})"
    if others:
        return f"another country carries it ({', '.join(others)})"
    return "no single country carries it"


def null_summary(ts: Sequence[float]) -> tuple[float, float, float]:
    """(median, 5%, 95%) of a null family (NaN ignored)."""
    a = np.array([t for t in ts if not math.isnan(t)])
    return float(np.median(a)), float(np.quantile(a, 0.05)), float(np.quantile(a, 0.95))


# ------------------------------------------------------------------ run (needs the cache)


def main() -> None:  # pragma: no cover - needs the cache
    import hhcredit1
    from wide30 import detrend

    cpi, ex, _, _ = ix.load()
    owns: dict[str, Panel] = {
        "W63": {c: detrend(ix.country_stats(cpi[c], "dfa")) for c in ix.GATE},
        "W66": {c: detrend(w39.country_unc(cpi[c])) for c in ix.GATE},
    }
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s, flush=True)
        lines.append(s)

    readings: dict[str, str] = {}
    for gate, own in owns.items():
        seed_iaaft, seed_sp = SEEDS[gate]
        say(f"## {gate}")
        say()
        say(
            "Primary: the panel without X (dose demeaned and outcome relative over the six "
            "others; rows, fit and nulls by the gate's own code). Shifted rank and IAAFT rank: "
            "1 = highest t of 41. S: shared-phase null, 1,000 draws."
        )
        say()
        say(
            "| Dropped | b | DK t | rows | acf1 | shifted rank | shifted median (5/95%) | "
            "IAAFT rank | IAAFT median | S pct | S P(abs t >= 2) | S mean t | half-way |"
        )
        say("|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|")
        t_full = math.nan
        t_drop: dict[str, float] = {}
        full_rows: list[ix.Row] = []
        full_dose: Panel = {}
        for drop in (None, *ix.GATE):
            ms, dose, rel, rows = panel_without(own, ex, drop)
            b, t, n = ix.fit(rows, dose)
            ts_shift = [ix.fit(rows, dose, k)[1] for k in ix.SHIFTS]
            sur = hhcredit1.surrogates(dose, ix.N_SURR, seed_iaaft)
            ts_surr = [ix.fit(rows, s)[1] for s in sur]
            g, mask, cs, m0 = w39.to_grid(dose)
            spa = w39.shared_phase(np.random.default_rng(seed_sp), g, mask, N_SP)
            ts_sp = [ix.fit(rows, w39.grid_dose(spa, mask, cs, m0, k))[1] for k in range(N_SP)]
            asp = np.abs(np.array([v for v in ts_sp if not math.isnan(v)]))
            acf = ix.pooled_acf(dose, *ix.ROWS)
            md, q5, q95 = null_summary(ts_shift)
            r_shift, r_surr = ix.rank_high(t, ts_shift), ix.rank_high(t, ts_surr)
            if drop is None:
                t_full, full_rows, full_dose = t, rows, dose
                pb, pt, prs, pri = PUBLISHED[gate]
                same = round(b, 3) == pb and round(t, 2) == pt and r_shift == prs and r_surr == pri
                hw = "baseline (reproduces: " + ("yes" if same else "NO") + ")"
                if not same:
                    say(f"| none | {b:+.3f} | {t:+.2f} | {n} | baseline does NOT reproduce |")
                    raise SystemExit("baseline does not reproduce the published gate")
            else:
                t_drop[drop] = t
                hw = "yes" if halfway(t_full, t) else "no"
            say(
                f"| {drop or 'none (7 countries)'} | {b:+.3f} | {t:+.2f} | {n} | {acf:.3f} | "
                f"{r_shift} | {md:+.2f} ({q5:+.2f}/{q95:+.2f}) | {r_surr} | "
                f"{null_summary(ts_surr)[0]:+.2f} | {w39.percentile(t, ts_sp):.1f} | "
                f"{np.mean(asp >= 2):.1%} | {np.nanmean(ts_sp):+.2f} | {hw} |"
            )
        readings[gate] = reading(t_full, t_drop)
        say()
        say(f"Card's rule (half-way line t >= {t_full / 2:+.3f}): **{gate}: {readings[gate]}**.")

        # secondary: X's rows dropped from the 7-country fit, benchmark kept
        bf, contrib = fwl_contrib(full_rows, full_dose)
        b0 = ix.fit(full_rows, full_dose)[0]
        say()
        say(
            "Secondary: X's rows dropped from the seven-country fit (dose and benchmark over "
            f"all seven kept), and the exact FWL contribution of X's rows to the full b_y "
            f"(contributions sum to {sum(contrib.values()):+.3f}; FWL b {bf:+.3f}; fit b "
            f"{b0:+.3f})."
        )
        say()
        say("| X | b without X's rows | DK t | rows | shifted rank | FWL contrib. | share of b |")
        say("|---|---:|---:|---:|---:|---:|---:|")
        for c in ix.GATE:
            rs = [r for r in full_rows if r[0] != c]
            b, t, n = ix.fit(rs, full_dose)
            rk = ix.rank_high(t, [ix.fit(rs, full_dose, k)[1] for k in ix.SHIFTS])
            say(
                f"| {c} | {b:+.3f} | {t:+.2f} | {n} | {rk} | {contrib[c]:+.3f} | "
                f"{100 * contrib[c] / bf:.0f}% |"
            )

        # CH without 2020-01 .. 2023-12 rows
        _, dch, rch, _ = panel_without(own, ex, FLAGGED)
        rows_np = ix.rows_for(rch, dch, *ix.ROWS, drop=ix.PANDEMIC)
        _, dall, rall, _ = panel_without(own, ex, None)
        rows_ap = ix.rows_for(rall, dall, *ix.ROWS, drop=ix.PANDEMIC)
        say()
        say(
            "Without rows 2020-01 .. 2023-12: seven countries "
            f"{ix.fmt(*ix.fit(rows_ap, dall))}; without CH as well "
            f"{ix.fmt(*ix.fit(rows_np, dch))} (b | t | rows)."
        )
        say()

    fam = all(r == f"{FLAGGED} carries the lean" for r in readings.values())
    verdict = "the lean is Switzerland's" if fam else "not Switzerland's alone"
    say(f"**Family (card): {verdict}** (W63: {readings['W63']}; W66: {readings['W66']}).")
    out = RESULTS / "chf-drop-1.md"
    out.write_text(
        "# chf-drop-1: leave-one-country-out of W63 and W66 (descriptive)\n\n"
        "Lane chf-drop-1, card `research/cards/chf-drop-1.md`; produced by "
        "`research/lib/chfdrop1.py` (the one run). Statistics only, no levels.\n\n"
        + "\n".join(lines)
        + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
