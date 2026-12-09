"""p1-stale-ownvol-1: a stale-price check of the P1 equity index, then `own_vol_70` (rule X) on
the P1 equity pool with #231's paired-Sharpe design (London equities 1869-1926, private
dataset P1).

    uv run python -I research/lib/p8audit.py research/lib/p1staleownvol1.py data
    uv run python -I research/lib/p8audit.py research/lib/p1staleownvol1.py part1 [--worlds N]
    uv run python -I research/lib/p8audit.py research/lib/p1staleownvol1.py part2

Card: research/cards/p1-stale-ownvol-1.md. Data: private dataset P1 (never named, cited or
committed in this public repo; paths from the private registry, as `p1stocks1`). The loader,
equity filter, groups, pairs, crash calendar, scores, tests and null worlds are p1-stocks-1's
(`p1stocks1`, PR #415) unchanged; new here are the trade-evidence columns (the month's high and
low), the stale-price-robust pairs, the A4 fill without the next month's price, and the own-vol
run on the group indices with `pooled2_core` (#231's code). Only statistics leave the cache.
"""

from __future__ import annotations

import csv
import io
import math
import sys
import zipfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness  # noqa: E402
import insure1709 as i17  # noqa: E402
import p1bonds1 as yb  # noqa: E402
import p1stocks1 as ps  # noqa: E402

IDEA = "p1-stale-ownvol-1"
ym, ym_str = i17.ym, i17.ym_str
EXTRA = "p1-stale-ownvol-1/extra-v1.npz"  # under the cache root; derived, never committed
RES = harness.RESEARCH / "results"
DATA_OUT = RES / "p1-stale-ownvol-1-data.md"
FIRST, LAST = ps.FIRST, ps.LAST


# --- trade evidence: the month's high and low, aligned row for row with `ps.parse_all` ---


@dataclass
class Extra:
    m: np.ndarray  # ym, for the alignment check
    high: np.ndarray
    low: np.ndarray
    lb_num: np.ndarray  # bool: the last-business column holds a number (a price, not a date)


def parse_extra(root: Path | None = None) -> Extra:
    """The month's high and low price per row, in `ps.parse_all`'s row order (same files, same
    row skip rule). Cached as a compact derived file under the cache root."""
    root = root or i17.cache_root()
    path = root / EXTRA
    if path.exists():
        z = np.load(path, allow_pickle=False)
        return Extra(**{k: z[k] for k in z.files})
    cols: dict[str, list[float | int | bool]] = {"m": [], "high": [], "low": [], "lb_num": []}
    for src in ps.p1_files(root)[0]:
        with zipfile.ZipFile(src) as zf:
            text = io.TextIOWrapper(zf.open(zf.namelist()[0]), encoding="utf-8", errors="replace")
            for r in csv.DictReader(text):
                try:
                    m = ym(int(r["year"]), int(r["month"]))
                except (KeyError, ValueError):
                    continue
                cols["m"].append(m)
                cols["high"].append(ps.num(r.get("pricemonthhigh")))
                cols["low"].append(ps.num(r.get("pricemonthlow")))
                cols["lb_num"].append(math.isfinite(ps.num(r.get("lastbusiness"))))
    ex = Extra(
        m=np.array(cols["m"], dtype=np.int32),
        high=np.array(cols["high"], dtype=float),
        low=np.array(cols["low"], dtype=float),
        lb_num=np.array(cols["lb_num"], dtype=bool),
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, **ex.__dict__)
    return ex


def traded(ex: Extra) -> np.ndarray:
    """Trade evidence in the month: high and low both printed and the high above the low."""
    ok = np.isfinite(ex.high) & np.isfinite(ex.low)
    return ok & (np.where(ok, ex.high, 0.0) > np.where(ok, ex.low, 0.0))


