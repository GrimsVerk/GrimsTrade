"""Lane wide-51, gates W82 `serial-test-exit` and W83 `slow-variance-load` (card pushed before
any number: research/cards/wide-51.md).

W82: inside the months when the US market's 12-month total return is negative (the `tsmom12`
state at the entry date), French Mkt-RF over m+2 .. m+4 on U(m) = the as-known unemployment rate
minus its own 12-month mean (P8 vintage of the end of m+1); controls c12, c1, rv; NW 3 over
calendar months. Predicted b < 0.

W83: ln realised variance of daily Mkt-RF over m+2 .. m+4 on G(m) = 12-month log growth of
as-known industrial production (W80's cycle control); controls rv, rv12, c12, c1; NW 3.
Predicted b < 0.

    DRY=1 uv run python -I research/lib/wide51.py   # counts, acf, rho_k, regime lines, screen
    uv run python -I research/lib/wide51.py         # the one real run -> results/
"""

from __future__ import annotations

import io
import json
import math
import os
import sys
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import (  # noqa: E402
    FRENCH_PIN,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8path,
)
from wide27 import mi, null_stats, ym  # noqa: E402
from wide28 import Spec, build, fit  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
VINT_DIR = p8path("<P8>/api/vintages")  # file names: p8path of the full path (P8 ids)
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
LAST = mi(2025, 10)  # last return month (train)
LAST_DOSE = mi(2025, 9)  # read from the vintage of 2025-10-31
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED82, SEED83 = 5182, 5183
W82_ROWS = (mi(1960, 2), mi(2025, 6))
W83_ROWS = (mi(1940, 7), mi(2025, 6))
R82_ROWS = (mi(1928, 1), mi(1959, 12))
R83_ROWS = (mi(1928, 1), mi(1940, 6))
SPEC82 = Spec(h=3, lags=3, ctrl=("c12", "c1", "rv"), first=W82_ROWS[0], last=W82_ROWS[1])
SPEC83 = Spec(h=3, lags=3, ctrl=("rv", "rv12", "c12", "c1"), first=W83_ROWS[0], last=W83_ROWS[1])
Rows = dict[int, tuple[float, dict[str, float]]]
INF_DAY = date(9999, 12, 31).toordinal()


# --- vintages (P8 API JSON with real-time periods) ---


@dataclass(frozen=True)
class Vint:
    month: np.ndarray  # observation month index
    value: np.ndarray
    start: np.ndarray  # real-time start, ordinal day
    end: np.ndarray  # real-time end, ordinal day (inclusive)

    def asof(self, day: date) -> dict[int, float]:
        """The series as known on `day`: every observation whose real-time period holds it."""
        d = day.toordinal()
        ok = (self.start <= d) & (self.end >= d)
        return dict(zip(self.month[ok].tolist(), self.value[ok].tolist(), strict=True))

    def first_day(self) -> date:
        return date.fromordinal(int(self.start.min()))

    def latest(self) -> dict[int, float]:
        ok = self.end == INF_DAY
        return dict(zip(self.month[ok].tolist(), self.value[ok].tolist(), strict=True))


def parse_vint(obj: Mapping[str, object]) -> Vint:
    rows = [
        r
        for r in obj["observations"]  # type: ignore[union-attr]
        if isinstance(r, dict) and r.get("value") not in (None, "", ".")
    ]

    def day(s: str) -> int:
        return date.fromisoformat(s).toordinal()

    return Vint(
        np.array([mi(int(r["date"][:4]), int(r["date"][5:7])) for r in rows], dtype=int),
        np.array([float(r["value"]) for r in rows]),
        np.array([day(r["realtime_start"]) for r in rows], dtype=int),
        np.array([day(r["realtime_end"]) for r in rows], dtype=int),
    )


