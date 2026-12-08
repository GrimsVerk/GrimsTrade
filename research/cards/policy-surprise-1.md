# policy-surprise-1 card: does the long bond keep drifting for weeks after an FOMC day in the direction of that day's market-implied policy surprise? Gate W105 `policy-surprise-drift`

Lane `policy-surprise-1` (WIDER, desktop lead 2026-12-08; a new input class: market-implied
policy surprises, the first sketch of `inputs-map-1`, PR #408, rank 1 of its untested classes).
Written 2026-12-08 (00:30-00:43 UTC; pushed in 3cc61d47), **before any dose or outcome number of this test was
computed**. Gate id **W105** (next free number after W97-W104; the lead named it).

What had been read before this card (coverage only: dates, row counts, column names, no
dose-outcome number):

- **FOMC calendar, cached, no download.** `<cache>/derived/survey-2/fomc.csv` (256 scheduled
  announcement days, 1994-02-04 .. 2025-12-10), built by `research/lib/survey2_fomc.py` from the
  Federal Reserve Board's own calendar pages (`monetarypolicy/fomchistorical{1994..2020}.htm`,
  `fomccalendars.htm`), saved under `<cache>/downloads/survey-2/fomc/` by survey-2. Unscheduled
  meetings are already left out by that parser; day0 = the last day of each scheduled meeting,
  the statement day. One scheduled meeting was cancelled (2020-03-17/18, "(cancelled)" on the
  Board's page; the move came at the unscheduled meeting of 2020-03-15): the parser keeps it, the
  gate drops it (no announcement that day). No new request to federalreserve.gov.
- **US Treasury daily par yield curve, cached, no download.** `<cache>/treasury/2026-11-12/
  yield-curve-<year>.csv` (home.treasury.gov `daily_treasury_yield_curve`, public domain,
  fetched 2026-11-12 by `scripts/backfill/small.py`; manifest has URL and sha256). Columns vary
  by year; `3 Mo`, `2 Yr`, `10 Yr`, `20 Yr` are present every year from 1994. Coverage checked
  on 1993-12-01 .. 2025-11-07: one row (2010-10-11, a bond-market holiday) has every column
  blank; `3 Mo` is also blank on 2008-12-10, 12-18, 12-24. All 256 FOMC days are rows of the
  Treasury calendar. On that calendar the smallest gap between consecutive FOMC days is 22
  sessions, so the outcome windows below (+2 .. +20) never overlap and never contain the next
  FOMC day. 254 FOMC days have day +20 on or before 2025-11-07 (the last is 2025-09-17). **Not
  FRED** (FRED use is under review by lane fred-exit-1).
- **Disclosure.** While listing the Treasury files, one header-and-first-row print of the 2025
  file showed the 2025-12-31 row (a date in the protocol's held-out year; yields only, no
  strategy or test number). The gate code never loads a row after 2025-11-07.
- **French daily factors**, cached (`snaps.FRENCH_PIN`), for the shown equity cell. **TLT**:
  the cached Yahoo file (`snaps.YAHOO_1D_PIN`, read as it is, lead's rule 10:25 UTC); **no
  request to any Yahoo host.** No new host is contacted by this lane, so no robots.txt or terms
  check is needed; downloads 0 bytes.

## Lead's waiver and the economic channel

wide-11's F1 filter (an input must be an unscheduled flow or a risk premium; a public number
"priced on the day" fails) is **waived for this information-class lane by the lead
(2026-12-08)**. In its place the card states the channel, and the placebo gate and the family bar
stay as they are; the test counts toward N.

**Why a public FOMC-day surprise could still predict later bond returns:**

1. **Slow diffusion of policy news.** A surprise changes the expected policy path; if part of
   the market updates slowly (inattentive or slow-moving capital, mutual-fund and pension
   rebalancing that follows the rate news with a lag), yields keep moving in the surprise's
   direction for weeks. Brooks, Katz and Lustig (NBER w25127, 2018) report this post-FOMC drift
   in Treasury yields and tie it to slow-moving investors `[memory]`.
2. **Limits to arbitrage.** Dealers and relative-value funds that would trade the drift away
   carry balance-sheet and duration risk exactly when a policy shock has raised rate volatility;
   the drift can last as long as that capacity is short.
3. **A time-varying risk premium.** A hawkish surprise can raise the bond risk premium over the
   following weeks (tighter financial conditions, higher rate uncertainty), so long yields rise
   further and long bonds earn less. Cieslak (RFS 2018) reports that errors in short-rate
   expectations predict bond excess returns `[memory]`.

All three predict the same sign for the long bond: **a hawkish surprise (2-year yield up on the
day) is followed by lower long-bond excess returns over the next weeks (b < 0).**

**Why it may show nothing:** the surprise here is a daily 2-year move, a free stand-in for a
futures-implied (Kuttner 2001) or 30-minute (Gürkaynak, Sack and Swanson 2005) surprise `[memory]`.
It mixes in the day's other news, so the dose is measured with error and b is attenuated toward 0.
A hawkish surprise also flattens the curve: the long end may move less than the 2-year, or the
other way (lower inflation risk), so the long-bond sign is less sure than the 2-year's own drift
(shown cell 1). And a published effect that is easy to trade may have been traded away.

**Not the dead FOMC tries.** `ann-1` (day-0 premium), `fomc-cycle`, `pre-fomc-drift` and the
parked `fomc-bond-drift` are unconditional calendar premia: they ask whether FOMC days or weeks
pay on average. This gate is signed by the day's surprise and reads the weeks after it; an
unconditional premium shows up in the constant, not in b.

## Design (frozen)

- **Events.** The scheduled FOMC days in `fomc.csv`, minus the cancelled 2020-03-18, minus any
  day whose day +20 (Treasury calendar) is after 2025-11-07 (the last Treasury session before the
  protocol's train cut 2025-11-10). That drops 2025-10-29 and 2025-12-10 (the latter is in the
  held-out year). Expected: **253 events, 1994-02-04 .. 2025-09-17.**
- **Calendar.** The Treasury par-curve rows with a `2 Yr` value (2010-10-11 dropped), up to
  2025-11-07. Day n = the n-th such session after day0.
- **Dose.** x = `2 Yr`(day0) - `2 Yr`(day -1), in percentage points (close-to-close; the par
  curve is read from late-afternoon quotes, after the 14:00-14:15 ET statement). **Sign: positive
  = hawkish surprise.**
- **Outcome (gating).** y = the summed daily excess return of a **constant-maturity 20-year par
  bond** over days +2 .. +20 (from the close of day +1 to the close of day +20), in percent. Daily
  return on session t from the par yields (decimal) of t-1 and t: carry y20(t-1) x d/365, plus
  price change -D dy + 0.5 C dy^2 with D, C the modified duration and convexity of a 20-year
  semiannual par bond at y20(t-1); minus the bill's carry `3 Mo`(t-1) x d/365 (d = calendar days
  from t-1 to t; a blank `3 Mo` takes the last value before it). This is the "long-bond return
  series from an allowed source with longer history" the brief allows; TLT (20+ years, from
  2002) is shown cell 3.
