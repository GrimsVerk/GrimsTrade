"""Lane panel-lomo-2 (research/cards/panel-lomo-2.md; card pushed before any number).

Descriptive only, no gate: do the markets that carry W54 `corp-credit`'s leaning shifted band
(w54-lomo-1: HK, ES, IE) also carry the leaning bands of W53 `hh-credit` (k 27-33), W56
`house-value` (k 32-41) and W55 `house-price` (k 24-41)? Per gate: base (reproduction), leave
one market out, leave one decade out, cumulative drops of the gate's own top movers, the named
sets fixed from W54 (FC = {HK, IE}, T3 = {HK, ES, IE}, restricted to the gate's markets), every
1-, 2- and 3-market drop as a benchmark, and an exact FWL split of the band's slopes.

w54-lomo-1's statistics are re-implemented here (not imported from its branch). No download:
cached files through `gatenull5`, `houseval1`, `panelepisodes1`, `hhcredit1` (imported, not
edited). The cached files are untrusted downloads: run with `python -I`.

    uv run python -I research/lib/panellomo2.py   # -> results/panel-lomo-2.md
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hhcredit1 as hc  # noqa: E402
import panelnull as pn  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DECADES = (
    ("1978-1989", hc.qi(1978, 1), hc.qi(1989, 4)),
    ("1990-1999", hc.qi(1990, 1), hc.qi(1999, 4)),
    ("2000-2009", hc.qi(2000, 1), hc.qi(2009, 4)),
    ("2010-2024", hc.qi(2010, 1), hc.qi(2024, 3)),
)
MAX_CUM = 5
FC = ("HK", "IE")  # the financial centres among W54's carriers (fixed on the card)
T3 = ("HK", "ES", "IE")  # W54's trio (fixed on the card)
SIZES = (1, 2, 3)
FRAGILE = 0.25  # share of random 3-market drops meeting the rule above which a band is fragile
SPECIAL = 5.0  # named set's percentile (<=) among same-size drops to count as special


@dataclass(frozen=True)
class GateDef:
    name: str
    band: tuple[int, ...]
    to_zero: bool  # primary reference: 0 (True) or the base family median (False)
    check: tuple[float, float, float, int, int]  # t, shifted median, SD, rank, rows (record)


GATES = (
    GateDef("W53", tuple(range(27, 34)), False, (-2.71, -0.91, 1.20, 1, 3114)),
    GateDef("W56", tuple(range(32, 42)), False, (-2.24, -1.21, 0.77, 11, 2615)),
    GateDef("W55", tuple(range(24, 42)), True, (-1.37, -0.74, 0.55, 5, 2500)),
)


# ------------------------------------------------------------------ pure statistics


@dataclass(frozen=True)
class Stats:
    rows: int
    b: float
    t: float
    rank: int  # -t rank: 1 + shifted t strictly below the true t (1 = lowest of 41)
    med: float  # full shifted family median
    sd: float
    band_med: float
    band_mean: float
    band_le2: int  # band shifts with t_k <= -2


def stats(
    b: float, t: float, n: int, ts: Sequence[float], shifts: Sequence[int], band: Sequence[int]
) -> Stats:
    fam = pn.family(t, ts)
    bt = [tk for k, tk in zip(shifts, ts, strict=True) if k in band and not math.isnan(tk)]
    return Stats(
        n,
        b,
        t,
        fam.rank_low,
        fam.median,
        fam.sd,
        float(np.median(bt)),
        float(np.mean(bt)),
        sum(1 for v in bt if v <= -2.0),
    )


def half_way(base: float, ref: float, value: float) -> bool:
    """True when value has moved from base at least half-way toward ref."""
    gap = ref - base
    return (value - base) * math.copysign(1.0, gap) >= 0.5 * abs(gap) if gap != 0 else False


def move(base: float, ref: float, value: float) -> float:
    """Signed move of value from base, positive toward ref."""
    return (value - base) * math.copysign(1.0, ref - base)


def named(markets: Sequence[str], want: Sequence[str]) -> tuple[str, ...]:
    """The named set restricted to the gate's markets (order of `want`)."""
    return tuple(m for m in want if m in markets)


