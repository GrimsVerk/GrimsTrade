"""Lane insider-tell-1, gate W107 `insider-tell` (card pushed before any number:
research/cards/insider-tell-1.md).

French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's timing) on D(m) = the net
purchase ratio (P - S) / (P + S) of original Form 4 filings filed in months m-2 .. m (SEC insider
transactions data sets; P = filings with an open-market purchase row, code P, in Table I; S = with
a sale row, code S); controls c12, c1, rv; NW 2; predicted b > 0. Earlier-dose calendars k = 13 ..
52 months; rows 2010-07 .. 2025-08.

Only statistics are printed (no filing, issuer or person). Inputs: the quarterly zips fetched by
`insidertell1_fetch.py` and cached French factors.

    DRY=1 uv run python -I research/lib/insidertell1.py   # dose head, rho_k, regime line, screen
    uv run python -I research/lib/insidertell1.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import os
import sys
import zipfile
from collections.abc import Iterable, Mapping
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import FRENCH_PIN  # noqa: E402
from wide27 import mi, parse_factors  # noqa: E402
from wide28 import Spec, build, fit, parse_daily  # noqa: E402
from wide55 import Gate, cell, dose_head, m_end, m_label, pos_rank, result_block  # noqa: E402
from wide58 import keep  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(13, 53))  # 40 earlier-dose calendars, k months (card: short data)
SHIFTS_PROTO = tuple(range(25, 104, 2))  # the protocol's family, shown cell 8
SEED = 5707
SEC_DIR = "sec/insider-tell-1/2026-12-08"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
LAST_DOSE = mi(2025, 8)  # no filing after 2025-08-31 is read
ROWS = (mi(2010, 7), mi(2025, 8))
ROWS_ALL = (mi(2006, 3), mi(2025, 8))
ROWS_PROTO_FIRST = mi(2014, 10)
PANDEMIC = (mi(2020, 2), mi(2020, 6))
_MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
MON = {m: i for i, m in enumerate(_MONTHS, 1)}

Counts = dict[int, list[float]]  # filing month -> [P filings, S filings, P value, S value]


def month_of(s: str) -> int | None:
    """`15-JAN-2006` -> month index; None if malformed."""
    p = s.strip().split("-")
    if len(p) != 3 or p[1].upper() not in MON or not p[2].isdigit():
        return None
    return mi(int(p[2]), MON[p[1].upper()])


def _rows(text: Iterable[str], bad: list[int]) -> Iterable[dict[str, str]]:
    """Rows as dicts; a line with the wrong cell count is skipped and counted in bad[0]."""
    rd = csv.reader(text, delimiter="\t", quoting=csv.QUOTE_NONE)
    head = next(rd, None)
    if head is None:
        return
    for r in rd:
        if len(r) == len(head):
            yield dict(zip(head, r, strict=True))
        else:
            bad[0] += 1


def _num(s: str) -> float | None:
    try:
        return float(s)
    except ValueError:
        return None


def quarter_counts(
    submission: Iterable[str], trans: Iterable[str], last: int = LAST_DOSE
) -> tuple[Counts, int, int]:
    """Counts by filing month from one quarter's SUBMISSION and NONDERIV_TRANS tables (lines of
    tab-separated text with a header); also the number of original Form 4 filings kept and the
    number of malformed lines skipped."""
    bad = [0]
    sub: dict[str, int] = {}
    for r in _rows(submission, bad):
        if r.get("DOCUMENT_TYPE", "").strip() != "4":
            continue
        m = month_of(r.get("FILING_DATE", ""))
        if m is not None and m <= last:
            sub[r["ACCESSION_NUMBER"].strip()] = m
    flags: dict[str, list[float]] = {}  # acc -> [has P, has S, P value, S value]
    for r in _rows(trans, bad):
        acc = r.get("ACCESSION_NUMBER", "").strip()
        code = r.get("TRANS_CODE", "").strip()
        if acc not in sub or code not in ("P", "S"):
            continue
        f = flags.setdefault(acc, [0.0, 0.0, 0.0, 0.0])
        i = 0 if code == "P" else 1
        f[i] = 1.0
        sh, px = _num(r.get("TRANS_SHARES", "")), _num(r.get("TRANS_PRICEPERSHARE", ""))
        if sh is not None and px is not None and sh > 0 and px > 0:
            f[2 + i] += sh * px
    out: Counts = {m: [0.0, 0.0, 0.0, 0.0] for m in set(sub.values())}
    for acc, f in flags.items():
        o = out[sub[acc]]
        for j in range(4):
            o[j] += f[j]
    return out, len(sub), bad[0]


def merge(parts: Iterable[Counts]) -> Counts:
    out: Counts = {}
    for c in parts:
        for m, v in c.items():
            o = out.setdefault(m, [0.0, 0.0, 0.0, 0.0])
            for j in range(4):
                o[j] += v[j]
    return out


def npr(c: Mapping[int, list[float]], window: int = 3, value: bool = False) -> dict[int, float]:
    """D(m) = (sum P - sum S) / (sum P + sum S) over months m-window+1 .. m, all present."""
    i = 2 if value else 0
    out: dict[int, float] = {}
    for m in sorted(c):
        if m > LAST_DOSE:
            continue
        w = [c.get(m - j) for j in range(window)]
        if any(x is None for x in w):
            continue
        p = sum(x[i] for x in w if x is not None)
        s = sum(x[i + 1] for x in w if x is not None)
        if p + s > 0:
            out[m] = (p - s) / (p + s)
    return out


def trailing(
    d3: Mapping[int, float], d1: Mapping[int, float], lo: int = 3, hi: int = 26
) -> dict[int, float]:
    """D3(m) minus the mean of D1 over m-hi .. m-lo (all present)."""
    out = {}
    for m, x in d3.items():
        w = [d1.get(m - j) for j in range(lo, hi + 1)]
        if all(v is not None for v in w):
            out[m] = x - float(np.mean([v for v in w if v is not None]))
    return out


def read_quarter(path: Path) -> tuple[Counts, int, int]:  # pragma: no cover - needs the cache
    with zipfile.ZipFile(path) as z:
        names = {Path(n).name.upper(): n for n in z.namelist()}

        def lines(name: str) -> io.TextIOWrapper:
            return io.TextIOWrapper(z.open(names[name]), encoding="utf-8", errors="replace",
                                    newline="")  # fmt: skip

        with lines("SUBMISSION.TSV") as s, lines("NONDERIV_TRANS.TSV") as t:
            return quarter_counts(s, t)


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    zips = sorted((root / SEC_DIR).glob("*_form345.zip"))
    parts, filings, bad = [], 0, 0
    for p in zips:
        c, n, nb = read_quarter(p)
        bad += nb
        parts.append(c)
        filings += n
    counts = merge(parts)
    per_year: dict[int, int] = {}
    for m in counts:
        per_year[m // 12] = per_year.get(m // 12, 0) + 1
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    d = npr(counts)
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])
    rows = build(mkt, daily, spec)
    g = Gate("W107", "insider-tell", rows, d, SEED, SHIFTS, spec, +1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip
    head = [
        f"SEC insider data sets: {len(zips)} quarterly zips; {filings} original Form 4 filings "
        f"filed {m_label(min(counts))} .. {m_label(max(counts))} ({len(counts)} filing months; "
        f"months per year {min(per_year.values())} .. {max(per_year.values())}); French Mkt-RF to "
        f"{m_label(max(mkt))}; malformed lines skipped {bad}",
        *dose_head(g, (date(2018, 2, 1),), ("c12", "rv")),
    ]
    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# insider-tell-1 dry run (dose, nulls, regime line, screen; no dose-outcome fit)",
               "", "## W107 `insider-tell`", "", *[f"- {x}" for x in head], ""]  # fmt: skip
        (RESULTS / "insider-tell-1-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    from wide55 import run_gate

    r = run_gate(g)
    c: list[str] = []
    spec12 = replace(spec, h=12, lags=12)
    c.append(f"1. horizon 12 months, NW 12: {cell(g, build(mkt, daily, spec12), spec=spec12)}")
    c.append(f"2. value-weighted ratio: {cell(g, dose=npr(counts, value=True))}")
    d1 = npr(counts, window=1)
    c.append(f"3. one filing month: {cell(g, dose=d1)}")
    c.append(f"4. minus its trailing 24 months (m-26 .. m-3): {cell(g, dose=trailing(d, d1))}")
    c.append(f"5. no controls: {cell(g, spec=replace(spec, ctrl=()))}")
    spec_all = replace(spec, first=ROWS_ALL[0], last=ROWS_ALL[1])
    rows_all = build(mkt, daily, spec_all)
    c.append(f"6. all dose rows 2006-03 .. 2025-08: {cell(g, rows_all, spec=spec_all)}")
    c.append(f"7. without 2020-02 .. 2020-06: {cell(g, keep(rows, 0, 10**9, PANDEMIC))}")
    rows_p = keep(rows, ROWS_PROTO_FIRST, 10**9)
    b8, t8, n8 = fit(rows_p, d, spec)
    ts8 = [fit(rows_p, d, spec, k)[1] for k in SHIFTS_PROTO]
    c.append(
        f"8. protocol family k 25..103 on rows 2014-10 .. 2025-08: b {b8:+.4f}, t {t8:+.2f}, n "
        f"{n8}; rank {pos_rank(t8, ts8)} of 41 (most positive = 1; shifted median "
        f"{float(np.median(ts8)):+.2f})"
    )
    out = ["# W107 `insider-tell` (insider-tell-1; card research/cards/insider-tell-1.md)", "",
           "Code `research/lib/insidertell1.py`, one real run. Inputs: SEC insider transactions "
           "data sets (quarterly zips 2006q1 .. 2025q3 under `<cache>/sec/insider-tell-1/`, "
           "downloaded 2026-12-08; source: U.S. Securities and Exchange Commission) and cached "
           "French factors (no Yahoo file).", "",
           "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
           "## Gate", "", *[f"- {x}" for x in result_block(g, r)], "",
           "## Shown cells (not gating)", "", *[f"- {x}" for x in c], "",
           "Earlier-dose t's: " + ", ".join(
               f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
           ""]  # fmt: skip
    (RESULTS / "insider-tell.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
