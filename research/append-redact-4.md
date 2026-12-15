# append-redact-4: stage 4, one documented one-off redaction of the append-only logs (2026-12-15)

Engineering change (runner redaction lists, register tooling, tests) under the CoS ruling of
2026-12-15 15:10 UTC (Q1 (a) and Q2) and the CoS's later ruling the same day (after review-608):
no hash of the removed values may appear in the public tree, in `paper-trail` or in the
corrections line, since a hash of three short numbers is as good as the numbers. Same method as #507
(register-redact-2) and #538 (register-redact-3) otherwise: the daily run's privacy migration for
the record, a held `--clean-log` commit for `research/tries.md` and the register. Stage 4 is keyed on
the CLEANED form only (section "Change"). No strategy or gate tested; no row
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
| `research/register/tries.jsonl` (the fx-peg-1 row of 2026-11-25 23:27; its id today is its old line's own hash) | 1 | held step: regenerated as a redacted row under the cleaned line's id `2428ca75e5ae1d29-1` (Variant `src-2de5878ff68f`, last three cells `-`), like every listed row |
| `paper-trail` `ledger/research_tries.jsonl` line 4416 (the key, lower case) | 1 | the first daily run with this code: the key becomes `src-2de5878ff68f`, one `privacy-ids` corrections line |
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

**Design (CoS ruling after review-608): nothing public is derived from the old values.** The first
version listed the SHA-256 of the old cell and of the old line, and used ids that are prefixes of
those hashes (the opaque id and the register row's id); with three short decimal slots each of them
pinned the values to a brute force of about 1e11 tries. Now:

- **One public text, one count** (`redactions.STAGE_4_TEXTS`): the cleaned Variant (the note with
  each removed value replaced by `redactions.VALUE_REMOVED`) and how many values it removed (3).
  A cell stands for this row if it is that text, or that text with exactly 3 numbers where the
  markers stand and every other character the same (`ledger.values_only_removed`, which checks the
  count; `ledger.stage4_text`).
- **Stage 4 of `ledger.REDACTED_KEYS`** (`redactions.STAGE_4`, the same `(key, row, redacted)` shape
  as the stages above): `key` is the SHA-256 of the cleaned text as the record keys it (lower case),
  so the opaque id `src-2de5878ff68f` comes from public text; `row` is the register id of the
  cleaned line (its own line hash, `2428ca75e5ae1d29-1`), not of the old line; `redacted` the hash
  of the redacted register line (public too). `opaque_variant` maps both the old cell and the
  cleaned cell to that id, from stage 4 on only (`listed_key` does the same for the register).
- **Location pinned, old text never hashed** (`redactions.LOG_ROWS_4`): line number and the SHA-256
  of the cleaned line. `register.clean4_line` cleans a row and accepts it only if the cleaned line
  hashes to a pinned value, so time, idea and every other cell are pinned through the cleaned line;
  `clean_log` also requires it at its line number. Any other numbers in the three slots would give
  the same cleaned line: such a row would be this try (the same note), never a new one.
- **One try, one register id**: `register.parse` gives an old-form stage-4 line the id of its
  cleaned line, so the old row on any branch, the cleaned row on main and the register row are one
  try. A register written before the clean-up stores the row under its old line's own hash;
  `read_register` accepts that only for a stage-4 row whose stored id is exactly its own line's hash
  (computed at run time, never listed) and reads it under the cleaned id. So the held step's
  register changes this row's id (the one id change) and its line.
- **Runner** (`run_daily.privacy_migration`): unchanged. Its corrections line has the count only
  (no id, no hash), with its fixed wording ("owner privacy rule"); the real reason of stage 4 (the
  workbook's terms) is in `docs/DECISIONS.md` and here.
- **Tests** (`tests/test_append_redact4.py`; made-up texts, and every check on the real row is a
  bool with a fixed message, so no failure prints it): the shipped lists come from the public text
  only (key = SHA-256 of the cleaned text, id its prefix, register id the cleaned line's hash, count
  3); `values_only_removed` checks the count and refuses a word, a sign, two numbers in a slot or
  any other change; exact keying from stage 4 on only (one character off, other case, two values
  and a marker: not keyed); both forms are one try with the cleaned line's id, and another time or a
  third number is not this row; an old register row is read under the cleaned id, a hand edit under
  the old id is refused; `clean_log` pins line and cleaned hash; append-only: stage 4 after stage 3
  or both at once pass, stage 4 before stage 3 is refused; on the real tree, the row is old or
  cleaned and agrees with the register, and `redactions.py` holds no hash or id prefix derived from
  the old row; the held step on a copy of the real tree: exactly line 4464 and the one register row
  change, research keys and register ids are the same, neither log holds the values or any hash or
  id derived from the old row, and the guard's matcher (allow list only, whole files) hits nothing.
  `test_register_redact1/2/3`: `STAGES`, the stage-3 register rows strict (landed), the stage-4 row
  all-or-none.

## Dry run (offline, fixed clocks; redesigned code)

Fresh copies of `paper-trail` at a92e72ff (the run of 2026-12-15 16:11Z; stages 0-2 applied,
stage 3 not yet), one frozen snapshot of the 614 remote refs, main 0372c15d, this branch fdcecbea
(main merged in; the redesign), every run inside `unshare -rn` (every request refused locally),
clocks 2026-12-16/17/18 04:00Z, each day committed as the runner would; nothing pushed. The held
commit (below) made in scratch on the same refs; days 2-3 see it as main (merged), except the
control runs named.

| Count | Before (a92e72ff) | Day 1 main code | Day 1 this code | Day 2 this code (held commit) | Day 2 main code, no held commit | Day 3 this code |
|---|---|---|---|---|---|---|
| Strategies tried (scoreboard) | 6,098 | 6,099 | 6,099 | 6,099 | 6,099 | 6,099 |
| Record lines | 6,277 | 6,278 | 6,278 | 6,278 | 6,278 | 6,278 |
| Record lines with the three values | 1 | 1 | 0 | 0 | 1 | 0 |
| `privacy-ids` line (count, ideas) | - | (77, 8) | (78, 8) | (1) | none | none |

- **Day 1, main code vs this code on the same input** (the order where this PR merges before the
  next run applies stage 3; works, but not the supported order, see the held step): every file of
  the two trails is the same except two: `ledger/research_tries.jsonl` differs in exactly one line
  (4416: the key's old text in main's, `src-2de5878ff68f` in this code's) and
  `ledger/corrections.jsonl` in its new line's `count` (77 vs 78; `ideas` 8 both); stdout differs
  only in that migration line; stderr (all refused fetches), problems, scoreboard, backtest and
  weekly reports are byte for byte the same. The +1 against the baseline is a new lane row on the
  refs (same for both codes).
- **Chain** (the supported order: the next run applies stage 3 with main's code first): day 1 main
  code (77 + 8 idea lines); held commit; day 2 this code: `1 keys replaced by opaque ids`, one
  corrections line (count 1, no `ideas`), the record otherwise unchanged and byte for byte equal to
  day 1 of this code (stages 3 and 4 at once); day 3: nothing replaced, no new corrections line,
  record unchanged. Main's code on day 2 without the held commit: nothing replaced, same counts.
- **Nothing derived from the old values** (probes, compared only, never printed: the three values
  as quoted, the SHA-256 of the old cell, of the old line and the old line's register hash, each
  in full and as 12- and 16-hex prefixes): 0 hits in this code's source, in the held commit's
  `research/tries.md`, register and `BAR.md`, and in the record and corrections file of every day
  run with this code (days 1-3 and the hazard's next day). Controls: main's day-1 record holds the
  old key (1 hit); main's committed register holds the old row and its old id (6 hits).
- **Old code refuses the migrated record**: main's code on the day-3 record raises `earlier lines
  were changed or removed` (`check_append_only`); this code passes (15 commits). Fix forward only.
- **Held-commit hazard, measured** (forbidden order: main's old code sees the held commit): it
  appends 2 keys (the cleaned note text and the register's bare id, both new texts to it) and
  publishes strategies tried 6,101 instead of 6,099 for that day. This code, run on that record the
  next day, replaces 2 lines (the key's old text and the appended cleaned text; the bare id is
  already one) and is back at 6,099; what stays for good is one wrong day of published counts and 2
  duplicate record lines (6,280 lines). Hence the held commit.
- Driver and scripts: lead 4 scratch `append-redact-4-dry2/` (run.sh, held.sh, driver.py copied
  from slot-522-prep); the first version's run is in `append-redact-4-dry/`.

## Held step: the cleaned `research/tries.md` row and the regenerated register are NOT committed

The daily runner reads every branch's `research/tries.md` and register. Main's code does not know
stage 4: a pushed branch whose `research/tries.md` shows the cleaned note or whose register shows
the row's id would make main's next run append them as new keys (2, measured above). So this
branch carries code, tests and record only; the clean-up and the regeneration are one commit made
after a finished daily run, and the PR merges before the next run starts (#507/#538 rule).

Measured in scratch (not pushed; branch fdcecbea on the 614 refs above): `--clean-log` printed
`research/tries.md: 1 listed rows cleaned` and `research/register/tries.jsonl: 6,009 tries (1,195
selectable, 9 search rows at N 554, 12 live; 42 exact duplicates ignored); N for a new pick 1,761`;
`git diff --numstat`: `research/tries.md` 1/1 (line 4464, cleaned-line hash `2428ca75...`), the
register 1/1 (the one row: its id becomes `2428ca75e5ae1d29-1`, at the same place, and its line the
redacted line; every other id the same in the same order; no new lane rows on these refs), `BAR.md`
1/1 against the committed one and byte for byte main's code's regeneration on the same refs (sha256
76a14431c1e12156...; the line moves with the refs, not with this change).

Exact post-run steps (whoever merges; nothing else may be in that commit):

1. Wait until the next scheduled daily run after #538's merge (the one that applies stage 3 with
   main's code: `77 keys replaced by opaque ids, 8 idea names`) has FINISHED, with none queued:
   `gh run list --workflow daily.yml --limit 2` (RUNNER MERGE RULE). Only then do the counts below
   and the replay parameters apply. The other order (held step and merge before that run, so this
   code applies stages 3 and 4 at once: `78 keys ..., 8 idea names`) works in the dry runs but is
   NOT supported here: no replay parameters are written for it (review-608 N1).
2. In the worktree of this branch: `git fetch origin && git merge origin/main` (append-only files:
   main's rows first; no rebase, no force-push), then `uv run python -m grimstrade.register
   --clean-log` (offline is fine after the fetch). Expected: `research/tries.md: 1 listed rows
   cleaned` (the 141 rows of #538 are already clean and are skipped) and the register summary.
3. Check before committing: `git diff --stat` shows only `research/tries.md`,
   `research/register/tries.jsonl` and `research/register/BAR.md`; `research/tries.md` differs in
   exactly 1 line (4464, cleaned-line hash `2428ca75e5ae1d29...`); the register changes exactly one
   row (the fx-peg-1 row of 2026-11-25 23:27: id `2428ca75e5ae1d29-1`, Variant `src-2de5878ff68f`,
   same place) plus any rows new from lane branches; `BAR.md` equals main's code's regeneration on
   the same refs byte for byte (N, N_eff, pick bar unchanged; 2026-12-15 refs: N 1,761); `uv run
   pytest tests/test_append_redact4.py tests/test_register_redact1.py tests/test_register_redact2.py
   tests/test_register_redact3.py tests/test_tries_rows.py tests/test_no_downloaded_data.py
   tests/test_ledgerconsistency1.py tests/test_log_names.py` passes with the private registry
   (guard running, not skipped), then the full suite in one process.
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

    EXPECT_KEYS=1 EXPECT_ROWS=1 EXPECT_IDEAS=0 EXPECT_ID_CHANGES=1

- RM (the real run vs its parent): `EXPECT_RUN_KEYS=77 EXPECT_RUN_IDEAS=8` if the replayed run is
  the one that applied stage 3 (the first run after #538's merge); `EXPECT_RUN_KEYS=0
  EXPECT_RUN_IDEAS=0` for any later run. Supported order only (held step, step 1).
- **Two changes to the replay script** (the stage-4 key is no longer the hash of the old text):
  1. R2 (`migration()`): do NOT add `STAGE_4` to `keys3`/`keys1` (its key is the hash of the
     cleaned text, so the script's `sha256(old) in keys` test can never hold). Instead read
     `table(code-S3, "STAGE_4_TEXTS")` (the cleaned texts; `table()` parses it as is) and accept a
     variant change x -> y when y == `"src-" + sha256(t.lower())[:12]` for such a text t and x
     fullmatches `t.lower()` with each marker `[value removed: boe terms, no series republished]`
     replaced by `[0-9]+(\.[0-9]+)?` (exactly 3 slots). Expected: 1 such line.
  2. R3: one register id changes (`EXPECT_ID_CHANGES=1`, review-608 delta D1). S2R's code keeps the row under its old line's hash, S3's under
     `2428ca75e5ae1d29-1`, at the same place; so `ida == idb` must allow exactly that one
     position (and `nd == 1` for the same row). `BAR.md` identical.
- Corrections: S3's privacy line has count +1 against S2's (or S3 adds one line with count 1 when
  S2 replaces nothing). The migration-line pattern already accepts both line forms.

## Caveats

- **Fix forward only.** After a run has applied stage 4, only code with stage 4 accepts the record
  (old code: `earlier lines were changed or removed`). Never revert `STAGE_4`, `STAGE_4_TEXTS`,
  `LOG_ROWS_4`, `ledger.stage4_text` / `listed_key` or `register.clean4_line`.
- **No brute-force route outside git history.** Nothing in this change, the held commit, the
  record's migrated line or the corrections line is derived from the removed values: every hash
  and id is of the cleaned (public) text or line. The first version of this PR listed the full
  SHA-256 of the old cell and line and ids derived from them (about 1e11 tries would have
  recovered the values); those commits stay in this branch's history, like the old text itself
  stays in `research/tries.md`'s history (the ruling leaves git history untouched).
- **Any numbers in the three slots match.** A row that is this note with other numbers in the three
  slots (and every other character the same) is read as this same try, by design: matching cannot
  bind the old numbers without hashing them. It cannot add a try or change a count.
- **Old code and a held register**: main's code cannot read a register in the held state (the row's
  id is not its line's hash and its id is not listed there): a lane merges main first, as for
  stage 3.
- **Other branches** still carry old copies of `research/tries.md` and the register; they map to
  the same try and id (no new key, no new register row) and age out as branches are merged or left.
- **Branch tips from before #587 still show the values in other files** (review-608, counted on
  356 to 361 remote tips): the fx-peg-1 and data-wide-2 records and results, their research
  library scripts and a test of data-wide-2. #587 cleaned them on main only; branches are not
  deleted (lead rules), so they stay visible until those branches are merged or removed. Like git
  history, this is for the CoS, not for this change.