- **Look-ahead.** The day-0 change is known at the day-0 close; the outcome starts after the day
  +1 close, one full session later. Nothing in the dose uses a later bar.
- **Statistic.** OLS y = a + b x over the events, **HC1 t of b** (windows never overlap; events
  are 22 or more sessions apart). No controls in the gate (the dose is a one-day price change;
  controls are shown cell 9). **Predicted b < 0.**
- **Placebo family S (gating): shifted FOMC calendars.** The whole construction (dose day,
  window) is moved by k Treasury sessions, **k = +-3, +-5, ..., +-41 (40 calendars, odd)**. A
  shifted event is dropped from its calendar when its day0 lies within 2 sessions of any true
  FOMC day0, or when its day +20 is past 2025-11-07 or its day -1 before the first loaded row.
  Both directions are allowed: the placebo dose always precedes its own window (step 1's
  backward-shift problem is a dose moved against a fixed outcome, which this is not).
- **Placebo family R (gating): non-FOMC days with the same weekday mix.** 40 draws, seed
  **10501**: in each draw every true event is replaced by a session of the same calendar year and
  the same weekday, drawn without replacement inside the draw, at least 3 sessions from every
  true FOMC day0, with day +20 on or before 2025-11-07 (if a year has too few such sessions for
  its events, the shortfall is drawn from the nearest year; the dry run counts any).
- **Same code path.** The true t and every placebo t come from one function taking a list of
  day0 positions.
