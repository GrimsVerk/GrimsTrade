"""Structure read of the CMVM Lisbon stock-exchange files (lane x1-structure-1). STRUCTURE ONLY.

Source: CMVM (Comissao do Mercado de Valores Mobiliarios), "Indice da Bolsa de Lisboa desde 1900";
data by Jose Rodrigues da Costa, Maria Eugenia Mata and David Justino ("The Lisbon Stock Exchange
in the Twentieth Century"), given to the CMVM by the authors. CMVM site notice: free use with the
source named, no commercial use. Files were hand-downloaded by the CoS browser agent into
`<cache_root>/manual-2026-12-08/x1/` (manifest lines in
`<cache_root>/manual-2026-12-07/MANIFEST.txt`).

What this does, and what it never does:
- verifies each file's sha256 against the manifest (names NFC-normalised);
- copies nothing into the repo; reads zip members into the lane's scratch
  `<cache_root>/x1-structure-1/unz/` (never extracts into the source folder; flat names only);
- opens xls with xlrd and xlsx with openpyxl (read-only, values only, no macros);
- prints counts, shares, dates, labels and coverage only: no price row, no return statistic.

Never run by tests. Run (CPU, one process, about a minute):
    uv run --with openpyxl --with xlrd python -I research/lib/x1structure1.py report
It writes `<cache_root>/x1-structure-1/structure.json` and prints a short summary.
"""

from __future__ import annotations

import hashlib
import json
import re
import statistics
import sys
import tomllib
import unicodedata
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SRC_REL = "manual-2026-12-08/x1"
MANIFEST_REL = "manual-2026-12-07/MANIFEST.txt"
LANE = "x1-structure-1"

FOUNDATIONAL_ZIP = "1900 a 1987.zip"  # company-level base (link "Dados fundacionais")
WEEKLY_ZIP = "Quinquénio 1900-1987.zip"  # weekly index computation (link "Calculo semanal")
SERIES_FINAL = "Série Final 1900 a 2013.xlsx"
SERIES_CALC = "Cálculo da Série de 1900-2013.xlsx"

FIELDS = {
    "V. Nom": "par",
    "Qt Adm": "shares",
    "Qt Trans": "volume",
    "Cotação": "trade",
    "Compra": "bid",
    "Venda": "ask",
    "D. L. Pago": "div_net",
    "D. Bruto": "div_gross",
}
# Auxiliary adjustment columns of the weekly index files (the methodology note's "Quadro Auxiliar").
AUX = {
    "Aum Capital": "capital_increase",
    "T. Div. Brutos": "dividends_gross_total",
    "Enter": "enter",
    "Leave": "leave",
    "1 Zero": "one_week_fill",
}
WEEKDAY = re.compile(r"^\s*[2-6]\s*[ªº]\s*f", re.IGNORECASE)
DMY = re.compile(r"^\s*(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})\s*$")


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


def src_dir() -> Path:
    return cache_root() / SRC_REL


def scratch() -> Path:
    return cache_root() / LANE


def src_file(name: str) -> Path:
    """The named source file; one fixed hand-downloaded folder, so no dated pick is involved.
    Disk names may be NFD, so both normal forms are tried."""
    for form in ("NFC", "NFD"):
        p = src_dir() / unicodedata.normalize(form, name)
        if p.exists():
            return p
    raise FileNotFoundError(name)


# ---------------------------------------------------------------- integrity


def verify() -> list[dict[str, Any]]:
    """sha256 and size of each x1 file against its manifest line."""
    rows = []
    for line in (cache_root() / MANIFEST_REL).read_text().splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 6 or not parts[2].startswith(SRC_REL + "/"):
            continue
        name = nfc(parts[2][len(SRC_REL) + 1 :])
        try:
            p = src_file(name)
        except FileNotFoundError:
            rows.append({"file": name, "status": "missing"})
            continue
        data = p.read_bytes()
        ok = hashlib.sha256(data).hexdigest() == parts[4] and len(data) == int(parts[3])
        rows.append({"file": name, "bytes": len(data), "status": "ok" if ok else "MISMATCH"})
    return rows


