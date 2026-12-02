"""reentry-lean-1, test B (run because test A replicated; card research/cards/reentry-lean-1.md):
the explicit re-entry lean book against the plain own-vol twin, both under rule X (and, shown,
both under rule C), on J25 = P4 + B21 (COM8, N5 shown).

    GRIMSTRADE_DATA=<cache root> uv run --with xlrd python -I research/lib/reentrylean1_b.py run

Writes research/results/reentry-lean-1-b.{md,json}; `rows <stamp>` also prints tries.md rows.
Phases, data and the bootstrap calendar come from `reentrylean1` unchanged.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reentrylean1 as rl  # noqa: E402

TARGET = 0.66
WARM_DAYS = 365  # rule X: k only from a reset at least a year after the first finite sigma
KB3_MAX = 1.10
BOOKS = ("twin-X", "lean-X", "twin-C", "lean-C")


@dataclass
class Sleeve:
    """One series' `tsmom12` sleeve on its steps from `start` on, with the reset plan inputs."""

    name: str
    group: str
    freq: str  # "w" (daily steps, weekly scoring) or "m"
    o: np.ndarray  # step ordinals from start
    x: np.ndarray  # sleeve net returns from start
    g: np.ndarray  # tsmom12 position from start
    reset: np.ndarray  # bool: a reset at this step
    sigma: np.ndarray  # frozen pooled-2 sigma at reset steps (nan elsewhere / unknown)
    window: np.ndarray  # re-entry phase window (rl's definition)
    reset_cost: float
    reentries: int
    d_full: np.ndarray | None = None
    start: int = 0


def k_rule_x(o: np.ndarray, reset: np.ndarray, sigma: np.ndarray, target: float) -> np.ndarray:
    """k at each reset from the finite sigmas of strictly earlier resets; nan until the reset
    is WARM_DAYS after the first finite sigma."""
    k = np.full(len(o), np.nan)
    seen: list[float] = []
    f0: int | None = None
    for i in np.flatnonzero(reset):
        if seen and f0 is not None and int(o[i]) - f0 >= WARM_DAYS:
            k[i] = rl_solve(seen, target)
        sg = sigma[i]
        if math.isfinite(sg) and sg > 0:
            if f0 is None:
                f0 = int(o[i])
            seen.append(float(sg))
    return k


def k_rule_c(reset: np.ndarray, sigma: np.ndarray, target: float) -> np.ndarray:
    ok = reset & np.isfinite(sigma) & (sigma > 0)
    k = np.full(len(reset), np.nan)
    if ok.any():
        k[reset] = rl_solve(list(sigma[ok]), target)
    return k


def rl_solve(sig: Sequence[float], target: float) -> float:
    import pooled1_core as pc

    return float(pc.solve_k(sig, target))


def book(
    s: Sleeve, k: np.ndarray, lean: bool, target: float = TARGET
) -> tuple[np.ndarray, np.ndarray]:
    """Net returns and planned share per step: at a reset, share = min(1, k / sigma) (target
    while k or sigma is missing; kept when sigma is 0), or 1 inside a phase window if `lean`;
    drift between resets; reset cost on the traded share while the sleeve is held."""
    n = len(s.x)
    out, sh = np.zeros(n), np.zeros(n)
    v = target
    for t in range(n):
        cost = 0.0
        if s.reset[t]:
            sg = s.sigma[t]
            if lean and s.window[t]:
                a = 1.0
            elif not (math.isfinite(k[t]) and math.isfinite(sg)):
                a = target
            elif sg == 0:
                a = v
            else:
                a = min(1.0, k[t] / sg)
            cost = s.reset_cost * abs(a - v) * s.g[t]
            v = a
        sh[t] = v
        out[t] = v * s.x[t] - cost
        n1 = v * (1 + s.x[t])
        v = n1 / (n1 + 1 - v)
    return out, sh


def sleeve_monthly(
    name: str, group: str, months: Sequence[date], r: np.ndarray, gap: int, cost: float,
    reset_cost: float,
) -> Sleeve:  # fmt: skip
    import pooled2_core as qc

    pos, start = qc.decide_monthly(r, gap)
    p = pos["tsmom12"]
    net = p * r - cost * np.abs(np.diff(p, prepend=0.0))
    n = len(r)
    sig = np.full(n, np.nan)
    for t in range(start + 1, n):  # pooled-2's frozen 36-month sigma, skipping `gap` months
        lo, hi = t - gap - qc.SIGMA_MONTHS, t - gap
        if lo >= start:
            sig[t] = float(net[lo:hi].std(ddof=1) * math.sqrt(12))
    held = p[start:] > 0
    win, nre = rl.monthly_window(held)
    reset = np.ones(n - start, dtype=bool)
    reset[0] = False  # as `own_vol_monthly`: the first scored month holds the target
    o = np.array([m.toordinal() for m in months[start:]], dtype=np.int64)
    return Sleeve(name, group, "m", o, net[start:], p[start:], reset, sig[start:], win,
                  reset_cost, nre)  # fmt: skip


