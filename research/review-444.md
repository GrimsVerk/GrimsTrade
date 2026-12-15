# review-444: adversarial post-merge review of #444 (private record mode)

2026-12-08. Second post-merge review of merged PR #444 (`55b212a8`): the private daily-record
mode, the commit guard allowlist, the scrubber, the desktop collector and ledger jobs. Offline
only: synthetic answers at a placeholder host and a fake key (`tests/test_private_record.py`'s
harness). No real key, no P2 request. Nothing private was opened: no private folder, no local key
files, no private-ledger folder.

## What was tried

1. **Every write under private mode** (`run_daily.run`, `publish.split`/`guard`, `weekly.render_public`,
   the workflow steps): decisions, problems, tries, research floor, state, state digests, sources
   log, reports, the Actions log (stdout and stderr through `publish.Scrubbed`, tracebacks
   included), the intraday step (no ETF hours), the split and guard steps' own output.
2. **Inversion attacks**, not only number matching: the existing leak test looks for numbers
   near a price. Here the public weights were inverted: `vol_target_spy` writes 10% / one-month
   realized vol, so its weight fixes the window's variance.
3. **Partial failure**, on a committed week of private runs: P2 down for one ETF (503); a P2
   error answer whose text names a vendor and a URL and holds a decimal; malformed answers (a
   price as a string with letters, a bar with high under open, a negative distribution); the key
   set but the endpoint config missing.
4. **Guard allowlist** against the real `paper-trail` file list and the first private day (the
   switch-day public run followed by a private run, split, guard, commit).
5. **Scrubber** on realistic lines: the jump message, `Bar(...)` and numpy reprs, thousands
   separators, `dddd-dd` shapes, times, small integers, glued and signed numbers, unicode digits.

## Findings, ranked

1. **High (fixed in this PR): a decision's weight gave the first private close back to the
   cent.** On the synthetic record the public `vol_target_spy` weight 0.71500420... together with
   the public bars up to the switch day solved (one quadratic, two roots) to 502.42, the true
   synthetic close, to the cent. The merged leak test did not see it: it scans for numbers near a
   price, and a weight is not one. The same holds for any weight computed from prices at full
   precision (`risk_parity`, inverse-vol and vol-scaled books, once they have history). Fix:
   private mode trades and records whole-percent weights (`publish.coarse`, largest remainder,
   total never grows), and the run's strategy check applies the same rounding. **Limit:** a
   mitigation, not a proof. With whole percent, on that worst case (one wild day in a calm
   month, the other twenty returns known exactly) the possible closes still span about 0.06% of
   the price (28 cents); on simulated ordinary days (daily sd 0.8-1.2%) about 0.2-0.3%. The
   exact anchor exists only on the first private day; after that the attacker's window is itself
   uncertain. Coarser grids cost real tracking (5%: equal weight becomes 15/20 mixes). Whether
   whole percent is enough, or vol-scaled books need a different public form, is the lead's call
   (DECISIONS entry 2026-12-08, review-444). **Do not set the key before this is settled.**
2. **Medium (not fixed; follow-up): one ETF's P2 failure makes every strategy decide on that
   ETF's bars frozen at the switch day.** Private mode re-fetches everything since the switch, and
   each ETF has one source (no fallback). A single 503 for SPY on a private run gave decision
   lines with `data_through` SPY = the switch day while the others were current (in the test, 7
   sessions stale; in the live record it grows with time since the switch). In public mode the
   same failure costs one day. Side effects: the replay and the state digest of that run are
   computed on the truncated history, so the desktop rebuild (which restores every digested row)
   would report `state_matches_runner: false` for that run's commit. Nothing leaks (problem lines
   scrubbed). Suggested fix: in private mode, when a re-fetch ends before the newest row its file
   already digested, write no decisions that run (one problem line) and keep the previous state
   digest. Runner change, needs its own dry run.
3. **Medium-low (fixed): P2's own error text went verbatim (200 characters, numbers scrubbed)
   into `ledger/problems.jsonl` and the Actions log.** A vendor's message can name the vendor or
   link its site (data rule 3). Now a fixed text: "the source answered with an error (its text
   not shown)".
4. **Medium-low (fixed): the desktop ledger job scrubbed stdout only.** `sources.fetch_from`
   prints failures (`nonsense bar ... o=... h=...`) and tracebacks to stderr, which systemd keeps
   in the user journal; P2 numbers may not go into a log. stderr is now scrubbed too.
5. **Low (not fixed): scrubber false negatives.** Kept as dates or counts: any `dddd-dd` shape
   (`4426-4430` stays whole), `dd:dd`, fractional seconds after a date-time, whole numbers under
   100, and in `4 426,10` the `4` and `,10`. None matches a message the runner writes with a
   price today (prices are printed as floats; the ETFs trade in three digits). Worth tightening
   only if a message ever prints integer prices or a price range.
