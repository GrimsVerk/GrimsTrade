# ruff: noqa: E501  (long table rows)
"""Lane longpanel-data-2: structure, coverage and pooled-IR power of three long open panels.

Step 1 only (no card): counts, coverage and dose-only properties. NO return, price change or other
outcome statistic is computed or printed, and no price value is printed. Sources (ruled OPEN by the
CoS on 2026-12-09; files never committed):

- sovereign: Meyer, Reinhart and Trebesch (2022), "Sovereign Bonds since Waterloo", QJE 137(3);
  replication deposit Harvard Dataverse doi:10.7910/DVN/RTCS2B v1.1 (CC0 1.0), archival zip.
- fourcentury: Harvey, Kellard, Madsen and Wohar (2010), "The Prebisch-Singer Hypothesis: Four
  Centuries of Evidence", REStat 92(2); Harvard Dataverse doi:10.7910/DVN/R3PF2F v3.0 (CC0 1.0).
- jacks: Jacks (2019), "From Boom to Bust: A Typology of Real Commodity Prices in the Long Run",
  Cliometrica 13(2); author's file Real-commodity-prices-1850-2025.xlsx ("freely provided to all
  comers", citation asked).

The downloads stay where the CoS put them (read only). Archives are unpacked by `zipfile` (member
names checked, no path outside the target) into NEW empty folders under
`<cache root>/longpanel-data-2/<date>/`; the deposits' .do and .gp programs are never run.

    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py unpack <date>
    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py manifest <date>
    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py readme <date>
    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py structure <date>
    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py power <date>
    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py direct <date>
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
import tomllib
import zipfile
from collections.abc import Sequence
from pathlib import Path
from statistics import NormalDist
from typing import Any
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "research" / "results"
LANE = "longpanel-data-2"
ND = NormalDist()
MECHANISMS = 150  # research/gate-null.md on main 159bdf9b (count checked by the lane)
Z = ND.inv_cdf(1 - 0.10 / MECHANISMS)  # 3.209

# inputs, relative to the cache root (where the CoS's browser downloads landed)
INPUTS = {
    "sovereign": "manual-2026-12-09/p20/dataverse_files-RTCS2B-v1.1-archival.zip",
    "fourcentury": "manual-2026-12-09/p22/dataverse_files-R3PF2F-v3.0.zip",
    "jacks": "manual-2026-12-09/p21/Real-commodity-prices-1850-2025.xlsx",
}
ARCHIVES = ("sovereign", "fourcentury")
PROGRAMS = (".do", ".gp")  # never run; unpacked only because the zip holds them


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


def lane_dir(date: str) -> Path:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise ValueError(f"date must be YYYY-MM-DD, got {date!r}")
    return cache_root() / LANE / date


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------ unpack, manifest


def safe_members(z: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    """Plain file members only; refuse absolute names, '..', links and folders."""
    out = []
    for info in z.infolist():
        name = info.filename
        if info.is_dir():
            continue
        if name.startswith(("/", "\\")) or ".." in Path(name).parts or "/" in name or "\\" in name:
            raise ValueError(f"unsafe member name {name!r}")
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise ValueError(f"symlink member {name!r}")
        out.append(info)
    return out


def unpack(date: str) -> None:
    root = cache_root()
    for name in ARCHIVES:
        target = lane_dir(date) / name
        if target.exists():
            raise FileExistsError(f"{target} exists: unpack only into a new folder")
        target.mkdir(parents=True)
        with zipfile.ZipFile(root / INPUTS[name]) as z:
            for info in safe_members(z):
                dest = target / info.filename
                with z.open(info) as src, dest.open("xb") as out:
                    out.write(src.read())
        print(f"{name}: unpacked into {target.relative_to(root)}")


def manifest(date: str) -> None:
    root = cache_root()
    lines = []
    for name, rel in INPUTS.items():
        p = root / rel
        lines.append(f"{sha256(p)}  {rel}  ({p.stat().st_size} bytes; input, read only, {name})")
    d = lane_dir(date)
    for p in sorted(x for x in d.rglob("*") if x.is_file() and x.name != "MANIFEST.sha256"):
        lines.append(f"{sha256(p)}  {p.relative_to(root)}  ({p.stat().st_size} bytes)")
    (d / "MANIFEST.sha256").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


# ------------------------------------------------------------------ readmes


def docx_text(path: Path) -> str:
    """Paragraph text of a .docx (stdlib zip + XML; no macro or embedded object is touched)."""
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paras = []
    for p in root.iter(f"{w}p"):
        t = "".join(x.text or "" for x in p.iter(f"{w}t"))
        if t.strip():
            paras.append(t)
    return "\n".join(paras)


def readme(date: str) -> None:
    d = lane_dir(date)
    print("=== sovereign _Readme.docx ===")
    print(docx_text(d / "sovereign" / "_Readme.docx"))
    print("=== fourcentury readme_4.txt ===")
    print((d / "fourcentury" / "readme_4.txt").read_text(errors="replace"))


# ------------------------------------------------------------------ structure (counts only)

# SOV_FILE and the "EMBIGsource" column below are the open CC0 deposit's own file and column names
# (they carry a paid sovereign-bond index's product name); kept only because the code must match
# the deposit. Our own key "embig" / "embig_rows" echoes that column. Public text says "a paid
# sovereign-bond index" (generic wording for paid vendors).
SOV_FILE = "returns_prices_1820_2016_withoutEMBIG.tab"
ERAS = ((1815, 1869), (1870, 1913), (1914, 1945), (1946, 1980), (1981, 1994), (1995, 2016))
P1_SPAN = (1870, 1926)  # P1's sovereign pool in p1-bonds-1 (record: 1870-1926)
WINDOWS = {"1815-1868": (1815, 1868), "1870-1926 (P1 years)": (1870, 1926),
           "1927-1980": (1927, 1980), "1930-1980": (1930, 1980), "1981-1994": (1981, 1994),
           "outside P1 (1815-1868 + 1927-1994)": (0, 0)}  # fmt: skip


def _num(x: str | None) -> float | None:
    if x is None:
        return None
    x = x.strip().strip('"')
    if x in ("", "NA", "."):
        return None
    try:
        return float(x)
    except ValueError:
        return None


def in_window(y: int, w: tuple[int, int]) -> bool:
    if w == (0, 0):
        return 1815 <= y <= 1868 or 1927 <= y <= 1994
    return w[0] <= y <= w[1]


def sovereign_rows(path: Path) -> list[dict[str, Any]]:
    """The fields the counts need: country, bond, year, month, priced (bool), currency, default
    flags. Price values are tested for presence only and never kept."""
    out = []
    with path.open(newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            y, m = _num(r["y"]), _num(r["m"])
            if y is None or m is None:
                continue
            out.append({"c": r["code"].strip('"') or r["country"].strip('"'), "b": r["bond_ID"].strip('"'),
                        "y": int(y), "m": int(m), "priced": _num(r["price"]) is not None,
                        "ret": _num(r["return_nom"]) is not None, "cur": r["currency"].strip('"'),
                        "dc": _num(r["default_country"]) == 1, "db": _num(r["default_bond"]) == 1,
                        "embig": _num(r["EMBIGsource"]) == 1})  # fmt: skip
    return out


def sovereign_structure(date: str) -> dict[str, Any]:
    d = lane_dir(date) / "sovereign"
    rows = sovereign_rows(d / SOV_FILE)
    priced = [r for r in rows if r["priced"]]
    res: dict[str, Any] = {"rows": len(rows), "priced_rows": len(priced),
                           "return_rows": sum(r["ret"] for r in rows),
                           "bonds": len({r["b"] for r in rows}), "countries": len({r["c"] for r in rows}),
                           "priced_years": [min(r["y"] for r in priced), max(r["y"] for r in priced)],
                           "embig_rows": sum(r["embig"] for r in rows),
                           "currencies": sorted({r["cur"] for r in rows})}  # fmt: skip
    years = sorted({r["y"] for r in priced})
    res["years_without_price"] = [y for y in range(years[0], years[-1] + 1) if y not in set(years)]
    # per country-month: number of priced bonds
    cm: dict[tuple[str, int], int] = {}
    for r in priced:
        k = (r["c"], r["y"] * 12 + r["m"] - 1)
        cm[k] = cm.get(k, 0) + 1
    month_countries: dict[int, int] = {}
    for _c, t in cm:
        month_countries[t] = month_countries.get(t, 0) + 1
    eras = []
    for lo, hi in ERAS:
        sel = [r for r in priced if lo <= r["y"] <= hi]
        cur: dict[str, int] = {}
        for r in sel:
            cur[r["cur"]] = cur.get(r["cur"], 0) + 1
        eras.append({"era": f"{lo}-{hi}", "countries": len({r["c"] for r in sel}),
                     "bond_months": len(sel), "bonds": len({r["b"] for r in sel}), "by_currency": cur})  # fmt: skip
    res["eras"] = eras
    wins = []
    for name, w in WINDOWS.items():
        cms = [(c, t) for (c, t) in cm if in_window(t // 12, w)]
        months = sorted({t for (_c, t) in cms})
        wins.append({"window": name, "country_months_1plus": len(cms),
                     "country_months_3plus": sum(1 for k in cms if cm[k] >= 3),
                     "countries": len({c for (c, _t) in cms}), "months": len(months),
                     "years_with_any": len({t // 12 for t in months}),
                     "months_5plus_countries": sum(1 for t in months if month_countries[t] >= 5),
                     "months_10plus_countries": sum(1 for t in months if month_countries[t] >= 10),
                     "median_countries_per_month": float(sorted(month_countries[t] for t in months)[len(months) // 2]) if months else 0.0})  # fmt: skip
    res["windows"] = wins
    # default dose (not an outcome): starts of country default spells, by window
    flag: dict[tuple[str, int], bool] = {}
    for r in rows:
        k = (r["c"], r["y"] * 12 + r["m"] - 1)
        flag[k] = flag.get(k, False) or r["dc"]
    starts = []
    for (c, t), f in flag.items():
        if f and not flag.get((c, t - 1), False) and (c, t - 1) in flag:
            starts.append((c, t))
    res["default_starts"] = {
        name: sum(1 for (_c, t) in starts if in_window(t // 12, w)) for name, w in WINDOWS.items()
    }
    res["default_bond_months"] = sum(r["db"] for r in rows)
    hc = list(csv.DictReader((d / "haircuts_final_sample.tab").open(newline=""), delimiter="\t"))
    yrs = [int(v) for v in (_num(h["year_combined_deal"]) for h in hc) if v is not None]
    res["restructurings_final"] = {
        "n": len(hc),
        "by_window": {name: sum(1 for y in yrs if in_window(y, w)) for name, w in WINDOWS.items()},
    }
    oth = list(
        csv.DictReader(
            (d / "other_asset_classes_returnsWithoutProprietaryData.tab").open(newline=""),
            delimiter="\t",
        )
    )
    res["other_assets"] = {}
    for col in ("ryrealDomBonds", "ryDomBonds", "ryDomEquity", "ryrealDomEquity"):
        ys = [int(_num(o["y"]) or 0) for o in oth if _num(o[col]) is not None]
        res["other_assets"][col] = [len(ys), min(ys) if ys else None, max(ys) if ys else None]
    return res


def series_cover(years: Sequence[int], cols: dict[str, Sequence[float | None]]) -> dict[str, Any]:
    """Per series: first and last year with a value, years with a value, interior gap years.
    A value counts as present when it is a positive number (the four-century file codes missing
    years as zeros). Values are tested for presence only."""
    per = {}
    for name, v in cols.items():
        ok = [y for y, x in zip(years, v, strict=True) if x is not None and x > 0]
        per[name] = (
            {"first": ok[0], "last": ok[-1], "n": len(ok), "gaps": (ok[-1] - ok[0] + 1) - len(ok)}
            if ok
            else None
        )
    count = {
        y: sum(1 for v in cols.values() if (x := v[i]) is not None and x > 0)
        for i, y in enumerate(years)
    }
    thr = {}
    for k in (1, 5, 10, 15, 20, 30):
        ys = [y for y, n in count.items() if n >= k]
        thr[k] = [len(ys), ys[0], ys[-1]] if ys else [0, None, None]
    return {"series": per, "years_with_k_series": thr}


def fourcentury_grid(date: str) -> tuple[list[int], dict[str, list[float | None]]]:
    d = lane_dir(date) / "fourcentury"
    names = [ln.strip() for ln in (d / "readme_4.txt").read_text().splitlines()]
    i0 = names.index("ALUMINUM")
    names = names[i0 : i0 + 25]
    lines = [ln.split() for ln in (d / "data2.txt").read_text().splitlines() if ln.strip()]
    years = [1650 + i for i in range(len(lines))]
    cols = {n: [float(row[j]) for row in lines] for j, n in enumerate(names)}
    return years, cols


def jacks_grid(sheet: str = "Commodities") -> tuple[list[int], dict[str, list[float | None]]]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from datawide2 import read_xlsx_rows

    rows = read_xlsx_rows(cache_root() / INPUTS["jacks"], sheet)
    hdr_i = next(i for i, r in enumerate(rows) if r and r[0] == "year")
    hdr = rows[hdr_i]
    body = [r for r in rows[hdr_i + 1 :] if r and isinstance(r[0], float)]
    years = [int(r[0]) for r in body]
    cols: dict[str, list[float | None]] = {}
    for j in range(1, len(hdr)):
        name = str(hdr[j])
        cols[name] = [(r[j] if j < len(r) and isinstance(r[j], float) else None) for r in body]
    return years, cols


def structure(date: str) -> dict[str, Any]:
    out = {"sovereign": sovereign_structure(date)}
    y4, c4 = fourcentury_grid(date)
    out["fourcentury"] = {"years": [y4[0], y4[-1]], **series_cover(y4, c4)}
    yj, cj = jacks_grid()
    out["jacks"] = {"years": [yj[0], yj[-1]], **series_cover(yj, cj)}
    out["fourcentury"]["repeats"] = repeat_counts(y4, c4)
    out["jacks"]["repeats"] = repeat_counts(yj, cj)
    out["default_dose"] = default_dose(date)
    for sh in ("Indices", "Sub-indices"):
        ys, cs = jacks_grid(sh)
        out["jacks_" + sh.lower()] = {"years": [ys[0], ys[-1]], **series_cover(ys, cs)}
    return out


def repeat_counts(years: list[int], cols: dict[str, list[float | None]]) -> dict[str, int]:
    """Data-quality count per series: years whose value equals the previous year's exactly (a sign
    of filled or interpolated stretches). A count of ties only: no change is measured or kept."""
    out = {}
    for name, v in cols.items():
        out[name] = sum(
            1
            for a, b in zip(v[:-1], v[1:], strict=True)
            if a is not None and b is not None and a > 0 and a == b
        )
    return out


def default_dose(date: str) -> dict[str, Any]:
    """A dose-only property set (no price enters): the world count of country default-spell starts
    in the trailing 12 months, monthly 1823-1980, from the deposit's default flags."""
    rows = sovereign_rows(lane_dir(date) / "sovereign" / SOV_FILE)
    flag: dict[tuple[str, int], bool] = {}
    for r in rows:
        k = (r["c"], r["y"] * 12 + r["m"] - 1)
        flag[k] = flag.get(k, False) or r["dc"]
    t0, t1 = 1822 * 12, 1981 * 12
    starts = [0] * (t1 - t0)
    for (c, t), f in flag.items():
        if f and (c, t - 1) in flag and not flag[(c, t - 1)] and t0 <= t < t1:
            starts[t - t0] += 1
    trail = [sum(starts[max(0, i - 11) : i + 1]) for i in range(len(starts))][12:]
    n = len(trail)
    mu = sum(trail) / n
    var = sum((x - mu) ** 2 for x in trail) / n
    acf1 = sum((trail[i] - mu) * (trail[i - 1] - mu) for i in range(1, n)) / (n * var)
    acf12 = sum((trail[i] - mu) * (trail[i - 12] - mu) for i in range(12, n)) / (n * var)
    return {"months": n, "starts": sum(starts), "share_months_nonzero": sum(1 for x in trail if x > 0) / n,
            "max_trailing": max(trail), "acf1": acf1, "acf12": acf12}  # fmt: skip


