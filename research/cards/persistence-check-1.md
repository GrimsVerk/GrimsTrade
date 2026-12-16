# Card: persistence-check-1 (short-lag memory of the five flagged PASS rows' real outcomes)

Methods card `persistence-card-1`, written 2026-12-16 (UTC), lead 4. Follow-up suggested by
pass-size-check-1 (#625), pass-size-check-2 (#629, as amended by the second review #638) and
summary-39 (#634, "Still open": the five PASS rows "flagged, need a real-data persistence card").
**Text only. This lane read no outcome data, computed nothing from data, ran no gate and no
simulation.** The card fixes the method before anyone looks, so a later lane can run it unchanged.
No verdict, count or SUMMARY figure changes, now or when it runs.

## Question

#625 and #629 sized the five recorded PASS rules on synthetic worlds and flagged all five, each on
the **stale** cell (and p1-railway-issuer-1 also at the line on Gaussian and t(4)). Both records
say the stale cell was not measured against the real data. This card asks, per row: **does the
real outcome the pass read carry short-lag persistence (lags 1 to 3) like the stale cell, like the
slow20 cell, or like the Gaussian cell?** It is a methods result about the flag, not a re-test.

## What is already public (so this check is not blind for every row)

Stated before anything runs, so nobody reads it later as a blind result:

- **p1-bonds-1 (#399) and p1-joint-null-1 (#456, same bond pool):** #399's record and results
  already print the pooled acf of the segments' monthly log returns at lags 1-12 (+0.05, -0.00,
  -0.00 at lags 1-3; post hoc description (c), `p1bonds1.posthoc`) and every segment's lag-1 acf
  (median +0.03, range -0.24 to +0.47, 16 of 54 above the noise line 1.645/sqrt(n)). The point
  values for these two rows are known; the lane adds the interval and applies the rule below.
  #629 called the bond pool "not measured"; that is true of a test against the cells, not of
  the acf itself.
- **breadth-1, reentry-lean-1, p1-railway-issuer-1:** no persistence statistic of the outcome
  was found in their records or results (text search for "acf" and "autocorr", 2026-12-16).
  breadth-1's record gives only the share of zero-return days (0.2%), which is not an acf.

## Reference values (from the cells' own parameters; no data)

The cells as #618, #625, #628, #629 (common share 0.40, unit variance; the AR part carries the
same mix in the common and the own part, so the cross-sectionally demeaned part has the same acf).
Lag-k acf of the cell's noise at a step with `ppy` steps a year:

- **Gaussian** (and t(4), same acf): 0 at every lag.
- **stale**: 0.6 x phi_s^k, phi_s = 0.5^(12/ppy). Monthly: 0.6 x 0.5^k.
- **slow20**: 0.2 x phi_w^k, phi_w = 0.5^(1/ppy).

| step | cell | lag 1 | lag 2 | lag 3 |
|---|---|---:|---:|---:|
| monthly (ppy 12) | Gaussian | 0 | 0 | 0 |
| monthly | stale | 0.300 | 0.150 | 0.075 |
| monthly | slow20 | 0.189 | 0.178 | 0.168 |
| weekly (ppy 52) | Gaussian | 0 | 0 | 0 |
| weekly | stale | 0.511 | 0.436 | 0.371 |
| weekly | slow20 | 0.197 | 0.195 | 0.192 |
| weekly, rank scale (breadth-1 only) | stale | 0.494 | 0.419 | 0.357 |
| weekly, rank scale | slow20 | 0.189 | 0.186 | 0.184 |

The rank scale is the Spearman value of a bivariate normal pair with that Pearson value,
(6/pi) x asin(a/2); it is used only for breadth-1, whose test read ranks (below). The running
lane recomputes this table from the formulas in code and stops if any entry differs from the
table above by more than 0.001.

## Rows: series, span and the residual (the same series and span each pass read)

Seen data only: each row reads exactly the series and span its pass already read, built by the
record's own code, unchanged. No untouched leg, no held-out year, no new series, no new span.

1. **breadth-1** (IC condition: mean rank IC t >= 3.0, same sign in both halves). Source: the
   open coin-data snapshot the record read (`snaps.COINMETRICS_PIN`), Book A, weekly decisions
   2019-03-31 to the record's `TRAIN_END` 2025-11-09, the point-in-time universe of the record
   (about 89 coins a date), built by `breadth_books` / `breadth_xs` unchanged. **Nothing after
   `TRAIN_END`** (the held-out year's marker file stays as it is). **Residual:** on each decision
   date, each eligible coin's coming one-week holding-period return (the record's forward return,
   one-day skip) turned into its centred cross-sectional rank, u = (rank - (n+1)/2) / n, over the
   coins eligible that date: the quantity the rank IC used (the common part drops out of ranks,
   as in #625's worlds). A lag-k pair is the same coin on decision dates t and t-k with the coin
   eligible on both. Step: weekly; compare on the **rank scale** rows above.
2. **reentry-lean-1** (test A on J25, the descriptive replication that carried the PASS).
   Series: J25 = the four pre-1927 stock series (the record's pre-1927 stock subset: the US
   series from the open long US stock file, GB, DE and FR from **P15**, segments and gaps as
   `e4indep1.PRIMARY`, built by `ownvolindep1.build`) plus the 21 bond and currency series of
   pooled-2 (B21, through `long_x_build`, **P8 copies**). Spans as the record. **Residual:** each
   series' monthly return as test A's calendar used it (`reentrylean1.aggregate`; price returns
   for the stock series, excess over the bill for B21), demeaned by the series' own mean over its
   scored span; all scored months, invested or not (the memory is a property of the outcome; the
   sleeve is a function of it). Step: monthly.
   - **Custody:** B21 is P8-origin. Its reader `long_x_build` opens only for the bond gates and W74
     (`snaps.P8_READERS`); reentry-lean-1 is not a gate and has no gate id. So B21 needs
     `GRIMSTRADE_P8_REPRODUCE` set to the gate's own id, and there is none: **B21 is not run.**
     Only the four pre-1927 stock series run (P15: held files already in use; statistics only,
     no row printed). The row's result is labelled **"subset: 4 of 25 series"** and says nothing
     about B21, where 21 of J25's series and most of its re-entries sit.
3. **p1-bonds-1** (timing condition, "beyond autocorrelation"). Source: **P1**, the sovereign
   bond file. The record's primary pool exactly: 54 scored segments in 31 countries, 10,795
   country-months 1869-01 to 1926-12, country index = median log total return of at least 3
   securities a month (coupon credited), segments with 12 warm-up and at least 60 scored months,
   built by `p1bonds1` unchanged (the primary, not check 2's price-only series). **Residual:**
   each segment's monthly log total return, demeaned by the segment's own mean: the series the
   record's AR(1) and block-bootstrap nulls were fitted to (`insure1709.ar1_path` uses each
   segment's own mean, sd and lag-1 acf). Step: monthly.
4. **p1-joint-null-1** (the bond reading: larger of the JAR1 and JBB p of G < 0.05). Same series,
   span and residual as row 3 (#456 rebuilds #399's pool with its code). **Computed once and
   reported for both rows.** Its stock reading is not a PASS and is not read.
5. **p1-railway-issuer-1** (timing condition, final verdict the weaker of card and joint).
   Source: **P1**, the railway-section equity file. The record's primary pool exactly: 311 scored
   segments of 223 issuers, 46,400 issuer-months 1869-01 to 1926-12 (1908-1914 from the second
   price column), issuer index = median log total return over the issuer's bond securities, at
   least 1 a month, the record's two-month gap fill and spike rule S1 on, built by
   `p1railissuer1` unchanged (needs `GRIMSTRADE_DATA` set to the cache root, as the record says).
   **Residual:** each segment's monthly log total return as the nulls saw it (gap-filled months
   included), demeaned by the segment's own mean. Step: monthly. Shown only, not in the rule: the
   number of gap-filled months, and the acf with pairs that touch a filled month left out (the
   fill puts 0 in one month and the two-month return in the next, which pulls lag 1 down).

## Statistics (fixed now)

- **Estimator (pooled acf over units):** for each unit i (coin, series or segment), e_it = its
  residual minus the unit's own mean over all its months (breadth-1: the coin's centred rank
  minus its own mean rank, so a coin's lasting rank level is not read as memory; coins with
  fewer than 26 eligible decision dates are left out of the statistic, count reported; a unit is
  a segment where the record splits a series into segments). For lag k = 1, 2, 3:
  r_k = [sum over units and over pairs (t, t-k) that are both in the unit's own months, exactly
  k steps apart, of e_it x e_i,t-k] / [sum over units and all their months of e_it^2].
  This is the estimator of #399's description (c) (`p1bonds1.posthoc`, `insure1709.acf`'s pair
  rule): rows 3 and 4 must reproduce #399's printed +0.05, -0.00, -0.00 at two decimals, or the
  lane stops (see aborts). No small-sample correction: the per-unit demeaning bias is about
  -1/T_i, at most about -0.02 for the monthly rows (units of at least 48 to 72 months) and -0.04
  for breadth-1 (coins with at least 26 dates), small against the gaps between the cells; stated
  beside the result.
- **Interval (calendar block bootstrap):** write the estimator as a ratio of sums over calendar
  steps m: N_k(m) = sum over units of e_im x e_i,m-k (valid pairs), D(m) = sum over units of
  e_im^2; r_k = sum N_k / sum D. Resample calendar steps in circular blocks, every unit taking its
  own values at the drawn steps (cross-sectional dependence kept), **block 12 months** for the
  monthly rows and **26 weeks** for breadth-1, **2,000 draws, seed 0**, one draw set shared by
  the three lags; unit means are not re-estimated in a draw. Report r_k and its 95% percentile
  interval per lag.
- **Shown only, never in the rule:** for the monthly rows the pooled acf at lags 4-12 (the slow20
  cell's memory is year-long, and lags 1-3 see it only in part); the median and range of the
  units' own lag-1 acf; for breadth-1 the Pearson acf of the cross-sectionally demeaned weekly log
  returns, winsorised at each date's 1st and 99th percentile, against the plain-scale table.

## Decision rule (fixed now)

Per row, with a = the row's reference vectors (lags 1-3) from the table above (monthly; breadth-1
on the weekly rank scale):

1. **Label = the nearest cell**: the cell c among {Gaussian, stale, slow20} that minimises the
   squared distance sum over k = 1..3 of (r_k - a_c(k))^2.
2. **Firmness**: apply the same rule to each of the 2,000 bootstrap draws. The label is **firm**
   if at least 90% of the draws give the same cell as the point estimate; otherwise the row reads
   **"between X and Y"**, X the point label and Y the next most frequent label in the draws.
3. **Beyond the cell**: if the 95% interval of r_1 lies wholly above the stale value at lag 1
   (0.300 monthly; 0.494 for breadth-1), the row reads **"stale-like, beyond the stale cell"**.
4. **Negative memory**: if the 95% interval of r_1 lies wholly below 0, the label stays Gaussian
   (the nearest cell) with the note **"negative lag-1"** (bid-ask bounce or a gap fill), which
   none of the cells model.
5. Nothing else enters: no threshold is moved, no lag is added or dropped after the run.

## What follows (a methods result only)

- **No verdict changes**, whatever the label (CoS ruling of 2026-12-15, docs/DECISIONS.md: size
  checks flag only; a flagged PASS needs a replication before anyone leans on it). The
  replication requirement stands for all five rows under every label.
- **Stale-like** (firm, or beyond the cell): the #625 / #629 flag applies to the real data as
  far as short-lag memory goes; the stale-cell sizes are then a fair reading of the risk, still
  upper bounds on the full rules (each simulated condition was one part of a fuller rule).
- **Gaussian-like** (firm): the real outcome does not carry the stale cell's short-lag memory; the
  stale flag is then a statement about a world these data do not resemble at lags 1-3. It does
  not clear the row: slow (year-long) memory is not tested at lags 1-3, the slow20 stress notes
  stand, and p1-railway-issuer-1's Gaussian and t(4) excess (at the line in #629, not repeated in
  its second batch) is not a memory question.
