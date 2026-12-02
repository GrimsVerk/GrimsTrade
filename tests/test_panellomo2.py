"""Offline tests of panel-lomo-2's pure statistics (research/lib/panellomo2.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import hhcredit1 as hc  # type: ignore[import-not-found]  # noqa: E402
import panellomo2 as pl  # type: ignore[import-not-found]  # noqa: E402


def _panel() -> tuple[list[hc.Row], hc.Dose]:
    rng = np.random.default_rng(1)
    dose: hc.Dose = {}
    rows: list[hc.Row] = []
    for c in ("AA", "BB", "CC"):
        dose[c] = {d: float(rng.normal()) for d in range(0, 60)}
        for d in range(20, 60):
            rows.append((c, d, float(rng.normal()) / 10, float(rng.normal()), float(rng.normal())))
    return rows, dose


def test_fwl_split_sums_to_the_ols_slope() -> None:
    rows, dose = _panel()
    k = 5
    b, parts = pl.fwl_parts(rows, dose, k, lambda r: r[0])
    keep = [r for r in rows if r[1] - k in dose[r[0]]]
    cs = sorted({r[0] for r in keep})
    x = np.array(
        [[dose[r[0]][r[1] - k], r[3], r[4]] + [1.0 if r[0] == c else 0.0 for c in cs] for r in keep]
    )
    y = np.array([100.0 * r[2] for r in keep])
    ols = np.linalg.lstsq(x, y, rcond=None)[0][0]
    assert b == pytest.approx(ols)
    assert sum(parts.values()) == pytest.approx(b)
    _, by_dec = pl.fwl_parts(rows, dose, k, lambda r: pl.decade(r[1]))
    assert sum(by_dec.values()) == pytest.approx(b)


def test_half_way_and_move_point_toward_the_reference() -> None:
    assert pl.half_way(-3.0, -1.0, -2.0)
    assert not pl.half_way(-3.0, -1.0, -2.1)
    assert not pl.half_way(-3.0, -1.0, -3.5)
    assert pl.half_way(-0.8, 0.0, -0.4)
    assert not pl.half_way(-1.0, -1.0, 0.0)  # no gap: never
    assert pl.move(-3.0, -1.0, -2.5) == pytest.approx(0.5)
    assert pl.move(-3.0, -1.0, -3.5) == pytest.approx(-0.5)


def test_named_sets_are_restricted_to_the_panel() -> None:
    w56 = tuple(c for c in hc.MARKETS if c not in ("AT", "HK", "SG"))
    assert pl.named(w56, pl.T3) == ("ES", "IE")
    assert pl.named(w56, pl.FC) == ("IE",)
    assert pl.named(hc.MARKETS, pl.T3) == ("HK", "ES", "IE")


def test_share_at_least_counts_the_value_itself() -> None:
    assert pl.share_at_least(3.0, [1.0, 2.0, 3.0, 4.0]) == pytest.approx(50.0)
    assert pl.share_at_least(4.0, [1.0, 2.0, 3.0, 4.0]) == pytest.approx(25.0)


def test_stats_band_median_and_count() -> None:
    shifts = list(range(10, 16))
    ts = [0.5, -1.0, -2.5, -2.1, -1.9, 0.0]
    s = pl.stats(-0.1, -1.5, 100, ts, shifts, (12, 13, 14))
    assert s.band_med == pytest.approx(-2.1)
    assert s.band_le2 == 2
    assert s.rank == 4  # -2.5, -2.1 and -1.9 lie below -1.5
