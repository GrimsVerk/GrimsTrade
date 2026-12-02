"""reentry-placebo-1: the re-entry lean (reentry-lean-1, #276) against the same lean placed at
depth-matched invested dates without a re-entry (DEP) and at random invested dates (RND), every
book against a rule-X own-vol twin share-matched by design. Card:
research/cards/reentry-placebo-1.md.

    GRIMSTRADE_DATA=<cache root> uv run --with xlrd python -I research/lib/reentryplacebo1.py run

Writes research/results/reentry-placebo-1.{md,json}; `rows <stamp>` also prints tries.md rows.
Sleeves, phases, books, costs, scoring and the bootstrap calendar come from `reentrylean1` and
`reentrylean1_b` unchanged; `book_fast` is `reentrylean1_b.book` on Python floats (checked equal
in the run and in tests).
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reentrylean1 as rl  # noqa: E402
import reentrylean1_b as rb  # noqa: E402

IDEA = "reentry-placebo-1"
TARGET = rb.TARGET  # 0.66
GRID = tuple(round(0.50 + 0.01 * i, 2) for i in range(50))  # 0.50 .. 0.99
R = 100
SEED = 1
NEAREST = 10
DEPTH_GAP_FLAG = 0.25
KINDS = ("DEP", "RND")


# --------------------------------------------------------------------------- windows


def book_fast(
    x: Sequence[float], g: Sequence[float], reset: Sequence[bool], sigma: Sequence[float],
    k: Sequence[float], lean: Sequence[bool], reset_cost: float, target: float,
) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """`reentrylean1_b.book` (lean where `lean` is True) on Python lists."""
    n = len(x)
    out = [0.0] * n
    sh = [0.0] * n
    v = target
    for t in range(n):
        cost = 0.0
        if reset[t]:
            sg = sigma[t]
            kt = k[t]
            if lean[t]:
                a = 1.0
            elif not (math.isfinite(kt) and math.isfinite(sg)):
                a = target
            elif sg == 0:
                a = v
            else:
                a = min(1.0, kt / sg)
            cost = reset_cost * abs(a - v) * g[t]
            v = a
        sh[t] = v
        xt = x[t]
        out[t] = v * xt - cost
        n1 = v * (1 + xt)
        v = n1 / (n1 + 1 - v)
    return np.array(out), np.array(sh)


@dataclass
class Part:
    """One booked segment: the sleeve, its time axis for windows (day ordinals on daily steps,
    month index on monthly steps), the real windows, the placebo start candidates and depths."""

    s: rb.Sleeve
    tt: np.ndarray  # per step: ordinal (daily) or index (monthly)
    re_starts: np.ndarray  # real re-entry window starts (tt units)
    re_lens: np.ndarray  # effective lengths (cut at the next re-entry's start)
    re_depth: np.ndarray  # depth (drawdown / invested sd) at each re-entry start
    cand: np.ndarray  # eligible placebo starts (tt units): invested, not a re-entry
    cand_depth: np.ndarray
    lo: int  # first tt of the span
    hi: int  # last tt of the span + 1


def windows_daily(o: np.ndarray, held: np.ndarray) -> tuple[list[int], list[int]]:
    """(re-entry Mondays, Mondays of invested non-re-entry weeks), `rl.daily_window`'s rules."""
    o = o.astype(np.int64)
    wk = (o - 1) // 7
    w0 = int(wk[0])
    nw = int(wk[-1]) - w0 + 1
    inv = np.zeros(nw, dtype=bool)
    inv[(wk - w0)[held]] = True
    first = 0 if (int(o[0]) - 1) % 7 == 0 else 1
    re, other = [], []
    flat = 0
    for w in range(first, nw):
        mon = (w0 + w) * 7 + 1
        if inv[w]:
            (re if flat >= rl.FLAT_WEEKS else other).append(mon)
            flat = 0
        else:
            flat += 1
    return re, other


def windows_monthly(held: np.ndarray) -> tuple[list[int], list[int]]:
    """(re-entry month indices, invested non-re-entry month indices), `rl.monthly_window`."""
    re, other = [], []
    flat = 0
    for t in range(len(held)):
        if held[t]:
            (re if flat >= rl.FLAT_MONTHS else other).append(t)
            flat = 0
        else:
            flat += 1
    return re, other


