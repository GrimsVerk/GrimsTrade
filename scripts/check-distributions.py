"""Offline check for ETF distributions the record should hold by now but does not (eng-divcheck-1).

The daily runner stores what its source answers (`data/dividends.csv`); nothing notices when the
answer simply lacks a distribution (TLT's 2026-12-01 ex-date, yahoo-alt-1). This script learns
each ticker's cadence from its own stored history and flags every expected ex-date window that
has passed, plus a grace period, with no stored row. It reads only local files or a local git
ref: no network, and it is not wired into the runner, the workflows or the scoreboard.

How it learns, per ETF (crypto pays nothing and is skipped):
- cadence: the median gap between stored ex-dates, matched to monthly, quarterly, semiannual or
  annual, and only if at least 2/3 of the gaps lie within half to one and a half periods, and
  (beyond monthly) at least 3/4 of the paying months share one phase (e.g. Mar/Jun/Sep/Dec);
- expected months: the months of that phase, minus any the record shows skipped in every one of
  at least two fully stored years (TLT pays no January distribution);
- the window: the session of the month (1 = first stored bar of the month) of each fully stored
  paying month's regular distribution, lowest to highest, from at least 3 such months. A month's
  regular one is its distribution nearest the median session of the months' first distributions;
  a month whose nearest one is still more than 5 sessions off that median (it holds only an
  extra, its regular row being absent) is left out of the window, and if more than a quarter of
  the months are left out the ticker counts as irregular.
Too few distributions, no clear cadence or a window wider than 5 sessions: the report says so and
checks nothing for that ticker. It never guesses one.

A month counts as checked once the record holds a bar in an earlier month (so its first session
is known). Only a distribution near the window counts as the month's regular one: in the same
calendar month and at most `TOLERANCE` (7) calendar days before the window's first session or
after its last. An extra outside that range (TLT's mid-December distribution, 17-18 days after
its session-1 window) does not hide an absent regular row (eng-divcheck-2). The month is MISSING
when no stored ex-date lies in that range and the record holds at least `grace` sessions after
the window's last session. The ticker's newest stored bar is "now".
Known limit: a distribution that slips into the next calendar month counts for that month only.

Run (the default ref is the local `origin/paper-trail`; fetch it first, this script does not):
  git fetch origin paper-trail
  uv run python -I scripts/check-distributions.py [--ref REF | --root DIR] [--grace N]
Exit 0: nothing missing; 1: at least one missing distribution; 2: the record could not be read.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from statistics import median

from grimstrade import data
from grimstrade.data import Dividend

REPO = Path(__file__).resolve().parents[1]
GRACE = 3  # sessions after the window's last session before a missing row is flagged
MIN_DIVIDENDS = 4  # fewer stored distributions: no cadence learned
MIN_WINDOWS = 3  # fully stored paying months needed to learn the window
MAX_SPREAD = 5  # sessions between the earliest and latest learned ex-date: wider is irregular
# Calendar days a stored ex-date may lie before the window's first session or after its last and
# still count as the month's regular distribution. The window is counted in stored sessions, so
# weekends and exchange holidays already shift with it; the slack covers what sessions do not: a
# missing stored bar, a regular row a few sessions off its usual slot (4 days late is noted as
# "late", not lost) and a holiday next to a weekend. One week, because a row a full week or more
# off its slot is not the regular one, and the extras the record holds lie well outside it
# (TLT's December extras, 2024-12-18 and 2025-12-19, are 17-18 days after its session-1 window).
TOLERANCE = 7
PERIODS = {1: "monthly", 3: "quarterly", 6: "semiannual", 12: "annual"}
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

Month = tuple[int, int]  # (year, month)


def _month(d: date) -> Month:
    return (d.year, d.month)


@dataclass
class Finding:
    month: Month
    status: str  # "present", "missing" or "pending"
    note: str = ""


@dataclass
class TickerReport:
    symbol: str
    learned: bool
    summary: str
    findings: list[Finding] = field(default_factory=list)

    @property
    def missing(self) -> list[Finding]:
        return [f for f in self.findings if f.status == "missing"]


@dataclass(frozen=True)
class Cadence:
    period: int  # months
    expected: frozenset[int]  # calendar months 1-12
    skipped: dict[int, int]  # month -> fully stored years without a distribution
    lo: int  # window: first and last session of the month, 1-based
    hi: int
    seen: dict[Month, int]  # fully stored paying month -> session of its first distribution


def _by_month(sessions: Sequence[date]) -> dict[Month, list[date]]:
    out: dict[Month, list[date]] = {}
    for d in sessions:
        out.setdefault(_month(d), []).append(d)
    return out


def _session_of_month(month_sessions: Sequence[date], d: date) -> int:
    return max(1, sum(1 for s in month_sessions if s <= d))


def learn(sessions: Sequence[date], divs: Sequence[Dividend]) -> Cadence | str:
    """The ticker's cadence, or why none can be learned."""
    if len(divs) < MIN_DIVIDENDS:
        return f"only {len(divs)} distribution(s) stored: too little history, not checked"
    dates = sorted(d.ex_date for d in divs)
    gaps = [(b - a).days for a, b in zip(dates, dates[1:], strict=False)]
    mid = median(gaps)
    period = min(PERIODS, key=lambda p: abs(mid / (p * 30.44) - 1))
    nominal = period * 30.44
    near = sum(1 for g in gaps if 0.5 * nominal <= g <= 1.5 * nominal) / len(gaps)
    if abs(mid / nominal - 1) > 0.25 or near < 2 / 3:
        return f"irregular ex-dates (median gap {mid:.0f} days, no clear cadence): not checked"
    paying = sorted({_month(d) for d in dates})
    phases = Counter((m - 1) % period for _, m in paying)
    phase, count = phases.most_common(1)[0]
    if count / len(paying) < 0.75:
        return f"irregular ex-dates ({PERIODS[period]} gaps but no fixed months): not checked"
    candidates = [m for m in range(1, 13) if (m - 1) % period == phase]

    months = _by_month(sessions)
    order = sorted(months)
    complete = set(order[1:-1])  # a bar in an earlier and in a later month: fully stored
    with_div = {_month(d) for d in dates}
    skipped: dict[int, int] = {}
    for c in candidates:
        covered = [m for m in complete if m[1] == c]
        if len(covered) >= 2 and not any(m in with_div for m in covered):
            skipped[c] = len(covered)
    expected = frozenset(c for c in candidates if c not in skipped)
    if not expected:
        return "no month with a distribution in every stored year: not checked"

    # Each fully stored paying month's sessions with a distribution; its regular one is the one
    # nearest the median of the months' first distributions, so a second (extra) distribution in
    # the month does not move the window, and a month holding only an extra is left out.
    in_month: dict[Month, list[int]] = {}
    for d in dates:
        m = _month(d)
        if m in complete and m[1] in expected:
            in_month.setdefault(m, []).append(_session_of_month(months[m], d))
    if len(in_month) < MIN_WINDOWS:
        return f"only {len(in_month)} fully stored paying month(s): window not learned, not checked"
    mid_session = median(v[0] for v in in_month.values())
    nearest = {m: min(v, key=lambda i: abs(i - mid_session)) for m, v in in_month.items()}
    seen = {m: i for m, i in nearest.items() if abs(i - mid_session) <= MAX_SPREAD}
    if len(seen) < 0.75 * len(nearest):
        return (
            f"irregular timing ({len(nearest) - len(seen)} of {len(nearest)} months have no "
            f"distribution near session {mid_session:g}): not checked"
        )
    idx = list(seen.values())
    if len(idx) < MIN_WINDOWS:
        return f"only {len(idx)} fully stored paying month(s): window not learned, not checked"
    lo, hi = min(idx), max(idx)
    if hi - lo > MAX_SPREAD:
        return f"irregular timing (ex-dates on session {lo} to {hi} of the month): not checked"
    return Cadence(period, expected, skipped, lo, hi, seen)


