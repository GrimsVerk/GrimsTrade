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
import sys
import zipfile
from collections import defaultdict
from collections.abc import Iterable, Mapping
from pathlib import Path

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


if __name__ == "__main__":  # pragma: no cover
    main()
