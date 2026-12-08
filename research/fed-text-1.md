# fed-text-1: FOMC statement calendar and gate W110 `fed-text-tone`

Lane `fed-text-1` (WIDER, desktop lead 2026-12-08; new input class: central-bank text; owner
theme; inputs-map-1 sketch `fed-text-tone`, data-wide-3's `policy-text-1`). Card
[`cards/fed-text-1.md`](cards/fed-text-1.md) pushed 92babbd4 (01:15 UTC) before any number; dry
run pushed 3a8b63f8 (05:23 UTC); the one real run 05:23 UTC. Numbers:
[`results/fed-text-1.md`](results/fed-text-1.md). PR #420.

## Plain-language summary

- **Done:** (A) a calendar of every FOMC post-meeting statement (247, 1994-2026) and minutes
  (270, 1993-2026) dated by the day each was actually released, built from the Federal Reserve
  Board's own calendar pages, with the 239 statement texts up to the train cut fetched from the
  Board's site (public domain) into the cache. (B) A word-count tone for each statement (a fixed
  list of "inflation rose" / "growth slowed" style pairs, written on the card before any count;
  no language model), and a test: after a statement that sounds more hawkish than the last one,
  do long Treasury bonds do worse over the next four weeks?
- **Result:** no. t -0.01 (needed -2 or below), rank 37 of 41 shifted calendars and 27 of 41
  random same-weekday days. Every shown variant has abs(t) below 1.4. W110 fails.
- **What it means:** the statement's words carry no drift that the market's own same-day
  surprise (W105, also null) misses. Post hoc (not tested, not a lead): the tone change lines up
  strongly with the bond's move in the weeks *before* the statement, i.e. the Committee's words
  describe news the bond market had already priced.

## Part A: the calendar (descriptive)

- **Source:** the Board's FOMC calendar pages (`fomchistorical1993..2020.htm`,
  `fomccalendars.htm`), cached by data-wide-3 (`snaps.DW3_FED_PIN`), parsed by
  `research/lib/fedtext1_cal.py` (data-wide-3's link patterns, widened to the 1994-1996
  `/fomc/<date>default.htm` statement links). Committed: `research/results/fed-text-1-calendar.csv`
  (kind, meeting id, release date, dating basis, release time on the page, scheduled flag, URL,
  bytes, sha256). Texts only in `<cache>/fed-text-1/statements/2026-12-08/` (239 pages, 15 MB,
  manifest with URL, final URL, bytes, sha256, UTC).
- **Dating (never the meeting day for minutes):** a statement by the date in its release URL
  (the Board names a release by its issue day); minutes by the "(Released <date>)" label on the
  Board's calendar page, all 270 (the label follows the link on most pages and precedes it,
  "Minutes (Released Feb 17, 2010):", on the 2007-2014 pages; the real run's Part A lines still
  show an earlier parse that missed those 105 labels and filled them from USMPD's minutes dates;
  amended after the run, descriptive only, the gate uses no minutes). Check: the Board's labels
  equal a USMPD minutes release day for 202 of the 207 minutes from 2001 (of the five others, two
  are 2026 releases after USMPD's last update). Minutes lag: meetings 1993-2004 median 50 days (released after the next
  meeting), 2005-2026 median 21 days (min 19, max 24). Transcripts (five-year lag) are not in the
  calendar.
