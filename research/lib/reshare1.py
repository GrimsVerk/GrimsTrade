"""reshare-1: after a fast risk cut on the `tsmom12` sleeve, lift the share back to the slow
own-vol share on a fixed timetable. Card: research/cards/reshare-1.md.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/reshare1.py

Data, forecasts, the overlay, windows and measures come from fastcap-1 (`fastcap1.py`, imported,
not edited). New here: the re-share state machine (`reshare_targets`, pure numpy, tested offline
in `tests/test_reshare1.py`) and one k rule for every book (a constant k solved in-sample for a
mean daily share of T = 0.66). `main` appends the card's rows to `tries.md` (first run only) and
writes `research/results/reshare-1.md` (+ `.json`). Nothing after 2025-10-31 is read.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402

IDEA = "reshare-1"
T = 0.66  # mean daily share every book is matched to (fastcap-1's realised exposure)
MARGIN = 0.75  # an episode starts when the fast share is below MARGIN x the slow share
N_MAIN = 42
N_ROB = (21, 63)
FC = "ewma10"


@dataclass
class Plan:
    target: np.ndarray  # target by decision day (nan: no reset)
    in_ep: np.ndarray  # decision day inside an episode
    starts: int  # episodes started


def reshare_targets(
    f: np.ndarray, s: np.ndarray, weekday: np.ndarray, n: int, margin: float = MARGIN
) -> Plan:
    """Card state machine on decision days. normal: target f; an episode starts on the first day
    with f < margin x s (j = 0). In an episode j counts weekdays after its start; the episode
    ends (target f, normal) on the first day f >= s; otherwise target = max(f, s x min(1, j/n)).
    Days with f or s missing: no target, j still advances on weekdays."""
    m = len(f)
    out = np.full(m, np.nan)
    ep = np.zeros(m, dtype=bool)
    fl, sl, wl = f.tolist(), s.tolist(), weekday.tolist()
    active = False
    j = 0
    starts = 0
    for i in range(m):
        if active and wl[i]:
            j += 1
        a, b = fl[i], sl[i]
        if not (a == a and b == b):  # nan
            ep[i] = active
            continue
        if active:
            if a >= b:
                active = False
                out[i] = a
            else:
                out[i] = max(a, b * min(1.0, j / n))
        elif a < margin * b:
            active, j = True, 0
            starts += 1
            out[i] = a
        else:
            out[i] = a
        ep[i] = active
    return Plan(out, ep, starts)


def share(k: float, sigma: np.ndarray) -> np.ndarray:
    """min(1, k / sigma); nan where sigma is missing or not positive."""
    with np.errstate(divide="ignore", invalid="ignore"):
        x = np.where(np.isfinite(sigma) & (sigma > 0), np.minimum(1.0, k / sigma), np.nan)
    out: np.ndarray = x
    return out


def lagged(target: np.ndarray, lag: int) -> np.ndarray:
    """A target decided on D applies from D + lag."""
    out = np.full(len(target), np.nan)
    out[lag:] = target[: len(target) - lag]
    return out


def match(build: Callable[[float], fc.Book], win: slice, hi: float = 5.0) -> tuple[float, fc.Book]:
    """Constant k (or scale) with the book's mean daily share over `win` equal to T."""
    return fc.match_k(build, win, T, hi)


@dataclass
class Result:
    books: dict[str, dict[str, dict[str, object]]] = field(default_factory=dict)
    diffs: dict[str, dict[str, dict[str, float]]] = field(default_factory=dict)
    kills: dict[str, dict[str, dict[str, bool]]] = field(default_factory=dict)
    k: dict[str, dict[str, float]] = field(default_factory=dict)
    eps: dict[str, dict[str, dict[str, float]]] = field(default_factory=dict)
    wins: dict[str, tuple[str, str]] = field(default_factory=dict)
    crash: dict[str, list[tuple[str, str, str]]] = field(default_factory=dict)


