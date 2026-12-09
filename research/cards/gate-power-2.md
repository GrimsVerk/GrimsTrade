# Card gate-power-2: per-gate power table, W1..W118 and the R rows

Lane `gate-power-2` (2026-12-08, UTC; method / meta lane, descriptive). Finishes the job that
`research/gate-power.md` (lane `gate-power`, 2026-11-19) planned and was cut off from after W25
(`results/gate-power-w25.md`; ledger-consistency-1 finding 11). **Card written and pushed before
any number of this lane is computed.** No strategy, no new gate, no gate row, nothing re-scored,
no verdict or count change, nothing adopted. **Post hoc by construction:** every gate here is
known to have failed (or passed kill-only), and the table is a reading of the gates' designs,
never a test of any mechanism.

Known before the card: the tally lanes' per-gate power for 20 panel gates (tally-1, tally-2,
tally-3 / tally-6, tally-joint-2, tally-bond-indep-1: rule (d) power about 15-45% at r = 1% for
the slow panel gates, W41 near 100%), panel-power-1, power-map-1 and gate-power-w25, and every
gate's stored verdict.

## Question

For every gate that can be re-run offline from the cache: what was its power to pass at a planted
true effect of partial R^2 r = 0, 0.5, 1, 2 and 4% on its predicted side? Which gates could ever
have passed a realistic effect, and what does that say about the record of no gate passing?

## Which gates enter

- Every gate id in `research/gate-null.md` on `main` at the branch point (7733302c): the 116
  entries ledger-consistency-1's parser lists (verdict-table rows, count-section ids, R106b),
  W1..W116 with the R rows (R32, R36, R45, R53, R64, R73, R76, R99, R106, R106b, R111) and the
  side gate W41n. Gate ids with code on `main` but no gate-null row yet (W112, W114 if present;
  W117, W118 if they exist by the time the lane runs) enter on the same terms and are marked.
- **Re-runnable** = the gate's own code path, run offline (network blocked in-process), builds
  its rows and fits its true statistic through one of the two shared fit functions,
  `gatepower.dk_fit` or `wide11_events.ols_dk` (the Driscoll-Kraay / Newey-West regression t
  almost every gate since wide-11 uses), and the captured fit reproduces the record's true t.
- **Not re-runnable**, listed with the reason, never estimated by another route in the main
  table: statistics that are not that regression (cross-sectional window ranks, HC1 season
  tests, permutation-of-years tests, event counts), inputs not in the cache (or on a private /
  quarantined id the rules forbid reading for new work: P8-origin folders (the retired macro data host) are
  "kept, not used"; P0 held price bars are reproduction-only, which this lane is, so allowed),
  code that no longer runs, and gates whose captured t misses the record by more than 0.05.

## Capture (the gate's own code, no copies)

1. Each gate's entry (its module's `main`, or an existing loader that calls its own fit:
   `gatenull6_rows`, `panelsnull2.load_gate`, `tally3.source`, `paneldksize1.load_gate`) runs
   with `gatepower.dk_fit` and `wide11_events.ols_dk` wrapped (in every loaded module that holds
   them) so every call's (x, y, period, lags, dose column, returned b and t) is recorded. File
   writes aimed inside the repo are redirected to a scratch folder; sockets are blocked.
2. **True call** = the first recorded call whose t equals the record's true t (two-decimal record:
   within 0.005, else within 0.05 and flagged). None found: the gate is listed "not reproduced".
3. **Shift family** = the gate's own placebo calls: each later call with the same outcome rows
   and controls whose dose column equals the true dose moved by an integer k periods on the
   overlap; the k's found are the gate's shifts (needs at least 20). Placebo families that are
   not shifts (season swaps, derangements, year permutations): the gate's frequency default,
   40 earlier shifts starting past its outcome horizon (weekly 27..183 step 4, monthly 25..103
   odd, quarterly 13..52, annual 2..41 or 2..21 when the sample is short), flagged.