- **Coverage:** statements 247: 225 on scheduled FOMC day0s (survey-2's `fomc.csv`), 15
  unscheduled, 7 in 2026 (after `fomc.csv`, not classified). 30 scheduled meetings before 1999-06
  have no statement (one was issued only when policy changed); 2020-03-18 was cancelled.
- **Release times:** 84 pages print "For release at": 14:00 on 78, and six unscheduled
  releases at 07:00-21:15; the rest print "For immediate release". USMPD's times for the 225
  scheduled statements: 11h-14h on all (14h on 215, 12h on 8), latest 14:26 ET, so every event's
  statement is out before the day-0 close the outcome is measured from.
- **One URL with the wrong date:** the June 27-28, 2007 statement lives at
  `newsevents/press/monetary/20070618a.htm` (page headed "June 28, 2007 FOMC statement";
  `20070628a.htm` is a 404); dated 2007-06-28 (`fedtext1_cal.CORRECTIONS`).
- **Join to the policy surprises (statistics only; no USMPD or Bauer-Swanson row is printed or
  committed):** USMPD (Acosta et al., SF Fed) has 238 of the 239 fetched statements on the same
  day (all 224 scheduled); Bauer-Swanson (FOMC update 2023) 222 (209 scheduled, to 2023).
  Correlation of the tone change with the day-0 2-year par change +0.07, with USMPD's
  statement-window 2-year change +0.12, with Bauer-Swanson MPS +0.15 (n 222 / 222 / 208): the
  text tone is nearly unrelated to the market-implied surprise.
- **Host checks:** www.federalreserve.gov robots.txt returns 404 (no rule); the Board's website
  policies (read 2026-12-08): "information on Board's website is in the public domain and may
  be copied and distributed without permission. Please cite to the Board"; no clause on automated
  access. One request every 3 s, generic User-Agent; 244 requests in all (239 pages, robots.txt,
  policies, two 404s and one manual check while finding the June 2007 page). Downloads 15 MB. No Yahoo request,
  no FRED.

## Part B: W110 `fed-text-tone`

- **Tone:** the card's dictionary (target words x direction words within 4 tokens in a sentence,
  nearest wins, unemployment/slack flip sign), tone = (H - D) / (H + D). Statement text = the
  page's statement from the release line to the vote line. Words per text: min 37, median 283,
  max 814; 3 of 224 scheduled statements score no pair (all before 2000). Tone level mean +0.18,
  SD 0.58.
- **Dose:** tone minus the previous scheduled statement's tone; SD 0.47, acf1 across events
  -0.20 (no surrogate family).
- **Gate (frozen design, W105's outcome):** 20-year constant-maturity par bond excess return
  (Treasury par curve), days +2 .. +20, on the dose, OLS, HC1; 222 events 1994-03-22 ..
  2025-09-17: **b -0.002 % per unit of tone, HC1 t -0.01** (predicted b < 0). Family S (40
  shifted calendars, doses carried): rank 37 of 41 (median -1.09, SD 1.50). Family R (40
  same-weekday draws, seed 11001, shortfall 0): rank 27 of 41 (median -0.50, SD 0.92).
  **FAIL.** Regime line: no flag.
- **Shown cells** (none changes the verdict): tone level +1.19; 2-year bond -1.39; 10-year -0.44;
  TLT 2002- +0.07; Mkt-RF -0.22; day-0 pricing (days 0..+1) -0.58; with W105's day-0 2-year
  change -0.01; with USMPD's statement-window 2-year change +0.14; 1994-2007 +0.06, 2008-2025
  -0.06, statements from 2000 +0.28; window +2..+10 +0.97.

## Post hoc (reported as post hoc; no lane)

- Family S's backward shifts k = -13 .. -31 give t -2.6 to -5.1 (k = -21: window = days -19..-1
  before the statement, t -4.83); forward shifts stay within -1.7 .. +0.3. With the dose carried,
  a backward-shifted window measures the bond's move **before** the statement: a more hawkish
  statement follows weeks of falling bond prices. The Committee's words describe what the data
  (and the bond market) already showed. This is a known kind of result for central-bank text
  `[memory]`, not a tradable signal (the dose comes after the window), and not a lead.
- **Design lesson for later text cards:** for a dose fixed at a date (a text, not a market
  move), backward-shifted placebo windows are not a null: they catch the dose's response to the
  past. Such a card should use only forward shifts beyond the true window (k > +20) or the R
  family. Here it does not matter: the true t (-0.01) fails the t <= -2 rule on its own.

