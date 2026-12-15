# ruff: noqa: E501  (long table rows)
"""Lane forward-record-power-1: how many years of the live forward paper record each live book
needs before it could confirm an edge, on R1's pooled per-year IR scale. Card:
research/cards/forward-record-power-1.md (pushed before any number).

Synthetic series only for the power part (no market data, no cache, no outcome). The record part
reads the PUBLIC paper-trail branch only (`git show origin/paper-trail:<path>`): the per-book
equity in state/portfolio.json at each daily-run commit, for the years so far and the cross-book
correlation (descriptive; no mean, Sharpe or t of any book is computed). Never a bar row.

    uv run python -I research/lib/fwdpower1.py crit     # simulated null critical values (3 processes)
    uv run python -I research/lib/fwdpower1.py record   # years so far, cross-book correlation
    uv run python -I research/lib/fwdpower1.py report   # -> results/forward-record-power-1.md

Offline tests: tests/test_fwdpower1.py.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "research" / "results"
OUT_JSON = RESULTS / "forward-record-power-1.json"
OUT_MD = RESULTS / "forward-record-power-1.md"
ND = NormalDist()
MECHANISMS = 150  # research/gate-null.md on main 3cdc0cc5 (= powercalib1.MECHANISMS)
ALPHA_BAR = 0.10 / MECHANISMS
Z_BAR = ND.inv_cdf(1 - ALPHA_BAR)  # 3.209
Z_05 = ND.inv_cdf(0.95)  # 1.645
Z_PICK = 4.84  # register pick bar (research/gate-null.md)
LEVELS = {"5%": 0.05, "bar": ALPHA_BAR}
IRS = (0.15, 0.30, 0.50)
TARGETS = (0.50, 0.80)
SEED = 4242
NULL_DRAWS = 100_000
POWER_DRAWS = 20_000
CHUNK = 5_000
WORKERS = 3
SAMPLINGS: dict[str, tuple[int, tuple[float, ...]]] = {
    "monthly": (12, (1, 2, 3, 5, 10, 20, 40, 80)),
    "weekly": (52, (1, 2, 3, 5, 10, 20)),
    "daily252": (252, (1, 2, 3, 5)),
    "daily365": (365, (1, 2, 3, 5)),
}
INNOVS = ("normal", "t4")
RHOS = (0.0, 0.10)

# Books (card table): name -> yardstick for (b), None for the four yardsticks themselves.
BOOKS: dict[str, str | None] = {
    "buy_hold_btc": None,
    "buy_hold_spy": None,
    "sixty_forty": None,
    "equal_weight": None,
    "ts_momentum": "equal_weight",
    "xs_momentum": "equal_weight",
    "vol_target_spy": "buy_hold_spy",
    "risk_parity": "equal_weight",
    "crypto_mean_reversion": "buy_hold_btc",
    "preset_careful": "equal_weight",
    "preset_middle": "equal_weight",
    "own_vol_70": "equal_weight",
}

# ------------------------------------------------------------------ statistic


def nw_lags(n: int) -> int:
    """Newey-West rule of thumb floor(4 (n / 100)^(2/9))."""
    return int(math.floor(4.0 * (n / 100.0) ** (2.0 / 9.0)))


def nw_t(x: np.ndarray, lags: int | None = None) -> np.ndarray:
    """t of the mean of each row of x (draws x n) with a Newey-West (Bartlett) standard error."""
    x = np.asarray(x, dtype=float)
    n = x.shape[-1]
    lag = nw_lags(n) if lags is None else lags
    m = x.mean(axis=-1, keepdims=True)
    u = x - m
    lrv = (u * u).sum(axis=-1) / n
    for k in range(1, lag + 1):
        g = (u[..., k:] * u[..., :-k]).sum(axis=-1) / n
        lrv = lrv + 2.0 * (1.0 - k / (lag + 1.0)) * g
    se = np.sqrt(np.maximum(lrv, 1e-300) / n)
    out: np.ndarray = m[..., 0] / se
    return out


def series(
    rng: np.random.Generator, draws: int, n: int, innov: str, rho: float, mu: float
) -> np.ndarray:
    """mu + AR(1) noise with long-run SD 1 (innovation SD 1 - rho); unit-variance innovations."""
    if innov == "normal":
        e = rng.standard_normal((draws, n))
    elif innov == "t4":
        e = rng.standard_t(4.0, (draws, n)) / math.sqrt(2.0)  # var of t(4) is 2
    else:
        raise ValueError(innov)
    if rho == 0.0:
        return mu + e
    s_e = 1.0 - rho
    u = np.empty_like(e)
    u[:, 0] = e[:, 0] * s_e / math.sqrt(1.0 - rho * rho)  # stationary start
    for i in range(1, n):
        u[:, i] = rho * u[:, i - 1] + s_e * e[:, i]
    return mu + u


def plant_mu(ir: float, ppy: int) -> float:
    """Per-period mean for a pooled per-year IR on the long-run scale (long-run SD 1)."""
    return ir / math.sqrt(ppy)


# ------------------------------------------------------------------ null critical values


def null_cell(args: tuple[str, int, float, str, float, int]) -> dict[str, Any]:
    name, ppy, years, innov, rho, draws = args
    n = int(round(ppy * years))
    rng = np.random.default_rng([SEED, ppy, n, INNOVS.index(innov), int(round(rho * 100))])
    ts = []
    for start in range(0, draws, CHUNK):
        s = min(CHUNK, draws - start)
        ts.append(nw_t(series(rng, s, n, innov, rho, 0.0)))
    t = np.concatenate(ts)
    return {"sampling": name, "ppy": ppy, "years": years, "n": n, "innov": innov, "rho": rho,
            "lags": nw_lags(n), "draws": draws,
            "c_5%": float(np.quantile(t, 0.95)), "c_bar": float(np.quantile(t, 1 - ALPHA_BAR))}  # fmt: skip


def run_crit(
    workers: int = WORKERS, draws: int = NULL_DRAWS
) -> list[dict[str, Any]]:  # pragma: no cover - minutes of CPU
    from multiprocessing import get_context

    jobs = [(nm, ppy, y, inv, rho, draws) for nm, (ppy, ys) in SAMPLINGS.items() for y in ys
            for inv in INNOVS for rho in RHOS]  # fmt: skip
    jobs.sort(key=lambda j: -j[1] * j[2])
    with get_context("spawn").Pool(workers) as pool:
        return pool.map(null_cell, jobs, chunksize=1)


# ------------------------------------------------------------------ years needed


def crit_fn(cells: Sequence[Mapping[str, Any]], level: str, z: float) -> Callable[[float], float]:
    """c(n): the simulated critical value interpolated in log n; the normal z past the grid's end
    (and the first grid value before its start)."""
    pts = sorted((math.log(c["n"]), float(c[f"c_{level}"])) for c in cells)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]

    def f(n: float) -> float:
        ln = math.log(max(n, 1.0))
        if ln > xs[-1]:
            return z
        return float(np.interp(ln, xs, ys))

    return f


def years_needed(
    ir: float, target: float, ppy: int, c: Callable[[float], float], step: float = 0.01
) -> float:
    """Smallest Y (in steps of `step` years, at least one period) with Phi(IR sqrt(Y) - c(ppy Y)) >= target."""

    def short(y: float) -> bool:
        return ND.cdf(ir * math.sqrt(y) - c(ppy * y)) < target

    lo = 1.0 / ppy
    y = lo
    while short(y):  # coarse scan by whole years
        y += 1.0
    y = max(lo, y - 1.0)
    while short(y):  # then fine
        y += step
    return round(y, 2)


def analytic_years(ir: float, target: float, z: float) -> float:
    return ((z + ND.inv_cdf(target)) / ir) ** 2


def power_check(ppy: int, years: float, ir: float, innov: str, rho: float, c: float,
                draws: int = POWER_DRAWS) -> float:  # fmt: skip
    """Simulated power of the NW t at critical value c with the IR planted (direct check)."""
    n = int(round(ppy * years))
    rng = np.random.default_rng(
        [SEED + 1, ppy, n, int(ir * 100), INNOVS.index(innov), int(round(rho * 100))]
    )
    hits = 0
    for start in range(0, draws, CHUNK):
        s = min(CHUNK, draws - start)
        hits += int((nw_t(series(rng, s, n, innov, rho, plant_mu(ir, ppy))) >= c).sum())
    return hits / draws


def rounding_multiplier(sd_annual_pct: float, sides: int) -> float:
    """Years multiplier when monthly returns are public in whole percent only: 1 + (rounding
    variance, 1/12 per rounded side) / (monthly variance)."""
    s_m = sd_annual_pct / math.sqrt(12.0)
    return 1.0 + sides / 12.0 / (s_m * s_m)


def k_eff(k: int, c_bar: float) -> float:
    """Effective number of independent books in an equal-weight pool with mean correlation c_bar."""
    return k / (1.0 + (k - 1) * c_bar)


def participation_ratio(corr: np.ndarray) -> float:
    """(trace C)^2 / sum C_ij^2 (powercalib1's definition), NaN entries ignored."""
    c = np.nan_to_num(corr, nan=0.0)
    return float(np.trace(c) ** 2 / (c * c).sum())


def mean_offdiag(corr: np.ndarray) -> float:
    k = corr.shape[0]
    vals = [corr[i, j] for i in range(k) for j in range(k) if i != j and np.isfinite(corr[i, j])]
    return float(np.mean(vals))


# ------------------------------------------------------------------ the public record


def _git(*args: str) -> str:  # pragma: no cover - reads the repo
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True
    ).stdout


