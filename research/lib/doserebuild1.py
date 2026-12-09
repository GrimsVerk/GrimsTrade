"""Lane dose-rebuild-1: W81, W90 and W100 doses rebuilt from their publishers (card
research/cards/dose-rebuild-1.md, pushed before any number; record research/dose-rebuild-1.md).

Each gate's frozen code path (`wide50`, `wide55`, `wide60`) is run once more with publisher inputs
in place of the P8 copies, and the rebuilt dose is compared with the P8-based one (statistics
only). The P8 copies are read here only as the re-source checker's reproduction proof
(DECISIONS 2026-12-08 (3)); nothing new is built on them. Verdicts are not re-decided.

    uv run python -I research/lib/doserebuild1.py fetch   # Philadelphia Fed RTDS, French -> cache
    uv run python -I research/lib/doserebuild1.py         # comparisons and re-runs -> results/
"""

from __future__ import annotations

import math
import subprocess
import sys
import time
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
from snaps import p8_guard  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)

SNAP = "2026-12-08"
PHIL_DIR = f"dose-rebuild-1/phil/{SNAP}"
FRENCH_DIR = f"dose-rebuild-1/french/{SNAP}"
PHIL_URL = (
    "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/"
    "data-files/xlsx/{name}"
)
PHIL_FILES = ("cumMvMd.xlsx", "pcpiMvMd.xlsx")  # capacity utilisation (W81), CPI-U SA (W90)
FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{name}"
FRENCH_FILES = ("F-F_Research_Data_Factors_CSV.zip", "F-F_Research_Data_Factors_daily_CSV.zip")
AGENT = "research-script"  # generic, no contact
VINTAGE_DAY = 15  # RTDS vintages are dated the middle of their month
FAR = date(9999, 12, 31)

Series = dict[int, float]


# --- comparison statistics ---


def match_stats(a: Mapping[int, float], b: Mapping[int, float]) -> dict[str, object]:
    """Coverage and agreement of two month-indexed series (a = P8-based, b = publisher)."""
    both = sorted(set(a) & set(b))
    out: dict[str, object] = {
        "n_a": len(a),
        "n_b": len(b),
        "both": len(both),
        "only_a": len(set(a) - set(b)),
        "only_b": len(set(b) - set(a)),
        "first_a": min(a) if a else None,
        "last_a": max(a) if a else None,
        "first_b": min(b) if b else None,
        "last_b": max(b) if b else None,
    }
    if len(both) >= 3:
        x = np.array([a[m] for m in both])
        y = np.array([b[m] for m in both])
        d = np.abs(x - y)
        i = int(np.argmax(d))
        out |= {
            "corr": float(np.corrcoef(x, y)[0, 1]),
            "maxabs": float(d[i]),
            "maxabs_at": both[i],
            "meanabs": float(d.mean()),
            "n_diff": int(np.sum(d > 1e-9)),
        }
    return out


def label(m: int | None) -> str:
    if m is None:
        return "-"
    y, mo = divmod(m, 12)
    return f"{y}-{mo + 1:02d}"


def stats_line(name: str, s: Mapping[str, object]) -> str:
    head = (
        f"{name}: P8-based {s['n_a']} months ({label(s['first_a'])} .. {label(s['last_a'])}), "  # type: ignore[arg-type]
        f"publisher {s['n_b']} ({label(s['first_b'])} .. {label(s['last_b'])}); "  # type: ignore[arg-type]
        f"in both {s['both']}, P8-based only {s['only_a']}, publisher only {s['only_b']}"
    )
    if "corr" not in s:
        return head
    return head + (
        f"; corr {float(s['corr']):.6f}, max abs diff {float(s['maxabs']):.4g} "  # type: ignore[arg-type]
        f"({label(s['maxabs_at'])}), mean abs diff {float(s['meanabs']):.4g}, "  # type: ignore[arg-type]
        f"months differing (> 1e-9) {s['n_diff']}"
    )


# --- RTDS vintages as P8-style records (W90) ---


