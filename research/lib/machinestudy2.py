"""Lane machine-2: is the evidence right when nothing is real? Made-up single tests only.

    uv run python research/lib/machinestudy2.py grid N SEED [--json OUT]     # every mixture
    uv run python research/lib/machinestudy2.py odd N SEED [--json OUT]      # reactions left out
    uv run python research/lib/machinestudy2.py strange N SEED [--json OUT]  # outcomes left out
    uv run python research/lib/machinestudy2.py past N SEED [--json OUT]     # made of past prices
    uv run python research/lib/machinestudy2.py part N SEED [--json OUT]     # why it failed
    uv run python research/lib/machinestudy2.py power N SEED [--json OUT]    # cost to real effects

For each cell: mean, spread and tails of z without effect, old statistic and new. A good one has
mean 0, spread 1, and z over 1.645 / 2.5 / 3.2 in 5% / 0.62% / 0.07% of tests.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import machinerules1 as mr
import machinerules2 as m2
import machinesim1 as ms
import numpy as np
from scipy.signal import lfilter

NEWS_LATE = 1  # an input that follows the news behind a stale price must do so a month late


def outcome(rng: np.random.Generator, n: int, echo: float, slow: float, rough: bool,
            slow_phi: float = 0.96) -> tuple[np.ndarray, np.ndarray, np.ndarray]:  # fmt: skip
    """(outcomes, the news behind them, their volatility)"""
    m = n + 120
    df, vs = (3.5, 0.6) if rough else (8.0, 0.2)
    fast = np.clip(rng.standard_t(df, m) * math.sqrt((df - 2) / df), -9, 9)
    vol = np.exp(vs * ms.ar1(rng, 0.96, m))
    news = vol * (math.sqrt(1 - slow) * fast + math.sqrt(slow) * ms.ar1(rng, slow_phi, m))
    y = news.copy()
    y[1:] = (1 - echo) * news[1:] + echo * news[:-1]
    return y, news, vol


def pulled(rng: np.random.Generator, drive: np.ndarray, pull: float, phi: float) -> np.ndarray:
    """Slow input whose surprises are part `drive` (already moved to when it is known)."""
    s = pull * drive / max(float(drive.std()), 1e-9)
    s = s + math.sqrt(max(1 - pull * pull, 0.0)) * rng.standard_normal(len(drive))
    return np.asarray(lfilter([1.0], [1.0, -phi], s))


def later(v: np.ndarray, k: int) -> np.ndarray:
    return np.concatenate([np.zeros(k), v[:-k]])


def total(v: np.ndarray, k: int) -> np.ndarray:
    return np.asarray(np.convolve(v, np.ones(k))[: len(v)])


def draw_n_phi(rng: np.random.Generator, des: np.ndarray) -> tuple[int, float]:
    years, phi, _ = des[rng.integers(len(des))]
    return int(np.clip(years * 12, 60, 1200)), float(phi)


ODD: dict[str, Callable[[np.random.Generator, np.ndarray, np.ndarray, np.ndarray, float], Any]] = {
    # name: (rng, y, news, vol, phi) -> input. Reactions the repair does not model as such.
    "none": lambda r, y, w, v, p: ms.ar1(r, p, len(y)),
    "12-month sum of outcomes": lambda r, y, w, v, p: later(total(y, 12), 1),
    "minus 12-month sum": lambda r, y, w, v, p: -later(total(y, 12), 1),
    "minus 36-month sum": lambda r, y, w, v, p: -later(total(y, 36), 1),
    "price level (minus)": lambda r, y, w, v, p: -later(np.cumsum(y), 1),
    "price ratio, 0.97": lambda r, y, w, v, p: -later(lfilter([1.0], [1.0, -0.97], y), 1),
    "past volatility": lambda r, y, w, v, p: later(lfilter([0.1], [1.0, -0.9], np.abs(y)), 1),
    "past falls": lambda r, y, w, v, p: later(lfilter([0.1], [1.0, -0.9], np.maximum(-y, 0)), 1),
    "reacts to falls only": lambda r, y, w, v, p: pulled(r, later(np.minimum(y, 0), 1), 0.7, p),
    "reacts 6 to 9 months late": lambda r, y, w, v, p: pulled(
        r, later(total(y, 4), 6), -0.7, p),
    "reacts 7 months late": lambda r, y, w, v, p: pulled(r, later(y, 8), -0.7, p),
    "reacts in the first half only": lambda r, y, w, v, p: pulled(
        r, later(y, 1) * (np.arange(len(y)) < len(y) / 2), -0.7, p),
    "sign changes half way": lambda r, y, w, v, p: pulled(
        r, later(y, 1) * np.where(np.arange(len(y)) < len(y) / 2, 1, -1), 0.7, p),
    "steps once a year, reacts": lambda r, y, w, v, p: np.repeat(
        pulled(r, later(total(y, 12), 1)[::12], -0.7, p**12), 12)[: len(y)],
    "news a month late": lambda r, y, w, v, p: pulled(r, later(w, 1 + NEWS_LATE), 0.7, p),
}  # fmt: skip


def _two_month(y: np.ndarray) -> np.ndarray:
    return np.asarray(lfilter([0.5, 0.3, 0.2], [1.0], y))


STRANGE: dict[str, Callable[[np.random.Generator, int], np.ndarray]] = {
    # outcomes the noise model of the repair does not contain
    "as modelled": lambda r, n: outcome(r, n, 0.2, 0.1, True)[0],
    "bouncing prices": lambda r, n: outcome(r, n, -0.2, 0.05, True)[0],
    "echo over two months": lambda r, n: _two_month(outcome(r, n, 0.0, 0.05, True)[0]),
    "very long swings": lambda r, n: outcome(r, n, 0.0, 0.2, True, 0.995)[0],
    "two years of momentum": lambda r, n: outcome(r, n, 0.0, 0.4, True, 0.8)[0],
    "wild first half": lambda r, n: (
        outcome(r, n, 0.2, 0.1, True)[0] * np.where(np.arange(n + 120) < 120 + n / 2, 4.0, 1.0)
    ),
    "yearly rhythm": lambda r, n: (
        outcome(r, n, 0.2, 0.05, True)[0] + 0.7 * np.cos(2 * math.pi * np.arange(n + 120) / 12)
    ),
}
INPUTS: dict[str, Callable[[np.random.Generator, np.ndarray, float], Any]] = {
    "plain": lambda r, y, p: ms.ar1(r, p, len(y)),
    "up +0.7": lambda r, y, p: pulled(r, later(y, 1), 0.7, p),
    "down -0.7": lambda r, y, p: pulled(r, later(y, 1), -0.7, p),
    "minus 12-month sum": lambda r, y, p: -later(total(y, 12), 1),
    "past volatility": lambda r, y, p: later(lfilter([0.1], [1.0, -0.9], np.abs(y)), 1),
    "straight line in time": lambda r, y, p: np.arange(len(y)) * r.choice([-1.0, 1.0]),
    "one step in time": lambda r, y, p: (
        (np.arange(len(y)) > 120 + r.uniform(0.2, 0.8) * (len(y) - 120)) * r.choice([-1.0, 1.0])
    ),
    "yearly rhythm": lambda r, y, p: np.cos(
        2 * math.pi * (np.arange(len(y)) + r.integers(12)) / 12
    ),
}


def strange(n: int, seed: int) -> dict[str, Any]:
    out, des = {}, ms.designs()
    for a, (yk, ymake) in enumerate(STRANGE.items()):
        for b, (xk, xmake) in enumerate(INPUTS.items()):
            rng, z = np.random.default_rng([seed, a, b]), []
            for _ in range(n):
                m, phi = draw_n_phi(rng, des)
                y = ymake(rng, m)
                x = np.asarray(xmake(rng, y, phi), dtype=float)[-m:]
                z.append(both(x, y[-m:]))
            q = np.array(z)
            out[f"{yk} | {xk}"] = c = {"tests": n, "old": line(q[:, 0]), "new": line(q[:, 1])}
            show(f"{yk} | {xk}", c)
    return out


def line(z: np.ndarray) -> dict[str, float]:
    return {"mean": float(z.mean()), "sd": float(z.std()), "over_1.645": float((z > 1.645).mean()),
            "over_2.5": float((z > 2.5).mean()), "over_3.2": float((z > 3.2).mean())}  # fmt: skip


def both(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    x = ms.unit(x)
    return ms.sharp_z(x, y - y.mean())[0], m2.clean_z(x, y)[0]


def cell(n: int, seed: list[int], make: Callable[..., Any], **kw: Any) -> dict[str, Any]:
    rng, des = np.random.default_rng(seed), ms.designs()
    z = []
    for _ in range(n):
        m, phi = draw_n_phi(rng, des)
        y, news, vol = outcome(rng, m, **kw)
        x = make(rng, y, news, vol, phi)
        z.append(both(x[-m:], y[-m:]))
    a = np.array(z)
    return {"tests": n, "old": line(a[:, 0]), "new": line(a[:, 1])}


def show(name: str, c: dict[str, Any]) -> None:
    f = lambda q: (f"{q['mean']:6.2f} {q['sd']:5.2f} {100 * q['over_1.645']:5.1f}% "  # noqa: E731
                   f"{100 * q['over_2.5']:5.2f}% {100 * q['over_3.2']:5.2f}%")  # fmt: skip
    print(f"{name:52s} old {f(c['old'])} | new {f(c['new'])}", flush=True)


def grid(n: int, seed: int) -> dict[str, Any]:
    out = {}
    for rough in (False, True):
        for echo in (0.0, 0.4):
            for slow in (0.0, 0.3):
                for pull in (0.0, 0.15, 0.4, 0.7, -0.15, -0.4, -0.7):
                    for lag in range(4) if pull else (0,):

                        def make(r: Any, y: Any, w: Any, v: Any, p: float,
                                 lag: int = lag, pull: float = pull) -> Any:  # fmt: skip
                            return pulled(r, later(y, lag + 1), pull, p)

                        name = (
                            f"rough {rough:d} echo {echo} slow {slow} react {pull:+.2f} lag {lag}"
                        )
                        key = [
                            seed,
                            rough,
                            int(10 * echo),
                            int(10 * slow),
                            int(100 * pull + 100),
                            lag,
                        ]
                        out[name] = cell(n, key, make, echo=echo, slow=slow, rough=rough)
    return out


def odd(n: int, seed: int) -> dict[str, Any]:
    out = {}
    for echo, slow in ((0.0, 0.05), (0.4, 0.05), (0.0, 0.3), (0.4, 0.3)):
        for i, (k, make) in enumerate(ODD.items()):
            name = f"{k}, echo {echo} slow {slow}"
            out[name] = cell(n, [seed, i], make, echo=echo, slow=slow, rough=True)
            show(name, out[name])
    return out


def power(n: int, seed: int, ir: float = 0.4) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for pull in (0.0, -0.15, -0.4, -0.7, 0.4, 0.7):
        rng, des, z = np.random.default_rng([seed, int(100 * pull + 100)]), ms.designs(), []
        for _ in range(n):
            m, phi = draw_n_phi(rng, des)
            y, _, _ = outcome(rng, m, 0.1, 0.05, True)
            x = ms.unit(pulled(rng, later(y, 1), pull, phi)[-m:])
            y = y[-m:] + ir / math.sqrt(12) * y[-m:].std() * x
            a, b = ms.sharp_z(x, y - y.mean()), m2.clean_z(x, y)
            z.append((a[0], ir * a[1], b[0], ir * b[1]))
        q = np.mean(z, axis=0)
        out[f"react {pull:+.2f}"] = dict(zip(("old z", "old expected", "new z", "new expected"),
                                             map(float, q), strict=True))  # fmt: skip
        print(pull, " ".join(f"{v:.2f}" for v in q), flush=True)
    return out


# Inputs made from the market's own past: weights on its last outcomes, how much of the input is
# something else, and that part's monthly memory.
PAST: dict[str, tuple[np.ndarray, float, float]] = {
    "nothing from past prices": (np.zeros(1), 1.0, 0.95),
    "last month, turned": (-np.ones(1), 0.0, 0.0),
    "last 12 months": (np.ones(12), 0.0, 0.0),
    "last 12 months without the last one": (np.r_[0.0, np.ones(11)], 0.0, 0.0),
    "price over its 10-month average": (np.arange(9, 0, -1) / 10, 0.0, 0.0),
    "months 13 to 60, turned": (np.r_[np.zeros(12), -np.ones(48)], 0.0, 0.0),
    "valuation, 9/10 price": (-(0.98 ** np.arange(240)), 0.1, 0.98),
    "valuation, half price": (-(0.98 ** np.arange(240)), 0.5, 0.98),
    "last 12 months of a market 0.6 alike": (np.ones(12), 0.64, -1.0),
}


def past(n: int, seed: int) -> dict[str, Any]:
    """What is left of real ideas (IR 0.5 and 1) whose input is made from past prices. `kept`: the
    evidence a test holds over the evidence planned from the input alone."""
    out: dict[str, Any] = {}
    tab = mr.own_bar_table()
    for no, (name, (w, part, phi)) in enumerate(PAST.items()):
        for ir in (0.0, 0.5, 1.0):
            rng, des, rows = np.random.default_rng([seed, no]), ms.designs(), []
            for _ in range(n):
                m, slow = draw_n_phi(rng, des)
                e, _, _ = outcome(rng, m + len(w), rng.choice([0.0, 0.3]), 0.05, True)
                own = np.convolve(e, w)[: len(e)]
                if phi < 0:  # the same sum of what the other market does by itself
                    other = np.convolve(rng.standard_normal(len(e)) * e.std(), w)[: len(e)]
                else:
                    other = ms.ar1(rng, slow if name.startswith("nothing") else phi, len(e))
                a, b = math.sqrt(1 - part) / (own.std() or 1.0), math.sqrt(part) / other.std()
                y, x = e.copy(), np.zeros(len(e))
                push = ir / math.sqrt(12) * float(e[-m:].std())
                for t in range(len(w), len(e)):
                    x[t] = a * (w @ y[t - len(w) : t][::-1]) + b * other[t - 1]
                    y[t] = e[t] + push * x[t]
                x, y = ms.unit(x[-m:]), y[-m:]
                idea = ms.Idea(-1, 0, 0.0, 1, [ms.Leg(x, y, 0, 0, True)])
                old, new = mr.read_leg(tab, idea, 0), m2.read2(tab, idea, 0)
                plan = mr.plan_leg(x, True).d
                rows.append((new.d / plan, old.d / plan, new.z, old.z, old.t / old.bar))
            q = np.array(rows)
            out[f"{name}, IR {ir}"] = c = {
                "kept": float(np.median(q[:, 0])), "kept_low": float(np.quantile(q[:, 0], 0.1)),
                "kept_high": float(np.quantile(q[:, 0], 0.9)),
                "kept_old": float(np.median(q[:, 1])),
                "under_half": float((q[:, 0] < 0.5).mean()),
                "z": float(q[:, 2].mean()), "z_old": float(q[:, 3].mean()),
                "over_2": float((q[:, 2] > 2).mean()), "over_2_old": float((q[:, 3] > 2).mean()),
                "today": float((q[:, 4] >= 1).mean()),
            }  # fmt: skip
            print(f"{name:38s} IR {ir}  " + "  ".join(f"{k} {v:.2f}" for k, v in c.items()),
                  flush=True)  # fmt: skip
    return out


def summary(res: dict[str, Any]) -> None:
    for w in ("old", "new"):
        q = {k: np.array([c[w][k] for c in res.values()]) for k in next(iter(res.values()))[w]}
        n = next(iter(res.values()))["tests"]
        print(f"{w}: {len(res)} cells of {n} tests. mean {q['mean'].min():.2f} to "
              f"{q['mean'].max():.2f}; spread {q['sd'].min():.2f} to {q['sd'].max():.2f}; over "
              + ", ".join(f"{k[5:]}: {100 * q[k].mean():.2f}% (worst {100 * q[k].max():.1f}%)"
                          for k in q if k.startswith("over")))  # fmt: skip


def part(n: int, seed: int) -> dict[str, Any]:
    """Why machine2 failed its hidden test. The input falls (or rises) at once after gains and has a
    slow life of its own. It foretells nothing. It answers either the whole outcome or only the part
    of it that is new, not the part priced one or two months late, or the slow drift."""
    out: dict[str, Any] = {}
    for no, (way, share) in enumerate(
        (("nothing late", 0.0), ("priced late", 0.55), ("drift", 0.1))
    ):
        for whole in (True, False):
            for w in (-0.75, 0.75):
                rng, q = np.random.default_rng([seed, no, whole, int(w > 0)]), []
                for _ in range(n):
                    new, other, own = rng.standard_normal((3, 780))
                    if way == "drift":
                        other = ms.ar1(rng, 0.96, 780)
                    else:
                        other = np.asarray(lfilter([0.4, 0.35, 0.25], [1.0], other)) / 0.5874
                    y = math.sqrt(1 - share) * new + math.sqrt(share) * other
                    answer = lfilter(
                        [math.sqrt(1 - 0.09)], [1, -0.3], later(y if whole else new, 1)
                    )
                    slow = lfilter([math.sqrt(1 - 0.94**2)], [1, -0.94], own)
                    x = ms.unit((math.sqrt(1 - w * w) * slow + w * answer)[-480:])
                    y = y[-480:] - y[-480:].mean()
                    q.append((float(x @ y) / y.std() / math.sqrt(480), m2.clean_z(x, y)[0]))
                a = np.array(q)
                name = f"{way}, answers {'the whole' if whole else 'the new part'}, {w:+.2f}"
                out[name] = c = {"plain t": float(a[:, 0].mean()), "repaired": line(a[:, 1])}
                print(f"{name:46s} plain t {c['plain t']:5.2f}  repaired z {a[:, 1].mean():5.2f}, "
                      f"over 2.5 {100 * float((a[:, 1] > 2.5).mean()):5.1f}%",
                      flush=True)  # fmt: skip
    return out


STUDIES = {"grid": grid, "odd": odd, "strange": strange, "power": power, "past": past, "part": part}


def main(argv: list[str]) -> None:
    if len(argv) < 3 or argv[0] not in STUDIES:
        raise SystemExit(__doc__)
    res = STUDIES[argv[0]](int(argv[1]), int(argv[2]))
    if argv[0] == "grid":
        summary(res)
        for k, c in sorted(res.items(), key=lambda a: -a[1]["new"]["over_1.645"])[:8]:
            show(k, c)
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