def run_frame(
    fr: fc.Frame, key: str, win: tuple[date, date], deciding: Sequence[fc.Window],
    shown: Sequence[fc.Window], res: Result,
) -> None:  # fmt: skip
    days = fr.days
    sl = fr.sl(*win)
    wk = np.array([d.weekday() < 5 for d in days])
    every = np.ones(len(days), dtype=bool)
    sf, ss = fr.fast[FC], fr.sig52
    res.wins[key] = (str(win[0]), str(win[1]))
    res.crash[key] = [(n, str(a), str(z)) for n, a, z in deciding]

    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(fr.ex, fr.gross, lagged(target, fc.LAG), fc.BAND, fc.COST)

    books: dict[str, fc.Book] = {}
    ks, books["slow-d"] = match(lambda k: ov(share(k, ss)), sl)
    kf, books["fc-ewma10"] = match(lambda k: ov(share(k, sf)), sl)
    kk = {"slow-d": ks, "fc-ewma10": kf}
    res.eps[key] = {}
    for n in (N_MAIN, *N_ROB):

        def build(c: float, n: int = n) -> fc.Book:
            return ov(reshare_targets(share(c * kf, sf), share(c * ks, ss), wk, n).target)

        c, books[f"rs-{n}"] = match(build, sl)
        kk[f"rs-{n} scale"] = c
        p = reshare_targets(share(c * kf, sf), share(c * ks, ss), wk, n)
        yrs = (win[1] - win[0]).days / 365.25
        st = sum(
            1 for i in range(sl.start, min(sl.stop, len(days)))
            if p.in_ep[i] and (i == 0 or not p.in_ep[i - 1])
        )  # fmt: skip
        res.eps[key][f"rs-{n}"] = {"in_episode": float(p.in_ep[sl].mean()), "per_year": st / yrs}
    # fastcap-1's own book (expanding k), tie-back only
    kx = fc.expanding_k(days, sf, every)
    books["fc-ewma10-x"] = fc.overlay(
        fr.ex, fr.gross, fc.plan(sf, kx, every, fc.LAG), fc.BAND, fc.COST
    )
    books["fixed"] = fc.overlay(fr.ex, fr.gross, np.where(fc.fridays(days), T, np.nan), 0.0)
    res.k[key] = kk
    calm = fc.calm_mask(fr, win, list(deciding) + list(shown))
    res.books[key] = {n: fc.measures(fr, b, win, deciding, shown, calm) for n, b in books.items()}
    for m in res.books[key].values():
        m["rebound_gain"] = float(m["crash_rebound"]) + float(m["crash_loss"])  # type: ignore[arg-type]
    bk = res.books[key]
    lt, lf = float(bk["slow-d"]["crash_loss"]), float(bk["fc-ewma10"]["crash_loss"])  # type: ignore[arg-type]
    for m in bk.values():
        lm = float(m["crash_loss"])  # type: ignore[arg-type]
        m["kept"] = (lt - lm) / (lt - lf) if lt != lf else math.nan
    e = {n: b.ex[sl] for n, b in books.items()}
    rs = [f"rs-{n}" for n in (N_MAIN, *N_ROB)]
    pairs = [(n, "slow-d") for n in [*rs, "fc-ewma10", "fc-ewma10-x", "fixed"]]
    pairs += [(n, "fc-ewma10") for n in rs]
    res.diffs[key] = {f"{a} - {b}": fc.sharpe_diff(e[a], e[b]) for a, b in pairs}
    df = res.diffs[key]
    res.kills[key] = {
        n: fc.verdict(bk[n], bk["slow-d"], df[f"{n} - slow-d"]) for n in [*rs, "fc-ewma10"]
    }


def kind(key: str, name: str) -> str:
    if key != "six S":
        return "robustness"
    if name == f"rs-{N_MAIN}":
        return "variant"
    return "robustness" if name.startswith("rs-") else "baseline"


def tries_rows(res: Result) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    rows = []
    for key, books in res.books.items():
        a, b = res.wins[key]
        for name, m in books.items():
            rows.append(
                f"| {now} | {IDEA} | {name}@{key.replace(' ', '-')} | {kind(key, name)} | train "
                f"| {a} | {b} | {m['sharpe']:.2f} | {m['total']:+.1%} | {m['mdd']:.1%} | "
                f"{m['turnover']:.2f} |\n"
            )
    return rows


