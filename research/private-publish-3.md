# private-publish-3: the LP leak test, a separate salt secret, close lines, generic failures

2026-12-08. Engineering lane (daily runner), from the CoS ruling of 2026-12-08 22:32 UTC on top
of `private-publish-2` (#483, which this branch contains together with #467; it supersedes
#483). Offline only (`unshare -rn`, loopback up for the redirect test): a fake key, a placeholder
host, synthetic prices. No P2 request, no real key, nothing under the local key folder or the
private ledger opened, no secret set or read. Private mode stays **off**: the runner stays in
today's (public) mode until the CoS passes the go to the owner.

## 1. Performance table: the LP leak test

**Rule (binding).** Over everything published together (the discrete books' labels, the
performance table, the public crypto prices and the cash rate) no P2 instrument's return over any
span of months may be bounded tighter than 1 percentage point. The build fails otherwise, and the
runner checks before it publishes and withholds any cell that would breach it.

**The reader** (`src/grimstrade/leaklp.py`). The strongest one we can state: it knows every
book's exact P2 weights month by month (a discrete book's from its labels; for a continuous book
we assume the worst) and every part of each book's return that is not a P2 return (coins, cash,
costs, drift). Each published cell then says: a linear combination of P2 monthly returns lies in
a known interval, a slab. Everything published is the intersection of the slabs (plus a prior of
30 points either side on each monthly return), and the question is how narrow its shadow on each
instrument's return over each run of consecutive months (up to 12) can be: two LPs per span,
solved with HiGHS (scipy). Cells link only the variables they share, so the LP separates into
components (a quarter's months, with quarter-aligned cells); a span across components is the sum
of its parts, so every span is solved exactly from small LPs. On the real record the runner
builds each cell's slab from the true path (the book's mean P2 weights per month from the
decisions in force, the rest of its return as `value - sum(w * x)`), so the true P2 returns
satisfy every cell exactly: the reader's model is exact.

