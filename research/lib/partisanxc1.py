# ruff: noqa: E501
"""Lane partisan-xc-1: gate PX1, cabinet left share and later country stock returns across
18 developed markets, 1976-2022 (card: research/cards/partisan-xc-1.md, pushed before any
number of the test).

Claim (Pastor and Veronesi 2020; Santa-Clara and Valkanov 2003 for the US): expected returns
are higher while the left governs, so a country's cabinet left share at the end of month m
predicts HIGHER dollar returns of its market over m+1..m+12, relative to the other markets in
the same months (month fixed effects) and to its own average (country fixed effects). Kill-only.

Only cached files are read; no network. Inputs (open):
  <cache>/wide-25/parlgov/2026-11-25/view_cabinet.csv   (ParlGov, Doring and Manow; CC0 per
      the project's Dataverse release terms; development version cached by wide-25)
  <cache>/data-long-4/french/2026-11-24/F-F_International_Countries[_Wout_Div].zip  (K. French)
The cached files are untrusted downloads: run with `python -I`.

    uv run python -I research/lib/partisanxc1.py dose     # dose-only counts (no return read)
    DRY=1 uv run python -I research/lib/partisanxc1.py    # dry run: rows, coverage, no fit
    uv run python -I research/lib/partisanxc1.py          # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import math
import os
import sys
import zipfile
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import gatepower as gp  # noqa: E402
from snaps import DATA_LONG4_FRENCH_PIN  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
PARLGOV = "wide-25/parlgov/2026-11-25/view_cabinet.csv"

# every country of French's international file that ParlGov covers (HKG, SGP, MYS: not covered)
COUNTRIES = {
    "AUS": "Austrlia.Dat", "AUT": "Austria.Dat", "BEL": "Belgium.Dat", "CAN": "Canada.Dat",
    "CHE": "Swtzrlnd.Dat", "DEU": "Germany.Dat", "DNK": "Denmark.Dat", "ESP": "Spain.Dat",
    "FIN": "Finland.Dat", "FRA": "France.Dat", "GBR": "UK.Dat", "IRL": "Ireland.Dat",
    "ITA": "Italy.Dat", "JPN": "Japan.Dat", "NLD": "Nethrlnd.Dat", "NOR": "Norway.Dat",
    "NZL": "NewZland.Dat", "SWE": "Sweden.Dat",
}  # fmt: skip
DOLLAR, LOCAL = 0, 1  # monthly blocks of the French country files

LEFT_CUT = 5.0  # ParlGov left_right (0 left .. 10 right): a party is "left" below 5
K = 12
LAGS = 12
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, s months
N_S = 1000
SEED = 2612
SIGN = 1


def mi(y: int, m: int) -> int:
    """Month index y * 12 + m - 1."""
    return y * 12 + m - 1


def ym(k: int) -> str:
    return f"{k // 12}-{k % 12 + 1:02d}"


FIRST_ROW = mi(1976, 1)  # first dose month (the past-12-month control needs 1975)
DOSE_END = mi(2022, 12)  # last dose month (ParlGov's development version: 2023 may be incomplete)
LAST = mi(2025, 10)  # last return month read
HALF = mi(2000, 1)
SURVEY = mi(1983, 1)  # before the first expert survey behind ParlGov's positions (shown cell)


# --- ParlGov ---


@dataclass(frozen=True)
class Party:
    seats: float
    lr: float | None
    pm: bool


@dataclass
class Cab:
    cid: str
    country: str
    start: date
    caretaker: bool
    parties: list[Party] = field(default_factory=list)


def parse_cabs(rows: Iterable[Mapping[str, str]]) -> dict[str, Cab]:
    """One Cab per `cabinet_id` (the file has one row per party in parliament); the parties
    are the rows with cabinet_party == 1."""
    out: dict[str, Cab] = {}
    for r in rows:
        cid = r["cabinet_id"]
        if not r["start_date"]:
            continue
        if cid not in out:
            out[cid] = Cab(
                cid=cid,
                country=r["country_name_short"],
                start=date.fromisoformat(r["start_date"]),
                caretaker=r["caretaker"] == "1",
            )
        if r["cabinet_party"] == "1":
            lr = float(r["left_right"]) if r["left_right"] else None
            seats = float(r["seats"]) if r["seats"] else 0.0
            out[cid].parties.append(Party(seats, lr, r["prime_minister"] == "1"))
    return out


def left_share(c: Cab) -> float | None:
    """Seats of cabinet parties with left_right < 5 over seats of cabinet parties with a
    position; None if the cabinet has no seats or parties without a position hold more than
    half of its seats."""
    tot = sum(p.seats for p in c.parties)
    known = [p for p in c.parties if p.lr is not None]
    tk = sum(p.seats for p in known)
    if tot <= 0 or tk <= 0 or tk < 0.5 * tot:
        return None
    return sum(p.seats for p in known if p.lr < LEFT_CUT) / tk  # type: ignore[operator]


def position(c: Cab) -> float | None:
    """Seat-weighted mean of (10 - left_right) / 10 over cabinet parties with a position
    (1 = far left, 0 = far right); same None rule as left_share."""
    tot = sum(p.seats for p in c.parties)
    known = [p for p in c.parties if p.lr is not None]
    tk = sum(p.seats for p in known)
    if tot <= 0 or tk <= 0 or tk < 0.5 * tot:
        return None
    return sum(p.seats * (10.0 - p.lr) / 10.0 for p in known) / tk  # type: ignore[operator]


def pm_left(c: Cab) -> float | None:
    """1 if the prime minister's party has left_right < 5, 0 if >= 5, None if unknown."""
    pms = [p for p in c.parties if p.pm and p.lr is not None]
    if len(pms) != 1:
        return None
    return 1.0 if pms[0].lr < LEFT_CUT else 0.0  # type: ignore[operator]


