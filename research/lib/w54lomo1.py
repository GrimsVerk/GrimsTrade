"""Lane w54-lomo-1 (research/cards/w54-lomo-1.md; card pushed before any number).

Descriptive only, no gate: which markets or decades carry W54 `corp-credit`'s leaning band of
earlier-dose ("shifted") placebos (k = 24..37 quarters, t_k <= -2 on the record)? Cells: base,
leave one market out (21), leave one decade out (4, by decision quarter), cumulative market
drops (up to 5), one re-demeaned cell, an exact FWL decomposition of the band's slopes by
market, decade and year, and the adopted `panelnull.diagnostic_block`.

No download: W54's cached P8 vintage files and French returns through `gatenull5` / `hhcredit1`
(imported, not edited). The cached files are untrusted downloads: run with `python -I`.

    uv run python -I research/lib/w54lomo1.py   # -> results/w54-lomo-1.md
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
import panelepisodes1 as pe  # noqa: E402
import panelnull as pn  # noqa: E402
from snaps import (
    BIS_CORP_CREDIT,  # noqa: E402
    CORP_CREDIT_P8V_PIN,  # noqa: E402
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8_series,  # noqa: E402
)

RESULTS = Path(__file__).resolve().parents[1] / "results"
BAND = tuple(range(24, 38))  # the 14 shifts with t_k <= -2 on W54's record
NEUTRAL_RANK = 20.5  # mean rank of 14 shifts with no special place among 40
DECADES = (
    ("1978-1989", hc.qi(1978, 1), hc.qi(1989, 4)),
    ("1990-1999", hc.qi(1990, 1), hc.qi(1999, 4)),
    ("2000-2009", hc.qi(2000, 1), hc.qi(2009, 4)),
    ("2010-2024", hc.qi(2010, 1), hc.qi(2024, 3)),
)
MAX_CUM = 5
W54_DIR = CORP_CREDIT_P8V_PIN
CHECK = (-1.20, -1.21, 1.34, 21, 3077)  # t, shifted median, SD, rank, rows (corp-credit-1)


# ------------------------------------------------------------------ pure statistics


def band_mean_rank(ts: Sequence[float], shifts: Sequence[int], band: Sequence[int]) -> float:
    """Mean rank (1 = lowest, ties averaged) of the band's t_k among all shifted t's (NaN out)."""
    pairs = [(k, t) for k, t in zip(shifts, ts, strict=True) if not math.isnan(t)]
    vals = np.array([t for _, t in pairs])
    ranks = []
    for k, t in pairs:
        if k in band:
            ranks.append(1.0 + float((vals < t).sum()) + 0.5 * float((vals == t).sum() - 1))
    return float(np.mean(ranks)) if ranks else math.nan


@dataclass(frozen=True)
class Stats:
    rows: int
    b: float
    t: float
    rank: int  # -t rank: 1 + placebo t strictly below the true t (1 = lowest of 41)
    med: float  # full shifted family median
    sd: float
    band_med: float
    band_mean: float
    band_le2: int  # band shifts with t_k <= -2
    band_rank: float  # mean rank of the band among the 40 shifted t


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
        band_mean_rank(ts, shifts, band),
    )


def half_way(base: float, ref: float, value: float) -> bool:
    """True when value has moved from base at least half-way toward ref."""
    gap = ref - base
    return (value - base) * math.copysign(1.0, gap) >= 0.5 * abs(gap) if gap != 0 else False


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


# ------------------------------------------------------------------ cells (need the cache)


def run_cell(rows: Sequence[hc.Row], dose: hc.Dose, spec: hc.Spec) -> tuple[Stats, list[float]]:
    b, t, n, ts = pe.cell(rows, dose, spec)
    return stats(b, t, n, ts, hc.SHIFTS, BAND), ts


def load_x() -> dict[str, dict[int, float]]:  # pragma: no cover - needs the cache
    """W54's raw (not demeaned) dose x(i, d), as gatenull5.load_w54 builds it."""
    folder = p8_guard(hc.cache() / W54_DIR, "W54")
    x = {}
    for c in hc.MARKETS:
        v: dict[str, hc.Series] = {}
        for f in sorted(folder.glob(f"{p8_series(BIS_CORP_CREDIT, c)}_*.csv")):
            v.update(hc.parse_vintages(f.read_text()))
        x[c] = hc.dose_asknown(v, v.get(hc.FIRST_VINTAGE, {}), 0, hc.LAST_D)
    return x


