"""yale-stocks-1: trend's crash insurance on London-quoted equities 1869-1929 (Yale ICF IMM).

    uv run python -I research/lib/yalestocks1.py data             # completeness, no returns
    uv run python -I research/lib/yalestocks1.py before [--log]   # threshold counts only
    uv run python -I research/lib/yalestocks1.py run [--log] [--worlds N] [--check-worlds N]

Card: research/cards/yale-stocks-1.md. Data: Yale School of Management, International Center for
Finance (Yale ICF), London Investor's Monthly Manual section files `Railways_new.csv`,
`Banks_new.csv`, `Misc_new.csv` (browser download, pinned as `snaps.MANUAL_YALE_PIN`) and
`Stocks_new.csv` (government stocks, cached by data-wide-2, `snaps.DATA_WIDE2_YALE_PIN`).
Non-commercial research use; raw files are never committed or redistributed, the zips are streamed
and only a compact parsed copy is written, into the cache. Only statistics leave the cache.

The rule, episodes, scores, tests, controls and null worlds are the code of `insure1709`,
`insure1`, `insurebonds1` and `yalebonds1` (PR #399), unchanged; new here are the loader, the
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
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness  # noqa: E402
import insure1709 as i17  # noqa: E402
import snaps  # noqa: E402

IDEA = "yale-stocks-1"
ym, ym_str = i17.ym, i17.ym_str
Levels = dict[int, float]

SECTIONS = {"R": "Railways", "B": "Banks", "M": "Misc"}
FILES = {"R": "Railways_new", "B": "Banks_new", "M": "Misc_new"}
PARSED = "yale-stocks-1/quotes-v2.npz"  # under the cache root; derived, never committed
DATA_OUT = harness.RESEARCH / "results" / "yale-stocks-1-data.md"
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
    """Keyword fallback for rows without a Yale `Type`: ordinary, deferred and founders' shares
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
    """Section code + group from the IMM page heading (`region`; Banks: `industrydes`)."""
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
    sid: np.ndarray  # section + id + security key (str)
    m: np.ndarray  # ym (int)
    price: np.ndarray
    paid: np.ndarray
    yld: np.ndarray
    shares: np.ndarray
    equity: np.ndarray  # bool: Yale's Type where matched, else the keyword filter
    has_price: np.ndarray  # bool
    filter_eq: np.ndarray  # bool: the keyword filter alone
    by_yale: np.ndarray  # bool: class taken from Yale's Type


YaleTypes = dict[tuple[str, int, float], bool]


def yale_types(root: Path | None = None) -> YaleTypes:
    """(IMM id, month, late price) -> Yale's cleaned `Type` is "Common Stock", from
    Totaldata.csv (cut at Excel's row limit, so it covers part of the rows only)."""
    root = root or i17.cache_root()
    out: YaleTypes = {}
    with zipfile.ZipFile(root / snaps.DATA_WIDE2_YALE_PIN / "Totaldata.zip") as zf:
        text = io.TextIOWrapper(zf.open("Totaldata.csv"), encoding="utf-8", errors="replace")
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
    sec: str, rows: Iterable[dict[str, str]], yale: YaleTypes | None = None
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
        out["sec"].append(sec)
        out["grp"].append(group_of(sec, head))
        # one security = one IMM id and one description: an id can carry several lines
        out["sid"].append(f"{sec}{r.get('id')}|{desc.lower()}")
        out["m"].append(m)
        out["price"].append(p)
        out["paid"].append(num(r.get("capitalpaid")))
        out["yld"].append(yield_of(r))
        out["shares"].append(num(r.get("capitalnumshare")))
        filt = is_equity(desc, r.get("percentfrmsecdes") or "")
        yk = (r.get("id") or "", m, round(p, 4)) if p > 0 else None
        yt = (yale or {}).get(yk) if yk else None  # type: ignore[arg-type]
        out["filter_eq"].append(filt)
        out["by_yale"].append(yt is not None)
        out["equity"].append(filt if yt is None else yt)
        out["has_price"].append(p > 0)
    return out


