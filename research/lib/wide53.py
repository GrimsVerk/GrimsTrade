"""Lane wide-53, gates W86 `vol-seller-load` and W87 `basis-load` (card pushed before any
number: research/cards/wide-53.md).

W86: SPY log return from the first bar >= T+7 to the first bar >= T+35 on V(T) = leveraged
funds' (long - short) / open interest in US equity implied-volatility index (P10 a) futures (CFTC
TFF, report date T); controls rv4,
rv52, c4, c52; NW 4 over weeks. Predicted b > 0 (more net short, lower return).

W87: ln realised variance of daily TLT log returns over the same window on B(T) = leveraged
funds' net short / open interest summed over the Treasury note and bond futures; same controls;
NW 4. Predicted b > 0 (wide-52's M3).

The price and window helpers follow wide-52's code (`origin/wide-52:research/lib/wide52.py`,
PR #349, not yet on main), copied here so this file runs from main.

    DRY=1 uv run python -I research/lib/wide53.py   # counts, acf, rho_k, regime lines, screens
    uv run python -I research/lib/wide53.py         # the one real run -> results/
"""

from __future__ import annotations

import bisect
import csv
import io
import json
import math
import os
import sys
import zipfile
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from snaps import IV_INDEX  # noqa: E402

sys.path.insert(0, str(HERE.parents[1] / "src"))

import snaps  # noqa: E402
from wide11_events import dropped, report_date  # noqa: E402
from wide27 import null_stats  # noqa: E402
from wide28 import Spec, fit  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
LAST_DAY = date(2025, 10, 31)  # train cut
YAHOO = snaps.YAHOO_1D_PIN
TFF_DIR = "cftc/tff"
COT_DIR = "cftc/legacy"
IV = "1170E1"
CORE = ("042601", "044601", "043602", "020601")  # 2y, 5y, 10y, bond
ULTRA = ("020604", "043607")  # ultra bond (2010-03), ultra 10y (2016-03)
TEN = "043602"
N_SURR = 40
SEED86, SEED87 = 5386, 5387
SHIFTS = tuple(range(27, 106, 2))
W86_FIRST, W86_LAST = date(2008, 9, 2), date(2025, 9, 23)
W87_FIRST, W87_LAST = date(2008, 6, 17), date(2025, 9, 23)
R87_FIRST, R87_LAST = date(1994, 1, 4), date(2006, 5, 30)
CTRL = ("rv4", "rv52", "c4", "c52")
SPEC = Spec(h=4, lags=4, ctrl=CTRL, first=0, last=10**9)
Rows = dict[int, tuple[float, dict[str, float]]]
Pos = dict[str, float]  # one market's report: long/short per group and OI


def wk(d: date) -> int:
    """Week index, constant from Saturday to Friday."""
    return (d.toordinal() - 6) // 7


def wk_day(i: int) -> date:
    """The Friday of week index i."""
    return date.fromordinal(7 * i + 12)


# --- prices (as wide-52) ---


@dataclass(frozen=True)
class Px:
    days: list[date]
    c: list[float]

    def idx_ge(self, d: date) -> int | None:
        i = bisect.bisect_left(self.days, d)
        return i if i < len(self.days) else None

    def idx_le(self, d: date) -> int | None:
        i = bisect.bisect_right(self.days, d) - 1
        return i if i >= 0 else None

    def rets(self, i0: int, i1: int) -> list[float]:
        """Log returns of bars i0+1 .. i1 (each against the bar before)."""
        return [math.log(self.c[i] / self.c[i - 1]) for i in range(i0 + 1, i1 + 1)]

    def diffs(self, i0: int, i1: int) -> list[float]:
        """Level changes of bars i0+1 .. i1 (for yields)."""
        return [self.c[i] - self.c[i - 1] for i in range(i0 + 1, i1 + 1)]


