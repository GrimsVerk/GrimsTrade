"""review-444: in private mode a decision's weights must not give back a downloaded close.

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


def test_a_vol_scaled_weight_does_not_give_back_the_close(tmp_path: Path) -> None:
    trail, truth = record(tmp_path)
    public = [b.close for b in data.load(trail, "SPY")]  # frozen at the switch day
    assert public and data.load(trail, "SPY")[-1].date < FIRST
    line = [r for r in ledger.decisions(trail) if r["strategy"] == "vol_target_spy"][-1]
    assert line["data_through"]["SPY"] == FIRST.isoformat()
    w = line["weights"]["SPY"]
    assert 0 < w < 1
    # Before the fix one root was the close to the cent (synthetic 502.42 from 0.71500420...).
    # Whole percent leaves a range: on this worst case for privacy (one wild return in a calm
    # month, the other twenty returns known exactly) still more than 20 cents wide; on ordinary
    # days about 0.2-0.3% of the price (research/review-444.md), and the attacker's exact anchor
    # is gone after the first private day. A mitigation, not a proof (review-444).
    assert not any(abs(c - truth) < 0.005 for c in candidates(public[-21:], w))
    lo, hi = w, w + publish.WEIGHT_STEP
    spread = sorted(c for x in (lo, hi - 1e-12) for c in candidates(public[-21:], x)
                    if abs(c / truth - 1) < 0.05)  # fmt: skip
    assert spread[0] < truth < spread[-1] and spread[-1] - spread[0] > 4e-4 * truth


def test_private_weights_are_whole_percent_and_still_pass_the_strategy_check(
    tmp_path: Path,
) -> None:
    trail, _ = record(tmp_path)
    lines = ledger.decisions(trail)
    private = lines[-len({r["strategy"] for r in lines}) :]
    for r in private:
        assert sum(r["weights"].values()) <= 1 + 1e-9
        for v in r["weights"].values():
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
