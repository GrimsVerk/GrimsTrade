"""Lane corp-credit-1: gate W54 `corp-credit` (research/cards/corp-credit-1.md; rule pushed
before this script's first run).

Does a country's market lag its peers over the twelve months after its non-financial firms
borrowed faster than theirs? Dose: three-year change of BIS credit to non-financial corporations
to GDP (P8 `Q<ISO2>NAM770A`), as known at the end of decision quarter d (P8 vintages
from 2016Q2; before, the first vintage 2016-06-06 with L = d - 3), demeaned across markets by
quarter. Outcome: the country's French USD market minus the other markets' mean, twelve months
after d. hh-credit-1's design (W53), reused by import from `hhcredit1` (not edited).

Descriptive only: no strategy, no backtest. Nothing after 2025-10 is used. The cached files are
untrusted downloads: run with `python -I`.

    FETCH=1 uv run python -I research/lib/corpcredit1.py  # P8 vintages -> cache (2.5 s)
    DRY=1 uv run python -I research/lib/corpcredit1.py    # counts, acf, rows per shift only
    uv run python -I research/lib/corpcredit1.py          # the one real run -> results/

Pure functions are tested offline in tests/test_corpcredit1.py.
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatepower as gp  # noqa: E402
import hhcredit1 as h  # noqa: E402
import p8resource2 as p8r2  # noqa: E402
from snaps import CORP_CREDIT_P8V_PIN, HOUSE_PRICE_P8V_PIN  # noqa: E402
from wide25 import excess, null_stats, ym  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
FETCH = bool(os.environ.get("FETCH"))
P8V_DIR = CORP_CREDIT_P8V_PIN
SEED = 5454
P8_FOLDERS = {
    h.P8V_DIR: "household credit vintages",
    CORP_CREDIT_P8V_PIN: "corporate credit vintages",
    HOUSE_PRICE_P8V_PIN: "real house price vintages",
}


def sid(c: str) -> str:
    return f"Q{c}NAM770A"


def fetch() -> None:  # pragma: no cover - network
    import subprocess
    import time

    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

    refuse(h.URL)

    out = h.cache() / P8V_DIR
    out.mkdir(parents=True, exist_ok=True)
    dates = h.vintage_dates()
    for c in h.MARKETS:
        for k in range(0, len(dates), h.BATCH):
            chunk = dates[k : k + h.BATCH]
            path = out / f"{sid(c)}_{chunk[0]}_{chunk[-1]}.csv"
            if path.exists():
                continue
            url = h.URL.format(ids=",".join([sid(c)] * len(chunk)), dates=",".join(chunk))
            subprocess.run(["curl", "-s", "-f", "-m", "120", "-o", str(path), url], check=True)
            print(path.name, path.stat().st_size, flush=True)
            time.sleep(2.5)


def load_vintages(
    folder: str, sidf: Callable[[str], str]
) -> dict[str, dict[str, h.Series]]:  # pragma: no cover - needs the cache
    """P8's dated vintages in `folder` (quarantined: reproduction flag only, p8-resource-2)."""
    p8r2.require_p8(P8_FOLDERS[folder])
    out: dict[str, dict[str, h.Series]] = {}
    for c in h.MARKETS:
        v: dict[str, h.Series] = {}
        for p in sorted((h.cache() / folder).glob(f"{sidf(c)}_*.csv")):
            v.update(h.parse_vintages(p.read_text()))
        out[c] = v
    return out


def fit_extra(
    rows: Sequence[h.Row], dose: h.Dose, other: h.Dose, spec: h.Spec
) -> tuple[float, float, float, float, int]:
    """(b, t of D; b, t of the other dose; rows) of 100 y ~ D + other + c12 + c36 + market
    dummies, Driscoll-Kraay by decision quarter; rows where either dose is undefined dropped."""
    keep = [r for r in rows if r[1] in dose.get(r[0], {}) and r[1] in other.get(r[0], {})]
    cs = sorted({r[0] for r in keep})
    ci = {c: j for j, c in enumerate(cs)}
    x = np.zeros((len(keep), 4 + len(cs)))
    y = np.empty(len(keep))
    per = np.empty(len(keep), dtype=int)
    for n, (i, d, yy, c12, c36) in enumerate(keep):
        x[n, :4] = (dose[i][d], other[i][d], c12, c36)
        x[n, 4 + ci[i]] = 1.0
        y[n] = 100.0 * yy
        per[n] = d
    b, t = gp.dk_fit(x, y, per, spec.lags, 0)
    b2, t2 = gp.dk_fit(x, y, per, spec.lags, 1)
    return b, t, b2, t2, len(keep)