def f(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


HEAD = (
    "| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band mean |"
    " band t<=-2 | band mean rank | t rule | rank rule |"
)
SEP = "|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---|"


def line(label: str, s: Stats, base: Stats | None) -> str:
    if base is None:
        tr = rr = ""
    else:
        tr = "yes" if half_way(base.band_med, base.med, s.band_med) else "no"
        rr = "yes" if half_way(base.band_rank, NEUTRAL_RANK, s.band_rank) else "no"
    return (
        f"| {label} | {s.rows} | {f(s.b, 3)} | {f(s.t)} | {s.rank} | {f(s.med)} ({s.sd:.2f}) | "
        f"{f(s.band_med)} | {f(s.band_mean)} | {s.band_le2}/14 | {s.band_rank:.1f} | {tr} | {rr} |"
    )


def main() -> None:  # pragma: no cover - needs the cache
    x = load_x()
    dose = hc.demean(x)
    rets, _ = hc.load_rets(0)
    ex = hc.excess(rets)
    spec = hc.Spec()
    rows = hc.base_rows(ex, dose, spec)
    base, ts0 = run_cell(rows, dose, spec)
    t_, med_, sd_, rank_, n_ = CHECK
    ok = (
        abs(base.t - t_) < 0.006
        and abs(base.med - med_) < 0.006
        and abs(base.sd - sd_) < 0.006
        and base.rank == rank_
        and base.rows == n_
    )
    out = [f"# w54-lomo-1, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    out.append(
        f"Reproduction of W54's record (t -1.20, median -1.21, SD 1.34, rank 21, 3,077 rows): "
        f"**{'yes' if ok else 'NO'}** (t {f(base.t)}, median {f(base.med)}, SD {base.sd:.2f}, "
        f"rank {base.rank}, rows {base.rows})."
    )
    out.append("")
    if not ok:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "w54-lomo-1.md").write_text("\n".join(out) + "\n")
        print("\n".join(out))
        return
    half_t = base.band_med + 0.5 * (base.med - base.band_med)
    half_r = base.band_rank + 0.5 * (NEUTRAL_RANK - base.band_rank)
    out += [
        f"Band k {BAND[0]}-{BAND[-1]}. Reference points: B0 (base band median) {f(base.band_med)}, "
        f"M0 (base full-family median) {f(base.med)}, half-way line {f(half_t)}; R0 (base band "
        f"mean rank) {base.band_rank:.1f}, neutral 20.5, half-way line {half_r:.1f}.",
        "",
        "Base t_k: " + ", ".join(f"{k} {f(t)}" for k, t in zip(hc.SHIFTS, ts0, strict=True)),
        "",
        "## Leave one market out (cell 2)",
        "",
        HEAD,
        SEP,
        line("Base", base, None),
    ]
    lomo: dict[str, Stats] = {}
    lomo_ts: dict[str, list[float]] = {}
    for m in hc.MARKETS:
        s, ts = run_cell([r for r in rows if r[0] != m], dose, spec)
        lomo[m], lomo_ts[m] = s, ts
        out.append(line(f"Drop {m} ({base.rows - s.rows} rows)", s, base))
        print("drop", m, flush=True)
    moves = {m: s.band_med - base.band_med for m, s in lomo.items()}
    mv = np.array(list(moves.values()))
    rmv = np.array([s.band_rank - base.band_rank for s in lomo.values()])
    out += [
        "",
        f"Band median move toward M0 over the 21 drops: median {f(float(np.median(mv)))}, "
        f"min {f(float(mv.min()))}, max {f(float(mv.max()))} (half-way needs "
        f"{f(half_t - base.band_med)}). Band mean rank move: median {f(float(np.median(rmv)), 1)},"
        f" min {f(float(rmv.min()), 1)}, max {f(float(rmv.max()), 1)} (half-way needs "
        f"{f(half_r - base.band_rank, 1)}).",
        "",
        "Band t_k per dropped market (k 24..37):",
        "",
        "| Drop | " + " | ".join(str(k) for k in BAND) + " |",
        "|---|" + "---:|" * len(BAND),
    ]
    for m in hc.MARKETS:
        bt = [t for k, t in zip(hc.SHIFTS, lomo_ts[m], strict=True) if k in BAND]
        out.append(f"| {m} | " + " | ".join(f(t) for t in bt) + " |")
    # decades
    out += ["", "## Leave one decade out (cell 3; by decision quarter d)", "", HEAD, SEP]
    out.append(line("Base", base, None))
    for name, a, b in DECADES:
        s, _ = run_cell([r for r in rows if not a <= r[1] <= b], dose, spec)
        out.append(line(f"Drop d {name} ({base.rows - s.rows} rows)", s, base))
    print("decades done", flush=True)
    # cumulative
    order = sorted(hc.MARKETS, key=lambda m: -moves[m])
    out += [
        "",
        f"## Cumulative market drops (cell 4; order by single-drop move: "
        f"{', '.join(order[:MAX_CUM])})",
        "",
        HEAD,
        SEP,
    ]
    out.append(line("Base", base, None))
    dropped: list[str] = []
    n_both = 0
    for m in order[:MAX_CUM]:
        dropped.append(m)
        s, _ = run_cell([r for r in rows if r[0] not in dropped], dose, spec)
        out.append(line("Drop " + " + ".join(dropped), s, base))
        both = half_way(base.band_med, base.med, s.band_med) and half_way(
            base.band_rank, NEUTRAL_RANK, s.band_rank
        )
        if both and n_both == 0:
            n_both = len(dropped)
    out += [
        "",
        f"Markets needed to meet both rules: {n_both if n_both else f'more than {MAX_CUM}'}.",
    ]
    print("cumulative done", flush=True)
    # re-demeaned
    top = order[0]
    dose20 = hc.demean({c: v for c, v in x.items() if c != top})
    rows20 = hc.base_rows(ex, dose20, spec)
    s20, _ = run_cell(rows20, dose20, spec)
    out += [
        "",
        f"## Re-demeaned cell (cell 5): {top} out of the cross-market mean and its rows dropped",
        "",
        HEAD,
        SEP,
        line("Base", base, None),
        line(f"Drop {top} rows only", lomo[top], base),
        line(f"Drop {top}, D demeaned over 20 markets", s20, base),
    ]
    # decomposition
    out += decomposition(rows, dose)
    # adopted diagnostic block
    out += ["", "## Adopted diagnostic block (cell 7)", ""]

    def cell7(rr: Sequence[Sequence[object]]) -> tuple[float, Sequence[float], int]:
        _, t, n, ts = pe.cell(rr, dose, spec)  # type: ignore[arg-type]
        return t, ts, n

    out += pn.diagnostic_block(rows, dose, hc.SHIFTS, cell7, pe.window)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "w54-lomo-1.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


