"""lending-standards-1: gate `lending-standards` (card `research/cards/lending-standards-1.md`).

Net tightening of business-lending standards (US SLOOS `SUBLPDCILS_N.Q`; BoJ `DLLSLPPB`, sign
flipped), dated by release, predicting the country's JKP market excess return (USD, %) over the
three months after the release month; pooled US + Japan, country intercepts and country control
slopes (c12, rv), one common slope b; Driscoll-Kraay t by data quarter (NW 2 lags); 40 joint
earlier-dose calendars (k 8..47 quarters, same k for both countries); a joint block bootstrap
under b = 0 (999 draws, blocks of 4 quarters, seed 1161); rule (b) per country, kill-only.

    uv run python -I research/lib/lendstd1.py dry|real

Writes research/results/lending-standards-1-dry.md or lending-standards-1.md (statistics only;
no survey value or return is printed). Needs the lending-standards-1 cache and the JKP / French
snapshots (no download).
"""

from __future__ import annotations

import csv
import io
import json
import math
import re
import sys
import tomllib
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from snaps import DW3_JKP_PIN, FRENCH_PIN  # noqa: E402

RESULTS = HERE.parent / "results"
SNAP = "lending-standards-1/2026-12-08"
JKP = DW3_JKP_PIN
FRENCH = FRENCH_PIN
US_CODE = "SUBLPDCILS_N.Q"
US_SMALL = "SUBLPDCISS_N.Q"
JP_CODE = "DLLSLPPB"
JP_ALT = ("DLLSLPPM", "DLLSLPPS")
LAST_MONTH = 12 * 2025 + 10 - 1  # outcome windows end by 2025-10 (train)
SHIFTS = tuple(range(8, 48))  # 40 earlier-dose calendars, in quarters
LAGS = 2
N_BOOT = 999
BLOCK = 4
SEED = 1161
SIGN = -1
MONTHS = {
    m: i + 1
    for i, m in enumerate(
        [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ]
    )
}
ABBR = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "June": 6, "July": 7, "Aug": 8,
        "Sept": 9, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}  # fmt: skip


def mi(y: int, m: int) -> int:
    return 12 * y + m - 1


def qi(y: int, q: int) -> int:
    """Quarter index (data quarter, q 1..4)."""
    return 4 * y + q - 1


def qs(k: int) -> str:
    return f"{k // 4}Q{k % 4 + 1}"


def month_end(y: int, m: int) -> date:
    nxt = date(y + (m == 12), m % 12 + 1, 1)
    return nxt - timedelta(days=1)


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


# ------------------------------------------------------------------ release dates


def conservative_date(q: int) -> date:
    """Pre-1997 US rule: the last day of the month after the data quarter ends."""
    y, qq = q // 4, q % 4 + 1
    m = 3 * qq + 1
    return month_end(y + (m > 12), (m - 1) % 12 + 1)


def _text(html: str) -> str:
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", t).replace("&nbsp;", " ")


DATE_RE = r"(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), (\d{4})"  # noqa: E501


def _d(m: re.Match[str] | None) -> date | None:
    if m is None:
        return None
    return date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))


@dataclass
class FedPage:
    survey_q: int  # data quarter of the named survey month
    last_update: date | None
    due: date | None
    d: date
    rule: str  # "update", "due+60", "quarter"


