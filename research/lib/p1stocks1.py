"""p1-stocks-1: trend's crash insurance on London-quoted equities 1869-1929 (private dataset P1).

    uv run python -I research/lib/p1stocks1.py data             # completeness, no returns
    uv run python -I research/lib/p1stocks1.py before [--log]   # threshold counts only
    uv run python -I research/lib/p1stocks1.py run [--log] [--worlds N] [--check-worlds N]

Card: research/cards/p1-stocks-1.md. Data: private dataset P1 (not free and open: never named,
cited or committed in this public repo). Its file paths come from the private registry
`<private_dir>/datasets.toml`, section `[P1]` (`private_dir` from the gitignored `local.toml`):
the three equity-section files and the cleaned security-type table, as paths under the cache
root. The files are streamed; only a compact parsed copy is written, into the cache. Only
statistics leave the cache.

The rule, episodes, scores, tests, controls and null worlds are the code of `insure1709`,
`insure1`, `insurebonds1` and `p1bonds1` (PR #399), unchanged; new here are the loader, the
equity filter, the group indices and the cluster-level bootstrap.
"""

from __future__ import annotations

import csv
import io
import math
import re
import sys
import zipfile
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness  # noqa: E402
import insure1 as i1  # noqa: E402
import insure1709 as i17  # noqa: E402
import insurebonds1 as ib  # noqa: E402
import p1bonds1 as yb  # noqa: E402

IDEA = "p1-stocks-1"
ym, ym_str = i17.ym, i17.ym_str
Levels = dict[int, float]

SECTIONS = {"R": "Railways", "B": "Banks", "M": "Misc"}
PARSED = "p1-stocks-1/quotes-v4.npz"  # under the cache root; derived, never committed
DATA_OUT = harness.RESEARCH / "results" / "p1-stocks-1-data.md"


P1_FILES = (
    "datasets.toml"  # private registry in private_dir; section [P1], paths under the cache root
)


def p1_files(root: Path | None = None) -> tuple[list[Path], Path]:
    """P1's three equity-section files (Railways, Banks, Misc, in that order) and its cleaned
    security-type table, from `<private_dir>/datasets.toml` `[P1]` (keys `equity_sections`, a list
    of three paths, and `type_table`, paths under the cache root). Fails clearly when missing."""
    import tomllib

    root = root or i17.cache_root()
    local = harness.RESEARCH.parent / "local.toml"
    if not local.exists():
        raise FileNotFoundError("local.toml missing: copy local.toml.example and set private_dir")
    priv = Path(tomllib.loads(local.read_text()).get("private_dir", "")).expanduser()
    if not priv.is_absolute():
        priv = (local.parent / priv).resolve()
    cfg_path = priv / P1_FILES
    if not cfg_path.exists():
        raise FileNotFoundError(f"{P1_FILES} not found in private_dir (see data registry, P1)")
    cfg = tomllib.loads(cfg_path.read_text()).get("P1", {})
    if "equity_sections" not in cfg or "type_table" not in cfg:
        raise SystemExit(f"{P1_FILES} has no [P1] equity_sections / type_table")
    secs = [root / x for x in cfg["equity_sections"]]
    if len(secs) != len(SECTIONS):
        raise ValueError(f"{P1_FILES}: equity_sections needs {len(SECTIONS)} paths")
    return secs, root / cfg["type_table"]


MIN_SECS = 5  # securities with a valid pair for a group month to count
MAX_REL = 3.0  # a price relative outside [1/3, 3] is a data break, not a return
MAX_YIELD = 0.25  # printed yields above 25% a year are treated as missing

csv.field_size_limit(10**9)

# --- the equity filter and the group map (fixed before any return was computed) ---

NON_EQUITY = re.compile(
    r"\b(pref\w*|prf|deb\w*|db|dbs|bonds?|bds|loans?|ln|mort\w*|guar|guarant\w*|gtd|annuit\w*|rent|"
    r"perp\w*|irred\w*|red|redeemable|notes?|scrip|rights?|warrants?|options?|"
    r"cent|p\.c|stg|sterling|gold)\b|%"
)
EXCLUDE_GROUP = "excluded"


def is_equity(text: str, percent: str) -> bool:
    """Keyword fallback for rows without a cleaned `Type`: ordinary, deferred and founders' shares
    and stocks; anything that names a fixed claim (preference, debenture, bond, loan, mortgage,
    guaranteed, annuity, rent charge, a percent rate), a right or an option is not equity."""
    try:
        if float(percent) > 0:
            return False
    except ValueError:
        pass
    return NON_EQUITY.search(text.lower()) is None


RAIL_KEYS = (
    ("american", ("AMERICAN", "UNITED STATES")),
    ("indian", ("INDIA",)),
    ("colonial", ("COLONIAL", "DOMINION", "POSSESSIONS", "CANAD")),
    ("foreign", ("FOREIGN",)),
    ("british", ("BRITISH", "GREAT BRITAIN")),
)
MISC_KEYS = (
    (EXCLUDE_GROUP, ("CORPORATION", "CORP", "COUNT", "CITY LOAN", "PUBLIC BOARD", "DOM, INDIAN")),
    ("mines", ("MINE", "MINING")),
    ("breweries", ("BREWER", "DISTILL")),
    ("trusts", ("TRUST",)),
    ("land-finance", ("LAND", "MORTGAGE", "FINANC", "INVESTMENT", "BUILDING")),
    ("iron-coal-steel", ("IRON", "COAL", "STEEL")),
    ("tramways", ("TRAM", "OMNIBUS")),
    ("telegraphs", ("TELEGRAPH", "TELEPHONE", "CABLE")),
    ("electric", ("ELECTRIC", "ELEC ")),
    ("gas-water", ("GAS", "WATER")),
    ("shipping-docks", ("STEAMSHIP", "SHIPPING", "SHIPBUILD", "CANAL", "DOCK", "HARBOUR")),
    ("plantations-oil", ("TEA", "COFFEE", "RUBBER", "NITRATE", "OIL")),
)


