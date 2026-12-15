# names-ids-4: plain-word names for six private-source series codes (2026-12-09)

Engineering and naming lane, no try. CoS ruling of 2026-12-08 11:38 (names-to-ids-2): a private
source's own series codes count as names, in code identifiers too. labels-3 (section 5) left the
lower-case feature, variant and helper names built from P8's codes as a follow-up; a private
check (names-pass-3) listed the lines. This lane renames the names built from six of those codes.
Which codes, and the old-to-new map, are in the private registry only (`[P8] variant_tokens`).

## 1. What changed

- **First pass (the six codes)**: 94 lines in 26 tracked files (outside `research/tries.md` and the
  register) carried one of the six codes, in any case and joined form (`_`, `-`, digits). After: 0.
- **Second pass (lead, 2026-12-09, from names-pass-4's private list)**: the other code-derived
  names that were safe to rename with unchanged outputs: `unemp_rise`, `ip_yoy`, `payrolls_yoy`
  (macro features), `strike1.parse_unemp`, `P8-origin` (four cards and records), a plain
  description of a P8 vintage column (`docs/data-sources.md`) and of one P8 series id (wide-60's
  card), and two made-up test fixture headers.
- **Count (substring matcher of section 3, on main `1edeea6c`)**: 129 lines in 40 files outside the
  two logs held a private name or code; on this branch 10 lines in 6 files (119 lines in 34 files
  renamed). Left, with reasons: the cache-folder constant of wide-49 and its readers (8 lines: the
  folder name on disk is P8's id; needs a registry-resolved path), one idea key in
  `research/ideas.md` (named after another private source's product; a research key: stage 3), and one row of the generated
  `research/register/moments.jsonl` (follows the register's keys: stage 3). The CoS ruled on
  2026-12-09 that Shiller's 10-year column label counts as P8's code too: 48 more lines in 19
  files (Shiller's column header is read by code), not swapped here.
- Plain-word names: 10-year Treasury yield `ust10y` (feature, RL input, `combo2_longrun.ust10y`,
  `wide33b.load_ust10y`, yt-skill's `ust10y_chg91`), Fed total assets `fed-assets` (liquidity tag,
  variant `fed-assets-and`, feature `fed_assets_yoy`), fed funds `ffr30` / `ffr_chg182`, and three
  local variables (`cap_util`, `starts`, `nonres_inv`) in wide-50, wide-59 and wide-61.
- Frozen rows and held caches keep the old spelling. `snaps.old_variant` reads the private
  `[P8] variant_tokens` beside `[P10] variant_tokens`: deep-1 finds its frozen tries rows and its
  held series files through it. The new `snaps.new_variant` maps slow-1's saved screen (written
  before the rename) to the public names when the report is rendered; its saved rotations stay
  keyed by the old spelling.
- Runner (`src/grimstrade`, `.github`): **no change**. History: no rewrite. `research/tries.md`
  rows before this lane's note and the register: not edited.

## 2. Checks

- **No number changed.** Offline re-runs from the cache on main (`1edeea6c`) and on this branch,
  compared after mapping the six old names to the new ones:
  - `deep1_atlas.py` (`results/deep-1-atlas.md` and stdout): equal; branch output byte-identical
    to the committed (renamed) file.
  - `macro_skill.py` (`results/macro-skill.md`, stdout): equal after both passes; byte-identical to
    the committed file.
  - `yt_skill.py` (`results/yt-skill.md`, stdout): equal. (A re-run wraps the header text
    differently from the committed file on main too; the committed file was edited, not rewritten.)
  - `slow1_ic.py --report`: equal after both passes (renders through `snaps.new_variant`).
  - `p8resource1_inputs.py` (the table row in `p8-resource-1.md`): equal.
  - `macro_check.py`: equal apart from its timing line (both passes).
- Not re-run: `rl3_input_ic.py` and `slow1_ic.py --posthoc` (they need RL 2's tables, which are
  not in the held research data on this machine) and `idea_macro.py` (a full macro card backtest).
  Their committed outputs were edited mechanically (names only). wide-50/59/61, `combo2_longrun`
  and `wide33b`: renames of a local variable or a function and its callers; their tests pass.
- Tests touched: `test_snaps`, `test_long_x`, `test_strike1`, `test_wide32`, `test_deep1_combo`, `test_macro_asof`, `test_rl_env`,
  `test_slow1`, `test_wide50`, `test_wide59`, `test_wide61`, `test_no_downloaded_data` (with the
  private registry): pass. ruff, ruff format, mypy: clean.

## 3. Guard: substring matching (CoS ruling 2026-12-09 08:00 UTC)

`tests/test_no_downloaded_data.py` now matches every private name of the registry's `[guard]`
table as a substring in any case (the parts of a multi-word name joined by spaces, `_` or `-`), so
names joined by `_`, `-`, digits or a case change count (names-pass-4's matcher). A hit is excused
only if the whole ASCII run of letters and digits around it is a digest (7+ hex characters with a
digit) or is on the registry's private `allow_runs` list (94 ordinary words and open sources' own
labels) and is not the name itself in capitals; or if its line or research key is on the
registry's dated `[guard.existing]` note (file and line hash, or key hash; 2026-12-09, until stage
3). The registry's regex patterns are matched as written. The same matcher checks every research
key the record would take from the tree (register-redact-2's key test, merged with #507), so a new
key is held to it wherever its row sits.

The note holds 134 line hashes (the register rows with a hit beyond stage 2, the 10 lines above,
the 10-year column label's lines) and 78 key hashes (the stage-3 key set
and the column label's keys). A new or edited line, or a new key, has no excuse but the word list.
Two lines new on main hit plain words; those words were added to the list. Test cases use made-up
names. The test passes on this branch with the private registry.

## 4. Frozen rows and the public record

17 research keys (variant cells of frozen `research/tries.md` rows, all above the guard's start
line, and their register mirrors) contain one of the six codes. The record (`paper-trail`) keeps
research keys, so these reach it. 9 of them are already in register-redact-2's stage 2 (PR #507);
the other 8 need a stage 3 of `REDACTED_KEYS`. Their hashes are in the private follow-up list for
a stage-3 lane; this lane writes no stage.

## 5. Follow-ups

- Swap the 10-year column label (48 lines; `long_bond.YIELD_LABEL` reads it from the file, so the
  label must come from the private registry) and the wide-49 cache-folder constant; then shrink
  `[guard.existing]`.
- Stage 3 of `REDACTED_KEYS` (names-pass-4's set), then delete the note's register lines and keys.
- `slow1_ic.py --report` on main re-prints three input names built from another private source's
  index names from the saved screen (labels-2 relabelled the committed file by hand). A
  `new_variant`-style map for those tokens, matched as whole names, would close it.
