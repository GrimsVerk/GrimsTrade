# private-publish-2: private mode publishes no price-continuous fields

2026-12-08. Engineering lane (daily runner), from the CoS ruling of 2026-12-08 17:30 UTC
("Private-mode publishing"; supersedes review-444's whole-percent weights as the end state).
Builds on #444 (private record mode, merged) and #467 (review-444, merged into this branch, not
yet into `main`). Offline only: synthetic answers at a placeholder host, a fake key. No P2
request, no real key, nothing under the local key folder or the private ledger opened. Private
mode stays **off**: it switches on only after an inverting review of this PR passes and the CoS
passes the go to the owner. The runner stays in today's (public) mode.

## What changed (private mode only)

| Public field, per day | Before (#444 + #467) | Now |
|---|---|---|
| decision weights | whole percent | **none**; a salted sha256 `commitment` of the full record instead |
| decision reason | scrubbed of numbers | **none** (in the private record) |
| discrete book's state | implicit in the weights | `state` label, e.g. `SPY 3/5, TLT 2/5`, `cash` |
| book kind | - | `kind`: `discrete` / `continuous` |
| state file | `marked_on`, `fills` | `marked_on` only |
| summary page | weekly: rank, lead on SPY in whole points, yardsticks beaten, sureness words | **monthly**: return per book and calendar month, whole percent, last 12 complete months |

Book classes (`strategies.DISCRETE` / `strategies.CONTINUOUS`):

- **Discrete (7):** `buy_hold_btc`, `buy_hold_spy`, `sixty_forty` (fixed mixes), `equal_weight`
  (1/n over the assets with data), `xs_momentum` (top third by 6-month return per cohort: weights
  in twelfths), `crypto_mean_reversion` (each coin in or out, half each), `preset_middle` (trend
  in/out with fixed slots).
- **Continuous (5):** `ts_momentum` (min(1, 40%/EWMA vol)/N), `vol_target_spy` (10%/1-month
  vol), `risk_parity` (inverse 3-year vol), `preset_careful` (slots times min(1, 20%/20-day vol)),
  `own_vol_70` (share min(1, k/sigma) from its own realized swings).

`publish.state_label` refuses any weight that is not a fraction with denominator up to 120, so
a continuous book filed as discrete by mistake fails loudly (no line, a problem line) instead of
publishing a continuous number.

**Commitment and opening.** Record = {strategy, time, data_through, code_hash, weights (traded,
whole percent), reason, state (discrete only)}. Commitment = sha256(salt || canonical JSON),
canonical = `json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True)`.
Salt = HMAC-SHA-256 over (label, book, time) under the key derived from the market-data secret:
the runner and the desktop make the same salt and store none in public; opening one says nothing
of another. To open: give the record and the salt (hex); anyone checks `publish.opens`. The
desktop's private ledger appends every record with its salt to `openings.jsonl`.

**How the replay still works.** The runner (public Actions) cannot keep anything private between
runs. Each run therefore re-runs every earlier private line's strategy on the bars that line saw
(its time and `data_through`; the rows are re-fetched anyway) and uses the rebuilt record only if
it hashes to the public commitment (`publish.reopen`, `ledger.open_records`). The desktop does
the same, first from its `openings.jsonl`. Consequence: **a live book's rule may not change in
place in private mode**. A change that alters a past decision makes that line fail to reopen (a
problem line on every run; the line drops out of the replay). A changed rule must be a new book
name. A source revision of a row a decision saw does the same for that line (already reported as
a "digest differs" problem line).

## Leak tests (`tests/test_private_publish.py`; review-444's in `tests/test_private_weights.py`)

A two-year synthetic random-walk record, switched to private mode on 2026-11-26 and run every
three days to 2027-01-03 (December complete), each run committed like the daily job.

1. **Allowlist of field types.** Every file the private runs touched after the switch is on a
   list, each field typed: decision lines (time, book name, kind, dates, 64-hex commitment, code
   ids, a label matching `SYM a/b` only on discrete books), tries (fixed notes), problems
   (unchanged by `publish.scrub`), state digests (time, hex, dates), digest files (date, hex,
   time), state (`marked_on` date only), the two stub reports (exact text), the monthly page (one
   table, month columns, each cell a whole percent or `-`, names from the fixed plain-name list,
   no other number in the prose but a year). Any other file fails the build. A self-check shows
   the checker refuses a weight, a label on a continuous book, a fill count, a decimal cell and a
   weekly figure.
2. **Non-interference.** The same record with one private-era bar in five moved by a cent
   (o/h/l/c together) gives byte-identical public files once only the opaque hashes are set aside
   (commitments, keyed row digests, the keyed state digest). The labels and monthly cells did
   not move. The run did see the change: digests differ, and some commitments do.
3. **Quadratic inversion.** A continuous line holds no number besides its dates (there is no
   weight to invert). review-444's attack, run on the private record's whole-percent weight,
   still pins the first private close to a range of over 20 cents but under 1% of the price
   (worst case, synthetic): the reason the weight may not be public at all.
4. **Yardsticks.** Their public figures are the whole-percent month cells only; January (not
   complete) is absent.
5. **Discrete threshold.** For the trend rule (`preset_middle`: hold while the 12-month return is
   above zero), every close on one side of the threshold (the close a year before) gives the same
   label, from 1e-9 above to 3x the level; across it the label changes.
6. **Opening.** A commitment opens with its record and salt; a changed weight, another day's
   salt or another key's salt does not; the documented recipe computed by hand matches.

### The honest bound for a discrete state

A label change tells the reader that the rule's statistic crossed its threshold between two
closes. For the trend rule, a flip into "in" on day t says close(t) > close(t - 1 year) and
close(t-1) <= close(t-1 - 1 year). That is a **one-sided** bound on each of two closes, at the
rule's own level. With nothing else known, the close is pinned to a half-line, never an interval.
In the first year after the switch the year-ago closes are public pre-switch bars, so the levels
are exact. A reader who also assumes a cap on the daily move gets an interval: [L_t, L_(t-1) x
(1 + cap)]. Simulated (synthetic random walk, daily sd 1%, 12,766 flips): with a 3-sd cap the
narrowest such interval was 1.04% of the price, the median 3.9%, the 1st percentile 2.0%. With a
4-sd cap: narrowest 2.0%, median 4.9%. So under a reasonable prior a flip is never sharper than
whole-percent knowledge of a price. But the bound comes from the prior, not from the rule.
Strictly, a flip adds a one-sided fact about a day that whole-percent monthly figures do not
cover. The ruling accepts discrete states for discrete rules, and this is the information they
carry. Other discrete rules carry the same kind of information. RSI(2) below 10 in an uptrend is
one-sided at a level made of private closes. xs_momentum's picks say which of two assets had the
higher 6-month return at a month end, a comparison between two private prices that pins neither.
equal_weight's label moves only with which assets have data.

Not covered by the tests: combining many flips with the monthly cells (each flip adds one more
one-sided fact). A reader doing that gets a set of one-sided constraints, not a level. This is
the next thing an inverting reviewer should try.

## What the public trail loses in private mode

- **The books' weights and reasons, every day, for every book.** Discrete books keep their state
  label, which is their weights as fractions before rounding. Continuous books show only that a
  decision was made, when, and on which bars.
- **Daily and weekly performance.** No equity curve, no daily returns, no weekly lead on SPY, no
  rank, no "yardsticks beaten", no sureness words. Left: whole-percent calendar-month returns per
  book, from the first complete month in the record.
- **Fill counts.**
- **Checkability by readers.** In public mode anyone can recompute every score from the branch.
  In private mode nobody without P2 (or the same prices) can. Even with P2, a reader cannot
  check a continuous book's decisions without the openings. The commitments still prove that a
  record existed at its commit time, but only once opened.
- **In-place rule changes** (above): a changed rule is a new book.

## Does the forward registry's credibility suffer?

Yes, for anything judged on P2-priced books. The paper trail's whole claim is "written before
the outcome exists, and anyone can check it". Private mode keeps the first half: every decision
is still committed before its outcome. It loses the second half for the public: the monthly
figures are our word, and a continuous book's decisions are opaque. `grimstrade.forward`
(research registry, not the runner) has no observation files yet. A forward rule scored on P2
prices could not commit its per-bar observations publicly either (each is a continuous function
of prices). It would need the same treatment: commitments per observation, the verdict published
as pass/fail with whole-percent figures.

**Proposed remedies (non-invertible), for the CoS:**

1. **Open to entitled parties now.** (Not adopted: CoS ruling 2026-12-08 22:22 UTC, below.) Anyone holding their own licence to the same prices (or an
   auditor under the same terms) can be given the openings for any span. They check each
   commitment, re-run the replay on their own data, and confirm the monthly figures. Nothing is
   published. This restores third-party checkability without republication. Cost: an owner
   decision on who may ask (an item for "Needs the owner's hands" if adopted).
2. **Open publicly when the licence allows.** For example: if P2's terms ever allow derived
   values after some delay, or for prices the owner later holds under a licence that allows it.
   Today the terms say "regardless of delay", so this is not available now. The commitments keep
   the option open: the openings are kept on the desktop for good.
3. **Verifiable on open data, in public.** For crypto books priced by the keyless exchanges, and
   for any book that could run on an open price source, the decisions could stay public if their
   inputs are not P2. That is a scope decision (some books priced off P2), not part of this PR.
4. **Not adopted:** rounding or delaying weights (ruled out), and encrypted private records on
   the public branch (would let the runner keep exact past records across code changes, but the
   ruling keeps the full record off GitHub).

## Dry run (public mode, the runner change)

Fresh anonymous clone of `paper-trail` (tip "Daily run 2026-12-08T07:50Z"), secret absent,
fixed clock 2026-12-09T04:00Z, every request refused locally (nothing sent), `GITHUB_SHA`
unset, the same code export used as `repo` for both (so the live strategies-tried count is not
an environmental difference). Code: `main` (`origin/main` at `7e3ab934`) vs this branch.

1. **On the tip:** the whole working tree after the run (ledger, state, reports, problems) is
   byte-identical; stdout, stderr and problem lines are identical; the 20 refused requests are
   identical except Yahoo's `period2`, which is the wall clock. No new bars, so no decisions.
2. **Decisions exercised:** the clone checked out one run back (`6cef9cb`, 2026-12-07), the new
   day's bars served from the tip's own files (a local stand-in for `sources.fetch_from`; other
   requests refused). Each strategy decided, the replay, state and reports were rewritten (bars,
   decisions, state, sources log, all three reports, problems, corrections). The tree,
   stdout, stderr, problems and requests (wall clock aside) were byte-identical between main and
   the branch.

Re-run after merging the updated `review-444` (its second review changed `marketdata.py`) and
`main`: `main` `d75c01ff` vs this branch `78141082`, both scenarios: trees, stdout, stderr,
problems and requests (wall clock aside) byte-identical again; 12 decisions written in the
second scenario.

Private mode is covered by the synthetic end-to-end tests only (`tests/test_private_record.py`,
`tests/test_private_weights.py`, `tests/test_private_publish.py`); the desktop rebuild test
still matches the runner's keyed state digest with the reopened records.

## Follow-ups

- Inverting review of this PR (the lead's call), with the many-flips-plus-monthly attack above.
- review-444's follow-up (b) still stands: one ETF's failed re-fetch should mean no decisions
  that run. Under this PR such a run's lines would also fail to reopen later.
- CoS: pick a remedy for checkability (1 is cheap and needs only an owner decision).
- Cost of reopening grows with the private record (every line re-run on every run). About 13
  runs x 12 books took a few seconds in the test. Measure after a year of private days; cache
  by commitment if needed.

## CoS rulings 2026-12-08 22:22 UTC

1. **Openings:** today nobody receives an opening and none is published; they stay in the
   private ledger. The owner decides who may ask.
2. **Rule changes:** in private mode a live book's rule is never changed in place. A changed rule
   becomes a new book with a new name and its own start date, and the old book is closed with a
   final commitment. Written into docs/data-sources.md, docs/DECISIONS.md and the forward
   registry's rules (docs/forward-registry.md, rule 7). Not built yet: the code that closes a
   book with a final commitment (today a book leaves `LIVE` and its lines simply stop).

## Inverting review (fresh reviewer, 2026-12-08 evening)

Offline only (`unshare -rn`), fake key, placeholder host, synthetic prices; nothing under the
key folder or the private ledger opened; no P2 request. Scratch scripts, not committed: a
seven-month private record built with the real runner (switch 2026-05-27, a run every three days
to 2027-01-03, the leak tests' random-walk market, 888 private lines; every public file it wrote
passes the allowlist), and a linear Monte Carlo of the monthly table.

**1. Flips plus monthly cells, daily closes.** Inside a month the public facts about a day are
only the discrete flips (one-sided at the rule's level, see "The honest bound" above) and, for a
book that switches mid-month, its month cell, which then depends on the fill price. Without a
prior on the daily move no intra-month day gets a two-sided interval; the month-end closes are
bounded as in attack 2. Not solved jointly as an LP in the time available: open.

**2. Several books' whole-percent months, solved as a linear system.** This is the finding.
Each book's month return is close to linear in the four ETF month returns, with weights the
reader knows for the discrete books (labels) and often for continuous ones too (ETF slots capped
at 1 in `ts_momentum` and `preset_careful` whenever the asset's volatility is under the cap; the
crypto scaling uses public crypto prices), plus a crypto and cash part the reader knows exactly.
The crypto part shifts each slab by a continuous amount, so slabs from different books cut each
other off the whole-percent grid. Idealized model (exact weights, 4,000 random months, LP):

| Books used | SPY month return: narrowest interval | share of months under 1 point | under 0.5 |
|---|---|---|---|
| the three ETF yardsticks | 1.00 points | 0 | 0 |
| + Middle preset | 0.10 | about 1-2% | 0 |
| + Middle, winners, balanced risk, Careful, trend following (8 books) | 0.17 | 4.0% | 0.8% |

QQQ, GLD and TLT (no yardstick of their own) came down to 0.2-0.3 points in about 0.3-0.5% of
months with all eight books. On the real record the crude version of this attack (labels in
force at the month start, no gym replay) did **not** get under whole percent: the model error
(intra-month label changes, drift, band trades) was 0.3-1.7 points, and two months came out
infeasible. A reader who replays the gym on candidate paths and tracks the intra-month labels
would cut that error; how far was not measured. **Conclusion:** the ruling's point 3 (monthly
whole percent per book) and point 4 (nothing narrower than whole percent) conflict once several
books share an asset: per book each cell is whole percent, jointly they can occasionally pin a
month-end ETF close to about 0.1-0.2% in the idealized model. Structural options for the CoS:
(a) publish the month cells for a smaller set of books (e.g. the yardsticks only, or one cell
per asset class); (b) coarser cells for books with a public-priced (crypto) part; (c) publish
quarterly; (d) add a leak test that runs the LP over the published table and refuses a table
that pins any ETF month return under one point (would have to withhold cells, which itself says
something). None is built here.

**3. Side channels.** Lines are written when `data_through` moves, not when prices move; the
reopen cost grows with the line count only; the state keeps `marked_on`; labels and cells are the
only varying text. Problem lines are scrubbed (`publish.scrub` keeps whole numbers under 100):
the reconcile message "N fills, the replay has M" would publish fill counts, which this PR
removed from the state, but only when a reconcile check fails (a bug). A refused bar gap (over
40%) is a one-sided fact at an extreme level. No price-dependent channel found beyond those.

**4. Commitments.** Salt = HMAC-SHA-256 under sha256(label || secret), message
"decision salt" label || book || NUL || time: 256 bits, injective, domain-separated from the row
and state digests; brute force of a low-entropy record without the salt is out of reach, and an
opened salt is an HMAC output that reveals neither the key nor another salt. Two structural
points, both from deriving the salt key from the **vendor credential**: (i) P2 itself knows the
credential and so can open every commitment (it already has the prices; it would learn the
books' weights); (ii) **rotating the market-data key changes every salt**: the runner can then
reopen no earlier private line and every book's replay loses its private history (the desktop
still has `openings.jsonl`, the runner does not). Fix for the CoS/owner: a separate random salt
secret (its own Actions secret, kept on the desktop too), independent of the vendor key. Not
built (needs a new secret).

**5. Misclassification.** `state_label` fails closed for an ordinary continuous weight: the
strategy's line is skipped with a problem line naming no number. It does not fail closed when a
continuous weight lands on a small fraction, e.g. `vol_target_spy` at its cap of 1 would publish
`SPY 1/1` on the days its volatility is under 10% (a one-sided fact about realized volatility).
Membership is fixed in code and tested; a misclassification needs a code change in review.

**6. Reopen mismatch lines.** They name the book and the time and, on a recompute failure, the
exception's type, never a number. For a discrete book whose reason has no price in it, a
mismatch after a source revision says the revision moved a label (one bit about a revised row,
whose revision the digests already show). A line that drops out of the replay changes later
month cells, a second rounding of a related number; rare (needs a revision or a code change).

**Public mode** repeated: `paper-trail` tip (afa9f9a2, 2026-12-08T07:50Z) exported twice, the
merge-base main (f867750f) and this branch run on it offline at 2026-12-09T04:00Z with every
request refused: trees, stdout, stderr, problems and the 20 requests byte-identical.

**Private-mode dry run with dummy keys:** the leak tests (`test_private_publish`,
`test_private_record`, `test_private_weights`, `test_private_logs`, `test_publish`,
`test_marketdata`, `test_no_downloaded_data`) pass offline (71 passed, 1 skipped; the loopback
redirect test needs `lo` up inside the namespace), and the seven-month scratch record's 14
changed public files pass the allowlist.
