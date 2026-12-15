# openhost-errors-1: open hosts' errors are described, not quoted (2026-12-15)

Verdict: every path in the daily runner that quoted an open host's own text into the public log
or problem lines (an error field, a cell that is not a number or a date, an HTTP reason phrase,
a zip member's name) now describes it by kind, size or status instead. Parsed values, which
answers raise and the exception types are unchanged. A dry run of main against this branch
differs only in those lines.

Engineering note, not a try: no test of a strategy, no gate, no card. Runner change, prepared
only: the lead merges it in a runner slot (after #538 and #552), after a fresh review (runner
merge rule).

## 1. Why

log-guard-1 (#522) made the bill-rate parsers describe an unreadable answer instead of quoting
it, and left one follow-up (its section 5): "quote only status codes for open hosts' error text
too". The fresh review of #522 (item 4) listed the paths left. The Actions log, the problem
lines (`ledger/problems.jsonl`) and the scoreboard's problem summary are public; an open
host's answer could carry any text, a private source's name included (owner data rule 3). The
risk is small (only an open host could write such a name there), but the fix is cheap and
uniform.

## 2. What changed

Two helpers in `src/grimstrade/sources.py`, used by the parsers:

- `shown(value)`: an answer's value in our own words, e.g. "a text of 28 characters", "a list
  of 1 item", "an object with 2 keys". Never its text.
- `read(value, convert, what)`: `convert(value)`; a ValueError (Python's own message quotes the
  cell: `could not convert string to float: '...'`, `time data '...' does not match`,
  `Invalid isoformat string: '...'`) is raised again as a ValueError reading
  "`what` could not be read (`shown(value)`; its text not shown)", without the chained original
  (a traceback would print it). A TypeError (it names types only) passes unchanged.

| Path (review item 4) | Before | Now |
|---|---|---|
| `sources.kraken` error field | `kraken error: [<the answer's messages>]` | `kraken error (a list of 1 item; its text not shown)` |
| `sources.yahoo`, `sources.yahoo_dividends` chart error | `yahoo error: {<code>, <description>}` | `yahoo error (an object with 2 keys; its text not shown)` |
| dividend amount | `{e['amount']!r}` (the cell) | a cell that is not a number: described; a number that is not a positive amount: the parsed number (a number carries no text) |
| `float()` of exchange and chart cells (`kraken`, `coinbase`, `yahoo` price and volume) | Python's message quoting the cell | `read`: described |
| `rates.parse_treasury` rate and date cells (`float`, `strptime`) | quoted | `read`: described |
| `rates.parse_h15` `OBS_VALUE`, `TIME_PERIOD` | quoted | `read`: described |
| `rates.parse_h15` member names (no `*_data.xml`; no series in it) | the zip's name list; the data file's name | "its member list: a list of N items"; "the zip's data file" |
| `rates.parse_h15` damaged member (found while testing) | `BadZipFile: Bad CRC-32 for file '<member>'` | `BadZipFile: h15: the zip's data file is damaged (<rates.answer>)` |
| `intraday` cells (`_bar`, `kraken_funding` incl. its time, `kraken_open_interest`) behind `error: {e!r}` | quoted | `read`: described |
| `sources.http_get`: `HTTPError` reason phrase | the server's words (`HTTP Error 503: <phrase>`) | the standard phrase for the code from Python's `HTTPStatus` (`HTTP Error 503: Service Unavailable`); unknown code: "a status without a standard phrase; its text not shown"; a redirect loop keeps urllib's own sentence |
| `sources.http_get`: `BadStatusLine`, `UnknownProtocol` (found while testing; their text is the server's status line) | quoted | "a status line of N characters; its text not shown" |

The `HTTPError` (and the two `http.client` errors) are changed in place and raised again: same
object, same type, same `code`; only the text differs. `RemoteDisconnected` (urllib's own fixed
words) is left alone. The private feed's path (`marketdata._get`, `_plain`) already showed the
status code only and is unchanged.

Not changed, and why: `URLError` texts (the kernel's or the TLS library's words; a certificate
error names the host asked for, log-guard-1 section 2), `JSONDecodeError` (position only),
`IncompleteRead` (byte counts), TypeErrors (type names), a timestamp out of range (a number).
Research scripts under `research/lib/` are not the runner.

Behaviour kept: evaluation order is as before (in `out[day] = rate` Python evaluates the rate
first; the new code reads the rate first too), so the same answers raise, with the same types;
good answers give the same values (existing tests in `test_billrate`, `test_fedh15`,
`test_intraday`, `test_runner_faults` and the new good-answer checks).

## 3. Tests

- `tests/test_openhost_errors.py` (new, made-up inputs, no registry: runs on CI): each changed
  path with a planted text that must not appear in the error's `str` or `repr`, the exception
  type, and the values of a good answer; `fetch_from`'s stderr; the intraday step's report; the
  HTTP cases through the real `http_get` (urlopen replaced). 13 tests. On main's `src/` 13 of 13
  fail (two of them only because the helpers are new); on this branch all pass.
- `tests/test_billrate.py` (review nit a): `b"<html>maintenance</html>"` gives "web page of 24
  bytes" and no "maintenance", for both bill-rate parsers, without the private registry.
- `tests/test_log_names.py`: a fifth public case, `json_errors`: every request answers one JSON
  body in the open hosts' error shapes (exchange `error` list, chart `error` object, `message`,
  funding and open-interest rows) whose fields and cells are the registry's private names. On
  main's `src/` it fails in public mode and in the intraday step (2 of 12); on this branch 12 of
  12 pass (registry present, no skip).

## 4. Dry run (main against this branch)

Local, offline (`unshare -rn`), clock 2026-12-15T10:00Z, a fresh clone of `paper-trail` at
8b86da90 for each run, one research checkout at main 3cdc0cc5, secrets unset, the same venv;
only `src/` differs (code at main 3cdc0cc5 and at this branch). The driver is slot-522-prep's
(`run_daily.main` as the job calls it), extended to run the intraday step after the daily step
and with two more answer modes. Each run: daily step exit 1 (sources failed, as expected), no
commit on the trail clone, nothing pushed, the same 4 modified and 1 new file.

| Mode | stdout (24 lines) | stderr (23 lines) | written files |
|---|---|---|---|
| refused (kernel refuses every request) | identical | identical but for the driver's code-path line | identical |
| block page (every request: a 136-byte HTML page) | identical | identical (the bill-rate lines are described on main since #522) | identical |
| JSON error answer (planted made-up text in every field and cell, through the real `http_get`) | 4 intraday lines differ (funding, open interest) | 16 lines differ (kraken, chart and dividend errors) | only `ledger/problems.jsonl`'s one entry and the scoreboard's problem line |
| HTTP 503 with a planted reason phrase (real `http_get`) | 10 intraday lines differ | 20 lines differ (every source, dividends, both bill-rate hosts) | only the same two problem texts |

Every differing line on main's side quotes the planted text; none on this branch's side does,
and the planted text appears in no output of this branch's runs. Example lines, main then branch:
`BTC: kraken failed: kraken error: ['PLANTED-TEXT from the answer']` /
`BTC: kraken failed: kraken error (a list of 1 item; its text not shown)`;
`SPY: yahoo failed: HTTP Error 503: PLANTED-TEXT from the answer` /
`SPY: yahoo failed: HTTP Error 503: Service Unavailable`;
`intraday funding/PF_XBTUSD: error: ValueError("Invalid isoformat string: 'PLANTED-TEXT ...'")` /
`intraday funding/PF_XBTUSD: error: ValueError('a funding time could not be read (a text of 28 characters; its text not shown)')`.

## 5. Left open

- Merge in a runner slot after a daily run, with a fresh review (runner merge rule); then check
  the next scheduled run and paper-trail's new rows.

## 6. Prep 2026-12-15 lead 4 (runner-prep-1): dry run on the current main

The branch merged `origin/main` 5eb2e15d (merge cf0cdbff, no conflict). Main's new `src/` since
section 4's 3cdc0cc5 is #538 register-redact-3 (`ledger.py`, `redactions.py`, `register.py`,
`run_daily.py`); no file this branch changes. A trial merge of this branch with #552's branch
(`data.py`, `gym.py`) is clean, so either order works.

Section 4's dry run again, same driver and modes, main 5eb2e15d against this branch cf0cdbff
(`src/` only differs), a fresh clone of `paper-trail` at a92e72ff (the 15 Dec run) per run,
clock 2026-12-16T10:00Z, offline, secrets unset. Every run: daily step exit 1 (sources failed),
no commit, the same 5 modified and 1 new file (`ledger/corrections.jsonl` and
`ledger/research_tries.jsonl` are new here: main's code applies #538's stage-3 migration, "77
keys replaced by opaque ids, 8 idea names", in both states alike).

| Mode | stdout (25 lines) | stderr (23 lines) | written files |
|---|---|---|---|
| refused | identical | identical but for the driver's code-path line | identical |
| block page | identical | identical but for the driver's code-path line | identical |
| JSON error answer, planted text | 4 intraday lines differ | 16 lines differ (+ the path line) | only `ledger/problems.jsonl` and the scoreboard's problem line |
| HTTP 503, planted reason phrase | 10 intraday lines differ | 20 lines differ (+ the path line) | only the same two |

The planted text is in 4 output files of each main run of the last two modes (stdout, stderr,
problems, scoreboard) and in no output of any branch run. Same result as section 4.

Checks on cf0cdbff (offline, one process, guard ran, not skipped): 3457 passed, 7 xfailed
(294.7 s); ruff, ruff format --check, mypy green.

Still needed at the slot: a fresh review, and this dry run again on the latest finished run
if main's `src/` has changed by then.
