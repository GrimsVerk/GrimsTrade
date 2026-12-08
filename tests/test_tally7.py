"""Offline tests of research/lib/tally7.py (family assignment, W115 / R106b adapters on toy
panels, the at-most-k-passes combination, the check E switch)."""

from __future__ import annotations

import importlib
import itertools
import sys
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t7: Any = importlib.import_module("tally7")
t3: Any = importlib.import_module("tally3")
ls: Any = importlib.import_module("lendstd1")
jg: Any = importlib.import_module("jstgates1")
ma: Any = importlib.import_module("moneyasknown1")


def test_family_assignment() -> None:
    assert [g for g in t7.FAMILY if t7.enters(g)] == ["W115", "R106b"]
    assert sorted(t7.passes_counted()) == ["W114", "W117"]
    assert t7.FAMILY["W119"][2] and not t7.enters("W119")  # pending: never in a headline
    assert t7.FAMILY["W118"][0] == "none" and not t7.enters("W118")  # variance outcome
    for g in ("W112", "W113", "W116"):
        assert t7.FAMILY[g][0] == "none"
    assert not any(f == "survey" for f, _, _ in t7.FAMILY.values())


def test_combine_switch() -> None:
    assert t7.combine(0.20, 30) == "bound"
    assert t7.combine(-0.25, 100) == "bound"
    assert t7.combine(0.199, 500) == "independent"
    assert t7.combine(0.9, 29) == "independent"
    assert t7.combine(float("nan"), 0) == "independent"


def test_at_most_against_brute_force() -> None:
    rng = np.random.default_rng(1)
    n_g, n_d = 4, 30
    block = [rng.random((n_g, n_d)) < 0.3, rng.random((n_g, n_d)) < 0.5]
    indep = [rng.random(n_g), rng.random(n_g)]
    for k in (0, 1, 2):
        got = t7.at_most([b.astype(float) for b in block], indep, k)
        want = np.zeros(n_g)
        for g in range(n_g):
            tot = 0.0
            for d in range(n_d):
                nb = int(block[0][g, d]) + int(block[1][g, d])
                for outc in itertools.product((0, 1), repeat=2):
                    pr = np.prod([indep[i][g] if o else 1 - indep[i][g] for i, o in
                                  enumerate(outc)])  # fmt: skip
                    if nb + sum(outc) <= k:
                        tot += pr
            want[g] = tot / n_d
        assert np.allclose(got, want)
    # k = 0 is the all-fail product
    f0 = t7.at_most([b.astype(float) for b in block], indep, 0)
    allf = (~block[0] & ~block[1]).mean(axis=1) * (1 - indep[0]) * (1 - indep[1])
    assert np.allclose(f0, allf)


def toy_w115(effect: float, seed: int = 0) -> tuple[Any, dict[int, dict[int, float]]]:
    rng = np.random.default_rng(seed)
    dose = {0: {q: float(v) for q, v in zip(range(100, 240), rng.standard_normal(140) * 9,
                                             strict=True)},
            1: {q: float(v) for q, v in zip(range(130, 240), rng.standard_normal(110) * 3,
                                             strict=True)}}  # fmt: skip
    cs, sl, xs, ys, c12, rv = [], [], [], [], [], []
    for c, first in ((0, 150), (1, 170)):
        sd = np.std(list(dose[c].values()))
        for q in range(first, 240):
            cs.append(c)
            sl.append(q)
            xs.append(dose[c][q])
            c12.append(rng.standard_normal())
            rv.append(rng.standard_normal())
            ys.append(effect * dose[c][q] / sd + 0.3 * c12[-1] + rng.standard_normal())
    rw = ls.Rows(np.array(cs), np.array(sl), [date(2000, 1, 1)] * len(cs), np.array(xs, float),
                 np.array(ys, float), np.array(c12, float), np.array(rv, float), [])  # fmt: skip
    return rw, dose


def test_w115_adapter_reproduces_the_gate_fit() -> None:
    rw, dose = toy_w115(-0.3)
    x0 = ls.scale(rw, rw.x)
    _, t_gate = ls.fit(rw, x0)
    sd = t7.scaled_dose(dose, rw.country, rw.x)
    cap, cells = t7.w115_capture(rw, sd)
    assert np.allclose(cap.x[:, 0], x0, rtol=0, atol=1e-12)
    p, grid = t3.panel_from_capture(cap, cells, sd, 1)
    t_ad, n_ad = t3.adapter_t(p, grid, 0)
    assert n_ad == len(rw.y) and abs(t_ad - t_gate) < 1e-10
    assert t_ad <= -2  # a known negative effect sits on the fitter's (predicted) side
    inv = {v: k for k, v in t7.W115_MARKETS.items()}
    sdi = {inv[c]: s for c, s in sd.items()}
    for k in (8, 20, 47):  # shifted calendars on the k = 0 scale (card)
        raw = ls.shifted_dose(rw, sdi, k)
        ok = np.isfinite(raw)
        t_k = ls.fit(ls.subset(rw, ok), raw[ok])[1]
        ta, na = t3.adapter_t(p, grid, k)
        assert na == int(ok.sum()) and abs(ta - t_k) < 1e-10


def test_r106b_side_convention(monkeypatch: Any) -> None:
    """A known positive money effect (outcome of t + 2 rises with money growth of t) shows as
    b < 0, t <= -2 on R106b's fed dose with no y flip: the fitter's predicted side."""
    rng = np.random.default_rng(3)
    isos = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]
    years = list(range(1950, 2001))
    d = {i: {t: float(v) for t, v in zip(years, rng.standard_normal(len(years)), strict=True)}
         for i in isos}  # fmt: skip
    y = {i: {t: (0.05 * d[i][t - 2] if t - 2 in d[i] else 0.0) + 0.05 * rng.standard_normal()
             for t in years} for i in isos}  # fmt: skip
    dp = {i: {t: float(rng.standard_normal()) for t in years} for i in isos}
    z = ma.feed(d)
    rows = jg.base_rows(isos, years[5:], y, z, dp, None, {})
    des = jg.Design(rows, dp, None)
    res: list[Any] = []
    # under pytest the module jstgates1 holds can differ from sys.modules' entry: capture the one
    # it calls
    monkeypatch.setitem(sys.modules, "gatepower", jg.gp)
    cap = t3.capture(lambda: res.append(jg.stat(des, y, z)))
    assert res[0].b < 0 and res[0].t <= -2
    cells = [(str(i), int(t1) - 1) for i, t1 in rows]
    p, grid = t3.panel_from_capture(cap, cells, z, t7.FLIP["R106b"])
    t_ad, _ = t3.adapter_t(p, grid, 0)
    assert abs(t_ad - res[0].t) < 1e-10 and t_ad <= -2
    # side check of the card: adapter t = -(predicted sign x t in gate orientation)
    t_gate = -res[0].t
    assert abs(t_ad - (-(t7.PRED["R106b"] * t_gate))) < 1e-12
