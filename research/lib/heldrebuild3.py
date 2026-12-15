"""Lane held-rows-rebuild-3: cure check for the held BEA rows W96, W97, W102 and W48.

Card: research/cards/held-rows-rebuild-3.md (pushed before any number). Each gate's original
design (its own code: rows, outcome, controls, lags, dose rule, shifts, surrogates, seed) is re-run
with its BEA input read from bea-fetch-1's cached BEA tables instead of the P8 copy. Cured if and
only if the same row months come out and |t_open - t_recorded| < 1e-10 (gate-power-cure-1's bar).

    # open run (flag unset): the full gate on the BEA tables -> results/<lane>-open.json
    uv run python -I research/lib/p8audit.py research/lib/heldrebuild3.py open
    # one reproduction per gate on its P8 path, compared with the open run (counts and t only)
    GRIMSTRADE_P8_REPRODUCE=W96 uv run python -I research/lib/p8audit.py \
        research/lib/heldrebuild3.py p8 W96
    uv run python -I research/lib/p8audit.py research/lib/heldrebuild3.py report
"""

from __future__ import annotations

import json
import sys
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

RESULTS = HERE.parent / "results"
LANE = "held-rows-rebuild-3"
BEA = "bea-fetch-1/2026-12-09/tables"
BAR = 1e-10
Tab = dict[Any, Any]  # month-keyed market tables (wide27 / wide28 parsers)
GIDS = ("W96", "W97", "W102", "W48")
STOCK_SCALE = 1000.0  # BEA Fixed Assets 7.1 is in billions; the P8 copy W102 read was in millions
SPLICE_MAIN = (1997, 1)  # W48: ratio-link at the first NAICS month (card, deciding)
SPLICE_SHOWN = (1997, 12)  # shown, not deciding

# (table stem, line number, label as BEA prints it): checked when the tables are read
LINES: dict[str, tuple[tuple[str, str, str], ...]] = {
    "W96": (
        ("nipa-2.6-m", "3", "Wages and salaries"),
        ("nipa-2.6-m", "29", "Personal consumption expenditures"),
    ),
    "W97": (
        ("nipa-2.4.5-a", "50", "Housing"),
        ("nipa-2.4.5-a", "1", "Personal consumption expenditures"),
    ),
    "W102": (
        ("nipa-3.9.5-q", "3", "Gross investment<sup>2</sup>"),
        ("fa-7.1-a", "1", "Government fixed assets <sup>1</sup>"),
    ),
    "W48": (
        ("underlying-1AU2-m", "1", "Manufacturing and trade"),
        ("underlying-1BU-m", "1", "Manufacturing and trade industries"),
    ),
}


# ------------------------------------------------------------------ pure pieces


def period_date(p: str) -> date:
    """A BEA period label as the first day of its period, the way the P8 CSVs dated them:
    '1947' -> 1947-01-01, '1947Q3' -> 1947-07-01, '1959M02' -> 1959-02-01."""
    if "Q" in p:
        y, q = p.split("Q")
        return date(int(y), 3 * (int(q) - 1) + 1, 1)
    if "M" in p:
        y, m = p.split("M")
        return date(int(y), int(m), 1)
    return date(int(p), 1, 1)


def dated(s: Mapping[str, float], scale: float = 1.0) -> dict[date, float]:
    return {period_date(p): v * scale for p, v in s.items()}


def splice(old: Mapping[int, float], new: Mapping[int, float], link: int) -> dict[int, float]:
    """Ratio-link at month `link`: `new` from `link` on, `old` x new(link) / old(link) before."""
    c = new[link] / old[link]
    out = {m: v * c for m, v in old.items() if m < link}
    out.update({m: v for m, v in new.items() if m >= link})
    return out


def compare(a: Mapping[int, float], b: Mapping[int, float], rows: Sequence[int],
            rows_b: Sequence[int]) -> dict[str, Any]:  # fmt: skip
    """Rows in common / only in one, and how many common rows' doses differ (> 1e-12)."""
    ra, rb = set(rows), set(rows_b)
    common = sorted(ra & rb)
    diffs = [abs(a[m] - b[m]) for m in common if m in a and m in b]
    return {
        "common": len(common),
        "only_open": len(ra - rb),
        "only_recorded": len(rb - ra),
        "dose_differ": sum(1 for x in diffs if x > 1e-12),
        "dose_max_abs_diff": max(diffs) if diffs else None,
    }


# ------------------------------------------------------------------ inputs (need the cache)


def _root() -> Path:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    return cache_root()


def bea_series(gid: str) -> list[dict[str, float]]:  # pragma: no cover - needs the cache
    import beafetch1

    root = _root()
    out = []
    for stem, line, label in LINES[gid]:
        t = beafetch1.table_of((root / BEA / f"{stem}.json").read_bytes())
        got = {ln: lab for ln, lab, _, _ in beafetch1.lines(t)}
        if got.get(line) != label:
            raise ValueError(f"{stem} line {line}: label {got.get(line)!r}, expected {label!r}")
        out.append(beafetch1.series(t, line))
    return out


