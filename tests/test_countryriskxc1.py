"""country-risk-xc-1 step 1: the dose uses only the past inside one series, and needs all six."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

from countryriskxc1_step1 import (  # type: ignore[import-not-found]  # noqa: E402
    composite,
    dose_of,
    neff_bound,
)


def test_dose_uses_three_previous_data_years_only() -> None:
    g = {1996: 1.0, 1998: 2.0, 2000: 3.0, 2002: 10.0, 2003: 99.0}
    assert dose_of(g, 2002) == 10.0 - 2.0
    assert dose_of(g, 2000) is None  # only two earlier data years
    assert dose_of(g, 2004) is None  # year not held
    g2 = dict(g)
    g2[2003] = -50.0  # a later value never changes an earlier dose
    assert dose_of(g2, 2002) == dose_of(g, 2002)


def test_composite_needs_all_parts() -> None:
    a = {"AAA": {2000: 1.0, 2001: 1.0}, "BBB": {2000: 0.0}}
    b = {"AAA": {2000: 3.0}, "BBB": {2000: 2.0}}
    g = composite([a, b])
    assert g == {"AAA": {2000: 2.0}, "BBB": {2000: 1.0}}


def test_neff_bound_falls_back_to_rows() -> None:
    assert neff_bound({"n_eff": math.nan, "rows": 177}) == 177.0
    assert neff_bound({"n_eff": 42.0, "rows": 177}) == 42.0
