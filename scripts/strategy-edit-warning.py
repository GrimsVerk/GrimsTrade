"""Warn (never fail) when a pull request touches code behind the daily fingerprint.

`grimstrade.run_daily.fingerprint` hashes the whole source of a strategy's module plus
`grimstrade/signals.py`, comments and layout included, and writes the hash into every decision.
Any edit there, even a typo fix, starts a new fingerprint: the forward record shows a code
change under the same strategy name (Lane queue 5 (c)).

Reads the changed paths, NUL-separated (`git diff --name-only -z`), on stdin. Prints one GitHub
`::warning` per touched file and a short note, also appended to the job summary
(`$GITHUB_STEP_SUMMARY`) when that is set. Always exits 0.
Stdlib only: CI runs it with the runner's own python3, before any install.
"""

from __future__ import annotations

import os
import re
import sys

WATCHED = re.compile(r"src/grimstrade/(strategies/[A-Za-z0-9_./-]+|signals\.py)")
# Only plain path characters reach the workflow-command line, so a crafted file name cannot
# inject another `::command::`.
SAFE = re.compile(r"[A-Za-z0-9_./-]+")


UNUSUAL = (
    "::warning title=Strategy fingerprint changes::A strategy file with an unusual name changed "
    "(name not shown); any edit there changes the daily fingerprint."
)


def touched(paths: list[str]) -> list[str]:
    return sorted({p for p in paths if WATCHED.fullmatch(p) and SAFE.fullmatch(p)})


def unusual(paths: list[str]) -> bool:
    """A watched path whose name has characters other than plain path ones."""
    watched = re.compile(r"src/grimstrade/(strategies/.+|signals\.py)", re.DOTALL)
    return any(watched.fullmatch(p) and not SAFE.fullmatch(p) for p in paths)


def report(hits: list[str], odd: bool = False) -> list[str]:
    if not hits and not odd:
        return ["No strategy or signal file changed: daily fingerprints stay as they are."]
    if not hits:
        return [UNUSUAL]
    lines = [
        f"::warning file={p},title=Strategy fingerprint changes::Any edit to this file changes "
        "the daily fingerprint of the strategies it backs (run_daily.fingerprint hashes the "
        "whole file), so their forward record shows a code change from the next run on."
        for p in hits
    ]
    if odd:
        lines.append(UNUSUAL)
    lines.append(
        f"{len(hits)} file(s) behind the daily fingerprint changed: "
        + ", ".join(hits)
        + ". Merge only if the change is meant to show in the forward record."
    )
    return lines


def main() -> int:
    paths = [p for p in sys.stdin.read().split("\0") if p]
    lines = report(touched(paths), unusual(paths))
    print("\n".join(lines))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(lines[-1].split("::")[-1] + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