def parse_yahoo(obj: Mapping, adj: bool, last: date = LAST_DAY) -> Px:
    r = obj["chart"]["result"][0]
    ts = r["timestamp"]
    cl = r["indicators"]["adjclose"][0]["adjclose"] if adj else r["indicators"]["quote"][0]["close"]
    days, c = [], []
    for t, x in zip(ts, cl, strict=True):
        d = datetime.fromtimestamp(t, tz=UTC).date()
        if x is None or x <= 0 or d > last or (days and d <= days[-1]):
            continue
        days.append(d)
        c.append(float(x))
    return Px(days, c)


def parse_p8(obj: Mapping, last: date = LAST_DAY) -> Px:
    days, c = [], []
    for o in obj["observations"]:
        d = date.fromisoformat(o["date"])
        if d > last or o["value"] in (".", ""):
            continue
        days.append(d)
        c.append(float(o["value"]))
    return Px(days, c)


def parse_p10(text: str, last: date = LAST_DAY) -> Px:
    days, c = [], []
    for row in csv.DictReader(io.StringIO(text)):
        d = datetime.strptime(row["DATE"], "%m/%d/%Y").date()
        if d <= last and (not days or d > days[-1]):
            days.append(d)
            c.append(float(row["CLOSE"]))
    return Px(days, c)


def ln_ss(xs: Sequence[float], down: bool = False) -> float | None:
    ss = sum(x * x for x in xs if (x < 0 or not down))
    return math.log(ss) if ss > 0 else None


def ctrl_at(px: Px, t: date, level: bool = False) -> dict[str, float] | None:
    """rv4, rv52 (ln summed squared changes over (T-28, T] and (T-364, T]); c4, c52 (log
    return, or level change if `level`)."""
    i = px.idx_le(t)
    i4, i52 = px.idx_le(t - timedelta(days=28)), px.idx_le(t - timedelta(days=364))
    if i is None or i4 is None or i52 is None or i52 < 1:
        return None
    step = px.diffs if level else px.rets
    v4, v52 = ln_ss(step(i4, i)), ln_ss(step(i52, i))
    if v4 is None or v52 is None:
        return None
    if level:
        c4, c52 = px.c[i] - px.c[i4], px.c[i] - px.c[i52]
    else:
        c4, c52 = math.log(px.c[i] / px.c[i4]), math.log(px.c[i] / px.c[i52])
    return {"rv4": v4, "rv52": v52, "c4": c4, "c52": c52}


def window(px: Px, t: date, start: int, end: int, level: bool = False) -> list[float] | None:
    """Changes from the first bar >= T+start to the first bar >= T+end; None if the exit bar
    is later than T+end+7 or the window is empty."""
    a, b = px.idx_ge(t + timedelta(days=start)), px.idx_ge(t + timedelta(days=end))
    if a is None or b is None or b <= a or px.days[b] > t + timedelta(days=end + 7):
        return None
    return px.diffs(a, b) if level else px.rets(a, b)


def outcome(r: Sequence[float], kind: str) -> float | None:
    if kind == "lnrv":
        return ln_ss(r)
    if kind == "rv":
        return sum(x * x for x in r)
    if kind == "down":
        return ln_ss(r, down=True)
    return float(sum(r))  # "ret"


def rows_for(
    pxs: Sequence[Px],
    when: Mapping[int, date],
    first: date,
    last: date,
    end: int = 35,
    kind: str = "ret",
    ctrl_px: Px | None = None,
    level: bool = False,
    extra: Callable[[date], dict[str, float] | None] | None = None,
) -> Rows:
    """Week of T -> (outcome, controls). With several price series the outcome is their mean
    (each over its own window); controls come from `ctrl_px` (default the first series)."""
    out: Rows = {}
    cp = ctrl_px or pxs[0]
    for w, t in sorted(when.items()):
        if t < first or t > last:
            continue
        c = ctrl_at(cp, t, level)
        if c is None:
            continue
        if extra is not None:
            e = extra(t)
            if e is None:
                continue
            c = {**c, **e}
        ys = []
        for px in pxs:
            r = window(px, t, 7, end, level)
            y = outcome(r, kind) if r is not None else None
            if y is None:
                break
            ys.append(y)
        if len(ys) == len(pxs):
            out[w] = (float(np.mean(ys)), c)
    return out