def sleeve_daily(
    name: str, group: str, d: np.ndarray, px: np.ndarray, av: np.ndarray, cost: float,
    reset_cost: float,
) -> Sleeve:  # fmt: skip
    import pooled1_core as pc
    import pooled2_core as qc

    dec = qc.decide_weekly(d, px, av)
    start = dec.first_ok + 1 + pc.LAG
    n = len(px)
    pos = pc.held(n, dec.at["tsmom12"])
    x = pc.returns(px, pos, cost)
    o = d[start:].astype(np.int64)
    held = pos[start:] > 0
    win, nre = rl.daily_window(o, held)
    reset = np.zeros(n - start, dtype=bool)
    sig = np.full(n - start, np.nan)
    for k in range(start + 1, n):  # `own_vol_weekly`'s month resets and sigma (skip 1)
        if date.fromordinal(int(d[k])).month != date.fromordinal(int(d[k - 1])).month:
            reset[k - start] = True
            sig[k - start] = qc.sigma52_skip(d, x, k, start, 1)
    return Sleeve(name, group, "w", o, x[start:], pos[start:], reset, sig, win, reset_cost,
                  nre, d, start)  # fmt: skip


def load() -> list[list[Sleeve]]:
    import e4indep1 as ei
    import long_bond
    import pooled1_core as pc
    import pooled2 as p2

    root = long_bond.cache_root()
    out: list[list[Sleeve]] = []
    for specs, grp in ((ei.PRIMARY, "P4"), (ei.SECONDARY, "N5")):
        by: dict[str, list[Sleeve]] = {}
        for sp in specs:
            for seg in ei.load_segs(root, sp):
                if ei.scored(seg) < ei.MIN_SCORED:
                    continue
                by.setdefault(sp.market, []).append(
                    sleeve_monthly(
                        sp.market, grp, seg.months, np.array(seg.r), seg.gap, ei.COST, pc.RESET_COST
                    )  # fmt: skip
                )
        out += list(by.values())  # segments stay separate books (as ownvol-indep-1)
    for s in p2.load_nonequity():
        group = "B21" if s.group in p2.JUDGED else s.group
        cost, rc = p2.COST[s.cls], p2.RESET[s.cls]
        if s.freq == "w":
            assert s.d is not None and s.px_ret is not None and s.av is not None
            assert int(s.d[-1]) <= p2.LAST.toordinal()
            out.append([sleeve_daily(s.name, group, s.d, s.px_ret, s.av, cost, rc)])
        else:
            assert s.months is not None and s.r_ret is not None
            out.append([sleeve_monthly(s.name, group, s.months, s.r_ret, s.gap, cost, rc)])
    return out


def run_books(
    parts: list[Sleeve],
) -> tuple[np.ndarray, dict[str, np.ndarray], dict[str, float]]:
    """Scored period ordinals, period returns of each book, mean planned share of each book.
    P4/N5 segments are booked separately (own k each) and concatenated."""
    per_o: list[np.ndarray] = []
    rets: dict[str, list[np.ndarray]] = {b: [] for b in BOOKS}
    shs: dict[str, list[np.ndarray]] = {b: [] for b in BOOKS}
    for p in parts:
        kx = k_rule_x(p.o, p.reset, p.sigma, TARGET)
        kc = k_rule_c(p.reset, p.sigma, TARGET)
        for b, k, lean in (("twin-X", kx, False), ("lean-X", kx, True),
                           ("twin-C", kc, False), ("lean-C", kc, True)):  # fmt: skip
            r, sh = book(p, k, lean)
            shs[b].append(sh)
            if p.freq == "w":
                import pooled1_core as pc

                assert p.d_full is not None
                full = np.zeros(len(p.d_full))
                full[p.start :] = r
                fo, w = pc.weekly(p.d_full, full, p.start)
                rets[b].append(w)
                po = fo
            else:
                rets[b].append(r)
                po = p.o
        per_o.append(po)
    shares = {b: float(np.concatenate(v).mean()) for b, v in shs.items()}
    return (np.concatenate(per_o), {b: np.concatenate(v) for b, v in rets.items()}, shares)


