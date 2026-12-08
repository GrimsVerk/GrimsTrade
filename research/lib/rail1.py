"""rail-1: `tsmom12` crash insurance and `own_vol_70` on US railroad stocks 1857-1870.

    uv run python research/lib/rail1.py before        # card's before-scoring table only
    uv run --with xlrd python research/lib/rail1.py run [--log]

Card: research/cards/rail-1.md (with its amendment). Data: publisher D (private dataset P15)
series US railroad stock price index, raw (P15 a) (Macaulay 1938, American railroad stock prices,
01/1855-), read from
the pinned hand download `<cache_root>/<snaps.p15_manual_dir()>/P15 a's data file` (the host
disallows scripts; rail-2). The own-vol path reads the byte-identical copy in
`<cache_root>/<e4indep1_data.rect_dir()>/` through the shared `e4indep1_data.p15`; both must carry
`SHA256`. The cached US railroad stock price index, smoothed (P15 b) is a smoothed curve (lag-1 acf
+0.96) and is refused by
`check_raw`. Only levels 1857-01 (FIRST_YM, P15 doc: 1855-1856 are an unreliable unweighted
splice) to 1870-12 are used (card addendum `cards/rail-2.md`).

Test 1 reuses `insure1709` unchanged (rule, episodes, controls, rotations, AR(1) and block
bootstrap nulls, verdict). Test 2 reuses `ownvolindep1` / `e4indep1` / `pooled2_core`
unchanged (the railroad index is one more `e4indep1.Spec`). New here: the loader, the pooled
pre-1871 count and the report.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import e4indep1 as ei  # noqa: E402
import e4indep1_data as ed  # noqa: E402
import harness  # noqa: E402
import insure1709 as iu  # noqa: E402
import ownvolindep1 as ov  # noqa: E402
import snaps  # noqa: E402

IDEA = "rail-1"
# raw index; the smoothed index (P15 b) is Macaulay's smoothed curve (refused)
SID = "US railroad stock price index, raw (P15 a)"
MAX_ACF1 = 0.80  # a raw monthly index (even time-averaged: Working 0.25, Schwert 0.40) is far below
FIRST_YM = iu.ym(1857, 1)  # publisher D doc: 1855-1856 an unweighted splice, "not ... reliable"
LAST_YM = iu.ym(1870, 12)  # US stocks are scored from 1871 on (Shiller, JST)
SHA256 = "c6f03bd300314baa73b3bedebfa38ef74777cda24289f1791a1bdfa8006c6a7a"  # P15 a's data file
GAP = 1  # time-averaged prices (Schwert 1990): e4-indep-1's convention
OUT = harness.RESEARCH / "results" / "rail-1.md"
OUT_JSON = harness.RESEARCH / "results" / "rail-1.json"
UK_K, UK_N = 7, 7  # insure-1709-1 (#212): UK shares 1710-1866, 25% falls lost less
# lo = first return month: `load_segs` bases it on the level of the month before (FIRST_YM)
RAIL = ei.Spec("US", "P4", f"p15:{SID}", GAP, date(1857, 2, 1), date(1870, 12, 1))
RAIL5 = ei.Spec("US-RR", "P4", f"p15:{SID}", GAP, date(1857, 2, 1), date(1870, 12, 1))
PERIOD = iu.Period(
    "rail", "Macaulay railroads (value-weighted, time-averaged)", 0, LAST_YM, False, "averaged"
)

Levels = dict[int, float]


# --- data ---


def levels(root: Path, last: int = LAST_YM, sid: str = SID, sha: str | None = SHA256) -> Levels:
    """Levels {ym: value} of `sid` from FIRST_YM up to `last` (ym = year * 12 + month - 1).

    Read from the pinned hand download; the copy the own-vol path reads (`ed.p15`) must be
    the same file (`sha`: both copies must carry it; None skips the check, tests only)."""
    path = root / snaps.p15_manual_dir() / f"{snaps.p15_file(sid)}.dat"
    twin = root / ed.rect_dir() / f"{snaps.p15_file(sid)}.dat"
    for p in (path, twin):
        if not p.exists():
            raise FileNotFoundError(
                f"{p} missing: the CoS browser agent downloads the file of {sid} (and its doc) "
                "by hand; the host disallows scripts"
            )
    digests = {hashlib.sha256(p.read_bytes()).hexdigest() for p in (path, twin)}
    if len(digests) != 1 or (sha is not None and digests != {sha}):
        raise ValueError(f"{path} and {twin} differ or do not match the pinned sha256")
    text = path.read_text(encoding="latin-1")
    lev = {m: v for m, v in ed.parse_p15(text).items() if FIRST_YM <= m <= last}
    check_raw(lev)
    return lev


def check_raw(lev: Levels) -> None:
    """Refuse a smoothed series: a two-sided smoother leaks future prices into every month."""
    a1 = iu.period_stats(lev, PERIOD).acf1
    if not a1 < MAX_ACF1:
        raise ValueError(f"lag-1 acf {a1:+.3f} >= {MAX_ACF1}: a smoothed series, not usable")


def make_segs(lev: Levels, lag: int = 0, lo: int = 0, hi: int = LAST_YM) -> list[iu.Seg]:
    lev = {m: x for m, x in lev.items() if lo <= m <= hi}
    out = []
    for run_ in iu.segments(lev):
        s = iu.build_seg("rail", run_, iu.holding_returns(lev, run_), lag)
        if s is not None:
            out.append(s)
    return out


def raws_pools(lev: Levels) -> tuple[list[iu.Raw], list[np.ndarray]]:
    """One source period: every month's return belongs to period 0."""
    raws = [iu.Raw("rail", r, np.zeros(len(r), dtype=int)) for r in iu.segments(lev)]
    return raws, [iu.logrets(lev, sorted(lev))[1]]


