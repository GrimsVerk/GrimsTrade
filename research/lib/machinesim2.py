"""Lane machine-2: rougher made-up worlds. In machine-1 every kind of world had one setting; here
nearly everything is drawn anew for each world, over a wide range, and most worlds have stale prices
and inputs that react to past outcomes. File format and answers are those of machinesim1.

What a world draws is in `draw`. What an idea draws: the shape of its input (slow, yearly steps,
rare events, smoothed), whether and how strongly it reacts, how late (0 = the outcome of the month
just ended, as a valuation ratio does), and to what: the outcome itself, the outcome in units of
its volatility, only its sign, the sum of three months, or the news behind stale prices.

    uv run python research/lib/machinesim2.py make DIR KIND N SEED
Kinds: rough (all of it), calm (little of it), react (every input reacts), none (rough, but
nothing real).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import machinesim1 as ms
import numpy as np
from machinesim1 import REP_YEARS, H, Idea, Leg, Truth, World, ar1, unit
from scipy.signal import lfilter

NM = 12  # markets
FORMS = ("raw", "scaled", "sign", "three", "news")
KINDS: dict[str, dict[str, Any]] = {
    "rough": {},
    "calm": {"stale": 0.1, "react": 0.1, "w_slow": 0.02, "vol_sd": 0.3, "df": 6.0},
    "react": {"react": 1.0},
    "none": {"pi": 0.0},
}


def draw(rng: np.random.Generator) -> dict[str, Any]:
    """One world's settings."""
    u = rng.uniform
    return {
        "roots": 150, "budget": 134,
        "pi": float(np.clip(rng.beta(1.5, 13.0), 0.005, 0.35)),  # share real: mean 0.10
        "ir": u(0.18, 0.40),  # mean size of a real effect
        "stale": u(0.2, 1.0),  # share of markets with stale prices
        "stale_top": u(0.1, 0.45),  # heaviest weight of last month in a market
        "react": u(0.2, 0.9),  # share of ideas whose input reacts
        "react_top": u(0.3, 0.85),  # strongest reaction
        "w_slow": u(0.0, 0.30),  # mean share of slow noise
        "phi_slow": u(0.85, 0.985),
        "df": u(3.0, 8.0),
        "vol_sd": u(0.2, 0.8),
        "vol_phi": u(0.88, 0.985),
        "phi_up": u(0.4, 1.3),  # under 1: slower inputs than the record's
        "mk_rho": u(0.2, 0.8),
        "mk_top": u(0.2, 0.9),
        "slow_rho": u(0.0, 0.8),
        "x_mk": u(0.0, 0.9),
        "legs": (u(0.5, 0.95), u(0.2, 0.6)),
        "p_sib": u(0.1, 0.6), "sib_real": u(0.5, 0.9), "rho_sib": u(0.5, 0.95),
        "kids": int(rng.integers(0, 3)), "kid_open": u(0.5, 2.0),
        "hack": u(0.1, 0.8), "hack_k": int(rng.integers(2, 7)), "leak": u(0.0, 0.3),
        "mislabel": u(0.0, 0.4),  # share of used first legs called unused
        "tau": u(0.1, 0.8), "miss": u(0.0, 0.3),  # effect varies between legs, or is missing there
        "units": "risk" if rng.random() < 0.5 else "return",
    }  # fmt: skip


def shape(rng: np.random.Generator, kind: int, phi: float, n: int) -> tuple[np.ndarray, np.ndarray]:
    """(AR coefficients, scale of the surprises month by month) of an input."""
    if kind == 1:  # smoothed: an AR(1) averaged again
        b = 0.5
        return np.array([1.0, -(phi + b), phi * b]), np.ones(n)
    if kind == 2:  # rare events that fade
        hit = rng.random(n) < 0.08
        return np.array([1.0, -min(phi, 0.8)]), np.where(hit, 1.0, 0.03)
    return np.array([1.0, -phi]), np.ones(n)


def react_to(form: str, e: np.ndarray, news: np.ndarray, vol: np.ndarray, late: int) -> np.ndarray:
    """What the input reacts to, unit size, aligned so that month t holds an outcome known then."""
    if form == "scaled":
        v = np.clip(e / vol, -4, 4)
    elif form == "sign":
        v = np.sign(e)
    elif form == "three":
        v = np.asarray(lfilter([1.0, 1.0, 1.0], [1.0], e))
    elif form == "news":
        v, late = news, late + 1  # a month later still, or it would truly predict a stale price
    else:
        v = e
    out = np.zeros(len(e))
    out[late + 1 :] = v[: -(late + 1)]
    return out / max(float(out.std()), 1e-9)


