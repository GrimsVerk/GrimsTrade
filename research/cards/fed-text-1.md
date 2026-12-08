# fed-text-1 card: does the long bond keep drifting for weeks after an FOMC statement in the direction of the statement's change in hawkish tone? Gate W110 `fed-text-tone`

Lane `fed-text-1` (WIDER, desktop lead 2026-12-08; a new input class: central-bank text; owner
theme; inputs-map-1 sketch `fed-text-tone`, data-wide-3's `policy-text-1`). Written 2026-12-08
(01:08-01:15 UTC; first pushed in 92babbd4), **before any tone score or any dose-outcome number of this test was
computed**. Gate id **W110** (the lead named it; next free after W109).

## What had been read before this card

- **The outcome design and its result on the same events, disclosed.** The design below is
  policy-surprise-1's (PR #410, gate W105), reused as the brief asks. I read W105's card, code and
  real-run row before writing this card: W105 (20-year par bond excess return, days +2..+20, on
  the day-0 2-year change, 253 scheduled FOMC days) gave t +0.00 and fails; its shown cells
  include 2-year bond +0.62, 10-year -0.00, window +2..+10 -0.74. So the outcome's behaviour after
  FOMC days is partly known to me; only the dose (statement tone) is new and unseen. Nothing in
  the dictionary or the dose rule below was chosen with any tone number in hand (none exists yet).
- **The calendar (part A), counts only.** Parsed from the Board's FOMC calendar pages cached by
  data-wide-3 (`snaps.DW3_FED_PIN`) by `research/lib/fedtext1_cal.py`: 247 statements
  (1994-02-04 .. 2026-10-28), 225 on scheduled FOMC day0s of `derived/survey-2/fomc.csv`; 270
  minutes, each dated by its "Released" label (165) or, where the page has none (2007-10 ..
  2014), by the USMPD minutes release date (105). Of 256 scheduled day0s, 30 before 1999-06 have
  no statement (the Committee then issued one only when policy changed) and 2020-03-18 was
  cancelled. One release URL carries the wrong date: the June 27-28, 2007 statement is
  `20070618a.htm` (amended before any number: the page itself is headed "June 28, 2007 FOMC
  statement" and `20070628a.htm` is a 404, so the calendar dates it 2007-06-28 and keeps the URL). USMPD (`snaps.DW3_SFFED_PIN`): sheet
  names and column headers only (Statements: Date, date_time, SEP, Unscheduled, MP1, ..., UST2Y,
  ...); Bauer-Swanson file: headers only. No surprise value has been looked at.
- **Statement pages** are being fetched (federalreserve.gov: robots.txt returns 404, so no rule;
  the Board's website policies, read 2026-12-08: "information on Board's website is in the public
  domain and may be copied and distributed without permission. Please cite to the Board"; no
  clause on automated access; one request every 3 s, generic User-Agent, statements released on
  or before 2025-11-07 only). The texts stay in the cache (`fedtext1_cal.FT1_PIN`); the repo gets
  dates, URLs and sha256 (`research/results/fed-text-1-calendar.csv`).
- **No language model** reads any text in this lane (a model trained on later text has read the
  future: look-ahead). The tone is a word count with the dictionary below.

## Lead's waiver and the economic channel

wide-11's F1 filter is **waived for this information-class lane (lead, 2026-12-08)**; the card
states the channel; F2 is not waived (the dose is known at the statement's release, ~14:15 ET
1994-2012 and ~14:00 ET from 2013, before the day-0 close; the outcome starts after the day +1
close). The placebo gate and the family bar are unchanged; the test counts toward N.

**Why a statement's tone could predict later bond returns:**

1. **Slow diffusion of policy news** (W105's channel, here measured from the text rather than the
   market's same-day move). The words describe the Committee's reading of inflation and activity,
   which shapes the expected policy path for many meetings. Investors who read and act on the text
   slowly (or who wait for the minutes three weeks later, which elaborate the same assessment)
   move yields over the following weeks. Lucca and Trebbi (2009, NBER w15367) score FOMC
   statements and report that long yields respond to changes in statement content, more than to
   the rate decision, and partly with a delay `[memory]`.
2. **The market's day-0 price reflects the rate news more than the text.** Day-0 surprise
   measures (Kuttner 2001; Gürkaynak, Sack and Swanson 2005) load on the decision and the
   near-term path `[memory]`; a qualitative change in the assessment may be under-weighted on the
   day and priced as data confirm it.
3. **Risk premium.** A more hawkish assessment raises expected short rates and rate uncertainty;
   the term premium may rise over weeks as positioning adjusts (Cieslak 2018 on short-rate
   expectation errors and bond returns `[memory]`).

All three predict: **a more hawkish statement than the previous one (tone change > 0) is followed
by lower long-bond excess returns over days +2..+20 (b < 0).**

**Why it may show nothing:** FOMC statements are short and largely boilerplate; a fixed word list
misses negation, hedging and forward guidance phrased without the listed words, so the dose is
noisy and b is attenuated. Professional readers parse the statement within minutes; the
statement's tone may be fully priced on day 0. W105, the market's own surprise on the same days,
shows no drift (t +0.00). Apel and Blix Grimaldi (2012, Riksbank WP 261) find that a
noun-adjective tone of Riksbank minutes predicts future policy rates `[memory]`, which is a
different outcome (the policy path, not bond excess returns).

## Dictionary (frozen; written here before any count)

A minimal list in the style of Apel and Blix Grimaldi (2012) `[memory]`: a **target** word paired
with a **direction** word. Not their exact list (not re-read; this list is mine, written now).
Loughran-McDonald is not used (a general finance tone list, licence for academic use, a new host).

- **Targets, sign +1** (more of it is hawkish): inflation, inflationary, price, prices, wage,
  wages, cost, costs, compensation, growth, activity, spending, demand, investment, output,
  production, employment, payrolls, hiring, economy, economic, labor, utilization, expectations.
- **Targets, sign -1** (more of it is dovish): unemployment, slack, underutilization, jobless.
- **Up words** (+1): increase, increased, increases, increasing, rise, rises, rising, rose, risen,
  higher, high, elevated, strong, stronger, strongly, strength, strengthen, strengthened,
  strengthening, solid, robust, accelerate, accelerated, accelerating, acceleration, expand,
  expanded, expanding, picked, pickup, firm, firmed, firming, tight, tighter, tightening, upward,
  up, brisk, buoyant, gain, gains, gained, improve, improved, improving, improvement, advance,
  advanced, upside.
- **Down words** (-1): decrease, decreased, decreases, decreasing, decline, declined, declines,
  declining, fall, falls, falling, fell, fallen, lower, low, subdued, weak, weaker, weaken,
  weakened, weakening, weakness, soft, softer, softened, softening, softness, slow, slower,
  slowed, slowing, slowdown, slowly, moderate, moderated, moderating, moderation, decelerate,
  decelerated, decelerating, deceleration, contract, contracted, contracting, contraction, ease,
  eased, easing, down, downward, downside, sluggish, muted, contained, restrained, deteriorate,
  deteriorated, deteriorating, deterioration, diminished, reduced, receded, dampen, damped.

**Counting rule.** Lower-case the text; tokens are runs of letters a-z; sentences split at `.`,
`;`, `?`, `!`. For each target token, look at the tokens within 4 positions on either side in the
same sentence; among them take the **nearest** up or down word (a tie between an up and a down
word at the same distance counts nothing). The pair scores (target sign) x (direction). H = the
number of pairs scoring +1, D = the number scoring -1. No negation handling, no weights, no stems
beyond the listed forms. **Tone = (H - D) / (H + D)**; 0 when H + D = 0.

**Text.** The statement as printed on the Board's page: page furniture (menus, headers, footers,
links) removed; from the first sentence of the statement to the end of its last paragraph before
the vote line ("Voting for"), or the page's end of content if there is no vote line. The
extraction code is committed before the real run and checked only by word counts and the first
and last words of each text (no tone).

## Design (frozen)

- **Events.** Statements of the calendar whose release day is a scheduled FOMC day0 (survey-2
  `fomc.csv`), with a fetched text, whose previous scheduled statement (the dose's reference) is
  also in the calendar, and whose day +20 (Treasury calendar) is on or before 2025-11-07 (the
  last session before the protocol's train cut 2025-11-10; the held-out year is never read).
  Unscheduled statements (15 to 2025) are not events and not references. Expected: about 221
  events, 1994-03-22 .. 2025-09-17 (the first statement, 1994-02-04, is only a reference).
- **Dose (gating).** x = tone(statement) - tone(previous scheduled statement). **Positive = more
  hawkish than last time.** The level is shown (cell 1).
- **Outcome (gating).** W105's: y = summed daily excess return of a constant-maturity 20-year
  par bond (US Treasury daily par curve, `snaps.TREASURY_CURVE_PIN`; carry plus duration and
  convexity price change, minus the 3-month bill's carry) over days +2 .. +20 after the release
  day, in percent (`polsurp1.excess_returns`, `window_sum`).
- **Statistic.** OLS y = a + b x, **HC1 t of b** (events are at least 22 sessions apart, windows
  never overlap). No controls in the gate. **Predicted b < 0.**
- **Placebo family S (gating): shifted FOMC calendars.** Each event's window is moved by k
  Treasury sessions, k = +-3, +-5, ..., +-41 (40 calendars), **carrying the event's own dose**
  (a text dose cannot be re-measured on another day). A shifted day0 within 2 sessions of any true
  FOMC day0, or with day +20 past 2025-11-07, or day -1 before the first loaded row, is dropped.
  For abs(k) < 19 the shifted window overlaps part of the true window, which pulls placebo t
  toward the true t: a conservative choice (harder to rank first), stated now.
- **Placebo family R (gating): non-FOMC days with the same weekday mix.** 40 draws, seed
  **11001**: each event's window is moved to a session of the same calendar year and weekday,
  drawn without replacement inside the draw, at least 3 sessions from every true FOMC day0, day +20
  on or before 2025-11-07, carrying the event's dose (nearest-year borrowing as in W105; the dry
  run counts it).
- **Same code path.** True and placebo t come from one function taking a list of (day0
  position, dose) pairs.
- **Pass (all).** b < 0; HC1 t <= -2; rank of t <= 2 of 41 in family S (1 = most negative); rank
  <= 2 of 41 in family R. **Kill-only** (smallest rank p 1/41, far above the family bar).
- **Surrogate rule.** The dose is a change between statements; the dry run prints its acf1
  across events. If it is >= 0.8 (not expected), the protocol's surrogate family would be needed
  and the gate is reported as not runnable; otherwise no surrogate family.
- **Regime line (#272, descriptive).** `gatenull6.regime_flag` (cut 2009-01-01, sign -1) and
  `dry_run_line`, printed in the dry run.
- **Dry run** (printed and pushed before the real run): number of texts, words per text (min,
  median, max), events and span, share of statements with H + D = 0, dose SD and acf1, events
  per S calendar and per R draw, R shortfall, the regime line. No b, no t, no tone-outcome number.

## Shown cells (not gating; each its own HC1 t)

1. Dose: tone level (not the change).
2. Outcome: 2-year par bond excess return, days +2..+20.
3. Outcome: 10-year par bond.
4. Outcome: TLT excess return (cached Yahoo, read as it is; no Yahoo request), events from
   2002-07-30.
5. Outcome: US stock market, French daily Mkt-RF, days +2..+20 (no sign predicted).
6. Day-0 pricing: the 20-year bond's excess return on days 0..+1 on the dose (descriptive: is the
   tone priced on the day?).
7. Control: the day-0 2-year par yield change (W105's dose) added.
8. Control: USMPD statement-window 2-year Treasury change (`UST2Y`, Statements sheet) added,
   events with a value.
9. Eras: events 1994-2007, 2008-2025; and statements from 2000 (a statement after every meeting).
10. Window +2..+10.

Part A's descriptive tables (calendar coverage, release-time lines, the join of statements to
USMPD and Bauer-Swanson dates, the correlation of the dose with the USMPD and Bauer-Swanson
surprises) are printed by the real run beside the gate and decide nothing.

## Replication (fixed now)

None on the same data. If W110 passes, **R110** is the same dictionary and design on the Bank of
England's or the ECB's policy statements with that country's long bond, carded before any number
as its own lane. Until then a pass stands as "kill-only pass, unreplicated".

## Tries

One row in `research/tries.md` (kind `note`), plus a pick note (card pushed) and a count note.

## Guesses (before any number)

- About 221 events; median statement about 250 words (shorter before 2000, longer after 2008);
  10-25% of pre-2000 texts with H + D = 0; dose acf1 about -0.3.
- t between -1.5 and +1; P(pass) about 4%.

## Counting (proposal; the lead decides)

- **W110: proposed under W105's mechanism, "policy-news drift"** (slow diffusion of FOMC policy
  news into bond prices), if the lead counts W105 new: the channel and outcome are W105's; only
  the measure of the news differs (the statement's words instead of the market's same-day move).
  If W105 is counted under `ann-1`'s mechanism, W110 goes with it. If W105 is not merged, W110
  would be a new mechanism ("central-bank text tone").
- Count on `main` at launch (after R99, #405): **137 mechanisms, 29 tested by a strategy, none
  passed; 103 gates, six kill-only passes; bar 0.10 / 137 = 0.00073.** W110 adds one gate and no
  mechanism beyond W105's; recounted at the record.
- Do not redo after the fact: no other word lists, windows, maturities, tone formulas, event
  lists or placebo steps once the gate number is seen; shown cells are shown, not gates.