def rtds_raw(
    vint: Mapping[int, Mapping[int, float]], day: int = VINTAGE_DAY
) -> list[dict[str, str]]:
    """RTDS vintages {vintage month: {obs month: value}} -> records in the form
    `macro.vintage_records(raw=...)` reads: one record per (vintage, observation), realtime
    start the `day`-th of the vintage month, end the day before the next vintage's start (the
    last vintage open-ended). A value unchanged from the previous vintage still gets its own
    record; `macro.vintage_feature` only reads the snapshot current on each day."""
    vs = sorted(v for v in vint if vint[v])
    starts = {v: date(v // 12, v % 12 + 1, day) for v in vs}
    out = []
    for i, v in enumerate(vs):
        end = starts[vs[i + 1]] - timedelta(days=1) if i + 1 < len(vs) else FAR
        for obs, x in sorted(vint[v].items()):
            out.append(
                {
                    "date": date(obs // 12, obs % 12 + 1, 1).isoformat(),
                    "realtime_start": starts[v].isoformat(),
                    "realtime_end": end.isoformat(),
                    "value": repr(float(x)),
                }
            )
    return out


def parse_rtds(rows: Sequence[Sequence[object]], prefix: str) -> dict[int, dict[int, float]]:
    """RTDS monthly-vintage sheet (first row DATE, <PREFIX>YYMM ..., first column `YYYY:MM`)."""
    import re

    from wide27 import mi

    pat = re.compile(rf"^{prefix}(\d{{2}})M(\d{{1,2}})$")
    cols: dict[int, int] = {}
    for i, c in enumerate(rows[0]):
        mt = pat.match(str(c))
        if mt:
            yy, mm = int(mt.group(1)), int(mt.group(2))
            cols[i] = mi(1900 + yy if yy >= 47 else 2000 + yy, mm)
    out: dict[int, dict[int, float]] = {v: {} for v in cols.values()}
    for r in rows[1:]:
        if not r or ":" not in str(r[0]):
            continue
        y, m = str(r[0]).split(":")
        ref = mi(int(y), int(m.lstrip("M")))
        for i, v in cols.items():
            if i < len(r):
                x = r[i]
                if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(x):
                    out[v][ref] = float(x)
    return out


# --- fetch ---


def _curl(url: str) -> bytes:  # pragma: no cover - network
    from p8exit import refuse

    refuse(url)
    cmd = ["curl", "-sS", "-f", "-m", "180", "-A", AGENT, url]
    data = subprocess.run(cmd, check=True, capture_output=True).stdout
    if data[:2] != b"PK":  # an xlsx or zip; the RTDS serves an HTML page for a wrong name
        raise ValueError(f"{url}: not a zip/xlsx ({len(data)} bytes)")
    return data


def fetch() -> None:  # pragma: no cover - network
    from grimstrade.cache import cache_root, write_once

    root = cache_root()
    todo = [(f"{PHIL_DIR}/{n}", PHIL_URL.format(name=n)) for n in PHIL_FILES]
    todo += [(f"{FRENCH_DIR}/{n}", FRENCH_URL.format(name=n)) for n in FRENCH_FILES]
    for rel, url in todo:
        if (root / rel).exists():
            continue
        write_once(root, rel, _curl(url), url)
        print(rel, (root / rel).stat().st_size, flush=True)
        time.sleep(2.0)


# --- gate re-runs ---


def gate_line(gid: str, r: Mapping[str, object], sign: int) -> str:
    return (
        f"{gid}: b {float(r['b']):+.5f}, NW t {float(r['t']):+.2f}, n {r['n']}; rank among 41 "  # type: ignore[arg-type]
        f"shifted {r['r_shift']}, among 41 {r['fam']} surrogates {r['r_surr']} (gating "
        f"{r['gating']}), {r['other']} {r['r_oth']} (shown); predicted sign "
        f"{'+' if sign > 0 else '-'}; pass {r['pass']}"
    )


def w100(root: Path) -> list[str]:  # pragma: no cover - needs the cache
    import p8sub
    import wide60 as w
    from snaps import FRENCH_PIN, p8path
    from wide27 import mi, parse_factors
    from wide28 import Spec, build, parse_daily
    from wide55 import Gate, m_end, m_label, run_gate
    from wide58 import monthly, parse_p8_csv

    ids = ("H.8 B1072NCBAM", "H.8 B1058NCBAM", "H.8 B3094NCBAM")
    old = {
        s: monthly(
            parse_p8_csv(p8_guard(root / p8path(f"{w.P8}/{s}.csv"), "W100").read_text()), 10**9
        )
        for s in ids
    }
    new = {s: monthly(parse_p8_csv(p8sub.read_copy(root, f"{w.P8}/{s}.csv")), 10**9) for s in ids}
    d_old = w.gap_dose(w.combine(old, w.noncore_share))
    d_new = w.gap_dose(w.combine(new, w.noncore_share))
    out = [
        stats_line(f"H.8 {p8sub.SOURCES[s].name} (input series)", match_stats(old[s], new[s]))
        for s in ids
    ]
    out.append(stats_line("W100 dose (all months)", match_stats(d_old, d_new)))
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip") as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip") as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=w.ROWS100[0], last=w.ROWS100[1])
    rows = build(mkt, daily, spec)
    on = {m: d_old[m] for m in rows if m in d_old}
    nn = {m: d_new[m] for m in rows if m in d_new}
    out.append(stats_line("W100 dose (gate rows)", match_stats(on, nn)))
    for tag, d in (("P8-based", d_old), ("publisher", d_new)):
        g = Gate(
            "W100",
            "noncore-funding",
            rows,
            d,
            w.SEED100,
            w.SHIFTS,
            spec,
            -1,
            m_label,
            lambda m: m_end(m + 1),
        )
        out.append(f"re-run, {tag} dose: " + gate_line("W100", run_gate(g), -1))
    _ = mi
    return out


def w90(root: Path) -> list[str]:  # pragma: no cover - needs the cache
    import macro
    import wide55 as w
    from datawide2 import read_xlsx_rows
    from snaps import DATAHUB_GOLD_PIN
    from wide28 import Spec
    from wide55 import Gate, m_end, m_label, mi, run_gate

    vint = parse_rtds(read_xlsx_rows(root / PHIL_DIR / "pcpiMvMd.xlsx"), "PCPI")
    vs = sorted(v for v in vint if vint[v])
    lags = [v - max(vint[v]) for v in vs]
    out = [
        f"RTDS CPI vintages {len(vs)} ({m_label(vs[0])} .. {m_label(vs[-1])}); first vintage "
        f"history {m_label(min(vint[vs[0]]))} .. {m_label(max(vint[vs[0]]))}; vintage month minus "
        f"newest observation: " + str({k: lags.count(k) for k in sorted(set(lags))})
    ]
    first, last = mi(1966, 6), mi(2025, 8)
    nom_old, inf_old = w.real_yield_parts(first, last)  # 10-year yield (H.15), P8 vintage CPI y/y
    cpi_new = macro.vintage_feature(
        macro.vintage_records("BLS CUSR0000SA0", raw=rtds_raw(vint)), macro.yoy
    )
    dgs = macro.market_feature(macro.market_records("H.15 RIFLGFCY10_N.B"), macro.last_value)
    nom_new, inf_new = {}, {}
    for m in range(first, last + 1):
        a, b = dgs.at(m_end(m)), cpi_new.at(m_end(m))
        if not (math.isnan(a) or math.isnan(b)):
            nom_new[m], inf_new[m] = a, b
    d_old = {m: nom_old[m] - inf_old[m] for m in nom_old}
    d_new = {m: nom_new[m] - inf_new[m] for m in nom_new}
    out.append(
        stats_line("CPI y/y as known (P8 vintages vs RTDS vintages)", match_stats(inf_old, inf_new))
    )
    out.append(stats_line("W90 dose (all months)", match_stats(d_old, d_new)))
    gold = w.parse_gold((root / f"{DATAHUB_GOLD_PIN}/monthly.csv").read_text())
    rows = w.gold_rows(gold, mi(1975, 1), mi(2025, 8))
    out.append(
        stats_line(
            "W90 dose (gate rows)",
            match_stats(
                {m: d_old[m] for m in rows if m in d_old}, {m: d_new[m] for m in rows if m in d_new}
            ),
        )
    )
    for cut in (mi(1999, 12), mi(2025, 8)):
        sel_o = {m: x for m, x in inf_old.items() if m <= cut and m >= mi(1975, 1)}
        sel_n = {m: x for m, x in inf_new.items() if m <= cut and m >= mi(1975, 1)}
        s = match_stats(sel_o, sel_n)
        out.append(
            f"CPI y/y rows 1975-01 .. {m_label(cut)}: months differing by more than "
            f"0.05 pp {sum(1 for m in sel_o if m in sel_n and abs(sel_o[m] - sel_n[m]) > 0.05)}"
            f" of {s['both']}"
        )
    spec = Spec(h=1, lags=2, ctrl=("c1", "c12", "v12"), first=0, last=10**9)
    for tag, d in (("P8-based", d_old), ("publisher", d_new)):
        g = Gate(
            "W90", "hoard-cost", rows, d, w.SEED90, w.SHIFTS90, spec, 1, m_label, lambda m: m_end(m)
        )
        out.append(f"re-run, {tag} dose: " + gate_line("W90", run_gate(g), 1))
    return out


def w81(root: Path) -> list[str]:  # pragma: no cover - needs the cache
    import gatenull2
    import p8sub
    import wide50 as w
    from datawide2 import read_xlsx_rows
    from snaps import FRENCH_PIN
    from wide27 import mi, parse_factors
    from wide28 import build, fit, parse_daily
    from wide32 import neg_rank, passes_neg
    from wide46 import acf1_of
    from wide49 import with_control

    vint = w.parse_vintages(read_xlsx_rows(root / PHIL_DIR / "cumMvMd.xlsx"))
    out = [
        f"RTDS capacity-utilisation vintages {len(vint)} ({label(min(vint))} .. {label(max(vint))})"
    ]
    g_all, _, lag = w.asknown(vint, mi(1958, 1), w.ROWS[1])
    gap = {m: x for m, x in g_all.items() if m >= w.DOSE_FIRST}
    dose = w.hinge(gap)
    full = sorted(dose)
    dv = np.array([dose[m] for m in full])
    out.append(
        f"gap rows {label(min(g_all))} .. {label(max(g_all))}: {len(g_all)}; dose series "
        f"{label(full[0])} .. {label(full[-1])}: {len(full)}; hinge mean {dv.mean():.3f}, SD "
        f"{dv.std(ddof=1):.3f}, acf1 {acf1_of(dose):.3f} (published: 801 gap rows 1958-01 .. "
        "2024-09; dose 1970-12 .. 2024-09: 646; mean 1.137, SD 1.370, acf1 0.958)"
    )

    def cur(sid: str) -> Series:
        return {mi(d.year, d.month): v for d, v in p8sub.load(sid, root).items()}

    for fr_tag, fr in (
        ("French fresh 2026-12-08", FRENCH_DIR),
        ("French pin 2026-11-12", FRENCH_PIN),
    ):
        with zipfile.ZipFile(root / f"{fr}/F-F_Research_Data_Factors_CSV.zip") as z:
            mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
        with zipfile.ZipFile(root / f"{fr}/F-F_Research_Data_Factors_daily_CSV.zip") as z:
            daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
        mkt = {m: x for m, x in mkt.items() if m <= mi(2025, 10)}  # wide-50 read up to 2025-10
        base_rows = {m: r for m, r in build(mkt, daily, w.BASE).items() if m in dose}
        rows = with_control(base_rows, "gap", gap)
        rm = sorted(rows)
        hv = np.array([dose[m] for m in rm])
        bb, t, nn = fit(rows, dose, w.SPEC)
        ts_shift = [fit(rows, dose, w.SPEC, k)[1] for k in w.SHIFTS]
        ts_surr = [
            fit(rows, x, w.SPEC)[1]
            for x in gatenull2.surrogate_doses(dose, "phase", w.N_SURR, w.SEED)
        ]
        r_shift, r_surr = neg_rank(t, ts_shift), neg_rank(t, ts_surr)
        ok = passes_neg(bb, t, r_shift, r_surr)
        out.append(
            f"re-run ({fr_tag}): gate rows {len(rows)} ({label(rm[0])} .. {label(rm[-1])}), H > 0 "
            f"in {float(np.mean(hv > 0)):.2f}; b_H {bb:+.3f}, NW t {t:+.2f}, n {nn}; rank of -t "
            f"{r_shift} of 41 shifted, {r_surr} of 41 phase surrogates; pass {ok} (published "
            "b_H +1.686, t +1.00, 543 rows, ranks 28 and 27, pass False)"
        )
        for lab, sid, pub in (
            (
                "9. today's manufacturing utilisation (G.17 CAPUTL.B00004.S)",
                "G.17 CAPUTL.B00004.S",
                "+0.083, t +0.06, 543",
            ),
            (
                "10. today's total-industry utilisation (G.17 CAPUTL.B50001.S)",
                "G.17 CAPUTL.B50001.S",
                "+0.333, t +0.22, 543",
            ),
        ):
            cg = w.latest(cur(sid))
            rr = with_control(
                {m: r for m, r in build(mkt, daily, w.BASE).items() if m in w.hinge(cg)}, "gap", cg
            )
            b9, t9, n9 = fit(rr, w.hinge(cg), w.SPEC)
            out.append(
                f"  cell {lab}: b {b9:+.3f}, t {t9:+.2f}, rows {n9} (published, P8 copy: b {pub})"
            )
        _ = (replace, lag)
    return out


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    if sys.argv[1:] == ["fetch"]:
        fetch()
        return
    root = cache_root()
    lines = [
        "# dose-rebuild-1: W81, W90, W100 doses from their publishers",
        "",
        "Card `research/cards/dose-rebuild-1.md`; code `research/lib/doserebuild1.py`; "
        "record `research/dose-rebuild-1.md`. Statistics only.",
        "",
    ]
    for gid, f in (
        ("W100 `noncore-funding`", w100),
        ("W90 `hoard-cost`", w90),
        ("W81 `capacity-drop`", w81),
    ):
        body = f(root)
        lines += [f"## {gid}", "", *[f"- {x}" for x in body], ""]
        print("\n".join(lines[-len(body) - 3 :]), flush=True)
    (HERE.parent / "results" / "dose-rebuild-1.md").write_text("\n".join(lines))


if __name__ == "__main__":  # pragma: no cover
    main()
