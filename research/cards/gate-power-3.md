# Card gate-power-3: the gate-power table for the gates gate-power-2 could not re-run, and the gates merged since

Lane `gate-power-3` (2026-12-09, UTC; method / meta lane, descriptive). The WIDER follow-up of
`gate-power-2` (#489, record `research/gate-power-2.md`). **Card written and pushed before any
number of this lane is computed** (no capture, no record match, no draw before this commit is on
GitHub). No strategy, no new gate, no gate row, nothing re-scored, no verdict or count change,
nothing adopted. **Post hoc by construction**: every gate here has failed or passed kill-only; the
table reads the gates' designs, it tests no mechanism.

Known before the card: gate-power-2's table (83 gates; median rule (b) power 46% at r 1%) and its
"not re-run" list with reasons; tally-6's rule (d) numbers for W70 / W76 / R76; every gate's stored
verdict and record t; trilemma-shock-xc-1's analytic power for R106 (0.89 at IR 0.30), which the
re-test rule in `docs/DECISIONS.md` (2026-12-09) uses. Counts on `main` at the branch point
(b91da7df): 148 mechanisms / 128 gates, family bar 0.10 / 148 = 0.00068.

## Which gates enter

(a) The own-statistic gates of gate-power-2's list: ann-1, critical-slowing, W3, W12-W17, W19,
seasonal-20y, weather-1, weather-2 (wide-6 .. wide-9, survey-7, weather lanes), W31, W37, W79,
W105, W109, W110, W115. (b) The two-way designs W64, R64. (c) R36, W61, R106 (no captured fit had
the record t). (d) Gates merged since gate-power-2's branch point: W112, W114, R114, W117, R117,
W118, W120, W121, W122, W123, R123, W124, W125 (W115 / W116 were in (a) / already done; W119 is
not on `main`).

**Skipped, not estimated**: W20 / W21 (the gate code stops on the held bars), W70 / W76 / R76
(an input of the zero-curve set is quarantined; tally-6's rule (d) numbers at r 1%, 23.3 / 16.1 /
19.3%, are cited as they stand), W80 / W81 (pinned factor snapshot not on this machine).

## Method (gate-power-2's, unchanged where it applies)

1. **Capture**: `gatepower2_capture.py` unchanged for gates that fit through `gatepower.dk_fit` or
   `wide11_events.ols_dk`. For own-statistic gates the same capture also wraps the gate's own fit
   function (named per gate in code, e.g. a module's HC1 or Newey-West OLS), recording each call's
   design (X, y, period, dose column) and its returned t. Network blocked in-process; repo writes
   redirected to a scratch sink; inputs from the cache root; held price bars only through
   `p0held` / `harness.bar_dirs` (P0, reproduction only, which this lane is).
2. **True fit** = the captured call whose t equals the record t (two-decimal record, within
   0.005); several matches: the one with most recovered shifts (gate-power-2's rule).
3. **Adapter**: gate-power-2's `build` unchanged (markets from dummy columns, controls the other
   columns, dose grid and shift family recovered from the gate's own placebo calls, recovered
   shift kept only if the adapter's t equals the gate's placebo t within 0.01). Two extensions,
   both checked by reproducing the captured t within 1e-6 or the gate is "not reproduced":
   - **Own statistic**: the t at k = 0 and at every shift is computed by the gate's own function
     on (the design with the dose column replaced, y + beta w), one call per draw and r, instead
     of the DK formula. Statistics that are not a function of (dose rows, outcome rows) (e.g. a
     cross-sectional rank of windows, an event count, a two-sample test with no dose column the
     capture can see) are listed "not adaptable" with the reason.
   - **Two-way designs** (period effects): period dummies, or a within (period-demeaned)
     transform, are kept as controls; a within-transformed design is rebuilt with period dummies
     (same b and t by Frisch-Waugh) and must reproduce the t.
4. **Draws**: `panelpower1`'s planted-effect method unchanged: shared-phase surrogates of the gate's
   own dose grid (rank-remapped, demeaned by period only when the gate's dose is), the real outcome
   as noise, planted slope `beta_for` giving partial R^2 r against the residual SD after the
   controls and dummies, on the predicted side (gates predicted positive get y -> -y). r = 0, 0.5,
   1, 2, 4%; 1,000 draws, the same draws for every r; seed [4417, crc32(gate id)].
5. **Rules**: rule (b) (predicted side, |t| >= 2, shifted rank <= need) for gates with at least 20
   recovered shifts; rule (a) only (no rank condition, marked `(a)`) for fewer. Rule (d) (tally rule)
   as a second pass for gates through the shared-fit path only; for own-statistic adapters rule (d)
   is not run (cost) and shown `-`. A gate whose record gives no predicted side is run on the side
   of its stated hypothesis, flagged; if none is stated, on the negative side, flagged.

## Step 0 for (c): why no captured fit had the record t

For R36, W61 and R106 the lane first finds the cause (the fit is made by a function the capture
did not wrap; it comes after the capture's 400-call stop; the gate is run through another entry
than the module's `__main__`; or the record t comes from another data vintage). The cause is
written down per gate. If the gate's own design is then reproduced (record t within 0.005), it is
run like any other. **R106 is run with its own design** (money-growth-1's path through
`jstgates1`'s pooled machinery), not a neighbour; if that path cannot reproduce t -1.09 the row is
left out and the reason given (no substitute number).

R106's row additionally reports, post hoc, the IR at which its main-rule power reaches 50% and
its power at IR 0.15 and 0.30 on gate-power-2's yardstick (tally-4's mean planted t shift over
sqrt(years)). This is a cross-check of the analytic 0.89 the re-test rule used, not a
replacement: the re-test rule is not changed here.

## Order of work and stop rule

(1) The gates in (d) through the shared-fit path; (2) step 0 and R106 / R36 / W61; (3) the two-way
designs; (4) the own-statistic gates of (a). A gate not finished when the lane stops is listed
"not run in this lane" with the reason, never estimated by another route.

## Reading, fixed now (gate-power-2's)

- Classes: realistic = main-rule power at r 1% >= 50%; large only = power at r 4% < 80%; else
  moderate. Expected passes = sum of the main-rule power at each r over this lane's rows, and over
  gate-power-2's 83 plus this lane's rows together; observed kill-only passes listed as they stand.
- The family-bar column keeps gate-power-2's t 3.19 (one-sided p 0.10 / 141) for comparability.
- The post-hoc IR yardstick (gate-power-2's table at IR 0.15 / 0.30 / 0.50) is repeated for the new
  rows, marked post hoc.

## Logging and outputs

- No gate row. One `note` row in `research/tries.md` (eleven cells, no vertical bar in a cell).
- `research/lib/gatepower3.py` (own-statistic and two-way adapters, run, report; imports
  `gatepower2` unchanged), records `research/results/gate-power-3-records.json`, offline tests
  `tests/test_gatepower3.py`.
- A new section **appended** to `research/results/gate-power.md` (append-only; gate-power-2's part
  untouched), numbers in `research/results/gate-power-3.json`; record `research/gate-power-3.md`
  with a plain verdict line; one status line appended to `research/gate-power.md`.
- Per-draw summaries in the cache under `gate-power-3/` (not committed).

## Cost

At most 4 worker processes, one BLAS thread each, CPU only, no GPU; pytest without -n. No
download (network blocked in-process).
