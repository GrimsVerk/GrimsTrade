"""bsv-bar-1: BSV global factor premia (1800-2016) against same-instrument trend at the bar.

    uv run python -I research/lib/bsvbar1.py            # score, write results (no rows)
    uv run python -I research/lib/bsvbar1.py --log      # the same, and append the tries rows

Card: research/cards/bsv-bar-1.md (fixed before any number). Data: Baltussen, Swinkels and
Van Vliet (2021), "Global factor premiums", JFE 142(3), doi 10.1016/j.jfineco.2021.06.030;
dataset doi 10.25397/eur.14237024.v1 (CC BY 4.0; the authors ask for consent for commercial
use; this is non-commercial research). Read from data-wide-3's cached copy. Licensed data:
this module prints and writes statistics only, never a raw row.

Pure functions (parsing, Sharpe, costs, combinations, the difference statistic) are tested
offline in tests/test_bsvbar1.py on synthetic numbers.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))
import datawide2  # noqa: E402
import snaps  # noqa: E402
import xs_century as xc  # noqa: E402

IDEA = "bsv-bar-1"
# data-wide-3's pin (snaps.DW3_BSV_PIN once #401 merges); built from parts until then.
BSV_PIN: str = getattr(snaps, "DW3_BSV_PIN", "/".join(("data-wide-3", "bsv", "2026-12-08")))
BSV_FILE = "Baltussen_Swinkels_VanVliet_GlobalFactorPremiums_1800-2016_JFE.xlsx"
SHEET = 1  # "Data BSV_JFE"

FACTORS = ("Trend", "Momentum", "Value", "Carry", "Seasonal", "BAB")
STYLES = FACTORS[1:]
CLASSES = ("EQ", "FI", "COM", "FX")
BLOCKS = (*CLASSES, "MA")

# Costs (card): one-way cost per unit notional, 1981-2016; x4 before 1981; vol of a gross-1 book.
COST_MODERN = {"EQ": 0.0005, "FI": 0.0003, "COM": 0.0010, "FX": 0.0003}
EARLY_MULT = 4.0
BOOK_VOL = {"EQ": 0.10, "FI": 0.04, "COM": 0.12, "FX": 0.06}
TURNOVER = {"Trend": 3.0, "Momentum": 4.0, "Value": 1.0, "Carry": 2.0, "Seasonal": 10.0, "BAB": 2.0}

REPL_FIRST = 1981 * 12  # 1981-01 as months since year 0 (January = 0)
REPL_LAST = 2011 * 12 + 11  # 2011-12
ENTRY_MONTHS = 24
IV_WINDOW = 36
MIN_SERIES = 4
BOOT_DRAWS = 2000
BOOT_BLOCK = 12.0
SEED = 20261208
PICK_Z = 4.72
ONC_Z = 3.27
MECH_Z = 3.18
CLOSE_EDGE = 0.31

RESULT_MD = REPO / "research" / "results" / "bsv-bar-1.md"
RESULT_JSON = REPO / "research" / "results" / "bsv-bar-1.json"
TRIES = REPO / "research" / "tries.md"

Key = tuple[str, str]  # (factor, block)


# ------------------------------------------------------------------ parsing


def _factor_name(label: str) -> str:
    s = label.strip().lower()
    for f in FACTORS:
        if s.startswith(f.lower()):
            return f
    if "beta" in s or "bab" in s:
        return "BAB"
    raise ValueError(f"unknown factor block {label!r}")


def parse_rows(rows: Sequence[Sequence[object]]) -> tuple[np.ndarray, dict[Key, np.ndarray]]:
    """Months (since year 0) and one float array per (factor, block), NaN where empty or NA.

    Layout: a row of factor names above a header row starting `Year`, `Month`, then block
    labels (EQ, FI, COM, FX, MA) per factor; data rows below."""
    hi = next(i for i, r in enumerate(rows) if r and str(r[0]).strip() == "Year")
    names, hdr = rows[hi - 1], rows[hi]
    cols: dict[int, Key] = {}
    fac: str | None = None
    for k in range(2, len(hdr)):
        lab = names[k] if k < len(names) else None
        if isinstance(lab, str) and lab.strip():
            fac = _factor_name(lab)
        h = hdr[k]
        if isinstance(h, str) and h.strip() in BLOCKS and fac is not None:
            cols[k] = (fac, h.strip())
    months: list[int] = []
    vals: dict[Key, list[float]] = {key: [] for key in cols.values()}
    for r in rows[hi + 1 :]:
        if len(r) < 2 or r[0] in (None, "") or r[1] in (None, ""):
            continue
        try:
            m = int(float(str(r[0]))) * 12 + int(float(str(r[1]))) - 1
        except ValueError:
            continue
        months.append(m)
        for k, key in cols.items():
            v = r[k] if k < len(r) else None
            try:
                x = float(str(v))
            except (TypeError, ValueError):
                x = math.nan
            vals[key].append(x)
    return np.array(months), {k: np.array(v) for k, v in vals.items()}


def to_decimal(series: Mapping[Key, np.ndarray]) -> tuple[dict[Key, np.ndarray], float]:
    """Divide by 100 when the file is in percent (median absolute monthly value above 0.2)."""
    allv = np.concatenate([v[np.isfinite(v)] for v in series.values()])
    scale = 100.0 if float(np.median(np.abs(allv))) > 0.2 else 1.0
    return {k: v / scale for k, v in series.items()}, scale


# ------------------------------------------------------------------ statistics


def sharpe(x: np.ndarray) -> float:
    """Annual Sharpe of monthly (excess) returns: mean / SD x sqrt(12)."""
    sd = float(np.std(x, ddof=1))
    return float(np.mean(x)) / sd * math.sqrt(12) if sd > 0 else 0.0


def jk_se(a: np.ndarray, b: np.ndarray) -> float:
    """Jobson-Korkie / Memmel SE of SR(a) - SR(b), annual units, iid normal returns."""
    n = len(a)
    sa = float(np.mean(a) / np.std(a, ddof=1))
    sb = float(np.mean(b) / np.std(b, ddof=1))
    rho = float(np.corrcoef(a, b)[0, 1])
    var = (2 - 2 * rho + 0.5 * (sa**2 + sb**2 - 2 * sa * sb * rho**2)) / n
    return math.sqrt(max(var, 0.0) * 12)


def stationary_indices(n: int, draws: int, block: float, seed: int) -> np.ndarray:
    """Politis-Romano stationary bootstrap indices (draws x n), circular, mean block `block`."""
    rng = np.random.default_rng(seed)
    idx = np.empty((draws, n), dtype=np.int64)
    idx[:, 0] = rng.integers(0, n, draws)
    new = rng.random((draws, n)) < 1.0 / block
    starts = rng.integers(0, n, (draws, n))
    for t in range(1, n):
        idx[:, t] = np.where(new[:, t], starts[:, t], (idx[:, t - 1] + 1) % n)
    return idx


def _sr_rows(x: np.ndarray) -> np.ndarray:
    sd = x.std(axis=1, ddof=1)
    return np.where(sd > 0, x.mean(axis=1) / np.where(sd > 0, sd, 1.0), 0.0) * math.sqrt(12)


def boot_se(a: np.ndarray, b: np.ndarray, idx: np.ndarray) -> float:
    """SD of the paired bootstrap distribution of SR(a) - SR(b)."""
    d = _sr_rows(a[idx]) - _sr_rows(b[idx])
    return float(np.std(d, ddof=1))


def compare(
    cand: np.ndarray, comp: np.ndarray, months: np.ndarray, idx: np.ndarray | None
) -> dict[str, float]:
    """The card's difference statistic on the months both have a return."""
    ok = np.isfinite(cand) & np.isfinite(comp)
    a, b, m = cand[ok], comp[ok], months[ok]
    d = sharpe(a) - sharpe(b)
    se_jk = jk_se(a, b)
    se_b = boot_se(a, b, idx) if idx is not None else 0.0
    se = max(se_jk, se_b)
    repl = (m >= REPL_FIRST) & (m <= REPL_LAST)
    al = xc.alpha(a, b)
    return {
        "n": int(ok.sum()),
        "first": int(m[0]),
        "last": int(m[-1]),
        "sr_cand": sharpe(a),
        "sr_comp": sharpe(b),
        "rho": float(np.corrcoef(a, b)[0, 1]),
        "d": d,
        "se_jk": se_jk,
        "se_boot": se_b,
        "se": se,
        "z": d / se if se > 0 else 0.0,
        "upper95": d + 1.645 * se,
        "d_new": sharpe(a[~repl]) - sharpe(b[~repl]),
        "d_repl": sharpe(a[repl]) - sharpe(b[repl]),
        "n_new": int((~repl).sum()),
        "n_repl": int(repl.sum()),
        "alpha_ir": al["ir"],
        "alpha_t": al["a"] / al["se_nw"] if al["se_nw"] > 0 else 0.0,
        "maxdd_cand": max_dd(a),
    }


