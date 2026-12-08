# beige-book-tone-1: word-list tone of the Beige Book national summary, 1983-2025 (gate W124 `beige-book-tone`)

**Verdict: FAIL (kill-only gate). A Beige Book whose national summary reads stronger than the
last one is not followed by higher US stock returns over the next four weeks: t +0.42, rank 13
of 41 shifted calendars and 28 of 41 random same-weekday days (pass needed t >= +2 and rank <= 2
in both).**

Lane `beige-book-tone-1` (desktop lead 2, 2026-12-08 evening; ideas-triage-2 rank 4, CARD-NEXT,
weak). Card [`cards/beige-book-tone-1.md`](cards/beige-book-tone-1.md) pushed c3b3aac0 (22:22 UTC)
before any tone, H/D count or number; tone and run code pushed c93cf8e9 and the dry run 1ab8ffa1
before the real run; the one real run 22:42 UTC. Numbers:
[`results/beige-book-tone-1.md`](results/beige-book-tone-1.md). PR #497.

## In plain words

- **The question:** the Fed publishes the Beige Book eight times a year: anecdotes from
  businesses in its 12 Districts about sales, hiring and lending. If investors take in such
  scattered real-economy news slowly, a summary that sounds stronger than the previous one
  should be followed by better stock returns over the next month.
- **What was done:** for each of 337 Books (July 1983 to October 2025) code counted word pairs
  such as "sales increased" or "manufacturing weakened" in the national summary (a list fixed on
  the card before any count; no language model, no person reading the texts). The dose is the
  change in that tone from the previous Book, dated by the day the Book was published; the
  outcome is the US stock market's return above T-bills from the second to the twentieth trading
  day after it.
- **Result:** nothing. b +0.34 % per unit of tone (+0.09 % per dose SD), t +0.42; placebo
  calendars give t's that large often (rank 13 and 28 of 41). Release-day pricing is nil too
  (t +0.21). A third word-list tone gate on Fed text fails, this time on real-activity text and
  stocks rather than policy text and bonds.

## Inputs and hosts

- **Calendar** (`research/lib/beigebook1_cal.py`): 339 Books 1983-07-01 .. 2025-10-15. 232 dated
  by the release day the Board prints on its Beige Book year pages (`beigebook1996..2025.htm`,
  from October 1996); 107 by the date in the Book's file name on the Board's FOMC
  historical-materials pages (1983-1992 fetched here, 1993-2020 cached by data-wide-3). Where both
  exist (153 Books) they agree in all 153. Books linked as the internal "Red Book" before the
  July 1983 meeting are not used. The Minneapolis pages print a date line at the top of each
  summary: it equals the calendar day on all 107 cover-dated Books and on 227 of the 230 others
  (two pages have no date line; the January 2021 page reads the 14th where the Board prints the
  13th; the calendar keeps the Board's day).
- **Texts:** the national summary of each Book from the Minneapolis Fed's archive
  (`/beige-book-reports/<YYYY>/<YYYY-MM>-su`), the page's report field with tags removed. 339
  requests, 337 pages (41 MB; Board pages 3.3 MB, host checks 0.8 MB), 2 answered 404 (April and June 2016; those Books, and the July 2016
  event whose reference is June, drop out as the card says). Cache
  `<cache>/beige-book-tone-1/2026-12-08/{board,mpls}/`, manifests with sha256; nothing of a text
  is committed or printed (counts, dates and first/last-word checks only).
- **Hosts (two-tier rule):** www.federalreserve.gov robots.txt answers 404 (an HTML error page,
  no rule; copy kept as `.404page.html`); website policies: public domain, "Please cite to the
  Board"; no clause on automated access. www.minneapolisfed.org robots.txt is a real 294-byte
  file (`User-agent: *` only; Disallow /api/, link.aspx, media .ashx, repository, Search?,
  `?page=`, a speaker form; no AI agent named; the report pages are allowed): neither tier
  applies. Its disclaimer: "may be used for research and informational purposes only"; no clause
  on automated access. Copies of both robots files, the two policy pages, the archive page and a
  test page in `<cache>/beige-book-tone-1/hostcheck/2026-12-08/`. One request every 3 s or slower
  (the host answered in 2-5 s), generic User-Agent; about 390 requests in all.
- **Returns:** French daily Mkt-RF (Ken French data library, `snaps.FRENCH_PIN`), sessions to
  2025-11-07. No private source, no P8 file, no Yahoo request.

## Method (as carded; no deviation)

- **Dictionary:** fed-text-1's up and down words and counting rule (nearest direction word within
  4 tokens in a sentence; ties count nothing); targets: fed-text-1's 14 activity targets plus ten
  Beige Book nouns (sales, orders, shipments, manufacturing, construction, lending, loans, retail,
  tourism, conditions); negative targets fed-text-1's four plus "layoffs"; fed-text-1's price,
  wage and cost targets dropped. Tone = (H - D) / (H + D).
