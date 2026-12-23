"""Lane machine-1: the flight simulator. Makes whole research programmes ("worlds") with hidden
winners, writes and reads them, and turns raw series into the evidence a rule may see.

Synthetic only: no market data, no recorded outcome. The recorded gates give only DESIGNS (years,
dose persistence, holding length; `designs()` reads power-floor-1 / gate-power-5 / size-persist-1).

A world is a queue of ideas. Every idea has one or more *legs* (separate stretches of history or
separate markets), each a monthly input series x and outcome series y. A real idea has
y = noise + effect of a known information ratio (IR, annual Sharpe of holding x); a false one has
noise only. File format: `research/machine-format.md`. `save_world` / `load_world` are the format.

    uv run python research/lib/machinesim1.py make OUT_DIR KIND N SEED [knob=value ...]
"""

from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy.signal import lfilter

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
H = 1836  # months of calendar in a world (153 years, the longest recorded gate)
LINE = 3.2093829  # z of 0.10 / 150, the line R1 uses (powercalib1.Z)

# The noise, the flattery of first legs and the follow-ups are set so that a world with few real
# ideas ("sparse") shows what the record shows (machine-1.md, "Does it look like our record?").
# Knobs of a world. A kind is a set of changes to these defaults ("ordinary" = no change).
BASE: dict[str, Any] = {
    "roots": 150,  # ideas waiting at the start, siblings included (150 mechanisms recorded)
    "budget": 134,  # leg tests that may be run (134 recorded gates)
    "pi": 0.20,  # share of mechanisms that are real
    "ir": 0.30,  # size of a real effect (mean when ir_dist is "exp")
    "ir_dist": "exp",  # "fixed", or "exp": floor 0.05 + exponential, mean `ir`
    "legs": (0.85, 0.40),  # chance of a second leg, and of a third given a second
    "p_sib": 0.25,  # share of mechanisms with a sibling input (as W114 / W117)
    "sib_real": 0.7,  # chance a sibling of a real idea is real too
    "rho_sib": 0.6,  # correlation of sibling / follow-up inputs
    "kids": 1,  # follow-up ideas an agent proposes after a promising result
    "kid_open": 1.0,  # they appear only if the parent's first t is at least this
    "hack": 0.3,  # share of first legs already picked over (best of `hack_k` inputs)
    "hack_k": 2,
    "mislabel": False,  # call every first leg fresh, picked over or not
    "leak": 0.0,  # share of later legs called fresh that were in truth picked over as well
    "w_slow": 0.10,  # share of outcome variance in a slow AR(1) part
    "phi_slow": 0.944,  # its monthly coefficient (0.5 a year: the house slow cell)
    "vol_sd": 0.35,  # sd of log volatility (monthly AR(1), coefficient 0.95)
    "df": 5.0,  # tails of the fast noise (Student t); 0 = normal
    "mk_rho": 0.4,  # correlation between markets
    "mk_top": 0.5,  # share of ideas tested on the first market (US shares in the record)
    "units": "return",  # effect constant in "return" units, or in "risk" units
    "tau": 0.3,  # sd of the effect's size between legs, as a share of it
    "rep_x": 1.0,  # multiplies the length of second and third legs
    "years_x": 1.0,  # multiplies every leg's length (what longer histories would buy)
}
_KIND = {"legs": (0.0, 0.0), "p_sib": 0.0, "kids": 0, "hack": 0.0, "w_slow": 0.0, "vol_sd": 0.0,
         "df": 0.0, "mk_rho": 0.0, "mk_top": 0.1, "tau": 0.0, "ir_dist": "fixed"}  # fmt: skip
