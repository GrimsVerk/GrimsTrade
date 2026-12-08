# fed-record-tone-1 card: does the 10-year Treasury drift for weeks after an FOMC Record of Policy Actions whose directive reads more hawkish than the last one, 1967-1992? Gate "W-new (lead assigns)" `fed-record-tone`

Lane `fed-record-tone-1` (DEEPER, desktop lead 2 2026-12-08; the `fed-record-tone` sketch in
`research/ideas.md`, from policy-calendar-1, PR #460, merged into this branch while #460 is
open). Written 2026-12-08 **before any tone score, any H/D count of these texts, or any
dose-outcome number of this test was computed**. Gate id: none yet; "W-new (lead assigns)".

## What had been read before this card

- **fed-text-1 (W110, PR #420): card, record, code and result.** W110 fails: on 222 scheduled
  FOMC statements 1994-2025 the change in word-list tone has HC1 t -0.01 for the 20-year par bond
  over days +2..+20 (shown cells all abs(t) < 1.4, 10-year -0.44). Post hoc there: the tone
  change follows the bond's move of the weeks *before* the statement. So the outcome's behaviour
  in the later era is known to me; nothing of this era's tone or outcome is.
- **policy-calendar-1 (#460): record, code and calendar.** The release date of each Record is
  printed on the Board's own press release (269 of 272), 3 are rule-derived; releases before
  25 June 1976 carry no time, later ones are at or after 4:00 p.m. ET; the text layers' OCR is
  good once line-end splits are rejoined; 27 of 28 target words and all 114 direction words occur
  in the Records (counts only, from that lane); the directive and its vote line are found in 266
  of 267 distinct text layers (not 21 May 1974, whose scan lacks a page). No tone or pair count of
  these texts exists in that lane or anywhere in the repo.
- **H.15 coverage (dates only, no returns):** the Board's H.15 release file in the cache
  (`fed-h15/2026-12-08`) has the daily 10-year constant-maturity yield and the 3-month bill
  (secondary market) on every business day 1966-1993; the daily 20-year yield stops on
  1986-12-31 and resumes 1993-10-01; the 2-year starts 1976-06-01, the 30-year 1977-02-15.
- **No language model reads the texts.** The texts are read by code only (rejoin, cut, word
  counts). The agent writing this sees counts, never the words of a Record. (A model trained on
  later text has read the future: look-ahead; owner theme, lead 2 00:25 UTC.)

## Lead's waiver and the economic channel

wide-11's F1 is waived for information-class lanes (lead, 2026-12-08); the channel is
fed-text-1's: **slow diffusion of the Committee's assessment** (a more hawkish reading of
inflation and activity points to tighter policy over many meetings; investors who read the text
late move yields over the following weeks), **day-0 prices weighted to other news**, and a
**term-premium response** to a more hawkish assessment. Prediction: **a Record whose directive
reads more hawkish than the previous Record's (dose > 0) is followed by lower 10-year bond excess
returns over days +2..+20 after its release (b < 0).**

Why it may show nothing (prior low, stated now): before May 1976 the text is 45-90 days old when
released and the Desk's operations and the data have shown the policy since; after 1976 it is
4-8 weeks old. W110 is dead on 1994-2025 with fresh texts. The word list misses negation and
the regime's own vocabulary (money-market conditions, aggregates, reserves). F2: the dose is
known at the Board's release (printed date); the outcome starts after the close of the next
session, the first close at which the text can act. The dose may carry the bond's own past move
(fed-text-1's post hoc finding); shown cells 9 and 10 control for it.

## Text, dictionary and counting (frozen)

- **Dictionary and counting rule: fed-text-1's, unchanged** (`research/lib/fedtext1.py`:
  `TARGET_UP` 24 words sign +1, `TARGET_DOWN` 4 words sign -1, `UP` and `DOWN` 114 direction
  words, `pairs`: lower-case, sentences split at `.;?!`, tokens a-z, nearest direction word
  within 4 tokens in the sentence, a tie at the nearest distance counts nothing; H = pairs scoring
  +1, D = pairs scoring -1). **Tone = (H - D) / (H + D), 0 when H + D = 0** (`fedtext1.tone`).
  The code imports these objects; nothing is copied or edited.
- **Text layers:** policy-calendar-1's cached `pdftotext -layout` layers
  (`<cache>/policy-calendar-1/2026-12-08/layout/`, manifest with sha256); no new extraction, no
  new request.
- **Line-break rejoin, frozen as written in policy-calendar-1** (`policycal1.rejoin`): the last
  token of a text line and the first token of the next line holding a letter are joined when the
  join is in the vocabulary and not both parts are; vocabulary = policy-calendar-1's `vocab0`
  (system word list `cracklib-small` + fed-text-1's statement vocabulary + the 28 targets + the
  114 direction words). `policycal1.rejoin` returns tokens without punctuation, and the counting
  rule needs sentence ends, so this lane applies the same decision, line by line in the same
  order, to the text with punctuation kept; a test checks that the joined words equal
  `policycal1.rejoin`'s list on every Record. The per-Record split count is logged.
- **Page furniture dropped:** lines without a letter (page numbers, "9/9/69 -5-" date-and-page
  lines) and blank lines are dropped before the cut.
- **The text unit: the domestic directive's first paragraph.** Start: right after the first
  colon that follows the first match in the Record of `the following (current economic policy |
  domestic policy | economic policy) directive` (case-insensitive, any white space); if a Record
  has no such match, the first match of `the following directive` that is not followed within
  12 tokens by `foreign` is used (counted in the dry run). End: the first paragraph break,
  i.e. a line (not the unit's first line, and not the first kept line on its page) that ends the
  previous line's sentence (the previous kept line ends with `.`) and starts at least 3 spaces
  further right than the least-indented kept line of the unit on the same page so far; hard
  stops: the vote line (`Votes? for this action`), a second directive lead-in, or 600 tokens
  (counted, flagged). A Record with no lead-in, or a unit under 20 tokens, has no text unit.
- **Extraction check before any tone** (as fed-text-1's): the extraction code is committed and
  checked only by counts (tokens per unit by era, which end rule fired, cap hits, units without
  a lead-in), never by reading words and never by tone. If those counts show the rule failing
  (for example more than 10% of units ending at the cap or the vote line), the rule may be
  amended once, before any tone, and the amendment is written in the record with its reason.
- **Which Records:** the 269 meeting Records with their own PDF (the three 1968 conference-call
  Records are left out, as W110 left out unscheduled statements). The four 1967 PDFs hold one
  combined release (January-April 1967); in that text the unit is the **last** directive (the
  April meeting's), which is the only one used (see the dose).

## Dating (frozen)

- **Release date** = `results/policy-calendar-1.csv` `release_date` (the Board's printed press
  release). **The three rule-derived Records** (9 September 1969, 18 April 1972, 16 January
  1973) are dated at their later neighbour bound, the next Record's printed release date (no
  look-ahead).
- **A release** = all included Records with the same release date (the Decembers released with
  November before 1975, the combined 1967 release, any rule-derived Record moved to its
  neighbour). Its text is the unit of its **latest** Record (by meeting date) that has a unit.
- **Day 0** = the release date if it is an H.15 session (a business day with a 10-year yield),
  otherwise the next session (counted). **The first usable close is day +1** (no time printed
  before 25 June 1976; 4:00-4:30 p.m. ET after, at or after the stock market's close); the
  outcome starts after it.

## Design (frozen)

- **Dose (gating).** x = tone(this release's text) - tone(the previous release's text):
  **positive = more hawkish than the last Record released**. For a one-Record release this is
  the change against the previous Record; for a release with several Records it is the full
  change the market learns that day. The first release (29 June 1967) is only a reference.
- **Outcome (gating), forced deviation from W110 stated:** W110's outcome construction
  (`polsurp1.excess_returns`, `window_sum`) on **the 10-year constant-maturity par bond** (H.15
  daily 10-year yield; carry plus duration and convexity price change) **minus the H.15 3-month
  Treasury bill (secondary market, discount basis) carry**, summed over **days +2 .. +20** after
  day 0, in percent. W110 used the 20-year par bond and the par curve's 3-month yield; the
  Treasury par curve starts in 1990 and H.15's daily 20-year yield has no values 1987-1993, so the
  10-year (W110's shown cell 3) is the only constant-maturity long yield that spans 1967-1992 in
  an open source. Same horizon and window as W110. Sessions = H.15 10-year business days.
- **Events.** Every release after the first with a text, a previous release with a text, and day
  -1 and day +20 inside the loaded sessions (1966-01-03 .. 1993-12-31). Expected about 250
  events, 1967-07 .. 1993-02.
- **Statistic.** OLS y = a + b x, **HC1 t of b** (W110's). **Predicted b < 0.** Release days are
  usually 20-30 sessions apart; some windows may overlap by a few sessions (the dry run counts
  the overlapping pairs); shown cell 8 gives a Newey-West t (1 event lag).
- **Placebo family S (gating): forward-shifted calendars only.** Each event's window moved by k
  sessions, **k = +21, +23, ..., +99** (40 calendars), carrying the event's own dose. Backward
  shifts are not used: the dose is fixed at a date and follows the bond's past (protocol.md
  lesson note of 2026-12-08, fed-text-1); forward shifts beyond the true window (k > +20) are
  that note's choice. A shifted day 0 within 2 sessions of any true day 0, or with day +20 past
  the loaded sessions, is dropped. Stated now: with a dose change of negative autocorrelation, a
  window shifted onto the next event's window picks up minus part of a true effect, which makes
  rank 1 a little easier; family R does not have that structure.
- **Placebo family R (gating): non-release days with the same weekday mix.** 40 draws, seed
  **13101**: each event moved to a session of the same calendar year and weekday, drawn without
  replacement inside the draw, at least 3 sessions from every true day 0, day -1 and day +20
  loaded (nearest-year borrowing as in W105/W110; the dry run counts it), carrying the event's
  dose.
- **Same code path** for the true t and every placebo (one function of (day-0 position, dose)
  pairs; fed-text-1's `stat_pairs` logic on this lane's calendar).
- **Pass (all).** b < 0; HC1 t <= -2; rank of t <= 2 of 41 in family S (1 = most negative); rank
  <= 2 of 41 in family R. **Kill-only** (smallest rank p 1/41, far above the family bar 0.10 /
  142 = 0.00070): a pass adopts nothing and stands as "kill-only pass, unreplicated".
- **Surrogate rule (protocol).** The dry run prints the dose's acf1 across events; if >= 0.8
  (not expected for a change), the gate is reported as not runnable without a surrogate family.
- **Rule (b) (regime-step kill, DECISIONS 2026-12-08): out of scope**, stated now: event rows,
  not monthly or weekly; a one-month outcome; no row after 2009-01-01 (so also no #272 regime
  line: its cut is 2009). Nothing to print.
- **#284 shared-phase S null:** not applicable (single series, not a panel).
- **Dry run** (printed and pushed before the real run): Records with a unit, units by era
  (tokens min / median / max, end rule counts, cap hits), split counts, H + D = 0 share, releases
  and events and span, Records merged into a same-day release, day-0 moves to the next session,
  overlapping window pairs, dose SD and acf1, events per S calendar and per R draw, R shortfall.
  No b, no t, no dose-outcome number.

## Effective N (stated now)

About 270 Records, about 255 releases, about 250 events over 26 years. The dose is a change;
its acf1 across events is expected near -0.3 (the tone level is persistent: boilerplate
directives change slowly). With near-zero autocorrelation in 19-session windows that rarely
overlap, the effective N for the slope is close to the number of events (about 200-250); for
the tone level (shown cell 1) far fewer (about 40-100). Power for a W110-size effect is nil;
a pass would need an effect several times anything the later era showed.

## Shown cells (not gating; each its own HC1 t unless said)

1. Dose: tone level (not the change).
2. Outcome: 20-year par bond (H.15 20-year), events whose window has 20-year data (1967-1986).
3. Outcome: 1-year par bond (H.15 1-year; the short end, the 2-year starts only in 1976).
4. Outcome: US stock market, French daily Mkt-RF, days +2..+20 (no sign predicted).
5. Release pricing: the 10-year bond's excess return on days 0..+1 on the dose (descriptive:
   day 0 may precede the text's first usable close).
6. Eras: releases before 24 May 1976 (90- and 45-day rules, old text) and from 24 May 1976.
7. Window +2..+10.
8. Newey-West t of the gating regression, 1 event lag.
9. Control: the 10-year bond's excess return over days -19..0 (the bond's own recent move).
10. Control: the 10-year bond's excess return from the meeting's session to day 0 (the text's
    age window).
11. Text unit: the whole Record (all text lines after the rejoin and furniture drop) instead of
    the directive's first paragraph, same dose rule.
12. Releases with one Record only (same-day multi-Record releases dropped).
13. Backward shifts k = -3, -5, ..., -41 with the dose carried: median and range of t, shown
    as a description of the dose's link to the bond's past, **not a null**.

## Replication (fixed now)

None on the same data. If the gate passes, a replication on another central bank's dated
pre-1994 policy record with its own long bond is carded before any number as its own lane.

## Tries

One gate row in `research/tries.md` (kind `note`, as W110's) and a pick note (card pushed). The
gate-null row is added as "W-new (lead assigns)"; no count section (the lead and the summary lane
count).

## Guesses (before any number)

- About 255 releases, 250 events; units median 120-200 tokens (longer after 1976); 5-20% of units
  with H + D = 0 (more before 1970); dose acf1 about -0.3.
- t between -1.5 and +1.5; P(pass) about 3%.

## Counting (proposal; the lead decides)

- Under W105's mechanism ("policy-news drift"), as W110: the same channel and outcome family, a
  new era (1967-1992) and a new document (the Record). +1 gate, no mechanism.
- Count on `main` at the card (d8715076, after W112 and R106b): **142 mechanisms, 30 tested by a
  strategy, none passed; 114 gates; bar 0.10 / 142 = 0.00070**; recounted at the record.
- Do not redo after the fact: no other word lists, text units, windows, maturities, tone
  formulas, dating rules or placebo steps once the gate number is seen; shown cells are shown,
  not gates. fed-text-1's closing of the class ("no more word lists, windows or tone formulas on
  FOMC texts") stands: this lane is the lead's one commissioned era test with the frozen list.

_Mapping note (review, after the result; the card above is unchanged): the lead gave the gate id W120 for "W-new" and counted it under W105's mechanism, as W110 (+1 gate, no new mechanism)._
