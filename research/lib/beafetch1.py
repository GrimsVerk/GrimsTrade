"""Lane bea-fetch-1: BEA interactive-table downloads for the held BEA rows (fetch-list item 3).

CoS ruling of 2026-12-09 23:03-23:10 UTC (relayed 23:12): apps.bea.gov's robots.txt allows
`/iTable/` (and `/api/`) for every agent and no BEA term against automated use was found, so a
lane may fetch the listed tables itself through the interactive tables' own download requests:
small, named, at least `GAP_S` seconds apart. Not the BEA API (it needs a registered key). US
government statistics; cite "U.S. Bureau of Economic Analysis" and imply no endorsement.

Stages (each runs only when named; nothing runs by default):

- `robots`: apps.bea.gov/robots.txt (status and content type kept) and the iTable entry page.
- `probe`: the iTable entry page's own script files, to find the request its Download button
  sends (no data request).
- `lists`, `lists2`: the three table lists (NIPA, NIPA underlying detail, Fixed Assets), to read
  each table's key. `probe3`, `probe3all`: one table view (1.1.5) to read the step format.
- `report <out.json>`: coverage of the cached tables for the held rows (no request).
- `tables [stem ...]`: the named tables in `TABLES` only (all, or the stems given): per table
  and frequency the table view's own data request (`GetSteps`, step 3, all years) and then its
  Download button's CSV request (`Downloads`, the page posts the table it shows back as base64
  and gets CSV).

Every request passes `p8exit.refuse(url)` first and `allowed(url)` (robots: `/iTable/` or
`/itable/` paths on apps.bea.gov, or the robots file itself). Files land under
`<cache>/bea-fetch-1/<SNAP>/` through `write_once` (one line each in the cache root's sha256
manifest) plus a folder-local `SHA256SUMS`; never committed, never deleted. A file already there
is skipped. Generic User-Agent, no contact address.

    uv run python -I research/lib/p8audit.py research/lib/beafetch1.py robots
"""

from __future__ import annotations

import base64
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-09"
BASE = f"bea-fetch-1/{SNAP}"
AGENT = "research-script"
GAP_S = 5.0
HOST = "apps.bea.gov"
ROBOTS_URL = f"https://{HOST}/robots.txt"
ITABLE = f"https://{HOST}/iTable/"
ALLOWED_PREFIXES = ("/iTable/", "/itable/")
# The entry page's own scripts that build the table view and its Download dialog.
PROBE_JS: tuple[str, ...] = ("Table.js", "utils.js", "scripts.js", "promptKeyData.js")

# The page's own step request (scripts.js `GetStep`): POST JSON {appid, stepnum, data}, where
# data holds [prompt name, value] pairs (names from promptKeyData.js). App 19 = NIPA (survey
# tables and underlying detail, prompt `Categories`), app 10 = Fixed Assets.
# A first try with GetStep alone answered 500 (kept as `lists/*.json`); the page's entry from a
# link (`?reqid=19&step=2&categories=survey`) posts GetSteps with {appid, steps, data} instead.
GETSTEP = f"{ITABLE}core/data/app/GetStep"
GETSTEPS = f"{ITABLE}core/data/app/GetSteps"
DOWNLOADS = f"{ITABLE}core/data/app/Downloads"
NIPA, FA = 19, 10
Pairs = tuple[tuple[str, str], ...]
LISTS: tuple[tuple[str, int, Pairs], ...] = (
    ("nipa-survey", NIPA, (("categories", "survey"),)),
    ("nipa-underlying", NIPA, (("categories", "underlying"),)),
    ("fixed-assets", FA, ()),
)


def _pairs(data: Pairs) -> str:
    return ",".join(f'["{k}","{v}"]' for k, v in data)


def step_body(appid: int, stepnum: int, data: Pairs) -> str:
    """The JSON body the iTable page posts to GetStep (compact, key order as the page's)."""
    return f'{{"appid":{appid},"stepnum":{stepnum},"data":[{_pairs(data)}]}}'


def steps_body(appid: int, stepnum: int, data: Pairs) -> str:
    """The JSON body the iTable page posts to GetSteps when opened from a link."""
    return f'{{"appid":{appid},"steps":[{stepnum}],"data":[{_pairs(data)}]}}'


