# beige-book-tone-1 card: is a Beige Book whose national summary reads stronger than the last one followed by higher US stock returns over the next four weeks? Gate "W-new (lead assigns)" `beige-book-tone`

Lane `beige-book-tone-1` (desktop lead 2, 2026-12-08 evening; ideas-triage-2 rank 4, CARD-NEXT,
weak). Written 2026-12-08 (22:00-22:22 UTC; first pushed in c3b3aac0), **before any tone score, any H/D count or any
dose-outcome number of this test was computed**. Gate id: "W-new (lead assigns)".

## What had been read before this card

- **Records:** ideas-triage-2 (rank 4: N_eff 55 on 1970-2025, 30 on the Board's 1996+ pages
  only; power 0.034 / 0.13 / 0.46 at IR 0.2 / 0.3 / 0.45), the `beige-book-tone` row of
  `ideas.md` (wide-25 P13, scored 3: "scheduled release, priced on the day; narrative-text
  channel dead (W34)"), fed-text-1 / W110 and fed-record-tone-1 / W120 (the same word-list
  method on FOMC statements 1994-2025 and Records of Policy Actions 1967-1992: both fail, t
  -0.01 and -0.64), and `protocol.md` (incl. the 2026-12-08 lesson note on backward shifts and
  rule (b)).
- **The outcome's behaviour after Beige Book days is not known to me.** No earlier gate used
  Beige Book dates. W110's shown cell 5 (French Mkt-RF after FOMC statements, t -0.22) and W120's
  cell 4 (-0.95) are on other dates.
- **The calendar, counts only** (`research/lib/beigebook1_cal.py`): 339 Books 1983-07-01 ..
  2025-10-15. 232 are dated by the release day the Board prints on its Beige Book year pages
  (from October 1996); 107 (July 1983 .. September 1996) by the date in the Book's file name on
  the Board's FOMC historical-materials pages (`...beige19940119.pdf`). Where both exist (153
  Books, October 1996-2002 and 2008-2020), the two dates are equal in all 153. Books before the
  July 1983 meeting are linked there as the internal "Red Book" (not public when written) and
  are not used.
- **Hosts (two-tier rule, real files saved in `<cache>/beige-book-tone-1/hostcheck/2026-12-08/`):**
  www.federalreserve.gov robots.txt answers 404 (an HTML error page: no rule); website policies
  (read 2026-12-08): "information on Board's website is in the public domain and may be copied
  and distributed without permission. Please cite to the Board"; no clause on automated access.
  www.minneapolisfed.org robots.txt is a real 294-byte text file (`User-agent: *`, Disallow only
  /api/, link.aspx, media .ashx, repository, Search?, `?page=`, a speaker form; no AI agent
  named): `/beige-book-reports/...` is allowed (neither tier applies). Its disclaimer: "The
  information provided on this site may be used for research and informational purposes only";
  no clause on automated access. Our use is non-commercial research; texts stay in the cache,
  never committed.
- **Texts are being fetched** (one request every 3 s, generic User-Agent, cache
  `<cache>/beige-book-tone-1/2026-12-08/mpls/` with a sha256 manifest): the national summary of
  each Book from the Minneapolis Fed's archive (`/beige-book-reports/<YYYY>/<YYYY-MM>-su`, the
  month of the release day). One source for all 42 years keeps the extraction uniform.
- **No language model** reads any text (a model trained on later text has read the future). The
  tone is a word count with the list below, fixed now.

## Economic channel (F1 waived for information-class lanes; F2 not waived)

**Slow diffusion of real-activity news.** The Beige Book collects anecdotes from businesses in
the 12 Districts on sales, orders, hiring and lending, about two weeks before each FOMC meeting.
If investors absorb dispersed real-activity news slowly (Hong and Stein 1999, JF, gradual
information diffusion; Hong, Torous and Valkanov 2007, JFE: industry returns lead the market,
read as slow diffusion of economic news `[memory]`), a summary that reads stronger than the last
one is followed by higher market returns as the same news arrives in hard data and earnings.
**Predicted: b > 0** (tone change up, then higher excess return over days +2..+20).