def month_end_day(m: int) -> date:
    """Last calendar day of month index m."""
    nxt = m + 1
    return date.fromordinal(date(nxt // 12, nxt % 12 + 1, 1).toordinal() - 1)


def last_obs(r: Mapping[int, float], m: int) -> int | None:
    """Last observed month <= m; None if staler than m - 1."""
    ks = [k for k in r if k <= m]
    if not ks:
        return None
    last = max(ks)
    return last if last >= m - 1 else None


def gap12(r: Mapping[int, float], last: int, log: bool = False) -> float | None:
    """x(L) minus the mean of x(L-11) .. x(L) (log x times 100 if log)."""
    xs = [r.get(last - i) for i in range(12)]
    if any(x is None or (log and x <= 0) for x in xs):
        return None
    v = [100.0 * math.log(x) if log else x for x in xs if x is not None]
    return v[0] - float(np.mean(v))


def growth12(r: Mapping[int, float], last: int) -> float | None:
    a, b = r.get(last), r.get(last - 12)
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    return 100.0 * math.log(a / b)


def asknown_dose(
    v: Vint, first: int, last: int, fn: Callable[[Mapping[int, float], int], float | None]
) -> tuple[dict[int, float], dict[int, int], int]:
    """Month m -> fn(vintage of the end of m+1, L). Months whose month-end m+1 precedes the first
    vintage use the first vintage with L = m (protocol's macro as-of rule; placebo doses only).
    Returns the dose, the lag m - L of the as-known months, and the number of first-vintage
    months."""
    fv = v.first_day()
    first_r = v.asof(fv)
    out: dict[int, float] = {}
    lag: dict[int, int] = {}
    n_pre = 0
    cache: dict[int, dict[int, float]] = {}
    for m in range(first, last + 1):
        day = month_end_day(m + 1)
        if day < fv:
            if m not in first_r:
                continue
            x = fn(first_r, m)
            if x is not None:
                out[m] = x
                n_pre += 1
            continue
        r = cache.setdefault(m, v.asof(day))
        ll = last_obs(r, m)
        if ll is None:
            continue
        x = fn(r, ll)
        if x is not None:
            out[m], lag[m] = x, m - ll
    return out, lag, n_pre


def latest_dose(
    r: Mapping[int, float], fn: Callable[[Mapping[int, float], int], float | None]
) -> dict[int, float]:
    out = {}
    for m in sorted(r):
        x = fn(r, m)
        if x is not None:
            out[m] = x
    return out


# --- market ---


def parse_monthly(text: str, last: int = LAST) -> tuple[dict[int, float], dict[int, float]]:
    """Monthly Mkt-RF and RF (%) from the French factors CSV text."""
    mkt: dict[int, float] = {}
    rf: dict[int, float] = {}
    for line in io.StringIO(text):
        parts = [p.strip() for p in line.strip().split(",")]
        if mkt and "Annual" in line:
            break
        if len(parts) == 5 and len(parts[0]) == 6 and parts[0].isdigit():
            k = mi(int(parts[0][:4]), int(parts[0][4:]))
            if k <= last:
                mkt[k], rf[k] = float(parts[1]), float(parts[4])
    return mkt, rf


def trend_out(mkt: Mapping[int, float], rf: Mapping[int, float], m: int) -> int | None:
    """1 if the compounded total return over months m-10 .. m+1 is negative (state at the
    entry, the end of m+1), 0 if not, None if a month is missing."""
    g = 0.0
    for u in range(m - 10, m + 2):
        if u not in mkt or u not in rf:
            return None
        g += math.log1p((mkt[u] + rf[u]) / 100.0)
    return 1 if g < 0 else 0


def spells(months: Sequence[int]) -> int:
    ms = sorted(months)
    return sum(1 for i, m in enumerate(ms) if i == 0 or m != ms[i - 1] + 1)


def ln_rv(daily: Mapping[int, Sequence[float]], months: Sequence[int]) -> float | None:
    ds = [daily.get(u) for u in months]
    if any(not d for d in ds):
        return None
    ss = sum(x * x for d in ds if d for x in d)
    return math.log(ss) if ss > 0 else None


def build_var(
    mkt: Mapping[int, float], daily: Mapping[int, Sequence[float]], spec: Spec, log: bool = True
) -> Rows:
    """Row m -> (ln RV over m+2 .. m+1+h, controls rv, rv12, c12, c1). Entry at the end of m+1."""
    out: Rows = {}
    for m in range(spec.first, spec.last + 1):
        y = ln_rv(daily, [m + 1 + i for i in range(1, spec.h + 1)])
        rv = ln_rv(daily, [m - 1, m, m + 1])
        rv12 = ln_rv(daily, list(range(m - 10, m + 2)))
        past = [mkt.get(u) for u in range(m - 10, m + 2)]
        if y is None or rv is None or rv12 is None or any(x is None for x in past):
            continue
        c = {
            "rv": rv,
            "rv12": rv12,
            "c12": float(sum(x for x in past if x is not None)),
            "c1": float(mkt[m + 1]),
        }
        out[m] = (y if log else math.exp(y), c)
    return out


def subset(rows: Rows, keep: Callable[[int], bool]) -> Rows:
    return {m: r for m, r in rows.items() if keep(m)}


def neg_rank(t: float, others: Sequence[float]) -> int:
    """Rank of -t among the -others, 1 = most negative t."""
    return 1 + sum(1 for x in others if not math.isnan(x) and x < t)


def passes_neg(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    ok = b < 0 and t <= -2 and r_shift <= 2
    return ok and (r_surr is None or r_surr <= 2)


def acf1_of(d: Mapping[int, float]) -> float:
    ks = [k for k in sorted(d) if k - 1 in d]
    return float(np.corrcoef([d[k] for k in ks], [d[k - 1] for k in ks])[0, 1])


def rho_k(d: Mapping[int, float], rows: Sequence[int], k: int) -> float:
    a = np.array([(d[m], d[m - k]) for m in rows if m in d and m - k in d])
    return float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])


def first_day(m: int) -> date:
    return date(m // 12, m % 12 + 1, 1)


# --- cache and run ---


@dataclass
class Gate:
    gid: str
    name: str
    rows: Rows
    dose: dict[int, float]
    spec: Spec
    seed: int
    head: list[str]


def load() -> tuple[dict[str, Vint], dict[int, float], dict[int, float], dict[int, list[float]]]:
    from wide28 import parse_daily  # pragma: no cover - needs the cache

    from grimstrade.cache import cache_root

    root = cache_root()
    vint = {
        s: parse_vint(
            json.loads(
                p8_guard(root / p8path(f"<P8>/api/vintages/{s}.json"), reader="wide51").read_text()
            )
        )
        for s in ("BLS LNS14000000", "G.17 IP.B50001.S")
    }
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt, rf = parse_monthly(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"), LAST)
    return vint, mkt, rf, daily


def diag(
    gid: str, rows: Rows, dose: Mapping[int, float], sign: int
) -> list[str]:  # pragma: no cover
    import gatenull6 as g6

    ms = [m for m in sorted(rows) if m in dose]
    dates = [first_day(m) for m in ms]
    x = [dose[m] for m in ms]
    y = [rows[m][0] for m in ms]
    out = []
    for cut in (g6.CUT, date(1984, 1, 1)):
        line = g6.dry_run_line(gid, g6.regime_flag(dates, x, y, sign, cut=cut), sign)
        if cut != g6.CUT:
            line = line.replace("post-2008", f"from {cut}") + " (shown)"
        out.append(f"regime, cut {cut}: {line}")
    return out


def screen_line(label: str, lev: Sequence[float], kind: str) -> str:  # pragma: no cover
    import smoothscreen1 as sc

    s = sc.screen(lev, kind)
    cls, fl = sc.classify(s)
    return (
        f"smoothing screen ({label}): n {s.n}, acf1 {s.acf1.rho:+.2f}, acf2 {s.acf2.rho:+.2f}, "
        f"VR(6) {s.vr[6][0]:.2f}, zero share {s.zero:.2f}, class {cls} ({' '.join(fl) or '-'})"
    )


def dose_head(g: Gate, sign: int) -> list[str]:  # pragma: no cover
    d = g.dose
    full = sorted(d)
    dv = np.array([d[m] for m in full])
    sd = float(dv.std(ddof=1))
    endgap = float(abs(dv[-1] - dv[0]) / sd)
    acf = acf1_of(d)
    rows = sorted(g.rows)
    shift_ok = all(all((m - k) in d for m in rows) for k in SHIFTS)
    rk = {k: rho_k(d, rows, k) for k in SHIFTS}
    rd = np.array([d[m] for m in rows])
    fam = "iaaft" if endgap > 1 else "phase"
    return [
        f"dose {ym(full[0])} .. {ym(full[-1])}: {len(full)} months, contiguous "
        f"{full[-1] - full[0] + 1 == len(full)}; SD {sd:.3f}; on gate rows mean {rd.mean():+.3f}, "
        f"SD {rd.std(ddof=1):.3f}",
        f"lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}; surrogate family {fam}; "
        f"gating {acf >= 0.8}",
        f"gate rows {len(rows)} ({ym(rows[0])} .. {ym(rows[-1])}); "
        f"all 40 shifts defined {shift_ok}",
        "rho_k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in rk.items()),
        *diag(g.gid, g.rows, d, sign),
    ]


def run_gate(g: Gate) -> dict[str, object]:  # pragma: no cover - needs the cache
    import gatenull2

    d = g.dose
    full = sorted(d)
    dv = np.array([d[m] for m in full])
    endgap = float(abs(dv[-1] - dv[0]) / dv.std(ddof=1))
    fam = "iaaft" if endgap > 1 else "phase"
    other = "phase" if fam == "iaaft" else "iaaft"
    gating = acf1_of(d) >= 0.8
    b, t, n = fit(g.rows, d, g.spec)
    ts_shift = [fit(g.rows, d, g.spec, k)[1] for k in SHIFTS]
    ts_surr = [fit(g.rows, x, g.spec)[1] for x in gatenull2.surrogate_doses(d, fam, N_SURR, g.seed)]
    ts_oth = [
        fit(g.rows, x, g.spec)[1] for x in gatenull2.surrogate_doses(d, other, N_SURR, g.seed)
    ]
    r_shift, r_surr, r_oth = neg_rank(t, ts_shift), neg_rank(t, ts_surr), neg_rank(t, ts_oth)
    ok = passes_neg(b, t, r_shift, r_surr if gating else None)
    return {
        "b": b,
        "t": t,
        "n": n,
        "fam": fam,
        "other": other,
        "gating": gating,
        "ts_shift": ts_shift,
        "ts_surr": ts_surr,
        "ts_oth": ts_oth,
        "r_shift": r_shift,
        "r_surr": r_surr,
        "r_oth": r_oth,
        "pass": ok,
        "sd": float(np.array([d[m] for m in g.rows]).std(ddof=1)),
    }


def report(
    g: Gate, res: dict, cells: list[tuple[str, float, float, int]], unit: str, rep: str
) -> str:  # pragma: no cover
    ts_shift = res["ts_shift"]
    ns, nu, no = null_stats(ts_shift), null_stats(res["ts_surr"]), null_stats(res["ts_oth"])
    lines = [
        f"# {g.gid} `{g.name}`: results",
        "",
        "Card: `research/cards/wide-51.md`. Code: `research/lib/wide51.py`. One real run. Inputs:",
        "desktop cache (P8 vintages cached 2026-11-12, French factors cached 2026-11-12).",
        "",
        *[f"- {h}" for h in g.head],
        f"- **Gate: b {res['b']:+.4f} {unit} per unit of the dose "
        f"({res['b'] * res['sd']:+.4f} per SD {res['sd']:.3f} on the gate rows), "
        f"NW t {res['t']:+.2f} (predicted b < 0), {res['n']} rows; "
        f"rank of -t {res['r_shift']} of 41 (shifted), {res['r_surr']} of 41 ({res['fam']} "
        f"surrogates, gating: {res['gating']}). Pass: {res['pass']}.**",
        f"- Shown, not gating: rank of -t among 40 `{res['other']}` surrogates: "
        f"{res['r_oth']} of 41.",
        f"- Replication: {rep}",
        "",
        "## Nulls",
        "",
        "| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, s in (("shifted", ns), (res["fam"], nu), (res["other"], no)):
        lines.append(
            f"| {name} | {s['sd']:.2f} | {s['share2']:.2f} | {s['q05']:+.2f} | {s['q50']:+.2f} "
            f"| {s['q95']:+.2f} | {s['min']:+.2f} | {s['max']:+.2f} |"
        )
    lines += [
        "",
        "Shifted t_k: "
        + ", ".join(f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, ts_shift, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| Cell | b | t | rows |",
        "|---|---:|---:|---:|",
        *[f"| {lab} | {b:+.4f} | {tt:+.2f} | {n} |" for lab, b, tt, n in cells],
        "",
    ]
    return "\n".join(lines)


def replicate(
    rows: Rows, dose: Mapping[int, float], spec: Spec, seed: int
) -> str:  # pragma: no cover
    import gatenull2

    b, t, n = fit(rows, dose, spec)
    sub = {m: x for m, x in dose.items() if min(rows) - 1 <= m <= max(rows)}
    ts = [fit(rows, x, spec)[1] for x in gatenull2.surrogate_doses(sub, "iaaft", N_SURR, seed)]
    r = neg_rank(t, ts)
    ok = b < 0 and t <= -2 and r <= 2
    return f"b {b:+.4f}, t {t:+.2f}, {n} rows, rank of -t {r} of 41 IAAFT; pass {ok}"


def main() -> None:  # pragma: no cover - needs the cache
    vint, mkt, rf, daily = load()
    ur, ip = vint["BLS LNS14000000"], vint["G.17 IP.B50001.S"]
    out = {m: o for m in range(mi(1927, 7), LAST - 3) if (o := trend_out(mkt, rf, m)) is not None}

    # W82
    u, lag_u, pre_u = asknown_dose(ur, mi(1949, 1), LAST_DOSE, gap12)
    base82 = build(mkt, daily, SPEC82)
    rows82 = subset(base82, lambda m: out.get(m) == 1 and m in lag_u)
    out_rows = [m for m in range(W82_ROWS[0], W82_ROWS[1] + 1) if out.get(m) == 1]
    r_u = float(np.corrcoef([u[m] for m in rows82], [rows82[m][1]["c12"] for m in rows82])[0, 1])
    ur_lat = ur.latest()
    head82 = [
        f"French months {ym(min(mkt))} .. {ym(max(mkt))}; BLS LNS14000000 vintages from "
        f"{ur.first_day()}",
        f"trend-negative months in {ym(W82_ROWS[0])} .. {ym(W82_ROWS[1])}: {len(out_rows)} in "
        f"{spells(out_rows)} spells; share of all months "
        f"{len(out_rows) / (W82_ROWS[1] - W82_ROWS[0] + 1):.2f}",
        f"dose months from the first vintage (placebo shifts only): {pre_u}; lag m - L on as-known "
        "months: " + str({k: list(lag_u.values()).count(k) for k in sorted(set(lag_u.values()))}),
        f"corr(U, c12) on gate rows {r_u:+.3f}",
        screen_line(
            "BLS LNS14000000 latest vintage 1948-2025, first differences",
            [ur_lat[m] for m in sorted(ur_lat) if m <= LAST],
            "yield",
        ),
    ]
    g82 = Gate("W82", "serial-test-exit", rows82, u, SPEC82, SEED82, head82)
    g82.head += dose_head(g82, -1)

    # W83
    g, lag_g, pre_g = asknown_dose(ip, mi(1927, 1), LAST_DOSE, growth12)
    rows83 = subset(build_var(mkt, daily, SPEC83), lambda m: m in lag_g)
    ip_lat = ip.latest()
    r_g = float(np.corrcoef([g[m] for m in rows83], [rows83[m][1]["rv12"] for m in rows83])[0, 1])
    head83 = [
        f"G.17 IP.B50001.S vintages from {ip.first_day()}; first-vintage months {pre_g}; "
        "lag counts "
        + str({k: list(lag_g.values()).count(k) for k in sorted(set(lag_g.values()))}),
        f"corr(G, rv12) on gate rows {r_g:+.3f}",
        screen_line(
            "G.17 IP.B50001.S latest vintage 1919-2025, log changes",
            [ip_lat[m] for m in sorted(ip_lat) if m <= LAST],
            "price",
        ),
    ]
    g83 = Gate("W83", "slow-variance-load", rows83, g, SPEC83, SEED83, head83)
    g83.head += dose_head(g83, -1)

    text = "\n".join(["## W82", *g82.head, "", "## W83", *g83.head])
    print(text)
    if DRY:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "wide-51-dry.md").write_text(
            "# wide-51 dry run (W82, W83): no outcome statistic\n\n" + text + "\n"
        )
        return

    def span(a: int, b: int) -> set[int]:
        return set(range(a, b + 1))

    # W82 real run and cells
    res = run_gate(g82)
    cells: list[tuple[str, float, float, int]] = []

    def c82(
        label: str,
        sp: Spec,
        d: Mapping[int, float] = u,
        keep: Callable[[int], bool] | None = None,
        drop: set[int] | None = None,
        crash: bool = False,
    ) -> None:
        import wide49

        rr = build(mkt, daily, replace(sp, h=6 if crash else sp.h))
        k = keep or (lambda m: out.get(m) == 1)
        rr = {m: x for m, x in rr.items() if k(m) and m in lag_u and m not in (drop or set())}
        if crash:
            rr = wide49.crash_rows(rr, mkt, 6, -15.0)
        cells.append((label, *fit(rr, d, sp)))

    c82("1. Horizon 1 month (NW 0)", replace(SPEC82, h=1, lags=0))
    c82("2. Horizon 6 months (NW 6)", replace(SPEC82, h=6, lags=6))
    c82("3. No controls", replace(SPEC82, ctrl=()))
    c82(
        "4. Binary dose 1{U > 0} (Livermore's rule)",
        SPEC82,
        {m: float(x > 0) for m, x in u.items()},
    )
    c82("5a. Rows 1960-02 .. 1992-12", replace(SPEC82, last=mi(1992, 12)))
    c82("5b. Rows 1993-01 .. 2025-06", replace(SPEC82, first=mi(1993, 1)))
    c82("6. Post-sample rows 2017-01 .. 2025-06", replace(SPEC82, first=mi(2017, 1)))
    c82("7. All months (unconditional slope)", SPEC82, keep=lambda m: True)
    c82("8. Trend-positive months only", SPEC82, keep=lambda m: out.get(m) == 0)
    c82("9. Today's revised series as the dose (L = m)", SPEC82, latest_dose(ur_lat, gap12))
    c82("10. Without rows 2008-01 .. 2009-12", SPEC82, drop=span(mi(2008, 1), mi(2009, 12)))
    c82("11. Without rows 2020-01 .. 2020-12", SPEC82, drop=span(mi(2020, 1), mi(2020, 12)))
    c82(
        "12. Crash cell (pp of a 15% fall within 6 months; predicted b > 0)",
        replace(SPEC82, lags=6),
        crash=True,
    )
    p_ip, _, _ = asknown_dose(
        ip,
        mi(1949, 1),
        LAST_DOSE,
        lambda r, ll: -x if (x := gap12(r, ll, log=True)) is not None else None,
    )
    c82(
        "13. Production form: minus the gap of 100 ln G.17 IP.B50001.S to its 12-month mean",
        SPEC82,
        p_ip,
    )
    rep82 = "not run (the gate failed)"
    if res["pass"]:
        p_old, _, _ = asknown_dose(
            ip,
            mi(1927, 1),
            mi(1960, 1),
            lambda r, ll: -x if (x := gap12(r, ll, log=True)) is not None else None,
        )
        sp = replace(SPEC82, first=R82_ROWS[0], last=R82_ROWS[1])
        rr = subset(build(mkt, daily, sp), lambda m: out.get(m) == 1 and m in p_old)
        rep82 = "R82 " + replicate(rr, p_old, sp, SEED82)
    t82 = report(g82, res, cells, "% over three months", rep82)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "serial-test-exit.md").write_text(t82)
    print(t82)

    # W83 real run and cells
    res3 = run_gate(g83)
    cells3: list[tuple[str, float, float, int]] = []

    def c83(
        label: str,
        sp: Spec,
        d: Mapping[int, float] = g,
        drop: set[int] | None = None,
        log: bool = True,
        ret: bool = False,
    ) -> None:
        rr = build(mkt, daily, sp) if ret else build_var(mkt, daily, sp, log=log)
        rr = {m: x for m, x in rr.items() if m in d and m not in (drop or set())}
        cells3.append((label, *fit(rr, d, sp)))

    c83("1. Horizon 1 month (NW 0)", replace(SPEC83, h=1, lags=0))
    c83("2. Horizon 6 months (NW 6)", replace(SPEC83, h=6, lags=6))
    c83("3. No rv12", replace(SPEC83, ctrl=("rv", "c12", "c1")))
    c83("4. No controls", replace(SPEC83, ctrl=()))
    c83("5a. Rows 1940-07 .. 1982-12", replace(SPEC83, last=mi(1982, 12)))
    c83("5b. Rows 1983-01 .. 2025-06", replace(SPEC83, first=mi(1983, 1)))
    c83("6. Post-sample rows 2011-01 .. 2025-06", replace(SPEC83, first=mi(2011, 1)))
    c83("7. Today's revised series as the dose (L = m)", SPEC83, latest_dose(ip_lat, growth12))
    c83("8. Without rows 2008-01 .. 2009-12", SPEC83, drop=span(mi(2008, 1), mi(2009, 12)))
    c83("9. Without rows 2020-01 .. 2020-12", SPEC83, drop=span(mi(2020, 1), mi(2020, 12)))
    c83(
        "10. W82's unemployment gap U as the dose (1960 on; predicted b > 0)",
        replace(SPEC83, first=W82_ROWS[0]),
        {m: x for m, x in u.items() if m in lag_u},
    )
    c83("11. Level outcome RV (sum of squares, not log)", SPEC83, log=False)
    c83(
        "12. Return cell: Mkt-RF m+2 .. m+4 on G, controls c12, c1, rv (descriptive)",
        replace(SPEC83, ctrl=("c12", "c1", "rv")),
        ret=True,
    )
    rep83 = "not run (the gate failed)"
    if res3["pass"]:
        sp = replace(SPEC83, first=R83_ROWS[0], last=R83_ROWS[1])
        rr = subset(build_var(mkt, daily, sp), lambda m: m in g)
        rep83 = "R83 " + replicate(rr, g, sp, SEED83)
    t83 = report(g83, res3, cells3, "ln-variance units", rep83)
    (RESULTS / "slow-variance-load.md").write_text(t83)
    print(t83)


if __name__ == "__main__":
    main()
