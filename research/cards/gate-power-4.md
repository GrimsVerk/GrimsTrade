# Card gate-power-4: power rows for the open follow-ups of gate-power-3 (two-way designs, the newest gates, cheap early own-statistic gates, rule (d) for W123 / R123)

Lane `gate-power-4` (2026-12-09, UTC; method / meta lane, descriptive, DEEPER / ENG). The open
follow-ups of `gate-power-3` (#518, record `research/gate-power-3.md`) on **open rows only**.
**Card written and pushed before any number of this lane is computed** (no capture, no record
match, no draw before this commit is on GitHub). No strategy, no new gate, no gate row, nothing
re-scored, no verdict or count change, nothing adopted. **Post hoc by construction**: every gate
here has failed or passed kill-only; the table reads the gates' designs, it tests no mechanism.

Known before the card: gate-power-2's and gate-power-3's tables, their "not re-run" lists and
reasons, the custody recompute (`research/gate-power-custody.md`: 84 kept rows, median main-rule
power 41.5% at r 1%), every gate's stored verdict and record t, and the analytic power the cards
of W125 (0.83 at IR 0.30), W126 (0.759), W127 (0.536 on the card's rows) and W128 stated before
their runs. Counts on `main` at the branch point (24681687, recounted with
`ledgerconsistency1.py`): 150 mechanisms / 30 tested by a strategy / 132 gates / ten kill-only
passes; family bar 0.10 / 150 = 0.000667.

## Which rows enter, in this order (stop rule below)

1. **Two-way within-transformed designs** (country and period fixed effects removed before the
   DK fit, so the captured `dk_fit` call holds no market ids): W121 (partisan-xc-1), W125
   (invest-rate-xc-1), and the newer gates of the same build, W126 (policy-rate-xc-1), W127
   (turnover-xc-2), W128 (top-share-xc-2), none yet in `results/gate-power.md`.
2. **Rule (d)** (the tally rule) for W123 and R123 (gate-power-3 stopped it unfinished for cost).
3. **W115** (lending-standards-1: its own DK fit with market-specific control slopes on a row
   object, `lendstd1.fit`).
4. **Early own-statistic gates where an adapter is cheap**: only gates whose record gives a
   regression t and a predicted side and whose statistic is a function of (dose column, outcome
   rows) the capture can see, tried in this order: weather-2, W31, W37, W19, seasonal-20y,
   ann-1. The others stay "not run" with the reason: critical-slowing and W12 (no regression t in
   the record), W13, W14, W15, W17, weather-1 (no predicted side in the record: no side to plant
   an effect on; not guessed), W3 and W16 (read the held price bars P0; reproduction only, and
   their statistic is the wide-6 rules OLS on those bars: left out of this lane).
5. If time is left: rule (d) for the rows of step 1 (W125 first, the smallest design).

**Excluded, not touched**: the 14 held rows (W48, W51, W63, W66, W73, R73, W78, W82, W83, W90,
W96, W97, W102, R99; held-rows-rebuild-1, #561, owns them, W82 and W90 included), R36 (withdrawn),
W50 and W53-W55 (withdrawn by p8-slip-3); the card skips of gate-power-3 stay (W20 / W21, W70 /
W76 / R76, W80 / W81). No existing row of `results/gate-power.md` is changed.

**P8 rule, strict**: every capture and every draw run of this lane runs under the open-audit
hook (`uv run python -I research/lib/p8audit.py research/lib/gatepower4.py ...`), with
`GRIMSTRADE_P8_REPRODUCE` unset. A run that the hook refuses (exit 3, or a refusal in its
record) gives no row: the gate is listed "refused by the P8 audit" with the file kind, and no
number from that run is used or kept in a committed file.

## Method (gate-power-2's planted-effect method, unchanged where it applies)

1. **Capture, two-way gates.** The gate module runs offline as in `gatepower2_capture` (network
   blocked in-process, repo writes redirected to a scratch sink, inputs from the cache root) with
   the module's own row-level fit (`fit(rows, ctrl, fe, ...)`; rows = (market, period, outcome,
   dose, controls)) wrapped: each call records its rows, its arguments and the t it returned.
   The run stops when the gate's joint shared-phase null (`fit_many`) is entered: the true fit and
   its earlier-dose calendars come first in every one of these gates.
2. **True fit** = the first captured call with the gate's own arguments (two-way effects, the
   card's controls) whose t equals the record t (two-decimal record, within 0.005).
3. **Adapter.** The true rows become a `gatenull5.Panel` (markets from the row's market, periods
   from its period, the controls as controls) whose projection holds the market dummies **and the
   period dummies** (an exact two-way projection, rank-checked, built per shift on the rows kept
   at that shift). Its t at k = 0 must equal the captured t within 1e-6 (relative), or the gate
   is "not reproduced" and gets no row. **Shift family**: each later captured call with the same
   arguments whose rows are a subset of the true rows with the same outcomes, and whose dose is
   the known dose moved by k periods (`gatepower2.infer_shift`); a shift is kept only if the
   adapter's t at that k equals the gate's own calendar t within 0.01. The dose grid is the union
   of the doses so seen; it is "demeaned" by period when gate-power-2's test says so.
4. **Draws** (`panelpower1`'s method, unchanged): shared-phase surrogates of the gate's own dose
   grid, the real outcome as noise, planted slope `beta_for` giving partial R^2 r against the
   residual SD after the controls and both sets of dummies, on the predicted side (gates
   predicted positive get y -> -y). r = 0, 0.5, 1, 2, 4%; 1,000 draws, the same draws for every r;
   seed [4417, crc32(gate id)]; batches drawn in gate-power-2's order, so the draws equal what
   gate-power-2's runner would draw for that design.
5. **Rules** as gate-power-2: rule (b) (predicted side, |t| >= 2, shifted rank <= need, need =
   floor(0.05 (K + 1))) when at least 20 shifts are recovered, rule (a) only (marked) otherwise;
   rule (d) (rule (b) plus IAAFT rank <= 2 of 41 plus |t| above the nested-S 95% line) as the
   second pass where run. The two-way gates' own conditions also had a joint shared-phase null;
   rule (b) does not carry it (an upper bound, as for every row).
6. **Rule (d) for W123 / R123**: `gatepower3`'s path unchanged (its captures of news-pessimism-1 and
   -rep-1, read under the hook), draws written to this lane's cache folder.
7. **W115 and the early gates**: the gate's own fit function wrapped as gate-power-3 did for HC1 /
   Newey-West (`gatepower3.OWN_FITS` pattern); the adapter computes every t with that function on
   the design with the dose column replaced and y + beta w; reproduction within 1e-6 or no row.
   Rule (d) is not run for own-statistic rows (gate-power-3's rule).

## Stop rule

The lane's time (about 2-3 hours, one worker process) is spent in the order above. A gate not
finished when the lane stops is listed "not run in this lane" with the reason, never estimated by
another route. A rule (d) run for W123 or R123 that has not finished after about 45 minutes of
its own CPU time is stopped and shown `-` with that reason.

## Reading, fixed now (gate-power-2's)

- Classes: realistic = main-rule power at r 1% >= 50%; large only = power at r 4% < 80%; else
  moderate. Size flag at a false-pass rate >= 10% at r 0 (gate-power-3's mark).
- Expected passes = sum of the main-rule power at each r over this lane's rows; and one aggregate
  line **"with gate-power-4 rows"** over all kept rows of gate-power-2, -3 and -4 (the custody
  lane's kept set: held and withdrawn rows out; W39 kept in the counts as its "not used" row, as
  custody did). Earlier aggregates and lines are not changed.
- For W125-W128 the cards' analytic power at IR 0.30 is shown beside the simulated power at IR
  0.30 (post hoc, tally-4's yardstick), as gate-power-3 did for R106; no re-test guard is
  changed here.
- The family-bar column keeps gate-power-2's t 3.19 for comparability.

## Logging and outputs

- No gate row. One `note` row in `research/tries.md` (eleven cells, no vertical bar in a cell).
- `research/lib/gatepower4.py` (two-way row capture and adapter, runs, report; imports
  `gatepower2` / `gatepower3` unchanged), records `research/results/gate-power-4-records.json`,
  offline tests `tests/test_gatepower4.py`.
- A new dated section **appended** to `research/results/gate-power.md` (append-only), numbers in
  `research/results/gate-power-4.json`; record `research/gate-power-4.md` with a plain verdict
  line; a status line in `next-steps.md`.
- Per-draw summaries in the cache under `gate-power-4/` (not committed). No download.

## Cost

One worker process (tonight's cap), one BLAS thread, CPU only, no GPU; pytest without -n.

## Amendment 2026-12-15 (lead 4 resume; pushed before any number of it)

Why: CoS ruling R1 (`docs/DECISIONS.md`, 2026-12-09, with the dated note on the direct Sharpe)
states power guards on the pooled per-year IR, simulated, the lower of the mean-t and the direct
Sharpe reading, against the design's own null critical value with the synthetic value as a floor.
power-scale-recompute-1 (#578) put gate-power-2 / -3's kept rows on that scale; this lane's six
rows (W121, W125-W128, W115) were not in it. Also: the CoS ruling that a power simulation on held
old-host (P0) rows is a new computation, not a reproduction; and held-rows-rebuild-3 (#589), which
put W96 back in the aggregates.

1. **R1 scale for the six rows** (`powerscale1`'s method, its functions unchanged): 20,000
   shared-phase draws of each design (the same rng sequence: the first 1,000 are this lane's
   draws), r grid 0 / 0.25 / 0.5 / 1 / 2 / 4 / 8 / 16%, the true-position t only. Reproduction
   check before any reading: the share of the first 1,000 draws with t >= 3.19 at r 1% and 4%
   equals this lane's recorded `t >= 3.19` column. Pooled per-year IR per r on both readings:
   mean t shift / sqrt(years), and the direct Sharpe of the implied portfolio (equal weight per
   period, annualised). Per row and critical value, the **lower** of the two powers counts.
2. **Critical values:** (a) the bar 3.209 (0.10 / 150); (b) c_own, the (1 - 0.10/150) quantile of
   the 20,000 real-null draws; (c) **R1's value: the larger of c_own and c_syn**, c_syn =
   `powercalib1.design_power`'s `null_crit` on the design's own dose grid (each true row's dose at
   its DK period and market; two-way effects, market effects only for W115; the gate's lags;
   synthetic noise, never an outcome), **100,000 null draws**. Controls are not carried by the
   synthetic design (stated). If one design's c_syn projects past 40 minutes on one worker, it
   uses fewer draws (at least 20,000) and the count is stated.
3. **Headline**: power at pooled IR 0.15 and 0.30, lower reading, against (c). (a) and (b) shown.
4. **Aggregates:** the per-row line "with gate-power-4 rows" is recomputed from code with W96's
   open-copy row back in (custody's kept set, 85 rows, plus these six). Pooled aggregates: these
   six rows, and with power-scale-recompute-1's 67 rows as recorded (73; W96 has no pooled draws).
5. **P0 rows removed:** the own-statistic adapters for W19, W31, W37 and weather-2 and their
   record lines leave the code and the results; seasonal-20y had none. Their cache outputs are
   moved to a held folder with a note, not deleted.
6. Rule (d) for W123 / R123: checked against DECISIONS as merged; no new draw.

Cost: 3 worker processes, one BLAS thread each, under the open-audit hook. No download.