# --- COT ---


def tff_date(s: str) -> date:
    s = s.strip().split(" ")[0]
    for f in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            pass
    raise ValueError(s)


def _f(row: Mapping[str, str], k: str) -> float:
    return float((row.get(k) or "0").replace(",", "").strip() or 0)


TFF_COLS = {
    "lev_l": "Lev_Money_Positions_Long_All",
    "lev_s": "Lev_Money_Positions_Short_All",
    "dea_l": "Dealer_Positions_Long_All",
    "dea_s": "Dealer_Positions_Short_All",
    "oi": "Open_Interest_All",
}


def parse_tff(
    rows: Iterable[Mapping[str, str]], codes: Sequence[str], last: date = LAST_DAY
) -> dict[str, dict[date, Pos]]:
    """TFF rows -> {code: {report date: positions}}; shutdown and late dates skipped; later
    rows win."""
    out: dict[str, dict[date, Pos]] = {c: {} for c in codes}
    for raw in rows:
        row = {k.strip(): v for k, v in raw.items() if k}
        code = row.get("CFTC_Contract_Market_Code", "").strip()
        if code not in out:
            continue
        d = tff_date(row["Report_Date_as_YYYY-MM-DD"])
        if d > last or dropped(d):
            continue
        out[code][d] = {k: _f(row, col) for k, col in TFF_COLS.items()}
    return out


def parse_legacy(
    rows: Iterable[Mapping[str, str]], codes: Sequence[str], last: date
) -> dict[str, dict[date, Pos]]:
    """Legacy COT rows -> {code: {report date: {lev_l, lev_s, oi}}} with non-commercials in
    the leveraged slots (R87's proxy)."""
    out: dict[str, dict[date, Pos]] = {c: {} for c in codes}
    for raw in rows:
        row = {k.strip(): v for k, v in raw.items() if k}
        code = row.get("CFTC Contract Market Code", "").strip()
        if code not in out:
            continue
        d = report_date(row["As of Date in Form YYMMDD"])
        if d > last or dropped(d):
            continue
        out[code][d] = {
            "lev_l": _f(row, "Noncommercial Positions-Long (All)"),
            "lev_s": _f(row, "Noncommercial Positions-Short (All)"),
            "oi": _f(row, "Open Interest (All)"),
        }
    return out


def net_share(
    pos: Mapping[str, Mapping[date, Pos]],
    core: Sequence[str],
    optional: Sequence[str] = (),
    group: str = "lev",
    sign: float = 1.0,
) -> tuple[dict[int, float], dict[int, date]]:
    """Week of T -> sign x sum(group long - short) / sum(OI) over the core contracts (all must
    report on T) and any optional contract that reports on T; the last report of a week wins."""
    dates = sorted(set.intersection(*(set(pos[c]) for c in core)))
    d_out: dict[int, float] = {}
    when: dict[int, date] = {}
    for d in dates:
        net = oi = 0.0
        for c in (*core, *optional):
            p = pos.get(c, {}).get(d)
            if p is None:
                continue
            net += p[f"{group}_l"] - p[f"{group}_s"]
            oi += p["oi"]
        if oi > 0:
            d_out[wk(d)], when[wk(d)] = sign * net / oi, d
    return d_out, when


# --- statistics (as wide-52) ---


def pos_rank(t: float, others: Sequence[float]) -> int:
    """Rank of t among the others, 1 = most positive."""
    return 1 + sum(1 for x in others if not math.isnan(x) and x > t)


def passes_pos(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    ok = b > 0 and t >= 2 and r_shift <= 2
    return ok and (r_surr is None or r_surr <= 2)


def acf1_of(d: Mapping[int, float]) -> float:
    ks = [k for k in sorted(d) if k - 1 in d]
    return float(np.corrcoef([d[k] for k in ks], [d[k - 1] for k in ks])[0, 1])


def rho_k(d: Mapping[int, float], rows: Iterable[int], k: int) -> float:
    a = np.array([(d[m], d[m - k]) for m in rows if m in d and m - k in d])
    return float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])