def parse_all(root: Path | None = None) -> Parsed:
    root = root or i17.cache_root()
    path = root / PARSED
    if path.exists():
        z = np.load(path, allow_pickle=False)
        return Parsed(**{k: z[k] for k in z.files})
    cols: dict[str, list[object]] = defaultdict(list)
    yale = yale_types(root)
    for sec, name in FILES.items():
        with zipfile.ZipFile(root / snaps.MANUAL_YALE_PIN / f"{name}.csv.zip") as zf:
            text = io.TextIOWrapper(zf.open(f"{name}.csv"), encoding="utf-8", errors="replace")
            for k, v in parse_rows(sec, csv.DictReader(text), yale).items():
                cols[k] += v
    p = Parsed(
        sec=np.array(cols["sec"]),
        grp=np.array(cols["grp"]),
        sid=np.array(cols["sid"]),
        m=np.array(cols["m"], dtype=np.int32),
        price=np.array(cols["price"], dtype=float),
        paid=np.array(cols["paid"], dtype=float),
        yld=np.array(cols["yld"], dtype=float),
        shares=np.array(cols["shares"], dtype=float),
        equity=np.array(cols["equity"], dtype=bool),
        has_price=np.array(cols["has_price"], dtype=bool),
        filter_eq=np.array(cols["filter_eq"], dtype=bool),
        by_yale=np.array(cols["by_yale"], dtype=bool),
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, **p.__dict__)
    return p


# --- per-security monthly returns and the group indices ---


@dataclass
class Pairs:
    """One valid month-to-month pair of one equity security: return dated month m."""

    grp: np.ndarray
    sec: np.ndarray
    m: np.ndarray
    r_price: np.ndarray
    income: np.ndarray  # y_(t-1) / 12, 0 where no yield was printed
    has_yield: np.ndarray
    weight: np.ndarray  # shares x price at t-1, NaN where no share count
    drops: Counter[str]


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
    """Rules: equity rows with a positive late price; consecutive calendar months of the same
    security; same paid-up amount in both months (a call on partly paid shares is not a
    return); price relative inside [1/MAX_REL, MAX_REL] (outside is a unit change or a typo);
    a security quoted twice in one month is left out that month. Income: the yield printed at
    t-1 (or carried from at most YIELD_CARRY months before) / 12, else none."""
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
    a, b = order[:-1], order[1:]
    ok = (sid[1:] == sid[:-1]) & (m[1:] == m[:-1] + 1)
    drops["no_consecutive_month"] = int((~ok).sum())
    pa, pb = p.paid[a], p.paid[b]
    paid_same = (np.isnan(pa) & np.isnan(pb)) | np.isclose(pa, pb, equal_nan=False)
    rel = p.price[b] / p.price[a]
    in_range = (rel >= 1 / MAX_REL) & (rel <= MAX_REL)
    drops["paid_up_changed"] = int((ok & ~paid_same).sum())
    drops["relative_out_of_range"] = int((ok & paid_same & ~in_range).sum())
    ok &= paid_same & in_range
    yff = carry_yield(sid, m, p.yld[order])
    a, b = a[ok], b[ok]
    y = yff[:-1][ok]
    w = p.shares[a] * p.price[a]
    return Pairs(
        grp=p.grp[b],
        sec=p.sec[b],
        m=p.m[b],
        r_price=p.price[b] / p.price[a] - 1,
        income=np.where(np.isnan(y), 0.0, y / 12),
        has_yield=~np.isnan(y),
        weight=np.where(w > 0, w, np.nan),
        drops=drops,
    )


