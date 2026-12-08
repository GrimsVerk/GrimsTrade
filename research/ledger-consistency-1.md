# ledger-consistency-1: the research record recounts cleanly; the leftovers are bookkeeping, not count errors

Lane `ledger-consistency-1` (desktop lead 2, 2026-12-08 evening). Branch `ledger-consistency-1`
from `main` e1ba0e5a. Report-only audit of the record's internal consistency: no statistic, no
card, no `tries.md` row; counts unchanged. Code `research/lib/ledgerconsistency1.py` (stdlib,
reads only), tests `tests/test_ledgerconsistency1.py`.

## In plain words

The headline counts can be rebuilt mechanically from `research/gate-null.md` alone and they
match what the record states: **141 mechanisms, 30 tested by a strategy, 112 gates, seven
kill-only passes**. Every gate's verdict agrees across `gate-null.md`, its `tries.md` row and its
record. What is untidy is bookkeeping: rows and a heading copied by merges, a table that stops
at W79, a planned output never written, and the oldest 22 gates (before 2026-11-20) that by the
rule of their time have no `tries.md` row or card file of their own. The project-wide register
and the daily ledger give different try counts (5,818 against 5,880 research tries now) because
they count different things on purpose; the gap is fully accounted for below. One safe fix was
applied (two stale copies of a `next-steps.md` entry removed); everything touching append-only
history is a proposal for the lead.

## How the recount works

- **Gates**: every row of the verdict table in `gate-null.md` ("Gate (run, branch)", 79 rows
  from `ann-1` through R64), plus every gate id in a "Count after <ids> (...)" heading that is
  not in the table (33 more: W80-W111 without W92 and W94, R99, R106, R111). Unused ids (W42,
  W52, W67, W92, W94) have neither, so they cannot be counted by mistake. Result **112**.
