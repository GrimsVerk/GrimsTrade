"""Offline tests of research/lib/tally8.py and tally8_report.py (family table, the two-way FE
projector, the z-within-country dose dict, the Frechet grouping and new-gate combination, ISO3
matching)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t8: Any = importlib.import_module("tally8")
r8: Any = importlib.import_module("tally8_report")
t3: Any = importlib.import_module("tally3")
g5: Any = importlib.import_module("gatenull5")
s1: Any = importlib.import_module("sentimenteu1")
gp: Any = importlib.import_module("gatepower")


def test_family_table() -> None:
    assert [g for g in t8.FAMILY if t8.enters(g)] == ["R106", "R111", "R114", "R117", "W121"]
    assert t8.passes_counted() == []  # W114 / W117 dropped: no pass left to count
    for g in ("W114", "W117"):
        assert t8.FAMILY[g][0] == "dropped" and not t8.enters(g)
    assert t8.FAMILY["W119"][2] and not t8.enters("W119")
    for g in ("W99", "W105", "W111", "R99", "W118", "W120", "W122", "W123", "R123", "W124"):
        assert not t8.enters(g)
    assert set(t8.ONE_YEAR) == {"R106", "R114", "R117", "W121"}


def _toy_panel(rng: np.random.Generator) -> tuple[Any, np.ndarray, np.ndarray]:
    """Unbalanced 3-market monthly panel with one control."""
    cells, ys, cs = [], [], []
    spans = {"AAA": (0, 60), "BBB": (5, 50), "CCC": (12, 60)}
    dose = {c: {m: float(rng.standard_normal()) for m in range(a - 10, b)}
            for c, (a, b) in spans.items()}  # fmt: skip
    for c, (a, b) in spans.items():
        for m in range(a, b):
            if rng.random() < 0.1:
                continue
            cells.append((c, m))
            ys.append(rng.standard_normal() + 0.3 * dose[c][m])
            cs.append(rng.standard_normal())
    mk = sorted(spans)
    dums = np.column_stack([[1.0 if c == k else 0.0 for c, _ in cells] for k in mk])
    dz = np.array([dose[c][m] for c, m in cells])
    x = np.column_stack([dz, np.array(cs), dums])
    cap = t3.Captured(x, np.array(ys), np.array([m for _, m in cells]), 3)
    p, grid = t3.panel_from_capture(cap, cells, dose, 1)
    return p, grid, x


def test_fe_projector_equals_dense_dummies() -> None:
    p, grid, x = _toy_panel(np.random.default_rng(1))
    t8.fe_subs(p, (0, 4))
    for k in (0, 4):
        t_ad, n = t3.adapter_t(p, grid, k)
        keep = g5.sub(p, k).keep
        months = p.d[keep]
        mdum = (months[:, None] == np.unique(months)[None, 1:]).astype(float)
        dz = g5.row_values(p, grid[:, :, None], k)[:, 0]
        z = np.column_stack([x[keep, 1:], mdum])  # control, market dummies, month dummies
        coef, *_ = np.linalg.lstsq(z, np.column_stack([p.y[keep], dz]), rcond=None)
        res = np.column_stack([p.y[keep], dz]) - z @ coef
        b, t = gp.dk_fit(res[:, 1:2], res[:, 0], months, 3, 0)
        assert n == len(keep)
        assert abs(t_ad - t) < 1e-10
        bb = g5.dk_t(p, k, dz[:, None])[0][0]
        assert abs(bb - b) < 1e-10


def test_zdose_gives_design_column() -> None:
    rng = np.random.default_rng(2)
    dose = {c: {m: float(rng.normal(5, 2)) for m in range(100)} for c in ("AT", "BE")}
    rows = [(c, m, float(rng.standard_normal()), dose[c][m], {"a": float(rng.standard_normal())})
            for c in ("AT", "BE") for m in range(20, 80) if m % 7]  # fmt: skip
    zd = t8.zdose(dose, rows)
    x, _, _ = s1.design(rows, ("a",))
    assert np.array_equal(x[:, 0], np.array([zd[r[0]][r[1]] for r in rows]))
    assert set(zd["AT"]) == set(range(100))  # every dose month, k = 0 scale


def test_groups_and_frechet() -> None:
    assert t8.groups(["A", "B", "C"], [("A", "X"), ("X", "C")]) == [["A", "C", "X"], ["B"]]
    a, b, c = np.array([0.9, 0.5]), np.array([0.8, 0.6]), np.array([0.6, 0.7])
    np.testing.assert_allclose(t8.frechet_group([a, b], [c]), [0.6, 0.3])
    np.testing.assert_allclose(t8.frechet_group([], [a, c]), [0.6, 0.5])
    assert t8.combine(0.20, 30) == "bound" and t8.combine(0.19, 300) == "independent"


def test_new_factor() -> None:
    q = {"W39": np.array([0.9, 0.8]), "R106b": np.array([0.8, 0.7]), "W64": np.array([1.0, 0.5]),
         "R106": np.array([0.5, 0.9]), "R111": np.array([0.7, 0.4]), "R117": np.array([0.6, 0.5]),
         "W121": np.array([0.9, 0.9])}  # fmt: skip
    f = r8.new_factor(q, ["W39", "R106b"], ["R106", "R111", "R117", "W121"])
    prod = q["W39"] * q["R106b"]
    want = np.minimum(prod, q["R106"]) / prod * np.minimum(q["R111"], q["R117"]) * q["W121"]
    np.testing.assert_allclose(f, want)
    # no linked old gate present: R106 independent
    np.testing.assert_allclose(r8.new_factor(q, [], ["R106"]), q["R106"])
    np.testing.assert_allclose(r8.new_factor(q, ["W39"], []), [1.0, 1.0])
    wb = r8.whole_bound(np.array([0.4, 0.95]), q, ["R106", "W121"], ["R106"])
    np.testing.assert_allclose(wb, np.minimum([0.4, 0.95], q["R106"]) * q["W121"])


def test_iso3() -> None:
    assert t8.iso3("EL") == "GRC" and t8.iso3("grc") == "GRC" and t8.iso3("PT") == "PRT"
    assert t8.by_iso3({"aus": {1: 2.0}}, -1) == {"AUS": {0: 2.0}}