def equity_by_day(snaps: Sequence[Mapping[str, Mapping[str, Any]]]) -> dict[str, dict[str, float]]:
    """book -> {marked_on: equity}, the last published snapshot per marked_on day winning
    (`snaps` oldest first)."""
    out: dict[str, dict[str, float]] = {}
    for snap in snaps:
        for book, st in snap.items():
            if isinstance(st, Mapping) and "equity" in st and "marked_on" in st:
                out.setdefault(book, {})[str(st["marked_on"])] = float(st["equity"])
    return out


def daily_returns(eq: Mapping[str, float]) -> dict[str, float]:
    days = sorted(eq)
    return {d1: eq[d1] / eq[d0] - 1.0 for d0, d1 in zip(days, days[1:], strict=False)}


def all_cash_books(snaps: Sequence[Mapping[str, Mapping[str, Any]]]) -> list[str]:
    """Books that held no instrument in any published snapshot (empty `positions` every time).
    Their published "returns" are the cash rate's accrual only, so they carry no variance of
    their own: the card's "zero variance, e.g. one all in cash so far" (review of #594)."""
    held: dict[str, bool] = {}
    for snap in snaps:
        for book, st in snap.items():
            if isinstance(st, Mapping) and "positions" in st:
                held[book] = held.get(book, False) or bool(st["positions"])
    return sorted(b for b, h in held.items() if not h)