def share_at_least(value: float, draws: Sequence[float]) -> float:
    """Percent of draws at least as large as value (value itself is among the draws)."""
    a = np.array(draws)
    return 100.0 * float((a >= value - 1e-12).sum()) / len(a)


def fwl_parts(
    rows: Sequence[hc.Row], dose: hc.Dose, k: int, key: Callable[[hc.Row], str]
) -> tuple[float, dict[str, float]]:
    """(b_k, {group: contribution}) for 100 y ~ D(i, d - k) + c12 + c36 + market dummies on the
    rows with the shifted dose defined. Controls and dummies are partialled out of x and y
    (Frisch-Waugh-Lovell); b_k = sum x~ y~ / sum x~^2 splits exactly over rows, summed by
    `key`."""
    keep = [r for r in rows if r[1] - k in dose.get(r[0], {})]
    cs = sorted({r[0] for r in keep})
    ci = {c: j for j, c in enumerate(cs)}
    z = np.zeros((len(keep), 2 + len(cs)))
    x = np.empty(len(keep))
    y = np.empty(len(keep))
    for n, r in enumerate(keep):
        i, d, yy, c12, c36 = r
        z[n, 0:2] = (c12, c36)
        z[n, 2 + ci[i]] = 1.0
        x[n] = dose[i][d - k]
        y[n] = 100.0 * yy
    proj = z @ np.linalg.lstsq(z, np.column_stack([x, y]), rcond=None)[0]
    xr = x - proj[:, 0]
    yr = y - proj[:, 1]
    den = float(xr @ xr)
    parts: dict[str, float] = {}
    for n, r in enumerate(keep):
        g = key(r)
        parts[g] = parts.get(g, 0.0) + float(xr[n] * yr[n]) / den
    return float(xr @ yr) / den, parts


def decade(d: int) -> str:
    for name, a, b in DECADES:
        if a <= d <= b:
            return name
    return "other"


