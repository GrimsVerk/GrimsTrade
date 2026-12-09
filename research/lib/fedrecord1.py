"""Lane fed-record-tone-1, gate W120 `fed-record-tone` (card label "W-new") (card
research/cards/fed-record-tone-1.md, pushed before any number).

fed-text-1's frozen word list (`fedtext1.pairs`, `fedtext1.tone`), unchanged, on the FOMC
Record of Policy Actions 1967-1992 as a new era. Text unit: the domestic directive's first
paragraph, after policy-calendar-1's line-break rejoin (same decision, punctuation kept). Dose:
tone of a release's latest Record minus the previous release's. Dated by policy-calendar-1's
printed release dates. Outcome: W110's construction on the 10-year constant-maturity par bond
(H.15) minus the 3-month bill (H.15) carry, days +2 .. +20 after day 0. Placebos: forward-shifted
calendars (k = +21 .. +99) and same-weekday draws, both gating.

    uv run python -I research/lib/fedrecord1.py check  # extraction counts only (no tone)
    uv run python -I research/lib/fedrecord1.py dry    # dry run: counts and dose facts, no b or t
    uv run python -I research/lib/fedrecord1.py real   # the one real run; writes the results file

Texts are read by code only (no language model); nothing of a text is printed or written to the
repo: counts, dates and statistics only.
"""

from __future__ import annotations

import csv
import hashlib
import math
import re
import sys
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fedh15  # noqa: E402
import fedtext1 as ft  # noqa: E402
import policycal1 as pc  # noqa: E402
import polsurp1 as ps  # noqa: E402

RESULTS = HERE.parent / "results" / "fed-record-tone-1.md"
H15_SNAP = "2026-12-08"
FIRST, LAST = date(1966, 1, 1), date(1993, 12, 31)  # loaded sessions
W0, W1 = ps.W0, ps.W1  # days +2 .. +20 (W110's)
SHIFTS = tuple(range(21, 100, 2))  # family S: forward only, 40 calendars
BACK = tuple(-k for k in range(3, 42, 2))  # shown only (cell 13), not a null
NEAR_S, NEAR_R = ps.NEAR_S, ps.NEAR_R
N_R = 40
SEED_R = 13101
SIGN = -1  # predicted b < 0
MIN_TOKENS = 20
CAP_TOKENS = 600
INDENT = 3
REGIME_DAY = date(1976, 5, 24)  # first release under "a few days after the next meeting"

LEADIN = re.compile(
    r"the\s+following\s+(?:current\s+economic\s+policy|domestic\s+policy|economic\s+policy)"
    r"\s+directive",
    re.I,
)
LEADIN_ANY = re.compile(r"the\s+following\s+directive", re.I)
VOTE = pc.VOTE
WORD = re.compile(r"[A-Za-z]+")  # policycal1.rejoin's token (length >= 1)


# ----------------------------------------------------------------- rejoin with punctuation kept


@dataclass(frozen=True)
class Line:
    text: str
    indent: int
    page: int


def vocab0(root: Path | None = None) -> set[str]:
    """policy-calendar-1's `vocab0`: system word list + statement vocabulary + targets + direction
    words (as `policycal1.quality` builds it)."""
    return (
        pc.base_vocab()
        | pc.statement_vocab(root)
        | set(ft.TARGET_UP | ft.TARGET_DOWN)
        | set(ft.UP | ft.DOWN)
    )


