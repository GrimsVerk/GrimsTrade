"""Lane tp-rt-gate-1, gate W78 `tp-realtime-return` (card pushed before any number:
research/cards/tp-rt-gate-1.md; counted under `ts-carry`'s mechanism).

Does a country's real-time ACM 10-year term premium (parameters re-estimated each month on the
zero curves up to it, at least 120 months; #309's model, tp-realtime-1's R4), relative to the
other panel countries (CA, CH, GB, US), predict its relative 10-year bond excess return over
bills in months m+3 .. m+14? W66's return design (`inflmemxc1`: outcome, controls, rows, DK fit,
shifted family), IAAFT surrogates, the shared-phase S null (#284 kill). Predicted b > 0.

    DRY=1 uv run python -I research/lib/tprtgate1.py   # counts, acf, dose checks
    uv run python -I research/lib/tprtgate1.py         # the one real run -> results/

Month index: `wide27.mi`, y * 12 + month - 1. TP in pp, returns in % (sums over the window).
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import affinetp1 as at  # noqa: E402
import inflmemxc1 as ix  # noqa: E402
from wide27 import ym  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

PANEL = at.PANEL  # CA, CH, GB, US
ROWS = ix.ROWS  # 1991-01 .. 2024-07 (W66's span)
MIN_DEFINED = 3  # dose months need at least this many countries (or all, if fewer markets)
SEED = 7878
SEED_SP = 7879
SEED_SP_FS = 7880
N_SP = 1000
TP_MAX = 5.0  # shown cell 7: dose months with abs RT TP10 above this (pp) left out
MIN_ROWS = 600  # dry-run design check
SCRATCH_DIR = Path(os.environ.get("TMPDIR", "/tmp"))

Panel = dict[str, dict[int, float]]


# ------------------------------------------------------------------ pure


def demean_min(
    x: Mapping[str, Mapping[int, float]], markets: Sequence[str], min_n: int = MIN_DEFINED
) -> Panel:
    """D(i, m) = x(i, m) minus the mean of x(j, m) over `markets` defined at m, only at months
    where at least min(min_n, len(markets)) markets are defined."""
    need = min(min_n, len(markets))
    ms = sorted({m for c in markets for m in x.get(c, {})})
    mean: dict[int, float] = {}
    for m in ms:
        v = [x[c][m] for c in markets if m in x.get(c, {})]
        if len(v) >= need:
            mean[m] = sum(v) / len(v)
    return {c: {m: v - mean[m] for m, v in x[c].items() if m in mean} for c in markets if c in x}


def zero_excess(
    run: Sequence[int], yd: Mapping[int, Mapping[int, float]], short: Mapping[int, float]
) -> dict[int, float]:
    """Monthly excess return (%) of the 10-year zero over the one-month rate, dated by the month
    it is earned in (run[t + 1]): 100 x (120 y_t(120) - 119 y_{t+1}(119) - r_t) / 1200."""
    seq = [yd[m] for m in run]
    r = np.array([short[m] / 1200.0 for m in run])
    rx = at.excess_returns(seq, r)
    j = at.RX_MATS.index(120)
    return {run[t + 1]: 100.0 * float(rx[t, j]) for t in range(len(run) - 1)}


def trim(s: Mapping[int, float], cap: float = TP_MAX) -> dict[int, float]:
    return {m: v for m, v in s.items() if abs(v) <= cap}


def corr_rows(
    a: Mapping[str, Mapping[int, float]],
    b: Mapping[str, Mapping[int, float]],
    rows: Sequence[Sequence[object]],
) -> tuple[float, int]:
    """Pooled correlation of a and b over the rows' (country, month) where both are defined."""
    pa, pb = [], []
    for r in rows:
        c, m = str(r[0]), int(r[1])  # type: ignore[call-overload]
        if m in a.get(c, {}) and m in b.get(c, {}):
            pa.append(a[c][m])
            pb.append(b[c][m])
    if len(pa) < 3:
        return math.nan, len(pa)
    return float(np.corrcoef(pa, pb)[0, 1]), len(pa)


# ------------------------------------------------------------------ cache-bound


