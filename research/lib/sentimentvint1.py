"""Lane sentiment-eu-vintage-1: W114 (sentiment-eu-1) re-run on the dose as published at the time.

Card `research/cards/sentiment-eu-vintage-1.md`. The dose of month m is (Q2 + Q4 - Q7 + Q11) / 4
from the seasonally adjusted consumer balances printed in DG ECFIN's press release of month m (the
column for month m). Everything else is `sentimenteu1.py` with only the dose swapped.

    uv run python research/lib/sentimentvint1.py parse  # unreadable releases only
    uv run python research/lib/sentimentvint1.py        # the run, writes results/

Statistics only are printed or written; no data rows.
"""

from __future__ import annotations

import math
import re
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

Mon = dict[int, float]
COUNTRIES = ("AT", "BE", "DK", "FI", "FR", "DE", "IE", "IT", "NL", "ES", "SE", "UK")
_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}  # fmt: skip
_GEO = r"(EU|EA|Euro area|EU\d*|EA\d*|[A-Z]{2})"
_NUM = r"-?\d+(?:\.\d+)?|:"


def mi(y: int, m: int) -> int:
    return y * 12 + m - 1


def _flat(line: str) -> str:
    """Lower case without spaces: some releases' text comes out letter-spaced ('Con sumer')."""
    return re.sub(r"\s+", "", line).lower()


def _is_consumer_heading(line: str) -> bool:
    s = _flat(line)
    return (
        s.startswith("table")
        and ("surveyofconsumers" in s or "consumeropiniononeconomicandfinancial" in s)
        and "quarterly" not in s
    )


def _is_table_heading(line: str) -> bool:
    return bool(re.match(r"table\d", _flat(line)))


_MONTH_RE = re.compile(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)")


def _header_months(line: str) -> list[int]:
    """Month columns of a header line (at least three month names, else none)."""
    s = re.sub(r"(min|max|value|date|ave|since)", " ", _flat(line))
    out = [_MONTHS[k] for k in _MONTH_RE.findall(s)]
    return out if len(out) >= 3 else []


def _norm(line: str) -> str:
    """Decimal commas and split decimals ('-21. 8') back to plain numbers."""
    line = re.sub(r"\bE ([UA])\b", r"E\1", line)  # letter-spaced 'E U', 'E A'
    line = re.sub(r"\(\s*([a-z])\s*\)", r"(\1)", line)  # footnote marks '( c )'
    line = re.sub(r"(\d),(\d)", r"\1.\2", line)
    return re.sub(r"(\d)\. (\d)", r"\1.\2", line)


_ROW = re.compile(
    r"^(?P<label>.*?)\s(?P<geo>EU\d*|EA\d*|Euro area|[A-Z]{2})(?:\s*\([a-z]\))?\s+(?P<rest>[-\d:.\s]+[\d:])\s*$"  # noqa: E501
)


_EU_BARE = re.compile(r"^(?P<label>.*?)\s+EU\d*\s*(?:\([a-z]\))?\s*$")


def _classify(label: str, new_style: bool) -> str | None:
    s = _flat(label).upper()
    q = re.search(r"\(QUESTION(\d+)\)", s)
    if q:
        return "Q" + q.group(1)
    if new_style:
        return "CCI_NEW" if "CONFIDENCE" in s and "INDICATOR" in s else None
    comp = "COMPONENTOFTHE" in s
    if "CONSUMERCONFIDENCEINDICATOR" in s.replace(
        "COMPONENTOFTHECONSUMERCONFIDENCEINDICATOR", ""
    ) or (s.startswith("CONSUMERCONFIDENCE") and not comp):
        return "CCI"
    if not comp:
        return None
    if "UNEMPLOYMENT" in s:
        return "Q7"
    if "SAVING" in s:
        return "Q11"
    if "GENERALECONOMIC" in s:
        return "Q4"
    if "FINANCIAL" in s:
        return "Q2"
    return None


def parse_release(text: str, year: int, month: int) -> dict[str, dict[str, float]]:
    """{block: {country: value of month (year, month)}} from the consumer table of one release.

    Blocks start at each EU row; a block's label is the left text of all its lines. The month
    columns are read from the right; the header's month list must end at the release month or
    contain it (then the matching column is taken)."""
    lines = text.split("\n")
    out: dict[str, dict[str, float]] = {}
    i, n = 0, len(lines)
    new_style = (year, month) >= (2019, 1)
    while i < n:
        if not _is_consumer_heading(lines[i]):
            i += 1
            continue
        j = i + 1
        while (
            j < n
            and not (_is_table_heading(lines[j]) and not _is_consumer_heading(lines[j]))
            and not (j > i + 1 and _is_consumer_heading(lines[j]))
        ):
            j += 1
        _parse_page(lines[i:j], year, month, new_style, out)
        i = j
    return out


