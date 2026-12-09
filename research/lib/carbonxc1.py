"""carbon-xc-1 step 1: as-known carbon-intensity dose from the WDI Database Archives.

Card: `research/cards/carbon-xc-1.md` (pushed before any number). Step 1 only: the dose side.
No return value is parsed anywhere in this file; from the JKP country file only `location`,
`date`, `freq`, `n_stocks` and whether `ret` is present are read (coverage).

Sources (World Bank API, `api.worldbank.org`; terms quoted in `turnover-xc-1-step1.md`):
WDI Database Archives (source 57), the last vintage of each calendar year, series
`EN.ATM.CO2E.KT`, `EN.GHG.CO2.MT.CE.AR5`, `NY.GDP.MKTP.KD`, `TX.VAL.FUEL.ZS.UN` in one request
per vintage. Raw JSON under `<cache>/carbon-xc-1/2026-12-09/api/` with a sha256 manifest line
per request; never committed. Prints statistics only.

    uv run python -I research/lib/p8audit.py research/lib/carbonxc1.py fetch
    uv run python -I research/lib/p8audit.py research/lib/carbonxc1.py step1
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import statistics as st
import sys
import time
import urllib.error
import urllib.request
import zipfile
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from turnoverxc1_fetch import cache_root  # noqa: E402

API = "https://api.worldbank.org/v2"
UA = "grimstrade-research/0.1"
GAP = 2.0
CO2_OLD, CO2_NEW, GDP, FUEL = (
    "EN.ATM.CO2E.KT",
    "EN.GHG.CO2.MT.CE.AR5",
    "NY.GDP.MKTP.KD",
    "TX.VAL.FUEL.ZS.UN",
)
SERIES = (CO2_OLD, CO2_NEW, GDP, FUEL)
PER_PAGE = 100000  # one page per vintage (the probe used 50000: two pages)
FIRST_T = 1985  # dose data years t >= 1985 (card)
LAST_R = 2024  # return years R <= 2024 (card)
STALE = 7  # R - t <= 7 (card)
MIN_OVERLAP = 10

# W29's recorded rows, for reference (results/gate-power.md; cards/wide-17.md)
W29_ROWS = 393
W29_GP2_NEFF = 22.0
W29_IR_AT_1PCT = 0.37
W29_RULEB = {0.0: 4.2, 0.5: 27.0, 1.0: 40.7, 2.0: 63.0, 4.0: 87.2}  # % at r (%)
W29_T319 = (26.5, 74.3)  # % at r 1% and 4%

# Series code -> market -> data year -> value, for one vintage
Vintage = dict[str, dict[str, dict[int, float]]]
Panel = dict[str, dict[int, float]]


def phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def z_bar(m: int) -> float:
    """One-sided z of p = 0.10 / m."""
    return st.NormalDist().inv_cdf(1.0 - 0.10 / m)


def power(ir: float, n_eff: float, z: float) -> float:
    """Analytic power (triage-2/3): Phi(IR sqrt(N_eff) / 1.08 - z)."""
    return phi(ir * math.sqrt(max(n_eff, 0.0)) / 1.08 - z)


# --- fetch ---


def api_dir() -> Path:
    d = cache_root() / "carbon-xc-1" / "2026-12-09" / "api"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _log(manifest: Path, url: str, path: Path, body: bytes, status: int) -> None:
    line = {
        "file": path.name,
        "url": url,
        "status": status,
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with manifest.open("a") as f:
        f.write(json.dumps(line) + "\n")


def get(url: str, path: Path, manifest: Path) -> Path:  # pragma: no cover - network
    """One polite request; cached files are never re-fetched; HTTP errors are saved too."""
    if path.exists():
        return path
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            body, status = r.read(), r.status
    except urllib.error.HTTPError as e:
        body, status = e.read(), e.code
    path.write_bytes(body)
    _log(manifest, url, path, body, status)
    time.sleep(GAP)
    return path


def annual_vintages(version_json: Path) -> list[str]:
    """The last archive vintage of each calendar year (ids YYYYMM)."""
    j = json.loads(version_json.read_text())
    ids = [v["id"] for v in j["source"][0]["concept"][0]["variable"]]
    last: dict[str, str] = {}
    for i in sorted(ids):
        last[i[:4]] = i
    return [last[y] for y in sorted(last)]


def vintage_url(v: str, page: int = 1) -> str:
    ser = ";".join(SERIES)
    return (
        f"{API}/sources/57/country/all/series/{ser}/version/{v}/time/all"
        f"?format=json&per_page={PER_PAGE}&page={page}"
    )


def fetch() -> None:  # pragma: no cover - network
    d = api_dir()
    man = d / "manifest.jsonl"
    get("https://api.worldbank.org/robots.txt", d.parent / "robots_api.worldbank.org.txt", man)
    versions = cache_root() / "turnover-xc-1" / "2026-12-09" / "api" / "src57_versions.json"
    for v in annual_vintages(versions):
        p = get(vintage_url(v), d / f"wda_{v}_q1.json", man)
        pages = _pages(p)
        for k in range(2, pages + 1):
            get(vintage_url(v, k), d / f"wda_{v}_q{k}.json", man)
        print(v, "pages", pages, flush=True)


def probe() -> None:  # pragma: no cover - network
    """Robots re-check and one vintage (the latest), to check the multi-series request."""
    d = api_dir()
    man = d / "manifest.jsonl"
    rb = get("https://api.worldbank.org/robots.txt", d.parent / "robots_api.worldbank.org.txt", man)
    print("robots bytes", rb.stat().st_size, "first line:", rb.read_bytes()[:120])
    p = get(vintage_url("202312"), d / "wda_202312_q1.json", man)
    j = json.loads(p.read_text())
    if isinstance(j, dict):
        print({k: j[k] for k in ("page", "pages", "per_page", "total") if k in j})
        print({s: len(m) for s, m in parse_vintage([j]).items()})
    else:
        print("not a dict:", str(j)[:300])


def _pages(p: Path) -> int:
    try:
        j = json.loads(p.read_text())
    except json.JSONDecodeError:
        return 0
    return int(j.get("pages", 1)) if isinstance(j, dict) else 0


# --- readers ---


def parse_vintage(docs: Iterable[Mapping[str, object]]) -> Vintage:
    """Archive JSON pages -> series -> market (ISO3) -> year -> value (nulls dropped)."""
    out: Vintage = defaultdict(lambda: defaultdict(dict))
    for j in docs:
        src = j.get("source") or {}
        data = src.get("data", []) if isinstance(src, dict) else src[0].get("data", [])  # type: ignore[union-attr,index]
        for r in data:
            if r.get("value") is None:
                continue
            v = {x["concept"]: x["id"] for x in r["variable"]}
            t = v.get("Time", "")
            if not t.startswith("YR"):
                continue
            out[v["Series"]][v["Country"]][int(t[2:])] = float(r["value"])
    return {s: dict(m) for s, m in out.items()}


def read_vintage(d: Path, v: str) -> Vintage:
    docs = []
    for p in sorted(d.glob(f"wda_{v}_q*.json")):
        try:
            j = json.loads(p.read_text())
        except json.JSONDecodeError:
            continue
        if isinstance(j, dict):
            docs.append(j)
    return parse_vintage(docs)


def jkp_years(root: Path) -> dict[str, set[int]]:
    """Market (ISO3) -> calendar years with all 12 months carrying a return and n_stocks >= 10.
    Reads presence only: the `ret` value is never parsed."""
    from snaps import DW3_JKP_PIN

    months: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    pin = root / DW3_JKP_PIN / "all_countries_mkt_monthly_vw_cap.zip"
    with zipfile.ZipFile(pin) as z, z.open(z.namelist()[0]) as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
            if row["freq"] != "monthly" or not row["ret"]:
                continue
            ns = row.get("n_stocks") or "0"
            if float(ns) < 10:
                continue
            months[row["location"].upper()][int(row["date"][:4])] += 1
    return {m: {y for y, n in ys.items() if n == 12} for m, ys in months.items()}


# --- dose ---


def intensity_change(vin: Vintage, m: str, t: int) -> float | None:
    """Delta ln(CO2 / GDP) from t-1 to t inside one vintage; legacy CO2 series first, the EDGAR
    series only if the legacy one lacks either year; never mixed."""
    gdp = vin.get(GDP, {}).get(m, {})
    for code in (CO2_OLD, CO2_NEW):
        co2 = vin.get(code, {}).get(m, {})
        vals = [co2.get(t), co2.get(t - 1), gdp.get(t), gdp.get(t - 1)]
        if all(x is not None and x > 0 for x in vals):
            c1, c0, g1, g0 = (float(x) for x in vals)  # type: ignore[arg-type]
            return (math.log(c1) - math.log(g1)) - (math.log(c0) - math.log(g0))
    return None


def growth(vin: Vintage, m: str, t: int) -> float | None:
    g = vin.get(GDP, {}).get(m, {})
    a, b = g.get(t), g.get(t - 1)
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    return math.log(a) - math.log(b)


def fuel_share(vin: Vintage, m: str, t: int) -> float | None:
    """Fuel exports share of data year t, else t-1 or t-2, in the same vintage (card)."""
    f = vin.get(FUEL, {}).get(m, {})
    for y in (t, t - 1, t - 2):
        if f.get(y) is not None:
            return f[y]
    return None


def first_publication(vints: Mapping[int, Vintage]) -> dict[tuple[str, int], int]:
    """(market, data year t) -> V: the first year-end vintage year holding the dose for t."""
    first: dict[tuple[str, int], int] = {}
    for vy in sorted(vints):
        vin = vints[vy]
        markets = set(vin.get(GDP, {}))
        for m in markets:
            for t in vin[GDP][m]:
                if (m, t) in first:
                    continue
                if intensity_change(vin, m, t) is not None:
                    first[(m, t)] = vy
    return first


@dataclass(frozen=True)
class Row:
    market: str
    r: int  # return year
    t: int  # dose data year
    v: int  # first-publication vintage year
    dose: float
    fuel: float | None
    g: float | None


def as_known_rows(vints: Mapping[int, Vintage], first: Mapping[tuple[str, int], int]) -> list[Row]:
    """One row per (market, R = V + 1), the latest data year t first published in V."""
    best: dict[tuple[str, int], tuple[str, int]] = {}
    for (m, t), vy in first.items():
        key = (m, vy + 1)
        if key not in best or t > best[key][1]:
            best[key] = (m, t)
    rows = []
    for (m, r), (_, t) in sorted(best.items()):
        vin = vints[r - 1]
        d = intensity_change(vin, m, t)
        assert d is not None
        rows.append(Row(m, r, t, r - 1, d, fuel_share(vin, m, t), growth(vin, m, t)))
    return rows


def gate_rows(rows: Iterable[Row], jkp: Mapping[str, set[int]]) -> list[Row]:
    """The card's filters: t >= 1985, R <= 2024, R - t <= 7, full JKP years R and R - 1, the
    fuel control present."""
    return [
        w
        for w in rows
        if w.t >= FIRST_T
        and w.r <= LAST_R
        and w.r - w.t <= STALE
        and w.r in jkp.get(w.market, set())
        and (w.r - 1) in jkp.get(w.market, set())
        and w.fuel is not None
    ]


def winsor(xs: list[float], lo: float = 0.01, hi: float = 0.99) -> list[float]:
    s = sorted(xs)
    n = len(s)
    a = s[max(0, math.floor(lo * (n - 1)))]
    b = s[min(n - 1, math.ceil(hi * (n - 1)))]
    return [min(max(x, a), b) for x in xs]


def to_panel(rows: Iterable[Row], value: str = "dose") -> Panel:
    out: Panel = defaultdict(dict)
    for w in rows:
        out[w.market][w.r] = getattr(w, value)
    return dict(out)


def pooled_acf1(d: Panel) -> float:
    """Pooled within-market lag-1 acf (consecutive return years only)."""
    num = den = 0.0
    for s in d.values():
        if len(s) < 3:
            continue
        mu = st.fmean(s.values())
        den += sum((v - mu) ** 2 for v in s.values())
        num += sum((s[y] - mu) * (s[y + 1] - mu) for y in s if y + 1 in s)
    return num / den if den else float("nan")


def mean_pair_corr(d: Panel, min_overlap: int = MIN_OVERLAP) -> tuple[float, int]:
    ms = sorted(d)
    cs: list[float] = []
    for i, a in enumerate(ms):
        for b in ms[i + 1 :]:
            ys = sorted(set(d[a]) & set(d[b]))
            if len(ys) < min_overlap:
                continue
            try:
                cs.append(st.correlation([d[a][y] for y in ys], [d[b][y] for y in ys]))
            except st.StatisticsError:
                continue
    return (st.fmean(cs) if cs else float("nan")), len(cs)


def n_eff(d: Panel) -> dict[str, float]:
    years = {y for s in d.values() for y in s}
    m = len(d)
    rows = sum(len(s) for s in d.values())
    c, pairs = mean_pair_corr(d)
    c_use = 0.0 if math.isnan(c) else max(c, 0.0)
    eff_m = m / (1 + (m - 1) * c_use)
    rho = pooled_acf1(d)
    cap = rows * (1 - rho) / (1 + rho) if rho > 0 else float(rows)
    raw = len(years) * eff_m
    return {
        "markets": m,
        "rows": rows,
        "years": len(years),
        "mean_pair_corr": c,
        "pairs": pairs,
        "eff_markets": eff_m,
        "acf1": rho,
        "years_x_eff": raw,
        "cap": cap,
        "n_eff": min(raw, cap),
    }


# --- W29 reference (not a condition after the lead's call) ---


def w29_reference(ir: float = 0.30, z: float | None = None) -> dict[str, float]:
    from investratexc1 import interp_power

    z = z_bar(150) if z is None else z
    r = 1.0 * (ir / W29_IR_AT_1PCT) ** 2  # r scales with IR squared
    grid = sorted(W29_RULEB)
    lo = max(g for g in grid if g <= r)
    hi = min(g for g in grid if g >= r)
    pb = (
        W29_RULEB[lo]
        if hi == lo
        else (W29_RULEB[lo] + (r - lo) / (hi - lo) * (W29_RULEB[hi] - W29_RULEB[lo]))
    )
    return {
        "analytic_years": power(ir, W29_ROWS / 12, z),
        "analytic_gp2_neff": power(ir, W29_GP2_NEFF, z),
        "r_at_ir": r,
        "gp2_rule_b": pb / 100,
        "gp2_t319": interp_power(W29_T319[0] / 100, W29_T319[1] / 100, W29_IR_AT_1PCT, ir),
    }


# --- step 1 report ---


def _fmt(r: Mapping[str, float]) -> str:
    return ", ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} {v}" for k, v in r.items())


def load_vintages() -> dict[int, Vintage]:  # pragma: no cover - needs the cache
    d = api_dir()
    vids = sorted({p.name.split("_")[1] for p in d.glob("wda_*_q1.json")})
    return {int(v[:4]): read_vintage(d, v) for v in vids}


def step1() -> None:  # pragma: no cover - needs the cache
    root = cache_root()
    vints = load_vintages()
    z151 = z_bar(151)
    print(f"bar: 0.10/151 = {0.10 / 151:.6f}, z {z151:.3f}")
    print("== vintages (year-end): series present, economies with a value, data years")
    for vy, vin in vints.items():
        parts = []
        for s in SERIES:
            ms = vin.get(s, {})
            ys = sorted({y for x in ms.values() for y in x})
            span = f"{ys[0]}-{ys[-1]}" if ys else "-"
            parts.append(f"{s} {len(ms)} ({span})")
        print(f"  {vy}: " + "; ".join(parts))
    first = first_publication(vints)
    lags: dict[int, list[int]] = defaultdict(list)
    for (_m, t), vy in first.items():
        lags[t].append(vy - t)
    print("== publication lag V - t of the dose, by data year: median / min / n")
    print(
        "  "
        + " ".join(
            f"{t}:{st.median(v):.0f}/{min(v)}/{len(v)}"
            for t, v in sorted(lags.items())
            if t >= 1980
        )
    )
    jkp = jkp_years(root)
    print(f"JKP markets with a full year (12 months, n_stocks >= 10): {len(jkp)}")
    allrows = as_known_rows(vints, first)
    rows = gate_rows(allrows, jkp)
    print(f"as-known rows (all): {len(allrows)}; gate rows: {len(rows)}")
    drop = {
        "t < 1985": sum(1 for w in allrows if w.t < FIRST_T),
        "R > 2024": sum(1 for w in allrows if w.r > LAST_R),
        "R - t > 7": sum(1 for w in allrows if w.r - w.t > STALE),
        "no JKP R or R-1": sum(
            1 for w in allrows if not ({w.r, w.r - 1} <= jkp.get(w.market, set()))
        ),
        "no fuel control": sum(1 for w in allrows if w.fuel is None),
    }
    print("  (overlapping) drops: " + ", ".join(f"{k} {v}" for k, v in drop.items()))
    if not rows:
        return
    ys = sorted({w.r for w in rows})
    print(
        f"  markets {len({w.market for w in rows})}, return years {ys[0]}-{ys[-1]} "
        f"({len(ys)} distinct); rows per R: "
        + " ".join(f"{y}:{sum(1 for w in rows if w.r == y)}" for y in ys)
    )
    rt: dict[int, int] = defaultdict(int)
    for w in rows:
        rt[w.r - w.t] += 1
    print("  R - t: " + " ".join(f"{k}:{v}" for k, v in sorted(rt.items())))
    wz = winsor([w.dose for w in rows])
    capped = [Row(w.market, w.r, w.t, w.v, x, w.fuel, w.g) for w, x in zip(rows, wz, strict=True)]
    gx = [(w.dose, w.g) for w in capped if w.g is not None]
    fx = [(w.dose, w.fuel) for w in capped if w.fuel is not None]
    c_g = st.correlation([a for a, _ in gx], [b for _, b in gx])
    c_f = st.correlation([a for a, _ in fx], [b for _, b in fx])
    print(
        f"  dose SD {st.pstdev([w.dose for w in rows]):.4f} raw, {st.pstdev(wz):.4f} winsorised; "
        f"corr(dose, growth as known) {c_g:.3f}; corr(dose, fuel share) {c_f:.3f}"
    )
    designs = {
        "gate rows (central)": capped,
        "gate rows, R - t <= 4": [w for w in capped if w.r - w.t <= 4],
        "as-known rows without the JKP / fuel filters (t >= 1985, R <= 2024, R - t <= 7)": [
            w for w in allrows if w.t >= FIRST_T and w.r <= LAST_R and w.r - w.t <= STALE
        ],
    }
    print("== N_eff and power (z 3.211; no credit for year effects)")
    for name, rs in designs.items():
        r = n_eff(to_panel(rs))
        print(f"-- {name}")
        print("   " + _fmt(r))
        print(
            "   power IR 0.15 / 0.30 / 0.50: "
            + " / ".join(f"{power(ir, r['n_eff'], z151):.3f}" for ir in (0.15, 0.30, 0.50))
        )
    # year-demeaned, shown only (not credited)
    by_r: dict[int, list[float]] = defaultdict(list)
    for w in capped:
        by_r[w.r].append(w.dose)
    mu = {k: st.fmean(v) for k, v in by_r.items()}
    yd = [Row(w.market, w.r, w.t, w.v, w.dose - mu[w.r], w.fuel, w.g) for w in capped]
    r = n_eff(to_panel(yd))
    print("-- gate rows, year-demeaned (upper bound, NOT credited)")
    print("   " + _fmt(r))
    print("== W29 reference (not a condition after the lead's call), IR 0.30")
    print("   " + _fmt(w29_reference(0.30)))
    print("   bar (new mechanism): central power at IR 0.30 >= 0.70")


# --- step 1b: simulated power of CX1's own DK t (card amendment 2); no return is read ---

SIM_DRAWS = 2000
SIM_SEEDS = {"central": 129001, "iid": 129002}
SIM_IRS = (0.0, 0.15, 0.30)
DK_LAGS = 2


def zscore(xs: Sequence[float]) -> np.ndarray:
    a = np.asarray(xs, dtype=float)
    return (a - a.mean()) / a.std()


def sim_dk(
    market: Sequence[str],
    year: Sequence[int],
    zd: np.ndarray,
    fuel: np.ndarray,
    g: np.ndarray,
    ir: float,
    draws: int,
    seed: int,
    noise: str = "central",
    lags: int = DK_LAGS,
) -> tuple[np.ndarray, np.ndarray]:
    """(b, DK t) of z(d) in each of `draws` synthetic outcomes y = b0 z(d) + e, b0 = ir x SD of
    the two-way-projected noise; regressors z(d), fuel, fuel x oil (synthetic), g, r1 (synthetic);
    exact country and year projection, DK t by calendar year with `lags` Bartlett lags (CX1)."""
    from gatepower import dk_fit
    from policyratexc1 import resid, twoway_basis

    rng = np.random.default_rng(seed)
    mi = np.unique(np.asarray(market), return_inverse=True)[1]
    yr = np.asarray(year, dtype=int)
    yi = yr - yr.min() + 1  # index 0 is the year before the first return year (r1's factor)
    n_m, n_y = int(mi.max()) + 1, int(yi.max()) + 1
    q = twoway_basis(list(zip(market, year, strict=True)))
    t_scale = math.sqrt(5.0 / 3.0)

    def draw_noise(f: np.ndarray, s: np.ndarray, beta: np.ndarray, idx: np.ndarray) -> np.ndarray:
        if noise == "iid":
            return rng.standard_normal(len(zd))
        u = rng.standard_t(5, size=len(zd)) / t_scale
        out: np.ndarray = s[mi] * (beta[mi] * f[idx] + u)
        return out

    bs, ts = np.empty(draws), np.empty(draws)
    for k in range(draws):
        beta = rng.normal(1.0, 0.5, n_m)
        s = np.exp(rng.normal(0.0, 0.4, n_m))
        f = rng.standard_normal(n_y)
        e = draw_noise(f, s, beta, yi)
        r1 = draw_noise(f, s, beta, yi - 1)
        oil = rng.standard_normal(n_y)
        b0 = ir * float(resid(q, e)[:, 0].std())
        y = b0 * zd + e
        x = np.column_stack([zd, fuel, fuel * oil[yi], g, r1])
        z = resid(q, np.column_stack([y, x]))
        bs[k], ts[k] = dk_fit(z[:, 1:], z[:, 0], yr, lags, 0)
    return bs, ts


def gate_design() -> list[Row]:  # pragma: no cover - needs the cache
    """Step 1's gate rows with the winsorised dose (the card's rows, rebuilt exactly)."""
    vints = load_vintages()
    rows = gate_rows(as_known_rows(vints, first_publication(vints)), jkp_years(cache_root()))
    wz = winsor([w.dose for w in rows])
    return [Row(w.market, w.r, w.t, w.v, x, w.fuel, w.g) for w, x in zip(rows, wz, strict=True)]


def step1b() -> None:  # pragma: no cover - needs the cache
    rows = gate_design()
    z151 = z_bar(151)
    ys = sorted({w.r for w in rows})
    print(
        f"step 1b: {len(rows)} rows, {len({w.market for w in rows})} markets, "
        f"{len(ys)} return years {ys[0]}-{ys[-1]}; z {z151:.3f}; DK lags {DK_LAGS}; "
        f"{SIM_DRAWS} draws per cell"
    )
    mk = [w.market for w in rows]
    yr = [w.r for w in rows]
    zd = zscore([w.dose for w in rows])
    fuel = np.array([float(w.fuel) for w in rows])  # type: ignore[arg-type]
    g = np.array([float(w.g) for w in rows])  # type: ignore[arg-type]
    print("noise | IR | P(b>0, t>=z) | P(t>=2) | P(|t|>=1.96) | mean t | SD t | mean t/sqrt(years)")
    for noise, seed in SIM_SEEDS.items():
        for ir in SIM_IRS:
            b, t = sim_dk(mk, yr, zd, fuel, g, ir, SIM_DRAWS, seed + int(round(ir * 100)), noise)
            print(
                f"{noise} | {ir:.2f} | {float(np.mean((b > 0) & (t >= z151))):.4f} | "
                f"{float(np.mean(t >= 2)):.4f} | {float(np.mean(np.abs(t) >= 1.96)):.4f} | "
                f"{float(t.mean()):.3f} | {float(t.std()):.3f} | "
                f"{float(t.mean()) / math.sqrt(len(ys)):.3f}",
                flush=True,
            )
    print("guard: the central row at IR 0.30, P(b>0, t>=z) >= 0.70 (card amendment 2)")


if __name__ == "__main__":  # pragma: no cover
    {"fetch": fetch, "probe": probe, "step1": step1, "step1b": step1b}[sys.argv[1]]()
