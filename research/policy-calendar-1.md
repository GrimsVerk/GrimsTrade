# policy-calendar-1: when each FOMC Record of Policy Actions became public, 1967-1992

Lane `policy-calendar-1` (DEEPER, prerequisite for any text gate on these documents; no gate),
2026-12-08 (UTC). Branch `policy-calendar-1` from `main` e1ba0e5a. Descriptive data lane: no card,
no strategy, no backtest, no return statistic, no tries row. Follows inputs-wide-1 find 4 and its
follow-up ("build the Record-of-Policy-Actions release calendar before any text gate").

## In plain words

- **Almost every release date is printed in the documents themselves.** Each Record PDF on the
  Board's site starts with the Board's own press release ("For immediate release June 30, 1969 ...
  today released the attached record of policy actions taken ... at its meeting on April 1,
  1969"). 269 of the 272 Records carry a readable release date; 3 do not and get a date from the
  Board's stated rule, marked `rule-derived`.
- **The calendar:** `research/results/policy-calendar-1.csv`, one row for every meeting and
  conference call on the Board's 1967-1992 year pages (357 rows): 297 with a printed release date,
  4 rule-derived, 56 with no Record listed (55 conference calls and one meeting).
- **The stated rule is right most of the time but not always, and the exceptions are early, not
  late.** Before 1975 the December Record came out with November's, 2-6 weeks before the 90-day
  rule (8 Decembers 1967-1974, plus January and February 1975 when the rule changed). The rule
  would date those texts weeks after their real release (safe against look-ahead, but the event
  lands on the wrong day); the printed date removes the question.
- **Release time matters for dating:** no time is printed before mid-1976 ("For immediate
  release"); from 25 June 1976 the releases are "For Use at 4:00 p.m." (later 4:10, 4:15, 4:30
  p.m. ET), at or after the stock market's 4:00 p.m. close. So the first close at which the text can act is
  the next trading session's, in every era.
- **The text layers are good.** The Board's scans carry an OCR layer with few character errors
  (estimated 0.2-0.5 non-word OCR errors per 1,000 words). The main damage is words broken at a
  line end whose hyphen was lost ("infla / tionary"): 2.3-5.4 per 1,000 words, almost all
  repaired by rejoining the two parts when the joined word is known.
- **fed-text-1's word list can be applied as a new era**, with three conditions fixed on a
  future card (below). This lane computed no tone and no H/D count.

## Inputs and requests

- inputs-wide-1's cache only (`<cache>/inputs-wide-1/2026-12-08/fed-fomc-historical/`): the 26
  year pages `fomchistorical1967..1992.htm` and the 272 Record PDFs (federalreserve.gov; Board
  website policy: "information on Board's website is in the public domain and may be copied and
  distributed without permission. Please cite to the Board", as read by fed-text-1; robots.txt
  404). **No new request was made; no new host was used.** The digital library of central-bank
  publications labelled Z15 in inputs-wide-1 (terms forbid robots) was not used.
- The Federal Reserve Bulletin and the Board's annual reports, where the Records were also
  printed, were not checked: their open digital copies are on the Z15 host. The press release on
  each Record is the Board's own same-day statement and is the better evidence of the release
  day anyway; the Bulletin printed the Records weeks later.
- fed-text-1's cached statement pages (1994-2025) were read by code only, as a clean vocabulary
  for the text-quality check.

## Method

`research/lib/policycal1.py` (stdlib plus `pdftotext`/`pdfinfo` from poppler):

1. **Text layers to the cache, not the repo**: `extract` runs `pdftotext -layout` on each PDF (3
   workers) into `<cache>/policy-calendar-1/2026-12-08/layout/` with `manifest.jsonl` (PDF and
   text sha256, pages, bytes); 272 files, 7.6 MB.
2. **Meetings** from the year pages: every `<h5>` header "<dates> Meeting - <year>" or
   "Conference Call(s) - <year>" (357), its own Record link `fomcropa<yyyymmdd>.pdf` (the file
   date equals the header's last day for all 272), or a "Record of Policy Actions: see <date>
   Record" line (28: 27 calls and the 29 March 1976 meeting). One meeting without a link (17
   April 1972) is named on another Record's cover ("meetings of April 17 and April 18, 1972") and
   takes that Record's date.
3. **The cover**: the text before the upper-case heading "RECORD OF POLICY ACTIONS". The release
   date is the first date after "For (immediate) release" or "For Use"; month names tolerate one
   OCR edit or swap ("Arpil" -> April), "20. 1978" and a year on the next line. The Board's own
   bracketed corrections in the scans are applied ("Arpil 3, [April] 1987", "January 11[16]");
   three covers carry one. The release time is read from "For Use at 4:30 p.m." / "For release
   after 3:30 p.m., EDST". The meetings the release names are read for a cross-check.
4. **Checks**: a printed date on or before the Record's own meeting is rejected (the cover is
   another Record's); every printed release is a weekday (105 Mondays, 142 Fridays, 25 other);
   the cover's named meeting differs from the file date only for the four 1967 files (one
   combined January-April release, below).
