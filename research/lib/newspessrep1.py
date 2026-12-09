"""Lane news-pessimism-rep-1: R123, the required replication of W123 `news-pessimism-day`
(research/cards/news-pessimism-rep-1.md; the rule was pushed before this script ran).

W123's design (`newspess1`, `newspess1_events`) on sessions after W123's last gate row
(1936-05-19 .. 1963), with the floor fixed on the card from counts only: at least 2 financial
articles and 200 financial tokens a session (W123: 20 and 2,000). Reads W123's daily counts of
American Stories (made with private dataset P20, a published general-purpose negative-word
dictionary) from the cache; no text is read and nothing is recounted. Word counts only: no
language model reads the texts.

Dry:  `DRY=1 GRIMSTRADE_DATA=<cache> uv run python -I research/lib/newspessrep1.py`  (counts only)
Run:  `GRIMSTRADE_DATA=<cache> uv run python -I research/lib/newspessrep1.py`
Output: research/results/news-pessimism-rep.md
"""

from __future__ import annotations

import hashlib
import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import newspess1 as w  # noqa: E402
import newspess1_events as ev  # noqa: E402
import newspessrep1_events as rv  # noqa: E402
import wide11_events as e11  # noqa: E402
import wide13_events as e13  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
HALF = date(1945, 12, 31)
W123_FIRST = date(1927, 5, 3)


def z_series(
    pooled: Mapping[date, Sequence[int]], sessions: Sequence[date], min_art: int, min_tok: int
) -> np.ndarray:
    x = rv.raw_share_floor(pooled, min_art, min_tok)
    zd = ev.standardise(x, sessions)
    return np.array([zd.get(s, math.nan) for s in sessions])


def fit_t(
    rows: Sequence[int],
    y: np.ndarray,
    dose: np.ndarray,
    arr: Mapping[str, np.ndarray],
    time: np.ndarray,
    ctrl: Sequence[str] = w.CTRL,
) -> tuple[float, float, int]:
    """W123's `fit` with an explicit time index for the Newey-West lags (weekly cell)."""
    if len(rows) < 30:
        return math.nan, math.nan, len(rows)
    idx = np.array(rows)
    cols = [np.ones(len(idx)), dose[idx]] + [arr[c][idx] for c in ctrl]
    beta, tt, n = e11.ols_dk(cols, y[idx], time[idx], w.LAGS)
    return float(beta[1]), float(tt[1]), n


def counts_digest() -> str:
    h = hashlib.sha256()
    for y in range(w.FIRST_YEAR, w.LAST_YEAR + 1):
        h.update((w._counts() / f"{y}.json").read_bytes())
    return h.hexdigest()[:16]