def corr_of(
    rets: Mapping[str, Mapping[str, float]], names: Sequence[str], cash: Sequence[str] = ()
) -> tuple[np.ndarray, list[str]]:
    """Pairwise correlation over common days; books with zero variance, or all in cash so far
    (`cash`, from `all_cash_books`), are dropped (returned)."""
    keep = [
        b
        for b in names
        if b not in cash and len(rets[b]) > 2 and float(np.std(list(rets[b].values()))) > 1e-12
    ]
    dropped = [b for b in names if b not in keep]
    k = len(keep)
    c = np.full((k, k), np.nan)
    for i, a in enumerate(keep):
        for j, b in enumerate(keep):
            days = sorted(set(rets[a]) & set(rets[b]))
            if len(days) > 2:
                x = np.array([rets[a][d] for d in days])
                y = np.array([rets[b][d] for d in days])
                c[i, j] = float(np.corrcoef(x, y)[0, 1])
    return c, dropped


def run_record() -> dict[str, Any]:  # pragma: no cover - reads the public paper-trail branch
    shas = _git(
        "log", "--reverse", "--format=%H", "origin/paper-trail", "--", "state/portfolio.json"
    ).split()
    snaps = [json.loads(_git("show", f"{s}:state/portfolio.json")) for s in shas]
    eq = equity_by_day(snaps)
    last = max(max(v) for v in eq.values())
    since = {}
    for line in _git("show", "origin/paper-trail:reports/scoreboard.md").splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) > 2 and cells[1][:2] == "20":
            since[cells[0]] = cells[1]
    books = {}
    for b in BOOKS:
        first = min(eq[b])
        books[b] = {"first_published": first, "scoreboard_since": since.get(b) or since.get(f"{b} (fixed 70%)"),
                    "years_so_far": (date.fromisoformat(last) - date.fromisoformat(first)).days / 365.25,
                    "days_published": len(eq[b])}  # fmt: skip
    books["own_vol_70"]["own_vol_record_years"] = (
        0.0  # not started (scoreboard; DECISIONS 2026-12-07)
    )
    rets = {b: daily_returns(eq[b]) for b in BOOKS}
    act = {}
    for b, y in BOOKS.items():
        if y is not None:
            act[b] = {d: r - rets[y][d] for d, r in rets[b].items() if d in rets[y]}
    cash = all_cash_books(snaps)
    ca, drop_a = corr_of(rets, list(BOOKS), cash)
    cb, drop_b = corr_of(act, list(act), cash)
    out = {"commits": len(shas), "last_marked_on": last, "books": books,
           "a": {"books": [b for b in BOOKS if b not in drop_a], "dropped": drop_a, "c_bar": mean_offdiag(ca),
                 "participation_ratio": participation_ratio(ca), "k": len(BOOKS), "all_cash": cash,
                 "c_bar_with_all_cash": mean_offdiag(corr_of(rets, list(BOOKS))[0]),
                 "common_days_min": min(len(set(rets[a]) & set(rets[b])) for a in BOOKS for b in BOOKS if a != b)},
           "b": {"books": [b for b in act if b not in drop_b], "dropped": drop_b, "c_bar": mean_offdiag(cb),
                 "participation_ratio": participation_ratio(cb), "k": len(act),
                 "c_bar_with_all_cash": mean_offdiag(corr_of(act, list(act))[0]),
                 "common_days_min": min(len(set(act[a]) & set(act[b])) for a in act for b in act if a != b)}}  # fmt: skip
    return out


