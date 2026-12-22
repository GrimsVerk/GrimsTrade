"""Berlin price lists, 1871 to 1914: turn hand-read rows into prices, names and checks.

A reading is plain text, one printed line per line, fields split by ``|``:

    # page 040-7959/0676 pass A strip 1.2      header, then rows
    H|12|Eisenbahn-Stamm-Actien                heading at printed line 12
    R|13|Aachen-Mastricht|1 1/4 4 1/1|32,40|bz G      name | middle columns | price | suffix
    R|14|do. do. Lit. B.|do.|-|               no price quoted: "-"
    R|15|Altona-Kiel|7 4 1/1|1?4,50|bz        "?" = a digit that cannot be read, never guessed
    N|16|(footnote or running text)
    Q|17|do. 1908|4;1.4.10|96,10 G|96,50b B     lists with two price columns: today | before

A sixth field on an R line is what stands beside the price (a second class, a margin note);
on a Q line the last field is the list's own "previous price". Everything is kept as printed;
ditto marks, fractions and ranges are worked out here, so a rule can be fixed without
reading a page again. Standard library only. No network.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, field
from fractions import Fraction
from pathlib import Path

VULGAR = {
    "¼": (1, 4),
    "½": (1, 2),
    "¾": (3, 4),
    "⅛": (1, 8),
    "⅜": (3, 8),
    "⅝": (5, 8),
    "⅞": (7, 8),
    "⅓": (1, 3),
    "⅔": (2, 3),
    "⅙": (1, 6),
    "⅚": (5, 6),
    "⅕": (1, 5),
    "⅖": (2, 5),
    "⅗": (3, 5),
    "⅘": (4, 5),
}
NO_PRICE = {"", "-", "—", "–", "--", "...", "."}
DITTO = re.compile(r"^(?:do\b\.?|dto\b\.?|desgl\b\.?|„|\"|,,)\s*", re.IGNORECASE)
_FRAC = r"\d{1,2}/\d{1,3}"
_ONE = re.compile(
    rf"(?P<int>\d{{1,5}})?(?:[.,](?P<dec>\d{{1,4}})|\s*(?P<frac>{_FRAC}))?$",
)


# ---------------------------------------------------------------- prices


@dataclass(frozen=True)
class Price:
    values: tuple[Fraction, ...]  # every number of a range, in printed order
    premium: Fraction | None = None  # "102—1" in a list of option premiums: 102, premium 1
    unreadable: bool = False  # a "?" stands in the printed number
    problem: str = ""

    @property
    def last(self) -> Fraction | None:
        return self.values[-1] if self.values else None


def _plain(text: str) -> str:
    out = []
    for ch in text:
        if ch in VULGAR:
            n, d = VULGAR[ch]
            out.append(f" {n}/{d}")
        else:
            out.append(ch)
    s = "".join(out).replace("⁄", "/")
    return re.sub(r"\s+", " ", s).strip()


def _nearest(short: str, last: Fraction) -> Fraction:
    """The full number behind a shortened one: 252 for "52" after 251,50."""
    step = 10 ** len(short)
    base = int(last) // step * step + int(short)
    return min((Fraction(base + k * step) for k in (-1, 0, 1)), key=lambda v: abs(v - last))


def parse_price(text: str) -> Price:
    """``97½a98a¼`` -> 97.5, 98, 98.25.

    A range leaves out what stays the same: ``58,40à20`` ends at 58.20, ``206à5,75`` at
    205.75 and ``251,50à52`` at 252, because hundredths are printed in steps of five."""
    s = re.sub(r"^(?:[nj]\.|I{1,3}\.)\s*(?=\d)", "", _plain(text))
    if s in NO_PRICE:
        return Price(())
    if "?" in s:
        return Price((), unreadable=True)
    pieces = re.split(r"\s*(à|a|–|—|-|u\.)\s*", s)
    parts = [("" if i == 0 else pieces[i - 1], pieces[i].strip()) for i in range(0, len(pieces), 2)]
    values: list[Fraction] = []
    for sep, part in parts:
        p = re.sub(r"(?<=\d)\s*e$", "", part)  # "37e": a mark ("etwas") inside a range
        if not p:
            continue
        m = _ONE.fullmatch(p)
        if not m or not any(m.groupdict().values()):
            return Price(tuple(values), problem=f"not a price: {p!r}")
        whole = m["int"]
        if whole is None:
            if not values:
                if m["frac"]:  # a price below one, "1/2"
                    values.append(Fraction(m["frac"]))
                    continue
                return Price((), problem=f"starts without an integer: {p!r}")
            base = Fraction(int(values[-1]))
        else:
            base = Fraction(int(whole))
            last = values[-1] if values else None
            tail = (Fraction(*map(int, m["frac"].split("/"))) if m["frac"] else 0) + (
                Fraction(int(m["dec"]), 10 ** len(m["dec"])) if m["dec"] else 0
            )
            if last is not None and sep in ("–", "—", "-") and 4 * (base + tail) < last:
                return Price(tuple(values), premium=base + tail)
            if last is not None and len(whole) < len(str(int(last))):
                base = _nearest(whole, last)
            if last is not None and len(whole) == 2 and not tail and whole[1] in "05":
                cents = int(last) + Fraction(int(whole), 100)
                if (
                    last.denominator != 1
                    and last != cents
                    and abs(cents - last) <= abs(base - last)
                ):
                    base = cents
        if m["frac"]:
            n, d = (int(x) for x in m["frac"].split("/"))
            if d == 0 or n >= d:
                return Price(tuple(values), problem=f"not a fraction: {p!r}")
            base += Fraction(n, d)
        elif m["dec"]:
            base += Fraction(int(m["dec"]), 10 ** len(m["dec"]))
        values.append(base)
    return Price(tuple(values))


def suffix_key(text: str) -> str:
    """``bz. u. G`` -> ``bz G``; order and dots ignored, "etwas" kept."""
    s = text.replace(".", " ").replace("etwas", "etw").replace("et ", "etw ")
    marks = []
    low = s
    for pat, tag in (
        (r"\betw", "etw"),
        (r"bez|bz|b(?=\s|G|B|$)", "bz"),
        (r"G|\bg\b", "G"),
        (r"B(?!e)", "B"),
    ):
        if re.search(pat, low):
            marks.append(tag)
    return " ".join(marks)


def split_marks(cell: str) -> tuple[str, str]:
    """``96,40b G`` -> ``96,40`` and ``b G``; marks inside a range are dropped."""
    m = re.fullmatch(r"(.*?)\s*([ebzGB.\s]*)", cell.strip())
    assert m is not None
    return re.sub(r"\s*(?:e?bz?|G|B)(?=\s|$|à|—)", "", m[1]).strip(), m[2].strip()


# ---------------------------------------------------------------- rows


@dataclass
class Row:
    line: int
    name: str
    mid: str
    price_raw: str
    suffix: str = ""
    prev_raw: str = ""
    beside: str = ""  # anything printed next to the price: a second class, a margin note
    section: str = ""
    full: str = ""  # name with the ditto marks worked out
    levels: tuple[str, ...] = ()
    flags: list[str] = field(default_factory=list)

    @property
    def price(self) -> Price:
        return parse_price(self.price_raw)


SERIES = re.compile(
    r"\s+(?=(?:[IVX]+\.?\s*(?:u\.|Ser|Em|Lit|$)|Lit\b|La\.|Ser\b|Em\b|conv|kon[vn]|neue\b|junge\b|"
    r"abg|Vorz|St\.?-?Pr|Pr\.?-?A|v\.\s*\d|von\s+\d|de\s+\d|\d))",
    re.IGNORECASE,
)


def split_name(name: str) -> list[str]:
    """Head and the series part that a following "do." line replaces."""
    parts = SERIES.split(name.strip(), maxsplit=1)
    return [p.strip() for p in parts if p.strip()]


def expand_dittos(rows: Sequence[Row]) -> None:
    """Fill ``full`` and ``levels``. n leading "do." keep the first n levels of the row above."""
    above: list[str] = []
    section = None
    for r in rows:
        if r.section != section:
            above, section = [], r.section
        rest, n = r.name.strip(), 0
        while True:
            m = DITTO.match(rest)
            if not m or m.end() == 0:
                break
            rest, n = rest[m.end() :], n + 1
        if n == 0:
            above = split_name(rest)
        else:
            if n > len(above):
                r.flags.append("ditto-without-parent" if not above else "ditto-too-deep")
            above = above[:n] + ([rest.strip()] if rest.strip() else [])
        r.levels = tuple(above)
        r.full = " ".join(above)


def expand_mid(rows: Sequence[Row]) -> list[list[str]]:
    """Middle columns with ``do.`` replaced by the cell above (cells split by ';')."""
    out: list[list[str]] = []
    for r in rows:
        cells = [c.strip() for c in r.mid.split(";")]
        up = out[-1] if out else []
        out.append(
            [
                (up[i] if i < len(up) else "?") if DITTO.fullmatch(c) else c
                for i, c in enumerate(cells)
            ]
        )
    return out


@dataclass
class Reading:
    label: str
    rows: list[Row]
    notes: list[tuple[int, str]]
    headings: list[tuple[int, str]]
    bad_lines: list[str]


def parse_reading(text: str, label: str = "") -> Reading:
    rd = Reading(label, [], [], [], [])
    section = ""
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        f = [x.strip() for x in s.split("|")]
        if f[0] not in ("R", "Q", "H", "N") or len(f) < 3 or not f[1].isdigit():
            rd.bad_lines.append(raw)
            continue
        line = int(f[1])
        if f[0] == "H":
            section = f[2]
            rd.headings.append((line, section))
        elif f[0] == "N":
            rd.notes.append((line, "|".join(f[2:])))
        elif len(f) < 5:
            rd.bad_lines.append(raw)
        else:
            f += [""] * (7 - len(f))
            if f[0] == "Q":
                price, marks = split_marks(f[4])
                rd.rows.append(Row(line, f[2], f[3], price, marks, f[5], "", section))
            else:
                rd.rows.append(Row(line, f[2], f[3], f[4], f[5], "", f[6], section))
    expand_dittos(rd.rows)
    for r in rd.rows:
        p = r.price
        if p.unreadable:
            r.flags.append("unreadable")
        if p.problem:
            r.flags.append(p.problem)
    return rd


# ---------------------------------------------------------------- names

ABBREV = (
    (r"\b(aktien?|actien?|akt|act)\b\.?", "act"),
    (r"(eisenbahn|eisenb|e\.?-?b)\b\.?", "eisenb"),
    (r"\b(gesellschaft|gesellsch|gesell|ges)\b\.?", "ges"),
    (r"\b(prioritats?|prior|pr)\b\.?", "pr"),
    (r"\b(stamm|st)\b\.?", "st"),
    (r"\b(brauerei|brauer|brau|br)\b\.?", "br"),
    (r"\b(maschinen|masch)\b\.?", "masch"),
    (r"\b(berliner|berlin|berl)\b\.?", "berl"),
    (r"\b(deutsche[rs]?|dtsche?|dtsch|deutsch|dt)\b\.?", "dt"),
    (r"\b(preussische|preuss|pr)\b\.?", "pr"),
    (r"\b(convertirt|konvertiert|conv|konv)\b\.?", "conv"),
)
# Letters that Gothic type makes alike cost little; anything else costs a full edit.
ALIKE = [
    set(g) for g in ("fs", "un", "tkf", "bvh", "rkn", "ce", "ij", "cg", "mnw", "oad", "xr", "yn")
]


def norm_name(name: str) -> str:
    s = name.lower().replace("ß", "ss").replace("ſ", "s")
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    for pat, rep in ABBREV:
        s = re.sub(pat, rep, s)
    return re.sub(r"[^a-z0-9%/]+", " ", s).strip()


def _sub_cost(a: str, b: str) -> float:
    if a == b:
        return 0.0
    if a.isdigit() or b.isdigit():
        return 1.5  # "II. Em. 1873" against "1874" is another paper, not a smudge
    return 0.35 if any(a in g and b in g for g in ALIKE) else 1.0


def name_similarity(a: str, b: str) -> float:
    """1 = same after normalising; Gothic look-alikes are nearly free, digits are strict."""
    x, y = norm_name(a).replace(" ", ""), norm_name(b).replace(" ", "")
    if x == y:
        return 1.0
    if not x or not y:
        return 0.0
    prev = [float(j) for j in range(len(y) + 1)]
    for i, cx in enumerate(x, 1):
        cur = [float(i)]
        for j, cy in enumerate(y, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + _sub_cost(cx, cy)))
        prev = cur
    return max(0.0, 1 - prev[-1] / max(len(x), len(y)))


def align(
    a: Sequence[Row], b: Sequence[Row], gap: float = 0.45, use_price: bool = True
) -> list[tuple[int | None, int | None]]:
    """Order-keeping match of two lists. The printed order hardly changes between issues, so
    order plus name is a far stronger key than the name alone."""
    n, m = len(a), len(b)
    memo: dict[tuple[str, str], float] = {}

    def sim(i: int, j: int) -> float:
        key = (a[i].full, b[j].full)
        if key not in memo:
            memo[key] = name_similarity(*key)
        s = memo[key] * 2 - 1.0
        if use_price:
            pa, pb = a[i].price.values, b[j].price.values
            s += 0.3 if pa == pb and pa else 0.0
        return s

    # Best total score; a gap costs `gap`, so two names under ~0.05 similarity never pair.
    score = [[0.0] * (m + 1) for _ in range(n + 1)]
    move = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        score[i][0], move[i][0] = -gap * i, 1
    for j in range(1, m + 1):
        score[0][j], move[0][j] = -gap * j, 2
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            opts = (
                score[i - 1][j - 1] + sim(i - 1, j - 1),
                score[i - 1][j] - gap,
                score[i][j - 1] - gap,
            )
            k = max(range(3), key=lambda q: (opts[q], -q))
            score[i][j], move[i][j] = opts[k], k
    out: list[tuple[int | None, int | None]] = []
    i, j = n, m
    while i or j:
        k = move[i][j]
        if k == 0 and i and j:
            i, j = i - 1, j - 1
            out.append((i, j))
        elif k == 1 or j == 0:
            i -= 1
            out.append((i, None))
        else:
            j -= 1
            out.append((None, j))
    return out[::-1]


SURE = 0.80  # below this a pairing across issues is left open for a person


def link_issues(old: Sequence[Row], new: Sequence[Row]) -> tuple[dict[int, int], list[str]]:
    """New row index -> old row index, only when safe. A wrong match is worse than none, so a
    pair needs a close name and no better-named rival within three places."""
    sure: dict[int, int] = {}
    doubts: list[str] = []
    for i, j in align(old, new, use_price=False):
        if i is None or j is None:
            continue
        s = name_similarity(old[i].full, new[j].full)
        near = range(max(0, i - 3), min(len(old), i + 4))
        rival = max((name_similarity(old[k].full, new[j].full) for k in near if k != i), default=0)
        if s >= SURE and s > rival:
            sure[j] = i
        else:
            doubts.append(f"line {new[j].line}: {new[j].full!r} ~ {old[i].full!r} ({s:.2f})")
    return sure, doubts


# ---------------------------------------------------------------- two readings of one page


@dataclass
class Agreement:
    rows_a: int = 0
    rows_b: int = 0
    paired: int = 0
    only_a: int = 0
    only_b: int = 0
    both_priced: int = 0
    price_same: int = 0
    name_same: int = 0
    suffix_same: int = 0
    prev_priced: int = 0
    prev_same: int = 0
    mid_same: int = 0
    third_look: list[dict[str, object]] = field(default_factory=list)

    @property
    def price_rate(self) -> float:
        return self.price_same / self.both_priced if self.both_priced else float("nan")


def _tight(text: str) -> str:
    return re.sub(r"[\s.]+", "", _plain(text)).strip(";")


def compare(a: Reading, b: Reading) -> tuple[Agreement, list[Row]]:
    """Agreement of two readings plus the rows both saw alike. Anything else gets a third look.

    Rows are paired by printed line number, which the strips carry in their margin; when a
    page was cut differently for the second reading, by order and name."""
    ag = Agreement(len(a.rows), len(b.rows))
    la, lb = {r.line: r for r in a.rows}, {r.line: r for r in b.rows}
    unique = len(la) == len(a.rows) and len(lb) == len(b.rows)
    same_lines = len(set(la) & set(lb)) >= 0.8 * max(1, min(len(la), len(lb)))
    pairs: list[tuple[Row | None, Row | None]]
    if unique and same_lines:
        pairs = [(la.get(k), lb.get(k)) for k in sorted(set(la) | set(lb))]
    else:
        pairs = [
            (None if i is None else a.rows[i], None if j is None else b.rows[j])
            for i, j in align(a.rows, b.rows)
        ]
    agreed: list[Row] = []
    for x, y in pairs:
        if x is None or y is None:
            one = x or y
            assert one is not None
            ag.only_a += y is None
            ag.only_b += x is None
            ag.third_look.append({"line": one.line, "why": "read once", "a": x and x.price_raw,
                                  "b": y and y.price_raw, "name": one.full})  # fmt: skip
            continue
        ag.paired += 1
        px, py = x.price, y.price
        same = px.values == py.values and not (px.unreadable or py.unreadable)
        same = same and not (px.problem or py.problem)
        near = name_similarity(x.full, y.full)
        ag.name_same += near >= SURE
        if px.values or py.values or px.unreadable or py.unreadable:
            ag.both_priced += 1
            ag.price_same += same
            ag.suffix_same += suffix_key(x.suffix) == suffix_key(y.suffix)
        (ax, mx), (ay, my) = split_marks(x.prev_raw), split_marks(y.prev_raw)
        qx, qy = parse_price(ax), parse_price(ay)
        before = qx == qy and not (qx.unreadable or qx.problem)
        if qx != Price(()) or qy != Price(()):
            ag.prev_priced += 1
            ag.prev_same += before
        marks = suffix_key(x.suffix) == suffix_key(y.suffix) and suffix_key(mx) == suffix_key(my)
        mid = _tight(x.mid) == _tight(y.mid)
        ag.mid_same += mid
        why = [w for w, ok in (("price", same), ("previous", before), ("name", near >= SURE),
                               ("marks", marks), ("middle", mid)) if not ok]  # fmt: skip
        if same and before and near >= SURE:
            agreed.append(x)
        if why:
            ag.third_look.append({"line": x.line, "why": ",".join(why), "mid": [x.mid, y.mid],
                                  "a": [x.price_raw, x.suffix, x.prev_raw or x.beside],
                                  "b": [y.price_raw, y.suffix, y.prev_raw or y.beside],
                                  "name": x.full, "name_b": y.full})  # fmt: skip
    return ag, agreed


# ---------------------------------------------------------------- free checks


def check_previous(old: Sequence[Row], new: Sequence[Row]) -> dict[str, object]:
    """The new issue's own "previous price" column against what was read in the old issue."""
    sure, doubts = link_issues(old, new)
    same, wrong = 0, []
    for j, i in sorted(sure.items()):
        want, got = parse_price(split_marks(new[j].prev_raw)[0]), old[i].price
        if not want.values or not got.values:
            continue
        if want.values == got.values or want.last == got.last:
            same += 1
        else:
            wrong.append((old[i].line, old[i].full, old[i].price_raw, new[j].prev_raw))
    return {"same": same, "different": wrong, "not matched": doubts}


