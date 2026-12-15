"""house-price-1 (W55 `house-price`): series id, log-growth dose dating, rho_k and the JST
dose transforms, offline."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import hhcredit1 as h  # type: ignore[import-not-found]  # noqa: E402
import houseprice1 as hp  # type: ignore[import-not-found]  # noqa: E402
import snaps  # type: ignore[import-not-found]  # noqa: E402


def test_series_id_is_real_property_prices(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[tuple[str, str]] = []

    def record(key: str, c: str) -> str:
        seen.append((key, c))
        return key

    monkeypatch.setattr(hp, "p8_series", record)
    hp.sid("US")
    assert seen == [(snaps.BIS_REAL_PROPERTY, "US")]
    assert hp.vintage_dates()[0] == "2014-06-08"
    assert hp.vintage_dates()[1] == h.qend_date(h.qi(2014, 2))
    assert hp.vintage_dates()[-1] == h.LATEST


def test_dose_is_three_year_log_growth_lagged_then_asknown() -> None:
    q0 = h.qi(1980, 1)
    first = {q: math.exp(0.01 * (q - q0)) for q in range(q0, h.qi(2014, 1) + 1)}
    known = {q: math.exp(0.02 * (q - q0)) for q in range(q0, h.qi(2014, 1) + 1)}
    vint = {c: {hp.FIRST_VINTAGE: first} for c in h.MARKETS}
    vint["US"][h.qend_date(hp.FIRST_D)] = known
    x = hp.doses(vint)
    d = h.qi(2000, 1)
    # before 2014Q2: first vintage at L = d - 3, 100 ln growth over 12 quarters = 12
    assert math.isclose(x["US"][d], 12.0)
    assert d - 1 in x["US"] and h.qi(1982, 4) not in x["US"]
    # at 2014Q2: that quarter's vintage at its own last quarter
    assert math.isclose(x["US"][hp.FIRST_D], 24.0)
    assert hp.FIRST_D not in x["GB"]


def test_rho_matches_shifted_correlation() -> None:
    rng = np.random.default_rng(1)
    v = np.cumsum(rng.normal(size=80))
    dose: h.Dose = {"A": {d: float(v[d]) for d in range(80)}}
    rows: list[h.Row] = [("A", d, 0.0, 0.0, 0.0) for d in range(80)]
    want = float(np.corrcoef(v[13:], v[:-13])[0, 1])
    assert math.isclose(hp.rho(rows, dose, 13), want)
    assert math.isnan(hp.rho(rows, dose, 79))


def test_jst_transforms() -> None:
    hpn = {"X": {1900: 100.0, 1903: 150.0}}
    cpi = {"X": {1900: 1.0, 1903: 1.5}}
    assert math.isclose(hp.real_change(hpn, cpi)["X"][1903], 0.0, abs_tol=1e-12)
    ry = {"X": {1900: 0.05, 1903: 0.04}}
    assert math.isclose(hp.level_change(ry)["X"][1903], -1.0)
