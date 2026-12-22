"""The exam's task format: what a test-taker sees, and how an answer is marked.

A task is a folder: `task.json` (question, options, rules, description of every table) and one CSV
file per table. Days are numbered from 1; no dates, names or sources are given. In memory it is
a `Task` with the same content.

Every task asks one thing: WHICH of the options is a real effect, or "none"? `claims` holds the
figure the claimant reports for each option (a t-value: average gain divided by its uncertainty).

Timing convention everywhere: a value in row t is known at the close of day t; a position taken then
earns the price change from day t to day t+1. `about` describes every table in plain words.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

NONE = "none"
Table = dict[str, np.ndarray]


@dataclass
class Task:
    id: str
    form: str
    title: str
    question: str
    options: list[str]
    rules: dict
    tables: dict[str, Table]
    about: dict[str, str]
    code: str = ""
    extra: dict = field(default_factory=dict)  # never written: used only while building

    def col(self, table: str, name: str) -> np.ndarray:
        return self.tables[table][name]

    def has(self, table: str, name: str | None = None) -> bool:
        return table in self.tables and (name is None or name in self.tables[table])


def save(t: Task, root: Path) -> None:
    d = root / t.id
    d.mkdir(parents=True, exist_ok=True)
    head = {
        "id": t.id,
        "form": t.form,
        "title": t.title,
        "question": t.question,
        "options": [*t.options, NONE],
        "rules": t.rules,
        "tables": {f"{k}.csv": t.about.get(k, "") for k in t.tables},
    }
    if t.code:
        head["code"] = t.code
    (d / "task.json").write_text(json.dumps(head, indent=1))
    for k, tab in t.tables.items():
        cols = [np.asarray(v) for v in tab.values()]
        lines = [",".join(tab)]
        lines += [
            ",".join(_s(v) for v in row) for row in zip(*[c.tolist() for c in cols], strict=True)
        ]
        (d / f"{k}.csv").write_text("\n".join(lines) + "\n")


def _s(v: object) -> str:
    if isinstance(v, float):
        return "" if v != v else f"{v:.6g}"
    return str(v)


def load(d: Path) -> Task:
    h = json.loads((d / "task.json").read_text())
    tabs = {}
    for f in h["tables"]:
        rows = [r.split(",") for r in (d / f).read_text().splitlines()]
        tabs[f[:-4]] = {c: _col([r[i] for r in rows[1:]]) for i, c in enumerate(rows[0])}
    return Task(
        h["id"],
        h["form"],
        h["title"],
        h["question"],
        h["options"][:-1],
        h["rules"],
        tabs,
        {k[:-4]: v for k, v in h["tables"].items()},
        h.get("code", ""),
    )


def _col(x: list[str]) -> np.ndarray:
    try:
        return np.array([float(v) if v else np.nan for v in x])
    except ValueError:
        return np.array(x)


def mark(truth: str, answer: str) -> dict:
    """found: named the real effect. false: claimed something that is not real."""
    a = str(answer).strip()
    return {
        "right": a == truth,
        "found": truth != NONE and a == truth,
        "false": a != NONE and a != truth,
    }


def exam_score(marks: list[dict], truths: list[str]) -> float:
    """100 = every real effect found and nothing false claimed. 0 = what always saying "none", or
    always naming an option as often right as wrong, earns: found minus false claims, per real
    effect in the exam."""
    real = sum(t != NONE for t in truths)
    return 100 * (sum(m["found"] for m in marks) - sum(m["false"] for m in marks)) / max(real, 1)