Mon = dict[int, float]


def monthly(
    cabs: Mapping[str, Cab], country: str, fn: Callable[[Cab], float | None], end: int = DOSE_END
) -> Mon:
    """{m: fn(cabinet in office at the end of month m)} from the country's first cabinet start
    to `end`: the cabinet with the latest start in or before month m (ties: later start date,
    then cabinet id). Months whose cabinet gives None are left out. No later information is
    used: the start date and the party list are public on the start day."""
    cs = sorted(
        (c for c in cabs.values() if c.country == country), key=lambda c: (c.start, int(c.cid))
    )
    out: Mon = {}
    if not cs:
        return out
    j = -1
    for m in range(mi(cs[0].start.year, cs[0].start.month), end + 1):
        while j + 1 < len(cs) and mi(cs[j + 1].start.year, cs[j + 1].start.month) <= m:
            j += 1
        v = fn(cs[j])
        if v is not None:
            out[m] = v
    return out


def cab_sequence(
    cabs: Mapping[str, Cab], country: str, fn: Callable[[Cab], float | None], lo: int, hi: int
) -> list[tuple[int, float | None]]:
    """(start month, fn) of the country's cabinets that start in lo..hi, in order."""
    cs = sorted(
        (c for c in cabs.values() if c.country == country), key=lambda c: (c.start, int(c.cid))
    )
    return [
        (mi(c.start.year, c.start.month), fn(c))
        for c in cs
        if lo <= mi(c.start.year, c.start.month) <= hi
    ]


def regime_counts(d: Mon, lo: int, hi: int) -> tuple[int, int]:
    """(number of month-to-month changes of the dose, number of crossings of 0.5: a change of
    the side holding most cabinet seats) over months lo..hi present in d."""
    ch = cross = 0
    prev = None
    for m in range(lo, hi + 1):
        if m not in d:
            continue
        v = d[m]
        if prev is not None:
            if v != prev:
                ch += 1
            if (v > 0.5) != (prev > 0.5):
                cross += 1
        prev = v
    return ch, cross


# --- French country files ---


def parse_block(text: str, block: int, last: int = LAST) -> Mon:
    """{month index: return in %} from the `block`-th monthly block (0-based) of a French
    country file, column 1 (`Mkt`); values <= -99 are missing; months after `last` dropped."""
    out: Mon = {}
    n = -1
    inside = False
    for line in text.splitlines():
        p = line.split()
        is_month = bool(p) and len(p[0]) == 6 and p[0].isdigit()
        if is_month and not inside:
            n += 1
            inside = True
        elif not is_month:
            inside = False
        if is_month and n == block:
            k = mi(int(p[0][:4]), int(p[0][4:]))
            v = float(p[1])
            if v > -99.0 and k <= last:
                out[k] = v
        if n > block:
            break
    return out