- **Events:** 334, 1983-08-10 .. 2025-09-03; day 0 = release day (2 moved to the next session);
  day +20 on or before 2025-11-07. Sessions between day 0s: min 23, median 30 (windows never
  overlap).
- **Gate:** OLS of Mkt-RF summed over days +2..+20 on the tone change, HC1 t; predicted b > 0;
  family S (40 forward shifts k = +21..+99, doses carried) and family R (40 same-year
  same-weekday draws, seed 13301), both gating; kill-only.

## Dry run (pushed before the real run)

Words per text min 481, median 1,351 (1,036 before October 1996, 1,716 after), max 3,735. H + D
per text min 12, median 56, max 126; no text with H + D = 0. Dose SD 0.268, acf1 across events
-0.262 (no surrogate family); tone level acf1 +0.694. Family S 167-333 events per calendar
(median 288); family R 334 per draw, shortfall 0. Rule (b) out of scope (event rows, one-month
outcome, change dose). #272 regime line: dose post-2008 shift +0.03 SD, outcome +0.13 SD; favours
b > 0, predicted b > 0: no flag.

## Result

- **Gate:** b +0.344 % per unit of tone (+0.092 % per dose SD), **HC1 t +0.42**, n 334
  (predicted b > 0).
- **Family S** (40 forward-shifted calendars): **rank 13 of 41**; null SD 0.90, 5/50/95% -1.44 /
  -0.03 / +1.07, max +2.09 (k = +61).
- **Family R** (40 same-weekday draws): **rank 28 of 41**; null SD 0.78, 5/50/95% -0.59 / +0.64
  / +1.82.
- **FAIL** on t alone (t < +2) and on both ranks.

## Shown cells (not gating)

| # | Cell | b | t | n |
|---|---|---:|---:|---:|
| 1 | dose: tone level | -0.921 | -1.15 | 334 |
| 2 | fed-text-1's full list (change) | +0.117 | +0.15 | 334 |
| 3 | fed-text-1's activity targets only (change) | +0.658 | +1.05 | 334 |
| 4 | window +2..+10 | +0.226 | +0.36 | 334 |
| 5 | release pricing: days 0..+1 | +0.056 | +0.21 | 334 |
| 6a | cover-dated Books (1983-07 .. 1996-09) | -0.667 | -0.65 | 106 |
| 6b | printed-date Books (1996-10 .. 2025) | +0.894 | +0.80 | 228 |
| 6c | before 2009 | -1.228 | -1.19 | 203 |
| 6d | from 2009 | +2.586 | +2.13 | 131 |
| 7 | control: Mkt-RF days -19..0 | +0.341 | +0.42 | 334 |
| 8 | Newey-West t, 1 event lag | +0.344 | +0.46 | 334 |

