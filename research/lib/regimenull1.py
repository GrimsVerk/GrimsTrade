"""Lane regime-null-1 (card research/cards/regime-null-1.md, pushed before any number).

Placebo families that keep the outcome's regime alignment, sized against the status-quo
earlier-dose ("shifted") family on three real-outcome designs with planted nulls:

- F0 shifted (status quo): placebo k is x(c - k).
- F1 window rotation: x rotated by k inside the gate rows' own span.
- F2 regime-block rotation: the same inside blocks split at 2009-01-01 (blocks not longer than
  the largest shift are merged).
- B (comparator, #248's remedy B): F0 with a post-2008 dummy in every fit.

Designs: D86 (W86's rows, wide-53), D58 (W58's rows, gate-null-6), D46 (#248's W46 shape).

    uv run python -I research/lib/regimenull1.py real    # Part 1 (needs the cache)
    uv run python -I research/lib/regimenull1.py sim     # Part 2 (needs the cache)

Output: research/results/regime-null-1-real.md, research/results/regime-null-1-sim.md.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from gatenull4 import nw_t_cols, phase_surr_batch, rank_pred  # noqa: E402

RESULTS = HERE.parent / "results"
SHIFTS_W = tuple(range(27, 106, 2))
SHIFTS_M = tuple(range(25, 104, 2))
N_PH = 40
SEED = 7101
FAMS = ("F0", "F1", "F2", "B")


def wk(d: date) -> int:
    """Week index, constant from Saturday to Friday (as wide53.wk)."""
    return (d.toordinal() - 6) // 7


def mi(y: int, m: int) -> int:
    return 12 * y + m - 1


# ------------------------------------------------------------------ family index maps


def idx_shift(c: np.ndarray, k: int) -> np.ndarray:
    return c - k


def idx_rotate(c: np.ndarray, k: int, lo: int, hi: int) -> np.ndarray:
    """Rotation by k inside [lo, hi] (grid positions): lo + ((c - lo - k) mod L)."""
    n = hi - lo + 1
    return lo + np.mod(c - lo - k, n)


def blocks(c: np.ndarray, cut: int, max_shift: int) -> list[tuple[int, int]]:
    """The rows' span split at `cut`; a block not longer than `max_shift` is merged."""
    lo, hi = int(c.min()), int(c.max())
    if not lo < cut <= hi:
        return [(lo, hi)]
    a, b = (lo, cut - 1), (cut, hi)
    if a[1] - a[0] + 1 <= max_shift or b[1] - b[0] + 1 <= max_shift:
        return [(lo, hi)]
    return [a, b]


def idx_block_rotate(c: np.ndarray, k: int, bl: Sequence[tuple[int, int]]) -> np.ndarray:
    out = np.empty_like(c)
    for lo, hi in bl:
        m = (c >= lo) & (c <= hi)
        out[m] = idx_rotate(c[m], k, lo, hi)
    return out


def family_index(c: np.ndarray, fam: str, shifts: Sequence[int], cut: int) -> np.ndarray:
    """(K, rows) grid positions of each placebo's dose for each row."""
    if fam in ("F0", "B"):
        return np.stack([idx_shift(c, k) for k in shifts])
    if fam == "F1":
        lo, hi = int(c.min()), int(c.max())
        return np.stack([idx_rotate(c, k, lo, hi) for k in shifts])
    if fam == "F2":
        bl = blocks(c, cut, max(shifts))
        return np.stack([idx_block_rotate(c, k, bl) for k in shifts])
    raise ValueError(fam)


# ------------------------------------------------------------------ designs


@dataclass
class Design:
    name: str
    c: np.ndarray  # row grid positions (week or month index)
    y: np.ndarray
    z: np.ndarray  # constant + controls
    lags: int
    shifts: tuple[int, ...]
    cut: int  # grid position of 2009-01-01
    dip_end: int  # last grid position of the 2009-2013 dip
    phi: float
    r2: float  # planted share for the power cells
    sign: int  # the real gate's predicted sign
    g0: int  # grid start

    @property
    def n_grid(self) -> int:
        return int(self.c.max()) - self.g0 + 1