- **Slow20-like**: the stress cell's notes (#625: p1-bonds-1 slow20 100%; #629: both P1 rows
  100%) are the relevant reading for that row; reported as such.
- **Between X and Y** or **subset**: reported as is; no reading beyond the label.
- The record goes to `research/persistence-check-1.md`, one methods-note row in `tries.md`
  (eleven cells, no vertical bar in a cell) when it runs, a next-steps line, and a SUMMARY note
  only through a summary lane.

## Aborts (any one stops that row; the record says which and why)

- **P2:** no row reads P2, and none may. If any loader opens a P2 path (the open-audit hook
  refuses it), the row stops; P2 rows are never read, printed or summarised by an agent.
- **P8 or P0 origin:** a row whose series are P8- or P0-origin runs only with
  `GRIMSTRADE_P8_REPRODUCE` (or `GRIMSTRADE_P0_REPRODUCE` for P0) set to that gate's own id;
  otherwise it is not run. Here that is reentry-lean-1's B21 (P8 copies, no gate id): not run.
  Before anyone sets a flag for this check, the lead confirms that a persistence statistic read
  inside a run of the gate's own code counts as part of a reproduction: the flag opens raw files
  only to re-run that gate and check its recorded number, and the CoS ruled that a new
  computation on held rows is not reproduction. Without that confirmation the row is not run.