def country_tp(c: str) -> dict[str, dict[int, float]]:  # pragma: no cover - needs the cache
    """{'rt': real-time TP10, 'fs': full-span TP10, 'zx': zero-curve 10y excess} for one country."""
    yd, short, _ = at.country_data(c)
    run = at.longest_run([m for m in yd if m in short])
    _, out, _ = at.run_acm(run, yd, short)
    rt = at.realtime_tp10(run, yd, short)
    return {"rt": rt, "fs": out["tp10"], "zx": zero_excess(run, yd, short)}


def snapshot_key() -> str:  # pragma: no cover - needs the cache
    """sha256 of the model code (affinetp1.py, zccurve1.py) and every file of the zero-curve cache
    snapshot (zccurve1.root(), the BoE zip's extraction folder `x` left out), by relative path."""
    import zccurve1 as zc

    h = hashlib.sha256()
    for f in (HERE / "affinetp1.py", HERE / "zccurve1.py"):
        h.update(f.name.encode() + b"\0" + f.read_bytes())
    root = zc.root()
    for f in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = f.relative_to(root)
        if "x" in rel.parts[:-1]:
            continue
        h.update(str(rel).encode() + b"\0" + f.read_bytes())
    return h.hexdigest()


def load_tp() -> dict[str, dict[str, dict[int, float]]]:  # pragma: no cover - needs the cache
    """Per country TP series; computed once and kept in a scratch file outside the repo, named by
    `snapshot_key`, so a changed model or cache never reuses old series."""
    key = snapshot_key()
    print(f"snapshot sha256 {key}", flush=True)
    scratch = SCRATCH_DIR / f"tp-rt-gate-1-tp-{key[:16]}.json"
    if scratch.exists():
        raw = json.loads(scratch.read_text())
        return {
            c: {k: {int(m): v for m, v in s.items()} for k, s in d.items()} for c, d in raw.items()
        }
    out = {}
    for c in PANEL:
        print(f"fitting {c} ...", flush=True)
        out[c] = country_tp(c)
    scratch.write_text(json.dumps(out))
    return out


def snull(
    rows: Sequence[Sequence[object]], dose: Panel, seed: int, spec: ix.FitSpec | None = None
) -> list[float]:  # pragma: no cover - needs the cache
    import wide39

    g, mask, cs, m0 = wide39.to_grid(dose)
    sp = wide39.shared_phase(np.random.default_rng(seed), g, mask, N_SP)
    return [ix.fit(rows, wide39.grid_dose(sp, mask, cs, m0, k), spec=spec)[1] for k in range(N_SP)]


def snull_line(t0: float, ts: Sequence[float]) -> tuple[float, float, float]:
    import wide39

    a = np.abs(np.array([t for t in ts if not math.isnan(t)]))
    return wide39.percentile(t0, ts), float(np.mean(a >= 2)), float(np.quantile(a, 0.95))


