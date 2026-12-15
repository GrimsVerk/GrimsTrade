"""cabinet-uk-short-1: step-1 jobs and the card's stop rule (offline, synthetic)."""

import importlib
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
s: Any = importlib.import_module("cabinetukshort1")


def _row(seed: int, cell: str, t: float, sh: float, crit: float = 3.4) -> dict[str, Any]:
    rd = [{"pooled_ir": 0.30, "t_power_crit": t, "s_power_crit": sh}]
    return {"design": "A1", "extra": "", "seed": seed, "cell": cell, "readings": rd,
            "null_crit": crit}  # fmt: skip


def test_jobs_cover_four_cells_four_seeds_and_both_probes() -> None:
    js = s.jobs()
    assert len(js) == 2 * 4 * len(s.SEEDS) and len(s.SEEDS) >= 4
    assert {j[3] for j in js} == set(s.SEEDS) and {j[1] for j in js} == {0, 1, 2, 3}
    assert {j[4] for j in js} == {500, 50_000}
    assert all(j[0] == "A1" and j[2] >= 100_000 for j in js)


def test_go_needs_every_seed_at_or_above_the_mark() -> None:
    ok = [_row(sd, "Gaussian", 0.82, 0.81) for sd in s.SEEDS]
    v = s.verdict(ok)
    assert v["go"] and abs(v["guard"] - 0.81) < 1e-12
    one_low = ok[:-1] + [_row(s.SEEDS[-1], "slow20", 0.699, 0.80, crit=3.7)]
    v2 = s.verdict(one_low)
    assert not v2["go"] and not v2["every_seed_ok"] and v2["crit_own_max"] == 3.7
    assert v2["per_seed"][str(s.SEEDS[-1])]["reading"] == "mean-t"


def test_twice_earlier_best_is_w41s() -> None:
    v = s.verdict([_row(sd, "Gaussian", 0.9, 0.9) for sd in s.SEEDS])
    assert abs(v["twice_best"] - 0.21) < 1e-12


def test_binding_needs_both_runs_and_takes_the_lower() -> None:
    ok = s.verdict([_row(sd, "Gaussian", 0.82, 0.81) for sd in s.SEEDS])
    low = s.verdict(
        [_row(sd, "Gaussian", 0.82, 0.69 if sd == s.SEEDS[0] else 0.8) for sd in s.SEEDS]
    )
    assert s.binding(ok, ok)["go"]
    b = s.binding(ok, low)
    assert not b["go"] and abs(b["guard"] - 0.69) < 1e-12
    b2 = s.binding(low, ok)
    assert not b2["go"] and abs(b2["guard"] - 0.69) < 1e-12