- **Hook refusal:** every run goes under `uv run python -I research/lib/p8audit.py ...` with the
  flags unset. Any refusal on rows 1, 3, 4 or 5 (whose sources are open or P1/P15) means an
  unexpected origin: stop that row and report the path class, not the path.
- **Missing data:** the pinned files are not on disk, or the record's code no longer builds the
  record's pool (counts differ from the record: breadth-1's start date and dates count, 54
  segments / 10,795 months for rows 3-4, 311 segments / 46,400 months for row 5, the four stock
  series' segments for row 2): stop that row; no substitute series, no new download.
- **Reproduction check fails:** rows 3-4 do not reproduce #399's lags 1-3 at two decimals: stop
  rows 3-4 and report the difference.
- **Seen-data breach:** any read after breadth-1's `TRAIN_END`, after 1926-12 for rows 3-5, or
  after the record's end for row 2: stop.
- **Output:** statistics only (r_k, intervals, labels, counts). No raw row, price, security,
  company or issuer name printed or committed (P1 and P15 terms; licensed-data rule).

## Budget and custody

- One process, no worker pool; the bootstrap is cheap (a few seconds a row). No GPU. No download.
- Code (when run): a small module `research/lib/persistcheck1.py` that imports each record's own
  builder unchanged and computes only the statistics above, with offline tests on synthetic panels
  (the reference table, the pooled estimator against `insure1709.acf` on one unit, the bootstrap
  ratio form, and the label on cell-shaped synthetic series).
- Tries: when it runs, one methods-note row (not a try, no gate, no statistic of a rule). This
  card adds no row.
