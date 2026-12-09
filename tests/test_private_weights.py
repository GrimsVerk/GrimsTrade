"""review-444: in private mode a decision's weights must not give back a downloaded close.

Since private-publish-2 (CoS ruling 2026-12-08) a continuous book's weights are not public at
all, not even rounded: they live in the private decision record behind a salted commitment.
These tests keep review-444's attack to show why: on the private record's whole-percent weight
it still narrows the close to well under a whole percent.

A volatility-scaled weight (`vol_target_spy`: 10% / one-month realized vol of SPY) is a function
of the closes it saw. Written at full precision on the public branch, it hands anyone who also
has the public bars up to the switch day the first private close: twenty of the window's
returns are public, the weight fixes the window's variance, so the new return is a root of a
quadratic (two candidates, one of them the true close to the cent). Synthetic answers and a
placeholder host only (`test_private_record`); no real P2 row.
"""

import math
from datetime import date, timedelta
from pathlib import Path

from test_private_record import (  # noqa: F401 - p2_config is an autouse fixture there
    DAYS,
    SECRET,
    SWITCH,
    daily_job,
    etf_bar,
    git,
    market,
    p2_config,
)

from grimstrade import data, ledger, publish, reconcile
from grimstrade.strategies import vol_target

FIRST = date(2026, 11, 3)  # the first session after the switch day
JUMP = 19.37  # a wild first private day: one-month vol above the 10% target, so the weight < 1


def candidates(public_closes: list[float], w: float) -> list[float]:
    """The attacker: the closes of FIRST for which the vol-target weight would be `w`."""
    known = [b / a - 1 for a, b in zip(public_closes, public_closes[1:], strict=False)]
    n = len(known) + 1  # the window: 20 public returns and the unknown one
    target = (vol_target.TARGET_VOL / w) ** 2 / 252 * (n - 1)  # sum of squared deviations
    s, q = math.fsum(known), math.fsum(r * r for r in known)
    # sum((r - m)^2) with m = (s + x) / n, as a quadratic in x: a x^2 + b x + c = 0
    a, b, c = 1 - 1 / n, -2 * s / n, q - s * s / n - target
    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    roots = [(-b + sg * math.sqrt(disc)) / (2 * a) for sg in (1, -1)]
    return [public_closes[-1] * (1 + x) for x in roots]


def record(tmp_path: Path) -> tuple[Path, float]:
    trail, code = tmp_path / "trail", tmp_path / "code"
    trail.mkdir()
    code.mkdir()
    git(trail, SWITCH, "init", "-q")
    daily_job(trail, code, SWITCH, None, market())
    revised = {d: JUMP for d in DAYS if d >= FIRST}  # the level moves up once, on FIRST
    daily_job(trail, code, SWITCH + timedelta(days=1), SECRET, market(revised))
    return trail, etf_bar(DAYS.index(FIRST), JUMP)[3]


def test_a_vol_scaled_weight_is_not_public_and_its_private_value_would_leak(
    tmp_path: Path,
) -> None:
    trail, truth = record(tmp_path)
    public = [b.close for b in data.load(trail, "SPY")]  # frozen at the switch day
    assert public and data.load(trail, "SPY")[-1].date < FIRST
    line = [r for r in ledger.decisions(trail) if r["strategy"] == "vol_target_spy"][-1]
    assert line["data_through"]["SPY"] == FIRST.isoformat()
    # The public line: nothing to invert.
    assert "weights" not in line and "state" not in line and "reason" not in line
    assert line["kind"] == publish.COMMITMENT_ONLY and len(line["commitment"]) == 64
    # The private record behind it (the runner's, opened in this process): whole percent, and
    # review-444's attack on it still pins the close to a range far under a whole percent of
    # the price (over 20 cents but under 1%): the reason it must not be public at all.
    w = ledger._OPENED[line["commitment"]]["weights"]["SPY"]
    assert 0 < w < 1
    assert not any(abs(c - truth) < 0.005 for c in candidates(public[-21:], w))
    lo, hi = w, w + publish.WEIGHT_STEP
    spread = sorted(c for x in (lo, hi - 1e-12) for c in candidates(public[-21:], x)
                    if abs(c / truth - 1) < 0.05)  # fmt: skip
    assert spread[0] < truth < spread[-1]
    assert 4e-4 * truth < spread[-1] - spread[0] < 1e-2 * truth


def test_private_weights_are_whole_percent_and_still_pass_the_strategy_check(
    tmp_path: Path,
) -> None:
    trail, _ = record(tmp_path)
    lines = ledger.decisions(trail)
    private = [r for r in lines if "commitment" in r]
    assert len(private) == len({r["strategy"] for r in lines})
    for r in private:
        weights = ledger._OPENED[r["commitment"]]["weights"]
        assert sum(weights.values()) <= 1 + 1e-9
        for v in weights.values():
            assert abs(v * 100 - round(v * 100)) < 1e-9
    problems = (trail / ledger.PROBLEMS).read_text() if (trail / ledger.PROBLEMS).exists() else ""
    assert reconcile.PREFIX not in problems


def test_coarse_keeps_the_total_and_never_adds_leverage() -> None:
    sixth = {s: 1 / 6 for s in ("BTC", "ETH", "SPY", "QQQ", "GLD", "TLT")}
    out = publish.coarse(sixth)
    assert sorted(out.values()) == [0.16, 0.16, 0.17, 0.17, 0.17, 0.17]
    assert math.isclose(sum(out.values()), 1.0)
    assert publish.coarse({"SPY": 0.6, "TLT": 0.4}) == {"SPY": 0.6, "TLT": 0.4}
    assert publish.coarse({"SPY": 0.29}) == {"SPY": 0.29}
    assert publish.coarse({"SPY": 0.7234}) == {"SPY": 0.72}
    assert publish.coarse({"SPY": 0.004}) == {}
    assert publish.coarse({}) == {}