def f(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


# ------------------------------------------------------------------ cells (need the cache)


def run_cell(rows: Sequence[hc.Row], dose: hc.Dose, spec: hc.Spec, band: Sequence[int]) -> Stats:
    b, t, n = hc.fit(rows, dose, spec)
    ts = [hc.fit(rows, dose, spec, k)[1] for k in hc.SHIFTS]
    return stats(b, t, n, ts, hc.SHIFTS, band)


def load(name: str) -> tuple[hc.Dose, list[hc.Row], hc.Spec, tuple[str, ...]]:  # pragma: no cover
    import gatenull5 as g5
    import houseval1 as hv
    import panelepisodes1 as pe
    from wide25 import excess

    if name == "W53":
        dose, rows, spec = g5.load_real()
        return dose, rows, spec, tuple(hc.MARKETS)
    if name == "W55":
        data = pe.load_w55()
        assert data is not None, "W55's cached files are missing"
        dose, rows, spec = data
        return dose, rows, spec, tuple(hc.MARKETS)
    rets, _ = hc.load_rets(0)
    dose = hc.demean(hv.doses(hv.load_releases()))
    spec = hc.Spec(d0=hv.ROW_FIRST)
    return dose, hc.base_rows(excess(hv.restrict(rets)), dose, spec), spec, tuple(hv.MARKETS)


HEAD = (
    "| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean |"
    " band t<=-2 | primary rule | lean-gone rule |"
)
SEP = "|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|"


def gate_report(g: GateDef) -> tuple[list[str], dict[str, object]]:  # pragma: no cover - cache
    dose, rows, spec, markets = load(g.name)
    band = g.band
    nb = len(band)
    base = run_cell(rows, dose, spec, band)
    t_, med_, sd_, rank_, n_ = g.check
    ok = (
        abs(base.t - t_) < 0.006
        and abs(base.med - med_) < 0.006
        and abs(base.sd - sd_) < 0.006
        and base.rank == rank_
        and base.rows == n_
    )
    out = [
        "",
        f"## {g.name} (band k {band[0]}-{band[-1]}, {len(markets)} markets)",
        "",
        f"Reproduction of the record (t {f(t_)}, median {f(med_)}, SD {sd_:.2f}, rank {rank_}, "
        f"rows {n_:,}): **{'yes' if ok else 'NO'}** (t {f(base.t)}, median {f(base.med)}, SD "
        f"{base.sd:.2f}, rank {base.rank}, rows {base.rows:,}).",
    ]
    summary: dict[str, object] = {"gate": g.name, "ok": ok}
    if not ok:
        return out + ["", "Not reproduced: no cells run (card)."], summary
    ref = 0.0 if g.to_zero else base.med
    half_p = base.band_med + 0.5 * (ref - base.band_med)
    half_z = 0.5 * base.band_med

    def line(label: str, s: Stats, show: bool = True) -> str:
        pr = ("yes" if half_way(base.band_med, ref, s.band_med) else "no") if show else ""
        zr = ("yes" if half_way(base.band_med, 0.0, s.band_med) else "no") if show else ""
        return (
            f"| {label} | {s.rows} | {f(s.b, 3)} | {f(s.t)} | {s.rank} | {f(s.med)} ({s.sd:.2f}) |"
            f" {f(s.band_med)} | {f(s.band_mean)} | {s.band_le2}/{nb} | {pr} | {zr} |"
        )

    out += [
        "",
        f"Primary reference: {'0' if g.to_zero else 'M0, the base family median'} ({f(ref)}). "
        f"B0 (base band median) {f(base.band_med)}; primary half-way line {f(half_p)} (needs a "
        f"move of {f(abs(half_p - base.band_med))}); lean-gone half-way line {f(half_z)}.",
        "",
        "### Leave one market out",
        "",
        HEAD,
        SEP,
        line("Base", base, False),
    ]
    lomo: dict[str, Stats] = {}
    for m in markets:
        s = run_cell([r for r in rows if r[0] != m], dose, spec, band)
        lomo[m] = s
        out.append(line(f"Drop {m} ({base.rows - s.rows} rows)", s))
    print(g.name, "lomo done", flush=True)
    moves = {m: move(base.band_med, ref, s.band_med) for m, s in lomo.items()}
    mv = np.array(list(moves.values()))
    order = sorted(markets, key=lambda m: -moves[m])
    out += [
        "",
        f"Band median move toward the primary reference over the {len(markets)} drops: median "
        f"{f(float(np.median(mv)))}, min {f(float(mv.min()))} ({order[-1]}), max "
        f"{f(float(mv.max()))} ({order[0]}); half-way needs {f(abs(half_p - base.band_med))}. "
        "Top five: " + ", ".join(f"{m} {f(moves[m])}" for m in order[:5]) + ".",
        "",
        "### Leave one decade out (by decision quarter d)",
        "",
        HEAD,
        SEP,
        line("Base", base, False),
    ]
    dec: dict[str, Stats] = {}
    for name, a, b in DECADES:
        s = run_cell([r for r in rows if not a <= r[1] <= b], dose, spec, band)
        dec[name] = s
        out.append(line(f"Drop d {name} ({base.rows - s.rows} rows)", s))
    out += [
        "",
        f"### Cumulative drops of {g.name}'s own top movers ({', '.join(order[:MAX_CUM])})",
        "",
        HEAD,
        SEP,
        line("Base", base, False),
    ]
    dropped: list[str] = []
    n_cum = 0
    for m in order[:MAX_CUM]:
        dropped.append(m)
        s = run_cell([r for r in rows if r[0] not in dropped], dose, spec, band)
        out.append(line("Drop " + " + ".join(dropped), s))
        if n_cum == 0 and half_way(base.band_med, ref, s.band_med):
            n_cum = len(dropped)
    out += ["", f"Own markets needed to meet the primary rule: {n_cum or f'more than {MAX_CUM}'}."]
    # named sets
    fc, t3 = named(markets, FC), named(markets, T3)
    out += ["", "### Named sets fixed from W54 (restricted to this panel)", "", HEAD, SEP]
    out.append(line("Base", base, False))
    named_stats: dict[tuple[str, ...], Stats] = {}
    for st in dict.fromkeys((fc, t3)):
        s = run_cell([r for r in rows if r[0] not in st], dose, spec, band)
        named_stats[st] = s
        out.append(line("Drop " + " + ".join(st), s))
    print(g.name, "cells done", flush=True)
    # benchmark: every 1-, 2-, 3-market drop
    out += [
        "",
        "### Every 1-, 2- and 3-market drop (exact enumeration)",
        "",
        "| Markets dropped | drops | band median 5/50/95% | meet primary rule | meet lean-gone "
        "rule | full-family median 5/50/95% | named set: band median, share of same-size "
        "drops moving it at least as far |",
        "|---:|---:|---|---:|---:|---|---|",
    ]
    bench: dict[int, float] = {}
    named_pct: dict[tuple[str, ...], float] = {}
    for size in SIZES:
        bm, fm = [], []
        for combo in combinations(markets, size):
            s = run_cell([r for r in rows if r[0] not in combo], dose, spec, band)
            bm.append(s.band_med)
            fm.append(s.med)
        a, fa = np.array(bm), np.array(fm)
        q = [float(np.quantile(a, p)) for p in (0.05, 0.5, 0.95)]
        qf = [float(np.quantile(fa, p)) for p in (0.05, 0.5, 0.95)]
        mp = np.array([half_way(base.band_med, ref, v) for v in a])
        mz = np.array([half_way(base.band_med, 0.0, v) for v in a])
        bench[size] = float(mp.mean())
        cells = []
        for st, s in named_stats.items():
            if len(st) == size:
                pct = share_at_least(
                    move(base.band_med, ref, s.band_med),
                    [move(base.band_med, ref, v) for v in a],
                )
                named_pct[st] = pct
                cells.append(f"{' + '.join(st)}: {f(s.band_med)}, {pct:.1f}%")
        out.append(
            f"| {size} | {len(a)} | {' / '.join(f(v) for v in q)} | {100 * mp.mean():.1f}% | "
            f"{100 * mz.mean():.1f}% | {' / '.join(f(v) for v in qf)} | "
            f"{'; '.join(cells) or '-'} |"
        )
        print(g.name, "size", size, "done", flush=True)

    # reading
    def carry(st: tuple[str, ...]) -> str:
        if not st or st not in named_pct:
            return "n/a"
        a_ = half_way(base.band_med, ref, named_stats[st].band_med)
        b_ = named_pct[st] <= SPECIAL
        return "yes" if a_ and b_ else ("partly" if a_ or b_ else "no")

    singles = [m for m, s in lomo.items() if half_way(base.band_med, ref, s.band_med)]
    if singles:
        own = "one market carries it (" + ", ".join(singles) + ")"
    elif n_cum:
        own = f"a few markets ({n_cum}: {', '.join(order[:n_cum])})"
    else:
        own = "spread"
    if bench[3] > FRAGILE:
        own += f"; fragile ({100 * bench[3]:.0f}% of random 3-market drops meet the rule)"
    decs = [n for n, s in dec.items() if half_way(base.band_med, ref, s.band_med)]
    out += [
        "",
        f"Reading (card's rule): W54's trio {' + '.join(t3)} carries {g.name}: **{carry(t3)}**; "
        f"FC {' + '.join(fc)}: **{carry(fc)}**. Own carriers: **{own}**. Decade drops meeting "
        f"the primary rule: {', '.join(decs) or 'none'}.",
    ]
    out += decomposition(rows, dose, band)
    summary.update(
        base=base,
        ref=ref,
        t3=t3,
        t3_carry=carry(t3),
        fc=fc,
        fc_carry=carry(fc),
        own=own,
        top=order[:5],
        decs=decs,
        bench=bench,
        named_band={st: s.band_med for st, s in named_stats.items()},
        named_pct=named_pct,
    )
    return out, summary


def decomposition(
    rows: Sequence[hc.Row], dose: hc.Dose, band: Sequence[int]
) -> list[str]:  # pragma: no cover - needs the cache
    by_m: dict[str, float] = {}
    by_dec: dict[str, float] = {}
    by_md: dict[str, float] = {}
    total = 0.0
    for k in band:
        bk, pm = fwl_parts(rows, dose, k, lambda r: r[0])
        _, pd = fwl_parts(rows, dose, k, lambda r: decade(r[1]))
        _, pmd = fwl_parts(rows, dose, k, lambda r: f"{r[0]} {decade(r[1])}")
        total += bk
        for src, dst in ((pm, by_m), (pd, by_dec), (pmd, by_md)):
            for g, v in src.items():
                dst[g] = dst.get(g, 0.0) + v

    def top(d: dict[str, float], n: int) -> list[tuple[str, float]]:
        return sorted(((g, 100 * v / total) for g, v in d.items()), key=lambda kv: -kv[1])[:n]

    ms = sorted(((g, 100 * v / total) for g, v in by_m.items()), key=lambda kv: -kv[1])
    out = [
        "",
        "### Exact FWL split of the band's summed slope (full sample)",
        "",
        f"Sum of b_k over the band: {f(total, 3)} (mean {f(total / len(band), 3)} % per pp).",
        "",
        "Markets: " + ", ".join(f"{g} {v:+.0f}%" for g, v in ms) + ".",
        "",
        "Decades of d: "
        + ", ".join(f"{g} {100 * v / total:+.0f}%" for g, v in sorted(by_dec.items()))
        + ".",
        "",
        "Top ten market x decade: " + ", ".join(f"{g} {v:+.0f}%" for g, v in top(by_md, 10)) + "; "
        "bottom three: "
        + ", ".join(
            f"{g} {v:+.0f}%"
            for g, v in sorted(
                ((g, 100 * v / total) for g, v in by_md.items()), key=lambda kv: kv[1]
            )[:3]
        )
        + ".",
    ]
    return out


def main() -> None:  # pragma: no cover - needs the cache
    out = [f"# panel-lomo-2, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    out.append(
        "Card: `research/cards/panel-lomo-2.md`. Named sets fixed from W54: FC = HK + IE, "
        "T3 = HK + ES + IE (restricted to each panel). Dropping a market drops its outcome rows "
        "only; the dose stays demeaned as on the record."
    )
    sums = []
    for g in GATES:
        lines, s = gate_report(g)
        out += lines
        sums.append(s)
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "panel-lomo-2.md").write_text("\n".join(out) + "\n")
    out += [
        "",
        "## Summary across gates",
        "",
        "| Gate | band | B0 | primary ref | T3 drop: band median (pct) | T3 carries | "
        "FC drop: band median (pct) | FC carries | own carriers | "
        "share of 1/2/3-drops meeting the rule |",
        "|---|---|---:|---:|---|---|---|---|---|---|",
    ]
    for g, s in zip(GATES, sums, strict=True):
        if not s["ok"]:
            out.append(f"| {g.name} | not reproduced | | | | | | | | |")
            continue
        base = s["base"]
        nb, npct, bench = s["named_band"], s["named_pct"], s["bench"]
        assert isinstance(base, Stats) and isinstance(nb, dict) and isinstance(npct, dict)
        assert isinstance(bench, dict)
        t3, fc = s["t3"], s["fc"]
        assert isinstance(t3, tuple) and isinstance(fc, tuple)
        ref = s["ref"]
        assert isinstance(ref, float)
        out.append(
            f"| {g.name} | k {g.band[0]}-{g.band[-1]} | {f(base.band_med)} | {f(ref)} | "
            f"{' + '.join(t3)}: {f(nb[t3])} ({npct[t3]:.1f}%) | {s['t3_carry']} | "
            f"{' + '.join(fc)}: {f(nb[fc])} ({npct[fc]:.1f}%) | {s['fc_carry']} | {s['own']} | "
            + " / ".join(f"{100 * bench[k]:.1f}%" for k in SIZES)
            + " |"
        )
    yes = all(s.get("t3_carry") == "yes" for s in sums if s["gate"] in ("W53", "W56"))
    out += [
        "",
        f"Answer (card's rule, W53 and W56 decide): **{'yes' if yes else 'no'}**, "
        + (
            "W54's markets carry every BIS panel lean."
            if yes
            else "W54's markets do not carry every BIS panel lean."
        ),
    ]
    (RESULTS / "panel-lomo-2.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