def rejoin_lines(text: str, vocab: set[str]) -> tuple[list[Line], list[str]]:
    """`policycal1.rejoin`'s decision applied to the text with punctuation kept. Lines without a
    letter (blank lines, page numbers, date-and-page lines) are dropped first, as `rejoin` drops
    them. Returns (kept lines with indent and page, joined words)."""
    kept: list[tuple[str, int, int, list[tuple[int, int]]]] = []
    page = 0
    for raw in text.split("\n"):
        page += raw.count("\f")
        s = raw.replace("\f", "")
        spans = [(m.start(), m.end()) for m in WORD.finditer(s)]
        if not spans:
            continue
        kept.append((s, len(s) - len(s.lstrip(" ")), page, spans))
    toks = [[s[a:b].lower() for a, b in sp] for s, _, _, sp in kept]
    drop_first = [False] * len(kept)
    new_last: list[str | None] = [None] * len(kept)
    joined: list[str] = []
    for i in range(len(kept) - 1):
        a, b = toks[i], toks[i + 1]
        if not a or not b:
            continue
        j = a[-1] + b[0]
        if j in vocab and not (a[-1] in vocab and b[0] in vocab):
            a[-1] = j
            del b[0]
            new_last[i] = j
            drop_first[i + 1] = True
            joined.append(j)
    out: list[Line] = []
    for i, (s, ind, pg, sp) in enumerate(kept):
        t = s
        if new_last[i] is not None:
            a0, b0 = sp[-1]
            t = t[:a0] + str(new_last[i]) + t[b0:]
        if drop_first[i]:
            a0, b0 = sp[0]
            if len(sp) == 1 and new_last[i] is not None:  # cannot happen: a would be empty
                raise AssertionError("one-token line both joined and dropped")
            t = t[:a0] + " " * (b0 - a0) + t[b0:]
        out.append(Line(t, ind, pg))
    return out, joined


# ----------------------------------------------------------------- the text unit


@dataclass(frozen=True)
class Unit:
    text: str
    tokens: int
    end: str  # paragraph, vote, leadin, cap, eof
    leadin: str  # primary, fallback
    colon: bool  # a colon was found before the lead-in sentence's end


def _leadins(flat: str) -> tuple[list[re.Match[str]], str]:
    prim = list(LEADIN.finditer(flat))
    if prim:
        return prim, "primary"
    out = []
    for m in LEADIN_ANY.finditer(flat):
        nxt = ft.TOKEN.findall(flat[m.end() : m.end() + 200].lower())[:12]
        if "foreign" not in nxt:
            out.append(m)
    return out, "fallback"


def directive_unit(lines: Sequence[Line], last: bool = False) -> Unit | None:
    """The domestic directive's first paragraph (card rule). `last`: use the last lead-in (the
    combined 1967 text holds four Records; the April one is the release's latest)."""
    if not lines:
        return None
    starts, off = [], 0
    for ln in lines:
        starts.append(off)
        off += len(ln.text) + 1
    flat = "\n".join(ln.text for ln in lines)
    ms, kind = _leadins(flat)
    if not ms:
        return None
    m = ms[-1] if last else ms[0]
    nxt_lead = next((x.start() for x in ms if x.start() > m.start()), len(flat))
    period = flat.find(".", m.end())
    colon = flat.find(":", m.end())
    has_colon = colon >= 0 and (period < 0 or colon < period)
    begin = colon + 1 if has_colon else m.end()
    v = VOTE.search(flat, begin)
    stop, why = len(flat), "eof"
    if v and v.start() < stop:
        stop, why = v.start(), "vote"
    if nxt_lead < stop:
        stop, why = nxt_lead, "leadin"
    # line-by-line paragraph rule from `begin`
    li = max(i for i, s in enumerate(starts) if s <= begin)
    pieces: list[str] = []
    min_ind: dict[int, int] = {}
    prev_text = ""
    first = True
    for i in range(li, len(lines)):
        ln = lines[i]
        a = max(begin, starts[i]) - starts[i]
        b = min(stop, starts[i] + len(ln.text)) - starts[i]
        if starts[i] >= stop:
            break
        whole = a == 0
        seg = ln.text[a:b]
        if not WORD.search(seg):
            continue  # nothing of the unit on this line (e.g. the lead-in line ends at the colon)
        if (
            not first
            and whole
            and ln.page in min_ind
            and prev_text.rstrip().endswith(".")
            and ln.indent >= min_ind[ln.page] + INDENT
        ):
            stop, why = starts[i], "paragraph"
            break
        pieces.append(seg)
        min_ind[ln.page] = min(min_ind.get(ln.page, ln.indent), ln.indent)
        prev_text = seg
        first = False
    text = "\n".join(pieces)
    toks = ft.TOKEN.findall(text.lower())
    if len(toks) > CAP_TOKENS:
        # cut at the CAP_TOKENS-th token
        cut = len(text)
        for k, mm in enumerate(ft.TOKEN.finditer(text.lower()), start=1):
            if k == CAP_TOKENS:
                cut = mm.end()
                break
        text, why = text[:cut], "cap"
        toks = toks[:CAP_TOKENS]
    if len(toks) < MIN_TOKENS:
        return None
    return Unit(text, len(toks), why, kind, has_colon)


