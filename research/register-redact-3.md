# register-redact-3: stage 3 (the last) of the hash-listed research keys, idea ids, and the one-off clean-up of the old log rows (2026-12-09)

Engineering change (runner, register tooling, guard test) under the CoS rulings of 2026-12-09
08:00 and 08:33 UTC (stage 3 is the last stage; it needs an idea-level redaction in code; the
guard's research-key check moves to the substring matcher) and 08:36 UTC (the old rows of the two
append-only logs are cleaned in the same change). No strategy or gate tested; one note row in
`research/tries.md`. Decision: `docs/DECISIONS.md` (2026-12-09, `register-redact-3`). Nothing below
quotes or describes a matched text: counts, line numbers, ids and hashes only. The map old text ->
id (keys, the idea, and each cleaned row before and after) is in the private registry directory
(`register-redact-3-map.toml`).

## What stage 3 covers

Matcher: the private registry's `[guard]` names (words, case words, every registry host) as
substrings in any case, joined to other words by `_`, `-`, digits or a case change; a hit is
excused only when the whole ASCII run of letters and digits around it is on the registry's
`[guard] allow_runs` list (and is not the name itself in capitals) or is a digest (names-pass-4's
matcher; the allow list is private because it would hint at the names).

| Where | Hits | Listed by |
|---|---|---|
| `paper-trail` c46dfbdf, `ledger/research_tries.jsonl` (6,127 lines) | 77 variant keys on 77 lines; 1 idea name on 8 lines (7 of them among the 77) | stage 3 |
| same, stage-2 keys (migrated at the first run after #507) | 63 lines | stage 2 |
| main's register `research/register/tries.jsonl` | 77 rows (the stage-2 rows are already redacted) | stage 3 |
| main's `research/tries.md` | 141 rows: 64 with a stage-2 key, 77 with a stage-3 key (7 of them also the idea) | stages 2, 3 |
| every remote branch (439 refs, 497 distinct copies of `research/tries.md`, the register and `research/ideas.md`; 6,248 distinct keys) | no key outside stages 1-3 | - |

**77, not 76.** names-pass-4's list has 76 variant keys; it allowed one run that the CoS ruled a
private series code at 08:33 (the registry's `allow_runs` has 92 runs, not 93). That run sits in one
more key (a 2026-12-02 screen note, record line 5121, register row `9031bf15e6a3e4b0-1`), so stage 3
lists 77. With the registry's list, no other key in the record or on any branch hits.

The idea: one idea name holds a private name (record lines 8: its seven variant lines and its
variant-less line; 7 register rows; 7 rows of `research/tries.md`; its row in `research/ideas.md`).
`REDACTED_KEYS` replaces only a variant, so stage 3 adds an idea-level list.

## Change

- **Stage 3 of `ledger.REDACTED_KEYS`** (`src/grimstrade/redactions.py`, hashes only): 77 entries
  (key hash, register row id, hash of the redacted register line), stage 3. Same method as stages
  1-2: `src-` + 12 hex ids, one runner migration with one corrections line, stages accepted only in
  full and in order, a branch that still shows an old text maps to the same id (no second key).
- **Idea-level redaction** (`ledger.REDACTED_IDEAS`, `ledger.opaque_idea`): the listed idea is kept
  as `idea-` + the first 12 hex of the SHA-256 of the idea as the record keys it (stripped, lower
  case), wherever it appears: `opaque_floor` replaces the record's `idea` field in the same
  migration (stage 3), `_recorded_research`, `_visible_research` (tables, register, `ideas.md`, any
  branch) and `tree_research_keys` key it by its id, and `register.redact` writes the id into the
  register row (a register row with a listed idea but no listed key stops the regeneration: no
  guess). **Why `idea-`, not `src-`**: an idea id then never looks like a variant id in the record
  (the guard and readers that skip `src-` variants do not skip an idea by accident), the
  corrections line can state one rule per field, and no idea or variant on record starts with
  `idea-` (checked on main and the record). Both are unsalted 48-bit prefixes of SHA-256, as before.
- **Runner** (`run_daily.privacy_migration`): one `privacy-ids` corrections line per run, as
  before; when idea names were replaced it also carries `ideas` (count) and the idea rule. A run
  with nothing to replace writes nothing.
- **Append-only check**: unchanged in shape (`grew`): a child may start with the parent's bytes or
  with `opaque_floor(parent, k)` for a stage k, which now includes the idea ids of stage 3. So the
  variants of stage 3 without its idea, the idea without its variants, the idea on some lines
  only, or stage 3 before stage 2 are refused (tests).
- **One-off clean-up of `research/tries.md`** (CoS 08:36; `redactions.LOG_ROWS`,
  `register.clean_log`, `python -m grimstrade.register --clean-log`): the 141 rows whose key the
  record keeps as a listed id get that id in the Variant cell (and the idea's id in the Idea cell
  for the 7 rows of the idea); every other character of each row stays (checked: 0 rows with any
  other cell changed). A Variant that starts with a gate id keeps it in front of the id
  (`W48 src-...`, 27 rows; section "Fix: the clean-up keeps the gate id" below). Each row is pinned by line number with the SHA-256 of the stripped line
  before and after; `clean_log` changes a row only from its exact old form to its exact pinned new
  form and stops on a row in neither. A cleaned row keeps the register id of the line it replaced
  (`register.LOG_ALIASES`, used by `register.parse`), so the census of a branch that still holds
  the old line and of one that holds the new line give the same id: the register does not grow.
  Row count, order, every key (`tree_research_keys` before = after) and every count are unchanged.
  The second append-only log (the register) is cleaned by its own regeneration (77 rows of stage 3;
  its 65 stage-2 rows were cleaned by #507). Its note is the `research/tries.md` note row, which the
  register copies like any row.
- **Guard test** (`tests/test_no_downloaded_data.py`): since #533 (names-ids-4) merged, the
  research-key check uses its matcher and loader (`name_patterns`, `excuses`, `hits`,
  `named_keys`); the lane's own minimal loader is gone (merge of main, review). This branch adds
  only: `named_keys` skips a variant that is exactly a variant id (`src-` + 12 hex) and an idea
  that is exactly an idea id (`idea-` + 12 hex; a key that only starts like one is checked as
  text); `key_patterns` matches the registry's `patterns` in any case for research keys (the
  record keeps keys in lower case, so a pattern written with capitals would never hit one); and
  `test_research_keys_match_names_as_substrings`. With the private registry it passes on this
  branch; without stage 3 it would fail on the 77 keys and the idea. After the held step and the
  run that applies stage 3, the `[guard.existing]` lines and keys that cover these rows are
  deleted from the private registry (lead, 2026-12-09); the other files' `existing` lines stay
  (names-ids-4's scope: about 58 lines in 25 files, counted at review without the note).
- **Tests** (`tests/test_register_redact3.py`, made-up texts): the shipped lists (77 entries, 77
  keys, one idea, `STAGES == (0, 1, 2, 3)`, 141 pinned rows), idea ids on every line in one stage,
  tree and branch copies keyed by the id, register redaction of the idea, `clean_line` changes only
  the two cells, `clean_log` keeps ids, keys and counts and stops on a third form, stage 3 in full
  accepted, four partial forms refused. Pin test on the real tree: every pinned row is in its old
  or its new form, all in the same form, and cleaned exactly when the register's stage-3 rows are
  redacted (so once the held commit lands, only the pinned new form passes).
  `tests/test_register_redact1.py`'s committed-register test accepts the stage-3 rows in their old
  form only all together (the held state); stages 1-2 stay strict. `test_register_redact2`'s
  `STAGES` check reads `(0, 1, 2, 3)`.

## Chain (offline, fixed clocks)

Fresh copy of `paper-trail` at c46dfbdf (the latest run, 2026-12-09 06:58Z: stages 0 and 1
applied), one frozen snapshot of the 442 remote refs, main f09d5037, this branch 147b60d3 (main
merged in) plus its held commit made in scratch (`register --clean-log`, branch code), every run
inside `unshare -rn` (every request refused locally), clocks 2026-12-10/11/12 04:00Z, each day
committed as the runner would; nothing pushed. Day 1 sees main's tree (the held commit is not
pushed yet); days 2-3 see the held commit as main (merged).

| Count | Before, main code | Before, this code | Day 1 main code | Day 2 this code | Day 3 this code |
|---|---|---|---|---|---|
| Research tries N | 5,962 | 5,962 | 5,962 | 5,962 | 5,962 |
| Scoreboard N | 5,974 | 5,974 | 5,974 | 5,974 | 5,974 |
| Research Sharpes (count; digest) | 678; 09b5f3e4 | same | same | same | same |
| Record lines = distinct keys | 6,127 | 6,127 | 6,152 | 6,152 | 6,152 |
| Stage-2 old texts / ids | 63 / 0 | 63 / 0 | 0 / 63 | 0 / 63 | 0 / 63 |
| Stage-3 old texts / ids | 77 / 0 | 77 / 0 | 77 / 0 | 0 / 77 | 0 / 77 |
| Idea lines old / id | 8 / 0 | 8 / 0 | 8 / 0 | 0 / 8 | 0 / 8 |
| Record lines with a substring hit | 141 | 141 | 78 | 0 | 0 |
| `privacy-ids` lines (count, ideas) | (8) | (8) | (8), (63) | (8), (63), (77, 8) | same |

- **Replaced: 63 (day 1, stage 2, main's code), then 77 variants + 8 idea lines (day 2, one
  corrections line: count 77, ideas 8), then 0** (day 3: no new corrections line, record
  unchanged). The 25 lines added on day 1 are new rows from lane branches (and this PR's note row),
  the same for both codes.
- Day-2 record = the full redaction (`opaque_floor`, all stages) of the day-1 record, byte for byte,
  nothing else appended. `check_record` passed before and after every day; `check_append_only`
  (this code) passes over the 13 commits that changed the record.
- **Old code refuses the migrated record**: main's code on the day-3 record raises `earlier lines
  were changed or removed` (so `REFUSING TO RUN`), and would count N 6,039 (+77). Fix forward only.
- **Register and bar** (held step on the same refs): main's code and this code (after
  `--clean-log`) both give 5,934 register lines, the same ids in the same order, exactly 77 rows
  different (the stage-3 rows); register N 1,761 (1,195 selectable); `BAR.md` byte for byte the
  same (sha256 f362e8311285e680...): N_eff 798, pick bar z 4.84. `research/tries.md`: exactly the
  141 pinned rows differ.
- **After the held step no line of either log hits** the substring matcher (`research/tries.md`:
  0 of 5,938 lines; the register: 0 of 5,934), so the guard's start line for `research/tries.md`
  (`LOG_CHECKED_FROM`) and names-ids-4's dated `existing` entries for these two files can go once
  this lands (follow-up, after the run that applies stage 3).
- stdout/stderr: 20 stderr lines each day; problems 11 (day 1), 17 (days 2-3): all refused fetches
  (the later clock asks for more; #507's review saw main's code give 17 on the same later clocks).
- **Held-register hazard, measured** (a first chain run that by mistake let main's code see the
  held commit on day 1): main's code then counts research N 6,037 instead of 5,960 and 684 Sharpes
  instead of 678: the 77 cleaned rows read as 77 new keys, which its run would append for good.
  That is why the clean-up and the regeneration are one held commit (below).
  **Review re-run (inverting review, 2026-12-09, 445 refs, main e12af99b, branch c028216a):**
  run on purpose, with main's code seeing the held commit on day 1, the hazard is real but smaller
  than "for good" in the counts. That day's run appends 77 lines and publishes research N 6,043
  instead of 5,966 (scoreboard 6,055 instead of 5,978; 684 Sharpes instead of 678). Once this
  code runs (day 2), stage 3 maps those 77 lines and the old ones to the same keys: N 5,966,
  scoreboard 5,978 and the Sharpes digest 09b5f3e4 are back, with no further change on day 3. What
  stays for good is one wrong day of published counts, and 77 duplicate record lines (6,233 lines
  for 6,156 distinct keys). The normal order (main's tree on day 1) reproduces the lane's chain:
  63, then 77 + 8 idea lines, then 0, with N 5,966, scoreboard 5,978 and Sharpes 678 / 09b5f3e4
  on every day.

## Held step: the cleaned `research/tries.md` and the regenerated register are NOT committed

The daily runner reads every branch's `research/tries.md` and register. Main's code does not know
stage 3: a pushed branch whose `research/tries.md` or register shows the stage-3 ids would make
main's next run append them as new keys (up to 109 lines: the 77 stage-3 ids and the 32 head
cells of the fix below, measured; a wrong N for that run; this code later
maps them back onto the same keys, see the review re-run above; #501's F2 and #507's
held-register hazard, now also for `research/tries.md`). So this branch carries the code, tests,
record and note row only; the clean-up and the regeneration are one commit made after a finished
daily run, and the PR merges before the next run starts.

Exact post-run steps (whoever merges; nothing else may be in that commit):

1. Wait for a finished daily run with none queued: `gh run list --workflow daily.yml --limit 2`
   (CoS runner rule). Expected first: the next run applies stage 2 (`63 keys replaced`).
2. In the worktree of this branch: `git fetch origin && git merge origin/main` (append-only files:
   main's rows first; no rebase, no force-push), then
   `uv run python -m grimstrade.register --clean-log` (offline is fine after the fetch; inside
   `unshare -rn` if wanted). It prints `141 listed rows cleaned` and the register summary.
3. Check before committing: `git diff --stat` shows only `research/tries.md`,
   `research/register/tries.jsonl` and `research/register/BAR.md`; `research/tries.md` differs in
   exactly 141 lines (the pinned ones); the register changes exactly the 77 stage-3 rows (same ids,
   same order) plus any rows new from lane branches; `BAR.md` equals main's code's regeneration on
   the same refs byte for byte (N, N_eff, pick bar unchanged); `uv run pytest tests/test_register_redact1.py
   tests/test_register_redact2.py tests/test_register_redact3.py tests/test_tries_rows.py tests/test_no_downloaded_data.py
   tests/test_ledgerconsistency1.py` passes with the private registry (the guard running, not skipped), and
   the full suite in one process (2026-12-15: the first held step failed only there, on the gate ids).
4. Commit ("register-redact-3: held step: research/tries.md clean-up and register regenerated"),
   push, run the three-state replay of that run (the CoS's `replay3.sh <paper-trail run commit>`
   with `PR507_HEAD=<this branch's head>` so S3 = main + this branch (#502 and #507 are already in
   main: S2 = S1), `EXPECT_KEYS=77 EXPECT_ROWS=77`; its migration-line pattern must also accept the
   new `, 8 idea names` suffix; expect only the 77 keys and the 8 idea lines to change, BAR.md
   identical), merge before the next daily run. If a run is about to start first: `git revert` the held commit on the branch (no
   force-push) and redo it after.
5. After the merge: the next run's corrections line must say `77 keys replaced ... 8 idea names`
   (count 77, ideas 8); its record has 0 substring guard hits; research N, scoreboard N and the
   Sharpes digest equal the previous run's (plus this PR's note row, +1, if no run recorded it
   yet). Then delete from the private registry's `[guard.existing]` note (names-ids-4) the
   register lines and keys it covers for stage 3 (lead's message, 08:5x UTC).

## Fix: the clean-up keeps the gate id (2026-12-15)

**Defect** (found by runner-slot-1, lead 4, while doing the held step on main 88607ba2; the held
commit was not pushed): `--clean-log` replaced the whole Variant cell, so the 27 pinned rows whose
Variant starts with a gate id lost it, and 24 gates had no row of `research/tries.md` carrying
their id any more (R36, W48, W50, W51, W53-W55, W61, W73, W80-W83, W86, W88, W90, W93, W96-W98,
W100-W102, W106; W60 and W99 keep another row). `tests/test_ledgerconsistency1.py::test_every_parsed_id_is_a_gate_and_every_gate_has_a_row`
failed with the held commit, and the tally and gate-null scripts of `research/lib` that find a
gate's rows by that id (`gate_rows`) would no longer reproduce.

**Fix** (lead's calls: gate ids are public, only the private text goes; then, after the fix's
inverting review, the tries log is the honesty record, so the verdict stays too): the cleaned
Variant of 32 rows is `<head> <opaque id>`, the head being short public words the research
tables read the row by (`redactions.LOG_HEADS`, 32 keys, all of stage 2, one row each):

- the gate id the Variant starts with (`row_gate_id`'s house format; 27 rows, 26 gates, W61 on
  two rows): `W48 src-` + 12 hex;
- the row's verdict, written PASS or FAIL (`tries_verdict`), on a gate's own row and on a row
  the audit reads under a gate's name (26 rows: W53, W73, W99 pass, 23 fail): `W48 FAIL src-...`,
  and one name row `FAIL src-...`;
- the leading `wide-<n> candidate` of 4 notes logged under a gate's name, which keeps them out of
  that gate's name rows (`NOT_GATE`) as before.

The other 109 rows are cleaned to the bare id as before; so is, by design, the one pinned row
that starts `W58 shown` (`row_gate_id` skips a shown cell; W58 keeps 12 other rows). With these
heads `ledgerconsistency1.audit` is identical before and after the clean-up (every gate's rows,
their verdicts, its name rows, the counts and lists; duplicate rows by line number).

- Code: `register.clean_line` writes `<head> <opaque id>` and refuses a row whose Variant does
  not start with its head's words (all but a final PASS or FAIL, which restates the verdict).
  30 `LOG_ROWS` after-hashes re-pinned against the gate-id-only fix (32 against the first pins:
  the 27 gate rows and the 5 others); the other 109 are the first pins.
- No key moves: `ledger.opaque_variant` keys the exact cleaned text (lower case) of these 32 cells
  as the listed key's id (`ledger._CLEANED_KEYS`, 32 SHA-256 strings: no pattern), from stage 3
  (the clean-up's stage) on; `register.redact` accepts it as the listed key. So the record, the
  register and the census see the same keys and ids as before; `tree_research_keys` of the real
  log is the same before and after the clean-up (test).
- Privacy check, with the private registry's matcher as configured (counts only): the 32 heads and
  the 32 cleaned cells hit nothing; none of the 26 gates' gate-null entries, cards or records hits
  (allow list excused, the `existing` note not); all 141 old rows hit (the matcher works). The
  fix's review notes that some cards of these gates show series codes in a P8-style naming form
  that the registry does not list as names: the same before and after the held step (a CoS
  ruling item, not this PR's).
- Tests (`tests/test_register_redact3.py`): `LOG_HEADS` shape (32, listed keys, heads only of the
  three public forms); a made-up gate row: only the Variant changes, gate id and verdict stay, the
  key and the register row stay, a wrong head is refused; and the clean-up applied to a copy of
  the real `research/tries.md`, then test_ledgerconsistency1's invariant run on it (every parsed id
  a gate, every gate a row: the same frozen list), `ledgerconsistency1.audit` equal before and
  after, every pinned row with the same gate id (27) and verdict before and after, and the file's
  research keys unchanged.
- Hazard (measured with main 19368d04's code on the cleaned log): the 32 head cells are new text to
  main's old code (a bare stage-2 id is not), so if main's old code ever ran on the held commit
  (the order the held-step rules forbid) it would append up to 109 keys (the 77 above + 32) and
  publish N that much too high for that day; this code maps all of them back at its first run.
- `research/tries.md`: two correction note rows (2026-12-15 13:15 and 13:42) to this PR's note
  row, which said every other character stays.

**Held step, redone in scratch** (not pushed; branch 101baaee = main 19368d04 merged in plus this
fix; offline, `unshare -rn`, the same remote refs for both codes): `--clean-log` prints `141 listed
rows cleaned`; `git diff --numstat`: `research/tries.md` 141/141 (the pinned rows only: 114 equal
to the first held commit's, 27 differ from it only by the gate id in front), the register 158/77
(the same 77 stage-3 rows as the first held commit, same ids in the same order, plus 81 rows new
from lane branches), `BAR.md` 5/5 and byte for byte main's code's regeneration on the same refs
(sha256 ff73516e...; register 5,994 tries, N 1,761, N_eff 798, z 4.84). The new lane rows depend
on the refs at the time; the rest does not.

Checks on the fix (2026-12-15, offline, `unshare -rn`, one process, guard running: 0 skipped):
full suite on the held state in scratch 3,255 passed, 7 xfailed, 1 failed, and the same on the
branch without the held step; the one failure both times is
`tests/test_marketdata.py::test_credentials_are_not_carried_onto_a_redirect`, which needs the
loopback interface (down inside `unshare -rn`; untouched here). ruff, ruff format --check, mypy
(438 files) clean.

## Checks

On 147b60d3+ (main f09d5037 merged in): ruff, ruff format --check, mypy (412 files) clean; full suite in one
process inside `unshare -rn`: 2,899 passed, 7 xfailed, 1 failed (`tests/test_marketdata.py::test_credentials_are_not_carried_onto_a_redirect`,
which needs the loopback interface: with `lo` up, `tests/test_marketdata.py` passes 19/19; this PR does not touch it).
Guard tests with the private registry pass. Still needed before merging: the inverting-style review (CoS ruling).

## Caveats

- **Fix forward only.** After a run has applied stage 3, only code with stage 3 accepts the
  record. Never revert `src/grimstrade/redactions.py`, `REDACTED_KEYS`, `REDACTED_IDEAS`,
  `STAGES`, `opaque_floor`/`opaque_floor_counts`/`opaque_variant`/`opaque_idea`, `check_append_only`'s
  `grew`, or `register.LOG_ALIASES`/`LOG_ROWS` (without the alias the cleaned rows would be new
  register tries). A wrong entry costs only an opaque id and stays; a guard-test problem is fixed
  in the test; a regeneration problem in `register.redact` or `clean_log`.
- **Old code refuses the migrated record** (chain above: `earlier lines were changed or removed`) and cannot regenerate a register with
  stage-3 rows (`read_register` refuses unlisted redacted rows): a lane merges main first.
- **Unsalted ids**: whoever holds an exact old text can confirm it (as stages 0-2).
- **History stays**: old texts remain in git history and on branches carrying old copies of
  `research/tries.md` and the register; all map to the same ids.
- **Not covered here (follow-up):** two generated files of `research/register2.py` carry one
  stage-3 variant in plain text: `research/register/moments.jsonl` (one row) and the weekly-returns
  store `research/register/returns/` (one row of one family file). A hand edit would be undone at
  the next estimate run and a store row is keyed by its text across branches, so the fix is in
  `register2.py` (write the register's variant id); `BAR.md` reads only ids and kinds from them.

## Inverting review (2026-12-09, fresh reviewer)

Assumed broken and tried to prove it; offline (`unshare -rn`, loopback up), fixed clocks, a fresh
paper-trail copy of c46dfbdf, 445 frozen refs, main e12af99b (#533 merged), this branch after the
merge of main. Verdict: **no break found**; one overstated hazard corrected (above), two small guard
hardenings, one scope note.

- **Chain re-run**: replaced 63 (day 1, main's code), then 77 variants + 8 idea lines (day 2,
  one corrections line, count 77, ideas 8), then 0 (day 3). Research N 5,966, scoreboard N 5,978,
  Sharpes 678 / 09b5f3e4 unchanged on every day (the absolute numbers are above the lane's because
  three more refs exist now). The day-2 record is the full redaction of the day-1 record byte for
  byte; `check_record` passes before and after each day; main's code refuses the final record.
- **Held step in scratch** (not on the branch): `--clean-log` changed exactly the 141 pinned lines
  of `research/tries.md`; the register kept every id in the same order, changed exactly the 77
  stage-3 rows and added 8 note rows from lane branches; `BAR.md` is byte-identical to main's
  code's regeneration on the same refs (register N 1,761, N_eff 798, pick bar z 4.84). After it,
  no line of either log and no research key hits the matcher even without the `existing` note.
- **Private map** (checked, nothing printed): every key text hashes to a listed stage-3 key and
  its id; the idea text hashes to the listed idea; each of the 141 old/new row pairs hashes to its
  pin, differs only in the Variant cell (and the Idea cell on the idea's 7 rows), and equals
  `clean_line` of the old row.
- **Ids**: no idea or variant on the record, main's tree or its register starts with `idea-`;
  every `src-` variant on the record is exactly `src-` + 12 hex.
- **Append-only**: partial or out-of-order stage-3 forms are refused (tests); a corrections line
  changes nothing the check accepts, so a forged one gains nothing.
- **Guard (merge with #533)**: the lane's own loader is dropped; `named_keys` now skips only a key
  that is exactly an id (before: anything starting with `src-` or `idea-`, so `idea-x <name>` in an
  Idea cell passed the key check, though the line check still caught it in the files); and the
  key check matches the registry's `patterns` in any case (`key_patterns`): keys are lower case,
  and one registry pattern has capitals, so under #533's as-written rule it could never hit a key.
  Neither change finds anything on the tree today.
- **Scope note**: without names-ids-4's `existing` note, about 58 lines in 25 other files
  (records, cards, research code, one results file, 3 lines of `research/ideas.md`, the idea's row
  among them) still hit the matcher. They are not research keys and stay under names-ids-4's note.
  `research/ideas.md`'s row of the idea can be rewritten to its `idea-` id once a run has applied
  stage 3 (this code keys the id as itself, so the count does not move; main's old code would count
  it as a new idea).
- **Fragility, not a break**: `register.redact` returns a row unchanged when its Variant is
  already the id. The register already holds all 141 rows, so it always wins over the cleaned
  `research/tries.md` line. A register rebuilt from nothing would take the cleaned line,
  with its Return/MaxDD/Turnover cells, and the next `read_register` would refuse it (hash
  mismatch). A new `research/tries.md` row with the listed idea and an unlisted variant stops
  the regeneration (by design, no guess).