def eff_lengths(starts: Sequence[int], full: int) -> np.ndarray:
    """Each window's length, cut where the next window starts."""
    st = list(starts)
    return np.array([min(full, st[i + 1] - st[i]) if i + 1 < len(st) else full
                     for i in range(len(st))], dtype=np.int64)  # fmt: skip


def mask_of(tt: np.ndarray, starts: Sequence[int], lens: Sequence[int]) -> np.ndarray:
    m = np.zeros(len(tt), dtype=bool)
    for s, ln in zip(starts, lens, strict=True):
        m |= (tt >= s) & (tt < s + ln)
    return m


def make_part(s: rb.Sleeve, dd: np.ndarray, sd: float) -> Part:
    held = s.g > 0
    z = dd / sd if sd > 0 else np.zeros(len(dd))
    if s.freq == "w":
        tt = s.o.astype(np.int64)
        re, other = windows_daily(tt, held)
        full = rl.PHASE_DAYS
        lo, hi = int(tt[0]), int(tt[-1]) + 1
        at = np.searchsorted(tt, np.array(re + other, dtype=np.int64))
    else:
        tt = np.arange(len(s.x), dtype=np.int64)
        re, other = windows_monthly(held)
        full = rl.PHASE_MONTHS
        lo, hi = 0, len(tt)
        at = np.array(re + other, dtype=np.int64)
    zd = z[np.minimum(at, len(z) - 1)] if len(at) else np.zeros(0)
    lens = eff_lengths(re, full)
    other_a = np.array(other, dtype=np.int64)
    keep = other_a >= lo
    return Part(s, tt, np.array(re, dtype=np.int64), lens, zd[: len(re)], other_a[keep],
                zd[len(re):][keep], lo, hi)  # fmt: skip


def draw_placebo(p: Part, rng: np.random.Generator, depth: bool) -> tuple[np.ndarray, list[float]]:
    """One placebo draw: the lean mask on p's steps and the depths of the starts placed."""
    span = p.hi - p.lo
    blocked = np.zeros(span, dtype=bool)
    for s, ln in zip(p.re_starts, p.re_lens, strict=True):
        blocked[max(0, s - p.lo) : max(0, s + ln - p.lo)] = True
    starts, lens, deps = [], [], []
    c0 = p.cand - p.lo
    for j in rng.permutation(len(p.re_starts)):
        ln = int(p.re_lens[j])
        cs = np.concatenate([[0], np.cumsum(blocked)])
        fits = c0 + ln <= span
        ok = np.zeros(len(c0), dtype=bool)
        ok[fits] = cs[c0[fits] + ln] - cs[c0[fits]] == 0
        idx = np.flatnonzero(ok)
        if len(idx) == 0:
            continue
        if depth:
            gap = np.abs(p.cand_depth[idx] - p.re_depth[j])
            near = idx[np.argsort(gap, kind="stable")[:NEAREST]]
            c = int(near[rng.integers(len(near))])
        else:
            c = int(idx[rng.integers(len(idx))])
        st = int(p.cand[c])
        blocked[st - p.lo : st - p.lo + ln] = True
        starts.append(st)
        lens.append(ln)
        deps.append(float(p.cand_depth[c]))
    return mask_of(p.tt, starts, lens), deps


# --------------------------------------------------------------------------- data