- **Mechanisms**: from the record's anchor (summary-6, #191: 101 mechanisms, 29 tested, 28
  gates, the first 28 table rows), +1 for each later gate classified new, +1 for each
  strategy-only step of the recount-1 table. Classification, first match wins: recount-1's table
  (the lead's calls), the gate's own heading ("W95 under W23's mechanism, W96 new", "counted
  under ...", "two new mechanisms"), the table row ("counted under"), the section text ("W18 was
  counted since wide-8"); replications (R..) and W41n never new. Result: 39 new gate mechanisms
  after the anchor plus BAB (#416) = **141**; tested **29 + 1 = 30**.
- **Kill-only passes**: gates whose own verdict in `gate-null.md` is a pass: W32, W36, W45, W53,
  W73, W99, W111 = **7**, each with its replication gate (R32, R36, R45, R53, R73, R99, R111).
- The recount is a tool, not a gate (lead's call at review): gate PRs now land with only a gate
  row and leave the count section to a summary lane, so the recount may run ahead of the last
  stated "<m> mechanisms, <t> tested by a strategy, none passed; <g> gates". The test
  `test_the_real_record_recount_is_a_tool_not_a_gate` only checks that the recount is never
  below that statement and prints the difference; the script prints it too.
- Review addition: gates that landed with only a row in an appended recount-1 style table
  ("| Step | PR (lane) | Classification (lead's call) |", e.g. R106b) are read as gates, and
  `unlisted_gates` lists gate ids that have their own `tries.md` row but no entry in
  `gate-null.md` at all.

| Count | Stated (SUMMARY.md, gate-null.md "Count after R111") | Recounted | Agree |
|---|---:|---:|---|
| Mechanisms | 141 | 141 | yes |
| Tested by a strategy | 30 | 30 | yes |
| Gates | 112 | 112 | yes |
| Kill-only passes | 7 | 7 | yes |

## Per gate: rows, cards, records, verdict words

For each of the 112 gates the script looks for its `tries.md` row(s) (Variant cell starting with
the gate id, not a `shown` cell; for older gates also rows whose Idea is the gate's short name),
the card `research/cards/<run>.md` (or a card the table row names) and the record
`research/<run>.md`, and reads the verdict word in each.

- **Verdicts agree everywhere they can be read.** 86 gates have a row with their id and 10 more a
  row under their short name; for all 96 the row's verdict (first PASS/FAIL word) equals
  `gate-null.md`'s. All 112 have a record; the script's heuristic agrees for 104 records, and the
  remaining 8 (ann-1, weather-1, R32, W41n, W60, W61, W68, W108: verdict words beyond the window
  or worded "dead") were read by hand and agree.
- Rows with a gate id that are not the gate row (W59, W60, W61, W64, W72, R64, W99) are post-review
  notes, corrections and a dry run, each saying so in its text; no verdict conflicts.

## Findings

Safe = may be applied without touching append-only history (`tries.md` rows, frozen cards,
count statements already written). Every "proposal" is for the lead; nothing of it is applied.

| # | Finding | Where | Proposed fix | Safe under the append-only rules? | Applied |
|---|---|---|---|---|---|
| 1 | The four headline counts recount exactly (table above) | `gate-null.md`, `SUMMARY.md` | none; the new test guards it | - | - |
| 2 | Verdict words agree for every gate across `gate-null.md`, `tries.md` and records | 112 gates | none | - | - |
| 3 | The W105 rows stamped 2026-12-08 00:47 (pick note, gate row, count note) appear three times each: lines 5793-5795, 5797-5799, 5805-5807 (6 extra lines) | `tries.md` | leave them; all are `note` rows, the register counts exact duplicates once (eng-register-n) and the ledger counts by (idea, variant) once, so no count moves | deleting rows is not; leaving them is | no (known, documented by recount-1) |
| 4 | 36 more exact duplicate lines: 12 baseline rows of 2026-11-12/13 (`vol-calm@`, `tsmom12@` on three non-US indices) logged 2-7 times in the same minute | `tries.md` lines 143-1044 | leave; register ignores exactly these 42 copies (36 + 6), matching `BAR.md`'s "42 ignored" | leaving them is | no |
| 5 | Empty duplicate heading "Count after W105" (line 1682, the version carrying the lead's call) directly above the proposal-era heading (line 1684), whose body holds the after-call paragraph and then an orphaned "As proposed: 138 mechanisms ... 101 gates" paragraph | `gate-null.md` | merge the two headings into one (keep line 1682's text, drop line 1684's line) and prefix the orphaned paragraph with "(The card's proposal, before the lead's call:)" | no: edits a written count section | no (proposal) |
| 6 | The policy-surprise-1 DONE entry was in `next-steps.md` three times; two copies were stale (without the lead's calls) | `next-steps.md` | delete the two stale copies, keep the complete one | yes: working file, not history | **yes** (ad6f3c5e) |
| 7 | The verdict table stops at R64: the 33 later gates (W80-W111, R99, R106, R111) are only in "Count after" sections; the paragraph under the table still says "all 78 gates" while the table has 79 rows (R64 added without updating it) | `gate-null.md` | a summary lane appends the 33 rows (verdict, placebos, statistic, run) and rewrites the paragraph's count; the recount script already reads both places | an edit of a living table, not of a count statement: the lead's call | no (proposal) |
| 8 | 16 gates have no `tries.md` row at all and 22 no card file: ann-1, critical-slowing, W3, W12-W17, W19, seasonal-20y, W20-W24 (no row, no card), W25-W28 and weather-1/2 (screen rows under their idea names, cards inside their records; `seasonal-20y` has `cards/seasonal-20y.md` for its strategy form) | `tries.md`, `cards/` | none needed: the rule of the time said so (`wide-10.md`: "A gate is descriptive: no `tries.md` row, no card"), and the register's N for a pick counts no gate row anyway. Optional: one appended `note` row per missing gate pointing to its record, so every gate has a row | appending rows is allowed, but it adds 16 register entries: the lead's call | no (proposal) |
| 9 | Gate id W34 is on two rows: `panic-words` (W34) and `solar-max-recession`, logged as provisional W34 and renumbered to W35 at merge | `tries.md` lines 4180, 4181, note 4193 | none: the renumber note row explains it | - | - |
| 10 | Broken relative links: none in `research/*.md`, `research/cards/*.md` or `next-steps.md` | | none | - | - |
| 11 | Backticked file references that do not exist: two. `rl-6.md` names `research/cards/slow-carry.md` only to say it was not written (fine). `gate-power.md` lists `research/results/gate-power.md` as an output, never written: the lane was cut off on 2026-11-19 (commit 27c93472) after W25 only (`results/gate-power-w25.md`) | `gate-power.md` | one status line at the end of `gate-power.md`: cut off after W25, result in `results/gate-power-w25.md`, other gates not run | `gate-power.md` is the lane's pre-registered plan (card-like): the lead's call | no (proposal) |
| 12 | 13 cards are never named in `tries.md`: `parked-gates-1`, `parked-gates-1b`, `wide-31b`, `wide-33b`, `wide-35b` (rows logged under the gates' idea names), `fast-reentry-2`, `insure-era`, `yt-1` (rows under their ideas: `fast-reentry`, `insure-2`, the eight rule names), `halving-score-1` (a forward score of an already logged try), `eng-divwire-1`, `eng-runner-1`, `p8-exit-1`, `p8-resource-1` (engineering and data lanes, no tries by nature). No orphan rows: every `cards/<x>.md` a `tries.md` row names exists | `cards/`, `tries.md` | none | - | - |
| 13 | Count sections written while PRs merged in parallel state other counts (W105, W107-W110: 138-140 mechanisms, 101-110 gates) | `gate-null.md` | none: recount-1 supersedes them and says so; this lane's recount agrees with recount-1 plus R111 | - | - |
| 14 | Register and ledger try counts differ (next section) | `research/register/`, `ledger/research_tries.jsonl` on `paper-trail` | none: two counts by two documented rules | - | - |

## Lead's calls (Desktop lead 2026-12-07, at review of #466, reversible by the owner)

- The recount is a tool, not a gate (see "How the recount works"); applied in this PR.
- Proposals 1 (merge the duplicate "Count after W105" headings, finding 5) and 4 (note rows for
  the 16 early gates without a `tries.md` row, finding 8): declined; history stays as written.
- Proposals 2 and 3: done by the next summary lane, as appends only: a fresh complete verdict
  table appended with the next count section (finding 7), and a status line appended to
  `gate-power.md` (finding 11).
- The removal of the two stale duplicate DONE entries in `next-steps.md` (finding 6) stands:
  `next-steps.md` is a working file, not a ledger.

Recount on `main` 7e3ab934 at review (after W112 (#462) and R106b (#451) landed without count
sections): **141 mechanisms, 30 tested by a strategy, 113 gates, seven kill-only passes**; last
stated headline 141 / 30 / 112 (R111), difference (0, 0, +1) = R106b's table row. W112
`cfo-survey` (lead's call: new mechanism) has a `tries.md` row but no entry in `gate-null.md`
yet, so the recount cannot see it (`unlisted_gates` lists it); with it, 142 / 30 / 114, which is
what R106b's row states. The next summary lane's count section must add W112. Later on `main`
7733302c (after W113 #453, W114 #461, W115 #476, W116 #471), with the script also reading the
one-row verdict tables that gate PRs now append under their own "## W<n>" heading: **143
mechanisms, 30 tested by a strategy, 116 gates** (W113 under W36's, W115 and W116 new, each the
lead's call); `unlisted_gates` lists W112 and W114 (both lead's call: new mechanism), which have
`tries.md` rows but no `gate-null.md` entry. With them 145 / 30 / 118, consistent with R106b's
stated 142 / 114 plus W113-W116. The next summary lane's count section must add W112 and W114.

## Register against ledger

Computed read-only on the fetched remotes (2026-12-08 evening; `paper-trail` last written by the
daily run at 07:50 UTC). Both read every remote branch's `research/tries.md`.

| Count | Value | Rule |
|---|---:|---|
| Register entries (`grimstrade.register`, census plus the committed register) | 5,860 | one per dated line, largest k on any branch |
| Register distinct tries (exact duplicates once) | 5,818 | `BAR.md` at 11:03 said 5,781; branches pushed since add rows |
| Register N for a new pick (selectable + search at stated N + live) | 1,448 at 11:03 | what the pick bar uses |
| Ledger research tries (`ledger.research_tries`, visible plus the record's floor) | 5,880 | distinct (idea, variant) + tried ideas without a row |
| Ledger total "strategies tried" (+ 12 live names) | 5,892 now; the reports on `paper-trail` say 5,847 (07:50 run) | what the daily reports' deflated Sharpe uses |

The 62 between 5,818 and 5,880, exactly:

| Step | Change | Why |
|---|---:|---|
| Register distinct rows | 5,818 | |
| Rows sharing an (idea, variant) key with another distinct row | -121 | the ledger keys on (idea, variant): a variant re-run with other numbers, dates or period is one try there (DECISIONS 2026-11-12: "a held-out run of a variant already counted is not a new try") |
| Keys read differently by the two parsers | +27 | the ledger reads a misshapen row (a bar inside a cell) as its whole line and also reads the committed register file (30 ledger keys not in the register, 3 the other way; DECISIONS 2026-12-07, eng-rows-1) |
| Ideas in `ideas.md` past `new` with no row | +145 | the ledger counts a tried idea without a logged variant as one try; the register reads only `tries.md` |
| Keys only on the record's floor | +11 | append-only `ledger/research_tries.jsonl` keeps keys no longer visible: the three old cut keys of misshapen rows (DECISIONS 2026-12-07, accepted over-count) and earlier wordings of one table's rows |
| Ledger research tries | **5,880** | |

So they disagree because they count different things, each as documented: the register counts
logged lines and derives the pick bar from the selectable ones; the ledger counts every (idea,
variant) of any kind, notes and count notes included, plus tried ideas, and never forgets a key.
The ledger's number is the larger, the direction DECISIONS 2026-11-12 asks for ("overcounting
only makes us more cautious"). Neither is wrong; nothing to fix. One observation for the lead:
the daily reports' deflated Sharpe uses about 5,900 trials while the pick bar uses N 1,448 (N_eff
656); the reports say "strategies tried", which overstates what a `note` row is. A wording change
in the report ("tries logged, of any kind") would remove the ambiguity; not done here (runner
code is out of this lane's scope).

## Files

- `research/lib/ledgerconsistency1.py`: the recount and the duplicate, orphan and link checks;
  `uv run python -I research/lib/ledgerconsistency1.py` prints the audit of the checkout.
- `tests/test_ledgerconsistency1.py`: synthetic texts for every rule above, plus a check that the
  real record's recount is not below its latest stated count.
- `next-steps.md`: two stale copies of the policy-surprise-1 DONE entry removed (finding 6).

Nothing else edited. No data read, no download, no statistic, no `tries.md` row.
