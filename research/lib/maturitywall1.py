"""Lane maturity-wall-1, gate `maturity-wall` (W number from the lead; card pushed before any
number: research/cards/maturity-wall-1.md).

Predicted b > 0. Dose: s(q) = the Board's Z.1 series FL104140006.Q (non-financial corporate
business, short-term debt as a percentage of total debt), today's vintage (the Board's DDP
package, snapshot 2026-12-08); D(q) = s(q) minus the mean of s over q-20 .. q-1. Each quarter is
known on the first Z.1 release listed on the Board's release-dates page dated more than 45 days
after the quarter's end (quarters whose release is listed); earlier quarters at the quarter's end
plus L_max days (the longest listed lag). Row m enters at the end of m+1; X(m) = D of the latest
quarter known by then. Outcome French Mkt-RF over m+2 .. m+13, NW 12; controls c12, c1, rv, ts
(10-year minus 3-month Treasury, monthly averages of m+1, H.15), ip (12-month log growth of
industrial production to month m, G.17). Real-time check: the dose as computed inside each
archived Z.1 release (2016-09 .. 2026-03).

    DRY=1 uv run python -I research/lib/maturitywall1.py   # dating, dose heads, nulls, revisions
    uv run python -I research/lib/maturitywall1.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import re
import sys
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
GID = "maturity-wall"
SEED = 8220
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
WIN = 20  # quarters in the trailing mean (five years)
FLOOR = 45  # days: a release is matched only to a quarter that ended more than this before it
LIST_BACK = 100  # days: quarters ending this close before the first listed release, or later
SERIES = "FL104140006.Q"
PARTS = ("FL104140005.Q", "FL104104005.Q")  # short-term debt; debt securities and loans
Z1_SNAP = "2026-12-08"
ARCHIVE = "maturity-wall-1/z1-archive/2026-12-08"
H15_SNAP = "2026-12-08"
G17_SNAP = "2026-12-08"
TEN, BILL = "RIFLGFCY10_N.M", "RIFSGFSM03_N.M"
IP = "IP.B50001.S"
BASE = ("c12", "c1", "rv")  # wide-28's controls, built by wide28.build

Quarterly = dict[date, float]  # quarter-end date -> value
Mon = dict[int, float]  # month index (12 * year + month - 1) -> value

_REL = re.compile(r'href="/releases/z1/(\d{8})/')
_QD = re.compile(r"^(\d{4}):Q([1-4])$")


def mi(y: int, mo: int) -> int:
    return y * 12 + mo - 1


def m_end(m: int) -> date:
    y, mo = divmod(m + 1, 12)
    return date(y, mo + 1, 1) - timedelta(days=1)


def q_end(y: int, q: int) -> date:
    return m_end(mi(y, 3 * q))


# --- release days ---


def release_days(html: str) -> list[date]:
    """Every Z.1 release day the release-dates page links (any file of the release), sorted."""
    out = {date(int(d[:4]), int(d[4:6]), int(d[6:])) for d in _REL.findall(html)}
    return sorted(out)


def first_release(qe: date, days: Sequence[date]) -> date | None:
    """The first listed release dated more than FLOOR days after the quarter's end."""
    for d in days:
        if (d - qe).days > FLOOR:
            return d
    return None


def known_days(
    quarters: Sequence[date], days: Sequence[date], lmax_only: bool = False
) -> tuple[dict[date, date], int, int]:
    """({quarter end: as-known day}, L_max in days, number of quarters dated by the list).
    Listed quarters: those ending no earlier than LIST_BACK days before the first listed
    release, with a listed release after them; the rest get quarter end + L_max."""
    listed: dict[date, date] = {}
    for qe in quarters:
        if qe >= days[0] - timedelta(days=LIST_BACK):
            d = first_release(qe, days)
            if d is not None:
                listed[qe] = d
    lmax = max((d - qe).days for qe, d in listed.items())
    out = {
        qe: (qe + timedelta(days=lmax) if lmax_only or qe not in listed else listed[qe])
        for qe in quarters
    }
    return out, lmax, 0 if lmax_only else len(listed)


# --- the dose ---


def continuous(s: Quarterly) -> Quarterly:
    """The values after the last gap longer than one quarter (year-end-only years dropped)."""
    ks = sorted(s)
    start = 0
    for i in range(1, len(ks)):
        if (ks[i] - ks[i - 1]).days > 100:
            start = i
    return {k: s[k] for k in ks[start:]}