4. The captured design becomes a `gatenull5.Panel` (markets from the market-dummy columns; one
   market for a single series; controls = the columns other than the dose, the constant and the
   dummies; DK lags the gate's), and the dose grid (G, M) is rebuilt from the true and placebo
   calls. The adapter's t at k = 0 must equal the captured t within 1e-6, else "not reproduced".

## Planted effect (the tally lanes' method, unchanged)

`panelpower1.batch_stats` as tally-1 / tally-3 / tally-6 run it: per draw a shared-phase
surrogate of the gate's own dose grid (`paneldksize1.shared_phase`, rank-remapped to each
market's own values; demeaned by period only when the gate's own dose is), the real outcome as
the noise, a planted lag-0 slope giving the planted term partial R^2 r against the residual SD
on the gate's predicted side (`panelpower1.beta_for`; gates predicted positive get y -> -y as in
tally-3 / tally-6), and the t at k = 0 and at every shift of the family. Grid r = 0, 0.5, 1, 2, 4%;
the same 1,000 dose draws for every r (paired); seed fixed per gate ([4417, crc32 of the gate
id]). Predicted side from the record (the verdict-table "predicted > 0 / < 0" or the section's
sign); a gate whose record gives no side is run on the side of its stored statement, flagged.

## Pass rules reported

- **Rule (b), main column:** b on the predicted side, |t| >= 2, rank among the shifted calendars
  <= need (2 of 41; 1 of 21; in general the gate's own need, else floor(0.05 x (K + 1)), at
  least 1). Every gate since gate-null-2 has this condition and most add more (IAAFT / phase
  surrogate ranks, the S line, rule (b) regime step), so **rule (b) power is an upper bound on
  the gate's own rule.**
- **Rule (d), second pass** (tally rule: (b) plus IAAFT rank <= 2 of 41 plus |t| above the
  nested-S 95% line, 1,000 nested draws), run after the main pass in the background, reported for
  the gates it finishes; unfinished gates are marked, not estimated.
- **Bar-level share** (descriptive): the share of draws with predicted-side t >= 3.19 (one-sided
  normal p = 0.10 / 141 = 0.00071, the family bar) and >= 4.78 (the pick bar), at r = 1% and 4%.
  The DK t is oversized on these panels (panel-dk-size-1), so these shares are optimistic.

## Also per gate

N rows, T periods, markets, DK lags, K shifts, need, size at r = 0 (rule (b) and (d) false-pass
rate), N_eff of the dose (per market N / (1 + 2 sum of acf up to the first non-positive lag) on
the k = 0 rows, summed over markets: an upper bound when markets' doses co-move), r50 and r80
(smallest r on the grid with power >= 50% / 80%, linear interpolation; "> 4%" if not reached),
and the outcome horizon from the record where it states one.

## Reading, fixed now

- **Realistic effect:** r = 1% is the headline. A published single predictor's in-sample monthly
  predictive R^2 is about 0.5-1% (Campbell and Thompson 2008), and published effects keep about
  a quarter to a half after publication (review-2 section 4c; McLean and Pontiff 2016), so r = 1%
  is generous for most doses here and r = 4% is a large effect.
- A gate **"could have passed a realistic effect"** if its rule (b) power at r = 1% is at least
  50%; **"sees only large effects"** if rule (b) power at r = 4% is below 80%; in between,
  "moderate". The count in each class and what the 0-of-118 record implies follow from these
  definitions: the expected number of passes over the re-runnable gates if every one had a true
  effect r (sum of their powers), against the observed passes (zero real passes; the kill-only
  passes listed as they stand in gate-null.md), with the caveat that gates are not independent.
- Checks before any rate: (1) every capture's t matches the record (table of record t, captured
  t, adapter t); (2) for the gates the tally lanes ran, the adapter's design equals theirs (rows,
  t) and rule (d) power at r = 1% is within simulation error (about 3 points at 1,000 draws) of
  tally-6 / tally-joint-2 / tally-bond-indep-1's corrected-side numbers; a larger gap is reported
  and explained before the table is read.

## Logging and outputs

- No gate row. One `note` row in `research/tries.md` (eleven cells, no vertical bar in a cell).
- `research/lib/gatepower2.py` (capture, adapter, runs, report), offline tests
  `tests/test_gatepower2.py` for the pure pieces (shift inference, dummy-to-market split,
  rule (b), r50 / r80 interpolation, N_eff).
- `research/results/gate-power.md` (+ `.json`): the table (gate, family, N_eff, size at r 0,
  power per r) and the not-re-runnable list with reasons. Record `research/gate-power-2.md`
  (summary, reading, checks, follow-ups); one status line appended to `research/gate-power.md`
  pointing to the record.
- Per-draw summaries in the cache under `gate-power-2/` (not committed).

## Cost

Up to 8 worker processes (BLAS 1 thread each), total RSS under 8 GB, CPU only. Rule (b): about
41 DK fits x 1,000 draws x 5 r per gate (seconds to minutes). Rule (d): nested S on draws that
pass (a), the expensive part (tally-3: about 20 process-minutes per gate). Partial results
pushed as they finish; a cut-off leaves the finished gates in the table.
