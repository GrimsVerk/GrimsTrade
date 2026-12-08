"""Offline tests of research/lib/sentimentvint1.py (W114 on the as-published dose)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import sentimentvint1 as sv  # type: ignore[import-not-found]  # noqa: E402

# a synthetic release page in the pre-2019 layout (numbers invented)
OLD = """
TABLE 4: Monthly survey of consumers (s.a.)
                         Since 1990 (*)                 2011                    2012
                   Min.       Ave.       Max.
                   Date Value       Date Value   Nov   Dec   Jan   Feb
CONSUMER        EU   03-09 -30.0 -10.0 05-00 0.0   -20.1 -21.2 -20.0 -19.5
CONFIDENCE      EA   03-09 -30.0 -10.0 05-00 0.0   -20.1 -21.2 -20.0 -19.5
INDICATOR       BE   03-09 -30.0 -10.0 05-00 0.0   -10.0 -11.0 -12.0 -13.0
                DE   03-09 -30.0 -10.0 05-00 0.0     1.0   2.0     :   4.0
FINANCIAL       EU   03-09 -30.0 -10.0 05-00 0.0   -1 -2 -3 -4
SITUATION       BE   03-09 -30.0 -10.0 05-00 0.0   -5.0 -6.0 -7.0 -8.0
OVER NEXT       DE   03-09 -30.0 -10.0 05-00 0.0    1.0 2.0 3.0 4.0
12 MONTHS
Component of the
consumer confidence indicator
GENERAL         EU   03-09 -30.0 -10.0 05-00 0.0   -1 -2 -3 -4
ECONOMIC SITUATION BE 03-09 -30.0 -10.0 05-00 0.0  -15.0 -16.0 -17.0 -18.0
OVER NEXT       DE   03-09 -30.0 -10.0 05-00 0.0    1.0 2.0 3.0 4.0
12 MONTHS Component of the consumer confidence indicator
UNEMPLOYMENT    EU   03-09 -30.0 -10.0 05-00 0.0   1 2 3 4
EXPECTATIONS    BE   03-09 -30.0 -10.0 05-00 0.0   25.0 26.0 27.0 28.0
Component of the consumer confidence indicator
SAVINGS         EU   03-09 -30.0 -10.0 05-00 0.0   1 2 3 4
OVER NEXT       BE   03-09 -30.0 -10.0 05-00 0.0    0.0  1.0  2.0  3.0
Component of the consumer confidence indicator
TABLE 5: Monthly survey of retail trade (s.a.)
CONFIDENCE      EU   03-09 -30.0 -10.0 05-00 0.0   99 99 99 99
"""

# the 2019+ layout: EU rows whose numbers sit on the next line, questions numbered
NEW = """
TABLE 4: Monthly survey of consumers (s.a.)
                         Since 1990 (*)                 2019
                   Min.       Ave.       Max.
                   Date Value       Date Value   Apr   May   Jun
FINANCIAL             EU
                         (e)
                   02-13 -1.0 -2.0 05-00 3.0   -1.0 -2.0 -3.0
OVER NEXT       BE   03-09 -30.0 -10.0 05-00 0.0   1.0 2.0 3.0
(Question 2)
GENERAL         EU
                   02-13 -1.0 -2.0 05-00 3.0   -1.0 -2.0 -3.0
(Question 4)    BE   03-09 -30.0 -10.0 05-00 0.0   4.0 5.0 6.0
UNEMPLOYMENT    EU
                   02-13 -1.0 -2.0 05-00 3.0   -1.0 -2.0 -3.0
(Question 7)    BE   03-09 -30.0 -10.0 05-00 0.0   7.0 8.0 9.0
SAVINGS         EU
                   02-13 -1.0 -2.0 05-00 3.0   -1.0 -2.0 -3.0
(Question 11)   BE   03-09 -30.0 -10.0 05-00 0.0   10.0 11.0 12.0
"""


def test_old_layout_release_month_column_and_blocks() -> None:
    b = sv.parse_release(OLD, 2012, 2)
    assert b["CCI"] == {"BE": -13.0, "DE": 4.0}
    assert b["Q2"]["BE"] == -8.0 and b["Q4"]["BE"] == -18.0
    assert b["Q7"]["BE"] == 28.0 and b["Q11"]["BE"] == 3.0
    assert sv.dose_from(b, "BE") == (-8.0 - 18.0 - 28.0 + 3.0) / 4
    assert sv.dose_from(b, "DE") is None  # Q7, Q11 missing for DE
    # the retail table's CONFIDENCE block is not read
    assert all(v != 99 for d in b.values() for v in d.values())


def test_old_layout_earlier_column_and_missing_mark() -> None:
    b = sv.parse_release(OLD, 2012, 1)  # second-print column (Jan in the Feb release)
    assert b["CCI"]["BE"] == -12.0
    assert "DE" not in b["CCI"]  # ':' is missing
    assert sv.parse_release(OLD, 2012, 5) == {}  # month not in the header


def test_new_layout_bare_eu_rows() -> None:
    b = sv.parse_release(NEW, 2019, 6)
    assert {k: b[k]["BE"] for k in ("Q2", "Q4", "Q7", "Q11")} == {
        "Q2": 3.0, "Q4": 6.0, "Q7": 9.0, "Q11": 12.0,
    }  # fmt: skip
    assert sv.dose_from(b, "BE") == (3.0 + 6.0 - 9.0 + 12.0) / 4


def test_corr_common() -> None:
    a = {1: 1.0, 2: 2.0, 3: 4.0, 9: 0.0}
    r, g, n = sv.corr_common(a, {1: 2.0, 2: 3.0, 3: 5.0}, 0, 5)
    assert n == 3 and math.isclose(r, 1.0) and math.isclose(g, -1.0)
    assert math.isnan(sv.corr_common(a, {1: 1.0}, 0, 5)[0])


SPACED = """
TABLE 4 (continued) :     Con sumer opinion on economic and financial conditions (s.a.)
                   M in.       Ave.       M ax.
                   Date Value       Date Value   M ar   Apr   M ay
SAVINGS       E U( c )   03-09 -30,0 -10,0 05-00 0,0   1,0 2,0 3,0
(Question 11)   BE ( c )   03-09 -30. 0 -10.0 05-00 0.0   4,5 5,5 6,5
UNEMPLOYMENT    EU27
                   02-13 -1.0 -2.0 05-00 3.0   -1.0 -2.0 -3.0
(Question 7)    BE   03-09 -30.0 -10.0 05-00 0.0   7.0 8.0 9. 5
"""


def test_letter_spaced_text_and_decimal_commas() -> None:
    b = sv.parse_release(SPACED, 2021, 5)
    assert b["Q11"]["BE"] == 6.5 and b["Q7"]["BE"] == 9.5
    assert sv.parse_release(SPACED, 2021, 4)["Q11"]["BE"] == 5.5