# ----------------------------------------------------------------- Records and releases


@dataclass
class Record:
    file: str
    meeting: date
    release: date
    evidence: str  # printed, rule-derived
    combined: bool  # the text layer is shared with other Records (1967)
    splits: int
    unit: Unit | None
    whole_h: int
    whole_d: int

    @property
    def tone(self) -> float | None:
        if self.unit is None:
            return None
        return ft.tone(*ft.pairs(self.unit.text))

    @property
    def whole_tone(self) -> float:
        return ft.tone(self.whole_h, self.whole_d)


def meeting_files(rows: Sequence[dict[str, str]]) -> list[tuple[str, date, str, str]]:
    """(record file, meeting date, release date or '', evidence) for the meeting Records with
    their own PDF, one per file (the card's 269), in meeting order."""
    seen: dict[str, tuple[str, date, str, str]] = {}
    for r in rows:
        f = r["record_file"]
        if r["kind"] != "meeting" or not f or f in seen:
            continue
        if pc.file_date(f) != date.fromisoformat(r["meeting_date"]):
            continue  # a meeting whose actions sit in another meeting's Record
        ev = "rule-derived" if r["evidence_type"].startswith("rule") else "printed"
        seen[f] = (f, pc.file_date(f), r["release_date"] if ev == "printed" else "", ev)
    return sorted(seen.values(), key=lambda x: x[1])


def date_rule_derived(items: Sequence[tuple[str, date, str, str]]) -> dict[str, date]:
    """Release date per file: printed, or (rule-derived) the next Record's printed date."""
    out: dict[str, date] = {}
    for i, (f, _, rel, ev) in enumerate(items):
        if ev == "printed":
            out[f] = date.fromisoformat(rel)
            continue
        nxt = next((x for x in items[i + 1 :] if x[3] == "printed"), None)
        if nxt is None:
            raise ValueError(f"no printed neighbour after {f}")
        out[f] = date.fromisoformat(nxt[2])
    return out


def load_records(root: Path | None = None) -> list[Record]:
    with pc.CALENDAR.open() as fh:
        rows = list(csv.DictReader(fh))
    items = meeting_files(rows)
    rel = date_rule_derived(items)
    vocab = vocab0(root)
    texts = {f: pc.load_text(f, root) for f, _, _, _ in items}
    digest = Counter(hashlib.sha256(t.encode()).hexdigest() for t in texts.values())
    out = []
    for f, meet, _, ev in items:
        t = texts[f]
        combined = digest[hashlib.sha256(t.encode()).hexdigest()] > 1
        lines, joined = rejoin_lines(t, vocab)
        unit = directive_unit(lines, last=combined)
        h, d = ft.pairs("\n".join(ln.text for ln in lines))
        out.append(Record(f, meet, rel[f], ev, combined, len(joined), unit, h, d))
    return out


@dataclass
class Release:
    day: date
    records: list[Record]

    @property
    def latest(self) -> Record | None:
        """The latest Record (by meeting) of the release that has a text unit."""
        withu = [r for r in self.records if r.unit is not None]
        return max(withu, key=lambda r: r.meeting) if withu else None