def index_levels(
    pr: Pairs,
    key: np.ndarray,
    income: bool = True,
    weighting: str = "equal",
    min_secs: int = MIN_SECS,
    stat: str = "mean",
) -> tuple[dict[str, Levels], dict[str, dict[int, int]]]:
    """key -> chained total-return index: each month the equal- (or cap-) weighted mean (or
    the median) of the securities' simple returns; a month with fewer than `min_secs` pairs
    breaks the series (the first counted month of a run is its base)."""
    r = pr.r_price + (pr.income if income else 0.0)
    out: dict[str, Levels] = {}
    nsec: dict[str, dict[int, int]] = {}
    for k in sorted(set(key.tolist())):
        sel = key == k
        ms, rs, ws = pr.m[sel], r[sel], pr.weight[sel]
        order = np.argsort(ms, kind="stable")
        ms, rs, ws = ms[order], rs[order], ws[order]
        cuts = np.flatnonzero(np.diff(ms)) + 1
        lev: Levels = {}
        cnt: dict[int, int] = {}
        lvl, prev = 100.0, None
        for mm, rr, ww in zip(
            np.split(ms, cuts), np.split(rs, cuts), np.split(ws, cuts), strict=True
        ):
            month = int(mm[0])
            if weighting == "cap":
                good = np.isfinite(ww)
                rr, ww = rr[good], ww[good]
            cnt[month] = len(rr)
            if len(rr) < min_secs:
                prev = None
                continue
            if stat == "median":
                g = float(np.median(rr))
            elif weighting == "cap":
                g = float(np.sum(rr * ww) / np.sum(ww))
            else:
                g = float(np.mean(rr))
            if prev is not None and month == prev + 1:
                lvl *= 1 + g
            lev[month] = lvl
            prev = month
        out[str(k)] = lev
        nsec[str(k)] = cnt
    return out, nsec


# --- the data step report (no returns, no levels: counts and shares only) ---


def data_report(p: Parsed, pr: Pairs) -> list[str]:
    out = ["## Data step: completeness (counts and shares only, no return)", ""]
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
        + f" (of {tot:,} sorted rows)."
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
    """How the class was set: Yale's cleaned `Type` where a Totaldata.csv row matches (IMM id,
    month, late price), else the keyword filter; and how the filter agrees with Yale."""
    priced = p.has_price
    yl = priced & p.by_yale
    out = [
        'Equity class: Yale\'s cleaned `Type` ("Common Stock") where a Totaldata.csv row '
        "matches on IMM id, month and late price; else the keyword filter. Totaldata.csv has "
        "1,048,575 data rows, exactly Excel's row limit minus the header: the file is cut, so "
        "it covers part of the rows only.",
        "",
        f"- Priced rows classed by Yale's Type: {yl.sum() / priced.sum():.3f} "
        f"({int(yl.sum()):,} of {int(priced.sum()):,}).",
    ]
    for s_, name in SECTIONS.items():
        sel = priced & (p.sec == s_)
        out.append(f"  - {name}: {(sel & p.by_yale).sum() / max(sel.sum(), 1):.3f}")
    ce = yl & p.equity
    cn = yl & ~p.equity
    out += [
        f"- Filter agreement where Yale classes: Yale common stock rows the filter calls equity "
        f"{(ce & p.filter_eq).sum() / max(ce.sum(), 1):.3f}; Yale non-common rows the filter "
        f"calls equity {(cn & p.filter_eq).sum() / max(cn.sum(), 1):.3f}.",
        "",
    ]
    return out


def data_step(log: bool) -> None:
    p = parse_all()
    pr = pairs_of(p)
    text = [
        "# yale-stocks-1: data step (IMM equity sections, completeness only)",
        "",
        "Generated by `research/lib/yalestocks1.py data`. Counts and shares only: no return, "
        "index level, fall or rule position. Data: Yale ICF, London Investor's Monthly Manual "
        "(non-commercial research use; raw files stay in the cache).",
        "",
    ]
    text += data_report(p, pr)
    text += classifier_check(p)
    DATA_OUT.write_text("\n".join(text) + "\n")
    print("\n".join(text))
    del log


def main(argv: Sequence[str]) -> None:
    cmd = argv[0] if argv else "data"
    if cmd == "data":
        data_step("--log" in argv)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main(sys.argv[1:])
