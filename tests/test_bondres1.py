"""Offline tests for bond-resource-1: publisher A's hand-downloaded monthly rates.

Made-up values in tiny SDMX-CSV fixtures laid out as the hand download will be. No network, no
real data.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import bondres1 as br  # type: ignore[import-not-found]  # noqa: E402
import bondres1_check as chk  # type: ignore[import-not-found]  # noqa: E402
import long_x_build as lxb  # type: ignore[import-not-found]  # noqa: E402
from snaps import (  # type: ignore[import-not-found]  # noqa: E402
    PUBA_3M,
    PUBA_CALL,
    PUBA_LONG,
    PUBB_DISCOUNT,
    PUBB_TBILL,
    p8_label,
)

DE_LONG = p8_label(PUBA_LONG, "DE")
JP_3M = p8_label(PUBA_3M, "JP")

PLAIN = (
    "STRUCTURE,STRUCTURE_ID,ACTION,REF_AREA,FREQ,MEASURE,UNIT_MEASURE,ACTIVITY,ADJUSTMENT,"
    "TRANSFORMATION,TIME_PERIOD,OBS_VALUE\n"
    "DATAFLOW,X,I,DEU,M,IRLT,PA,_Z,_Z,_Z,1990-01,7.5\n"
    "DATAFLOW,X,I,DEU,M,IRLT,PA,_Z,_Z,_Z,1990-02,7.25\n"
    "DATAFLOW,X,I,DEU,M,IRLT,PA,_Z,_Z,_Z,1990-03,\n"
    "DATAFLOW,X,I,DEU,Q,IRLT,PA,_Z,_Z,_Z,1990-Q1,9.9\n"
    "DATAFLOW,X,I,JPN,M,IR3TIB,PA,_Z,_Z,_Z,1990-01,1.0\n"
    "DATAFLOW,X,I,JPN,M,SHARE,IX,_Z,_Z,_Z,1990-01,100\n"
    "DATAFLOW,X,I,FRA,M,IRLT,PA,_Z,_Z,_Z,1990-01,9.0\n"
)
LABELS = (
    "﻿STRUCTURE,STRUCTURE_ID,STRUCTURE_NAME,ACTION,REF_AREA,Reference area,FREQ,"
    "Frequency of observation,MEASURE,Measure,UNIT_MEASURE,Unit of measure,TIME_PERIOD,"
    "Time period,OBS_VALUE,Observation value\n"
    'DATAFLOW,X,"Financial market",I,SWE,Sweden,M,Monthly,IRSTCI,"Call money",PA,'
    '"Percent per annum",1981-12,,11.5,\n'
)


def test_parse_plain_keeps_monthly_family_ids_only() -> None:
    out = br.parse_sdmx_csv(PLAIN)
    assert set(out) == {DE_LONG, JP_3M}
    assert out[DE_LONG] == [(date(1990, 1, 1), 7.5), (date(1990, 2, 1), 7.25)]


def test_parse_with_labels_finds_code_columns_by_name() -> None:
    assert br.parse_sdmx_csv(LABELS) == {p8_label(PUBA_CALL, "SE"): [(date(1981, 12, 1), 11.5)]}


def test_parse_rejects_two_series_keys_for_one_id() -> None:
    bad = PLAIN + "DATAFLOW,X,I,DEU,M,IRLT,PA,_Z,Y,_Z,1990-04,7.0\n"
    with pytest.raises(ValueError, match="two series keys"):
        br.parse_sdmx_csv(bad)


def test_parse_rejects_two_values_for_one_month() -> None:
    bad = PLAIN + "DATAFLOW,X,I,DEU,M,IRLT,PA,_Z,_Z,_Z,1990-01,7.6\n"
    with pytest.raises(ValueError, match="two values"):
        br.parse_sdmx_csv(bad)


def test_parse_rejects_a_non_sdmx_file() -> None:
    with pytest.raises(ValueError, match="missing columns"):
        br.parse_sdmx_csv("observation_date,x\n1990-01-01,7.5\n")


def test_period_formats() -> None:
    assert br._period("2025-M03") == date(2025, 3, 1)
    with pytest.raises(ValueError):
        br._period("2025-Q1")


def test_load_open_missing_file_is_clear(tmp_path: Path) -> None:
    br.load_open.cache_clear()
    with pytest.raises(FileNotFoundError, match="hand download not on disk"):
        br.load_open(tmp_path)


def _write(root: Path, text: str, name: str = "rates.csv") -> None:
    d = br.open_dir(root)
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text(text, encoding="utf-8")


def test_open_series_cut_and_unknown_id(tmp_path: Path) -> None:
    br.load_open.cache_clear()
    _write(tmp_path, PLAIN)
    assert br.open_series(DE_LONG, tmp_path, date(1990, 1, 1)) == [(date(1990, 1, 1), 7.5)]
    with pytest.raises(KeyError):
        br.open_series(p8_label(PUBA_LONG, "NO"), tmp_path)
    br.load_open.cache_clear()


def test_files_that_disagree_fail(tmp_path: Path) -> None:
    br.load_open.cache_clear()
    _write(tmp_path, PLAIN)
    _write(tmp_path, PLAIN.replace("7.25", "7.3"), "again.csv")
    with pytest.raises(ValueError, match="differs between"):
        br.load_open(tmp_path)
    br.load_open.cache_clear()


def test_nothing_switched_until_the_check_passes() -> None:
    assert br.SWITCHED == {}


def test_p8v_reads_open_copy_only_for_switched_ids(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    br.load_open.cache_clear()
    _write(tmp_path, PLAIN)
    monkeypatch.setattr(lxb, "root", lambda: tmp_path)
    monkeypatch.setattr(br, "SWITCHED", {DE_LONG: date(1990, 1, 1)})
    assert lxb.p8v(DE_LONG) == [(date(1990, 1, 1), 7.5)]
    assert lxb.has(DE_LONG)
    br.load_open.cache_clear()


def test_compare_and_verdict() -> None:
    a = [(date(1990, 1, 1), 1.0), (date(1990, 2, 1), 2.0)]
    b = [(date(1990, 2, 1), 2.5), (date(1990, 3, 1), 3.0)]
    k = chk.compare(a, b)
    assert (k["both"], k["only_a"], k["only_b"], k["differ"], k["max"]) == (1, 1, 1, 1, 0.5)
    assert chk.verdict(1.0, 10, 1.0 + 1e-12, 10)
    assert not chk.verdict(1.0, 10, 1.0 + 1e-9, 10)
    assert not chk.verdict(1.0, 10, 1.0, 11)
    assert chk.recorded_match("W63", -0.697463387871, 2461)
    assert not chk.recorded_match("W63", -0.697463387871, 2460)


def test_drop_b_empties_publisher_b_only(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(chk, "ORIG_P8V", lambda sid: [(date(1990, 1, 1), 1.0)])
    assert chk.drop_b(p8_label(PUBB_TBILL, "JP")) == []
    assert chk.drop_b(p8_label(PUBB_DISCOUNT, "GB")) == []
    assert chk.drop_b(JP_3M) == [(date(1990, 1, 1), 1.0)]