def demeaned(s: Quarterly, win: int = WIN) -> Quarterly:
    """D(q) = s(q) minus the mean of s over the win quarters before (all present: continuous)."""
    ks = sorted(s)
    return {
        ks[i]: s[ks[i]] - float(np.mean([s[k] for k in ks[i - win : i]]))
        for i in range(win, len(ks))
    }


def step_dose(d: Quarterly, known: Mapping[date, date], first: int, last: int) -> Mon:
    """X(m) = d of the latest quarter whose as-known day is on or before the end of m+1."""
    order = sorted(d, key=lambda q: known[q])
    out: Mon = {}
    j = -1
    for m in range(first, last + 1):
        cut = m_end(m + 1)
        while j + 1 < len(order) and known[order[j + 1]] <= cut:
            j += 1
        if j >= 0:
            # the newest quarter among those known (a revision cannot make an older one newer)
            q = max(order[: j + 1])
            out[m] = d[q]
    return out


# --- archived releases ---


def parse_l103(text: str) -> Quarterly:
    """The share column of an archived release's `csv/l103.csv` (header `date,...`)."""
    lines = text.splitlines()
    head = [h.strip() for h in lines[0].split(",")]
    if SERIES in head:
        cols: tuple[int, ...] = (head.index(SERIES),)
    else:
        cols = (head.index(PARTS[0]), head.index(PARTS[1]))
    out: Quarterly = {}
    for line in lines[1:]:
        p = [x.strip() for x in line.split(",")]
        mm = _QD.match(p[0]) if p else None
        if not mm:
            continue
        try:
            v = [float(p[c]) for c in cols]
        except (ValueError, IndexError):
            continue
        out[q_end(int(mm.group(1)), int(mm.group(2)))] = v[0] if len(v) == 1 else 100 * v[0] / v[1]
    return out


def release_dose(s: Quarterly, win: int = WIN) -> tuple[date, float, float] | None:
    """(last quarter, its share, its dose computed inside this release)."""
    c = continuous(s)
    d = demeaned(c, win)
    if not d:
        return None
    q = max(d)
    return q, c[q], d[q]


def rt_dose(rel: Mapping[date, float], first: int, last: int) -> Mon:
    """X_rt(m) = the dose of the latest archived release dated on or before the end of m+1."""
    days = sorted(rel)
    out: Mon = {}
    for m in range(first, last + 1):
        ok = [d for d in days if d <= m_end(m + 1)]
        if ok:
            out[m] = rel[ok[-1]]
    return out


# --- controls ---


def monthly(vals: Mapping[date, float]) -> Mon:
    return {mi(d.year, d.month): v for d, v in vals.items()}


def add_controls(rows: dict, ten: Mon, bill: Mon, ip: Mon) -> dict:  # type: ignore[type-arg]
    """Add ts (month m+1) and ip (12-month log growth to m) to each row; drop rows without."""
    out = {}
    for m, (y, c) in rows.items():
        if m + 1 in ten and m + 1 in bill and m in ip and m - 12 in ip and ip[m - 12] > 0:
            cc = dict(c)
            cc["ts"] = ten[m + 1] - bill[m + 1]
            cc["ip"] = 100.0 * math.log(ip[m] / ip[m - 12])
            out[m] = (y, cc)
    return out


