"""Lane fed-text-1, gate W110 `fed-text-tone` (card research/cards/fed-text-1.md, pushed before
any number).

Does the long bond keep drifting over days +2 .. +20 after a scheduled FOMC statement in the
direction of the statement's change in hawkish tone? Tone = (H - D) / (H + D) from a fixed
noun-direction word list (the card's dictionary; no language model); dose = tone minus the
previous scheduled statement's tone. Outcome, statistic and placebo families are W105's
(`polsurp1`), with each event's dose carried to its placebo window (a text dose cannot be
re-measured on another day).

    uv run python -I research/lib/fedtext1.py dry    # dry run: counts and dose facts, no b or t
    uv run python -I research/lib/fedtext1.py real   # the one real run; writes the results file

Data (cached): statement pages fetched by `fedtext1_cal.py` (`fedtext1_cal.FT1_PIN`), the
calendar `research/results/fed-text-1-calendar.csv`, and W105's inputs (Treasury par curve,
French daily, cached Yahoo TLT read as it is); USMPD and Bauer-Swanson (`snaps.DW3_SFFED_PIN`)
for the descriptive join. Texts are read by code only; no text is written to the repo.
"""

from __future__ import annotations

import csv
import html
import math
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fedtext1_cal as cal  # noqa: E402
import gatenull6  # noqa: E402
import macro  # noqa: E402
import polsurp1 as ps  # noqa: E402

RESULTS = HERE.parent / "results" / "fed-text-1.md"
LAST = ps.LAST
W0, W1 = ps.W0, ps.W1
SHIFTS = ps.SHIFTS
NEAR_S, NEAR_R = ps.NEAR_S, ps.NEAR_R
N_R = 40
SEED_R = 11001
SIGN = -1  # predicted b < 0
CUT = date(2009, 1, 1)
WINDOW = 4  # tokens on either side of a target

# ----------------------------------------------------------------- the card's dictionary (frozen)

TARGET_UP = frozenset(
    [
        "inflation",
        "inflationary",
        "price",
        "prices",
        "wage",
        "wages",
        "cost",
        "costs",
        "compensation",
        "growth",
        "activity",
        "spending",
        "demand",
        "investment",
        "output",
        "production",
        "employment",
        "payrolls",
        "hiring",
        "economy",
        "economic",
        "labor",
        "utilization",
        "expectations",
    ]
)
TARGET_DOWN = frozenset(["unemployment", "slack", "underutilization", "jobless"])
UP = frozenset(
    [
        "increase",
        "increased",
        "increases",
        "increasing",
        "rise",
        "rises",
        "rising",
        "rose",
        "risen",
        "higher",
        "high",
        "elevated",
        "strong",
        "stronger",
        "strongly",
        "strength",
        "strengthen",
        "strengthened",
        "strengthening",
        "solid",
        "robust",
        "accelerate",
        "accelerated",
        "accelerating",
        "acceleration",
        "expand",
        "expanded",
        "expanding",
        "picked",
        "pickup",
        "firm",
        "firmed",
        "firming",
        "tight",
        "tighter",
        "tightening",
        "upward",
        "up",
        "brisk",
        "buoyant",
        "gain",
        "gains",
        "gained",
        "improve",
        "improved",
        "improving",
        "improvement",
        "advance",
        "advanced",
        "upside",
    ]
)
DOWN = frozenset(
    [
        "decrease",
        "decreased",
        "decreases",
        "decreasing",
        "decline",
        "declined",
        "declines",
        "declining",
        "fall",
        "falls",
        "falling",
        "fell",
        "fallen",
        "lower",
        "low",
        "subdued",
        "weak",
        "weaker",
        "weaken",
        "weakened",
        "weakening",
        "weakness",
        "soft",
        "softer",
        "softened",
        "softening",
        "softness",
        "slow",
        "slower",
        "slowed",
        "slowing",
        "slowdown",
        "slowly",
        "moderate",
        "moderated",
        "moderating",
        "moderation",
        "decelerate",
        "decelerated",
        "decelerating",
        "deceleration",
        "contract",
        "contracted",
        "contracting",
        "contraction",
        "ease",
        "eased",
        "easing",
        "down",
        "downward",
        "downside",
        "sluggish",
        "muted",
        "contained",
        "restrained",
        "deteriorate",
        "deteriorated",
        "deteriorating",
        "deterioration",
        "diminished",
        "reduced",
        "receded",
        "dampen",
        "damped",
    ]
)

