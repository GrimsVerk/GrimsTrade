"""ownvol-invested-1: own-vol's sigma from the weeks the `tsmom12` sleeve is held (invested
weeks) instead of all weeks (flat weeks counted as 0). Card: research/cards/ownvol-invested-1.md.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/ownvolinv1.py [--log]

New here: `week_sigmas` (sigma52, the last-52-invested-weeks sigma `inv52` and the trailing
calendar-window reference `inv-cal`, one function for calendar grids and session arrays) and
the mechanism description. Frames, overlay, measures and crash windows come from fastcap-1
(`fastcap1.py`), rule X from kfair-1 (`kfair1.py`), the constant-k check from reshare-1, the 41
markets and the pooled bootstrap from pooled-1 (`pooled1.py`, `pooled1_core.py`); none edited.
Writes research/results/ownvol-invested-1.md (+ .json); `--log` appends the card's rows to
research/tries.md (first run only). Nothing after 2025-10-31 is read.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import kfair1 as kf  # noqa: E402
import reshare1 as rs  # noqa: E402

IDEA = "ownvol-invested-1"
T = kf.T66  # 0.66
N_INV = 52  # invested weeks in inv52
CAL_MIN = 13  # inv-cal: fewest invested weeks in the calendar window
FLAT_MIN = 4  # a re-entry follows at least this many flat weeks
PHASE = 182  # days after a re-entry week's Monday that count as the re-entry phase
FWD = (2, 92)  # forward-vol window, days after D (calm-drag-2's post hoc check)
K3_TOL = 1.05
Z_BAR = 1.28
RESEARCH = Path(__file__).resolve().parents[1]
US_A = kf.US_A
US_B = (date(1994, 1, 1), fc.LAST)
SIX = kf.SIX
SIGS = ("slow-d", "inv52", "inv-cal")


# --- the estimators ---


@dataclass
class Sigmas:
    s52: np.ndarray  # all weeks (flat weeks 0), as every earlier lane
    inv: np.ndarray  # last 52 invested weeks; sigma52 until 52 exist
    cal: np.ndarray  # invested weeks of the trailing 52 (>= 13), else last 13 invested
    invested: np.ndarray  # per week from the first step's week: held on at least one day
    week: np.ndarray  # week index per step (relative to the first step's week)
    last: np.ndarray  # last complete week per step
    first_ok: int  # first week that lies wholly after the start


def _std_from(n: np.ndarray, s1: np.ndarray, s2: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        var = np.maximum((s2 - s1 * s1 / n) / (n - 1), 0.0)
    out: np.ndarray = np.sqrt(var) * math.sqrt(52)
    return out


def week_sigmas(o: np.ndarray, x: np.ndarray, held: np.ndarray, start: int) -> Sigmas:
    """Sigmas known at the end of each step j (day ordinals o, sorted; returns x; held[j] the
    position earning x[j]), from the complete Monday-Sunday weeks ending on or before o[j],
    using x and held from step `start` on. Weeks before the first whole week after `start` are
    never used. Ordinal 1 (0001-01-01) is a Monday."""
    o = o.astype(np.int64)
    wk = (o - 1) // 7
    w0 = int(wk[0])
    nw = int(wk[-1]) - w0 + 1
    rel = wk - w0
    sums = np.zeros(nw)
    np.add.at(sums, rel[start:], x[start:])
    inv = np.zeros(nw, dtype=bool)
    inv[rel[start:][held[start:] > 0]] = True
    last = rel - np.where((o - 1) % 7 == 6, 0, 1)
    first_ok = int(rel[start]) + (0 if (int(o[start]) - 1) % 7 == 0 else 1)
    inv[:first_ok] = False
    n = len(o)
    c1 = np.concatenate([[0.0], np.cumsum(sums)])
    c2 = np.concatenate([[0.0], np.cumsum(sums * sums)])
    s52 = np.full(n, np.nan)
    ok = (last - (N_INV - 1) >= first_ok) & (last >= 0)
    hi = last[ok] + 1
    lo = hi - 52
    s52[ok] = _std_from(np.full(len(hi), 52.0), c1[hi] - c1[lo], c2[hi] - c2[lo])
    # inv52: the last 52 invested weeks completed by step j
    idx = np.flatnonzero(inv)
    cs = sums[idx]
    q1 = np.concatenate([[0.0], np.cumsum(cs)])
    q2 = np.concatenate([[0.0], np.cumsum(cs * cs)])
    cnt = np.searchsorted(idx, np.maximum(last, -1), side="right")  # invested weeks <= last
    sinv = s52.copy()
    m = (cnt >= N_INV) & (last >= 0)
    a, b = cnt[m] - N_INV, cnt[m]
    sinv[m] = _std_from(np.full(len(a), float(N_INV)), q1[b] - q1[a], q2[b] - q2[a])
    # inv-cal: invested weeks inside the trailing 52 calendar weeks
    iv = inv.astype(float)
    e0 = np.concatenate([[0.0], np.cumsum(iv)])
    e1 = np.concatenate([[0.0], np.cumsum(sums * iv)])
    e2 = np.concatenate([[0.0], np.cumsum(sums * sums * iv)])
    scal = s52.copy()
    okc = np.isfinite(s52)
    hc = last[okc] + 1
    lc = hc - 52
    k0 = e0[hc] - e0[lc]
    inwin = _std_from(k0, e1[hc] - e1[lc], e2[hc] - e2[lc])
    cc = cnt[okc]
    a2 = np.maximum(cc - CAL_MIN, 0)
    back = _std_from(np.full(len(cc), float(CAL_MIN)), q1[cc] - q1[a2], q2[cc] - q2[a2])
    val = np.where(k0 >= CAL_MIN, inwin, np.where(cc >= CAL_MIN, back, s52[okc]))
    scal[okc] = val
    return Sigmas(s52, sinv, scal, inv, rel, last, first_ok)


def reentries(sg: Sigmas) -> list[int]:
    """Week indices of re-entries: an invested week after at least FLAT_MIN flat weeks (only
    weeks from first_ok on count)."""
    out = []
    flat = 0
    for w in range(sg.first_ok, len(sg.invested)):
        if sg.invested[w]:
            if flat >= FLAT_MIN:
                out.append(w)
            flat = 0
        else:
            flat += 1
    return out


def phase_mask(o: np.ndarray, sg: Sigmas) -> np.ndarray:
    """Steps within PHASE days after the Monday of a re-entry week."""
    w0 = int((int(o[0]) - 1) // 7)
    mask = np.zeros(len(o), dtype=bool)
    for w in reentries(sg):
        mon = (w0 + w) * 7 + 1
        mask |= (o >= mon) & (o < mon + PHASE)
    return mask


def fwd_vol(o: np.ndarray, x: np.ndarray, ann: float) -> np.ndarray:
    """sd (ddof 1) of x over the steps with ordinal in [o_j + 2, o_j + 92], x sqrt(ann); nan
    with fewer than 20 steps or past the data."""
    lo = np.searchsorted(o, o + FWD[0], side="left")
    hi = np.searchsorted(o, o + FWD[1], side="right")
    c1 = np.concatenate([[0.0], np.cumsum(x)])
    c2 = np.concatenate([[0.0], np.cumsum(x * x)])
    n = (hi - lo).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        s1 = c1[hi] - c1[lo]
        var = np.maximum((c2[hi] - c2[lo] - s1 * s1 / n) / (n - 1), 0.0)
        out = np.sqrt(var * ann)
    out[(n < 20) | (o + FWD[1] > o[-1])] = np.nan
    res: np.ndarray = out
    return res


def mechanism(
    o: np.ndarray, x: np.ndarray, held: np.ndarray, sg: Sigmas, shares: dict[str, np.ndarray],
    sl: slice, ann: float,
) -> dict[str, object]:  # fmt: skip
    """Card's mechanism description on the scored steps `sl`."""
    s52, si, scal = sg.s52[sl], sg.inv[sl], sg.cal[sl]
    fin = np.isfinite(s52) & (s52 > 0)
    diff = fin & (np.abs(si - s52) > 1e-12 * np.maximum(s52, 1e-12))
    ph = phase_mask(o, sg)[sl]
    fv = fwd_vol(o, x, ann)[sl]
    invd = held[sl] > 0
    end_o = int(o[sl][-1])
    ok = invd & fin & np.isfinite(fv) & (o[sl] + FWD[1] <= end_o)
    w0 = int((int(o[0]) - 1) // 7)
    lo_w = (int(o[sl][0]) - 1) // 7 - w0
    hi_w = (end_o - 1) // 7 - w0
    n_re = sum(1 for w in reentries(sg) if lo_w <= w <= hi_w)
    out: dict[str, object] = {
        "days_differ": float(diff[fin].mean()) if fin.any() else math.nan,
        "ratio_inv_s52": float(np.median(si[diff] / s52[diff])) if diff.any() else math.nan,
        "ratio_cal_s52": float(np.median(scal[diff] / s52[diff])) if diff.any() else math.nan,
        "reentries": n_re,
        "phase_share_days": float(ph[fin].mean()) if fin.any() else math.nan,
    }
    for tag, m in (("phase", ok & ph), ("other", ok & ~ph)):
        c: dict[str, float] = {"n": int(m.sum())}
        for nm, s in (("slow-d", s52), ("inv52", si), ("inv-cal", scal)):
            c[f"fv/{nm}"] = float(np.median(fv[m] / s[m])) if m.sum() >= 20 else math.nan
        for nm, sh in shares.items():
            c[f"share {nm}"] = float(sh[sl][m].mean()) if m.sum() >= 20 else math.nan
        out[tag] = c
    return out


# --- books ---


def books_for(
    o: np.ndarray, ex: np.ndarray, gross: np.ndarray, sg: Sigmas, sl: slice,
    twin: np.ndarray | None = None,
) -> dict[str, fc.Book]:  # fmt: skip
    """Rule X books for the three sigmas and rule C books for slow-d and inv52."""
    sigs = {"slow-d": sg.s52 if twin is None else twin, "inv52": sg.inv, "inv-cal": sg.cal}

    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(ex, gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

    out: dict[str, fc.Book] = {}
    for n, s in sigs.items():
        out[f"{n} X"] = ov(kf.x_share(kf.expanding_k_x(o, s, T), s, T))
    for n in ("slow-d", "inv52"):
        s = sigs[n]
        out[f"{n} C"] = rs.match(lambda kk, s=s: ov(rs.share(kk, s)), sl)[1]
    return out


PAIRS = (("inv52 X", "slow-d X"), ("inv-cal X", "slow-d X"), ("inv52 C", "slow-d C"))


def frame_run(
    fr: fc.Frame, held: np.ndarray, start: int, win: tuple[date, date],
    deciding: Sequence[fc.Window], shown: Sequence[fc.Window], flag: np.ndarray | None = None,
) -> dict[str, object]:  # fmt: skip
    """`flag` (default `held`) marks the steps that make a week invested."""
    o = kf.ords_of(fr.days)
    sg = week_sigmas(o, fr.ex, held if flag is None else flag, start)
    same = np.allclose(sg.s52, fr.sig52, equal_nan=True, rtol=0, atol=1e-12)
    if not same:
        raise AssertionError(f"{fr.name}: sigma52 does not reproduce the frame's")
    sl = fr.sl(*win)
    bk = books_for(o, fr.ex, fr.gross, sg, sl)
    calm = fc.calm_mask(fr, win, list(deciding) + list(shown))
    m = {n: fc.measures(fr, b, win, deciding, shown, calm) for n, b in bk.items()}
    for v in m.values():
        v.pop("windows")
        sh = float(v["share"])  # type: ignore[arg-type]
        v["loss_per_share"] = float(v["crash_loss"]) / sh  # type: ignore[arg-type]
        v["mdd_per_share"] = float(v["mdd"]) / sh  # type: ignore[arg-type]
    e = {n: b.ex[sl] for n, b in bk.items()}
    d = {f"{a} - {b}": fc.sharpe_diff(e[a], e[b]) for a, b in PAIRS}
    shares = {n: b.share for n, b in bk.items() if n.endswith(" X")}
    mech = mechanism(o, fr.ex, held, sg, shares, sl, 365.0)
    print(fr.name, win, "done", flush=True)
    return {"win": [str(win[0]), str(win[1])], "books": m, "d": d, "mech": mech,
            "windows": len(deciding)}  # fmt: skip


def kills(us_a: dict[str, object], pooled: dict[str, object]) -> dict[str, bool]:
    """Card kill rule: True = the condition kills."""
    con: dict[str, dict[str, float]] = pooled["contrasts"]  # type: ignore[assignment]
    p = con["inv52 X - slow-d X|all"]
    da: dict[str, dict[str, float]] = us_a["d"]  # type: ignore[assignment]
    bk: dict[str, dict[str, float]] = us_a["books"]  # type: ignore[assignment]
    return {
        "K1": p["z"] < Z_BAR,
        "K2": da["inv52 X - slow-d X"]["d"] <= 0,
        "K3": bk["inv52 X"]["loss_per_share"] > K3_TOL * bk["slow-d X"]["loss_per_share"],
        "K3 under C": bk["inv52 C"]["loss_per_share"] > K3_TOL * bk["slow-d C"]["loss_per_share"],
    }


# --- frames ---


def six_frame(weekdays_only: bool = False) -> dict[str, object]:
    """`weekdays_only` (post-review check): a week is invested only if a position was held
    on a weekday; the six's grid carries the gross over weekends, when only the coins trade."""
    fr, info = fc.six()
    start = int(info["first_invested"])
    held = np.concatenate([[0.0], fr.gross[:-1]])  # gross is dated at the decision
    flag = None
    if weekdays_only:
        flag = np.where([d.weekday() < 5 for d in fr.days], held, 0.0)
    return frame_run(fr, held, start, SIX, fc.F6, fc.SHOWN, flag)


def us_sessions(days: Sequence[date]) -> np.ndarray:
    """True on the calendar days that are sessions of fastcap-1's US frame (Ken French's
    daily file, the same snapshot `fastcap1.us` reads)."""
    import trend_1926 as t
    from macro import cache_root
    from snaps import latest_dated

    snap = latest_dated(cache_root() / "french")
    fac = t.parse_factors(t._lines(snap / "F-F_Research_Data_Factors_daily_CSV.zip"), fc.LAST)
    return np.array([d in fac for d in days])


def us_frames(session_flag: bool = True) -> dict[str, dict[str, object]]:
    """`held` is the gross on session days only (the card's \"held on a return day\"; fixed
    after the PR review). `session_flag=False` gives the first run's flag (gross on any
    calendar day, so the weekend after a Friday entry made that week invested)."""
    fr, level = fc.us()
    ses = us_sessions(fr.days)
    held = np.where(ses, fr.gross, 0.0) if session_flag else fr.gross
    start = int(np.flatnonzero(ses & (fr.gross > 0))[0])
    allw = fc.fast_falls(fr.days, level)
    out = {}
    for key, win in (("US-A", US_A), ("US-B", US_B)):
        ws = [w for w in allw if w[1] >= win[0] and w[2] + timedelta(days=fc.REBOUND) <= win[1]]
        out[key] = frame_run(fr, held, start, win, ws, ())
    return out


def review() -> None:
    """Post-review run: US frames with the session-day flag, the six with a weekday-only
    flag; the count of weeks whose flag changes. Writes results/<IDEA>-review.md (+ .json);
    `--log` appends its rows."""
    res: dict[str, object] = {}
    us = us_frames(True)
    res["US-A"], res["US-B"] = us["US-A"], us["US-B"]
    res["six weekdays"] = six_frame(True)
    fr, _ = fc.us()
    ses = us_sessions(fr.days)
    o = kf.ords_of(fr.days)
    st = int(np.flatnonzero(ses & (fr.gross > 0))[0])
    a = week_sigmas(o, fr.ex, fr.gross, st).invested
    b = week_sigmas(o, fr.ex, np.where(ses, fr.gross, 0.0), st).invested
    f6, info = fc.six()
    h6 = np.concatenate([[0.0], f6.gross[:-1]])
    o6, s6 = kf.ords_of(f6.days), int(info["first_invested"])
    c = week_sigmas(o6, f6.ex, h6, s6).invested
    dd = week_sigmas(o6, f6.ex, np.where([d.weekday() < 5 for d in f6.days], h6, 0.0), s6)
    res["weeks changed"] = {"US (1926-2025)": int((a != b).sum()),
                            "six": int((c != dd.invested).sum())}  # fmt: skip
    rd = RESEARCH / "results"
    (rd / f"{IDEA}-review.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    lines = ["# ownvol-invested-1, post-review run (tables)", "",
             "Written by `lib/ownvolinv1.py --review` after the PR review. US frames: a week is "
             "invested only if a position was held on a session day (the card's rule; the first "
             "run counted the weekend after a Friday entry). The six: weekday-only flag, a check "
             "(the six's own definition is unchanged). Weeks whose flag changes: "
             f"{res['weeks changed']}.", ""]  # fmt: skip
    for key in ("US-A", "US-B", "six weekdays"):
        lines += frame_lines(key, res[key])  # type: ignore[arg-type]
    lines += [
        "Mechanism (as in the main tables): re-entries, days the sigmas differ, median inv52 / "
        "sigma52, days in phase, fv/sigma (slow-d / inv52 / inv-cal) in phase and other, share "
        "slow-d / inv52 in phase and other.",
        "",
        "| Set | Re-entries | Differ | inv52 / s52 | Phase days | fv/sigma, phase | "
        "fv/sigma, other | Share, phase | Share, other |",
        "|---|---:|---:|---:|---:|---|---|---|---|",
    ]
    for key in ("US-A", "US-B", "six weekdays"):
        lines.append(mech_lines(key, res[key]["mech"]))  # type: ignore[index]
    (rd / f"{IDEA}-review.md").write_text("\n".join(lines) + "\n")
    if "--log" in sys.argv:
        tries = RESEARCH / "tries.md"
        if "(post-review" not in tries.read_text().split(f"| {IDEA} |", 1)[-1]:
            now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
            rows = []
            for key in ("US-A", "US-B", "six weekdays"):
                f = res[key]
                bk: dict[str, dict[str, float]] = f["books"]  # type: ignore[index]
                lo, hi = f["win"]  # type: ignore[index]
                tag = "six-S" if key.startswith("six") else f"us-{key}"
                why = ("weekday-only invested flag, check" if key.startswith("six")
                       else "session-day invested flag")  # fmt: skip
                for r in ("inv52 X", "inv-cal X", "inv52 C"):
                    if key == "US-B" and r.endswith(" C"):
                        continue
                    kind = "note" if r == "inv-cal X" else "robustness"
                    m = bk[r]
                    rows.append(
                        f"| {now} | {IDEA} | {r.replace(' ', '-')}@{tag} (post-review: "
                        f"{why}) | {kind} | train | {lo} | {hi} | {m['sharpe']:.2f} | "
                        f"{m['total']:+.1%} | {m['mdd']:.1%} | {m['turnover']:.2f} |\n"
                    )
            with tries.open("a") as fh:
                fh.writelines(rows)
            print("logged", len(rows), "rows")
    print("\n".join(lines))


# --- pooled-41 ---

P_RULES = ["slow-d X", "inv52 X", "inv-cal X", "slow-d C", "inv52 C"]


def pooled41() -> dict[str, object]:
    import pooled1 as p1
    import pooled1_core as pc
    import volreset1 as vr

    out_m: list[pc.Market] = []
    rows = []
    for name, grp, days, px in p1.load_all():
        d = np.array([x.toordinal() for x in days], dtype=np.int64)
        mk = pc.run_market(name, grp, d, px)
        x, g, start = mk.daily["tsmom12"], mk.pos["tsmom12"], mk.start
        ref = vr.session_sigma52(d, x, start)
        sg = week_sigmas(d, x, g, start)
        if not np.allclose(sg.s52, ref, equal_nan=True, rtol=0, atol=1e-12):
            raise AssertionError(f"{name}: session sigma52 does not reproduce vol-reset-1's")
        s0 = int(np.flatnonzero(np.isfinite(ref))[0]) + fc.LAG
        win = slice(s0, len(d))
        ex = np.where(np.arange(len(d)) >= start, x, 0.0)
        bk = books_for(d, ex, g, sg, win)
        nm = pc.Market(name, grp, d, px, s0)
        st: dict[str, dict[str, float]] = {}
        yrs = (int(d[-1]) - int(d[s0])) / 365.25
        for r in P_RULES:
            b = bk[r]
            nm.daily[r] = b.ex
            _, wr = pc.weekly(d, b.ex, s0)
            sh = float(b.share[s0:].mean())
            st[r] = {"sharpe": pc.sharpe(wr), "share": sh, "mdd": fc.mdd(b.ex[s0:]),
                     "turnover": float(b.traded[s0:].sum() / yrs)}  # fmt: skip
            st[r]["mdd_per_share"] = st[r]["mdd"] / sh
        shares = {n: bk[n].share for n in ("slow-d X", "inv52 X", "inv-cal X")}
        mech = mechanism(d, ex, g, sg, shares, win, 252.0)
        out_m.append(nm)
        rows.append({"name": name, "group": grp, "from": str(date.fromordinal(int(d[s0]))),
                     "stats": st, "mech": mech})  # fmt: skip
        print("pooled", name, flush=True)
    p = pc.panel(out_m, P_RULES)
    grps = [r["group"] for r in rows]
    sets = {"all": np.ones(len(rows), bool)} | {
        gname: np.array([g == gname for g in grps]) for gname in p1.GROUPS
    }
    bt = pc.bootstrap(p, sets, p1.BLOCK, p1.DRAWS, p1.SEED)
    v = {r: i - 1 for i, r in enumerate(P_RULES)}  # bt.d[v]: rule minus slow-d X

    def comb(w: dict[str, float], si: int, mask: np.ndarray) -> dict[str, float]:
        pt = sum(c * np.nanmean(bt.d[v[r], mask]) for r, c in w.items() if v[r] >= 0)
        dr = sum(c * bt.draws[si, v[r]] for r, c in w.items() if v[r] >= 0)
        se = float(np.nanstd(dr, ddof=1))
        return {"D": float(pt), "se": se, "z": float(pt) / se if se > 0 else 0.0}

    con: dict[str, dict[str, float]] = {}
    for si, (sname, mask) in enumerate(sets.items()):
        con[f"inv52 X - slow-d X|{sname}"] = comb({"inv52 X": 1}, si, mask)
        con[f"inv-cal X - slow-d X|{sname}"] = comb({"inv-cal X": 1}, si, mask)
        con[f"inv52 C - slow-d C|{sname}"] = comb({"inv52 C": 1, "slow-d C": -1}, si, mask)
    pos = {}
    for a, b in PAIRS:
        pos[f"{a} - {b}"] = sum(
            1
            for r in rows
            if r["stats"][a]["sharpe"] > r["stats"][b]["sharpe"]  # type: ignore[index]
        )
    mdd = {}
    for a, b in PAIRS:
        dd = [r["stats"][a]["mdd"] - r["stats"][b]["mdd"] for r in rows]  # type: ignore[index]
        dps = [r["stats"][a]["mdd_per_share"] - r["stats"][b]["mdd_per_share"] for r in rows]  # type: ignore[index]
        mdd[f"{a} - {b}"] = {
            "median": float(np.median(dd)),
            "median_per_share": float(np.median(dps)),
        }
    means = {
        r: {
            k: float(np.mean([x["stats"][r][k] for x in rows]))
            for k in ("sharpe", "share", "turnover")
        }  # type: ignore[index]
        for r in P_RULES
    }
    return {"markets": rows, "contrasts": con, "pos": pos, "mdd": mdd, "means": means,
            "n": len(rows), "first": min(r["from"] for r in rows)}  # type: ignore[type-var]  # fmt: skip


def pooled_mech(pooled: dict[str, object]) -> dict[str, float]:
    rows: list[dict[str, object]] = pooled["markets"]  # type: ignore[assignment]
    out: dict[str, float] = {}

    def mean_of(get: object) -> float:
        vals = [get(r["mech"]) for r in rows]  # type: ignore[operator]
        vals = [x for x in vals if isinstance(x, float | int) and math.isfinite(x)]
        return float(np.mean(vals)) if vals else math.nan

    for k in ("days_differ", "ratio_inv_s52", "ratio_cal_s52", "reentries", "phase_share_days"):
        out[k] = mean_of(lambda m, k=k: m[k])
    out["reentries_total"] = float(sum(r["mech"]["reentries"] for r in rows))  # type: ignore[index]
    for tag in ("phase", "other"):
        for k in ("fv/slow-d", "fv/inv52", "fv/inv-cal", "share slow-d X", "share inv52 X",
                  "share inv-cal X"):  # fmt: skip
            out[f"{tag} {k}"] = mean_of(lambda m, tag=tag, k=k: m[tag][k])
    return out


# --- report, log ---


def f3(x: float) -> str:
    return f"{x:+.3f}" if math.isfinite(x) else "-"


def frame_lines(key: str, r: dict[str, object]) -> list[str]:
    bk: dict[str, dict[str, float]] = r["books"]  # type: ignore[assignment]
    d: dict[str, dict[str, float]] = r["d"]  # type: ignore[assignment]
    out = [
        f"### {key} ({r['win'][0]} .. {r['win'][1]}, {r['windows']} deciding crash windows)",  # type: ignore[index]
        "",
        "| Book | Mean share | Sharpe | Max DD | Max DD / share | Crash loss | Loss / share | "
        "Crash + rebound | Calm excess a year | Turnover |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for n, m in bk.items():
        out.append(
            f"| `{n}` | {m['share']:.3f} | {m['sharpe']:.3f} | {m['mdd']:.1%} | "
            f"{m['mdd_per_share']:.3f} | {m['crash_loss']:.3f} | {m['loss_per_share']:.3f} | "
            f"{m['crash_rebound']:+.3f} | {m['calm_mean']:.2%} | {m['turnover']:.2f} |"
        )
    out += ["", "| Pair | d | SE | d / SE |", "|---|---:|---:|---:|"]
    for p, x in d.items():
        out.append(f"| {p} | {f3(x['d'])} | {x['se']:.3f} | {x['d'] / x['se']:+.2f} |")
    return [*out, ""]


def mech_lines(name: str, m: dict[str, object]) -> str:
    ph: dict[str, float] = m["phase"]  # type: ignore[assignment]
    ot: dict[str, float] = m["other"]  # type: ignore[assignment]
    return (
        f"| {name} | {m['reentries']} | {float(m['days_differ']):.1%} | "  # type: ignore[arg-type]
        f"{float(m['ratio_inv_s52']):.2f} | {float(m['phase_share_days']):.1%} | "  # type: ignore[arg-type]
        f"{ph['fv/slow-d']:.2f} / {ph['fv/inv52']:.2f} / {ph['fv/inv-cal']:.2f} | "
        f"{ot['fv/slow-d']:.2f} / {ot['fv/inv52']:.2f} / {ot['fv/inv-cal']:.2f} | "
        f"{ph['share slow-d X']:.2f} / {ph['share inv52 X']:.2f} | "
        f"{ot['share slow-d X']:.2f} / {ot['share inv52 X']:.2f} |"
    )


def fmt_report(res: dict[str, object]) -> str:
    fr: dict[str, dict[str, object]] = res["frames"]  # type: ignore[assignment]
    po: dict[str, object] = res["pooled41"]  # type: ignore[assignment]
    con: dict[str, dict[str, float]] = po["contrasts"]  # type: ignore[assignment]
    k: dict[str, bool] = res["kills"]  # type: ignore[assignment]
    out = [
        "# ownvol-invested-1: own-vol sigma from invested weeks (tables)",
        "",
        "Card: `cards/ownvol-invested-1.md`. Written by `lib/ownvolinv1.py`. Books: the "
        "`tsmom12` sleeve x min(1, k / sigma) + cash, decided daily, lag 2, band 0.05, 5 bps a "
        f"reset. Rule X = k re-solved monthly from the book's own past sigmas (target {T}); "
        "rule C = one constant k matched in-sample to mean share 0.66 (secondary check).",
        "",
        "## Kill rule (inv52 X against slow-d X)",
        "",
    ]
    p = con["inv52 X - slow-d X|all"]
    ua: dict[str, dict[str, float]] = fr["US-A"]["d"]  # type: ignore[assignment]
    ub: dict[str, dict[str, float]] = fr["US-A"]["books"]  # type: ignore[assignment]
    out += [
        f"- K1 pooled-41 D {p['D']:+.4f} (SE {p['se']:.4f}, z {p['z']:+.2f}; kills below "
        f"{Z_BAR}): **{'kills' if k['K1'] else 'holds'}**",
        f"- K2 US-A d {ua['inv52 X - slow-d X']['d']:+.4f} (SE "
        f"{ua['inv52 X - slow-d X']['se']:.4f}; kills at <= 0): "
        f"**{'kills' if k['K2'] else 'holds'}**",
        f"- K3 US-A crash loss per unit share {ub['inv52 X']['loss_per_share']:.3f} against "
        f"{ub['slow-d X']['loss_per_share']:.3f} (ratio "
        f"{ub['inv52 X']['loss_per_share'] / ub['slow-d X']['loss_per_share']:.3f}; kills above "
        f"{K3_TOL}): **{'kills' if k['K3'] else 'holds'}**; under rule C "
        f"{ub['inv52 C']['loss_per_share']:.3f} against {ub['slow-d C']['loss_per_share']:.3f}: "
        f"{'kills' if k['K3 under C'] else 'holds'}",
        f"- Verdict: **{'dead' if (k['K1'] or k['K2'] or k['K3']) else 'pass, description only'}**",
        "",
        "## Pooled-41 (mean per-market weekly Sharpe; joint 52-week block bootstrap)",
        "",
        "| Contrast | Set | D | SE | z |",
        "|---|---|---:|---:|---:|",
    ]
    for c, x in con.items():
        a, s = c.split("|")
        out.append(f"| {a} | {s} | {x['D']:+.4f} | {x['se']:.4f} | {x['z']:+.2f} |")
    pos: dict[str, int] = po["pos"]  # type: ignore[assignment]
    mdd: dict[str, dict[str, float]] = po["mdd"]  # type: ignore[assignment]
    means: dict[str, dict[str, float]] = po["means"]  # type: ignore[assignment]
    out += ["", "| Pair | Markets with d > 0 (of 41) | Median change in max DD | "
            "... per unit share |", "|---|---:|---:|---:|"]  # fmt: skip
    for pr, n in pos.items():
        out.append(
            f"| {pr} | {n} | {mdd[pr]['median']:+.2%} | {mdd[pr]['median_per_share']:+.4f} |"
        )
    out += ["", "| Book | Mean Sharpe | Mean share | Mean turnover |", "|---|---:|---:|---:|"]
    for r, m in means.items():
        out.append(f"| `{r}` | {m['sharpe']:.4f} | {m['share']:.3f} | {m['turnover']:.2f} |")
    out += ["", "## Frames", ""]
    for key in ("US-A", "US-B", "six"):
        out += frame_lines(key, fr[key])
    out += [
        "## Mechanism (description)",
        "",
        "Re-entry = first invested week after >= 4 flat weeks; phase = 182 days from its Monday. "
        "fv = realised sleeve vol over D+2..D+92 on invested days D, median ratio to each sigma "
        "(slow-d / inv52 / inv-cal). Shares are rule X. Pooled: mean over markets.",
        "",
        "| Set | Re-entries | Days the sigmas differ | Median inv52 / sigma52 there | Days in "
        "phase | fv/sigma, phase | fv/sigma, other | Share slow-d / inv52, phase | ... other |",
        "|---|---:|---:|---:|---:|---|---|---|---|",
    ]
    for key in ("US-A", "US-B", "six"):
        out.append(mech_lines(key, fr[key]["mech"]))  # type: ignore[arg-type]
    pm: dict[str, float] = res["pooled_mech"]  # type: ignore[assignment]
    out.append(
        f"| pooled-41 (mean) | {pm['reentries']:.1f} (total {pm['reentries_total']:.0f}) | "
        f"{pm['days_differ']:.1%} | {pm['ratio_inv_s52']:.2f} | {pm['phase_share_days']:.1%} | "
        f"{pm['phase fv/slow-d']:.2f} / {pm['phase fv/inv52']:.2f} / "
        f"{pm['phase fv/inv-cal']:.2f} | "
        f"{pm['other fv/slow-d']:.2f} / {pm['other fv/inv52']:.2f} / "
        f"{pm['other fv/inv-cal']:.2f} | "
        f"{pm['phase share slow-d X']:.2f} / {pm['phase share inv52 X']:.2f} | "
        f"{pm['other share slow-d X']:.2f} / {pm['other share inv52 X']:.2f} |"
    )
    out += ["", "## Pooled-41 per market (weekly Sharpe, rule X)", "",
            "| Market | Group | From | slow-d | inv52 | d | inv-cal d | Re-entries | Share s / i |",
            "|---|---|---|---:|---:|---:|---:|---:|---|"]  # fmt: skip
    for r in po["markets"]:  # type: ignore[attr-defined]
        st = r["stats"]
        out.append(
            f"| {r['name']} | {r['group']} | {r['from']} | {st['slow-d X']['sharpe']:.3f} | "
            f"{st['inv52 X']['sharpe']:.3f} | "
            f"{st['inv52 X']['sharpe'] - st['slow-d X']['sharpe']:+.4f} | "
            f"{st['inv-cal X']['sharpe'] - st['slow-d X']['sharpe']:+.4f} | "
            f"{r['mech']['reentries']} | {st['slow-d X']['share']:.2f} / "
            f"{st['inv52 X']['share']:.2f} |"
        )
    return "\n".join(out) + "\n"


def tries_rows(res: dict[str, object]) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    rows = []
    po: dict[str, object] = res["pooled41"]  # type: ignore[assignment]
    con: dict[str, dict[str, float]] = po["contrasts"]  # type: ignore[assignment]
    means: dict[str, dict[str, float]] = po["means"]  # type: ignore[assignment]
    kinds = {"slow-d X": "baseline", "inv52 X": "variant", "inv-cal X": "note",
             "slow-d C": "robustness", "inv52 C": "robustness"}  # fmt: skip
    for r in P_RULES:
        label = r.replace(" ", "-")
        extra = "mean per-market weekly Sharpe"
        if r == "inv52 X":
            c = con["inv52 X - slow-d X|all"]
            extra += f"; pooled D vs slow-d-X {c['D']:+.4f}, SE {c['se']:.4f}, z {c['z']:+.2f}"
        if r == "slow-d X":
            extra += "; kfair-1's ov-d-X66 re-scored"
        if kinds[r] == "note":
            extra += "; reference, not selectable"
        rows.append(f"| {now} | {IDEA} | {label}@pooled-41 ({extra}) | {kinds[r]} | train | "
                    f"{po['first']} | 2025-10-31 | {means[r]['sharpe']:.2f} | - | - | "
                    f"{means[r]['turnover']:.2f} |\n")  # fmt: skip
    fr: dict[str, dict[str, object]] = res["frames"]  # type: ignore[assignment]
    for key in ("US-A", "US-B", "six"):
        f = fr[key]
        bk: dict[str, dict[str, float]] = f["books"]  # type: ignore[assignment]
        a, b = f["win"]  # type: ignore[misc]
        for r in P_RULES:
            if key == "US-B" and r.endswith(" C"):
                continue
            kind = "note" if r == "inv-cal X" else "robustness"
            label = f"{r.replace(' ', '-')}@{'six-S' if key == 'six' else 'us-' + key}"
            if kind == "note":
                label += " (reference, not selectable)"
            m = bk[r]
            rows.append(f"| {now} | {IDEA} | {label} | {kind} | train | {a} | {b} | "
                        f"{m['sharpe']:.2f} | {m['total']:+.1%} | {m['mdd']:.1%} | "
                        f"{m['turnover']:.2f} |\n")  # fmt: skip
    pm: dict[str, float] = res["pooled_mech"]  # type: ignore[assignment]
    rows.append(
        f"| {now} | {IDEA} | descriptive (not a try): pooled-41 re-entries "
        f"{pm['reentries_total']:.0f}; realised vol / sigma in the 182 days after re-entry: "
        f"sigma52 {pm['phase fv/slow-d']:.2f}, "
        f"inv52 {pm['phase fv/inv52']:.2f}; other invested days {pm['other fv/slow-d']:.2f}, "
        f"{pm['other fv/inv52']:.2f} (research/ownvol-invested-1.md) | note | train | "
        f"{po['first']} | 2025-10-31 | - | - | - | - |\n"
    )
    return rows


def main() -> None:
    if "--review" in sys.argv:
        review()
        return
    res: dict[str, object] = {"frames": {}}
    frames: dict[str, object] = res["frames"]  # type: ignore[assignment]
    frames |= us_frames()
    frames["six"] = six_frame()
    res["pooled41"] = pooled41()
    if "--check" in sys.argv:  # reproduction gate: print the twin only (card)
        for key in ("six", "US-A"):
            m = frames[key]["books"]["slow-d X"]  # type: ignore[index]
            print(f"check {key} slow-d X sharpe {m['sharpe']:.4f} share {m['share']:.4f}")
        mm = res["pooled41"]["means"]["slow-d X"]  # type: ignore[index]
        print(f"check pooled-41 slow-d X mean sharpe {mm['sharpe']:.4f} share {mm['share']:.4f}")
        return
    res["pooled_mech"] = pooled_mech(res["pooled41"])  # type: ignore[arg-type]
    res["kills"] = kills(frames["US-A"], res["pooled41"])  # type: ignore[arg-type]
    rd = RESEARCH / "results"
    (rd / f"{IDEA}.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    (rd / f"{IDEA}.md").write_text(fmt_report(res))
    if "--log" in sys.argv:
        tries = RESEARCH / "tries.md"
        if f"| {IDEA} | inv52-X@pooled-41" not in tries.read_text():
            with tries.open("a") as fh:
                fh.writelines(tries_rows(res))
            print("logged tries rows")
    print(fmt_report(res))


if __name__ == "__main__":
    main()
