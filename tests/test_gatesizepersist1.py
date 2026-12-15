"""Offline tests of gate-size-persist-1's pure pieces (research/lib/gatesizepersist1.py)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
gs: Any = importlib.import_module("gatesizepersist1")
gp4: Any = importlib.import_module("gatepower4")
pc: Any = importlib.import_module("powercalib1")


def _ar1(n: int, rho: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = np.zeros(n)
    for i in range(1, n):
        x[i] = rho * x[i - 1] + rng.standard_normal()
    return x


def test_pooled_acf1_recovers_ar1_and_skips_gaps() -> None:
    x = _ar1(20_000, 0.8, 1)
    a, med, pairs = gs.pooled_acf1(x[:, None])
    assert abs(a - 0.8) < 0.02 and abs(med - a) < 1e-12 and pairs == 19_999
    g = np.column_stack([x[:10_000], _ar1(10_000, 0.0, 2)])
    g[5_000, 0] = np.nan  # one gap: the two pairs around it are dropped
    a2, med2, pairs2 = gs.pooled_acf1(g)
    assert pairs2 == 2 * 9_999 - 2
    # pooled: weighted by each market's variance, 0.8 x 2.78 / (2.78 + 1) = 0.59
    assert abs(a2 - 0.8 * (1 / 0.36) / (1 / 0.36 + 1)) < 0.03
    assert 0.35 < med2 < 0.45  # the median of two markets is their mean


def test_pooled_acf1_market_means_removed() -> None:
    x = _ar1(5_000, 0.0, 3)
    g = np.column_stack([x, x + 100.0])  # a level difference between markets is not persistence
    a, _, _ = gs.pooled_acf1(g)
    assert abs(a) < 0.05


def test_rates_and_nominal() -> None:
    t = np.array([-1.0, 1.9, 2.0, 3.3, np.nan])
    r = gs.rates(t)
    assert r["t2"] == 2 / 5 and r["bar"] == 1 / 5 and r["z05"] == 3 / 5
    assert math.isclose(gs.NOMINAL["t2"], 0.02275, abs_tol=1e-5)
    assert math.isclose(gs.NOMINAL["bar"], 0.10 / pc.MECHANISMS, rel_tol=1e-9)


def test_rank_pass_negative_side() -> None:
    t0 = np.array([-2.5, -2.5, -1.9, -3.0])
    tk = np.array([[-2.6, 0.0, -5.0, -3.1], [-2.7, 0.0, -5.0, -3.2], [0.0, 0.0, 0.0, 0.0]])
    # rank of t0 among {t0, tk}: 3, 1, 3 (and t > -2), 3
    assert gs.rank_pass(t0, tk, need=2).tolist() == [False, True, False, False]
    assert gs.rank_pass(t0, tk, need=3).tolist() == [True, True, False, True]


def test_flag_uses_slow_cells_only() -> None:
    nom = gs.NOMINAL["t2"]
    sizes = {"Gaussian": {"t2": 5 * nom}, "slow20": {"t2": 1.9 * nom}, "stale": {"t2": nom}}
    assert not gs.flag(sizes)
    sizes["stale"]["t2"] = 2.1 * nom
    assert gs.flag(sizes)


def test_gaussian_cell_reproduces_syn_crit() -> None:
    rng = np.random.default_rng(7)
    dose = np.cumsum(rng.standard_normal((60, 3)), axis=0)
    dose[:5, 2] = np.nan
    for effects in ("market", "two-way"):
        c, n = gp4.syn_crit(dose, 12, 3, effects, 4_000)
        tn = gs.null_t(dose, 12, 3, effects, gs.CELLS[0], 4_000, (pc.SEED, 60, 3), burn=True)
        assert n == tn.size
        assert float(np.quantile(tn, 1 - 0.10 / pc.MECHANISMS)) == c


def test_slow_noise_inflates_size_on_persistent_dose_only() -> None:
    dose = _ar1(240, 0.97, 4)[:, None]
    white = _ar1(240, 0.0, 5)[:, None]
    slow = gs.CELLS[2]
    gauss = gs.CELLS[0]
    n = 6_000
    tp = gs.null_t(dose, 12, 12, "market", slow, n, (1, 2), burn=False)
    tg = gs.null_t(dose, 12, 12, "market", gauss, n, (1, 2), burn=False)
    tw = gs.null_t(white, 12, 12, "market", slow, n, (1, 2), burn=False)
    assert gs.rates(tp)["z05"] > 1.5 * gs.rates(tg)["z05"]
    assert gs.rates(tw)["z05"] < 0.08


def test_value_type_reads_the_placebo_cell() -> None:
    assert gs.value_type("k = 13..89 months, both ways") == "P: t >= 2; R: calendars"
    v = gs.value_type(
        "earlier-dose calendars s = 25..103 months (gating); 1,000 shared-phase joint "
        "surrogates (#284, seed 8112, gating)"
    )
    assert v == "P: t >= 2; R: calendars; R: #284 joint null"
    v = gs.value_type("k = 25..103 months, earlier only, plus 40 IAAFT surrogates (both gating)")
    assert v == "P: t >= 2; R: calendars; R: dose surrogates"
    v = gs.value_type("earlier-dose calendars (gating); IAAFT and phase surrogates shown")
    assert v == "P: t >= 2; R: calendars"


def test_value_type_permutations_and_plain_surrogates() -> None:
    v = gs.value_type(
        "1,000 calendar-year permutations (gating) plus a tercile book with a circular block "
        "bootstrap (gating)"
    )
    assert v == "P: t >= 2; R: permutations; R: block bootstrap"
    assert gs.value_type("40 IAAFT surrogates per country") == "P: t >= 2; R: dose surrogates"
    v = gs.value_type("k = 13..52 quarters; 40 IAAFT surrogates shown only (acf1 0.69)")
    assert v == "P: t >= 2; R: calendars"
