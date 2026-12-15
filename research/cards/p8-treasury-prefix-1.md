# p8-treasury-prefix-1: the last P8-prefix Treasury reads in the long-run builders

Design note (data compliance; follows labels-3, p8-resource-1 and names-pass-p8codes-2 section 4,
lead 4, 2026-12-15). No mechanism, no gate, no re-score: **counts unchanged**.

## Why

- `long_x_build.validate_bonds` builds P8's own ids for the seven daily Treasury
  constant-maturity yields (1, 2, 5, 7, 10, 20, 30 years) from a prefix and the maturity. Those
  ids are not keys of `p8sub.COPY_LAST`, so `p8v` falls through to the retired P8 vintage copy
  (reproduction only), although p8-resource-1 re-sourced the same seven series to the Board's
  H.15 file under the public keys `H.15 RIFLGFCY<mm>_N.B` (a labels-3 leftover).
- `smoothscreen1_run.load_long_x` decides "yield" or "price" for its daily raw rows by testing
  the same P8 prefix. Since labels-3 the 10-year key no longer has it, so the code screens the
  10-year yield as a price (log changes, not first differences). The committed table predates
  labels-3 and still shows it as a yield.

## Plan (fixed before any number of this lane)

1. `validate_bonds` reads the seven series by their public H.15 keys (the labels-3 map,
   `fedh15.P8_TO_H15`; served by `p8sub.COPY_LAST["data-long-3"]`, cut at the P8 copy's last
   day). A test asserts every key it reads is served from the open file, so no P8 read is left
   in that block.
2. `smoothscreen1_run` declares the kind of each daily raw series in a table next to the loader;
   no id prefix decides it. The 10-year yield is declared "yield", the two H.10 rates "price".
3. Checks, offline, under the open-audit hook, open data only, no reproduction flag:
   - path check (registry, no P8 file read): the P8 file the old prefix ids opened is the same
     file p8-resource-1 section 3 compared with H.15 under the public key; that table's row
     (dates in both, one-side-only dates, differing values) decides whether the input changes.
   - smooth-screen-1: recompute the three daily raw rows from the open H.15 and H.10 files with
     main's code and with the branch's code, and compare each with the committed
     `results/smooth-screen-1.json` row field by field.
   - data-long-3: `long_x_build`'s report also reads held P0 ETF bars and P8 copies that are not
     re-sourced (the German mark and spliced WTI series), so it cannot be regenerated from open
     data. names-pass-p8codes-2's equivalence harness (refused reads served synthetic data keyed
     by file name) is run on main and on the branch: expected, the branch asks for seven fewer
     restricted files and only the eight ETF-against-synthetic-bond cells differ; every other
     output byte is identical.
4. Stop rule: if any committed number in `data-long-3`, `data-long-4` or `smooth-screen-1` would
   change, or any recorded gate verdict or SUMMARY figure, the lane stops before committing the
   change and reports to the lead (file, line, size of change).

Outputs: `research/p8-treasury-prefix-1.md`, dated correction notes in the affected records, an
offline test. A `tries.md` note row only if precedent asks for one (labels-3 and
names-pass-p8codes-1/2 added none).