**Fail closed before publishing** (`weekly.published_cells`, `leaklp.admit`). Each run builds
every cell the schedule would publish over the whole record (each new period adds constraints,
so the check runs on the cumulative history), oldest period first, and keeps a cell only if
everything kept so far plus it leaves every P2 span at least `weekly.PUBLISH_MIN` = 1.5 points
wide (the margin over the CI's 1-point fail line). A withheld cell shows as `-`.

### The schedule

Explored by running the LP on synthetic quarters with exact weights (the inverting review's
model: four ETFs with monthly sd 4-5.5 points, coins with sd 20 points, the twelve live books'
weight rules, the four trend books sharing one in/out signal per asset as they do live). 400
quarters per seed; "raw" = the schedule alone, before the runner's check.

| Schedule (P2 books) | raw narrowest span (points), seeds 1 / 2 (/ 3) |
|---|---|
| CoS start: books quarterly whole percent (5-point bands with a crypto part), yardsticks monthly whole percent | 0.30 (153 spans under 1) |
| SPY and 60/40 monthly 2-point, equal weight monthly 5, others quarterly 5, vol target dropped | 1.01 / 1.71 |
| the same with vol target quarterly 5 | 1.01 / 0.65 |
| SPY and 60/40 quarterly 2, equal weight and others quarterly 5 | 0.67 / 1.46 |
| yardsticks monthly 5-point, others quarterly 5 | 1.53 / 1.23 |
| **every P2 book quarterly 5-point (adopted)** | **1.19 / 1.71 / 1.11** |
| every P2 book quarterly 10-point | 2.10 / 3.06 / 1.11 |

Why whole-percent yardsticks cannot stay: a monthly whole-percent cell on SPY alone bounds SPY's
month to exactly 1 point, so any second constraint that touches it cuts it under the line. The
remaining narrow cases come from two books that, in some quarter, hold the same single ETF with
weights in a fixed ratio (e.g. the trend rule and the Middle preset both in TLT only): two
parallel slabs, each shifted by a continuous public part, overlap in a sliver now and then.
Wider bands do not remove this (the 10-point schedule's worst case is the same sliver, its edges
on the common grid); the runner's check does.

**Adopted** (`weekly.schedule`):

| Book | Period | Cell |
|---|---|---|
| `buy_hold_btc`, `crypto_mean_reversion` (coins and cash only, `weekly.P2_FREE`) | calendar month | whole percent (`+3%`) |
| every other book, the ETF yardsticks (`buy_hold_spy`, `sixty_forty`, `equal_weight`) included | calendar quarter | 5-point band (`+5 to +10%`) |

The summary shows the last 4 quarters and the last 12 months. Nothing per day or per week, no
dollars, no rank, no lead on a yardstick, no sureness words (as in #483). The coin books bound no
P2 price (their cells have no P2 coefficient; a test checks).

### Margins

| Record | before the runner's check | after it (published) | withheld |
|---|---|---|---|
| idealised, 400 quarters, seed 1 | 1.19 points (1 span under 1.5) | 1.76 | 1 cell of 6,400 |
| idealised, 400 quarters, seed 2 | 1.71 | 1.71 | 0 |
| idealised, 400 quarters, seed 3 | 1.11 (1 span under 1.5) | 2.40 | 1 cell of 6,400 |
| idealised in CI, 200 quarters, seed 1 | >= 1.0 asserted | >= 1.5 asserted | <= 1% asserted |
| real code: three private quarters (Q2-Q4 2026, synthetic prices, weekly runs) | 4.68 (SPY, Q2) | 4.68 | 0 of 48 (30 with a P2 part) |

So the schedule alone passes the 1-point rule on 1,200 synthetic quarters (300 years) with a
worst case of 1.11 points, and what is published stays at 1.5 points or more by construction
(observed 1.71 or more). The real-code record is far from the line; it is short (three quarters)
and its prices are a random walk.

### What the check itself says, and what the LP does not cover

- **A withheld cell is a signal.** Whether a cell is withheld depends on its own value (would
  its band cut a span?). A reader who sees `-` learns that the book's band edge falls close to a
  bound that other cells already set. That is rare by design (1 cell per 400 synthetic quarters,
  always one of two trend books holding a single ETF) but not nothing. A value-independent rule
  (withhold if any possible band could cut) withholds almost everything, because a band at the
  edge of a cell's feasible range always slices a corner off the polytope. Left for the
  inverting review: price the signal (the reader's LP over the union of the cutting bands) or
  make such quarters structurally impossible (e.g. publish only one of the trend books whenever
  they hold the same single ETF, a rule that depends on labels only).
- **Label flips** are one-sided facts about daily closes (research/private-publish-2.md, "The
  honest bound"); the LP has monthly variables and treats labels as exact weights only. Flips
  combined with the quarterly bands are not modelled.
- **Priors.** The LP uses 30 points either side per monthly return. A reader with a tighter
  prior narrows spans that no cell bounds, never below what the cells give.
- **Revisions.** A revised source row can change a past cell; both versions are then public
  (git history). The check runs on today's data only.
- **Closed books.** Their earlier cells stay in git history but drop out of the runner's
  recomputation (their lines are not replayed). Cells are quarter-aligned, so those past cells
  sit in past components and cannot combine with any new cell.

## 2. Salt secret

Every keyed digest (rows, detailed state), every commitment and every decision salt is now
derived from `PRIVATE_SALT_KEY`, a random 256-bit hex string, never from the market-data key
(`publish.salt_secret`, `publish.digest_key`). Rotating the market-data key changes nothing (a
test rebuilds the desktop ledger with a different market-data key and the same salt: it matches
the runner, every line reopens); the data vendor, which knows its own credential, can no longer
open a commitment. Changing the salt secret is a record break (no earlier private line reopens).
With the key set and the salt missing or malformed the runner refuses (exit 2) and names the
secret, never a value. The daily job passes it to the run and split steps. The desktop reads it
from the file `[private] salt_file` names in the gitignored `local.toml` (mode 600, outside every
repository; refused if readable by others); agents never open it.

**Owner ask** (also in `docs/data-sources.md`, "The switch", and item 2 of "Needs the owner's
hands" in next-steps.md): in GrimsVerk/GrimsTrade, three Actions secrets: `MARKETDATA_API_KEY` =
`<key id>:<secret key>` of the existing key; `MARKETDATA_API_CONFIG` = the JSON line in the
private registry; `PRIVATE_SALT_KEY`, made with this one command, run by the owner in his own
terminal with his own (admin) `gh` login, never shown to an agent:

```sh
(set -C; umask 077; mkdir -p ~/.config/grimstrade && openssl rand -hex 32 > ~/.config/grimstrade/private-salt.key) && gh secret set PRIVATE_SALT_KEY --repo GrimsVerk/GrimsTrade < ~/.config/grimstrade/private-salt.key
```

It writes a new mode-600 file (`set -C` refuses to overwrite one: a second salt would break the
record) and feeds that file to `gh secret set`; nothing prints the value. Then an agent adds the
path (not the value) to the desktop's `local.toml`: `[private] salt_file =
"~/.config/grimstrade/private-salt.key"`.

## 3. Smaller items

**(a) Closing a book.** When a book with private lines leaves `LIVE`, the next run appends one
line `{time, strategy, kind: "close", data_through, commitment}`, committing to {name, time, the
bars seen, the commitment of its last decision} (`publish.close_record`, `publish.closings`),
and writes nothing for it after that. The close record is rebuilt from the ledger alone, so it
reopens without prices (the desktop adds it to `openings.jsonl`); `ledger.in_force` skips it, and
a closed book's earlier lines are no longer replayed. Test: one close line, it opens, the next run
adds nothing.

**(b) Generic failure messages.** In private mode every public problem line is
`publish.generic(line)`: `<SYM>: a data problem`, `<book>: a problem with this book's decision`,
`reconcile: a check of the record failed`, `rates: a data problem`, or `a problem in the run`,
each followed by "(detail in the private ledger)". No count, day, amount or quoted exception. The
Actions log's failure stream goes through `publish.Generic` (stdout keeps the scrubbing of #444).
The desktop's rebuild writes the detail into `verify.jsonl`: revised rows (`row_problems`), lines
that do not reopen (`unopened`), and now the record checks (`reconcile`). Not rebuilt there: a
strategy's own exception text on the runner (the desktop re-runs the strategies when it reopens
lines, so a failing one shows in `unopened`). Test: the inverting review's case, "17 fills, the
replay has 18", becomes one generic line in `ledger/problems.jsonl` and in the failure stream; a
revised bar is a line naming the ETF only.

**(c) Classification from the code path** (`src/grimstrade/rulekind.py`). `strategies.DISCRETE`
and `CONTINUOUS` are now derived (`strategies.kinds(LIVE)`), not listed: the decide function's
source is parsed and every value derived from its history argument is followed (flow-insensitive
taint, fixed point). A book is discrete only if no such value reaches the returned weights:
prices may steer comparisons (`if`, `<`, a sort that picks names), weights are built from
constants and counts. Taint passes through arithmetic, calls with a tainted argument, elements,
attributes, containers, loop variables, formatted strings, `or`/`and`, a collection filtered by a
price comparison (its size and sums over it), and a counter grown under a price test. It stops at
comparisons, `not`, `isinstance`, the key of a subscript or `.get`, and `len` of an unfiltered
collection. Branches on closure constants are followed one way (`if cap is not None`: the Middle
preset is discrete, the Careful preset with the same closure is continuous). Anything not
modelled (nested functions or classes, `global`, `nonlocal`, attribute writes, `yield`, `await`,
unreadable source) is continuous. Known gap: called helpers are not read, so the size of a list a
helper returns counts as a count (xs_momentum's picks); `publish.state_label` still refuses any
weight that is not a fraction with denominator up to 120. The classes come out as #483 listed
them. `tests/test_rulekind.py`: eleven continuous rules written to slip past a hand list or a
runtime check (a weight capped at 1, rounded, through a string, through `or`, a dict, `*=`, a sum,
a nested helper, a walrus, the size of a filtered list, a counter) are all continuous, and adding
any of them to the live set under a yardstick-like name puts it among the continuous books.

## 4. Checks

**Public mode byte-identical to main.** Fresh local clones of `paper-trail` (no network), fixed
clock 2026-12-09T04:00Z, every request refused locally and logged, `GITHUB_SHA` and the three
secrets unset, the same research export as `repo` for both, code: `origin/main` (854ce87b) vs
this branch after merging it (af069ad7).
1. On the tip (afa9f9a2, "Daily run 2026-12-08T07:50Z"): the whole working tree after the run,
   stdout, stderr and the problem lines byte-identical; the 20 requests identical except Yahoo's
   `period2` (the wall clock).
2. Decisions exercised: the clone one run back (6cef9cbe, 2026-12-07), the new bars served from
   the tip's stored files (a local stand-in for `sources.fetch_from`), other requests refused: 12
   decisions written, the tree (bars, decisions, state, sources log, reports, problems,
   corrections), stdout, stderr, problems and the 12 requests (wall clock aside) byte-identical.

**Private mode with dummy keys:** the leak tests pass offline: `test_private_publish` (allowlist
now with the quarterly bands and the close line, non-interference, labels, opening),
`test_private_record` (salt file, rotated market-data key, close line, generic lines),
`test_private_weights`, `test_private_logs`, `test_publish`, `test_marketdata`,
`test_no_downloaded_data`, `test_rulekind`, and the new `test_leak_lp` (LP self-checks, the
idealised record, the starting schedule failing, the real-code record and its summary).

**Full suite** in five shards without `-n`, offline (at af069ad7; later commits are text only):
2,721 passed, 2 skipped, 4 xfailed, 0 failed. ruff, ruff format and mypy (strict) clean.

## Not built / follow-ups

- The withholding signal (section 1): priced or removed structurally; for the inverting review.
- Label flips in the LP (daily variables); one-sided, not modelled.
- A closed book's earlier cells are not re-derived by the runner (past components only).
- `report.rule_starts` reads a line's `reason`, which a private line does not carry, so in
  private mode `own_vol_70` stays in its fixed stretch in the reports (as in #483; not touched).
- An inverting review of this PR before the go, then the owner's three secrets.

## Inverting review 2 (fresh reviewer, 2026-12-08 night)

Offline only (`unshare -rn`), fake keys, a placeholder host, synthetic prices; nothing under the
key folder or the private ledger opened; no P2 request. Scratch scripts are not committed.

**Verdict: NOT READY for the secrets.** Two leaks under 1 point remain that the runner's check
cannot see: labels combined with the quarterly bands (finding 3, 0.17 points in 1 of 300
idealised two-year records, month-end labels only) and the withheld cell's dash (finding 2, the
dash names the withheld band: 0.54 points). Both need a CoS decision (proposals below). Two
leaks are fixed on the branch: the quarter that straddles the switch (finding 1, 0.03-0.21
points, about 2% of switch quarters) and changed cells (finding 4).

| Attack | tightest bound reached (points) | status |
|---|---|---|
| 1. the LP's own model: the switch quarter | 0.03 (a week of private returns), 0.21 (switch a month before the quarter end) | fixed |
| 1. stronger weights, crypto months, spans over 12 months, books sharing one ETF | nothing beyond the record's 1.11 raw / 1.5 after the check; the shared-ETF case is where cells get withheld, see 2 | - |
| 2. a withheld cell's dash | 0.54 (2 of 4 withheld cells under 1) | open (keyed decoys proposed) |
| 3. labels plus quarterly bands | 0.17 (labels alone 1.64) | open (three options) |
| 4. a revised row, a reopen failure, a closed book: two versions of a cell | about the revision's effect on the cell (hundredths of a point), by reasoning | fixed (cells frozen) |
| 5. rule kind: a continuous rule passed off as discrete | 0.17 by construction (a 120-step ladder), needs a code change | open (strict xfail tests) |
| 6. deployment | fails closed for the table; an infeasible LP freezes the page; public mode now installs scipy | notes |

**Finding 1 (attack 1, the LP's own model): the quarter that contains the switch.** The runner's
LP treats every month as unknown, but the months before the switch are public (the frozen bars on
`paper-trail`). In the quarter that contains the switch every P2 book's band therefore constrains
only the post-switch part, as if all of them were published over one short period. Idealised
(the CI model's books and weights, 400 draws, the reader folding the public months into the known
part, cells as the runner admits them at 1.5 points): switch at the start of the quarter's last
month, narrowest 0.21 points, 2.25% of draws under 1 point, nothing withheld; switch after its
first month 0.25% under 1. With the whole period short (a week of private returns), 3.75% under
1 point, narrowest 0.03. The runner's check does not see it.
**Fixed** (`weekly.candidates`): a month whose two closes are in the bars the branch shows is
folded into the cell's known part, and a P2 book's quarter that straddles the switch is never
published (a dash for every such book, decided from the dates alone, so the dash says nothing
about the value). Test: `test_a_quarter_that_straddles_the_switch_is_a_dash`.

**Finding 2 (attack 2): a withheld cell can say as much as the cell.** For each cell the runner
withheld on 2,400 idealised quarters (six seeds x 400; the CI model), every other band value of
that cell was tried against the cells the check had kept before it: the reader learns the cell
lies in the union of the bands that would also have been withheld. All 4 withheld cells (1 per
600 quarters) had exactly 2 feasible bands of which exactly 1 cut, so the dash names the band:
the reader's bound is the withheld cell's own, 0.54, 0.58, 1.11 and 1.19 points (two under 1).
Withholding by value does not protect what it withholds. Proposed fix (structural, for the CoS):
**keyed decoys**: withhold each P2 cell also with a fixed small probability from a coin keyed by
the salt secret (HMAC of book and period; unknown to the reader, independent of the value). At a
2% decoy rate a dash is a check withholding with probability about 1 in 120, and the set of
bands a dash allows is every feasible band. A fixed or date-only schedule does not help (the
reader can tell its dashes apart); withholding only if every feasible band would cut withholds
almost everything (the record above).

**Finding 3 (attack 3): labels plus quarterly bands break 1 point.** Model: monthly log returns,
two years of public history then two private years (switch at a quarter boundary), the CI
model's books with weights from the real signals (the Middle preset's trend in/out from each
asset's 12-month return, the momentum book's six cohorts from the real top-two picks by 6-month
return), and only the month-end labels as half-spaces (trend: the 12-month return above zero or
not; picks: every pick's 6-month return at least every non-pick's; the pre-switch months and the
coins public). 300 records:

| what the reader uses | narrowest span (points) | records under 1 point |
|---|---|---|
| quarterly bands only (what the runner checks) | 2.33 | 0 of 300 |
| labels only | 1.64 (SPY, Jan-May of the first private year) | 0 |
| bands and labels | **0.17** (SPY, the first private quarter) | 1 of 300 |

The labels alone come within 0.64 points of the line, and with the bands one record in 300 goes
to 0.17 points. In the first private year the trend rule's thresholds are public closes (the
same date a year before) and the momentum book's are public coin returns, so a label is a
one-sided bound on a P2 level at a known number; at a quarter end it cuts the quarter's band.
Daily labels (more one-sided facts) are not modelled, so this is a lower bound on the reader.
The runner's check does not see labels. Structural, for the CoS: (a) each discrete rule with a
price-dependent label states its label's half-spaces (`implies(label) -> linear constraints on
log returns`, hand-written per rule, tested against the rule), and the runner's LP includes
them; or (b) the discrete books publish their labels only at a coarser cadence (e.g. at quarter
ends, which the LP can then include as above); or (c) no labels for books whose label compares
a P2 price with anything but itself (the trend and momentum books become label-less, like the
continuous ones). (c) is the only one that needs no new modelling.

**Finding 4 (attack 4): a changed cell, and a closed book.** The runner recomputed every cell on
every run: a revised source row, a line that no longer reopens, or a closed book leaving the
check could change a published cell or let a withheld one through, with both versions in the
branch's history. Two versions of a cell that straddle a band edge pin its value to within the
revision's effect of the edge (a one-row revision of a few cents moves a quarter's return by a
few hundredths of a point). **Fixed** (`weekly.published_cells`): a cell the previous page
shows keeps its text, a dash included; in the check its slab spans its old and its new band.
Test: `test_a_published_cell_keeps_its_text`. Not covered: cells older than the page (four
quarters) are not republished, so they cannot change in public.

**Finding 5 (attack 5): a rule made of many clean comparisons is "discrete".** `rulekind` treats
every comparison as clean, so it cannot bound how many a rule makes. Three rules the analysis
calls discrete and `state_label` accepts: a ladder (`for i in range(120): if r > t_i: k = i`;
the loop index assigned under a price test), a bisection (`while`), and a list of comparisons
read with `.index(False)`. Each publishes a 20-day return to a sixth of a point in its label
(`SPY 37/120`). The record's claim that a continuous rule can never be registered as discrete
does not hold for such rules. They need a deliberate code change and review, so this is not a
live leak, but the classification is not the safeguard it is described as. Added as strict
xfail tests (`test_many_comparisons_are_continuous`). Structural: the same remedy as finding 3
(labels in the LP, or no labels for books whose label compares a P2 price with anything but
itself) closes it whatever the classification says; a cheaper partial guard is to make a price
comparison inside a `while` or inside a loop or comprehension over anything but the assets
unsupported (continuous) — it would also reclassify the crypto reversion book, whose RSI loop
compares prices (no P2 effect: coins only).

Salt, commitments, close line, generic text: nothing new. The salt key is one HMAC key for row
digests and decision salts, domain-separated by the salt label (a row line cannot begin with it);
an opened salt reveals neither the key nor another salt; the close line carries dates and a
commitment only. A book's problem line still says on which days that book failed (an event, not
a level); only a mis-registered rule could make that price-dependent (finding 5's rules would
not fail: their levels are small fractions). Uncaught exceptions in the `split` step print a
raw traceback (not through `Generic`); nothing there formats a price today.

**Finding 6 (attack 6): deployment.** (a) A failed LP check fails closed for the table: in
`run`, `render_public` is evaluated before `write_text` opens the file, so the old page stays;
the exception goes through `Generic`, the run exits 1, and the split and commit steps still
commit the day's decisions with the old page. But an infeasible LP (e.g. a true monthly return
beyond the 30-point box, or data that contradict a pinned cell beyond its hull) raises on every
run, so the page then stays frozen until someone acts: a liveness issue, not a leak. (b) scipy
and numpy are now installed by `uv sync --locked --no-dev` on every run, public mode included,
though only private mode imports them: a failed install now stops the public run before it
starts (no commit that day). The uv cache keyed on `uv.lock` makes that unlikely. Option for the
lead: an optional extra installed only when `PRIVATE_RECORD` is true.

Smaller model notes (not fixed): the LP uses each book's mean weight per month, folding the rest
into the known part from the true path; a reader with daily weights sees different combinations
(sub-month periods), which the LP does not check. A warm-up book's fixed stretch that ends inside
a quarter would get the restarted book's weights for its last months (`weights.get(base)`); it
cannot happen in private mode today (the rule start is read from a `reason` private lines lack).

**Public mode, main vs branch** (2bd41a9f vs the branch's code at 52693d1a, `src` as at its head; fresh local clones of `paper-trail`,
offline, fixed clock 2026-12-09T04:00Z, every request refused, the branch's code export as
`repo` for both): on the tip (afa9f9a2) and one run back (6cef9cbe, the new bars served from
the tip's files, decisions written): working trees, stdout, stderr, problem lines and requests
(Yahoo's wall-clock `period2` aside) byte-identical.

**Checks after review 2's changes:** the full suite in four shards without `-n`, offline: 2,733
passed, 2 skipped, 7 xfailed (the three new strict xfails among them), 0 failed; ruff, ruff
format and mypy (strict, `src`) clean.