def main() -> None:  # pragma: no cover - needs the cache
    import hhcredit1
    import panelnull

    _, ex, ly, sr = ix.load()
    tp = load_tp()
    rt = {c: tp[c]["rt"] for c in PANEL}
    fs = {c: tp[c]["fs"] for c in PANEL}
    dose = demean_min(rt, PANEL)
    rel = ix.relative({c: ex[c] for c in PANEL}, PANEL)
    a, z = ROWS
    grows = ix.rows_for(rel, dose, a, z)
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s)
        lines.append(s)

    def sp(s: Mapping[int, float]) -> str:
        return f"{ym(min(s))} .. {ym(max(s))}" if s else "-"

    say("## Dry run (counts and dose checks)")
    say()
    say(
        "| Country | RT TP10 | months abs RT > 5 pp | RT mean / SD (pp) | FS mean / SD | "
        "dose D | bond excess (publisher A) | gate rows |"
    )
    say("|---|---|---:|---|---|---|---|---:|")
    for c in PANEL:
        v = np.array(list(rt[c].values()))
        f = np.array([fs[c][m] for m in rt[c]])
        nr = [r[1] for r in grows if r[0] == c]
        say(
            f"| {c} | {sp(rt[c])} | {int(np.sum(np.abs(v) > TP_MAX))} | {v.mean():+.2f} / "
            f"{v.std(ddof=1):.2f} | {f.mean():+.2f} / {f.std(ddof=1):.2f} | {sp(dose.get(c, {}))} "
            f"| {sp(ex[c])} | {len(nr)} ({ym(min(nr)) if nr else '-'} .. "
            f"{ym(max(nr)) if nr else '-'}) |"
        )
    acf = ix.pooled_acf(dose, a, z)
    gv = np.array([dose[r[0]][r[1]] for r in grows])
    miss = sum(1 for k in ix.SHIFTS for r in grows if r[1] - k not in dose[r[0]])
    dfs = demean_min(fs, PANEL)
    rho_fs, n_fs = corr_rows(dose, dfs, grows)
    say()
    say(
        f"Gate rows {len(grows)} ({ym(min(r[1] for r in grows))} .. "
        f"{ym(max(r[1] for r in grows))})."
    )
    say(f"Pooled within-country lag-1 acf of D {acf:.3f}: IAAFT gates: {acf >= 0.8}.")
    say(f"D on the gate rows: SD {gv.std(ddof=1):.3f} pp.")
    say(f"Shifted (row, k) pairs with no dose: {miss} of {len(grows) * len(ix.SHIFTS)}.")
    say(f"Correlation of the RT dose with the FS dose on the gate rows: {rho_fs:+.3f} ({n_fs}).")
    broken = len(grows) < MIN_ROWS or any(not any(r[0] == c for r in grows) for c in PANEL)
    say(
        f"Design check (>= {MIN_ROWS} rows, every country has rows): "
        f"{'BROKEN' if broken else 'ok'}."
    )
    if DRY or broken:
        _write(lines, dry=True)
        return

    gating = acf >= 0.8
    b0, t0, n0 = ix.fit(grows, dose)
    ts_shift = [ix.fit(grows, dose, k)[1] for k in ix.SHIFTS]
    sur = hhcredit1.surrogates(dose, ix.N_SURR, SEED)
    ts_surr = [ix.fit(grows, s)[1] for s in sur]
    r_shift, r_surr = ix.rank_high(t0, ts_shift), ix.rank_high(t0, ts_surr)
    ts_sp = snull(grows, dose, SEED_SP)
    pct, p2, q95 = snull_line(t0, ts_sp)
    ok = ix.passes(b0, t0, r_shift, r_surr if gating else None) and t0 > q95
    sd = float(gv.std(ddof=1))

    def fam(ts: Sequence[float]) -> str:
        v = np.array([t for t in ts if not math.isnan(t)])
        return (
            f"SD {v.std(ddof=1):.2f}, median {np.median(v):+.2f}, 5/95% "
            f"{np.quantile(v, 0.05):+.2f}/{np.quantile(v, 0.95):+.2f}, extremes "
            f"{v.min():+.2f}/{v.max():+.2f}, share |t| > 2 {np.mean(np.abs(v) > 2):.0%}"
        )

    say()
    say("## Result")
    say()
    say(
        f"**W78: b {b0:+.3f}% over twelve months per pp of relative RT TP10 ({b0 * sd:+.3f}% per "
        f"SD of {sd:.3f} pp), DK t {t0:+.2f}, {n0} rows; rank of t {r_shift} of 41 earlier-dose "
        f"calendars and {r_surr} of 41 IAAFT surrogates ({'gating' if gating else 'shown'}); "
        f"S null ({N_SP} draws, seed {SEED_SP}): percentile {pct:.1f}, P(|t| >= 2) {p2:.1%}, "
        f"95% |t| {q95:.2f} (#284 kill: t must exceed it): "
        f"{'PASS (kill-only)' if ok else 'FAIL'}.**"
    )
    say()
    say(f"Shifted null: {fam(ts_shift)}.")
    say(f"IAAFT null: {fam(ts_surr)}.")

    cells: list[tuple[str, float, float, int]] = [("Gate (RT TP10)", b0, t0, n0)]
    frows = ix.rows_for(rel, dfs, a, z)
    fb, ft, fn = ix.fit(frows, dfs)
    cells.append(("1. Full-span TP10 dose", fb, ft, fn))
    fpct, fp2, fq95 = snull_line(ft, snull(frows, dfs, SEED_SP_FS))
    cells.append(("2. No controls", *ix.fit(grows, dose, spec=ix.FitSpec(controls=False))))
    old_gap = ix.GAP
    try:
        ix.GAP = 2
        g2 = ix.rows_for(rel, dose, a, z)
    finally:
        ix.GAP = old_gap
    cells.append(("3. Outcome m+2 .. m+13", *ix.fit(g2, dose)))
    cells.append(
        (
            "4. Horizon 6 months (m+3 .. m+8, DK 9)",
            *ix.fit(ix.rows_for(rel, dose, a, z, h=6), dose, spec=ix.FitSpec(lags=9)),
        )
    )
    zrel = ix.relative({c: tp[c]["zx"] for c in PANEL}, PANEL)
    cells.append(
        (
            "5. Zero-curve 10y excess over the 1-month rate",
            *ix.fit(ix.rows_for(zrel, dose, a, z), dose),
        )
    )
    spread = {
        c: {m: ly[c][m + 1] - sr[c][m + 1] for m in ly[c] if m + 1 in ly[c] and m + 1 in sr[c]}
        for c in PANEL
    }
    dspread = ix.demean(spread, PANEL)
    cells.append(
        (
            "6. + relative term spread (10y - 3m, m+1)",
            *ix.fit(grows, dose, spec=ix.FitSpec(extra=(dspread,))),
        )
    )
    rho_sp, n_sp = corr_rows(dose, dspread, grows)
    dtrim = demean_min({c: trim(rt[c]) for c in PANEL}, PANEL)
    cells.append(
        (
            "7. Dose months with abs RT TP10 > 5 pp left out",
            *ix.fit(ix.rows_for(rel, dtrim, a, z), dtrim),
        )
    )
    cells.append(
        ("8a. Rows 1991-01 .. 2007-12", *ix.fit([r for r in grows if r[1] < ix.HALF], dose))
    )
    cells.append(
        ("8b. Rows 2008-01 .. 2024-07", *ix.fit([r for r in grows if r[1] >= ix.HALF], dose))
    )
    cells.append(
        (
            "8c. Without rows 2020-01 .. 2023-12",
            *ix.fit(ix.rows_for(rel, dose, a, z, drop=ix.PANDEMIC), dose),
        )
    )
    for out_c in PANEL:
        mk = tuple(c for c in PANEL if c != out_c)
        d3 = demean_min(rt, mk)
        r3 = ix.relative({c: ex[c] for c in mk}, mk)
        cells.append((f"9. Without {out_c}", *ix.fit(ix.rows_for(r3, d3, a, z), d3)))
    mb, mt, mn = ix.fama_macbeth(grows, dose, min_n=4)

    say()
    say("| Cell (% over twelve months per pp of relative TP10) | b | t | rows |")
    say("|---|---:|---:|---:|")
    for lab, b, t, n in cells:
        say(f"| {'**' + lab + '**' if lab.startswith('Gate') else lab} | {ix.fmt(b, t, n)} |")
    say(f"| 10. Fama-MacBeth (four countries a month, NW 12; n = months) | {ix.fmt(mb, mt, mn)} |")
    say()
    say(
        f"Cell 1's own S null (FS dose's draws, seed {SEED_SP_FS}): percentile {fpct:.1f}, "
        f"P(|t| >= 2) {fp2:.1%}, 95% |t| {fq95:.2f}."
    )
    say(
        "Pooled correlation of D with the relative term spread on the gate rows: "
        f"{rho_sp:+.3f} ({n_sp})."
    )
    say()
    say(
        "11. Per country (local excess on own RT TP10, c12 + c36 on local excess, constant, NW 18):"
    )
    say()
    say("| Country | b | t | rows |")
    say("|---|---:|---:|---:|")
    for c in PANEL:
        cr = ix.rows_for({c: ex[c]}, {c: rt[c]}, a, z)
        say(f"| {c} | {ix.fmt(*ix.fit(cr, {c: rt[c]}))} |")

    def cell(rs: Sequence[Sequence[object]]) -> tuple[float, Sequence[float], int]:
        _, t, n = ix.fit(rs, dose)
        return t, [ix.fit(rs, dose, k)[1] for k in ix.SHIFTS], n

    say()
    for s in panelnull.diagnostic_block(grows, dose, ix.SHIFTS, cell, ix.window):
        say(s)
    _write(lines)


def _write(lines: Sequence[str], dry: bool = False) -> None:  # pragma: no cover - output
    name = "tp-realtime-return-dry.md" if dry else "tp-realtime-return.md"
    out = RESULTS / name
    out.write_text(
        "# W78 `tp-realtime-return`: run output\n\n"
        "Lane tp-rt-gate-1, card `research/cards/tp-rt-gate-1.md`; produced by "
        f"`research/lib/tprtgate1.py` ({'dry run' if dry else 'the one real run'}). "
        "Statistics only.\n\n" + "\n".join(lines) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
