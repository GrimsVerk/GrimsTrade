# ruff: noqa: E501
"""Lane tankan-xc-1: gate TK1 (card research/cards/tankan-xc-1.md, pushed before any number).

W117's claim (high business confidence before lower 12-month country returns) in Japan: the
TANKAN large-manufacturer business-conditions DI (actual, first published; Bank of Japan, BOJ
Time-Series Data Search API) minus its own trailing mean (previous min(40, available) surveys,
at least 20), dated by release (archive dates from the March 2004 survey; before that the survey
of quarter Q is known at the end of the month after Q's last month), held monthly; outcome the
mean French Japan local value-weighted Mkt over m+1..m+12; controls dp (French), JGB term spread
and detrended 1-year yield (Ministry of Finance); Newey-West t 12 lags; 40 earlier-dose calendars;
1,000 phase surrogates of the quarterly dose (seed 8112); rule (b). Kill-only.

Only cached files are read; no network. Statistics only: no DI value or return is printed.
Credit: "This service uses the API provided by the "Bank of Japan Time-Series Data Search." The
Bank of Japan does not guarantee the content of the service."

    DRY=1 uv run python -I research/lib/tankanxc1.py   # dry run: diagnostics, no fit
    uv run python -I research/lib/tankanxc1.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import sys
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

CODE_ACT = "TK99F1000601GCQ01000"  # large enterprises, manufacturing, business conditions, actual
TANKAN = "tankan-api-1/2026-12-08"
JGB = "zc-curve-1/2026-12-02/jp/jgbcme_all.csv"
WIN, MIN_N = 40, 20  # trailing mean over the previous min(40, available) surveys, >= 20
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, months (W117's set)
N_S, SEED, SIGN = 1000, 8112, -1
RET_END = 12 * 2025 + 11  # 2025-12
NEW_BASIS = 2004 * 4  # survey 2004 Q1 (quarter index y*4 + q-1)
CTRL = ("dp", "term", "str")
TEN_FROM = 12 * 1986 + 6  # 1986-07: first month with a 10-year JGB value (9-year before)

Mon = dict[int, float]


def mi(y: int, m: int) -> int:
    return 12 * y + m - 1


def m_label(m: int) -> str:
    y, mo = divmod(m, 12)
    return f"{y}-{mo + 1:02d}"


def q_of_label(label: str | int) -> int:
    """'197402' (year, quarter) -> quarter index y*4 + q - 1."""
    s = str(label)
    return int(s[:4]) * 4 + int(s[4:]) - 1


def q_label(q: int) -> str:
    return f"{q // 4} Q{q % 4 + 1}"


def known_month(q: int, rel: Mapping[str, str]) -> tuple[int, bool]:
    """(month index at whose end survey q is known, dated by the archive?). From the 2004 Q1
    survey the release month in the archive (key 'YYYY-MM' of the survey month, value the
    release date 'YYYY-MM-DD'); otherwise (and for any survey missing from it) the card's
    conservative rule: the month after the quarter's last month."""
    y, qq = divmod(q, 4)
    last = mi(y, 3 * qq + 3)
    key = f"{y}-{3 * qq + 3:02d}"
    if q >= NEW_BASIS and key in rel:
        ry, rm = int(rel[key][:4]), int(rel[key][5:7])
        return mi(ry, rm), True
    return last + 1, False


def trailing_dose(di: Mapping[int, float], win: int = WIN, min_n: int = MIN_N) -> dict[int, float]:
    """d(q) = DI(q) - mean of DI over the previous min(win, available) surveys, defined when at
    least min_n previous surveys exist (consecutive quarters; a gap stops the look-back)."""
    out: dict[int, float] = {}
    for q in sorted(di):
        prev: list[float] = []
        j = q - 1
        while j in di and len(prev) < win:
            prev.append(di[j])
            j -= 1
        if len(prev) >= min_n:
            out[q] = di[q] - sum(prev) / len(prev)
    return out


def hold(known: Mapping[int, int], m0: int, m1: int) -> dict[int, int]:
    """month -> newest survey q with known[q] <= month (the value a reader holds at month end)."""
    out: dict[int, int] = {}
    qs = sorted(known)
    for m in range(m0, m1 + 1):
        best = None
        for q in qs:
            if known[q] <= m:
                best = q
        if best is not None:
            out[m] = best
    return out


def fwd_mean(r: Mapping[int, float], m: int, k: int) -> float | None:
    v = [r.get(m + j) for j in range(1, k + 1)]
    if any(x is None for x in v):
        return None
    return sum(v) / k  # type: ignore[arg-type]