def pair_index(p: ps.Parsed) -> tuple[np.ndarray, np.ndarray]:
    """Row indices (start, end) of the pairs `ps.pairs_of` keeps, in its order (same rules)."""
    keep = p.equity & p.has_price & (p.grp != ps.EXCLUDE_GROUP)
    idx = np.nonzero(keep)[0]
    order = idx[np.lexsort((p.m[idx], p.sid[idx]))]
    sid, m = p.sid[order], p.m[order]
    dup = np.zeros(len(order), dtype=bool)
    same = (sid[1:] == sid[:-1]) & (m[1:] == m[:-1])
    dup[1:] |= same
    dup[:-1] |= same
    order, sid, m = order[~dup], sid[~dup], m[~dup]
    a, b = order[:-1], order[1:]
    span = (m[1:] - m[:-1]).astype(int)
    ok = (sid[1:] == sid[:-1]) & ((span == 1) | (span == 2))
    pa, pb = p.paid[a], p.paid[b]
    paid_changed = np.isfinite(pa) & np.isfinite(pb) & ~np.isclose(pa, pb)
    rel = p.price[b] / p.price[a]
    in_range = (rel >= 1 / ps.MAX_REL) & (rel <= ps.MAX_REL)
    ok &= ~paid_changed & in_range
    return a[ok], b[ok]


@dataclass
class Ctx:
    p: ps.Parsed
    pr: ps.Pairs
    a: np.ndarray
    b: np.ndarray
    tr: np.ndarray  # per row: traded

    def keep(self, mode: str) -> np.ndarray:
        """Pairs kept: 'all' (p1-stocks-1), 'both' (both ends traded), 'end' (end traded)."""
        if mode == "all":
            return np.ones(len(self.a), dtype=bool)
        if mode == "both":
            return self.tr[self.a] & self.tr[self.b]
        if mode == "end":
            return self.tr[self.b]
        raise ValueError(mode)

    def pairs(self, mode: str) -> ps.Pairs:
        return self.pr.take(self.keep(mode))


def setup() -> Ctx:
    p = ps.parse_all()
    ex = parse_extra()
    if len(ex.m) != len(p.m) or not np.array_equal(ex.m, p.m):
        raise AssertionError("trade-evidence rows do not align with the parsed quotes")
    pr = ps.pairs_of(p)
    a, b = pair_index(p)
    if not (np.array_equal(p.m[b], pr.m) and np.array_equal(p.sid[b], pr.sid)):
        raise AssertionError("pair_index does not reproduce pairs_of")
    return Ctx(p, pr, a, b, traded(ex))


# --- counts only (no return, level, fall or position) ---


def counted_months(pr: ps.Pairs) -> dict[str, set[int]]:
    """Group -> months with at least MIN_SECS one-month pairs, plus A4 fills (two-month runs
    between counted months with MIN_SECS two-month pairs at the run's end). Counts only."""
    out: dict[str, set[int]] = {}
    g = ps.names(pr.grp)
    for k in sorted(set(g.tolist())):
        sel = g == k
        m1 = pr.m[sel & (pr.span == 1)]
        m2 = pr.m[sel & (pr.span == 2)]
        u1, c1 = np.unique(m1, return_counts=True)
        u2, c2 = np.unique(m2, return_counts=True)
        ok = {int(x) for x, c in zip(u1, c1, strict=True) if c >= ps.MIN_SECS}
        two = {int(x) for x, c in zip(u2, c2, strict=True) if c >= ps.MIN_SECS}
        if ok:
            for mm in range(min(ok), max(ok) + 1):
                gap2 = mm - 1 in ok and mm not in ok and mm + 1 not in ok and mm + 2 in ok
                if gap2 and mm + 1 in two:
                    ok |= {mm, mm + 1}
        out[k] = ok
    return out


def seg_structure(months: dict[str, set[int]]) -> list[i17.Seg]:
    """p1-stocks-1's segments (12 warm-up + at least 60 scored months, 1869-01..1926-12) from
    the counted months alone: flat placeholder levels, no return is read."""
    flat = {k: dict.fromkeys(sorted(v), 100.0) for k, v in months.items() if v}
    return yb.pool_segs(flat, lo=FIRST, hi=LAST)