def decomposition(rows: Sequence[hc.Row], dose: hc.Dose) -> list[str]:  # pragma: no cover
    by_m: dict[str, float] = {}
    by_dec: dict[str, float] = {}
    by_yr: dict[str, float] = {}
    total = 0.0
    for k in BAND:
        bk, pm = fwl_parts(rows, dose, k, lambda r: r[0])
        _, pd = fwl_parts(rows, dose, k, lambda r: decade(r[1]))
        _, py = fwl_parts(rows, dose, k, lambda r: str(r[1] // 4))
        total += bk
        for src, dst in ((pm, by_m), (pd, by_dec), (py, by_yr)):
            for g, v in src.items():
                dst[g] = dst.get(g, 0.0) + v
    out = [
        "",
        "## Decomposition of the band's slopes (cell 6; exact FWL split, full sample)",
        "",
        f"Sum of b_k over k {BAND[0]}-{BAND[-1]}: {f(total, 3)} (mean {f(total / len(BAND), 3)}"
        " % per pp). Share = group's summed contribution / that sum.",
        "",
        "| Market | share |",
        "|---|---:|",
    ]
    for g, v in sorted(by_m.items(), key=lambda kv: kv[1] / total, reverse=True):
        out.append(f"| {g} | {100 * v / total:+.0f}% |")
    out += ["", "| Decade of d | share |", "|---|---:|"]
    for g, v in sorted(by_dec.items()):
        out.append(f"| {g} | {100 * v / total:+.0f}% |")
    yrs = sorted(by_yr.items(), key=lambda kv: kv[1] / total, reverse=True)
    out += [
        "",
        "Five years of d with the largest shares: "
        + ", ".join(f"{g} {100 * v / total:+.0f}%" for g, v in yrs[:5])
        + "; five smallest: "
        + ", ".join(f"{g} {100 * v / total:+.0f}%" for g, v in yrs[-5:])
        + ".",
    ]
    return out


def posthoc() -> None:  # pragma: no cover - needs the cache
    """Shown after the card's run (not carded): (a) every 2- and 3-market drop as a benchmark
    for the cumulative cell, which picks the largest single movers and so moves most by
    selection; (b) the band decomposition by market x decade."""
    x = load_x()
    dose = hc.demean(x)
    rets, _ = hc.load_rets(0)
    spec = hc.Spec()
    rows = hc.base_rows(hc.excess(rets), dose, spec)
    base, _ = run_cell(rows, dose, spec)
    half_t = base.band_med + 0.5 * (base.med - base.band_med)
    out = [f"# w54-lomo-1 post hoc, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    out += [
        "Shown after the card's run, not carded.",
        "",
        "## (a) Every 2- and 3-market drop",
        "",
        "| Markets dropped | drops | band median 5/50/95% | share past the half-way line "
        f"({f(half_t)}) | share meeting the rank rule | full-family median 5/50/95% | "
        "named set: band median, share of drops (itself counted half) that move it further |",
        "|---:|---:|---|---:|---:|---|---|",
    ]
    named = {2: ("HK", "ES"), 3: ("HK", "ES", "IE")}
    half_r = base.band_rank + 0.5 * (NEUTRAL_RANK - base.band_rank)
    for size in (2, 3):
        bm, fm, rk = [], [], []
        nb = math.nan
        for combo in combinations(hc.MARKETS, size):
            s, _ = run_cell([r for r in rows if r[0] not in combo], dose, spec)
            bm.append(s.band_med)
            fm.append(s.med)
            rk.append(s.band_rank)
            if set(combo) == set(named[size]):
                nb = s.band_med
        a, fa = np.array(bm), np.array(fm)
        q = [float(np.quantile(a, p)) for p in (0.05, 0.5, 0.95)]
        qf = [float(np.quantile(fa, p)) for p in (0.05, 0.5, 0.95)]
        pct = pn.percentile(-nb, list(-a))
        out.append(
            f"| {size} | {len(a)} | {' / '.join(f(v) for v in q)} | "
            f"{100 * float((a >= half_t).mean()):.1f}% | "
            f"{100 * float((np.array(rk) >= half_r).mean()):.1f}% | "
            f"{' / '.join(f(v) for v in qf)} | {' + '.join(named[size])}: {f(nb)}, "
            f"{pct:.1f}% |"
        )
        print("size", size, "done", flush=True)
    # (b) market x decade
    parts: dict[str, float] = {}
    total = 0.0
    for k in BAND:
        bk, pm = fwl_parts(rows, dose, k, lambda r: f"{r[0]} {decade(r[1])}")
        total += bk
        for g, v in pm.items():
            parts[g] = parts.get(g, 0.0) + v
    top = sorted(parts.items(), key=lambda kv: kv[1] / total, reverse=True)
    out += [
        "",
        "## (b) Band decomposition by market x decade of d (exact FWL split, full sample)",
        "",
        "| Market, decade of d | share |",
        "|---|---:|",
    ]
    for g, v in top[:10]:
        out.append(f"| {g} | {100 * v / total:+.0f}% |")
    out.append("| ... | |")
    for g, v in top[-5:]:
        out.append(f"| {g} | {100 * v / total:+.0f}% |")
    (RESULTS / "w54-lomo-1-posthoc.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    if sys.argv[1:] == ["posthoc"]:
        posthoc()
    else:
        main()
