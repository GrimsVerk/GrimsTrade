# register-redact-2: stage 2 of the hash-listed research keys; guard checks research rows case-insensitively (2026-12-09)

Engineering change (runner, register tooling, guard test) under the CoS ruling of 2026-12-09
02:58 UTC, after the fresh review of #501 (`research/register-redact-1.md`, findings F1-F3). No
strategy or gate tested, no try row, counts unchanged. Decision: `docs/DECISIONS.md` (2026-12-09,
`register-redact-2`). Nothing below quotes or describes a matched text: counts, line numbers, ids
and hashes only. The map old text -> id is in the private registry directory
(`register-redact-2-map.toml`).

## What was found (guard names matched case-insensitively, whole words)

The guard's names come from the private registry (20 words, 4 hosts, 106 case-sensitive words,
2 patterns). Matched without regard to case:

| Where | Lines matched | Of which case-sensitive hits |
|---|---|---|
| `paper-trail` tip afa9f9a2, `ledger/research_tries.jsonl` | 62 | 8 |
| `paper-trail` tip afa9f9a2, every other file (18 files: `ledger/*`, `data/*`, `reports/*`, `state/*`) | 0 | 0 |
| main's register `research/register/tries.jsonl` (5,899 lines; regenerated on the snapshot: 5,900) | 65 (lines 1202 .. 5817, all above the old start line 5824) | 61 |
| main's `research/tries.md` (append-only, rows before line 5844) | 64 | 60 |

Every hit in the record and in the register is in the Variant (and, in the register, the row's
line); none in an idea name. The 62 record lines and the 65 register rows are 63 distinct keys:
62 already in the record, 1 not yet (register row `bd6d8f6e5c07ccbe-1`, line 5817, which the next
daily run would write with any code). One key sits on three duplicate register rows
(`d443c60e439eaf02-1..3`). The record lower-cases every variant, so 54 of its 62 lines hit only
when case is ignored; their source rows carry the same words capitalised.

## Change

- **Stage 2 of `ledger.REDACTED_KEYS`** (`src/grimstrade/redactions.py`, hashes only): one entry
  per register row (key hash, row id, hash of the redacted line), 65 entries, 63 keys, stage 2.
  A key on duplicate rows repeats with the same stage (the #501 tests now allow that, and check
  that two keys never share an id). Same method as #485/#501: `src-` + 12 hex ids; the daily
  run's `privacy_migration` replaces them and appends one `privacy-ids` corrections line; the
  append-only check accepts stages 0..k in full, in order; `register.redact` rewrites the register
  copies at regeneration; a branch that still shows an old text maps to the same id (no second key).
- **Register regenerated** with this code: 65 rows changed (same ids, same order), every other
  line identical to main's code's regeneration; `BAR.md` byte for byte identical to main's code's.
