# labels-3: open publishers' series named by the publisher's own code, not P8's

Lane labels-3, 2026-12-08 (engineering and records; follows labels-2, PR #445, and
p8-resource-1, `research/p8-resource-1.md`). Mechanical relabel of the current tree only:
history untouched, frozen rows of `research/tries.md` and `research/register/tries.jsonl` not
edited, no number changed, no try, no gate. **Counts unchanged.**

## 1. What changed

Series of open publishers (Federal Reserve Board, BLS, Labor Department ETA, Census, EIA, BEA,
the New York Fed) were keyed in public text and code by private dataset P8's own mnemonics,
including the 67 series p8-resource-1 now takes from the publishers. Each such mnemonic is
replaced by one public key: the publisher named plus the publisher's own series code, or plain
words where the publisher has no code for it. The same string is used in records, cards,
results and code (dictionary keys, constants, `p8sub.SOURCES`, `COPY_LAST`, `COPY_FILES`,
`macro.VINTAGED`, ...), so a relabelled result file and a re-run agree byte for byte.

| Publisher | Public key form | Examples |
|---|---|---|
| Board, H.15 | `H.15 <series name>` | `H.15 RIFLGFCY10_N.B`, `H.15 RIFLGFCY10_N.M`, `H.15 RIFSPFF_N.D`, `H.15 RIFSGFSM03_N.B` |
| Board, H.15 (the two spreads P8 computes) | `H.15 <a> minus <b>` | `H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B`, `H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B` |
| Board, H.4.1 / H.6 / H.8 / H.10 / G.17 / G.19 / Z.1 | `<release> <series name>` | `H.4.1 RESPPMA_N.WW`, `H.6 M2.M`, `H.8 B1002NCBAM`, `H.10 RXI$US_N.B.EU`, `G.17 IP.B50001.S`, `G.17 CAPUTL.B50001.S`, `G.19 DTCTLR.M`, `Z.1 FL663067003.Q` |
| BLS | `BLS <series id>` | `BLS CUSR0000SA0`, `BLS CUUR0000SA0`, `BLS CES0000000001`, `BLS LNS14000000`, `BLS WPU00000000` |
| Labor Department, ETA | plain words | `ETA 539 initial claims SA`, `ETA 539 initial claims NSA` |
| Census, New Residential Construction | plain words | `Census NRC starts total SAAR`, `Census NRC permits total SAAR` |
| EIA | `EIA <series>` | `EIA RWTC` |
| BEA | `BEA <NIPA series code> <frequency>` | `BEA A576RC`, `BEA DPCERC monthly`, `BEA A191RC quarterly`, `BEA A008RC quarterly`, `BEA DHUTRC annual`, `BEA A782RC quarterly` |
| BEA fixed assets, and series with no public code (P8 copies) | plain words | `BEA government net capital stock annual`, `BEA real manufacturing and trade inventories (P8 copy)`, `G.5 monthly German mark rate (P8 copy)`, `H.10 daily German mark rate (P8 copy)`, `H.10 major-currencies dollar index (P8 copy)`, `spliced monthly WTI spot price (P8 copy)`, `NY Fed overnight reverse repo total (P8 copy)` |

Where the codes come from: Board series names are the names the code reads in the Board's own
package files (`fedh15.py`, `fedboard.py`, p8-resource-1); BLS ids are the `series_id` column of
BLS's own flat files; `RWTC` is EIA's own series (file `RWTCd.xls`). BEA codes are BEA's NIPA
series codes as P8's ids embed them; they are **not checked at BEA** (its data paths are
robots-disallowed, p8-resource-1 section 2): the BEA hand download (next-steps fetch list
item 12) should confirm them. ETA and Census publish no series code for these tables, so the
key names the report and the column.

The map from public key to P8's own id is in the private registry (`[P8.ids]` in
`<private_dir>/datasets.toml`); P8's mnemonics go into the registry's `[guard]` list once this
lane is merged (pending file `labels-3-guard-pending.toml`, so other branches' guard tests keep
passing meanwhile).

## 2. Kept: the P8 mnemonic is also the publisher's own id

| Id | Publisher | Checked against |
|---|---|---|
| WPU01, WPU012, WPU0121, WPU013, WPU0211, WPU051, WPU0531, WPU0561, WPU10, WPU101, WPU102, WPU1022 | BLS, PPI commodity indexes | `series_id` column of BLS's `wp` flat files (cached 2026-12-08: farm products, processed foods, fuels, metals) |
| PRS85006173 | BLS, productivity and costs | `series_id` column of BLS's `pr.data.1.AllData` (cached 2026-12-08) |
| Shiller's 10-year yield column label (plain words since names-ids-5: the CoS ruled 2026-12-09 that it counts as P8's code) | Shiller's `ie_data.xls` column label (an open third-party file) | the file's own header; no code reads it by name since names-ids-5 |

## 3. Code

- `research/lib/snaps.py`: `p8path` now also maps every public key in a path to P8's own id
  (the copies keep their file and folder names), `p8_id(key)` and `p8_key(id)` look the map up
  (without the registry both return their argument, so CI and offline tests run unchanged), and
  `p8_copy` falls back to `p8_id` for keys that carry no private-publisher tag.
  The pin of P8's 10-year copy is now `snaps.P8_UST10Y_PIN`.