# The named tables (keys from the lists fetched by `lists2`): (file stem, app, list prompt, key,
# categories or "", series). Rows they serve: see research/bea-fetch-1.md.
Table = tuple[str, int, str, str, str, str]
TABLES: tuple[Table, ...] = (
    ("nipa-1.1.5-q", NIPA, "NIPA_Table_List", "5", "survey", "Q"),
    ("nipa-1.1.5-a", NIPA, "NIPA_Table_List", "5", "survey", "A"),
    ("nipa-1.1.6-q", NIPA, "NIPA_Table_List", "6", "survey", "Q"),
    ("nipa-2.4.5-a", NIPA, "NIPA_Table_List", "70", "survey", "A"),
    ("nipa-2.4.5-q", NIPA, "NIPA_Table_List", "70", "survey", "Q"),
    ("nipa-2.6-m", NIPA, "NIPA_Table_List", "76", "survey", "M"),
    ("nipa-3.9.5-q", NIPA, "NIPA_Table_List", "98", "survey", "Q"),
    ("nipa-3.9.5-a", NIPA, "NIPA_Table_List", "98", "survey", "A"),
    ("nipa-5.3.5-q", NIPA, "NIPA_Table_List", "145", "survey", "Q"),
    ("nipa-5.3.6-q", NIPA, "NIPA_Table_List", "146", "survey", "Q"),
    ("nipa-5.9.5-a", NIPA, "NIPA_Table_List", "400", "survey", "A"),
    ("underlying-2.4.5U-m", NIPA, "NIPA_Table_List", "2017", "underlying", "M"),
    ("underlying-1BU-m", NIPA, "NIPA_Table_List", "2023", "underlying", "M"),
    ("underlying-1AU2-m", NIPA, "NIPA_Table_List", "2012", "underlying", "M"),
    ("fa-4.1-a", FA, "Table_List", "26", "", "A"),
    ("fa-7.1-a", FA, "Table_List", "149", "", "A"),
)


def table_step_data(t: Table, first: int = 1900, last: int = 2026) -> Pairs:
    """Prompt pairs of one table view, all years ("Select All Years" ticked), one frequency."""
    _, _, prompt, key, categories, series = t
    pairs: list[tuple[str, str]] = [("categories", categories)] if categories else []
    pairs += [
        (prompt, key),
        ("First_Year", str(first)),
        ("Last_Year", str(last)),
        ("Series", series),
        ("Select_all_years", "1"),
    ]
    return tuple(pairs)


def table_of(step_json: bytes) -> dict[str, Any]:
    """The table object inside a step-3 answer (the prompt whose control is `Table`)."""
    j = json.loads(step_json)
    for st in j["Steps"]:
        for pr in st["Prompts"]:
            if pr["UIControl"] == "Table":
                t: dict[str, Any] = json.loads(json.loads(pr["PromtData"])["Table"])
                return t
    raise ValueError("no table in this step answer")


def _int_or_none(v: Any) -> int | None:
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def download_data(t: dict[str, Any]) -> str:
    """The Download form's `data` field: btoa(encodeURIComponent(JSON.stringify(table))), with
    the table as the page's TableObj.init leaves it (Table.js), keys in its order."""
    obj = {
        "Can_Chart": t.get("Can_Chart") or "0",
        "DefaultDisplayObject": t.get("DefaultDisplayObject") or "Table",
        "Description": t.get("Description"),
        "Number_Of_Columns": _int_or_none(t.get("Number_Of_Columns")),
        "Number_Of_Footnotes": _int_or_none(t.get("Number_Of_Footnotes")),
        "Number_Of_Header_Rows": _int_or_none(t.get("Number_Of_Header_Rows")),
        "Number_Of_Locked_Columns": t.get("Number_Of_Locked_Columns"),
        "Number_Of_Rows": _int_or_none(t.get("Number_Of_Rows")),
        "Sub_Title": t.get("Sub_Title"),
        "Title": t.get("Title"),
        "iTable_DescriptorKey": t.get("iTable_DescriptorKey"),
        "Data_Rows": t.get("Data_Rows"),
        "Foot_Notes": t.get("Foot_Notes") or [],
    }
    text = json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    enc = quote(text, safe="-_.!~*'()")  # encodeURIComponent's unreserved set
    return base64.b64encode(enc.encode("ascii")).decode("ascii")


