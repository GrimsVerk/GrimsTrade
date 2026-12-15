# names-pass-p8codes-2: P8's own series codes out of the long-run macro builders (second pass)

Lane names-pass-p8codes-2, 2026-12-15 (lead 4; follow-up to `research/names-pass-p8codes-1.md`,
PR #595). Mechanical relabel under the CoS rulings of 2026-12-08 11:38 UTC (a restricted
source's own series codes count as names, even when the publisher is open) and 2026-12-15 15:10
(the label cites the publisher's own code where it has one). History untouched; append-only
logs not edited; runner untouched; no number changed, no try, no gate. **Counts unchanged.**

## 1. What changed

The places p8codes-1 deferred: publisher A's monthly ten-year yields, three-month interbank
and call-money rates, share price indices and CPI, and publisher B's discount and Treasury bill
rates and five commodity prices, all held as P8 copies and so far spelled with P8's own ids.

- **Keys** (`research/lib/snaps.py`): thirteen public keys, plain words plus the publisher's own
  code, with a country placeholder where the series is per country:
  - publisher A, MEI subject codes: `PUBA_LONG` (IRLTLT01, 10-year government bond yield),
    `PUBA_3M` (IR3TIB01, 3-month interbank rate), `PUBA_CALL` (IRSTCI01, call money rate),
    `PUBA_SHARES` (SPASTT01, share price index), `PUBA_CPI_M` / `PUBA_CPI_Q` (CPALTT01, CPI all
    items, monthly / quarterly; three-letter country codes, as the publisher uses them);
  - publisher B, legacy IFS indicator codes: `PUBB_DISCOUNT` (FID_PA, discount rate),
    `PUBB_TBILL` (FITB_PA, Treasury bill rate); PCPS commodity codes: `PUBB_OIL` (POILWTI),
    `PUBB_COPPER` (PCOPP), `PUBB_WHEAT` (PWHEAMT), `PUBB_MAIZE` (PMAIZMT), `PUBB_NATGAS`
    (PNGASUS).
  Every key ends in "(P8 copy)". `snaps.p8_label(key, c)` fills the country in (e.g.
  "publisher A MEI IR3TIB01 JP 3-month interbank rate (P8 copy)"); it needs no registry.
  `p8_id`, `p8path` and `p8_key` map a label to and from P8's own id through the private
  registry's `[P8.series]` templates (the table p8codes-1 added; `snaps.p8_series` reads it),
  so file paths, fetch plans and listings resolve exactly as before. Without the registry (CI,
  another machine) a label stays as it is and a read of a P8 copy fails on the missing file.
  `p8_label_country` gives the country back from a label. The two p8codes-1 keys for
  publisher A's unemployment rates (MEI LRHUTTTT, LMUNRRTT) have a `{c}` template but no
  country placeholder in the key, so the label map skips them: their readers still call
  `snaps.p8_series(key, c)` directly, as p8codes-1 left them (behaviour unchanged).
- **Builders** (57 code occurrences in 11 modules): `long_x_fetch` and `long_macro_fetch`
  (fetch plans), `long_x_build` (`short_rate`, `us_short`, the foreign 10-year panel entries,
  the validation of publisher A's US long rate and publisher B's copper and wheat),
  `long_macro_build` (CPI cross-check, 3-month rate check, share coverage), `bondres1` (the
  open copy's parsed series are keyed by the same labels; `p8_id` is now `label`),
  `bondres1_check` (publisher B detected by key, not by id prefix), `r99` / `r99_fetch` (R99's
  bill fallback path), `inflmemxc1`, `xs_century_run`, `smoothscreen1_run` (the share-index
  glob is built from the registry template; the country comes back from the label).
- **Tests** (18 occurrences in 3 files): `test_bondres1`, `test_p8sub`, `test_p8exit` use the
  labels; `test_snaps` gains a test of the label map (made-up ids, with and without registry).
- **Results** (200 occurrences in 6 files): `bond-resource-1.md` (re-run), `data-long-3.{md,json}`,
  `data-long-4.{md,json}`, `smooth-screen-1.json` (relabelled; see section 3 for why not re-run).
  The labels sit where the ids sat (e.g. "P8 vintage <label> (publisher A, average)").

In all 275 occurrences on 228 lines in 20 files; no tracked file on the branch spells one of
these P8 ids or their P8-only prefixes any more.

## 2. Checks

- `tests/test_no_downloaded_data.py` with the proposed guard words in a temporary copy of the
  private registry (outside the repo; `local.toml` pointed at it, restored after): passes on
  this branch (11 passed, none skipped) and flags 228 lines in 20 files on main (`ae08b6db`),
  each a line this PR changes. Proposed registry lines (the `[P8.series]` templates and the
  guard words) went to the lead, who adds them at merge.
- Append-only records (`research/tries.md`, the register, paper-trail's ledgers): no
  occurrence of these families. Nothing for the combined redaction slot.

## 3. Re-runs: byte identity

All offline, under the open-audit hook (`research/lib/p8audit.py`), one process at a time per
tree (at most 2 at once), with the temporary registry.

| Result file | How | Verdict |
|---|---|---|
| `bond-resource-1.md` | real re-run of `bondres1_check.py` (a reproduction of W63, W66, W70, W74, W76, R76, W78: the script names each gate in `GRIMSTRADE_P8_REPRODUCE` while it runs it) | main's re-run byte-identical to the committed file; the branch's re-run byte-identical to the committed file after relabelling; stdout equal too. Five gate t values are computed and unchanged (W63, W66, W74, W76, W78); W70 and R76 are "blocked: input missing" in both main's re-run and the branch's, as in the committed file |
| `data-long-3.md`, `.json` | equivalence harness (below), main against branch | byte-identical after relabelling (both files and stdout) |
| `data-long-4.md`, `.json` | equivalence harness | byte-identical after relabelling |
| `smooth-screen-1.json` (and `.md`) | equivalence harness, the two loader groups that read these series | byte-identical after relabelling |

Why not a real re-run of the last three: their readers serve no gate (`snaps.P8_READERS`:
`long_macro_build` and `smoothscreen1_run` have empty sets), and `long_x_build`'s report reads
held P0 bars (the ETF validation), which no flag of a recorded gate covers. Naming a gate only to
regenerate a data report is not a reproduction, so no flag was set. (labels-3 already found that
`data-long-3`'s committed file differs from a re-run on main: publisher revisions,
`research/p8-resource-1.md`.)

The harness (a scratch script of this lane, not committed): each builder's `main` runs under
the hook on main's code and on this branch's code. Every path the hook would refuse is never
opened: its read returns synthetic content generated from the file's own name (a seeded random
series; a listing of a P8 folder returns the files of the fetch plans that exist, by `stat`).
`snaps.p8_guard` is made to pass, since nothing restricted is read. If a label resolved to a
different P8 file than the old id, that run would get different synthetic data, and the
outputs would differ. The two trees asked for the same 101, 33 and 53 restricted files.
Their outputs agree byte for byte after replacing P8's ids by the labels: 68 label
occurrences in the harness's `data-long-3.md` (the synthetic spans change which short-rate
sources the carry table lists; the committed file has 71), 11 in `data-long-4.md`, 9 in
`smooth-screen-1.json`. The committed files got the same text replacement.

## 4. Found, not changed (for the lead)

- `long_x_build.validate_bonds` still builds P8's own ids for the Treasury constant-maturity
  series from a prefix and the maturity, and so reads the retired P8 copies, not the
  re-sourced H.15 files that `p8sub.COPY_LAST` serves for the public keys (a labels-3
  leftover). Switching to the H.15 keys removes the last P8-form name in the builders but
  changes the input (the P8 copy against the Board's file), so it is a data change for a lane
  of its own, not this mechanical pass. `smoothscreen1_run.load_long_x` tests the same prefix to
  call a daily series a yield; since labels-3 the 10-year series counts as a price there (its
  screen row's kind). Same lane.
- The IFS codes cited are the legacy IFS indicator codes (the publisher's 2025 portal renamed
  its datasets); the record of a later re-sourcing should cite the code of the file it reads.

## 5. Not done here

- Re-running data-long-3, data-long-4 and smooth-screen-1 on the real copies (no gate allows
  it; see section 3).
