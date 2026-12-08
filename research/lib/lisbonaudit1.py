"""Pre-card coverage audit of the Lisbon full share list 1900-1973 (lane lisbon-audit-1).

COVERAGE ONLY: counts, shares, dates and name labels. No return, no momentum number, no
signal-sorted statistic, no price row is printed or written. Rules and thresholds are fixed in
`research/lisbon-audit-1.md` (pushed before any number was computed).

Source: CMVM, "Indice da Bolsa de Lisboa desde 1900" (data by Jose Rodrigues da Costa, Maria
Eugenia Mata and David Justino). Free use with the source named, no commercial use. The
foundational zip (`1900 a 1987.zip`) was hand-downloaded by the CoS browser agent into
`<cache_root>/manual-2026-12-08/x1/`. This code copies it byte for byte into the lane scratch
`<cache_root>/lisbon-audit-1/src/`, checks the sha256 against the manifest line, reads the zip
members into `<cache_root>/lisbon-audit-1/unz/` (flat .xls names only) and opens them with xlrd
(values only; xls has no macro execution in xlrd). Nothing is ever run from the files.

Never run by tests. Run (CPU, one process, about a minute):
    uv run python -I research/lib/lisbonaudit1.py audit
It writes `<cache_root>/lisbon-audit-1/audit.json` (counts only) and
`<cache_root>/lisbon-audit-1/link-sample.txt` (40 name pairs for the T1 read).
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import shutil
import statistics
import sys
import tomllib
import unicodedata
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Protocol

ROOT = Path(__file__).resolve().parents[2]
SRC_REL = "manual-2026-12-08/x1"
MANIFEST_REL = "manual-2026-12-07/MANIFEST.txt"
LANE = "lisbon-audit-1"
FOUNDATIONAL_ZIP = "1900 a 1987.zip"

FIRST_YEAR, LAST_YEAR = 1900, 1974  # sheets read; 1974 only to tell end-1973 leavers
SIM_CUT = 0.85
USABLE_DAYS = 56  # 8 weeks
RELEVANT_MONTHS = 24
MIN_TRADED_MONTHS = 6  # of the 13 calendar months t-12..t
CLOSURE_MONTHS = ((1914, 8), (1914, 9))
FIRST_T, LAST_T = (1901, 1), (1973, 11)  # formation months; holding 1901-02..1973-12
SEED = 20261208

FIELDS = {"V. Nom": "par", "Cotação": "trade", "Compra": "bid", "Venda": "ask"}
WEEKDAY = re.compile(r"^\s*[2-6]\s*[ªº]\s*f", re.IGNORECASE)
DMY = re.compile(r"^\s*(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})\s*$")

# Share-class and tranche words removed to get a firm key (fixed after reading the block
# labels only: "cupao" coupon line, "portador" bearer, "privilegiadas" / "ordinarias" preference /
# ordinary, "t" / "peq" title size, "novas" / "emissao" new issue, "c" / "s direito" with / without
# rights, "ant" old). Tokens with a digit (issue numbers, number ranges, years) are removed too,
# then trailing connectives.
CLASS_WORDS = frozenset(
    [
        "cupao",
        "portador",
        "privilegiadas",
        "ordinarias",
        "t",
        "peq",
        "novas",
        "modernas",
        "ant",
        "emissao",
        "emissoes",
        "direito",
        "c",
        "s",
        "nominativas",
        "preferenciais",
    ]
)
TRAILING = frozenset(["de", "a", "do", "da", "das", "dos", "e"])

XL_EMPTY, XL_TEXT, XL_NUMBER, XL_DATE = 0, 1, 2, 3


class SheetLike(Protocol):
    nrows: int
    ncols: int

    def cell_type(self, r: int, c: int) -> int: ...
    def cell_value(self, r: int, c: int) -> Any: ...


@dataclass
class Block:
    """One share-line block of one year sheet. obs: (session date, trade, bid, ask), None when
    the cell holds no positive number."""

    year: int
    name: str
    key: str
    par: float | None
    obs: list[tuple[date, float | None, float | None, float | None]]
    text_cells: int = 0


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def name_key(name: str) -> str:
    s = unicodedata.normalize("NFKD", nfc(name).casefold())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def firm_of(key: str) -> str:
    """Firm key: the share-line key without share-class and tranche words (see CLASS_WORDS)."""
    words = [w for w in key.split() if w not in CLASS_WORDS and not any(ch.isdigit() for ch in w)]
    while words and words[-1] in TRAILING:
        words.pop()
    return " ".join(words) or key


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def par_ok(pa: float | None, pb: float | None) -> bool:
    """Par guard: unknown on either side passes; else equal, or the 1911 real-escudo factor."""
    if pa is None or pb is None:
        return True
    r = pa / pb
    return any(abs(r / f - 1) < 0.01 for f in (1.0, 1000.0, 0.001))


# ---------------------------------------------------------------- parsing


def _xl_date(v: float) -> date:
    return date(1899, 12, 30) + timedelta(days=int(v))  # datemode 0 (1900 system)


def _row_date(sh: SheetLike, r: int, year: int) -> date | None:
    t, v = sh.cell_type(r, 1), sh.cell_value(r, 1)
    if t == XL_DATE or (t == XL_NUMBER and 600 < v < 40000):
        return _xl_date(v)
    if t == XL_TEXT:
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


def _num(sh: SheetLike, r: int, c: int | None) -> tuple[float | None, int]:
    if c is None:
        return None, 0
    t, v = sh.cell_type(r, c), sh.cell_value(r, c)
    if t == XL_NUMBER and v > 0:
        return float(v), 0
    if t == XL_TEXT and str(v).strip():
        return None, 1
    return None, 0


def parse_sheet(sh: SheetLike, year: int) -> list[Block]:
    """Share-line blocks of one year sheet (layout as in x1structure1: a label row holding
    'V. Nom' at each block start, the name one to three rows above, dates in column 1)."""
    label_rows = [
        r
        for r in range(sh.nrows)
        if any(
            sh.cell_type(r, c) == XL_TEXT and str(sh.cell_value(r, c)).strip() == "V. Nom"
            for c in range(sh.ncols)
        )
    ]
    out: list[Block] = []
    for i, lab in enumerate(label_rows):
        end = label_rows[i + 1] - 1 if i + 1 < len(label_rows) else sh.nrows
        rows: list[tuple[int, date]] = []
        for r in range(lab + 1, end):
            v0 = sh.cell_value(r, 0)
            d = _row_date(sh, r, year)
            ok_label = not isinstance(v0, str) or WEEKDAY.match(v0) or not v0
            if d is not None and ok_label and date(year - 1, 12, 25) <= d <= date(year + 1, 1, 10):
                rows.append((r, d))
        starts = [
            c
            for c in range(sh.ncols)
            if sh.cell_type(lab, c) == XL_TEXT and str(sh.cell_value(lab, c)).strip() == "V. Nom"
        ]
        for j, c0 in enumerate(starts):
            c1 = min(starts[j + 1] if j + 1 < len(starts) else sh.ncols, c0 + 8)
            cols: dict[str, int] = {}
            for c in range(c0, c1):
                lbl = str(sh.cell_value(lab, c)).strip()
                if lbl in FIELDS and FIELDS[lbl] not in cols:
                    cols[FIELDS[lbl]] = c
            name = ""
            for rr in (lab - 1, lab - 2, lab - 3):
                if (
                    rr >= 0
                    and sh.cell_type(rr, c0) == XL_TEXT
                    and str(sh.cell_value(rr, c0)).strip()
                ):
                    name = " ".join(nfc(str(sh.cell_value(rr, c0))).split())
                    break
            if not name:
                name = f"unnamed {year} {lab} {c0}"
            obs = []
            pars: Counter[float] = Counter()
            text = 0
            for r, d in rows:
                tr, t1 = _num(sh, r, cols.get("trade"))
                bi, t2 = _num(sh, r, cols.get("bid"))
                ak, t3 = _num(sh, r, cols.get("ask"))
                pv, _ = _num(sh, r, cols.get("par"))
                text += t1 + t2 + t3
                if pv is not None:
                    pars[pv] += 1
                obs.append((d, tr, bi, ak))
            par = pars.most_common(1)[0][0] if pars else None
            if name.startswith("unnamed") and all(o[1:] == (None, None, None) for o in obs):
                continue  # an empty block with no label: 43 in the base, none holds an entry
            out.append(Block(year, name, name_key(name), par, sorted(obs), text))
    return out


def dedupe_year(blocks: list[Block]) -> int:
    """Same key twice in one year: later copies get a suffix (kept apart). Returns the count."""
    seen: Counter[str] = Counter()
    dup = 0
    for b in blocks:
        seen[b.key] += 1
        if seen[b.key] > 1:
            dup += 1
            b.key = f"{b.key} {seen[b.key]}"
    return dup


# ---------------------------------------------------------------- linking


@dataclass
class Link:
    year: int  # the earlier year
    old: str
    new: str
    score: float
    par_old: float | None
    par_new: float | None
    guarded_out: bool


def link_years(
    prev: dict[str, Block], nxt: dict[str, Block], year: int, cut: float = SIM_CUT
) -> list[Link]:
    """Greedy one-to-one links from keys gone after `year` to keys new in `year`+1. Links the
    par guard rejects are returned with guarded_out=True (they do not chain)."""
    gone = sorted(set(prev) - set(nxt))
    new = sorted(set(nxt) - set(prev))
    pairs = sorted(
        ((similarity(g, n), g, n) for g in gone for n in new), key=lambda x: (-x[0], x[1], x[2])
    )
    used_g: set[str] = set()
    used_n: set[str] = set()
    out = []
    for score, g, n in pairs:
        if score < cut:
            break
        if g in used_g or n in used_n:
            continue
        pa, pb = prev[g].par, nxt[n].par
        ok = par_ok(pa, pb)
        out.append(Link(year, g, n, score, pa, pb, not ok))
        if ok:
            used_g.add(g)
            used_n.add(n)
    return out


@dataclass
class Line:
    """A chain of linked blocks: one share line over its listed years."""

    cid: int
    blocks: dict[int, Block] = field(default_factory=dict)

    @property
    def first(self) -> int:
        return min(self.blocks)

    @property
    def last(self) -> int:
        return max(self.blocks)

    @property
    def last_key(self) -> str:
        return self.blocks[self.last].key

    @property
    def first_key(self) -> str:
        return self.blocks[self.first].key


def build_lines(years: dict[int, list[Block]]) -> tuple[list[Line], list[Link]]:
    lines: list[Line] = []
    where: dict[tuple[int, str], Line] = {}
    links: list[Link] = []
    ys = sorted(years)
    for i, y in enumerate(ys):
        cur = {b.key: b for b in years[y]}
        lk: dict[str, str] = {}
        if i:
            prevd = {b.key: b for b in years[ys[i - 1]]}
            ls = link_years(prevd, cur, ys[i - 1]) if ys[i - 1] == y - 1 else []
            links.extend(ls)
            lk = {link.new: link.old for link in ls if not link.guarded_out}
        for k, b in cur.items():
            src = k if (y - 1, k) in where else lk.get(k)
            if src is not None and (y - 1, src) in where:
                ln = where[(y - 1, src)]
            else:
                ln = Line(len(lines))
                lines.append(ln)
            ln.blocks[y] = b
            where[(y, k)] = ln
    return lines, links


# ---------------------------------------------------------------- months


def mkey(y: int, m: int) -> int:
    return y * 12 + m - 1


def calendar() -> list[int]:
    """Month keys 1900-01..1974-04 without the 1914 closure months."""
    drop = {mkey(y, m) for y, m in CLOSURE_MONTHS}
    return [k for k in range(mkey(1900, 1), mkey(1974, 4) + 1) if k not in drop]


def month_prices(line: Line) -> dict[int, float]:
    """Month key -> traded price at the line's last session with a trade in that month."""
    out: dict[int, float] = {}
    for b in line.blocks.values():
        for d, tr, _bi, _ak in b.obs:
            if tr is not None:
                out[mkey(d.year, d.month)] = tr  # obs sorted, so the last trade wins
    return out