def _weekdays_after(d: date, n: int) -> date:
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def _session_date(month_sessions: Sequence[date], k: int) -> date:
    """The date of session `k` (1-based) of a month, counted on in weekdays past its newest
    stored bar when the month is not stored that far yet."""
    if k <= len(month_sessions):
        return month_sessions[k - 1]
    return _weekdays_after(month_sessions[-1], k - len(month_sessions))


def regular(
    month_sessions: Sequence[date], divs: Sequence[Dividend], lo: int, hi: int
) -> list[Dividend]:
    """The month's stored distributions that can be its regular one: in its calendar month and
    at most `TOLERANCE` calendar days off the window (sessions `lo` to `hi`), nearest first."""
    start = _session_date(month_sessions, lo) - timedelta(days=TOLERANCE)
    end = _session_date(month_sessions, hi) + timedelta(days=TOLERANCE)
    m = _month(month_sessions[0])
    near = [d for d in divs if _month(d.ex_date) == m and start <= d.ex_date <= end]
    mid = (lo + hi) / 2
    return sorted(near, key=lambda d: abs(_session_of_month(month_sessions, d.ex_date) - mid))


def check(
    symbol: str, sessions: Sequence[date], divs: Sequence[Dividend], grace: int = GRACE
) -> TickerReport:
    """Every checked month of `symbol` with an expected distribution: present, missing or not due
    yet. `sessions` are the stored bar dates, `divs` the stored distributions."""
    sessions = sorted(sessions)
    divs = sorted(divs, key=lambda d: d.ex_date)
    if not sessions:
        return TickerReport(symbol, False, "no stored bars: not checked")
    if not divs:
        return TickerReport(symbol, False, "no distribution stored: nothing expected, not checked")
    cad = learn(sessions, divs)
    if isinstance(cad, str):
        return TickerReport(symbol, False, cad)

    months = _by_month(sessions)
    order = sorted(months)
    pos = {d: i for i, d in enumerate(sessions)}
    last = len(sessions) - 1
    findings = []
    for m in order[1:]:  # the first stored month may start mid-month
        if m[1] not in cad.expected:
            continue
        ms = months[m]
        in_month = [d for d in divs if _month(d.ex_date) == m]
        found = regular(ms, in_month, cad.lo, cad.hi)
        extra = [d for d in in_month if d not in found]
        window = ms[cad.lo - 1 : cad.hi]
        when = f"session {cad.lo}" if cad.lo == cad.hi else f"sessions {cad.lo}-{cad.hi}"
        span = ""
        if window:
            span = str(window[0]) if len(window) == 1 else f"{window[0]} to {window[-1]}"
        deadline = pos[ms[0]] + cad.hi - 1 + grace
        if found:
            # Late or early against the window learned from the other months, so that an odd
            # month does not widen its own yardstick; one session of slack for holidays.
            i = _session_of_month(ms, found[0].ex_date)
            others = [v for k, v in cad.seen.items() if k != m] or [cad.lo, cad.hi]
            lo, hi = min(others), max(others)
            usual = f"session {lo}" if lo == hi else f"sessions {lo}-{hi}"
            note = ""
            if i > hi + 1:
                note = f"late: {found[0].ex_date} is session {i}, other months {usual}"
            elif i < lo - 1:
                note = f"early: {found[0].ex_date} is session {i}, other months {usual}"
            findings.append(Finding(m, "present", note))
        elif deadline <= last:
            exp = f"expected on {when}" + (f" ({span})" if span else "")
            outside = ""
            if extra:
                listed = ", ".join(str(d.ex_date) for d in extra)
                outside = f" within {TOLERANCE} days (outside it, not counted: {listed})"
            findings.append(
                Finding(
                    m,
                    "missing",
                    f"{exp}; grace of {grace} sessions ended {sessions[deadline]}, newest bar "
                    f"{sessions[-1]}; no stored row{outside}",
                )
            )
        else:
            due = _weekdays_after(sessions[-1], deadline - last)
            findings.append(
                Finding(
                    m,
                    "pending",
                    f"expected on {when}; flagged if still absent at ~{due} (weekday count)",
                )
            )
    return TickerReport(symbol, True, _describe(cad, findings), findings)


