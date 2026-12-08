# Wide 51: twelve mechanisms from medical screening, numerical analysis, optimal transport, computational geometry, glaciology, nuclear physics, tribology, archaeology, percolation theory, allometry, fluid dynamics and computational topology, scored before any price; two gated (W82 `serial-test-exit` fails, wrong sign; W83 `slow-variance-load` fails, predicted sign but t -1.54 and surrogate rank 3)

Lane `wide-51` (WIDER, desktop lead), 2026-12-07 (UTC; card written 09:20-09:33, record to about 09:50). Branch `wide-51` (from
`main` faec799; `main` f33a2f1, summary-21, merged in before the record), PR #344 into `main`.
Research only: fake money, keyless public data, no change to the gym, the daily runner or the
live strategies. Train only: no return after 2025-10. **No download**: every input came from the
desktop cache (P8 vintage files of `BLS LNS14000000` and `G.17 IP.B50001.S` and the French factor files, all
cached 2026-11-12).

- Card [`cards/wide-51.md`](cards/wide-51.md), pushed before any number (8f7d697, 09:33:55
  UTC; its first time stamp was a slip, fixed in 98e22ac before any number).
- Code `research/lib/wide51.py` (both gates), offline tests `tests/test_wide51.py` (7), pushed
  with the dry run before the real run (8417b9e).
- Output [`results/serial-test-exit.md`](results/serial-test-exit.md) and
  [`results/slow-variance-load.md`](results/slow-variance-load.md) (dry run:
  [`results/wide-51-dry.md`](results/wide-51-dry.md)).
- One dry run, one real run; no code changed between them. After review, one off-by-one in a dry-run count's month range
  (`out_rows` stopped at 2025-05) was fixed; rerun, all three output files are byte-identical.

**Count carried in** (`gate-null.md`, "Count after W80", `main`): 128 mechanisms, 29 tested by a
strategy, none passed; 79 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by
its replication; bar 0.10 / 128 = 0.00078. wide-50 (#341, open) adds W81 under W36's mechanism.

## Step 1. Twelve mechanisms, scored before any price

Fields of wide-1 .. wide-50 as listed on the wide-49 card and in wide-50's record; none of the
twelve fields below had supplied a scored mechanism. The brief's angle (when to hold or reduce
risk in the live trend book) and the record so far (every macro-premium dose on the US market
dead) led to two candidates that are not premia on a macro state: one tests the trend rule's own
exits, one forecasts the quantity of risk. Scores by wide-11's filters and wide-10's six
points, plus the brief's filter: a mechanism already tested in other words is filtered.

| # | Candidate (field x computational object) | Score | Status |
|---|---|---:|---|
| M2 | `slow-variance-load` (numerical analysis: multigrid's coarse-grid correction x GARCH-MIDAS's slow variance component) | **5** | **gated as W83: fails** |
| M1 | `serial-test-exit` (medical screening: serial testing raises specificity x Growth-Trend Timing) | **4** | **gated as W82: fails, wrong sign** |
| M7 | `stick-slip-inflation` (tribology: stick-slip threshold; flexible minus sticky CPI for bonds) | 5 | filtered: W24's inflation-risk mechanism |
| M3 | `regional-transport` (optimal transport: Wasserstein distance of state unemployment distributions) | 4 | filtered: W77's reallocation risk |
| M8 | `currency-hoard` (archaeology: hoards in insecure times; currency in circulation) | 4 | filtered: W45's household-fear premium |
| M10 | `granular-share` (allometry: concentration of payroll growth across industries) | 4 | filtered: W77 |
| M4 | `macro-depth` (computational geometry: depth of the macro vector in its own cloud) | 3 | filtered: W44 / W80's uncertainty premium |
| M6 | `backlog-half-life` (nuclear physics: unfilled orders over shipments as a decay time) | 3 | filtered: W48's q-theory |
| M9 | `delinquency-percolation` (percolation threshold across loan categories) | 2 | filtered: W51 / W54; too few events |
| M5 | `policy-hysteresis` (glaciology: hysteresis of the policy rate) | - | filtered F1 (`fed-hiking`) |
| M11 | `shear-instability` (fluid dynamics: Richardson number of stock and bond trends) | - | filtered F2 (own prices) |
| M12 | `yield-homology` (computational topology: persistence of the yield curve) | - | filtered F2 (a yield transform) |

Ten of the twelve are a tested mechanism in other words or fail F1 / F2, as in wide-49 (twelve
of thirteen) and wide-50 (eight of eleven).

