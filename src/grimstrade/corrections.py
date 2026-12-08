"""Corrections to the record's data, reviewed on `main`, applied by the daily run (eng-divwire-1).

The record (`paper-trail`) is written only by the runner and is append-only. When a source never
gives a row the record needs (TLT's 2026-12-01 distribution: Yahoo's answer lacked it), the fix
is a row in `corrections/dividends.csv` in the code checkout, merged to `main` through a PR like
any code change, with the issuer's URL and the date it was read. The next daily run applies it
once:

- stored in `data/dividends.csv` if the record has no distribution for that symbol and day and
  the row passes the checks a fetched one must pass (`data.dividend_problem`: a stored session on
  and before the ex-date, at most `data.MAX_DIVIDEND` of the previous close);
- not stored if a row for that day exists already (the record is never rewritten: a correction
  can add a missing row, not change a stored one) or a check refuses it (also a problem line);
- waits, with nothing written, while its ex-date is after the newest stored bar or the symbol
  has no bars yet.

Each applied correction, stored or not, gets one dated line in `ledger/corrections.jsonl` (the
run's time, the row, its source and what happened); a correction with such a line is never
applied again. A malformed corrections file is a problem line; the run goes on without it.

How to add one: `docs/DECISIONS.md` (2026-12-07, dividend corrections).
"""

from __future__ import annotations

import csv
import math
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path
from typing import Any

from grimstrade import data, ledger

DIVIDENDS = Path("corrections/dividends.csv")  # in the code checkout (`--repo`), not the record
DIVIDEND_FIELDS = ["symbol", "ex_date", "amount", "pay_date", "source", "accessed", "reason"]
KIND = "dividend"


def load_dividends(repo: Path) -> list[dict[str, Any]]:
    """The dividend corrections in the code checkout `repo`, parsed. Raises ValueError on a file
    or row that is not well formed: wrong header, a field too few or too many, an unknown or
    crypto symbol, a date that is not ISO, an amount that is not a positive number, an empty
    source or access date, or a second row for one symbol and day."""
    path = repo / DIVIDENDS
    if not path.exists():
        return []
    out: list[dict[str, Any]] = []
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return []
        if list(reader.fieldnames) != DIVIDEND_FIELDS:
            header = reader.fieldnames
            raise ValueError(f"{DIVIDENDS}: the header is {header}, not {DIVIDEND_FIELDS}")
        for r in reader:
            where = f"{DIVIDENDS} line {reader.line_num}"
            if None in r or None in r.values():
                raise ValueError(f"{where}: not {len(DIVIDEND_FIELDS)} fields")
            sym = r["symbol"]
            if data.UNIVERSE.get(sym) != data.ETF:
                raise ValueError(f"{where}: {sym!r} is not an ETF of the universe")
            try:
                ex, pay = date.fromisoformat(r["ex_date"]), date.fromisoformat(r["pay_date"])
                accessed = date.fromisoformat(r["accessed"])
                amount = float(r["amount"])
            except ValueError as e:
                raise ValueError(f"{where}: {e}") from e
            if not (math.isfinite(amount) and amount > 0):
                raise ValueError(f"{where}: amount {r['amount']} is not a positive number")
            if not r["source"].strip():
                raise ValueError(f"{where}: no source")
            if any(o["symbol"] == sym and o["ex_date"] == ex for o in out):
                raise ValueError(f"{where}: a second correction for {sym} {ex}")
            out.append(
                {
                    "symbol": sym,
                    "ex_date": ex,
                    "amount": amount,
                    "pay_date": pay,
                    "source": r["source"].strip(),
                    "accessed": accessed,
                    "reason": r["reason"].strip(),
                }  # fmt: skip
            )
    return out


def apply_dividends(
    root: Path, repo: Path, now: datetime, say: Callable[[str], None] = print
) -> list[str]:
    """Apply the dividend corrections of `repo` not applied to the record `root` yet (see the
    module docstring). Returns problem lines (a malformed file, a refused correction)."""
    try:
        wanted = load_dividends(repo)
    except (OSError, ValueError) as e:
        return [f"corrections: {e}; none applied"]
    done = {(c.get("symbol"), c.get("ex_date")) for c in ledger.corrections(root)
            if c.get("kind") == KIND}  # fmt: skip
    problems = []
    for c in wanted:
        sym, ex = c["symbol"], c["ex_date"]
        if (sym, ex.isoformat()) in done:
            continue
        bars = data.load(root, sym)
        if not bars or ex > bars[-1].date:
            continue  # waits for its bar, like a fetched distribution
        stored = {d.ex_date: d for d in data.load_dividends(root).get(sym, [])}
        d = data.Dividend(ex, c["amount"])
        if ex in stored:
            outcome = f"not stored: a row for that day exists (amount {stored[ex].amount})"
        elif problem := data.dividend_problem(sym, d, bars):
            outcome = f"not stored: {problem}"
            problems.append(f"correction {sym} {ex}: {problem}")
        else:
            data.append_rows(
                root / data.DIVIDENDS, data.DIVIDEND_FIELDS, [[sym, ex.isoformat(), repr(d.amount)]]
            )
            outcome = "stored"
        ledger.record_correction(
            root,
            {
                "time": ledger.iso(now),
                "kind": KIND,
                "symbol": sym,
                "ex_date": ex.isoformat(),
                "amount": c["amount"],
                "pay_date": c["pay_date"].isoformat(),
                "source": c["source"],
                "accessed": c["accessed"].isoformat(),
                "reason": c["reason"],
                "file": DIVIDENDS.as_posix(),
                "outcome": outcome,
            },  # fmt: skip
        )
        say(f"{sym}: correction {ex} amount {c['amount']}: {outcome}")
    return problems