KINDS: dict[str, dict[str, Any]] = {
    "ideal-30-50": {**_KIND, "pi": 0.3, "ir": 0.5},
    "ideal-10-50": {**_KIND, "pi": 0.1, "ir": 0.5},
    "ideal-30-30": {**_KIND, "pi": 0.3, "ir": 0.3},
    "ideal-10-30": {**_KIND, "pi": 0.1, "ir": 0.3},
    "rich": {"pi": 0.3, "ir": 0.5},
    "ordinary": {},
    "sparse": {"pi": 0.05},
    "live-size": {"ir": 0.15, "pi": 0.3},
    "crowded": {"mk_top": 0.9, "mk_rho": 0.7, "p_sib": 0.6, "rho_sib": 0.8, "kids": 3},
    "slow": {"w_slow": 0.25},
    "fickle": {"tau": 0.8, "hack": 0.9, "hack_k": 4},
    "worst": {"pi": 0.05, "mk_top": 0.9, "mk_rho": 0.7, "p_sib": 0.5, "rho_sib": 0.8, "kids": 3,
              "w_slow": 0.30, "phi_slow": 0.97, "hack": 0.9, "hack_k": 4, "tau": 0.6,
              "vol_sd": 0.5},
    "scarce": {"legs": (0.3, 0.1), "rep_x": 0.5},
    "leaky": {"leak": 0.3, "pi": 0.10},
    "mislabelled": {"mislabel": True, "tau": 0.8, "hack": 0.9, "hack_k": 4},
    "strange": {"units": "risk", "df": 3.0, "phi_slow": 0.99, "w_slow": 0.2, "vol_sd": 0.7,
                "ir_dist": "fixed", "ir": 0.35, "pi": 0.12, "tau": 1.0},
    "empty": {"pi": 0.0},
}  # fmt: skip


def designs() -> np.ndarray:
    """(years, monthly input persistence, hold) of the 75 recorded gate designs. Hold is 12 for
    monthly designs fitted with 12 lags (overlapping yearly outcomes), else 1."""
    a = json.loads((RESULTS / "power-floor-1.json").read_text())["rows"]
    a = {**json.loads((RESULTS / "gate-power-5.json").read_text())["rows"], **a}
    s = json.loads((RESULTS / "gate-size-persist-1.json").read_text())["rows"]
    out = []
    for g in sorted(a):
        q = s[g]
        phi = max(q["acf1"], 0.05) ** (q["ppy"] / 12.0)
        hold = 12 if q["ppy"] == 12 and q["lags"] >= 12 else 1
        out.append((a[g]["years"], min(phi, 0.995), hold))
    return np.array(out, dtype=float)


# Years of the replication legs in the record (R32, R45, R53, R64, R106, R106b, R111, R114, R117)
REP_YEARS = np.array([17.9, 8.4, 98.0, 24.0, 96.0, 33.0, 35.7, 19.0, 19.0])


@dataclass
class Leg:
    x: np.ndarray
    y: np.ndarray
    market: int
    start: int
    fresh: bool  # no study, and no earlier idea of ours, has used these outcomes


@dataclass
class Idea:
    parent: int  # -1 for an idea in the starting queue
    family: int
    open_t: float  # a follow-up exists only once its parent's first t reaches this
    hold: int
    legs: list[Leg]


@dataclass
class World:
    ideas: list[Idea]
    budget: int
    name: str = ""


@dataclass
class Truth:
    real: np.ndarray
    ir: np.ndarray


def ar1(rng: np.random.Generator, phi: float, n: int) -> np.ndarray:
    """Unit-variance AR(1) started in its stationary law."""
    e = rng.standard_normal(n) * math.sqrt(max(1.0 - phi * phi, 0.0))
    e[0] = rng.standard_normal()
    return np.asarray(lfilter([1.0], [1.0, -phi], e))


def unit(x: np.ndarray) -> np.ndarray:
    x = x - x.mean()
    return np.asarray(x / x.std())