def releases(recs: Sequence[Record]) -> list[Release]:
    by: dict[date, list[Record]] = {}
    for r in recs:
        by.setdefault(r.release, []).append(r)
    return [Release(d, sorted(v, key=lambda r: r.meeting)) for d, v in sorted(by.items())]


# ----------------------------------------------------------------- returns and design


@dataclass
class Data:
    days: list[date]
    pos: dict[date, int]
    c10: np.ndarray
    c20: np.ndarray
    c1: np.ndarray
    r10: np.ndarray


H15_CODES = ("RIFLGFCY10_N.B", "RIFLGFCY20_N.B", "RIFLGFCY01_N.B", "RIFSGFSM03_N.B")


def load_data(root: Path | None = None) -> Data:
    # H.15 series by the Board's own codes (labels-3): 10-, 20-, 1-year yields, 3-month bill
    b10, b20, b1, b3m = (f"H.15 {c}" for c in H15_CODES)
    s = fedh15.load(root or pc.cache_root(), H15_SNAP, [b10, b20, b1, b3m])
    days = sorted(d for d in s[b10] if FIRST <= d <= LAST)
    bill = ps.ffill([s[b3m].get(d, math.nan) for d in days])
    y10 = [s[b10][d] for d in days]
    y20 = [s[b20].get(d, math.nan) for d in days]
    y1 = [s[b1].get(d, math.nan) for d in days]
    r10 = ps.excess_returns(days, y10, list(bill), 10)
    r20 = ps.excess_returns(days, y20, list(bill), 20)
    r1 = ps.excess_returns(days, y1, list(bill), 1)
    pos = {d: i for i, d in enumerate(days)}
    return Data(days, pos, ps.cumsum0(r10), ps.cumsum0(r20), ps.cumsum0(r1), r10)


def day0(days: Sequence[date], d: date) -> int | None:
    """Position of the first session on or after d."""
    lo, hi = 0, len(days)
    while lo < hi:
        mid = (lo + hi) // 2
        if days[mid] < d:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo < len(days) else None


@dataclass
class Event:
    pos: int
    dose: float
    level: float
    whole_dose: float
    meeting_pos: int
    n_records: int


@dataclass
class Design:
    data: Data
    recs: list[Record]
    rels: list[Release]
    events: list[Event]
    true_pos: list[int]
    moved: int  # releases whose day 0 is a later session than the release date


def build_design(recs: Sequence[Record], data: Data) -> Design:
    rels = releases(recs)
    n = len(data.days)
    true_pos, moved = [], 0
    for r in rels:
        p = day0(data.days, r.day)
        if p is not None:
            true_pos.append(p)
            moved += data.days[p] != r.day
    events: list[Event] = []
    prev: Record | None = None
    for r in rels:
        lt = r.latest
        if lt is None:
            continue
        p = day0(data.days, r.day)
        if prev is not None and p is not None and p - 1 >= 0 and p + W1 <= n - 1:
            mp = day0(data.days, lt.meeting)
            assert lt.tone is not None and prev.tone is not None and mp is not None
            events.append(
                Event(
                    p,
                    lt.tone - prev.tone,
                    lt.tone,
                    lt.whole_tone - prev.whole_tone,
                    mp,
                    len(r.records),
                )
            )
        prev = lt
    return Design(data, list(recs), rels, events, sorted(set(true_pos)), moved)


def stat_pairs(
    c: np.ndarray,
    ev: Sequence[tuple[int, float]],
    window: tuple[int, int] = (W0, W1),
    z: np.ndarray | None = None,
) -> tuple[float, float, int]:
    """The gate's statistic for (day-0 position, dose) pairs: (b, HC1 t, n). One code path for
    the true events and every placebo."""
    x = [d for _, d in ev]
    y = [ps.window_sum(c, p, *window) for p, _ in ev]
    return ps.ols_hc1(y, x, z)