def design_d86() -> tuple[Design, dict[int, float]]:  # pragma: no cover - needs the cache
    import wide53 as w

    from grimstrade.cache import cache_root

    root = cache_root()
    pos = w.load_tff(root, (w.VIX,))
    spy = w.yahoo(root, "SPY")
    v86, when86 = w.net_share(pos, (w.VIX,))
    rows = w.rows_for([spy], when86, w.W86_FIRST, w.W86_LAST)
    ms = np.array(sorted(rows))
    y = np.array([rows[int(m)][0] for m in ms])
    z = np.column_stack([np.ones(len(ms))] + [[rows[int(m)][1][k] for m in ms] for k in w.CTRL])
    g0 = max(int(ms.min()) - max(SHIFTS_W) - 52, min(v86))
    d = Design(
        "D86",
        ms,
        y,
        z,
        4,
        SHIFTS_W,
        wk(date(2009, 1, 1)),
        wk(date(2013, 12, 31)),
        0.966,
        0.01,
        1,
        g0,
    )
    return d, v86


def design_d58() -> tuple[Design, dict[int, float]]:  # pragma: no cover - needs the cache
    import gatenull6

    des, x = gatenull6.load_design()
    rows = [des.dates[i] for i in des.row_idx]
    c = np.array([wk(r) for r in rows])
    dose = {wk(dd): v for dd, v in x.items()}
    if len(dose) != len(x):
        raise ValueError("W58 dose: more than one date per week")
    d = Design(
        "D58",
        c,
        des.y,
        des.z,
        4,
        SHIFTS_W,
        wk(date(2009, 1, 1)),
        wk(date(2013, 12, 31)),
        0.68,
        0.01,
        -1,
        int(c.min()) - max(SHIFTS_W) - 52,
    )
    return d, dose


def design_d46() -> tuple[Design, dict[int, float]]:  # pragma: no cover - needs the cache
    import gatenull4

    oc = gatenull4.real_outcome(12)
    gates = {g.gid: g for g in gatenull4.load_gates()}
    g = gates["W46"]
    d = Design(
        "D46",
        oc.months,
        oc.y,
        oc.z,
        oc.lags,
        SHIFTS_M,
        mi(2009, 1),
        mi(2013, 12),
        0.98,
        0.05,
        -1,
        int(oc.months.min()) - max(SHIFTS_M) - 52,
    )
    return d, dict(g.dose)


# ------------------------------------------------------------------ real gates (Part 1)


def fit_cols(
    y: np.ndarray, z: np.ndarray, period: np.ndarray, lags: int, cols: Sequence[np.ndarray]
) -> np.ndarray:
    """t of each dose column, rows with a missing dose dropped per column (as the gates)."""
    out = []
    for col in cols:
        ok = ~np.isnan(col)
        _, t = nw_t_cols(y[ok], z[ok], col[ok][:, None], period[ok], lags)
        out.append(float(t[0]))
    return np.array(out)


def real_families(
    c: np.ndarray,
    y: np.ndarray,
    z: np.ndarray,
    lags: int,
    dose: Mapping[int, float],
    shifts: Sequence[int],
    cut: int,
) -> dict[str, np.ndarray]:
    """True t and each family's placebo t on a real dose (dict by grid position)."""

    def look(ix: np.ndarray) -> np.ndarray:
        return np.array([dose.get(int(i), math.nan) for i in ix])

    zb = np.column_stack([z, (c >= cut).astype(float)])
    out = {"t": fit_cols(y, z, c, lags, [look(c)]), "tB": fit_cols(y, zb, c, lags, [look(c)])}
    for fam in FAMS:
        ix = family_index(c, fam, shifts, cut)
        out[fam] = fit_cols(y, zb if fam == "B" else z, c, lags, [look(r) for r in ix])
    return out


# ------------------------------------------------------------------ simulation (Part 2)


def ar1(rng: np.random.Generator, n: int, s: int, phi: float) -> np.ndarray:
    out = np.empty((n, s))
    out[0] = rng.standard_normal(s)
    eps = rng.standard_normal((n, s)) * math.sqrt(1 - phi * phi)
    for i in range(1, n):
        out[i] = phi * out[i - 1] + eps[i]
    return out