- **Pass (all).** b < 0; HC1 t <= -2; rank of t <= 2 of 41 among family S (1 = most negative);
  rank <= 2 of 41 among family R. **Kill-only**: the smallest rank p is 1/41 = 0.024, far above
  the family bar (p < 0.10 / 137 = 0.00073). About 250 events is many, but the gate's p is the
  placebo rank (`gate-null.md` step 7), so a pass only says "not dead yet".
- **End-gap / surrogate rule.** The protocol's surrogate family (phase or IAAFT by the end gap)
  is for persistent doses with lag-1 acf >= 0.8. This dose is a one-day change on days six weeks
  apart: the dry run prints its acf1 across events; if it is below 0.8 (expected near 0), no
  surrogate family is drawn and the end gap is not used.
- **Regime line (#272, descriptive).** `gatenull6.regime_flag` on the events (cut 2009-01-01,
  predicted sign -1) and `dry_run_line`, printed in the dry run. The #360 pre-window sentence is
  for earlier-dose shifts of a persistent dose and does not apply (family S moves the whole
  event); not printed.
- **Dry run** (printed and pushed before the real run): event count and span; dose SD, acf1
  across events, count with abs(dose) >= 0.25; the outcome's SD; events per S calendar (min,
  max) and per R draw; any R shortfall; the regime line. No b, no t.

## Shown cells (not gating; each its own HC1 t; none changes the verdict)

1. Outcome: 2-year par bond excess return, days +2 .. +20 (the drift at the surprise's own
   maturity; predicted b < 0).
2. Outcome: 10-year par bond excess return, days +2 .. +20.
3. Outcome: TLT excess return (cached adjusted close, minus the bill's carry), days +2 .. +20 on
   TLT's sessions, events whose day +1 is on or after TLT's first bar (2002-07-30).
4. Outcome: the US stock market, French daily Mkt-RF summed over days +2 .. +20 on French
   sessions (no sign predicted; the brief asks to show it).
5. Dose: the 3-month bill change on day 0 (the inputs map's second dose), outcome as the gate.
6. Eras: events 1994-2007, 2008-2025; and 2019-2025 (after the NBER paper's posting, 2018).
7. Without the 5 events with the largest abs(dose).
8. Window days +2 .. +10.
9. With controls: the 20-year bond's own excess return over days -20 .. -1 and the 20-year
   minus 3-month par spread at day -1.

Cells 1-9 are read only beside the gate. Step 6 of `gate-null.md` applies: a shown cell that
looks like a lead needs its own placebos before anyone writes "lead".

## Replication (fixed now)

None on the same data can replicate. If W105 passes, the replication **R105** is the same design
on another central bank's scheduled policy days with that country's 2-year yield and long bond
(e.g. the Bank of England or the ECB, from free official sources), carded before any number, as
its own lane. Until then a pass stands as "kill-only pass, unreplicated".

## Tries

The gate is one row in `research/tries.md` (kind `note`, as wide-55 to wide-62), with the shown
cells in that row and in the record; plus a pick note (card pushed) and a count note.

## Guesses (before any number)

- Dose SD about 0.07-0.09 points; acf1 across events near 0; about 20 events with abs(dose)
  >= 0.25, mostly 1994-2008.
- t between -1.5 and +1; the 2-year cell more negative than the 20-year; the S null centred near
  0 with SD about 1. P(pass) about 5%.

## Counting (proposal; the lead decides)

- **W105: proposed new mechanism, "policy-news drift"** (slow diffusion of market-implied policy
  news into bond prices). No gate or strategy has used an expected-policy input (inputs-map-1,
  class 5). Reviewer options: under `ann-1`'s mechanism (FOMC announcement premia), or under
  short-horizon bond momentum (time-series momentum's class).
- Count carried in (`gate-null.md` on `main` at launch, after #391): **137 mechanisms, 29 tested
  by a strategy, none passed; 100 gates, six kill-only passes; bar 0.10 / 137 = 0.00073.** As
  proposed: **138 mechanisms, 101 gates, bar 0.10 / 138 = 0.00072** (before any other lane's
  merge; recounted at the record).
- Do not redo after the fact: no other windows, maturities, doses, sign conventions, event lists
  or placebo steps once the gate number is seen; shown cells are shown, not gates.
