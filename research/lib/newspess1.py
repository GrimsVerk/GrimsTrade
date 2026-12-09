"""Lane news-pessimism-day-1: gate "W-new" `news-pessimism-day`
(research/cards/news-pessimism-day-1.md; the rule was pushed before this script ran).

Descriptive only: no strategy, no backtest; every day used is before 1965. The American Stories
files are untrusted downloads in the shared cache: run with `python -I`; they are read as JSON,
never extracted to disk. Word counts only: no language model reads the texts.

Count:  `uv run python -I research/lib/newspess1.py count`  (daily counts into the cache)
Dry:    `DRY=1 uv run python -I research/lib/newspess1.py`  (counts only, no dose-outcome number)
Run:    `uv run python -I research/lib/newspess1.py`
Output: research/results/news-pessimism-day.md, research/results/news-pessimism-day-counts.csv
"""

from __future__ import annotations

import json
import math
import os
import sys
import tarfile
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np

from grimstrade import privdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import newspess1_events as ev  # noqa: E402
import trend_1926 as t26  # noqa: E402
import wide11_events as e11  # noqa: E402
import wide13_events as e13  # noqa: E402
from macro import cache_root  # noqa: E402
from snaps import FRENCH_PIN  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
LAST = date(2025, 10, 31)
FIRST_YEAR, LAST_YEAR = 1925, 1963
END = date(1963, 12, 31)
HALF = date(1945, 12, 31)
LAGS = 5
WORKERS = 6
# The word list is private dataset P20 (a published general-purpose negative-word dictionary,
# 2,005 words): its file and column names live in the private registry, `[P20]`.


def _corpus() -> Path:
    return cache_root() / "panic-words-1" / "americanstories"


def _counts() -> Path:
    return cache_root() / "news-pessimism-day-1" / "counts"


def neg_words() -> frozenset[str]:
    return ev.read_negative_words(
        str(cache_root() / privdata.text("P20", "word_list")),
        privdata.text("P20", "entry_column"),
        privdata.text("P20", "category_column"),
    )


# ---------------------------------------------------------------- counting


def count_year(year: int) -> tuple[int, int]:
    neg = neg_words()
    acc: dict[str, list[int]] = {}
    dropped = 0
    path = _corpus() / f"faro_{year}.tar.gz"
    with tarfile.open(path, mode="r|gz") as tar:
        for mem in tar:
            if not (mem.isfile() and mem.name.endswith(".json")):
                continue
            f = tar.extractfile(mem)
            if f is None:
                continue
            try:
                obj = json.load(f)
            except ValueError:
                dropped += 1
                continue
            d = ev.scan_day(obj, mem.name)
            if d is None or d.year != year:
                dropped += 1
                continue
            v = ev.count_scan(obj, neg)
            a = acc.setdefault(d.isoformat(), [0] * 7)
            a[0] += 1
            for j, x in enumerate(v):
                a[j + 1] += x
    dst = _counts() / f"{year}.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps({"dropped": dropped, "days": dict(sorted(acc.items()))}))
    return len(acc), dropped


def count_all() -> None:
    years = [y for y in range(FIRST_YEAR, LAST_YEAR + 1) if not (_counts() / f"{y}.json").exists()]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        for y, (n, dr) in zip(years, ex.map(count_year, years), strict=True):
            print(f"{y}: {n} days, {dr} scans dropped", flush=True)


def load_counts() -> tuple[dict[date, list[int]], dict[int, int]]:
    """day -> [scans, fin art, fin tok, fin neg, all art, all tok, all neg]; year -> dropped."""
    days: dict[date, list[int]] = {}
    dropped: dict[int, int] = {}
    for y in range(FIRST_YEAR, LAST_YEAR + 1):
        p = _counts() / f"{y}.json"
        if not p.exists():
            raise FileNotFoundError(f"{p}: run the count step first")
        o = json.loads(p.read_text())
        dropped[y] = o["dropped"]
        for k, v in o["days"].items():
            days[date.fromisoformat(k)] = v
    return days, dropped


# ---------------------------------------------------------------- the gate


def load_market() -> dict[date, float]:
    path = cache_root() / FRENCH_PIN / "F-F_Research_Data_Factors_daily_CSV.zip"
    fac = t26.parse_factors(t26._lines(path), LAST)
    return {d: v[0] * 100 for d, v in fac.items() if d <= date(1964, 1, 31)}