def grid_dose(dose: Mapping[int, float], g0: int, g1: int) -> np.ndarray:
    """The real dose on the grid g0..g1, gaps filled by the last value (first value before)."""
    keys = sorted(dose)
    out = np.empty(g1 - g0 + 1)
    last = dose[keys[0]]
    for i, g in enumerate(range(g0, g1 + 1)):
        last = dose.get(g, last)
        out[i] = last
    return out


@dataclass
class Cell:
    name: str  # G, S, D, R, P-, P+
    sims: int


def cell_doses(
    d: Design, cell: Cell, rng: np.random.Generator, s: int, real: np.ndarray | None
) -> np.ndarray:
    grid = np.arange(d.g0, d.g0 + d.n_grid)
    if cell.name == "R":
        if real is None:
            raise ValueError("cell R needs the real dose")
        from gatenull6 import iaaft_batch

        x, _ = iaaft_batch(rng, real[:, None], s)
        out: np.ndarray = x[:, 0, :]
        return out
    x = ar1(rng, d.n_grid, s, d.phi)
    if cell.name == "S":
        x += np.where(grid >= d.cut, -1.0, 0.0)[:, None]
    elif cell.name == "D":
        x += np.where((grid >= d.cut) & (grid <= d.dip_end), -1.0, 0.0)[:, None]
    return x


def run_cell(
    d: Design, cell: Cell, real: np.ndarray | None = None, batch: int = 50
) -> dict[str, np.ndarray]:
    """Per sim: true t (status-quo z), true t with the dummy, and (s, K) placebo t per family
    and for the phase surrogates."""
    rng = np.random.default_rng([SEED, sum(map(ord, d.name)), sum(map(ord, cell.name))])
    ri = d.c - d.g0
    ix = {f: family_index(d.c, f, d.shifts, d.cut) - d.g0 for f in FAMS}
    if real is not None and cell.name == "R" and len(real) != d.n_grid:
        raise ValueError("real dose length")
    zb = np.column_stack([d.z, (d.c >= d.cut).astype(float)])
    acc: dict[str, list[np.ndarray]] = {k: [] for k in ("t", "tB", *FAMS, "PH")}
    done = 0
    k = len(d.shifts)
    while done < cell.sims:
        s = min(batch, cell.sims - done)
        x = cell_doses(d, cell, rng, s, real)
        xr = x[ri]  # (rows, s)
        if cell.name in ("P-", "P+"):
            sg = -1 if cell.name == "P-" else 1
            xs = (xr - xr.mean(axis=0)) / xr.std(axis=0)
            beta = sg * math.sqrt(d.r2 / (1 - d.r2)) * float(d.y.std())
            ys = d.y[:, None] + beta * xs  # (rows, s)
        else:
            ys = np.repeat(d.y[:, None], s, axis=1)
        ph = phase_surr_batch(rng, x, N_PH)[ri]  # (rows, s, 40)
        cols = [xr[:, :, None]]
        for f in ("F0", "F1", "F2"):
            cols.append(np.stack([x[ix[f][j]] for j in range(k)], axis=2))
        cols.append(ph)
        allx = np.concatenate(cols, axis=2)  # (rows, s, 1 + 3K + 40)
        m = allx.shape[2]
        yrep = np.repeat(ys, m, axis=1)
        _, t = nw_t_cols(yrep, d.z, allx.reshape(len(ri), s * m), d.c, d.lags)
        t = t.reshape(s, m)
        acc["t"].append(t[:, 0])
        for j, f in enumerate(("F0", "F1", "F2")):
            acc[f].append(t[:, 1 + j * k : 1 + (j + 1) * k])
        acc["PH"].append(t[:, 1 + 3 * k :])
        bx = np.concatenate([xr[:, :, None], cols[1]], axis=2)
        mb = bx.shape[2]
        _, tb = nw_t_cols(np.repeat(ys, mb, axis=1), zb, bx.reshape(len(ri), s * mb), d.c, d.lags)
        tb = tb.reshape(s, mb)
        acc["tB"].append(tb[:, 0])
        acc["B"].append(tb[:, 1:])
        done += s
    return {kk: np.concatenate(v) for kk, v in acc.items()}


