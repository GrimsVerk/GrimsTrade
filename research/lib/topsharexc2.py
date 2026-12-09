"""top-share-xc-2: gate TS1 (card `research/cards/top-share-xc-2.md`), the one real run.

Does a rising top 1% income share (WID) come before lower equity excess returns on the country-
years the 2017 paper (Toda and Walsh) did not use? Untouched sample, dose, filters and series
choice from `topsharexc2_stepa` (step A, dose only). Outcome of year T = t + 3:
  JST part: ln(1 + eq_tr) - ln(1 + bill_rate) (`jstgates1.excess`);
  JKP part: ln of the compounded 12 monthly USD market returns (the US bill is common to every
  JKP row of a year and is removed by the year effects).
Controls, each part its own slopes (zero on the other part's rows): JST own excess return of T-1,
its sum over T-3..T-1, eq_dp of T-1; JKP own log return of T-1 and its sum over T-3..T-1.
Country and year effects, pooled OLS, Driscoll-Kraay t by outcome year, 2 lags. Predicted b < 0.

Statistics only; no rows printed (JST CC BY-NC-SA 4.0; JKP CC BY-NC; WID open access).

    uv run python -I research/lib/topsharexc2.py check  # key counts only (presence)
    uv run python -I research/lib/topsharexc2.py        # the run -> results/top-share-xc-2.md
"""

from __future__ import annotations

import csv
import io
import math
import sys
import zipfile
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import gatepower as gp  # noqa: E402
import investratexc1 as ix  # noqa: E402
import jstgates1 as jg  # noqa: E402
import topsharexc1_step1 as ts  # noqa: E402
import topsharexc2_stepa as sa  # noqa: E402
from partisanxc1 import demean_fe  # noqa: E402

Panel = dict[str, dict[int, float]]
Row = tuple[str, int, float, float, dict[str, float]]
OUT = HERE.parent / "results" / "top-share-xc-2.md"
CTRL = ("jy1", "jy3", "jdp", "ky1", "ky3")
SHIFTS = list(range(5, 45))
N_SURR = 1000
SEED = 9121
LAGS = 2


@dataclass(frozen=True)
class Fit:
    b: float
    t: float
    n: int
    years: int


def fit(
    rows: Sequence[Row],
    ctrl: Sequence[str] = CTRL,
    fe: str = "both",
    trend: bool = False,
) -> Fit:
    """Pooled OLS of y on the dose and controls with fixed effects ("both": market and year;
    "country": market only; `trend`: add the outcome year as a regressor); DK t by year."""
    if len(rows) < 20:
        return Fit(math.nan, math.nan, len(rows), 0)
    y = np.array([r[2] for r in rows])
    d = np.array([r[3] for r in rows])
    c = np.array([[r[4][k] for k in ctrl] for r in rows]).reshape(len(rows), len(ctrl))
    yr = np.array([r[1] for r in rows])
    if trend:
        c = np.column_stack([c, yr.astype(float)])
    ci = np.unique([r[0] for r in rows], return_inverse=True)[1]
    groups = {"both": [ci, yr], "country": [ci]}[fe]
    z = demean_fe(np.column_stack([y, d, c]), groups)
    b, t = gp.dk_fit(z[:, 1:], z[:, 0], yr, LAGS, 0)
    return Fit(b, t, len(rows), len(set(yr.tolist())))


def fit_many(rows: Sequence[Row], dd: np.ndarray) -> np.ndarray:
    """DK t of each column of `dd` (n, s) swapped in for the dose; two-way FE, same rows."""
    y = np.array([r[2] for r in rows])
    c = np.array([[r[4][k] for k in CTRL] for r in rows])
    yr = np.array([r[1] for r in rows])
    ci = np.unique([r[0] for r in rows], return_inverse=True)[1]
    yc = demean_fe(np.column_stack([y, c]), [ci, yr])
    dm = demean_fe(dd, [ci, yr])
    out = np.empty(dd.shape[1])
    for j in range(dd.shape[1]):
        out[j] = gp.dk_fit(np.column_stack([dm[:, j], yc[:, 1:]]), yc[:, 0], yr, LAGS, 0)[1]
    return out


