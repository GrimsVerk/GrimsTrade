# p8-treasury-prefix-1: the last P8-prefix Treasury reads in the long-run builders

Lane p8-treasury-prefix-1, 2026-12-15 (lead 4; follow-up of names-pass-p8codes-2, PR #605,
record section 4). Card `research/cards/p8-treasury-prefix-1.md`. Data compliance only: no
mechanism, no gate, no try. **Counts unchanged. No committed number changes.**

## 1. What changed

- `research/lib/long_x_build.py`: `validate_bonds` built P8's own ids for the seven daily
  Treasury constant-maturity yields (1, 2, 5, 7, 10, 20, 30 years) from a prefix and the
  maturity. Those ids are not keys of `p8sub.COPY_LAST`, so `p8v` fell through to the retired P8
  vintage copies. It now reads them by their public H.15 keys, `UST_DAILY` =
  `H.15 RIFLGFCY<mm>_N.B` (labels-3's map, `fedh15.P8_TO_H15`), which `p8v` serves from the
  Board's H.15 file (pin `p8sub.H15_SNAP` 2026-12-08), cut at the P8 copy's last day
  (2025-11-07).
- `research/lib/smoothscreen1_run.py`: `load_long_x` decided "yield" or "price" for its three
  daily raw rows by testing the same P8 prefix. Since labels-3 renamed the ten-year key the test
  no longer matched, so a re-run would have screened the ten-year yield as a price. The kind is
  now declared in `DAILY_RAW` (ten-year yield: yield; the two H.10 rates: price).
- `tests/test_p8sub.py`: two offline tests. Every `UST_DAILY` key is served from the open H.15
  file and a fixture read needs no reproduction flag (the test runs under the open-audit hook);
  `DAILY_RAW` declares the kinds and a yield row is screened in first differences.
- Dated correction notes in `research/data-long-3.md`, `research/smooth-screen-1.md` and
  `research/labels-3.md`.

No `tries.md` row: no try, no gate, and the precedent for a re-source with no number change
(p8-resource-1, names-pass-p8codes-1 and -2) adds none.

## 2. Checks (offline, under the open-audit hook, open data only, no reproduction flag)

**Input identity (path check, no P8 file opened).** For each of the seven maturities, the file
the old prefix id resolved to (`snaps.p8path`) is the same path as the public key's P8 copy under
`snaps.DATA_LONG3_P8V_PIN`, which is the copy p8-resource-1 compared with H.15 (its section 3,
the seven `data-long-3` rows of `H.15 RIFLGFCY<mm>_N.B`): every date in both, 0 dates on one side
only, 0 values differing, maximum absolute difference 0, over the copy's full span to
2025-11-07. That check used the same H.15 snapshot (2026-12-08, the only one in the cache) and
the same parsing (missing values dropped). So the seven input series `validate_bonds` sees are
identical before and after, and so is every number computed from them.

**smooth-screen-1, real recomputation.** The three daily raw rows recomputed from the open H.15
and H.10 files (`load_long_x` with `panel()` stubbed out, since the monthly panel is not touched
here), screened with each tree's own code, against the committed `results/smooth-screen-1.json`:

| Row | main's code (`e0bdd3b6`) | this branch |
|---|---|---|
| `H.15 RIFLGFCY10_N.B daily (level)` | kind price; acf(1) 0.0119 (committed 0.0636), acf(2) -0.0466 (0.0092), VR 2/3/6 1.012/0.985/0.917 (1.064/1.091/1.114), sd 0.0162 (0.065); class stale (stale) | identical to the committed row in every field |
| `H.10 RXI_N.B.JA daily (level)` | identical | identical |
| `H.10 RXI$US_N.B.UK daily (level)` | identical | identical |

So main's code carried a latent change of the ten-year row (never committed; its class stays
"stale", so no count would have moved); the branch's code reproduces the committed row. Both
runs exited 0 under the hook (no restricted read).

**data-long-3, equivalence harness.** `long_x_build`'s report cannot be regenerated from open
data: it also reads held P0 ETF closes and P8 copies that are not re-sourced. names-pass-p8codes-2's
harness (refused reads served synthetic data generated from the file name; `snaps.p8_guard`
passes because nothing restricted is opened) was run on main's code (`e0bdd3b6`) and on this
branch. Result: outputs identical except the eight ETF-against-synthetic-bond cases, monthly and
weekly (16 lines of `data-long-3.md`, 16 of stdout, 136 JSON leaves, all under `bonds/`); on main
those cases repriced the synthetic stand-ins of the P8 copies, on the branch the real H.15 yields.
Everything else (the exact-against-duration check, monthly average against month-end, publisher
A's US rate, the Damodaran check, FX, commodities, coverage, panel) is byte-identical. The harness
shows the change is confined to those inputs; the path check above shows those inputs are equal.

## 3. Numbers changed

None. `results/data-long-3.{md,json}`, `results/data-long-4.{md,json}` (its builder does not call
`validate_bonds` or the smooth-screen loader) and `results/smooth-screen-1.{md,json}` are not
modified. No gate reads these validation cells or the screen's raw daily rows; no recorded gate
verdict and no SUMMARY figure changes (smooth-screen-1's SUMMARY counts, 45 smoothed or
interpolated / 43 stale / 56 mildly averaged / 461 raw / 1 too short, stay: the ten-year row is
"stale" either way).

## 4. Found, not changed (follow-ups)

- `long_x_build.coverage()` lists the P8 vintage folder and reads every file in it, the seven
  Treasury copies and the other re-sourced series included, to report spans. With the P0 ETF
  closes and the copies not re-sourced (the German mark and spliced WTI series, publisher A and B
  copies) this is why `long_x_build`'s report still needs restricted reads. Spans of re-sourced
  series could come from `p8v`; the rest needs an open source first (p8-resource-1 section 4).
- The smooth-screen group label "P8 vintage" on the three daily raw rows names where the series
  were first read, though they now come from H.15 and H.10. Relabelling changes result text; a
  naming pass can do it together with other P8-vintage labels.

## 5. Scratch

Scripts and runs under the lead's scratch folder, prefixed `p8-treasury-prefix-1-` (path check,
smooth-screen row check, harness outputs of both trees); not committed.

## 6. Correction note (2026-12-15, p8-treasury-prefix-2)

- The card's "so no P8 read is left in that block" holds for the seven daily Treasury yields
  only. `validate_bonds` still reads one P8 copy: publisher A's US ten-year government bond yield
  (P12), for the check "publisher A US 10y average vs H.15 month-end". No open re-source of it is
  on disk (bond-resource-1's hand download is pending), so it stays
  (`research/p8-treasury-prefix-2.md` section 3). Besides it the block reads the held P0 ETF
  closes.
- The card expected "the branch asks for seven fewer restricted files". In the equivalence
  harness restricted reads went from 233 to 226, but the number of distinct restricted files
  stayed 101: `coverage()` read the whole P8 vintage folder, the seven Treasury copies included.
  p8-treasury-prefix-2 removes that (coverage reads re-sourced series from their publishers).