def load() -> list[list[Part]]:
    """Per series, its parts (#276's segments), with depths on A's scale (invested sd of the
    whole series)."""
    import e4indep1 as ei
    import long_bond
    import pooled1_core as pc
    import pooled2 as p2

    root = long_bond.cache_root()
    raw: list[list[tuple[rb.Sleeve, rl.Series]]] = []
    for specs, grp in ((ei.PRIMARY, "P4"), (ei.SECONDARY, "N5")):
        by: dict[str, list[tuple[rb.Sleeve, rl.Series]]] = {}
        for sp in specs:
            for seg in ei.load_segs(root, sp):
                if ei.scored(seg) < ei.MIN_SCORED:
                    continue
                r = np.array(seg.r)
                by.setdefault(sp.market, []).append((
                    rb.sleeve_monthly(sp.market, grp, seg.months, r, seg.gap, ei.COST,
                                      pc.RESET_COST),
                    rl.from_monthly(sp.market, grp, seg.months, r, seg.gap, ei.COST),
                ))  # fmt: skip
        raw += list(by.values())
    for s in p2.load_nonequity():
        group = "B21" if s.group in p2.JUDGED else s.group
        cost, rc = p2.COST[s.cls], p2.RESET[s.cls]
        if s.freq == "w":
            assert s.d is not None and s.px_ret is not None and s.av is not None
            assert int(s.d[-1]) <= p2.LAST.toordinal()
            raw.append([(rb.sleeve_daily(s.name, group, s.d, s.px_ret, s.av, cost, rc),
                         rl.from_daily(s.name, group, s.d, s.px_ret, s.av, cost))])  # fmt: skip
        else:
            assert s.months is not None and s.r_ret is not None
            raw.append(
                [
                    (
                        rb.sleeve_monthly(s.name, group, s.months, s.r_ret, s.gap, cost, rc),
                        rl.from_monthly(s.name, group, s.months, s.r_ret, s.gap, cost),
                    )
                ]
            )
    out = []
    for parts in raw:
        for sl, se in parts:
            assert np.array_equal(sl.o, se.o) and np.array_equal(sl.x, se.x)
            assert np.array_equal(sl.window, se.window)
        cat = rl.concat([se for _, se in parts])
        inv = cat.held
        sd = float(cat.x[inv].std(ddof=1) * math.sqrt(cat.ann)) if inv.sum() > 2 else math.nan
        out.append([make_part(sl, se.dd, sd) for sl, se in parts])
    return out


# --------------------------------------------------------------------------- books


class Scorer:
    """Scored period returns of a part (weekly compounding as `pooled1_core.weekly`)."""

    def __init__(self, p: rb.Sleeve) -> None:
        self.weekly = p.freq == "w"
        if self.weekly:
            import pooled1_core as pc

            keys = np.array([pc.friday_of(int(o)) for o in p.o])
            self.po, self.inv = np.unique(keys, return_inverse=True)
        else:
            self.po = p.o

    def __call__(self, r: np.ndarray) -> np.ndarray:
        if not self.weekly:
            return r
        out: np.ndarray = np.expm1(np.bincount(self.inv, np.log1p(r), minlength=len(self.po)))
        return out


@dataclass
class SeriesBooks:
    name: str
    group: str
    ann: float
    reentries: int
    po: np.ndarray  # period ordinals (concatenated parts)
    held: np.ndarray  # per step, all parts
    grid_r: np.ndarray  # [grid, steps] daily/monthly step returns of plain rule-X books
    grid_sh_inv: np.ndarray  # mean share on invested steps
    grid_sh_all: np.ndarray
    scorers: list[Scorer]
    cuts: list[int]  # step offsets of parts


def score(sb: SeriesBooks, r: np.ndarray) -> np.ndarray:
    return np.concatenate([sc(r[a:b]) for sc, a, b in zip(sb.scorers, sb.cuts[:-1], sb.cuts[1:],
                                                          strict=True)])  # fmt: skip


def as_lists(p: rb.Sleeve) -> tuple[list[float], list[float], list[bool], list[float]]:
    return (p.x.tolist(), p.g.tolist(), p.reset.tolist(), p.sigma.tolist())


def lean_book(parts: list[Part], masks: list[np.ndarray],
              kx: list[list[float]]) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    rs, shs = [], []
    for p, m, k in zip(parts, masks, kx, strict=True):
        x, g, rs_, sg = as_lists(p.s)
        r, sh = book_fast(x, g, rs_, sg, k, m.tolist(), p.s.reset_cost, TARGET)
        rs.append(r)
        shs.append(sh)
    return np.concatenate(rs), np.concatenate(shs)


