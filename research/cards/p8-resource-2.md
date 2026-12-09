# p8-resource-2: re-source the inputs of W50 and W53-W56 from their publishers

Design note (data compliance and reproduction; follows p8-exit-1, p8-resource-1 and the CoS
ruling of 2026-12-09 08:55 on P8-origin data). No new mechanism, no gate, no re-score of any
reading: **counts unchanged**. Withdrawn readings are not recomputed here.

## Why

The inputs of W50 (`patent-surge`), W53 (`hh-credit`), W54 (`corp-credit`), W55
(`house-price`) and W56 (`house-value`) are read today only through P8-origin copies
(`hhcredit1.load_vintages`, `gatenull5.load_w54`, `panelepisodes1.load_w55`,
`patentgate1.load_counts`), which the 08:55 ruling allows only to re-run those gates and check
their recorded numbers. Later lanes need the same series from an open copy.

## Plan (fixed before any comparison number)

1. Per series, the origin publisher; robots.txt and terms read first (quotes and date read in
   the record); the source test (free for anyone, no account, terms allow non-commercial
   research that republishes no data) and the robots tiers. A series that fails, or whose terms
   are silent, stays private and quarantined.
2. BIS series (household and non-financial-corporate credit to GDP, real residential property
   prices): use data-wide-3's held BIS bulk files (`snaps.DW3_BIS_PIN`) where they hold the
   series; otherwise fetch the BIS bulk file that holds them (one named file, 4 s apart, into
   the cache with a sha256 manifest, never committed). W56's dose is the Dallas Fed IHPD
   (house-value-1's cached release files), so it needs no P8 input for its gate.
3. Reproduction, per gate: the recorded gate t (gate-null row and `results/`) recomputed from
   the P8 copy (allowed for this check only) and from the open copy with the same code. Pass
   when |t_open - t_P8| < 1e-10 and the row counts agree. Otherwise the record gives both
   numbers, both row counts, and the cause (the open publisher's bulk file is one current
   vintage; the gates' as-known doses use P8's dated vintages, which the open copy cannot
   supply). Also shown, because it is the design an open copy can carry: each gate's
   "latest-vintage dose, L = d - 2" cell, P8's 2025-11-30 vintage against the open file, and a
   value-level comparison of the two series (quarters in both, differing, largest gap).
   Statistics only; no raw row is printed.
4. Loaders: open-copy readers through new `snaps` pins; the P8 vintage path stays only behind
   the reproduction flag (`GRIMSTRADE_P8_REPRODUCE=<gate>`; p8-slip-2's helper if it has
   landed, else a minimal local check).
5. If time allows: the ten-year yields behind the bond gates from publisher A; otherwise a
   follow-up.

Outputs: `research/p8-resource-2.md`, a DECISIONS entry, offline tests, one `note` row in
`tries.md`. Downloads well under 2 GB, sizes in the record.