def before_rows(lev: Levels) -> list[str]:
    st = iu.period_stats(lev, PERIOD)
    segs = iu.segments(lev)
    return [
        "## Before scoring (card): sampling and autocorrelation",
        "",
        f"{SID}: {len(lev)} levels {iu.ym_str(min(lev))} to {iu.ym_str(max(lev))}, "
        f"{len(segs)} run(s) of consecutive months.",
        "",
        "| Series | Months | Missing inside | Lag-1 acf (pairs) | Noise line | Lag-2 acf | "
        "Zero-change months | Mean, sd of log returns | Stale-suspect |",
        "|---|---:|---:|---:|---:|---:|---:|---|---|",
        f"| {PERIOD.label} | {st.months} | {st.missing} | {st.acf1:+.3f} ({st.n1}) | "
        f"{st.noise:.3f} | {st.acf2:+.3f} | {st.zero:.1%} | {st.mean:+.4f}, {st.sd:.4f} | "
        f"{'yes' if st.stale_suspect else 'no'} |",
        "",
        "Monthly log returns, demeaned; noise line 1.645/sqrt(pairs); stale-suspect: lag-1 acf "
        "above the noise line or more than 20% zero-change months (insure-1709-1's rule).",
        "",
    ]


# --- test 1: insurance ---


def nulls(lev: Levels, obs: float, worlds: int) -> iu.Nulls:
    st = [iu.period_stats(lev, PERIOD)]
    raws, pools = raws_pools(lev)
    return iu.Nulls(
        {
            "ar1": iu.null_gaps(raws, "ar1", st, pools, worlds, 0),
            "bb": iu.null_gaps(raws, "bb", st, pools, worlds, 1),
            "iid": iu.null_gaps(raws, "iid", st, pools, worlds, 2),
        },
        obs,
    )