# ------------------------------------------------------------------ power (dose-free: real coverage mask, synthetic dose)


def analytic_power(ir: float, years: float, z: float = Z) -> float:
    """CoS R1's pooled-scale approximation: P = Phi(IR x sqrt(years) - z), one-period outcomes."""
    return ND.cdf(ir * math.sqrt(years) - z)


def years_for(power: float, ir: float = 0.30, z: float = Z) -> float:
    return ((ND.inv_cdf(power) + z) / ir) ** 2


def load_powercalib1() -> Any:
    """`research/lib/powercalib1.py` as merged on main (#575; the same bytes as the branch blob
    f6abdcf5 the first run loaded from a copy)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import powercalib1

    return powercalib1


def synthetic_dose(mask: Any, rho: float, cg: float, seed: int) -> Any:
    """A synthetic dose on the real coverage mask (T x M, NaN off the mask): sqrt(cg) common AR(1)
    + sqrt(1 - cg) own AR(1), both with per-period autocorrelation rho. ASSUMED properties: the
    real doses of these designs are past price changes, whose persistence and correlation are
    outcome statistics, so they are not measured in step 1."""
    import numpy as np

    rng = np.random.default_rng([seed, *mask.shape])
    tt, mm = mask.shape

    def ar(shape: tuple[int, int]) -> Any:
        e = rng.standard_normal((tt + 50, *shape[1:]))
        x = np.empty_like(e)
        x[0] = e[0]
        for t in range(1, len(e)):
            x[t] = rho * x[t - 1] + math.sqrt(1 - rho * rho) * e[t]
        return x[50:]

    x = math.sqrt(cg) * ar((tt, 1)) + math.sqrt(1 - cg) * ar((tt, mm))
    return np.where(mask, x, np.nan)


def masks(date: str) -> dict[str, tuple[Any, int, int, str]]:
    """Coverage masks (T x M, bool) of the candidate designs: name -> (mask, ppy, lags, note)."""
    import numpy as np

    out: dict[str, tuple[Any, int, int, str]] = {}
    y4, c4 = fourcentury_grid(date)
    g4 = np.array([[x is not None and x > 0 for x in v] for v in c4.values()]).T  # (years, series)

    # outcome year t needs the price at t and t-1 (and the dose's own look-back)
    def cut(grid: Any, years: list[int], lo: int, hi: int, look: int) -> Any:
        idx = [i for i, y in enumerate(years) if lo <= y <= hi]
        ok = grid.copy()
        for k in range(1, look + 1):
            ok[k:] &= grid[:-k]
            ok[:k] = False
        sub = ok[idx]
        return sub[:, sub.any(axis=0)]

    n4 = g4.sum(axis=1)
    first10 = y4[int(np.argmax(n4 >= 10))]
    out["C4-all"] = (
        cut(g4, y4, first10 + 1, 2005, 1),
        1,
        2,
        f"four-century, years with >= 10 series ({first10}) on, 1-year dose",
    )
    out["C4-pre1877"] = (
        cut(g4, y4, first10 + 1, 1876, 1),
        1,
        2,
        "four-century before 1877 (before the futures-era commodity factor samples)",
    )
    out["C4-pre1877-skip"] = (
        cut(g4, y4, first10 + 2, 1876, 2),
        1,
        2,
        "four-century before 1877, dose = change two years back (one-year skip against annual averaging)",
    )
    out["C4-1675-1799-skip"] = (
        cut(g4, y4, first10 + 2, 1799, 2),
        1,
        2,
        "four-century 1675-1799 only, skip dose (lead 3: the leg no published trend sample saw)",
    )
    out["C4-pre1877-5y"] = (
        cut(g4, y4, first10 + 5, 1876, 5),
        1,
        2,
        "four-century before 1877, 5-year look-back dose",
    )
    out["C4-all-5y"] = (
        cut(g4, y4, first10 + 5, 2005, 5),
        1,
        2,
        "four-century, 5-year look-back dose",
    )
    yj, cj = jacks_grid()
    gj = np.array([[x is not None and x > 0 for x in v] for v in cj.values()]).T
    out["CJ-all"] = (
        cut(gj, yj, 1851, 2024, 1),
        1,
        2,
        "1850-2025 file, outcomes 1851-2024 (2025 overlaps the held-out year)",
    )
    out["CJ-5y"] = (cut(gj, yj, 1855, 2024, 5), 1, 2, "1850-2025 file, 5-year look-back dose")
    rows = sovereign_rows(lane_dir(date) / "sovereign" / SOV_FILE)
    cs = sorted({r["c"] for r in rows if r["priced"]})
    ci = {c: i for i, c in enumerate(cs)}
    t0 = 1822 * 12
    g = np.zeros((1981 * 12 - t0, len(cs)), dtype=bool)
    for r in rows:
        if r["priced"]:
            g[r["y"] * 12 + r["m"] - 1 - t0, ci[r["c"]]] = True
    ok = g.copy()
    ok[1:] &= g[:-1]  # a one-month outcome needs this month's and last month's price
    ok[0] = False
    yrs = np.arange(g.shape[0]) // 12 + 1822
    keep_all = ok.any(axis=1)
    out["S-all"] = (
        ok[keep_all],
        12,
        12,
        "sovereign panel 1822-1980, country has a priced bond this and last month",
    )
    outside = keep_all & (((yrs >= 1822) & (yrs <= 1868)) | ((yrs >= 1930) & (yrs <= 1980)))
    sub = ok[outside]
    out["S-outsideP1"] = (
        sub[:, sub.any(axis=0)],
        12,
        12,
        "sovereign, outside the P1-source years (1822-1868 and 1930-1980; gap rows dropped)",
    )
    w = ok[keep_all & (yrs <= 1868)]
    out["S-1822-1868"] = (w[:, w.any(axis=0)], 12, 12, "sovereign, 1822-1868 only")
    w = ok[keep_all & (yrs >= 1930)]
    out["S-1930-1980"] = (w[:, w.any(axis=0)], 12, 12, "sovereign, 1930-1980 only")
    return out


DOSES = {  # assumed per-period dose persistence and common share, by design family
    "C4-all": (0.0, 0.3),
    "C4-pre1877-skip": (0.0, 0.3),
    "C4-1675-1799-skip": (0.0, 0.3),
    "C4-pre1877-5y": (0.8, 0.3), "C4-pre1877": (0.0, 0.3), "C4-all-5y": (0.8, 0.3),
    "CJ-all": (0.0, 0.3), "CJ-5y": (0.8, 0.3),
    "S-all": (0.92, 0.3), "S-outsideP1": (0.92, 0.3), "S-1822-1868": (0.92, 0.3), "S-1930-1980": (0.92, 0.3),
}  # fmt: skip


def power(date: str, names: Sequence[str] = (), draws: int = 1000, null_annual: int = 100_000,
          null_monthly: int = 20_000) -> list[dict[str, Any]]:  # fmt: skip
    """Per design: the coverage counts, the analytic pooled-scale power and design_power's
    simulated power at pooled IR 0.15 / 0.30 / 0.50 with the design's own null critical value.
    Synthetic dose and synthetic noise only: no price, return or outcome enters."""
    pc = load_powercalib1()
    res = []
    for name, (mask, ppy, lags, note) in masks(date).items():
        if names and name not in names:
            continue
        rho, cg = DOSES[name]
        dose = synthetic_dose(mask, rho, cg, seed=4242)
        kw: dict[str, Any] = {
            "ppy": ppy,
            "lags": lags,
            "effects": "market",
            "batch": 50 if ppy == 12 else 250,
        }
        probe = pc.design_power(dose, irs=(0.0, 0.30), draws=500, **kw)
        ratio = probe["rows"][1]["yardstick_ir"] / 0.30
        nd = null_annual if ppy == 1 else null_monthly
        out = pc.design_power(
            dose,
            irs=(0.0, 0.15 / ratio, 0.30 / ratio, 0.50 / ratio),
            draws=draws,
            null_draws=nd,
            **kw,
        )
        years = mask.shape[0] / ppy
        r = {"design": name, "note": note, "periods": int(mask.shape[0]), "ppy": ppy, "years": years,
             "markets": int(mask.shape[1]), "rows": int(mask.sum()), "rho": rho, "cg": cg, "ratio": ratio,
             "null_crit": out["null_crit"], "null_draws": nd, "draws": draws,
             "per_ir": [{"pooled_ir": x["ir"] * ratio, "per_market_ir": x["ir"], "sim_z": x["power_a"],
                         "sim_own_crit": x["power_a_null"], "gate_rule_b": x["power_b"], "mean_t": x["mean_t"],
                         "analytic": analytic_power(x["ir"] * ratio, years),
                         "analytic_own_crit": analytic_power(x["ir"] * ratio, years, max(Z, out["null_crit"]))}
                        for x in out["rows"][1:]]}  # fmt: skip
        print(json.dumps(r), flush=True)
        res.append(r)
    return res


# ------------------------------------------------------------------ R1 note: mean-t and direct-Sharpe readings (lead 4)

DIRECT_GRID = tuple(round(0.01 * i, 2) for i in range(45))  # per-market IR plants 0 .. 0.44
TARGETS = (0.15, 0.30)


def implied_sharpe(zz: Any, y: Any, ppy: int) -> Any:
    """Annual Sharpe per draw of the portfolio the pooled statistic implies, equal weight per
    period (R1 note, as power-scale-recompute-1 defines it): P_t = sum_m x~ y / sum_m |x~|, x~ the
    dose after the design's effects. zz, y (T, M, S), zero off the mask. Periods with no dose
    weight are skipped."""
    import numpy as np

    den = np.abs(zz).sum(axis=1)  # (T, S)
    num = (zz * y).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        p = np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)
        return np.nanmean(p, axis=0) / np.nanstd(p, axis=0, ddof=1) * math.sqrt(ppy)


def power_at(rates: Sequence[float], irs: Sequence[float], target: float) -> float:
    """Power at a pooled IR, linear along the plant grid; NaN if the grid does not reach it."""
    import numpy as np

    ir = np.maximum.accumulate(np.asarray(irs, dtype=float))  # a flat stretch never goes back
    if not ir[0] <= target <= ir[-1]:
        return math.nan
    return float(np.interp(target, ir, np.asarray(rates, dtype=float)))


def lower(a: float, b: float) -> float:
    got = [x for x in (a, b) if math.isfinite(x)]
    return min(got) if got else math.nan


def both_scales(dose: Any, ppy: int, lags: int, crit: float, draws: int = 1000, seed: int = 4243,
                batch: int = 50, grid: Sequence[float] = DIRECT_GRID) -> dict[str, Any]:  # fmt: skip
    """Simulated power at pooled per-year IR 0.15 and 0.30 on both R1 readings, on the same draws:
    (1) mean t shift / sqrt(years) (tally-4's yardstick, design_power's scale) and (2) the direct
    annual Sharpe of the implied portfolio, Sharpe(r) - Sharpe(0) paired by draw. The guard reads
    the LOWER power. Rejection: DK t >= crit (the larger of the bar and the design's own simulated
    null value). powercalib1's own noise, plant and DK t: synthetic only, no outcome enters."""
    import numpy as np

    pc = load_powercalib1()
    x = np.asarray(dose, dtype=float)
    mask = np.isfinite(x)
    tt, mm = x.shape
    rng = np.random.default_rng([seed, tt, mm])
    cell = pc.Cell("helper", 0.40, 0.0)
    sig = pc.noise_sd(pc.synth_noise(rng, tt, mm, 100, cell, ppy), mask, "market")
    zz = pc.within(np.where(mask, x, 0.0)[:, :, None], mask, "market")
    d0 = zz / np.sqrt((zz * zz).sum() / mask.sum())  # entering dose at unit SD
    betas = [ir / math.sqrt(ppy) * sig for ir in grid]
    ts, ss = [], []
    for start in range(0, draws, batch):
        s = min(batch, draws - start)
        e = np.where(mask[:, :, None], pc.synth_noise(rng, tt, mm, s, cell, ppy), 0.0)
        ee = pc.within(e, mask, "market")
        tb, sb = np.empty((len(betas), s)), np.empty((len(betas), s))
        for i, beta in enumerate(betas):
            tb[i] = pc.dk_bt(zz, beta * d0 + ee, lags)[1]
            sb[i] = implied_sharpe(zz, beta * d0 + e, ppy)
        ts.append(tb)
        ss.append(sb)
    t, sh = np.concatenate(ts, axis=1), np.concatenate(ss, axis=1)
    years = tt / ppy
    ir_t = ((t - t[0]).mean(axis=1) / math.sqrt(years)).tolist()
    ir_d = np.nanmean(sh - sh[0], axis=1).tolist()
    c = max(Z, crit)
    rates = (np.nan_to_num(t, nan=-np.inf) >= c).mean(axis=1).tolist()
    out: dict[str, Any] = {"crit": c, "draws": draws, "years": years, "grid": list(grid),
                           "ir_mean_t": ir_t, "ir_direct": ir_d, "rates": rates, "size": rates[0]}  # fmt: skip
    for v in TARGETS:
        a, b = power_at(rates, ir_t, v), power_at(rates, ir_d, v)
        out[str(v)] = {"mean_t": a, "direct": b, "lower": lower(a, b)}
    return out


