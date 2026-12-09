# tally-10-joint: stopped; no reading published (p8-exit-1 §5.1)

**Status: stopped, no numbers published.** This lane re-paired the stored PS draws of tally-9's
linked gates jointly, in place of the chained Frechet bound (card
[`cards/tally-10-joint.md`](cards/tally-10-joint.md), pushed before any number, 25983956). An
audit then found that the tally code paths this lane used read P8-origin files. **p8-exit-1 §5.1
forbids that for any new tally or lane**:

- `tally2.Joint` rebuilds the designs of the joint five (W53, W54, W55, W56, W59), and
  `tally9_report.all_doses` builds their quarterly doses. Both reach `hhcredit1`, `gatenull5.load_w54`
  and `panelepisodes1.load_w55`.
- The same function rebuilds W50 (`tally3.load`, `patentgate1`).

Every run of this lane (the dose regeneration, the cell mapping, the pairing, tally-9's baseline
inside the report) went through those paths. So **every number the lane computed is withheld**.
That covers the readings, checks, the market-code finding about tally-9's check E and the post
hoc R114 cell. They are kept out of the record, the results and the PR text. The results files
were removed from the branch. Computed per-draw summaries stay in the local cache (not used).

Research only: no strategy, no gate, nothing re-scored, no verdict or count change.

## What a redo needs (follow-up)

- Leave W50, W53, W54, W55, W56 (and so the joint five as a node) out of every joint draw, check E
  and correlation. Treat any pair touching them as **bound**, the conservative default, and say in
  the record that they are excluded under p8-exit-1.
- The remaining linked gates (W115, R111, R117, R106, W39, R106b, W64, W125, R53, R114 post hoc)
  can be re-paired only if their real doses are rebuilt without those paths. The cell mapping in
  `tally10joint.key_map` used `tally9_report.all_doses` and must be replaced.
- `research/lib/tally10joint.py` refuses to run (`main` exits) until this is done.

## Rows in `tries.md`

None (the lane's note row was withdrawn before merge, with its numbers).