5. **Rule-derived dates** (only where no usable printed date): meeting + 90 days (meetings
   before 18 March 1975), + 45 days (18 March 1975 - 19 April 1976), next scheduled meeting + 3
   days (from 20 April 1976; "a few days after the next regularly scheduled meeting", our numeric
   reading). Each such row also notes the printed release dates of its neighbouring Records,
   which bound it (the Records came out in meeting order).

CSV columns: meeting_date (last day), meeting_first_day, kind, release_date, release_time_et
(`-` = none printed), evidence_type, source (PDF URL), record_file, sha256 (of the PDF),
lag_days, rule_date, release_minus_rule_days, notes. Dates and digests only; no document text.

## Coverage

| Rows (year-page entries) | Count |
|---|---|
| Meetings with their own Record, release date printed on it | 266 |
| Conference calls with their own Record (1968), printed | 3 |
| Calls (27) and one meeting whose actions are in another Record (year-page link), that Record's printed date | 28 |
| Rule-derived (3 Records without a usable printed date, and 17 April 1972 which shares one) | 4 |
| No Record listed (55 conference calls; the 14 February 1972 meeting) | 56 |
| **Total** | **357** |

Of the 272 Records: **269 documented** (printed on the Board's press release), **3 rule-derived**.

| Regime (by meeting date), as the covers state it | Records | Lag days min / median / max | Release within 3 days of the rule |
|---|---|---|---|
| 1967-01 .. 1975-02: "approximately 90 days" (schedule announced 29 June 1967) | 110 | 47 / 90 / 170 | 92 of 110 |
| 1975-03 .. 1976-03: "approximately 45 days" (decided 18 March 1975, announced 24 March 1975) | 13 | 47 / 48 / 49 | 12 of 13 |
| 1976-04 .. 1981: "a few days after the next regularly scheduled meeting" (decided 18 May 1976, announced 24 May 1976 with the 20 April 1976 Record) | 61 | 24 / 38 / 59 | 60 of 61 |
| 1982 .. 1992: same rule | 88 | 37 / 50 / 59 | 87 of 88 |

Where the rule misses (from the printed dates):

- **January-April 1967**: the first four Records of the new policy were released together on
  29 June 1967 ("For release after 3:30 p.m., EDST"), 86-170 days after the meetings; the four
  1967 PDFs each hold that combined 51-page release. The 2 May 1967 Record was the first released
  on the 90-day schedule (31 July 1967).
- **Decembers 1967-1974**: released with the November Record, 14-40 days before the 90-day
  rule ("in order to complete the published record for the year in advance of the Chairman's
  testimony", 1974 cover). The January and February 1975 Records came out early at the rule change
  (24 March and 7 April 1975).
- **The 45-day rule ran to the March 1976 Records**, not to the end of 1975: inputs-wide-1's
  summary ("about 30 days after the next meeting (1976)") is right in substance; the documents
  date the change to the Record of 20 April 1976 (released 24 May 1976).
- The release time is printed from 25 June 1976 ("For Use at 4:00 p.m.", to October 1978); 4:10
  p.m. from November 1978, 4:15 p.m. on two releases (December 1982, February 1983), 4:30 p.m.
  from April 1983. No release up to 24 May 1976 prints a time, except the combined 1967 release
  (after 3:30 p.m. EDST).

## Known uncertainties

1. **Three Records without a usable printed date** (rule-derived): 9 September 1969 and 18 April
   1972 (covers print "For immediate release" with no date), and 16 January 1973, whose PDF
   carries the cover of the 11 January 1972 Record (printed 10 April 1972; the Board pencilled
   "[16]" over the day but the year and release date are the 1972 ones). Their rule dates fall
   inside the printed neighbours (1969-11-10 .. 1970-01-05; 1972-06-19 .. 1972-08-21;
   1973-02-15 .. 1973-05-15); a conservative card can use the later bound.
2. **The day, not the hour, before mid-1976.** "For immediate release" says the release day only.
   Treat the next trading session as the first that can react (true in every era, since the later
   releases are at or after the 4:00 p.m. close).
3. **"Released" means released by the Board**; when newspapers or wires carried the text is not
   known from these files (no news source was read).
4. **55 conference calls have no Record listed.** Their actions, if any, may be described in a
   later Record without a year-page link; those rows have no release date.
5. **"A few days" is our number (3).** It is used only for rule_date and for no row of the
   calendar after 1976 (all are printed). It matches the printed date within 3 days for 147 of
   149 Records from April 1976.
6. **One Record is incomplete as scanned**: 21 May 1974 jumps from printed page 12 to 14; the end
   of its directive and its vote are missing from the text layer (and from the scan). A text test
   would drop it or note it.
7. The Board's page quoted by inputs-wide-1 for the lag rule is not in the cache; the rules above
   come from the covers themselves.

## Text quality per era (OCR)

`policycal1.py quality`. Words: letter runs of two or more, lower-cased. Reference vocabulary:
the system word list (`cracklib-small`, 50,692 words) plus fed-text-1's statement vocabulary
(1,668 words), fed-text-1's dictionary, proper names (229 tokens capitalised in 90% of uses in 3
or more Records, mostly members' names in the vote lines and currencies) and words that recur in
5 or more Records and sit at a line edge in at most half their uses (split fragments like "tion"
sit at line edges). Line-break splits are rejoined first when the joined word is known and a part
is not. The four identical 1967 text layers count once (267 distinct). A non-word is a token not
in the vocabulary; a sample of 50 non-words per era (seed 20261208; 16 in the short 1975 era, all
of them) was classed by hand into OCR or text-layer errors and real words the vocabulary lacks.

| Era (by meeting) | Records | Words per Record (median) | Line-break splits per 1,000 words (rejoined) | Non-words per 1,000 after rejoin | Of the hand sample: OCR errors | Estimated OCR non-word errors per 1,000 |
|---|---|---|---|---|---|---|
| 1967-01 .. 1975-02 | 105 | 2,434 | 4.0 | 1.5 | 16 of 50 | 0.5 |
| 1975-03 .. 1976-03 | 13 | 2,427 | 5.4 | 0.5 | 11 of 16 | 0.3 |
| 1976-04 .. 1981 | 61 | 4,219 | 2.3 | 0.8 | 13 of 50 | 0.2 |
| 1982 .. 1992 | 88 | 4,417 | 2.6 | 1.1 | 15 of 50 | 0.3 |

The OCR errors in the samples are unrejoined fragments ("ments", "tion", "cial"), run-together
words ("therehad", "furtherand", "pressrelease") and misreads ("departmemt", "committtee",
"uremployment", "somwhat"); the real words the vocabulary lacks are terms like "disintermediation",
"repurchases", "kroner", "loanable". A hand read of four seeded passages of 180 words (one per
era; 720 words) found 4 line-break splits ("infla tionary", "trans actions", "secu rities",
"employ ment"), no misread word, and page furniture (a "9/9/69 -5-" date-and-page line) in three.
Real-word errors (a wrong but valid word) are not caught by the non-word count; the hand read
found none.

**The word list's own words**: 27 of fed-text-1's 28 target words occur in the Records (not
"underutilization") and all 114 direction words. Per 100 occurrences of a target word, 0.6-1.5
were split across a line and are recovered only by the rejoin step; 0.01-0.15 are misread beyond
it. Direction words: 0.2-0.4 split, 0.00-0.04 misread. The directive (from "The information
reviewed at this meeting" or "the following ... directive") and its vote line are found in 266
of 267 text layers (not 21 May 1974, item 6 above).

## Can fed-text-1's word list be applied to these texts as a new era?

**Yes, with conditions; none of them needs a new word.** The vocabulary is there (27/28 targets,
114/114 direction words) and the OCR damage to those words is small once line splits are
rejoined. A future card must fix, before any count:

1. **The text unit.** The full Record (2,400-4,400 words: staff review, discussion, directive,
   votes, dissents) is not a statement. The closest analogue of a post-1994 statement is the
   domestic policy directive's first paragraph ("The information reviewed at this meeting
   suggests ..."), up to the policy instruction or the vote line. Its wording drifts by regime
   (money-market conditions before 1970, monetary aggregates in the 1970s, reserves 1979-1982), so
   the dose should be the change against the previous Record, as in fed-text-1.
2. **The rejoin step, frozen**: rejoin line-end splits with a fixed vocabulary (this lane's code),
   drop page furniture lines, and log the per-Record split count; without it about 1 in 100
   target-word hits is lost, unevenly by era.
3. **The date**: this calendar's release date, first usable close = the next trading session;
   rule-derived rows flagged (or dated at the later neighbour bound).

What it cannot fix: before 1976 the text is 45-90 days old when released, so its news is mostly
known through the Desk's operations and the data; the prior is low (W110 failed on 1994-2025,
and fed-text-1 found the tone follows the bond's past move). This era adds independent years
(1967-1992), not power for a short-horizon drift.

## Follow-ups (not done here)

- DEEPER: if a text gate is wanted, the card in `research/ideas.md` (`fed-record-tone`), written
  before any tone or count is computed; counts under fed-text-1's / W105's mechanism as the lead
  decides.
- WIDER (cheap check, by hand): compare a handful of printed release dates with the Federal
  Reserve Bulletin issue that reprinted each Record, if an open copy outside Z15 turns up.
- The 55 conference calls without a Record: read the next Record of each (by code) for a
  mention, if a test needs inter-meeting actions.