def fed_page(html: str, survey_q: int | None = None) -> FedPage:
    """Survey quarter from the Board's list label (`survey_q`; else the page title or heading);
    release proxy per the card's amendment 1."""
    title = re.search(r"(?is)<title>(.*?)</title>", html)
    tt = title.group(1) if title else ""
    pat = (
        r"(January|February|March|April|May|June|July|August|September|October|November"
        r"|December),? (\d{4})"
    )
    m = re.search(pat, tt) or re.search(pat, _text(html)[:300])  # 1997-98 pages: in the heading
    if survey_q is not None:
        sq = survey_q
    elif m is None:
        raise ValueError(f"no survey month in title {tt!r}")
    else:
        sq = qi(int(m.group(2)), (MONTHS[m.group(1)] - 1) // 3 + 1)
    t = _text(html)
    lu = _d(re.search(r"(?i)last update:? " + DATE_RE, t))
    due = _d(re.search(r"due (?:by|on) " + DATE_RE, t))
    if lu is not None and due is not None and 0 <= (lu - due).days <= 75:
        return FedPage(sq, lu, due, lu, "update")
    if due is not None:
        return FedPage(sq, lu, due, due + timedelta(days=60), "due+60")
    return FedPage(sq, lu, due, conservative_date(sq), "quarter")


def fed_list(html: str) -> dict[str, int]:
    """Cached page file name -> data quarter, from the Board's list: the link label names the
    survey month, the folder or file name gives the year."""
    out = {}
    for h, lab in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, flags=re.S):
        lab = re.sub(r"<[^>]+>", "", lab).strip().rstrip("*")
        y = re.search(r"(\d{4})\d{2}", h)
        if lab in MONTHS and y and re.match(r"^/(data/sloos|boarddocs/SnLoanSurvey)/", h):
            out[h.strip("/").replace("/", "_")] = qi(int(y.group(1)), (MONTHS[lab] - 1) // 3 + 1)
    return out


def fed_dates(pages: Sequence[FedPage]) -> dict[int, tuple[date, str]]:
    """Data quarter -> (latest release proxy among that quarter's surveys, its rule)."""
    out: dict[int, tuple[date, str]] = {}
    for p in pages:
        if p.survey_q not in out or p.d > out[p.survey_q][0]:
            out[p.survey_q] = (p.d, p.rule)
    return out


def boj_release_dates(html: str) -> list[tuple[date, int]]:
    """(release date, survey month index) from the Bank's release list, oldest first."""
    out = []
    for r in re.findall(r"<tr.*?</tr>", html, flags=re.S):
        t = _text(r).strip()
        m = re.match(r"(\w+)\.? (\d{1,2}), (\d{4}) (\w+) (\d{4})", t)
        if m:
            d = date(
                int(m.group(3)), ABBR.get(m.group(1), MONTHS.get(m.group(1), 0)), int(m.group(2))
            )
            out.append((d, mi(int(m.group(5)), MONTHS[m.group(4)])))
    return sorted(out)


# ------------------------------------------------------------------ series


def fed_series(xml: str, code: str) -> dict[int, float]:
    i = xml.find(f'SERIES_NAME="{code}"')
    if i < 0:
        raise KeyError(code)
    blk = xml[i : xml.find("</kf:Series>", i)]
    out = {}
    for m in re.finditer(r"<frb:Obs ([^>]*)/?>", blk):
        a = m.group(1)
        tp = re.search(r'TIME_PERIOD="(\d{4})-(\d{2})-\d{2}"', a)
        ov = re.search(r'OBS_VALUE="([^"]+)"', a)
        if tp and ov:
            y, mo = int(tp.group(1)), int(tp.group(2))
            try:
                out[qi(y, (mo - 1) // 3 + 1)] = float(ov.group(1))
            except ValueError:
                continue
    return out


def boj_series(d: Mapping[str, object], code: str) -> dict[int, float]:
    for r in d["RESULTSET"]:  # type: ignore[attr-defined]
        if r["SERIES_CODE"] == code:
            v = r["VALUES"]
            out = {}
            for sd, x in zip(v["SURVEY_DATES"], v["VALUES"], strict=True):
                if x is None or x == "":
                    continue
                y, q = divmod(int(sd), 100)
                out[qi(y, q)] = float(x)
            return out
    raise KeyError(code)


def jkp_monthly(text: str, loc: str) -> dict[int, float]:
    out = {}
    for r in csv.DictReader(io.StringIO(text)):
        if r["location"] == loc and r["ret"] not in ("", "NA"):
            y, m = int(r["date"][:4]), int(r["date"][5:7])
            out[mi(y, m)] = 100.0 * float(r["ret"])
    return out


def jkp_daily_sq(path: Path, locs: Sequence[str]) -> dict[str, dict[int, float]]:
    """Location -> month -> sum of squared daily excess returns (%^2)."""
    out: dict[str, dict[int, float]] = {c: {} for c in locs}
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as fh:
        for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8")):
            c = r["location"]
            if c in out and r["ret"] not in ("", "NA"):
                k = mi(int(r["date"][:4]), int(r["date"][5:7]))
                out[c][k] = out[c].get(k, 0.0) + (100.0 * float(r["ret"])) ** 2
    return out


# ------------------------------------------------------------------ rows


@dataclass
class Rows:
    country: np.ndarray  # 0 US, 1 JP
    slot: np.ndarray  # data quarter
    rel: list[date]
    x: np.ndarray  # raw net tightening
    y: np.ndarray
    c12: np.ndarray
    rv: np.ndarray
    rule: list[str] = field(default_factory=list)


def build_rows(
    dose: Mapping[int, Mapping[int, float]],
    rel: Mapping[int, Mapping[int, tuple[date, str]]],
    ret: Mapping[int, Mapping[int, float]],
    sq: Mapping[int, Mapping[int, float]],
    first: Mapping[int, int],
    last_month: int = LAST_MONTH,
    h: int = 3,
) -> Rows:
    cs, sl, rd, xs, ys, c12s, rvs, rules = [], [], [], [], [], [], [], []
    for c in sorted(dose):
        for q in sorted(dose[c]):
            if q < first[c] or q not in rel[c]:
                continue
            d, rule = rel[c][q]
            m0 = mi(d.year, d.month)
            win = [m0 + i for i in range(1, h + 1)]
            past = range(m0 - 11, m0 + 1)
            if win[-1] > last_month:
                continue
            r = ret[c]
            if not all(k in r for k in win) or not all(k in r for k in past):
                continue
            if not all(k in sq[c] for k in (m0 - 2, m0 - 1, m0)):
                continue
            cs.append(c)
            sl.append(q)
            rd.append(d)
            xs.append(dose[c][q])
            ys.append(sum(r[k] for k in win))
            c12s.append(sum(r[k] for k in past))
            rvs.append(math.log(sum(sq[c][k] for k in (m0 - 2, m0 - 1, m0))))
            rules.append(rule)
    return Rows(
        np.array(cs), np.array(sl), rd, np.array(xs, float), np.array(ys, float),
        np.array(c12s, float), np.array(rvs, float), rules,
    )  # fmt: skip


# ------------------------------------------------------------------ model


def design(rw: Rows, x: np.ndarray, controls: bool = True) -> np.ndarray:
    """Columns: x, then per country an intercept and (if controls) c12 and rv."""
    cols = [x]
    for c in np.unique(rw.country):
        dm = (rw.country == c).astype(float)
        cols.append(dm)
        if controls:
            cols += [dm * rw.c12, dm * rw.rv]
    return np.column_stack(cols)


def dk_var(X: np.ndarray, e: np.ndarray, slot: np.ndarray, j: int = 0, lags: int = LAGS) -> float:
    """Driscoll-Kraay variance of coefficient j: scores summed within a slot, Bartlett NW over slots
    (lag = difference in slot index, up to `lags`)."""
    xtx_inv = np.linalg.inv(X.T @ X)
    u = np.unique(slot)
    S = np.zeros((len(u), X.shape[1]))
    pos = np.searchsorted(u, slot)
    np.add.at(S, pos, X * e[:, None])
    V = S.T @ S
    for lag in range(1, lags + 1):
        w = 1 - lag / (lags + 1)
        idx = np.searchsorted(u, u + lag)
        ok = (idx < len(u)) & (u[np.minimum(idx, len(u) - 1)] == u + lag)
        if ok.any():
            G = S[idx[ok]].T @ S[ok]
            V += w * (G + G.T)
    cov = xtx_inv @ V @ xtx_inv
    return float(cov[j, j])


def fit(rw: Rows, x: np.ndarray, controls: bool = True, lags: int = LAGS) -> tuple[float, float]:
    """(b, DK t) of the stacked model on rows where x is finite."""
    ok = np.isfinite(x)
    sub = subset(rw, ok)
    X = design(sub, x[ok], controls)
    beta, *_ = np.linalg.lstsq(X, sub.y, rcond=None)
    e = sub.y - X @ beta
    v = dk_var(X, e, sub.slot, 0, lags)
    return float(beta[0]), float(beta[0] / math.sqrt(v))


def subset(rw: Rows, mask: np.ndarray) -> Rows:
    idx = np.flatnonzero(mask)
    return Rows(
        rw.country[idx], rw.slot[idx], [rw.rel[i] for i in idx], rw.x[idx], rw.y[idx],
        rw.c12[idx], rw.rv[idx], [rw.rule[i] for i in idx] if rw.rule else [],
    )  # fmt: skip


def scale(rw: Rows, raw: np.ndarray) -> np.ndarray:
    """Divide each country's dose by its SD over that country's rows."""
    out = np.array(raw, float)
    for c in np.unique(rw.country):
        m = rw.country == c
        out[m] = raw[m] / np.nanstd(raw[m], ddof=1)
    return out


def shifted_dose(rw: Rows, dose: Mapping[int, Mapping[int, float]], k: int) -> np.ndarray:
    """Row r gets its own country's dose of data quarter slot - k (NaN if none)."""
    return np.array(
        [dose[int(c)].get(int(q) - k, np.nan) for c, q in zip(rw.country, rw.slot, strict=True)]
    )


def calendars(
    rw: Rows, dose: Mapping[int, Mapping[int, float]], shifts: Sequence[int] = SHIFTS,
    controls: bool = True, lags: int = LAGS,
) -> np.ndarray:  # fmt: skip
    """DK t of each joint earlier-dose calendar (the same k for every country). The shifted
    dose is scaled by the SD of each country's shifted dose on that placebo's rows."""
    out = []
    for k in shifts:
        raw = shifted_dose(rw, dose, k)
        ok = np.isfinite(raw)
        sub = subset(rw, ok)
        out.append(fit(sub, scale(sub, raw[ok]), controls, lags)[1])
    return np.array(out)


def rank_low(t: float, placebo: np.ndarray) -> int:
    """Rank of t among t and the placebos, most negative = 1 (ties count against t)."""
    return int(1 + np.sum(placebo <= t))


def boot_sources(
    rng: np.random.Generator, slots_all: np.ndarray, shared_from: int, block: int = BLOCK
) -> dict[int, int]:
    """Target slot -> source slot. Blocks of `block` consecutive target slots; a block that
    reaches `shared_from` (both countries present) draws a circular block start inside the
    shared slots, a block wholly before it draws inside the whole range."""
    lo, hi = int(slots_all.min()), int(slots_all.max())
    shared = np.arange(shared_from, hi + 1)
    full = np.arange(lo, hi + 1)
    out: dict[int, int] = {}
    t = lo
    while t <= hi:
        tgt = list(range(t, min(t + block, hi + 1)))
        pool = shared if tgt[-1] >= shared_from else full
        s0 = int(rng.integers(len(pool)))
        for i, tt in enumerate(tgt):
            out[tt] = int(pool[(s0 + i) % len(pool)])
        t += block
    return out


def bootstrap(rw: Rows, x: np.ndarray, n: int = N_BOOT, seed: int = SEED) -> np.ndarray:
    """DK t* under b = 0: residuals of the model without x, moved jointly by data quarter."""
    rng = np.random.default_rng(seed)
    X = design(rw, x)
    Xr = X[:, 1:]
    br, *_ = np.linalg.lstsq(Xr, rw.y, rcond=None)
    fr = Xr @ br
    er = rw.y - fr
    res = {(int(c), int(q)): float(e) for c, q, e in zip(rw.country, rw.slot, er, strict=True)}
    shared_from = int(max(rw.slot[rw.country == c].min() for c in np.unique(rw.country)))
    xtx_inv = np.linalg.inv(X.T @ X)
    out = np.empty(n)
    for i in range(n):
        src = boot_sources(rng, rw.slot, shared_from)
        e_star = np.empty(len(rw.y))
        for r, (c, q) in enumerate(zip(rw.country, rw.slot, strict=True)):
            key = (int(c), src[int(q)])
            if key not in res:  # a source quarter without this country's row: nearest
                qs_c = rw.slot[rw.country == c]
                key = (int(c), int(qs_c[np.argmin(np.abs(qs_c - src[int(q)]))]))
            e_star[r] = res[key]
        ys = fr + e_star
        beta = xtx_inv @ X.T @ ys
        e = ys - X @ beta
        out[i] = beta[0] / math.sqrt(dk_var(X, e, rw.slot, 0, LAGS))
    return out


# ------------------------------------------------------------------ loading (needs the cache)


@dataclass
class Data:
    dose: dict[int, dict[int, float]]  # country -> data quarter -> net tightening
    alt: dict[str, dict[int, float]]  # shown-cell series (net tightening)
    rel: dict[int, dict[int, tuple[date, str]]]
    ret: dict[int, dict[int, float]]
    sq: dict[int, dict[int, float]]
    french: dict[int, float]
    checks: dict[str, object]


FIRST = {0: qi(1990, 2), 1: qi(2000, 2)}


def load() -> Data:  # pragma: no cover - needs the cache
    from wide27 import parse_factors

    root = cache_root()
    base = root / SNAP
    with zipfile.ZipFile(base / "fed/FRB_SLOOS_xml.zip") as z:
        xml = z.read("sloos_data.xml").decode("utf-8", "replace")
    us = fed_series(xml, US_CODE)
    us_small = fed_series(xml, US_SMALL)
    lab = fed_list((base / "fed/sloos.htm").read_text(encoding="utf-8", errors="replace"))
    pages = [
        fed_page(f.read_text(encoding="utf-8", errors="replace"), lab[f.name])
        for f in sorted((base / "fed/pages").glob("*.htm"))
    ]
    fd = fed_dates(pages)
    rel_us: dict[int, tuple[date, str]] = {}
    for q in us:
        rel_us[q] = fd[q] if q in fd and q >= qi(1997, 1) else (conservative_date(q), "quarter")
    late = [q for q, (d, _) in fd.items() if q >= qi(1997, 1) and d > conservative_date(q)]
    bj = json.loads((base / "boj/getDataCode_LA05.json").read_text())
    jp = {q: -v for q, v in boj_series(bj, JP_CODE).items()}
    alt = {US_SMALL: us_small}
    for c in JP_ALT:
        alt[c] = {q: -v for q, v in boj_series(bj, c).items()}
    rl = boj_release_dates((base / "boj/release_index.htm").read_text(encoding="utf-8"))
    jq = sorted(jp)
    match = sum(1 for (d, sm), q in zip(rl, jq, strict=False) if (sm % 12) // 3 == q % 4)
    rel_jp = {q: (d, "list") for (d, _), q in zip(rl, jq, strict=False)}
    with zipfile.ZipFile(root / JKP / "all_countries_mkt_monthly_vw_cap.zip") as z:
        text = z.read(z.namelist()[0]).decode("utf-8")
    ret = {0: jkp_monthly(text, "usa"), 1: jkp_monthly(text, "jpn")}
    dsq = jkp_daily_sq(root / JKP / "all_countries_mkt_daily_vw_cap.zip", ("usa", "jpn"))
    with zipfile.ZipFile(root / FRENCH / "F-F_Research_Data_Factors_CSV.zip") as z:
        french = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    checks = {
        "fed_pages": len(pages),
        "fed_rules": {
            r: sum(1 for p in pages if p.rule == r) for r in ("update", "due+60", "quarter")
        },
        "fed_quarters_dated": len([q for q in fd if q >= qi(1997, 1)]),
        "fed_late_vs_rule": len(late),
        "us_q1997_undated": len([q for q in us if q >= qi(1997, 1) and q not in fd]),
        "boj_rounds": len(jq),
        "boj_list": len(rl),
        "boj_quarter_match": match,
        "us_rounds": len(us),
    }
    return Data(
        {0: us, 1: jp}, alt, {0: rel_us, 1: rel_jp}, ret,
        {0: dsq["usa"], 1: dsq["jpn"]}, french, checks,
    )  # fmt: skip


def gate_rows(dt: Data, dose: Mapping[int, Mapping[int, float]] | None = None, h: int = 3) -> Rows:
    return build_rows(dose or dt.dose, dt.rel, dt.ret, dt.sq, FIRST, LAST_MONTH, h)


# ------------------------------------------------------------------ reports


def _acf1(v: np.ndarray) -> float:
    import gatenull2

    return float(gatenull2.acf1(v))


def _neff(v: np.ndarray) -> float:
    import gatenull2

    return float(gatenull2.n_eff(v))


def country_lines(dt: Data, rw: Rows, sq_both: bool | None, ts: Mapping[int, np.ndarray] | None):
    """Regime (#272), pre-window (#360, dose gap; medians in the real run) and rule (b) lines."""
    import gatenull6 as g6

    out = []
    kills = []
    for c, name in ((0, "US"), (1, "Japan")):
        m = rw.country == c
        sub = subset(rw, m)
        rf = g6.regime_flag(sub.rel, sub.x, sub.y, SIGN)
        try:
            sc = g6.regime_step_check(sub.x, sub.y, sub.rel, SIGN, "monthly", 3, sq_both)
        except ValueError as e:
            out.append(
                f"- {name}: rule (b) helper refused the rows ({e}); treated as out of scope."
            )
            continue
        tsh = ts[c] if ts is not None else []
        pw = g6.pre_window(dt.dose[c], [int(q) for q in sub.slot], SHIFTS, tsh, [])
        out.append(f"- {name}: " + g6.dry_run_line(f"W115 {name}", rf, SIGN, pre=pw, step=sc))
        if sc.verdict == g6.B_KILLS:
            kills.append(name)
    return out, kills


def dry() -> str:  # pragma: no cover - needs the cache
    dt = load()
    rw = gate_rows(dt)
    L = ["# lending-standards-1 dry run (statistics only; no survey value or return printed)", ""]
    L.append(f"Checks: {json.dumps(dt.checks)}")
    L.append("")
    for c, name in ((0, "US"), (1, "Japan")):
        m = rw.country == c
        sub = subset(rw, m)
        lags = [
            (d - date(int(q) // 4, 3 * (int(q) % 4) + 1, 1)).days
            for d, q in zip(sub.rel, sub.slot, strict=True)
        ]
        rules = {r: sub.rule.count(r) for r in sorted(set(sub.rule))}
        L.append(
            f"- {name}: {m.sum()} rows, quarters {qs(int(sub.slot.min()))} .. {qs(int(sub.slot.max()))}, "  # noqa: E501
            f"date rules {rules}; release lag from quarter start (days) min {min(lags)} / median "
            f"{int(np.median(lags))} / max {max(lags)}; dose SD {sub.x.std(ddof=1):.2f}, acf1 "
            f"{_acf1(sub.x):.3f}, n_eff {_neff(sub.x):.1f}; corr(x, c12) "
            f"{np.corrcoef(sub.x, sub.c12)[0, 1]:+.2f}, corr(x, rv) {np.corrcoef(sub.x, sub.rv)[0, 1]:+.2f}"  # noqa: E501
        )
    us = {int(q): x for q, x, c in zip(rw.slot, rw.x, rw.country, strict=True) if c == 0}
    jp = {int(q): x for q, x, c in zip(rw.slot, rw.x, rw.country, strict=True) if c == 1}
    sh = sorted(set(us) & set(jp))
    L.append(
        f"- Shared quarters {len(sh)}; corr of the two doses on them "
        f"{np.corrcoef([us[q] for q in sh], [jp[q] for q in sh])[0, 1]:+.2f}"
    )
    n_cal = [int(np.isfinite(shifted_dose(rw, dt.dose, k)).sum()) for k in SHIFTS]
    L.append(
        f"- Calendar placebo rows: min {min(n_cal)} (k {SHIFTS[int(np.argmin(n_cal))]}), max {max(n_cal)}"  # noqa: E501
    )
    L.append("")
    lines, _ = country_lines(dt, rw, None, None)
    L += lines
    return "\n".join(L) + "\n"


def _cell(
    rw: Rows, raw: np.ndarray, dose, controls: bool = True, lags: int = LAGS, cal: bool = True
) -> str:
    x = scale(rw, raw)
    b, t = fit(rw, x, controls, lags)
    txt = f"b {b:+.3f} per SD, t {t:+.2f}, n {len(rw.y)}"
    if cal:
        ts = calendars(rw, dose, SHIFTS, controls, lags)
        txt += f", calendar rank {rank_low(t, ts)} of 41"
    return txt


def real() -> str:  # pragma: no cover - needs the cache
    dt = load()
    rw = gate_rows(dt)
    x = scale(rw, rw.x)
    b, t = fit(rw, x)
    ts = calendars(rw, dt.dose)
    rank = rank_low(t, ts)
    tb = bootstrap(rw, x)
    p_boot = (1 + int(np.sum(tb <= t))) / (N_BOOT + 1)
    sq_both = b < 0 and t <= -2 and rank <= 2 and p_boot <= 2 / 41
    per_c = {}
    for c in (0, 1):
        m = rw.country == c
        sub = subset(rw, m)
        per_c[c] = calendars(sub, dt.dose)
    lines, kills = country_lines(dt, rw, bool(sq_both), per_c)
    passed = sq_both and not kills
    L = ["# lending-standards-1 gate `W115` `lending-standards` (statistics only)", ""]
    L.append(
        f"Rows: {len(rw.y)} ({int((rw.country == 0).sum())} US, {int((rw.country == 1).sum())} Japan)."  # noqa: E501
    )
    L.append(
        f"**Gate:** b {b:+.3f} (% next-quarter excess return per country-SD of net tightening), "
        f"DK t {t:+.2f}; joint earlier-dose calendar rank {rank} of 41 (most negative = 1; "
        f"placebo t median {np.median(ts):+.2f}, min {ts.min():+.2f}, max {ts.max():+.2f}); joint "
        f"block bootstrap one-sided p {p_boot:.3f} (t* 5% quantile {np.quantile(tb, 0.05):+.2f}). "
        f"SQ conditions {'all hold' if sq_both else 'not all hold'}; rule (b) kills: "
        f"{', '.join(kills) if kills else 'none'}. **Verdict: {'PASS (kill-only; needs the Canada replication)' if passed else 'FAIL'}.**"  # noqa: E501
    )
    L.append("")
    L.append("Per-country lines (#272 regime, #360 pre-window, rule (b)):")
    L += lines
    L.append("")
    L.append("## Shown cells (not gating)")
    for c, name in ((0, "US"), (1, "Japan")):
        sub = subset(rw, rw.country == c)
        L.append(f"1. {name} alone: " + _cell(sub, sub.x, dt.dose))
    m97 = (rw.country == 0) & (rw.slot >= qi(1997, 1))
    sub = subset(rw, m97)
    L.append("2. US from the January 1997 survey: " + _cell(sub, sub.x, dt.dose))
    m12 = (rw.country == 0) & (rw.slot >= qi(2012, 1))
    sub = subset(rw, m12)
    L.append(
        "3. US 2012 Q1 on: "
        + _cell(sub, sub.x, dt.dose, cal=False)
        + f" (calendar ranks not computed: {len(sub.y)} rows)"
    )
    L.append("4. Pooled, no controls: " + _cell(rw, rw.x, dt.dose, controls=False))
    fr_ret = dict(dt.ret)
    fr_ret[0] = dt.french
    fr = build_rows({0: dt.dose[0]}, dt.rel, fr_ret, dt.sq, FIRST)
    L.append(
        "5. US with French Mkt-RF (outcome and c12; rv from JKP daily): " + _cell(fr, fr.x, dt.dose)
    )

    def touches(d: date, lo: int, hi: int) -> bool:
        m0 = mi(d.year, d.month)
        return any(lo <= m0 + i <= hi for i in (1, 2, 3))

    keep = np.array(
        [
            not (touches(d, mi(2008, 9), mi(2009, 6)) or touches(d, mi(2020, 2), mi(2020, 6)))
            for d in rw.rel
        ]
    )
    sub = subset(rw, keep)
    L.append(
        "6. Pooled without crisis windows (2008-09..2009-06, 2020-02..2020-06): "
        + _cell(sub, sub.x, dt.dose)
    )
    for lab, dd in (
        ("US small firms + Japan large", {0: dt.alt[US_SMALL], 1: dt.dose[1]}),
        ("US large + Japan medium-sized", {0: dt.dose[0], 1: dt.alt[JP_ALT[0]]}),
        ("US large + Japan small", {0: dt.dose[0], 1: dt.alt[JP_ALT[1]]}),
    ):
        r2 = gate_rows(dt, dd)
        L.append(f"7. {lab}: " + _cell(r2, r2.x, dd))
    r12 = gate_rows(dt, None, h=12)
    L.append("8. Horizon 12 months, DK 4 lags: " + _cell(r12, r12.x, dt.dose, lags=4))
    L.append("")
    L.append(f"Checks: {json.dumps(dt.checks)}")
    return "\n".join(L) + "\n"


if __name__ == "__main__":  # pragma: no cover
    arg = sys.argv[1] if len(sys.argv) > 1 else "dry"
    if arg == "dry":
        txt = dry()
        (RESULTS / "lending-standards-1-dry.md").write_text(txt)
    else:
        txt = real()
        (RESULTS / "lending-standards-1.md").write_text(txt)
    print(txt)