def unpack(zip_name: str) -> Path:
    """Read the zip's members into scratch/unz/<stem>/ (flat names only; source untouched)."""
    stem = re.sub(r"\W+", "_", nfc(Path(zip_name).stem)).strip("_").lower()
    out = scratch() / "unz" / stem
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(src_file(zip_name)) as zf:
        for info in zf.infolist():
            name = nfc(info.filename)
            if "/" in name or "\\" in name or name.startswith(".") or not name.endswith(".xls"):
                raise ValueError(f"unexpected member {name!r}")
            target = out / name
            if not target.exists():
                target.write_bytes(zf.read(info))
    return out


# ---------------------------------------------------------------- weekly firm sheets


def _cell_date(sh: Any, r: int, year: int, datemode: int) -> date | None:
    import xlrd

    t, v = sh.cell_type(r, 1), sh.cell_value(r, 1)
    if t == xlrd.XL_CELL_DATE or (t == xlrd.XL_CELL_NUMBER and 600 < v < 40000):
        return xlrd.xldate_as_datetime(v, datemode).date()  # type: ignore[no-any-return]
    if t == xlrd.XL_CELL_TEXT:
        m = DMY.match(v)
        if m:
            d, mo, y = (int(x) for x in m.groups())
            if y < 100:
                y += (year // 100) * 100
            try:
                return date(y, mo, d)
            except ValueError:
                return None
    return None


def parse_sheet(sh: Any, year: int, datemode: int) -> dict[str, Any]:
    """Firm blocks of one year sheet: per firm, per field, the count of weeks with a value."""
    import xlrd

    label_rows = [
        r
        for r in range(sh.nrows)
        if any(
            sh.cell_type(r, c) == xlrd.XL_CELL_TEXT and sh.cell_value(r, c).strip() == "V. Nom"
            for c in range(sh.ncols)
        )
    ]
    firms: list[dict[str, Any]] = []
    dates: set[date] = set()
    other_text: Counter[str] = Counter()
    quoted_on: Counter[date] = Counter()
    aux: Counter[str] = Counter()
    stray = 0
    for i, lab in enumerate(label_rows):
        end = label_rows[i + 1] - 1 if i + 1 < len(label_rows) else sh.nrows
        rows = []
        for r in range(lab + 1, end):
            v0 = sh.cell_value(r, 0)
            d = _cell_date(sh, r, year, datemode)
            if d is not None and (not isinstance(v0, str) or WEEKDAY.match(v0) or not v0):
                if date(year - 1, 12, 25) <= d <= date(year + 1, 1, 10):
                    rows.append((r, d))
                else:
                    stray += 1
        dates.update(d for _, d in rows)
        for c in range(sh.ncols):
            lbl = str(sh.cell_value(lab, c)).strip()
            if lbl in AUX:
                for r, _d in rows:
                    v = sh.cell_value(r, c)
                    if sh.cell_type(r, c) == xlrd.XL_CELL_NUMBER and v != 0:
                        aux[AUX[lbl]] += 1
        starts = [
            c
            for c in range(sh.ncols)
            if sh.cell_type(lab, c) == xlrd.XL_CELL_TEXT
            and sh.cell_value(lab, c).strip() == "V. Nom"
        ]
        for j, c0 in enumerate(starts):
            c1 = min(starts[j + 1] if j + 1 < len(starts) else sh.ncols, c0 + 8)
            cols = {}
            for c in range(c0, c1):
                lbl = str(sh.cell_value(lab, c)).strip()
                if lbl in FIELDS and FIELDS[lbl] not in cols:
                    cols[FIELDS[lbl]] = c
            name = ""
            for rr in (lab - 1, lab - 2, lab - 3):
                if (
                    rr >= 0
                    and sh.cell_type(rr, c0) == xlrd.XL_CELL_TEXT
                    and sh.cell_value(rr, c0).strip()
                ):
                    name = " ".join(sh.cell_value(rr, c0).split())
                    break
            counts: Counter[str] = Counter()
            for r, _d in rows:
                present = set()
                for fld, c in cols.items():
                    t, v = sh.cell_type(r, c), sh.cell_value(r, c)
                    if t == xlrd.XL_CELL_NUMBER and v > 0:
                        present.add(fld)
                    elif t == xlrd.XL_CELL_NUMBER and v == 0:
                        counts[fld + "_zero"] += 1
                    elif t == xlrd.XL_CELL_TEXT and v.strip():
                        counts[fld + "_text"] += 1
                        if fld in ("trade", "bid", "ask"):
                            other_text[re.sub(r"\d", "9", v.strip())[:12]] += 1
                for fld in present:
                    counts[fld] += 1
                if present & {"trade", "bid", "ask"}:
                    quoted_on[_d] += 1
                has_div = "div_net" in present or "div_gross" in present
                counts["div_any"] += has_div
                if "trade" in present:
                    counts["w_trade"] += 1
                elif "bid" in present or "ask" in present:
                    counts["w_quote_only"] += 1
                else:
                    counts["w_none"] += 1
            firms.append(
                {
                    "name": name or f"unnamed@{lab},{c0}",
                    "weeks": len(rows),
                    "fields": sorted(cols),
                    "counts": dict(counts),
                }
            )
    return {
        "year": year,
        "tables": len(label_rows),
        "dates": sorted(dates),
        "firms": firms,
        "text_shapes": dict(other_text.most_common(8)),
        "dates_without_any_quote": sorted(d for d in dates if not quoted_on[d]),
        "aux_nonzero": dict(aux),
        "stray_dates": stray,
    }


def firm_key(name: str) -> str:
    s = unicodedata.normalize("NFKD", name.casefold())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def _link_renames(gone: list[str], new: list[str], cut: float = 0.85) -> int:
    """Greedy one-to-one links between names that vanish and appear in the next year
    (spelling variants of the same share line). A count only; nothing is merged."""
    from difflib import SequenceMatcher

    pairs = sorted(
        ((SequenceMatcher(None, g, n).ratio(), g, n) for g in gone for n in new), reverse=True
    )
    used_g: set[str] = set()
    used_n: set[str] = set()
    for score, g, n in pairs:
        if score < cut:
            break
        if g not in used_g and n not in used_n:
            used_g.add(g)
            used_n.add(n)
    return len(used_g)


def read_workbooks(folder: Path) -> list[dict[str, Any]]:
    import xlrd

    out = []
    for p in sorted(folder.glob("*.xls")):
        bk = xlrd.open_workbook(str(p), on_demand=True)
        for n in bk.sheet_names():
            if not re.fullmatch(r"\s*\d{4}\s*", n):
                continue
            sh = bk.sheet_by_name(n)
            res = parse_sheet(sh, int(n), bk.datemode)
            res["file"] = nfc(p.name)
            title = ""
            for r in range(min(4, sh.nrows)):
                v = sh.cell_value(r, 0)
                if isinstance(v, str) and "amostra" in v:
                    title = " ".join(v.split())
            res["title"] = title
            out.append(res)
            bk.unload_sheet(n)
    return out


def summarise_firm_years(years: list[dict[str, Any]]) -> dict[str, Any]:
    """Coverage by year and decade; firm counts by normalised name. No prices."""
    per_year = []
    names_by_year: dict[int, set[str]] = {}
    by_decade: dict[int, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    tot: Counter[str] = Counter()
    gaps: list[int] = []
    all_dates: list[date] = []
    for y in years:
        yr = y["year"]
        ds = y["dates"]
        all_dates.extend(ds)
        gaps.extend((b - a).days for a, b in zip(ds, ds[1:], strict=False))
        keys = {firm_key(f["name"]) for f in y["firms"]}
        names_by_year[yr] = keys
        c: Counter[str] = Counter()
        flds: Counter[str] = Counter()
        for f in y["firms"]:
            k = firm_key(f["name"])
            fc = f["counts"]
            dec = by_decade[yr // 10 * 10]
            dec["listed"].add(k)
            if fc.get("trade"):
                dec["trade"].add(k)
                c["firms_trade"] += 1
            if fc.get("trade") or fc.get("bid") or fc.get("ask"):
                dec["any_quote"].add(k)
                c["firms_quote"] += 1
            if fc.get("div_any"):
                dec["div"].add(k)
                c["firms_div"] += 1
            if fc.get("shares"):
                c["firms_shares"] += 1
            for key in ("w_trade", "w_quote_only", "w_none", "shares", "par", "volume", "div_any"):
                c[key] += fc.get(key, 0)
            c["firm_weeks"] += f["weeks"]
            flds.update(f["fields"])
        tot.update(c)
        fw = max(c["firm_weeks"], 1)
        per_year.append(
            {
                "year": yr,
                "file": y["file"],
                "tables": y["tables"],
                "weeks": len(ds),
                "first": ds[0].isoformat() if ds else None,
                "last": ds[-1].isoformat() if ds else None,
                "firm_blocks": len(y["firms"]),
                "firms_unique": len(keys),
                "firms_with_trade": c["firms_trade"],
                "firms_with_any_quote": c["firms_quote"],
                "firms_with_dividend": c["firms_div"],
                "share_trade": round(c["w_trade"] / fw, 3),
                "share_quote_only": round(c["w_quote_only"] / fw, 3),
                "share_none": round(c["w_none"] / fw, 3),
                "share_shares_field": round(c["shares"] / fw, 3),
                "share_par_field": round(c["par"] / fw, 3),
                "share_volume_field": round(c["volume"] / fw, 3),
                "fields": sorted(flds),
                "title": y.get("title", ""),
                "dates_without_any_quote": [d.isoformat() for d in y["dates_without_any_quote"]],
                "aux_nonzero": y["aux_nonzero"],
                "stray_dates": y["stray_dates"],
                "text_shapes": y["text_shapes"],
            }
        )
    yrs = sorted(names_by_year)
    turnover = []
    renames = 0
    for a, b in zip(yrs, yrs[1:], strict=False):
        gone = sorted(names_by_year[a] - names_by_year[b])
        new = sorted(names_by_year[b] - names_by_year[a])
        linked = _link_renames(gone, new)
        renames += linked
        turnover.append(
            {
                "year": b,
                "entries": len(new) - linked,
                "exits": len(gone) - linked,
                "spelling_links": linked,
            }
        )
    all_keys = set().union(*names_by_year.values()) if names_by_year else set()
    life = Counter(k for ks in names_by_year.values() for k in ks)
    fw = max(tot["firm_weeks"], 1)
    big = [
        (a.isoformat(), b.isoformat(), (b - a).days)
        for a, b in zip(sorted(all_dates), sorted(all_dates)[1:], strict=False)
        if (b - a).days > 14
    ]
    return {
        "years": len(yrs),
        "year_range": [yrs[0], yrs[-1]] if yrs else None,
        "unique_firm_names": len(all_keys),
        "spelling_links": renames,
        "share_lines_after_links": len(all_keys) - renames,
        "firm_years_median_per_name": statistics.median(life.values()) if life else None,
        "names_listed_1_year_only": sum(1 for v in life.values() if v == 1),
        "firm_weeks": tot["firm_weeks"],
        "share_trade": round(tot["w_trade"] / fw, 3),
        "share_quote_only": round(tot["w_quote_only"] / fw, 3),
        "share_none": round(tot["w_none"] / fw, 3),
        "share_dividend_weeks": round(tot["div_any"] / fw, 4),
        "gap_days": dict(Counter(gaps).most_common(6)),
        "gaps_over_14_days": big,
        "by_decade": {
            str(d): {k: len(v) for k, v in sorted(s.items())} for d, s in sorted(by_decade.items())
        },
        "turnover": turnover,
        "per_year": per_year,
    }


# ---------------------------------------------------------------- index series


def _series_block(
    ws: Any, date_col: int, val_cols: list[int], first_row: int
) -> list[dict[str, Any]]:
    out = []
    rows = list(ws.iter_rows(min_row=first_row + 1, values_only=True))
    for vc in val_cols:
        pts = [
            (r[date_col].date() if isinstance(r[date_col], datetime) else r[date_col])
            for r in rows
            if len(r) > vc
            and isinstance(r[date_col], (datetime, date))
            and isinstance(r[vc], (int, float))
        ]
        pts = sorted(pts)
        gaps = [(b - a).days for a, b in zip(pts, pts[1:], strict=False)]
        out.append(
            {
                "col": vc,
                "n": len(pts),
                "first": pts[0].isoformat() if pts else None,
                "last": pts[-1].isoformat() if pts else None,
                "gap_days": dict(Counter(gaps).most_common(5)),
                "gaps_over_14_days": [
                    (a.isoformat(), b.isoformat(), (b - a).days)
                    for a, b in zip(pts, pts[1:], strict=False)
                    if (b - a).days > 14
                ],
                "weekdays": dict(Counter(p.weekday() for p in pts).most_common(3)),
            }
        )
    return out


def index_files() -> dict[str, Any]:
    import openpyxl

    res: dict[str, Any] = {}
    wb = openpyxl.load_workbook(src_file(SERIES_FINAL), read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    res["series_final"] = {
        "sheets": wb.sheetnames,
        "base_1900": _series_block(ws, 1, [2, 3], 5),
        "base_1988": _series_block(ws, 8, [9], 5),
        "log_sheet": _series_block(wb[wb.sheetnames[1]], 1, [2, 3], 4),
    }
    wb = openpyxl.load_workbook(src_file(SERIES_CALC), read_only=True, data_only=True)
    res["series_calc"] = {
        "sheets": wb.sheetnames,
        "dims": {n: [wb[n].max_row, wb[n].max_column] for n in wb.sheetnames},
        "bvl_geral_daily": _series_block(wb["BVL-Geral desde 1988"], 0, [1, 5], 2),
    }
    return res


# ---------------------------------------------------------------- report


def report() -> dict[str, Any]:
    out: dict[str, Any] = {"verify": verify()}
    found = summarise_firm_years(read_workbooks(unpack(FOUNDATIONAL_ZIP)))
    weekly_years = read_workbooks(unpack(WEEKLY_ZIP))
    weekly = summarise_firm_years(weekly_years)
    stated = []
    for y in weekly_years:
        m = re.search(r"amostra com (\d+)", y["title"])
        m2 = re.search(r"(\d+) da metr\w+ e (\d+) ultramar", y["title"])
        stated.append(
            {
                "year": y["year"],
                "stated_sample": int(m.group(1)) if m else None,
                "home": int(m2.group(1)) if m2 else None,
                "overseas": int(m2.group(2)) if m2 else None,
                "blocks": len(y["firms"]),
            }
        )
    weekly["stated_sample"] = stated
    out["foundational"] = found
    out["weekly_index_sample"] = weekly
    out["index_files"] = index_files()
    path = scratch() / "structure.json"
    path.write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False))
    return out


def _print_summary(out: dict[str, Any]) -> None:
    print("verify:", Counter(r["status"] for r in out["verify"]))
    for part in ("foundational", "weekly_index_sample"):
        s = out[part]
        print(f"== {part}")
        for k in (
            "years",
            "year_range",
            "unique_firm_names",
            "firm_years_median_per_name",
            "names_listed_1_year_only",
            "firm_weeks",
            "share_trade",
            "share_quote_only",
            "share_none",
            "share_dividend_weeks",
            "gap_days",
            "gaps_over_14_days",
        ):
            print(f"  {k}: {s[k]}")
        print("  by_decade:", s["by_decade"])
    print("written:", scratch() / "structure.json")


if __name__ == "__main__":
    if sys.argv[1:] == ["verify"]:
        for row in verify():
            print(row)
    elif sys.argv[1:] == ["report"]:
        _print_summary(report())
    else:
        sys.exit("usage: x1structure1.py verify|report")