def number(cv: str) -> float | None:
    """A table cell as a number: thousands commas dropped; '---', '(D)', '....' and blanks None."""
    s = cv.replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


def periods(t: dict[str, Any]) -> list[str]:
    """Column labels of the data columns: '1947' (annual), '1947Q1', '1959M01' (header rows;
    the tables label months JAN .. DEC)."""
    rows = t["Data_Rows"]
    nh = _int_or_none(t.get("Number_Of_Header_Rows")) or 1
    years = [c["CV"].strip() for c in rows[0][2:]]
    if nh < 2:
        return years
    subs = [c["CV"].strip().upper() for c in rows[1][2:]]
    out = []
    for y, s in zip(years, subs, strict=True):
        if s in MONTHS:
            out.append(f"{y}M{MONTHS.index(s) + 1:02d}")
        elif s.startswith("Q") or not s:
            out.append(f"{y}{s}")
        else:
            raise ValueError(f"unknown period label {s!r}")
    return out


def lines(t: dict[str, Any]) -> list[tuple[str, str, int, list[float | None]]]:
    """(line number, label, indentation level, values) for every data row."""
    nh = _int_or_none(t.get("Number_Of_Header_Rows")) or 1
    out = []
    for r in t["Data_Rows"][nh:]:
        if len(r) < 3:
            continue
        out.append(
            (
                r[0]["CV"].strip(),
                r[1]["CV"].strip(),
                _int_or_none(r[1].get("IL")) or 0,
                [number(c["CV"]) for c in r[2:]],
            )
        )
    return out


def coverage(t: dict[str, Any]) -> dict[str, Any]:
    """Shape and span of one table: revision note, unit line, columns, first and last period
    with any number, and per line its first and last period with a number."""
    ps = periods(t)
    per_line = {}
    for ln, label, _, vals in lines(t):
        idx = [i for i, v in enumerate(vals) if v is not None]
        per_line[f"{ln} {label}"] = (ps[idx[0]], ps[idx[-1]]) if idx else None
    spans = [s for s in per_line.values() if s]
    return {
        "title": t.get("Title"),
        "units": t.get("Sub_Title"),
        "revised": t.get("Description"),
        "columns": len(ps),
        "first": ps[0] if ps else None,
        "last": ps[-1] if ps else None,
        "lines": len(per_line),
        "lines_with_data": len(spans),
        "per_line": per_line,
    }


# The lines each held row's dose reads (stem, line number). Labels are checked at report time.
NEEDS: dict[str, tuple[tuple[str, str], ...]] = {
    "W48 real manufacturing and trade inventories, monthly": (
        ("underlying-1AU2-m", "1"),
        ("underlying-1BU-m", "1"),
    ),
    "W96 wages and salaries / PCE, monthly": (("nipa-2.6-m", "3"), ("nipa-2.6-m", "29")),
    "W97 PCE housing / PCE, annual (and housing and utilities)": (
        ("nipa-2.4.5-a", "50"),
        ("nipa-2.4.5-a", "1"),
        ("nipa-2.4.5-a", "49"),
        ("nipa-2.4.5-q", "49"),
        ("nipa-2.4.5-q", "1"),
        ("underlying-2.4.5U-m", "153"),
        ("underlying-2.4.5U-m", "1"),
    ),
    "W102 gross government investment / government net stock": (
        ("nipa-3.9.5-q", "3"),
        ("nipa-3.9.5-a", "3"),
        ("nipa-5.9.5-a", "1"),
        ("fa-7.1-a", "1"),
    ),
    "W101 shown cells (not a held row)": (
        ("nipa-1.1.5-q", "1"),
        ("nipa-1.1.5-q", "9"),
        ("nipa-1.1.6-q", "1"),
        ("nipa-1.1.6-q", "9"),
        ("nipa-5.3.5-q", "2"),
        ("nipa-5.3.6-q", "2"),
        ("fa-4.1-a", "1"),
    ),
}