def market(
    root: Path,
) -> tuple[Tab, Tab]:  # pragma: no cover - needs the cache
    from snaps import FRENCH_PIN
    from wide27 import parse_factors
    from wide28 import parse_daily

    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip") as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip") as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    return mkt, daily


# ------------------------------------------------------------------ the gates (their own code)


@dataclass
class Design:
    gid: str
    rows: dict[int, Any]
    dose: dict[int, float]
    spec: Any  # wide28.Spec of the gate
    run: Callable[[], dict[str, Any]]  # the full gate: b, t, n, ranks, pass


def design_w96(wages_s: Mapping[date, float], pce_s: Mapping[date, float],
               mkt: Tab, daily: Tab) -> Design:  # fmt: skip  # pragma: no cover
    from wide28 import Spec, build
    from wide55 import Gate, m_end, m_label, mi, run_gate
    from wide58 import SEED96, SHIFTS, monthly, wage_dose

    wages, pce = monthly(wages_s), monthly(pce_s)
    share = {k: wages[k] / pce[k] for k in wages if k in pce}
    d = wage_dose(share)
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=mi(1977, 8), last=mi(2025, 8))
    rows = build(mkt, daily, spec)
    g = Gate("W96", "wage-cover", rows, d, SEED96, SHIFTS, spec, 1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip
    return Design("W96", rows, d, spec, lambda: run_gate(g))


def design_w97(hous_s: Mapping[date, float], pce_s: Mapping[date, float],
               mkt: Tab, daily: Tab) -> Design:  # fmt: skip  # pragma: no cover
    from wide28 import Spec, build
    from wide55 import Gate, m_end, m_label, run_gate
    from wide59 import ROWS97, SEED97, SHIFTS, annual, shelter_dose

    hous, pce = annual(hous_s), annual(pce_s)
    share = {y: hous[y] / pce[y] for y in hous if y in pce}
    d = shelter_dose(share)
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS97[0], last=ROWS97[1])
    rows = build(mkt, daily, spec)
    g = Gate("W97", "shelter-share", rows, d, SEED97, SHIFTS, spec, -1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip
    return Design("W97", rows, d, spec, lambda: run_gate(g))


def design_w102(gi_s: Mapping[date, float], kg_s: Mapping[date, float],
                mkt: Tab, daily: Tab) -> Design:  # fmt: skip  # pragma: no cover
    from wide28 import Spec, build
    from wide55 import Gate, m_end, m_label, run_gate
    from wide61 import ROWS102, SEED102, SHIFTS, quarter_dose, rate_over_stock, to_q

    gi, kg = to_q(gi_s), {d.year: v for d, v in kg_s.items()}
    d = quarter_dose(rate_over_stock(gi, kg), stock=True)
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS102[0], last=ROWS102[1])
    rows = build(mkt, daily, spec)
    g = Gate("W102", "public-capital", rows, d, SEED102, SHIFTS, spec, +1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip
    return Design("W102", rows, d, spec, lambda: run_gate(g))


def design_w48(inv: Mapping[int, float], mkt: Tab, daily: Tab) -> Design:  # pragma: no cover
    """wide31.main('w48')'s gate part, unchanged (lag 2, seed 2748, rows 1991-01 .. 2024-07)."""
    import gatenull2
    from wide27 import acf1, mi
    from wide28 import Spec, build, fit
    from wide29 import neg_rank, passes_neg
    from wide30 import reindex
    from wide31 import LAST, N_SURR, SHIFTS, w48_dose

    lag, seed = 2, 2748
    inv = {m: v for m, v in inv.items() if m <= LAST}
    dose = reindex(w48_dose(inv), lag)
    first, last = mi(1991, 1) + lag, mi(2024, 7) + lag
    full = sorted(dose)
    spec = Spec(h=12, lags=12, first=first, last=last)
    grows = {m: r for m, r in build(mkt, daily, spec).items() if m in dose}

    def run() -> dict[str, Any]:
        acf = acf1(dose, full)
        dv = np.array([dose[m] for m in full])
        endgap = abs(dv[-1] - dv[0]) / dv.std(ddof=1)
        family = "iaaft" if endgap > 1 else "phase"
        gating = acf >= 0.8
        sur = gatenull2.surrogate_doses(dose, family, N_SURR, seed)
        b, t, n = fit(grows, dose, spec)
        ts_shift = [fit(grows, dose, spec, k)[1] for k in SHIFTS]
        ts_surr = [fit(grows, s, spec)[1] for s in sur]
        r_shift, r_surr = neg_rank(t, ts_shift), neg_rank(t, ts_surr)
        ok = passes_neg(b, t, r_shift, r_surr if gating else None)
        return {"b": b, "t": t, "n": n, "fam": family, "gating": gating,
                "r_shift": r_shift, "r_surr": r_surr, "pass": ok}  # fmt: skip

    return Design("W48", grows, dose, spec, run)


def open_design(gid: str, mkt: Tab, daily: Tab, link: tuple[int, int] = SPLICE_MAIN) -> Design:
    """The gate's design on the BEA tables (card mapping)."""  # pragma: no cover
    a, b = bea_series(gid)
    if gid == "W96":
        return design_w96(dated(a), dated(b), mkt, daily)
    if gid == "W97":
        return design_w97(dated(a), dated(b), mkt, daily)
    if gid == "W102":
        return design_w102(dated(a), dated(b, STOCK_SCALE), mkt, daily)
    from wide27 import mi

    def months(s: Mapping[str, float]) -> dict[int, float]:
        return {mi(d.year, d.month): v for d, v in dated(s).items()}

    return design_w48(splice(months(a), months(b), mi(*link)), mkt, daily)


def p8_design(gid: str, mkt: Tab, daily: Tab) -> Design:  # pragma: no cover - P8, flagged
    """The gate's design on its P8 copy, read exactly as the gate's code reads it (behind
    `snaps.p8_guard`: refused unless GRIMSTRADE_P8_REPRODUCE names the gate)."""
    import p8sub
    from snaps import p8_guard, p8path
    from wide58 import parse_p8_csv

    root = _root()
    if gid == "W96":
        import wide58

        rd = [parse_p8_csv(p8_guard(root / p, reader="wide58").read_text())
              for p in (wide58.P8_WAGES, wide58.P8_PCE)]  # fmt: skip
        return design_w96(rd[0], rd[1], mkt, daily)
    if gid == "W97":
        import wide59

        rd = [parse_p8_csv(p8sub.read_copy(root, f"{wide59.P8}/{s}.csv"))
              for s in ("BEA DHSGRC annual", "BEA DPCERC annual")]  # fmt: skip
        return design_w97(rd[0], rd[1], mkt, daily)
    if gid == "W102":
        import wide61

        names = ("BEA A782RC quarterly", "BEA government net capital stock annual")
        paths = [root / p8path(f"{wide61.P8}/{s}.csv") for s in names]
        rd = [parse_p8_csv(p8_guard(p, reader="wide61").read_text()) for p in paths]
        return design_w102(rd[0], rd[1], mkt, daily)
    import wide31

    inv = wide31.parse_p8(p8_guard(root / wide31.INVENTORY, "W48").read_text())
    return design_w48(inv, mkt, daily)


def recorded(gid: str) -> dict[str, Any]:
    """gate-power-2's capture of the gate's true fit (full-precision t, n), as recorded."""
    d = json.loads((RESULTS / "gate-power.json").read_text())["gates"]
    seq = d.values() if isinstance(d, dict) else d
    g = next(x for x in seq if x.get("gid") == gid)
    return {"t": g["t"], "n": g["n"]}


def _short(r: Mapping[str, Any]) -> dict[str, Any]:
    keep = ("b", "t", "n", "fam", "gating", "r_shift", "r_surr", "r_oth", "pass")
    return {k: (bool(r[k]) if k in ("gating", "pass") else r[k]) for k in keep if k in r}


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    from wide27 import ym

    mode = argv[0] if argv else ""
    root = _root()
    mkt, daily = market(root)
    if mode == "open":
        out: dict[str, Any] = {}
        for gid in GIDS:
            ds = open_design(gid, mkt, daily)
            r = _short(ds.run())
            rec = recorded(gid)
            rows = sorted(m for m in ds.rows if m in ds.dose)
            r.update({
                "rows_first": ym(rows[0]), "rows_last": ym(rows[-1]),
                "t_recorded": rec["t"], "n_recorded": rec["n"],
                "gap": abs(r["t"] - rec["t"]),
            })  # fmt: skip
            out[gid] = r
            print(gid, {k: v for k, v in r.items()})
        ds = open_design("W48", mkt, daily, SPLICE_SHOWN)
        r = _short(ds.run())
        r["gap"] = abs(r["t"] - recorded("W48")["t"])
        out["W48-splice-1997-12 (shown)"] = r
        print("W48 shown splice", r)
        (RESULTS / f"{LANE}-open.json").write_text(json.dumps(out, indent=1) + "\n")
        return
    if mode == "p8":
        gid = argv[1]
        ds_p8, ds_open = p8_design(gid, mkt, daily), open_design(gid, mkt, daily)
        from wide28 import fit

        b8, t8, n8 = fit(ds_p8.rows, ds_p8.dose, ds_p8.spec)
        rows8 = sorted(m for m in ds_p8.rows if m in ds_p8.dose)
        rows_o = sorted(m for m in ds_open.rows if m in ds_open.dose)
        common = sorted(set(rows8) & set(rows_o))
        sub = {m: ds_open.rows[m] for m in common}
        t_common = fit(sub, ds_open.dose, ds_open.spec)[1]
        res = {
            "t_p8_rerun": t8, "n_p8_rerun": n8,
            "rerun_gap_to_recorded": abs(t8 - recorded(gid)["t"]),
            **compare(ds_open.dose, ds_p8.dose, rows_o, rows8),
            "t_open_on_common_rows": t_common,
        }  # fmt: skip
        print(gid, res)
        p = RESULTS / f"{LANE}-p8.json"
        allres = json.loads(p.read_text()) if p.exists() else {}
        allres[gid] = res
        p.write_text(json.dumps(allres, indent=1, sort_keys=True) + "\n")
        return
    raise SystemExit("usage: heldrebuild3.py open | p8 <gid>")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
