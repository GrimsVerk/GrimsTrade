"""cycle-fx-modern-1 (step 1): the as-known gap and the dose statistics, on synthetic data only."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import cyclefxmodern1 as cf  # type: ignore[import-not-found]  # noqa: E402
from moneyasknown1 import mi, qi  # type: ignore[import-not-found]  # noqa: E402


def test_chain_takes_growth_from_the_newest_older_issue_and_ignores_base_changes() -> None:
    # issue A (older): quarters 0..3, base 100; issue B (newer): quarters 2..5, base 50 (rebased)
    a = {qi(1980, 1) + j: 100.0 * 1.01**j for j in range(4)}
    b = {qi(1980, 1) + j: 50.0 * 1.02**j for j in range(2, 6)}
    vint = {mi(1981, 2): a, mi(1981, 5): b}
    c = cf.chain(vint, mi(1981, 5))
    q0 = qi(1980, 1)
    # own quarters from B; B lacks q0+1, so the step back to it uses A's growth
    assert c[q0 + 2] == pytest.approx(math.log(50.0 * 1.02**2))
    assert c[q0 + 1] - c[q0 + 2] == pytest.approx(-math.log(1.01))
    assert c[q0] - c[q0 + 1] == pytest.approx(-math.log(1.01))
    assert min(c) == q0
    # the older issue's chain never sees the newer issue
    assert set(cf.chain(vint, mi(1981, 2))) == set(a)


def test_gap_is_zero_on_a_log_linear_series_and_needs_43_quarters() -> None:
    c = {q: 0.01 * q for q in range(100)}
    assert cf.gap(c, 99) == pytest.approx(0.0, abs=1e-12)
    short = {q: 0.01 * q for q in range(57, 100)}  # 43 quarters: just enough
    assert cf.gap(short, 99) is not None
    assert cf.gap({q: v for q, v in short.items() if q > 57}, 99) is None


def test_gap_sign_follows_a_level_above_trend() -> None:
    c = {q: 0.01 * q for q in range(100)}
    for q in range(96, 100):
        c[q] += 0.05
    g = cf.gap(c, 99)
    assert g is not None and g > 0


def test_as_known_uses_only_released_and_fresh_issues() -> None:
    gaps = {mi(1990, 2): 1.0, mi(1990, 5): 2.0}
    assert cf.as_known(gaps, mi(1990, 5)) == 1.0  # May issue counts from June
    assert cf.as_known(gaps, mi(1990, 6)) == 2.0
    assert cf.as_known(gaps, mi(1990, 11)) == 2.0  # 6 months old: still used
    assert cf.as_known(gaps, mi(1990, 12)) is None  # 7 months old: stale
    assert cf.as_known(gaps, mi(1990, 2)) is None


def test_relative_dose_subtracts_the_us_gap() -> None:
    us = {mi(1990, 2): 0.5}
    x = cf.relative_dose({"AAA": {mi(1990, 2): 2.0}}, us, [mi(1990, 3)])
    assert x == {"AAA": {mi(1990, 3): 1.5}}


def test_n_eff_rule_and_power() -> None:
    # two perfectly correlated slow currencies: M_eff 1
    p = {
        "A": {m: float(m // 3 % 7) for m in range(240)},
        "B": {m: 2.0 * float(m // 3 % 7) for m in range(240)},
    }
    s = cf.n_eff(p)
    assert s["c"] == pytest.approx(1.0)
    assert s["m_eff"] == pytest.approx(1.0)
    assert s["n_eff"] == pytest.approx(min(20.0, s["cap"]))
    z = cf.z_bar(150)
    assert z == pytest.approx(3.209, abs=1e-3)
    assert cf.power(0.30, 1e6, z) == pytest.approx(1.0)
    assert cf.power(0.30, 0.0, z) < 0.001


def test_month_demean_removes_the_common_term() -> None:
    p = {"A": {1: 1.0, 2: 3.0}, "B": {1: 3.0, 2: 5.0}}
    d = cf.month_demean(p)
    assert d == {"A": {1: -1.0, 2: -1.0}, "B": {1: 1.0, 2: 1.0}}


def test_presence_reader_never_needs_values_and_primary_rows() -> None:
    head = "STRUCTURE,STRUCTURE_ID,ACTION,FREQ:F,REF_AREA:A,COLLECTION:C,TIME_PERIOD:T,OBS_VALUE:V"
    rows = [
        "x,y,I,M,AA,E,1990-01,1",
        "x,y,I,M,AA,E,1990-02,",
        "x,y,I,M,AA,A,1990-03,1",
        "x,y,I,D,AA,E,1990-04-01,1",
    ]
    got = cf.present_months([head, *rows], {"FREQ": "M", "COLLECTION": "E"})
    assert got == {"AA": {mi(1990, 1)}}
    m = mi(1991, 1)
    spot = {"AA": {m - 12, m, m + 1}}
    rate = {"AA": {m}, "US": {m}}
    assert cf.primary_months("AA", spot, rate, [m, m + 1]) == {m}
    assert cf.primary_months("AA", spot, {"AA": {m}}, [m]) == set()


def test_both_bis_files_are_sha_checked_before_reading(tmp_path: Path) -> None:
    import hashlib
    import json

    xru = tmp_path / cf.XRU_FILE
    pol = tmp_path / cf.CBPOL_FILE
    for f, body in ((xru, b"PK xru"), (pol, b"PK pol")):
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(body)
    rel = str(xru.relative_to(tmp_path / cf.XRU_BASE))
    xh = hashlib.sha256(b"PK xru").hexdigest()
    (tmp_path / cf.XRU_BASE / "manifest.jsonl").write_text(
        json.dumps({"path": rel, "sha256": xh}) + "\n"
    )
    done = {"files": {pol.name: hashlib.sha256(b"PK pol").hexdigest()}}
    (pol.parent / "complete.json").write_text(json.dumps(done))
    cf.check_bis(tmp_path)  # both match
    pol.write_bytes(b"PK changed")
    with pytest.raises(SystemExit, match="complete.json"):
        cf.check_bis(tmp_path)
    pol.write_bytes(b"PK pol")
    xru.write_bytes(b"PK changed")
    with pytest.raises(SystemExit, match="manifest"):
        cf.check_bis(tmp_path)
    xru.write_bytes(b"PK xru")
    (pol.parent / "complete.json").write_text(json.dumps({"files": {}}))
    with pytest.raises(SystemExit, match="not in complete.json"):
        cf.check_bis(tmp_path)
