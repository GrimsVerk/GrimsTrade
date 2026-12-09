"""Lane h8-cell-1: W100's shown as-known cells 2 and 2c rebuilt from the Board's weekly H.8
release archive (card research/cards/h8-cell-1.md, pushed before any number; record
research/h8-cell-1.md).

The archive vintage for a decision date D holds, for each observed month and each line, the value
printed by the newest sampled release (the last release dated in each month) on or before D that
prints a monthly column for that month. These vintages go through wide-60's frozen `asknown` and
cell code unchanged. The P8 vintages are read only for the comparison (DECISIONS 2026-12-08 (3)),
and since p8-gap-3 only as a W100 reproduction: `GRIMSTRADE_P8_REPRODUCE=W100` (p8-slip-2's gate).
Nothing re-decides W100's verdict.

    uv run python -I research/lib/h8cell1.py fetch   # archive releases -> <cache>/h8-cell-1/
    GRIMSTRADE_P8_REPRODUCE=W100 uv run python -I research/lib/p8audit.py research/lib/h8cell1.py
                                                     # comparisons and cell re-run -> results/
"""

from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import time
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

BASE = "https://www.federalreserve.gov/releases/h8/"
DIR = "h8-cell-1"
AGENT = "Mozilla/5.0 (compatible; research-script)"  # generic, no contact
DELAY = 3.5  # seconds between requests (>= 3 s)
FIRST_MONTH = (2003, 8)  # year-ago column of 2003-08 holds 2002-07, cell 2c's first window month
LAST_MONTH = (2025, 9)  # vintage of m+1 for the last cell row 2025-08
LINES = ("DEP", "LTD", "BOR")  # deposits, large time deposits, borrowings (billions, SA)
_MON = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
MONTHS = {m: i for i, m in enumerate(_MON)}

Series = dict[int, float]


def mi(y: int, m: int) -> int:
    """Month index as in wide27.mi (year * 12 + month - 1)."""
    return y * 12 + m - 1


# --- release list ---


def release_dates(text: str) -> list[str]:
    """`releaseDates.json` -> sorted release dates YYYYMMDD."""
    data = json.loads(text.lstrip("﻿"))
    return sorted(d for y in data for m in y["Months"] for d in m["Dates"])


def month_last(dates: Iterable[str], first: tuple[int, int] = FIRST_MONTH,
               last: tuple[int, int] = LAST_MONTH) -> dict[int, str]:  # fmt: skip
    """Month index -> the last release date in that month, for months first .. last."""
    out: dict[int, str] = {}
    lo, hi = mi(*first), mi(*last)
    for d in sorted(dates):
        m = mi(int(d[:4]), int(d[4:6]))
        if lo <= m <= hi:
            out[m] = d  # sorted: the last one wins
    return out


# --- parse one release ---

_TAB = re.compile(r"<table.*?</table>", re.S | re.I)
_TR = re.compile(r"<tr.*?</tr>", re.S | re.I)
_TD = re.compile(r"<t[hd][^>]*>.*?</t[hd]>", re.S | re.I)
_TAG = re.compile(r"<[^>]+>")
_HEAD = re.compile(r"^(\d{4})\s+([A-Z][a-z]{2})$")
_NUM = re.compile(r"^-?[\d,]+\.\d+$")


def _text(s: str) -> str:
    return " ".join(html.unescape(_TAG.sub(" ", s)).replace("\xa0", " ").split())


def _label(cell: str) -> str:
    """Row label without its line number and footnote number: '35 Large time deposits 2' ->
    'large time deposits'."""
    t = re.sub(r"^\d+\s+", "", cell.strip())
    t = re.sub(r"\s+\d+$", "", t)
    return t.lower()


def _line_of(label: str) -> str | None:
    if label == "deposits":
        return "DEP"
    if label in ("large time deposits", "large time"):
        return "LTD"
    if label == "borrowings":
        return "BOR"
    return None


def _table_rows(tab: str) -> list[list[str]]:
    return [[_text(c) for c in _TD.findall(tr)] for tr in _TR.findall(tab)]


def _heading_before(doc: str, start: int) -> str:
    return _text(doc[max(0, start - 1500) : start])[-400:]


def parse_release(doc: str) -> dict[str, Series]:
    """Release HTML -> {line: {month: value in billions}} from the first table headed
    'Assets and Liabilities of Commercial Banks in the United States ... Seasonally adjusted,
    billions of dollars' (monthly columns only), merged with its '(continued)' table."""
    out: dict[str, Series] = {}
    found = False
    for t in _TAB.finditer(doc):
        head = _heading_before(doc, t.start()).lower()
        key = head.rsplit("commercial banks in the united states", 1)
        if len(key) != 2 or "domestically" in key[0][-60:] or "foreign" in key[0][-60:]:
            continue
        tail = key[1]
        if "seasonally adjusted" not in tail or "not seasonally" in tail or "billions" not in tail:
            continue
        rows = _table_rows(t.group(0))
        cols = _month_cols(rows)
        if cols is None:
            continue
        found = True
        _take(rows, cols, out)
        if all(k in out for k in LINES):
            break
    if not found:
        return {}
    return out