def make_rows(
    ks: Sequence[tuple[str, int]], y: Panel, d: Panel, dp: Panel, lag: int, shift: int = 0
) -> list[Row]:
    """Rows on keys; market ids starting with "J" are JST countries (own controls), others JKP.
    Dose of T - lag - shift (rows whose shifted dose is missing drop)."""
    out: list[Row] = []
    for i, t in ks:
        u = t - lag - shift
        if u not in d.get(i, {}):
            continue
        yi = y.get(i, {})
        if not all(v in yi for v in (t, t - 1, t - 2, t - 3)):
            continue
        c = dict.fromkeys(CTRL, 0.0)
        p = "j" if i.startswith("J") else "k"
        c[p + "y1"] = yi[t - 1]
        c[p + "y3"] = yi[t - 3] + yi[t - 2] + yi[t - 1]
        if p == "j":
            c["jdp"] = dp[i][t - 1]
        out.append((i, t, yi[t], d[i][u], c))
    return out


def jkp_returns(p: Path, want: set[str]) -> Panel:  # pragma: no cover - cache
    """{loc: {year: ln of the compounded monthly returns}} for years with all 12 months."""
    acc: dict[tuple[str, int], list[float]] = {}
    with zipfile.ZipFile(p) as z:
        n = next(x for x in z.namelist() if x.endswith(".csv"))
        with z.open(n) as f:
            for row in csv.DictReader(io.TextIOWrapper(f, "utf-8")):
                if row["location"] in want and row["ret"] != "":
                    k = (row["location"], int(row["date"][:4]))
                    acc.setdefault(k, []).append(math.log1p(float(row["ret"])))
    out: Panel = {}
    for (c, t), v in acc.items():
        if len(v) == 12:
            out.setdefault(c, {})[t] = float(sum(v))
    return out


def surrogates(rows: Sequence[Row], s: int, seed: int = SEED) -> np.ndarray:
    """(n, s) shared-phase surrogates of the dose on the grid of outcome years x markets."""
    import paneldksize1 as pk

    cs = sorted({r[0] for r in rows})
    tt = [r[1] for r in rows]
    lo, hi = min(tt), max(tt)
    grid = np.zeros((hi - lo + 1, len(cs)))
    mask = np.zeros_like(grid, dtype=bool)
    idx = [(r[1] - lo, cs.index(r[0])) for r in rows]
    for (g, j), r in zip(idx, rows, strict=True):
        grid[g, j] = r[3]
        mask[g, j] = True
    sp = pk.shared_phase(np.random.default_rng(seed), grid, mask, s, demeaned=False)
    return np.array([sp[g, j, :] for g, j in idx])


def verdict(
    f: Fit, r_cal: int, q05: float, aq95: float, parts: tuple[Fit, Fit], nosus: Fit
) -> list[str]:
    """Conditions missed (empty = kill-only pass)."""
    miss = []
    if not f.b < 0:
        miss.append("sign")
    if not f.t <= -2:
        miss.append("t")
    if not r_cal <= 2:
        miss.append("calendar rank")
    if not (f.t < q05 and abs(f.t) > aq95):
        miss.append("#284 shared-phase")
    if not (parts[0].b < 0 and parts[1].b < 0):
        miss.append("both parts")
    if not nosus.b < 0:
        miss.append("suspect periods")
    return miss


@dataclass
class Data:
    y: Panel
    yreal: Panel
    dp: Panel
    d: Panel  # gate doses (filtered), keyed by market id
    d_nofilt: Panel  # the same series without the data-point filter
    d_full: Panel  # the chosen series on every year (calendar source)
    keys: dict[str, list[tuple[str, int]]] = field(default_factory=dict)