def _parse_page(
    seg: Sequence[str], year: int, month: int, new_style: bool, out: dict[str, dict[str, float]]
) -> None:
    hdr: list[int] = []
    for ln in seg[:8]:
        h = _header_months(ln)
        if len(h) > len(hdr):
            hdr = h
    if month not in hdr:
        return
    col_from_right = hdr[::-1].index(month)  # the last column holding that month
    blocks: list[tuple[list[str], dict[str, list[str]]]] = []
    for ln in map(_norm, seg):
        e = _EU_BARE.match(ln)
        if e:  # an EU row whose numbers sit on a later line (footnote marks): a block starts
            blocks.append(([e.group("label")], {}))
            continue
        m = _ROW.match(ln)
        if m and re.search(r"\d", m.group("rest")):
            geo = m.group("geo")
            if geo.startswith("EU") or not blocks:
                blocks.append(([], {}))
            blocks[-1][0].append(m.group("label"))
            blocks[-1][1][geo] = re.findall(_NUM, m.group("rest"))
        elif blocks and ln.strip() and not _header_months(ln):
            blocks[-1][0].append(ln.strip())
    for lab, rows in blocks:
        key = _classify(" ".join(lab), new_style)
        if key is None:
            continue
        d = out.setdefault(key, {})
        for geo, toks in rows.items():
            if geo not in COUNTRIES or len(toks) < len(hdr):
                continue
            t = toks[-1 - col_from_right]
            if t != ":" and geo not in d:
                d[geo] = float(t)