def _month_cols(rows: Sequence[Sequence[str]]) -> dict[int, int] | None:
    """Column position -> month index, from the first row with 'YYYY Mon' heads."""
    for r in rows[:4]:
        cols = {}
        for i, c in enumerate(r):
            mt = _HEAD.match(c)
            if mt and mt.group(2) in MONTHS:
                cols[i] = mi(int(mt.group(1)), MONTHS[mt.group(2)] + 1)
        if cols:
            return cols
    return None


def _take(rows: Sequence[Sequence[str]], cols: Mapping[int, int], out: dict[str, Series]) -> None:
    """Fill out[line] from the rows whose label names a line. A label cell may carry the line
    number in its own cell (newer layout) or in the label text (older layout); values follow."""
    for r in rows:
        if not r:
            continue
        # label = first cell that is not a bare line number
        li = 0
        while li < len(r) and re.fullmatch(r"\d+", r[li] or ""):
            li += 1
        if li >= len(r):
            continue
        line = _line_of(_label(r[li]))
        if line is None or line in out:
            continue
        vals = r[li + 1 :]  # value cells follow the label; the head row is [Account, month1, ..]
        s: Series = {}
        for pos, m in cols.items():
            j = pos - 1
            if 0 <= j < len(vals) and _NUM.match(vals[j]):
                s[m] = float(vals[j].replace(",", ""))
        if s:
            out[line] = s


# --- archive vintages ---


def archive_vintages(rel: Mapping[int, Mapping[str, Series]], line: str) -> dict[int, Series]:
    """{release month: parsed release} -> {vintage month V: {obs month j: value}} where V's
    value for j comes from the newest release month <= V that prints j."""
    out: dict[int, Series] = {}
    cur: Series = {}
    for v in sorted(rel):
        cur = {**cur, **rel[v].get(line, {})}  # newer release overrides
        out[v] = dict(cur)
    return out


def printed_by(rel: Mapping[int, Mapping[str, Series]], v: int, line: str) -> set[int]:
    """Months the release of month v itself prints for the line."""
    return set(rel.get(v, {}).get(line, {}))


# --- fetch ---


def _get(url: str) -> bytes:  # pragma: no cover - network
    cmd = ["curl", "-sS", "-f", "-L", "-m", "180", "-A", AGENT, url]
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def _save(root: Path, rel: str, data: bytes, url: str) -> None:  # pragma: no cover - disk
    from grimstrade.cache import write_once

    stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_once(root, rel, data, url)
    line = {"path": rel, "fetched_at": stamp, "url": url, "bytes": len(data),
            "sha256": sha256(data).hexdigest()}  # fmt: skip
    with (root / DIR / "manifest.jsonl").open("a") as f:
        f.write(json.dumps(line, sort_keys=True) + "\n")


def fetch() -> None:  # pragma: no cover - network
    from grimstrade.cache import cache_root

    root = cache_root()
    (root / DIR).mkdir(parents=True, exist_ok=True)
    lst = f"{DIR}/releaseDates.json"
    if not (root / lst).exists():
        _save(root, lst, _get(BASE + "releaseDates.json"), BASE + "releaseDates.json")
        time.sleep(DELAY)
    picks = month_last(release_dates((root / lst).read_text(encoding="utf-8-sig")))
    print(f"{len(picks)} releases to fetch", flush=True)
    for m in sorted(picks):
        d = picks[m]
        rel = f"{DIR}/releases/{d}/index.htm"
        if not (root / rel).exists():
            _save(root, rel, _get(f"{BASE}{d}/"), f"{BASE}{d}/")
            time.sleep(DELAY)
        doc = (root / rel).read_text(encoding="utf-8", errors="replace")
        sub = f"{DIR}/releases/{d}/h8.htm"
        if not parse_release(doc) and not (root / sub).exists():
            _save(root, sub, _get(f"{BASE}{d}/h8.htm"), f"{BASE}{d}/h8.htm")
            time.sleep(DELAY)
        print(d, flush=True)


def load_releases(root: Path) -> dict[int, dict[str, Series]]:  # pragma: no cover - cache
    picks = month_last(release_dates((root / DIR / "releaseDates.json").read_text("utf-8-sig")))
    out = {}
    for m, d in picks.items():
        p = root / DIR / "releases" / d
        doc = (p / "index.htm").read_text(encoding="utf-8", errors="replace")
        r = parse_release(doc)
        if not r and (p / "h8.htm").exists():
            r = parse_release((p / "h8.htm").read_text(encoding="utf-8", errors="replace"))
        out[m] = r
    return out