def passes(t0: np.ndarray, fam: np.ndarray, sign: int, ph: np.ndarray | None = None) -> np.ndarray:
    ok = (sign * t0 >= 2) & (rank_pred(t0, fam, sign) <= 2)
    if ph is not None:
        ok &= rank_pred(t0, ph, sign) <= 2
    out: np.ndarray = ok
    return out


def summarise(r: Mapping[str, np.ndarray]) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for f in FAMS:
        t0 = r["tB"] if f == "B" else r["t"]
        fam = r[f]
        med = np.median(fam, axis=1)
        row = {
            "med": float(med.mean()),
            "med05": float(np.quantile(med, 0.05)),
            "med95": float(np.quantile(med, 0.95)),
            "sd": float(fam.std(axis=1, ddof=1).mean()),
        }
        for sg, lab in ((-1, "neg"), (1, "pos")):
            row[f"single_{lab}"] = float(100 * passes(t0, fam, sg).mean())
            row[f"both_{lab}"] = float(100 * passes(t0, fam, sg, r["PH"]).mean())
            row[f"rank_{lab}"] = float(100 * (rank_pred(t0, fam, sg) <= 2).mean())
            # post hoc (not on the card): the t judged against the family's own median
            cen = (sg * (t0 - med) >= 2) & (rank_pred(t0, fam, sg) <= 2)
            row[f"cent_{lab}"] = float(100 * cen.mean())
        row["w86_pattern"] = float(100 * ((med <= -1.28) & (fam < 0).all(axis=1)).mean())
        row["med_le_128"] = float(100 * (med <= -1.28).mean())
        out[f] = row
    return out


# ------------------------------------------------------------------ reports


def _fmt_fam(name: str, ts: np.ndarray, t0: float, sign: int) -> str:
    a = ts[~np.isnan(ts)]
    rk = 1 + int((a <= t0).sum()) if sign < 0 else 1 + int((a >= t0).sum())
    return (
        f"| {name} | {t0:+.2f} | {np.median(a):+.2f} | {a.std(ddof=1):.2f} | {a.min():+.2f} "
        f"| {a.max():+.2f} | {int((a < 0).sum())} of {len(a)} | {rk} of {len(a) + 1} |"
    )