def pdf_text(path: Path) -> str:  # pragma: no cover - needs poppler
    return subprocess.run(
        ["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True
    ).stdout


def dose_from(blocks: Mapping[str, Mapping[str, float]], cc: str) -> float | None:
    """(Q2 + Q4 - Q7 + Q11) / 4 for one country, None if any balance is missing."""
    v = [blocks.get(q, {}).get(cc) for q in ("Q2", "Q4", "Q7", "Q11")]
    if any(x is None for x in v):
        return None
    q2, q4, q7, q11 = v  # type: ignore[misc]
    return (q2 + q4 - q7 + q11) / 4  # type: ignore[operator]


def release_dir() -> Path:  # pragma: no cover
    import sentimenteu1 as s1

    return s1.cache_root() / "sentiment-eu-vintage-1/2026-12-08/releases"


def parse_all() -> tuple[
    dict[str, Mon], dict[str, Mon], dict[str, Mon], list[str]
]:  # pragma: no cover
    """As-published dose (release m, column m), headline CCI (pre-2019), second print (release
    m+1, column m), and notes on unreadable releases."""
    ap: dict[str, Mon] = {c: {} for c in COUNTRIES}
    head: dict[str, Mon] = {c: {} for c in COUNTRIES}
    second: dict[str, Mon] = {c: {} for c in COUNTRIES}
    notes: list[str] = []
    alt = release_dir().parent / "releases-alt"
    for p0 in sorted(release_dir().glob("*.pdf")):
        p = alt / p0.name if (alt / p0.name).exists() else p0
        y, m = int(p.stem[:4]), int(p.stem[5:7])
        txt = pdf_text(p)
        b = parse_release(txt, y, m)
        pm = (y, m - 1) if m > 1 else (y - 1, 12)
        b2 = parse_release(txt, *pm)
        got = 0
        for c in COUNTRIES:
            v = dose_from(b, c)
            if v is not None:
                ap[c][mi(y, m)] = v
                got += 1
            if "CCI" in b and c in b["CCI"]:
                head[c][mi(y, m)] = b["CCI"][c]
            v2 = dose_from(b2, c)
            if v2 is not None:
                second[c][mi(*pm)] = v2
        if got < 11:
            have = sorted(k for k in b if k.startswith("Q") or k.startswith("CCI"))
            notes.append(
                f"{p.stem}: dose for {got} of 12 countries (blocks read: {', '.join(have) or 'none'})"  # noqa: E501
            )
    return ap, head, second, notes


# ------------------------------------------------------------------ the run (cache)

AGREE_TOL = 0.15  # pre-2019: |rebuilt dose - printed indicator| above this flags a misread


def corr_common(
    a: Mapping[int, float], b: Mapping[int, float], lo: int, hi: int
) -> tuple[float, float, int]:
    """Correlation, mean (a - b) and count over common months lo..hi."""
    ks = [k for k in sorted(a) if k in b and lo <= k <= hi]
    if len(ks) < 3:
        return math.nan, math.nan, len(ks)
    x = np.array([a[k] for k in ks])
    y = np.array([b[k] for k in ks])
    return float(np.corrcoef(x, y)[0, 1]), float((x - y).mean()), len(ks)


def s_null_for(
    inp: object, dose: Mapping[str, Mon], rows: Sequence[object], k: int = 12
) -> np.ndarray:  # pragma: no cover
    """W114's s_null with the dose swapped (the function reads inp.dose)."""
    import sentimenteu1 as s1

    keep = inp.dose  # type: ignore[attr-defined]
    inp.dose = dose  # type: ignore[attr-defined]
    try:
        return s1.s_null(inp, rows, k)  # type: ignore[arg-type]
    finally:
        inp.dose = keep  # type: ignore[attr-defined]


def run() -> str:  # pragma: no cover - needs the cache
    import gatenull6 as g6
    import sentimenteu1 as s1

    ap_raw, head, second, notes = parse_all()
    lo, hi = s1.GATE_FROM, s1.mi(2024, 12)
    inp = s1.Inputs()
    ap = {c: s1.drop_filled(d, c) for c, d in ap_raw.items()}
    out = ["## Coverage of the as-published dose", ""]
    have = sorted({m for c in s1.PRIMARY for m in ap[c] if lo <= m <= hi})
    nomonth = [s1.m_label(m) for m in range(lo, hi + 1) if m not in have]
    out.append(f"Dose months with a parsed release (any primary country): {len(have)} of {hi - lo + 1}; "  # noqa: E501
               f"none: {', '.join(nomonth) or 'none'}.")  # fmt: skip
    out += [f"- {n}" for n in notes if lo <= s1.mi(int(n[:4]), int(n[5:7])) <= hi]
    # agreement checks
    out += ["", "| Country | AP months | corr AP vs today's (W114) | mean AP - today | mean abs gap | "  # noqa: E501
            "corr AP vs printed indicator (pre-2019) | max abs gap vs printed | corr AP vs second print |",  # noqa: E501
            "|---|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    bad = 0
    for c in s1.PRIMARY:
        a = {m: v for m, v in ap[c].items() if lo <= m <= hi}
        r1, g1, _ = corr_common(a, inp.dose[c], lo, hi)
        ks = [m for m in a if m in inp.dose[c]]
        mag = float(np.mean([abs(a[m] - inp.dose[c][m]) for m in ks])) if ks else math.nan
        h = {m: v for m, v in head[c].items() if m < s1.mi(2019, 1)}
        r2, _, _ = corr_common(a, h, lo, s1.mi(2018, 12))
        kk = [m for m in a if m in h]
        mx = max((abs(a[m] - h[m]) for m in kk), default=math.nan)
        bad += sum(abs(a[m] - h[m]) > AGREE_TOL for m in kk)
        r3, _, _ = corr_common(a, second[c], lo, hi)
        out.append(
            f"| {c} | {len(a)} | {r1:.3f} | {g1:+.2f} | {mag:.2f} | {r2:.4f} | {mx:.2f} | {r3:.3f} |"  # noqa: E501
        )
    out.append(f"\nMonths with |rebuilt - printed indicator| > {AGREE_TOL} (misread flag): {bad}.")
    # the primary
    rows = s1.gate_rows(inp, doses=ap, hi=s1.RET_END)
    b, t, n = s1.fit(rows, s1.CTRL, 12)
    sn = s_null_for(inp, ap, rows)
    q05, q95a = float(np.quantile(sn, 0.05)), float(np.quantile(np.abs(sn), 0.95))
    pct = float(np.mean(sn <= t)) * 100
    dates, xs, ys = s1.mean_series(rows)
    c1, c2, c3 = b < 0, t <= -2, (t < q05 and abs(t) > q95a)
    sc = g6.regime_step_check(xs, ys, dates, s1.SIGN, "monthly", 12, sq_both=c1 and c2 and c3)
    c4 = sc.verdict != g6.B_KILLS
    ok = c1 and c2 and c3 and c4
    out += ["", "## W114-AP (the card's decision)", "",
            f"Primary (k = 12, 11 countries, five controls, dummies, DK 12 lags), dose as published: "  # noqa: E501
            f"**b {b:+.3f} % a month per SD ({2 * b:+.3f} per 2 SD), t {t:+.2f}, {n} rows** "
            f"(months {s1.m_label(min(r[1] for r in rows))} .. {s1.m_label(max(r[1] for r in rows))}).",  # noqa: E501
            f"Shared-phase joint S null (1,000, seed {s1.SEED}, built from the as-published dose): percentile "  # noqa: E501
            f"of t **{pct:.1f}%**; 5% quantile {q05:+.2f}; 95% |t| {q95a:.2f}; P(|t| >= 2) "
            f"{np.mean(np.abs(sn) >= 2):.3f}; median {np.median(sn):+.2f}.",
            g6.step_check_text(sc), "",
            f"Kill conditions: 1 b >= 0 {not c1}; 2 t > -2 {not c2}; 3 joint null not met {not c3}; "  # noqa: E501
            f"4 rule (b) kills {not c4}.",
            f"**Verdict W114-AP: {'W114 SURVIVES the as-published dose' if ok else 'KILL: W114 does not hold on the as-published dose'}.**",  # noqa: E501
            "", "### Shown cells (not gating)", "",
            "| Cell | b per SD | b per 2 SD | DK t | rows |", "|---|---:|---:|---:|---:|"]  # noqa: E501  # fmt: skip
    keys = {(r[0], r[1]) for r in rows}
    same = [r for r in s1.gate_rows(inp) if (r[0], r[1]) in keys]
    bb, tt, nn = s1.fit(same, s1.CTRL, 12)
    sn1 = s1.s_null(inp, same, 12)
    out.append(s1.cell_line("1: W114's today's-vintage dose on exactly W114-AP's rows", bb, tt, nn)
               + f" S-null percentile {np.mean(sn1 <= tt) * 100:.1f}%")  # fmt: skip
    out.append(
        s1.cell_line("W114 as recorded (all its rows)", *s1.fit(s1.gate_rows(inp), s1.CTRL, 12))
    )
    filled = {c: {**{m: v for m, v in s1.drop_filled(second[c], c).items()}, **ap[c]} for c in ap}
    out.append(s1.cell_line("4: missing months filled with the second print",
                            *s1.fit(s1.gate_rows(inp, doses=filled), s1.CTRL, 12)))  # fmt: skip
    pre = [r for r in rows if r[1] <= s1.mi(2018, 12)]
    out.append(s1.cell_line("5: dose months 2006-01 .. 2018-12", *s1.fit(pre, s1.CTRL, 12)))
    hd = {
        c: s1.drop_filled({m: v for m, v in head[c].items() if m < s1.mi(2019, 1)}, c) for c in head
    }
    out.append(s1.cell_line("3b: printed headline indicator, 2006-01 .. 2018-12",
                            *s1.fit(s1.gate_rows(inp, doses=hd), s1.CTRL, 12)))  # fmt: skip
    # calendars on the spliced dose: as published from 2006-01, today's file before
    splice = {c: {**{m: v for m, v in inp.dose[c].items() if m < lo}, **ap[c]} for c in ap}
    cal = [s1.fit(s1.gate_rows(inp, doses=splice, shift=s), s1.CTRL, 12)[1] for s in s1.SHIFTS]
    tsp = s1.fit(s1.gate_rows(inp, doses=splice), s1.CTRL, 12)[1]
    cn = np.array(cal)
    out.append(f"\n6: earlier-dose calendars s = 25..103 on the spliced dose: rank of t {s1.neg_rank(tsp, cal)} of 41; "  # noqa: E501
               f"median {np.median(cn):+.2f}, 5% {np.quantile(cn, 0.05):+.2f}, 95% {np.quantile(cn, 0.95):+.2f}.")  # noqa: E501  # fmt: skip
    out += ["", "7: each country alone (k = 12, controls, constant, NW 12 lags):", "",
            "| Country | b per SD | t | rows |", "|---|---:|---:|---:|"]  # fmt: skip
    neg = 0
    for c in s1.PRIMARY:
        rc = [r for r in rows if r[0] == c]
        b1, t1, n1 = s1.fit(rc, s1.CTRL, 12)
        neg += b1 < 0
        out.append(f"| {c} | {s1.f2(b1)} | {s1.f2(t1)} | {n1} |")
    out.append(f"\nCountries with b < 0: {neg} of {len(s1.PRIMARY)}.")
    return "\n".join(out)


def main() -> None:  # pragma: no cover
    if sys.argv[1:] == ["parse"]:
        _, _, _, notes = parse_all()
        print("\n".join(notes) or "all releases: 11+ countries")
        return
    res = run()
    print(res)
    p = HERE.parent / "results" / "sentiment-eu-vintage-1.md"
    p.write_text(
        "# sentiment-eu-vintage-1: results (W114-AP, W114 on the as-published dose)\n\n"
        "Card: `research/cards/sentiment-eu-vintage-1.md`. Code: `research/lib/sentimentvint1.py`. "
        "Statistics only; no data rows.\n\n" + res + "\n"
    )


if __name__ == "__main__":  # pragma: no cover
    main()