def data_step() -> None:
    c = setup()
    p, tr = c.p, c.tr
    eq = p.equity & p.has_price & (p.grp != ps.EXCLUDE_GROUP)
    ex = parse_extra()
    hl = np.isfinite(ex.high) & np.isfinite(ex.low)
    L = [
        "# p1-stale-ownvol-1: data step (trade evidence in P1's equity rows; counts only)",
        "",
        "Generated by `research/lib/p1staleownvol1.py data`. Counts and shares only: no return, "
        "index level, fall, autocorrelation or rule position. Data: private dataset P1 (not "
        "named here; raw files stay in the local cache, never committed). Equity rows, groups and "
        "pairs are p1-stocks-1's (`p1stocks1`, amendment A1-A4).",
        "",
        "## Trade evidence per priced equity row, by decade",
        "",
        "'High and low' = both the month's high and low printed; 'high > low' = printed and "
        "different (the card's trade evidence); 'high = low' = printed and equal; 'last-business "
        "number' = the source's last-business column holds a number (it is a price, not a date).",
        "",
        "| Decade | Section | Priced equity rows | High and low | High > low | High = low | "
        "Last-business number |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    dec = p.m // 120
    for d in sorted(set(dec[eq].tolist())):
        for s, name in ps.SECTIONS.items():
            sel = eq & (dec == d) & (p.sec == s)
            n = int(sel.sum())
            if not n:
                continue
            heq = sel & hl & (np.nan_to_num(ex.high) == np.nan_to_num(ex.low))
            L.append(
                f"| {d * 10}s | {name} | {n:,} | {(sel & hl).sum() / n:.2f} | "
                f"{(sel & tr).sum() / n:.2f} | {heq.sum() / n:.2f} | "
                f"{(sel & ex.lb_num).sum() / n:.2f} |"
            )
    L += ["", "## Pairs kept by each filter, by decade (one-month; two-month in brackets)", ""]
    L += [
        "| Decade | All pairs | Both ends traded | share | End traded | share |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    kb, ke = c.keep("both"), c.keep("end")
    pdec = c.pr.m // 120
    for d in sorted(set(pdec.tolist())):
        sel = pdec == d
        one, two = sel & (c.pr.span == 1), sel & (c.pr.span == 2)
        n = int(one.sum())
        L.append(
            f"| {d * 10}s | {n:,} ({int(two.sum()):,}) | {int((one & kb).sum()):,} "
            f"({int((two & kb).sum()):,}) | {(one & kb).sum() / max(n, 1):.2f} | "
            f"{int((one & ke).sum()):,} ({int((two & ke).sum()):,}) | "
            f"{(one & ke).sum() / max(n, 1):.2f} |"
        )
    L += [
        "",
        "## Group months counted (5+ securities) and segments, per filter",
        "",
        "| Group | Counted months all / both / end | Securities with a pair all / both / end |",
        "|---|---|---|",
    ]
    cm = {mode: counted_months(c.pairs(mode)) for mode in ("all", "both", "end")}
    nsec = {mode: ps.nsec_of(c.pairs(mode)) for mode in ("all", "both", "end")}
    for g in sorted(cm["all"]):
        L.append(
            f"| {g} | {' / '.join(str(len(cm[x].get(g, set()))) for x in cm)} | "
            f"{' / '.join(str(nsec[x].get(g, 0)) for x in nsec)} |"
        )
    L += [
        "",
        "| Filter | Segments | Groups with a segment | Scored group-months 1869-1926 | "
        "Share of 'all' |",
        "|---|---:|---:|---:|---:|",
    ]
    base = None
    for mode, segs in ((x, seg_structure(cm[x])) for x in cm):
        n = sum(len(s.months) - 1 for s in segs)
        base = base or n
        L.append(
            f"| {mode} | {len(segs)} | {len({s.series for s in segs})} | {n:,} | {n / base:.2f} |"
        )
    L.append("")
    DATA_OUT.write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main(argv: Sequence[str]) -> None:
    cmd = argv[0] if argv else "data"
    if cmd == "data":
        data_step()
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main(sys.argv[1:])