def direct(date: str, names: Sequence[str] = ()) -> list[dict[str, Any]]:
    """both_scales on every design's real coverage mask and the same assumed synthetic dose as
    `power`; the critical value is the design's own null value recorded by `power` (100,000 annual
    / 20,000 monthly null draws, the same powercalib1 bytes)."""
    rec = {r["design"]: r for r in json.loads((RESULTS / f"{LANE}.json").read_text())["power"]}
    res = []
    for name, (mask, ppy, lags, note) in masks(date).items():
        if names and name not in names:
            continue
        rho, cg = DOSES[name]
        dose = synthetic_dose(mask, rho, cg, seed=4242)
        r = {"design": name, "note": note, "ppy": ppy, "markets": int(mask.shape[1]),
             "rows": int(mask.sum()), "null_crit": rec[name]["null_crit"],
             **both_scales(dose, ppy, lags, rec[name]["null_crit"], batch=50 if ppy == 12 else 250)}  # fmt: skip
        print(json.dumps({k: r[k] for k in ("design", "years", "crit", "0.15", "0.3")}), flush=True)
        res.append(r)
    return res


if __name__ == "__main__":  # pragma: no cover - CLI
    cmd, date = sys.argv[1], sys.argv[2]
    if cmd == "power":
        res_p = power(date, sys.argv[3:])
        (lane_dir(date) / ("power-" + "-".join(sys.argv[3:] or ["all"]) + ".json")).write_text(
            json.dumps(res_p, indent=1)
        )
    elif cmd == "direct":
        res_d = direct(date, sys.argv[3:])
        (lane_dir(date) / ("direct-" + "-".join(sys.argv[3:] or ["all"]) + ".json")).write_text(
            json.dumps(res_d, indent=1)
        )
    elif cmd == "structure":
        res = structure(date)
        (lane_dir(date) / "structure.json").write_text(json.dumps(res, indent=1))
        print(json.dumps(res, indent=1))
    else:
        {"unpack": unpack, "manifest": manifest, "readme": readme}[cmd](date)