def group_of(sec: str, heading: str) -> str:
    """Section code + group from the source's page heading (`region`; Banks: `industrydes`)."""
    h = re.sub(r"[^A-Z ,&]", "", heading.upper())
    if sec == "B":
        return "B-insurance" if "INSURANCE" in h else "B-banks"
    if sec == "R":
        kinds = [k for k, keys in RAIL_KEYS if any(x in h for x in keys)]
        if len(set(kinds) - {"american", "indian"}) >= 2:
            return "R-mixed"  # the early combined list "British, Colonial and Foreign"
        return f"R-{kinds[0]}" if kinds else "R-other"
    for g, keys in MISC_KEYS:
        if any(x in h for x in keys):
            return g if g == EXCLUDE_GROUP else f"M-{g}"
    return "M-other"


# --- parsing (streams the zips; writes one compact derived file into the cache) ---


def num(v: str | None) -> float:
    try:
        return float(v or "")
    except ValueError:
        return math.nan


def yield_of(r: dict[str, str]) -> float:
    """Printed yield on investment at the late price, pounds-shillings-pence per 100 invested,
    as a fraction a year; NaN when not printed."""
    p, s, d = (
        num(r.get(k))
        for k in (
            "yieldinvtlatepricepound",
            "yieldinvtlatepriceshilling",
            "yieldinvtlatepricepence",
        )
    )
    if math.isnan(p):
        return math.nan
    y = (p + (0 if math.isnan(s) else s) / 20 + (0 if math.isnan(d) else d) / 240) / 100
    return y if 0 <= y <= MAX_YIELD else math.nan


@dataclass
class Parsed:
    sec: np.ndarray  # section code (str)
    grp: np.ndarray  # group label (str)
    sid: np.ndarray  # int code of (section, source id)
    m: np.ndarray  # ym (int)
    price: np.ndarray
    paid: np.ndarray
    yld: np.ndarray
    shares: np.ndarray
    equity: np.ndarray  # bool: the cleaned Type where matched, else the keyword filter
    has_price: np.ndarray  # bool
    filter_eq: np.ndarray  # bool: the keyword filter alone
    by_type: np.ndarray  # bool: class taken from the cleaned Type


TypeTable = dict[tuple[str, int, float], bool]


def type_table(root: Path | None = None) -> TypeTable:
    """(source id, month, late price) -> the cleaned `Type` is "Common Stock", from P1's
    type table (cut at Excel's row limit, so it covers part of the rows only)."""
    root = root or i17.cache_root()
    out: TypeTable = {}
    with zipfile.ZipFile(p1_files(root)[1]) as zf:
        text = io.TextIOWrapper(zf.open(zf.namelist()[0]), encoding="utf-8", errors="replace")
        for r in csv.DictReader(text):
            if r["Type"] == "Government Bond":
                continue
            try:
                k = (
                    r["OldID"],
                    ym(int(r["Year"]), int(r["Month"])),
                    round(float(r["PriceMonthLate"]), 4),
                )
            except ValueError:
                continue
            out[k] = r["Type"] == "Common Stock"
    return out


def parse_rows(
    sec: str, rows: Iterable[dict[str, str]], types: TypeTable | None = None
) -> dict[str, list[object]]:
    out: dict[str, list[object]] = defaultdict(list)
    for r in rows:
        try:
            m = ym(int(r["year"]), int(r["month"]))
        except (KeyError, ValueError):
            continue
        head = r.get("industrydes" if sec == "B" else "region") or ""
        desc = f"{r.get('compsecdes') or ''} {r.get('secdes') or ''}".strip()
        p = num(r.get("pricemonthlate"))
        if not p > 0:  # amendment A2: 1908-01..1914-07 carry the late price here only
            p = num(r.get("pricemonthlastday"))
        out["sec"].append(sec)
        out["grp"].append(group_of(sec, head))
        # amendment A1: one security = one source id (unique within a month in every section)
        out["sid"].append(f"{sec}{r.get('id')}")
        out["m"].append(m)
        out["price"].append(p)
        out["paid"].append(num(r.get("capitalpaid")))
        out["yld"].append(yield_of(r))
        out["shares"].append(num(r.get("capitalnumshare")))
        filt = is_equity(desc, r.get("percentfrmsecdes") or "")
        yk = (r.get("id") or "", m, round(p, 4)) if p > 0 else None
        yt = (types or {}).get(yk) if yk else None
        out["filter_eq"].append(filt)
        out["by_type"].append(yt is not None)
        out["equity"].append(filt if yt is None else yt)
        out["has_price"].append(p > 0)
    return out


DTYPES: dict[str, Any] = {
    "sec": "U1",
    "grp": "U24",
    "sid": np.int64,
    "m": np.int32,
    "equity": bool,
    "has_price": bool,
    "filter_eq": bool,
    "by_type": bool,
}


