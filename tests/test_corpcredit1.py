"""corp-credit-1 (W54 `corp-credit`): series id, dose dating, two-dose fit and null distance,
offline."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import corpcredit1 as cc  # type: ignore[import-not-found]  # noqa: E402
import hhcredit1 as h  # type: ignore[import-not-found]  # noqa: E402
import snaps  # type: ignore[import-not-found]  # noqa: E402


def test_series_id_is_the_corporate_one(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[tuple[str, str]] = []

    def record(key: str, c: str) -> str:
        seen.append((key, c))
        return key

    monkeypatch.setattr(cc, "p8_series", record)
    monkeypatch.setattr(h, "p8_series", record)
    cc.sid("US"), h.sid("US")
    assert seen == [(snaps.BIS_CORP_CREDIT, "US"), (snaps.BIS_HH_CREDIT, "US")]


def test_doses_use_lagged_first_vintage_then_asknown() -> None:
    first = {q: float(q) for q in range(h.qi(1990, 1), h.qi(2016, 1) + 1)}
    d_known = h.qi(2016, 2)
    known = {q: 2.0 * q for q in range(h.qi(1990, 1), h.qi(2015, 4) + 1)}
    vint = {c: {h.FIRST_VINTAGE: first} for c in h.MARKETS}
    vint["US"][h.qend_date(d_known)] = known
    x = cc.doses(vint)
    d = h.qi(2010, 1)
    # before 2016Q2: first vintage at L = d - 3, change over 12 quarters
    assert x["US"][d] == 12.0
    # at 2016Q2: that quarter's vintage at its last quarter
    assert x["US"][d_known] == 24.0
    assert d_known not in x["GB"]


def test_fit_extra_recovers_both_slopes() -> None:
    rng = np.random.default_rng(0)
    dose: h.Dose = {}
    other: h.Dose = {}
    rows: list[h.Row] = []
    for i in ("AA", "BB", "CC", "DD"):
        dose[i], other[i] = {}, {}
        for d in range(200):
            a, b = rng.normal(), rng.normal()
            dose[i][d], other[i][d] = a, b
            y = (-0.5 * a + 0.2 * b + 0.01 * rng.normal()) / 100.0
            rows.append((i, d, y, rng.normal() * 1e-3, rng.normal() * 1e-3))
    del other["DD"][5]
    b, t, b2, t2, n = cc.fit_extra(rows, dose, other, h.Spec())
    assert n == len(rows) - 1
    assert math.isclose(b, -0.5, abs_tol=0.01) and t < -50
    assert math.isclose(b2, 0.2, abs_tol=0.01) and t2 > 20


def test_null_sds() -> None:
    assert math.isclose(cc.null_sds(3.0, [-1.0, 0.0, 1.0, math.nan]), 3.0)