def shifted_pairs(
    ev: Sequence[tuple[int, float]], k: int, true_pos: Sequence[int], n: int
) -> list[tuple[int, float]]:
    keep = set(ps.shifted([p for p, _ in ev], k, true_pos, n, NEAR_S))
    return [(p + k, d) for p, d in ev if p + k in keep]


def weekday_pairs(
    ev: Sequence[tuple[int, float]], days: Sequence[date], true_pos: Sequence[int]
) -> tuple[list[list[tuple[int, float]]], int]:
    """Family R: same-year same-weekday sessions at least NEAR_R from every true day 0 (W110's
    draw, this lane's seed and calendar), each carrying the dose of the event it replaces."""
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


def nw_t(y: Sequence[float], x: Sequence[float], lags: int = 1) -> tuple[float, float, int]:
    """OLS of y on [1, x], Newey-West (Bartlett) t of b with `lags` lags; rows with NaN dropped."""
    yy, xx = np.asarray(y, dtype=float), np.asarray(x, dtype=float)
    ok = np.isfinite(yy) & np.isfinite(xx)
    yy, xx = yy[ok], xx[ok]
    X = np.column_stack([np.ones(len(yy)), xx])
    n, k = X.shape
    xtx = np.linalg.inv(X.T @ X)
    beta = xtx @ X.T @ yy
    u = X * (yy - X @ beta)[:, None]
    s = u.T @ u
    for j in range(1, lags + 1):
        w = 1 - j / (lags + 1)
        g = u[j:].T @ u[:-j]
        s += w * (g + g.T)
    v = xtx @ s @ xtx * n / (n - k)
    return float(beta[1]), float(beta[1] / math.sqrt(v[1, 1])), n


def overlaps(pos: Sequence[int]) -> int:
    """Pairs of consecutive events whose +2..+20 windows share a session."""
    p = sorted(pos)
    return sum(1 for a, b in zip(p[:-1], p[1:], strict=True) if b + W0 <= a + W1)


# ----------------------------------------------------------------- runs


def era_name(d: date) -> str:
    for name, a, b in pc.ERAS:
        if a <= d <= b:
            return name
    return "?"


def check_lines(recs: Sequence[Record]) -> list[str]:
    out = [
        "era | Records | with a unit | tokens per unit min / median / max | end: paragraph, "
        "vote, leadin, cap, eof | lead-in fallback | no colon | splits per Record (median)"
    ]
    for name, a, b in pc.ERAS:
        rs = [r for r in recs if a <= r.meeting <= b]
        us = [r.unit for r in rs if r.unit is not None]
        tk = [u.tokens for u in us]
        ends = Counter(u.end for u in us)
        out.append(
            f"{name} | {len(rs)} | {len(us)} | "
            + (f"{min(tk)} / {int(np.median(tk))} / {max(tk)}" if tk else "-")
            + " | "
            + ", ".join(str(ends.get(e, 0)) for e in ("paragraph", "vote", "leadin", "cap", "eof"))
            + f" | {sum(u.leadin == 'fallback' for u in us)} | {sum(not u.colon for u in us)}"
            + f" | {int(np.median([r.splits for r in rs]))}"
        )
    none = [r.file for r in recs if r.unit is None]
    out.append(f"Records without a unit: {len(none)} {none}")
    return out


def check() -> None:
    print("\n".join(check_lines(load_records())))


