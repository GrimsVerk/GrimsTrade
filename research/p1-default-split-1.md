# p1-default-split-1: can the P1 sovereign pool be split by default status from P1 itself? (step A: no)

Lane `p1-default-split-1`, 2026-12-09 (UTC), PR #582. Research only: fake money, data already in
the local cache (no download), no change to the gym, the daily runner or the live strategies.
Follow-up 3 of [`p1-bonds-1.md`](p1-bonds-1.md): split the sovereign pool by default status, with a
default list dated as the London market knew it, and ask whether the timing of #399 lives only in
default slides or also in the war and inflation falls of borrowers that kept paying.

**Data: private dataset P1** (never named in this public repo; locations from the private
registry). Statistics only: column names, fill counts, keyword counts and cell shapes. **No price
value was used beyond a priced / unpriced presence test, and no return or fall was read**, so
no card was needed and none was written; no
`insure-check` row. Every script ran under the open-audit hook
(`uv run python -I research/lib/p8audit.py ...`), 0 refusals. Scripts are lane scratch (counts
only), not committed. The keyword list below was written in the step A script before its
first run but was not committed before that run, so its timing rests on this record; later
lanes commit such a list first.

## The answer

**Step A: no. P1's bond file carries no dated default or arrears notes, so the lane stops here.**
The route that could work is inside P1's own source: its original section file for government
loans, which is not on disk (CoS browser item below).

1. **The cleaned bond file** (the one #399 reads: 22 columns, 181,211 sovereign sterling rows
   1869-1926, 1,003 loans) has no note, remark, default, arrears or coupon-payment column. A
   keyword list written before the file was opened (default, arrears, suspension, unpaid, coupon
   notes, funding / settlement / conversion words, repudiation, certificates and scrip) hits
   **no cell outside the loan names**. In the names: "arrears" in 2 loans (2 countries, all
   1869-1889); funding, settlement or conversion words in 33 loans (14 countries); certificate
   or scrip in 17. Such a name dates the first quote of a new security after a settlement or a
   conversion, years after a default began, and mixes conversions with defaults. It is not a
   default list.
2. **The printed yield as an implicit flag.** #399's check 3 used "coupon only in months with a
   printed yield" as a rough default flag "not documented as such". On priced pool rows the
   yield is printed on 0% of rows in 1869, 6% in the 1870s and 86-94% from the 1880s; in 125
   months, all in 1869-1879, the whole pool lacks it. So it cannot date the 1870s defaults, and
   those hold the 1875-77 cluster (9 of #399's 41 falls) and the 1873-74 and 1878-79 falls.
   After 1880 there are 25 spells (3+ priced loans, under half with a yield, 6+ months) in 14
   countries, but what a missing yield means is not documented. Not used.
3. `Redeemable` text cells are mostly year ranges; the rest are short date-like or
   letter-prefixed forms; no keyword hit.
4. **The original section files do carry the needed fields.** The three original section files
   of P1 on disk (railways, banks, miscellaneous companies; the equity work reads them) have a
   note-from-source column and the dates of the last four payments, mostly as month and year
   (filled on 41% of the railway rows; railway notes hit "arrear" 19 times and the
   miscellaneous notes 710 times). P1's section for government loans is not on disk: only its
   cleaned derivative is. If it has the same columns, it gives what the follow-up asks for: each
   month, the date of the last coupon paid as London read it then (an arrears clock with no
   hindsight) and the source's own notes.

## What a later card would face (arithmetic, no outcome)

- #399's primary has 13 linked clusters; its "Too few falls" line is fewer than 8 clusters with
  I != 0 (12 of the 13 have I != 0). Clusters that hold falls of both kinds (the 1875-77 and
  1916-23 clusters mix defaulters with others) are split by fall and then count on both sides,
  which raises the combined count to 12 plus the number of mixed clusters. So "at most one group
  reaches 8, and the other is a description" holds only while fewer than 4 of the 12 clusters
  with I != 0 hold both kinds, and only if clusters are not re-linked within each group
  (re-linking can split a cluster further). A split card fixes both from counts before any
  outcome. No power figure is stated here: a split card would simulate it on its own
  design (CoS R1 rule, `research/power-calib-1.md`, #575).
- Index: a split card should use #399's plain chained-median bond index as its primary, because
  the question is where #399's own result lives; p1-stale-ownvol-1's (#571, in review)
  stale-quote filter was built and tested on the equity index, so on bonds it would be a check,
  not the primary. p1-credit-bonds-1 (#565) stopped on too few corporate falls, so the sovereign
  pool stays the only P1 bond sample with a verdict.

## CoS browser item

- **P1's original section file for government loans** (the section #399's cleaned file was built
  from), from the same host and in the same way as the three original section
  files the CoS fetched on 2026-12-07; one file, the host's terms as already read for P1. Land it
  beside those three under the cache root with a manifest line. The exact page and file are in
  the hand-back to the lead (the source is not named here).
- After it lands, a lane repeats step A on it (column names, fill, payment-date shape, notes
  keyword counts on government rows, match rate to the cleaned file's loans) before any card.
- Fallback if the section file cannot be had: an open default chronology from the
  sovereign-debt literature, dated at least by month of the first missed payment (annual,
  hindsight-compiled lists date too coarsely for monthly falls). Candidates are in the hand-back;
  no host was contacted.

## Counting

No try, no gate, no card, no outcome read: one `note` row in `research/tries.md`. Counts
unchanged.