**Why it may show nothing (or the opposite):** the summary is public at 14:00 ET and read at
once; Armesto, Hernandez-Murillo, Owyang and Piger (2009, St. Louis Fed Review) find little
market reaction on release days `[memory]`, and its content tracks data already published
(Balke and Petersen 2002, JMCB `[memory]`). Good real news can be bad for stocks in expansions
through the rate channel (Boyd, Hu and Jagannathan 2005, JF `[memory]`). Two word-list tone gates
on Fed text (W110, W120) failed. No paper found tests Beige Book tone against later returns, so
the sign is argued, not found.

**F2:** the dose is fixed at the release (14:00 ET in the Board years; the 1983-1996 release hour
is not printed); the outcome starts after the day +1 close, so a release any time on day 0 is out
before the first return counted.

## Counting (stated now, before any number; the lead's rule)

**Proposed: a new mechanism, "slow diffusion of real-activity news" (official anecdotal business
reports).** Reason, by the lead's rule (same economic channel as an earlier gate, or new):

- **Not W105's** (policy-news drift; W105, W109, W110, W120): those gates measure news about the
  Committee's policy decision or its reading of the policy path, and their outcome is the long
  bond. The Beige Book is compiled by the 12 District Banks from business contacts before the
  meeting, states no policy view, and this card's dose counts only activity words (price, wage
  and cost words are dropped below); the outcome is the stock market.
- **Not W36's** (the counter-cyclical / output-gap premium; W36, W81, W98, W104, W113): that
  channel says a strong activity *state* lowers later returns through a smaller risk premium
  (b < 0, slow level doses, 3-12 month horizons). This card's channel is under-reaction to
  activity *news* (b > 0, a change dose, one month): the opposite sign and a different reason.
- If the lead counts by the information class (real activity) rather than the channel, it goes
  under W36's. The card's proposal is new.

## Dictionary (frozen; written here before any count)

- **Direction words:** fed-text-1's up words (`fedtext1.UP`, 54) and down words (`fedtext1.DOWN`,
  71), unchanged.
- **Targets, sign +1** (more of it is good for business conditions): fed-text-1's activity
  targets growth, activity, spending, demand, investment, output, production, employment,
  payrolls, hiring, economy, economic, labor, utilization; plus ten Beige Book business nouns
  fixed now: sales, orders, shipments, manufacturing, construction, lending, loans, retail,
  tourism, conditions.
- **Targets, sign -1:** fed-text-1's unemployment, slack, underutilization, jobless; plus layoffs.
- **Dropped from fed-text-1's targets** (price-side words, whose sign for stocks the channel does
  not fix): inflation, inflationary, price, prices, wage, wages, cost, costs, compensation,
  expectations. fed-text-1's full unchanged list is shown (cell 2).
- **Counting rule:** fed-text-1's, unchanged (`fedtext1.pairs` logic with the target sets above):
  lower-case; tokens are runs of a-z; sentences split at `.;?!`; for each target, the nearest up
  or down word within 4 tokens in the same sentence (a tie at the nearest distance counts
  nothing) scores (target sign) x (direction). H = pairs scoring +1, D = pairs scoring -1.
  **Tone = (H - D) / (H + D)**, 0 when H + D = 0.
- **Text:** the national summary as printed on the Minneapolis Fed's archive page: the report
  body only (page menus, headers, footers and links removed). The extraction code is committed
  before the real run and checked by word counts and the first and last words of each text
  only (no tone).

## Design (frozen)