# ------------------------------------------------------------------ assemble


def table(
    crit: Sequence[Mapping[str, Any]], checks: bool = True
) -> list[dict[str, Any]]:  # pragma: no cover - simulation
    rows = []
    for nm, (ppy, _) in SAMPLINGS.items():
        for inv in INNOVS:
            for rho in RHOS:
                cells = [
                    c for c in crit if c["sampling"] == nm and c["innov"] == inv and c["rho"] == rho
                ]
                nmax = max(c["n"] for c in cells)
                for lev, z in (("5%", Z_05), ("bar", Z_BAR)):
                    cf = crit_fn(cells, lev, z)
                    for ir in IRS:
                        for tg in TARGETS:
                            y = years_needed(ir, tg, ppy, cf)
                            row = {"sampling": nm, "innov": inv, "rho": rho, "level": lev, "ir": ir, "target": tg,
                                   "years": y, "analytic": analytic_years(ir, tg, z), "c": cf(ppy * y), "check": None}  # fmt: skip
                            if checks and ppy * y <= nmax:
                                row["check"] = power_check(ppy, y, ir, inv, rho, cf(ppy * y))
                            rows.append(row)
    return rows


def f1(v: float) -> str:
    return f"{v:.1f}" if v < 100 else f"{v:.0f}"


