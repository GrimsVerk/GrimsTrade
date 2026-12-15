# p8-treasury-prefix-2: open re-sources first in data-long-3's coverage table

Lane p8-treasury-prefix-2, 2026-12-15 (lead 4; follow-up of p8-treasury-prefix-1, PR #609,
record section 4, and the fresh review of #609). Card `research/cards/p8-treasury-prefix-2.md`,
pushed before any number. Data compliance only: no mechanism, no gate, no try. **Counts
unchanged. No recorded gate verdict and no SUMMARY figure changes.**

## 1. What changed

- `research/lib/long_x_build.py`: `coverage()` no longer lists the P8 vintage folder
  (2025-11-10). It takes a fixed list, `COVERAGE_SERIES` (long_x_fetch's plan less publisher B's
  rates for the four markets with no copy, plus the held BLS PPI copy WPU0211 that the plan no
  longer names: the 91 series of the committed table), in the folder's old order (resolved
  through the registry, no file opened), and reads each through `p8v`. So the 39 series with an
  open re-source (`p8sub.COPY_LAST["data-long-3"]`: H.15, H.10, BLS PPI, EIA oil) come from
  their publishers, cut at the copy's last day; only the other 52 read the retired copy, under
  `p8_guard`. The report heading says so.
- `validate_bonds`: unchanged in code; a comment names its one remaining P8 read (section 3).
- `research/lib/smoothscreen1_run.py`: the three daily raw rows (`DAILY_RAW`) are grouped as
  "Board H.15/H.10" (`DAILY_RAW_GROUP`), not "P8 vintage". `research/results/smooth-screen-1.{md,json}`:
  the same three group fields relabelled; nothing else in those files changed.
- `tests/test_p8sub.py`: three offline tests (the list equals the committed table's series and
  holds every re-sourced id; a re-sourced row is read from the open file with no reproduction
  flag while a P8-only id is still refused; the group label).
- Dated note on #609's record (`research/p8-treasury-prefix-1.md`, section 6).

No `tries.md` row (precedent: p8-resource-1, names-pass-p8codes-1/2, p8-treasury-prefix-1).

## 2. Series still read from P8 in `coverage()` (52)

No open re-source on disk for these; each stays a retired copy, read only under a reproduction
flag:

- G.5 monthly German mark rate (P8 copy), 1971-2001 (the Board no longer lists it).
- Spliced monthly WTI spot price (P8 copy) (compiled from a private vendor before 1982).
- Publisher A (P12) monthly rates, 11 markets each (AU, CA, CH, DE, EZ, GB, JP, NO, NZ, SE,
  US): three-month interbank rate, call money rate, ten-year government bond yield (33). The
  open route is bond-resource-1's hand download (`bondres1`, `snaps.BOND_RES1_FINMARK_PIN`):
  not on disk, `bondres1.SWITCHED` empty. Once ids are switched there, `coverage()` reads them
  from the open copy with no further change.
- Publisher B (P13) monthly rates, 6 markets each (AU, CA, DE, GB, JP, US): discount rate,
  Treasury bill rate (12).
- Publisher B (P13) monthly commodity prices in US dollars: copper, maize, US natural gas, WTI
  crude oil, wheat (5).

## 3. `validate_bonds`: publisher A's US long rate

The check "publisher A US 10y average vs H.15 month-end" reads publisher A's US ten-year
government bond yield (P12, via P8). **No open re-source exists on disk**: labels-3 and
p8-resource-1 re-sourced only the Board, BLS, ETA, Census and EIA series; publisher A's open
copy waits on bond-resource-1's hand download (not on disk; `SWITCHED` empty). H.15's own
ten-year monthly average is no substitute: the check exists to compare publisher A's series with
H.15. So this is `validate_bonds`' one remaining P8 read; besides it the block reads the held P0
ETF closes. Not changed.

## 4. Checks (offline, under the open-audit hook, no reproduction flag)

**Coverage rows from open data against the committed table** (`results/data-long-3.json`):
the 91 listed series equal the committed table's ids in the same order. Of the 39 re-sourced
rows, 38 equal the committed row (first, last, obs). **EIA RWTC differs: obs 10,029 committed
(P8 vintage) against 9,286 from EIA's file**, first and last day equal. These are the 743 days
the P8 vintage held that EIA does not list (p8-resource-1 section 3; 10,030 less the
2025-11-03 day after the cut). So a re-run of `long_x_build` would print 9,286 in that row and
the new heading. `results/data-long-3.{md,json}` are not regenerated (the builder still needs P0
and P8 reads) and are left as they are. No gate, verdict or SUMMARY figure reads this coverage
row.

**Equivalence harness** (names-pass-p8codes-2's harness as used by #605 and #609: refused reads
served synthetic data seeded by the path; byte-identical copy of review-605's script), main
`0372c15d` against this branch:

| Target | Restricted reads (main / branch) | Distinct files | Differences |
|---|---|---|---|
| `long_x_build` | 226 / 188 | 101 / 63 | only the coverage table: heading, the 38 re-sourced rows (real values replace synthetic), one added row (WPU0211, see below); 79 md lines, 79 stdout lines, JSON key `coverage` only. Every other output byte identical; the 52 P8-only rows identical. |
| `smoothscreen1_run` (data-long-3 and publisher A loaders) | same / same | 53 / 53 | only the `group` field of the three daily raw rows ("P8 vintage" to "Board H.15/H.10"); 52 rows, classes mild 3, raw 36, smoothed 6, stale 7 on both; read sequence byte-identical. |

The harness serves a restricted folder's listing from the fetch plan, which no longer names
WPU0211; so main's harness run showed 90 coverage rows, and the branch's 91 (WPU0211 now from
BLS). A real run of main lists the folder and reads all 91 copies.

**smooth-screen-1's daily rows from open data**: the three H.15/H.10 rows from the branch's
harness run (their inputs are open, so real) equal the committed rows in every field except
the group label. For information (card step 5): the EIA oil daily row, also open now, differs
from the committed row (built from the P8 vintage): n 10,027 against 9,284, acf(1) -0.0487
against -0.0510, sd 0.0277 against 0.0289; **its class stays "raw"** with the same flags, so no
smooth-screen count would move on a re-run. Its group label stays "P8 vintage", since the
committed numbers came from that copy; that row is p8-resource-1's latent change, not changed
here.

## 5. Numbers changed

None that a verdict or SUMMARY reads. Committed result files: only the three group labels in
`results/smooth-screen-1.{md,json}`; the smooth-screen counts (45 smoothed or interpolated / 43
stale / 56 mildly averaged / 461 raw / 1 too short) stay. Latent on a re-run: data-long-3's
EIA RWTC coverage obs (10,029 to 9,286) and smooth-screen-1's EIA oil daily row statistics
(class unchanged).

## 6. Scratch

Scripts and runs in the lead's scratch folder, prefixed `p8-treasury-prefix-2-` (coverage check,
harness copy, runs of both trees); not committed.