def signals(
    p: dict[int, float], cal: list[int], pos: dict[int, int], min_traded: int = MIN_TRADED_MONTHS
) -> dict[int, bool]:
    """Formation month t -> True if a 12-1 signal exists and P(t+1) is defined (False if the
    signal exists without a next-month price). Months without a signal are absent."""
    out: dict[int, bool] = {}
    lo, hi = mkey(*FIRST_T), mkey(*LAST_T)
    for t in sorted(p):
        if t < lo or t > hi or t not in pos:
            continue
        k = pos[t]
        if k < 12:
            continue
        win = cal[k - 12 : k + 1]
        if win[0] not in p or cal[k - 1] not in p:
            continue
        if sum(1 for m in win if m in p) < min_traded:
            continue
        out[t] = cal[k + 1] in p
    return out


# ---------------------------------------------------------------- exits


def leave_date(line: Line) -> date:
    return max(d for d, *_ in line.blocks[line.last].obs)


def last_dates(lines: list[Line]) -> dict[str, date | None]:
    """Last trade, last trade-or-bid, last trade-or-quote, last any-entry over the lines."""
    lt = lb = lq = None
    for ln in lines:
        for b in ln.blocks.values():
            for d, tr, bi, ak in b.obs:
                if tr is not None:
                    lt = max(lt, d) if lt else d
                if tr is not None or bi is not None:
                    lb = max(lb, d) if lb else d
                if tr is not None or bi is not None or ak is not None:
                    lq = max(lq, d) if lq else d
    return {"trade": lt, "trade_or_bid": lb, "trade_or_quote": lq}