def month_end_yields(rows: Sequence[Sequence[str]]) -> dict[str, Mon]:
    """MoF JGB csv rows (date 'YYYY/M/D', then 1Y..40Y; '-' missing) -> {'1','9','10'}: value
    on the last row of each month that has it."""
    out: dict[str, Mon] = {"1": {}, "9": {}, "10": {}}
    col = {"1": 1, "9": 9, "10": 10}
    for r in rows:
        if not r or "/" not in r[0]:
            continue
        y, mo, _ = (int(p) for p in r[0].split("/"))
        m = mi(y, mo)
        for k, c in col.items():
            if c < len(r) and r[c] not in ("-", ""):
                out[k][m] = float(r[c])  # later rows of the month overwrite
    return out


def controls_at(m: int, yl: Mapping[str, Mon], rw: Mon, rx: Mon) -> dict[str, float] | None:
    """Card: dp = sum over m-11..m of (with- minus without-dividend return); term = 10y (9y
    before 1986-07, when the 10y starts) minus 1y at the end of m; str = 1y(m) minus mean 1y(m-6..m-1)."""
    y1, y9, y10 = yl["1"], yl["9"], yl["10"]
    lng = y9.get(m) if m < TEN_FROM else y10.get(m)
    need = [y1.get(m), lng] + [y1.get(m - j) for j in range(1, 7)]
    need += [rw.get(m - j) for j in range(12)] + [rx.get(m - j) for j in range(12)]
    if any(x is None for x in need):
        return None
    return {
        "dp": sum(rw[m - j] - rx[m - j] for j in range(12)),
        "term": float(lng) - y1[m],  # type: ignore[arg-type]
        "str": y1[m] - sum(y1[m - j] for j in range(1, 7)) / 6.0,
    }


def past_returns(r: Mapping[int, float]) -> dict[int, dict[str, float]]:
    """F2 controls at m: sum of r over m-11..m and r(m)."""
    out: dict[int, dict[str, float]] = {}
    for m in sorted(r):
        v = [r.get(m - j) for j in range(12)]
        if all(x is not None for x in v):
            out[m] = {"r12": float(sum(v)), "r1": float(r[m])}  # type: ignore[arg-type]
    return out


@dataclass(frozen=True)
class Row:
    m: int  # dose month (the outcome starts at m+1)
    q: int  # survey held at the end of m
    y: float
    x: float
    c: dict[str, float]


def zs(v: np.ndarray) -> np.ndarray:
    sd = v.std()
    return (v - v.mean()) / sd if sd > 0 else v * 0.0


def design(rows: Sequence[Row], ctrl: Sequence[str], x: np.ndarray | None = None) -> np.ndarray:
    xv = np.array([r.x for r in rows], float) if x is None else x
    cols = [zs(xv)] + [zs(np.array([r.c[k] for r in rows], float)) for k in ctrl]
    cols.append(np.ones(len(rows)))
    return np.column_stack(cols)


def fit(
    rows: Sequence[Row], ctrl: Sequence[str], lags: int, x: np.ndarray | None = None
) -> tuple[float, float, int]:
    from gatepower import dk_fit

    if len(rows) < 10:
        return math.nan, math.nan, len(rows)
    X = design(rows, ctrl, x)
    y = np.array([r.y for r in rows], float)
    p = np.array([r.m for r in rows])
    b, t = dk_fit(X, y, p, lags, 0)
    return b, t, len(rows)


def make_rows(
    dose: Mapping[int, float],
    held: Mapping[int, int],
    ret: Mon,
    ctrl: Mapping[int, dict[str, float]],
    k: int,
    lo: int,
    hi: int,
    shift: int = 0,
) -> list[Row]:
    """Rows m in [lo, hi] with m + k <= RET_END: x = dose of the survey held at m - shift."""
    out: list[Row] = []
    for m in range(lo, min(hi, RET_END - k) + 1):
        q = held.get(m - shift)
        if q is None or q not in dose or m not in ctrl:
            continue
        y = fwd_mean(ret, m, k)
        if y is None:
            continue
        out.append(Row(m, q, y, dose[q], ctrl[m]))
    return out


def neg_rank(t: float, others: Sequence[float]) -> int:
    return 1 + sum(1 for v in others if not math.isnan(v) and v < t)


def lags_for(k: int) -> int:
    return 2 if k == 1 else k


def acf1(v: Sequence[float]) -> float:
    a = np.asarray(v, float)
    return float(np.corrcoef(a[1:], a[:-1])[0, 1]) if len(a) > 3 else math.nan