def build() -> Data:  # pragma: no cover - cache
    root = ts.cache()
    wid = ts.load_wid(root.joinpath(*ts.WID_DIR))
    jst = ix.load()
    hy = ix.hyper(jst["cpi"])
    yp, dpp = ts.jst_presence(jst)
    a2j = dict(ts.JST_A2)
    jst_a2 = set(a2j.values())
    exc = jg.excess(jst["eq_tr"], jst["bill_rate"])
    cpi = jst["cpi"]
    real = {
        i: {
            t: math.log1p(v) - math.log(cpi[i][t] / cpi[i][t - 1])
            for t, v in s.items()
            if t in cpi.get(i, {}) and t - 1 in cpi.get(i, {}) and cpi[i][t - 1] > 0
        }
        for i, s in jst["eq_tr"].items()
    }
    cs = sorted(i for i in a2j if jst["eq_tr"].get(i) and jst["eq_dp"].get(i))
    dj, dj_nf = {}, {}
    for i, a in a2j.items():
        f = ts.fiscal(wid.get(a, {}))[1]
        df = ts.dose(f, i, hy.get(i, frozenset()))
        dj[i], dj_nf[i] = sa.real_points(f, df), df
    jk = ts.jkp_presence(root.joinpath(*ts.JKP_FILE))
    yrs = {c: ys for c, ys in jk.items() if c in ts.I3}
    a2k = {c: ts.I3[c] for c in yrs}
    dk, dk_nf, dk_full = {}, {}, {}
    for c, a in a2k.items():  # the series choice of step A (presence only, lag 3)
        s = wid.get(a, {})
        pts = s.get(ts.PTINC, {})
        pt = ix.dose(pts, "", frozenset())
        q = s.get(ts.PTINC + ":q", {})
        ptq = {t: v for t, v in pt.items() if q.get(t, -1) >= sa.QMIN}
        fis = ts.fiscal(s)[1]
        fi = ix.dose(fis, "", frozenset())
        ptr, fir = sa.real_points(pts, ptq), sa.real_points(fis, fi)
        n_pt = len(sa.jkp_part({c: yrs[c]}, {c: ptr}, a2k, jst_a2))
        n_fi = len(sa.jkp_part({c: yrs[c]}, {c: fir}, a2k, jst_a2))
        if n_pt == 0 and n_fi == 0:
            continue
        dk[c], dk_nf[c], dk_full[c] = (ptr, ptq, pt) if n_pt >= n_fi else (fir, fi, fi)
    kret = jkp_returns(root.joinpath(*ts.JKP_FILE), set(dk))

    def jst_keys(d: Panel, lag: int, strict: bool = False) -> list[tuple[str, int]]:
        ks = ix.keys(cs, yp, d, dpp, hy, lag=lag)
        return [("J" + i, t) for i, t in sa.jst_part(ks, a2j, strict69=strict)]

    def kkeys(d: Panel, lag: int, buffer: int = 0) -> list[tuple[str, int]]:
        return sa.jkp_part(yrs, d, a2k, jst_a2, buffer=buffer, lag=lag)

    y: Panel = {**{"J" + i: v for i, v in exc.items()}, **kret}
    yreal: Panel = {**{"J" + i: v for i, v in real.items()}, **kret}
    dp: Panel = {"J" + i: v for i, v in jst["eq_dp"].items()}
    out = Data(
        y=y,
        yreal=yreal,
        dp=dp,
        d={**{"J" + i: v for i, v in dj.items()}, **dk},
        d_nofilt={**{"J" + i: v for i, v in dj_nf.items()}, **dk_nf},
        d_full={**{"J" + i: v for i, v in dj_nf.items()}, **dk_full},
    )
    kj, kk = jst_keys(dj, 3), kkeys(dk, 3)
    out.keys["gate"] = kj + kk
    out.keys["jst"], out.keys["jkp"] = kj, kk
    out.keys["jst69"] = jst_keys(dj, 3, strict=True)
    out.keys["jkp_out"] = [(c, t) for c, t in kk if a2k[c] not in sa.PAPER]
    out.keys["jkp_29"] = [(c, t) for c, t in kk if a2k[c] in sa.PAPER]
    out.keys["buffer3"] = kj + kkeys(dk, 3, buffer=3)
    out.keys["lag1"] = jst_keys(dj, 1) + kkeys(dk, 1)
    out.keys["lag2"] = jst_keys(dj, 2) + kkeys(dk, 2)
    out.keys["nofilt"] = jst_keys(dj_nf, 3) + kkeys(dk_nf, 3)
    return out


def fmt(f: Fit) -> str:
    return f"b {f.b:+.5f}, DK t {f.t:+.2f}, {f.n} rows, {f.years} years"


def check() -> None:  # pragma: no cover - cache
    """Key counts only (presence; no statistic), to match step A before the run."""
    D = build()
    print({k: len(v) for k, v in D.keys.items()})


