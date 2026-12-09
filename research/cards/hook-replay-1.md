# Card: hook-replay-1 (custody audit: replay recorded numbers under the open-audit hook)

Lane hook-replay-1, 2026-12-09. Kind: REVIEW (custody). Follow-up of p8-audit-ci (#551): re-run,
under the open-audit hook (`research/lib/p8audit.py`), the research scripts behind numbers recorded
on `main` since 2026-12-08 22:00 UTC, and compare each with its record. Card pushed before any
replay is run. **No new statistic**: every number this lane prints is a re-computation of one
already on `main`. No gate, no count change, no research code changed.

## Base

- `main` at `24681687` (#556). #558 (restricted-audit-2, the widened hook for P0 and P2) is not
  merged: the hook used is `main`'s (P8 paths only). Said so in the record.
- Every run: `uv run python -I research/lib/p8audit.py <script> [args]`, `GRIMSTRADE_P8_REPRODUCE`
  unset in the environment, one process at a time (CPU cap tonight: one worker; any script option
  for workers set to 1). Output to lane logs under the scratch folder, not printed whole.

## Items (fixed list; order of work)

Tier A (the brief's list; all done):

| # | Record (PR) | Command (after `p8audit.py`) | Compared with |
|---|---|---|---|
| A1 | gate-power-2 (#489) | re-capture every module stored in `<cache>/gate-power-2/capture/` with `gatepower2_capture.run`, output redirected to `<cache>/hook-replay-1/gp2/` (stored pickles untouched) | the stored capture: same calls, every array equal, t gap |
| A1b | gate-power-2 | `gatepower2.py check` on the stored captures | record t of each kept row (`results/gate-power-2-records.json`) at its recorded digits |
| A2 | gate-power-3 (#518) | as A1 with `gatepower3.capture`, into `<cache>/hook-replay-1/gp3/` | stored capture |
| A2b | gate-power-3 | `gatepower3.py check` on the stored captures | `results/gate-power-3-records.json` |
| A3 | tally-11-open (#545) | `tally11open.py check`, `trace`, `checkE`, `report` | `results/tally-11-open-check.md`, `tally-11-open.md`, `.json` byte for byte |
| A4 | tally-r114 (#528) | `tallyr114.py check`, `checkx`, `report` | `results/tally-r114-check.md`, `tally-r114.md`, `.json` |
| A5 | tally-calendar-adapters (#546) | `tallycaladapt.py check`, `report` | `results/tally-calendar-adapters-check.md`, `.md`, `.json` |
| A6 | invest-rate-xc-1 (#512) | `investratexc1.py run` | `results/invest-rate-xc-1.md` |
| A7 | policy-rate-xc-1 (#515) | `policyratexc1.py` | `results/policy-rate-xc-1.md` |
| A8 | turnover-xc-2 (#534) | `turnoverxc2.py run` | `results/turnover-xc-2.md` |
| A9 | top-share-xc-2 (#535) | `topsharexc2.py` | `results/top-share-xc-2.md` |
| A10 | partisan-xc-1 (#493) | `partisanxc1.py` | `results/partisan-xc-1.md` |
| A11 | news-pessimism-rep-1 (#504) | `newspessrep1.py` (`GRIMSTRADE_DATA` = cache root, as its docstring) | `results/news-pessimism-rep.md` |
| A12 | bis-vintage-1 (#555) | `bisvintage.py verify` | the record's file count and hashes (complete.json) |
| A13 | gate-power-cure-1 (#554) | `gpcure1.py --aggregates`; then `gpcure1.py` (its P8-side re-run) | record section 4 table; `results/gate-power-cure-1.json` |
| A14 | bond-resource-1 (#544) | `bondres1_check.py` | `results/bond-resource-1.md` |

Tier B (other records since the cut-off with numbers from cache-reading code; in this order, as
time allows; any not reached is listed as "not replayed"): tally-7, tally-8, tally-9 (`report`
only, stored draws), turnover-xc-1 step 1, top-share-xc-1 step 1, top-share-xc-2 step A,
policy-rate-xc-1 step 1, per-market-ir-1, demography-xc-1, trilemma-shock-xc-1,
turnover-us-long-1, news-pessimism-day-1, beige-book-tone-1, fed-record-tone-1, tankan-xc-1,
sentiment-eu-rep-1, sentiment-joint-null-1, sentiment-eu-vintage-1, ec-industry-rep-1, h8-cell-1,
p8-resource-2 (its check), gate-power-custody-2 (`gpcustody_recompute`), ledger-consistency
(`ledgerconsistency1.py`).

Excluded on purpose: draw re-runs of the null and power simulations (hours at one worker; the
`report` commands re-read the stored draws, whose files and origins the record names); scripts that
fetch (no network in this lane); records with no number from cache-reading code (ideas hunts,
summaries, privacy and CI lanes).

## P8 reproductions

Two items exist to re-run a P8-path gate (A13's second command needs
`GRIMSTRADE_P8_REPRODUCE=W82`, as its record says; A14 sets the flag per gate itself while it
runs). Both are first run with the flag unset as the brief says. A refusal of a P8 read that the
record says needs the flag is noted as "refused, flag needed by design (record names it)"; the
item is then run once more with exactly the flag its record names (the CoS ruling of 2026-12-09
08:55 allows a re-run to check a recorded number), and that run is the comparison.

## Pass rule (per item)

An item **passes** if all hold:

1. the run exits 0 and the hook records **0 refusals** (outside the P8-reproduction case above);
2. the number(s) equal the record: a results file the script rewrites is byte-identical to `main`'s
   copy (`git diff` empty); for a printed or cached headline, equal to every digit the record
   prints; for a re-capture, the same number of calls and error text, every stored array equal and
   every t equal (gap reported, pass at gap 0 or below 1e-12 from floating-point order);
3. a results-file difference that touches no number (time stamp, path, wording) is reported as a
   gap "non-numeric" and still passes; a number that differs in any printed digit fails.

Any refusal (other than the by-design case) or mismatch: that item STOPS; the research code is not
fixed; the path and the gap go to the lead as a custody finding for the CoS. Files rewritten by a
replay are restored from git (`git checkout`) after the diff is saved, so nothing on this branch
changes a result.

## Outputs

Record `research/hook-replay-1.md` (table: item, record, command, refusals, reproduced yes/no,
gap), the lane script `research/lib/hookreplay1.py` (runner and capture comparison), a `note` row in
`research/tries.md`, next-steps DONE entry, PR. Cache writes only under `<cache>/hook-replay-1/`,
except cache files the replayed commands themselves rewrite (tally `check`/`trace`/`checkE`
JSONs, gate-power `check.json`): each is copied to `<cache>/hook-replay-1/before/` first.