def usable(last: date | None, leave: date, days: int = USABLE_DAYS) -> bool:
    return last is not None and leave - timedelta(days=days) < last <= leave


def reappears(line: Line, lines: list[Line]) -> bool:
    """A later line (starting after this one's last year, to 1974) with the same or a similar
    key that passes the par guard: the exit is a gap, not a final exit."""
    k, par = line.last_key, line.blocks[line.last].par
    for o in lines:
        if o.first <= line.last:
            continue
        fk = o.first_key
        if (fk == k or similarity(fk, k) >= SIM_CUT) and par_ok(par, o.blocks[o.first].par):
            return True
    return False


# ---------------------------------------------------------------- audit


def _share(a: int, b: int) -> float | None:
    return round(a / b, 4) if b else None


def audit(years: dict[int, list[Block]]) -> tuple[dict[str, Any], list[Link]]:
    dups = {y: dedupe_year(bs) for y, bs in years.items()}
    lines, links = build_lines(years)
    cal = calendar()
    pos = {m: i for i, m in enumerate(cal)}
    end_m = mkey(1973, 12)
    out: dict[str, Any] = {"duplicate_keys_by_year": {y: n for y, n in dups.items() if n}}

    # ---- links (T1b measured on similarity links before the guard)
    with_par = [lk for lk in links if lk.par_old is not None and lk.par_new is not None]
    par_agree = sum(1 for lk in with_par if par_ok(lk.par_old, lk.par_new))
    factor = sum(
        1 for lk in with_par if par_ok(lk.par_old, lk.par_new) and lk.par_old != lk.par_new
    )
    out["links"] = {
        "similarity_links": len(links),
        "guarded_out": sum(lk.guarded_out for lk in links),
        "kept": sum(not lk.guarded_out for lk in links),
        "with_par_both": len(with_par),
        "par_agree": par_agree,
        "T1b_par_agree_share": _share(par_agree, len(with_par)),
        "par_factor_1000_links": factor,
        "exact_key_continuations": sum(len(ln.blocks) - 1 for ln in lines)
        - sum(not lk.guarded_out for lk in links),
        "share_lines": len(lines),
        "names": len({b.key for bs in years.values() for b in bs}),
    }
    # par 1,000 jumps along chains
    jumps: Counter[int] = Counter()
    for ln in lines:
        ys = sorted(ln.blocks)
        for y0, y1 in zip(ys, ys[1:], strict=False):
            pa, pb = ln.blocks[y0].par, ln.blocks[y1].par
            if pa and pb and pa != pb and par_ok(pa, pb):
                jumps[y1] += 1
    out["par_factor_1000_jumps_by_year"] = dict(sorted(jumps.items()))

    # ---- monthly prices, signals
    prices = {ln.cid: month_prices(ln) for ln in lines}
    sig = {ln.cid: signals(prices[ln.cid], cal, pos) for ln in lines}
    listed: dict[int, set[int]] = {}
    for ln in lines:
        ms = set()
        for y, b in ln.blocks.items():
            if y > 1973:
                continue
            ms |= {mkey(d.year, d.month) for d, *_ in b.obs if d.year == y}
        listed[ln.cid] = ms & set(pos)

    # item 3: stale by decade
    st: dict[int, Counter[str]] = defaultdict(Counter)
    for ln in lines:
        p = prices[ln.cid]
        last_session: dict[int, tuple[date, bool]] = {}
        for b in ln.blocks.values():
            for d, tr, *_ in b.obs:
                mk = mkey(d.year, d.month)
                if mk not in last_session or d >= last_session[mk][0]:
                    last_session[mk] = (d, tr is not None)
        first_trade = min(p) if p else None
        for mk in listed[ln.cid]:
            dec = (mk // 12) // 10 * 10
            c = st[dec]
            c["listed"] += 1
            traded = mk in p
            c["traded"] += traded
            if first_trade is not None and mk > first_trade:
                c["has_earlier_trade"] += 1
                c["carried"] += not traded
            if traded and not last_session.get(mk, (None, False))[1]:
                c["traded_but_last_session_not"] += 1
            if mk in sig[ln.cid]:
                c["signal"] += 1
                c["signal_last_session_not_trade"] += not last_session.get(mk, (None, False))[1]
    out["stale_by_decade"] = {
        str(d): {
            "listed_line_months": c["listed"],
            "share_traded_in_month": _share(c["traded"], c["listed"]),
            "share_carried_forward_of_priced": _share(c["carried"], c["has_earlier_trade"]),
            "share_no_trade_month_of_listed": _share(c["listed"] - c["traded"], c["listed"]),
            "share_traded_month_but_month_end_session_not": _share(
                c["traded_but_last_session_not"], c["traded"]
            ),
            "signal_line_months": c["signal"],
            "signal_month_end_session_not_trade": _share(
                c["signal_last_session_not_trade"], c["signal"]
            ),
        }
        for d, c in sorted(st.items())
    }

    # items 4, T3, T4, T5
    n_sig: Counter[int] = Counter()
    n_ok: Counter[int] = Counter()
    sticky = dark = 0
    by_dec: dict[int, Counter[str]] = defaultdict(Counter)
    closure_span = 0
    last_trade_m = {cid: (max(p) if p else None) for cid, p in prices.items()}
    for cid, s in sig.items():
        p = prices[cid]
        for t, ok in s.items():
            k = pos[t]
            hold = cal[k + 1]
            n_sig[hold] += 1
            n_ok[hold] += ok
            sticky += p[t] == p[cal[k - 1]]
            lt = last_trade_m[cid]
            dark += lt is not None and lt <= t
            dec = (t // 12) // 10 * 10
            by_dec[dec]["signal"] += 1
            by_dec[dec]["next"] += ok
            if cal[k - 12] < mkey(1914, 8) <= t:
                closure_span += 1
    holds = [m for m in cal if mkey(1901, 2) <= m <= end_m]
    counts = [n_ok[m] for m in holds]
    total_sig = sum(n_sig.values())
    out["signals"] = {
        "holding_months": len(holds),
        "signal_line_months": total_sig,
        "T3_sticky_share": _share(sticky, total_sig),
        "T4_next_month_share": _share(sum(n_ok.values()), total_sig),
        "T5_median": statistics.median(counts),
        "T5_share_months_ge_9": _share(sum(c >= 9 for c in counts), len(counts)),
        "median_signals_without_next_month_condition": statistics.median([n_sig[m] for m in holds]),
        "min": min(counts),
        "months_ge_20": _share(sum(c >= 20 for c in counts), len(counts)),
        "terminal_dark_share": _share(dark, total_sig),
        "signals_whose_window_spans_1914_closure": closure_span,
        "by_decade": {
            str(d): {
                "signal_line_months": c["signal"],
                "next_month_share": _share(c["next"], c["signal"]),
                "median_per_month": statistics.median(
                    [n_ok[m] for m in holds if (m // 12) // 10 * 10 == d] or [0]
                ),
                "min_per_month": min([n_ok[m] for m in holds if (m // 12) // 10 * 10 == d] or [0]),
            }
            for d, c in sorted(by_dec.items())
        },
    }

    # ---- exits (line level)
    sig_months = {cid: set(s) for cid, s in sig.items()}

    def exit_row(group: list[Line], leave: date, last_year: int) -> dict[str, Any]:
        ld = last_dates(group)
        lm = mkey(leave.year, leave.month)
        relevant = any(lm - RELEVANT_MONTHS <= t <= lm for ln in group for t in sig_months[ln.cid])
        ever_traded = ld["trade"] is not None
        gap = (leave - ld["trade_or_quote"]).days if ld["trade_or_quote"] else None
        gap_t = (leave - ld["trade"]).days if ld["trade"] else None
        return {
            "last_year": last_year,
            "relevant": relevant,
            "ever_traded": ever_traded,
            "usable": usable(ld["trade_or_quote"], leave),
            "usable_trade": usable(ld["trade"], leave),
            "usable_trade_or_bid": usable(ld["trade_or_bid"], leave),
            "any_entry": ld["trade_or_quote"] is not None,
            "gap_days_quote": gap,
            "gap_days_trade": gap_t,
        }

    line_exits, gap_rows, gaps, end73, at74 = [], [], 0, 0, 0
    for ln in lines:
        if ln.last == 1974:
            at74 += 1
            continue
        if ln.last == 1973:
            end73 += 1
            continue
        if reappears(ln, lines):
            gaps += 1
            gap_rows.append(exit_row([ln], leave_date(ln), ln.last))
            continue
        line_exits.append(exit_row([ln], leave_date(ln), ln.last))

    # ---- firms
    firms: dict[str, list[Line]] = defaultdict(list)
    for ln in lines:
        firms[firm_of(ln.last_key)].append(ln)
    firm_exits, firm_gaps, firm_end73 = [], 0, 0
    firm_keys = list(firms)
    for fk, group in firms.items():
        last = max(ln.last for ln in group)
        if last >= 1974:
            continue
        if last == 1973:
            firm_end73 += 1
            continue
        later = any(
            min(o.first for o in firms[ok]) > last and (ok == fk or similarity(ok, fk) >= SIM_CUT)
            for ok in firm_keys
            if ok != fk
        )
        if later:
            firm_gaps += 1
            continue
        lastl = [ln for ln in group if ln.last == last]
        firm_exits.append(exit_row(group, max(leave_date(ln) for ln in lastl), last))

    def summarise(rows: list[dict[str, Any]]) -> dict[str, Any]:
        def sh(sel: list[dict[str, Any]], k: str) -> dict[str, Any]:
            n = sum(r[k] for r in sel)
            return {"n": len(sel), "usable": n, "share": _share(n, len(sel))}

        rel = [r for r in rows if r["relevant"]]
        tr = [r for r in rows if r["ever_traded"]]
        dec: dict[int, Counter[str]] = defaultdict(Counter)
        for r in rows:
            c = dec[r["last_year"] // 10 * 10]
            c["exits"] += 1
            c["relevant"] += r["relevant"]
            c["usable_relevant"] += r["relevant"] and r["usable"]
            c["usable_all"] += r["usable"]
        gq = [r["gap_days_quote"] for r in rel if r["gap_days_quote"] is not None]
        gt = [r["gap_days_trade"] for r in rel if r["gap_days_trade"] is not None]

        def buckets(xs: list[int]) -> dict[str, int]:
            edges = [(0, 56), (57, 182), (183, 365), (366, 10**6)]
            return {
                f"{a}-{b if b < 10**6 else 'more'}": sum(a <= x <= b for x in xs) for a, b in edges
            }

        return {
            "final_exits": len(rows),
            "relevant": len(rel),
            "T2_relevant_trade_or_quote": sh(rel, "usable"),
            "relevant_trade_only": sh(rel, "usable_trade"),
            "relevant_trade_or_bid": sh(rel, "usable_trade_or_bid"),
            "all_trade_or_quote": sh(rows, "usable"),
            "all_any_entry_ever": sh(rows, "any_entry"),
            "ever_traded_trade_or_quote": sh(tr, "usable"),
            "relevant_gap_days_last_quote": buckets(gq),
            "relevant_gap_days_last_trade": buckets(gt),
            "by_decade": {str(d): dict(c) for d, c in sorted(dec.items())},
        }

    g = summarise(gap_rows)
    out["gap_exits_line"] = {
        k: g[k] for k in ("final_exits", "relevant", "T2_relevant_trade_or_quote")
    }
    # POST HOC (added after the pre-stated numbers were seen; informs follow-ups only, no
    # verdict): the T5 count under a looser filter that keeps only the three endpoint trades.
    loose = Counter(
        cal[pos[t] + 1]
        for ln in lines
        for t, ok in signals(prices[ln.cid], cal, pos, min_traded=3).items()
        if ok
    )
    late = [n_ok[m] for m in holds if m >= mkey(1920, 1)]
    out["post_hoc_T5_holding_1920_1973"] = {
        "months": len(late),
        "median": statistics.median(late),
        "share_months_ge_9": _share(sum(c >= 9 for c in late), len(late)),
        "share_months_ge_20": _share(sum(c >= 20 for c in late), len(late)),
    }
    lc = [loose[m] for m in holds]
    out["post_hoc_T5_endpoints_only"] = {
        "median": statistics.median(lc),
        "share_months_ge_9": _share(sum(c >= 9 for c in lc), len(lc)),
        "share_months_ge_20": _share(sum(c >= 20 for c in lc), len(lc)),
    }
    out["exits_line"] = summarise(line_exits) | {
        "gaps_reappear": gaps,
        "end_1973_leavers": end73,
        "listed_at_1974_closure": at74,
    }
    out["exits_firm"] = summarise(firm_exits) | {
        "firms": len(firms),
        "gaps_reappear": firm_gaps,
        "end_1973_leavers": firm_end73,
    }

    # T6: final exits / listed line-years per decade 1900s-1960s
    ly: Counter[int] = Counter()
    for ln in lines:
        for y in ln.blocks:
            if y <= 1973:
                ly[y // 10 * 10] += 1
    ex: Counter[int] = Counter(r["last_year"] // 10 * 10 for r in line_exits)
    out["T6_exit_rate_by_decade"] = {
        str(d): {"exits": ex[d], "line_years": ly[d], "rate": _share(ex[d], ly[d])}
        for d in range(1900, 1970, 10)
    }
    out["exits_per_year_line"] = dict(sorted(Counter(r["last_year"] for r in line_exits).items()))
    out["text_cells_in_price_columns"] = sum(b.text_cells for bs in years.values() for b in bs)
    return out, links


def verdict(a: dict[str, Any], t1a_same: int | None) -> dict[str, Any]:
    """The pre-stated rules of research/lisbon-audit-1.md."""
    s = a["signals"]
    t2l = a["exits_line"]["T2_relevant_trade_or_quote"]["share"] or 0.0
    t2f = a["exits_firm"]["T2_relevant_trade_or_quote"]["share"] or 0.0
    t6 = [v["rate"] or 0.0 for v in a["T6_exit_rate_by_decade"].values()]
    rules = {
        "T1": (t1a_same is not None and t1a_same >= 36)
        and (a["links"]["T1b_par_agree_share"] or 0) >= 0.90,
        "T2": t2l >= 0.50 and t2f >= 0.50,
        "T4": (s["T4_next_month_share"] or 0) >= 0.80,
        "T5": s["T5_median"] >= 20 and (s["T5_share_months_ge_9"] or 0) >= 0.90,
        "T6": all(r >= 0.015 for r in t6),
    }
    return {
        "rules": rules,
        "T3_constraint": (s["T3_sticky_share"] or 0) > 0.20,
        "verdict": "GO" if all(rules.values()) else "PARK",
    }


# ---------------------------------------------------------------- files


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


def scratch() -> Path:
    return cache_root() / LANE


def _src_file(name: str) -> Path:
    for form in ("NFC", "NFD"):
        p = cache_root() / SRC_REL / unicodedata.normalize(form, name)
        if p.exists():
            return p
    raise FileNotFoundError(name)


def copy_and_verify() -> Path:
    """Byte copy of the foundational zip into scratch/src, checked against the manifest."""
    want = None
    for line in (cache_root() / MANIFEST_REL).read_text().splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 6 and nfc(parts[2]) == nfc(f"{SRC_REL}/{FOUNDATIONAL_ZIP}"):
            want = (int(parts[3]), parts[4])
    if want is None:
        raise SystemExit("manifest line missing")
    dst = scratch() / "src" / FOUNDATIONAL_ZIP
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        shutil.copyfile(_src_file(FOUNDATIONAL_ZIP), dst)
    data = dst.read_bytes()
    if (len(data), hashlib.sha256(data).hexdigest()) != want:
        raise SystemExit("hash mismatch: stop")
    return dst


def unpack(zpath: Path) -> Path:
    out = scratch() / "unz"
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zpath) as zf:
        for info in zf.infolist():
            name = nfc(info.filename)
            if "/" in name or "\\" in name or name.startswith(".") or not name.endswith(".xls"):
                raise ValueError(f"unexpected member {name!r}")
            target = out / name
            if not target.exists():
                target.write_bytes(zf.read(info))
    return out


def read_years(folder: Path) -> dict[int, list[Block]]:
    import xlrd  # type: ignore[import-untyped]

    years: dict[int, list[Block]] = {}
    for p in sorted(folder.glob("*.xls")):
        bk = xlrd.open_workbook(str(p), on_demand=True)
        if bk.datemode != 0:
            raise SystemExit(f"unexpected datemode in {p.name}")
        for n in bk.sheet_names():
            if not re.fullmatch(r"\s*\d{4}\s*", n):
                continue
            y = int(n)
            if FIRST_YEAR <= y <= LAST_YEAR:
                years[y] = parse_sheet(bk.sheet_by_name(n), y)
            bk.unload_sheet(n)
    return years


def main() -> None:
    cmd = sys.argv[1:]
    years = read_years(unpack(copy_and_verify()))
    if cmd == ["labels"]:
        words: Counter[str] = Counter(w for bs in years.values() for b in bs for w in b.key.split())
        print(" ".join(f"{w}:{n}" for w, n in words.most_common(120)))
        return
    if cmd[:1] != ["audit"]:
        sys.exit("usage: lisbonaudit1.py labels|audit [T1a_same_count]")
    a, links = audit(years)
    kept = [lk for lk in links if not lk.guarded_out and lk.score < 1.0]
    sample = random.Random(SEED).sample(kept, min(40, len(kept)))
    (scratch() / "link-sample.txt").write_text(
        "\n".join(
            f"{i + 1:2d} {lk.year} | {lk.old} | {lk.new} | {lk.score:.3f}"
            for i, lk in enumerate(sample)
        )
        + "\n"
    )
    t1a = int(cmd[1]) if len(cmd) > 1 else None
    a["verdict"] = verdict(a, t1a)
    a["T1a_same_of_40"] = t1a
    (scratch() / "audit.json").write_text(json.dumps(a, indent=1, default=str))
    print(json.dumps({k: a[k] for k in ("links", "signals", "verdict")}, indent=1, default=str))


if __name__ == "__main__":
    main()
