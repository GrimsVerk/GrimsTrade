"""Write `research/results/data-wide-3.md`: coverage statistics of every data-wide-3 source.

Reads the cached files (pins `DW3_*_PIN` in `snaps.py`) and writes counts, date spans and series
start dates only: never a data row (several sources are licensed for research use only). The
OSAP parquet files need pyarrow, which is not a project dependency: run
`uv run --with pyarrow python -I research/lib/datawide3_run.py` (without pyarrow the OSAP
parquet lines say so and the rest is written).
"""

from __future__ import annotations

import csv
import io
import json
import re
import sys
import zipfile
from collections import Counter
from collections.abc import Iterator
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import datawide2  # noqa: E402
import datawide3 as dw  # noqa: E402
import datawide3_fetch as fetch  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "research" / "results" / "data-wide-3.md"
csv.field_size_limit(1 << 30)


def decode(b: bytes) -> str:
    for enc in ("utf-8-sig", "cp932", "latin-1"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode("latin-1", "replace")


def sheet_lines(path: Path) -> Iterator[str]:
    for i, name in enumerate(dw.xlsx_sheet_names(path)):
        rows = datawide2.read_xlsx_rows(path, i)
        try:
            h = dw.find_header(rows)
        except ValueError:
            yield f"  - sheet `{name}`: no dated table found ({len(rows)} rows)"
            continue
        yield "  - " + dw.describe_table(f"sheet `{name}`", rows[h], rows[h + 1 :]).line()


def csv_line(name: str, text: str) -> str:
    sample = text[:5000]
    delim = "|" if sample.count("|") > sample.count(",") else ","
    rows = list(csv.reader(io.StringIO(text), delimiter=delim))
    try:
        h = dw.find_header(rows)
    except ValueError:
        return f"  - {name}: no dated table found ({len(rows)} rows)"
    return "  - " + dw.describe_table(name, rows[h], rows[h + 1 :]).line()


def files(folder: Path, suffix: str) -> list[Path]:
    """The fetched files of one pinned folder with this suffix, from its manifest (not a
    folder listing)."""
    man = folder / "manifest.jsonl"
    recs = [json.loads(x) for x in man.read_text().splitlines() if x.strip()]
    return sorted(folder / r["file"] for r in recs if r["file"].endswith(suffix))


def span(ds: list[date]) -> str:
    return f"{min(ds).isoformat()}..{max(ds).isoformat()}" if ds else "-"


def starts_hist(starts: list[date], cuts: tuple[int, ...]) -> str:
    return ", ".join(f"<= {c}: {sum(1 for s in starts if s.year <= c)}" for c in cuts)


def jkp_lines(folder: Path) -> Iterator[str]:
    for zpath in files(folder, ".zip"):
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            rows = list(csv.DictReader(io.StringIO(decode(z.read(name)))))
        cols = list(rows[0].keys()) if rows else []
        loc = dw.long_panel_stats(rows, "location", "date")
        starts = sorted(v[1] for v in loc.values() if v[1])
        facs = {r.get("name", "") for r in rows}
        yield (
            f"  - `{zpath.name}`: {len(rows):,} rows, columns {cols}; {len(loc)} locations, "
            f"{len(facs)} factor names; dates {span([v[2] for v in loc.values() if v[2]] + starts)}"
        )
        yield f"    - location start years: {starts_hist(starts, (1930, 1960, 1980, 1990, 2000))}"


def globalq_lines(folder: Path) -> Iterator[str]:
    for p in files(folder, ".csv"):
        rows = list(csv.DictReader(io.StringIO(p.read_text())))
        cols = list(rows[0].keys())
        ds: list[date] = []
        for r in rows:
            y = r.get("year") or r.get("YEAR")
            m = r.get("month") or r.get("MONTH") or "1"
            d = r.get("date") or r.get("DATE")
            got = dw.parse_date(d) if d else (date(int(y), int(m), 1) if y else None)
            if got:
                ds.append(got)
        yield f"  - `{p.name}`: {len(rows):,} rows, columns {cols}, {span(ds)}"


STATEMENT = re.compile(r"monetary(\d{8})a\.htm|boarddocs/press/(?:general|monetary)/\d{4}/(\d{8})/")
MINUTES = re.compile(r"fomcminutes(\d{8})\.htm|fomc/minutes/(\d{8})\.htm|MINUTES/\d{4}/(\d{8})")
RELEASED = re.compile(r"Released\s+[A-Z][a-z]+\.?\s+\d{1,2},\s+\d{4}")


def fomc_lines(folder: Path) -> Iterator[str]:
    """Statement and minutes links and minutes release-date labels on the FOMC calendar pages
    (meeting dates come from the link names; the minutes' own release dates from the labels)."""
    pages = [p for p in files(folder, ".htm") if p.name.startswith("fomc")]
    stmts: set[str] = set()
    minutes: set[str] = set()
    released = 0
    for p in pages:
        t = p.read_text(errors="replace")
        stmts |= {next(g for g in m.groups() if g) for m in STATEMENT.finditer(t)}
        minutes |= {next(g for g in m.groups() if g) for m in MINUTES.finditer(t)}
        released += len(RELEASED.findall(t))
    sy = sorted(stmts)
    my = sorted(minutes)
    yield (
        f"  - {len(pages)} calendar pages: {len(stmts)} statement dates "
        f"({sy[0][:4] if sy else '-'}..{sy[-1][:4] if sy else '-'}), {len(minutes)} minutes "
        f"dates ({my[0][:4] if my else '-'}..{my[-1][:4] if my else '-'}), {released} "
        "'Released <date>' labels"
    )


def cftc_lines(folder: Path) -> Iterator[str]:
    n = 0
    markets: set[str] = set()
    ds: list[date] = []
    for zpath in files(folder, ".zip"):
        with zipfile.ZipFile(zpath) as z:
            for name in z.namelist():
                for r in csv.DictReader(io.StringIO(decode(z.read(name)))):
                    n += 1
                    markets.add(r.get("Market_and_Exchange_Names", "").strip())
                    d = dw.parse_date(r.get("Report_Date_as_YYYY-MM-DD", ""))
                    if d:
                        ds.append(d)
    yield f"  - {n:,} weekly market rows, {len(markets)} market names, {span(ds)}"


def bis_lines(folder: Path) -> Iterator[str]:
    for zpath in files(folder, ".zip"):
        with zipfile.ZipFile(zpath) as z:
            name = z.namelist()[0]
            rows = list(csv.DictReader(io.StringIO(decode(z.read(name)))))
        cols = list(rows[0]) if rows else []
        tp = next((c for c in cols if c.startswith("TIME_PERIOD")), "")
        dims = cols[cols.index("ACTION") + 1 : cols.index(tp)] if tp and "ACTION" in cols else []
        area = next((c for c in dims if "CTY" in c or "REF_AREA" in c), "")
        series = {tuple(r[c] for c in dims) for r in rows}
        areas = {r[area] for r in rows} if area else set()
        ds = [d for r in rows if (d := dw.parse_date(r.get(tp, "")))]
        yield (
            f"  - `{zpath.name}`: {len(rows):,} observations, {len(series)} series, "
            f"{len(areas)} areas ({area.split(':')[0] or '-'}), {span(ds)}"
        )


def mof_lines(folder: Path) -> Iterator[str]:
    for p in files(folder, ".csv"):
        lines = decode(p.read_bytes()).splitlines()
        years = [
            int(m[1])
            for ln in lines
            if (m := re.match(r'"?((?:19|20)\d{2})[．.]', ln.split(",")[0]))
        ]
        yield (
            f"  - `{p.name}`: {len(years)} period rows, years {min(years) if years else '-'}.."
            f"{max(years) if years else '-'}"
        )


def ecb_speech_lines(path: Path) -> Iterator[str]:
    rows = list(csv.DictReader(io.StringIO(decode(path.read_bytes())), delimiter="|"))
    ds = [d for r in rows if (d := dw.parse_date(r.get("date", "")))]
    speakers = {r.get("speakers", "") for r in rows}
    yield f"  - `{path.name}`: {len(rows):,} speeches, {len(speakers)} speaker strings, {span(ds)}"


def osap_lines(folder: Path) -> Iterator[str]:
    doc = list(csv.DictReader(io.StringIO(decode((folder / "SignalDoc.csv").read_bytes()))))
    cat = Counter(r.get("Cat.Signal", "?") for r in doc)
    yield f"  - `SignalDoc.csv`: {len(doc)} signals, by category {dict(cat)}"
    try:
        import pyarrow.parquet as pq  # type: ignore[import-not-found,unused-ignore]
    except ImportError:
        yield "  - parquet files: not described (run with `uv run --with pyarrow`)"
        return
    for p in files(folder, ".parquet"):
        t = pq.read_table(p)
        cols = t.column_names
        dcol = next((c for c in cols if c.lower() in ("date", "yyyymm")), cols[0])
        dates = [dw.parse_date(x) for x in t.column(dcol).to_pylist()]
        ds = [d for d in dates if d]
        line = f"  - `{p.name}`: {t.num_rows:,} rows, {len(cols)} columns, {span(ds)}"
        if "signalname" in cols:
            names = t.column("signalname").to_pylist()
            first: dict[str, date] = {}
            for nm, d in zip(names, dates, strict=False):
                if d and (nm not in first or d < first[nm]):
                    first[nm] = d
            starts = sorted(first.values())
            line += f"; {len(first)} signals, start years {starts_hist(starts, (1930, 1950, 1970))}"
        elif len(cols) > 2:
            starts = []
            for c in cols:
                if c == dcol:
                    continue
                vals = t.column(c).to_pylist()
                got = [d for d, v in zip(dates, vals, strict=False) if d and v is not None]
                if got:
                    starts.append(min(got))
            starts.sort()
            line += f"; {len(starts)} series, start years {starts_hist(starts, (1930, 1950, 1970))}"
        yield line


def main() -> None:
    root = fetch.cache_root()
    out = ["# data-wide-3: coverage of the cached sources (statistics only)", ""]
    out.append(
        "Written by `research/lib/datawide3_run.py` from the pinned cache folders. Counts, spans "
        "and series start dates only; no data row is reproduced. A 'series' is a column with at "
        "least one value; 'start' is its first dated value."
    )
    for name, (pin, _files) in fetch.SOURCES.items():
        folder = root / pin
        man = folder / "manifest.jsonl"
        recs = (
            [json.loads(x) for x in man.read_text().splitlines() if x.strip()]
            if man.exists()
            else []
        )
        mb = sum(r["bytes"] for r in recs) / 1e6
        out += ["", f"## {name} (`{pin}`): {len(recs)} files, {mb:.1f} MB", ""]
        try:
            if name == "osap":
                out += list(osap_lines(folder))
            elif name == "jkp":
                out += list(jkp_lines(folder))
            elif name == "globalq":
                out += list(globalq_lines(folder))
            elif name == "cftc":
                out += list(cftc_lines(folder))
            elif name == "bis":
                out += list(bis_lines(folder))
            elif name == "mof":
                out += list(mof_lines(folder))
            else:
                if name == "fed":
                    out += list(fomc_lines(folder))
                for r in recs:
                    p = folder / r["file"]
                    if p.suffix == ".xlsx":
                        out.append(f"- `{p.name}`")
                        out += list(sheet_lines(p))
                    elif p.name == "all_ECB_speeches.csv":
                        out += list(ecb_speech_lines(p))
                    elif p.suffix == ".csv":
                        out.append(csv_line(f"`{p.name}`", decode(p.read_bytes())))
        except Exception as e:  # noqa: BLE001 - one bad file must not stop the report
            out.append(f"  - FAILED to describe: {type(e).__name__}: {e}")
    OUT.write_text("\n".join(out) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
