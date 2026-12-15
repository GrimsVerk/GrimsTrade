# append-redact-4: stage 4, one documented one-off redaction of the append-only logs (2026-12-15)

Engineering change (runner redaction lists, register tooling, tests) under the CoS ruling of
2026-12-15 15:10 UTC (Q1 (a) and Q2). Same method as #507 (register-redact-2) and #538
(register-redact-3): hashes only in code, the daily run's privacy migration for the record, a held
`--clean-log` commit for `research/tries.md` and the register. No strategy or gate tested; no row
added to `research/tries.md`. Decision: `docs/DECISIONS.md` (2026-12-15, `append-redact-4`).
Nothing below quotes a removed value. The old text stays in git history (ruling: history
untouched), so no private map is needed: a reviewer reads line 4464 of `research/tries.md` at
any commit before the held step.

## What stage 4 covers

**Q1, three BoE levels.** #587 (boe-workbook-sweep-1) found three adjacent monthly $/GBP levels
of a series of the BoE millennium workbook quoted in a data-error note. The workbook's terms let no
series be republished. #587 removed them from the current tree except the append-only places,
which this change covers (inventory read 2026-12-15 on main 1306b592/e0bdd3b6 and `paper-trail`
a92e72ff, the run of 2026-12-15 16:11Z; the three values searched as exact strings in every file
of both trees, `data/bars/` excepted):

| Where | Lines with the values | What changes |
|---|---|---|
| `research/tries.md` line 4464 (2026-11-25 23:27, fx-peg-1, a note; the values are in its Variant cell, so they are part of its research key) | 1 | held step: the Variant keeps the note, each value replaced by `[value removed: BoE terms, no series republished]` |
| `research/register/tries.jsonl` row `af4030954eef0ea0-1` | 1 | held step: regenerated as a redacted row (Variant `src-ec78ea4987b8`, last three cells `-`), like every listed row |
| `paper-trail` `ledger/research_tries.jsonl` line 4416 (the key, lower case) | 1 | the first daily run with this code: the key becomes `src-ec78ea4987b8`, one `privacy-ids` corrections line |
| any other file of `main` or `paper-trail` | 0 | - |