def max_dd(x: np.ndarray) -> float:
    w = np.cumprod(1 + x)
    peak = np.maximum.accumulate(np.concatenate([[1.0], w]))[1:]
    return float(np.max(1 - w / peak))


def verdict(c: Mapping[str, float]) -> str:
    if c["z"] >= PICK_Z and c["d_new"] > 0 and c["d_repl"] > 0:
        return "PASS"
    if c["z"] >= MECH_Z:
        return "near"
    return "fail"


def negative_label(c: Mapping[str, float]) -> str:
    if c["upper95"] < 0:
        return "strong cleaner negative"
    if c["upper95"] < CLOSE_EDGE:
        return "cleaner negative"
    return "undecided"


# ------------------------------------------------------------------ costs


def drag_sr(factor: str, cls: str, month: int) -> float:
    """Annual Sharpe drag of a class series in a month (card: T x c / s, c x4 before 1981)."""
    c = COST_MODERN[cls] * (EARLY_MULT if month < REPL_FIRST else 1.0)
    return TURNOVER[factor] * c / BOOK_VOL[cls]


def class_drag(factor: str, cls: str, x: np.ndarray, months: np.ndarray) -> np.ndarray:
    """Monthly return drag of a class series: Sharpe drag x full-sample SD / sqrt(12)."""
    sd = float(np.nanstd(x, ddof=1))
    d = np.array([drag_sr(factor, cls, int(m)) for m in months])
    out = d * sd / math.sqrt(12)
    return np.where(np.isfinite(x), out, np.nan)


