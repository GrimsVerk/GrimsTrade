# names-ids-4: plain-word names for six private-source series codes (2026-12-09)

Engineering and naming lane, no try. CoS ruling of 2026-12-08 11:38 (names-to-ids-2): a private
source's own series codes count as names, in code identifiers too. labels-3 (section 5) left the
lower-case feature, variant and helper names built from P8's codes as a follow-up; a private
check (names-pass-3) listed the lines. This lane renames the names built from six of those codes.
Which codes, and the old-to-new map, are in the private registry only (`[P8] variant_tokens`).

## 1. What changed

- **Before**: 94 lines in 26 tracked files (outside `research/tries.md` and the register) carried
  one of the six codes, in any case and joined form (`_`, `-`, digits). **After**: 0.
- Plain-word names now: 10-year Treasury yield `ust10y` (feature, RL input, `combo2_longrun.ust10y`,
  `wide33b.load_ust10y`, yt-skill's `ust10y_chg91`), Fed total assets `fed-assets` (liquidity tag,
  variant `fed-assets-and`, feature `fed_assets_yoy`), fed funds `ffr30` / `ffr_chg182`, and three
  local variables (`cap_util`, `starts`, `nonres_inv`) in wide-50, wide-59 and wide-61.
- Files: 13 research modules, 2 tests (`test_long_x`'s fixture header is now a made-up name;
  a new `test_snaps` case), 12 records and results files, `next-steps.md`.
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
  - `macro_skill.py` (`results/macro-skill.md`, stdout): equal; byte-identical to the committed file.
  - `yt_skill.py` (`results/yt-skill.md`, stdout): equal. (A re-run wraps the header text
    differently from the committed file on main too; the committed file was edited, not rewritten.)
  - `slow1_ic.py --report`: equal (renders through `snaps.new_variant`).
  - `p8resource1_inputs.py` (the table row in `p8-resource-1.md`): equal.
  - `macro_check.py`: equal apart from its timing line.
- Not re-run: `rl3_input_ic.py` and `slow1_ic.py --posthoc` (they need RL 2's tables, which are
  not in the held research data on this machine) and `idea_macro.py` (a full macro card backtest).
  Their committed outputs were edited mechanically (names only). wide-50/59/61, `combo2_longrun`
  and `wide33b`: renames of a local variable or a function and its callers; their tests pass.
- Tests touched: `test_snaps`, `test_long_x`, `test_deep1_combo`, `test_macro_asof`, `test_rl_env`,
  `test_slow1`, `test_wide50`, `test_wide59`, `test_wide61`, `test_no_downloaded_data` (with the
  private registry): pass. ruff, ruff format, mypy: clean.

## 3. Frozen rows and the public record

17 research keys (variant cells of frozen `research/tries.md` rows, all above the guard's start
line, and their register mirrors) contain one of the six codes. The record (`paper-trail`) keeps
research keys, so these reach it. 9 of them are already in register-redact-2's stage 2 (PR #507);
the other 8 need a stage 3 of `REDACTED_KEYS`. Their hashes are in the private follow-up list for
a stage-3 lane; this lane writes no stage.

## 4. Follow-ups

- Stage 3 of `REDACTED_KEYS` (after #507): the 8 keys above, with whatever names-pass-4 adds.
- The names built from P8's other codes (labels-3 section 5): not in this lane.
- `slow1_ic.py --report` on main re-prints three input names built from another private source's
  index names from the saved screen (labels-2 relabelled the committed file by hand). A
  `new_variant`-style map for those tokens, matched as whole names, would close it.
- The guard switch to substring matching (CoS 2026-12-09 08:00) is a separate PR.