SENT = re.compile(r"[.;?!]")
TOKEN = re.compile(r"[a-z]+")


def pairs(text: str) -> tuple[int, int]:
    """(H, D): target-direction pairs scoring +1 and -1 (the card's counting rule)."""
    h = d = 0
    for sent in SENT.split(text.lower()):
        tok = TOKEN.findall(sent)
        for i, w in enumerate(tok):
            if w in TARGET_UP:
                s = 1
            elif w in TARGET_DOWN:
                s = -1
            else:
                continue
            best = 0
            for dist in range(1, WINDOW + 1):
                hits = [tok[j] for j in (i - dist, i + dist) if 0 <= j < len(tok)]
                u = sum(x in UP for x in hits)
                dn = sum(x in DOWN for x in hits)
                if u and dn:
                    break  # tie at the nearest distance: nothing counts
                if u or dn:
                    best = 1 if u else -1
                    break
            if best * s > 0:
                h += 1
            elif best * s < 0:
                d += 1
    return h, d


def tone(h: int, d: int) -> float:
    return (h - d) / (h + d) if h + d else 0.0


# ----------------------------------------------------------------- text extraction

START = re.compile(
    r"For\s+(?:immediate\s+)?release(?:\s+at\s+\d{1,2}:\d{2}\s*[ap]\.?\s*m\.?\s*(?:[ECM][SD]T)?)?",
    re.I,
)
END = re.compile(
    r"Voting\s+for\b|Voting\s+in\s+favor\b|Voting\s+against\b|Implementation\s+Note\b|\d{4}\s+Monetary\s+policy\b"
    r"|Home\s*\||Last\s+[Uu]pdate|Board\s+of\s+Governors\s+of\s+the\s+Federal\s+Reserve\s+System"
    r"\s*\d|Related\s+Information|For\s+media\s+inquiries|Attachment",
)


def page_text(raw: str) -> str:
    """Visible text of a page, tags and scripts removed, whitespace collapsed."""
    t = re.sub(r"(?is)<(script|style|nav|header|footer)\b.*?</\1>", " ", raw)
    t = re.sub(r"(?is)<!--.*?-->", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t).strip()


def statement_text(raw: str) -> str:
    """The statement: from after the release line to before the vote line or page furniture."""
    t = page_text(raw)
    m = START.search(t)
    body = t[m.end() :] if m else t
    e = END.search(body)
    return (body[: e.start()] if e else body).strip()


# ----------------------------------------------------------------- data


@dataclass
class Stmt:
    day: date
    scheduled: bool
    words: int
    h: int
    d: int

    @property
    def tone(self) -> float:
        return tone(self.h, self.d)


def load_statements(root: Path | None = None) -> list[Stmt]:
    folder = (root or macro.cache_root()) / cal.FT1_PIN
    man = cal.manifest(root)
    out = []
    with cal.CALENDAR.open() as f:
        for r in csv.DictReader(f):
            if r["kind"] != "statement" or r["url"] not in man:
                continue
            raw = (folder / str(man[r["url"]]["file"])).read_text(errors="replace")
            text = statement_text(raw)
            h, d = pairs(text)
            out.append(
                Stmt(
                    date.fromisoformat(r["release_date"]),
                    r["scheduled"] == "yes",
                    len(TOKEN.findall(text.lower())),
                    h,
                    d,
                )
            )
    return sorted(out, key=lambda s: s.day)


@dataclass
class Design:
    ds: ps.Design
    stmts: list[Stmt]
    events: list[tuple[int, float]]  # (day0 position, dose)
    level: list[float]  # tone level at each event
    true_pos: list[int]


def build(root: Path | None = None) -> Design:
    ds = ps.build(root)
    stmts = load_statements(root)
    n = len(ds.cv.days)
    sched = [s for s in stmts if s.scheduled]
    events, level = [], []
    for prev, s in zip(sched[:-1], sched[1:], strict=True):
        p = ds.pos.get(s.day)
        if p is None or p - 1 < 0 or p + W1 > n - 1:
            continue
        events.append((p, s.tone - prev.tone))
        level.append(s.tone)
    return Design(ds, stmts, events, level, ds.true_pos)