def phase_null(
    rows: Sequence[Row],
    dose: Mapping[int, float],
    ctrl: Sequence[str],
    lags: int,
    draws: int = N_S,
    seed: int = SEED,
) -> np.ndarray:
    """NW t of the fit with the quarterly dose replaced by phase surrogates (paneldksize1.
    shared_phase, one market, demeaned=False, rank-remapped) over the surveys behind the rows,
    each held monthly by the same release calendar."""
    from gatepower import dk_fit
    from paneldksize1 import shared_phase

    qa, qb = min(r.q for r in rows), max(r.q for r in rows)
    g = qb - qa + 1
    grid = np.array([[dose[q]] for q in range(qa, qb + 1)], float)
    mask = np.ones((g, 1), bool)
    sur = shared_phase(np.random.default_rng(seed), grid, mask, draws, demeaned=False)
    X = design(rows, ctrl)
    y = np.array([r.y for r in rows], float)
    p = np.array([r.m for r in rows])
    qi = np.array([r.q - qa for r in rows])
    out = np.empty(draws)
    for s in range(draws):
        X[:, 0] = zs(sur[qi, 0, s])
        out[s] = dk_fit(X, y, p, lags, 0)[1]
    return out


# ------------------------------------------------------------------ inputs (cache)


def cache_root() -> Path:  # pragma: no cover
    from grimstrade.cache import cache_root as cr

    return Path(cr())


def _sha_ok(base: Path, rel: str) -> bool:  # pragma: no cover
    for ln in (base / "manifest.jsonl").read_text().splitlines():
        e = json.loads(ln)
        if e.get("path", "").endswith(rel):
            return bool(hashlib.sha256((base / rel).read_bytes()).hexdigest() == e["sha256"])
    return False


class Inputs:  # pragma: no cover - needs the cache
    def __init__(self) -> None:
        import sentimenteu1 as se
        from snaps import DATA_LONG4_FRENCH_PIN

        root = cache_root()
        tb = root / TANKAN
        drel = "data/getDataCode_QUARTERLY_000_00.json"
        self.sha_ok = _sha_ok(tb, drel)
        js = json.loads((tb / drel).read_text())
        it = next(i for i in js["RESULTSET"] if i["SERIES_CODE"] == CODE_ACT)
        self.di = {
            q_of_label(lab): float(v)
            for lab, v in zip(it["VALUES"]["SURVEY_DATES"], it["VALUES"]["VALUES"], strict=True)
            if v is not None
        }
        rel = json.loads((tb / "meta/release_dates.json").read_text())
        kn = {q: known_month(q, rel) for q in self.di}
        self.known = {q: v[0] for q, v in kn.items()}
        self.by_archive = {q: v[1] for q, v in kn.items()}
        self.held = hold(self.known, mi(1974, 1), RET_END)
        self.dose = trailing_dose(self.di)
        fr = root / DATA_LONG4_FRENCH_PIN
        tw = (
            zipfile.ZipFile(fr / "F-F_International_Countries.zip")
            .read("Japan.Dat")
            .decode("latin1")
        )
        tx = (
            zipfile.ZipFile(fr / "F-F_International_Countries_Wout_Div.zip")
            .read("Japan.Dat")
            .decode("latin1")
        )
        self.ret_l = se.parse_french_block(tw, se.LOCAL)
        self.ret_d = se.parse_french_block(tw, se.DOLLAR)
        ret_x = se.parse_french_block(tx, se.LOCAL)
        with open(root / JGB, encoding="latin-1") as f:
            yl = month_end_yields(list(csv.reader(f)))
        self.ctrl: dict[int, dict[str, float]] = {}
        for m in range(mi(1974, 1), RET_END + 1):
            c = controls_at(m, yl, self.ret_l, ret_x)
            if c is not None:
                self.ctrl[m] = c
        pr = past_returns(self.ret_l)
        self.ctrl_f2 = {m: {**c, **pr[m]} for m, c in self.ctrl.items() if m in pr}


def rows_of(
    inp: Inputs, k: int = 12, shift: int = 0, **kw: object
) -> list[Row]:  # pragma: no cover
    return make_rows(
        kw.get("dose", inp.dose),
        inp.held,
        kw.get("ret", inp.ret_l),  # type: ignore[arg-type]
        kw.get("ctrl", inp.ctrl),
        k,
        int(kw.get("lo", 0)),
        int(kw.get("hi", RET_END)),
        shift,  # type: ignore[call-overload,arg-type]
    )