Cell 9 (backward shifts k = -3..-41, dose carried; a description, not a null; **post hoc, not a lead**): median t +0.05;
-1.17 .. -0.21 for k = -3..-21, then +0.30 .. +2.76, highest at k = -33..-41 (+2.4 .. +2.8:
windows about 1.5-2 months before the release). A stronger summary tends to follow a stronger
market about two months earlier: the Book describes what has already happened, as fed-text-1
found for FOMC statements. Post hoc, not a lead (the dose comes after those windows; no lane is
proposed on it).

## What it means

- The Beige Book's word-list tone carries no drift into US stocks, and none on the release day
  (cell 5): either it holds no news the market lacks, or the list cannot extract it.
- **Post hoc, not a lead:** cell 6d (Books from 2009, t +2.13) is one of eleven shown cells, with
  the earlier era the other way (6c, t -1.19); with eleven cells one near +2 is expected scatter.
  The regime line shows no break in the dose. No lane is proposed on it.
- The tone level (cell 1, t -1.15) has the counter-cyclical sign of W36's channel but is far from
  any bar; it was shown, not tested.
- Effective N: 334 nearly independent events (dose acf1 -0.26, no overlapping windows;
  Newey-West t +0.46 vs HC1 +0.42); in ideas-triage-2's units about 42 years, power about 0.025 /
  0.09 / 0.33 at IR 0.2 / 0.3 / 0.45. A fail at this power cannot rule out a small effect; it
  does rule out a large one.

## Tests

`tests/test_beigebook1.py` (9 tests, offline): the card's dictionary counts activity words and
not price words, and with fed-text-1's targets it reproduces `fedtext1.pairs`; the dictionary
sets (ten added nouns, "layoffs", the ten dropped price-side targets); the report body comes from
the page's data field (menus excluded) with its printed date; forward shifts carry the dose and
drop a day 0 within 2 sessions of a true one; same-weekday draws keep the weekday, year and dose
and stay 3 sessions from true day 0s; the Newey-West t at 0 lags equals HC1; the window sum is
days +2..+20. `ruff`, `mypy` clean; `tests/test_no_downloaded_data.py` passes.

## Counting (proposal; the lead decides)

- **Card's proposal: a new mechanism, "slow diffusion of real-activity news"** (not W105's policy
  news on bonds; not W36's counter-cyclical premium, which predicts the opposite sign on a level
  dose; reasons on the card). If the lead counts by information class (real activity), it goes
  under W36's. Gate id on the card: "W-new (lead assigns)". One row in `research/gate-null.md`;
  no count section; the summary lane recounts.
- **Lead's call (review, 2026-12-08):** gate id **W124** (W123 is reserved for
  news-pessimism-day-1, #495); a **NEW mechanism, "slow diffusion of real-activity news"**
  (+1 mechanism, +1 gate). Not W105's policy-news channel: the Beige Book states no policy view,
  the dose counts activity words only, and the outcome is stocks, not bonds. Not W36's
  counter-cyclical premium: that channel predicts the opposite sign and works on a level dose.
  The card's "W-new" label is replaced by W124 in this branch's unmerged files (the card keeps
  its pushed text plus a mapping note).

## Follow-ups

- None proposed. Do not redo: no other word lists, targets, windows, outcomes or dating rules on
  these texts. The District reports (12 per Book) stay untouched; a District-level test would
  only be worth carding as a replication of a pass, and there is none.

## Files

- `research/lib/beigebook1_fetch.py` (polite fetch, manifests), `research/lib/beigebook1_cal.py`
  (calendar), `research/lib/beigebook1.py` (tone, design, check, dry and real runs),
  `tests/test_beigebook1.py`, `research/results/beige-book-tone-1.md`.
- Sources cited: Board of Governors of the Federal Reserve System (Beige Book year pages and FOMC
  historical-materials pages; public domain, "please cite to the Board"); Federal Reserve Bank of
  Minneapolis, Beige Book archive (research and informational use); Kenneth R. French data
  library (daily Fama-French factors).
