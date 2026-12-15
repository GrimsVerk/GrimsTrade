# p8-treasury-prefix-2: open re-sources first in data-long-3's coverage table

Design note (data compliance; follows p8-treasury-prefix-1, PR #609, record section 4, and the
fresh review of #609; lead 4, 2026-12-15). No mechanism, no gate, no re-score: **counts
unchanged**.

## Why

- `long_x_build.coverage()` lists the P8 vintage folder (2025-11-10) and reads every copy in it
  to report each series' first day, last day and observation count, including the 39 series
  p8-resource-1 re-took from their publishers (H.15, H.10, BLS PPI, EIA oil). So the report
  needs restricted reads it does not need for those series.
- `validate_bonds` still reads one P8 copy: publisher A's US ten-year rate (the check "publisher
  A US 10y average vs H.15 month-end"). #609's card said no P8 read was left "in that block";
  that holds only for the seven daily Treasury yields.
- smooth-screen-1 shows the group label "P8 vintage" on the three daily raw rows that come from
  H.15 and H.10.

## Plan (fixed before any number of this lane)

1. `coverage()` takes a fixed list of the series in that vintage folder, by public key (the 91
   keys of the committed `results/data-long-3.json` coverage table), in the same order as
   before (sorted by the copy's file name, resolved through the registry, no file opened). A
   series with an open re-source (`p8sub.COPY_LAST["data-long-3"]`, or `bondres1.SWITCHED`) is
   read through `p8v` (publisher's file, cut at the copy's last day); only the others read the
   P8 copy, under `p8_guard`. The folder is no longer listed. An offline test checks that the
   list equals the committed table's ids and that no re-sourced id is read from P8.
2. `validate_bonds`: publisher A's US ten-year rate switches only if an open re-source exists
   and is on disk (bond-resource-1's hand download, `bondres1.SWITCHED`). If not, the code
   comment and the record name it as the block's remaining P8 read; no change.
3. Record note on #609: a dated note appended to `research/p8-treasury-prefix-1.md` naming
   `validate_bonds`' remaining P8 read, and that restricted reads fell from 233 to 226 while
   distinct restricted files stayed 101 (coverage read the whole folder).
4. smooth-screen-1: the group label of the three daily raw rows (`DAILY_RAW`) changes from
   "P8 vintage" to "Board H.15/H.10" in code and in `results/smooth-screen-1.{md,json}`, only
   if that changes nothing else.
5. Checks, offline, under the open-audit hook, no reproduction flag:
   - coverage: for each re-sourced id, the row from the open file against the committed row
     (first, last, obs). Expected equal, except EIA oil, whose P8 vintage held 743 days EIA
     does not list (p8-resource-1 section 3): its obs would fall on a re-run.
   - equivalence harness of names-pass-p8codes-2 / #609 (refused reads served synthetic data
     seeded by path), main against branch: `long_x_build` (expected: only the coverage rows of
     the re-sourced series differ, as real data replaces synthetic; fewer restricted reads and
     files) and `smoothscreen1_run` (expected: only the group field of the three rows differs).
   - smooth-screen-1's three daily rows recomputed from the open files with the branch's code
     against the committed rows: every field equal except the group label.
   - For information only: the EIA oil daily row of smooth-screen-1 recomputed from EIA's file
     against the committed row (built from the P8 vintage); its class decides whether any
     smooth-screen count would move on a re-run. Not changed here; reported.
6. Stop rule: if any recorded gate verdict or SUMMARY figure would change, the lane stops
   before committing the code and reports to the lead (file, line, size).

Outputs: `research/p8-treasury-prefix-2.md`, the dated note on #609's record, an offline test.
No `tries.md` row (precedent: p8-resource-1, names-pass-p8codes-1/2, p8-treasury-prefix-1).