def dates_of(rows: Sequence[Row]) -> list[date]:
    return [date(r.m // 12, r.m % 12 + 1, 1) for r in rows]


def dry(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6
    from gatepower import n_eff

    rows = rows_of(inp)
    qs = sorted(inp.di)
    dq = sorted(inp.dose)
    used = sorted({r.q for r in rows})
    out = [
        "## Dry run (diagnostics only; no fit, no dose-outcome number)",
        "",
        f"Data file sha256 matches tankan-api-1's manifest: {inp.sha_ok}.",
        f"DI surveys {q_label(qs[0])} .. {q_label(qs[-1])} ({len(qs)}); trailing dose from {q_label(dq[0])} ({len(dq)} surveys).",
        f"Surveys dated by the archive: {sum(inp.by_archive.values())}; by the conservative rule: {len(qs) - sum(inp.by_archive.values())} "
        f"(of which from 2004 Q1 on: {sum(1 for q in qs if q >= NEW_BASIS and not inp.by_archive[q])}).",
        f"Gate rows (k = 12): {len(rows)}, dose months {m_label(rows[0].m)} .. {m_label(rows[-1].m)}; surveys behind them {len(used)} "
        f"({q_label(used[0])} .. {q_label(used[-1])}); non-overlapping 12-month windows {len(rows) / 12:.1f}.",
        f"Rows whose trailing window crosses the 2004 break: {sum(1 for r in rows if r.q >= NEW_BASIS and r.q - WIN < NEW_BASIS)}; "
        f"rows on old-basis surveys {sum(1 for r in rows if r.q < NEW_BASIS)}, new-basis {sum(1 for r in rows if r.q >= NEW_BASIS)}.",
        f"Dose acf1: quarterly {acf1([inp.dose[q] for q in used]):.3f}, monthly (held, gate rows) {acf1([r.x for r in rows]):.3f}; "
        f"n_eff of the quarterly dose {n_eff(np.array([inp.dose[q] for q in used])):.1f} surveys (of {len(used)}).",
        f"Calendar rows (all 40 shifts exist): {len(cal_keys(inp, rows))}.",
    ]
    x = design(rows, CTRL)
    out.append(
        "corr(z dose, z control) on gate rows: "
        + ", ".join(
            f"{n} {float(np.corrcoef(x[:, 0], x[:, 1 + j])[0, 1]):+.2f}" for j, n in enumerate(CTRL)
        )
    )
    sc = g6.regime_step_check(
        [r.x for r in rows], [r.y for r in rows], dates_of(rows), SIGN, "monthly", 12
    )
    out += ["", "Rule (b) (sq_both unknown in the dry run): " + g6.step_check_text(sc)]
    return "\n".join(out)


def cal_keys(inp: Inputs, rows: Sequence[Row]) -> set[int]:  # pragma: no cover
    return {r.m for r in rows if all(inp.held.get(r.m - s) in inp.dose for s in SHIFTS)}


def cell(name: str, f: tuple[float, float, int]) -> str:
    b, t, n = f
    return f"| {name} | {b:+.3f} | {2 * b:+.3f} | {t:+.2f} | {n} |"


def run(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6

    rows = rows_of(inp)
    b, t, n = fit(rows, CTRL, 12)
    ck = cal_keys(inp, rows)
    crow = [r for r in rows if r.m in ck]
    bc, tc, nc = fit(crow, CTRL, 12)
    cal = []
    for s in SHIFTS:
        sr = [r for r in rows_of(inp, shift=s) if r.m in ck]
        assert len(sr) == nc
        cal.append(fit(sr, CTRL, 12)[1])
    rk = neg_rank(tc, cal)
    sn = phase_null(rows, inp.dose, CTRL, 12)
    q05, q95a = float(np.quantile(sn, 0.05)), float(np.quantile(np.abs(sn), 0.95))
    pct = float(np.mean(sn <= t)) * 100
    c1, c2, c3, c4 = b < 0, t <= -2, rk <= 2, (t < q05 and abs(t) > q95a)
    sq = c1 and c2 and c3 and c4
    sc = g6.regime_step_check(
        [r.x for r in rows], [r.y for r in rows], dates_of(rows), SIGN, "monthly", 12, sq_both=sq
    )
    c5 = sc.verdict != g6.B_KILLS
    verdict = "PASS (kill-only)" if (sq and c5) else "FAIL"
    calnp = np.array(cal)
    yn = "yes", "no"
    out = [
        "## The run",
        "",
        f"Primary (k = 12, three controls, constant, NW 12 lags): **b {b:+.3f} % a month per SD (2-SD units {2 * b:+.3f}), "
        f"t {t:+.2f}, {n} rows** (dose months {m_label(rows[0].m)} .. {m_label(rows[-1].m)}).",
        f"Earlier-dose calendars s = 25..103 (40) on the calendar rows ({nc} rows from {m_label(crow[0].m)}): true t there "
        f"{tc:+.2f} (b {bc:+.3f}); rank {rk} of 41 (most negative = 1); calendars median {np.median(calnp):+.2f}, "
        f"5% {np.quantile(calnp, 0.05):+.2f}, 95% {np.quantile(calnp, 0.95):+.2f}.",
        f"Phase-surrogate null (1,000, seed {SEED}): percentile of t {pct:.1f}%; 5% quantile {q05:+.2f}; 95% abs t {q95a:.2f}; "
        f"SD {sn.std():.2f}; P(abs t >= 2) {float(np.mean(np.abs(sn) >= 2)):.3f}.",
        "Rule (b): " + g6.step_check_text(sc),
        "",
        "| Condition | Met |",
        "|---|---|",
        f"| 1. b < 0 | {yn[not c1]} |",
        f"| 2. NW t <= -2 | {yn[not c2]} |",
        f"| 3. calendar rank <= 2 of 41 | {yn[not c3]} |",
        f"| 4. phase null 5% and 95% abs | {yn[not c4]} |",
        f"| 5. rule (b) does not kill | {yn[not c5]} |",
        "",
        f"**TK1: {verdict}.**",
        "",
        "## Shown cells (never gating)",
        "",
        "| Cell | b per SD | b per 2 SD | t | rows |",
        "|---|---:|---:|---:|---:|",
    ]
    for k in (1, 6, 24):
        out.append(
            cell(f"k = {k} (NW {lags_for(k)} lags)", fit(rows_of(inp, k=k), CTRL, lags_for(k)))
        )
    out.append(cell("No controls", fit(rows, (), 12)))
    out.append(cell("Dividend yield only", fit(rows, ("dp",), 12)))
    lvl = dict(inp.di)
    out.append(cell("W117's exact analogue: DI level", fit(rows_of(inp, dose=lvl), CTRL, 12)))
    old = [r for r in rows if r.q < NEW_BASIS]
    new = [r for r in rows if r.q >= NEW_BASIS]
    out.append(cell("Old basis (surveys to 2003 Q4), trailing dose", fit(old, CTRL, 12)))
    out.append(cell("New basis (surveys from 2004 Q1), trailing dose", fit(new, CTRL, 12)))
    lv_all = rows_of(inp, dose=lvl)
    out.append(
        cell(
            "Old basis, level dose (own constant)",
            fit([r for r in lv_all if r.q < NEW_BASIS], CTRL, 12),
        )
    )
    out.append(
        cell(
            "New basis, level dose (own constant)",
            fit([r for r in lv_all if r.q >= NEW_BASIS], CTRL, 12),
        )
    )
    out.append(
        cell(
            "Without dose months 1986-01..1991-12",
            fit([r for r in rows if not mi(1986, 1) <= r.m <= mi(1991, 12)], CTRL, 12),
        )
    )
    out.append(
        cell(
            "Without 2008-01..2009-12",
            fit([r for r in rows if not mi(2008, 1) <= r.m <= mi(2009, 12)], CTRL, 12),
        )
    )
    out.append(
        cell(
            "Without 2020-01..2021-12",
            fit([r for r in rows if not mi(2020, 1) <= r.m <= mi(2021, 12)], CTRL, 12),
        )
    )
    out.append(cell("Dollar returns", fit(rows_of(inp, ret=inp.ret_d), CTRL, 12)))
    out.append(
        cell(
            "F2: past 12-month and 1-month return added",
            fit(rows_of(inp, ctrl=inp.ctrl_f2), (*CTRL, "r12", "r1"), 12),
        )
    )
    out.append(
        cell(
            "W117's years: rows 2006-01..2024-12",
            fit([r for r in rows if r.m >= mi(2006, 1)], CTRL, 12),
        )
    )
    return "\n".join(out)


def main() -> None:  # pragma: no cover
    inp = Inputs()
    head = [
        "# tankan-xc-1 " + ("dry run" if DRY else "results"),
        "",
        "Code `research/lib/tankanxc1.py`. Statistics only. Source: Bank of Japan (BOJ Time-Series Data Search API: "
        '"This service uses the API provided by the "Bank of Japan Time-Series Data Search." The Bank of Japan does not '
        "guarantee the content of the service.\"); Ministry of Finance JGB yields; Ken French's international country files.",
        "",
    ]
    body = dry(inp) if DRY else dry(inp) + "\n\n" + run(inp)
    p = RESULTS / ("tankan-xc-1-dry.md" if DRY else "tankan-xc-1.md")
    p.write_text("\n".join(head) + body + "\n")
    print(p.read_text())


if __name__ == "__main__":
    main()