def dry_lines(dz: Design) -> list[str]:
    recs, rels, ev, data = dz.recs, dz.rels, dz.events, dz.data
    x = np.array([e.dose for e in ev])
    us = [r for r in recs if r.unit is not None]
    hd0 = [r for r in us if r.unit is not None and sum(ft.pairs(r.unit.text)) == 0]
    multi = [r for r in rels if len(r.records) > 1]
    rd = [r for r in recs if r.evidence == "rule-derived"]
    rd_latest = sum(
        1 for rl in rels for r in rl.records if r.evidence == "rule-derived" and r is rl.latest
    )
    pairs = [(e.pos, e.dose) for e in ev]
    fam_s = [shifted_pairs(pairs, k, dz.true_pos, len(data.days)) for k in SHIFTS]
    fam_r, short = weekday_pairs(pairs, data.days, dz.true_pos)
    ns, nr = [len(s) for s in fam_s], [len(s) for s in fam_r]
    gaps = np.diff([e.pos for e in ev])
    return [
        f"meeting Records {len(recs)}; with a text unit {len(us)}; units with H + D = 0: "
        f"{len(hd0)} ({len([r for r in hd0 if r.meeting.year < 1970])} before 1970)",
        f"releases {len(rels)}; with several Records {len(multi)} "
        f"({sum(len(r.records) for r in multi)} Records); rule-derived Records {len(rd)}, "
        f"of which the latest of their release {rd_latest}",
        f"releases whose day 0 is a later session than the printed date: {dz.moved}",
        f"events {len(ev)} {data.days[ev[0].pos]} .. {data.days[ev[-1].pos]}; sessions between "
        f"events min {gaps.min()} median {int(np.median(gaps))}; overlapping window pairs "
        f"{overlaps([e.pos for e in ev])}",
        f"dose SD {x.std(ddof=1):.3f}, acf1 across events {ps.acf1(list(x)):+.3f}; tone level "
        f"acf1 {ps.acf1([e.level for e in ev]):+.3f}",
        f"family S (k = +21 .. +99) events per calendar: min {min(ns)} max {max(ns)}",
        f"family R events per draw: min {min(nr)} max {max(nr)}; shortfall {short}",
        "rule (b): out of scope (event rows, one-month outcome, no row after 2009); #272 line: "
        "not applicable (cut 2009)",
    ]


def dry() -> None:
    recs = load_records()
    dz = build_design(recs, load_data())
    print("\n".join(check_lines(recs) + dry_lines(dz)))