def fmt_report(res: Result) -> str:
    out = [
        "# reshare-1: timed re-share after a fast risk cut on `tsmom12` (tables)",
        "",
        "Card: `cards/reshare-1.md`. Written by `lib/reshare1.py` (fastcap-1's data, forecasts, "
        "overlay and measures). Books: the `tsmom12` sleeve x share + bills, lag 2, band 0.05, "
        "5 bps a reset. Every book except `fc-ewma10-x` (fastcap-1's expanding k) and `fixed` has "
        f"a constant k solved in-sample for a mean daily share of {T}. `slow-d` = sigma52 "
        "own-vol (the deciding twin); `fc-ewma10` = 10-day EWMA cap; `rs-N` = fast cap, and "
        "after the fast share falls below 0.75 x the slow share a floor rising linearly from 0 to "
        "the slow share over N weekdays. Crash loss = minus the summed log growth over the "
        "deciding windows; crash + rebound = peak to trough + 91; rebound = trough + 1..+91; "
        "kept = part of `fc-ewma10`'s crash saving against `slow-d` kept. Calm = annualised mean "
        "excess on calm days. d = paired stationary bootstrap (block 20, 2,000 draws).",
        "",
    ]
    for key, books in res.books.items():
        a, b = res.wins[key]
        out += [f"## {key}: {a}..{b}", "",
                "Deciding fast-crash windows: " + "; ".join(
                    f"{n} {x}..{y}" for n, x, y in res.crash[key]), "",
                "| Book | Share | Sharpe | Growth/yr | MDD | Crash loss | Crash + rebound | "
                "Rebound | Kept | Calm excess/yr | Turnover/yr | Resets/yr | Cost/yr |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
        for n, m in books.items():
            out.append(
                f"| {n} | {m['share']:.3f} | {m['sharpe']:.3f} | {m['cagr']:.1%} | "
                f"{m['mdd']:.1%} | {m['crash_loss']:+.3f} | {m['crash_rebound']:+.3f} | "
                f"{m['rebound_gain']:+.3f} | {m['kept']:.2f} | {m['calm_mean']:+.2%} | "
                f"{m['turnover']:.2f} | {m['resets']:.1f} | {m['cost']:.2%} |"
            )
        wn = list(next(iter(books.values()))["windows"])  # type: ignore[call-overload]
        out += ["", "Per window: log growth in the window / to trough + 91 (share on the peak "
                "day):", "", "| Book | " + " | ".join(wn) + " |",
                "|---|" + "---|" * len(wn)]  # fmt: skip
        for n, m in books.items():
            cells = []
            for w in wn:
                c = m["windows"][w]  # type: ignore[index]
                cells.append(f"{c['log']:+.3f} / {c['log_rebound']:+.3f} ({c['peak_share']:.2f})")
            out.append(f"| {n} | " + " | ".join(cells) + " |")
        out += ["", "| Sharpe difference | d | SE | d/SE | p |", "|---|---:|---:|---:|---:|"]
        for pair, dd in res.diffs[key].items():
            out.append(f"| {pair} | {dd['d']:+.3f} | {dd['se']:.3f} | "
                       f"{dd['d'] / dd['se']:+.2f} | {dd['p']:.3f} |")  # fmt: skip
        out += ["", "| Kill rule against `slow-d` (True kills) | K1 crash loss | K2 crash + "
                "rebound | K3 Sharpe |", "|---|---|---|---|"]  # fmt: skip
        for n, kl in res.kills[key].items():
            out.append(f"| {n} | {kl['K1']} | {kl['K2']} | {kl['K3']} |")
        out += ["", "Episodes: " + "; ".join(
            f"{n} {v['in_episode']:.0%} of days, {v['per_year']:.1f} a year"
            for n, v in res.eps[key].items()), "",
            "k: " + ", ".join(f"{n} {v:.4f}" for n, v in res.k[key].items()), ""]  # fmt: skip
    return "\n".join(out) + "\n"


def main() -> None:
    import harness

    res = Result()
    fr6, _ = fc.six()
    run_frame(fr6, "six S", (date(1997, 2, 1), fc.LAST), fc.F6, fc.SHOWN, res)
    fru, level = fc.us()
    allw = fc.fast_falls(fru.days, level)
    for key, win in (("us US-A", (date(1930, 7, 1), date(1993, 12, 31))),
                     ("us US-B", (date(1994, 1, 1), fc.LAST))):  # fmt: skip
        ws = [w for w in allw if w[1] >= win[0] and w[2] + timedelta(days=fc.REBOUND) <= win[1]]
        run_frame(fru, key, win, ws, (), res)
    res_dir = harness.RESEARCH / "results"
    (res_dir / "reshare-1.md").write_text(fmt_report(res))
    dump = {"books": res.books, "diffs": res.diffs, "kills": res.kills, "k": res.k,
            "episodes": res.eps, "wins": res.wins, "crash": res.crash}  # fmt: skip
    (res_dir / "reshare-1.json").write_text(json.dumps(dump, indent=1) + "\n")
    if f"| {IDEA} | rs-{N_MAIN}@six-S |" not in harness.TRIES.read_text():
        with harness.TRIES.open("a") as fh:
            fh.writelines(tries_rows(res))
        print("logged tries rows")
    print(fmt_report(res))


if __name__ == "__main__":
    main()