def line_span(t: dict[str, Any], line: str) -> dict[str, Any]:
    """Label, first and last period with a number, and the count of empty cells inside that span
    (gaps) for one line of a table."""
    ps = periods(t)
    for ln, label, _, vals in lines(t):
        if ln == line:
            idx = [i for i, v in enumerate(vals) if v is not None]
            if not idx:
                return {"label": label, "first": None, "last": None, "n": 0, "gaps": 0}
            gaps = sum(1 for v in vals[idx[0] : idx[-1] + 1] if v is None)
            return {
                "label": label,
                "first": ps[idx[0]],
                "last": ps[idx[-1]],
                "n": len(idx),
                "gaps": gaps,
            }
    raise KeyError(f"line {line} not in {t.get('Title')}")


def series(t: dict[str, Any], line: str) -> dict[str, float]:
    """One line as {period: value}, numbers only."""
    ps = periods(t)
    for ln, _, _, vals in lines(t):
        if ln == line:
            return {p: v for p, v in zip(ps, vals, strict=True) if v is not None}
    raise KeyError(line)


def agree(a: dict[str, float], b: dict[str, float], tol: float = 0.05) -> dict[str, Any]:
    """Overlap of two series: periods in both, how many differ by more than `tol` (absolute),
    and the largest absolute log ratio (for a splice of two levels)."""
    import math

    common = sorted(set(a) & set(b))
    diff = [p for p in common if abs(a[p] - b[p]) > tol]
    logs = [abs(math.log(a[p] / b[p])) for p in common if a[p] > 0 and b[p] > 0]
    return {
        "overlap": len(common),
        "first": common[0] if common else None,
        "last": common[-1] if common else None,
        "differ": len(diff),
        "max_abs_log_ratio": round(max(logs), 6) if logs else None,
    }


