"""tax-wedge-xc-1 step 1: dose-side coverage, revisions, N_eff and analytic power (no return read).

Reads the eight cached editions of the Tax Foundation's corporate tax rate dataset
(`<cache>/tax-wedge-xc-1/2026-12-09/raw/<edition>/rates_final.csv`, CC BY-NC 4.0, never committed)
and, from the JKP country market file, only `location`, `date`, `freq`, `n_stocks` and whether
`ret` is present (the return value itself is never parsed). Prints statistics only: no rate row
and no return is printed or written. Card: `research/cards/tax-wedge-xc-1.md`.

    uv run python -I research/lib/p8audit.py research/lib/taxwedgexc1_step1.py
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import math
import sys
import zipfile
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from snaps import DW3_JKP_PIN  # noqa: E402
from turnoverxc1_fetch import cache_root  # noqa: E402
from turnoverxc1_step1 import n_eff, power, z_bar  # noqa: E402

Panel = dict[str, dict[int, float]]  # market (ISO3, upper case) -> year -> value
Cov = dict[str, dict[int, tuple[int, int]]]  # market -> year -> (months with ret, months n>=10)

EDITIONS = (2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026)
# Year each edition became public (the 2025 edition's branch tip is dated 2026-01-02).
PUBLIC = {e: e for e in EDITIONS} | {2025: 2026}
BACKFILL_LAST = 2018  # data years <= this come first from the 2019 compilation (law in force)
FIRST_R, LAST_R = 1984, 2024  # return years (2025 lies in the held-out window)
TOUCHED = range(2003, 2019)  # return years seen by Wang and Macy (2002-2017 dose years + 1)
MECHANISMS = 151  # if counted new
MIN_STOCKS = 10
JKP_FILE = "all_countries_mkt_monthly_vw_cap.zip"
# step 1b (card amendment 1)
DK_LAGS = 2
SIM_DRAWS = 2000
SIM_IRS = (0.0, 0.15, 0.30)
SIM_SEEDS = {"central": 131001, "iid": 131002}
# card amendment 2: pooled per-year portfolio IR; per-row IR = pooled / K_POOL
K_POOL = 7.65  # step 1b central, per-row IR 0.30: mean t / sqrt(25) = 2.294 -> 2.294 / 0.30
POOLED_IRS = (0.15, 0.30)
POOLED_SEED_OFFSET = 1000
# post hoc shown cell: k from the direct portfolio IR of the central per-row 0.30 check (1.148)
K_POOL_DIRECT = 1.148 / 0.30
NULL_DRAWS, NULL_SEED = 20000, 133001  # the design's own simulated null critical value


# --- readers ---


def parse_rates(text: str) -> tuple[dict[str, dict[int, float]], int, int]:
    """Wide edition CSV -> panel. Returns (panel, duplicate-year cells that disagree, cells that
    are not a number).

    Year columns are four-digit names; a duplicated year column (the 2019 edition has "1996.1")
    is read as the same year: the first non-missing value wins, disagreements are counted.
    Missing cells ("NA", ".", "-", "") are skipped.
    """
    rdr = csv.reader(io.StringIO(text))
    head = next(rdr)
    iso = head.index("iso_3")
    cols = [(i, int(h.split(".")[0])) for i, h in enumerate(head) if h[:4].isdigit()]
    out: dict[str, dict[int, float]] = defaultdict(dict)
    clash = bad = 0
    for row in rdr:
        m = row[iso].strip().upper()
        if len(m) != 3:
            continue
        for i, y in cols:
            v = row[i].strip() if i < len(row) else ""
            if v in ("", ".", "NA", "NaN", "-"):
                continue
            try:
                x = float(v)
            except ValueError:  # e.g. a mid-year change written as two rates: skipped, counted
                bad += 1
                continue
            if y in out[m]:
                clash += abs(out[m][y] - x) > 1e-9
                continue
            out[m][y] = x
    return dict(out), clash, bad


def read_editions(base: Path) -> tuple[dict[int, Panel], int, dict[int, int]]:
    eds: dict[int, Panel] = {}
    clash = 0
    bad: dict[int, int] = {}
    for e in EDITIONS:
        text = (base / "raw" / str(e) / "rates_final.csv").read_text(encoding="utf-8")
        p, c, b = parse_rates(text)
        eds[e] = p
        clash += c
        bad[e] = b
    return eds, clash, bad


def jkp_coverage(lines: Iterable[Mapping[str, str]]) -> Cov:
    """Market -> year -> (months with a return present, months with n_stocks >= 10 and a return)."""
    cnt: dict[str, dict[int, list[int]]] = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in lines:
        if r.get("freq") != "monthly" or not r.get("ret"):
            continue
        c = cnt[r["location"].upper()][int(r["date"][:4])]
        c[0] += 1
        with contextlib.suppress(ValueError):
            c[1] += float(r.get("n_stocks") or 0) >= MIN_STOCKS
    return {m: {y: (a, b) for y, (a, b) in ys.items()} for m, ys in cnt.items()}


# --- as-known ---


def first_edition(eds: Mapping[int, Panel]) -> dict[tuple[str, int], int]:
    out: dict[tuple[str, int], int] = {}
    for e in sorted(eds):
        for m, s in eds[e].items():
            for y in s:
                out.setdefault((m, y), e)
    return out


def return_year(t: int, ed: int) -> int:
    """R for dose year t first held by edition ed (card: as-known dating)."""
    if t <= BACKFILL_LAST:
        return t + 1
    return max(t, PUBLIC[ed]) + 1


def doses(eds: Mapping[int, Panel], first: Mapping[tuple[str, int], int], lag: int) -> Panel:
    """m -> R -> raw dose CIT(t) - CIT(t - lag), both from edition F(m, t); one row per (m, R),
    the later t kept when two dose years map to one R."""
    out: dict[str, dict[int, tuple[int, float]]] = defaultdict(dict)
    for (m, t), ed in first.items():
        s = eds[ed][m]
        if t - lag not in s:
            continue
        r = return_year(t, ed)
        prev = out[m].get(r)
        if prev is None or t > prev[0]:
            out[m][r] = (t, s[t] - s[t - lag])
    return {m: {r: v for r, (_, v) in d.items()} for m, d in out.items()}


def full_year(cov: Cov, m: str, y: int, need_stocks: bool) -> bool:
    a, b = cov.get(m, {}).get(y, (0, 0))
    return (b if need_stocks else a) == 12


def gate_panel(d: Panel, cov: Cov, years: Iterable[int] | None = None) -> Panel:
    """Rows with the dose, 12 returns (n >= 10) in R and 12 returns in t and t - 1 (controls).

    t is taken as R - 1 (the rule for every row with R = t + 1; later first prints shift R only
    forward, and the controls then use the two years before R, still known)."""
    keep = set(years) if years is not None else None
    out: Panel = {}
    for m, s in d.items():
        rows = {
            r: v
            for r, v in s.items()
            if FIRST_R <= r <= LAST_R
            and (keep is None or r in keep)
            and full_year(cov, m, r, True)
            and full_year(cov, m, r - 1, False)
            and full_year(cov, m, r - 2, False)
        }
        if rows:
            out[m] = rows
    return out


def demean_by_year(d: Panel) -> Panel:
    by: dict[int, list[float]] = defaultdict(list)
    for s in d.values():
        for y, v in s.items():
            by[y].append(v)
    mu = {y: sum(v) / len(v) for y, v in by.items()}
    return {m: {y: v - mu[y] for y, v in s.items()} for m, s in d.items()}


def revisions(eds: Mapping[int, Panel]) -> dict[str, float]:
    """Compare each (m, t) in its first edition with the 2026 edition and with the next edition."""
    first = first_edition(eds)
    last = eds[max(eds)]
    n = diff = big = 0
    late = late_n = 0
    for (m, t), e in first.items():
        if t >= 2019:
            late_n += 1
            late += e > t
        if e == max(eds) or t not in last.get(m, {}):
            continue
        n += 1
        dv = abs(eds[e][m][t] - last[m][t])
        diff += dv > 1e-9
        big += dv > 1.0
    step_n = step_diff = 0
    es = sorted(eds)
    for a, b in zip(es, es[1:], strict=False):
        for m, s in eds[a].items():
            for y, v in s.items():
                w = eds[b].get(m, {}).get(y)
                if w is None:
                    continue
                step_n += 1
                step_diff += abs(v - w) > 1e-9
    return {
        "pairs_first_vs_2026": n,
        "differ": diff,
        "differ_over_1pp": big,
        "data_years_2019plus": late_n,
        "first_published_after_own_year": late,
        "consecutive_pairs": step_n,
        "consecutive_differ": step_diff,
    }


def zero_share(d: Panel) -> float:
    vals = [v for s in d.values() for v in s.values()]
    return sum(abs(v) < 1e-9 for v in vals) / len(vals) if vals else float("nan")


def summary(raw: Panel, z: float) -> dict[str, float]:
    ne = n_eff(demean_by_year(raw))
    out = dict(ne)
    out["zero_change_share"] = zero_share(raw)
    out["markets_any_change"] = sum(any(abs(v) > 1e-9 for v in s.values()) for s in raw.values())
    for ir in (0.15, 0.30, 0.50):
        out[f"P_{ir:.2f}"] = power(ir, ne["n_eff"], z)
    return out


# --- run ---


def _jkp_lines(root: Path) -> Iterable[dict[str, str]]:  # pragma: no cover - needs the cache
    with zipfile.ZipFile(root / DW3_JKP_PIN / JKP_FILE) as zf, zf.open(zf.namelist()[0]) as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
            yield {k: row[k] for k in ("location", "date", "freq", "n_stocks", "ret")}


def main() -> None:  # pragma: no cover - needs the cache
    root = cache_root()
    base = root / "tax-wedge-xc-1" / "2026-12-09"
    eds, clash, bad = read_editions(base)
    first = first_edition(eds)
    cov = jkp_coverage(_jkp_lines(root))
    z = z_bar(MECHANISMS)
    res: dict[str, object] = {"z": z, "duplicate_year_cells_disagree": clash}
    res["non_numeric_cells_skipped"] = bad
    res["editions"] = {
        e: {
            "markets": len(p),
            "values": sum(len(s) for s in p.values()),
            "first_year": min(y for s in p.values() for y in s),
            "last_year": max(y for s in p.values() for y in s),
            "max_value": max(v for s in p.values() for v in s.values()),
        }
        for e, p in eds.items()
    }
    res["revisions"] = revisions(eds)
    untouched = [r for r in range(FIRST_R, LAST_R + 1) if r not in TOUCHED]
    for lag in (3, 1, 5):
        d = doses(eds, first, lag)
        whole = gate_panel(d, cov)
        rows_by_r: dict[int, int] = defaultdict(int)
        for s in whole.values():
            for r in s:
                rows_by_r[r] += 1
        res[f"lag{lag}"] = {
            "dose_markets_any": len(d),
            "jkp_markets": len(cov),
            "whole": summary(whole, z),
            "untouched": summary(gate_panel(d, cov, untouched), z),
            "touched": summary(gate_panel(d, cov, TOUCHED), z),
            "rows_per_return_year": dict(sorted(rows_by_r.items())),
        }
    print(json.dumps(res, indent=1, default=str))


# --- step 1b: simulated power of TW1's actual statistic (no return read) ---


def zscore(xs: Sequence[float]) -> np.ndarray:
    a = np.asarray(xs, dtype=float)
    return (a - a.mean()) / a.std()


def gate_arrays(g: Panel) -> tuple[list[str], list[int], np.ndarray]:
    """(market, return year, z-scored dose) of the gate panel, same-year mean removed first."""
    dm = demean_by_year(g)
    keys = sorted((m, r) for m, s in dm.items() for r in s)
    return [m for m, _ in keys], [r for _, r in keys], zscore([dm[m][r] for m, r in keys])


def sim_dk(
    market: Sequence[str],
    year: Sequence[int],
    zd: np.ndarray,
    ir: float,
    draws: int,
    seed: int,
    noise: str = "central",
    lags: int = DK_LAGS,
    pool: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """(b, DK t) of the dose in `draws` synthetic outcomes y = b0 z(d) + e, b0 = ir x SD of the
    two-way-projected noise; regressors z(d), r0, r1 (synthetic draws of the noise model for
    years R - 1 and R - 2); exact country and year projection; DK t by calendar year (TW1)."""
    from gatepower import dk_fit
    from policyratexc1 import resid, twoway_basis

    rng = np.random.default_rng(seed)
    mi = np.unique(np.asarray(market), return_inverse=True)[1]
    yr = np.asarray(year, dtype=int)
    yi = yr - yr.min() + 2  # indices 0 and 1: the two years before the first return year
    n_m, n_y = int(mi.max()) + 1, int(yi.max()) + 1
    q = twoway_basis(list(zip(market, year, strict=True)))
    t_scale = math.sqrt(5.0 / 3.0)

    def draw_noise(f: np.ndarray, sc: np.ndarray, beta: np.ndarray, idx: np.ndarray) -> np.ndarray:
        if noise == "iid":
            return rng.standard_normal(len(zd))
        u = rng.standard_t(5, size=len(zd)) / t_scale
        out: np.ndarray = sc[mi] * (beta[mi] * f[idx] + u)
        return out

    bs, ts = np.empty(draws), np.empty(draws)
    for k in range(draws):
        beta = rng.normal(1.0, 0.5, n_m)
        sc = np.exp(rng.normal(0.0, 0.4, n_m))
        f = rng.standard_normal(n_y)
        e = draw_noise(f, sc, beta, yi)
        r0 = draw_noise(f, sc, beta, yi - 1)
        r1 = draw_noise(f, sc, beta, yi - 2)
        b0 = ir * float(resid(q, e)[:, 0].std())
        y = b0 * zd + e
        z = resid(q, np.column_stack([y, zd, r0, r1]))
        bs[k], ts[k] = dk_fit(z[:, 1:], z[:, 0], yr, lags, 0)
        if pool is not None:
            pool[k] = pooled_ir(z[:, 1], z[:, 2:], z[:, 0], yr)
    return bs, ts


def pooled_ir(xd: np.ndarray, ctrl: np.ndarray, y: np.ndarray, year: np.ndarray) -> float:
    """Per-year information ratio of the dose portfolio (card amendment 2): the projected dose,
    with the controls partialled out, times the projected outcome, summed within each return
    year; mean over SD (ddof 1) across the years that have rows."""
    coef = np.linalg.lstsq(ctrl, xd, rcond=None)[0]
    w = xd - ctrl @ coef
    ys, inv = np.unique(year, return_inverse=True)
    port = np.zeros(len(ys))
    np.add.at(port, inv, w * y)
    sd = float(port.std(ddof=1))
    return float(port.mean()) / sd if sd > 0 else math.nan


def step1b() -> None:  # pragma: no cover - needs the cache
    root = cache_root()
    eds, _, _ = read_editions(root / "tax-wedge-xc-1" / "2026-12-09")
    cov = jkp_coverage(_jkp_lines(root))
    untouched = [r for r in range(FIRST_R, LAST_R + 1) if r not in TOUCHED]
    g = gate_panel(doses(eds, first_edition(eds), 3), cov, untouched)
    mk, yr, zd = gate_arrays(g)
    z = z_bar(MECHANISMS)
    ys = sorted(set(yr))
    print(
        f"step 1b: {len(mk)} rows, {len(set(mk))} markets, {len(ys)} return years "
        f"{ys[0]}-{ys[-1]}; z {z:.3f}; DK lags {DK_LAGS}; {SIM_DRAWS} draws per cell"
    )
    print(
        "noise | IR | P(b>0, t>=z) | P(t>=z) | P(t>=2) | P(|t|>=1.96) | mean t | SD t"
        " | mean t/sqrt(years)"
    )
    for noise, seed in SIM_SEEDS.items():
        for ir in SIM_IRS:
            b, t = sim_dk(mk, yr, zd, ir, SIM_DRAWS, seed + int(round(ir * 100)), noise)
            print(
                f"{noise} | {ir:.2f} | {float(np.mean((b > 0) & (t >= z))):.4f} | "
                f"{float(np.mean(t >= z)):.4f} | {float(np.mean(t >= 2)):.4f} | "
                f"{float(np.mean(np.abs(t) >= 1.96)):.4f} | {float(t.mean()):.3f} | "
                f"{float(t.std()):.3f} | {float(t.mean()) / math.sqrt(len(ys)):.3f}",
                flush=True,
            )
    print("guard: the central row at IR 0.30, P(b>0, t>=z) >= 0.70 (card amendment 1)")


def step1b_pooled() -> None:  # pragma: no cover - needs the cache
    root = cache_root()
    eds, _, _ = read_editions(root / "tax-wedge-xc-1" / "2026-12-09")
    cov = jkp_coverage(_jkp_lines(root))
    untouched = [r for r in range(FIRST_R, LAST_R + 1) if r not in TOUCHED]
    mk, yr, zd = gate_arrays(gate_panel(doses(eds, first_edition(eds), 3), cov, untouched))
    z = z_bar(MECHANISMS)
    print(
        f"step 1b pooled scale: {len(mk)} rows; z {z:.3f}; K {K_POOL}; {SIM_DRAWS} draws per cell"
    )
    t0 = sim_dk(mk, yr, zd, 0.0, # post hoc shown cell: k from the direct portfolio IR of the central per-row 0.30 check (1.148)
K_POOL_DIRECT = 1.148 / 0.30
NULL_DRAWS, NULL_SEED)[1]
    lvl = 1 - 0.10 / MECHANISMS
    crit = float(np.quantile(t0, lvl))
    print(
        f"null (central, {NULL_DRAWS} draws, seed {NULL_SEED}): SD t {float(t0.std()):.3f}; "
        f"share t >= z {float(np.mean(t0 >= z)):.4f}; "
        f"quantiles 0.95 {float(np.quantile(t0, 0.95)):.3f}"
        f", 0.99 {float(np.quantile(t0, 0.99)):.3f}, {lvl:.6f} {crit:.3f}"
    )
    print(
        "noise | pooled IR | per-row IR | P(b>0, t>=z) | P(t>=sim crit) | P(t>=2) | mean t | SD t"
        " | mean direct IR_pool"
    )
    for noise, seed in SIM_SEEDS.items():
        for ir_p in POOLED_IRS:
            pool = np.empty(SIM_DRAWS)
            sd = seed + POOLED_SEED_OFFSET + int(round(ir_p * 100))
            b, t = sim_dk(mk, yr, zd, ir_p / K_POOL, SIM_DRAWS, sd, noise, pool=pool)
            print(
                f"{noise} | {ir_p:.2f} | {ir_p / K_POOL:.4f} | "
                f"{float(np.mean((b > 0) & (t >= z))):.4f} | {float(np.mean(t >= crit)):.4f} | "
                f"{float(np.mean(t >= 2)):.4f} | "
                f"{float(t.mean()):.3f} | {float(t.std()):.3f} | {float(np.nanmean(pool)):.3f}",
                flush=True,
            )
        pool = np.empty(SIM_DRAWS)
        b, t = sim_dk(mk, yr, zd, 0.30, SIM_DRAWS, seed + 30, noise, pool=pool)
        print(
            f"{noise} | check: per-row IR 0.30 | mean direct IR_pool {float(np.nanmean(pool)):.3f}"
        )
    print("guard: central row at pooled IR 0.30, P(b>0, t>=z) >= 0.70 (card amendment 2)")


def step1b_direct() -> None:  # pragma: no cover - needs the cache
    """Shown only, post hoc: pooled targets converted with the direct-portfolio k."""
    root = cache_root()
    eds, _, _ = read_editions(root / "tax-wedge-xc-1" / "2026-12-09")
    cov = jkp_coverage(_jkp_lines(root))
    untouched = [r for r in range(FIRST_R, LAST_R + 1) if r not in TOUCHED]
    mk, yr, zd = gate_arrays(gate_panel(doses(eds, first_edition(eds), 3), cov, untouched))
    z = z_bar(MECHANISMS)
    print(f"direct k {K_POOL_DIRECT:.3f}; z {z:.3f}; {SIM_DRAWS} draws per cell")
    for noise, seed in SIM_SEEDS.items():
        for ir_p in POOLED_IRS:
            pool = np.empty(SIM_DRAWS)
            sd = seed + 2 * POOLED_SEED_OFFSET + int(round(ir_p * 100))
            b, t = sim_dk(mk, yr, zd, ir_p / K_POOL_DIRECT, SIM_DRAWS, sd, noise, pool=pool)
            print(
                f"{noise} | {ir_p:.2f} | {ir_p / K_POOL_DIRECT:.4f} | "
                f"{float(np.mean((b > 0) & (t >= z))):.4f} | {float(np.mean(t >= 4.812)):.4f} | "
                f"{float(np.mean(t >= 2)):.4f} | {float(t.mean()):.3f} | {float(t.std()):.3f} | "
                f"{float(np.nanmean(pool)):.3f}",
                flush=True,
            )


if __name__ == "__main__":  # pragma: no cover
    {
        "step1": main,
        "step1b": step1b,
        "step1b_pooled": step1b_pooled,
        "step1b_direct": step1b_direct,
    }[
        sys.argv[1] if len(sys.argv) > 1 else "step1"
    ]()