# --- comparison ---

# The Board's own H.8 series code of each line. The P8 keys that wide-60's frozen combine
# functions expect come from p8sub's map, so no P8 code is written in this lane's code.
BOARD_CODE = {"LTD": "B1072NCBAM", "DEP": "B1058NCBAM", "BOR": "B3094NCBAM"}


def _p8_ids() -> dict[str, str]:
    import p8sub

    by = {s.name: k for k, s in p8sub.SOURCES.items() if s.rel == "H8"}
    return {k: by[c] for k, c in BOARD_CODE.items()}


P8_IDS = _p8_ids()
P8_SCALE = {"LTD": 1.0, "DEP": 1.0, "BOR": 1000.0}  # P8 served borrowings in USD millions
PUBLISHED = {"2": ("+5.1201", "+2.02", 74), "2c": ("+1.1459", "+0.62", 158)}


def as_p8_units(av: Mapping[str, Mapping[int, Series]]) -> dict[str, dict[int, Series]]:
    """Archive vintages per line (billions) -> per P8 id in the units wide-60's combine
    functions expect (borrowings in millions)."""
    return {
        P8_IDS[k]: {v: {j: x * P8_SCALE[k] for j, x in s.items()} for v, s in vs.items()}
        for k, vs in av.items()
    }


def input_match(
    p8v: Mapping[int, Series],
    arch: Mapping[int, Series],
    printed: Mapping[int, set[int]],
    scale: float = 1.0,
) -> dict[str, object]:
    """Compare P8 vintage values with archive vintage values (both in the same units after
    `scale` divides the P8 side) over (vintage month, obs month) pairs in both; split by whether
    the vintage month's own release prints the obs month."""
    out: dict[str, object] = {}
    for part in ("printed", "older"):
        n = eq = 0
        worst = (0.0, -1, -1)
        for v in sorted(set(p8v) & set(arch)):
            for j in sorted(set(p8v[v]) & set(arch[v])):
                if (j in printed.get(v, set())) != (part == "printed"):
                    continue
                a, b = p8v[v][j] / scale, arch[v][j]
                n += 1
                eq += abs(a - b) < 0.05 + 1e-9
                r = abs(a - b) / abs(b) if b else float("inf")
                if r > worst[0]:
                    worst = (r, v, j)
        out[part] = {"pairs": n, "equal": eq, "max_rel": worst[0], "at": worst[1:]}
    return out


def _lab(m: int) -> str:
    y, mo = divmod(m, 12)
    return f"{y}-{mo + 1:02d}"


def match_line(name: str, st: Mapping[str, object]) -> str:
    parts = []
    for part in ("printed", "older"):
        d = st[part]
        assert isinstance(d, dict)
        at = d["at"]
        where = f" (vintage {_lab(at[0])}, month {_lab(at[1])})" if at[0] >= 0 else ""
        parts.append(
            f"{part}: {d['pairs']} pairs, equal at 0.1 bn {d['equal']}, "
            f"max rel diff {d['max_rel']:.4f}{where}"
        )
    return f"{name}: " + "; ".join(parts)


def p8_vintages(root: Path) -> dict[str, dict[int, Series]]:
    """wide-60's P8 H.8 vintages, keyed by public key (vintage headers carry P8's own ids;
    labels-3). P8-origin: read only to re-run W100's shown cells and check the recorded numbers
    (p8-slip-2; p8-gap-3), so `snaps.p8_guard` refuses the folder unless
    `GRIMSTRADE_P8_REPRODUCE` names W100, before it is listed."""
    import wide60 as w
    from snaps import p8_guard, p8_key

    vint: dict[str, dict[int, Series]] = {}
    for p in sorted(p8_guard(root / w.P8V, "W100").glob("*.csv")):
        for sid, v in w.parse_p8v(p.read_text()).items():
            vint.setdefault(p8_key(sid), {}).update(v)
    return vint