- **Guard test** (`tests/test_no_downloaded_data.py`):
  - New `test_no_private_source_in_research_keys`: every research key the record would take from
    the tree (`ledger.tree_research_keys`: rows of `research/tries.md` and the register, ideas of
    `research/ideas.md`), lower case as the record keeps it, against every name folded
    (case-insensitive, whole words); a listed key (an opaque id in the record) is skipped. No
    start line: a row is checked wherever it sits. Without stage 2 it fails on 64 rows of
    `research/tries.md`; with it, 0.
  - The two logs (`research/tries.md`, the register) are matched folded line by line; regex
    patterns fold everywhere; words and hosts already did.
  - The register has no start line any more (all 5,900 lines checked).
  - Other files keep the registry's case rule for its `case_words`. Folded there, they hit 118
    lines in 61 files that pass today (`LICENSE` among them): 82 of them only through the 5 case
    words that are ordinary English words in lower case. Making the whole tree case-insensitive
    would fail main on plain words, so this change does not (a deviation from the ruling's letter,
    kept to what the record copies; lead's call below).
- `ledger._register_rows` split into a per-text reader (`_register_text_rows`) so the test reads
  the tree alone; no behaviour change.

## Why line 5817 sat above the guard's start line

- **5817 itself is a pre-guard row.** It entered main's register at 7d5c2ead (2026-12-08 11:03 UTC);
  the guard (6b59f225, 16:04 UTC) set the start line 5824 when the register had 5,823 lines, with
  this row at line 5817. So the guard allowed it on purpose, like the other 60 pre-guard hits. It
  is not in `paper-trail` only because the last daily run (07:50 UTC that day) came before it.
  No row has been inserted above line 5824 since the guard (all 76 rows added since sit at 5824 or
  later).
- **But the fixed start line is unsafe for the register.** The register is generated:
  `register.merge` sorts every row by (time, id) at each regeneration, so a row written earlier on
  a lane branch and pushed later lands above rows already there. On main this happened in 4 of the
  20 register commits since 2026-12-01 (22 rows inserted above the previous end). Such a row
  would land above any fixed cut and never be checked.
- **Fix:** with stage 2 the register's pre-guard hits are redacted, so the register needs no cut:
  every line is checked; and every research key of every row (tries.md and register, any
  position) is checked by the new key test. `research/tries.md` keeps its cut 5844 for its plain
  text only (append-only, rows land at the end); its rows' keys are checked regardless.

## Before and after

Frozen snapshot of 409 remote refs (main 5ccd26e7), fresh copy of `paper-trail` at afa9f9a2,
every run inside `unshare -rn`, every request refused locally, fixed clocks, nothing pushed.

| Count | Before, main code | Before, this code | Day 1 main code | Day 2 this code | Day 3 this code | Day 1 this code (alone) |
|---|---|---|---|---|---|---|
| Research tries N | 5,922 | 5,922 | 5,922 | 5,922 | 5,922 | 5,922 |
| Scoreboard N | 5,934 | 5,934 | 5,934 | 5,934 | 5,934 | 5,934 |
| Research Sharpes (count; digest) | 678; 09b5f3e4 | same | same | same | same | same |
| Register N; N_eff; pick bar z | 1,761; 798.104; 4.8353 | same | same | same | same | same |
| Live strategies | 12 | 12 | 12 | 12 | 12 | 12 |
| Record lines; distinct keys | 6,020; 6,020 | same | 6,112; 6,112 | 6,112; 6,112 | 6,112; 6,112 | 6,112; 6,112 |
| Lines with a stage-2 old key / its id | 62 / 0 | 62 / 0 | 63 / 0 | 0 / 63 | 0 / 63 | 0 / 63 |
| Lines matching a guard name (folded) | 62 | 62 | 63 | 0 | 0 | 0 |
| `privacy-ids` corrections lines (counts) | none | none | 8 | 8, 63 | 8, 63 | 70 |

(The snapshot holds lane branches not yet merged, so N is above main's BAR.md; what matters is
that it does not move.)

**Chain** (main code, then this code twice; each day committed as the runner would):
replacements 8 (stage 0; main's code also writes the stage-1 key as its id), then 63, then 0 (no
new corrections line, no change to the record). `check_record` passed at the start of each run
and again at the end; the final record equals the full redaction of day 1 byte for byte;
`check_append_only` (this code) passes, 12 changing commits. Main's code refuses the final record
(the rollback caveat, as for #485/#501).

**Daily dry run** (public mode, clock 2026-12-09T04:00Z): main (A), this branch (B) and this code
on main's tree (B2): stderr (20 lines), the 11 problem lines (all refused fetches) and the 20
refused requests identical; stdout identical but for the migration line (8 replaced in A, 70 in
B and B2: the video links plus 62; the 63rd key arrives as its id). Record trees: B = B2; A vs B
differ only in `ledger/research_tries.jsonl` (B = the full redaction of A, byte for byte) and in
the count of the one `privacy-ids` line of `ledger/corrections.jsonl`. Every report identical.

**Append-only refusals** on the real record (this code; each case uncommitted and committed):

| Case | Day-1 record (stages 0, 1 applied) | afa9f9a2 record |
|---|---|---|
| all stages in full | accepted | accepted |
| all stages in full plus an appended line | accepted | accepted |
| stage 2 in part (every listed key but one) | refused | refused |
| stage 2 before stage 0 (out of order) | n/a (0, 1 already applied) | refused |
| an unlisted key given its sha id (extra key) | refused | refused |
| another field changed on a stage-2 line | refused | refused |
| a line of another record file changed | refused | refused |

Unit tests (`tests/test_register_redact2.py`, made-up texts): the shipped stage (65 entries, 63
keys, stages (0, 1, 2)), duplicate rows sharing one id, stages one by one or at once, and the five
refusals above.

**Guard test with the private registry**: 10 passed on this branch (with the regenerated
register). On main with this test file: the 65 register lines fail (they are what stage 2
redacts).

**Checks**: ruff, format, mypy (393 files) clean; full suite in 3 file shards without `-n`
(inside `unshare -rn`): 2,742 passed, 4 xfailed, 0 failed. After merging main (1e1fd4f3; main's
register then 5,907 lines), with the register regenerated in the tree: ruff, format, mypy (398
files) clean, 2,782 passed, 4 xfailed, 0 failed; the regeneration changes exactly the 65 listed
rows (same ids) and adds 4 rows from lane branches, none matching a guard name.

## Timing (read before merging)

- **Main's code reads this branch's register.** The daily runner reads every branch's register;
  main's code takes a stage-2 row's Variant (its id) as a plain new key. With the redacted
  register on a pushed branch, day 1 with main's code writes 63 extra lines (record 6,175 lines)
  and reports research N 5,985 instead of 5,922; this code's first run then replaces the old keys,
  N returns to 5,922, but the 63 extra lines stay (6,175 lines, 6,112 distinct keys). This is
  #501's F2 at 63 keys instead of 1.
- So the regenerated register is committed last, only after a daily run has finished, and this PR
  must merge before the next daily run starts (CoS runner rule: merge soon after a run). If a run
  is about to start and the PR cannot merge first, revert the register commit on the branch
  (the code alone changes nothing for main's code) and redo it after.
- **Old code cannot regenerate the register** once this lands (#501's F1): main's
  `read_register` refuses stage-2 rows it does not list. A lane must merge main before it
  regenerates. The daily runner and CI do not call it.

**Register committed after the daily run** (paper-trail c46dfbdf, 2026-12-09 06:58Z, which applied
stages 0 and 1: 8 replaced): main merged in (7645caa8), regenerated inside `unshare -rn`: 5,907 ->
5,915 lines, exactly the 65 listed rows changed (same ids, order kept), 8 new rows from lane
branches, 0 guard hits (folded) in the register; guard test with the private registry and the
redaction tests pass (51). Merge this before the next daily run (timing above).

## Caveats

- **Rollback.** After a run has applied stage 2, only code with stage 2 listed accepts the record:
  a revert must keep `STAGES`, `REDACTED_KEYS` (with `redactions.STAGE_2`) and `grew`.
- **Unsalted ids**, as #485/#501: whoever holds the exact old text can confirm it.
- **History stays.** Old texts remain in main's history, in `research/tries.md` (append-only,
  before its cut) and on branches carrying old registers; all map to the same ids.
- **Folded case words** may flag a new research row that uses one of the 5 plain English case
  words in lower case. Reword the row (the record would keep it in lower case anyway).

## Follow-ups (lead's call)

- Case-insensitive matching outside the research rows: 36 lines in 16 files hit only through the
  101 case words that are not English words (files: `next-steps.md`, `research/labels-3.md`,
  `research/p8-resource-1.md`, `research/slow-1.md`, `research/results/{liquidity,macro-skill,rl-3-inputs,slow-1}.md`,
  `research/lib/{combo2_longrun,idea_macro,macro,p8resource1_inputs,rl_env,wide50,wide59,wide61}.py`).
  They may be lower-case codes of private series (the 11:38 names-to-ids ruling); a names pass
  could check them and then fold those words everywhere.
- A new key found later: the next stage, same method.

## Fresh adversarial review (2026-12-09, head b9f86347; counts, ids and hashes only)

Independent scratch: own snapshot of the 426 remote refs (main e6af11a3), fresh copy of
`paper-trail` at c46dfbdf (today's run: stages 0 and 1 applied, 8 replaced), every run inside
`unshare -rn` with every request refused, fixed clocks, own driver (not the lane's tools), nothing
pushed but this section. Code unchanged since 2d33c059 (only the register and this record moved).

**Register commit ad020996.** Against main: 0 rows removed, 8 added, exactly the 65 listed rows
changed, every common id in the same order. My own regeneration with this code on the snapshot
gives the same 5,915 lines (0 ids differ, 0 lines differ). `BAR.md` from this code and from main's
code on the same refs: byte for byte the same. Register N 1,761 unchanged.

**Chain on the post-run record** (this code three days running after today's real run):

| Count | Before (main code) | Before (this code) | Main code dry | Day 1 this | Day 2 this | Day 3 this |
|---|---|---|---|---|---|---|
| Research N; scoreboard N | 5,937; 5,949 | same | same | same | same | same |
| Sharpes (count; digest) | 678; 09b5f3e4 | same | same | same | same | same |
| Record lines = distinct keys | 6,127 | same | same | 6,127 | 6,127 | 6,127 |
| Stage-2 old texts / ids | 63 / 0 | 63 / 0 | 63 / 0 | 0 / 63 | 0 / 63 | 0 / 63 |
| Guard hits (folded) in the record | 63 | 63 | 63 | 0 | 0 | 0 |
| `privacy-ids` counts | 8 | 8 | 8 | 8, 63 | 8, 63 | 8, 63 |

- Today's run wrote the 63rd key (`bd6d8f6e5c07ccbe-1`) in plain text, so the first run after the
  merge logs **63 replaced** (confirmed), then 0 (no new corrections line).
- Day 1 record = the full redaction of main code's day-1 record, byte for byte. Main vs this code
  on day 1: stderr, the 11 problems and the 20 refused requests identical; stdout differs only in
  the migration line; scoreboard, weekly, backtest, state, decisions, tries, problems identical.
  (Days 2-3 show 17 problems: main's code on the same clock gives 17 too.)
- `check_record` passes at every step with this code.

**Append-only probes** (made-up keys, beyond the lane's five): stage 2 on a record that never had
the stage-1 key: accepted (correct: stage 1 is empty there). Refused: stage 2 alone while the
stage-1 key is present; a stage-2 key given another key's id; an 11-hex id; full redaction with two
lines swapped; with a line dropped; with the Sharpe changed on a redacted line; a hand redaction of
a line the runner did not write in its own JSON form (the migration leaves such a line alone; the
real record has none: 0 old texts after day 1). Accepted by design: the old text re-appended by
hand after the migration (an append; same key, N unchanged; the next run replaces it again).
No break found.

**Held-register hazard (#501 F2) at 63 keys: confirmed.** With the redacted register on a pushed
unmerged branch, main's code on the post-run record writes 63 extra lines (6,190) and reports
research N 6,000, scoreboard N 6,012 that day; this code's next run replaces 63, N is back at
5,937, but 6,190 lines stay (6,127 distinct keys, 126 id lines). Since ad020996 is pushed, the
hazard is live now: merge before the next daily run starts, or revert the register commit on the
branch (`git revert ad020996`, no force-push) if a run starts first. The lane's post-run steps
(regenerate after a run, check only the 65 listed rows change, guard test with the registry,
commit, merge before the next run) are correct and complete; add: after the merge, check that the
next run's corrections line says 63 and that its record has 0 folded guard hits.

**Revert safety** (code tried against the post-run record c46dfbdf and the stage-2 record):
- Plain revert of #507 after a stage-2 run: main's code refuses the record (`earlier lines were
  changed or removed`, so `REFUSING TO RUN`) and would count N 6,000. Before a stage-2 run it
  puts the 65 old texts back into the register (guard test fails, hook should block).
- #485 + #501 (code before #485) on today's record: refused. #501 alone (code with #485 only):
  accepted, but N reads 5,938 (+1: the stage-1 key's old text in `research/tries.md` is a new key
  to that code), and a run would append it for good.
- **Forward-fix path:** never revert `src/grimstrade/redactions.py`, the `REDACTED_KEYS` entries,
  `STAGES`, `opaque_floor`/`opaque_variant` or `check_append_only`'s `grew`. A wrong entry costs
  only an opaque id for a harmless key and must stay once migrated; a missed key is a new stage;
  a guard-test problem is fixed in the test alone; a regeneration problem in `register.redact`
  alone. `research/runner-health-1.md` 4c's partial revert of #485/#501 still works after this PR
  (it keeps `ledger.py` and `research/register/`; `redactions.py` is untouched by it), and the same
  rule applies to #507: a partial revert must keep the files above.

**Can the private names be recovered from the hashes?** The 63 keys are SHA-256 of whole variant
texts in lower case: 66 to 1,349 characters (median 677), at least 13 words (median 110); none
is a short name. A candidate list of source names alone does not hit them; only a guess of the
whole text would. Four 13-word rows differ from a public sibling of the same idea in 4 tokens, so
a determined guesser with the template could try those: the 12-hex ids (48 bits) would confirm a
guess. But this does not matter now: 62 of the 63 texts are still in plain text in the current
tree, in `research/tries.md` (64 rows before its guard cut 5844, exempt as append-only), and all
63 in main's history and in old branch registers. The hashes add nothing to that; the redaction
protects the generated register and the record, not the repo. Under data rule 3 the open item is
`research/tries.md` itself (and history), which is a CoS call, not this PR's.

**Case-sensitivity deviation** (other files keep the registry's case rule for `case_words`):
acceptable for this PR, since only the research rows reach the record in lower case. The 36
lines in 16 files that hit only through non-English case words should get the names pass soon:
under the 11:38 ruling a lower-case series code counts as a name.

**Checks:** ruff, format, mypy clean; full suite inside `unshare -rn` (loopback up) without `-n`, 3 file shards: 2,782 passed, 4 xfailed, 0 failed, 0 skipped;
the guard tests with the private registry pass at this head (they fail at 2d33c059 without the
register commit, as the record says).

**Verdict: merge after today's run (already finished), before the next daily run starts.**