def real_report() -> str:  # pragma: no cover - needs the cache
    lines = [
        "# regime-null-1, Part 1: the real gates under each family (descriptive)",
        "",
        "Card: `research/cards/regime-null-1.md`. Code: `research/lib/regimenull1.py real`.",
        "Cached inputs only (CFTC TFF zips; Yahoo daily files cached 2026-11-12, read as cached,",
        "no new Yahoo request; NY Fed fails file; French factors; Ritter IPO sheet). Nothing is",
        "re-scored: ranks are shown for the comparison of families only.",
        "",
    ]
    for loader, gid, stored in (
        (design_d86, "W86", -0.78),
        (design_d58, "W58", 1.16),
        (design_d46, "W46", -1.09),
    ):
        d, dose = loader()
        if gid == "W46":
            import gatenull4

            g = {x.gid: x for x in gatenull4.load_gates()}["W46"]
            c, y, z, lags = g.months, g.y, g.z, g.lags
            b0, t_chk, s_chk, _ = gatenull4.gate_ts(g)
        else:
            c, y, z, lags = d.c, d.y, d.z, d.lags
        res = real_families(c, y, z, lags, dose, d.shifts, d.cut)
        bl = blocks(c, d.cut, max(d.shifts))
        lines += [
            f"## {gid} (design {d.name}; predicted sign {'+' if d.sign > 0 else '-'})",
            "",
            f"- rows {len(c)}; true t {res['t'][0]:+.4f} (stored {stored:+.2f}); with the "
            f"post-2008 dummy {res['tB'][0]:+.4f}; F2 blocks (grid positions) {bl}"
            + (" = F1 (merged)" if len(bl) == 1 else ""),
        ]
        if gid == "W86":
            import wide53 as w

            ctrl_rows = {
                int(m): (float(yy), dict(zip(w.CTRL, zz[1:], strict=True)))
                for m, yy, zz in zip(c, y, z, strict=True)
            }
            t_chk = w.fit(ctrl_rows, dose, w.SPEC)[1]
            s_chk = np.array([w.fit(ctrl_rows, dose, w.SPEC, k)[1] for k in d.shifts])
        elif gid == "W58":
            import gatenull6

            des, x = gatenull6.load_design()
            xa = np.array([x[dd] for dd in des.dates])[:, None]
            t0c, tsc, _ = gatenull6.design_stats(des, xa)
            t_chk, s_chk = float(t0c[0]), tsc[0]
        lines.append(
            f"- check against the gate's own code: t {t_chk:+.6f}, max shifted-t gap "
            f"{float(np.nanmax(np.abs(s_chk - res['F0']))):.1e}"
        )
        lines += [
            "",
            "| Family | true t | median | SD | min | max | negative | rank of true t |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for f in FAMS:
            t0 = res["tB"][0] if f == "B" else res["t"][0]
            lines.append(_fmt_fam(f, res[f], t0, d.sign))
        lines.append("")
        if gid == "W86":
            lines += w86_decomposition(d, dose, res)
    return "\n".join(lines)


def w86_decomposition(
    d: Design, dose: Mapping[int, float], res: Mapping[str, np.ndarray]
) -> list[str]:  # pragma: no cover - needs the cache
    first = int(d.c.min())
    pre = [v for g, v in dose.items() if g < first]
    on = np.array([dose[int(m)] for m in d.c if int(m) in dose])
    sd = float(on.std(ddof=1))
    late = d.c >= wk(date(2010, 9, 1))
    out = [
        "### W86: where the lean sits (fixed on the card)",
        "",
        f"- dose before the window ({len(pre)} report weeks, {min(dose)} .. {first - 1} week "
        f"index): mean {np.mean(pre):+.4f} against {on.mean():+.4f} on the gate rows; gap "
        f"{(np.mean(pre) - on.mean()) / sd:+.2f} SD of the gate-row dose",
    ]
    for lab, mask in (("rows from 2010-09-01", late), ("rows before 2010-09-01", ~late)):
        r = real_families(d.c[mask], d.y[mask], d.z[mask], d.lags, dose, d.shifts, d.cut)
        out.append(
            f"- {lab} ({int(mask.sum())} rows): true t {r['t'][0]:+.2f}; F0 median "
            f"{np.nanmedian(r['F0']):+.2f} ({int((r['F0'] < 0).sum())} of 40 negative); F1 median "
            f"{np.nanmedian(r['F1']):+.2f}"
        )
    out.append(
        f"- full rows: F0 median {np.nanmedian(res['F0']):+.2f}, F1 median "
        f"{np.nanmedian(res['F1']):+.2f}; card's reading: pre-window import if F1's median is "
        f"within +-0.5 of 0: **{abs(np.nanmedian(res['F1'])) <= 0.5}**"
    )
    out.append("")
    return out


CELLS = [Cell("G", 1000), Cell("S", 1000), Cell("D", 1000)]
POWER = [Cell("P-", 500), Cell("P+", 500)]


def sim_report() -> str:  # pragma: no cover - needs the cache
    lines = [
        "# regime-null-1, Part 2: planted nulls and power on three real-outcome designs",
        "",
        "Card: `research/cards/regime-null-1.md`. Code: `research/lib/regimenull1.py sim`.",
        f"Seed {SEED}. Rates in %. single: s t >= 2 and rank <= 2 of 41 within the family; both:",
        "also rank <= 2 among 40 phase surrogates. B uses the post-2008 dummy in every fit.",
        "",
    ]
    for loader in (design_d86, design_d58, design_d46):
        d, dose = loader()
        real = grid_dose(dose, d.g0, int(d.c.max())) if d.name == "D86" else None
        bl = blocks(d.c, d.cut, max(d.shifts))
        lines += [
            f"## {d.name}: {len(d.c)} rows, NW {d.lags}, AR phi {d.phi}, grid {d.n_grid}, "
            f"F2 blocks {len(bl)}{' (= F1)' if len(bl) == 1 else ''}",
            "",
            "| Cell | Family | median of family: mean (5/95%) | family SD | single b<0 / b>0 "
            "| both b<0 / b>0 | rank-only b<0 / b>0 |",
            "|---|---|---|---:|---|---|---|",
        ]
        cells = CELLS + ([Cell("R", 1000)] if d.name == "D86" else [])
        extra: list[str] = []
        for cell in cells:
            sm = summarise(run_cell(d, cell, real))
            for f in FAMS:
                r = sm[f]
                lines.append(
                    f"| {cell.name} | {f} | {r['med']:+.2f} ({r['med05']:+.2f} / "
                    f"{r['med95']:+.2f}) | {r['sd']:.2f} | {r['single_neg']:.1f} / "
                    f"{r['single_pos']:.1f} | {r['both_neg']:.1f} / {r['both_pos']:.1f} | "
                    f"{r['rank_neg']:.1f} / {r['rank_pos']:.1f} |"
                )
                if cell.name == "R":
                    extra.append(
                        f"- R, {f}: family median <= -1.28 in {r['med_le_128']:.1f}%; that and "
                        f"all 40 placebo t negative (W86's pattern) in {r['w86_pattern']:.1f}%"
                    )
            print(d.name, cell.name, "done", flush=True)
        lines += ["", *extra, "", "Power (pass rate on the planted sign, %):", ""]
        lines += ["| Family | single P- / P+ | mean | both P- / P+ |", "|---|---|---:|---|"]
        pw = {c.name: summarise(run_cell(d, c)) for c in POWER}
        for f in FAMS:
            a, b = pw["P-"][f]["single_neg"], pw["P+"][f]["single_pos"]
            lines.append(
                f"| {f} | {a:.1f} / {b:.1f} | {(a + b) / 2:.1f} | {pw['P-'][f]['both_neg']:.1f} "
                f"/ {pw['P+'][f]['both_pos']:.1f} |"
            )
        lines.append("")
        print(d.name, "power done", flush=True)
    return "\n".join(lines)


def posthoc_report() -> str:  # pragma: no cover - needs the cache
    """Post hoc (not on the card): the same draws (same seeds) with the centred rule
    sign * (t - median of the family) >= 2 and rank <= 2 within the family."""
    lines = [
        "# regime-null-1, post hoc: centred t against each family (not on the card)",
        "",
        "Written after `regime-null-1-sim.md` had been seen. Same seeds, so the same draws as the",
        "card's tables. Rule: s (t - median of the family's 40 placebo t) >= 2 and rank <= 2 of 41",
        "within the family (#248's remedy A applied to each family). Rates in %.",
        "",
        "| Design | Cell | F0 b<0 / b>0 | F1 | F2 | B |",
        "|---|---|---|---|---|---|",
    ]
    for loader in (design_d86, design_d58, design_d46):
        d, dose = loader()
        real = grid_dose(dose, d.g0, int(d.c.max())) if d.name == "D86" else None
        cells = CELLS + ([Cell("R", 1000)] if d.name == "D86" else []) + POWER
        for cell in cells:
            sm = summarise(run_cell(d, cell, real))
            if cell.name in ("P-", "P+"):
                lab = "neg" if cell.name == "P-" else "pos"
                vals = [f"{sm[f]['cent_' + lab]:.1f}" for f in FAMS]
            else:
                vals = [f"{sm[f]['cent_neg']:.1f} / {sm[f]['cent_pos']:.1f}" for f in FAMS]
            lines.append(f"| {d.name} | {cell.name} | " + " | ".join(vals) + " |")
            print(d.name, cell.name, "done", flush=True)
    lines.append("")
    lines.append("P- / P+ rows: pass rate on the planted sign (power).")
    return "\n".join(lines)


def main(arg: str) -> None:  # pragma: no cover - needs the cache
    RESULTS.mkdir(exist_ok=True)
    if arg == "real":
        text = real_report()
        (RESULTS / "regime-null-1-real.md").write_text(text + "\n")
    elif arg == "sim":
        text = sim_report()
        (RESULTS / "regime-null-1-sim.md").write_text(text + "\n")
    elif arg == "posthoc":
        text = posthoc_report()
        (RESULTS / "regime-null-1-posthoc.md").write_text(text + "\n")
    else:
        raise SystemExit("usage: regimenull1.py real|sim|posthoc")
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else "")
