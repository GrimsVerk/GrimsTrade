"""Offline tests for lane wide-49 (gate W80 `output-variability`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide49 as w  # type: ignore[import-not-found]  # noqa: E402
import wide49_fetch as wf  # type: ignore[import-not-found]  # noqa: E402


def _series(first: int, n: int, rate: float = 0.01) -> dict[int, float]:
    return {first + i: 100.0 * math.exp(rate * i) for i in range(n)}


def test_constant_growth_has_floor_variability_and_known_cycle() -> None:
    r = _series(0, 40)
    assert w.variability(r, 39) == w.FLOOR
    assert math.isclose(w.cycle(r, 39) or 0.0, 12.0)
    assert w.variability(r, 11) is None  # needs twelve changes, thirteen levels


def test_variability_is_the_sd_of_monthly_log_changes() -> None:
    r = {0: 100.0}
    for j in range(1, 13):
        r[j] = r[j - 1] * math.exp(0.01 if j % 2 else -0.01)
    # twelve changes of +1 / -1 percent: sample SD = sqrt(12 / 11)
    assert math.isclose(w.variability(r, 12) or 0.0, math.sqrt(12 / 11))


def test_asknown_reads_each_row_from_its_own_vintage() -> None:
    m = w.mi(1950, 6)
    calm = _series(m - 30, 31)  # ends at m
    wild = dict(calm)
    wild[m] = calm[m] * 1.5  # a later revision of month m
    vint = {wf.month_end(m + 1): calm, wf.month_end(m + 2): {**wild, m + 1: wild[m]}}
    v, g, lag = w.asknown(vint, m, m + 1)
    assert v[m] == w.FLOOR and lag[m] == 0  # row m never sees the revision
    assert v[m + 1] > 1.0 and lag[m + 1] == 0
    assert math.isclose(g[m], 12.0)


def test_stale_vintages() -> None:
    m = 500
    r = _series(m - 30, 30)  # last observed month m - 1
    assert w.last_month(r, m) == m - 1
    assert w.last_month(r, m + 1) is None  # two months stale: dropped
    assert w.last_month({**r, m: 1.0, m + 1: 1.0}, m) == m  # never past the row month


def test_dose_is_log_variability_against_its_past_sixty_months() -> None:
    v = {m: math.exp(m / 10.0) for m in range(100)}
    d = w.dose_from(v)
    assert min(d) == 60
    assert all(math.isclose(x, 3.05) for x in d.values())
    assert w.dose_from(v, norm=False)[5] == 0.5


def test_shifted_doses_are_clean_for_every_shift() -> None:
    for k in w.SHIFTS:
        for m in w.ROWS:
            assert w.own_outcome_end(m, k) <= m - 12  # placebo outcome ends before the gate's
            lo, hi = w.vintage_span(m, k)
            assert hi <= m - 24 and lo >= wf.FIRST_E  # vintages exist and end before entry


def test_crash_rows_flag_a_fall_inside_the_window() -> None:
    mkt = {i: 1.0 for i in range(40)}
    mkt.update({5: -13.0, 6: -11.0, 7: 25.0})
    rows = {0: (0.0, {"c1": 0.0}), 10: (0.0, {"c1": 0.0})}
    out = w.crash_rows(rows, mkt, h=12)
    assert out[0][0] == 100.0 and out[10][0] == 0.0  # the fall recovers but still counts


def test_with_control_drops_rows_without_it() -> None:
    rows = {1: (2.0, {"c1": 0.5}), 2: (3.0, {"c1": 0.1})}
    assert w.with_control(rows, "G", {2: 7.0}) == {2: (3.0, {"c1": 0.1, "G": 7.0})}


def test_vintage_dates_and_batches() -> None:
    d = wf.vintage_dates()
    assert d[0] == "1927-01-31" and d[-1] == "2024-10-31" and "1928-02-29" in d
    b = wf.batches(d)
    assert all(len(x) <= wf.BATCH for x in b) and sum(len(x) for x in b) == len(d)


def test_parse_p8() -> None:
    text = "observation_date,G.17 IP.B50001.S\n1919-01-01,4.8\n1919-02-01,.\n1919-03-01,4.5\n"
    assert w.parse_p8(text) == {w.mi(1919, 1): 4.8, w.mi(1919, 3): 4.5}


def test_credit_dir_fails_clearly_without_the_private_registry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # no registry (or no id for the series): p8_id hands back the public key unchanged
    monkeypatch.setattr(wf, "p8_id", lambda key: key)
    with pytest.raises(SystemExit, match="private registry"):
        wf.credit_dir()
    # with an id: the folder is built from it, lower case, no space
    monkeypatch.setattr(wf, "p8_id", lambda key: "ABC123")
    monkeypatch.setattr(wf, "p8path", lambda rel: rel.replace("<P8V>", "vint"))
    assert wf.credit_dir() == f"wide-49/vint-abc123/{wf.SNAP}"