# Smallest printed steps: eighths, sixteenths, twelfths and thirds in Thaler days, then
# hundredths that end in 0 or 5 for shares.
def odd_step(v: Fraction, decimal: bool) -> bool:
    if decimal:
        return (v * 20).denominator != 1
    return all((v * d).denominator != 1 for d in (16, 12))


def check_rows(rows: Sequence[Row]) -> list[tuple[int, str, str]]:
    """Cheap doubts about single rows: odd steps, impossible sizes, wide ranges."""
    decimal = sum("," in r.price_raw for r in rows) > len(rows) / 4
    out = []
    for r in rows:
        vs = r.price.values
        for v in vs:
            if odd_step(v, decimal):
                out.append((r.line, r.full, f"unusual step {r.price_raw}"))
                break
        if vs and max(vs) > 5 * min(vs):
            out.append((r.line, r.full, f"range too wide {r.price_raw}"))
        if vs and (min(vs) < Fraction(1, 8) or max(vs) > 30000):
            out.append((r.line, r.full, f"unlikely size {r.price_raw}"))
    return out


def check_jump(
    old: Sequence[Row], new: Sequence[Row], limit: float = 0.10
) -> list[tuple[int, str, str, str]]:
    """Rows whose price moved more than `limit` between neighbouring issues: look again."""
    sure, _ = link_issues(old, new)
    out = []
    for j, i in sorted(sure.items()):
        p, q = old[i].price.last, new[j].price.last
        if p and q and abs(float(q / p) - 1) > limit:
            out.append((new[j].line, new[j].full, old[i].price_raw, new[j].price_raw))
    return out