6. **Info (no problem found).** The key set without the config stops the run with a message
   that shows no value; split and guard then pass with nothing to commit. Malformed answers are
   problem lines with every price scrubbed; no fallback writes raw values. The guard allowlist
   covers every path the first private day touches (ledger append-only files, witness, state,
   state digests, sources log, reports, digest files); the real `paper-trail` holds no other
   file the run writes. Tracebacks in the runner pass through the scrubbed `sys.stderr`.
7. **Info (long-term).** Crypto bar files freeze too and are re-fetched from the switch day on
   every run; the exchanges serve a bounded window per request (Kraken about 720 daily bars), so
   private mode needs a plan before the switch is about two years old.

## Dry run (runner change)

Fresh anonymous clone of `paper-trail` (tip "Daily run 2026-12-08T07:50Z"), secret absent,
fixed clock 2026-12-09T04:00Z, every request refused locally (nothing sent): `main` (`e1ba0e5a`)
and this branch gave the same stdout, stderr, requests and record files once two environmental
fields are set aside: the request end time (wall clock) and the strategies-tried count (read live
from the repo's branches while other lanes push). Private mode is covered by the synthetic
end-to-end tests (`tests/test_private_record.py`, `tests/test_private_weights.py`).

## Second review of this PR (fresh reviewer, 2026-12-08)

Fresh read of the PR diff, offline only (fake key, placeholder host, every request refused or
answered locally inside a network namespace with no network). Nothing private opened.

1. **Public mode is unchanged.** Two A/B dry runs on fresh clones of `paper-trail` (tip "Daily
   run 2026-12-08T07:50Z"), fixed clock 2026-12-09T04:00Z, the same frozen mirror of the repo's
   branches for the tries count, code of `main` (7e3ab934) against this branch (with main merged
   in, plus the fix below). Run 1: every request refused. Run 2: synthetic answers (the clone's
   own stored rows plus one new session, +0.1%), so all 12 strategies decided, replayed and
   reconciled (12 new lines, 0 problems). Both runs: stdout, stderr and every record file
   byte-identical; the request lists identical except the Yahoo `period2` (wall clock).
2. **`publish.coarse`** checked by hand and against the tests: floors at whole percent, the lost
   percents (of the total, itself floored) go to the largest remainders, ties by symbol, output
   sorted, so deterministic; the total never exceeds the original beyond float noise
   (`round(..., 6)` absorbs 1/6 x 6 style error); weights at or under 0 are dropped, which is
   moot as `gym.validate` (long-only, sum <= 1) runs before it. Weights under 1% vanish unless a
   remainder brings them back (`{"SPY": 0.004}` -> `{}`). The strategy check re-runs each
   strategy on the same history and applies the same rounding, so a boundary straddle cannot
   flip it; public mode passes `coarsen=None`. The new tests fail on `main` for the real reason
   (the leak test's quadratic gives the close to the cent there).
3. **P2 error text: the fixed message was not the only way in (fixed here).** Probed offline:
   an HTTP failure's reason phrase (`HTTP Error 403: <server text>`), a certificate error (it
   prints the certificate's host name) and a malformed row's value (`could not convert string
   to float: '<value>'`, `Invalid isoformat string: '<value>'`) all came from the source's side
   and went verbatim into the public problem line (numbers scrubbed, words kept). Now
   `marketdata._get` re-raises any request failure as "p2: the request failed (HTTP 403; its
   text not shown)" or the error's kind (`URLError`, `TimeoutError`), and a malformed bar or
   distribution fails as "p2: a bar it could not read (ValueError)"; the old "no 'c' in the bar
   for <t>" no longer echoes the row's time. Test:
   `tests/test_marketdata.py::test_no_text_from_the_source_side_reaches_a_failure` (fails on
   `main`). Private mode only; public mode does not call this module.
4. **Desktop stderr:** checked that an uncaught traceback and a `warnings` line pass through
   `publish.Scrubbed` once `sys.stderr` is replaced (the excepthook looks it up at exit). Lines
   written before the replacement (settings, secrets) carry no price.
5. Checks: ruff, ruff format, mypy clean; full pytest (no -n) in the PR comment.

**View on whole percent (for the owner):** it turns an exact inversion into a band of about
0.2-0.3% of the price that needs the exact previous twenty returns (only true on the first
private day), so for practical purposes it stops reconstructing P2's rows; intersecting several
books' bands was not tested, but the other vol-scaled weights (preset swing cap, risk parity)
are coarser relative to their volatility. Dropping vol-scaled weights from the public record
would cost those books their public audit; if a stronger guarantee is wanted, publish their
weights a few days late (a keyed digest at once, the weights later) rather than not at all.