def ma_drag(ma: np.ndarray, comps: Sequence[np.ndarray], drags: Sequence[np.ndarray]) -> np.ndarray:
    """Return drag of a multi-asset composite: mean of the available components' return drags x
    SD(MA) / SD(equal-weight mean of the components)."""
    c = np.vstack(comps)
    dr = np.vstack(drags)
    have = np.isfinite(c)
    cnt = have.sum(axis=0)
    ew = np.where(cnt > 0, np.nansum(np.where(have, c, 0.0), axis=0) / np.maximum(cnt, 1), np.nan)
    mean_drag = np.where(
        cnt > 0, np.nansum(np.where(have, dr, 0.0), axis=0) / np.maximum(cnt, 1), np.nan
    )
    ok = np.isfinite(ma) & np.isfinite(ew)
    ratio = float(np.std(ma[ok], ddof=1) / np.std(ew[ok], ddof=1))
    return np.where(np.isfinite(ma), mean_drag * ratio, np.nan)


# ------------------------------------------------------------------ combinations


def combine(
    series: Sequence[np.ndarray], drags: Sequence[np.ndarray], rule: str
) -> tuple[np.ndarray, np.ndarray]:
    """(gross return, return drag) of a combination, month by month (card rules).

    A series enters in month t once it has ENTRY_MONTHS returns before t; a month needs
    MIN_SERIES entered series with a return. `ew`: equal weights; `iv`: 1 / SD of the last
    IV_WINDOW returns before t (at least ENTRY_MONTHS), normalised to sum to 1."""
    x = np.vstack(series)
    dr = np.vstack(drags)
    k, n = x.shape
    gross = np.full(n, np.nan)
    drag = np.full(n, np.nan)
    hist: list[list[float]] = [[] for _ in range(k)]
    for t in range(n):
        w = np.zeros(k)
        for i in range(k):
            if len(hist[i]) >= ENTRY_MONTHS and np.isfinite(x[i, t]):
                if rule == "ew":
                    w[i] = 1.0
                elif rule == "iv":
                    sd = float(np.std(hist[i][-IV_WINDOW:], ddof=1))
                    w[i] = 1.0 / sd if sd > 0 else 0.0
                else:
                    raise ValueError(rule)
        if (w > 0).sum() >= MIN_SERIES:
            w = w / w.sum()
            on = w > 0
            gross[t] = float(np.sum(w[on] * x[on, t]))
            drag[t] = float(np.sum(w[on] * dr[on, t]))
        for i in range(k):
            if np.isfinite(x[i, t]):
                hist[i].append(float(x[i, t]))
    return gross, drag