- **Events.** Books of the calendar with a fetched summary, each with the previous Book (the
  dose's reference) also fetched; day 0 = the release day, or the next session of the French
  daily file if the release day has no row; day +20 on or before 2025-11-07 (the last session
  before the train cut 2025-11-10; the held-out year is never read). The first Book (1983-07-01)
  is only a reference. Expected: about 337 events, 1983-08 .. 2025-09.
- **Dose (gating).** x = tone(Book) - tone(previous Book). Positive = stronger than last time.
- **Outcome (gating).** y = French daily Mkt-RF (Ken French data library, `snaps.FRENCH_PIN`),
  summed over days +2 .. +20 after day 0, in percent (`polsurp1.window_sum`). The first close at
  which the text can act is day +1's.
- **Statistic.** OLS y = a + b x, **HC1 t of b**. Books are about 6-7 weeks apart, so windows do
  not overlap (the dry run prints the smallest gap). **Predicted b > 0.**
- **Placebo family S (gating): forward-shifted calendars only** (the protocol's 2026-12-08 lesson
  note: a dose fixed at a date carried backward measures the dose's response to the past). Each
  event's window is moved by k sessions, k = +21, +23, ..., +99 (40 calendars), carrying the
  event's own dose; a shifted day 0 within 2 sessions of any true Book day 0, or with day +20
  past 2025-11-07, is dropped (`polsurp1.shifted`). Shifts near +30..+50 land on the next Book's
  window carrying this Book's dose; with a change dose (expected acf1 about -0.3) that tilts those
  placebo t's slightly against the true sign: stated now, not corrected.
- **Placebo family R (gating):** 40 draws, seed **13301**: each event's window is moved to a
  session of the same calendar year and weekday, drawn without replacement inside the draw, at
  least 3 sessions from every true Book day 0, day +20 on or before 2025-11-07, carrying the
  event's dose (nearest-year borrowing as in W110/W120; the dry run counts it).
- **Same code path.** True and placebo t come from one function taking (day-0 position, dose)
  pairs.
- **Pass (all).** b > 0; HC1 t >= +2; rank of t <= 2 of 41 in family S (1 = most positive);
  rank <= 2 of 41 in family R. **Kill-only** (smallest rank p 1/41, far above the family bar
  0.10 / 145 = 0.00069).
- **Surrogate rule.** The dry run prints the dose's acf1 across events; if >= 0.8 (not expected)
  the gate is reported as not runnable.
- **Rule (b) (regime-step kill):** out of scope (event rows, a one-month outcome, a change dose);
  stated, not run. **#272 regime line** (`gatenull6.regime_flag`, cut 2009-01-01, sign +1):
  printed in the dry run, descriptive.
- **Dry run** (printed and pushed before the real run): texts fetched, words per text (min,
  median, max), share with H + D = 0, events and span, smallest gap between day 0s, dose SD and
  acf1, events per S calendar and per R draw, R shortfall, the regime line. No b, no t, no
  tone-outcome number.

## Shown cells (not gating; each its own HC1 t)

1. Dose: tone level (not the change).
2. Dictionary: fed-text-1's full unchanged list (price targets included, no added nouns).
3. Dictionary: fed-text-1's activity targets only (this card's list without the eleven added
   words).
4. Window +2..+10.
5. Release pricing: Mkt-RF days 0..+1 on the dose (is the tone priced on the day?).
6. Eras: Books dated by the cover date (1983-07 .. 1996-09) and by the printed day (1996-10 ..
   2025); and before / from 2009-01-01.
7. Control: Mkt-RF over days -19..0 added (the market's move before the release).
8. Newey-West t with 1 event lag.
9. Backward shifts k = -3..-41 (dose carried): a description of the dose's response to the
   past, not a null.

## Effective N and power

About 337 events, nearly independent (a change dose, non-overlapping windows), over 42 years.
In ideas-triage-2's units (years) N_eff is about 42, between its 30 and 55 rows: power about
0.025 / 0.09 / 0.33 at IR 0.2 / 0.3 / 0.45 (interpolated). A pass is unlikely even if the
effect is real; a fail at this power cannot rule out a small one.

## Replication (fixed now)

None on the same data. If the gate passes, the replication is the same dictionary and design on
the 12 District reports, each District's tone change against the next month's return of that
District's own state-level stock index or regional bank stocks (data not on disk; carded first
as its own lane). Until then a pass stands as "kill-only pass, unreplicated".

## Tries

One gate row in `research/tries.md` (kind `note`, as W110/W120), a pick note when this card is
pushed. One row in `research/gate-null.md` as "W-new (lead assigns)"; no count section.

## Guesses (before any number)

- About 337 events; median summary about 1,000-1,500 words; under 2% of summaries with H + D = 0;
  dose acf1 about -0.3.
- t between -1.5 and +1.5; P(pass) about 3%.

## Do not redo

No other word lists, targets, windows, outcomes, dating rules or placebo steps once the gate
number is seen; shown cells are shown, not gates. The District-level texts are not touched in
this lane.

_Mapping note (review, after the result; the card above is unchanged): the lead gave the gate id W124 for "W-new" (W123 is reserved for news-pessimism-day-1, #495) and counted it as a NEW mechanism, "slow diffusion of real-activity news" (+1 mechanism, +1 gate), as the card proposed._
