# Card: gate-size-persist-1 (size of kept gates' own test under slow outcome noise with a persistent dose)

Methods lane `gate-size-persist-1`, 2026-12-15 (UTC), lead 4 (DEEPER, from the review of #614).
Branch from `main` e7e162be. Simulation only, on the gates' own captured designs (dose grids,
calendars, DK lags, effects); synthetic outcome noise; **no outcome series read beyond what the
designs already hold, no new gate, no verdict, nothing re-scored, no count change, no SUMMARY
figure changed**, no download. This card is committed and pushed **before any number of this
lane is computed** (no dose autocorrelation, no size).

## Why

r1-persistence-map-1 (#614, section 4, last paragraph) found that the gate's own DK t (12 lags)
over-rejects when the outcome noise has a slow part and the dose is persistent: 13.0% at nominal
5% in its slow20 cell at dose acf1 0.97 (7.0% at 0.8); at the bar about 20 times nominal at 0.97
and 2.5 times at 0.8 (a normal-approximation estimate). R1's design-specific critical value
corrects this only when it comes from a null that keeps a slow part or from a real null that keeps
the outcome's own persistence. Question: which kept gates could be affected, and does any
recorded PASS or kill-only pass depend on it?

## Rows

1. **Kept gate rows on the R1 scale: 75.** power-floor-1's 73 (`results/power-floor-1.json`)
   plus W97 and W102 on their open copies (held-rows-cure-4, designs in that lane's cache).
   Designs are loaded only as those lanes load them (`powerfloor1.load_built`;
   held-rows-cure-4's pickles), under the P8 open-audit hook, `GRIMSTRADE_P8_REPRODUCE` unset.
   A refusal is reported, not worked around.
2. **Kill-only passes outside the 75** (ledger-consistency recount: W32, W36, W45, W53, W73,
   W114, W117, W99, W111, W123; outside: W53, W73, W99, W123). W53, W73 and W99 are refused or
   withdrawn designs (P8 custody): not loaded; their dose acf1 is quoted from their own records.
   W123 (daily, no period calendar): loaded through gate-power-3's loader if it builds; otherwise
   quoted.
3. **The 12 INDEX pass rows** (breadth-1, eu-1, eu-5, gsy-1, insure-1, insure-2,
   reentry-lean-1, p1-joint-null-1, insure-1709-1, insure-1870-1, p1-bonds-1,
   p1-railway-issuer-1): classified from their records (the statistic that decided the pass and
   the null it was judged against). They are not DK-t gates on a dose; one is simulated only if
   its record shows a HAC/DK t on a persistent position judged against a plain value.

## Step 1: per row, from the design only

- **Dose acf1**: the pooled within-market lag-1 autocorrelation of the design's own dose grid at
  k = 0 (the rows the true fit used; each market's dose demeaned over its own defined periods;
  pairs of consecutive DK periods both defined; sum of products over sum of squares across
  markets). Also shown: the median per-market acf1. Never an outcome.
- **The value the verdict was judged against**, from the gate's row in `gate-null.md` and its
  card, in the brief's three classes: (P) a plain value (N(0, 1): t >= 2 on the predicted side,
  or the bar); (S) a synthetic value from independent noise (R1's floor); (R) a value from a
  slow-part null or a real null that keeps the outcome's own persistence (shifted calendars,
  phase / IAAFT / shared-phase surrogates of the dose against the real outcome, permutations).
  Gates judged by several conditions list each (e.g. "P: t >= 2; R: calendar rank <= 2 of 41;
  R: IAAFT rank"). Expected (to be checked row by row): every kept gate predates R1 (#575; the
  last gate, W128, is #535), so none used (S).

## Step 2: simulation (rows with dose acf1 >= 0.5 whose t condition is a plain or synthetic value)

- **The gate's t under its own design's null**: the design's dose grid at k = 0, its own DK
  lags, its effects (two-way where power-floor-1 found the projection spans the period dummies,
  else market) and ppy = round(periods / years), as `gatepower4.syn_crit` sets them; noise from
  `powercalib1.synth_noise` with the same common-factor structure as syn_crit's cell (eg 0.40,
  eb 0) and these cells: **Gaussian** (control: with syn_crit's seed and rng order it must
  reproduce the recorded c_syn exactly), **t(4)**, **slow20** (a fifth of the variance in an
  AR(1) part with annual autocorrelation 0.5; #614's slow20) and **stale** (60% in an AR(1) part
  with monthly autocorrelation 0.5, annual 0.5^12; #614's stale). 100,000 null draws per row and
  cell (seed [4242, T, M], then the cell index for the non-Gaussian cells).
- **Reported**: the share of null draws at or past (one-sided, upper side; the synthetic null is
  symmetric) (a) **the value the row was judged against** (t >= 2: nominal 2.275%), (b) the bar
  3.209 (nominal 0.0667%: what R1's floor is about), (c) 1.645 (nominal 5%, for comparison with
  #614), each with its ratio to nominal and Monte Carlo SE.
- **Second, the gate's main rule on its own shifts** (rule (b): t >= 2 and shifted rank <= need
  of 1 + K, gate-power-2's `need_of`), where the design has recovered shifts: the same synthetic
  noise against the dose at k = 0 and at each recovered shift, 20,000 draws, Gaussian and slow20.
  This is an upper bound on the gate's full rule (surrogate and #284 conditions only remove
  passes). Shown beside (a); its reference is the Gaussian cell's own rule (b) size.
- At most 3 worker processes, one BLAS thread each, no GPU. Scratch and caches under
  `<cache>/gate-size-persist-1/` (not committed).

## Step 3: flags (no verdict, count or SUMMARY change)

- A **recorded PASS** (INDEX) or a **kill-only pass** is **flagged** if the simulated size, in
  slow20 or stale, at the value its t was judged against exceeds **2 x nominal**. Its rule (b)
  size is shown beside the flag (whether the real-null rank conditions hold the whole rule near
  its Gaussian size).
- **If any recorded PASS is flagged, the lane stops after the record and reports it to the lead;
  the ruling is the CoS's.** Kill-only pass flags are recorded (all ten were already killed by
  their replications, per the recount).
- Rows below acf1 0.5, rows already judged against an (R) value only, and rows that cannot be
  loaded are listed with the reason; no number is invented for them.

## Output

`research/lib/gatesizepersist1.py` (pure parts tested offline in `tests/test_gatesizepersist1.py`),
`research/results/gate-size-persist-1.md` / `.json`, record `research/gate-size-persist-1.md`
with the table of affected rows (gate id, dose acf1, value type, simulated size), one
methods-note row in `tries.md` (precedent #591, #614), a DONE line in `next-steps.md`.

## Limits stated now

- slow20 and stale are assumptions about the outcome noise, not measurements (as in #614).
- Dose only: no controls (as syn_crit); the house DK t without a small-sample factor even where a
  gate's own statistic was Newey-West on one series (the same t for one market).
- Rule (b) on synthetic noise ignores what the real outcome adds (echoes, regime shifts); it says
  only whether the rank condition holds its size when the noise has a slow part.
