"""Offline tests of w38-sweden-1's pure statistics (research/lib/w38sweden1.py)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import paneltdrop1 as pt  # type: ignore[import-not-found]  # noqa: E402
import w38sweden1 as ws  # type: ignore[import-not-found]  # noqa: E402


def test_reading_rule_four_cases() -> None:
    assert ws.reading(0.80, 0.10) == "dose-driven"
    assert ws.reading(0.10, 0.75) == "outcome-driven"
    assert ws.reading(0.75, 0.90) == "joint (alignment)"
    assert ws.reading(0.74, 0.20) == "leverage"


def test_below_half_against_true_b_counts_sign_cross() -> None:
    # true b -1, Sweden's true share 0.5 -> line 0.25 of the true b
    c = [-0.5, -0.3, -0.2, 0.1, float("nan")]
    assert ws.below_half(c, -1.0, 0.5) == 2 / 5  # -0.2 and +0.1 are below; NaN is not


def _panel(seed: int = 0) -> tuple[np.ndarray, np.ndarray, list[str]]:
    rng = np.random.default_rng(seed)
    labels = [g for g in ("A", "B", "C") for _ in range(30)]
    d = np.array([[1.0 if lab == g else 0.0 for g in ("A", "B", "C")] for lab in labels])
    dose = rng.normal(size=90) * np.where(np.array(labels) == "A", 3.0, 1.0)
    y = -0.4 * dose + rng.normal(size=90)
    x = np.column_stack([dose, rng.normal(size=90), d])
    return x, y, labels


def test_resid_matches_fwl_split_and_anatomy_is_exact() -> None:
    x, y, labels = _panel()
    b, parts = pt.fwl_split(x, y, 0, labels)
    xr, yr, ok = ws.fwl_resid(x, y, 0)
    assert ok.all()
    assert math.isclose(float(xr @ yr) / float(xr @ xr), b, rel_tol=1e-10)
    an = ws.anatomy(xr, yr, labels, "A")
    assert math.isclose(an.share, parts["A"] / b, rel_tol=1e-10)
    # ln(c_A / c_typ) equals the sum of the three terms
    lhs = math.log(an.share * 3)
    assert math.isclose(sum(an.terms.values()), lhs, rel_tol=1e-9)
    assert an.terms["dose leverage"] > 0 and an.source.startswith(("dose", "mixed"))


def test_top_share_jumps_and_main_source() -> None:
    parts = {1: -0.5, 2: -0.3, 3: 0.2, 4: -0.4}
    assert math.isclose(ws.top_share(parts, -1.0, 1), 0.5 / 1.0)
    assert math.isclose(ws.top_share(parts, -1.0, 2), 0.9)
    ch = {t: 0.01 * ((-1) ** t) for t in range(1900, 1930)}
    ch[1918] = 0.5
    sd, jy = ws.jumps(ch)
    assert jy == [1918] and math.isclose(sd, 1.4826 * 0.01, rel_tol=1e-9)
    assert ws.main_source({"a": 1.0, "b": 0.2, "c": -0.5}) == "a"
    assert ws.main_source({"a": 0.5, "b": 0.4, "c": 0.3}).startswith("mixed")