def end_gap(d: Mapping[int, float]) -> float:
    v = np.array([d[k] for k in sorted(d)])
    return float(abs(v[-1] - v[0]) / v.std(ddof=1))


@dataclass
class Gate:
    gid: str
    name: str
    rows: Rows
    dose: dict[int, float]
    seed: int
    head: list[str]
    shifts: tuple[int, ...] = SHIFTS


def regime_lines(g: Gate, cuts: Sequence[date]) -> list[str]:  # pragma: no cover
    import gatenull6 as g6

    ms = [m for m in sorted(g.rows) if m in g.dose]
    dates = [wk_day(m) for m in ms]
    x = [g.dose[m] for m in ms]
    y = [g.rows[m][0] for m in ms]
    out = []
    for i, cut in enumerate(cuts):
        rf = g6.regime_flag(dates, x, y, 1, cut=cut)
        line = g6.dry_run_line(g.gid, rf, 1)
        line = line.replace("post-2008", f"from-{cut}").replace(str(g6.CUT), str(cut))
        out.append(f"regime, cut {cut}{'' if i == 0 else ' (shown)'}: {line}")
    return out


def screen_line(label: str, lev: Sequence[float]) -> str:  # pragma: no cover
    import smoothscreen1 as sc

    s = sc.screen(lev, "yield")
    cls, fl = sc.classify(s)
    return (
        f"smoothing screen ({label}): n {s.n}, acf1 {s.acf1.rho:+.2f}, acf2 {s.acf2.rho:+.2f}, "
        f"VR(6) {s.vr[6][0]:.2f}, zero share {s.zero:.2f}, class {cls} ({' '.join(fl) or '-'})"
    )


def dose_head(g: Gate, cuts: Sequence[date]) -> list[str]:  # pragma: no cover
    d = g.dose
    full = sorted(d)
    dv = np.array([d[m] for m in full])
    acf = acf1_of(d)
    eg = end_gap(d)
    rows = sorted(g.rows)
    shift_ok = sum(all((m - k) in d for k in g.shifts) for m in rows)
    rd = np.array([d[m] for m in rows])
    gaps = int(sum(1 for a, b in zip(full, full[1:], strict=False) if b - a > 1))
    cv = {k: float(np.corrcoef(rd, [g.rows[m][1][k] for m in rows])[0, 1]) for k in ("c52", "rv4")}
    rk = {k: rho_k(d, rows, k) for k in g.shifts}
    return [
        f"dose {wk_day(full[0])} .. {wk_day(full[-1])}: {len(full)} weeks, gaps > 1 week {gaps}; "
        f"SD {dv.std(ddof=1):.4f}; on gate rows mean {rd.mean():+.4f}, SD {rd.std(ddof=1):.4f}",
        f"lag-1 acf {acf:.3f}; |end - start| / SD {eg:.2f}; surrogate family "
        f"{'iaaft' if eg > 1 else 'phase'}; gating {acf >= 0.8}",
        f"gate rows {len(rows)} ({wk_day(rows[0])} .. {wk_day(rows[-1])}); rows with all 40 "
        f"shifted doses defined {shift_ok}",
        f"corr(dose, c52) {cv['c52']:+.3f}, corr(dose, rv4) {cv['rv4']:+.3f} on gate rows",
        "rho_k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in rk.items()),
        *regime_lines(g, cuts),
    ]


