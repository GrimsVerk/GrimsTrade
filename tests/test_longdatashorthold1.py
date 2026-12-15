"""longdata-shorthold-1: short-hold positions, the summer dose and the stand-in (offline, synthetic)."""

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
s: Any = importlib.import_module("longdatashorthold1")
cab: Any = importlib.import_module("cabinetuklong1")


def test_cabinet_hold_one_marks_only_month_m_plus_2() -> None:
    m = cab.ym(1800, 1)
    dm = {m: 1}
    assert s.cabinet_position(dm, m + 1, 1) == 0.0
    assert s.cabinet_position(dm, m + 2, 1) == 1.0
    assert s.cabinet_position(dm, m + 3, 1) == 0.0
    assert [s.cabinet_position(dm, m + k, 3) for k in range(1, 6)] == [0.0, 1.0, 1.0, 1.0, 0.0]
    assert math.isnan(s.cabinet_position(dm, cab.ym(1716, 2), 1))  # dose month before 1716-01


def test_hold_length_sets_persistence_of_a_sparse_event_dose() -> None:
    dm = {cab.ym(1730, 1) + 37 * k: 1 for k in range(40)}  # isolated events
    spans = ((cab.ym(1721, 1), cab.ym(1880, 12)),)
    acf = [s.acf_rows(s.cabinet_grid(dm, spans, h))["acf1"] for h in (1, 2, 6)]
    assert acf[0] < 0.05 and abs(acf[1] - 0.5) < 0.05 and abs(acf[2] - 5 / 6) < 0.05


def test_rain_positions_skip_and_october_only() -> None:
    d1 = {m: float(m) for m in range(1800 * 12, 1802 * 12)}
    ds = {1800 * 12 + 7: 2.5}  # August 1800
    assert s.b_position("B1", d1, ds, 1800 * 12 + 5) == 1800 * 12 + 3
    assert s.b_position("B3", d1, ds, 1800 * 12 + 5) == 1800 * 12 + 2.5
    assert s.b_position("B2", d1, ds, 1800 * 12 + 9) == 2.5  # October holds August's total
    assert s.b_position("B2", d1, ds, 1800 * 12 + 8) == 0.0
    assert math.isnan(s.b_position("B2", d1, ds, 1801 * 12 + 9))  # no summer value


def test_summer_dose_uses_august_three_month_totals() -> None:
    rain = {m: 10.0 + (m % 12) + 0.01 * (m // 12) for m in range(1760 * 12, 1965 * 12)}
    ds = s.rain_summer(rain)
    assert ds and all(m % 12 == 7 for m in ds)


def test_enso_stand_in_is_common_and_has_its_persistence() -> None:
    mask = np.ones((2000, 4), dtype=bool)
    mask[::7, 1] = False
    x = s.enso_dose(mask, 0.4)
    assert np.isnan(x[0, 1]) and np.allclose(x[1, 0], x[1, 2])
    col = x[:, 0]
    a, b = col[:-1] - col.mean(), col[1:] - col.mean()
    assert abs(float((a * b).sum() / (a * a).sum()) - 0.4) < 0.06


def test_lowest_by_picks_the_lowest_cell_and_reading() -> None:
    def row(cell: str, t: float, sh: float, seed: int) -> dict[str, Any]:
        rd = [{"pooled_ir": 0.30, "t_power_crit": t, "s_power_crit": sh}]
        return {"design": "A1", "extra": "", "seed": seed, "cell": cell, "readings": rd}

    pw = [row("Gaussian", 0.9, 0.8, 1), row("slow20", 0.7, 0.6, 1), row("slow20", 0.65, 0.5, 2)]
    lo = s.lowest_by(pw, "A1")
    assert lo["power"] == 0.5 and lo["seed"] == 2 and lo["reading"] == "direct-Sharpe"
    assert s.lowest_by(pw, "A1", seed=1)["power"] == 0.6
    assert s.lowest_by(pw, "B1")["power"] > 1
