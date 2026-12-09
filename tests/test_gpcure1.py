"""gate-power-cure-1: the RTDS quarterly-vintage loader for W82 (offline, synthetic rows)."""

from __future__ import annotations

import importlib
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

gpcure1 = importlib.import_module("gpcure1")
snaps = importlib.import_module("snaps")
mi = importlib.import_module("wide27").mi

ROWS: list[list[object]] = [
    ["DATE", "RUC65Q4", "RUC66Q1", "RUC24Q3", "note"],
    ["1965:09", 4.4, 4.3, 4.4, None],
    ["1965:10", 4.2, 4.2, 4.2, None],
    ["1965:11", "#N/A", 4.1, 4.1, None],
    ["2024:07", None, None, 4.3, None],
    [],
    ["footnote"],
]


def test_parse_dates_vintages_mid_quarter() -> None:
    v = gpcure1.parse_rtds_q(ROWS)
    assert sorted(v) == [date(1965, 11, 15), date(1966, 2, 15), date(2024, 8, 15)]
    assert v[date(1965, 11, 15)] == {mi(1965, 9): 4.4, mi(1965, 10): 4.2}
    assert v[date(1966, 2, 15)][mi(1965, 11)] == 4.1
    assert v[date(2024, 8, 15)][mi(2024, 7)] == 4.3


def test_vint_asof_uses_the_vintage_in_force() -> None:
    vt = gpcure1.to_vint(gpcure1.parse_rtds_q(ROWS))
    assert vt.first_day() == date(1965, 11, 15)
    assert vt.asof(date(1965, 11, 14)) == {}
    assert vt.asof(date(1966, 2, 14)) == {mi(1965, 9): 4.4, mi(1965, 10): 4.2}
    assert vt.asof(date(1966, 2, 15))[mi(1965, 9)] == 4.3
    assert vt.latest() == {mi(1965, 9): 4.4, mi(1965, 10): 4.2, mi(1965, 11): 4.1, mi(2024, 7): 4.3}


def test_open_file_is_pinned_and_not_p8() -> None:
    assert gpcure1.RTDS_UR_FILE.startswith(snaps.GPCURE1_RTDS_UR_PIN + "/")
    assert snaps.p8_origin(gpcure1.RTDS_UR_FILE) is None


def test_p8_path_refused_without_flag(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv(snaps.P8_REPRODUCE_ENV, raising=False)
    with pytest.raises(RuntimeError) as e:  # P8QuarantineError (another test may reload snaps)
        gpcure1.load_p8_ur(tmp_path)
    assert type(e.value).__name__ == "P8QuarantineError"
