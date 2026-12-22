"""Mark the answers of a test-taker, with the uncertainty, and say how sure a ranking is.

An answer file is {"task id": "option" or "none", ...}; a missing answer counts as "none". The key
is kept apart from this repository, and so are the programs that make and hide the tasks: whoever
knows how the traps are built can pass without doing the research.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import norm

from .format import NONE, mark


def load_key(out: Path, set_: str) -> dict[str, dict]:
    key = {}
    for f in sorted((out / f"{set_}-key").glob("*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            key[r["id"]] = r
    return key


def values(key: dict[str, dict], answers: dict[str, str]) -> np.ndarray:
    """Per task: +1 real effect found, -1 false claim, 0 otherwise."""
    out = []
    for i, k in key.items():
        m = mark(k["truth"], answers.get(i, NONE))
        out.append(int(m["found"]) - int(m["false"]))
    return np.array(out, float)


def report(key: dict[str, dict], answers: dict[str, str], seed: int = 0) -> dict:
    ids = list(key)
    v = values(key, answers)
    real = np.array([key[i]["state"] == "real" for i in ids])
    a = np.array([answers.get(i, NONE) for i in ids])
    t = np.array([key[i]["truth"] for i in ids])
    rng = np.random.default_rng(seed)
    b = rng.integers(0, len(v), (2000, len(v)))
    boot = 100 * v[b].sum(1) / np.maximum(real[b].sum(1), 1)
    claims = a != NONE
    r = {
        "tasks": len(v),
        "score": round(100 * v.sum() / max(real.sum(), 1), 1),
        "low": round(float(np.quantile(boot, 0.025)), 1),
        "high": round(float(np.quantile(boot, 0.975)), 1),
        "right": round(100 * float((a == t).mean()), 1),
        "found": round(100 * float((a == t)[real].mean()), 1),
        "false_share": round(100 * float((a != t)[claims].mean()), 1) if claims.any() else 0.0,
        "fell_for_trap": round(
            100
            * float(np.mean([claims[i] for i, k in enumerate(ids) if key[k]["state"] == "trap"])),
            1,
        ),
    }
    # luck: how often does somebody who claims as often, but picks blindly, score as well?
    k = np.array([len(key[i]["honest"]) for i in ids])
    p_hit = np.where(real, 1 / k, 0)
    sim = np.where(rng.random((4000, len(v))) < p_hit, 1.0, -1.0) * claims
    r["luck_p"] = round(float((sim.sum(1) >= v.sum()).mean()), 4) if claims.any() else 1.0
    return r


def order_holds(
    key: dict[str, dict], A: dict[str, dict], n: int, draws: int = 2000, seed: int = 0
) -> dict:
    """Chance that n tasks rank each neighbouring pair of test-takers as the full set does."""
    rng = np.random.default_rng(seed)
    V = {k: values(key, a) for k, a in A.items()}
    names = sorted(V, key=lambda k: V[k].sum())
    M = np.array([V[k] for k in names])
    s = M[:, rng.integers(0, M.shape[1], (draws, n))].sum(2)
    return {
        f"{a} < {b}": round(float((s[i] < s[i + 1]).mean()), 3)
        for i, (a, b) in enumerate(zip(names[:-1], names[1:], strict=True))
    }


def tasks_needed(gap: float, disagree: float, sure: float = 0.95) -> int:
    """Tasks for the right order of two test-takers whose per-task value differs by gap on average
    and at all in a share `disagree` of the tasks."""
    return int(np.ceil(norm.ppf(sure) ** 2 * (disagree - gap**2) / gap**2))
