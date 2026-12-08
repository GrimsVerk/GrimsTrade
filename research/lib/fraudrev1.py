"""Lane fraud-revelation-1, gate `fraud-revelation` (id W119, assigned by the lead at review;
card pushed before any count: research/cards/fraud-revelation-1.md).

French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's timing) on
D(m) = ln(1 + A3(m)) - ln(1 + A3(m-12)), A3 = the number of SEC Accounting and Auditing
Enforcement Releases (AAERs) published in months m-2 .. m (dated by the list's publish date);
controls c12, c1, rv; NW 2; predicted b > 0. Earlier-dose calendars k = 25, 27, ..., 103 months
(fallback k = 13 .. 52 if fewer than 150 rows); rows to 2025-08.

Only statistics are printed (no release, issuer or person). Inputs: the list pages fetched by
`fraudrev1_fetch.py` and cached French factors.

    DRY=1 uv run python -I research/lib/fraudrev1.py   # events, dose head, rho_k, regime, screen
    uv run python -I research/lib/fraudrev1.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import re
import sys
import zipfile
from collections.abc import Iterable, Mapping
from dataclasses import replace
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import FRENCH_PIN  # noqa: E402
from wide27 import mi, parse_factors  # noqa: E402
from wide28 import Spec, build, parse_daily  # noqa: E402
from wide55 import Gate, cell, dose_head, m_end, m_label, result_block  # noqa: E402
from wide58 import keep  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SNAP_DIR = "sec/fraud-revelation-1/2026-12-08"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
SHIFTS = tuple(range(25, 104, 2))  # the protocol's 40 earlier-dose calendars
SHIFTS_SHORT = tuple(range(13, 53))  # fallback (card) if fewer than MIN_ROWS rows
MIN_ROWS = 150
SEED = 5808
LAST = mi(2025, 8)  # no release published after 2025-08-31 is read
CUT = date(2017, 3, 1)
WAVE = (mi(2001, 10), mi(2004, 12))  # shown cell 7
SEC = "https://www.sec.gov"
AAER_LIST = SEC + "/enforcement-litigation/accounting-auditing-enforcement-releases?page={p}"
LIT_ARCH = SEC + "/litigation/litreleases/litrelarchive/litarchive{y}.shtml"
LIT_NEW = SEC + "/enforcement-litigation/litigation-releases?year={y}&month=All&page={p}"
LIT_ARCH_YEARS = range(1995, 2020)
LIT_NEW_YEARS = range(2020, 2026)
_MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
_MON = {m: i for i, m in enumerate(_MONTHS, 1)}

Event = tuple[int, date]  # (release number, publish date)

# --- parsing ------------------------------------------------------------------------------

_ROW = re.compile(r'<tr class="pr-list-page-row">(.*?)</tr>', re.S)
_TIME = re.compile(r'<time datetime="(\d{4})-(\d{2})-(\d{2})T')
_RELNO = re.compile(r'view-table_subfield_value">([^<]*)<')


def parse_list(html: str, prefix: str) -> tuple[list[Event], int]:
    """New-style SEC release list page -> events with a `<prefix>-<n>` release number (the
    smallest such number in the row), and the number of rows that had none or no date."""
    out: list[Event] = []
    skipped = 0
    for row in _ROW.findall(html):
        t = _TIME.search(row)
        nos = [
            int(n)
            for f in _RELNO.findall(row)
            for n in re.findall(rf"\b{prefix}-(\d+)", f, flags=re.I)
        ]
        if not t or not nos:
            skipped += 1
            continue
        out.append((min(nos), date(int(t[1]), int(t[2]), int(t[3]))))
    return out, skipped


_ARCH = re.compile(
    r">\s*LR-(\d+)\s*</a>\s*</td>\s*<td[^>]*>\s*([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})",
    re.S | re.I,
)


def parse_archive(html: str) -> tuple[list[Event], int]:
    """Old litigation-release archive page -> (LR number, date) events, and the number of
    `LR-` links whose date could not be read."""
    out = []
    for n, mon, d, y in _ARCH.findall(html):
        if mon.lower() in _MON:
            out.append((int(n), date(int(y), _MON[mon.lower()], int(d))))
    links = len(re.findall(r">\s*LR-\d+\s*</a>", html, flags=re.I))
    return out, links - len(out)


def last_page(html: str) -> int:
    ps = [int(p) for p in re.findall(r'href="\?[^"]*page=(\d+)', html)]
    return max(ps) if ps else 0


def dedup(events: Iterable[Event]) -> dict[int, date]:
    """Release number -> its earliest date."""
    out: dict[int, date] = {}
    for n, d in events:
        if n not in out or d < out[n]:
            out[n] = d
    return out


# --- counts and dose ----------------------------------------------------------------------


def monthly(ev: Mapping[int, date], last: int = LAST) -> dict[int, int]:
    out: dict[int, int] = {}
    for d in ev.values():
        m = mi(d.year, d.month)
        if m <= last:
            out[m] = out.get(m, 0) + 1
    return out


def coverage_start(a: Mapping[int, int], last: int = LAST) -> int | None:
    """January of the first calendar year all of whose 12 months have at least one event (card
    amendment 1: the first rule, every month up to `last`, failed on zero months in 2024-2025)."""
    if not a:
        return None
    for y in range(min(a) // 12, last // 12):
        if all(a.get(m, 0) > 0 for m in range(mi(y, 1), mi(y, 12) + 1)):
            return mi(y, 1)
    return None


def window_sum(a: Mapping[int, int], m0: int, w: int, last: int = LAST) -> dict[int, int]:
    return {m: sum(a.get(m - j, 0) for j in range(w)) for m in range(m0 + w - 1, last + 1)}


def yoy(a: Mapping[int, int], m0: int, w: int = 3, last: int = LAST) -> dict[int, float]:
    """D(m) = ln(1 + A_w(m)) - ln(1 + A_w(m-12)), months from m0 only."""
    s = window_sum(a, m0, w, last)
    return {m: math.log1p(v) - math.log1p(s[m - 12]) for m, v in s.items() if m - 12 in s}


def level(a: Mapping[int, int], m0: int, w: int = 3, last: int = LAST) -> dict[int, float]:
    return {m: math.log1p(v) for m, v in window_sum(a, m0, w, last).items()}


# --- pages to fetch -----------------------------------------------------------------------


def list_pages(n_aaer: int = 33) -> tuple[tuple[str, str], ...]:
    """The fixed pages: AAER list pages 0 .. n_aaer and the litigation archive years. The
    2020-2025 litigation list pages are found by `fraudrev1_fetch.py` from each year's pager."""
    a = tuple((f"aaer/page-{p:03d}.html", AAER_LIST.format(p=p)) for p in range(n_aaer + 1))
    lit = tuple((f"lit/archive-{y}.html", LIT_ARCH.format(y=y)) for y in LIT_ARCH_YEARS)
    return a + lit


