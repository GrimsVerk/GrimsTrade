# log-guard-1: no private source name in the daily runner's output (2026-12-09)

Verdict: one live path still quoted an answer's text into the public log and problem lines (the
two bill-rate parsers, open hosts); it now describes the answer instead, and a new offline test
finds no private name or host in any output, public mode or private mode, once #502 is in.

Engineering note, not a try: no test of a strategy, no gate, no card. Private names stay out of
this file: sources are named by their registry id only (owner data rule 3).

## 1. What printed P9, and what stopped it

- **What printed it.** The fallback ETF price source (private id P9) was a function in
  `src/grimstrade/sources.py`, named after the source. `sources.fetch_from` prints every failed
  source as `{symbol}: {function name} failed: {error}` on stderr, and P9's parser raised
  `"<its name>: unexpected response {text[:80]!r}"` when the answer was not CSV. On runs with no
  new ETF bar due, P9 answered with a web page, so each ETF printed one line naming P9 twice and
  quoting the page's first 80 characters. Shape confirmed on the 2026-12-07 run's log: 4 lines
  matched the private registry's patterns, all of this kind (scanned locally, names masked).
- **What stopped it.** Commit d159d1b4 ("Runner: drop the ... fallback", 2026-12-07 21:02 UTC)
  removed the function and its entries from `SOURCES`; it reached main with #395
  (eng-runner-1, merged 2026-12-08 00:58 UTC), before the 2026-12-08 07:48 UTC run. That run's
  log (677 lines) matches none of the registry's 132 patterns (words, case words, patterns and
  the 4 URL hosts). Since 2026-12-08 the tree guard (`tests/test_no_downloaded_data.py`,
  `test_no_private_source_named`) keeps private names out of the code, so a source label or a
  code line in a traceback cannot carry one any more.