def make_world(rng: np.random.Generator, knobs: dict[str, Any]) -> tuple[World, Truth]:
    k = {**BASE, **knobs}
    des = designs() if "_des" not in k else k["_des"]
    nm = 10
    # outcome noise: fast part (common factor, heavy tails, moving volatility) plus a slow part
    f = rng.standard_normal((nm + 1, H))
    fast = math.sqrt(k["mk_rho"]) * f[0] + math.sqrt(1 - k["mk_rho"]) * f[1:]
    if k["df"]:
        chi = rng.chisquare(k["df"], H) / k["df"]
        fast = fast / np.sqrt(chi) * math.sqrt((k["df"] - 2) / k["df"])
    vol = np.ones((nm, H))
    if k["vol_sd"]:
        c = ar1(rng, 0.95, H)
        for i in range(nm):
            lv = math.sqrt(0.7) * c + math.sqrt(0.3) * ar1(rng, 0.95, H)
            vol[i] = np.exp(k["vol_sd"] * lv - k["vol_sd"] ** 2)
    slow = np.stack([ar1(rng, k["phi_slow"], H) for _ in range(nm)]) if k["w_slow"] else 0.0
    noise = vol * (math.sqrt(1 - k["w_slow"]) * fast + math.sqrt(k["w_slow"]) * slow)
    pm = np.full(nm, (1 - k["mk_top"]) / (nm - 1))
    pm[0] = k["mk_top"]

    ideas: list[Idea] = []
    real: list[bool] = []
    irs: list[float] = []

    def draw_ir() -> float:
        if k["ir_dist"] == "fixed":
            return float(k["ir"])
        return 0.05 + float(rng.exponential(max(k["ir"] - 0.05, 1e-6)))

    def window(years: float, m: int, late: bool, before: int) -> tuple[int, int, int]:
        n = int(np.clip(round(years * 12 * k["years_x"]), 48, H - 24))
        end = H - int(rng.integers(0, 24)) if late else before
        return m, max(end - n, 0), n

    def add(parent: int, fam: int, open_t: float, hold: int, phi: float,
            spans: list[tuple[int, int, int]], ir: float, base: list[np.ndarray] | None,
            hacked: bool) -> list[np.ndarray]:  # fmt: skip
        legs, used = [], []
        for j, (m, s, n) in enumerate(spans):
            soiled = hacked if j == 0 else bool(k["leak"] and rng.random() < k["leak"])
            tries = k["hack_k"] if soiled else 1
            e = noise[m, s : s + n]
            best, bx = -np.inf, None
            for _ in range(tries):
                x = ar1(rng, phi, n)
                if base is not None:
                    x = k["rho_sib"] * base[j] + math.sqrt(1 - k["rho_sib"] ** 2) * x
                x = unit(x)
                score = float(x @ e)
                if score > best:
                    best, bx = score, x
            assert bx is not None
            size = ir * (max(0.0, 1 + k["tau"] * rng.standard_normal()) if j else 1.0)
            scale = vol[m, s : s + n] if k["units"] == "risk" else e.std()
            fresh = j > 0 or (parent < 0 and bool(k["mislabel"] or not hacked))
            legs.append(Leg(bx, e + size / math.sqrt(12) * scale * bx, m, s, fresh))
            used.append(bx)
        ideas.append(Idea(parent, fam, open_t, hold, legs))
        real.append(ir > 0)
        irs.append(ir)
        return used

    fam = 0
    later: list[tuple[Any, ...]] = []
    while len(ideas) < k["roots"]:
        yrs, phi, hold = des[rng.integers(len(des))]
        m = int(rng.choice(nm, p=pm))
        spans = [window(yrs, m, True, H)]
        if rng.random() < k["legs"][0]:
            for j in range(1 + int(rng.random() < k["legs"][1])):
                y2 = float(rng.choice(REP_YEARS)) * k["rep_x"]
                s0 = min(s[1] for s in spans if s[0] == m)
                if j == 0 and s0 >= 96 and rng.random() < 0.5:  # earlier years, same market
                    _, s, n = window(y2, m, False, s0)
                    spans.append((m, s, min(n, s0 - s)))
                else:  # another market
                    spans.append(window(y2, int((m + 1 + j + rng.integers(nm - 3)) % nm), True, H))
        r = bool(rng.random() < k["pi"])
        ir = draw_ir() if r else 0.0
        members = 1 + int(rng.random() < k["p_sib"])
        base = None
        for q in range(members):
            mine = ir if q == 0 else (ir if (r and rng.random() < k["sib_real"]) else 0.0)
            idx = len(ideas)
            got = add(-1, fam, -np.inf, int(hold), phi, spans, mine, base,
                      bool(rng.random() < k["hack"]))  # fmt: skip
            base = got if base is None else base
            later.append((idx, fam, int(hold), phi, spans, mine, got))
        fam += 1
    for idx, fm, hold, phi, spans, mine, got in later:
        for _ in range(k["kids"]):
            kid = mine if (mine > 0 and rng.random() < k["sib_real"]) else 0.0
            add(idx, fm, k["kid_open"], hold, phi, spans, kid, got, bool(rng.random() < k["hack"]))
    return World(ideas, int(k["budget"])), Truth(np.array(real), np.array(irs))