def stat_pairs(
    ds: ps.Design,
    ev: Sequence[tuple[int, float]],
    c: np.ndarray | None = None,
    window: tuple[int, int] = (W0, W1),
    z: np.ndarray | None = None,
) -> tuple[float, float, int]:
    """The gate's statistic for (day0 position, dose) pairs: (b, HC1 t, n). One code path for
    the true events and every placebo."""
    c = ds.c20 if c is None else c
    x = [d for _, d in ev]
    y = [ps.window_sum(c, p, *window) for p, _ in ev]
    return ps.ols_hc1(y, x, z)


def shifted_pairs(
    ev: Sequence[tuple[int, float]], k: int, true_pos: Sequence[int], n: int
) -> list[tuple[int, float]]:
    """Family S: each event's window moved by k sessions with its own dose; dropped when within
    NEAR_S sessions of a true FOMC day0 or outside the loaded sessions."""
    keep = set(ps.shifted([p for p, _ in ev], k, true_pos, n, NEAR_S))
    return [(p + k, d) for p, d in ev if p + k in keep]


def weekday_pairs(
    ev: Sequence[tuple[int, float]], days: Sequence[date], true_pos: Sequence[int]
) -> tuple[list[list[tuple[int, float]]], int]:
    """Family R: W105's same-year same-weekday draws (`ps.weekday_draws`, the same pool, order of
    draws and random stream), kept aligned so each drawn session carries the dose of the event it
    replaces. Returns (draws of pairs, shortfall count over all draws)."""
    rng = np.random.default_rng(SEED_R)
    tp = np.asarray(sorted(true_pos))
    n = len(days)
    pool: dict[tuple[int, int], list[int]] = {}
    for i, d in enumerate(days):
        if i - 1 < 0 or i + W1 > n - 1 or np.abs(tp - i).min() < NEAR_R:
            continue
        pool.setdefault((d.year, d.weekday()), []).append(i)
    years = sorted({y for y, _ in pool})
    draws, short = [], 0
    for _ in range(N_R):
        left = {key: list(v) for key, v in pool.items()}
        out = []
        for p, dose in ev:
            y, w = days[p].year, days[p].weekday()
            order = sorted(years, key=lambda yr, y=y: (abs(yr - y), yr))  # type: ignore[misc]
            for yr in order:
                cand = left.get((yr, w), [])
                if cand:
                    if yr != y:
                        short += 1
                    out.append((cand.pop(int(rng.integers(len(cand)))), dose))
                    break
        draws.append(out)
    return draws, short


def placebos(
    fd: Design,
) -> tuple[list[list[tuple[int, float]]], list[list[tuple[int, float]]], int]:
    n = len(fd.ds.cv.days)
    fam_s = [shifted_pairs(fd.events, k, fd.true_pos, n) for k in SHIFTS]
    fam_r, short = weekday_pairs(fd.events, fd.ds.cv.days, fd.true_pos)
    return fam_s, fam_r, short


def regime_line(fd: Design) -> str:
    ds = fd.ds
    dates = [ds.cv.days[p] for p, _ in fd.events]
    x = [d for _, d in fd.events]
    y = [ps.window_sum(ds.c20, p, W0, W1) for p, _ in fd.events]
    rf = gatenull6.regime_flag(dates, x, y, SIGN, cut=CUT)
    return gatenull6.dry_run_line("W110", rf, SIGN)


def dry() -> None:
    fd = build()
    ds = fd.ds
    st = fd.stmts
    w = np.array([s.words for s in st])
    print(
        f"statements with text {len(st)} ({st[0].day} .. {st[-1].day}); scheduled "
        f"{sum(s.scheduled for s in st)}"
    )
    print(f"words per text: min {w.min()} median {int(np.median(w))} max {w.max()}")
    short = [s.day.isoformat() for s in st if s.words < 40]
    print(f"texts under 40 words: {len(short)} {short[:10]}")
    ev = fd.events
    x = np.array([d for _, d in ev])
    print(f"events {len(ev)} {ds.cv.days[ev[0][0]]} .. {ds.cv.days[ev[-1][0]]}")
    sched = [s for s in st if s.scheduled]
    print(
        f"scheduled statements with H + D = 0: {sum(s.h + s.d == 0 for s in sched)} of "
        f"{len(sched)}; before 2000: {sum(s.h + s.d == 0 for s in sched if s.day.year < 2000)}"
        f" of {sum(s.day.year < 2000 for s in sched)}"
    )
    print(f"dose SD {x.std(ddof=1):.3f}, acf1 across events {ps.acf1(list(x)):+.3f}")
    fam_s, fam_r, short_n = placebos(fd)
    ns = [len(s) for s in fam_s]
    nr = [len(s) for s in fam_r]
    print(f"family S events per calendar: min {min(ns)} max {max(ns)}")
    print(f"family R events per draw: min {min(nr)} max {max(nr)}; shortfall {short_n}")
    print(regime_line(fd))