# ---------------------------------------------------------------- scoring (coordinator only)


def score(read: Sequence[Row], truth: Sequence[Row]) -> dict[str, object]:
    """Every printed price of the answer sheet: right, wrong number, wrong share or missing.

    `right` needs the right share AND the right number. Missing rows are reported apart."""
    c: Counter[str] = Counter()
    detail: list[tuple[str, int, str, str, str]] = []
    for i, j in align(truth, read):
        if i is None:
            assert j is not None
            if read[j].price.values:
                c["extra"] += 1
            continue
        t = truth[i]
        if not t.price.values:
            c["no price printed"] += 1
            if j is not None and read[j].price.values:
                c["price invented"] += 1
            continue
        c["prices"] += 1
        if j is None:
            kind = "missing"
        elif read[j].price.unreadable or not read[j].price.values:
            kind = "left open"
        elif name_similarity(t.full, read[j].full) < 0.6:
            kind = "wrong share"
        elif read[j].price.values != t.price.values:
            kind = "wrong number"
        else:
            kind = "right"
        c[kind] += 1
        if kind != "right":
            got = read[j] if j is not None else None
            detail.append((kind, t.line, t.full, t.price_raw, got.price_raw if got else ""))
    given = c["right"] + c["wrong number"] + c["wrong share"]
    return {
        **c,
        "accuracy of prices given": c["right"] / given if given else None,
        "share of all prices right": c["right"] / c["prices"] if c["prices"] else None,
        "detail": detail,
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # type: ignore[union-attr]
    ap.add_argument("what", choices=["check", "compare", "score", "previous", "jump"])
    ap.add_argument("files", nargs="+", type=Path)
    a = ap.parse_args(argv)
    rd = [parse_reading(p.read_text(encoding="utf-8"), p.name) for p in a.files]
    for r in rd:
        for bad in r.bad_lines:
            print(f"{r.label}: bad line: {bad}", file=sys.stderr)
    run: dict[str, Callable[[], object]] = {
        "check": lambda: {
            "rows": len(rd[0].rows),
            "priced": sum(bool(r.price.values) for r in rd[0].rows),
            "flags": [(r.line, r.full, r.flags) for r in rd[0].rows if r.flags],
            "doubts": check_rows(rd[0].rows),
        },
        "compare": lambda: asdict(compare(rd[0], rd[1])[0]),
        "score": lambda: score(rd[0].rows, rd[1].rows),
        "previous": lambda: check_previous(rd[0].rows, rd[1].rows),
        "jump": lambda: check_jump(rd[0].rows, rd[1].rows),
    }
    print(json.dumps(run[a.what](), ensure_ascii=False, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