def main() -> None:
    days, dropped = w.load_counts()
    r = w.load_market()
    sessions = sorted(r)
    pooled = ev.to_sessions({d: v[1:] for d, v in days.items()}, sessions)
    z = z_series(pooled, sessions, rv.MIN_ART, rv.MIN_TOK)
    z20 = z_series(pooled, sessions, ev.MIN_FIN_ARTICLES, ev.MIN_FIN_TOKENS)
    za = ev.standardise(ev.raw_share(pooled, fin=False), sessions)
    zall = np.array([za.get(s, math.nan) for s in sessions])
    base, arr = w.build(sessions, r)
    rows = [i for i in base if sessions[i] > rv.W123_LAST and not math.isnan(z[i])]
    first, last = sessions[rows[0]], sessions[rows[-1]]
    ac = w.acf1(z, rows)
    sd_z = float(np.nanstd(z[np.array(rows)]))

    # weekly cell (9): W123's floor on ISO-week pools
    weeks = rv.weeks_of(sessions)
    wp = rv.pool_weeks(weeks, sessions, pooled)
    xw = [
        v[2] / v[1] if v[0] >= ev.MIN_FIN_ARTICLES and v[1] >= ev.MIN_FIN_TOKENS else math.nan
        for v in wp
    ]
    zw = rv.standardise_seq(xw, rv.WEEK_WINDOW, rv.WEEK_MIN_VALID)
    lastidx = [wk[-1] for wk in weeks]
    week_no = np.full(len(sessions), math.nan)
    for j, wk in enumerate(weeks):
        for i in wk:
            week_no[i] = j
    in_rows = set(base)

    def wdose(k: int) -> np.ndarray:
        out = np.full(len(sessions), math.nan)
        for j, i in enumerate(lastidx):
            if j - k >= 0:
                out[i] = zw[j - k]
        return out

    zw0 = wdose(0)
    wrows = [
        i for i in lastidx if i in in_rows and sessions[i] > rv.W123_LAST and not math.isnan(zw0[i])
    ]

    if DRY:
        print("counts digest (sha256 of W123's 39 count files, first 16)", counts_digest())
        for yr in range(1935, w.LAST_YEAR + 1):
            vs = [v for d, v in days.items() if d.year == yr]
            fa, aa = (sum(v[j] for v in vs) for j in (1, 4))
            ss = [s for s in sessions if s.year == yr]
            nv = sum(not math.isnan(z[i]) for i, s in enumerate(sessions) if s.year == yr)
            print(f"{yr}: sessions {len(ss)}, articles {aa}, financial {fa}, valid z {nv},"
                  f" scans dropped {dropped[yr]}")  # fmt: skip
        span = [s for s in sessions if first <= s <= last]
        print("sessions in span", len(span), "| Saturday sessions",
              sum(s.weekday() == 5 for s in span))  # fmt: skip
        print(f"gate rows {len(rows)}, {first} .. {last}; z SD {sd_z:.3f}, acf1 {ac:+.3f}")
        ns = [w.fit(rows, arr["y"], w.shifted(z, k), arr)[2] for k in ev.SHIFTS]
        print("placebo rows min", min(ns), "max", max(ns))
        print("weekly rows", len(wrows), "| cell 8 rows (W123 floor)",
              sum(not math.isnan(z20[i]) for i in rows))  # fmt: skip
        return

    b, t, n = w.fit(rows, arr["y"], z, arr)
    placebo = [w.fit(rows, arr["y"], w.shifted(z, k), arr) for k in ev.SHIFTS]
    pt = [p[1] for p in placebo]
    rank = e11.rank_highest(-t, [-p for p in pt])
    sd, share = e11.null_spread(pt)
    q5, med, q95 = e13.quantiles(pt)
    passed = b < 0 and t <= -2 and rank <= 2
    verdict = "PASS (kill-only); W123 survives" if passed else "FAIL; W123 dead"
    prow = [p[2] for p in placebo]

    def cell(name: str, res: tuple[float, float, int]) -> str:
        return f"| {name} | {res[0] * 100:+.2f} | {res[1]:+.2f} | {res[2]} |"

    def sub(pred: Callable[[date], bool]) -> list[int]:
        return [i for i in rows if pred(sessions[i])]

    rec = arr["rec"]
    idx = np.array(rows)
    zr, ze = z * rec, z * (1 - rec)
    cols = [np.ones(len(idx)), zr[idx], ze[idx], rec[idx]] + [arr[c][idx] for c in w.CTRL]
    bR, tR, nR = e11.ols_dk(cols, arr["y"][idx], idx, w.LAGS)
    fb, ft, fn = e11.ols_dk(
        [np.ones(len(idx))] + [arr[f"r{j}"][idx] for j in range(5)], z[idx], idx, w.LAGS
    )
    wres = fit_t(wrows, arr["y"], zw0, arr, week_no)
    wpl = [fit_t(wrows, arr["y"], wdose(k), arr, week_no)[1] for k in rv.WEEK_SHIFTS]
    wrank = e11.rank_highest(-wres[1], [-p for p in wpl])
    brows = [i for i in base if W123_FIRST <= sessions[i] <= rv.W123_LAST]
    bridge = w.fit([i for i in brows if not math.isnan(z[i])], arr["y"], z, arr)
    bridge20 = w.fit([i for i in brows if not math.isnan(z20[i])], arr["y"], z20, arr)

    shown = [
        cell("1 no controls", w.fit(rows, arr["y"], z, arr, [])),
        cell("2 reversal R(t+2..t+5)", w.fit(rows, arr["y25"], z, arr)),
        cell(
            "3 dose from all articles",
            w.fit([i for i in rows if not math.isnan(zall[i])], arr["y"], zall, arr),
        ),  # fmt: skip
        cell(f"4 rows {first} .. 1945-12-31", w.fit(sub(lambda d: d <= HALF), arr["y"], z, arr)),
        cell(f"4 rows 1946-01-01 .. {last}", w.fit(sub(lambda d: d > HALF), arr["y"], z, arr)),
        f"| 5 z x recession (t+1 in an NBER recession month) | {bR[1] * 100:+.2f} | {tR[1]:+.2f}"
        f" | {nR} |",
        f"| 5 z x other months | {bR[2] * 100:+.2f} | {tR[2]:+.2f} | {nR} |",
        cell("7 same session R(t) on z(t), no controls", w.fit(rows, arr["r0"], z, arr, [])),
        cell(
            "8 W123's floor (20 / 2,000) on the R123 span",
            w.fit([i for i in rows if not math.isnan(z20[i])], arr["y"], z20, arr),
        ),  # fmt: skip
        cell(f"9 weekly pools, W123's floor, NW 5 weeks (rank {wrank} of 21)", wres),
        cell("10 bridge: W123's span with the R123 floor (2 / 200)", bridge),
        cell("10 check: W123's span with W123's floor (W123's gate)", bridge20),
    ]
    lines = [
        "# R123 (replication of W123 `news-pessimism-day`): result",
        "",
        "Card: `research/cards/news-pessimism-rep-1.md`. Script: `research/lib/newspessrep1.py`"
        " (W123's `newspess1` code path). Data: W123's daily word counts of American Stories"
        " (Dell et al. 2023, CC BY 4.0); negative words from private dataset P20, a published"
        " general-purpose negative-word dictionary (2,005 words; not committed); US market from"
        " Ken French's daily file. Floor: at least 2 financial articles and 200 financial tokens"
        " a session (W123: 20 and 2,000). b in basis points of next-session return per unit z.",
        "",
        f"**Gate R123 ({n} rows, sessions {first} .. {last}):** b = {b * 100:+.2f} bp per unit z"
        f" (z SD {sd_z:.3f} on the rows; acf1 {ac:+.3f}), Newey-West t {t:+.2f}; rank {rank}"
        f" of 41 (most negative = 1). **{verdict}.**",
        "",
        f"40 earlier-dose calendars (rows {min(prow)}-{max(prow)}):"
        f" placebo t SD {sd:.2f}, share |t| >= 2 {share:.0%}; quantiles 5% {q5:+.2f}, 50%"
        f" {med:+.2f}, 95% {q95:+.2f}; smallest {min(pt):+.2f}, largest {max(pt):+.2f}.",
        "",
        "| k (sessions; earlier dose) | t |",
        "|---:|---:|",
        *[f"| {k} | {p:+.2f} |" for k, p in zip(ev.SHIFTS, pt, strict=True)],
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
        "9 weekly earlier-dose calendars k = 5..43 weeks: t "
        + ", ".join(f"{p:+.2f}" for p in wpl)
        + ".",
        "",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "news-pessimism-rep.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
