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

DRY

## Held step: the cleaned `research/tries.md` row and the regenerated register are NOT committed

HELD

## Replay3 parameters for the lead

REPLAY

## Caveats

- **Fix forward only.** After a run has applied stage 4, only code with stage 4 accepts the record
  (old code: `earlier lines were changed or removed`). Never revert `STAGE_4`, `LOG_TEXTS`,
  `LOG_ROWS_4` or `_CLEANED_KEYS`.
- **Unsalted id, public text**: the cleaned note and the 48-bit id together pin the three values
  to whoever searches the space of plausible levels; the old text is in git history anyway (the
  ruling leaves history untouched), so the redaction removes the values from the current files and
  the record, not from history.
- **Other branches** still carry old copies of `research/tries.md` and the register; they map to
  the same id (no new key) and age out as branches are merged or left.
