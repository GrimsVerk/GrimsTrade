# eng-register-n: search rows at their stated N, exact duplicates once (2026-12-08)

Engineering lane (Lane queue 5(i); from recount-1 in `research/gate-null.md`). No strategy or gate
tested, no try row, no past verdict re-scored. Changes `src/grimstrade/register.py` (counting only;
the register file `research/register/tries.jsonl` keeps every id it had, as before) and
regenerates `research/register/BAR.md` on `main` 4bb9f923 plus every fetched remote branch.

## 1. The two rules

**Search rows at their stated N.** Before, N for a new pick = selectable rows (`variant` or
`baseline`, period `train`) + live strategies, so a `search` row (one row for a whole automated or
published-signal search, `tries.md` header, kind added by evo-1) added nothing, not even 1. Now
N = selectable + the sum of every `search` row's stated N + live. Every period counts (all six
rows so far are `train`; a search is not a pick either way, but its N is the number of trials it
looked at).

How a search row states N today: only in free text in the Variant cell. All six existing rows
(every branch, not only `main`) contain the phrase `counts as <N> tries` exactly once, beside an
`N = <N> ...` phrase that varies in wording. The register reads the first, with one rule:

- **Convention for new `search` rows (from this PR):** the Variant cell states N exactly once as
  `counts as <N> tries` (digits, commas allowed, N >= 1), anywhere in the cell. The register's
  regex: `\bcounts as (\d[\d,]*) tries\b`.
- A `search` row with no such phrase, two of them, or N = 0 stops `python -m grimstrade.register`
  with a `RegisterError` naming the row: it must not silently count as 0 or 1. Since the register
  reads every pushed branch, a malformed row anywhere stops regeneration until a corrected row is
  appended (the old row stays; append-only).

The six rows: osap-bar-1 208; aqr-century-bar-1 Value 9, Momentum 9, Carry 6, Defensive 7,
Multi-style 9 (40). Sum 248, as the lead accepted.

**Exact duplicates once.** Before, a line appearing k times on one branch was k tries (the
"re-run logged twice" rule). Now rows identical in every cell (compared after stripping, so two
lines that differ only in spacing are also one row) count once, the first by time and id; the
others stay in `tries.jsonl` (the register only grows) and are reported in `BAR.md` as "Exact
duplicate rows ignored". A row that differs in any cell (a re-run with other numbers, another
minute) still counts. `moments.jsonl` lines for an ignored id stay valid but are not counted in
the measured rows. Reason: a configuration re-run on the same data in the same minute with the
same numbers, or a row a merge copied, gives no extra chance to select; it is the same trial.

## 2. The regenerated register (rows through 2026-12-08 11:03, 339 remote branches; main 4bb9f923)

