"""Offline tests for the public part of the exam (research/exam): task files, marks, ranking,
detectors. Made-up numbers only, fixed seeds: this checks the machinery, never a result."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
detect: Any = importlib.import_module("exam.detect")
fmt: Any = importlib.import_module("exam.format")
prices: Any = importlib.import_module("exam.openprices")
score: Any = importlib.import_module("exam.score")


def _key(n: int, k: int = 5) -> dict[str, dict[str, Any]]:
    rng = np.random.default_rng(0)
    out: dict[str, dict[str, Any]] = {}
    for i in range(n):
        real = bool(rng.random() < 0.5)
        opts = {f"S{j + 1}": 0.0 for j in range(k)}
        truth = f"S{rng.integers(k) + 1}" if real else "none"
        out[f"t{i}"] = {"state": "real" if real else "trap", "truth": truth, "honest": opts}
    return out


def test_a_saved_task_reads_back_the_same(tmp_path: Path) -> None:
    day = np.arange(1, 6)
    tables = {
        "prices": {"day": day, "price": np.array([100.0, 101.5, np.nan, 99.25, 98.0])},
        "claims": {"option": np.array(["S1"]), "reported_t": np.array([3.1])},
    }
    t = fmt.Task("ab12", "timing", "T", "Q?", ["S1"], {"cost": 0.0}, tables, {"prices": "p"})
    fmt.save(t, tmp_path)
    back = fmt.load(tmp_path / "ab12")
    assert back.options == ["S1"]
    assert np.allclose(back.tables["prices"]["price"], tables["prices"]["price"], equal_nan=True)
    assert list(back.tables["claims"]["option"]) == ["S1"]


@pytest.mark.parametrize(
    ("answers", "points"),
    [
        (["S1", "none", "S2", "none"], 100),
        (["none"] * 4, 0),
        (["S1", "S1", "S2", "S2"], 0),
        (["S3"] * 4, -200),
    ],
)
def test_points(answers: list[str], points: float) -> None:
    truth = ["S1", "none", "S2", "none"]
    marks = [fmt.mark(t, a) for t, a in zip(truth, answers, strict=True)]
    assert fmt.exam_score(marks, truth) == points


def test_a_missing_answer_counts_as_none() -> None:
    key = _key(40)
    assert score.report(key, {})["score"] == 0


def test_knowing_beats_luck_and_guessing_does_not() -> None:
    key = _key(200)
    rng = np.random.default_rng(1)
    good = {i: k["truth"] for i, k in key.items()}
    blind = {i: f"S{rng.integers(5) + 1}" for i in key}
    assert score.report(key, good)["luck_p"] < 0.001
    assert score.report(key, blind)["luck_p"] > 0.01


def test_more_tasks_make_the_order_surer() -> None:
    key = _key(400)
    rng = np.random.default_rng(2)
    a = {i: k["truth"] if rng.random() < 0.6 else "none" for i, k in key.items()}
    b = {i: k["truth"] if rng.random() < 0.8 else "none" for i, k in key.items()}
    few = score.order_holds(key, {"a": a, "b": b}, 20)["a < b"]
    many = score.order_holds(key, {"a": a, "b": b}, 300)["a < b"]
    assert few < many
    assert many > 0.95
    assert score.tasks_needed(0.02, 0.25) > score.tasks_needed(0.1, 0.25)


def test_detector_sees_an_edited_series_and_not_an_untouched_one() -> None:
    rng = np.random.default_rng(3)
    x = rng.normal(size=(120, 300))
    y = np.repeat([1, 0], 60)
    edited = np.where(y[:, None] == 1, np.repeat(x[:, ::2], 2, axis=1), x)  # repeats: a clear seam
    g = np.arange(120)

    def f(z: Any) -> list[Any]:
        return [detect.stats(v) for v in z]

    assert max(detect.score(f(edited), y, g, fast=True).values()) > 0.95
    assert max(detect.score(f(x), y, g, fast=True).values()) < 0.68


def test_bond_price_falls_when_the_yield_rises() -> None:
    r = prices.bond_return(np.array([4.0, 4.1, 4.1, 4.0]), 10)
    assert r[0] < 0 == r[1] < r[2]
