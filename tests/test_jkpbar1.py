# ruff: noqa: E501
"""jkp-bar-1 pure functions (synthetic data, offline)."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import jkpbar1 as jb  # type: ignore[import-not-found]  # noqa: E402

TABLE = """
10      Factor and Cluster Details
                                 Table 9: Factor and Cluster Details
Description                           Name              Citation                            Sample      Sign   Signif.
                                                       Accruals
Operating accruals                    oaccruals at     Sloan (1996)                         1962-1991   -1     1
Change in long-term net operating     lnoa gr1a      Fairfield, Whisenant, and Yohn         1964-1993   -1     1
assets                                               (2003)
                                                         Low Risk
Earnings variability                    earnings variability
                                                          Francis et al. (2004)                1975-2001   -1   0
Idiosyncratic volatility from the       ivol capm 21d                                          1967-2016   -1   0
Mispricing factor: Management         mispricing mgmtStambaugh and Yuan (2017)              1967-2013   1      1
                                                         Low Leverage
Firm age                                age                Jiang, Lee, and Zhang (2005)        1965-2001   -1   1
                                                      Momentum
Price momentum t-12 to t-1             ret 12 1          Jegadeesh and Titman (1993)         1965-1989   1    1
Price momentum t-12 to t-7             ret 12 7          Novy-Marx (2012)                    1925-2010   1    1
                                                   Other Factors
Assets                               assets
"""
NAMES = [
    "oaccruals_at",
    "lnoa_gr1a",
    "earnings_variability",
    "ivol_capm_21d",
    "mispricing_mgmt",
    "age",
    "ret_12_1",
    "ret_12_7",
]


def test_parse_table9_reads_cluster_year_sign_signif() -> None:
    meta = jb.parse_table9(TABLE, NAMES)
    assert meta["oaccruals_at"] == jb.Meta("Accruals", 1996, -1, 1)
    assert meta["lnoa_gr1a"].year == 2003  # year on the continuation line
    assert meta["earnings_variability"] == jb.Meta("Low Risk", 2004, -1, 0)  # name a line above
    assert meta["ivol_capm_21d"].year is None  # no cited paper
    assert jb.pub_year(meta["ivol_capm_21d"]) == jb.JKP_PAPER_YEAR
    assert meta["mispricing_mgmt"] == jb.Meta("Low Risk", 2017, 1, 1)  # name run into citation
    assert meta["age"].cluster == "Low Leverage"  # "age" in "Firm age" is ignored
    assert meta["ret_12_1"].year == 1993 and meta["ret_12_7"].year == 2012


def test_parse_table9_fails_on_missing_factor() -> None:
    with pytest.raises(ValueError, match="missing"):
        jb.parse_table9(TABLE, [*NAMES, "be_me"])


def test_post_start_and_cost_class() -> None:
    assert jb.post_start(1993) == date(1994, 1, 1)
    assert jb.cost_class("Short-Term Reversal") == "high"
    assert jb.cost_class("Seasonality") == "high"
    assert jb.cost_class("Momentum") == "mid"
    assert jb.cost_class("Value") == "low"
    assert {jb.cost_class(c) for c in jb.CLUSTERS} == {"low", "mid", "high"}


def test_effective_n_extremes() -> None:
    assert jb.effective_n(np.eye(5)) == pytest.approx(5.0)
    assert jb.effective_n(np.ones((5, 5))) == pytest.approx(1.0)
    mid = jb.effective_n(np.full((5, 5), 0.5) + 0.5 * np.eye(5))
    assert 1.0 < mid < 5.0


def test_trend_plus_equal_risk_weights() -> None:
    ms = [date(2000 + i // 12, i % 12 + 1, 1) for i in range(60)]
    rng = np.random.default_rng(0)
    a = rng.normal(0, 0.01, 60)
    t = {m: float(v) for m, v in zip(ms, a, strict=True)}
    b = {m: 2 * v for m, v in t.items()}  # twice the volatility
    out = jb.trend_plus(t, b)
    assert min(out) == ms[24]  # needs 24 months of history
    m = ms[40]
    # weights 2/3 and 1/3: (2/3) t + (1/3) 2 t = (4/3) t
    assert out[m] == pytest.approx(4 / 3 * t[m])