def _describe(cad: Cadence, findings: Sequence[Finding]) -> str:
    if cad.period == 1:
        months = f"{len(cad.expected)} of 12 months"
    else:
        months = " ".join(MONTH_NAMES[m - 1] for m in sorted(cad.expected))
    skips = "".join(
        f"; none learned for {MONTH_NAMES[m - 1]} (0 of {n} stored years)"
        for m, n in sorted(cad.skipped.items())
    )
    when = f"session {cad.lo}" if cad.lo == cad.hi else f"sessions {cad.lo}-{cad.hi}"
    counts = Counter(f.status for f in findings)
    tally = ", ".join(f"{counts[s]} {s}" for s in ("present", "missing", "pending") if counts[s])
    return f"{PERIODS[cad.period]} ({months}{skips}), ex-date on {when} of the month; {tally}"


def report(reports: Sequence[TickerReport], source: str, grace: int) -> str:
    lines = [
        f"Distribution check of {source} (grace {grace} sessions; 'now' is each ticker's newest "
        "stored bar; no network)",
        "",
    ]
    for r in reports:
        lines.append(f"{r.symbol:<4} {r.summary}")
        for f in r.findings:
            if f.status != "present" or f.note:
                tag = f.status.upper() if f.status == "missing" else f.status
                lines.append(f"     {tag} {f.month[0]}-{f.month[1]:02d}: {f.note}")
    missing = [f"{r.symbol} {f.month[0]}-{f.month[1]:02d}" for r in reports for f in r.missing]
    unchecked = [r.symbol for r in reports if not r.learned]
    lines.append("")
    if missing:
        lines.append(f"Result: {len(missing)} missing distribution(s): {', '.join(missing)}.")
    else:
        lines.append("Result: no missing distribution.")
    if unchecked:
        lines.append(f"Not checked (see above): {', '.join(unchecked)}.")
    return "\n".join(lines)