def main() -> None:  # pragma: no cover - needs the cache
    import zipfile

    import p8sub
    import wide60 as w
    from doserebuild1 import match_stats, stats_line
    from wide27 import parse_factors
    from wide28 import Spec, build, parse_daily
    from wide55 import Gate, cell, m_end, m_label
    from wide58 import keep, monthly, parse_p8_csv

    from grimstrade.cache import cache_root

    root = cache_root()
    rel = load_releases(root)
    parsed = sum(1 for r in rel.values() if all(k in r for k in LINES))
    av = {k: archive_vintages(rel, k) for k in LINES}
    printed = {k: {v: printed_by(rel, v, k) for v in rel} for k in LINES}
    arch = as_p8_units(av)

    vint = p8_vintages(root)

    head = [
        f"archive: {len(rel)} sampled releases (last release of each month "
        f"{_lab(min(rel))} .. {_lab(max(rel))}), all three lines parsed in {parsed}",
    ]
    for k in LINES:
        sid = P8_IDS[k]
        pv = vint.get(sid, {})
        head.append(
            match_line(
                f"input {k} (P8 vintages {_lab(min(pv))} .. {_lab(max(pv))}, {len(pv)})",
                input_match(pv, av[k], printed[k], P8_SCALE[k]),
            )
        )

    nc = tuple(P8_IDS[k] for k in ("LTD", "DEP", "BOR"))
    ak_p8 = w.asknown({s: vint[s] for s in nc}, w.noncore_share)
    ak_ar = w.asknown({s: arch[s] for s in nc}, w.noncore_share)
    akb_p8 = w.asknown({s: vint[s] for s in nc[:2]}, w.ltd_share)
    akb_ar = w.asknown({s: arch[s] for s in nc[:2]}, w.ltd_share)
    first2, first2c = min(ak_p8), min(akb_p8)
    ak_ar_rows = {m: x for m, x in ak_ar.items() if m >= first2}
    akb_ar_rows = {m: x for m, x in akb_ar.items() if m >= first2c}
    head += [
        f"archive as-known noncore dose: {_lab(min(ak_ar))} .. {_lab(max(ak_ar))} ({len(ak_ar)}"
        f" months; {sum(1 for m in ak_ar if m < first2)} before the published cell's first row "
        f"{_lab(first2)}, not regressed)",
        f"archive as-known large time / deposits dose: {_lab(min(akb_ar))} .. "
        f"{_lab(max(akb_ar))} ({len(akb_ar)} months; "
        f"{sum(1 for m in akb_ar if m < first2c)} before {_lab(first2c)}, not regressed)",
        stats_line("dose match, cell 2 (P8-based vs archive, cell rows)",
                   match_stats(ak_p8, ak_ar_rows)),
        stats_line("dose match, cell 2c (P8-based vs archive, cell rows)",
                   match_stats(akb_p8, akb_ar_rows)),
    ]  # fmt: skip

    def p8(sid: str) -> Series:
        return monthly(parse_p8_csv(p8sub.read_copy(root, f"{w.P8}/{sid}.csv")), 10**9)

    p100 = {s: p8(s) for s in nc}
    d100 = w.gap_dose(w.combine(p100, w.noncore_share))
    alt = w.gap_dose(w.combine({s: p100[s] for s in nc[:2]}, w.ltd_share))
    with zipfile.ZipFile(root / w.FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / w.DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=w.ROWS100[0], last=w.ROWS100[1])
    rows = build(mkt, daily, spec)
    g = Gate("W100", "noncore-funding", rows, d100, w.SEED100, w.SHIFTS, spec, -1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip
    r2 = keep(rows, first2, 10**9)
    r2c = keep(rows, first2c, 10**9)
    cells = [
        f"2. as known, archive vintages, rows {_lab(first2)} on: {cell(g, r2, dose=ak_ar_rows)}"
        f" (published, P8 vintages: b {PUBLISHED['2'][0]}, t {PUBLISHED['2'][1]}, n "
        f"{PUBLISHED['2'][2]}); re-run on P8 vintages: {cell(g, r2, dose=ak_p8)}; 2b. today's "
        f"dose, same rows: {cell(g, r2)}",
        f"2c. large time deposits / deposits as known, archive vintages, rows {_lab(first2c)} "
        f"on: {cell(g, r2c, dose=akb_ar_rows)} (published, P8 vintages: b {PUBLISHED['2c'][0]}, "
        f"t {PUBLISHED['2c'][1]}, n {PUBLISHED['2c'][2]}); re-run on P8 vintages: "
        f"{cell(g, r2c, dose=akb_p8)}; today's, same rows: {cell(g, r2c, dose=alt)}",
    ]
    out = ["# h8-cell-1: W100 as-known cells 2 and 2c from the Board's H.8 release archive", "",
           "Card research/cards/h8-cell-1.md; code research/lib/h8cell1.py (wide-60's frozen "
           "`asknown` and cell path). Archive pages under `<cache>/h8-cell-1/` (sha256 manifest). "
           "Shown cells only; W100's verdict is not re-decided.", "",
           "## Inputs and dose match", "", *[f"- {x}" for x in head], "",
           "## Cells (shown, not gating)", "", *[f"- {x}" for x in cells], ""]  # fmt: skip
    res = HERE.parent / "results" / "h8-cell-1.md"
    res.write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:] == ["fetch"]:
        fetch()
    else:
        main()