def other_pairs(
    fd: Design, days: Sequence[date], r: np.ndarray, ev: Sequence[tuple[int, float]]
) -> tuple[list[float], list[float]]:
    """(dose, outcome) on another calendar: day0 located there by date, window W0..W1 of its own
    sessions; events whose day0 is not a session there are skipped."""
    idx = {d: i for i, d in enumerate(days)}
    c = ps.cumsum0(r)
    xs, ys = [], []
    for p, dose in ev:
        d0 = fd.ds.cv.days[p]
        if d0 in idx:
            xs.append(dose)
            ys.append(ps.window_sum(c, idx[d0], W0, W1))
    return xs, ys


def usmpd_statements(root: Path | None = None) -> dict[date, dict[str, float]]:
    """USMPD Statements sheet: release day -> {'time': hours of day, 'UST2Y': value}."""
    import datawide2
    import snaps

    path = (root or macro.cache_root()) / snaps.DW3_SFFED_PIN / "USMPD.xlsx"
    rows = datawide2.read_xlsx_rows(path, "Statements")
    hdr = [str(h) for h in rows[0]]
    i_dt, i_2y = hdr.index("date_time"), hdr.index("UST2Y")
    out: dict[date, dict[str, float]] = {}
    for r in rows[1:]:
        d = cal.excel_date(r[0]) if r else None
        if d is None:
            continue
        dt = r[i_dt] if len(r) > i_dt else None
        v = r[i_2y] if len(r) > i_2y else None
        hours = 24 * (dt % 1) if isinstance(dt, (int, float)) else math.nan
        out[d] = {"time": hours, "UST2Y": v if isinstance(v, (int, float)) else math.nan}
    return out


def bauer_swanson(root: Path | None = None) -> dict[date, float]:
    """Bauer-Swanson FOMC (update 2023): announcement day -> MPS."""
    import datawide2
    import snaps

    path = (
        (root or macro.cache_root()) / snaps.DW3_SFFED_PIN / "monetary-policy-surprises-data.xlsx"
    )
    rows = datawide2.read_xlsx_rows(path, "FOMC (update 2023)")
    hdr = [str(h) for h in rows[0]]
    i_m = hdr.index("MPS")
    out = {}
    for r in rows[1:]:
        d = cal.excel_date(r[0]) if r else None
        v = r[i_m] if r and len(r) > i_m else None
        if d is not None and isinstance(v, (int, float)) and v == v:
            out[d] = float(v)
    return out


def corr(a: Sequence[float] | np.ndarray, b: Sequence[float] | np.ndarray) -> tuple[float, int]:
    x, y = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ok = np.isfinite(x) & np.isfinite(y)
    return float(np.corrcoef(x[ok], y[ok])[0, 1]), int(ok.sum())


def calendar_lines() -> list[str]:
    with cal.CALENDAR.open() as f:
        rows = list(csv.DictReader(f))
    st = [r for r in rows if r["kind"] == "statement"]
    mi = [r for r in rows if r["kind"] == "minutes"]
    out = [
        f"- Statements {len(st)} ({st[0]['release_date']} .. {st[-1]['release_date']}): "
        f"scheduled {sum(r['scheduled'] == 'yes' for r in st)}, unscheduled "
        f"{sum(r['scheduled'] == 'no' for r in st)}, after the survey-2 calendar (2026, not "
        f"classified) {sum(r['scheduled'] == '-' for r in st)}; fetched (released on or before "
        f"{LAST}) {sum(r['sha256'] != '-' for r in st)}.",
        f"- Statement release times on the page ('For release at'): "
        f"{sum(r['release_time_et'] != '-' for r in st)} pages; "
        + ", ".join(
            f"{t} {n}"
            for t, n in sorted(
                {
                    t: sum(r["release_time_et"] == t for r in st)
                    for t in {r["release_time_et"] for r in st}
                    if t != "-"
                }.items()
            )
        )
        + "; the rest say 'For immediate release' (no time).",
    ]
    lag = sorted(
        (date.fromisoformat(r["release_date"]) - date.fromisoformat(r["meeting_id"])).days
        for r in mi
        if r["release_date"] != "-"
    )
    basis = {b: sum(r["release_basis"] == b for r in mi) for b in {r["release_basis"] for r in mi}}
    out.append(
        f"- Minutes {len(mi)} (meetings {mi[0]['meeting_id']} .. {mi[-1]['meeting_id']}), dated "
        + ", ".join(f"{k} {v}" for k, v in sorted(basis.items()))
        + f"; release minus meeting id: min {lag[0]}, median {lag[len(lag) // 2]}, max "
        f"{lag[-1]} days."
    )
    for lo, hi in ((1993, 2004), (2005, 2026)):
        sub = sorted(
            (date.fromisoformat(r["release_date"]) - date.fromisoformat(r["meeting_id"])).days
            for r in mi
            if r["release_date"] != "-" and lo <= int(r["meeting_id"][:4]) <= hi
        )
        out.append(
            f"  - meetings {lo}-{hi}: {len(sub)} minutes, lag median {sub[len(sub) // 2]} "
            f"(min {sub[0]}, max {sub[-1]}) days"
        )
    return out