def build_grid(parts: list[Part]) -> SeriesBooks:
    s0 = parts[0].s
    scorers = [Scorer(p.s) for p in parts]
    cuts = [0]
    for p in parts:
        cuts.append(cuts[-1] + len(p.s.x))
    held = np.concatenate([p.s.g > 0 for p in parts])
    gr, si, sa = [], [], []
    for tg in GRID:
        rs, shs = [], []
        for p in parts:
            k = rb.k_rule_x(p.s.o, p.s.reset, p.s.sigma, tg).tolist()
            x, g, rs_, sg = as_lists(p.s)
            r, sh = book_fast(x, g, rs_, sg, k, [False] * len(x), p.s.reset_cost, tg)
            rs.append(r)
            shs.append(sh)
        r, sh = np.concatenate(rs), np.concatenate(shs)
        gr.append(r)
        si.append(float(sh[held].mean()))
        sa.append(float(sh.mean()))
    po = np.concatenate([sc.po for sc in scorers])
    return SeriesBooks(s0.name, s0.group, 52.0 if s0.freq == "w" else 12.0,
                       sum(p.s.reentries for p in parts), po, held, np.array(gr), np.array(si),
                       np.array(sa), scorers, cuts)  # fmt: skip


def twin(sb: SeriesBooks, share: float, all_steps: bool = False) -> tuple[np.ndarray, float, bool]:
    """Step returns of the share-matched twin (mix of the two bracketing grid books), its share,
    and whether it is flagged (share outside the grid)."""
    g = sb.grid_sh_all if all_steps else sb.grid_sh_inv
    for j in range(len(g) - 1):
        a, b = g[j], g[j + 1]
        if min(a, b) <= share <= max(a, b) and a != b:
            w = (share - a) / (b - a)
            return (1 - w) * sb.grid_r[j] + w * sb.grid_r[j + 1], share, False
    j = int(np.argmin(np.abs(g - share)))
    return sb.grid_r[j], float(g[j]), True


def sharpe(r: np.ndarray, ann: float) -> float:
    return float(r.mean() / r.std(ddof=1) * math.sqrt(ann))


# --------------------------------------------------------------------------- run