def build(
    sessions: Sequence[date], r: Mapping[date, float]
) -> tuple[list[int], dict[str, np.ndarray]]:
    """Row index i = session t; arrays aligned on sessions (NaN where undefined)."""
    n = len(sessions)
    nan = math.nan
    ra = np.array([r[s] for s in sessions])
    arr: dict[str, np.ndarray] = {}
    arr["y"] = np.array([ra[i + 1] if i + 1 < n else nan for i in range(n)])
    arr["y25"] = np.array([ra[i + 2 : i + 6].sum() if i + 5 < n else nan for i in range(n)])
    for j in range(5):
        arr[f"r{j}"] = np.array([ra[i - j] if i - j >= 0 else nan for i in range(n)])
    arr["vol"] = np.array(
        [math.sqrt(float(np.mean(ra[i - 59 : i + 1] ** 2))) if i >= 59 else nan for i in range(n)]
    )
    nxt = [sessions[i + 1] if i + 1 < n else sessions[i] for i in range(n)]
    for wd in range(1, 6):  # Monday (0) is the base; Tuesday .. Saturday dummies
        arr[f"wd{wd}"] = np.array([float(d.weekday() == wd) for d in nxt])
    arr["jan"] = np.array([float(d.month == 1) for d in nxt])
    arr["rec"] = np.array([float(ev.in_recession(d)) for d in nxt])
    rows = [i for i in range(n) if sessions[i] < END and i + 1 < n]
    return rows, arr


CTRL = ["r0", "r1", "r2", "r3", "r4", "vol", "wd1", "wd2", "wd3", "wd4", "wd5", "jan"]


def fit(
    rows: Sequence[int],
    y: np.ndarray,
    dose: np.ndarray,
    arr: Mapping[str, np.ndarray],
    ctrl: Sequence[str] = CTRL,
) -> tuple[float, float, int]:
    """(b, t, rows): y = a + b dose + controls, Newey-West 5 session lags.
    The one code path for every cell, true and placebo. Fewer than 30 rows: NaN (a cell with
    no rows, e.g. a half outside the gate span)."""
    if len(rows) < 30:
        return math.nan, math.nan, len(rows)
    idx = np.array(rows)
    cols = [np.ones(len(idx)), dose[idx]] + [arr[c][idx] for c in ctrl]
    beta, tt, n = e11.ols_dk(cols, y[idx], idx, LAGS)
    return float(beta[1]), float(tt[1]), n


def shifted(z: np.ndarray, k: int) -> np.ndarray:
    """z_k(t) = z(t - k): a dose k sessions earlier."""
    out = np.full_like(z, math.nan)
    out[k:] = z[:-k]
    return out


def acf1(z: np.ndarray, rows: Sequence[int]) -> float:
    a = z[np.array(rows)]
    b = z[np.array(rows) - 1]
    ok = ~(np.isnan(a) | np.isnan(b))
    return float(np.corrcoef(a[ok], b[ok])[0, 1])


