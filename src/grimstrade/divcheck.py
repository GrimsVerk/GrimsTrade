"""Offline check for ETF distributions the record should hold by now but does not (eng-divcheck-1).

The daily runner stores what its source answers (`data/dividends.csv`); nothing noticed when the
answer simply lacked a distribution (TLT's 2026-12-01 ex-date, yahoo-alt-1). This check learns
each ticker's cadence from its own stored history and flags every expected ex-date window that
has passed, plus a grace period, with no stored row. It reads only local files or a local git
ref: no network. The daily run calls `run_lines` after storing the distributions and prints its
WARNING / NOTE lines in the run's log (eng-divwire-1); they never stop the run or change its exit
code. `scripts/check-distributions.py` is the command line (moved here from there so the runner
can import it).

How it learns, per ETF (crypto pays nothing and is skipped):
- cadence: the median gap between the first stored ex-dates of the paying months (one per month,
  so extras do not shorten it), matched to monthly, quarterly, semiannual or annual, and only if
  at least 2/3 of the gaps lie within half to one and a half periods, and (beyond monthly) at
  least 3/4 of the paying months share one phase (e.g. Mar/Jun/Sep/Dec);
- expected months: the months of that phase, minus any the record shows skipped in every one of
  at least two fully stored years (TLT pays no January distribution);
- the window (eng-divcheck-3): learned only from fully stored expected months that hold exactly
  one distribution (a month with two holds an extra, and which one is regular is unclear), from
  at least 3 such months. The window is the narrowest run of sessions of the month (1 = first
  stored bar of the month) that holds at least 4/5 of those months' ex-dates. So up to one month
  in five (a late regular row, or an extra whose month lacks its regular row) is left out and
  cannot widen the window for every other month, as the old lowest-to-highest window let it do.
  Four or fewer such months: nothing is left out. A run wider than 5 sessions is irregular.
- a moved pay date: if, from some month on, at least 3 months fit a window of their own, the
  first of them lies in it, the (at least 3) earlier months fit a window of their own too, and
  at least 3/4 of them lie more than one session outside the new one, the fund changed its
  calendar there. The window is then learned from
  that month on (the earliest such month, so as much recent history as fits), the summary says
  so, and earlier months are checked against the window learned from them (so a move read from
  noise, e.g. an "nth weekday" calendar drifting across sessions, cannot hide an earlier gap).
  Until 3 months on the new calendar are fully stored, its months are flagged MISSING (their rows
  lie off the old window): a person should look.
Too few distributions, no clear cadence or an irregular window: the report says so and checks
nothing for that ticker. It never guesses one. A ticker that stores distributions but is not
checked is listed under "Needs a look" (exit 3): a later gap there would go unflagged.

A month counts as checked once the record holds a bar in an earlier month (so its first session
is known). Only a distribution near the window counts as the month's regular one: in the same
calendar month and at most `TOLERANCE` (7) calendar days before the window's first session or
after its last. An extra outside that range (TLT's mid-December distribution, 17-18 days after
its session-1 window) does not hide an absent regular row (eng-divcheck-2). An extra within that
range cannot be told from a late regular row: the month counts as present, but a counted row more
than one session off the window is noted "late" or "early" and listed under "Needs a look"
(exit 3). The month is MISSING when no stored ex-date lies in that range and the record holds at
least `grace` sessions after the window's last session. The ticker's newest stored bar is "now".
Known limit: a distribution that slips into the next calendar month counts for that month only.

Run by hand (the default ref is the local `origin/paper-trail`; fetch it first, this does not):
  git fetch origin paper-trail
  uv run python -I scripts/check-distributions.py [--ref REF | --root DIR] [--grace N]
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
from fractions import Fraction
from math import ceil
from pathlib import Path
from statistics import median

from grimstrade import data
from grimstrade.data import Dividend

REPO = Path(__file__).resolve().parents[2]  # the checkout (src/grimstrade/divcheck.py)
EXIT_CODES = """\
exit codes:
  0  nothing missing, and every ticker that stores distributions was checked
  1  at least one missing distribution (MISSING lines; may also list "Needs a look" items)
  2  the record could not be read
  3  nothing missing, but something needs a look: a ticker that stores distributions could not
     be checked (too little history, irregular cadence or timing), or a month was counted on a
     row more than one session off the learned window (a late or early regular row, or an
     extra standing in for an absent regular row)"""
GRACE = 3  # sessions after the window's last session before a missing row is flagged
MIN_DIVIDENDS = 4  # fewer stored distributions: no cadence learned
MIN_WINDOWS = 3  # fully stored single-distribution months needed to learn the window
MAX_SPREAD = 5  # sessions from the window's first to its last: wider is irregular
# Share of the learning months the window must hold. 4/5 leaves out at most one month in five
# (an odd late row, or an extra-only month near the window) and none of four or fewer; a larger
# share would let a single odd month among five widen the window again, a smaller one would cut
# more of the natural spread of an "nth weekday" calendar. It does cut a little: SPY's ex-dates
# fall on sessions 13-15 and its one session-13 month is left out (window 14-15); the late/early
# note's one session of slack and the unchanged last session (grace counts from it) make that
# harmless.
KEEP = Fraction(4, 5)
MOVED_OUT = Fraction(3, 4)  # share of the months before a move that must lie off its window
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
    pays: bool = True  # stores at least one distribution

    @property
    def missing(self) -> list[Finding]:
        return [f for f in self.findings if f.status == "missing"]

    @property
    def off_window(self) -> list[Finding]:
        """Months counted on a row more than one session off the learned window."""
        return [f for f in self.findings if f.status == "present" and f.note]

    @property
    def needs_look(self) -> list[str]:
        """Items a person should look at although nothing is missing (exit 3)."""
        if not self.learned:
            return [f"{self.symbol} (stores distributions, not checked)"] if self.pays else []
        return [
            f"{self.symbol} {f.month[0]}-{f.month[1]:02d} ({f.note.split(':')[0]} row counted)"
            for f in self.off_window
        ]


@dataclass(frozen=True)
class Cadence:
    period: int  # months
    expected: frozenset[int]  # calendar months 1-12
    skipped: dict[int, int]  # month -> fully stored years without a distribution
    lo: int  # window: first and last session of the month, 1-based
    hi: int
    learned_from: int  # fully stored single-distribution months the window was learned from
    since: Month | None = None  # first month of a moved calendar
    before: tuple[int, int] | None = None  # the window before the move, for months before `since`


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
    firsts = sorted({_month(d): d for d in reversed(dates)}.values())  # one per paying month
    gaps = [(b - a).days for a, b in zip(firsts, firsts[1:], strict=False)]
    if not gaps:
        return "all stored distributions in one month: too little history, not checked"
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

    # The window is learned from fully stored expected months with exactly one distribution, in
    # time order (a month with two holds an extra; which one is regular is unclear).
    in_month: dict[Month, list[date]] = {}
    for d in dates:
        m = _month(d)
        if m in complete and m[1] in expected:
            in_month.setdefault(m, []).append(d)
    single = [
        (m, _session_of_month(months[m], v[0])) for m, v in sorted(in_month.items()) if len(v) == 1
    ]
    if len(single) < MIN_WINDOWS:
        return (
            f"only {len(single)} fully stored paying month(s) with a single distribution: "
            "window not learned, not checked"
        )
    k = _move(single)
    lo, hi = _core([i for _, i in single[k:]])
    if hi - lo > MAX_SPREAD:
        return (
            f"irregular timing (4/5 of {len(single)} months' ex-dates span sessions {lo} to "
            f"{hi} of the month, no later run of 3 or more months fits a window): not checked"
        )
    if k == 0:
        return Cadence(period, expected, skipped, lo, hi, len(single))
    before = _core([i for _, i in single[:k]])
    return Cadence(period, expected, skipped, lo, hi, len(single) - k, single[k][0], before)


def _core(idx: Sequence[int]) -> tuple[int, int]:
    """The narrowest run of sessions `lo`-`hi` that holds at least `KEEP` of `idx` (ties: the run
    holding more of them, then the earlier one)."""
    vals = sorted(idx)
    need = ceil(KEEP * len(vals))
    runs = [
        (vals[j + need - 1] - vals[j], -sum(vals[j] <= v <= vals[j + need - 1] for v in vals), j)
        for j in range(len(vals) - need + 1)
    ]
    j = min(runs)[2]
    return vals[j], vals[j + need - 1]


def _move(single: Sequence[tuple[Month, int]]) -> int:
    """Index of the first month on a moved calendar, or 0. A move at `k`: the months from `k` on
    (at least `MIN_WINDOWS`) fit a window no wider than `MAX_SPREAD`, month `k` lies in it, the
    (at least `MIN_WINDOWS`) earlier months fit one too (they are checked against it), and at
    least `MOVED_OUT` of them lie more than one session outside the new one. The earliest such
    `k` keeps the most recent history."""
    idx = [i for _, i in single]
    for k in range(MIN_WINDOWS, len(idx) - MIN_WINDOWS + 1):
        lo, hi = _core(idx[k:])
        if hi - lo > MAX_SPREAD or not lo <= idx[k] <= hi:
            continue
        olo, ohi = _core(idx[:k])
        if ohi - olo > MAX_SPREAD:
            continue
        outside = sum(1 for i in idx[:k] if i < lo - 1 or i > hi + 1)
        if outside >= MOVED_OUT * k:
            return k
    return 0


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
        return TickerReport(symbol, False, "no stored bars: not checked", pays=bool(divs))
    if not divs:
        return TickerReport(
            symbol, False, "no distribution stored: nothing expected, not checked", pays=False
        )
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
        # Months before a moved calendar are checked against the window they were paid on, so a
        # move read from noise can never hide a gap (eng-divcheck-3 review).
        old = cad.since is not None and cad.before is not None and m < cad.since
        lo, hi = cad.before if old and cad.before is not None else (cad.lo, cad.hi)
        ms = months[m]
        in_month = [d for d in divs if _month(d.ex_date) == m]
        found = regular(ms, in_month, lo, hi)
        extra = [d for d in in_month if d not in found]
        window = ms[lo - 1 : hi]
        when = f"session {lo}" if lo == hi else f"sessions {lo}-{hi}"
        when += " (before the move)" if old else ""
        span = ""
        if window:
            span = str(window[0]) if len(window) == 1 else f"{window[0]} to {window[-1]}"
        deadline = pos[ms[0]] + hi - 1 + grace
        if found:
            # Late or early against the learned window (an odd month does not widen it, see
            # `_core`), with one session of slack for holidays. Such a row may be a late regular
            # one or an extra standing in for an absent regular row: listed under "Needs a look".
            i = _session_of_month(ms, found[0].ex_date)
            note = ""
            if i > hi + 1:
                note = f"late: {found[0].ex_date} is session {i}, learned window {when}"
            elif i < lo - 1:
                note = f"early: {found[0].ex_date} is session {i}, learned window {when}"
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
    moved = ""
    if cad.since is not None and cad.before is not None:
        lo, hi = cad.before
        old = f"session {lo}" if lo == hi else f"sessions {lo}-{hi}"
        moved = (
            f"; pay date moved: window learned from {cad.since[0]}-{cad.since[1]:02d} on "
            f"({cad.learned_from} months; {old} before, earlier months checked against it)"
        )
    return (
        f"{PERIODS[cad.period]} ({months}{skips}), ex-date on {when} of the month{moved}; {tally}"
    )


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
    look = [item for r in reports for item in r.needs_look]
    lines.append("")
    if missing:
        lines.append(f"Result: {len(missing)} missing distribution(s): {', '.join(missing)}.")
    else:
        lines.append("Result: no missing distribution.")
    if look:
        lines.append(f"Needs a look: {len(look)} item(s): {'; '.join(look)}.")
    if unchecked:
        lines.append(f"Not checked (see above): {', '.join(unchecked)}.")
    return "\n".join(lines)


WARNING = "WARNING distribution check:"
NOTE = "NOTE distribution check:"


def run_lines(root: Path, grace: int = GRACE) -> list[str]:
    """The daily run's lines for the record under `root` (eng-divwire-1): a WARNING per missing
    month, per month counted on an off-window row and per paying ticker with at least
    `MIN_DIVIDENDS` stored distributions that could not be checked; a NOTE per young ticker
    (fewer stored: exit 3 for too little history is expected there, not a fault); a WARNING if
    the record cannot be read (exit 2); then one summary line with the exit code the command
    line would give. Never raises: nothing here may stop the run."""
    try:
        stored = data.load_dividends(root)
        reports = check_root(root, grace)
    except Exception as e:  # noqa: BLE001 - the check must never stop the run
        return [f"{WARNING} could not read the record ({e!r}); not checked", "distribution "
                "check: exit 2 (could not read the record)"]  # fmt: skip
    lines = []
    for r in reports:
        for f in r.missing:
            lines.append(f"{WARNING} {r.symbol} {f.month[0]}-{f.month[1]:02d} MISSING: {f.note}")
        for f in r.off_window:
            lines.append(f"{WARNING} {r.symbol} {f.month[0]}-{f.month[1]:02d} {f.note}")
        if not r.learned and r.pays:
            n = len(stored.get(r.symbol, []))
            if n < MIN_DIVIDENDS:
                lines.append(
                    f"{NOTE} {r.symbol} stores {n} distribution(s), fewer than {MIN_DIVIDENDS}: "
                    "too little history to check yet"
                )
            else:
                lines.append(f"{WARNING} {r.symbol} not checked: {r.summary}")
    warnings = sum(line.startswith(WARNING) for line in lines)
    notes = len(lines) - warnings
    checked = sum(r.learned for r in reports)
    pending = sum(f.status == "pending" for r in reports for f in r.findings)
    lines.append(
        f"distribution check: exit {exit_code(reports)}; {warnings} warning(s), {notes} note(s); "
        f"{checked} ticker(s) checked, {pending} month(s) not due yet"
    )
    return lines


def exit_code(reports: Sequence[TickerReport]) -> int:
    """1 if anything is missing, else 3 if anything needs a look, else 0 (see `EXIT_CODES`)."""
    if any(r.missing for r in reports):
        return 1
    return 3 if any(r.needs_look for r in reports) else 0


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
    ap = argparse.ArgumentParser(
        description=__doc__,
        epilog=EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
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
    return exit_code(reports)


if __name__ == "__main__":
    sys.exit(main())