def run(r_draws: int = R) -> dict[str, Any]:
    series = load()
    rng = np.random.default_rng(SEED)
    t0 = time.time()
    b276 = json.loads((rl.RESEARCH / "results" / "reentry-lean-1-b.json").read_text())["per"]
    per: dict[str, dict[str, Any]] = {}
    books: dict[str, tuple[np.ndarray, list[np.ndarray]]] = {}  # name -> (po, [period returns])
    cols: list[str] = []
    for parts in series:
        sb = build_grid(parts)
        kx = [rb.k_rule_x(p.s.o, p.s.reset, p.s.sigma, TARGET).tolist() for p in parts]
        # check: book_fast equals rb.book on the plain and the lean book of the first part
        p0 = parts[0].s
        for lean in (False, True):
            ref, rsh = rb.book(p0, np.array(kx[0]), lean)
            x, g, rs_, sg = as_lists(p0)
            mine, msh = book_fast(x, g, rs_, sg, kx[0], (p0.window & lean).tolist(),
                                  p0.reset_cost, TARGET)  # fmt: skip
            assert np.allclose(ref, mine, atol=1e-15) and np.allclose(rsh, msh, atol=1e-15)
        # real windows: union of effective windows equals the phase mask
        re_masks = [mask_of(p.tt, p.re_starts, p.re_lens) for p in parts]
        for p, m in zip(parts, re_masks, strict=True):
            assert np.array_equal(m, p.s.window), sb.name
        rows: list[np.ndarray] = []
        names: list[str] = []

        def add(nm: str, r: np.ndarray, sb: SeriesBooks = sb, names: list[str] = names,
                rows: list[np.ndarray] = rows) -> None:  # fmt: skip
            names.append(nm)
            rows.append(score(sb, r))

        r_re, sh_re = lean_book(parts, re_masks, kx)
        s_inv, s_all = float(sh_re[sb.held].mean()), float(sh_re.mean())
        t_inv, _, f1 = twin(sb, s_inv)
        t_all, _, f2 = twin(sb, s_all, True)
        j66 = GRID.index(TARGET)
        add("RE", r_re)
        add("RE-twin", t_inv)
        add("RE-twin-all", t_all)
        add("twin-0.66", sb.grid_r[j66])
        row: dict[str, Any] = {
            "group": sb.group, "ann": sb.ann, "reentries": sb.reentries,
            "counted": sb.reentries >= rl.MIN_REENTRIES,
            "share_RE": s_inv, "share_RE_all": s_all, "flag": bool(f1 or f2),
            "re_windows": int(sum(len(p.re_starts) for p in parts)),
            "re_lean_resets": int(sum((p.s.reset & m).sum() for p, m in zip(parts, re_masks,
                                                                           strict=True))),
            "depth_RE": float(np.mean(np.concatenate([p.re_depth for p in parts]))) if
            sb.reentries else math.nan,
        }  # fmt: skip
        for kind in KINDS:
            shares, placed, resets, deps, gap_tw = [], [], [], [], []
            for i in range(r_draws):
                ms, dps = [], []
                for p in parts:
                    m, d = draw_placebo(p, rng, kind == "DEP")
                    ms.append(m)
                    dps += d
                r_pl, sh_pl = lean_book(parts, ms, kx)
                si = float(sh_pl[sb.held].mean())
                tw, tsh, fl = twin(sb, si)
                tw_a, _, fl2 = twin(sb, float(sh_pl.mean()), True)
                row["flag"] = row["flag"] or fl or fl2
                gap_tw.append(abs(tsh - si))
                add(f"{kind}{i}", r_pl)
                add(f"{kind}{i}-twin", tw)
                add(f"{kind}{i}-twin-all", tw_a)
                shares.append(si)
                placed.append(len(dps))
                resets.append(
                    int(sum((p.s.reset & m).sum() for p, m in zip(parts, ms, strict=True)))
                )
                deps += dps
            row[f"share_{kind}"] = float(np.mean(shares))
            row[f"windows_{kind}"] = float(np.mean(placed))
            row[f"lean_resets_{kind}"] = float(np.mean(resets))
            row[f"depth_{kind}"] = float(np.mean(deps)) if deps else math.nan
            row[f"twin_gap_{kind}"] = float(np.max(gap_tw))
        # points
        srs = {nm: sharpe(r, sb.ann) for nm, r in zip(names, rows, strict=True)}
        row["G_RE"] = srs["RE"] - srs["RE-twin"]
        row["G_RE_all"] = srs["RE"] - srs["RE-twin-all"]
        row["d66"] = srs["RE"] - srs["twin-0.66"]
        row["d66_276"] = float(b276[sb.name]["dX"])
        for kind in KINDS:
            row[f"G_{kind}"] = float(np.mean([srs[f"{kind}{i}"] - srs[f"{kind}{i}-twin"]
                                              for i in range(r_draws)]))  # fmt: skip
            row[f"G_{kind}_all"] = float(np.mean([srs[f"{kind}{i}"] - srs[f"{kind}{i}-twin-all"]
                                                  for i in range(r_draws)]))  # fmt: skip
            row[f"Q_{kind}"] = row["G_RE"] - row[f"G_{kind}"]
            row[f"Q_{kind}_all"] = row["G_RE_all"] - row[f"G_{kind}_all"]
        per[sb.name] = row
        books[sb.name] = (sb.po, rows)
        cols = names
        if not math.isclose(row["d66"], row["d66_276"], abs_tol=1e-9):
            raise SystemExit(f"{sb.name}: d66 {row['d66']} != #276's {row['d66_276']}")
        print(f"{sb.name}: reproduction ok ({time.time() - t0:.0f} s)", file=sys.stderr, flush=True)
    boot = bootstrap(per, books, cols, r_draws)
    return {"per": per, "pools": pools(per, boot), "r_draws": r_draws}