def main() -> None:
    if sys.argv[1:] == ["count"]:
        count_all()
        return
    days, dropped = load_counts()
    r = load_market()
    sessions = sorted(r)
    pooled = ev.to_sessions({d: v[1:] for d, v in days.items()}, sessions)
    zf = ev.standardise(ev.raw_share(pooled, fin=True), sessions)
    za = ev.standardise(ev.raw_share(pooled, fin=False), sessions)
    z = np.array([zf.get(s, math.nan) for s in sessions])
    zall = np.array([za.get(s, math.nan) for s in sessions])
    rows, arr = build(sessions, r)
    rows = [i for i in rows if not math.isnan(z[i])]
    first, last = sessions[rows[0]], sessions[rows[-1]]
    ac = acf1(z, rows)
    sd_z = float(np.nanstd(z[np.array(rows)]))

    if DRY:
        for yr in range(FIRST_YEAR, LAST_YEAR + 1):
            vs = [v for d, v in days.items() if d.year == yr]
            sc, fa, aa = (sum(v[j] for v in vs) for j in (0, 1, 4))
            print(
                f"{yr}: days {len(vs)}, scans {sc}, articles {aa}, financial {fa}"
                f" ({fa / max(aa, 1):.2%}), scans dropped {dropped[yr]}"
            )
        fin = [v[0] for s, v in pooled.items() if first <= s <= last]
        print("sessions in span", sum(first <= s <= last for s in sessions),
              "| Saturday sessions", sum(s.weekday() == 5 and first <= s <= last for s in sessions),
              "| financial articles a session: median", int(np.median(fin)),
              "min", min(fin), "| valid z (fin)", len(zf), "(all)", len(za))  # fmt: skip
        print(f"gate rows {len(rows)}, {first} .. {last}; z SD {sd_z:.3f}, acf1 {ac:+.3f}")
        ns = [fit(rows, arr["y"], shifted(z, k), arr)[2] for k in ev.SHIFTS]
        print("placebo rows min", min(ns), "max", max(ns))
        return

    b, t, n = fit(rows, arr["y"], z, arr)
    placebo = [fit(rows, arr["y"], shifted(z, k), arr)[1] for k in ev.SHIFTS]
    rank = e11.rank_highest(-t, [-p for p in placebo])  # predicted sign negative
    sd, share = e11.null_spread(placebo)
    q5, med, q95 = e13.quantiles(placebo)
    passed = b < 0 and t <= -2 and rank <= 2

    def cell(name: str, res: tuple[float, float, int]) -> str:
        return f"| {name} | {res[0] * 100:+.2f} | {res[1]:+.2f} | {res[2]} |"

    def sub(pred: Callable[[date], bool]) -> list[int]:
        return [i for i in rows if pred(sessions[i])]

    rows_all = [i for i in rows if not math.isnan(zall[i])]
    rec = arr["rec"]
    zr, ze = z * rec, z * (1 - rec)
    idx = np.array(rows)
    cols = [np.ones(len(idx)), zr[idx], ze[idx], rec[idx]] + [arr[c][idx] for c in CTRL]
    bR, tR, nR = e11.ols_dk(cols, arr["y"][idx], idx, LAGS)
    fb, ft, fn = e11.ols_dk(
        [np.ones(len(idx))] + [arr[f"r{j}"][idx] for j in range(5)], z[idx], idx, LAGS
    )
    same = fit(rows, arr["r0"], z, arr, [])

    shown = [
        cell("1 no controls", fit(rows, arr["y"], z, arr, [])),
        cell("2 reversal R(t+2..t+5)", fit(rows, arr["y25"], z, arr)),
        cell("3 dose from all articles", fit(rows_all, arr["y"], zall, arr)),
        cell(f"4 rows {first} .. 1945-12-31", fit(sub(lambda d: d <= HALF), arr["y"], z, arr)),
        cell(f"4 rows 1946-01-01 .. {last}", fit(sub(lambda d: d > HALF), arr["y"], z, arr)),
        f"| 5 z x recession (t+1 in an NBER recession month) | {bR[1] * 100:+.2f} | {tR[1]:+.2f}"
        f" | {nR} |",
        f"| 5 z x other months | {bR[2] * 100:+.2f} | {tR[2]:+.2f} | {nR} |",
        cell("7 same session R(t) on z(t), no controls", same),
    ]
    lines = [
        "# Gate W-new `news-pessimism-day`: result",
        "",
        "Card: `research/cards/news-pessimism-day-1.md`. Script: `research/lib/newspess1.py`."
        " Data: American Stories (Dell et al. 2023, CC BY 4.0) daily word counts"
        " (`news-pessimism-day-counts.csv`); negative words from private dataset P20, a published"
        " general-purpose negative-word dictionary (2,005 words; not committed); US market"
        " from Ken French's daily file. b in basis points of next-session return per SD of z.",
        "",
        f"**Gate ({n} rows, sessions {first} .. {last}):** b = {b * 100:+.2f} bp per unit z"
        f" (z SD {sd_z:.3f} on the rows; acf1 {ac:+.3f}), Newey-West t {t:+.2f}; rank {rank}"
        f" of 41 (most negative = 1). **{'PASS (kill-only)' if passed else 'FAIL'}.**",
        "",
        f"40 earlier-dose calendars: placebo t SD {sd:.2f}, share |t| >= 2 {share:.0%};"
        f" quantiles 5% {q5:+.2f}, 50% {med:+.2f}, 95% {q95:+.2f}; smallest"
        f" {min(placebo):+.2f}, largest {max(placebo):+.2f}.",
        "",
        "| k (sessions; earlier dose) | t |",
        "|---:|---:|",
        *[f"| {k} | {p:+.2f} |" for k, p in zip(ev.SHIFTS, placebo, strict=True)],
        "",
        "## Shown (not gating)",
        "",
        "| Cell | b (bp per unit z) | t | rows |",
        "|---|---:|---:|---:|",
        *shown,
        "",
        f"6 feedback, z(t) on R(t) .. R(t-4) ({fn} rows): "
        + ", ".join(f"R(t-{j}) {fb[j + 1]:+.3f} (t {ft[j + 1]:+.2f})" for j in range(5))
        + " (z units per % of return).",
        "",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "news-pessimism-day.md").write_text("\n".join(lines))
    out = ["year,days,scans,articles,tokens,negative,fin_articles,fin_tokens,fin_negative"]
    for yr in range(FIRST_YEAR, LAST_YEAR + 1):
        vs = [v for d, v in days.items() if d.year == yr]
        s = [sum(v[j] for v in vs) for j in range(7)]
        out.append(f"{yr},{len(vs)},{s[0]},{s[4]},{s[5]},{s[6]},{s[1]},{s[2]},{s[3]}")
    (RESULTS / "news-pessimism-day-counts.csv").write_text("\n".join(out) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