def real() -> None:
    recs = load_records()
    dz = build_design(recs, load_data())
    data, ev = dz.data, dz.events
    pairs = [(e.pos, e.dose) for e in ev]
    n_days = len(data.days)
    b, t, n = stat_pairs(data.c10, pairs)
    fam_s = [shifted_pairs(pairs, k, dz.true_pos, n_days) for k in SHIFTS]
    fam_r, short = weekday_pairs(pairs, data.days, dz.true_pos)
    ts_s = [stat_pairs(data.c10, s)[1] for s in fam_s]
    ts_r = [stat_pairs(data.c10, s)[1] for s in fam_r]
    rk_s, rk_r = ps.rank_pred(t, ts_s, SIGN), ps.rank_pred(t, ts_r, SIGN)
    ok = b < 0 and t <= -2 and rk_s <= 2 and rk_r <= 2
    verdict = "PASS (kill-only, unreplicated)" if ok else "FAIL"
    x = np.array([e.dose for e in ev])
    out = [
        "# fed-record-tone-1: gate W120 `fed-record-tone` (card label W-new), the real run",
        "",
        "Card `research/cards/fed-record-tone-1.md`; written by `research/lib/fedrecord1.py real`.",
        "",
        *[f"- {s}" for s in dry_lines(dz)],
        f"- **Gate: 10-year par bond excess return, days +2 .. +20, on the tone change: b "
        f"{b:+.3f} % per unit of tone ({b * x.std(ddof=1):+.3f} % per dose SD), HC1 t {t:+.2f}, "
        f"n {n} (predicted b < 0).**",
        f"- Family S (40 forward-shifted calendars, k = +21 .. +99 odd, doses carried): rank "
        f"{rk_s} of 41; " + ps.null_text(ts_s),
        f"- Family R (40 same-weekday draws, seed {SEED_R}; shortfall {short}): rank {rk_r} of "
        f"41; " + ps.null_text(ts_r),
        f"- **Verdict: {verdict}.**",
        "",
        "Shift-by-shift t (family S): "
        + ", ".join(f"{k:+d}: {v:+.2f}" for k, v in zip(SHIFTS, ts_s, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| # | Cell | b | t | n |",
        "|---|---|---:|---:|---:|",
    ]

    def row(i: str, name: str, r: tuple[float, float, int]) -> None:
        out.append(f"| {i} | {name} | {r[0]:+.3f} | {r[1]:+.2f} | {r[2]} |")

    row("1", "dose: tone level", stat_pairs(data.c10, [(e.pos, e.level) for e in ev]))
    row("2", "20-year par bond (H.15 20-year; windows with data)", stat_pairs(data.c20, pairs))
    row("3", "1-year par bond", stat_pairs(data.c1, pairs))
    fdays, mkt = ps.load_french(pc.cache_root())
    fidx = {d: i for i, d in enumerate(fdays)}
    cm = ps.cumsum0(np.concatenate([[np.nan], mkt[1:]]))
    xs = [e.dose for e in ev if data.days[e.pos] in fidx]
    ys = [ps.window_sum(cm, fidx[data.days[e.pos]], W0, W1) for e in ev if data.days[e.pos] in fidx]
    row("4", "US market (French Mkt-RF), no sign predicted", ps.ols_hc1(ys, xs))
    row("5", "release pricing: 10-year, days 0 .. +1", stat_pairs(data.c10, pairs, window=(0, 1)))
    row(
        "6",
        "releases before 1976-05-24 (90- and 45-day rules)",
        stat_pairs(data.c10, [(e.pos, e.dose) for e in ev if data.days[e.pos] < REGIME_DAY]),
    )
    row(
        "6",
        "releases from 1976-05-24",
        stat_pairs(data.c10, [(e.pos, e.dose) for e in ev if data.days[e.pos] >= REGIME_DAY]),
    )
    row("7", "window +2 .. +10", stat_pairs(data.c10, pairs, window=(2, 10)))
    y = [ps.window_sum(data.c10, e.pos, W0, W1) for e in ev]
    row("8", "Newey-West t, 1 event lag", nw_t(y, list(x), 1))
    z9 = np.array([[ps.window_sum(data.c10, e.pos, -19, 0)] for e in ev])
    row("9", "control: 10-year excess return days -19 .. 0", stat_pairs(data.c10, pairs, z=z9))
    z10 = np.array([[ps.window_sum(data.c10, e.pos, e.meeting_pos - e.pos + 1, 0)] for e in ev])
    row("10", "control: 10-year excess return meeting to day 0", stat_pairs(data.c10, pairs, z=z10))
    row("11", "text unit: whole Record", stat_pairs(data.c10, [(e.pos, e.whole_dose) for e in ev]))
    row(
        "12",
        "one-Record releases only",
        stat_pairs(data.c10, [(e.pos, e.dose) for e in ev if e.n_records == 1]),
    )
    tb = [stat_pairs(data.c10, shifted_pairs(pairs, k, dz.true_pos, n_days))[1] for k in BACK]
    out += [
        "",
        f"Cell 13 (backward shifts k = -3 .. -41, dose carried; a description, not a null): "
        f"median t {np.median(tb):+.2f}, min {min(tb):+.2f}, max {max(tb):+.2f}; "
        + ", ".join(f"{k:+d}: {v:+.2f}" for k, v in zip(BACK, tb, strict=True)),
        "",
        "Correlation of the tone change with the whole-Record tone change: "
        f"{np.corrcoef(x, [e.whole_dose for e in ev])[0, 1]:+.2f}; with the 10-year return days "
        f"-19 .. 0: {np.corrcoef(x, z9[:, 0])[0, 1]:+.2f}.",
    ]
    text = "\n".join(out) + "\n"
    RESULTS.write_text(text)
    print(text)


def _main(argv: Sequence[str]) -> None:
    cmd = argv[1] if len(argv) > 1 else "dry"
    if cmd == "check":
        check()
    elif cmd == "dry":
        dry()
    elif cmd == "real":
        real()
    else:
        print(__doc__)


if __name__ == "__main__":
    _main(sys.argv)
