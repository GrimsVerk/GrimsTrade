# register-redact-1: hash-keyed redaction of a research key, register and record (2026-12-08)

Engineering change (runner and register tooling), built on `trail-privacy-1` (#485; this branch
starts from it, so #485 merges first). No strategy or gate tested, no try row, counts unchanged.
Decision: `docs/DECISIONS.md` (2026-12-08, `register-redact-1`). Nothing below quotes or
describes the redacted text: ids, hashes and counts only.

## Problem

A research row pushed on a lane branch (register id `07292d37170ff6ea-1`, a note row of
2026-12-08 22:20, later relabelled on its branch) named a source that is private now. The
register on main (`research/register/tries.jsonl`, line 5,894) kept its text, because the
register only grows; `tests/test_no_downloaded_data.py` (run with the private registry) failed on
main at that line. The daily runner reads research rows from every branch's register, so the
text would also have gone into `paper-trail`'s `ledger/research_tries.jsonl`.

## Change

- `ledger.REDACTED_KEYS`: a list in code holding, per key, only hashes: `key` (SHA-256 of the
  variant as the record keys it: stripped, lower case, a row split by a literal bar keyed by its
  whole line, `ledger.register_key_variant`), `row` (the register id), `redacted` (SHA-256 of the
  redacted register line) and `stage`. The id is #485's rule: `src-` + the first 12 hex of `key`.
  One entry: id `src-e5cc396fdfef`, stage 1 (stage 0 = #485's video links).
- Record: `ledger.opaque_variant` maps a listed variant to its id as it maps a video link, so
  `_visible_research`, `_recorded_research`, `record_research` and the runner's migration
  (`run_daily.privacy_migration`, one `privacy-ids` corrections line, idempotent) all use it.
  `ledger.check_append_only` accepts, for `ledger/research_tries.jsonl` only, a child that starts
  with the redaction of its parent through stage k (stages 0..k all applied, each in full) for
  some k; #485 accepted exactly stage 0. So #485's own migration commit, a later commit with this
  one, or both at once each pass; a stage applied in part, a listed key without the video links,
  another id, another field, a dropped line, or the same change in another record file are still
  refused (tests).
- Register: `register.redact` keeps a listed row's id, time, idea, kind, period, dates and Sharpe;
  its Variant becomes the id and its line is rebuilt from those cells (the last three `-`). It
  checks the old row against `key` and the result against `redacted` and stops on a mismatch.
  `regenerate` applies it after the merge of every source (disk, every branch's register, every
  branch's `research/tries.md`), so a branch or an old register that still shows the text maps to
  the same row. `read_register` accepts a redacted row only if its hash matches the list.
- The private map old text -> id is in the private registry directory (`register-redact-1-map.toml`),
  not in this repo.

## Did the text reach `paper-trail`?

No, not yet; it would at the next daily run. The row reached main's register at 22:30 UTC on
2026-12-08 (commit 2083a3b0); the last daily run wrote `paper-trail` at 07:50 UTC that day
(tip afa9f9a2, unchanged at the time of writing). In that tip the key's hash matches 0 lines of
`ledger/research_tries.jsonl`, and the id 0 lines. A dry run of today's main code on a copy writes
it (1 line, below). Note for future scans: the record keeps variants in lower case, so a
case-sensitive guard word does not find it there; the hash does. Other guard hits in the record:
8 lines of `ledger/research_tries.jsonl`, from other patterns than this key and from rows that
predate the guard (main's register has 61 such rows above the guard's start line); 0 in every
other file. They are outside this change (follow-up below).

## Before and after

Frozen snapshot of 403 remote refs (main 854ce87b, `trail-privacy-1` aa4a1706, this branch
20d5decf); fresh copy of `paper-trail` at afa9f9a2; every run inside `unshare -rn`, fixed clocks,
every request refused locally; nothing pushed.

**Register** (`python -m grimstrade.register`, no fetch), main's code (A) and this code (B) on the
same refs: both write 5,899 lines (5,857 distinct tries, 1,195 selectable, 9 search rows at N 554,
12 live, 42 exact duplicates); the files differ in exactly one line, the listed row (same id, same
position), ids in the same order, 5,899 distinct; BAR.md byte for byte identical: N for a new pick
1,761, N_eff 798 (measured rho 0.55), pick bar z 4.84. Committed: B. Against main's committed
register the regeneration adds 4 rows from lane branches pushed since (both codes alike).
`tests/test_no_downloaded_data.py` with the private registry: failed on main (1 line), 7 passed on
this branch.

**Record and counts** (`report.count_tries`, `ledger.research_tries`, register summary):

| Count | Before, main code | Before, this code | Day 1, main code | Day 1, this code | Chain day 3, this code |
|---|---|---|---|---|---|
| Research tries N | 5,921 | 5,921 | 5,921 | 5,921 | 5,921 |
| Scoreboard N | 5,933 | 5,933 | 5,933 | 5,933 | 5,933 |
| Research Sharpes (count; digest) | 678; 09b5f3e4 | 678; 09b5f3e4 | 678; 09b5f3e4 | 678; 09b5f3e4 | 678; 09b5f3e4 |
| Register N; N_eff; pick bar z | 1,761; 798.104; 4.8353 | same | same | same | same |
| Record lines; distinct keys | 6,020; 6,020 | 6,020; 6,020 | 6,111; 6,111 | 6,111; 6,111 | 6,111; 6,111 |
| Lines with the old key / with its id | 0 / 0 | 0 / 0 | 1 / 0 | 0 / 1 | 0 / 1 |
| Video-link lines | 8 | 8 | 8 | 0 | 0 |

(The snapshot holds lane branches not yet merged, so N is above main's BAR.md; what matters is
that it does not move.)

**Daily dry run** (public mode, clock 2026-12-09T04:00Z): main (A), this branch (B) and this
code on main's tree (B2, the old register text still visible): stderr, the 11 problem lines (all
refused fetches) and the 20 refused requests identical in all three; stdout identical but for the
migration line in B and B2 (8 replaced: the video links; the old key is not in the record yet,
it arrives as its id). Record trees: B = B2; A vs B differ only in `ledger/research_tries.jsonl`
(B = the redaction of A through stage 1, byte for byte, 9 lines) and `ledger/corrections.jsonl`
(+1 `privacy-ids` line).

**Chain as the merges are planned** (each day committed as the runner would): day 1 main code
(writes the old key), day 2 `trail-privacy-1`'s code (8 replaced, stage 0), day 3 this code
(1 replaced, stage 1; corrections line count 1, no text), day 4 this code (no migration line, no
change to either file). `check_record` passed at the start of each run; the final record equals
the one-step redaction of day 1 byte for byte; `check_append_only` passes with this code
(13 changing commits). Main's code and `trail-privacy-1`'s code both refuse the final record
(expected: the rollback caveat below).

**Checks**: ruff, format, mypy (390 files) clean; full suite in 3 file shards without `-n`
(inside `unshare -rn` with `lo` up): 2,718 passed, 4 xfailed, 0 failed.

## Caveats

- **Rollback.** After a run has applied stage 1, only code with the staged exception accepts the
  record: a revert of this PR then must keep `STAGES`, `REDACTED_KEYS` and `grew` (as #485's
  caveat for stage 0).
- **Unsalted ids**, as #485: whoever holds the exact old text can confirm it. The key is the whole
  lower-cased line, so guessing it is not practical; history is left as it is anyway.
- **History stays.** The old text remains in main's history and on the branches that carry the
  old register (in the snapshot: main and 3 lane branches, `news-pessimism-day-1`,
  `private-publish-3`, `summary-30`); they now map to the same row
  and key. A branch that merges main after this and does not regenerate could carry the old line
  back into main's register file: the guard test catches that in CI, and a regeneration fixes it.
- **Merge order.** #485 first (after a daily run, CoS runner rule), then this. If the next daily
  run comes before this merge, it writes the old key into the record (day 1 above); this code's
  first run then replaces it (1) in its own commit.

## Follow-ups

- The 8 guard hits already in `paper-trail`'s research record and the 61 pre-guard register rows
  on main name private sources too (counts only; other patterns than this key). The same list
  covers them: one entry per key, the next stage, regenerate, dry run. Needs the lead's call on
  scope (they are older than the guard and allowed by its start line).

## Fresh review (2026-12-08/09, before merge)

Own scripts, a fresh copy of `paper-trail` at afa9f9a2, a frozen snapshot of 403 remote refs
taken 2026-12-08 23:4x UTC (main 2bd41a9f, `trail-privacy-1` aa4a1706, this branch e968a391),
fixed clocks 2026-12-09..12 04:00Z, every run inside `unshare -rn`, every request refused.
Counts and hashes only. The planned merges (main, then #485, then this) give a tree byte for byte
equal to this branch's head (only `next-steps.md` conflicts, twice, a text file).

- **Staged exception** (`check_append_only`): the PR's cases plus 12 of the reviewer's own (two
  listed stages and the video stage, made-up texts) behave as stated. Accepted: stages 0, 1, 2 one
  by one, all at once, a merge of a redacted and an appended parent. Refused: stage 2 without
  stage 1, a stage in part (one of two lines with the same listed key), redaction plus a reorder,
  an upper-case id, an unlisted key given its sha id, the same change in `ledger/tries.jsonl`, a
  dropped line, whitespace elsewhere, a revert of the ids, a wrong listed id. Three of them are now
  tests (`test_three_stages_one_by_one_pass`, `test_a_skipped_or_partial_stage_is_refused`,
  `test_reverting_a_redaction_is_refused`).
- **Register**: this code regenerates the committed `tries.jsonl` and `BAR.md` byte for byte
  (5,899 rows, ids distinct, the listed row at line 5,894 with Variant = id, one row with the id,
  none keyed by the old hash). Main's code (see the first point below) differs in that line only,
  ids in the same order, `BAR.md` byte for byte the same (N 1,761). Guard test with the private
  registry: 7 passed here, 1 failed on main.
- **Chain and dry run with this branch's ref hidden** (the lane's setting): exactly as above.
  Day 1 main vs this code: stderr, 11 problems, 20 refused requests and every report identical;
  stdout differs by the migration line; `research_tries.jsonl` = the full redaction of main's
  (9 lines) and `corrections.jsonl` +1. Chain 8, 1, 0 replaced; `check_record` passes each day;
  research N 5,921, scoreboard N 5,933, 678 Sharpes (same digest), register N 1,761, N_eff
  798.104, pick bar z 4.8353, record lines = distinct keys = 6,111 on every day.

Two things the lane's snapshot could not show, because this branch's register was redacted after
it was taken:

- **Old code reads this branch's register.** Main's `register.read_register` refuses the redacted
  row (`does not match its own line`), so `python -m grimstrade.register` from any code without
  this change stops on a clone that has this branch fetched (now) or, after the merge, main. A
  lane must merge main before it regenerates the register. The daily runner and CI do not call it.
- **The open branch already changes main's daily run.** The runner reads every branch's register
  leniently; main's and #485's code take the redacted row's Variant (the id) as a plain new key.
  With this branch's ref visible, day 1 with main's code writes both the old key and the id as a
  key (6,112 lines), reports 5,934 strategies instead of 5,933 (research N 5,922), and this code's
  first run then replaces the old key, leaving two lines with the same key (6,112 lines, 6,111
  distinct keys); N goes back to 5,921/5,933 (the count uses distinct keys), `check_record` and
  `check_append_only` pass, the final record equals the full redaction of day 1. Same with #485
  merged before day 1. Only merging #485 and this together before the next daily run avoids the
  extra line; otherwise it stays in the record (harmless to the counts, one extra line).

Outside this change, same kind of leak: the guard's names, matched without regard to case (the
record keeps variants in lower case), hit 62 lines of `paper-trail`'s research record at afa9f9a2
(8 when matched as written). The next daily run, with any code, adds one more: register row
`bd6d8f6e5c07ccbe-1` (a note row of 2026-12-08, register line 5,817, just above the guard's start
line 5,824, so the guard test does not see it). Listing it is the lead's call (a next stage).

Checks: ruff, format, mypy (391 files) clean; full suite at e968a391 in 3 file shards without `-n`
(inside `unshare -rn`): 2,727 passed, 4 xfailed, 0 failed; with the review tests the file passes (22).