def make_input(
    rng: np.random.Generator, kind: int, phi: float, n: int, pull: float, past: np.ndarray | None
) -> np.ndarray:
    a, sc = shape(rng, kind, phi, n + 60)
    s = rng.standard_normal(n + 60) * sc
    if past is not None and pull:
        s = s / s.std()
        s[60:] = pull * past + math.sqrt(1 - pull * pull) * s[60:]
    x = np.asarray(lfilter([1.0], a, s))[60:]
    if kind == 3:  # one value a year, known at the start of the year
        x = np.repeat(x[::12], 12)[:n]
    return unit(x)


def make_world(
    rng: np.random.Generator, knobs: dict[str, Any], note: list[dict[str, Any]] | None = None
) -> tuple[World, Truth]:
    """`note`, if given, receives one line per leg about its input (to study the statistic)."""
    k = {**draw(rng), **knobs}
    des = k["_des"] if "_des" in k else ms.designs()
    f = rng.standard_normal((NM + 1, H))
    fast = math.sqrt(k["mk_rho"]) * f[0] + math.sqrt(1 - k["mk_rho"]) * f[1:]
    chi = rng.chisquare(k["df"], H) / k["df"]
    fast = fast / np.sqrt(chi) * math.sqrt(max(k["df"] - 2, 0.6) / k["df"])
    fast = np.clip(fast, -9, 9)
    c = ar1(rng, k["vol_phi"], H)
    lv = np.stack([math.sqrt(0.7) * c + math.sqrt(0.3) * ar1(rng, k["vol_phi"], H)
                   for _ in range(NM)])  # fmt: skip
    vol = np.exp(k["vol_sd"] * lv - k["vol_sd"] ** 2)
    w = np.minimum(k["w_slow"] * rng.exponential(1.0, (NM, 1)), 0.5)
    both = ar1(rng, k["phi_slow"], H)
    own = np.stack([ar1(rng, k["phi_slow"], H) for _ in range(NM)])
    slow = math.sqrt(1 - k["slow_rho"]) * own + math.sqrt(k["slow_rho"]) * both
    news = vol * (np.sqrt(1 - w) * fast + np.sqrt(w) * slow)
    late = np.where(
        rng.random(NM) < k["stale"], rng.uniform(0.05, max(k["stale_top"], 0.06), NM), 0.0
    )
    noise = news.copy()
    noise[:, 1:] = (1 - late[:, None]) * news[:, 1:] + late[:, None] * news[:, :-1]
    pm = np.full(NM, (1 - k["mk_top"]) / (NM - 1))
    pm[0] = k["mk_top"]

    ideas: list[Idea] = []
    real: list[bool] = []
    irs: list[float] = []

    def window(years: float, m: int, before: int) -> tuple[int, int, int]:
        n = int(np.clip(round(years * 12), 48, H - 24))
        end = H - int(rng.integers(0, 24)) if before == H else before
        return m, max(end - n, 0), min(n, end - max(end - n, 0))

    def add(parent: int, fam: int, open_t: float, hold: int, phi: float, kind: int,
            how: tuple[float, int, str], spans: list[tuple[int, int, int]], ir: float,
            base: list[np.ndarray] | None, hacked: bool) -> list[np.ndarray]:  # fmt: skip
        legs, used, got = [], [], []
        pull, lag, form = how
        world = make_input(rng, kind, phi, H, 0.0, None) if k["x_mk"] and not pull else None
        for j, (m, s, n) in enumerate(spans):
            soiled = hacked if j == 0 else bool(rng.random() < k["leak"])
            e, v = noise[m, s : s + n], vol[m, s : s + n]
            past = react_to(form, e, news[m, s : s + n], v, lag) if pull else None
            best, bx = -np.inf, None
            for _ in range(k["hack_k"] if soiled else 1):
                x = make_input(rng, kind, phi, n, pull, past)
                if world is not None:
                    x = k["x_mk"] * world[s : s + n] + math.sqrt(1 - k["x_mk"] ** 2) * x
                if base is not None:
                    x = k["rho_sib"] * base[j] + math.sqrt(1 - k["rho_sib"] ** 2) * x
                if x.std() < 1e-6:
                    x = rng.standard_normal(n)
                x = unit(x)
                if float(x @ e) > best:
                    best, bx = float(x @ e), x
            assert bx is not None
            size = ir * (max(0.0, 1 + k["tau"] * rng.standard_normal()) if j else 1.0)
            if j and rng.random() < k["miss"]:
                size = 0.0
            scale: Any = v * float(e.std() / v.mean()) if k["units"] == "risk" else float(e.std())
            fresh = (
                (parent < 0 and (not hacked or rng.random() < k["mislabel"])) if j == 0 else True
            )
            legs.append(Leg(bx, e + size / math.sqrt(12) * scale * bx, m, s, bool(fresh)))
            used.append(bx)
            got.append(size)
            if note is not None:
                note.append({"pull": pull, "lag": lag, "form": form, "kind": kind, "phi": phi,
                             "echo": float(late[m]), "slow": float(w[m, 0]), "soiled": soiled,
                             "ir": size, "n": n})  # fmt: skip
        ideas.append(Idea(parent, fam, open_t, hold, legs))
        real.append(ir > 0)
        irs.append(float(np.mean(got)))
        return used

    def reaction() -> tuple[float, int, str]:
        if rng.random() >= k["react"]:
            return 0.0, 0, "raw"
        pull = float(rng.uniform(0.05, max(k["react_top"], 0.06))) * (
            -1 if rng.random() < 0.6 else 1
        )
        return pull, int(rng.choice(4, p=(0.45, 0.25, 0.15, 0.15))), str(rng.choice(FORMS))

    fam = 0
    later: list[tuple[Any, ...]] = []
    while len(ideas) < k["roots"]:
        yrs, phi, hold = des[rng.integers(len(des))]
        phi = float(np.clip(phi ** k["phi_up"], 0.02, 0.995))
        kind = int(rng.choice(4, p=(0.65, 0.12, 0.08, 0.15)))
        m = int(rng.choice(NM, p=pm))
        spans = [window(yrs, m, H)]
        if rng.random() < k["legs"][0]:
            for j in range(1 + int(rng.random() < k["legs"][1])):
                y2 = float(rng.choice(REP_YEARS))
                s0 = min(s[1] for s in spans if s[0] == m)
                if j == 0 and s0 >= 96 and rng.random() < 0.5:
                    spans.append(window(y2, m, s0))
                else:
                    spans.append(window(y2, int((m + 1 + j + rng.integers(NM - 3)) % NM), H))
        r = bool(rng.random() < k["pi"])
        ir = 0.05 + float(rng.exponential(max(k["ir"] - 0.05, 1e-6))) if r else 0.0
        how, base = reaction(), None
        for q in range(1 + int(rng.random() < k["p_sib"])):
            mine = ir if q == 0 or (r and rng.random() < k["sib_real"]) else 0.0
            got = add(-1, fam, -np.inf, int(hold), phi, kind, how, spans, mine, base,
                      bool(rng.random() < k["hack"]))  # fmt: skip
            base = got if base is None else base
            later.append((len(ideas) - 1, fam, int(hold), phi, kind, how, spans, mine, got))
        fam += 1
    for idx, fm, hold, phi, kind, how, spans, mine, got in later:
        for _ in range(k["kids"]):
            kid = mine if (mine > 0 and rng.random() < k["sib_real"]) else 0.0
            add(idx, fm, k["kid_open"], hold, phi, kind, how, spans, kid, got,
                bool(rng.random() < k["hack"]))  # fmt: skip
    return World(ideas, int(k["budget"])), Truth(np.array(real), np.array(irs))


def main(argv: list[str]) -> None:
    if len(argv) != 5 or argv[0] != "make" or argv[2] not in KINDS:
        raise SystemExit(__doc__)
    out, kind, n, seed = Path(argv[1]), argv[2], int(argv[3]), int(argv[4])
    out.mkdir(parents=True, exist_ok=True)
    k = {**KINDS[kind], "_des": ms.designs()}
    for i in range(n):
        w, t = make_world(np.random.default_rng([seed, i]), k)
        ms.save_world(out / f"{kind}-{i:04d}", w, t)
    print(f"{n} worlds of kind {kind} in {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