- Old logs (4, 6, 7 Dec) are untouched (owner's call).

## 2. Every way the daily job writes to the public log

The Actions log is public; so are the problem lines (`ledger/problems.jsonl`) and reports the
run commits to `paper-trail`. Paths, and what can reach them:

| Path | What it prints | Can a private name reach it? |
|---|---|---|
| `run_daily.run` / `main` prints (bars, decisions, reconcile, migration line) | our labels and numbers | no: labels are code (tree guard) |
| `sources.fetch_from`: `{symbol}: {source} failed: {e}`, and `FAILED` lines | source label + exception text | label no; exception text see below |
| urllib errors (`HTTPError`, `URLError`, timeouts) | status and reason, socket error, certificate host | only the host asked for: in public mode all open (exchanges, the old price host, Treasury, Fed) |
| open hosts' own error fields (exchange `error`, chart `error`) | the field, quoted | only if that open host itself wrote a private name: residual, not plausible |
| answer bodies quoted by parsers | before this PR: Treasury header (3 cells) and H.15 body (40 bytes) | **yes** (a block page can name anything): fixed here |
| private feed P2 (private mode only, off on GitHub): its error answer `message`, URL-bearing request errors | quoted on main | **yes** (its own host and text): made generic by #502 (`marketdata._plain`) |
| `marketdata.endpoints` / `authorize` errors | fixed text, "the value is not shown" | no |
| dividends, corrections, distribution check, reconcile `{e!r}` | our record's own content | no (our files) |
| intraday step `{e!r}` | repr of the error (URL asked for) | open hosts only; off on GitHub (`INTRADAY_ON_GITHUB: "no"`) |
| uncaught exception traceback | code lines (tree guard) + message | message as above |
| workflow steps, `scripts/*.sh` | fixed `echo` texts, short SHAs; no `set -x`; no step echoes env or config | no; secrets are passed as env and masked by GitHub |
| `uv sync`, setup-uv, checkout, git push | package names, GitHub hosts | no |

GitHub masks a secret only as a whole value: a host taken out of the private feed's config
secret would not be masked if printed alone. That is why the P2 error texts must be generic
(#502) before private mode is switched on.

## 3. The test (`tests/test_log_names.py`)

Runs the job's entry point `run_daily.main` (which sets up the streams as the job does)
offline, clock fixed, every request answered by a fake: good answers; refused requests whose
error text carries the URL asked for; certificate errors naming the host; web pages full of
every private name and host; and (private mode) the private feed's error answer full of names.
Names and hosts come from the private registry through the tree guard's own loader; the
private-mode dummy config uses the feed's real host from the registry, so a URL echoed from
the config would show. Checked: stdout, stderr and every file of the fresh record, public mode
(two evenings) and private mode (public switch day, then a private run with dummy keys), plus
the intraday step. A failure shows the offending lines with the names masked and no
traceback (a traceback would print the raw text). Without the registry (CI) every case skips
and says why, as the tree guard does.

Before the fix: 2 failures, both the web-page case (public and private mode), both from the
bill-rate parsers. The three private-mode cases of P2's own error text fail on main and are
marked expected-to-fail until #502 is in (strict; the mark switches itself off when
`marketdata._plain` exists). With #502's `marketdata.py` copied in locally: 11 of 11 pass.

## 4. The fix and the dry run

`rates.answer(body)` describes an answer that could not be read ("the answer is a web page of N
bytes", or "N bytes of something else; its text not shown"); `parse_treasury` and `parse_h15`
use it instead of quoting the header or body. Only `src/grimstrade/rates.py` changed (not a
file #502 touches); `run_daily.py` is untouched.

Dry run (offline, `unshare -rn`, clock 2026-12-09T08:00Z, a fresh copy of `paper-trail` at
afa9f9a2, same research refs for both): main (40841423) against this branch. stdout identical
(16 lines, `reconcile: 12 books, 0 new lines, 0 problems`, 11 problems: every fetch refused);
stderr identical apart from uv's one-off venv lines for the scratch main checkout; every file
the run wrote identical (`diff -r`). The changed text appears only when a bill-rate host
answers with something that is not its CSV or zip.

## 5. Left open

- Open hosts' own error fields and urllib reason phrases are still quoted in public mode (kept
  for diagnosis; byte-identical output was the brief). A private name could appear there only
  if an open host wrote it. If wanted later: quote only status codes for every source.
- #502 must merge before private mode goes on (P2 error texts). Fresh review (2026-12-09): on a
  trial merge with #502 every private case failed ("the private feed was not asked"): #502 needs a
  salt secret for private mode and prints its problems as a generic tail without the feed label.
  The test now sets a fake salt when `publish.SALT_SECRET` exists and also accepts
  `publish.GENERIC_TAIL` as the sign of private mode; on that trial merge all 11 cases pass, the
  three expected-to-fail marks switched off.
- Runner change: merge after the next daily run, with a fresh review (lane rules).

## 6. Merge with main of 2026-12-15 (slot-522-prep)

Main moved 609 commits since this branch's last merge (base eb20e07c). None touched
`src/grimstrade/rates.py` or `tests/test_log_names.py`; `next-steps.md` and `research/tries.md`
conflicted as append-only files (main's lines first, this branch's after).

- **The tree guard changed** (names-ids-4, register-redact-2): `name_patterns` returns
  (term, pattern) pairs and matches substrings in any case, `hits` excuses allowed runs and hex
  ids, and without the registry it fails outside CI. All 11 cases here failed on the pair shape.
  Now the test asks the guard's own `hits` whether a line names a private source, so the two
  checks cannot drift apart; the mask test also covers an allowed run.
- **#502 is merged** (`marketdata._plain`): the three private-feed cases are no longer expected
  to fail; all 11 cases pass.
- **New output paths in the daily job since 9 Dec**, all reached through `run_daily.main`, which
  the test drives in both modes: private-mode decision and close lines (book name, kind), the
  replay's problem lines (`publish.reopen`: book, time, exception type name only), the salt-secret
  refusals (the variable's name, never its value), `publish.Generic` on stderr, the P2-priced
  split (`pricesource`), `sources.OPEN_SOURCES`. None quotes an answer's text. Not driven by the
  test, private mode only and off: the `publish split` and `publish guard` steps (counts and
  record paths) and the private intraday step. `forward.py` and `desktop.py` are not in the
  daily workflow. Nothing needed extending in the runner.
- **Dry run** (local, `unshare -rn`, clock 2026-12-15T10:00Z, a fresh clone of `paper-trail` at
  8b86da90 for each run, one shared research checkout at main 3551450c, secrets unset; only
  `src/` differs between the two code states, in `rates.py`): main against this branch.
  (a) Every request refused by the kernel: stdout identical (14 lines, `reconcile: 12 books,
  0 new lines, 0 problems`), stderr identical but for the driver's code-path line, every written
  file identical. (b) Every request answered by the same 136-byte block page (a stand-in for
  the network in both runs): stdout identical; stderr and `ledger/problems.jsonl` differ only in
  the two bill-rate lines, main quoting the page (`... column in ['<!DOCTYPE HTML>...`,
  `not a zip file (b'<!DOCTYPE html>...`), this branch `(the answer is a web page of 136
  bytes)`; every other file identical.