def real() -> None:
    fd = build()
    ds = fd.ds
    ev = fd.events
    b, t, n = stat_pairs(ds, ev)
    fam_s, fam_r, short = placebos(fd)
    ts_s = [stat_pairs(ds, s)[1] for s in fam_s]
    ts_r = [stat_pairs(ds, s)[1] for s in fam_r]
    rk_s, rk_r = ps.rank_pred(t, ts_s, SIGN), ps.rank_pred(t, ts_r, SIGN)
    ok = b < 0 and t <= -2 and rk_s <= 2 and rk_r <= 2
    verdict = "PASS (kill-only, unreplicated)" if ok else "FAIL"
    x = np.array([d for _, d in ev])
    sched = [s for s in fd.stmts if s.scheduled]
    out = [
        "# fed-text-1: W110 `fed-text-tone`, the real run",
        "",
        "Card `research/cards/fed-text-1.md`; written by `research/lib/fedtext1.py real`.",
        "",
        f"- Statements with text {len(fd.stmts)} (scheduled {len(sched)}); events {n} "
        f"({ds.cv.days[ev[0][0]]} .. {ds.cv.days[ev[-1][0]]}); dose (tone change) SD "
        f"{x.std(ddof=1):.3f}, acf1 {ps.acf1(list(x)):+.3f}; tone level mean "
        f"{np.mean(fd.level):+.3f}, SD {np.std(fd.level, ddof=1):.3f}.",
        f"- **Gate: 20-year par bond excess return, days +2 .. +20, on the tone change: b "
        f"{b:+.3f} % per unit of tone ({b * x.std(ddof=1):+.3f} % per dose SD), HC1 t {t:+.2f} "
        f"(predicted b < 0).**",
        f"- Family S (40 shifted calendars, k = +-3 .. +-41 odd, doses carried): rank {rk_s} of "
        f"41; " + ps.null_text(ts_s),
        f"- Family R (40 same-weekday draws, seed {SEED_R}; shortfall {short}): rank {rk_r} of "
        f"41; " + ps.null_text(ts_r),
        f"- **Verdict: {verdict}.**",
        f"- {regime_line(fd)}",
        "",
        "Shift-by-shift t (family S): "
        + ", ".join(f"{k:+d}: {v:+.2f}" for k, v in zip(SHIFTS, ts_s, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| # | Cell | b | HC1 t | n |",
        "|---|---|---:|---:|---:|",
    ]

    def row(i: str, name: str, r: tuple[float, float, int]) -> None:
        out.append(f"| {i} | {name} | {r[0]:+.3f} | {r[1]:+.2f} | {r[2]} |")

    lev = [(p, lv) for (p, _), lv in zip(ev, fd.level, strict=True)]
    row("1", "dose: tone level", stat_pairs(ds, lev))
    row("2", "2-year par bond excess return", stat_pairs(ds, ev, c=ds.c2))
    row("3", "10-year par bond excess return", stat_pairs(ds, ev, c=ds.c10))
    tdays, tpx = ps.load_tlt()
    bill_at = {d: ds.cv.y3m[i] for i, d in enumerate(ds.cv.days)}
    last_bill, bills = math.nan, []
    for d in tdays:
        last_bill = bill_at.get(d, last_bill)
        bills.append(last_bill)
    tr = np.full(len(tdays), np.nan)
    for i in range(1, len(tdays)):
        dd = (tdays[i] - tdays[i - 1]).days
        tr[i] = 100 * (tpx[i] / tpx[i - 1] - 1) - bills[i - 1] * dd / 365
    ev_tlt = [(p, d) for p, d in ev if ds.cv.days[p + 1] >= tdays[0]]
    xs, ys = other_pairs(fd, tdays, tr, ev_tlt)
    row(
        "4",
        f"TLT excess return (cached Yahoo), events from {ds.cv.days[ev_tlt[0][0]]}",
        ps.ols_hc1(ys, xs),
    )
    fdays, mkt = ps.load_french()
    xs, ys = other_pairs(fd, fdays, np.concatenate([[np.nan], mkt[1:]]), ev)
    row("5", "US market (French Mkt-RF), no sign predicted", ps.ols_hc1(ys, xs))
    row("6", "day-0 pricing: 20-year bond, days 0 .. +1", stat_pairs(ds, ev, window=(0, 1)))
    z7 = np.array([[ds.dose2[p]] for p, _ in ev])
    row("7", "control: day-0 2-year par yield change (W105's dose)", stat_pairs(ds, ev, z=z7))
    um = usmpd_statements()
    z8 = np.array([[um.get(ds.cv.days[p], {}).get("UST2Y", math.nan)] for p, _ in ev])
    row("8", "control: USMPD statement-window UST2Y", stat_pairs(ds, ev, z=z8))
    for name, lo, hi in (
        ("events 1994-2007", date(1994, 1, 1), date(2007, 12, 31)),
        ("events 2008-2025", date(2008, 1, 1), LAST),
        ("statements from 2000", date(2000, 1, 1), LAST),
    ):
        row("9", name, stat_pairs(ds, [(p, d) for p, d in ev if lo <= ds.cv.days[p] <= hi]))
    row("10", "window +2 .. +10", stat_pairs(ds, ev, window=(2, 10)))

    out += ["", "## Part A: calendar and join (descriptive)", ""]
    out += calendar_lines()
    bs = bauer_swanson()
    sdays = [s.day for s in fd.stmts]
    ssched = [s.day for s in sched]
    times = [um[d]["time"] for d in sdays if d in um and math.isfinite(um[d]["time"])]
    out.append(
        f"- Join: of {len(sdays)} fetched statements ({len(ssched)} scheduled), USMPD Statements "
        f"has {sum(d in um for d in sdays)} ({sum(d in um for d in ssched)} scheduled) on the same "
        f"day; Bauer-Swanson FOMC (update 2023, to 2023) has {sum(d in bs for d in sdays)} "
        f"({sum(d in bs for d in ssched)} scheduled). USMPD release hour (ET) on the joined days: "
        + ", ".join(
            f"{h:02d}h {sum(int(round(v * 4)) // 4 == h for v in times)}"
            for h in sorted({int(round(v * 4)) // 4 for v in times})
        )
        + "."
    )
    days_ev = [ds.cv.days[p] for p, _ in ev]
    r1 = corr(x, [ds.dose2[p] for p, _ in ev])
    r2 = corr(x, [um.get(d, {}).get("UST2Y", math.nan) for d in days_ev])
    r3 = corr(x, [bs.get(d, math.nan) for d in days_ev])
    out.append(
        f"- Correlation of the tone change with: the day-0 2-year par change {r1[0]:+.2f} "
        f"(n {r1[1]}); USMPD statement-window UST2Y {r2[0]:+.2f} (n {r2[1]}); Bauer-Swanson MPS "
        f"{r3[0]:+.2f} (n {r3[1]}). (Statistics only; no USMPD or Bauer-Swanson row is printed.)"
    )
    text = "\n".join(out) + "\n"
    RESULTS.write_text(text)
    print(text)


def _main(argv: Sequence[str]) -> None:
    cmd = argv[1] if len(argv) > 1 else "dry"
    if cmd == "dry":
        dry()
    elif cmd == "real":
        real()
    elif cmd == "check":
        check()


def check() -> None:
    """Extraction check: word counts and first/last words of each text (no tone)."""
    folder = macro.cache_root() / cal.FT1_PIN
    for r in sorted(cal.manifest().values(), key=lambda r: str(r["file"])):
        t = statement_text((folder / str(r["file"])).read_text(errors="replace"))
        words = t.split()
        print(
            f"{str(r['file'])[10:18]} {len(words):4d} | {' '.join(words[:6])} ... "
            f"{' '.join(words[-5:])}"
        )


if __name__ == "__main__":
    _main(sys.argv)
