"""Offline tests for research/lib/chfdrop1.py (leave-one-country-out of W63 and W66)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import chfdrop1 as cd  # type: ignore[import-not-found]  # noqa: E402
import inflmemxc1 as ix  # type: ignore[import-not-found]  # noqa: E402


def test_halfway_line_and_sign_flip() -> None:
    assert cd.halfway(-1.6, -0.8)
    assert cd.halfway(-1.6, +0.3)  # past zero counts
    assert not cd.halfway(-1.6, -0.81)
    assert not cd.halfway(-1.6, -2.0)
    assert not cd.halfway(-1.6, float("nan"))


def test_reading_names_who_moves_the_lean() -> None:
    base = {"CA": -1.5, "CH": -1.4, "DE": -1.6}
    assert cd.reading(-1.6, base) == "no single country carries it"
    assert cd.reading(-1.6, {**base, "CH": -0.5}) == "CH carries the lean"
    assert cd.reading(-1.6, {**base, "CH": -0.5, "DE": 0.1}) == "shared (CH, DE)"
    assert cd.reading(-1.6, {**base, "DE": -0.7}) == "another country carries it (DE)"


def test_panel_without_drops_the_country_everywhere() -> None:
    rng = np.random.default_rng(3)
    ms = range(ix.ROWS[0] - 40, ix.ROWS[0] + 60)
    own = {c: {m: float(rng.normal()) for m in ms} for c in ix.GATE}
    ex = {c: {m: float(rng.normal()) for m in ms} for c in ix.GATE}
    mk, dose, rel, rows = cd.panel_without(own, ex, "CH")
    assert "CH" not in mk and "CH" not in dose and "CH" not in rel
    assert {r[0] for r in rows} <= set(mk) and rows
    m = ix.ROWS[0]
    assert abs(sum(dose[c][m] for c in mk)) < 1e-12  # demeaned over the six
    others = [ex[c][m] for c in mk if c != "DE"]
    assert abs(rel["DE"][m] - (ex["DE"][m] - sum(others) / len(others))) < 1e-12


def test_fwl_contributions_sum_to_the_ols_slope() -> None:
    rng = np.random.default_rng(4)
    rows = []
    dose: dict[str, dict[int, float]] = {}
    for j, c in enumerate(("A", "B", "C")):
        dose[c] = {}
        for m in range(80):
            d = float(rng.normal())
            dose[c][m] = d
            c12, c36 = float(rng.normal()), float(rng.normal())
            rows.append((c, m, 0.7 * d + 0.2 * c12 + j + float(rng.normal()), c12, c36))
    b, contrib = cd.fwl_contrib(rows, dose)
    x = np.array([[dose[r[0]][r[1]], r[3], r[4]] + [r[0] == c for c in "ABC"] for r in rows])
    ols = np.linalg.lstsq(x.astype(float), np.array([r[2] for r in rows]), rcond=None)[0][0]
    assert abs(b - ols) < 1e-10
    assert abs(sum(contrib.values()) - b) < 1e-10
