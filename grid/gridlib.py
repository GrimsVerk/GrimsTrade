"""Shared pieces: paths, targets, the development split, what was known at issue time, scoring."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from openstef_beam.benchmarking.benchmarks.liander2024 import Liander2024TargetProvider
from openstef_core.types import AvailableAt, Q

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("GRID_DATA", "grid-data"))  # outside git
RAW = DATA / "liander_dataset"
CACHE = DATA / "cache"
RUNS = DATA / "runs"
REVISION = "dce7fe9bbae0d62288986fa97fa1ee7e9d3b7044"
MODEL_REVISION = "7b654706722285d2df1b00eed64c39b310157d31"  # OpenSTEF/chronos-3-onnx, December 2026
AT = AvailableAt.from_string("D-1T06:00")
OLDER = AvailableAt.from_string("D-2T06:00")
QS = (0.05, 0.1, 0.3, 0.5, 0.7, 0.9, 0.95)
QUANTILES = [Q(q) for q in QS]
QCOLS = [q.format() for q in QUANTILES]
_edges = np.r_[0.0, 0.5 * (np.array(QS[1:]) + np.array(QS[:-1])), 1.0]
QW = np.diff(_edges)  # the metric's interval weights


def provider() -> Liander2024TargetProvider:
    return Liander2024TargetProvider(data_dir=RAW)


def targets() -> list:
    return provider().get_targets()


def key(t) -> str:
    return f"{t.group_name}/{t.name}"


def dev_keys(ts: list) -> set[str]:
    out: set[str] = set()
    for g in sorted({t.group_name for t in ts}):
        names = sorted(
            (t for t in ts if t.group_name == g),
            key=lambda t: hashlib.sha256(t.name.encode()).hexdigest(),
        )
        out |= {key(t) for t in names[: max(2, round(0.36 * len(names)))]}
    return out


def issue_time(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """06:00 UTC on the day before each timestamp's UTC day."""
    return index.floor("D") - pd.Timedelta(hours=18)


def known_at_issue(ds, at: AvailableAt = AT) -> pd.DataFrame:
    """For every timestamp, the newest version available at D-1 06:00 (the benchmark's own filter)."""
    return ds.filter_by_available_at(at).select_version().data


def wcrps_rows(y: np.ndarray, q: np.ndarray) -> np.ndarray:
    """CRPS per row as the benchmark computes it, before sample weights and range."""
    e = y[:, None] - q
    tau = np.array(QS)
    return 2.0 * (np.maximum(tau * e, (tau - 1.0) * e) @ QW)


def fast_scores(y: np.ndarray, q: np.ndarray, full: np.ndarray | None = None) -> dict[str, float]:
    """The three published metrics for one target. Checked against the official pipeline.

    `full` is the whole year's load, for the range, when `y` holds only some of the days.
    """
    full = y if full is None else full
    rng = np.quantile(full, 0.99) - np.quantile(full, 0.01)
    w = np.clip(np.abs(y / np.quantile(np.abs(full), 0.99)), 0.1, 1.0)
    c = wcrps_rows(y, q)
    return {
        "w": float(np.average(c, weights=w) / rng),
        "u": float(c.mean() / rng),
        "mae": float(np.abs(y - q[:, 3]).mean() / rng),
    }


def log_try(name: str, stations: str, scores: dict, note: str = "", n: int | None = None) -> None:
    """One line per score looked at. `n` is the number of stations. Looking again adds no line."""
    if "synth" in DATA.name:  # made-up data is never a score
        return
    line = {
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "name": name,
        "stations": stations,
        "n": n,
        **{k: round(v, 5) for k, v in scores.items()},
        "note": note,
    }
    log = HERE / "tries.jsonl"
    for old in log.read_text().splitlines() if log.exists() else []:
        if {**json.loads(old), "at": line["at"]} == line:
            return
    with log.open("a") as f:
        f.write(json.dumps(line) + "\n")