def maxdd(r: np.ndarray) -> float:
    lv = np.cumprod(1 + r)
    return float(-(lv / np.maximum.accumulate(lv) - 1).min())


def run() -> dict[str, Any]:
    sl = load()
    per: dict[str, dict[str, Any]] = {}
    data: dict[str, tuple[np.ndarray, dict[str, np.ndarray], float]] = {}
    for parts in sl:
        s = parts[0]
        po, rets, shares = run_books(parts)
        ann = 52.0 if s.freq == "w" else 12.0
        row: dict[str, Any] = {"group": s.group, "reentries": sum(p.reentries for p in parts)}
        row["counted"] = row["reentries"] >= rl.MIN_REENTRIES
        for b in BOOKS:
            r = rets[b]
            row[b] = {
                "sharpe": float(r.mean() / r.std(ddof=1) * math.sqrt(ann)),
                "mdd": maxdd(r),
                "share": shares[b],
            }
            row[b]["mdd_per_share"] = row[b]["mdd"] / shares[b]
        for rule in ("X", "C"):
            row[f"d{rule}"] = row[f"lean-{rule}"]["sharpe"] - row[f"twin-{rule}"]["sharpe"]
            row[f"ddr{rule}"] = row[f"lean-{rule}"]["mdd_per_share"] / row[f"twin-{rule}"][
                "mdd_per_share"]  # fmt: skip
        per[s.name] = row
        data[s.name] = (po, rets, ann)
    # bootstrap on the same monthly calendar as test A
    m0 = min(int(rl.month_of(v[0][:1])[0]) for v in data.values())
    m1 = max(int(rl.month_of(v[0][-1:])[0]) for v in data.values())
    T = m1 - m0 + 1
    C = rl.draws_counts(T, rl.DRAWS, rl.BLOCK, rl.SEED)
    boot: dict[str, dict[str, np.ndarray]] = {}
    for nm, (po, rets, ann) in data.items():
        mi = rl.month_of(po) - m0
        srs = {}
        for b in BOOKS:
            A = np.zeros((T, 3))
            np.add.at(A[:, 0], mi, 1.0)
            np.add.at(A[:, 1], mi, rets[b])
            np.add.at(A[:, 2], mi, rets[b] ** 2)
            S = C @ A
            srs[b] = rl._sr(S[:, 0], S[:, 1], S[:, 2], ann)
        boot[nm] = {"X": srs["lean-X"] - srs["twin-X"], "C": srs["lean-C"] - srs["twin-C"]}
    pools: dict[str, Any] = {}
    for pn, groups in rl.POOLS.items():
        names = [n for n, r in per.items() if r["group"] in groups and r["counted"]]
        if not names:
            continue
        res: dict[str, Any] = {"n": len(names)}
        for rule in ("X", "C"):
            pts = np.array([per[n][f"d{rule}"] for n in names])
            bd = np.nanmean(np.stack([boot[n][rule] for n in names]), axis=0)
            se = float(np.nanstd(bd, ddof=1))
            D = float(pts.mean())
            res[rule] = {
                "D": D, "se": se, "z": D / se, "n_pos": int((pts > 0).sum()),
                "kb3": float(np.median([per[n][f"ddr{rule}"] for n in names])),
                "share_twin": float(np.mean([per[n][f"twin-{rule}"]["share"] for n in names])),
                "share_lean": float(np.mean([per[n][f"lean-{rule}"]["share"] for n in names])),
                "sharpe_twin": float(np.mean([per[n][f"twin-{rule}"]["sharpe"] for n in names])),
                "sharpe_lean": float(np.mean([per[n][f"lean-{rule}"]["sharpe"] for n in names])),
            }  # fmt: skip
        pools[pn] = res
    j, p4, b21 = pools["J25"]["X"], pools["P4"]["X"], pools["B21"]["X"]
    kills = {
        "KB1": j["z"] < rl.Z_PASS,
        "KB2": p4["D"] <= 0 or b21["D"] <= 0,
        "KB3": j["kb3"] > KB3_MAX,
    }
    verdict = "dead on " + ", ".join(k for k, v in kills.items() if v) if any(
        kills.values()) else "passes all three (a lead for a carded follow-up only)"  # fmt: skip
    return {"per": per, "pools": pools, "kills": kills, "verdict": verdict}