def null_sds(t: float, others: Sequence[float]) -> float:
    """Distance of t from the placebos' median in placebo SDs."""
    o = np.array([v for v in others if not math.isnan(v)])
    return float((t - np.median(o)) / np.std(o, ddof=1))


def doses(vint: Mapping[str, Mapping[str, h.Series]]) -> dict[str, dict[int, float]]:
    """x(i, d) as known at d for every market (hhcredit1.dose_asknown)."""
    return {
        c: h.dose_asknown(vint[c], vint[c].get(h.FIRST_VINTAGE, {}), 0, h.LAST_D) for c in h.MARKETS
    }


def main() -> None:  # pragma: no cover - needs the cache
    if FETCH:
        fetch()
        return
    vint = load_vintages(P8V_DIR, sid)
    lags_seen: dict[int, int] = {}
    for c in h.MARKETS:
        for d in range(h.FIRST_D, h.LAST_D + 1):
            s = vint[c].get(h.qend_date(d))
            if s:
                lags_seen[d - max(s)] = lags_seen.get(d - max(s), 0) + 1
    dose = h.demean(doses(vint))
    rets, rf = h.load_rets(0)
    e = excess(rets)
    spec = h.Spec()
    rows = h.base_rows(e, dose, spec)
    sd_d = float(np.std([dose[r[0]][r[1]] for r in rows], ddof=1))
    lines = [f"# W54 `corp-credit` (corp-credit-1), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC"]
    lines += ["", "## Counts (dry run)", ""]
    lines.append(
        "Vintage lag d - L over market-quarters 2016Q2 .. 2025Q3: "
        + ", ".join(f"{k} quarters: {n}" for k, n in sorted(lags_seen.items()))
        + "."
    )
    lines += ["", "| Market | first-vintage quarters | dose quarters | rows | first-last row d |"]
    lines.append("|---|---|---:|---:|---|")
    for c in h.MARKETS:
        rr = [r[1] for r in rows if r[0] == c]
        span = f"{h.qs(min(rr))}-{h.qs(max(rr))}" if rr else "-"
        f = vint[c].get(h.FIRST_VINTAGE, {})
        fs = f"{h.qs(min(f))}-{h.qs(max(f))}" if f else "-"
        lines.append(f"| {c} | {fs} | {len(dose[c])} | {len(rr)} | {span} |")
    asknown = sum(1 for r in rows if r[1] >= h.FIRST_D)
    lines += [
        "",
        f"Rows {len(rows)} (d {h.qs(min(r[1] for r in rows))} .. "
        f"{h.qs(max(r[1] for r in rows))}; {asknown} as-known, {len(rows) - asknown} from the "
        f"lagged first vintage); SD of D over rows {sd_d:.3f} pp; pooled acf of D lag 1 "
        f"{h.pooled_acf(dose, 1):+.3f}, lag 4 {h.pooled_acf(dose, 4):+.3f}.",
        "",
        "Rows per earlier-dose shift k: "
        + ", ".join(f"k {k}: {sum(1 for r in rows if r[1] - k in dose[r[0]])}" for k in h.SHIFTS)
        + ".",
        "",
    ]
    if DRY:
        print("\n".join(lines))
        return

    b, t, n = h.fit(rows, dose, spec)
    pl = [h.fit(rows, dose, spec, k) for k in h.SHIFTS]
    pt = [p[1] for p in pl]
    r_shift = h.rank_low(t, pt)
    st = [h.fit(rows, s, spec)[1] for s in h.surrogates(dose, seed=SEED)]
    r_surr = h.rank_low(t, st)
    ok = h.passes(b, t, r_shift, r_surr)
    lines += ["## Gate", ""]
    lines.append(
        f"**b {h.fmt(b, 3)}% over twelve months per pp of D ({h.fmt(b * sd_d, 3)}% per SD of D, "
        f"SD {sd_d:.2f} pp), DK t {h.fmt(t)}, rows {n}; -t rank {r_shift} of {1 + len(pt)} "
        f"earlier-dose calendars, rank {r_surr} of {1 + len(st)} IAAFT surrogates; gate "
        f"{'PASS' if ok else 'FAIL'}.**"
    )
    lines.append("")
    lines.append(
        f"Earlier-dose null (k = 13..52 quarters): {h.spread(null_stats(pt))}; true t is "
        f"{null_sds(t, pt):+.2f} null SDs from the shifted median."
    )
    lines.append(
        f"IAAFT surrogate null (seed {SEED}): {h.spread(null_stats(st))}; true t is "
        f"{null_sds(t, st):+.2f} null SDs from the surrogate median."
    )
    lines += ["", "| k (quarters) | b | t | rows |", "|---:|---:|---:|---:|"]
    for k, p in zip(h.SHIFTS, pl, strict=True):
        lines.append(f"| {k} | {h.fmt(p[0], 3)} | {h.fmt(p[1])} | {p[2]} |")
    lines.append("")

    cells: list[tuple[str, float, float, int]] = [("Gate", b, t, n)]
    hh = h.demean(doses(load_vintages(h.P8V_DIR, h.sid)))
    xb, xt, hb, ht, xn = fit_extra(rows, dose, hh, spec)
    cells.append(("With W53's household dose as a control: corporate D", xb, xt, xn))
    cells.append(("  same regression: household D", hb, ht, xn))
    sp = h.Spec(drop=h.GFC)
    cells.append(
        ("Without rows whose outcome overlaps 2008-2010 (d 2007Q1-2010Q3)",
         *h.fit(h.base_rows(e, dose, sp), dose, sp))
    )  # fmt: skip
    sp = h.Spec(d0=h.FIRST_D)
    cells.append(
        ("As-known rows only (d 2016Q2-2024Q3)", *h.fit(h.base_rows(e, dose, sp), dose, sp))
    )
    dl = h.demean({c: h.dose_fixed(vint[c][h.LATEST], 0, h.LAST_D) for c in h.MARKETS})
    cells.append(
        ("Latest-vintage dose (2025-11-30), L = d - 2", *h.fit(h.base_rows(e, dl, spec), dl, spec))
    )
    el = excess(h.load_rets(1)[0])
    cells.append(("Local-currency returns", *h.fit(h.base_rows(el, dose, spec), dose, spec)))
    eu = h.usd_excess(rets, rf)
    cells.append(
        ("USD excess over US bill (not relative)", *h.fit(h.base_rows(eu, dose, spec), dose, spec))
    )
    cells.append(("No controls", *h.fit(rows, dose, replace(spec, controls=False))))
    cells.append(("No market dummies (constant)", *h.fit(rows, dose, replace(spec, dummies=False))))
    for a, z in ((h.ROW_FIRST, h.HALF - 1), (h.HALF, h.ROW_LAST)):
        sp = h.Spec(d0=a, d1=z)
        cells.append((f"d {h.qs(a)}-{h.qs(z)}", *h.fit(h.base_rows(e, dose, sp), dose, sp)))
    fb, ft, fq = h.fama_macbeth(rows, dose)
    lines += ["## Shown cells (not gating)", ""]
    lines += ["| Cell | b | t | rows |", "|---|---:|---:|---:|"]
    for name, bb, tt, nn in cells:
        lines.append(f"| {name} | {h.fmt(bb, 3)} | {h.fmt(tt)} | {nn} |")
    lines.append(
        f"| Fama-MacBeth (quarterly slope, constant only, NW 4; n = quarters) | {h.fmt(fb, 3)} | "
        f"{h.fmt(ft)} | {fq} |"
    )
    lines.append("")
    if ok:
        lines += ["## Drop one (pass only)", "", "| Dropped | b | t |", "|---|---:|---:|"]
        for c in h.MARKETS:
            bb, tt, _ = h.fit([r for r in rows if r[0] != c], dose, spec)
            lines.append(f"| {c} | {h.fmt(bb, 3)} | {h.fmt(tt)} |")
        for yr in range(h.ROW_FIRST // 4, h.ROW_LAST // 4 + 1):
            bb, tt, _ = h.fit([r for r in rows if r[1] // 4 != yr], dose, spec)
            lines.append(f"| year {yr} | {h.fmt(bb, 3)} | {h.fmt(tt)} |")
        lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "corp-credit.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(
        f"outcome months {ym(h.qend_month(h.ROW_FIRST) + 1)} .. {ym(h.qend_month(h.ROW_LAST) + 12)}"
    )


if __name__ == "__main__":
    main()