# ------------------------------------------------------------------ run (needs the cache)


def ym_str(m: int) -> str:
    return f"{m // 12:04d}-{m % 12 + 1:02d}"


def load() -> tuple[np.ndarray, dict[Key, np.ndarray], float]:  # pragma: no cover - cache
    from grimstrade.cache import cache_root

    try:
        base = cache_root()
    except (SystemExit, KeyError):
        base = Path("~/data/grimstrade").expanduser()
    rows = datawide2.read_xlsx_rows(base / BSV_PIN / BSV_FILE, SHEET)
    months, raw = parse_rows(rows)
    dec, scale = to_decimal(raw)
    return months, dec, scale


def build(
    months: np.ndarray, s: Mapping[Key, np.ndarray]
) -> tuple[dict[str, tuple[np.ndarray, np.ndarray, str]], list[tuple[str, str, str]]]:
    """Every series the card scores: name -> (gross, return drag, kind); and the pairs
    (candidate, comparator, group)."""
    out: dict[str, tuple[np.ndarray, np.ndarray, str]] = {}
    drags: dict[Key, np.ndarray] = {}
    for f in FACTORS:
        for c in CLASSES:
            drags[(f, c)] = class_drag(f, c, s[(f, c)], months)
            out[f"{f} {c}"] = (s[(f, c)], drags[(f, c)], "baseline" if f == "Trend" else "variant")
        md = ma_drag(s[(f, "MA")], [s[(f, c)] for c in CLASSES], [drags[(f, c)] for c in CLASSES])
        out[f"{f} MA"] = (s[(f, "MA")], md, "baseline" if f == "Trend" else "variant")
    styles = [(f, c) for f in STYLES for c in CLASSES]
    trends = [("Trend", c) for c in CLASSES]
    for name, keys, rule, kind in (
        ("combo-ew", styles, "ew", "variant"),
        ("combo-iv", styles, "iv", "variant"),
        ("trend-plus-styles-ew", styles + trends, "ew", "variant"),
        ("trend-ew", trends, "ew", "baseline"),
        ("trend-iv", trends, "iv", "baseline"),
    ):
        g, d = combine([s[k] for k in keys], [drags[k] for k in keys], rule)
        out[name] = (g, d, kind)
    pairs: list[tuple[str, str, str]] = []
    for f in STYLES:
        for c in CLASSES:
            pairs.append((f"{f} {c}", f"Trend {c}", "class"))
    for f in STYLES:
        pairs.append((f"{f} MA", "Trend MA", "multi-asset"))
    pairs += [
        ("combo-ew", "trend-ew", "combination"),
        ("combo-iv", "trend-iv", "combination"),
        ("trend-plus-styles-ew", "trend-ew", "combination"),
    ]
    return out, pairs


def net(series: tuple[np.ndarray, np.ndarray, str], mult: float) -> np.ndarray:
    return series[0] - mult * series[1]


