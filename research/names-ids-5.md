# names-ids-5: plain words for the last code-derived labels of names-ids-4 (2026-12-09)

Engineering and naming lane, no try, no statistic. It closes three open follow-ups of
names-ids-4 (#533, `research/names-ids-4.md` section 5). Mechanical: no number changes, runner
(`src/grimstrade`, `.github`, `paper-trail`) untouched, `research/tries.md` rows on main and the
register untouched (stage 3, #538, owns them), history not rewritten.

## 1. What changed

- **The 10-year yield column label (CoS ruling 2026-12-09: SWAP).** Shiller's `ie_data.xls`
  column label counts as P8's own series code. 48 lines in 21 files (records, cards, results,
  `research/SUMMARY.md`, `next-steps.md`, five research libraries, one test) now say "10-year
  yield", "10-year yield column" or "10-year long rate". Code:
  - `long_bond.YIELD_LABEL` is removed: no module read it (`parse` finds the bond-return column
    only), so no label has to come from the registry after all.
  - `invest1.load_shiller` keys the yield column `ust10y` (the plain name names-ids-4 gave the
    10-year Treasury yield); the column is still read by position (6).
  - `smoothscreen1_run` labels the series "10-year long rate".
  - `tests/test_long_bond.py`'s made-up sheet uses a plain header.
- **wide-49's cache-folder constant.** The constant is now `CREDIT_DIR` (wide-32's revolving
  consumer credit vintages). Its folder name on disk is P8's own id of that series in lower case;
  the code now builds it from the public key (`wide32.SID`) through `snaps.p8_id`, so the id
  comes from the private registry. Readers: `wide49.repro`, `shiftwave1`. Two follow-up lines in
  `research/labels-3.md` name the constant in plain words.
- **slow-1's `--report`.** The saved screen (written before labels-2) spells four inputs with
  P10's index names in lower case; `--report` re-printed them (the brief counted three names; there
  are four inputs: the level, two term-structure inputs and the volatility-of-volatility ratio). New
  `snaps.new_input` / `snaps.old_input` map them as WHOLE names, built from `P10_INPUTS` (the
  public names `iv`, `iv_term`, `iv_term6`, `volvol_iv`) and the registry's `[P10] names`
  (letters a and b); no new registry entry. `slow1_ic.saved()` renders the public names, and the
  post-hoc read of the saved rotations maps back with `old_input` (the rotations stay keyed by
  the saved spelling). Any other name passes through unchanged.

## 2. Checks (offline, from the cache, under the open-audit hook)

| Module | How | Result |
|---|---|---|
| `slow1_ic.py --report` | before (main) and after, against `results/slow-1.md` | before: 16 table lines differ, input names only; after: byte-identical to the committed tables (lines 1-273; the post-hoc part comes from `--posthoc`); numbers equal |
| `smoothscreen1_run.py` | main (`883c27d8`) and this branch, same machine | json and md equal apart from the series label (two rows) and the generation time |
| `investrescore1.py --no-log` | branch, against the committed `results/invest-rescore-1.md` | equal apart from the generation time (exercises `invest1.load_shiller`'s renamed key) |
| `ecyparts1.py --no-log` | branch, against the committed `results/ecy-parts-1.md` | equal apart from the generation time |
| `wide49_fetch` / `wide49` | sha256 of the resolved folder path, before and after | equal (the folder itself is a cloud fetch, not on this machine) |

- Both smoothscreen runs on this machine give 554 rows and two loader errors: two P8-origin
  loaders now refuse under `snaps.p8_guard` (quarantine, p8-slip-2), so the run on this machine no
  longer reproduces the committed file's row count. That is the quarantine working, not this lane;
  the committed results were not rewritten.
- Not re-run: `slow1_ic.py --posthoc` (needs RL 2's tables, not on this machine); its name lookup
  is covered by the new `test_p10_inputs_map_whole_names`.
- Tests touched: `test_snaps` (new test, made-up index names), `test_long_bond`. Also run:
  `test_wide49`, `test_p8exit`, `test_shiftwave1`, `test_slow1`, `test_ecyparts1`,
  `test_invest1_asof`, `test_investrescore1_inputs`, `test_smoothscreen1`,
  `test_no_downloaded_data` (with the private registry): pass.

## 3. Guard

On this branch the substring matcher of names-ids-4 flags, outside the register, only the two
lines names-ids-4 left to stage 3 (the idea key row in `research/ideas.md` and the generated
`research/register/moments.jsonl` row). 55 line entries of the registry's dated
`[guard.existing]` note no longer match any line of the tree (one entry can cover two equal lines
of one file); with those 55 removed the guard still passes (checked). The list went to the CoS
in the lane's hand-back; this lane did not edit the private note. Key entries are unchanged (the
column label's two research keys sit in frozen rows: stage 3).

## 4. Follow-ups

- CoS: drop the 55 `[guard.existing]` line entries (hand-back list).
- Stage 3 (#538): the idea key in `research/ideas.md`, the `moments.jsonl` row and the register
  rows; then the rest of the note.

## 5. Notes

- **2026-12-09 (review-nits-1): the credit folder fails clearly without the registry.** Without
  the private registry (or without an id for the series in it) `snaps.p8_id` hands back the
  public key, so `CREDIT_DIR` silently became a wrong path with a space in it. The constant is
  now a function, `wide49_fetch.credit_dir()`, that raises `privdata.PrivateDataError` with a
  message naming only the missing registry entry; readers `wide49.repro` and `shiftwave1.load`
  call it. Test `tests/test_wide49.py::test_credit_dir_fails_clearly_without_the_private_registry`.
  Checked under `research/lib/p8audit.py` (exit 0, no data file opened): with the registry the
  function gives exactly the path the old constant gave. Outputs not re-run: `wide49.py` and
  `shiftwave1.py` read the cloud run's French factor files of 2026-12-07, which are not in the
  desktop cache (the re-run stops on the first missing French file, before any P8 read); the
  change leaves the resolved path identical, so no committed number can move.