## Tries and counting

- `research/tries.md`: pick note (01:16), the gate row and a count note (05:25), a count note after merging main (superseding the 05:25 one), and a count note with the lead's calls (superseding both).
- **Proposal (the lead decides):** W110 under W105's mechanism, "policy-news drift" (if W105 is
  counted new; with `ann-1`'s mechanism if W105 goes there; a new mechanism "central-bank text
  tone" only if W105 is not merged). On `main` after W106 and R106 (#411): 138 mechanisms, 105
  gates. With W105 as #410 proposes and W110 under it: **139 mechanisms, 29 tested by a
  strategy, none passed; 107 gates, six kill-only passes, all six killed by their replications;
  bar 0.10 / 139 = 0.00072** (W107-W109 pending in other PRs; recount at merge).
- **Lead's calls (Desktop lead 2026-12-07, after review, reversible by the owner):** W110 counted
  under W105's mechanism (policy-news drift): +1 gate, no mechanism; W105 counted new as #410
  proposes. On `main` after #416 (BAB new): 139 mechanisms, 30 tested by a strategy, 105 gates.
  With W105 (+1 mechanism, +1 gate) and W110 (+1 gate): **140 mechanisms, 30 tested by a
  strategy, none passed; 107 gates, six kill-only passes, all six killed by their replications;
  bar 0.10 / 140 = 0.00071** (108 gates if W109, #418, merges first). The class is closed: no
  more word lists, windows or tone formulas on FOMC texts (the minutes-tone follow-up below is
  closed with it). The post hoc lesson goes into `protocol.md` as a dated lesson note, no rule
  change. Superseding count note in `research/tries.md`.

## Follow-ups

- ~~WIDER (low): the same calendar feeds a minutes-tone test dated by the minutes' release day
  (the one text that arrives three weeks after the decision, when the policy surprise is old
  news); card first, forward-only shifts. Expect a null: statement tone carried nothing.~~
  Closed by the lead's call (the class is closed); the minutes calendar stays as a descriptive
  index.
- WIDER (data): ECB speeches (data-wide-3) could give R-type checks for any future text pass;
  none needed now.
- Do not redo: no other word lists, windows, maturities or tone formulas on these statements
  (the card's "do not redo").

## Files

- `research/lib/fedtext1_cal.py` (calendar and fetch), `research/lib/fedtext1.py` (tone, gate,
  real run), `tests/test_fedtext1.py`, `research/results/fed-text-1-calendar.csv`,
  `research/results/fed-text-1.md`. Reuses `polsurp1` (#410) and data-wide-3's pins (#401).
- Sources cited: Board of Governors of the Federal Reserve System (FOMC calendar pages and
  statements, public domain, "please cite to the Board"); USMPD, the US Monetary Policy
  Event-Study Database (Acosta et al., hosted by the SF Fed) `[memory for the author list]` and
  Bauer and Swanson (2023) monetary policy surprises (SF Fed): free, no account; term: SF Fed site
  policies allow reproduction not for private gain and with credit (our use: non-commercial
  research, no data republished; statistics only); US Treasury par yield curve (public domain);
  Ken French data library; cached Yahoo TLT read as it is (no Yahoo request).

## Dry run (05:23 UTC, pushed before the real run; no b, no t)

```
statements with text 239 (1994-02-04 .. 2025-10-29); scheduled 224
words per text: min 37 median 283 max 814
texts under 40 words: 1 ['1994-04-18']
events 222 1994-03-22 .. 2025-09-17
scheduled statements with H + D = 0: 3 of 224; before 2000: 3 of 18
dose SD 0.473, acf1 across events -0.200
family S events per calendar: min 111 max 222
family R events per draw: min 222 max 222; shortfall 0
W110 regime check: dose post-2008 shift +0.04 SD, outcome -0.00 SD, r_break -0.000; favours b < 0, predicted b < 0: no flag.
```