def run(log: bool) -> None:  # pragma: no cover - needs the cache
    months, s, scale = load()
    allser, pairs = build(months, s)
    idx_cache: dict[int, np.ndarray] = {}

    def idx_for(n: int) -> np.ndarray:
        if n not in idx_cache:
            idx_cache.clear()  # one array at a time (memory)
            idx_cache[n] = stationary_indices(n, BOOT_DRAWS, BOOT_BLOCK, SEED)
        return idx_cache[n]

    res: list[dict[str, object]] = []
    for cand, comp, group in pairs:
        row: dict[str, object] = {"candidate": cand, "comparator": comp, "group": group}
        for label, mult in (("gross", 0.0), ("x1", 1.0), ("x2", 2.0)):
            a, b = net(allser[cand], mult), net(allser[comp], mult)
            ok = np.isfinite(a) & np.isfinite(b)
            row[label] = compare(a, b, months, idx_for(int(ok.sum())))
        c1 = row["x1"]
        assert isinstance(c1, dict)
        row["verdict"] = verdict(c1)
        row["negative"] = negative_label(c1)
        res.append(row)
    base: list[dict[str, object]] = []
    for name, ser in allser.items():
        if ser[2] != "baseline":
            continue
        x = net(ser, 1.0)
        ok = np.isfinite(x)
        m = months[ok]
        base.append(
            {
                "name": name,
                "first": int(m[0]),
                "last": int(m[-1]),
                "n": int(ok.sum()),
                "sr_x1": sharpe(x[ok]),
                "sr_gross": sharpe(ser[0][ok]),
                "maxdd": max_dd(x[ok]),
            }
        )
    payload = {
        "idea": IDEA,
        "pin": BSV_PIN,
        "unit_scale": scale,
        "pairs": res,
        "baselines": base,
        "bars": {"pick_z": PICK_Z, "onc_z": ONC_Z, "mech_z": MECH_Z, "close_edge": CLOSE_EDGE},
    }
    RESULT_JSON.write_text(json.dumps(payload, indent=1) + "\n")
    RESULT_MD.write_text(render(payload))
    if log:
        append_rows(payload)
    print(summary(payload))


def _f(x: object, nd: int = 2, sign: bool = True) -> str:
    v = float(x)  # type: ignore[arg-type]
    return f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}"


def render(p: Mapping[str, object]) -> str:  # pragma: no cover - formatting
    lines = [
        "# bsv-bar-1 results (statistics only; written by `research/lib/bsvbar1.py`)",
        "",
        "Card `research/cards/bsv-bar-1.md`. Data: Baltussen, Swinkels and Van Vliet (2021),",
        "doi 10.1016/j.jfineco.2021.06.030; dataset doi 10.25397/eur.14237024.v1 (CC BY 4.0).",
        f"Bars: pick z >= {PICK_Z} (ONC end {ONC_Z}), mechanism z >= {MECH_Z}; cleaner negative:",
        f"d + 1.645 SE < +{CLOSE_EDGE}. Annual Sharpe of monthly returns x sqrt(12).",
        "",
        "## Candidates against trend on the same instruments (1x costs decide)",
        "",
        "| Candidate | Comparator | Months | SR cand | SR comp | rho | d | SE | z (1x) | z gross"
        " | z 2x | d new sample | d replication | alpha IR (NW t) | Verdict | Negative |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|",
    ]
    pairs = p["pairs"]
    assert isinstance(pairs, list)
    for r in pairs:
        c, g, x2 = r["x1"], r["gross"], r["x2"]
        lines.append(
            f"| {r['candidate']} | {r['comparator']} | {c['n']} ({ym_str(c['first'])}.."
            f"{ym_str(c['last'])}) | {_f(c['sr_cand'])} | {_f(c['sr_comp'])} | {_f(c['rho'])} | "
            f"{_f(c['d'])} | {_f(c['se'], 3, False)} | {_f(c['z'])} | {_f(g['z'])} | "
            f"{_f(x2['z'])} | {_f(c['d_new'])} | {_f(c['d_repl'])} | {_f(c['alpha_ir'])} "
            f"({_f(c['alpha_t'])}) | {r['verdict']} | {r['negative']} |"
        )
    lines += [
        "",
        "## Comparators (1x costs)",
        "",
        "| Series | Months | SR 1x | SR gross | Max DD |",
        "|---|---:|---:|---:|---:|",
    ]
    base = p["baselines"]
    assert isinstance(base, list)
    for b in base:
        lines.append(
            f"| {b['name']} | {b['n']} ({ym_str(b['first'])}..{ym_str(b['last'])}) | "
            f"{_f(b['sr_x1'])} | {_f(b['sr_gross'])} | {100 * b['maxdd']:.1f}% |"
        )
    return "\n".join(lines) + "\n"


