# private-publish-4: commitment lines only for P2-priced books

2026-12-09. Engineering lane (daily runner), from the CoS ruling of 2026-12-08 23:50 UTC ("stop
the arms race and take the simplest design that has nothing to invert"), on top of
`private-publish-3` (#499, which this branch contains together with #483 and #467; it supersedes
#499 and #483). Offline only (`unshare -rn`, loopback up for the redirect test): a fake key, a
placeholder host, synthetic prices. No P2 request, no real key, nothing under the local key
folder or the private ledger opened, no secret set or read. Private mode stays **off**: the
runner stays in today's (public) mode until the CoS passes the go and the owner decides.

## What this means, plainly

With the private feed on, the public sees, **for the ETF books, only that a decision was fixed
each day**: one commitment line per book and decision (a salted sha256 of the full decision
record). Nothing about what the decision was or how the book did: no label, no weight, no return,
no band, no dash. The full trail (weights, reasons, every return, the whole summary) is private,
in the private ledger the desktop rebuilds. The two coin books keep what they had: their daily
labels and their monthly whole-percent returns. Whether a public record that thin is worth
switching on is **the owner's decision**; nothing here assumes the answer.

## What a private run publishes, per book class

| Class | Books today | Per decision (`ledger/decisions.jsonl`) | Summary (`reports/weekly.md`) |
|---|---|---|---|
| P2-priced (reads or holds an ETF) | `buy_hold_spy`, `sixty_forty`, `equal_weight`, `ts_momentum`, `xs_momentum`, `vol_target_spy`, `risk_parity`, `preset_careful`, `preset_middle`, `own_vol_70` | `time`, `strategy`, `kind: "commitment-only"`, `data_through` (bar dates), `commitment`, code ids | nothing: no row |
| coin-only, discrete rule | `buy_hold_btc`, `crypto_mean_reversion` | as above with `kind: "discrete"` and the `state` label (`BTC 1/2, ETH 1/2`, `cash`) | per calendar month, whole percent, frozen once shown |
| coin-only, continuous rule | none today | as above with `kind: "continuous"`, no label | per calendar month, whole percent |
| closed book (any class) | - | one `kind: "close"` line committing to its last decision, then nothing | - |

Unchanged for every class: the public state holds only the day each book was last marked; the
scoreboard and backtest pages are stubs; problem lines and the Actions log's failure stream are
generic (`<SYM>: a data problem`, `<book>: a problem with this book's decision`, ...); the
downloaded record files stay frozen at the switch day and grow keyed digests only.

## The split: from what the code touches (`src/grimstrade/pricesource.py`)

Not a list and not the rule-kind analysis (ruling (4)). Per decision in private mode:

1. **The P2 instruments** are those the run's own source table prices from anything but an open
   exchange (`sources.OPEN_SOURCES` = the two crypto exchanges), plus the instruments whose
   distributions come from P2: in private mode, every ETF.
2. **Reads through the history.** The strategy gets a `ReadLog`, a mapping that answers exactly
   as the plain history (a test checks every live book decides the same) and notes every P2 key
   touched: subscript, `get`, `in`; and any walk over the keys (`for`, `keys`, `items`,
   `values`, `len`, `dict(...)`, `{**h}`, `sorted`, `repr`) counts as reading every P2 instrument
   present. Helper functions, lambdas and shared signal code go through the same object.
3. **Reads around it.** An audit hook (installed on the first private decision; inert outside a
   decision) notes, while a strategy runs, any non-code file opened (e.g. `data.load` of a bar
   file), sockets, subprocesses, directory listings, `sys._getframe`, `gc.get_objects` and kin:
   counted as a P2 read.
4. **Second run.** A book with no read so far is run again on a history holding only the coins;
   unless it decides exactly the same (weights and reason), it counts as a P2 read. This catches a
   book that reaches into the mapping's own attributes.
5. **Holding.** A decision with a positive weight on a P2 instrument is P2-priced even if it read
   nothing (the buy-and-hold ETF yardsticks).
6. **Sticky.** A book with one `commitment-only` line stays commitment-only for good
   (`publish.commitment_only_books`). Sound: until its first P2 read the book's path depends on
   open data only, so the day it switches says nothing about a P2 price; and its coin-only months
   before were coin-only.

The summary shows a book only if it has private lines and none is commitment-only
(`publish.coin_only_books`).

**What it cannot see (stated):** a strategy written to evade it: one that reads module state
other code filled (e.g. the opened records in `ledger`) or uses an introspection path the hook
does not list. That takes a deliberate code change in review; `tests/test_pricesource.py` checks
that no live strategy module imports anything but `grimstrade.data`, `grimstrade.signals`,
`grimstrade.gym` and its own package. `rulekind` stays, and now only decides whether a coin-only
book carries a label (coin prices are public, so its finding-5 gap no longer touches P2).

**Adversarial tests** (`tests/test_pricesource.py`): fifteen books that hold only BTC and look at
an ETF some way (direct subscript, `get`, a helper two calls deep, a lambda, `in`, a walk over
`items`, `len`, `dict(h)`, `{**h}`, `sorted(h)`, `values()`, `repr`, the caller's frame,
`gc.get_objects`, a bar file read from disk) are all P2-priced; a book that peeks at the
mapping's own attribute is caught by the second run; an ETF yardstick that reads nothing is
P2-priced by what it holds; a branch that reads an ETF only on some days is seen on those days;
the live books split exactly into the two coin books and the rest. On a record
(`tests/test_private_publish.py`), a book that reads SPY on one run is coin-only before and
commitment-only on every run after, and never gets a summary row.

## No LP and no scipy at run time

`src/grimstrade/leaklp.py` moved to `tests/leaklp.py`; `pyproject.toml` declares no runtime
dependency again (scipy is in the dev group, for the CI test only); `uv.lock` is main's plus scipy
in the dev group. The runner, publish, weekly, desktop and pricesource modules import neither
scipy nor numpy (a test imports them in a fresh interpreter and checks). So no optional install
can stop the public run, and private mode cannot fail on an LP either (no infeasible-LP freeze,
review 2's finding 6).

**The LP as a CI test** (`tests/test_leak_lp.py`): the real runner on synthetic prices, switched
in late September and run weekly to January (October to December private and complete), the
private rows re-fetched as the desktop does. The strongest reader knows every book's exact mean
ETF weight per month (from the opened records) and every non-P2 part of each book's return. Each
public figure becomes a slab in the ETF monthly returns: the coin books' six monthly cells, all
with zero ETF coefficient; the commitment-only lines carry no figure; every coin-only line,
re-run on the bars it saw, read no ETF. Result: for each of the four ETFs and every run of 1 to 3
private months, the LP's min and max are exactly the prior (30 points per month either side):
the public set bounds no P2 return at all. Control on the same record: one quarterly 5-point
band for the SPY yardstick (as #499 would have published it) bounds SPY's quarter to under 6
points.

The stronger statement is the non-interference test (`tests/test_private_publish.py`): a second
record identical up to the switch whose ETF prices afterwards are an **independent random walk**
(the ETF books decide differently: their commitments differ) gives the same public files byte
for byte once the opaque hashes are set aside (commitments, keyed row digests, the keyed state
digest). So no reader, whatever its model, learns anything about a P2 price from the public files
except through hashes salted with a 256-bit secret.

## Kept from #499, removed

Kept: frozen cells (now the coin-only books' monthly cells; a cell the previous page showed keeps
its text); the switch handled by date alone (the frozen files end at the switch day, the first
private line is the first run after it; with no ETF figure published, #499's straddling-quarter
dash has nothing left to do and is gone); the separate `PRIVATE_SALT_KEY` with the one-command
owner ask; the close-a-book commitment; generic public failure text; `rulekind` for coin-only
labels.

Removed: the quarterly 5-point bands, the LP check before publishing, withheld-cell dashes,
`weekly.P2_FREE` (a list), `weekly.schedule`, the runtime scipy/numpy dependency. Inverting
review 2's open findings 2 (a dash names its band), 3 (labels plus bands reach 0.17 points) and 5
(a ladder of comparisons published as a label) have nothing to act on for P2 any more: no P2
book has a label, a band or a dash.

## Checks

**Public mode byte-identical to main.** Fresh local clones of `paper-trail` (no network), fixed
clock 2026-12-09T04:00Z, every request refused locally and logged, the three secrets and
`GITHUB_SHA` unset, `origin/main`'s research export as `repo` for both; code `origin/main`
(5ccd26e7) vs this branch after merging it (01799edb; later commits touch tests and text only).
1. On the tip (afa9f9a2, "Daily run 2026-12-08T07:50Z"): the working tree after the run, stdout,
   stderr and the problem lines byte-identical; the 20 requests identical except Yahoo's
   `period2` (the wall clock).
2. Decisions exercised: the clone one run back (6cef9cbe, 2026-12-07), the new bars served from
   the tip's stored files (a local stand-in for `sources.fetch_from`), other requests refused:
   12 decisions written; the tree (14 files changed by the run: bars, decisions, state, sources
   log, reports, problems, corrections, research tries), stdout, stderr, problems and the 18
   requests (wall clock aside) byte-identical.

**Private-mode dry run with dummy keys** on the same one-run-back clone (fake key, the tests'
placeholder host, the test salt, the tip's bars served locally, every request refused): 12
private lines, `buy_hold_btc` `discrete` `BTC 1/1`, `crypto_mean_reversion` `discrete` `cash`,
the other ten `commitment-only` with no label; the split put every downloaded file back and
`publish.guard` passed; every changed public file passed the leak tests' allowlist (which now also
covers the runner's research-tries lines and its privacy-id migration line, both written in
either mode and holding nothing from the run's prices); the summary has no figure yet (the record
began on 2026-11-11, so no complete month); the problem lines are generic (the refused
distributions and rates). The private-mode leak tests pass offline: `test_private_publish`,
`test_private_record`, `test_private_weights`, `test_private_logs`, `test_publish`,
`test_marketdata` (loopback up), `test_no_downloaded_data`, `test_rulekind`, `test_pricesource`,
`test_leak_lp`.

**Full suite** in four shards without `-n`, offline, loopback up: before the merge (000429e6)
2,752 passed, 2 skipped, 7 xfailed, 0 failed; after merging main (9801e380): 2,784 passed, 2 skipped, 7 xfailed, 1 failed (`test_cache_picks`, on a research file main had just broken and fixed in its next commit); after merging that (708e2e46) the failing file, main's new test files and every private-mode test file pass again (138 + 12 passed, 1 skipped, 3 xfailed). ruff, ruff format and mypy
(strict, `src` and `tests`) clean.

## Not built / follow-ups

- `docs/forward-registry.md` item 7 (from #499) still lets a P2-scored forward rule publish its
  verdict "as pass/fail with whole-percent figures". The ruling here is about books; whether a
  forward rule on P2 prices may publish more than commitments is for the CoS (not changed).
- An inverting review of this design before the go (it should be short: the non-interference
  test is the claim to attack, plus the evasion paths named above).
- `report.rule_starts` and own_vol_70's fixed stretch in private mode: moot for the public (a
  P2-priced book), unchanged in the private ledger.