# ------------------------------------------------------------------ evidence from one leg


def house_t(x: np.ndarray, y: np.ndarray, hold: int) -> tuple[float, float, float]:
    """The gates' own statistic: slope of the hold-month outcome on x, Newey-West t with 3 lags
    (hold 1) or 12 (hold 12, overlapping). Returns (t, real-null SD of t, z against that null). The
    real null is the phase-randomised input against the actual outcome, in closed form: the slope's
    null variance is the product of the two periodograms summed over frequencies."""
    if hold > 1:
        c = np.concatenate([[0.0], np.cumsum(y)])
        y = c[hold:] - c[:-hold]
        x = x[: len(y)]
    n = len(y)
    a = x - x.mean()
    v = y - y.mean()
    num = float(a @ v)
    sxx = float(a @ a)
    g = a * (v - a * num / sxx)
    var = float(g @ g)
    lags = 12 if hold > 1 else 3
    for q in range(1, lags + 1):
        var += 2 * (1 - q / (lags + 1)) * float(g[q:] @ g[:-q])
    fa, fv = np.abs(np.fft.rfft(a)) ** 2, np.abs(np.fft.rfft(v)) ** 2
    w = np.full(len(fa), 2.0)
    w[0] = 0.0
    if n % 2 == 0:
        w[-1] = 1.0
    # phase randomisation: Var = sum over all frequencies |A|^2 |V|^2 / n^2
    se_real = math.sqrt(float((w * fa * fv).sum())) / n
    se = math.sqrt(max(var, 1e-12))
    return num / se, se_real / se, num / se_real


SLOW_W = np.array([0.0, 0.02, 0.05, 0.10, 0.20, 0.35, 0.5])
SLOW_PRIOR = np.log(np.array([0.2, 0.2, 0.2, 0.2, 0.1, 0.06, 0.04]))
SLOW_PHI = 0.95


def sharp_z(x: np.ndarray, y: np.ndarray) -> tuple[float, float, np.ndarray]:
    """The new statistic. (1) Divide each month's outcome by the volatility known before it, so
    calm months count more. (2) Estimate how much slow noise the outcome has (seven sizes,
    averaged by fit) and give slow swings less weight (generalised least squares by frequency).
    Returns (z, d, weighted input spectrum): under no effect z is about N(0, 1); with effect IR it
    is centred on IR x d."""
    n = len(y)
    y = y - y.mean()
    lr = float(y[: min(60, n)].var())
    e2 = np.asarray(lfilter([0.1], [1.0, -0.9], np.concatenate([[lr], y[:-1] ** 2]),
                            zi=np.array([0.9 * lr]))[0])  # fmt: skip
    u = y / np.sqrt(0.8 * e2 + 0.2 * lr)
    a = np.fft.rfft(x - x.mean())[1:] / math.sqrt(n)
    b = np.fft.rfft(u - u.mean())[1:] / math.sqrt(n)
    om = 2 * math.pi * np.arange(1, len(a) + 1) / n
    ar = (1 - SLOW_PHI**2) / (1 + SLOW_PHI**2 - 2 * SLOW_PHI * np.cos(om))
    w = np.full(len(a), 2.0)
    if n % 2 == 0:
        w[-1] = 1.0
    pb = np.abs(b) ** 2
    shape = (1 - SLOW_W)[:, None] + SLOW_W[:, None] * ar[None]
    c = (w * pb / shape).sum(axis=1) / w.sum()
    ll = -0.5 * (w.sum() * np.log(c) + (w * np.log(shape)).sum(axis=1)) + SLOW_PRIOR
    pw = np.exp(ll - ll.max())
    pw /= pw.sum()
    s = (pw[:, None] * c[:, None] * shape).sum(axis=0)
    inv = w / s
    info = float((inv * np.abs(a) ** 2).sum())
    z = float((inv * (a * np.conj(b)).real).sum()) / math.sqrt(info)
    return z, math.sqrt(info / 12.0), a * np.sqrt(inv) / math.sqrt(info)