def main() -> None:  # pragma: no cover - cache
    if "check" in sys.argv:
        check()
        return
    D = build()
    ks = D.keys["gate"]
    rows = make_rows(ks, D.y, D.d, D.dp, 3)
    assert len(rows) == len(ks)
    f = fit(rows)
    sd = float(np.std([r[3] for r in rows]))
    cal = []
    for k in SHIFTS:
        rk = make_rows(ks, D.y, D.d_full, D.dp, 3, shift=k)
        cal.append((k, len(rk), fit(rk)))
    ct = [c.t for _, _, c in cal]
    r_cal = ix.rank_low(f.t, ct)
    sur = fit_many(rows, surrogates(rows, N_SURR))
    q05 = float(np.quantile(sur, 0.05))
    aq95 = float(np.quantile(np.abs(sur), 0.95))
    pct = 100.0 * float(np.mean(sur <= f.t))
    pj = fit([r for r in rows if r[0].startswith("J")])
    pk_ = fit([r for r in rows if not r[0].startswith("J")])
    nosus = fit([r for r in rows if not (r[0].startswith("J") and jg.suspect(r[0][1:], r[1]))])
    miss = verdict(f, r_cal, q05, aq95, (pj, pk_), nosus)

    def cell(name: str, key: str, lag: int = 3, d: Panel | None = None) -> str:
        rr = make_rows(D.keys[key], D.y, d if d is not None else D.d, D.dp, lag)
        return f"| {name} | {fmt(fit(rr))} |"

    shown = [
        f"| 1. paper's spec: country effects + linear trend | "
        f"{fmt(fit(rows, fe='country', trend=True))} |",
        f"| 2. country effects only | {fmt(fit(rows, fe='country'))} |",
        f"| 3. real local-currency outcome (JST part CPI-deflated) | "
        f"{fmt(fit(make_rows(ks, D.yreal, D.d, D.dp, 3)))} |",
        cell("4. T = t + 1 (paper's timing)", "lag1", lag=1),
        f"| 5. JST part alone | {fmt(pj)} |",
        f"| 6. JKP part alone | {fmt(pk_)} |",
        cell("7a. JKP outside the 29", "jkp_out"),
        cell("7b. JKP, the 29 outside their span", "jkp_29"),
        cell("8. span end + 3 years", "buffer3"),
        cell("9. JST part strict T <= 1969", "jst69"),
        f"| 10. no controls | {fmt(fit(rows, ctrl=()))} |",
        cell("11. without the data-point filter", "nofilt", d=D.d_nofilt),
        cell("12. T = t + 2", "lag2", lag=2),
    ]
    cq = np.nanquantile(ct, [0.05, 0.5, 0.95])
    out = [
        "<!-- generated by research/lib/topsharexc2.py (top-share-xc-2, gate TS1); statistics "
        "only -->",
        "",
        "# top-share-xc-2: gate TS1 results",
        "",
        "## Gate",
        "",
        f"- TS1: {fmt(f)}; b per pooled dose SD ({sd:.3f} pp): {f.b * sd:+.5f}",
        f"- earlier-dose calendars k 5..44: rank of t **{r_cal} of {len(SHIFTS) + 1}** (most "
        f"negative = 1); calendar t 5% / median / 95%: {cq[0]:+.2f} / {cq[1]:+.2f} / "
        f"{cq[2]:+.2f}; min {np.nanmin(ct):+.2f}, max {np.nanmax(ct):+.2f}; rows per calendar "
        f"{min(n for _, n, _ in cal)}-{max(n for _, n, _ in cal)}",
        f"- #284 shared-phase null ({N_SURR} draws, seed {SEED}): median {np.median(sur):+.2f}, "
        f"SD {np.std(sur):.2f}, 5% quantile {q05:+.2f}, 95% |t| {aq95:.2f}; true t percentile "
        f"{pct:.1f}",
        f"- parts: JST {fmt(pj)}; JKP {fmt(pk_)}",
        f"- without the JST suspect periods: {fmt(nosus)}",
        f"- **verdict: {'KILL-ONLY PASS' if not miss else 'FAIL'}**"
        + (f" (missed: {', '.join(miss)})" if miss else ""),
        "",
        "## Shown cells (never gating)",
        "",
        "| Cell | Result |",
        "|---|---|",
        *shown,
        "",
        "## Calendars (k: rows, t)",
        "",
        "- " + ", ".join(f"k {k}: {n}, {c.t:+.2f}" for k, n, c in cal),
    ]
    OUT.write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
