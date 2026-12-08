"""Lane wide-52, gates W84 `leverage-load` and W85 `crowding-load` (card pushed before any
number: research/cards/wide-52.md).

W84: ln realised variance of daily BTC log returns over the 28 days after Friday f on F(f) = the
mean Binance BTCUSDT funding rate over the 28 days to f (annualised); controls rv4, rv52, c4,
c52; NW 4 over weeks. Predicted b > 0.

W85: ln realised variance of daily GLD log returns from the first bar >= T + 7 to the first bar
>= T + 35 on C(T) = |non-commercial long - short| / open interest in COMEX gold futures (CFTC
legacy COT, report date T); same controls; NW 4. Predicted b > 0.

    DRY=1 uv run python -I research/lib/wide52.py   # counts, acf, rho_k, regime lines, screens
    uv run python -I research/lib/wide52.py         # the one real run -> results/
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
sys.path.insert(0, str(HERE.parents[1] / "src"))

import snaps  # noqa: E402
from wide11_events import dropped, report_date  # noqa: E402
from wide27 import null_stats  # noqa: E402
from wide28 import Spec, fit  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
LAST_DAY = date(2025, 10, 31)  # train cut
YAHOO = snaps.YAHOO_1D_PIN
FUND_DIR = "binance/futures/um/monthly/fundingRate"
COT_DIR = "cftc/legacy"
GOLD, YEN = "088691", "097741"
N_SURR = 40
SEED84, SEED85 = 5284, 5285
SHIFTS84 = tuple(range(9, 49))
SHIFTS85 = tuple(range(27, 106, 2))
W84_FIRST, W84_LAST = date(2021, 1, 1), date(2025, 10, 3)
DOSE84_FIRST = date(2020, 1, 31)
W85_FIRST, W85_LAST = date(2005, 11, 22), date(2025, 9, 23)
CTRL = ("rv4", "rv52", "c4", "c52")
SPEC = Spec(h=4, lags=4, ctrl=CTRL, first=0, last=10**9)
Rows = dict[int, tuple[float, dict[str, float]]]


def wk(d: date) -> int:
    """Week index, constant from Saturday to Friday."""
    return (d.toordinal() - 6) // 7


def wk_day(i: int) -> date:
    """The Friday of week index i."""
    return date.fromordinal(7 * i + 12)


# --- prices ---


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


def ln_ss(xs: Sequence[float], down: bool = False) -> float | None:
    ss = sum(x * x for x in xs if (x < 0 or not down))
    return math.log(ss) if ss > 0 else None


def skew(xs: Sequence[float]) -> float | None:
    a = np.asarray(xs, dtype=float)
    if len(a) < 10 or a.std() == 0:
        return None
    return float(((a - a.mean()) ** 3).mean() / a.std() ** 3)


# --- W84: coins, calendar days ---


def daily_map(px: Px) -> dict[date, float]:
    return dict(zip(px.days, px.c, strict=True))


def coin_window(cl: Mapping[date, float], f: date, a: int, b: int) -> list[float] | None:
    """Daily log returns of days f+a .. f+b (each day against the day before); None if a day
    is missing."""
    out = []
    for j in range(a, b + 1):
        d0, d1 = f + timedelta(days=j - 1), f + timedelta(days=j)
        if d0 not in cl or d1 not in cl:
            return None
        out.append(math.log(cl[d1] / cl[d0]))
    return out


def coin_ctrl(cl: Mapping[date, float], f: date) -> dict[str, float] | None:
    r4, r52 = coin_window(cl, f, -27, 0), coin_window(cl, f, -363, 0)
    back4, back52 = f - timedelta(days=28), f - timedelta(days=364)
    if r4 is None or r52 is None or back4 not in cl or back52 not in cl:
        return None
    v4, v52 = ln_ss(r4), ln_ss(r52)
    if v4 is None or v52 is None:
        return None
    return {
        "rv4": v4,
        "rv52": v52,
        "c4": math.log(cl[f] / cl[back4]),
        "c52": math.log(cl[f] / cl[back52]),
    }


def coin_rows(
    cl: Mapping[date, float],
    first: date,
    last: date,
    days: int = 28,
    kind: str = "lnrv",
) -> Rows:
    """Friday f -> (outcome over days f+1 .. f+days, controls). kind: lnrv, rv, down, ret."""
    out: Rows = {}
    f = first
    while f <= last:
        c = coin_ctrl(cl, f)
        r = coin_window(cl, f, 1, days)
        if c is not None and r is not None:
            y: float | None
            if kind == "lnrv":
                y = ln_ss(r)
            elif kind == "rv":
                y = sum(x * x for x in r)
            elif kind == "down":
                y = ln_ss(r, down=True)
            else:
                y = float(sum(r))
            if y is not None:
                out[wk(f)] = (y, c)
        f += timedelta(days=7)
    return out


def parse_funding(text: str) -> list[tuple[int, float]]:
    """Binance monthly funding CSV -> [(calc_time ms, rate)]."""
    out = []
    for row in csv.DictReader(io.StringIO(text)):
        out.append((int(row["calc_time"]), float(row["last_funding_rate"])))
    return out


def funding_dose(
    pays: Sequence[tuple[int, float]], first: date, last: date, absval: bool = False
) -> tuple[dict[int, float], dict[int, int]]:
    """Friday f -> mean rate x 1095 over payments with calc_time in (f - 28 d, f + 1 d) UTC
    (00:00 at both ends), and the number of payments in each window."""
    ps = sorted(pays)
    ts = [p[0] for p in ps]
    out: dict[int, float] = {}
    cnt: dict[int, int] = {}
    f = first
    while f <= last:
        f0 = datetime(f.year, f.month, f.day, tzinfo=UTC)
        lo = int((f0 - timedelta(days=28)).timestamp() * 1000)
        hi = int((f0 + timedelta(days=1)).timestamp() * 1000)
        i, j = bisect.bisect_right(ts, lo), bisect.bisect_left(ts, hi)
        xs = [abs(ps[k][1]) if absval else ps[k][1] for k in range(i, j)]
        if xs:
            out[wk(f)] = 1095.0 * float(np.mean(xs))
            cnt[wk(f)] = len(xs)
        f += timedelta(days=7)
    return out, cnt


# --- W85: COT and GLD, trading days ---


def parse_cot(rows: Iterable[Mapping[str, str]], code: str, last: date) -> dict[date, tuple]:
    """Legacy COT rows -> {report date: (NC long, NC short, OI)}; shutdown and late dates
    skipped; later rows win."""
    out: dict[date, tuple] = {}
    for raw in rows:
        row = {k.strip(): v for k, v in raw.items() if k}
        if row.get("CFTC Contract Market Code", "").strip() != code:
            continue
        d = report_date(row["As of Date in Form YYMMDD"])
        if d > last or dropped(d):
            continue

        out[d] = tuple(
            float(row[k].replace(",", "").strip() or 0)
            for k in (
                "Noncommercial Positions-Long (All)",
                "Noncommercial Positions-Short (All)",
                "Open Interest (All)",
            )
        )
    return out


def cot_doses(
    cot: Mapping[date, tuple],
) -> tuple[dict[int, float], dict[int, float], dict[int, date]]:
    """Week of T -> |net| / OI, net / OI, and T (the last report of a week wins)."""
    a: dict[int, float] = {}
    s: dict[int, float] = {}
    when: dict[int, date] = {}
    for d in sorted(cot):
        lg, sh, oi = cot[d]
        if oi <= 0:
            continue
        a[wk(d)], s[wk(d)], when[wk(d)] = abs(lg - sh) / oi, (lg - sh) / oi, d
    return a, s, when


def gld_ctrl(px: Px, t: date) -> dict[str, float] | None:
    i = px.idx_le(t)
    i4, i52 = px.idx_le(t - timedelta(days=28)), px.idx_le(t - timedelta(days=364))
    if i is None or i4 is None or i52 is None or i52 < 1:
        return None
    v4, v52 = ln_ss(px.rets(i4, i)), ln_ss(px.rets(i52, i))
    if v4 is None or v52 is None:
        return None
    return {
        "rv4": v4,
        "rv52": v52,
        "c4": math.log(px.c[i] / px.c[i4]),
        "c52": math.log(px.c[i] / px.c[i52]),
    }


def gld_window(px: Px, t: date, start: int, end: int) -> list[float] | None:
    """Returns from the first bar >= T+start to the first bar >= T+end; None if the exit bar
    is later than T+end+7 or the window is empty."""
    a, b = px.idx_ge(t + timedelta(days=start)), px.idx_ge(t + timedelta(days=end))
    if a is None or b is None or b <= a or px.days[b] > t + timedelta(days=end + 7):
        return None
    return px.rets(a, b)


def gld_rows(
    px: Px,
    when: Mapping[int, date],
    first: date,
    last: date,
    end: int = 35,
    kind: str = "lnrv",
) -> Rows:
    out: Rows = {}
    for w, t in sorted(when.items()):
        if t < first or t > last:
            continue
        c = gld_ctrl(px, t)
        r = gld_window(px, t, 7, end)
        if c is None or r is None:
            continue
        y: float | None
        if kind == "lnrv":
            y = ln_ss(r)
        elif kind == "rv":
            y = sum(x * x for x in r)
        elif kind == "down":
            y = ln_ss(r, down=True)
        elif kind == "skew":
            y = skew(r)
            i, i52 = px.idx_le(t), px.idx_le(t - timedelta(days=364))
            sp = skew(px.rets(i52, i)) if i is not None and i52 is not None else None
            if sp is None:
                continue
            c = {**c, "sk52": sp}
        else:
            y = float(sum(r))
        if y is not None:
            out[w] = (y, c)
    return out


# --- statistics ---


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
    shifts: tuple[int, ...]
    seed: int
    head: list[str]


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


def report(
    g: Gate, res: dict, cells: list[tuple[str, float, float, int]], unit: str, rep: str
) -> str:  # pragma: no cover
    ns, nu, no = null_stats(res["ts_shift"]), null_stats(res["ts_surr"]), null_stats(res["ts_oth"])
    lines = [
        f"# {g.gid} `{g.name}`: results",
        "",
        "Card: `research/cards/wide-52.md`. Code: `research/lib/wide52.py`. One real run. Inputs:",
        "desktop cache (Yahoo daily files cached 2026-11-12, Binance funding files, CFTC legacy",
        "COT zips), read to 2025-10-31.",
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


def replicate(rows: Rows, dose: Mapping[int, float], seed: int, shifts: Sequence[int] = ()) -> str:
    import gatenull2  # pragma: no cover

    b, t, n = fit(rows, dose, SPEC)
    ts = [
        fit(rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(dict(dose), "iaaft", N_SURR, seed)
    ]
    r = pos_rank(t, ts)
    ok = b > 0 and t >= 2 and r <= 2
    extra = ""
    if shifts:
        rs = pos_rank(t, [fit(rows, dose, SPEC, k)[1] for k in shifts])
        ok = ok and rs <= 2
        extra = f", rank of t {rs} of 41 shifted"
    return f"b {b:+.4f}, t {t:+.2f}, {n} rows, rank of t {r} of 41 IAAFT{extra}; pass {ok}"


# --- cache and run ---


def load_funding(root: Path, sym: str) -> list[tuple[int, float]]:  # pragma: no cover
    pays: list[tuple[int, float]] = []
    for zp in sorted((root / FUND_DIR / sym).glob(f"{sym}-fundingRate-*.zip")):
        ym = zp.stem.split("-fundingRate-")[1]
        if ym > "2025-10":
            continue
        with zipfile.ZipFile(zp) as z:
            pays += parse_funding(z.read(z.namelist()[0]).decode())
    return pays


def load_cot(root: Path, code: str) -> dict[date, tuple]:  # pragma: no cover
    out: dict[date, tuple] = {}
    for zp in sorted((root / COT_DIR).glob("deacot*.zip")):
        with zipfile.ZipFile(zp) as z:
            for name in z.namelist():
                rd = csv.DictReader(io.TextIOWrapper(z.open(name), "latin-1"))
                out.update(parse_cot(rd, code, LAST_DAY))
    return out


def yahoo(root: Path, sym: str, adj: bool) -> Px:  # pragma: no cover
    return parse_yahoo(json.loads((root / YAHOO / f"{sym}.json").read_text()), adj)


def _day(ms: int) -> date:
    return datetime.fromtimestamp(ms / 1000, tz=UTC).date()


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()

    # W84 inputs
    pays = load_funding(root, "BTCUSDT")
    btc = daily_map(yahoo(root, "BTC-USD", adj=False))
    f84, cnt84 = funding_dose(pays, DOSE84_FIRST, W84_LAST)
    rows84 = coin_rows(btc, W84_FIRST, W84_LAST)
    rates = [p[1] for p in sorted(pays)]
    top = max(f84, key=lambda k: f84[k])
    head84 = [
        f"funding payments read {len(pays)} ({_day(min(p[0] for p in pays))} .. "
        f"{_day(max(p[0] for p in pays))}); payments per 28-day window min "
        f"{min(cnt84.values())}, max {max(cnt84.values())}",
        f"share of payments at the 0.01% default rate {np.mean(np.isclose(rates, 0.0001)):.2f}; "
        f"share negative {np.mean(np.array(rates) < 0):.2f}; largest F {f84[top]:+.3f} "
        f"(annual rate) in the window to {wk_day(top)}",
        screen_line("BTCUSDT 8-hourly funding rate, first differences", rates),
    ]
    g84 = Gate("W84", "leverage-load", rows84, f84, SHIFTS84, SEED84, head84)
    g84.head += dose_head(g84, (date(2023, 1, 1), date(2009, 1, 1)))

    # W85 inputs
    cot = load_cot(root, GOLD)
    c85, s85, when = cot_doses(cot)
    gld = yahoo(root, "GLD", adj=True)
    rows85 = gld_rows(gld, when, W85_FIRST, W85_LAST)
    full = sorted(c85)
    nonweekly = sum(1 for a, b in zip(full, full[1:], strict=False) if b - a > 1)
    longs = np.mean([s85[m] > 0 for m in rows85])
    head85 = [
        f"COT gold reports {len(cot)} ({min(cot)} .. {max(cot)}); weekly gaps > 1 week in the "
        f"full dose series {nonweekly} (pre-1992 twice-monthly reports and shutdown windows)",
        f"GLD bars {len(gld.days)} ({gld.days[0]} .. {gld.days[-1]}); share of gate rows with "
        f"non-commercials net long {longs:.2f}",
        screen_line("gold |NC net| / OI, weekly, first differences", [c85[m] for m in full]),
    ]
    g85 = Gate("W85", "crowding-load", rows85, c85, SHIFTS85, SEED85, head85)
    g85.head += dose_head(g85, (date(2009, 1, 1), date(2016, 1, 1)))

    text = "\n".join(["## W84", *g84.head, "", "## W85", *g85.head])
    print(text)
    if DRY:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "wide-52-dry.md").write_text(
            "# wide-52 dry run (W84, W85): no outcome statistic\n\n" + text + "\n"
        )
        return

    # W84 real run and cells
    res = run_gate(g84)
    cells: list[tuple[str, float, float, int]] = []

    def c84(
        label: str,
        sp: Spec = SPEC,
        d: Mapping[int, float] = f84,
        days: int = 28,
        kind: str = "lnrv",
        first: date = W84_FIRST,
        last: date = W84_LAST,
        drop: Callable[[date], bool] | None = None,
    ) -> None:
        rr = coin_rows(btc, first, min(last, LAST_DAY - timedelta(days=days)), days, kind)
        if drop:
            rr = {m: x for m, x in rr.items() if not drop(wk_day(m))}
        cells.append((label, *fit(rr, d, sp)))

    c84("1. Horizon 1 week (NW 0)", replace(SPEC, lags=0), days=7)
    c84("2. Horizon 13 weeks (NW 12)", replace(SPEC, lags=12), days=91)
    c84("3. No rv52", replace(SPEC, ctrl=("rv4", "c4", "c52")))
    c84("4. No controls", replace(SPEC, ctrl=()))
    f84abs, _ = funding_dose(pays, DOSE84_FIRST, W84_LAST, absval=True)
    c84("5. Mean absolute funding as the dose", d=f84abs)
    c84("6a. Rows 2021-01 .. 2023-06", last=date(2023, 6, 30))
    c84("6b. Rows 2023-07 .. 2025-10", first=date(2023, 7, 7))
    c84(
        "7. Without rows 2022-04 .. 2022-12",
        drop=lambda d: date(2022, 4, 1) <= d <= date(2022, 12, 31),
    )
    c84("8. Level outcome RV (not log)", kind="rv")
    c84("9. Downside cell: ln sum of squared negative daily returns", kind="down")
    c84(
        "10. Return cell: ln(close f+28 / close f), controls c4, c52, rv4 (log return)",
        replace(SPEC, ctrl=("c4", "c52", "rv4")),
        kind="ret",
    )
    rep84 = "not run (the gate failed)"
    if res["pass"]:
        eth = daily_map(yahoo(root, "ETH-USD", adj=False))
        fe, _ = funding_dose(load_funding(root, "ETHUSDT"), DOSE84_FIRST, W84_LAST)
        rep84 = "R84 (ETH) " + replicate(coin_rows(eth, W84_FIRST, W84_LAST), fe, SEED84)
    t84 = report(g84, res, cells, "ln-variance units", rep84)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "leverage-load.md").write_text(t84)
    print(t84)

    # W85 real run and cells
    res5 = run_gate(g85)
    cells5: list[tuple[str, float, float, int]] = []

    def c85c(
        label: str,
        sp: Spec = SPEC,
        d: Mapping[int, float] = c85,
        end: int = 35,
        kind: str = "lnrv",
        first: date = W85_FIRST,
        last: date = W85_LAST,
        drop: Callable[[date], bool] | None = None,
    ) -> None:
        rr = gld_rows(gld, when, first, last, end, kind)
        if drop:
            rr = {m: x for m, x in rr.items() if not drop(when[m])}
        cells5.append((label, *fit(rr, d, sp)))

    c85c("1. Horizon 1 week (bars T+7 .. T+14; NW 0)", replace(SPEC, lags=0), end=14)
    c85c("2. Horizon 13 weeks (NW 12)", replace(SPEC, lags=12), end=98, last=date(2025, 7, 22))
    c85c("3. No rv52", replace(SPEC, ctrl=("rv4", "c4", "c52")))
    c85c("4. No controls", replace(SPEC, ctrl=()))
    c85c("5. Signed net / OI as the dose", d=s85)
    c85c("6a. Rows 2005-11 .. 2015-09", last=date(2015, 9, 30))
    c85c("6b. Rows 2015-10 .. 2025-09", first=date(2015, 10, 1))
    c85c(
        "7a. Without rows 2008-07 .. 2009-03",
        drop=lambda d: date(2008, 7, 1) <= d <= date(2009, 3, 31),
    )
    c85c(
        "7b. Without rows 2013-03 .. 2013-07",
        drop=lambda d: date(2013, 3, 1) <= d <= date(2013, 7, 31),
    )
    c85c("8. Level outcome RV (not log)", kind="rv")
    c85c("9. Downside cell: ln sum of squared negative daily returns", kind="down")
    c85c(
        "10. Return cell: ln(exit / entry), controls c4, c52, rv4",
        replace(SPEC, ctrl=("c4", "c52", "rv4")),
        kind="ret",
    )
    c85c(
        "11. Skewness cell (13 weeks, signed net as dose; predicted b < 0; controls c4, c52, sk52;"
        " NW 12)",
        replace(SPEC, lags=12, ctrl=("c4", "c52", "sk52")),
        d=s85,
        end=91,
        kind="skew",
        last=date(2025, 7, 22),
    )
    rep85 = "not run (the gate failed)"
    if res5["pass"]:
        rep85 = "R85 not run here: it needs P8 H.10 RXI_N.B.JA (fetch after a pass, as carded)"
    t85 = report(g85, res5, cells5, "ln-variance units", rep85)
    (RESULTS / "crowding-load.md").write_text(t85)
    print(t85)


if __name__ == "__main__":  # pragma: no cover
    main()