**Q2, P8-form series codes.** names-pass-p8codes-1 listed nine rows of `research/tries.md` (4607,
4668, 4913, 4925, 4941, 5336, 5409, 5625, 5636; W50's P8 "release <n>" on the first two). Re-checked
on main after #538: the line numbers did not move (the log only grows at its end), and every one of
the nine had its code in the Variant cell only, which #538's held step replaced by the key's opaque
id (`W53 PASS src-...` and the like, stage-2 keys): no code is left on any of the nine rows, and no
other cell changed (checked against main 3cdc0cc5, the list's base). Their keys are stage-2 keys,
already opaque in the register (#507) and in `paper-trail`'s record (migrated 2026-12-10). With the
private registry's matcher and its `allow_runs` only (no `existing` note), and the code families
added in the registry (names-pass-p8codes-1/-2), 0 of 6,053 lines of `research/tries.md` and 0 of
6,050 register rows hit, whole files (no start line); `paper-trail`'s record holds no key of those
families (two lines of the 2026-12-09 bea-fetch-1 note carry a BEA code as BEA's own NIPA line code,
an allowed run under the ruling "cite the original publisher's own code"). So stage 4 has no code
row; Q2's slot share is this check. names-pass-p8codes-2 found 0 more.

## Change

- **Stage 4 of `ledger.REDACTED_KEYS`** (`redactions.STAGE_4`, hashes only): 1 key on 1 register
  row. Same rules as stages 1-3: `src-` + 12 hex, one runner migration with one corrections line,
  stages accepted only in full and in order (`check_append_only`'s `grew`, `STAGES` now
  `(0, 1, 2, 3, 4)`).
- **The row keeps its note** (CoS: "the row still reads as a data-error note"): `redactions.LOG_TEXTS`
  holds the cleaned Variant as public text (each removed value replaced by
  `redactions.VALUE_REMOVED`); `register.clean_line` writes it, and refuses unless the old cell is
  exactly that text with one number where each marker stands (`register.values_only_removed`), so
  no other character can change. The row is pinned by line number with the SHA-256 of the stripped
  line before and after (`redactions.LOG_ROWS_4`; apart from #538's `LOG_ROWS` because it lands in
  its own held commit). A cleaned row keeps its register id (`register.LOG_ALIASES`).
- **No key moves**: `ledger._CLEANED_KEYS` keys the exact cleaned cell (lower case, SHA-256, no
  pattern) as the listed key's id, and only from stage 4 on (`opaque_variant(cell, 3)` leaves it
  as it is). So the record, the register, every branch that still shows the old row and the main
  tree after the held step all give the same key and the same id. Why not the LOG_HEADS form
  (`<head> <opaque id>`): the whole note is the readable part here; a head would have to be the
  note itself.
- **Runner** (`run_daily.privacy_migration`): unchanged. Its corrections line keeps its fixed
  wording ("owner privacy rule"); the real reason of stage 4 (the workbook's terms) is in
  `docs/DECISIONS.md` and here.
- **Register** (`register.redact`): unchanged; the row is redacted to the bare id like every
  listed row (the 32 head rows of #538 are too).
- **Tests** (`tests/test_append_redact4.py`, made-up texts, values never printed): the shipped
  lists (1 key, 1 text with 3 markers, 1 pinned row, ids and hashes only); exact-key coverage (the
  cleaned cell keyed only as written and only from stage 4; one character off, a value put back,
  other case: not keyed); `values_only_removed`; `clean_line` keeps every other cell and refuses a
  text that changes more than values; `clean_log` pins the row and keeps its key and register id;
  append-only: stage 4 after stage 3 or both at once pass, stage 4 before stage 3 is refused; on
  the real tree, the row is old or cleaned and cleaned exactly when the register row is redacted;
  the held step simulated on a copy of the real tree (clean-up and register redaction): exactly
  line 4464 and register row `af4030954eef0ea0-1` change, the research keys are the same, neither
  log holds the values (looked up from the old row at run time and compared only), and the guard's
  matcher (allow list only, whole files) hits nothing in either log or in any research key.
  `test_register_redact1/2/3` updated: `STAGES`, the stage-3 register rows now strict (landed), the
  stage-4 row all-or-none, `LOG_ALIASES` and `_CLEANED_KEYS` with stage 4's entries.

## Dry run (offline, fixed clocks)

Fresh copies of `paper-trail` at a92e72ff (the run of 2026-12-15 16:11Z; stages 0-2 applied,
stage 3 not yet), one frozen snapshot of the 609 remote refs, main e0bdd3b6, this branch 522142a3
(main merged in), every run inside `unshare -rn` (every request refused locally), clocks
2026-12-16/17/18 04:00Z, each day committed as the runner would; nothing pushed. The held commit
(below) made in scratch on the same refs; days 2-3 see it as main (merged), except the two
control runs named.

| Count | Before (a92e72ff) | Day 1 main code | Day 1 this code | Day 2 this code (held commit) | Day 2 main code, no held commit | Day 3 this code |
|---|---|---|---|---|---|---|
| Strategies tried (scoreboard) | 6,098 | 6,099 | 6,099 | 6,099 | 6,099 | 6,099 |
| Record lines | 6,277 | 6,278 | 6,278 | 6,278 | 6,278 | 6,278 |
| Record lines with the three values | 1 | 1 | 0 | 0 | 1 | 0 |
| `privacy-ids` line (count, ideas) | - | (77, 8) | (78, 8) | (1) | none | none |

- **Day 1, main code vs this code on the same input** (the order where this PR merges before the next
  run applies stage 3; works, but not the supported order, see the held step): every file of the two trails is the same except two:
  `ledger/research_tries.jsonl` differs in exactly one line (4416: the key's text in main's, the
  id `src-ec78ea4987b8` in this code's) and `ledger/corrections.jsonl` in its new line's `count`
  (77 vs 78; `ideas` 8 both); stdout differs only in that migration line (`77 keys` vs `78 keys
  replaced by opaque ids, 8 idea names`); stderr (21 lines, all refused fetches), problems,
  scoreboard, backtest and weekly reports are byte for byte the same. The +1 against the
  baseline is a new lane row (on the refs; same for both codes).
- **Chain** (the case after the next run has applied stage 3 with main's code): day 1 main code
  (77 + 8 idea lines); held commit; day 2 this code: `1 keys replaced by opaque ids`, one
  corrections line (count 1, no `ideas`), the record otherwise byte for byte the same and equal to
  day 1 of this code (stages 3 and 4 at once); day 3: nothing replaced, no new corrections line,
  record unchanged. Main's code on day 2 without the held commit: nothing replaced, same counts.
  Stdout of day 2 this code vs that control differs only in the migration line.
- **Old code refuses the migrated record**: main's code on the day-3 record raises `earlier lines
  were changed or removed` (`check_append_only`); this code passes (15 commits). Fix forward only.
- **Held-commit hazard, measured** (forbidden order: main's old code sees the held commit): it
  appends 2 keys (the cleaned note text and the register's bare id, both new texts to it) and
  publishes strategies tried 6,101 instead of 6,099 for that day. This code, run on that record
  the next day, replaces 2 lines (the key's old text and the appended cleaned text; the bare id is
  already one) and is back at 6,099; what stays for good is one wrong day of published counts and
  2 duplicate record lines (6,280 lines). Hence the held commit.
- Driver and scripts: lead 4 scratch `append-redact-4-dry/` (run.sh, held.sh, driver.py copied
  from slot-522-prep).

## Held step: the cleaned `research/tries.md` row and the regenerated register are NOT committed

The daily runner reads every branch's `research/tries.md` and register. Main's code does not know
stage 4: a pushed branch whose `research/tries.md` shows the cleaned note or whose register shows
the row's id would make main's next run append them as new keys (2, measured above). So this
branch carries code, tests and record only; the clean-up and the regeneration are one commit made
after a finished daily run, and the PR merges before the next run starts (#507/#538 rule).

Measured in scratch (not pushed; branch 522142a3 on the 609 refs above; held commit 1c29eb9c):
`--clean-log` printed `research/tries.md: 1 listed rows cleaned` and `research/register/tries.jsonl:
6,009 tries (1,195 selectable, 9 search rows at N 554, 12 live; 42 exact duplicates ignored); N for
a new pick 1,761`; `git diff --numstat`: `research/tries.md` 1/1 (line 4464, after-hash 2428ca75...),
the register 2/1 (row `af4030954eef0ea0-1` redacted in place, same ids in the same order, plus 1 row
new from a lane branch), `BAR.md` 4/4 and byte for byte main's code's regeneration on the same refs
(sha256 7494a8b62160c3d4...; the 4 lines move only with the new lane row). Neither log holds the
values after it (0 lines each).

Exact post-run steps (whoever merges; nothing else may be in that commit):

1. Wait until the next scheduled daily run after #538's merge (the one that applies stage 3 with
   main's code: `77 keys replaced by opaque ids, 8 idea names`) has FINISHED, with none queued:
   `gh run list --workflow daily.yml --limit 2` (RUNNER MERGE RULE). Only then do the counts below
   and the replay parameters (1/1/0, RM 77/8) apply. The other order (held step and merge before
   that run, so this code applies stages 3 and 4 at once: `78 keys ..., 8 idea names`) works in
   the dry runs but is NOT supported here: no replay parameters are written for it (review-608
   N1).
2. In the worktree of this branch: `git fetch origin && git merge origin/main` (append-only files:
   main's rows first; no rebase, no force-push), then `uv run python -m grimstrade.register
   --clean-log` (offline is fine after the fetch). Expected: `research/tries.md: 1 listed rows
   cleaned` (the 141 rows of #538 are already clean and are skipped) and the register summary.
3. Check before committing: `git diff --stat` shows only `research/tries.md`,
   `research/register/tries.jsonl` and `research/register/BAR.md`; `research/tries.md` differs in
   exactly 1 line (4464, its after-hash `2428ca75e5ae1d29...`); the register changes exactly row
   `af4030954eef0ea0-1` (Variant `src-ec78ea4987b8`, same id, same place) plus any rows new from
   lane branches; `BAR.md` equals main's code's regeneration on the same refs byte for byte (N,
   N_eff, pick bar unchanged; 2026-12-15 refs: N 1,761); `uv run pytest tests/test_append_redact4.py
   tests/test_register_redact1.py tests/test_register_redact2.py tests/test_register_redact3.py
   tests/test_tries_rows.py tests/test_no_downloaded_data.py tests/test_ledgerconsistency1.py
   tests/test_log_names.py` passes with the private registry (guard running, not skipped), then the
   full suite in one process.
4. Commit ("append-redact-4: held step: one note row cleaned and register regenerated"), push, run
   the three-state replay (below), merge before the next daily run. If a run is about to start
   first: `git revert` the held commit on the branch (no force-push) and redo it after.
5. After the merge: the next run's line must say `1 keys replaced by opaque ids (privacy
   migration)` (count 1, no idea suffix); its record has 0 lines with the values;
   strategies tried, research N and the Sharpes digest equal the previous run's plus new lane rows
   (this PR adds no row). The scratch copy of these steps: lead 4 scratch
   `append-redact-4-held-step.md`.

## Replay3 parameters for the lead

`replay3.sh <paper-trail commit of the run>` with `PR507_HEAD=<this branch's head with the held
commit>` (S3 = main + this branch; #502 is in main, so S2 = S1) and:

    EXPECT_KEYS=1 EXPECT_ROWS=1 EXPECT_IDEAS=0

- R2 (S3 vs S2): exactly one record line differs (the key -> `src-ec78ea4987b8`), no idea line;
  corrections: S3's privacy line has count +1 against S2's (or S3 adds one line with count 1 when
  S2 replaces nothing). R3: register rows changed 1 (`af4030954eef0ea0-1`), same ids in order,
  `BAR.md` identical.
- RM (the real run vs its parent): `EXPECT_RUN_KEYS=77 EXPECT_RUN_IDEAS=8` if the replayed run is the
  one that applied stage 3 (the first run after #538's merge); `EXPECT_RUN_KEYS=0
  EXPECT_RUN_IDEAS=0` for any later run.
- These parameters hold only in the supported order (held step step 1: the stage-3 run has
  finished first). Replaying a run from before stage 3 would need other parameters (78 keys, 8
  ideas, more register rows); that order is not supported.
- **The replay script needs one change**: its R2 and RM tables read `STAGE_2 | STAGE_3` (and
  `IDEAS_STAGE_3`); add `STAGE_4` to both (`keys3`, `keys1`), or R2 counts the stage-4 line as
  "a line with any other change". Its migration-line pattern already accepts both line forms.

## Caveats

- **Fix forward only.** After a run has applied stage 4, only code with stage 4 accepts the record
  (old code: `earlier lines were changed or removed`). Never revert `STAGE_4`, `LOG_TEXTS`,
  `LOG_ROWS_4` or `_CLEANED_KEYS`.
- **Full hashes of the old text are public** (corrected after review-608 N2): the STAGE_4 key is
  the full SHA-256 of the old Variant and the LOG_ROWS_4 "before" hash that of the whole old line,
  next to the cleaned text in the same file. With three short decimal slots, a brute force of about
  1e11 candidates with an exact check recovers the three values. This is moot only because the
  ruling leaves git history untouched (the old text is in it): the redaction removes the values
  from the current files and the record, not from history.
- **Other branches** still carry old copies of `research/tries.md` and the register; they map to
  the same id (no new key) and age out as branches are merged or left.
- **Branch tips from before #587 still show the values in other files** (review-608, counted on
  356 to 361 remote tips): the fx-peg-1 and data-wide-2 records and results, their research
  library scripts and a test of data-wide-2. #587 cleaned them on main only; branches are not
  deleted (lead rules), so they stay visible until those branches are merged or removed. Like git
  history, this is for the CoS, not for this change.
