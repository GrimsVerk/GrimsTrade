"""Lane beige-book-tone-1: word-list tone of the Beige Book national summary and its gate
(card research/cards/beige-book-tone-1.md, pushed before any number).

- Texts: the Minneapolis Fed archive's national-summary pages (`beigebook1_fetch.py texts`),
  read by code only; the report body is the page's `Report` field, tags removed. Nothing of a
  text is printed or committed (counts, first/last-word checks and dates only).
- Dates: `beigebook1_cal.books()` (Board printed release days from October 1996, Board file-name
  cover dates before).
- Tone: fed-text-1's counting rule and direction words with the card's activity targets.
- Gate: French daily Mkt-RF summed over days +2..+20 after day 0, OLS on the tone change, HC1 t;
  families S (forward shifts k = +21..+99) and R (same-year same-weekday draws, seed 13301),
  both gating; predicted b > 0; kill-only.

    uv run python -I research/lib/beigebook1.py check   # extraction check (counts only)
    uv run python -I research/lib/beigebook1.py dry     # dry run (no b, no t)
    uv run python -I research/lib/beigebook1.py real    # the one real run
"""

from __future__ import annotations

import html
import json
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

import beigebook1_cal as cal  # noqa: E402
import beigebook1_fetch as bf  # noqa: E402
import fedtext1 as ft  # noqa: E402
import gatenull6  # noqa: E402
import macro  # noqa: E402
import polsurp1 as ps  # noqa: E402

RESULTS = HERE.parent / "results" / "beige-book-tone-1.md"
LAST = ps.LAST  # 2025-11-07, last session before the train cut
W0, W1 = 2, 20  # outcome window: days +2 .. +20
SHIFTS = tuple(range(21, 100, 2))  # family S: forward only, 40 calendars
BACK = tuple(-k for k in range(3, 42, 2))  # cell 9 only: a description, not a null
NEAR_S = 2
NEAR_R = 3
N_R = 40
SEED_R = 13301
SIGN = 1  # predicted b > 0
CUT = date(2009, 1, 1)
PRINTED_FROM = cal.PRINTED_FROM

# ---------------------------------------------------------------- dictionary (frozen on the card)
FT_ACTIVITY_UP = frozenset(
    [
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
    ]
)
ADDED_UP = frozenset(
    [
        "sales",
        "orders",
        "shipments",
        "manufacturing",
        "construction",
        "lending",
        "loans",
        "retail",
        "tourism",
        "conditions",
    ]
)
ADDED_DOWN = frozenset(["layoffs"])
TARGET_UP = FT_ACTIVITY_UP | ADDED_UP
TARGET_DOWN = ft.TARGET_DOWN | ADDED_DOWN
DICTS: dict[str, tuple[frozenset[str], frozenset[str]]] = {
    "card": (TARGET_UP, TARGET_DOWN),
    "fedtext1": (ft.TARGET_UP, ft.TARGET_DOWN),
    "ft_activity": (FT_ACTIVITY_UP, ft.TARGET_DOWN),
}


def pairs(text: str, tup: frozenset[str], tdown: frozenset[str]) -> tuple[int, int]:
    """(H, D) by fed-text-1's counting rule (`fedtext1.pairs`) with the given target sets."""
    h = d = 0
    for sent in ft.SENT.split(text.lower()):
        tok = ft.TOKEN.findall(sent)
        for i, w in enumerate(tok):
            if w in tup:
                s = 1
            elif w in tdown:
                s = -1
            else:
                continue
            best = 0
            for dist in range(1, ft.WINDOW + 1):
                hits = [tok[j] for j in (i - dist, i + dist) if 0 <= j < len(tok)]
                u = sum(x in ft.UP for x in hits)
                dn = sum(x in ft.DOWN for x in hits)
                if u and dn:
                    break
                if u or dn:
                    best = 1 if u else -1
                    break
            if best * s > 0:
                h += 1
            elif best * s < 0:
                d += 1
    return h, d


# ---------------------------------------------------------------- texts