def run_gate(g: Gate) -> dict[str, object]:  # pragma: no cover - needs the cache
    import gatenull2

    d = g.dose
    fam = "iaaft" if end_gap(d) > 1 else "phase"
    other = "phase" if fam == "iaaft" else "iaaft"
    gating = acf1_of(d) >= 0.8
    b, t, n = fit(g.rows, d, SPEC)
    ts_shift = [fit(g.rows, d, SPEC, k)[1] for k in g.shifts]
    ts_surr = [fit(g.rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(d, fam, N_SURR, g.seed)]
    ts_oth = [fit(g.rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(d, other, N_SURR, g.seed)]
    r_shift, r_surr, r_oth = pos_rank(t, ts_shift), pos_rank(t, ts_surr), pos_rank(t, ts_oth)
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
        "pass": passes_pos(b, t, r_shift, r_surr if gating else None),
        "sd": float(np.array([d[m] for m in g.rows if m in d]).std(ddof=1)),
    }


def replicate(rows: Rows, dose: Mapping[int, float], seed: int) -> str:  # pragma: no cover
    import gatenull2

    b, t, n = fit(rows, dose, SPEC)
    ts = [
        fit(rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(dict(dose), "iaaft", N_SURR, seed)
    ]
    r = pos_rank(t, ts)
    rs = pos_rank(t, [fit(rows, dose, SPEC, k)[1] for k in SHIFTS])
    ok = b > 0 and t >= 2 and r <= 2 and rs <= 2
    return (
        f"b {b:+.4f}, t {t:+.2f}, {n} rows, rank of t {rs} of 41 shifted, {r} of 41 IAAFT; "
        f"pass {ok}"
    )


def report(
    g: Gate, res: dict, cells: list[tuple[str, float, float, int]], unit: str, rep: str
) -> str:  # pragma: no cover
    ns, nu, no = null_stats(res["ts_shift"]), null_stats(res["ts_surr"]), null_stats(res["ts_oth"])
    lines = [
        f"# {g.gid} `{g.name}`: results",
        "",
        "Card: `research/cards/wide-53.md`. Code: `research/lib/wide53.py`. One real run. Inputs:",
        "desktop cache (CFTC TFF zips; Yahoo daily files cached 2026-11-12, read as cached, no new",
        "Yahoo request; US equity implied-volatility index (P10 a) history cached 2026-11-12), "
        "read to 2025-10-31.",
        "",
        *[f"- {h}" for h in g.head],
        f"- **Gate: b {res['b']:+.4f} {unit} per unit of the dose "
        f"({res['b'] * res['sd']:+.4f} per SD {res['sd']:.4f} on the gate rows), "
        f"NW t {res['t']:+.2f} (predicted b > 0), {res['n']} rows; "
        f"rank of t {res['r_shift']} of 41 (shifted), {res['r_surr']} of 41 ({res['fam']} "
        f"surrogates, gating: {res['gating']}). Pass: {res['pass']}.**",
        f"- Shown, not gating: rank of t among 40 `{res['other']}` surrogates: "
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
        + ", ".join(f"{k}: {x:+.2f}" for k, x in zip(g.shifts, res["ts_shift"], strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| Cell | b | t | rows |",
        "|---|---:|---:|---:|",
        *[f"| {lab} | {b:+.4f} | {tt:+.2f} | {n} |" for lab, b, tt, n in cells],
        "",
    ]
    return "\n".join(lines)


# --- cache and run ---


def load_tff(root: Path, codes: Sequence[str]) -> dict[str, dict[date, Pos]]:  # pragma: no cover
    out: dict[str, dict[date, Pos]] = {c: {} for c in codes}
    for zp in sorted((root / TFF_DIR).glob("*.zip")):
        with zipfile.ZipFile(zp) as z:
            for name in z.namelist():
                rd = csv.DictReader(io.TextIOWrapper(z.open(name), "latin-1"))
                for c, v in parse_tff(rd, codes).items():
                    out[c].update(v)
    return out


def load_legacy(root: Path, codes: Sequence[str], last: date) -> dict[str, dict[date, Pos]]:
    out: dict[str, dict[date, Pos]] = {c: {} for c in codes}  # pragma: no cover
    for zp in sorted((root / COT_DIR).glob("deacot*.zip")):  # pragma: no cover
        with zipfile.ZipFile(zp) as z:
            for name in z.namelist():
                rd = csv.DictReader(io.TextIOWrapper(z.open(name), "latin-1"))
                for c, v in parse_legacy(rd, codes, last).items():
                    out[c].update(v)
    return out


def yahoo(root: Path, sym: str) -> Px:  # pragma: no cover
    return parse_yahoo(json.loads((root / YAHOO / f"{sym}.json").read_text()), adj=True)


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    pos = load_tff(root, (IV, *CORE, *ULTRA))
    spy, tlt = yahoo(root, "SPY"), yahoo(root, "TLT")

    # W86 inputs
    v86, when86 = net_share(pos, (IV,))
    dea86, _ = net_share(pos, (IV,), group="dea")
    rows86 = rows_for([spy], when86, W86_FIRST, W86_LAST)
    short_share = np.mean([v86[m] < 0 for m in rows86])
    vx = pos[IV]
    head86 = [
        f"TFF US equity implied-volatility index (P10 a) reports {len(vx)} ({min(vx)} .. "
        f"{max(vx)}); SPY bars {len(spy.days)} "
        f"({spy.days[0]} .. {spy.days[-1]})",
        f"share of gate rows with leveraged funds net short {short_share:.2f}",
        screen_line(
            "US equity implied-volatility index (P10 a) futures lev net / OI, weekly, first "
            "differences",
            [v86[m] for m in sorted(v86)],
        ),
    ]
    g86 = Gate("W86", "vol-seller-load", rows86, v86, SEED86, head86)
    g86.head += dose_head(g86, (date(2017, 1, 1), date(2009, 1, 1)))

    # W87 inputs
    b87, when87 = net_share(pos, CORE, ULTRA, sign=-1.0)
    rows87 = rows_for([tlt], when87, W87_FIRST, W87_LAST, kind="lnrv")
    head87 = [
        "TFF Treasury reports: "
        + ", ".join(f"{c} {len(pos[c])} ({min(pos[c])} ..)" for c in (*CORE, *ULTRA)),
        f"TLT bars {len(tlt.days)} ({tlt.days[0]} .. {tlt.days[-1]}); share of gate rows with "
        f"B > 0 (net short) {np.mean([b87[m] > 0 for m in rows87]):.2f}",
        screen_line(
            "Treasury lev net short / OI, weekly, first differences", [b87[m] for m in sorted(b87)]
        ),
    ]
    g87 = Gate("W87", "basis-load", rows87, b87, SEED87, head87)
    g87.head += dose_head(g87, (date(2017, 1, 1), date(2009, 1, 1)))

    text = "\n".join(["## W86", *g86.head, "", "## W87", *g87.head])
    print(text)
    if DRY:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "wide-53-dry.md").write_text(
            "# wide-53 dry run (W86, W87): no outcome statistic\n\n" + text + "\n"
        )
        return

    # W86 real run and cells
    res = run_gate(g86)
    cells: list[tuple[str, float, float, int]] = []
    iv_px = parse_p10((root / snaps.p10_index(IV_INDEX)).read_text())

    def lniv(t: date) -> dict[str, float] | None:
        i = iv_px.idx_le(t)
        return None if i is None else {"lniv": math.log(iv_px.c[i])}

    def c86(
        label: str,
        sp: Spec = SPEC,
        d: Mapping[int, float] = v86,
        end: int = 35,
        kind: str = "ret",
        first: date = W86_FIRST,
        last: date = W86_LAST,
        drop: Callable[[date], bool] | None = None,
        pxs: Sequence[Px] = (spy,),
        extra: Callable[[date], dict[str, float] | None] | None = None,
    ) -> None:
        rr = rows_for(pxs, when86, first, last, end, kind, ctrl_px=pxs[0], extra=extra)
        if drop:
            rr = {m: x for m, x in rr.items() if not drop(when86[m])}
        cells.append((label, *fit(rr, d, sp)))

    c86("1. Horizon 1 week (bars T+7 .. T+14; NW 0)", replace(SPEC, lags=0), end=14)
    c86("2. Horizon 13 weeks (NW 12)", replace(SPEC, lags=12), end=98, last=date(2025, 7, 22))
    c86("3. No rv52", replace(SPEC, ctrl=("rv4", "c4", "c52")))
    c86("4. No controls", replace(SPEC, ctrl=()))
    c86("5. Dealers' net / OI as the dose (predicted b < 0)", d=dea86)
    c86("6a. Rows 2008-09 .. 2017-03", last=date(2017, 3, 31))
    c86("6b. Rows 2017-04 .. 2025-09", first=date(2017, 4, 1))
    c86(
        "7a. Without rows 2017-12 .. 2018-03",
        drop=lambda d: date(2017, 12, 1) <= d <= date(2018, 3, 31),
    )
    c86(
        "7b. Without rows 2020-01 .. 2020-04",
        drop=lambda d: date(2020, 1, 1) <= d <= date(2020, 4, 30),
    )
    c86(
        "8. ln US equity implied-volatility index (P10 a) added as a control",
        replace(SPEC, ctrl=(*CTRL, "lniv")),
        extra=lniv,
    )
    c86("9. Variance cell: ln RV of SPY (predicted b < 0)", kind="lnrv")
    c86("10. QQQ return in place of SPY", pxs=(yahoo(root, "QQQ"),))
    rep86 = "not run (the gate failed)"
    if res["pass"]:
        oth = [yahoo(root, s) for s in ("IWM", "EFA", "EEM")]
        r86 = rows_for(oth, when86, W86_FIRST, W86_LAST, ctrl_px=spy)
        rep86 = "R86 (mean of IWM, EFA, EEM; controls of SPY) " + replicate(r86, v86, SEED86)
    t86 = report(g86, res, cells, "log return", rep86)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "vol-seller-load.md").write_text(t86)
    print(t86)

    # W87 real run and cells
    res7 = run_gate(g87)
    cells7: list[tuple[str, float, float, int]] = []
    ten, _ = net_share(pos, (TEN,), sign=-1.0)

    def c87(
        label: str,
        sp: Spec = SPEC,
        d: Mapping[int, float] = b87,
        end: int = 35,
        kind: str = "lnrv",
        first: date = W87_FIRST,
        last: date = W87_LAST,
        drop: Callable[[date], bool] | None = None,
    ) -> None:
        rr = rows_for([tlt], when87, first, last, end, kind)
        if drop:
            rr = {m: x for m, x in rr.items() if not drop(when87[m])}
        cells7.append((label, *fit(rr, d, sp)))

    c87("1. Horizon 1 week (bars T+7 .. T+14; NW 0)", replace(SPEC, lags=0), end=14)
    c87("2. Horizon 13 weeks (NW 12)", replace(SPEC, lags=12), end=98, last=date(2025, 7, 22))
    c87("3. No rv52", replace(SPEC, ctrl=("rv4", "c4", "c52")))
    c87("4. No controls", replace(SPEC, ctrl=()))
    c87("5. 10-year note only as the dose", d=ten)
    c87("6a. Rows 2008-06 .. 2017-01", last=date(2017, 1, 31))
    c87("6b. Rows 2017-02 .. 2025-09", first=date(2017, 2, 1))
    c87(
        "7. Without rows 2020-01 .. 2020-04",
        drop=lambda d: date(2020, 1, 1) <= d <= date(2020, 4, 30),
    )
    c87("8. Level outcome RV (not log)", kind="rv")
    c87("9. Downside cell: ln sum of squared negative daily returns", kind="down")
    c87(
        "10. Return cell: ln(exit / entry), controls c4, c52, rv4",
        replace(SPEC, ctrl=("c4", "c52", "rv4")),
        kind="ret",
    )
    rep87 = "not run (the gate failed)"
    if res7["pass"]:
        leg = load_legacy(root, CORE, R87_LAST)
        r_dose, r_when = net_share(leg, CORE, sign=-1.0)
        dgs = parse_p8(
            json.loads(snaps.p8_guard(root / snaps.P8_UST10Y_PIN, reader="wide53").read_text())
        )
        r_rows = rows_for([dgs], r_when, R87_FIRST, R87_LAST, kind="lnrv", level=True)
        rep87 = "R87 (legacy NC net short, H.15 RIFLGFCY10_N.B changes, 1994-2006) " + replicate(
            r_rows, r_dose, SEED87
        )
    t87 = report(g87, res7, cells7, "ln-variance units", rep87)
    (RESULTS / "basis-load.md").write_text(t87)
    print(t87)


if __name__ == "__main__":  # pragma: no cover
    main()