def report(tables: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Coverage only (no outcome): per table its revision note and span, per held row the lines
    its dose reads, plus two consistency checks (A782RC's two candidate tables; W48's splice)."""
    out: dict[str, Any] = {"tables": {}, "rows": {}, "checks": {}}
    for stem, t in tables.items():
        c = coverage(t)
        out["tables"][stem] = {k: v for k, v in c.items() if k != "per_line"}
    for row, needs in NEEDS.items():
        out["rows"][row] = {f"{s} line {ln}": line_span(tables[s], ln) for s, ln in needs}
    out["checks"]["3.9.5 line 3 (annual) vs 5.9.5 line 1"] = agree(
        series(tables["nipa-3.9.5-a"], "3"), series(tables["nipa-5.9.5-a"], "1")
    )
    out["checks"]["1AU2 line 1 vs 1BU line 1 (splice)"] = agree(
        series(tables["underlying-1AU2-m"], "1"), series(tables["underlying-1BU-m"], "1"), 0.5
    )
    return out


def allowed(url: str) -> bool:
    """True only for apps.bea.gov's robots file and its robots-allowed interactive-table paths."""
    u = urlsplit(url)
    if u.scheme != "https" or (u.hostname or "").lower() != HOST:
        return False
    return u.path == "/robots.txt" or u.path.startswith(ALLOWED_PREFIXES)


def get(
    url: str, data: str | None = None, form: dict[str, str] | None = None
) -> tuple[str, str, bytes]:  # pragma: no cover - network
    """(HTTP status, content type, body) for one request; refuses P8 URLs and disallowed paths.
    `data` posts JSON (the step requests); `form` posts url-encoded fields through stdin."""
    from p8exit import refuse

    refuse(url)
    if not allowed(url):
        raise ValueError(f"not an allowed BEA interactive-table URL: {url}")
    cmd = ["curl", "-sS", "-m", "300", "-A", AGENT, "-w", "\n%{http_code} %{content_type}"]
    stdin = None
    if data is not None:
        cmd += ["-H", "Content-Type: application/json", "--data-binary", data]
    elif form is not None:
        stdin = "&".join(f"{k}={quote(v, safe='')}" for k, v in form.items()).encode("ascii")
        cmd += ["-H", "Content-Type: application/x-www-form-urlencoded", "--data-binary", "@-"]
    r = subprocess.run([*cmd, url], capture_output=True, input=stdin)
    body, _, tail = r.stdout.rpartition(b"\n")
    status, _, ctype = tail.decode("ascii", "replace").partition(" ")
    return status, ctype, body


class Polite:
    def __init__(self) -> None:
        self.root = cache_root()
        self.last = 0.0

    def fetch(
        self,
        url: str,
        rel: str,
        data: str | None = None,
        keep_status: bool = False,
        form: dict[str, str] | None = None,
        label: str = "",
    ) -> bytes | None:  # pragma: no cover - network
        path = f"{BASE}/{rel}"
        if (self.root / path).exists():
            print(f"have {path}")
            return (self.root / path).read_bytes()
        wait = self.last + GAP_S - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        status, ctype, body = get(url, data, form)
        self.last = time.monotonic()
        print(f"{status} {ctype} {len(body)} bytes {url} {rel}", flush=True)
        if status != "200" and not keep_status:
            return None
        src = url if data is None and not label else f"{url} POST {label or data}"
        write_once(self.root, path, body, src)
        with (self.root / BASE / "SHA256SUMS").open("a") as f:
            f.write(f"{hashlib.sha256(body).hexdigest()}  {rel}\n")
        if keep_status:
            write_once(self.root, path + ".status", f"{status} {ctype}\n".encode(), src)
        return body if status == "200" else None


STAGES = ("robots", "probe", "lists", "probe3", "probe3all", "lists2", "tables")


def selected_tables(argv: list[str]) -> tuple[Table, ...]:
    """The `TABLES` the `tables` stage fetches: all, or only the stems named in `argv`.

    Stage names in `argv` are not table stems (`robots tables` fetches every table); a word that is
    neither a stage nor a stem raises, so a typo never fetches nothing silently.
    """
    stems = {t[0] for t in TABLES}
    only = [a for a in argv if a not in STAGES]
    unknown = [a for a in only if a not in stems]
    if unknown:
        raise SystemExit(f"not a stage or table stem: {' '.join(unknown)}")
    return tuple(t for t in TABLES if not only or t[0] in only)


def main(argv: list[str]) -> None:  # pragma: no cover - network
    chosen = selected_tables(argv) if "tables" in argv else ()  # check the words before any request
    p = Polite()
    if "robots" in argv:
        p.fetch(ROBOTS_URL, "robots/apps.bea.gov.txt", keep_status=True)
        p.fetch(ITABLE, "probe/itable-index.html", keep_status=True)
    if "probe" in argv:
        for name in PROBE_JS:
            p.fetch(f"{ITABLE}js/{name}?v271", f"probe/js-{name}", keep_status=True)
    if "lists" in argv:
        for rel, appid, data in LISTS:
            p.fetch(GETSTEP, f"lists/{rel}.json", step_body(appid, 2, data), keep_status=True)
    if "probe3" in argv:
        body = steps_body(NIPA, 3, (("categories", "survey"), ("NIPA_Table_List", "5")))
        p.fetch(GETSTEPS, "probe/step3-nipa-1.1.5-default.json", body, keep_status=True)
    if "probe3all" in argv:
        data = (
            ("categories", "survey"),
            ("NIPA_Table_List", "5"),
            ("First_Year", "1929"),
            ("Last_Year", "2026"),
            ("Scale", "-9"),
            ("Series", "Q"),
            ("Select_all_years", "1"),
        )
        body = steps_body(NIPA, 3, data)
        p.fetch(GETSTEPS, "probe/step3-nipa-1.1.5-q-all.json", body, keep_status=True)
    if "lists2" in argv:
        for rel, appid, data in LISTS:
            body = steps_body(appid, 2, data)
            p.fetch(GETSTEPS, f"lists/{rel}-getsteps.json", body, keep_status=True)
    for t in chosen:
        body = steps_body(t[1], 3, table_step_data(t))
        got = p.fetch(GETSTEPS, f"tables/{t[0]}.json", body, keep_status=True)
        if not got:
            continue
        form = {"format": "csv", "data": download_data(table_of(got))}
        p.fetch(
            DOWNLOADS,
            f"tables/{t[0]}.csv",
            form=form,
            keep_status=True,
            label=f"form format=csv, data = the table of tables/{t[0]}.json",
        )


def main_report(out: Path) -> None:  # pragma: no cover - reads the cache
    d = cache_root() / BASE / "tables"
    tables = {t[0]: table_of((d / f"{t[0]}.json").read_bytes()) for t in TABLES}
    out.write_text(json.dumps(report(tables), indent=1) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["report"]:
        main_report(Path(sys.argv[2]))
        sys.exit(0)
    main(sys.argv[1:])
