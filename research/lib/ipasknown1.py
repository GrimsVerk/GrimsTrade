"""Lane ip-asknown-1: W83 `slow-variance-load` outside the US on industrial production as known
(card pushed before any number: research/cards/ip-asknown-1.md).

Dose: Real-Time Historical Database for the OECD, Federal Reserve Bank of Dallas (Fernandez,
Koenig and Nikolsko-Rzhevskyy 2011); underlying data OECD Main Economic Indicators. Outcome and
controls: Jensen, Kelly and Pedersen country market returns, daily, vw_cap (CC BY-NC 4.0). Files
cached by inputs-wide-1 and data-wide-3 (never committed; sha256 checked against their manifests).

Row (i, m) enters at the end of m+1. G_i(m) = 100 ln(IP(L) / IP(L-4)) in the newest MEI issue v
known at the end of m+1 (v <= m, v >= m-2), L its newest quarter with L-4 present, L ending <= 8
months before v. y = ln RV of daily excess returns over m+2..m+4; controls rv, rv12, c12, c1;
country dummies; Driscoll-Kraay t by month, 3 lags. Pass (kill-only): b < 0, t <= -2, rank of -t
<= 2 of 41 earlier-dose calendars (k 25..103 odd) and <= 2 of 41 multivariate surrogates (gating
if the pooled acf >= 0.8; seed 5183).

    DRY=1 uv run python -I research/lib/ipasknown1.py   # dry run (dose and coverage only)
    uv run python -I research/lib/ipasknown1.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import sys
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from gatepower import dk_fit  # noqa: E402
from moneyasknown1 import Vintages, check_manifest, mi, parse_sheet  # noqa: E402
from snaps import DW3_JKP_PIN  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
DALLAS = "inputs-wide-1/2026-12-08"
JKP = DW3_JKP_PIN
JKP_FILE = "all_countries_mkt_daily_vw_cap.zip"
# ISO3 -> (Dallas Fed folder, JKP location code)
COUNTRIES = {
    "AUS": ("australia", "aus"), "AUT": ("austria", "aut"), "BEL": ("belgium", "bel"),
    "CAN": ("canada", "can"), "CHE": ("switzerland", "che"), "DEU": ("germany", "deu"),
    "ESP": ("spain", "esp"), "FRA": ("france", "fra"), "GBR": ("uk", "gbr"),
    "GRC": ("greece", "grc"), "IRL": ("ireland", "irl"), "ITA": ("italy", "ita"),
    "JPN": ("japan", "jpn"), "LUX": ("luxembourg", "lux"), "NLD": ("netherlands", "nld"),
    "NOR": ("norway", "nor"), "PRT": ("portugal", "prt"), "SWE": ("sweden", "swe"),
}  # fmt: skip
US = ("us", "usa")
ROW_FIRST = mi(1986, 11)
ROW_LAST = mi(1999, 1)
GRID_FIRST = mi(1977, 1)
HALF = mi(1993, 1)
MAX_LAG = 8  # months from L's end to the issue month
MAX_AGE = 2  # newest known issue at least m - 2
MIN_STOCKS = 10
MIN_DAYS = 10
MIN_ROWS = 24
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED = 5183  # W83's
LAGS = 3
CRASH87 = (mi(1987, 10), mi(1987, 12))
CRISIS98 = (mi(1998, 8), mi(1998, 10))

Dose = dict[int, float]  # month -> G
Panel = dict[str, Dose]
Daily = dict[int, list[float]]  # month -> daily excess returns (%)


def ym(m: int) -> str:
    return f"{m // 12}-{m % 12 + 1:02d}"


def q_end_month(j: int) -> int:
    """Month index of the last month of quarter index j (4 * year + quarter - 1)."""
    return 12 * (j // 4) + 3 * (j % 4) + 2


def newest_quarter(lv: Mapping[int, float]) -> int | None:
    """Newest quarter L of one issue with L - 4 also present."""
    ok = [j for j in lv if j - 4 in lv]
    return max(ok) if ok else None


def asknown(vint: Vintages, months: Iterable[int]) -> dict[int, tuple[float, int, int]]:
    """m -> (G, L, v): growth over four quarters in the newest issue v <= m (known at the end of
    m+1), if v >= m - MAX_AGE and L ends no more than MAX_LAG months before v."""
    vs = sorted(vint)
    out: dict[int, tuple[float, int, int]] = {}
    for m in months:
        cand = [v for v in vs if v <= m]
        if not cand or cand[-1] < m - MAX_AGE:
            continue
        v = cand[-1]
        lv = vint[v]
        L = newest_quarter(lv)
        if L is None or v - q_end_month(L) > MAX_LAG:
            continue
        out[m] = (100.0 * math.log(lv[L] / lv[L - 4]), L, v)
    return out


def last_print(vint: Vintages, L: int) -> float | None:
    """G of quarter L from the latest issue holding L and L - 4 (not as known)."""
    for v in sorted(vint, reverse=True):
        lv = vint[v]
        if L in lv and L - 4 in lv:
            return 100.0 * math.log(lv[L] / lv[L - 4])
    return None


def parse_jkp(rows: Iterable[Mapping[str, str]], locs: set[str]) -> dict[str, Daily]:
    """JKP daily market rows -> location -> month -> daily excess returns in %, keeping only
    valid months: every day with n_stocks >= MIN_STOCKS and at least MIN_DAYS days."""
    raw: dict[str, dict[int, list[tuple[float, float]]]] = {}
    for r in rows:
        c = r["location"]
        if c not in locs or not r["ret"]:
            continue
        d = r["date"]
        m = mi(int(d[:4]), int(d[5:7]))
        raw.setdefault(c, {}).setdefault(m, []).append((float(r["ret"]), float(r["n_stocks"])))
    out: dict[str, Daily] = {}
    for c, mm in raw.items():
        out[c] = {
            m: [100.0 * x for x, _ in v]
            for m, v in mm.items()
            if len(v) >= MIN_DAYS and min(n for _, n in v) >= MIN_STOCKS
        }
    return out


def ln_rv(daily: Mapping[int, Sequence[float]], months: Iterable[int]) -> float | None:
    ss = 0.0
    for u in months:
        d = daily.get(u)
        if not d:
            return None
        ss += sum(x * x for x in d)
    return math.log(ss) if ss > 0 else None


def month_ret(d: Sequence[float]) -> float:
    """Compounded excess return of one month, %."""
    return 100.0 * (math.prod(1.0 + x / 100.0 for x in d) - 1.0)


@dataclass
class Row:
    c: str
    m: int
    y: float  # ln RV m+2..m+4
    ctrl: dict[str, float]
    y1: float | None  # ln RV m+2
    y6: float | None  # ln RV m+2..m+7
    ret3: float  # summed monthly excess m+2..m+4


def build_rows(c: str, daily: Daily, first: int = ROW_FIRST, last: int = ROW_LAST) -> list[Row]:
    out = []
    for m in range(first, last + 1):
        y = ln_rv(daily, range(m + 2, m + 5))
        rv = ln_rv(daily, range(m - 1, m + 2))
        rv12 = ln_rv(daily, range(m - 10, m + 2))
        if y is None or rv is None or rv12 is None:
            continue
        mr = {u: month_ret(daily[u]) for u in range(m - 10, m + 5)}
        out.append(
            Row(
                c,
                m,
                y,
                {
                    "rv": rv,
                    "rv12": rv12,
                    "c12": sum(mr[u] for u in range(m - 10, m + 2)),
                    "c1": mr[m + 1],
                },
                ln_rv(daily, [m + 2]),
                ln_rv(daily, range(m + 2, m + 8)),
                sum(mr[u] for u in range(m + 2, m + 5)),
            )
        )
    return out


CTRL = ("rv", "rv12", "c12", "c1")


def fit(
    rows: Sequence[Row],
    dose: Mapping[str, Mapping[int, float]],
    k: int = 0,
    ctrl: Sequence[str] = CTRL,
    lags: int = LAGS,
    out: str = "y",
    month_fe: bool = False,
) -> tuple[float, float, int]:
    """Pooled OLS of the outcome on G_i(m - k), controls and country dummies; DK t by month."""
    use = [r for r in rows if (r.m - k) in dose.get(r.c, {}) and getattr(r, out) is not None]
    if len(use) < 10:
        return math.nan, math.nan, len(use)
    cs = sorted({r.c for r in use})
    cols = [[dose[r.c][r.m - k] for r in use]]
    cols += [[r.ctrl[n] for r in use] for n in ctrl]
    cols += [[1.0 if r.c == c else 0.0 for r in use] for c in cs]
    if month_fe:
        ms = sorted({r.m for r in use})
        cols += [[1.0 if r.m == mm else 0.0 for r in use] for mm in ms[1:]]
    x = np.array(cols, dtype=float).T
    yv = np.array([float(getattr(r, out)) for r in use])
    per = np.array([r.m for r in use])
    b, t = dk_fit(x, yv, per, lags, 0)
    return b, t, len(use)


def neg_rank(t: float, others: Sequence[float]) -> int:
    """Rank of -t among the -others, 1 = most negative t (W83's)."""
    return 1 + sum(1 for x in others if not math.isnan(x) and x < t)


def passes(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    ok = b < 0 and t <= -2 and r_shift <= 2
    return ok and (r_surr is None or r_surr <= 2)


def grid_matrix(dose: Panel, cs: Sequence[str], first: int, last: int) -> np.ndarray:
    """Dose of each country on months first..last (n x p); holes filled by the last value, a
    leading hole by the first value (surrogate input only)."""
    n = last - first + 1
    out = np.full((n, len(cs)), np.nan)
    for j, c in enumerate(cs):
        d = dose[c]
        col = [d.get(first + i, math.nan) for i in range(n)]
        prev = math.nan
        for i, x in enumerate(col):
            if math.isnan(x):
                col[i] = prev
            else:
                prev = x
        firstv = next(x for x in col if not math.isnan(x))
        out[:, j] = [firstv if math.isnan(x) else x for x in col]
    return out


def mv_phase(rng: np.random.Generator, x: np.ndarray, m: int) -> list[np.ndarray]:
    """m multivariate phase surrogates of x (n x p): one random phase offset per frequency,
    shared by all columns and added to each column's own phases (Prichard and Theiler 1994)."""
    n = x.shape[0]
    mu = x.mean(axis=0)
    f = np.fft.rfft(x - mu, axis=0)
    out = []
    for _ in range(m):
        ph = rng.uniform(0, 2 * np.pi, f.shape[0])
        ph[0] = 0.0
        if n % 2 == 0:
            ph[-1] = 0.0
        out.append(np.fft.irfft(f * np.exp(1j * ph)[:, None], n=n, axis=0) + mu)
    return out


def mv_iaaft(rng: np.random.Generator, x: np.ndarray, m: int, iters: int = 100) -> list[np.ndarray]:
    """m multivariate IAAFT surrogates (Schreiber and Schmitz 2000): each column keeps its values
    and amplitude spectrum; the cross-phases of x are kept by a common phase rotation chosen to
    best match the current iterate."""
    n, p = x.shape
    f0 = np.fft.rfft(x, axis=0)
    amp, ph0 = np.abs(f0), np.angle(f0)
    srt = np.sort(x, axis=0)
    out = []
    for _ in range(m):
        s = np.column_stack([rng.permutation(x[:, j]) for j in range(p)])
        prev = None
        for _ in range(iters):
            ps = np.angle(np.fft.rfft(s, axis=0))
            d = ps - ph0
            alpha = np.arctan2(np.sin(d).sum(axis=1), np.cos(d).sum(axis=1))
            s = np.fft.irfft(amp * np.exp(1j * (ph0 + alpha[:, None])), n=n, axis=0)
            order = np.argsort(np.argsort(s, axis=0), axis=0)
            s = np.take_along_axis(srt, order, axis=0)
            if prev is not None and np.array_equal(order, prev):
                break
            prev = order
        out.append(s)
    return out


def to_panel(mat: np.ndarray, cs: Sequence[str], first: int) -> Panel:
    return {c: {first + i: float(mat[i, j]) for i in range(mat.shape[0])} for j, c in enumerate(cs)}


def end_gap(col: np.ndarray) -> float:
    return float(abs(col[-1] - col[0]) / col.std(ddof=1))


def pooled_acf(dose: Panel, cs: Sequence[str], first: int, last: int) -> float:
    a, b = [], []
    for c in cs:
        d = dose[c]
        for m in range(first + 1, last + 1):
            if m in d and m - 1 in d:
                a.append(d[m])
                b.append(d[m - 1])
    return float(np.corrcoef(a, b)[0, 1])


def mean_pair_corr(dose: Panel, cs: Sequence[str], first: int, last: int) -> tuple[float, int]:
    rs = []
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            ms = [m for m in range(first, last + 1) if m in dose[cs[i]] and m in dose[cs[j]]]
            if len(ms) >= 24:
                rs.append(
                    float(
                        np.corrcoef([dose[cs[i]][m] for m in ms], [dose[cs[j]][m] for m in ms])[
                            0, 1
                        ]
                    )
                )
    return (float(np.mean(rs)) if rs else math.nan), len(rs)


def null_line(ts: Sequence[float]) -> str:
    a = np.array([x for x in ts if not math.isnan(x)])
    q = np.quantile(a, [0.05, 0.5, 0.95])
    return (
        f"SD {a.std(ddof=1):.2f}, share abs t >= 2 {np.mean(np.abs(a) >= 2):.2f}, "
        f"5% {q[0]:+.2f}, median {q[1]:+.2f}, 95% {q[2]:+.2f}, min {a.min():+.2f}, "
        f"max {a.max():+.2f}"
    )


def touches(m: int, span: tuple[int, int], h: int = 3) -> bool:
    return m + 2 <= span[1] and m + 1 + h >= span[0]


# --- cache and run ---


def load_vint(base: Path, folder: str) -> Vintages:  # pragma: no cover - needs the cache
    import xlrd

    f = next((base / "dallasfed-oecd" / folder).glob("*indProd.xls"))
    check_manifest(base, [f])
    bk = xlrd.open_workbook(str(f))
    sh = bk.sheet_by_index(0)
    grid = [sh.row_values(r) for r in range(sh.nrows)]
    return parse_sheet(grid, lambda d, md=bk.datemode: xlrd.xldate_as_tuple(d, md)[:2])


def load_jkp(root: Path, locs: set[str]) -> dict[str, Daily]:  # pragma: no cover - needs cache
    folder = root / JKP
    man = {}
    for line in (folder / "manifest.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            man[r["file"]] = r["sha256"]
    path = folder / JKP_FILE
    if hashlib.sha256(path.read_bytes()).hexdigest() != man.get(JKP_FILE):
        raise SystemExit(f"sha256 mismatch: {JKP_FILE}")
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as fh:
        return parse_jkp(csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8")), locs)


def main() -> None:  # pragma: no cover - needs the cache
    import smoothscreen1 as sc

    from grimstrade.cache import cache_root

    root = cache_root()
    base = root / DALLAS
    allc = {**COUNTRIES, "USA": US}
    vint = {c: load_vint(base, f) for c, (f, _) in allc.items()}
    daily = load_jkp(root, {loc for _, loc in allc.values()})
    months = range(GRID_FIRST - 110, ROW_LAST + 1)
    ak = {c: asknown(vint[c], months) for c in allc}
    dose: Panel = {c: {m: g for m, (g, _, _) in ak[c].items()} for c in allc}
    rows_all = {
        c: [r for r in build_rows(c, daily.get(loc, {})) if r.m in dose[c]]
        for c, (_, loc) in allc.items()
    }
    cs = [c for c in COUNTRIES if len(rows_all[c]) >= MIN_ROWS]
    rows = [r for c in cs for r in rows_all[c]]
    us_rows = rows_all["USA"]
    stale = {
        c: sum(1 for m in range(ROW_FIRST, ROW_LAST + 1) if m not in dose[c]) for c in COUNTRIES
    }

    mat = grid_matrix(dose, cs, GRID_FIRST, ROW_LAST)
    gaps = [end_gap(mat[:, j]) for j in range(len(cs))]
    fam = "iaaft" if float(np.median(gaps)) > 1 else "phase"
    other = "phase" if fam == "iaaft" else "iaaft"
    acf = pooled_acf(dose, cs, GRID_FIRST, ROW_LAST)
    gating = acf >= 0.8
    rho, npairs = mean_pair_corr(dose, cs, ROW_FIRST, ROW_LAST)
    p = len(cs)
    neff = p / (1 + (p - 1) * rho)
    gv = np.array([dose[r.c][r.m] for r in rows])
    sd = float(gv.std(ddof=1))
    rv12 = np.array([r.ctrl["rv12"] for r in rows])
    shift_n = [sum(1 for r in rows if r.m - k in dose[r.c]) for k in SHIFTS]
    late = np.array([r.m >= HALF for r in rows])
    yv = np.array([r.y for r in rows])
    dx = (gv[late].mean() - gv[~late].mean()) / sd
    dy = (yv[late].mean() - yv[~late].mean()) / yv.std(ddof=1)
    screens = []
    for c in cs:
        qs = sorted({j for lv in vint[c].values() for j in lv})
        ch = []
        for j in qs:
            g = None
            for v in sorted(vint[c], reverse=True):
                lv = vint[c][v]
                if j in lv and j - 1 in lv:
                    g = math.log(lv[j] / lv[j - 1])
                    break
            ch.append(math.nan if g is None else g)
        x = np.array(ch)
        s = sc.screen(np.exp(np.nancumsum(np.nan_to_num(x))), "price", x=x[1:])
        screens.append(f"{c} {sc.classify(s)[0]}")
    lagc: dict[int, int] = {}
    for c in cs:
        for r in rows_all[c]:
            _, L, v = ak[c][r.m]
            age = r.m + 1 - q_end_month(L)
            lagc[age] = lagc.get(age, 0) + 1

    head = [
        f"countries entering ({p}): "
        + ", ".join(f"{c} {len(rows_all[c])}" for c in cs)
        + f"; left out (< {MIN_ROWS} rows): "
        + (", ".join(f"{c} {len(rows_all[c])}" for c in COUNTRIES if c not in cs) or "none"),
        f"gate rows {len(rows)}, months {ym(min(r.m for r in rows))} .. "
        f"{ym(max(r.m for r in rows))} ({len({r.m for r in rows})} distinct); US cell rows "
        f"{len(us_rows)}",
        "months in the row span without an as-known dose (stale or skipped issue): "
        + ", ".join(f"{c} {n}" for c, n in stale.items() if n),
        "dose age at entry (end of m+1 minus L's end month, months): "
        + str(dict(sorted(lagc.items()))),
        f"dose on gate rows: mean {gv.mean():+.2f}, SD {sd:.2f} pp; pooled lag-1 acf "
        f"{acf:.3f} (gating surrogates: {gating})",
        f"end gap |end - start| / SD per country on {ym(GRID_FIRST)} .. {ym(ROW_LAST)}: median "
        f"{np.median(gaps):.2f} (min {min(gaps):.2f}, max {max(gaps):.2f}); family {fam}",
        f"dependence: mean pairwise cross-country dose corr {rho:+.2f} ({npairs} pairs); N_eff "
        f"per month {p} / (1 + {p - 1} rho) = {neff:.1f}; DK by month: about "
        f"{len({r.m for r in rows})} months, {len({r.m for r in rows}) // 3} non-overlapping "
        "quarters",
        f"shifted calendars: rows min {min(shift_n)}, max {max(shift_n)}",
        f"corr(G, rv12) pooled {float(np.corrcoef(gv, rv12)[0, 1]):+.3f}",
        f"regime line at {ym(HALF)} (shown; rule (b) out of scope): Delta_x {dx:+.2f}, "
        f"Delta_y {dy:+.2f}",
        "smoothing screen (last-print quarterly ln IP changes): " + ", ".join(screens),
    ]
    if DRY:
        print("\n".join(head))
        return

    b, t, n = fit(rows, dose)
    ts_shift = [fit(rows, dose, k)[1] for k in SHIFTS]
    rng = np.random.default_rng([SEED, 0 if fam == "phase" else 1])
    rng2 = np.random.default_rng([SEED, 1 if fam == "phase" else 0])
    gen = {"phase": mv_phase, "iaaft": mv_iaaft}
    s_main = gen[fam](rng, mat, N_SURR)
    s_oth = gen[other](rng2, mat, N_SURR)
    ts_surr = [fit(rows, to_panel(s, cs, GRID_FIRST))[1] for s in s_main]
    ts_oth = [fit(rows, to_panel(s, cs, GRID_FIRST))[1] for s in s_oth]
    r_shift, r_surr, r_oth = neg_rank(t, ts_shift), neg_rank(t, ts_surr), neg_rank(t, ts_oth)
    ok = passes(b, t, r_shift, r_surr if gating else None)

    lp = {
        c: {m: x for m, (_, L, _) in ak[c].items() if (x := last_print(vint[c], L)) is not None}
        for c in cs
    }
    lvl = [Row(r.c, r.m, math.exp(r.y), r.ctrl, r.y1, r.y6, r.ret3) for r in rows]
    cells: list[tuple[str, tuple[float, float, int]]] = [
        ("1a. Horizon 1 month (DK 0)", fit(rows, dose, lags=0, out="y1")),
        ("1b. Horizon 6 months (DK 6)", fit(rows, dose, lags=6, out="y6")),
        ("2. No rv12", fit(rows, dose, ctrl=("rv", "c12", "c1"))),
        ("3. No controls (country dummies kept)", fit(rows, dose, ctrl=())),
        (f"4a. Rows <= {ym(HALF - 1)}", fit([r for r in rows if r.m < HALF], dose)),
        (f"4b. Rows >= {ym(HALF)}", fit([r for r in rows if r.m >= HALF], dose)),
        ("6. Last print in the database as the dose (same L; not as known)", fit(rows, lp)),
        (
            "7a. Without rows whose outcome touches 1987-10 .. 1987-12",
            fit([r for r in rows if not touches(r.m, CRASH87)], dose),
        ),
        (
            "7b. Without rows whose outcome touches 1998-08 .. 1998-10",
            fit([r for r in rows if not touches(r.m, CRISIS98)], dose),
        ),
        ("9. Level outcome RV (not log)", fit(lvl, dose)),
        (
            "10. Return cell: excess return m+2..m+4 (%), controls c12, c1, rv",
            fit(rows, dose, ctrl=("c12", "c1", "rv"), out="ret3"),
        ),
        ("11a. Month dummies added (cross-country slope only)", fit(rows, dose, month_fe=True)),
        ("11c. US alone (MEI as-known IP, JKP US daily; NW 3)", fit(us_rows, dose)),
    ]
    per = {c: fit([r for r in rows if r.c == c], dose) for c in cs}
    nneg = sum(1 for x in per.values() if x[0] < 0)
    per_txt = ", ".join(f"{c} {x[1]:+.2f}" for c, x in per.items())

    lines = [
        "# ip-asknown-1: W83 `slow-variance-load` outside the US on industrial production as "
        "known (card research/cards/ip-asknown-1.md)",
        "",
        "Code `research/lib/ipasknown1.py`, one real run. Statistics only. Sources: Real-Time "
        "Historical Database for the OECD, Federal Reserve Bank of Dallas, underlying data OECD "
        "Main Economic Indicators; Jensen, Kelly and Pedersen country market returns, daily, "
        "vw_cap (CC BY-NC 4.0). sha256 of every file checked against its cache manifest.",
        "",
        "## Panel and dry-run lines",
        "",
        *[f"- {h}" for h in head],
        "",
        "## Gate",
        "",
        f"- **b {b:+.4f} ln-variance units per point of G ({b * sd:+.4f} per SD {sd:.2f}), "
        f"DK t {t:+.2f} (predicted b < 0), {n} rows; rank of -t {r_shift} of 41 earlier-dose "
        f"calendars, {r_surr} of 41 multivariate {fam} surrogates (gating: {gating}). "
        f"Pass: {ok}.**",
        f"- Shown, not gating: rank of -t among 40 multivariate {other} surrogates: {r_oth} of 41.",
        "",
        "## Nulls",
        "",
        f"- Earlier-dose calendars: {null_line(ts_shift)}.",
        f"- {fam} surrogates: {null_line(ts_surr)}.",
        f"- {other} surrogates: {null_line(ts_oth)}.",
        "- Shifted t_k: "
        + ", ".join(f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, ts_shift, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| Cell | b | t | rows |",
        "|---|---:|---:|---:|",
        *[f"| {lab} | {x[0]:+.4f} | {x[1]:+.2f} | {x[2]} |" for lab, x in cells],
        f"| 11b. Per-country slopes (t; NW 3): {nneg} of {p} negative | | | |",
        "",
        f"Per-country t: {per_txt}.",
        "",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "ip-asknown-1.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":  # pragma: no cover
    main()