def test_rows(ev: iu.Eval) -> list[str]:
    out = [
        "| Test | Falls with value != 0 (n) | Above 0 (k) | Sign-test p | Mean, log pts | "
        "Bootstrap p |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for lab, f in (("I (insurance)", lambda e: e.ins), ("N = I + B", lambda e: e.net)):
        k, n, p, m, bp = ev.tests(f)
        out.append(f"| {lab} | {n} | {k} | {p:.3g} | {m:+.1f} | {bp:.3f} |")
    return out + [""]


def pooled_count(ev: iu.Eval) -> tuple[int, int, float]:
    """insure-1709-1's UK 7 of 7 plus the railroad falls (ties against), one-sided sign test
    on the sum (the UK falls end in 1848; none overlaps 1857-1870)."""
    k, n = UK_K + ev.k, UK_N + ev.n
    p = float(sum(math.comb(n, j) for j in range(k, n + 1)) / 2**n)
    return k, n, p


def episodes_json(ev: iu.Eval) -> list[dict[str, object]]:
    return [
        {
            "peak": iu.ym_str(iu.ym_of(e.peak)),
            "trough": iu.ym_str(iu.ym_of(e.trough)),
            "depth": e.depth,
            "hold": e.hold,
            "rule": e.rule,
            "I": e.ins,
            "S": e.share,
            "B": e.rebound,
            "N": e.net,
        }
        for e in ev.eps
    ]


def eval_json(ev: iu.Eval) -> dict[str, object]:
    k, n, p, m, bp = ev.tests(lambda e: e.ins)
    t = ev.t
    return {
        "falls": ev.n,
        "lost_less": ev.k,
        "sign_p": p,
        "boot_p": bp,
        "mean_I": m,
        "S_rule": float(t.rule.s_mean[0]),
        "S_fixed": float(t.fixed.s_mean[0]),
        "S_random_median": float(np.median(t.rot.s_mean)),
        "p_rot": t.p_rot,
        "gap": t.gap,
        "prem_rule": float(t.rule.prem[0]),
        "prem_fixed": float(t.fixed.prem[0]),
        "calm_drag": ev.calm_drag,
        "x": t.xs,
        "episodes": episodes_json(ev),
    }


# --- test 2: own-vol ---


def ownvol(root: Path) -> dict[str, object]:
    res: dict[str, object] = {}
    cells = {
        "P4 (ownvol-indep-1, recomputed)": ei.PRIMARY,
        "P4+ (US extended by the railroads, DECIDING)": [RAIL, *ei.PRIMARY],
        "railroads alone": [RAIL],
        "P5 (railroads as a fifth market)": [RAIL5, *ei.PRIMARY],
    }
    stats: dict[str, dict[str, object]] = {}
    shares: dict[str, dict[str, float]] = {}
    for name, specs in cells.items():
        ms, sh = ov.build(root, specs)
        p = ov.pooled_of(ms)
        p["reading"] = ov.reading(p)
        res[name] = p
        if name.startswith("P5"):
            stats, shares = ov.mstats(ms), sh
    se = float(res["P4+ (US extended by the railroads, DECIDING)"]["se"])  # type: ignore[index]
    dd = float(res["P4+ (US extended by the railroads, DECIDING)"]["D"])  # type: ignore[index]
    w1, w2 = 1 / ov.SE41**2, 1 / se**2
    dm = (w1 * ov.D41 + w2 * dd) / (w1 + w2)
    sm = math.sqrt(1 / (w1 + w2))
    return {
        "cells": res,
        "stats": stats,
        "shares": shares,
        "meta_with_41": {"D": dm, "se": sm, "z": dm / sm},
    }


def ownvol_rows(o: dict[str, object]) -> list[str]:
    cells, stats, shares = o["cells"], o["stats"], o["shares"]
    assert isinstance(cells, dict) and isinstance(stats, dict) and isinstance(shares, dict)
    out = [
        "| Market (P5 build) | Years | `tsmom12` Sharpe | own-vol Sharpe | `tsmom12` vol / "
        "maxDD | own-vol vol / maxDD | Mean share (held) |",
        "|---|---:|---:|---:|---|---|---:|",
    ]
    for nm, v in stats.items():
        a, b = v["tsmom12"], v[ov.OV]
        out.append(
            f"| {nm} | {v['years']:.1f} | {a['sharpe']:+.3f} | {b['sharpe']:+.3f} | "
            f"{a['vol']:.1%} / {a['mdd']:.1%} | {b['vol']:.1%} / {b['mdd']:.1%} | "
            f"{shares[nm]['share']:.2f} ({shares[nm]['share_held']:.2f}) |"
        )
    out += [
        "",
        "| Set | D | SE | z | Upper (D + 1.645 SE) | d > 0 | Per market d | Reading |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for k, p in cells.items():
        pm = ", ".join(f"{a} {b:+.3f}" for a, b in p["per_market"].items())
        out.append(
            f"| {k} | {p['D']:+.3f} | {p['se']:.3f} | {p['z']:+.2f} | {p['hi90']:+.3f} | "
            f"{p['n_pos']}/{p['n']} | {pm} | {p['reading']} |"
        )
    mt = o["meta_with_41"]
    assert isinstance(mt, dict)
    out += [
        "",
        f"P4+ combined with pooled-1's 41 (inverse variance, not deciding): D {mt['D']:+.3f}, "
        f"SE {mt['se']:.3f}, z {mt['z']:+.2f}.",
        "",
    ]
    return out


# --- run ---


def sharpe_row(ev: iu.Eval) -> tuple[str, str, float, float, float, float]:
    return iu.sharpe_row(ev)


def tries_rows(evs: Sequence[tuple[str, iu.Eval]], o: dict[str, object], stamp: str) -> list[str]:
    rows = []
    for v, ev in evs:
        a, b, sh, tot, mdd, fl = sharpe_row(ev)
        rows.append(
            f"| {stamp} | {IDEA} | {v} | insure-check | train | {a} | {b} | {sh:.2f} | "
            f"{tot:+.1%} | {mdd:.1%} | {fl:.2f} |"
        )
    cells, stats = o["cells"], o["stats"]
    assert isinstance(cells, dict) and isinstance(stats, dict)
    for k, p in cells.items():
        deciding = "DECIDING" in k
        tag = k.split(" (")[0].replace(" ", "-")
        rr0 = stats.get("US-RR")
        lo = "1868-08-01" if k.startswith("P4 (") else (rr0 or {}).get("first", "-")
        hi = "1870-12-01" if k == "railroads alone" else "1927-06-01"
        rows.append(
            f"| {stamp} | {IDEA} | own_vol_70@rail-1-{tag} ({k}; pooled dSharpe vs tsmom12 "
            f"{p['D']:+.3f}, SE {p['se']:.3f}, z {p['z']:+.2f}, one-sided 95% upper "
            f"{p['hi90']:+.3f}, d>0 in {p['n_pos']}/{p['n']}; {p['reading']}) | "
            f"{'variant' if deciding else 'robustness'} | train | {lo} | {hi} | - | - | - | - |"
        )
    rr = stats.get("US-RR")
    if isinstance(rr, dict):
        for rule, lab in (("tsmom12", "tsmom12"), (ov.OV, "own_vol_70")):
            x = rr[rule]
            rows.append(
                f"| {stamp} | {IDEA} | {lab}@rail-1-US-RR | robustness | train | {rr['first']} | "
                f"{rr['last']} | {x['sharpe']:.2f} | {x['total']:+.1%} | {x['mdd']:.1%} | - |"
            )
    return rows


def run(root: Path, log: bool, worlds: int = iu.WORLDS) -> dict[str, object]:
    lev = levels(root)
    text = [
        "# rail-1: crash insurance and own-vol on US railroad stocks 1857-1870",
        "",
        "Card: `cards/rail-1.md`. Written by `lib/rail1.py run`. "
        "publisher D US railroad stock price index, raw (P15 a) (Macaulay 1938), "
        "price index, no dividends, cash at 0. Log points = 100 x natural log, rule minus "
        "holding unless said otherwise.",
        "",
        *before_rows(lev),
    ]
    res: dict[str, object] = {}
    ev = iu.evaluate("railroads, 25%", make_segs(lev))
    nl = nulls(lev, ev.t.gap, worlds)
    v = iu.verdict(ev, nl.p_ar)
    st = [iu.period_stats(lev, PERIOD)]
    text += ["## Test 1: insurance, 25% falls (primary)", ""]
    text += iu.episode_rows(ev, st) + test_rows(ev) + iu.control_rows(ev) + iu.null_rows(nl)
    k, n, p = pooled_count(ev)
    text += [
        f"**Verdict by the card: {v}** ({iu.qualifiers(ev) if ev.n else 'no fall'}). Lost less "
        f"in {ev.k} of {ev.n} falls (ties against).",
        "",
        f"Pooled pre-1871 monthly count (description): insure-1709-1's UK shares {UK_K} of "
        f"{UK_N} plus these {ev.k} of {ev.n}: {k} of {n}, one-sided sign p {p:.4f}.",
        "",
    ]
    res["primary"] = {
        **eval_json(ev),
        "verdict": v,
        "p_ar1": nl.p("ar1"),
        "p_bb": nl.p("bb"),
        "p_iid": nl.p("iid"),
        "p_ar": nl.p_ar,
        "null_median_gap": {kk: float(np.nanmedian(g)) for kk, g in nl.gaps.items()},
        "pooled_pre1871": {"k": k, "n": n, "p": p},
    }
    checks: list[tuple[str, iu.Eval]] = [
        ("20-20", iu.evaluate("railroads, 20% fall / 20% rise", make_segs(lev), 0.20, 0.20)),
        ("lag1", iu.evaluate("railroads, signal one month older", make_segs(lev, lag=1))),
    ]
    text += ["## Checks (description)", "", *iu.CHECK_HEAD, iu.check_line(ev)]
    text += [iu.check_line(e) for _, e in checks]
    text += [""]
    for _, e in checks:
        text += [f"### Episodes: {e.label}", ""] + iu.episode_rows(e, st)
    # halves: counts only (card), from the primary episodes
    early = [e for e in ev.eps if e.peak.year <= 1862]
    late = [e for e in ev.eps if e.peak.year >= 1863]
    text += [
        f"Halves by peak year (counts only): 1858-1862 {sum(e.ins > 0 for e in early)} of "
        f"{len(early)}, 1863-1870 {sum(e.ins > 0 for e in late)} of {len(late)}.",
        "",
    ]
    res["checks"] = {kk: eval_json(e) for kk, e in checks}
    o = ownvol(root)
    res["ownvol"] = o
    text += ["## Test 2: own-vol against `tsmom12`", "", *ownvol_rows(o)]
    OUT.write_text("\n".join(text) + "\n")
    OUT_JSON.write_text(json.dumps(res, indent=1, default=str) + "\n")
    if log:
        stamp = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        rows = tries_rows(
            [("tsmom12m@rail-1-25", ev)] + [(f"tsmom12m@rail-1-check-{kk}", e) for kk, e in checks],
            o,
            stamp,
        )
        text_t = harness.TRIES.read_text()
        new = [r for r in rows if r.split(" | ")[2] not in text_t]
        with harness.TRIES.open("a") as f:
            f.writelines(r + "\n" for r in new)
        print(f"{len(new)} tries rows")
    print(f"wrote {OUT}; verdict {v}")
    return res


def main(argv: Sequence[str]) -> None:
    root = iu.cache_root()
    if argv and argv[0] == "before":
        print("\n".join(before_rows(levels(root))))
        return
    worlds = int(argv[argv.index("--worlds") + 1]) if "--worlds" in argv else iu.WORLDS
    run(root, "--log" in argv, worlds)


if __name__ == "__main__":
    main(sys.argv[1:])