def fwd_mean(r: Mon, m: int, k: int) -> float | None:
    """(1/k) x sum of r over m+1 .. m+k, None unless all present."""
    v = [r.get(m + j) for j in range(1, k + 1)]
    if any(x is None for x in v):
        return None
    return sum(v) / k  # type: ignore[arg-type]


def controls_at(m: int, rw: Mon, rx: Mon) -> dict[str, float] | None:
    """Known at the end of m: r12 = sum of the dollar return over m-11..m; r1 = its value at
    m; dp = sum over m-11..m of (with-dividend minus without-dividend dollar return)."""
    need = [rw.get(m - j) for j in range(12)] + [rx.get(m - j) for j in range(12)]
    if any(x is None for x in need):
        return None
    return {
        "r12": sum(rw[m - j] for j in range(12)),
        "r1": rw[m],
        "dp": sum(rw[m - j] - rx[m - j] for j in range(12)),
    }


CTRL = ("r12", "r1", "dp")
Row = tuple[str, int, float, float, dict[str, float]]  # country, month, y, dose, controls


def make_rows(
    doses: Mapping[str, Mon],
    rets: Mapping[str, Mon],
    ctrls: Mapping[str, Mapping[int, dict[str, float]]],
    k: int = K,
    lo: int = FIRST_ROW,
    hi: int = DOSE_END,
    last: int = LAST,
    shift: int = 0,
    countries: Sequence[str] = tuple(COUNTRIES),
) -> list[Row]:
    """Rows (i, m), lo <= m <= hi, m + k <= last: dose(m - shift), outcome and controls at m
    all present."""
    out: list[Row] = []
    for cc in countries:
        d, r, cm = doses.get(cc, {}), rets.get(cc, {}), ctrls.get(cc, {})
        for m in range(lo, min(hi, last - k) + 1):
            dv = d.get(m - shift)
            c = cm.get(m)
            if dv is None or c is None:
                continue
            y = fwd_mean(r, m, k)
            if y is None:
                continue
            out.append((cc, m, y, dv, c))
    return out


# --- fit ---


def _group_mean(x: np.ndarray, g: np.ndarray, n: int) -> np.ndarray:
    s = np.zeros((n, x.shape[1]))
    np.add.at(s, g, x)
    c = np.bincount(g, minlength=n).astype(float)
    return (s / np.maximum(c, 1.0)[:, None])[g]


def demean_fe(
    x: np.ndarray, groups: Sequence[np.ndarray], tol: float = 1e-11, it: int = 5000
) -> np.ndarray:
    """Residuals of the columns of x on the dummies of every group array (alternating
    projections; one group array = plain within-group demeaning)."""
    x = np.asarray(x, dtype=float).copy()
    if x.ndim == 1:
        x = x[:, None]
    gs = [np.unique(g, return_inverse=True)[1] for g in groups]
    ns = [int(g.max()) + 1 for g in gs]
    for _ in range(it):
        old = x.copy()
        for g, n in zip(gs, ns, strict=True):
            x -= _group_mean(x, g, n)
        if len(gs) == 1 or np.abs(x - old).max() < tol:
            break
    return x


@dataclass(frozen=True)
class Fit:
    b: float
    t: float
    n: int
    months: int