def bootstrap(
    per: dict[str, Any], books: dict[str, tuple[np.ndarray, list[np.ndarray]]], cols: list[str],
    r_draws: int,
) -> dict[str, dict[str, np.ndarray]]:  # fmt: skip
    """Per series, bootstrap draws of each statistic (#276's calendar and counts)."""
    m0 = min(int(rl.month_of(v[0][:1])[0]) for v in books.values())
    m1 = max(int(rl.month_of(v[0][-1:])[0]) for v in books.values())
    T = m1 - m0 + 1
    C = rl.draws_counts(T, rl.DRAWS, rl.BLOCK, rl.SEED)
    ix = {nm: i for i, nm in enumerate(cols)}
    out: dict[str, dict[str, np.ndarray]] = {}
    for nm, (po, rows) in books.items():
        ann = per[nm]["ann"]
        mi = rl.month_of(po) - m0
        k = len(rows)
        A = np.zeros((T, 3 * k))
        for c, r in enumerate(rows):
            np.add.at(A[:, 3 * c], mi, 1.0)
            np.add.at(A[:, 3 * c + 1], mi, r)
            np.add.at(A[:, 3 * c + 2], mi, r**2)
        S = C @ A
        sr = rl._sr(S[:, 0::3], S[:, 1::3], S[:, 2::3], ann)  # [draws, books]
        st: dict[str, np.ndarray] = {}
        st["G_RE"] = sr[:, ix["RE"]] - sr[:, ix["RE-twin"]]
        st["G_RE_all"] = sr[:, ix["RE"]] - sr[:, ix["RE-twin-all"]]
        st["d66"] = sr[:, ix["RE"]] - sr[:, ix["twin-0.66"]]
        for kind in KINDS:
            pl = np.array([ix[f"{kind}{i}"] for i in range(r_draws)])
            tw = np.array([ix[f"{kind}{i}-twin"] for i in range(r_draws)])
            ta = np.array([ix[f"{kind}{i}-twin-all"] for i in range(r_draws)])
            st[f"G_{kind}"] = np.nanmean(sr[:, pl] - sr[:, tw], axis=1)
            st[f"G_{kind}_all"] = np.nanmean(sr[:, pl] - sr[:, ta], axis=1)
            st[f"Q_{kind}"] = st["G_RE"] - st[f"G_{kind}"]
            st[f"Q_{kind}_all"] = st["G_RE_all"] - st[f"G_{kind}_all"]
        out[nm] = st
    return out


STATS = ("Q_DEP", "Q_RND", "G_RE", "G_DEP", "G_RND", "d66", "Q_DEP_all", "Q_RND_all", "G_RE_all")