def parse_all(root: Path | None = None) -> Parsed:
    root = root or i17.cache_root()
    path = root / PARSED
    if path.exists():
        z = np.load(path, allow_pickle=False)
        return Parsed(**{k: z[k] for k in z.files})
    types = type_table(root)
    codes: dict[object, int] = {}  # security key -> int code (keeps memory small)
    parts: list[dict[str, np.ndarray]] = []
    for sec, src in zip(SECTIONS, p1_files(root)[0], strict=True):
        with zipfile.ZipFile(src) as zf:
            member = zf.namelist()[0]
            text = io.TextIOWrapper(zf.open(member), encoding="utf-8", errors="replace")
            cols = parse_rows(sec, csv.DictReader(text), types)
        cols["sid"] = [codes.setdefault(k, len(codes)) for k in cols["sid"]]
        parts.append({k: np.array(v, dtype=DTYPES.get(k, float)) for k, v in cols.items()})
        del cols
    del types
    p = Parsed(**{k: np.concatenate([q[k] for q in parts]) for k in parts[0]})
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, **p.__dict__)
    return p


# --- per-security monthly returns and the group indices ---


@dataclass
class Pairs:
    """One valid pair of one equity security: return over `span` months, dated month m (the
    pair's end). span 1 = consecutive months; span 2 = one month without a priced row between
    (used only by amendment A4)."""

    grp: np.ndarray
    sec: np.ndarray
    sid: np.ndarray
    m: np.ndarray
    span: np.ndarray
    r_price: np.ndarray
    income: np.ndarray  # span x y_(start) / 12, 0 where no yield was printed
    has_yield: np.ndarray
    weight: np.ndarray  # shares x price at the start, NaN where no share count
    drops: Counter[str]

    def take(self, sel: np.ndarray) -> Pairs:
        return Pairs(
            **{k: v[sel] for k, v in self.__dict__.items() if k != "drops"},
            drops=self.drops,
        )


YIELD_CARRY = 12  # months a printed yield is carried forward when the next one is missing


