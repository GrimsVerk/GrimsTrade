# Card eng-divwire-1: the distribution check in the daily run, and a correction path for the record

Engineering lane (live daily runner; agents decide, owner rule 2026-12-07). No research test, no
try logged. Written before the runner code changes.

## 1. The distribution check in the daily run

- `scripts/check-distributions.py` (#368, #377, #384) moves into `grimstrade.divcheck`; the script
  stays as its command line, unchanged in use and exit codes (0 ok, 1 missing, 2 read error,
  3 needs a look).
- The daily run calls it once, after this run's distributions (and corrections, below) are
  stored, on the record it is writing. Output: one line per finding in the run's log:
  - `WARNING distribution check: ...` for every MISSING month, every off-window month and every
    ticker that stores at least 4 distributions but could not be checked; also when the check
    itself raises (the equivalent of exit 2);
  - `NOTE distribution check: ...` for a young ticker (fewer than 4 stored distributions: exit 3
    for "too little history" only);
  - `distribution check: ok (...)` otherwise.
  On GitHub Actions each WARNING is also printed as a `::warning::` annotation, so it shows on
  the run's page without opening the log.
- Never a hard stop: no exit code of the check changes the run's exit code, adds a problem line
  or skips anything. A failure inside the check is caught.

## 2. A correction path for `data/dividends.csv`

No documented path exists today (grep of the runner and docs for "correction", "amend",
"dividends.csv": none). The record (`paper-trail`) is written only by the runner, so:

- `corrections/dividends.csv` on `main` (reviewed in a PR like any code): one row per
  distribution the source never gave, with `symbol,ex_date,amount,pay_date,source,accessed,reason`
  (the issuer's URL and the date it was read).
- Each daily run, after the source's distributions: a correction whose `(symbol, ex_date)` has no
  line in `ledger/corrections.jsonl` yet is applied once. Stored if `data/dividends.csv` lacks
  that day and the row passes the same checks as a fetched one (`dividend_problem`: a stored
  session on and before it, at most 10% of the previous close); not stored if a row for the day
  already exists (the record is append-only; never rewritten) or it fails a check (also a
  problem line). Waits, with no note, while its ex-date is after the newest stored bar.
  Either way one dated line goes into `ledger/corrections.jsonl` (time of the run, the row, its
  source, and what happened), which is append-only and checked like the other ledger files.
- A malformed corrections file is a problem line; the run goes on.
- Planned first use: TLT 2026-12-01, 0.325283 per share (issuer's TLT page; pay date 2026-12-04).
  Review note (2026-12-08, lead's call): the PR ships with **no data row**. No allowed source for
  the TLT figure exists yet (`docs/DECISIONS.md`, 2026-12-07 dividend corrections); once it is
  confirmed (next-steps fetch list item 9) the row lands in its own small PR. Until then the
  daily check warns that TLT 2026-12 is MISSING, and no book changes.

## Checks before the PR is ready

- Tests with fixture records: the check's WARNING/NOTE/ok lines; the run continues and its exit
  code is unchanged on every check outcome; a correction stored once with its note; already
  stored; before/after the bars; refused by `dividend_problem`; malformed file; append-only.
- The documented daily dry run on a local copy of `paper-trail` (never pushed), with every
  network request refused (lanes make no Yahoo request): the TLT row and its note appear, and
  the change in each book's equity and score is quantified against the same dry run without the
  correction.
- Full suite, ruff, ruff format, mypy. Counts unchanged.