def pools(per: dict[str, Any], boot: dict[str, dict[str, np.ndarray]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for pn, groups in rl.POOLS.items():
        names = [n for n, r in per.items() if r["group"] in groups and r["counted"]]
        if not names:
            continue
        res: dict[str, Any] = {"n": len(names)}
        for k in STATS:
            pts = np.array([per[n][k] for n in names])
            bd = np.nanmean(np.stack([boot[n][k] for n in names]), axis=0)
            se = float(np.nanstd(bd, ddof=1))
            D = float(pts.mean())
            res[k] = {"D": D, "se": se, "z": D / se if se > 0 else math.nan,
                      "se_cluster": float(pts.std(ddof=1) / math.sqrt(len(pts))) if len(pts) > 1
                      else math.nan, "n_pos": int((pts > 0).sum())}  # fmt: skip
        for k in ("share_RE", "share_DEP", "share_RND", "depth_RE", "depth_DEP", "depth_RND",
                  "re_windows", "windows_DEP", "windows_RND", "re_lean_resets",
                  "lean_resets_DEP", "lean_resets_RND", "d66_276"):  # fmt: skip
            res[k] = float(np.nanmean([per[n][k] for n in names]))
        res["flags"] = [n for n in names if per[n]["flag"]]
        res["twin_gap_max"] = float(max(max(per[n]["twin_gap_DEP"], per[n]["twin_gap_RND"])
                                        for n in names))  # fmt: skip
        out[pn] = res
    j, p4, b21 = out["J25"]["Q_DEP"], out["P4"]["Q_DEP"], out["B21"]["Q_DEP"]
    out["kill"] = {
        "z_J25": j["z"] < rl.Z_PASS,
        "P4": p4["D"] <= 0,
        "B21": b21["D"] <= 0,
    }
    dead = [k for k, v in out["kill"].items() if v]
    out["verdict"] = "dead: " + ", ".join(dead) if dead else "passes (seen data; needs new data)"
    return out


# --------------------------------------------------------------------------- report


def write(res: dict[str, Any]) -> str:
    P = res["pools"]
    L = [
        f"# {IDEA} results (generated by `research/lib/reentryplacebo1.py run`; do not edit)",
        "",
        "Books: own-vol rule X at target 0.66 with the share set to 1 at monthly resets inside",
        "lean windows: RE = the re-entry phases (#276's lean book); DEP = the same count and",
        "effective lengths of windows at invested non-re-entry starts drawn among the 10 nearest",
        "in drawdown depth to each re-entry; RND = the same at random invested non-re-entry",
        f"starts ({res['r_draws']} draws each). G = Sharpe(book) - Sharpe(rule-X twin matched to",
        "the book's mean share on invested steps; mix of the two bracketing grid books, targets",
        "0.50..0.99). Q_DEP = G_RE - G_DEP, Q_RND = G_RE - G_RND. '_all' = twin matched on the",
        "all-step mean share (#276's post hoc convention). d66 = RE minus the plain 0.66 twin",
        "(#276's test B, reproduced). SE: #276's joint 12-month block bootstrap (2,000 draws,",
        "seed 0); cl = market-cluster SE.",
        "",
        f"**Verdict (card kill rule): {P['verdict']}.** Kill conditions: "
        + ", ".join(f"{k} {'kills' if v else 'passes'}" for k, v in P["kill"].items()),
        "",
        "| Pool | N | Q_DEP (SE, cl, z) | > 0 | Q_RND (SE, z) | > 0 | G_RE (SE, z) | G_DEP | "
        "G_RND | d66 (#276) |",
        "|---|---:|---|---:|---|---:|---|---:|---:|---|",
    ]

    def c(q: dict[str, Any]) -> str:
        return f"{q['D']:+.4f} ({q['se']:.4f}, z {q['z']:+.2f})"

    for pn, p in P.items():
        if pn in ("kill", "verdict"):
            continue
        q = p["Q_DEP"]
        L.append(
            f"| {pn} | {p['n']} | {q['D']:+.4f} ({q['se']:.4f}, {q['se_cluster']:.4f}, z "
            f"{q['z']:+.2f}) | {q['n_pos']}/{p['n']} | {c(p['Q_RND'])} | {p['Q_RND']['n_pos']}/"
            f"{p['n']} | {c(p['G_RE'])} | {p['G_DEP']['D']:+.4f} | {p['G_RND']['D']:+.4f} | "
            f"{p['d66']['D']:+.4f} ({p['d66_276']:+.4f}) |"
        )
    L += [
        "",
        "Shown: twins matched on all-step mean share (#276's post hoc convention).",
        "",
        "| Pool | Q_DEP_all (SE, z) | Q_RND_all (SE, z) | G_RE_all (SE, z) |",
        "|---|---|---|---|",
    ]
    for pn, p in P.items():
        if pn in ("kill", "verdict"):
            continue
        L.append(f"| {pn} | {c(p['Q_DEP_all'])} | {c(p['Q_RND_all'])} | {c(p['G_RE_all'])} |")
    L += [
        "",
        "Match quality (pool means of series means): depth = drawdown / invested sd at the",
        "window start; windows placed per series; lean resets per series; mean invested share.",
        "",
        "| Pool | depth RE / DEP / RND | windows RE / DEP / RND | lean resets RE / DEP / RND | "
        "share RE / DEP / RND | max twin share gap | flagged series |",
        "|---|---|---|---|---|---:|---|",
    ]
    for pn, p in P.items():
        if pn in ("kill", "verdict"):
            continue
        L.append(
            f"| {pn} | {p['depth_RE']:+.2f} / {p['depth_DEP']:+.2f} / {p['depth_RND']:+.2f} | "
            f"{p['re_windows']:.1f} / {p['windows_DEP']:.1f} / {p['windows_RND']:.1f} | "
            f"{p['re_lean_resets']:.1f} / {p['lean_resets_DEP']:.1f} / {p['lean_resets_RND']:.1f}"
            f" | {p['share_RE']:.3f} / {p['share_DEP']:.3f} / {p['share_RND']:.3f} | "
            f"{p['twin_gap_max']:.1e} | {', '.join(p['flags']) or '-'} |"
        )
    L += [
        "",
        "## Series",
        "",
        "| Series | Group | Re-entries | G_RE | G_DEP | G_RND | Q_DEP | Q_RND | depth RE / DEP / "
        "RND | lean resets RE / DEP / RND | share RE / DEP / RND |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for nm, r in res["per"].items():
        L.append(
            f"| {nm}{'' if r['counted'] else ' (not counted)'}{' (flag)' if r['flag'] else ''} | "
            f"{r['group']} | {r['reentries']} | {r['G_RE']:+.4f} | {r['G_DEP']:+.4f} | "
            f"{r['G_RND']:+.4f} | {r['Q_DEP']:+.4f} | {r['Q_RND']:+.4f} | {r['depth_RE']:+.2f} / "
            f"{r['depth_DEP']:+.2f} / {r['depth_RND']:+.2f} | {r['re_lean_resets']} / "
            f"{r['lean_resets_DEP']:.1f} / {r['lean_resets_RND']:.1f} | {r['share_RE']:.3f} / "
            f"{r['share_DEP']:.3f} / {r['share_RND']:.3f} |"
        )
    text = "\n".join(L) + "\n"
    (rl.RESEARCH / "results" / f"{IDEA}.md").write_text(text)
    (rl.RESEARCH / "results" / f"{IDEA}.json").write_text(json.dumps(res, indent=1) + "\n")
    return text


def rows(res: dict[str, Any], stamp: str) -> list[str]:
    a_per = json.loads((rl.RESEARCH / "results" / "reentry-lean-1.json").read_text())["per"]
    out = []
    for pn, p in res["pools"].items():
        if pn in ("kill", "verdict"):
            continue
        mem = [r for r in a_per.values() if r["group"] in rl.POOLS[pn] and r["counted"]]
        lo, hi = min(r["first"] for r in mem), max(r["last"] for r in mem)
        q = p["Q_DEP"]
        kind = "variant" if pn == "J25" else "robustness"
        extra = f"; verdict {res['pools']['verdict']}" if pn == "J25" else ""
        out.append(
            f"| {stamp} | {IDEA} | reentry-lean-vs-depth-placebo@{pn} (re-entry lean minus the "
            f"same lean at depth-matched invested non-re-entry dates, each against a share-matched "
            f"rule-X twin, target 0.66, {res['r_draws']} placebo draws, {p['n']} series: Q_DEP "
            f"{q['D']:+.4f}, SE {q['se']:.4f}, z {q['z']:+.2f}, {q['n_pos']}/{p['n']} > 0; G_RE "
            f"{p['G_RE']['D']:+.4f}, G_DEP {p['G_DEP']['D']:+.4f}{extra}) | {kind} | train | {lo} "
            f"| {hi} | - | - | - | - |"
        )
        g, qr = p["G_RE"], p["Q_RND"]
        out.append(
            f"| {stamp} | {IDEA} | descriptive (not a try), {pn}: re-entry lean against a "
            f"share-matched rule-X twin by design G_RE {g['D']:+.4f} (SE {g['se']:.4f}, z "
            f"{g['z']:+.2f}, {g['n_pos']}/{p['n']} > 0); minus random-date placebo Q_RND "
            f"{qr['D']:+.4f} (SE {qr['se']:.4f}, z {qr['z']:+.2f}); G_RND {p['G_RND']['D']:+.4f} "
            f"(research/{IDEA}.md) | note | train | {lo} | {hi} | - | - | - | - |"
        )
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "dry":  # timing and checks only, no statistic shown
        t = time.time()
        r = run(2)
        print(f"dry run ok in {time.time() - t:.0f} s; flags "
              f"{[n for n, v in r['per'].items() if v['flag']]}")  # fmt: skip
    elif len(sys.argv) > 1 and sys.argv[1] in ("run", "rows"):
        r = run()
        print(write(r))
        if sys.argv[1] == "rows":
            print("\n".join(rows(r, sys.argv[2] if len(sys.argv) > 2 else "")))