# --- the gate -----------------------------------------------------------------------------


def load_events(root: Path) -> dict[str, object]:  # pragma: no cover - needs the cache
    base = root / SNAP_DIR
    aaer: list[Event] = []
    a_skip = 0
    for p in sorted((base / "aaer").glob("page-*.html")):
        ev, sk = parse_list(p.read_text(encoding="utf-8", errors="replace"), "AAER")
        aaer += ev
        a_skip += sk
    lit: list[Event] = []
    l_skip = 0
    for p in sorted((base / "lit").glob("archive-*.html")):
        html = p.read_text(encoding="utf-8", errors="replace")
        # 2007-2019 archive URLs redirect to the year-filtered new list (100 rows a page)
        ev, sk = parse_list(html, "LR") if _ROW.search(html) else parse_archive(html)
        lit += ev
        l_skip += sk
    for p in sorted((base / "lit").glob("list-*.html")):
        ev, sk = parse_list(p.read_text(encoding="utf-8", errors="replace"), "LR")
        lit += ev
        l_skip += sk
    return {"aaer": aaer, "a_skip": a_skip, "lit": lit, "l_skip": l_skip}


def describe(name: str, raw: list[Event], skip: int, ev: Mapping[int, date],
             a: Mapping[int, int], m0: int | None) -> str:  # fmt: skip
    per_year: dict[int, int] = {}
    for m, v in a.items():
        per_year[m // 12] = per_year.get(m // 12, 0) + v
    yrs = ", ".join(f"{y}: {v}" for y, v in sorted(per_year.items()))
    zero = sum(1 for m in range(m0, LAST + 1) if a.get(m, 0) == 0) if m0 is not None else -1
    return (
        f"{name}: {len(raw)} list rows parsed, {skip} rows without a number or date skipped, "
        f"{len(raw) - len(ev)} duplicates dropped, {len(ev)} events to 2025-08: "
        f"{sum(a.values())}; coverage start M0 {m_label(m0) if m0 is not None else 'none'}; "
        f"months with zero events from M0 {zero}; events per year {yrs}"
    )


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull6 as g6

    from grimstrade.cache import cache_root

    root = cache_root()
    e = load_events(root)
    ev_a = dedup(e["aaer"])  # type: ignore[arg-type]
    ev_l = dedup(e["lit"])  # type: ignore[arg-type]
    a, lcount = monthly(ev_a), monthly(ev_l)
    m0, m0l = coverage_start(a), coverage_start(lcount)
    assert m0 is not None, "no AAER coverage start"
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    d = yoy(a, m0)
    shifts = SHIFTS
    first = min(d) + max(shifts)
    if LAST - first + 1 < MIN_ROWS:
        shifts = SHIFTS_SHORT
        first = min(d) + max(shifts)
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=first, last=LAST)
    rows = build(mkt, daily, spec)
    g = Gate("W119", "fraud-revelation", rows, d, SEED, shifts, spec, +1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip

    def rule_b(rr: Mapping[int, tuple[float, dict[str, float]]], dose: Mapping[int, float],
               h: int, sq: bool | None) -> str:  # fmt: skip
        ms = [m for m in sorted(rr) if m in dose]
        sc = g6.regime_step_check([dose[m] for m in ms], [rr[m][0] for m in ms],
                                  [m_end(m + 1) for m in ms], +1, "monthly", h, sq)  # fmt: skip
        brk = f"{sc.break_date:%Y-%m}" if sc.break_date else "none"
        scope = "in scope" if sc.in_scope else f"out of scope ({sc.why_out})"
        return (f"{scope}; acf1 {sc.acf1:.3f}; Delta_x {sc.delta_x:+.2f}, Delta_y "
                f"{sc.delta_y:+.2f}; break {brk}; STEP {sc.step}; FLAG {sc.flag}; "
                f"verdict {sc.verdict}")  # fmt: skip

    head = [
        describe("AAERs", e["aaer"], e["a_skip"], ev_a, a, m0),  # type: ignore[arg-type]
        describe("litigation releases", e["lit"], e["l_skip"], ev_l, lcount, m0l),  # type: ignore[arg-type]
        f"earlier-dose calendars k {shifts[0]} .. {shifts[-1]} ({len(shifts)}); French Mkt-RF to "
        f"{m_label(max(mkt))}",
        *dose_head(g, (CUT,), ("c12", "rv")),
        f"rule (b) helper, gate (h 1; out of scope by its text): {rule_b(rows, d, 1, None)}",
    ]
    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# fraud-revelation-1 dry run (events, dose, nulls, regime line, screen; no "
               "dose-outcome fit)", "", "## W119 `fraud-revelation`", "",
               *[f"- {x}" for x in head], ""]  # fmt: skip
        (RESULTS / "fraud-revelation-1-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    from wide55 import run_gate

    r = run_gate(g)
    c: list[str] = []
    spec12 = replace(spec, h=12, lags=12)
    rows12 = build(mkt, daily, spec12)
    c.append(f"1. horizon 12 months, NW 12: {cell(g, rows12, spec=spec12)}; rule (b) helper "
             f"(descriptive): {rule_b(rows12, d, 12, None)}")  # fmt: skip
    if m0l is not None:
        c.append(f"2. litigation releases (M0 {m_label(m0l)}): {cell(g, dose=yoy(lcount, m0l))}")
    else:
        c.append("2. litigation releases: no coverage start (not computed)")
    c.append(f"3. twelve-month window YoY: {cell(g, dose=yoy(a, m0, w=12))}")
    c.append(f"4. level ln(1 + A3): {cell(g, dose=level(a, m0))}")
    c.append(f"5. no controls: {cell(g, spec=replace(spec, ctrl=()))}")
    spec_all = replace(spec, first=min(d))
    c.append(f"6. all dose rows {m_label(min(d))} .. 2025-08: "
             f"{cell(g, build(mkt, daily, spec_all), spec=spec_all)}")  # fmt: skip
    c.append(f"7. without 2001-10 .. 2004-12: {cell(g, keep(rows, 0, 10**9, WAVE))}")
    sq = bool(r["pass"])
    title = "# W119 `fraud-revelation` (fraud-revelation-1; card `cards/fraud-revelation-1.md`)"
    out = [title,
           "", "Code `research/lib/fraudrev1.py`, one real run. Inputs: SEC AAER list pages and "
           "litigation release pages (cached under `<cache>/sec/fraud-revelation-1/2026-12-08/`, "
           "downloaded 2026-12-08; source: U.S. Securities and Exchange Commission) and cached "
           "French factors (no Yahoo file).", "",
           "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
           "## Gate", "", *[f"- {x}" for x in result_block(g, r)],
           f"- rule (b) helper with the gate's SQ verdict (h 1): {rule_b(rows, d, 1, sq)}",
           "", "## Shown cells (not gating)", "", *[f"- {x}" for x in c], "",
           "Earlier-dose t's: " + ", ".join(
               f"{k}: {x:+.2f}" for k, x in zip(shifts, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
           ""]  # fmt: skip
    (RESULTS / "fraud-revelation.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