def design(
    rows: Sequence[Row], ctrl: Sequence[str]
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(y, dose, controls (n, p), month) arrays; countries as integer codes in column order."""
    y = np.array([r[2] for r in rows])
    d = np.array([r[3] for r in rows])
    c = np.array([[r[4][k] for k in ctrl] for r in rows]).reshape(len(rows), len(ctrl))
    m = np.array([r[1] for r in rows])
    return y, d, c, m


def fit(
    rows: Sequence[Row],
    ctrl: Sequence[str] = CTRL,
    fe: str = "both",
    lags: int = LAGS,
) -> Fit:
    """Pooled OLS of y on the dose and controls with fixed effects `fe` ("both": country and
    month; "country"; "month"; "none": a constant), Driscoll-Kraay t by month with `lags`
    Bartlett lags. b in % a month per unit of dose."""
    if not rows:
        return Fit(math.nan, math.nan, 0, 0)
    y, d, c, m = design(rows, ctrl)
    ci = np.unique([r[0] for r in rows], return_inverse=True)[1]
    groups = {"both": [ci, m], "country": [ci], "month": [m], "none": []}[fe]
    z = np.column_stack([y, d, c])
    if groups:
        z = demean_fe(z, groups)
        x = z[:, 1:]
    else:
        x = np.column_stack([z[:, 1:], np.ones(len(rows))])
    b, t = gp.dk_fit(x, z[:, 0], m, lags, 0)
    return Fit(b, t, len(rows), len(set(m.tolist())))


def fit_many(
    rows: Sequence[Row], doses: np.ndarray, ctrl: Sequence[str] = CTRL, lags: int = LAGS
) -> np.ndarray:
    """DK t of each column of `doses` (n, s) swapped in for the dose, two-way FE, same rows."""
    y, _, c, m = design(rows, ctrl)
    ci = np.unique([r[0] for r in rows], return_inverse=True)[1]
    yc = demean_fe(np.column_stack([y, c]), [ci, m])
    dd = demean_fe(doses, [ci, m])
    out = np.empty(doses.shape[1])
    for j in range(doses.shape[1]):
        out[j] = gp.dk_fit(np.column_stack([dd[:, j], yc[:, 1:]]), yc[:, 0], m, lags, 0)[1]
    return out


def surrogate_doses(rows: Sequence[Row], s: int, seed: int = SEED) -> np.ndarray:
    """(n, s) shared-phase surrogates of the dose on the rows (paneldksize1.shared_phase: one
    random phase per frequency common to all countries, rank-remapped to each country's own
    values), built on the grid of the rows' months x countries."""
    import paneldksize1 as pk

    cs = sorted({r[0] for r in rows})
    ms = [r[1] for r in rows]
    lo, hi = min(ms), max(ms)
    grid = np.zeros((hi - lo + 1, len(cs)))
    mask = np.zeros_like(grid, dtype=bool)
    idx = [(r[1] - lo, cs.index(r[0])) for r in rows]
    for (g, j), r in zip(idx, rows, strict=True):
        grid[g, j] = r[3]
        mask[g, j] = True
    sp = pk.shared_phase(np.random.default_rng(seed), grid, mask, s, demeaned=False)
    return np.array([sp[g, j, :] for g, j in idx])


def rank_high(true: float, others: Sequence[float]) -> int:
    """Rank of `true` among itself and `others`, most positive = 1."""
    return 1 + sum(1 for o in others if o > true)


# --- run ---


def cache() -> Path:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root as cr

    return Path(cr())


def load_cabs() -> dict[str, Cab]:  # pragma: no cover - needs the cache
    text = (cache() / PARLGOV).read_text(encoding="utf-8")
    return parse_cabs(csv.DictReader(io.StringIO(text)))


def load_rets() -> dict[str, dict[str, Mon]]:  # pragma: no cover - needs the cache
    fr = cache() / DATA_LONG4_FRENCH_PIN
    zw = zipfile.ZipFile(fr / "F-F_International_Countries.zip")
    zo = zipfile.ZipFile(fr / "F-F_International_Countries_Wout_Div.zip")
    out: dict[str, dict[str, Mon]] = {"usd": {}, "loc": {}, "usdx": {}}
    for cc, f in COUNTRIES.items():
        tw = zw.read(f).decode("latin-1")
        out["usd"][cc] = parse_block(tw, DOLLAR)
        out["loc"][cc] = parse_block(tw, LOCAL)
        out["usdx"][cc] = parse_block(zo.read(f).decode("latin-1"), DOLLAR)
    return out


def dose_report(cabs: Mapping[str, Cab]) -> str:  # pragma: no cover - needs the cache
    """Dose-only counts for the card (no return is read)."""
    lines = [
        "country | first cabinet | cabinets started 1976-2022 | dose months 1976-2022 | dose changes | majority-side switches | PM-side switches | months left share > 0.5"
    ]
    tot = [0, 0, 0, 0, 0]
    for cc in COUNTRIES:
        d = monthly(cabs, cc, left_share)
        p = monthly(cabs, cc, pm_left)
        seq = cab_sequence(cabs, cc, left_share, FIRST_ROW, DOSE_END)
        dm = {m: v for m, v in d.items() if m >= FIRST_ROW}
        ch, cr = regime_counts(dm, FIRST_ROW, DOSE_END)
        _, pc = regime_counts({m: v for m, v in p.items() if m >= FIRST_ROW}, FIRST_ROW, DOSE_END)
        first = min(c.start for c in cabs.values() if c.country == cc)
        nl = sum(1 for v in dm.values() if v > 0.5)
        lines.append(f"{cc} | {first} | {len(seq)} | {len(dm)} | {ch} | {cr} | {pc} | {nl}")
        for i, v in enumerate((len(seq), len(dm), ch, cr, pc)):
            tot[i] += v
    lines.append(f"total | | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} | {tot[4]} |")
    nn = sum(
        1
        for c in cabs.values()
        if c.country in COUNTRIES
        and FIRST_ROW <= mi(c.start.year, c.start.month) <= DOSE_END
        and left_share(c) is None
    )
    lines.append(f"cabinets 1976-2022 in the 18 countries with no defined left share: {nn}")
    return "\n".join(lines)


def participation(rows: Sequence[Row]) -> float:
    """Participation ratio of the two-way-demeaned outcome across countries, on the months
    where every country of the rows has a row: (sum eig)^2 / sum eig^2 of the correlation."""
    cs = sorted({r[0] for r in rows})
    by: dict[int, dict[str, float]] = {}
    y, _, _, m = design(rows, ())
    ci = np.unique([r[0] for r in rows], return_inverse=True)[1]
    e = demean_fe(y, [ci, m])[:, 0]
    for r, v in zip(rows, e, strict=True):
        by.setdefault(r[1], {})[r[0]] = float(v)
    full = [[d[c] for c in cs] for d in by.values() if len(d) == len(cs)]
    if len(full) < 24:
        return math.nan
    ev = np.linalg.eigvalsh(np.corrcoef(np.array(full).T))
    return float(ev.sum() ** 2 / (ev**2).sum())


def line(name: str, f: Fit) -> str:
    return f"| {name} | {fmt(f.b, 3)} | {fmt(12 * f.b, 2)} | {fmt(f.t)} | {f.n} | {f.months} |"


def fmt(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


def run(cabs: Mapping[str, Cab]) -> str:  # pragma: no cover - needs the cache
    rets = load_rets()
    usd, loc, usdx = rets["usd"], rets["loc"], rets["usdx"]
    ctrls = {
        cc: {m: c for m in usd[cc] if (c := controls_at(m, usd[cc], usdx[cc])) is not None}
        for cc in COUNTRIES
    }
    L = {cc: monthly(cabs, cc, left_share) for cc in COUNTRIES}
    P = {cc: monthly(cabs, cc, position) for cc in COUNTRIES}
    PM = {cc: monthly(cabs, cc, pm_left) for cc in COUNTRIES}
    rows = make_rows(L, usd, ctrls)
    keys = {(r[0], r[1]) for r in rows}
    out = [f"# PX1 results (partisan-xc-1), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    out.append(
        f"Primary rows: {len(rows)} country-months, {len({r[1] for r in rows})} months, "
        f"{len({r[0] for r in rows})} countries, dose months {ym(min(r[1] for r in rows))} .. {ym(max(r[1] for r in rows))}."
    )
    per = {cc: sum(1 for r in rows if r[0] == cc) for cc in COUNTRIES}
    out.append("Rows per country: " + ", ".join(f"{c} {n}" for c, n in per.items()) + ".")
    out.append(
        f"Participation ratio of the two-way-demeaned 12-month outcome (balanced months): {participation(rows):.2f} of {len(per)}."
    )
    d = np.array([r[3] for r in rows])
    out.append(
        f"Dose on the rows: mean {d.mean():.3f}, SD {d.std():.3f}, share of rows with L > 0.5 {np.mean(d > 0.5):.3f}."
    )
    if DRY:
        return "\n".join(out)
    prim = fit(rows)
    out += [
        "",
        "## Primary",
        "",
        "| cell | b (% a month per unit L) | b x 12 (% a year) | DK t | rows | months |",
        "|---|---:|---:|---:|---:|---:|",
        line("PX1 primary (two-way FE, r12 r1 dp, DK 12)", prim),
    ]
    cal = []
    cal_n = []
    for s in SHIFTS:
        rs = [r for r in make_rows(L, usd, ctrls, shift=s) if (r[0], r[1]) in keys]
        f = fit(rs)
        cal.append(f.t)
        cal_n.append(f.n)
    rk = rank_high(prim.t, cal)
    sur = surrogate_doses(rows, N_S)
    ts = fit_many(rows, sur)
    q95 = float(np.quantile(ts, 0.95))
    qa = float(np.quantile(np.abs(ts), 0.95))
    pct = float(np.mean(ts >= prim.t))
    out += ["", "## Gate conditions", ""]
    c1, c2, c3 = prim.b > 0, prim.t >= 2, rk <= 2
    c4 = prim.t > q95 and abs(prim.t) > qa
    out.append(f"1. b > 0: {fmt(prim.b, 3)} -> {'yes' if c1 else 'NO'}")
    out.append(f"2. DK t >= 2: {fmt(prim.t)} -> {'yes' if c2 else 'NO'}")
    out.append(
        f"3. rank of t among 41 (40 earlier-dose calendars s = 25..103 odd, most positive = 1): {rk} -> {'yes' if c3 else 'NO'}"
    )
    out.append(
        f"4. shared-phase joint null (1,000 draws, seed {SEED}): share of draws with t >= true {pct:.3f}; null 95% quantile {q95:+.2f}, 95% |t| quantile {qa:.2f} -> {'yes' if c4 else 'NO'}"
    )
    ok = c1 and c2 and c3 and c4
    out.append("")
    out.append(f"**PX1: {'KILL-ONLY PASS' if ok else 'FAIL'}**")
    out += [
        "",
        f"Calendar t: median {np.median(cal):+.2f}, min {min(cal):+.2f}, max {max(cal):+.2f}; rows per calendar {min(cal_n)}..{max(cal_n)}.",
        f"Joint null t: median {np.median(ts):+.2f}, SD {np.std(ts):.2f}, 5% {np.quantile(ts, 0.05):+.2f}; P(|t| >= 2) {np.mean(np.abs(ts) >= 2):.3f}.",
    ]
    # shown cells
    out += [
        "",
        "## Shown cells (never gating)",
        "",
        "| cell | b (% a month per unit dose) | b x 12 | t | rows | months |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    out.append(line("1 no controls", fit(rows, ctrl=())))
    out.append(line("2 local-currency returns", fit(make_rows(L, loc, ctrls))))
    out.append(line("3 continuous position (10 - lr) / 10", fit(make_rows(P, usd, ctrls))))
    out.append(line("4 prime minister's party left (1/0)", fit(make_rows(PM, usd, ctrls))))
    for k, lg in ((1, 1), (6, 6), (24, 24)):
        out.append(line(f"5 k = {k} (DK {lg})", fit(make_rows(L, usd, ctrls, k=k), lags=lg)))
    out.append(line("6a dose months 1976-1999", fit([r for r in rows if r[1] < HALF])))
    out.append(line("6b dose months 2000-2022", fit([r for r in rows if r[1] >= HALF])))
    out.append(line("8 month effects only", fit(rows, fe="month")))
    out.append(line("9 dose months from 1983-01", fit([r for r in rows if r[1] >= SURVEY])))
    out.append(
        line(
            "10 without 2008-2009",
            fit([r for r in rows if not mi(2008, 1) <= r[1] <= mi(2009, 12)]),
        )
    )
    out += [
        "",
        "Cell 7, each country alone (NW t, 12 lags, constant, no controls):",
        "",
        "| country | b | t | rows |",
        "|---|---:|---:|---:|",
    ]
    npos = nvar = 0
    for cc in COUNTRIES:
        rc = [r for r in rows if r[0] == cc]
        if len({r[3] for r in rc}) < 2:
            out.append(f"| {cc} | no variation | | {len(rc)} |")
            continue
        f = fit(rc, ctrl=(), fe="none")
        nvar += 1
        npos += f.b > 0
        out.append(f"| {cc} | {fmt(f.b, 3)} | {fmt(f.t)} | {f.n} |")
    out.append(f"\nb > 0 in {npos} of {nvar} countries with variation.")
    return "\n".join(out)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cabs = load_cabs()
    if argv[:1] == ["dose"]:
        print(dose_report(cabs))
        return
    text = run(cabs)
    print(text)
    if not DRY:
        (RESULTS / "partisan-xc-1.md").write_text(text + "\n")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
