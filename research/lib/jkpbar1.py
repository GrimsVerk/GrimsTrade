"""jkp-bar-1: pure functions for scoring the JKP global factors at the pick bar.

Card: research/cards/jkp-bar-1.md. No file access here; `jkpbar1_run.py` reads the cache.

- `parse_table9(text, names)`: factor -> (cluster, publication year, sign, original
  significance) from the text of Table 9 ("Factor and Cluster Details") of the JKP
  documentation (pdftotext -layout). Bibliographic metadata only.
- `cost_class(cluster)` and `HAIRCUT`: the card's monthly cost haircut by cluster.
- `post_start(year)`: the first post-publication month (January of the year after).
- `effective_n(corr)`: Li and Ji (2005) effective number of tests from a correlation matrix.
- `trend_plus(trend, book, ...)`: the card's C3, half the risk in trend, half in a book.

Scoring helpers (JK-Memmel z, bootstrap, combinations, bar z) are osap-bar-1's (`osapbar1`).
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date

import numpy as np

CLUSTERS = (
    "Accruals",
    "Debt Issuance",
    "Investment",
    "Low Leverage",
    "Low Risk",
    "Momentum",
    "Profit Growth",
    "Profitability",
    "Quality",
    "Seasonality",
    "Size",
    "Short-Term Reversal",
    "Value",
)
JKP_PAPER_YEAR = 2023  # Jensen, Kelly and Pedersen (2023, JF): factors without an original paper
HAIRCUT = {"low": 0.0010, "mid": 0.0030, "high": 0.0060}  # a month, decimal
HIGH = {"Short-Term Reversal", "Seasonality"}
MID = {"Momentum", "Low Risk", "Profit Growth"}
NAME_COL = 28  # a factor name starts right of the description column

_ROW = re.compile(r"(\d{4})-(\d{4})\s+(-?1)\s+([01])\s*$")
_YEAR = re.compile(r"\((\d{4})\)")


@dataclass(frozen=True)
class Meta:
    cluster: str
    year: int | None  # the cited paper's year; None when Table 9 cites no paper
    sign: int
    signif: int  # 1: significant in the original paper (Table 9 "Orig. Signif.")


def _find_name(line: str, spaced: Mapping[str, str]) -> tuple[str, int] | None:
    """The factor whose spaced name appears right of the description column (longest wins)."""
    best: tuple[str, int, int] | None = None
    for name, sp in spaced.items():
        for m in re.finditer(r"(?<![A-Za-z0-9_])" + re.escape(sp) + r"(?![a-z0-9_])", line):
            if m.start() < NAME_COL:
                continue
            if best is None or len(sp) > best[2]:
                best = (name, m.end(), len(sp))
    return None if best is None else (best[0], best[1])


def parse_table9(text: str, names: Iterable[str]) -> dict[str, Meta]:
    """Parse Table 9 of the JKP documentation (layout text). Raises if a name is missing."""
    start = text.index("Factor and Cluster Details")
    end = text.index("Other Factors", start)
    lines = [ln for ln in text[start:end].splitlines() if ln.strip()]
    spaced = {n: n.replace("_", " ") for n in names}
    out: dict[str, Meta] = {}
    cluster = ""
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s in CLUSTERS:
            cluster = s
            continue
        m = _ROW.search(ln)
        if not m:
            continue
        body = ln[: m.start()]
        hit = _find_name(body, spaced)
        cite = ""
        if hit is not None:
            name, pos = hit
            cite = body[pos:]
        elif i > 0 and (prev := _find_name(lines[i - 1], spaced)) is not None:
            name = prev[0]
            cite = body
        else:
            raise ValueError(f"no factor name on a Table 9 row (line {i})")
        y = _YEAR.search(cite)
        if y is None and cite.strip() and i + 1 < len(lines):
            nxt = lines[i + 1]
            if not _ROW.search(nxt) and nxt.strip() not in CLUSTERS:
                y = _YEAR.search(nxt)
        if name in out:
            raise ValueError(f"factor {name} twice in Table 9")
        out[name] = Meta(
            cluster=cluster,
            year=int(y.group(1)) if y else None,
            sign=int(m.group(3)),
            signif=int(m.group(4)),
        )
    missing = sorted(set(spaced) - set(out))
    if missing:
        raise ValueError(f"factors missing from Table 9: {missing}")
    return out


def pub_year(meta: Meta) -> int:
    return meta.year if meta.year is not None else JKP_PAPER_YEAR


def post_start(year: int) -> date:
    """First month surely after publication: January of the year after."""
    return date(year + 1, 1, 1)


def cost_class(cluster: str) -> str:
    """high: short-term reversal and seasonality (signals that change every month); mid:
    momentum, low risk and profit growth (monthly or quarterly updates); low: the
    accounting-based clusters (annual updates)."""
    if cluster in HIGH:
        return "high"
    if cluster in MID:
        return "mid"
    return "low"


def effective_n(corr: np.ndarray) -> float:
    """Li and Ji (2005): sum over eigenvalues of I(l >= 1) + (l - floor(l))."""
    ev = np.clip(np.linalg.eigvalsh(np.asarray(corr, dtype=float)), 0.0, None)
    return float(sum((1.0 if v >= 1.0 else 0.0) + (v - math.floor(v)) for v in ev))


def trend_plus(
    trend: Mapping[date, float],
    book: Mapping[date, float],
    look: int = 36,
    min_obs: int = 24,
) -> dict[date, float]:
    """Half the risk in each sleeve: weights 1 / SD of each sleeve's last `look` months
    (at least `min_obs`, ending t-1), normalised to sum to 1. Months where both exist."""
    ms = sorted(set(trend) & set(book))
    out: dict[date, float] = {}
    for i, m in enumerate(ms):
        past = ms[max(0, i - look) : i]
        if len(past) < min_obs:
            continue
        sd_t = float(np.std([trend[p] for p in past], ddof=1))
        sd_b = float(np.std([book[p] for p in past], ddof=1))
        if sd_t <= 0 or sd_b <= 0:
            continue
        wt, wb = 1.0 / sd_t, 1.0 / sd_b
        out[m] = (wt * trend[m] + wb * book[m]) / (wt + wb)
    return out