def carry_yield(sid: np.ndarray, m: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Rows sorted by security and month: the last printed yield of the same security at most
    YIELD_CARRY months old, NaN if none."""
    out = np.full(len(y), np.nan)
    last_s, last_m, last_y = None, -(10**6), math.nan
    for i in range(len(y)):
        if sid[i] != last_s:
            last_s, last_m, last_y = sid[i], -(10**6), math.nan
        if not math.isnan(y[i]):
            last_m, last_y = int(m[i]), float(y[i])
        if int(m[i]) - last_m <= YIELD_CARRY:
            out[i] = last_y
    return out


def pairs_of(p: Parsed) -> Pairs:
    """Rules: equity rows with a positive late price; the next priced month of the same
    security, one month later (span 1) or two (span 2, A4 only); the paid-up amount not
    changed where printed in both months (a call on partly paid shares is not a return;
    amendment A3: a value printed in one month only is not a change); price relative inside
    [1/MAX_REL, MAX_REL] (outside is a unit change or a typo); a security quoted twice in one
    month is left out that month. Income: span x the yield printed at the start (or carried
    from at most YIELD_CARRY months before) / 12, else none."""
    keep = p.equity & p.has_price & (p.grp != EXCLUDE_GROUP)
    idx = np.nonzero(keep)[0]
    order = idx[np.lexsort((p.m[idx], p.sid[idx]))]
    sid, m = p.sid[order], p.m[order]
    dup = np.zeros(len(order), dtype=bool)
    same = (sid[1:] == sid[:-1]) & (m[1:] == m[:-1])
    dup[1:] |= same
    dup[:-1] |= same
    drops: Counter[str] = Counter(duplicate_rows=int(dup.sum()))
    order, sid, m = order[~dup], sid[~dup], m[~dup]
    yff = carry_yield(sid, m, p.yld[order])
    a, b = order[:-1], order[1:]
    span = (m[1:] - m[:-1]).astype(int)
    ok = (sid[1:] == sid[:-1]) & ((span == 1) | (span == 2))
    drops["no_next_month"] = int(((sid[1:] == sid[:-1]) & (span > 2)).sum())
    pa, pb = p.paid[a], p.paid[b]
    paid_changed = np.isfinite(pa) & np.isfinite(pb) & ~np.isclose(pa, pb)
    rel = p.price[b] / p.price[a]
    in_range = (rel >= 1 / MAX_REL) & (rel <= MAX_REL)
    one = ok & (span == 1)
    drops["paid_up_changed"] = int((one & paid_changed).sum())
    drops["relative_out_of_range"] = int((one & ~paid_changed & ~in_range).sum())
    ok &= ~paid_changed & in_range
    y = yff[:-1][ok]
    a, b, sp = a[ok], b[ok], span[ok]
    w = p.shares[a] * p.price[a]
    return Pairs(
        grp=p.grp[b],
        sec=p.sec[b],
        sid=p.sid[b],
        m=p.m[b],
        span=sp,
        r_price=p.price[b] / p.price[a] - 1,
        income=np.where(np.isnan(y), 0.0, sp * y / 12),
        has_yield=~np.isnan(y),
        weight=np.where(w > 0, w, np.nan),
        drops=drops,
    )


def _agg(rr: np.ndarray, stat: str) -> float:
    return float(np.median(rr)) if stat == "median" else float(np.mean(rr))


def index_levels(
    pr: Pairs,
    key: np.ndarray,
    income: bool = True,
    min_secs: int = MIN_SECS,
    stat: str = "mean",
    fill: bool = True,
    first_zero: bool = False,
) -> tuple[dict[str, Levels], dict[str, dict[int, int]]]:
    """key -> chained total-return index: each month the equal-weighted mean (or the median)
    of the securities' one-month simple returns, counted with at least `min_secs` securities.
    Amendment A4 (`fill`): a run of exactly two uncounted months between counted months is
    filled from the two-month pairs ending at the run's last month (at least `min_secs`), the
    two-month return split into two equal geometric halves. Any other uncounted month breaks
    the series (the first counted month of a run is its base). `first_zero` (p1-stale-ownvol-1,
    the review note on A4): the first filled month gets 0 and the second the whole two-month
    return, so the first month's level uses no later price."""
    r = pr.r_price + (pr.income if income else 0.0)
    out: dict[str, Levels] = {}
    nsec: dict[str, dict[int, int]] = {}
    for k in sorted(set(key.tolist())):
        sel = key == k
        g1: dict[int, list[float]] = defaultdict(list)
        g2: dict[int, list[float]] = defaultdict(list)
        for mm, rr, sp in zip(
            pr.m[sel].tolist(), r[sel].tolist(), pr.span[sel].tolist(), strict=True
        ):
            (g1 if sp == 1 else g2)[mm].append(rr)
        cnt = {mm: len(v) for mm, v in g1.items()}
        ret = {mm: _agg(np.array(v), stat) for mm, v in g1.items() if len(v) >= min_secs}
        if fill and ret:
            for mm in range(min(ret), max(ret) + 1):
                run_ok = mm - 1 in ret and mm not in ret and mm + 1 not in ret and mm + 2 in ret
                v2 = g2.get(mm + 1, [])
                if run_ok and len(v2) >= min_secs:
                    two = _agg(np.array(v2), stat)
                    if first_zero:
                        ret[mm], ret[mm + 1] = 0.0, two
                    else:
                        ret[mm] = ret[mm + 1] = math.sqrt(1 + two) - 1
        lev: Levels = {}
        lvl, prev = 100.0, None
        for mm in sorted(ret):
            if prev is not None and mm == prev + 1:
                lvl *= 1 + ret[mm]
            lev[mm] = lvl
            prev = mm
        out[str(k)] = lev
        nsec[str(k)] = cnt
    return out, nsec


# --- the data step report (no returns, no levels: counts and shares only) ---


def data_report(p: Parsed, pr: Pairs) -> list[str]:
    out = ["## Data step: completeness (counts and shares only, no return)", ""]
    n2 = int((pr.span == 2).sum())
    pr = pr.take(pr.span == 1)
    first, last = int(p.m.min()), int(p.m.max())
    out.append(
        f"Rows parsed: {len(p.m):,} in three section files, months {ym_str(first)} to "
        f"{ym_str(last)}; {len(set(p.m.tolist()))} distinct months."
    )
    out.append("")
    out += [
        "| Section | Rows | Securities | Equity rows | Equity securities | Equity rows priced | "
        "Excluded (municipal loans) rows |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for s, name in SECTIONS.items():
        sel = p.sec == s
        eq = sel & p.equity & (p.grp != EXCLUDE_GROUP)
        out.append(
            f"| {name} | {int(sel.sum()):,} | {len(set(p.sid[sel].tolist())):,} | "
            f"{int(eq.sum()):,} | {len(set(p.sid[eq].tolist())):,} | "
            f"{(p.has_price[eq].mean() if eq.any() else 0):.3f} | "
            f"{int((sel & (p.grp == EXCLUDE_GROUP)).sum()):,} |"
        )
    out.append("")
    tot = sum(pr.drops.values()) + len(pr.m)
    out.append(
        f"Valid month-to-month equity pairs: {len(pr.m):,}. Dropped candidate pairs (equity, "
        f"priced): "
        + ", ".join(f"{k.replace('_', ' ')} {v:,}" for k, v in pr.drops.items())
        + f" (of {tot:,} sorted rows). Two-month pairs over one unpriced month (used only "
        f"to fill two-month gaps, amendment A4): {n2:,}."
    )
    out.append(
        f"Share of pairs with a printed yield (dividend income credited): "
        f"{pr.has_yield.mean():.3f}; with a share count (cap weight possible): "
        f"{np.isfinite(pr.weight).mean():.3f}."
    )
    out.append("")
    out += [
        "| Decade | Pairs Railways | Pairs Banks | Pairs Misc | Mean securities a month (all) | "
        "Yield share | Share-count share |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    dec = pr.m // 120
    for d in sorted(set(dec.tolist())):
        sel = dec == d
        nmon = len(set(pr.m[sel].tolist()))
        cells = [f"{int((sel & (pr.sec == s)).sum()):,}" for s in SECTIONS]
        out.append(
            f"| {d * 10}s | {' | '.join(cells)} | {sel.sum() / max(nmon, 1):.0f} | "
            f"{pr.has_yield[sel].mean():.2f} | {np.isfinite(pr.weight[sel]).mean():.2f} |"
        )
    out.append("")
    _, nsec = index_levels(pr, pr.grp)
    out += [
        "| Group | Pairs | Months with 5+ securities | First such month | Last | Median "
        "securities in counted months |",
        "|---|---:|---:|---|---|---:|",
    ]
    for g, cnt in nsec.items():
        good = sorted(k for k, v in cnt.items() if v >= MIN_SECS)
        med = float(np.median([cnt[k] for k in good])) if good else 0.0
        out.append(
            f"| {g} | {int((pr.grp == g).sum()):,} | {len(good)} | "
            f"{ym_str(good[0]) if good else '-'} | {ym_str(good[-1]) if good else '-'} | "
            f"{med:.0f} |"
        )
    return out + [""]


def classifier_check(p: Parsed) -> list[str]:
    """How the class was set: the cleaned `Type` where a type-table row matches (source id,
    month, late price), else the keyword filter; and how the filter agrees with it."""
    priced = p.has_price
    yl = priced & p.by_type
    out = [
        'Equity class: the cleaned `Type` ("Common Stock") where a row of P1\'s type table '
        "matches on source id, month and late price; else the keyword filter. The table has "
        "1,048,575 data rows, exactly Excel's row limit minus the header: the file is cut, so "
        "it covers part of the rows only.",
        "",
        f"- Priced rows classed by the cleaned Type: {yl.sum() / priced.sum():.3f} "
        f"({int(yl.sum()):,} of {int(priced.sum()):,}).",
    ]
    for s_, name in SECTIONS.items():
        sel = priced & (p.sec == s_)
        out.append(f"  - {name}: {(sel & p.by_type).sum() / max(sel.sum(), 1):.3f}")
    ce = yl & p.equity
    cn = yl & ~p.equity
    out += [
        f"- Filter agreement where the table classes: common-stock rows the filter calls equity "
        f"{(ce & p.filter_eq).sum() / max(ce.sum(), 1):.3f}; non-common rows the filter "
        f"calls equity {(cn & p.filter_eq).sum() / max(cn.sum(), 1):.3f}.",
        "",
    ]
    return out


def data_step(log: bool) -> None:
    p = parse_all()
    pr = pairs_of(p)
    text = [
        "# p1-stocks-1: data step (equity sections of private dataset P1, completeness only)",
        "",
        "Generated by `research/lib/p1stocks1.py data`. Counts and shares only: no return, "
        "index level, fall or rule position. Data: private dataset P1 (not named here; raw files "
        "stay in the local cache, never committed).",
        "",
    ]
    text += data_report(p, pr)
    text += classifier_check(p)
    DATA_OUT.write_text("\n".join(text) + "\n")
    print("\n".join(text))
    del log


# --- scoring: the pool's group segments, calendar, cluster-level timing (card) ---

FIRST, LAST, LAST_X = ym(1869, 1), ym(1926, 12), ym(1929, 12)
OUT = harness.RESEARCH / "results" / "p1-stocks-1.md"
WORLDS, CHECK_WORLDS = yb.WORLDS, yb.CHECK_WORLDS


def names(grp: np.ndarray) -> np.ndarray:
    """Group labels without '-' (the report code splits series names at '-')."""
    return np.char.replace(grp.astype(str), "-", ".")


def levels_of(pr: Pairs, income: bool = True, stat: str = "mean") -> dict[str, Levels]:
    lv, _ = index_levels(pr, names(pr.grp), income=income, stat=stat)
    return lv


def nsec_of(pr: Pairs) -> dict[str, int]:
    out: dict[str, set[int]] = defaultdict(set)
    for g, sid in zip(names(pr.grp).tolist(), pr.sid.tolist(), strict=True):
        out[g].add(sid)
    return {k: len(v) for k, v in out.items()}


def cluster_ids(spans: Sequence[tuple[int, int]]) -> np.ndarray:
    """`insure1.link` on month spans, as ids in the given order (sorted by peak, stable)."""
    cid = np.zeros(len(spans), dtype=int)
    c, end = -1, -(10**9)
    for i in sorted(range(len(spans)), key=lambda k: spans[k][0]):
        a, b = spans[i]
        if c >= 0 and a <= end:
            end = max(end, b)
        else:
            c, end = c + 1, b
        cid[i] = c
    return cid


def spans_of(
    segs: Sequence[i17.Seg], prs: Sequence[Sequence[tuple[int, int]]]
) -> list[tuple[int, int]]:
    return [(s.months[a], s.months[b]) for s, pr in zip(segs, prs, strict=True) for a, b in pr]


def cluster_gap(t: i17.Timing, spans: Sequence[tuple[int, int]]) -> tuple[float, np.ndarray]:
    """g_c = mean over the cluster's falls of (S rule - mean S over rotations); G_cl = mean g_c."""
    if not spans:
        return math.nan, np.zeros(0)
    g = t.rule.s_eps[0] - t.rot.s_eps.mean(axis=0)
    cid = cluster_ids(spans)
    gc = np.array([g[cid == c].mean() for c in range(int(cid.max()) + 1)])
    return float(gc.mean()), gc


def world_gaps(
    raws: Sequence[ib.Raw],
    paths: Sequence[np.ndarray],
    rng: np.random.Generator,
    d: float,
    lag: int,
) -> tuple[float, float]:
    """`p1bonds1.world_gap` (same draws), returning G and G_cl of the world."""
    segs, prs = [], []
    for raw, x in zip(raws, paths, strict=True):
        r_all = np.concatenate([[np.nan], np.expm1(x)])
        s = i17.build_seg(raw.series, raw.months, r_all, lag)
        if s is None:
            continue
        segs.append(s)
        prs.append(i17.pairs_of(s.r, d, d))
    if not segs or not any(prs):
        return math.nan, math.nan
    t = i17.timing(segs, prs, i17.offsets(segs, yb.WORLD_ROT, rng))
    return t.gap, cluster_gap(t, spans_of(segs, prs))[0]


def null_both(
    segs: Sequence[i17.Seg], d: float, kind: str, worlds: int, lag: int
) -> tuple[np.ndarray, np.ndarray]:
    raws, m, sd, phi, pools = yb.raws_of(segs)
    phi = np.zeros(len(phi)) if kind == "iid" else np.clip(np.nan_to_num(phi), -0.9, 0.9)
    rng = np.random.default_rng(yb.SEEDS[kind])
    g, gc = np.full(worlds, np.nan), np.full(worlds, np.nan)
    for w in range(worlds):
        if kind == "bb":
            paths = [i17.bb_path(rng, raw.per[1:], pools) for raw in raws]
        else:
            paths = [i17.ar1_path(rng, raw.per[1:], m, sd, phi) for raw in raws]
        g[w], gc[w] = world_gaps(raws, paths, rng, d, lag)
    return g, gc


@dataclass
class SResult:
    base: yb.Result
    gcl: float
    gc: np.ndarray
    cl_gaps: dict[str, np.ndarray]

    def p_cl(self, kind: str) -> float:
        g = self.cl_gaps.get(kind, np.zeros(0))
        g = g[np.isfinite(g)]
        return float((g >= self.gcl - 1e-12).mean()) if len(g) else math.nan

    @property
    def p_null_cl(self) -> float:
        return max(self.p_cl("ar1"), self.p_cl("bb"))

    @property
    def p_boot_cl(self) -> float:
        return i1.boot(self.gc.tolist())[1] if len(self.gc) else math.nan

    @property
    def verdict(self) -> str:
        b = self.base
        nz = sum(1 for v in b.cvals(lambda e: e.ins) if v != 0)
        if nz < yb.TOO_FEW:
            return "Too few falls"
        if not b.ins_ok:
            return "Does not hold"
        t = b.ev.t
        above = t.rule.s_mean[0] > t.fixed.s_mean[0]
        pn, pc, pb = b.p_null, self.p_null_cl, self.p_boot_cl
        if math.isnan(pn) or math.isnan(pc):
            return "Holds (timing not run)"
        if above and pn < 0.05 and pc < 0.05 and pb < 0.05:
            return "Holds, timing beyond autocorrelation (not exposure only)"
        if above and pn < 0.10 and pc < 0.10:
            return "In between"
        return "Holds only as lower exposure"


def evaluate(
    label: str,
    segs: list[i17.Seg],
    levels: dict[str, Levels],
    d: float,
    worlds: int,
    lag: int = 0,
    kinds: Sequence[str] = ("ar1", "bb", "iid"),
) -> SResult:
    ev = ib.evaluate(label, segs, d, d)
    linked = i1.link(ev.eps)
    prs = [i17.pairs_of(s.r, d, d) for s in segs]
    gcl, gc = cluster_gap(ev.t, spans_of(segs, prs))
    if len(gc) != len(linked):
        raise AssertionError(f"{label}: {len(gc)} clusters against {len(linked)} linked")
    gaps: dict[str, np.ndarray] = {}
    cgaps: dict[str, np.ndarray] = {}
    if worlds and ev.eps:
        yb.attach_raw(segs, levels, lag)
        for k in kinds:
            gaps[k], cgaps[k] = null_both(segs, d, k, worlds, lag)
    return SResult(yb.Result(label, d, ev, linked, gaps, worlds), gcl, gc, cgaps)


@dataclass
class Ctx:
    pr: Pairs
    levels: dict[str, Levels]
    nsec: dict[str, int]
    segs: list[i17.Seg]
    cnts: list[yb.Count]
    j: int


def setup() -> Ctx:
    pr = pairs_of(parse_all())
    levels = levels_of(pr)
    segs = yb.pool_segs(levels, lo=FIRST, hi=LAST)
    cnts = yb.fall_counts(segs)
    return Ctx(pr, levels, nsec_of(pr), segs, cnts, yb.choose(cnts))


HEADER = [
    "# p1-stocks-1: crash insurance of monthly `tsmom12` on London-quoted equities 1869-1926",
    "",
    "Card: `cards/p1-stocks-1.md`. Written by `lib/p1stocks1.py`. Data: private dataset P1 "
    "(London equity sections; not named here, raw data never committed). Only derived "
    "statistics appear here. Group index = chained equal-weighted mean of ordinary-share monthly "
    "total returns (price plus printed yield / 12), months with at least 5 securities; log "
    "points = 100 x natural log, rule minus holding. Cash earns 0 unless a row says otherwise.",
    "",
]


def before_section(c: Ctx) -> list[str]:
    acfs = np.array([yb.seg_stat(s).acf1 for s in c.segs])
    noise = [1.645 / math.sqrt(len(s.months) - 2) for s in c.segs]
    n_above = sum(1 for a, z in zip(acfs, noise, strict=True) if a > z)
    return [
        "## Before scoring (holding levels only; no rule position read)",
        "",
        f"Groups with any counted month: {len(c.levels)}; scored segments (12 warm-up + at "
        f"least 60 months, 1869-01..1926-12): {len(c.segs)} in "
        f"{len({s.series for s in c.segs})} groups; group-months scored: "
        f"{sum(len(s.months) - 1 for s in c.segs):,}. Lag-1 acf of the segments' monthly log "
        f"total returns: median {np.median(acfs):+.2f}, range {acfs.min():+.2f} to "
        f"{acfs.max():+.2f}; above the noise line 1.645/sqrt(n): {n_above} of {len(acfs)}.",
        "",
        "Fall counts on the ladder (card rule: the largest d with at least "
        f"{yb.MIN_LINKED} linked clusters):",
        "",
        *yb.counts_rows(c.cnts, c.j),
        "Column 'Securities' below = distinct equity securities with a valid pair in the group "
        "(all months 1869-1929).",
        "",
        *yb.segstat_rows(c.segs, c.nsec),
    ]


def before(log: bool) -> None:
    c = setup()
    text = HEADER + before_section(c)
    OUT.write_text("\n".join(text))
    if log:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        cc = "/".join(f"{x.falls}:{x.linked}" for x in c.cnts)
        note = (
            f"before scoring (card), holding levels only: {len(c.segs)} segments in "
            f"{len({s.series for s in c.segs})} groups; falls:linked clusters at "
            f"25/20/15/10/7.5/5% {cc}; threshold {c.cnts[c.j].d:.1%} "
            f"(research/results/p1-stocks-1.md)"
        )
        if f"| {IDEA} | before scoring" not in harness.TRIES.read_text():
            with harness.TRIES.open("a") as f:
                f.write(f"| {now} | {IDEA} | {note} | note | train | - | - | - | - | - | - |\n")
    print("\n".join(text))


SUM_HEAD = [
    yb.SUM_HEAD[0].rsplit("| Verdict |", 1)[0] + "| G_cl | p_cl AR1 / BB | p_boot_cl | Verdict |",
    yb.SUM_HEAD[1].rsplit("|---|", 1)[0] + "|---:|---|---:|---|",
]


def sum_row(r: SResult) -> str:
    head = yb.sum_row(r.base).rstrip(" |").rsplit("|", 1)[0]
    pc = f"{r.p_cl('ar1'):.3f} / {r.p_cl('bb'):.3f}" if r.cl_gaps else "not run"
    return f"{head}| {r.gcl:+.3f} | {pc} | {r.p_boot_cl:.3f} | {r.verdict} |"


def cluster_null_rows(r: SResult) -> list[str]:
    out = [
        f"Cluster level: G_cl = {r.gcl:+.3f} over {len(r.gc)} linked clusters (g_c above 0 in "
        f"{int((r.gc > 0).sum())}); cluster-resampling p_boot_cl = {r.p_boot_cl:.3f}.",
        "",
    ]
    if r.cl_gaps:
        out += [
            "| Null | Median G_cl (5-95%) | p: worlds with G_cl >= observed |",
            "|---|---:|---:|",
        ]
        for k, g in r.cl_gaps.items():
            out.append(f"| {k} | {yb.q(g)} | {r.p_cl(k):.3f} |")
        out += ["", f"p_null_cl (larger of AR1 and BB) = {r.p_null_cl:.3f}.", ""]
    return out


@dataclass
class SeriesView:
    name: str
    bv: yb.BookView
    d: float
    falls: list[tuple[int, int, float, float]]


def series_view(name: str, lev: Levels, hi: int = LAST) -> SeriesView | None:
    segs = yb.pool_segs({name: lev}, lo=FIRST, hi=hi)
    if not segs:
        return None
    bv = yb.book_view(segs)
    d, falls, _ = yb.book_falls(bv)
    return SeriesView(name, bv, d, falls)


def series_rows(views: Sequence[SeriesView]) -> list[str]:
    out = [
        "| Series | Months | Sharpe rule / hold | Worst DD rule / hold | Flips a year | d | Falls "
        "| I > 0 / ties | Sign p | Mean I, log pts |",
        "|---|---|---|---|---:|---:|---:|---|---:|---:|",
    ]
    for v in views:
        sr, _, mr = yb.book_stats(v.bv.rule)
        sh, _, mh = yb.book_stats(v.bv.hold)
        ins = [x[3] for x in v.falls]
        k, _, p = i1.sign_test(ins) if ins else (0, 0, math.nan)
        out.append(
            f"| {v.name} | {ym_str(v.bv.months[0])}..{ym_str(v.bv.months[-1])} | {sr:.2f} / "
            f"{sh:.2f} | {mr:.1%} / {mh:.1%} | {v.bv.flips_cy:.2f} | {v.d:.1%} | {len(ins)} | "
            f"{k} / {sum(1 for x in ins if x == 0)} | {p:.3g} | "
            f"{(np.mean(ins) if ins else math.nan):+.1f} |"
        )
    return out + [""]


def pool_row(now: str, v: SeriesView, variant: str) -> str:
    sh, tot, mdd = yb.book_stats(v.bv.rule)
    a = i17.month_end(v.bv.months[0]).isoformat()
    b = i17.month_end(v.bv.months[-1]).isoformat()
    return (
        f"| {now} | {IDEA} | {variant} | insure-check | train | {a} | {b} | {sh:.2f} | "
        f"{tot:+.1%} | {mdd:.1%} | {v.bv.flips_cy:.2f} |\n"
    )


def tries_row(now: str, variant: str, segs: Sequence[i17.Seg], cash: bool = False) -> str:
    return yb.tries_row(now, variant, segs, cash).replace(f"| {yb.IDEA} |", f"| {IDEA} |")


def run(log: bool, worlds: int, check_worlds: int) -> None:
    c = setup()
    pr, levels, segs, d, j = c.pr, c.levels, c.segs, c.cnts[c.j].d, c.j
    prim = evaluate("Primary", segs, levels, d, worlds)
    print(sum_row(prim), flush=True)
    res: list[tuple[str, SResult, list[i17.Seg]]] = []

    def add(key: str, r: SResult, sg: list[i17.Seg]) -> None:
        print(sum_row(r), flush=True)
        res.append((f"tsmom12m@p1-stocks-{key}", r, sg))

    cash = yb.boe_cash()
    segs_c = yb.pool_segs(levels, cash, lo=FIRST, hi=LAST)
    ev_c = ib.evaluate("Check 1: cash at the BoE discount rate", segs_c, d, d)
    variants = (
        ("price-only", "Check 2: price only", levels_of(pr, income=False)),
        ("median", "Check 4: median per group month", levels_of(pr, stat="median")),
    )
    for key, lab, lv in variants:
        sg = yb.pool_segs(lv, lo=FIRST, hi=LAST)
        cj = yb.choose(yb.fall_counts(sg))
        add(
            key,
            evaluate(f"{lab} (own rule: {yb.LADDER[cj]:.1%})", sg, lv, yb.LADDER[cj], check_worlds),
            sg,
        )
    sg = yb.pool_segs(levels, lo=ym(1880, 1), hi=LAST)
    add("1880on", evaluate("Check 3: 1880-1926 only", sg, levels, d, check_worlds), sg)
    p_f = parse_all()
    p_f.equity = p_f.filter_eq
    pr_f = pairs_of(p_f)
    lv = levels_of(pr_f)
    sg = yb.pool_segs(lv, lo=FIRST, hi=LAST)
    cj = yb.choose(yb.fall_counts(sg))
    add(
        "filter-only",
        evaluate(
            f"Check 5: keyword filter alone (own rule: {yb.LADDER[cj]:.1%})",
            sg,
            lv,
            yb.LADDER[cj],
            check_worlds,
        ),
        sg,
    )
    for k in (j - 1, j + 1):
        if 0 <= k < len(yb.LADDER):
            dk = yb.LADDER[k]
            add(
                f"d{dk:.3f}",
                evaluate(f"Check 6: d = {dk:.1%}", segs, levels, dk, check_worlds),
                segs,
            )
    sg = yb.pool_segs(levels, lag=1, lo=FIRST, hi=LAST)
    add("lag1", evaluate("Check 7: signal one month older", sg, levels, d, check_worlds, lag=1), sg)
    for key, lab, lo, hi in (
        ("era1", "Check 8a: 1869-1899", FIRST, ym(1899, 12)),
        ("era2", "Check 8b: 1899-1926 (1899 warm-up)", ym(1899, 1), LAST),
        ("to1929", "Check 10: span to 1929-12", FIRST, LAST_X),
    ):
        sg = yb.pool_segs(levels, lo=lo, hi=hi)
        add(key, evaluate(lab, sg, levels, d, check_worlds), sg)

    sec_lv, _ = index_levels(pr, pr.sec)
    pool_lv, _ = index_levels(pr, np.full(len(pr.m), "pool"))
    views = [
        v
        for v in (
            series_view(n, lv_)
            for n, lv_ in [("pool", pool_lv["pool"])] + [(SECTIONS[k], sec_lv[k]) for k in SECTIONS]
        )
        if v is not None
    ]
    v29 = series_view("pool to 1929", pool_lv["pool"], LAST_X)

    text = list(HEADER) + before_section(c)
    text += ["## Summary", "", *SUM_HEAD, sum_row(prim), *(sum_row(r) for _, r, _ in res), ""]
    k1 = sum(e.ins_tb > 0 for e in ev_c.eps)
    text += [
        f"Check 1 (cash at the BoE discount rate when out; no nulls): falls with I > 0 {k1} of "
        f"{len(ev_c.eps)}; sign p {i1.sign_test([e.ins_tb for e in ev_c.eps])[2]:.3g}; mean S "
        f"{np.mean([e.ins_tb / abs(e.hold) for e in ev_c.eps]):+.2f}.",
        "",
        f"**Primary verdict: {prim.verdict}** ({prim.base.qualifiers}).",
        "",
        "## Primary: tests",
        "",
        *yb.test_rows(prim.base),
        "## Primary: timing controls and AR-preserving nulls (single falls)",
        "",
        *yb.control_rows(prim.base),
        "## Primary: cluster-level timing",
        "",
        *cluster_null_rows(prim),
        "## Check 9: the pooled index and the section indices as single series (description)",
        "",
        *series_rows(views + ([v29] if v29 else [])),
        "## Primary: linked clusters",
        "",
        *yb.cluster_rows(prim.base),
        "## Primary: single falls",
        "",
        *yb.fall_rows(prim.base),
    ]
    OUT.write_text(
        "\n".join(text).replace("| Countries |", "| Groups |").replace("| Country |", "| Group |")
    )
    if log:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        rows = [pool_row(now, views[0], "tsmom12m@p1-stocks-pool")]
        rows.append(tries_row(now, "tsmom12m@p1-stocks-groupbook", segs))
        rows.append(tries_row(now, "tsmom12m@p1-stocks-cash-boe-groupbook", segs_c, True))
        rows += [tries_row(now, f"{key}-groupbook", sg) for key, _, sg in res]
        if v29:
            rows.append(pool_row(now, v29, "tsmom12m@p1-stocks-pool-to1929"))
        print(f"rows appended: {append_rows(rows)}")
    print(f"Primary verdict: {prim.verdict} ({prim.base.qualifiers})")


def append_rows(rows: Sequence[str]) -> int:
    text = harness.TRIES.read_text()
    new = [r for r in rows if f"| {IDEA} | {r.split(' | ')[2]} |" not in text]
    with harness.TRIES.open("a") as f:
        f.writelines(new)
    return len(new)


def main(argv: Sequence[str]) -> None:
    cmd = argv[0] if argv else "data"
    worlds = int(argv[argv.index("--worlds") + 1]) if "--worlds" in argv else WORLDS
    cw = int(argv[argv.index("--check-worlds") + 1]) if "--check-worlds" in argv else CHECK_WORLDS
    if cmd == "data":
        data_step("--log" in argv)
    elif cmd == "before":
        before("--log" in argv)
    elif cmd == "run":
        run("--log" in argv, worlds, cw)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main(sys.argv[1:])