## Step 2. W82 `serial-test-exit`

**Mechanism.** The trend rule is a screening test for bear markets with many false alarms
(#182: false-alarm rate 0.21; #203: the calm drag is exits on dips that never became 25% falls).
In medicine a positive screen is confirmed by a second, independent test before treatment.
Claim: a price fall that comes with a deteriorating labour market is fundamental and tends to
continue; one with a healthy labour market tends to reverse. Inside trend-negative months the
next three months' excess return should be lower the higher the as-known unemployment rate sits
above its own 12-month mean (b < 0). Practitioner source: Livermore's Growth-Trend Timing (2016)
`[memory]`.

**Rule (frozen).** Rows: months m with a negative total return of the French market over m-10 ..
m+1 (the `tsmom12` state at the entry, the end of m+1), 1960-02 .. 2025-06. Dose U(m): the
unemployment rate of the last month <= m in the P8 vintage of the end of m+1 minus that
vintage's mean over the last twelve months. Outcome Mkt-RF over m+2 .. m+4; controls c12, c1, rv;
NW 3 in calendar months. Pass: b < 0, t <= -2, -t rank <= 2 of 41 earlier-dose calendars (k
25..103), and of 41 surrogates (acf >= 0.8).

**Dry run.** 176 trend-negative rows in 24 spells (22% of months), 1960-03 .. 2023-02; every gate
dose as known (lag 0 in 787 of 788 months; 133 months before the first vintage, 1949-1960, from
the first vintage, used by shifted placebos only). U: SD 0.78, lag-1 acf 0.862 (surrogates gate),
end gap 0.48, so the gating family is **phase** (IAAFT shown). corr(U, c12) on the gate rows
-0.47. Regime line (#272, cut 2009): no flag. Smoothing screen on the latest monthly rate: class
"stale" only because the rate is rounded to 0.1 point (24% of monthly changes are zero; acf1
+0.04, VR(6) 1.01): rounding, not smoothing.

### Gate W82: fails (wrong sign)

**W82: b +0.73% over three months per point of U (+0.49% per SD), NW t +0.43, 176 rows; -t rank
18 of 41 shifted calendars and 27 of 41 phase surrogates (both gating); IAAFT 28 of 41 shown.
FAIL on the sign, the t and both ranks. Dead by the gate.** No replication was run (R82 only
after a pass).

Nulls: shifted SD 1.23, median +0.58; phase SD 1.02; IAAFT SD 1.52 (15% past abs 2).

| Cell (% over three months per point of U unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | +0.727 | **+0.43** | 176 |
| 1. Horizon 1 month (NW 0) | -0.204 | -0.27 | 176 |
| 2. Horizon 6 months (NW 6) | -0.842 | -0.28 | 176 |
| 3. No controls | +1.210 | +0.74 | 176 |
| 4. Binary dose 1{U > 0} (Livermore's rule) | -3.531 | -1.58 | 176 |
| 5a. Rows 1960-02 .. 1992-12 | +2.275 | +1.17 | 101 |
| 5b. Rows 1993-01 .. 2025-06 | -0.669 | -0.21 | 75 |
| 6. Post-sample rows 2017-01 .. 2025-06 | +12.635 | +6.04 | 16 |
| 7. All months (unconditional slope) | +1.194 | +2.65 | 785 |
| 8. Trend-positive months only | +1.179 | +2.35 | 609 |
| 9. Today's revised series as the dose | +1.110 | +0.61 | 176 |
| 10. Without 2008-01 .. 2009-12 | +0.900 | +0.47 | 156 |
| 11. Without 2020 | +0.467 | +0.27 | 174 |
| 12. Crash cell (pp of a 15% fall within 6 months; predicted b > 0) | +5.726 | +0.81 | 176 |
| 13. Production form (minus the gap of ln G.17 IP.B50001.S to its 12-month mean) | +0.301 | +0.83 | 176 |

**Reading.**

- **A rising unemployment rate does not tell the trend rule's real exits from its false ones.**
  Inside trend-negative months the next three months are not worse when unemployment is above
  its own year's mean; the estimate leans the other way (t +0.43), and the production form of
  the second test agrees (t +0.83). Livermore's binary form has the predicted sign (cell 4, t
  -1.58), inside the noise of a family with SD 1.0-1.5: **noted only**.
- **The unconditional slope has the sign of the countercyclical premium** (cell 7: all months, t
  +2.65; trend-positive months +2.35): after unemployment rises the market has earned more, not
  less. That is the premium W38 / W73 tested on other doses, seen here on a shown cell of
  another design: **not a finding** (one design cell, an overlapping slow dose; W73's
  replication killed the same sign).
- Cell 6 (16 rows, NW 3) is too small to read.
- For the live book: no case for holding through trend exits when the labour market looks fine.

## Step 3. W83 `slow-variance-load`

**Mechanism.** A multigrid solver needs a coarse-grid correction because smooth error components
are invisible to fine-grid relaxation; GARCH-MIDAS (Engle, Ghysels and Sohn 2013) adds a slow
variance component driven by macro data to the fast one, and market variance is higher in
recessions (Schwert 1989) `[memory]`. Claim: past variance misses a slow component set by real
activity; after weak as-known production growth the market's variance over the next three months
is higher than its own past variance predicts (b < 0 on growth). For the book this would be an
input to the own-vol dial, not a return forecast.

**Rule (frozen).** Rows 1940-07 .. 2025-06, all months. Dose G(m): twelve-month log growth of
`G.17 IP.B50001.S` in the P8 vintage of the end of m+1 (W80's cycle control). Outcome: ln of the sum of
squared daily Mkt-RF over m+2 .. m+4. Controls rv (three months to m+1), rv12 (twelve months),
c12, c1; NW 3. Pass as W82.

**Dry run.** 1,020 rows, every dose as known (lag 0 in 1,175 of 1,185 months). G: SD 9.9 (7.3
on the gate rows), lag-1 acf 0.953, end gap 0.09, gating family **phase** (IAAFT shown).
corr(G, rv12) -0.20. Regime line (#272, cut 2009): no flag, but only just: the shifts favour
b < 0, the predicted side (outcome +0.58 SD, dose -0.23 SD); the flag needs abs(dose shift) >=
0.25 SD. Cut 1984 shown: also favours b < 0, dose shift -0.14 SD, no flag. Smoothing screen on the latest G.17 IP.B50001.S log changes: class "smoothed"
(acf1 +0.49, VR(6) 2.14): monthly production growth is persistent by nature (orders and
inventories), not a graduated series; the dose is a twelve-month change in any case.

### Gate W83: fails (t above -2, surrogate rank 3)

**W83: b -0.0058 ln-variance units per point of production growth (-0.043 per SD of 7.35, about
4% less variance per SD of growth), NW t -1.54, 1,020 rows; -t rank 1 of 41 shifted calendars
and 3 of 41 phase surrogates (both gating); IAAFT 5 of 41 shown. FAIL on the t and on the
surrogate rank; the sign is the predicted one. Dead by the gate.** No replication was run (R83
only after a pass).

Nulls: shifted SD 0.97, median -0.36, 3% past abs 2; phase SD 1.10, 10%; IAAFT SD 1.34, 12%.

| Cell (ln-variance units per point of G unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | -0.0058 | **-1.54** | 1,020 |
| 1. Horizon 1 month (NW 0) | -0.0051 | -1.82 | 1,020 |
| 2. Horizon 6 months (NW 6) | -0.0079 | -1.92 | 1,017 |
| 3. No rv12 | -0.0078 | -2.08 | 1,020 |
| 4. No controls | -0.0163 | -3.16 | 1,020 |
| 5a. Rows 1940-07 .. 1982-12 | -0.0062 | -1.44 | 510 |
| 5b. Rows 1983-01 .. 2025-06 | -0.0077 | -0.76 | 510 |
| 6. Post-sample rows 2011-01 .. 2025-06 | +0.0026 | +0.12 | 174 |
| 7. Today's revised series as the dose | -0.0076 | -2.03 | 1,020 |
| 8. Without 2008-2009 | -0.0055 | -1.42 | 996 |
| 9. Without 2020 | -0.0062 | -1.63 | 1,008 |
| 10. W82's unemployment gap as the dose (1960 on; predicted b > 0) | -0.0305 | -0.86 | 785 |
| 11. Level outcome RV (not log) | -0.8036 | -2.24 | 1,020 |
| 12. Return cell: Mkt-RF over m+2 .. m+4 on G, controls c12, c1, rv (% per point) | -0.1109 | -1.69 | 1,020 |

**Reading.**

- **The slow component is small and mostly already in past variance.** Without any control
  weak growth goes with clearly higher variance (cell 4, t -3.16: Schwert's fact); with the
  gate's controls (the three-month and twelve-month past variances, and also c12 and c1, which
  cell 4 drops too) about two thirds of the slope is gone and t is -1.54; without rv12 alone
  (cell 3) the slope is -0.0078, t -2.08. That is short of the gate, although the sign is right and it sits at the
  bottom of the shifted family: the phase family (SD 1.10) puts it third.
- **The few cells past abs 2** (no rv12 -2.08, revised dose -2.03, level RV -2.24) are the gate
  with a weaker control or another scale: **noted only**; the post-sample rows have no slope at
  all (+0.12, 174 rows), and the unemployment gap (cell 10) has the wrong sign.
- **The return cell leans the same way** (t -1.69): after weak growth the market earned somewhat
  more. If any of the variance link were real, a cut on weak growth would remove return with the
  risk, as #172 / #269 found for price-variance spikes. Descriptive.
- For the live book: no macro input for the own-vol dial; past variance already carries what
  production growth tells.

**Guesses against results.** W82: the card guessed t between -2.0 and +1.0 (**right**, +0.43), a
rank in the lower half (**mixed**: 18 of 41 shifted is in the lower half, 27 of 41 phase is not), the all-months cell near zero
or positive (**right**, +2.65), pass 4% (no pass). W83: t between -3.0 and 0 (**right**, -1.54),
pass 10% (no pass), the return cell flat (**wrong**: t -1.69).

## Caveats

- W82 rests on 24 trend-negative spells; kill-only by design (smallest rank p 1/41 = 0.024
  against the bar). Its trend state is monthly on the French market, not the gym's weekly
  `tsmom12` on SPY.
- The unemployment rate is rounded to 0.1 point; its revisions are seasonal-factor revisions only
  (cell 9: the revised series gives the same sign).
- The P8 vintage files are the desktop's cache of 2026-11-12 (P8 API JSON); real-time periods were
  read as published, not checked against printed releases.
- W83's outcome is US market variance; the live book's coins and bonds were not looked at.
- Both gates use overlapping three-month outcomes with NW 3; the persistent doses (acf 0.86 and
  0.95) widen the surrogate families (SD 1.0-1.5), as earlier single-series gates found.
- Dating: the dose reads the vintage of the decision day itself (the end of m+1), as the card
  and W80 did, while the protocol's macro as-of rule says the vintage current on d - 1. Under
  d - 1 (reviewer's rerun) W83's t is -1.61 (17 G.17 IP.B50001.S months differ); W82 is unchanged. No
  verdict moves.

## Count

W82 and W83 counted as **new mechanisms** (the card's call, confirmed as the lead's call after
review, strict direction, reversible by the owner: W82 is a diagnostic test of the trend
rule's exits inside trend-negative months, not a premium slope; W83 is the first gate on the
quantity of risk). **130 mechanisms, 29 tested by a strategy, none passed; 81 gates** (main's 79
plus W82 and W83; 82 with wide-50's open W81), five kill-only passes (W32, W36, W45, W53, W73),
each killed by its replication; family bar p < 0.10 / 130 = **0.00077**. If the lead counts W82
under W38's cycle mechanism: 129 and 0.00078.

Rows logged in `tries.md`: 2 `screen` (W82, W83 with their cells), 2 `note` (the pick with all
twelve candidates, the count).

## Follow-ups

- **Do not redo W82 or W83** with other horizons, thresholds, controls, doses or windows: cells
  1-13 and 1-12 were seen. In particular W82's binary cell (t -1.58) and W83's cells past abs 2
  are noted only.
- **DEEPER (low prior)**: W82's design on the gym's own book (weekly `tsmom12` exits on SPY, QQQ
  1994-2025, as-known claims or unemployment) is the strategy form of the same idea; after this
  gate's wrong sign it is not worth a strategy slot. Listed only.
- **WIDER**: the unconditional sign in W82's cell 7 (all months, t +2.65) is the countercyclical
  premium again; it should not become a new gate (W38 / W73 class, R73 killed it).
- **WIDER**: W83 on other assets (TLT variance on inflation or production, coin variance on
  on-chain activity) would be new outcomes; the US-market result suggests past variance absorbs
  macro information, so a low prior.
- **DEEPER (method)**: shift-wave-1 (`gate-null.md`, "The wave in k") found the shifted rank
  alone mis-sized for persistent doses, so W83's shifted rank 1 of 41 carries little weight. The
  open part is the size of the phase rank for a variance outcome with persistent controls (a
  planted-null check with shift-wave-1's machinery).
- Parked from the pick, with the reason: M7, M3, M8, M10, M4, M6, M9 (a tested mechanism in
  other words); filtered: M5 (F1), M11, M12 (F2).
