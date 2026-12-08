# policy-surprise-2 card: W105's hypothesis re-tested on a 30-minute FOMC policy surprise. Gate W109 `policy-surprise-drift-hf`

Lane `policy-surprise-2` (DEEPER, one carded re-test, desktop lead 2026-12-08). Written
2026-12-08 (01:07-01:30 UTC), **before any dose-outcome number of this test was computed**.
Gate id **W109** (next free after W108, as the lead's run notes give it). Same hypothesis as W105
(`policy-surprise-1`, PR #410, card `research/cards/policy-surprise-1.md`), which failed on the
day-0 change of the 2-year par yield (t +0.00) and whose card named the dose's measurement noise
before any number. **No new mechanism:** W109 is counted under W105's mechanism (proposal; the
lead decides). **The last variant:** if W109 fails, the class (market-implied policy surprises
-> later bond returns) is closed for daily outcomes; no further dose, window or outcome variants.

What had been read before this card (coverage only: sheet names, column headers, row counts,
date ranges, the files' own documentation text; no surprise value, no dose-outcome number):

- **USMPD** (US Monetary Policy Event-Study Database; Acosta, Ajello, Bauer, Loria and
  Miranda-Agrippino, FRBSF WP 2025-30), `USMPD.xlsx`, last update 30 Oct 2026, cached by
  data-wide-3 (PR #401) under `snaps.DW3_SFFED_PIN` (`data-wide-3/sffed/2026-12-08`). Sheet
  `Statements`: 280 rows, 1994-02-04 .. 2026-10-28; columns Date, date_time, SEP, Unscheduled,
  MP1, MP2, FF1-FF6, ED1-ED8, OIS1Y, OIS2Y, UST3M, UST6M, UST2Y, ... Window: **30 minutes, from
  10 minutes before to 20 minutes after the statement release** (README sheet). Units: percentage
  points. Also cached: `monetary-policy-surprises.zip` (SF Fed's `mps.R`, which builds the
  statement surprise `STMT` = first principal component of the standardised MP1, MP2, ED2, ED3,
  ED4 changes over all statements, scaled by regressing the daily change of the one-year GSW
  yield on it; and its output `mps.csv`, Date, STMT, PC, ME, 280 rows).
- **Bauer-Swanson** (2023, NBER Macroeconomics Annual) surprises, `monetary-policy-surprises-
  data.xlsx`, same pin. Sheet `FOMC (update 2023)`: 361 rows, 1988 .. 2023-12-13; columns Date,
  Time, Unscheduled, FF1, FF2, ED1-ED4, ..., MPS, MPS_ORTH, ...; MPS = first principal component
  of the 30-minute ED1-ED4 changes around FOMC announcements, scaled so the impact on ED4 is one.
- **Licences (data-wide-3's record, row 9, reviewed 2026-12-08).** frbsf.org Site Policies:
  reproduction allowed when not for private gain and appropriately credited; no clause on
  automated access; USMPD and the surprises are the authors' data (cite them). **This lane prints
  and commits statistics only (counts, SDs, correlations, b, t); no raw row or surprise value
  is printed into the agent's context or committed.** Cite Acosta et al. (2025) and Bauer and
  Swanson (2023).
- Everything else is W105's cached data, read by W105's code unchanged (`research/lib/polsurp1.py`):
  the Treasury daily par yield curve (`snaps.TREASURY_CURVE_PIN`), survey-2's scheduled FOMC
  days (`derived/survey-2/fomc.csv`), French daily (`snaps.FRENCH_PIN`), the cached Yahoo TLT
  file (`snaps.YAHOO_1D_PIN`, read as it is). **No network request** (no Yahoo, no FRED, no
  frbsf.org fetch); downloads 0 bytes. No FRED-origin file is read.

## Which surprise is primary (fixed now)

**Primary: the USMPD statement surprise (STMT, Acosta et al. 2025 method), rebuilt on train
rows only.** Reasons: (1) longest overlap with 1994-2025 (USMPD covers every statement from
1994-02-04 to 2026; Bauer-Swanson's update ends 2023-12-13, so it loses 2024-2025, about 15
meetings); (2) cleanest definition: a pure 30-minute statement window (Bauer-Swanson's FOMC
sheet uses the same 30-minute window, but its sheet mixes the original and a 2023 update and
switches contracts in 2023; USMPD documents its windows per event type in one database).

**Why rebuilt, not read from `mps.csv`.** The published STMT is a principal component estimated
over all 280 statements to 2026-10-28 and scaled with yields to 2026: its weights use rows after
the protocol's train cut (2025-11-10; "bars after 2025-11-10 are not loaded"). The rebuild
follows `mps.R` line by line on train rows only:

- Rows: USMPD `Statements` with Date <= 2025-11-09 (scheduled and unscheduled, as `mps.R`),
  dropping rows with any of MP1, MP2, ED2, ED3, ED4 missing (`na.omit`, as `mps.R`).
- PC1 of the five columns, each standardised (mean 0, SD 1, `prcomp(scale = TRUE)`).
- Scale: OLS of the day-0 change in the **Treasury par 1-year yield** (`1 Yr`, cached par curve;
  close of the statement day minus the previous session; GSW's one-year yield is not cached) on
  PC1 over the same rows (rows whose date is not a Treasury session, e.g. the Sunday 2020-03-15,
  drop out of this regression as in `mps.R`); surprise = coefficient x PC1. **Sign: positive =
  hawkish** (the one-year yield rises), in percentage points of the one-year yield.
- The scale does not change t or any rank (t is invariant to scaling x); it sets b's units only.
- Dry-run check (dose only): the correlation of the rebuilt surprise with the published
  `mps.csv` STMT over the gate events (rows <= 2025-11-09 read), and with W105's day-0 2-year
  change. Expected about 0.99 and about 0.5.

**Shown (cell 1): Bauer-Swanson MPS** (`FOMC (update 2023)`, scheduled announcements, events to
2023-12-13), as published (its estimation ends before the train cut).

## Design (frozen; W105's unless stated)

- **Events.** W105's 253 events (scheduled FOMC days from `fomc.csv`, minus the cancelled
  2020-03-18 and minus days whose day +20 is after 2025-11-07; 1994-02-04 .. 2025-09-17), kept
  when USMPD has a scheduled statement (Unscheduled = 0) on that date with a finite rebuilt
  surprise. The held-out year is excluded (no row after 2025-11-09 of any file is used; no
  Treasury row after 2025-11-07). The dry run counts the matched events and lists unmatched
  dates (dates only). Expected: about 250.
- **Calendar, outcome, window, look-ahead: W105's, unchanged.** Treasury par-curve sessions with
  a `2 Yr` value to 2025-11-07. y = summed daily excess return of a constant-maturity 20-year par
  bond over days +2 .. +20 (close of day +1 to close of day +20), minus the 3-month bill's carry,
  in percent (`polsurp1.excess_returns`, `window_sum`). The surprise is known 20 minutes after
  the 14:00-14:15 ET statement; the outcome starts at the day +1 close.
- **Dose.** x = the rebuilt USMPD statement surprise on day 0 (pp of the one-year yield).
- **Statistic.** OLS y = a + b x, HC1 t of b (`polsurp1.ols_hc1`). **Predicted b < 0** (a
  hawkish surprise is followed by lower long-bond excess returns). Same channel text as W105's
  card (slow diffusion, limits to arbitrage, a time-varying risk premium).
- **Placebo families: W105's two families, adapted because a 30-minute FOMC surprise does not
  exist on a non-FOMC day.** Each placebo event **carries the surprise of the true event it
  stands in for** and reads the outcome window +2 .. +20 after its own placebo day0. So the
  placebos ask: is the outcome after the true day more related to the surprise than outcomes
  at other times? Two changes follow from carrying the dose, fixed now:
  - **Family S (gating): 40 shifted calendars, k = +19, +21, ..., +97 (odd).** W105's k = +-3 ..
    +-41 cannot be used with a carried dose: for k = -19 .. -1 the placebo window contains the
    event's own day 0 and day +1 (the bond's mechanical reaction to that same surprise), and for
    k = +1 .. +17 it reuses most of the true window. k >= +19 puts the window (days k+2 .. k+20
    of the true event) wholly after the true window. Negative shifts beyond -21 are not used
    because a pre-announcement window can carry the known predictability of the surprise from
    prior news (Bauer and Swanson 2023 `[memory]`), a reverse link, not a null. W105's drop rules
    are kept: a shifted day0 within 2 sessions of any true FOMC day0 is dropped, and so is one
    whose day -1 or day +20 is outside the loaded rows (`polsurp1.shifted` logic, keeping each
    placebo event's link to its true event).
  - **Family R (gating): 40 same-weekday draws, seed 10901.** W105's rule (same calendar year,
    same weekday, without replacement inside a draw, at least 3 sessions from every true FOMC
    day0, day +20 loaded, nearest-year borrowing on a shortfall) plus one condition for the
    carried dose: the drawn day's window must not overlap its own event's days 0 .. +20 (drawn
    day <= day0 - 21 or >= day0 + 19). The dry run counts any shortfall.
- **Same code path.** True t and every placebo t come from one function taking (placebo day0,
  event index) pairs; the true events are the pairs (day0_i, i).
- **Pass (all).** b < 0; HC1 t <= -2; rank of t <= 2 of 41 in family S (1 = most negative);
  rank <= 2 of 41 in family R. **Kill-only** (smallest rank p 1/41 = 0.024, far above the family
  bar). A pass says "not dead yet"; replication as W105's card (another central bank's
  high-frequency surprises, e.g. the ECB's EA-MPD, cached by data-wide-3), carded as its own lane.
- **Surrogates and end gap: not used** (the dose is a per-meeting surprise; the dry run prints
  its acf1 across events; if >= 0.8, the lane stops and tells the lead before the real run).
- **Regime line (#272, descriptive):** `gatenull6.regime_flag` on the events (cut 2009-01-01,
  predicted sign -1) and `dry_run_line`, printed in the dry run.
- **Dry run** (printed and pushed before the real run): matched event count and span; unmatched
  W105 dates; rows used for the PCA and the scale regression; the dose's SD, acf1 across events,
  share of PC1 variance; the two dose correlations above; outcome SD; events per S calendar (min,
  max) and per R draw; R shortfall; the regime line. No b, no t of any outcome.

## Shown cells (not gating; HC1 t each; none changes the verdict)

1. Dose: Bauer-Swanson MPS (scheduled announcements matched to the events, to 2023-12-13).
2. Outcome: 2-year par bond excess return, days +2 .. +20.
3. Outcome: 10-year par bond excess return, days +2 .. +20.
4. Outcome: TLT excess return (cached Yahoo, as W105's cell 3), events from 2002-08.
5. Eras: events 1994-2007; 2008-2025; 2019-2025.
6. Without the 5 events with the largest abs(dose).
7. Window +2 .. +10.
8. Day-0 reaction: the 20-year par bond's excess return on day 0 alone on the surprise
   (validity check that the surprise moves the long bond; predicted strongly negative; it says
   how large the day-0 effect is that a drift would be compared with).
9. Permutation null (descriptive): rank of the gate t among 40 random permutations of the
   surprise across the gate events (seed 10902), true windows kept.

Step 6 of `gate-null.md` applies: a shown cell that looks like a lead needs its own placebos
before anyone writes "lead".

## Why it may still show nothing (before any number)

- A cleaner dose fixes W105's named limit (the day's other news), so if the drift is there,
  power is higher; but the 30-minute surprise is small on most days (many meetings near zero),
  so its SD in yield terms may be below the daily change's 0.068 pp, and power depends on the
  ratio of the drift to the outcome's noise (SD 3.25% over the window in W105).
- Carried-dose placebos at k >= +19 share any drift that lasts beyond day +20 (a long drift
  makes the S null drift toward the predicted side): this lowers power against a slow effect.
- The published drift (Brooks, Katz and Lustig 2018 `[memory]`) was found on data to about
  2016; it may have been traded away since.

## Guesses (before any number)

- About 250 events; rebuilt-vs-published correlation >= 0.98; correlation with the day-0 2-year
  change about 0.4-0.6; dose acf1 near 0.
- Day-0 reaction (cell 8) clearly negative (t below -4).
- Gate t between -1.5 and +1; P(pass) about 5%.

## Tries and counting (proposal; the lead decides)

- The gate is one row in `research/tries.md` (kind `note`, as W105), plus a pick note (card
  pushed) and a count note.
- **W109 under W105's mechanism (policy-news drift):** +0 mechanisms, +1 gate. Counts quoted in
  the record from `gate-null.md` on `main` at that time.
- Do not redo after the fact: no other surprise series (ME, PC, MP1 alone, MPS_ORTH), windows,
  maturities, event lists or placebo steps once the gate number is seen. If W109 fails, the
  class is closed for daily outcomes (lead's brief).
