"""bond-resource-1: reproduction check of the bond family on publisher A's open copy.

    uv run python -I research/lib/bondres1_check.py          # P8 side; open side once on disk
    uv run python -I research/lib/bondres1_check.py W63 W66  # some gates only

For each gate (W63, W66, W70, W74, W76, W78, R76) the gate t and row count are computed with the
gate's own code (the setup lines of each module's `main`, up to `inflmemxc1.fit`) from the P8
copies, which the CoS ruling of 2026-12-09 08:55 allows for this check only
(`GRIMSTRADE_P8_REPRODUCE` names the gate while it runs), and compared with the recorded t. When
the hand-downloaded open copy (`bondres1.load_open`) is on disk, every publisher A id the P8
vintage held is swapped for the open series (cut at the P8 copy's last month) and the gate is
run again: pass when |t_open - t_P8| < 1e-10 and the row counts agree. Also: a value comparison
per id, and which short-rate source covers which span (P8 side). Statistics only, no raw row.
Writes `research/results/bond-resource-1.md`.
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bondres1 as br  # noqa: E402
import inflmemxc1 as ix  # noqa: E402
import long_x as lx  # noqa: E402
import long_x_build as lxb  # noqa: E402
from snaps import PUBB_DISCOUNT, PUBB_TBILL, p8_label_country  # noqa: E402
from wide30 import detrend  # noqa: E402

RESULTS = HERE.parent / "results"
TOL = 1e-10
ENV = "GRIMSTRADE_P8_REPRODUCE"
Fit = tuple[float, float, int]

# recorded gate lines (research/results/*.md; gate-null rows): b, t (two decimals), rows
RECORDED: dict[str, tuple[float, float, int]] = {
    "W63": (-1.966, -0.70, 2461),
    "W66": (-6.236, -1.59, 2461),
    "W70": (-2.526, -2.49, 2471),
    "W74": (0.352, 0.54, 1636),
    "W76": (0.749, 2.67, 1614),
    "R76": (0.396, 1.25, 1616),
    "W78": (-0.167, -0.35, 1351),
}
# P8-origin inputs on each gate's path to its t (code reading, record section 3)
PATH = {
    "W63": "ten-year yield + short rate (bond excess)",
    "W66": "ten-year yield + short rate (bond excess)",
    "W70": "short rate (curve trade excess)",
    "W74": "none (BIS CPI dose, central-bank curves)",
    "W76": "short rate (curve trade excess and carry)",
    "R76": "short rate (curve trade excess and carry)",
    "W78": "ten-year yield + short rate (bond excess)",
}
ORIG_P8V = lxb.p8v
ORIG_HAS = lxb.has


@contextmanager
def reproducing(gate: str) -> Iterator[None]:
    old = os.environ.get(ENV)
    os.environ[ENV] = gate
    try:
        yield
    finally:
        if old is None:
            os.environ.pop(ENV, None)
        else:
            os.environ[ENV] = old


@contextmanager
def source(p8v: Callable[[str], lx.Series]) -> Iterator[None]:
    lxb.p8v = p8v  # type: ignore[assignment]
    try:
        yield
    finally:
        lxb.p8v = ORIG_P8V  # type: ignore[assignment]


def family_ids() -> list[str]:
    return [br.label(k, c) for k in br.MEASURES for c in br.BOND_FAMILY]


# publisher B (P13) bill and discount rates, short_rate's fallbacks
PUB_B = (PUBB_TBILL, PUBB_DISCOUNT)


def is_pub_b(sid: str) -> bool:
    return any(p8_label_country(k, sid) is not None for k in PUB_B)


def drop_b(sid: str) -> lx.Series:
    """p8v without publisher B: its bill and discount rates read as empty."""
    return [] if is_pub_b(sid) else ORIG_P8V(sid)


def open_swap(root: Path) -> Callable[[str], lx.Series]:
    """p8v with every publisher A id the P8 vintage held replaced by the open series, cut at the
    P8 copy's last month (ids the vintage lacked stay absent, so no source mix changes), and
    publisher B empty: no P8 copy of a third-party series is read."""
    opened = br.load_open(root)

    def p8v(sid: str) -> lx.Series:
        if is_pub_b(sid):
            return []
        if sid in br._KEY.values() and ORIG_HAS(sid):
            if sid not in opened:
                raise KeyError(f"{sid}: in the P8 vintage but not in the open copy")
            last = ORIG_P8V(sid)[-1][0]
            return br.open_series(sid, root, last)
        return ORIG_P8V(sid)

    return p8v


def no_p8(sid: str) -> lx.Series:
    raise AssertionError(f"W74's gate path read a P8 id: {sid}")


# ------------------------------------------------------------------ gates (needs the cache)


def w63() -> Fit:  # pragma: no cover - needs the cache
    cpi, ex, _ly, _sr = ix.load()
    alpha = {c: ix.country_stats(cpi[c], "dfa") for c in ix.WITH_US}
    dose = ix.demean({c: detrend(alpha[c]) for c in ix.WITH_US}, ix.GATE)
    grows = ix.rows_for(ix.relative(ex, ix.GATE), dose, *ix.ROWS)
    return ix.fit(grows, dose)


def w66() -> Fit:  # pragma: no cover - needs the cache
    import wide39 as w39

    cpi, ex, _ly, _sr = ix.load()
    unc = {c: w39.country_unc(cpi[c]) for c in w39.WITH_US}
    dose = ix.demean({c: detrend(unc[c]) for c in w39.WITH_US}, w39.GATE)
    grows = ix.rows_for(ix.relative(ex, w39.GATE), dose, *w39.ROWS)
    return ix.fit(grows, dose)


def w70() -> Fit:  # pragma: no cover - needs the cache
    import wide39 as w39
    import zccurve1 as zc
    import zccurve1gate as g

    cpi, _ex, _ly, sr = ix.load()
    curves = {c: zc.curve(c) for c in g.WITH_US}
    unc = {c: w39.country_unc(cpi[c]) for c in g.WITH_US}
    dose = ix.demean({c: detrend(unc[c]) for c in g.WITH_US}, g.GATE)
    loc = g.trade_panel(curves, sr, g.WITH_US)
    grows = ix.rows_for(ix.relative(loc, g.GATE), dose, *g.ROWS)
    return ix.fit(grows, dose)


def _carry(par: bool) -> Fit:  # pragma: no cover - needs the cache
    import parcarry1 as pc
    import wide47 as w47
    import zccurve1 as zc

    _cpi, _ex, _ly, sr = ix.load()
    panel = pc.PANEL if par else w47.PANEL
    curves = {c: zc.curve(c) for c in panel}  # main() also loads the other sample (cells only)
    loc, car = w47.trades(curves, sr, panel)
    dose = ix.demean(car, panel)
    grows = w47.rows_gap(ix.relative(loc, panel), dose, *(pc.ROWS if par else w47.ROWS))
    return ix.fit(grows, dose)


def w76() -> Fit:  # pragma: no cover - needs the cache
    return _carry(False)


def r76() -> Fit:  # pragma: no cover - needs the cache
    return _carry(True)


def w78() -> Fit:  # pragma: no cover - needs the cache
    import tprtgate1 as tg

    _, ex, _ly, _sr = ix.load()
    tp = tg.load_tp()
    dose = tg.demean_min({c: tp[c]["rt"] for c in tg.PANEL}, tg.PANEL)
    grows = ix.rows_for(ix.relative({c: ex[c] for c in tg.PANEL}, tg.PANEL), dose, *tg.ROWS)
    return ix.fit(grows, dose)


def w74(p8_free: bool = False) -> Fit:  # pragma: no cover - needs the cache
    """affinetp1's gate path. As recorded, CPI came out of `ix.load` (which also reads the P8
    rates, unused here); with `p8_free` it comes from `ix.load_cpi`, the one input the gate
    uses, and the check makes every P8 read fail."""
    import affinetp1 as at
    import wide39 as w39

    cpi = ix.load_cpi(at.PANEL) if p8_free else ix.load()[0]
    fits = {}
    for c in at.PANEL:
        yd, short, _ = at.country_data(c)
        run = at.longest_run([m for m in yd if m in short])
        fits[c] = at.run_acm(run, yd, short)[1]
    unc = {c: w39.country_unc(cpi[c]) for c in at.PANEL}
    dose = ix.demean({c: detrend(unc[c]) for c in at.PANEL}, at.PANEL)
    tps = {c: detrend(fits[c]["tp10"]) for c in at.PANEL}
    grows = at.outcome_rows(ix.relative(tps, at.PANEL), dose, *at.ROWS)
    return ix.fit(grows, dose, spec=ix.FitSpec(controls=False))


GATES: dict[str, Callable[[], Fit]] = {
    "W63": w63,
    "W66": w66,
    "W70": w70,
    "W74": w74,
    "W76": w76,
    "R76": r76,
    "W78": w78,
}


# ------------------------------------------------------------------ comparisons


def compare(a: lx.Series, b: lx.Series) -> dict[str, float]:
    """Months in both, only in a, only in b, months differing by more than 1e-9, largest gap."""
    da, db = dict(a), dict(b)
    both = sorted(set(da) & set(db))
    gaps = [abs(da[d] - db[d]) for d in both]
    return {
        "both": len(both),
        "only_a": len(set(da) - set(db)),
        "only_b": len(set(db) - set(da)),
        "differ": sum(1 for g in gaps if g > 1e-9),
        "max": max(gaps) if gaps else math.nan,
    }


def verdict(t_p8: float, n_p8: int, t_open: float, n_open: int) -> bool:
    return abs(t_open - t_p8) < TOL and n_open == n_p8


def recorded_match(gate: str, t: float, n: int) -> bool:
    _, rt, rn = RECORDED[gate]
    return round(t, 2) == rt and n == rn


def ym(d: date) -> str:
    return f"{d.year}-{d.month:02d}"


def gate_row(g: str, root: Path, have_open: bool) -> str:  # pragma: no cover - needs the cache
    """The table cells after 'recorded t, rows' for one gate."""
    with reproducing(g):
        if g == "W74":
            _, t, n = w74()
            with source(no_p8):
                _, tf, nf = w74(p8_free=True)
            return (
                f"{t:+.12f} | {n} | {recorded_match(g, t, n)} | - | - | {tf:+.12f} (no P8 read) "
                f"| {nf} | {abs(tf - t):.2e} | {verdict(t, n, tf, nf)}"
            )
        _, t, n = GATES[g]()
        with source(drop_b):
            _, tb, nb = GATES[g]()
        cells = ["-", "-", "-", "-"]
        if have_open:
            with source(open_swap(root)):
                _, to, no = GATES[g]()
            cells = [f"{to:+.12f}", str(no), f"{abs(to - t):.2e}", str(verdict(t, n, to, no))]
    return (
        f"{t:+.12f} | {n} | {recorded_match(g, t, n)} | {tb:+.12f} ({nb}) | {abs(tb - t):.2e} | "
        + " | ".join(cells)
    )


def main() -> None:  # pragma: no cover - needs the cache
    root = lxb.root()
    gates = [g for g in sys.argv[1:] if g in GATES] or list(GATES)
    try:
        br.load_open(root)
        have_open = True
    except FileNotFoundError as e:
        print(e)
        have_open = False
    lines = ["# bond-resource-1: reproduction check (statistics only)", ""]

    def say(s: str = "") -> None:
        print(s, flush=True)
        lines.append(s)

    where = br.open_dir(Path("<cache root>"))
    say(f"Open copy on disk: {'yes' if have_open else 'no'} (`{where}`).")
    say()
    say("## Gates")
    say()
    say(
        "| Gate | P8-origin input on the t path | recorded t, rows | t from P8 copy | rows "
        "| recorded matched | t P8 without publisher B | gap | t open copy | rows | gap "
        "| reproduces |"
    )
    say("|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|")
    for g in gates:
        _, rt, rn = RECORDED[g]
        try:
            row = gate_row(g, root, have_open)
        except FileNotFoundError as e:
            what = Path(e.filename).name if e.filename else str(e)
            row = f"blocked: input missing ({what})" + " | -" * 9
        say(f"| {g} | {PATH[g]} | {rt:+.2f}, {rn} | {row} |")
    say()
    say("## Short-rate sources on the P8 side (spans, `long_x_build.short_rate`)")
    say()
    with reproducing("W63"):
        for c in br.BOND_FAMILY:
            if c == "US":
                continue
            _, used = lxb.short_rate(c)
            say(f"- {c}: " + "; ".join(f"{sid} {ym(a)} .. {ym(z)}" for sid, a, z in used))
        if have_open:
            say()
            say("## Values, P8 copy (a) against the open copy (b)")
            say()
            say("| id | months in both | only P8 | only open | differ > 1e-9 | largest gap |")
            say("|---|---:|---:|---:|---:|---:|")
            opened = br.load_open(root)
            for sid in family_ids():
                p8 = ORIG_P8V(sid) if ORIG_HAS(sid) else []
                op = opened.get(sid, [])
                if not p8 and not op:
                    continue
                last = p8[-1][0] if p8 else lx.LAST
                k = compare(p8, [(d, v) for d, v in op if d <= last])
                say(
                    f"| {sid} | {k['both']} | {k['only_a']} | {k['only_b']} | {k['differ']} "
                    f"| {k['max']:.4g} |"
                )
    if len(gates) == len(GATES):
        (RESULTS / "bond-resource-1.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