# ------------------------------------------------------------------ files


def save_world(path: Path, w: World, t: Truth | None) -> None:
    """PATH.npz holds what the rules may see, PATH.truth.npz the hidden answers."""
    legs = [(i, j, g.market, g.start, len(g.y), int(g.fresh))
            for i, d in enumerate(w.ideas) for j, g in enumerate(d.legs)]  # fmt: skip
    np.savez_compressed(
        path.with_suffix(".npz"),
        budget=np.array(w.budget),
        ideas=np.array([(d.parent, d.family, d.open_t, d.hold) for d in w.ideas], dtype=float),
        legs=np.array(legs, dtype=np.int64),
        x=np.concatenate([g.x for d in w.ideas for g in d.legs]).astype(np.float16),
        y=np.concatenate([g.y for d in w.ideas for g in d.legs]).astype(np.float16),
    )
    if t is not None:
        np.savez_compressed(path.with_suffix(".truth.npz"), real=t.real, ir=t.ir)


def load_world(path: Path) -> World:
    z = np.load(path)
    ideas = [Idea(int(p), int(f), float(o), int(h), []) for p, f, o, h in z["ideas"]]
    x, y = z["x"].astype(float), z["y"].astype(float)
    pos = 0
    for i, j, m, s, n, fresh in z["legs"]:
        if j != len(ideas[i].legs):
            raise ValueError(f"{path.name}: legs of idea {i} are out of order")
        a, b = x[pos : pos + n], y[pos : pos + n]
        if n < 48 or not (np.isfinite(a).all() and np.isfinite(b).all() and a.std() and b.std()):
            raise ValueError(f"{path.name}: leg {j} of idea {i}: short, constant or not finite")
        ideas[i].legs.append(Leg(unit(a), b, int(m), int(s), bool(fresh)))
        pos += int(n)
    if pos != len(x) or pos != len(y):
        raise ValueError(f"{path.name}: series length {len(x)} is not the legs' total {pos}")
    return World(ideas, int(z["budget"]), path.stem)


def load_truth(path: Path) -> Truth:
    z = np.load(path)
    return Truth(z["real"].astype(bool), z["ir"].astype(float))


def main(argv: list[str]) -> None:
    if len(argv) < 5 or argv[0] != "make":
        raise SystemExit(__doc__)
    out, kind, n, seed = Path(argv[1]), argv[2], int(argv[3]), int(argv[4])
    knobs = dict(KINDS[kind])
    for a in argv[5:]:
        key, val = a.split("=", 1)
        if key not in BASE:
            raise SystemExit(f"unknown knob {key}; knobs: {', '.join(BASE)}")
        try:
            knobs[key] = json.loads(val)
        except json.JSONDecodeError:
            knobs[key] = val
    knobs["_des"] = designs()
    out.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        w, t = make_world(np.random.default_rng([seed, i]), knobs)
        save_world(out / f"{kind}-{i:04d}", w, t)
    print(f"{n} worlds of kind {kind} in {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