def check_root(root: Path, grace: int = GRACE) -> list[TickerReport]:
    divs = data.load_dividends(root)
    symbols = [s for s, c in data.UNIVERSE.items() if c == data.ETF]
    return [check(s, [b.date for b in data.load(root, s)], divs.get(s, []), grace) for s in symbols]


def export_ref(ref: str, dest: Path) -> None:
    """Copy the record's dividend and ETF bar files at local git `ref` into `dest`."""
    paths = [data.DIVIDENDS] + [
        data.bars_path(Path(), s) for s, c in data.UNIVERSE.items() if c == data.ETF
    ]
    for p in paths:
        out = subprocess.run(
            ["git", "-C", str(REPO), "show", f"{ref}:{p.as_posix()}"],
            capture_output=True,
            text=True,
        )
        if out.returncode != 0:
            if p == data.DIVIDENDS:
                raise ValueError(f"git show {ref}:{p.as_posix()}: {out.stderr.strip()}")
            continue
        (dest / p).parent.mkdir(parents=True, exist_ok=True)
        (dest / p).write_text(out.stdout)


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0] if __doc__ else None)
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--ref", default="origin/paper-trail", help="local git ref of the record")
    src.add_argument("--root", type=Path, help="a data root (data/dividends.csv, data/bars/)")
    ap.add_argument("--grace", type=int, default=GRACE, help="sessions after the window")
    args = ap.parse_args(argv)
    try:
        if args.root is not None:
            reports = check_root(args.root, args.grace)
            source = str(args.root)
        else:
            with tempfile.TemporaryDirectory() as tmp:
                export_ref(args.ref, Path(tmp))
                reports = check_root(Path(tmp), args.grace)
            source = f"{args.ref} ({data.DIVIDENDS.as_posix()}, data/bars/)"
    except (OSError, ValueError) as e:
        print(f"cannot read the record: {e}", file=sys.stderr)
        return 2
    print(report(reports, source, args.grace))
    return 1 if any(r.missing for r in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
