"""Offline tests for the H.15 release-file loader (p8-exit-1)."""

from __future__ import annotations

import io
import sys
import zipfile
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import fedh15  # type: ignore[import-not-found]  # noqa: E402

NS = "http://www.SDMX.org/resources/SDMXML/schemas/v1_0/message"


def _zip(series: dict[str, list[tuple[str, str, str]]]) -> bytes:
    """A minimal release zip: one *_data.xml with the given series and observations."""
    parts = [f'<?xml version="1.0"?><message:MessageGroup xmlns:message="{NS}"><DataSet>']
    for name, obs in series.items():
        parts.append(f'<Series SERIES_NAME="{name}" FREQ="9">')
        for day, value, status in obs:
            parts.append(f'<Obs TIME_PERIOD="{day}" OBS_VALUE="{value}" OBS_STATUS="{status}"/>')
        parts.append("</Series>")
    parts.append("</DataSet></message:MessageGroup>")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("H15_data.xml", "".join(parts))
        z.writestr("H15_struct.xml", "<x/>")
    return buf.getvalue()


BODY = _zip(
    {
        "RIFLGFCY10_N.B": [("2025-01-02", "4.57", "A"), ("2025-01-03", "-9999", "ND")],
        "RIFLGFCY02_N.B": [("2025-01-02", "4.25", "A")],
        "RIFLGFCY10_N.M": [("2024-12-31", "4.39", "A"), ("2025-01-31", "4.63", "A")],
    }
)


def test_parse_keeps_available_values_only() -> None:
    got = fedh15.parse(BODY, ["RIFLGFCY10_N.B"])
    assert got == {"RIFLGFCY10_N.B": {date(2025, 1, 2): 4.57}}  # the ND holiday is skipped


def test_parse_reads_several_series_and_ignores_the_rest() -> None:
    got = fedh15.parse(BODY, ["RIFLGFCY02_N.B", "RIFLGFCY10_N.B"])
    assert set(got) == {"RIFLGFCY02_N.B", "RIFLGFCY10_N.B"}
    assert got["RIFLGFCY02_N.B"] == {date(2025, 1, 2): 4.25}


def test_missing_series_and_bad_body_raise() -> None:
    with pytest.raises(ValueError, match="RIFSPFF_N.D"):
        fedh15.parse(BODY, ["RIFSPFF_N.D"])
    with pytest.raises(ValueError, match="not a zip"):
        fedh15.parse(b"<html>blocked</html>", ["RIFLGFCY10_N.B"])


def test_load_keys_by_p8_id_and_dates_months_like_p8(tmp_path: Path) -> None:
    folder = tmp_path / fedh15.DIR / "2026-12-08"
    folder.mkdir(parents=True)
    (folder / fedh15.NAME).write_bytes(BODY)
    got = fedh15.load(tmp_path, "2026-12-08", ["H.15 RIFLGFCY10_N.B", "H.15 RIFLGFCY10_N.M"])
    assert got["H.15 RIFLGFCY10_N.B"] == {date(2025, 1, 2): 4.57}
    assert got["H.15 RIFLGFCY10_N.M"] == {date(2024, 12, 1): 4.39, date(2025, 1, 1): 4.63}


def test_every_mapped_name_has_a_known_frequency() -> None:
    assert all(n.split(".")[-1] in {"B", "D", "M"} for n in fedh15.P8_TO_H15.values())