def summary(p: Mapping[str, object]) -> str:  # pragma: no cover - formatting
    pairs = p["pairs"]
    assert isinstance(pairs, list)
    out = []
    for r in pairs:
        c = r["x1"]
        out.append(
            f"{r['candidate']:24s} d {c['d']:+.2f} z {c['z']:+.2f} (gross {r['gross']['z']:+.2f}, "
            f"2x {r['x2']['z']:+.2f}) new {c['d_new']:+.2f} repl {c['d_repl']:+.2f} "
            f"up95 {c['upper95']:+.2f} {r['verdict']} / {r['negative']}"
        )
    return "\n".join(out)


def _date_first(m: int) -> str:
    return date(m // 12, m % 12 + 1, 1).isoformat()


def _date_last(m: int) -> str:
    y, mo = m // 12, m % 12 + 1
    nxt = date(y + (mo == 12), mo % 12 + 1, 1)
    return date.fromordinal(nxt.toordinal() - 1).isoformat()


def tries_rows(p: Mapping[str, object], stamp: str) -> list[str]:
    """Eleven-cell rows, no vertical bar inside a cell."""
    rows: list[str] = []
    base = p["baselines"]
    pairs = p["pairs"]
    assert isinstance(base, list) and isinstance(pairs, list)
    for b in base:
        rows.append(
            f"| {stamp} | {IDEA} | {b['name']} (BSV comparator, 1x costs, monthly x sqrt12) | "
            f"baseline | train | {_date_first(b['first'])} | {_date_last(b['last'])} | "
            f"{b['sr_x1']:.2f} | - | {100 * b['maxdd']:.1f}% | - |"
        )
    for r in pairs:
        c, g, x2 = r["x1"], r["gross"], r["x2"]
        rows.append(
            f"| {stamp} | {IDEA} | {r['candidate']} vs {r['comparator']} (1x costs): d "
            f"{c['d']:+.2f} SE {c['se']:.3f} z {c['z']:+.2f} (gross {g['z']:+.2f}, 2x "
            f"{x2['z']:+.2f}); d new sample {c['d_new']:+.2f}, replication {c['d_repl']:+.2f}; "
            f"alpha IR {c['alpha_ir']:+.2f} t {c['alpha_t']:+.2f}; {r['verdict']}, "
            f"{r['negative']} | variant | train | {_date_first(c['first'])} | "
            f"{_date_last(c['last'])} | {c['sr_cand']:.2f} | - | {100 * c['maxdd_cand']:.1f}% | - |"
        )
    for r in pairs:
        if r["group"] != "combination":
            continue
        for label, name in (("gross", "gross (no costs)"), ("x2", "2x costs")):
            c = r[label]
            rows.append(
                f"| {stamp} | {IDEA} | {r['candidate']} vs {r['comparator']}, {name}: d "
                f"{c['d']:+.2f} z {c['z']:+.2f} | robustness | train | "
                f"{_date_first(c['first'])} | {_date_last(c['last'])} | {c['sr_cand']:.2f} | - | "
                f"{100 * c['maxdd_cand']:.1f}% | - |"
            )
    for row in rows:
        assert row.count("|") == 12, row
    return rows


def append_rows(p: Mapping[str, object]) -> None:  # pragma: no cover - writes the log
    stamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")
    text = TRIES.read_text()
    if not text.endswith("\n"):
        text += "\n"
    TRIES.write_text(text + "\n".join(tries_rows(p, stamp)) + "\n")


if __name__ == "__main__":  # pragma: no cover
    run(log="--log" in sys.argv[1:])
