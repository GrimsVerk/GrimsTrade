"""Offline tests of research/lib/partisanxc1.py (gate PX1): dose rules and the fixed-effect fit."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import partisanxc1 as px  # type: ignore[import-not-found]  # noqa: E402


def _row(
    cid: str,
    country: str,
    start: str,
    party: str,
    seats: str,
    lr: str,
    cab: str = "1",
    pm: str = "0",
    prev: str = "",
) -> dict[str, str]:
    return {
        "cabinet_id": cid,
        "country_name_short": country,
        "start_date": start,
        "caretaker": "0",
        "cabinet_party": cab,
        "prime_minister": pm,
        "seats": seats,
        "left_right": lr,
        "party_name_short": party,
        "previous_cabinet_id": prev,
    }


ROWS = [
    _row("1", "XX", "1975-05-10", "A", "60", "3.0", pm="1"),
    _row("1", "XX", "1975-05-10", "B", "40", "6.0"),
    _row("1", "XX", "1975-05-10", "C", "50", "8.0", cab="0"),  # in parliament, not in cabinet
    _row("2", "XX", "1976-03-31", "C", "50", "8.0", pm="1"),
    _row("3", "XX", "1976-03-15", "D", "10", ""),  # positions unknown for most seats
    _row("3", "XX", "1976-03-15", "E", "5", "2.0"),
]


def test_left_share_position_pm() -> None:
    cabs = px.parse_cabs(ROWS)
    assert px.left_share(cabs["1"]) == 0.6
    assert abs(px.position(cabs["1"]) - (60 * 0.7 + 40 * 0.4) / 100) < 1e-12
    assert px.pm_left(cabs["1"]) == 1.0
    assert px.left_share(cabs["2"]) == 0.0
    assert px.left_share(cabs["3"]) is None  # positioned parties hold under half the seats


def test_monthly_uses_cabinet_in_office_at_month_end_without_look_ahead() -> None:
    cabs = px.parse_cabs(ROWS)
    d = px.monthly(cabs, "XX", px.left_share, end=px.mi(1976, 5))
    assert d[px.mi(1975, 5)] == 0.6  # started in May: in office at the end of May
    assert d[px.mi(1976, 2)] == 0.6  # nothing later is used before it starts
    # March 1976: cabinet 3 (15th) then cabinet 2 (31st); the later start is in office
    assert d[px.mi(1976, 3)] == 0.0
    assert px.mi(1975, 4) not in d


def test_regime_counts() -> None:
    d = {0: 0.0, 1: 0.0, 2: 0.3, 3: 0.7, 4: 0.7, 5: 0.2}
    assert px.regime_counts(d, 0, 5) == (3, 2)


def test_fit_recovers_slope_net_of_two_way_effects() -> None:
    rng = np.random.default_rng(0)
    rows: list[px.Row] = []
    cs = [f"C{i}" for i in range(6)]
    month_fx = rng.normal(0, 3, 200)
    for j, c in enumerate(cs):
        dose = (rng.random(200) < 0.5).astype(float)
        for m in range(200):
            y = 0.5 * dose[m] + month_fx[m] + j + 0.1 * rng.normal()
            rows.append((c, m, y, float(dose[m]), {"z": float(rng.normal())}))
    f = px.fit(rows, ctrl=("z",), lags=2)
    assert abs(f.b - 0.5) < 0.05 and f.t > 10 and f.months == 200
    # the same design through fit_many gives the same t
    t = px.fit_many(rows, np.array([[r[3]] for r in rows]), ctrl=("z",), lags=2)
    assert abs(t[0] - f.t) < 1e-6


def test_make_rows_outcome_and_shift() -> None:
    rets = {"XX": {m: float(m) for m in range(0, 40)}}
    doses = {"XX": {m: 1.0 for m in range(0, 30)}}
    ctrls = {"XX": {m: {"r12": 0.0, "r1": 0.0, "dp": 0.0} for m in range(0, 40)}}
    rows = px.make_rows(doses, rets, ctrls, k=12, lo=0, hi=30, last=39, countries=["XX"])
    assert rows[0][2] == sum(range(1, 13)) / 12
    assert max(r[1] for r in rows) == 27  # m + 12 <= 39
    shifted = px.make_rows(
        doses, rets, ctrls, k=12, lo=0, hi=30, last=39, shift=25, countries=["XX"]
    )
    assert min(r[1] for r in shifted) == 25