- Readers of retired P8 copies resolve file names through `p8path` / `p8_id`
  (`p8sub.read_copy` and `COPY_FILES`, `long_x_build.p8v`, `long_macro_build.p8v4`, `macro.py`,
  `invest1`, wide-31/32/35/49/50/58/59/60/61, `parkedgates1`, the two check scripts and the
  retired fetchers' stand-in URLs); vintage headers keyed by P8's ids are looked up with `p8_id`
  (wide-60) and file stems listed back to keys with `p8_key` (data-long-3's coverage table).
- Code identifiers spelled as P8 mnemonics are renamed (the 10-year yield constants of
  `parkedgates1` and `wide35` -> `UST10Y`, wide-35's claims constant -> `CLAIMS_SA`, `strike1`'s
  unemployment constant -> `UNEMPLOYMENT`); wide-35's NSA claims path is its own constant now (it was a string replace on the SA path).
- Runner (`src/grimstrade`, `.github`): **no change**.

## 4. Checks

- **No number changed**: a script compared, for every file this branch changes (191 files),
  the multiset of numbers on the merge base and on the branch, after removing the series codes
  themselves. Equal in 186 files; the 5 others only gain numbers in new text (the handoff
  line's date in `next-steps.md`, and code: a new path string, `[0]`-style indices and
  "labels-3" comments in `snaps.py`, `p8sub.py`, `p8exit1_check.py`, `wide35.py`). This record
  and its tries row are new.
- **Re-runs from the cache, byte-identical to the committed (relabelled) results**: wide-61
  (`invest-rate.md`, `public-capital.md`, and the dry run), wide-35 (`inflation-memory.md`,
  `claims-slowing.md`), wide-58 (`wage-cover.md` and the other wide-58 outputs, dry run),
  wide-59 (`shelter-share.md`, `starts-gap.md`, dry run).
- **Re-runs equal to main's re-run** (relabelled): `long_x_build` (`data-long-3.json`,
  `data-long-3.md`) and wide-60 (`bank-safe-share.md`, `wide-60-dry.md`). Their committed files
  differ from a re-run on main as well (data-long-3: the publisher revisions p8-resource-1 lists;
  wide-60: one header line labels-2 relabelled differently from the code), so they were not
  rewritten here.
- Daily dry run (`run_daily` on fresh local clones of `paper-trail`, network refused with
  `unshare -rn`, both code trees cloned from one snapshot of the branches so the research-tries
  scan sees the same refs), main vs branch: identical stdout (exit 1 from the refused network),
  same files written, identical apart from timestamps. The note row is not a try, so the tries
  count is unchanged.
- Guard test (`tests/test_no_downloaded_data.py`): passes with the main clone's `local.toml`, and
  with the pending names merged into a temporary copy of the registry.
- Fresh review (after merging main to `f84d0b98`): three files new on main followed P8's
  mnemonics and were brought in line: the ip-asknown-1 card's dose formula (text), `h8cell1`
  (P8 vintage headers keyed by the public key with `p8_key`, as its `P8_IDS` now holds public
  keys; without this its re-run failed) and `fedrecord1` (asks `fedh15` for the Board's H.15
  codes; without this it raised a KeyError). Offline re-runs equal main's: `h8-cell-1.md` and
  `fed-record-tone-1.md` byte-identical, same stdout; wide-61 and wide-58 (full and dry)
  byte-identical to the committed files; `data-long-3` equal to main's re-run after mapping
  P8's ids to the public keys. Ten spot-checked Board and BLS codes are in the publishers'
  cached files with matching descriptions.

## 5. Not done here (follow-ups)

- BIS and Eurostat series still carry P8's ids (BIS household credit to GDP, BIS key Q.<cc>.H.A.M.770.A (P8 copy), BIS non-financial corporate credit to GDP, BIS key Q.<cc>.N.A.M.770.A (P8 copy), BIS real residential property prices, BIS key Q.<cc>.R.628 (P8 copy);
  Ireland's GDP id) in hh-credit-1, corp-credit-1, house-price-1, irish-dose-1, gate-null-5,
  jst-credit-smooth-1, panel-episodes-1, w54-lomo-1: their code builds P8 file names and parses
  P8 vintage headers from the id, so it needs a template map (`Q.<cc>.H.A.M.770.A` etc.).
- Publisher A and B series in P8's form (10-year yields, interbank and call-money rates, share price indices, bill and discount rates).
- P8 ids named only as candidates or search terms in cards (never fetched), e.g. in the
  wide-49/50/59/61 cards.
- Lower-case names derived from P8 mnemonics that are feature or variant names in frozen tries
  rows or RL observation vectors (`fed-assets-and`, `fed_assets_yoy`, `unemp_rise`, `ip_yoy`,
  `payrolls_yoy`, `ust10y`, `ffr30`, `ffr_chg182`, `ust10y_chg91`; names-ids-4 renamed those built
  from six of the codes, shown here in the new spelling), and helper names
  (`combo2_longrun.ust10y`, `wide33b.load_ust10y`, `strike1.parse_unemp`, wide-49's credit folder
  constant, `CREDIT_DIR` since names-ids-5, its folder name from the registry): renaming them
  needs `snaps.old_variant` tokens for the P8 mnemonics in every module that matches frozen rows (deep-1, slow-1, rl).
- `p8sub`'s parameter names still say `p8_id` where they now take a public key.

## Correction note (2026-12-15, p8-treasury-prefix-1)

Two readers still built or tested P8's own prefix for the Treasury constant-maturity yields after
this lane: `long_x_build.validate_bonds` (so it read the retired P8 copies, not the H.15 file
behind the public keys) and `smoothscreen1_run.load_long_x` (its yield-or-price test, which
stopped matching the renamed ten-year key, so a re-run would have screened that yield as a price).
Both fixed by p8-treasury-prefix-1; no committed number changes (`research/p8-treasury-prefix-1.md`).