| | Before (main's rule, read-only, recount-1) | After |
|---|---:|---:|
| Register entries (`tries.jsonl` lines) | 5,822 | 5,823 (no id dropped; file only grows) |
| Distinct tries counted | 5,822 | 5,781 (one row pushed since) |
| Exact duplicates ignored | 0 | **42** |
| Selectable rows | 1,224 | 1,188 |
| Search rows, stated N | not counted | 6 rows, 248 |
| Live strategies | 12 | 12 |
| **N for a new pick** | 1,236 | **1,448** |
| N_eff (measured rho 0.5471, A.3, family-capped) | 560.3 | **656.3** |
| Pick bar z (DSR 0.95, difference form) | 4.73 (4.7315) | **4.78 (4.7783)** |
| Edge over `tsmom12`, close / far rule | +0.31 / +0.57 | +0.31 / +0.57 |
| Bonferroni p at N_eff | 8.9e-05 | 7.6e-05 |

(The committed `BAR.md` on main still showed N 1,189 / N_eff 539 / z 4.72 from 00:30; rows pushed
since then account for 1,189 -> 1,236.) `moments.jsonl` and `trials.json` were not re-estimated
(`register2.py estimate` not run): rho and the ONC count are the committed ones, as in recount-1.

**Why 1,448 and not the 1,484 recount-1 expected.** 1,484 = 1,236 + 248 with duplicates still
counted. The 42 exact duplicates are not only the three W105 note rows (6 extra copies, `note`,
N unaffected) but also **36 selectable baseline rows**: `baselines` re-runs of `vol-calm` and
`tsmom12` on GDAXI, FTSE and N225 logged 2 to 7 times in the same minute with identical numbers on
2026-11-12 01:53 / 02:00 and 2026-11-13 01:44 / 05:49 (e.g. `tsmom12@GDAXI` at 05:49, seven
identical rows on `main`). Under the brief's rule (identical in all eleven cells = one try) they
count once, so N = 1,484 - 36 = 1,448. If the lead prefers to keep identical selectable re-runs
as separate tries and drop only non-selectable copies, N would be 1,484 (N_eff 672.7, z 4.7855,
4.79): the bar differs by 0.007 in z between the two choices.

**Lead's call (Desktop lead 2026-12-07, after review): applied as built.** Exact duplicates
(identical in every cell) are logging artefacts and count once, so N = 1,448 (N_eff 656, pick
bar z 4.78). The 1,484 alternative (identical selectable re-runs kept, z 4.79) is recorded above
for transparency only; z differs by 0.007. A fresh review re-counted from `tries.jsonl` and
`tries.md` by an independent script: 1,188 + 248 + 12 = 1,448; 42 duplicates = 36 `baselines`
copies (3 indices x (1 + 1 + 4 + 6)) + 6 W105 note copies; the six search rows give 208 and
9 + 9 + 6 + 7 + 9. The daily runner does not import the counting code (it reads only
`register.cells` and `register.COLUMNS` from the committed `tries.jsonl`, in
`ledger._split_by_a_bar`), so the new `RegisterError` cannot stop a daily run; an offline dry run
on a local copy of `paper-trail` gave identical outputs for `main` and this branch (timestamps
aside).

## 3. Past verdicts

No past verdict flips. The pick bar moves from z 4.72 (the value every past card quoted; 4.73
by recount-1's count) to 4.78 (4.79 under the alternative). Raising the bar can only turn a pass
into a fail, and no candidate has passed the pick bar (`SUMMARY.md`). The highest deciding
pick-bar z on record is bsv-bar-1's `trend-plus-styles-ew` at 1x costs, z +3.80: 0.98 under the
new bar. Descriptive, non-deciding lines that do cross: aqr-century-bar-1's international
stock-selection multi-style is "above the pick bar only gross" at z 4.77, which is just under
4.78 now (gross never decided, verdict unchanged: fail); bsv-bar-1's break-even cost
(`trend-plus-styles-ew` reaches the pick bar at 0.48x the cost priors) would be slightly lower at
4.78 (not recomputed). The mechanism bar (0.10 / mechanisms) does not use N and is unchanged.

## 4. Tests

`tests/test_register.py`: a search row counts at its stated N (commas parsed, BAR.md rows); a
search row without one parseable N stops the register (four cases: no N, `N = 40` only, N = 0,
two N); exact duplicates count once and are reported (same cells with different spacing also
merge; a one-cell difference does not; a duplicated search row counts its N once); a moments
line of an ignored duplicate is valid but not counted; the real ledger: every `search` row in
this checkout's `tries.md` parses (osap 208; aqr 6, 7, 9, 9, 9) and the committed register gives
search N >= 248 and >= 42 duplicates. The existing fixture's twice-logged row C is now one try
(N 7 -> 6 in the old expectations). All offline.

## 5. Follow-ups

- `research/register2.py` weights families by their share of selectable rows read straight from
  `tries.jsonl` (with duplicates); a small skew from the 36 baseline copies. Not changed here.
- The `tries.md` header's `search` bullet does not yet name the `counts as <N> tries` phrase
  (header left untouched to avoid edits to the shared ledger file); the protocol pointer and this
  record carry the convention. A summary lane may add it to `research/README.md`'s row format.