def main() -> None:  # pragma: no cover - needs the cache
    import fedboard
    import fedh15
    import gatenull6 as g6
    from snaps import FRENCH_PIN
    from wide27 import parse_factors
    from wide28 import Spec, build, fit, parse_daily
    from wide55 import Gate, cell, dose_head, m_label, result_block, run_gate
    from wide58 import keep

    from grimstrade.cache import cache_root

    root = cache_root()
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip") as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip") as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    z1 = fedboard.load(root, "Z1", Z1_SNAP, [SERIES, *PARTS])
    s = continuous(z1[SERIES])
    ratio = [
        abs(100 * z1[PARTS[0]][q] / z1[PARTS[1]][q] - s[q])
        for q in s
        if q in z1[PARTS[0]] and q in z1[PARTS[1]] and z1[PARTS[1]][q]
    ]
    days = release_days((root / ARCHIVE / "release-dates.htm").read_text("utf-8", "replace"))
    known, lmax, n_listed = known_days(sorted(s), days)
    known_l, _, _ = known_days(sorted(s), days, lmax_only=True)
    lags = sorted(
        (known[q] - q).days
        for q in s
        if q >= days[0] - timedelta(days=LIST_BACK) and first_release(q, days) is not None
    )
    d = demeaned(s)
    last_row = mi(2024, 9)
    x = step_dose(d, known, mi(1950, 1), last_row)
    first_row = min(m for m in x if all(m - k in x for k in SHIFTS))

    h15 = fedh15.parse((root / fedh15.DIR / H15_SNAP / fedh15.NAME).read_bytes(), [TEN, BILL])
    ten, bill = monthly(h15[TEN]), monthly(h15[BILL])
    ip = monthly(fedboard.load(root, "G17", G17_SNAP, [IP])[IP])

    spec = Spec(h=12, lags=12, ctrl=("c12", "c1", "rv", "ts", "ip"), first=first_row,
                last=last_row)  # fmt: skip
    rows = add_controls(build(mkt, daily, replace(spec, ctrl=BASE)), ten, bill, ip)
    g = Gate(GID, "maturity-wall", rows, x, SEED, SHIFTS, spec, +1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip

    # archived releases: the share and the dose as first published
    rel_dose: dict[date, float] = {}
    rev: list[tuple[date, date, float, float, float, float]] = []
    used_parts = 0
    for zp in sorted((root / ARCHIVE).glob("*/z1_csv_files.zip")):
        day = date(int(zp.parent.name[:4]), int(zp.parent.name[4:6]), int(zp.parent.name[6:]))
        with zipfile.ZipFile(zp) as zz:
            text = zz.read("csv/l103.csv").decode("latin-1")
        used_parts += SERIES not in text.splitlines()[0]
        r = release_dose(parse_l103(text))
        if r is None:
            continue
        q, sv, dv = r
        rel_dose[day] = dv
        if q in s and q in d:
            rev.append((day, q, sv, s[q], dv, d[q]))
    x_rt = rt_dose(rel_dose, first_row, last_row)
    rt_rows = {m: v for m, v in rows.items() if m in x_rt}
    sd_gate = float(np.std([x[m] for m in rows if m in x], ddof=1))
    rs = np.array([(a[2], a[3]) for a in rev])
    rd = np.array([(a[4], a[5]) for a in rev])
    rev_lines = [
        f"archived releases read {len(rev)} ({rev[0][0]} .. {rev[-1][0]}; last quarters "
        f"{rev[0][1]} .. {rev[-1][1]}); share column taken from the parts in {used_parts}",
        f"share, first release against today: corr {np.corrcoef(rs.T)[0, 1]:+.3f}, mean |diff| "
        f"{np.abs(rs[:, 0] - rs[:, 1]).mean():.3f} pp, largest "
        f"{np.abs(rs[:, 0] - rs[:, 1]).max():.3f} pp",
        f"dose, as computed in the release against today's: corr {np.corrcoef(rd.T)[0, 1]:+.3f}, "
        f"mean |diff| {np.abs(rd[:, 0] - rd[:, 1]).mean() / sd_gate:.2f} gate-row SD, largest "
        f"{np.abs(rd[:, 0] - rd[:, 1]).max() / sd_gate:.2f} SD",
        f"real-time rows {len(rt_rows)} ({m_label(min(rt_rows))} .. {m_label(max(rt_rows))})",
    ]

    ms = [m for m in sorted(rows) if m in x]
    xs = [x[m] for m in ms]
    ys = [rows[m][0] for m in ms]
    dts = [m_end(m + 1) for m in ms]
    ts_shift = [fit(rows, x, spec, k)[1] for k in SHIFTS]
    pw = g6.pre_window_check(x, ms, SHIFTS, ts_shift, lambda dd: fit(rows, dd, spec)[1])
    rf = g6.regime_flag(dts, xs, ys, +1)

    def step(sq: bool | None) -> g6.StepCheck:
        return g6.regime_step_check(xs, ys, dts, +1, "monthly", 12, sq)

    head = [
        f"Z.1 {SERIES} today's vintage ({Z1_SNAP}): continuous quarters {min(s)} .. {max(s)} "
        f"({len(s)}); largest |100 x parts ratio - series| {max(ratio):.4f} pp",
        f"release-dates page: {len(days)} listed releases {days[0]} .. {days[-1]}; quarters dated "
        f"by the list {n_listed}, lag median {lags[len(lags) // 2]} days, range {lags[0]} .. "
        f"{lags[-1]}; L_max {lmax} days (rule for the {len(s) - n_listed} other quarters)",
        f"dose D quarters {min(d)} .. {max(d)} ({len(d)})",
        *dose_head(g, (date(2009, 1, 1), date(1995, 7, 1)), ("c12", "rv", "ts", "ip")),
        "corr(dose, c1) {:+.3f} on gate rows".format(
            float(np.corrcoef(xs, [rows[m][1]["c1"] for m in ms])[0, 1])
        ),
        "#272 line with pre-window and rule (b): "
        + g6.dry_run_line(GID, rf, +1, pre=pw, step=step(None)),
        *rev_lines,
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# maturity-wall-1 dry run (dating, dose, nulls, revisions; no fit of the true "
               "dose)", "", *[f"- {h}" for h in head], ""]  # fmt: skip
        (RESULTS / "maturity-wall-1-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    r = run_gate(g)
    sc = step(bool(r["pass"]))
    rt = fit(rt_rows, x_rt, spec)
    ok = bool(r["pass"]) and sc.verdict != g6.B_KILLS and rt[0] > 0
    s3 = replace(spec, h=3, lags=3)
    rows3 = add_controls(build(mkt, daily, replace(s3, ctrl=BASE)), ten, bill, ip)
    xl = step_dose(d, known_l, mi(1950, 1), last_row)
    xraw = step_dose({q: s[q] for q in d}, known, mi(1950, 1), last_row)
    cells = [
        f"1. c12, c1, rv only: {cell(g, spec=replace(spec, ctrl=('c12', 'c1', 'rv')))}",
        f"2. no controls: {cell(g, spec=replace(spec, ctrl=()))}",
        f"3. horizon 3 months, NW 3: {cell(g, rows3, spec=s3)}",
        f"4. rows to 1995-06: {cell(g, keep(rows, 0, mi(1995, 6)))}; from 1995-07: "
        f"{cell(g, keep(rows, mi(1995, 7), 10**9))}; from 2012-07: "
        f"{cell(g, keep(rows, mi(2012, 7), 10**9))}",
        f"5. archived-vintage rows, real-time dose: b {rt[0]:+.4f}, t {rt[1]:+.2f}, n {rt[2]} "
        f"(condition (iii)); same rows, today's dose: {cell(g, rt_rows)}",
        f"6. raw share s as the dose: {cell(g, dose=xraw)}",
        f"7. every quarter dated by the L_max rule: {cell(g, dose=xl)}",
        f"8. without 2007-07 .. 2009-12: "
        f"{cell(g, keep(rows, 0, 10**9, (mi(2007, 7), mi(2009, 12))))}; "
        "without 2020-01 .. 2021-12: "
        f"{cell(g, keep(rows, 0, 10**9, (mi(2020, 1), mi(2021, 12))))}",
    ]
    res = result_block(g, r)[:-1]
    out = [
        "# Gate `maturity-wall` (maturity-wall-1; card research/cards/maturity-wall-1.md)", "",
        "Code `research/lib/maturitywall1.py`, one real run. Inputs: the Board's Z.1 package "
        f"(`fed-ddp/z1-{Z1_SNAP}/`), the Board's Z.1 release-dates page and archived release "
        f"data files (`{ARCHIVE}/`), H.15 and G.17 packages, cached French factors (no Yahoo "
        "file, no P8 file). Source: Board of Governors of the Federal Reserve System.", "",
        "## Dry run (as pushed before the real run)", "", *[f"- {h}" for h in head], "",
        "## Gate", "", *[f"- {h}" for h in res],
        f"- SQ-both: {'pass' if r['pass'] else 'fail'}",
        f"- {g6.step_check_text(sc)}",
        f"- real-time check (iii): b {rt[0]:+.4f} on {rt[2]} rows -> "
        f"{'met' if rt[0] > 0 else 'not met'}",
        f"- **{'PASS (kill-only)' if ok else 'FAIL'}**", "",
        "## Shown cells (not gating)", "", *[f"- {c}" for c in cells], "",
        "Earlier-dose t's: " + ", ".join(
            f"{k}: {t:+.2f}" for k, t in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
        "",
    ]  # fmt: skip
    (RESULTS / "maturity-wall.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