def report_md(res: Mapping[str, Any]) -> str:
    crit, rows, rec = res["crit"], res["years"], res["record"]
    base = [
        r
        for r in rows
        if r["sampling"] == "daily365" and r["innov"] == "normal" and r["rho"] == 0.0
    ]
    out = ["# forward-record-power-1: years of forward record needed for power, per live book",
           "", "Generated by `research/lib/fwdpower1.py report` from `results/forward-record-power-1.json`. Card",
           "`research/cards/forward-record-power-1.md`. Synthetic series for power; the public paper-trail record",
           "for years so far and the cross-book correlation only. No gate, nothing re-scored.", "",
           "## 1. Years needed (pooled per-year IR; daily sampling, normal, no autocorrelation)", "",
           "| IR | 50% at 5% | 80% at 5% | 50% at bar 3.209 | 80% at bar 3.209 |", "|---:|---:|---:|---:|---:|"]  # fmt: skip
    for ir in IRS:

        def g(lev: str, tg: float, ir: float = ir) -> str:
            return f1(
                next(
                    r["years"]
                    for r in base
                    if r["level"] == lev and r["target"] == tg and r["ir"] == ir
                )
            )

        out.append(
            f"| {ir:.2f} | {g('5%', 0.5)} | {g('5%', 0.8)} | {g('bar', 0.5)} | {g('bar', 0.8)} |"
        )
    out += ["", f"Pick bar z {Z_PICK} (analytic): " + "; ".join(
        f"IR {ir:.2f}: {f1(analytic_years(ir, 0.5, Z_PICK))} / {f1(analytic_years(ir, 0.8, Z_PICK))}" for ir in IRS) + " years (50% / 80%).", "",
        "## 2. Every cell (years needed; analytic ((z + z_power) / IR)^2 beside; direct check = simulated power at that Y)", "",
        "| sampling | innov | rho | level | IR | target | years | analytic | c at Y | direct check |", "|---|---|---:|---|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for r in rows:
        chk = "-" if r["check"] is None else f"{100 * r['check']:.1f}%"
        out.append(f"| {r['sampling']} | {r['innov']} | {r['rho']:.2f} | {r['level']} | {r['ir']:.2f} | {100 * r['target']:.0f}% | "
                   f"{f1(r['years'])} | {f1(r['analytic'])} | {r['c']:.3f} | {chk} |")  # fmt: skip
    out += ["", f"## 3. Simulated null critical values of the NW t ({NULL_DRAWS:,} draws per cell)", "",
            "| sampling | years | n | lags | innov | rho | c at 5% | c at bar |", "|---|---:|---:|---:|---|---:|---:|---:|"]  # fmt: skip
    for c in sorted(crit, key=lambda c: (c["sampling"], c["innov"], c["rho"], c["n"])):
        out.append(
            f"| {c['sampling']} | {c['years']:g} | {c['n']} | {c['lags']} | {c['innov']} | {c['rho']:.2f} | {c['c_5%']:.3f} | {c['c_bar']:.3f} |"
        )
    out += ["", "## 4. Whole-percent monthly rounding (years multiplier)", "",
            "| annual SD or tracking error | (a) one side rounded | (b) both sides rounded |", "|---:|---:|---:|"]  # fmt: skip
    for sd in (2, 5, 10, 20, 60):
        out.append(
            f"| {sd}% | {rounding_multiplier(sd, 1):.3f} | {rounding_multiplier(sd, 2):.3f} |"
        )
    out += ["", "## 5. Public record", "", f"Last published run marked {rec['last_marked_on']}; {rec['commits']} daily-run commits.", "",
            "| book | yardstick (b) | first published | scoreboard since | years so far |", "|---|---|---|---|---:|"]  # fmt: skip
    for b, y in BOOKS.items():
        bk = rec["books"][b]
        ys = f"{bk['years_so_far']:.3f}" + (" (own-vol record 0)" if b == "own_vol_70" else "")
        out.append(
            f"| {b} | {y or '-'} | {bk['first_published']} | {bk['scoreboard_since']} | {ys} |"
        )
    for side in ("a", "b"):
        s = rec[side]
        out += ["", f"Combined ({side}): {len(s['books'])} books used, dropped {s['dropped'] or 'none'}; mean pairwise correlation "
                f"{s['c_bar']:.2f} (fewest common days {s['common_days_min']}); K_eff {k_eff(len(s['books']), s['c_bar']):.2f} "
                f"(c_bar -0.2: {k_eff(len(s['books']), max(s['c_bar'] - 0.2, -1 / (len(s['books']) - 1) + 1e-9)):.2f}, "
                f"+0.2: {k_eff(len(s['books']), min(s['c_bar'] + 0.2, 1.0)):.2f}); participation ratio {s['participation_ratio']:.2f}; "
                f"all in cash so far (left out): {', '.join(s.get('all_cash', rec['a'].get('all_cash', []))) or 'none'}; "
                f"with them kept, mean correlation {s.get('c_bar_with_all_cash', float('nan')):.2f}."]  # fmt: skip
    return "\n".join(out) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(v, "1")
    res: dict[str, Any] = json.loads(OUT_JSON.read_text()) if OUT_JSON.exists() else {}
    cmd = argv[0] if argv else ""
    if cmd == "crit":
        res["crit"] = run_crit()
        res["years"] = table(res["crit"])
    elif cmd == "record":
        res["record"] = run_record()
    elif cmd == "report":
        OUT_MD.write_text(report_md(res))
        return
    else:
        raise SystemExit(__doc__)
    OUT_JSON.write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
