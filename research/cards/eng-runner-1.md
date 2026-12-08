# eng-runner-1: runner data layer (no Stooq; bill rate from the Treasury, Fed H.15 fallback)

Design note (engineering, live daily runner; decided by the agents under the owner's 2026-12-07
rule). No backtest, no gate, no try row: counts unchanged.

## Why

- **Stooq**: `stooq.com/robots.txt` disallows every agent but two search engines, and the
  runner's ETF fallback asks it on every run that finds no new session at Yahoo (yahoo-alt-1,
  `docs/yahoo-alternatives.md`). It never served a stored row. A disallowed use is not kept.
- **Bill rate**: the cash rate came from Yahoo `^IRX` (robots.txt of `query1.finance.yahoo.com`
  disallows all agents). The US Treasury's Daily Treasury Bill Rates CSV (robots: allow all; a US
  government work, public domain) is already coded as the fallback; the Fed's H.15 (no
  robots.txt; the Board's site policy: public domain, cite the Board) is the second official
  publisher of the same quotes.

## Plan (fixed before the code)

1. `sources.SOURCES`: the ETFs keep Yahoo only; `sources.stooq` and its fixture and test go.
   Failure policy unchanged (DECISIONS 2026-11-25 and the runner docstring): a symbol whose only
   source fails is a problem line ("all sources failed: yahoo: ..."), the run goes on with what
   it has and exits 1; an empty Yahoo answer is "nothing new" (no second source asked), and the
   overdue check names a stall after two sessions. Tests: Yahoo down -> problem line, no request
   to any other host; Yahoo empty -> nothing stored, no other host asked.
2. `rates.fetch`: Treasury "13 WEEKS BANK DISCOUNT" primary; H.15 series `RIFSGFSM03_N.B`
   ("3-month Treasury bill secondary market rate, discount basis", from the Board's own release
   file `releases/h15/data/FRB_h15_xml.zip`, not FRED, not the Data Download Program, whose
   custom builder was retired 2026-11-12 and whose packages go 2027-03-31) only for settled
   weekdays the Treasury lacks; the Treasury wins a day both have. No Yahoo request for rates.
   Store format, settling, append-only, the sources log and the problem-line rules stay; the
   roles of the two sources swap. Tests with fixture files only.
3. Convention: both new sources quote the **bank discount** rate of the on-the-run 13-week bill
   in percent, as `^IRX` does; no conversion (stored as published, two decimals). The coupon
   equivalent column is not used.
4. Agreement check on the record's span (stored `^IRX` rows on `paper-trail`, read as they are;
   no Yahoo request): a table of differences, and the level difference written into DECISIONS.
5. Dry run: the documented local run on a copy of the record, Yahoo hosts refused by a wrapper
   (lane rule: no Yahoo requests), so it shows the ETF failure path and the new rate sources.

Honesty note: the agreement numbers (step 4) were computed while scoping, before this note was
pushed. They are a data check, not a test with a pass mark, and they decide nothing (the switch
is required by robots.txt either way).

## Result (added after the build, 2026-12-08)

Built as planned (PR #395). Agreement table and level difference: `docs/DECISIONS.md`,
2026-12-07 bill-rate entry (Treasury = H.15 on all 494 common sessions; stored `^IRX` 0.013
points below on average). Dry runs, Yahoo hosts refused by the wrapper, nothing pushed:

- Copy of `paper-trail` (tip 6cef9cb), 2026-12-07 21:09 and 21:18 UTC: 8 problem lines, all
  expected (4 ETFs "all sources failed: yahoo: ...", 4 "dividends not fetched": Yahoo refused);
  crypto +0 (nothing new), rates +0 (newest stored 2026-12-04; neither source had 2026-12-07
  yet), reconcile 0 problems. Hosts: Kraken 4, Coinbase 2, Treasury 1, Fed 1 (the 21:18 run, once
  Monday's session had settled: the H.15 fallback answered live and had nothing new).
- Empty record (bootstrap), 21:12 UTC: rates +478, all from the Treasury, 2025-01-06 to
  2026-12-03; H.15 asked once (holidays and 2026-12-04 lacking), nothing to add; 4 ETF problem
  lines only; reconcile 0 problems.