def write(res: dict[str, Any]) -> str:
    L = [
        "# reentry-lean-1 test B (generated by `research/lib/reentrylean1_b.py run`; do not edit)",
        "",
        "Lean = own-vol with the share set to 1 at monthly resets inside a re-entry phase; twin =",
        f"plain own-vol; both target {TARGET}, same k rule (X: k from earlier resets' sigmas, a",
        "year of warm-up; C: one k over the scored window, in-sample, shown). d = Sharpe(lean) -",
        "Sharpe(twin) on scored weekly / monthly returns. KB3 = median over series of",
        "[maxDD / mean share](lean) / [maxDD / mean share](twin). SE as test A.",
        "",
        f"**Verdict B: {res['verdict']}.** Kills: "
        + ", ".join(f"{k} {'kills' if v else 'passes'}" for k, v in res["kills"].items()),
        "",
        "| Pool | N | Rule | Sharpe twin / lean | D (SE, z) | ahead | mean share twin / lean | "
        "KB3 ratio |",
        "|---|---:|---|---|---|---:|---|---:|",
    ]
    for pn, p in res["pools"].items():
        for rule in ("X", "C"):
            q = p[rule]
            L.append(
                f"| {pn} | {p['n']} | {rule} | {q['sharpe_twin']:.3f} / {q['sharpe_lean']:.3f} | "
                f"{q['D']:+.3f} ({q['se']:.3f}, z {q['z']:+.2f}) | {q['n_pos']}/{p['n']} | "
                f"{q['share_twin']:.2f} / {q['share_lean']:.2f} | {q['kb3']:.3f} |"
            )
    L += [
        "",
        "## Series (rule X; d under C beside)",
        "",
        "| Series | Group | Re-entries | Sharpe twin | Sharpe lean | d X | d C | share twin / lean "
        "| maxDD twin / lean | KB3 ratio X |",
        "|---|---|---:|---:|---:|---:|---:|---|---|---:|",
    ]
    for nm, r in res["per"].items():
        t, ln = r["twin-X"], r["lean-X"]
        L.append(
            f"| {nm}{'' if r['counted'] else ' (not counted)'} | {r['group']} | "
            f"{r['reentries']} | {t['sharpe']:+.3f} | {ln['sharpe']:+.3f} | {r['dX']:+.3f} | "
            f"{r['dC']:+.3f} | {t['share']:.2f} / {ln['share']:.2f} | {t['mdd']:.1%} / "
            f"{ln['mdd']:.1%} | {r['ddrX']:.3f} |"
        )
    text = "\n".join(L) + "\n"
    (rl.RESEARCH / "results" / f"{rl.IDEA}-b.md").write_text(text)
    (rl.RESEARCH / "results" / f"{rl.IDEA}-b.json").write_text(json.dumps(res, indent=1) + "\n")
    return text


def rows(res: dict[str, Any], stamp: str) -> list[str]:
    out = []
    a_per = json.loads((rl.RESEARCH / "results" / f"{rl.IDEA}.json").read_text())["per"]
    for pn, p in res["pools"].items():
        mem = [r for r in a_per.values() if r["group"] in rl.POOLS[pn] and r["counted"]]
        lo, hi = min(r["first"] for r in mem), max(r["last"] for r in mem)
        for rule in ("X", "C"):
            q = p[rule]
            kind = "variant" if (pn == "J25" and rule == "X") else "robustness"
            tag = "reentry-lean" + ("" if rule == "X" else "-C")
            extra = f"; verdict B {res['verdict']}" if kind == "variant" else ""
            out.append(
                f"| {stamp} | {rl.IDEA} | {tag}@{pn} (lean book minus own-vol twin, rule {rule}, "
                f"target {TARGET}, {p['n']} series: mean dSharpe {q['D']:+.3f}, SE {q['se']:.3f}, "
                f"z {q['z']:+.2f}, ahead {q['n_pos']}/{p['n']}, KB3 ratio {q['kb3']:.3f}, mean "
                f"share {q['share_twin']:.2f} -> {q['share_lean']:.2f}{extra}) | {kind} | train | "
                f"{lo} | {hi} | {q['sharpe_lean']:.2f} | - | - | - |"
            )
        if pn == "J25":
            q = p["X"]
            out.append(
                f"| {stamp} | {rl.IDEA} | own-vol-twin-X@J25 (plain own-vol, rule X, target "
                f"{TARGET}, {p['n']} series, mean Sharpe) | baseline | train | {lo} | {hi} | "
                f"{q['sharpe_twin']:.2f} | - | - | - |"
            )
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("run", "rows"):
        r = run()
        print(write(r))
        if sys.argv[1] == "rows":
            print("\n".join(rows(r, sys.argv[2] if len(sys.argv) > 2 else "")))