NEXT = re.compile(r'<script[^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
DATE_LINE = re.compile(r"([A-Z][a-z]+)\.?\s+(\d{1,2}),\s+(\d{4})")


def report_html(raw: str) -> str:
    m = NEXT.search(raw)
    if not m:
        return ""
    d = json.loads(m.group(1))
    try:
        rep = d["props"]["pageProps"]["layoutData"]["sitecore"]["route"]["fields"]["Report"]
    except (KeyError, TypeError):
        return ""
    return str(rep.get("value") or "")


def body_text(rep: str) -> str:
    t = re.sub(r"<br\s*/?>|</p>|</h\d>|</li>", "\n", rep, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"[ \t\r\f\v]+", " ", t).strip()


def printed_date(text: str) -> date | None:
    m = DATE_LINE.search(text[:300])
    if not m or m.group(1) not in cal.MONTHS:
        return None
    try:
        return date(int(m.group(3)), cal.MONTHS[m.group(1)], int(m.group(2)))
    except ValueError:
        return None


@dataclass
class Text:
    book: cal.Book
    words: int
    page_date: date | None
    hd: dict[str, tuple[int, int]]

    def tone(self, which: str = "card") -> float:
        return ft.tone(*self.hd[which])


def load_texts(root: Path | None = None) -> tuple[list[Text], list[cal.Book]]:
    """Texts of the calendar's Books (fetched, with a report body) and the Books without one."""
    r = root or macro.cache_root()
    man = bf.manifest("mpls", r)
    fo = bf.folder("mpls", r)
    out, missing = [], []
    for b in cal.books(r):
        url = f"{bf.MPLS}/beige-book-reports/{b.month[:4]}/{b.month}-su"
        rec = man.get(url)
        if not rec or rec.get("status") != 200:
            missing.append(b)
            continue
        raw = (fo / str(rec["file"])).read_text(encoding="utf-8", errors="replace")
        txt = body_text(report_html(raw))
        if not txt:
            missing.append(b)
            continue
        hd = {k: pairs(txt, *v) for k, v in DICTS.items()}
        out.append(Text(b, len(ft.TOKEN.findall(txt.lower())), printed_date(txt), hd))
    return out, missing


# ---------------------------------------------------------------- design


@dataclass
class Event:
    pos: int
    dose: float
    level: float
    doses: dict[str, float]
    printed: bool


@dataclass
class Design:
    days: list[date]
    c: np.ndarray
    texts: list[Text]
    missing: list[cal.Book]
    events: list[Event]
    true_pos: list[int]
    moved: int


def day0(days: Sequence[date], d: date) -> int | None:
    lo, hi = 0, len(days)
    while lo < hi:
        mid = (lo + hi) // 2
        if days[mid] < d:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo < len(days) else None


def build(root: Path | None = None) -> Design:
    r = root or macro.cache_root()
    days, mkt = ps.load_french(r)
    c = ps.cumsum0(np.concatenate([[np.nan], mkt[1:]]))
    texts, missing = load_texts(r)
    n = len(days)
    true_pos, moved = [], 0
    for t in texts:
        p = day0(days, t.book.release)
        if p is not None:
            true_pos.append(p)
            moved += days[p] != t.book.release
    events: list[Event] = []
    all_books = cal.books(r)
    have = {t.book.release: t for t in texts}
    for i in range(1, len(all_books)):
        cur, prev = have.get(all_books[i].release), have.get(all_books[i - 1].release)
        if cur is None or prev is None:
            continue
        p = day0(days, cur.book.release)
        if p is None or p - 1 < 0 or p + W1 > n - 1:
            continue
        doses = {k: cur.tone(k) - prev.tone(k) for k in DICTS}
        events.append(Event(p, doses["card"], cur.tone(), doses, cur.book.release >= PRINTED_FROM))
    return Design(days, c, texts, missing, events, sorted(set(true_pos)), moved)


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
    """Family R (W110/W120's draw, this lane's seed): same-year same-weekday sessions at least
    NEAR_R from every true day 0, each carrying the dose of the event it replaces."""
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
    """OLS of y on [1, x], Newey-West (Bartlett) t of b with `lags` lags; NaN rows dropped."""
    yy, xx = np.asarray(y, dtype=float), np.asarray(x, dtype=float)
    ok = np.isfinite(yy) & np.isfinite(xx)
    yy, xx = yy[ok], xx[ok]
    X = np.column_stack([np.ones(len(yy)), xx])
    n = len(yy)
    xtx = np.linalg.inv(X.T @ X)
    beta = xtx @ X.T @ yy
    u = X * (yy - X @ beta)[:, None]
    s = u.T @ u
    for lag in range(1, lags + 1):
        w = 1 - lag / (lags + 1)
        g = u[lag:].T @ u[:-lag]
        s += w * (g + g.T)
    v = xtx @ s @ xtx * n / (n - 2)
    return float(beta[1]), float(beta[1] / math.sqrt(v[1, 1])), n


def regime_line(ds: Design) -> str:
    ev = ds.events
    rows = [ds.days[e.pos] for e in ev]
    y = [ps.window_sum(ds.c, e.pos, W0, W1) for e in ev]
    rf = gatenull6.regime_flag(rows, [e.dose for e in ev], y, SIGN, cut=CUT)
    return gatenull6.dry_run_line("W-new beige-book-tone", rf, SIGN)


# ---------------------------------------------------------------- runs


def check() -> None:
    """Extraction check: counts, page dates and first/last words of each text only."""
    r = macro.cache_root()
    texts, missing = load_texts(r)
    w = np.array([t.words for t in texts])
    print(f"Books {len(texts) + len(missing)}; texts {len(texts)}; missing {len(missing)}")
    for b in missing:
        print(f"  missing {b.release} {b.basis}")
    print(f"words per text: min {w.min()} median {int(np.median(w))} max {w.max()}")
    bad = [(t.book.release, t.page_date) for t in texts if t.page_date != t.book.release]
    print(f"page's own date differs from the calendar's release day: {len(bad)}")
    for a, pg in bad:
        print(f"  calendar {a} page {pg}")
    short = [(t.book.release, t.words) for t in texts if t.words < 400]
    print(f"texts under 400 words: {short}")
    for era, lo, hi in (
        ("1983-1996/09", date(1983, 1, 1), PRINTED_FROM),
        ("1996/10-", PRINTED_FROM, date(2100, 1, 1)),
    ):
        ww = [t.words for t in texts if lo <= t.book.release < hi]
        print(f"  {era}: n {len(ww)}, words median {int(np.median(ww))}")


def dry() -> None:
    ds = build()
    ev = ds.events
    w = np.array([t.words for t in ds.texts])
    print(f"texts {len(ds.texts)} ({ds.texts[0].book.release} .. {ds.texts[-1].book.release})")
    print(f"words per text: min {w.min()} median {int(np.median(w))} max {w.max()}")
    zero = sum(sum(t.hd["card"]) == 0 for t in ds.texts)
    print(f"texts with H + D = 0 (card list): {zero}")
    hd = np.array([sum(t.hd["card"]) for t in ds.texts])
    print(f"H + D per text: min {hd.min()} median {int(np.median(hd))} max {hd.max()}")
    print(f"day 0 moved to a later session: {ds.moved}")
    print(f"events {len(ev)} {ds.days[ev[0].pos]} .. {ds.days[ev[-1].pos]}")
    gaps = np.diff([e.pos for e in ev])
    print(f"sessions between day 0s: min {gaps.min()} median {int(np.median(gaps))}")
    d = [e.dose for e in ev]
    print(f"dose SD {np.std(d, ddof=1):.3f}, acf1 {ps.acf1(d):+.3f}")
    print(
        f"tone level SD {np.std([e.level for e in ev], ddof=1):.3f}, "
        f"acf1 {ps.acf1([e.level for e in ev]):+.3f}"
    )
    pairs_ = [(e.pos, e.dose) for e in ev]
    ns = [len(shifted_pairs(pairs_, k, ds.true_pos, len(ds.days))) for k in SHIFTS]
    print(f"family S events per calendar: min {min(ns)} median {int(np.median(ns))} max {max(ns)}")
    draws, short = weekday_pairs(pairs_, ds.days, ds.true_pos)
    print(f"family R events per draw: {sorted({len(x) for x in draws})}; shortfall {short}")
    print("rule (b): out of scope (event rows, one-month outcome, change dose)")
    print(regime_line(ds))


def fmt(b: float, t: float, n: int) -> str:
    return f"b {b:+.3f}, t {t:+.2f}, n {n}"


def real() -> None:
    ds = build()
    ev = ds.events
    n = len(ds.days)
    out: list[str] = []

    def say(s: str = "") -> None:
        print(s)
        out.append(s)

    pairs_ = [(e.pos, e.dose) for e in ev]
    b, t, nn = stat_pairs(ds.c, pairs_)
    sd = float(np.std([e.dose for e in ev], ddof=1))
    ts = [stat_pairs(ds.c, shifted_pairs(pairs_, k, ds.true_pos, n))[1] for k in SHIFTS]
    draws, short = weekday_pairs(pairs_, ds.days, ds.true_pos)
    tr = [stat_pairs(ds.c, dr)[1] for dr in draws]
    rs, rr = ps.rank_pred(t, ts, SIGN), ps.rank_pred(t, tr, SIGN)
    ok = b > 0 and t >= 2 and rs <= 2 and rr <= 2
    say("# beige-book-tone-1: results of the one real run")
    say()
    say(f"Gate (W-new): {fmt(b, t, nn)} (b per unit of tone; {b * sd:+.3f} % per dose SD {sd:.3f})")
    say(f"Family S (forward shifts k=+21..+99): rank {rs} of {len(ts) + 1}; {ps.null_text(ts)}")
    say(
        f"Family R (same-weekday draws, seed {SEED_R}): rank {rr} of {len(tr) + 1}; "
        f"shortfall {short}; {ps.null_text(tr)}"
    )
    say(f"Verdict: {'PASS (kill-only)' if ok else 'FAIL'}")
    say(regime_line(ds))
    say()
    say(
        "Family S t by k: " + ", ".join(f"{k:+d} {v:+.2f}" for k, v in zip(SHIFTS, ts, strict=True))
    )
    say()
    say("## Shown cells")
    say()
    say("| # | Cell | b | t | n |")
    say("|---|---|---:|---:|---:|")

    def row(i: str, name: str, r: tuple[float, float, int]) -> None:
        say(f"| {i} | {name} | {r[0]:+.3f} | {r[1]:+.2f} | {r[2]} |")

    row("1", "dose: tone level", stat_pairs(ds.c, [(e.pos, e.level) for e in ev]))
    row(
        "2",
        "fed-text-1's full list (change)",
        stat_pairs(ds.c, [(e.pos, e.doses["fedtext1"]) for e in ev]),
    )
    row(
        "3",
        "fed-text-1's activity targets only (change)",
        stat_pairs(ds.c, [(e.pos, e.doses["ft_activity"]) for e in ev]),
    )
    row("4", "window +2..+10", stat_pairs(ds.c, pairs_, (2, 10)))
    row("5", "release pricing: days 0..+1", stat_pairs(ds.c, pairs_, (0, 1)))
    row(
        "6a",
        "cover-dated Books (1983-07 .. 1996-09)",
        stat_pairs(ds.c, [(e.pos, e.dose) for e in ev if not e.printed]),
    )
    row(
        "6b",
        "printed-date Books (1996-10 .. 2025)",
        stat_pairs(ds.c, [(e.pos, e.dose) for e in ev if e.printed]),
    )
    row(
        "6c", "before 2009", stat_pairs(ds.c, [(e.pos, e.dose) for e in ev if ds.days[e.pos] < CUT])
    )
    row("6d", "from 2009", stat_pairs(ds.c, [(e.pos, e.dose) for e in ev if ds.days[e.pos] >= CUT]))
    z = np.array([[ps.window_sum(ds.c, e.pos, -19, 0)] for e in ev])
    row("7", "control: Mkt-RF days -19..0", stat_pairs(ds.c, pairs_, z=z))
    y = [ps.window_sum(ds.c, e.pos, W0, W1) for e in ev]
    row("8", "Newey-West t, 1 event lag", nw_t(y, [e.dose for e in ev], 1))
    tb = [stat_pairs(ds.c, shifted_pairs(pairs_, k, ds.true_pos, n))[1] for k in BACK]
    say()
    say(
        "Cell 9 (backward shifts k=-3..-41, dose carried; a description, not a null): "
        + ", ".join(f"{k:+d} {v:+.2f}" for k, v in zip(BACK, tb, strict=True))
    )
    say(f"  median {np.median(tb):+.2f}, min {min(tb):+.2f}, max {max(tb):+.2f}")
    RESULTS.write_text("\n".join(out) + "\n")


def _main(argv: Sequence[str]) -> None:
    cmd = argv[0] if argv else ""
    if cmd == "check":
        check()
    elif cmd == "dry":
        dry()
    elif cmd == "real":
        real()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    _main(sys.argv[1:])
