# lending-standards-1 card: does banks' net tightening of business-lending standards (loan-officer surveys, dated by release) forecast the next quarter's equity excess return, pooled over the US and Japan? Gate `lending-standards`, fixed here

Lane `lending-standards-1` (desktop lead 2026-12-08; `ideas-triage-1.md` rank 2, CARD-NEXT;
`ideas.md` row `lending-standards`, wide-32 V2). Written 2026-12-08 (UTC, from about 17:20),
**before any dose value was printed and before any dose-outcome number was computed**. What was
read before this card: file names, series labels, first and last dates, counts and release-date
pages (no survey value, no return). Gate id: **given by the lead at review** (written `WLS`
below; the lead renames it). This is an information-class lane under the F1 waiver
(DECISIONS.md 2026-12-08, PR #408).

## Sources (terms in `research/lending-standards-1.md`, all three pass the source test)

- **US.** Federal Reserve Board, Senior Loan Officer Opinion Survey on Bank Lending Practices
  (SLOOS): the release's own data package `FRB_SLOOS_xml.zip` (public domain, cite the Board).
  Release dates from the Board's dated release pages (`/boarddocs/SnLoanSurvey/<yyyymm>/`, from
  the January 1997 survey; `/data/sloos/...` later).
- **Japan.** Bank of Japan, Senior Loan Officer Opinion Survey on Bank Lending Practices at
  Large Japanese Banks: BOJ Time-Series Data Search API, DB `LA05` (passed the source test in
  `tankan-api-1.md`, #463); release dates from the Bank's release list (every round from the
  April 2000 survey, one date each).
- **Canada.** Bank of Canada, Senior Loan Officer Survey, Valet API group `SLOS` (terms allow
  use with attribution). **No release dates can be read by script**: the Bank's pages answer
  scripts with 403 (tier 2), and its own publication series began only in 2008 (volume 1;
  "Vol. 10.1, 3 April 2017"), so earlier rounds were not public when surveyed. Canada is
  therefore **not in the gate**; its leg is fixed below as a later replication, run only once
  the CoS browser agent has saved the Bank's dated release list.
- **Returns.** Jensen, Kelly and Pedersen global factor data (`snaps.DW3_JKP_PIN`, CC BY-NC
  4.0, open; never committed): country market returns, capped value weights, monthly and daily,
  **excess returns in USD** (over the US T-bill), `location` `usa` and `jpn`, to 2025-12. French
  Mkt-RF (`snaps.FRENCH_PIN`) for one shown US cell. No Yahoo file, no request to any Yahoo
  host, no P8 file, no private source.

## The series (one per country, fixed here, with the reason)

- **US: `SUBLPDCILS_N.Q`**, "Net percentage of domestic banks tightening standards for C&I
  loans to large and middle-market firms" (quarterly, 1990 Q2 .. 2026 Q4, 147 rounds, dated by
  quarter end). Why: this is the standards question the predictability literature uses. Lown and
  Morgan (JMCB 2006) build their credit-standards measure on the C&I standards question for
  large and middle-market firms; Chava, Gallmeyer and Park ("Credit conditions and stock return
  predictability", JME 74, 2015, 117-132) take their `Standards` measure from the same SLOOS C&I
  standards question, from 1990 Q2 `[memory: CGP's exact sub-series (large and middle-market vs
  small firms) not re-read; the paper was not reachable today]`. It is the Board's headline
  standards series and the longest unbroken one. Small firms (`SUBLPDCISS_N.Q`) is a shown cell.
- **Japan: `DLLSLPPB`**, "DI for Credit Standards/Large Firms", 2000 Q2 .. 2026 Q4. Why: the
  survey is "broadly modeled on the similar survey conducted by the Federal Reserve Board" (BoJ
  notice of 21 April 2000), and this is the question that matches the US series in loan type
  (business loans) and borrower size (large firms). I know no paper that tests it on Japanese
  returns `[memory]`; the choice is by match to the US series, not by a fit. **Sign:** the
  Bank's DI is ("eased considerably" + 0.5 "eased somewhat") minus ("tightened considerably" +
  0.5 "tightened somewhat") (BoJ notice of 26 April 2001), so positive means easing; the dose
  is **minus the DI** (net tightening), as the US series. DIs start with the April 2001
  release; the four 2000-01 rounds were published then as answer shares and are a fixed
  function of them, so they count as known at their own release dates. Medium-sized and small
  firms are shown cells.
- **Canada (later leg): `SLOS_BUS_LEND`**, "Overall business lending conditions" balance of
  opinion (average of price and non-price conditions for small business, commercial and
  corporate). Why: the Bank's own headline measure (Faruqui, Gilbert and Kei, Bank of Canada
  Review, Autumn 2008 `[memory]`); positive means tightening `[memory; checked against the
  Bank's text when the dates arrive]`. Non-price (`SLOS_BUS_LEND_NP`) is its shown cell.

## Release dating (as known; the owner's rule for non-price inputs)

- Each round r of country c gets an as-known date `d(c, r)`:
  - **US from the January 1997 survey:** the release date printed on the Board's release page.
    Pages map to a data quarter by the survey month named on the Board's list (January, March
    -> Q1; April, May -> Q2; July, August, September -> Q3; October, November -> Q4). Where a
    quarter has two surveys (special surveys: 1998 Q3, 2001 Q1, 2020 Q3), **the later release
    date** is used (a value can only be known later than this, never earlier).
  - **US 1990 Q2 .. 1996 Q4 (no dated page online):** a conservative rule, the last day of the
    month after the data quarter ends (Q2 -> 31 July). The dry run prints, for the 1997-2025
    rounds, how many dated releases came later than this rule would have put them; if any
    did, the pre-1997 rows leave the gate (the 1997 on cell becomes the US leg) and that is
    reported.
  - **Japan:** the date on the Bank's release list. Rounds map to API quarters in order (April
    2000 = `200002`); the dry run checks that the counts match.
- **Outcome window:** the three calendar months after the month that contains `d(c, r)`.
  Rounds are quarterly, so windows of one country do not overlap except where a late (special)
  date pushes one month into the next window.

## Lead's waiver and the economic channel (F1 waived; F2 kept)

F1 is waived for this information-class lane; the placebo gate and the family bar stay, and
the test counts toward N. Channel by which a public quarterly survey could still predict:

1. **Cash flows, slowly priced (primary; the predicted sign).** Banks tighten when they expect
   borrowers' cash flows to weaken and when their own capital is short; tighter credit then cuts
   investment and earnings over the next quarters (Lown and Morgan 2006; Bassett, Chosak,
   Driscoll and Zakrajsek, JME 2014 `[memory]`). Chava, Gallmeyer and Park (2015) find that
   tighter standards predict **lower** US stock returns at short horizons, in and out of sample,
   through cash-flow news `[memory; a search-result summary of the RePEc abstract, 2026-12-08, agrees]`. A survey released
   once a quarter, about a slow-moving loan book, can diffuse slowly into earnings forecasts
   (Hong and Stein 1999 `[memory]`).
2. **Limits to arbitrage.** Timing a whole national market on a quarterly signal is one
   undiversifiable, career-risky bet (Shleifer and Vishny 1997 `[memory]`).

**The other reading (not this gate):** tighter credit as a bad state with a higher premium
(tightening, then higher returns) is the intermediary / bad-times premium already gated as
W39 and W38 (both dead). This card tests the cash-flow reading only.

**F2 (not waived): passes with controls.** Banks tighten after markets fall and when volatility
is high, and market momentum alone would then give "tightening, then low returns". The
controls take the market's own path out: c12 = sum of the country's monthly excess returns over
the 12 months ending with the release month; rv = ln of the sum of squared daily excess returns
over the three months ending with the release month. Both are known at the release month's end,
before the outcome window starts.

## Predicted sign

- **b < 0**: more net tightening (relative to the country's own spread of the dose), lower
  equity excess return over the next quarter after release.
- For: Chava, Gallmeyer and Park (2015, US 1990-2011, t about 3 by the triage's memory);
  Lown and Morgan (2006) on lending and output. Against: the US 1990-2011 rows are the paper's
  own sample (seen); 2012-2025 is short and calm in the dose until 2020 and 2022-23; Japan
  2000-2025 has long stretches of easy standards with no tightening at all `[memory]`, so its
  dose may carry little variation. Japan's rows in USD carry the yen's moves (noise, not bias).
- Prior: weak to moderate. Power (`ideas-triage-1.md` arithmetic, half the published effect,
  k 1.08): about 10% at the mechanism bar on the US alone, about 24% with two more countries;
  with one more (Japan) about 15-18% `[interpolated, not computed]`. Effective N: quarterly
  and persistent, about 15-25 independent observations per country; the dry run prints
  `gatenull2.n_eff` of each dose on its gate rows.

## Gate `WLS` `lending-standards` (frozen)

- **Rows.** US rounds 1990 Q2 onward, Japan rounds 2000 Q2 onward, each kept if its outcome
  window ends by **2025-10** (train end: decisions to 2025-11-09; no row reaches the held-out
  year). Expected about 141 US and 102 Japanese rows.
- **Dose.** x(c, r) = net tightening of round r (US: the series; Japan: minus the DI), divided by
  its standard deviation over that country's gate rows (a scale only, so the pooled slope is per
  one country-SD). Not demeaned in time: the country intercept takes the level.
- **Outcome.** y(c, r) = sum of the country's JKP monthly excess returns (%) over the three months
  of the outcome window.
- **Model.** Stacked OLS over both countries: y = a_c + b x + g_c c12 + h_c rv + e (country
  intercepts and country control slopes; one common b). **Driscoll-Kraay t** for b: the
  scores are summed within a calendar slot (the calendar quarter of the release; a US and a
  Japanese round of the same quarter share a slot), then Newey-West, Bartlett, 2 lags, over
  slots. This is the "joint" treatment of the cross-country dependence in the t.
- **Placebo 1, joint earlier-dose calendars.** For k = 8, 9, ..., 47 quarters (40): every row
  gets its own country's dose from round r - k (the **same k for both countries**), controls and
  outcomes unchanged; rows with no round r - k drop out of that placebo. Each placebo is fitted
  as the true model and gives a DK t. Rank of the true t among the 41 (most negative = 1).
  Backward shifts only (the dose is older than the outcome in every placebo), so the fed-text-1
  lesson on doses carried to earlier windows does not arise.
- **Placebo 2, joint block bootstrap under b = 0.** Fit the model without x; resample its
  residuals in circular blocks of **4 calendar slots** (both countries' residuals of a slot move
  together, so the cross-country and serial dependence are kept), y* = restricted fit +
  resampled residuals, refit the full model, DK t*. **999 draws, seed 1161.** One-sided p =
  (1 + #{t* <= t}) / 1000.
- **Pass (all).** b < 0; DK t <= -2; calendar rank <= 2 of 41; bootstrap p <= 2/41 (0.049).
- **Rule (b), kill-only (DECISIONS.md 2026-12-08).** The pooled gate is a panel, which the rule
  was not sized on; this card applies it per country, as a stricter kill: if the pooled gate
  passes, `gatenull6.regime_step_check` is run on each country's own rows (dose, outcome,
  release-month dates, `freq` "monthly" grid, horizon 3, `sq_both=True`); **if it returns "(b)
  kills" for either country, the gate fails.** Out-of-scope legs (for instance dose acf1 < 0.9)
  do not act. The dry run prints both countries' lines with `gatenull6.dry_run_line(...,
  step=...)` (the #272 regime line and the pre-window line are descriptive).
- **Family bar.** Kill-only: the smallest calendar rank p is 1/41, far above 0.10 / N, so a pass
  is a **kill-only pass** that needs a replication (below) before anything is counted for it.
- **Dry run** (printed and pushed before the real run): rows per country and per date rule; the
  pre-1997 check above; release lags (days from quarter start) by country, min / median / max;
  dose coverage, SD, acf1, `n_eff`; corr(x, c12), corr(x, rv) per country; corr of the two
  countries' doses on shared slots; both countries' regime / pre-window / rule (b) lines (with
  `sq_both=None`); the BoJ round count against the release list.

## Shown cells (not gating; fixed here)

1. Each country alone (its own OLS, NW 2 lags; its own earlier-dose calendar rank).
2. US from the January 1997 survey only (dated releases only).
3. US 2012 Q1 onward (after Chava, Gallmeyer and Park's sample; the unseen years).
4. No controls (pooled).
5. US leg with French Mkt-RF in place of JKP `usa`.
6. Pooled, without rounds whose outcome window touches 2008-09 .. 2009-06 or 2020-02 .. 2020-06.
7. Other borrower sizes: US small firms; Japan medium-sized and small firms (each pooled with
   the other country's main series).
8. Horizon four quarters (the 12 months after the release month), DK with 4 lags, pooled.

## Replication plan (fixed now; it runs only if the gate passes, and Canada may run as shown)

- **R-leg Canada.** Once the Bank of Canada's dated release list is on disk (CoS browser agent,
  tier 2, named pages only): rounds from the first published round on, the same dose (the
  series above, divided by its SD), outcome (JKP `can`), controls, single-country OLS with NW 2
  lags, and the same calendars (k 8 .. 47). **Pass: b < 0, t <= -2, calendar rank <= 2 of 41.**
  If the US-Japan gate passed, this is its replication; if it failed, Canada is shown only and
  changes nothing.
- **Later rounds.** Every US and Japanese round after 2025-10 adds to a forward cell, read once
  a year; never re-gated.

## Tries

The gate is one row in `research/tries.md` (kind `note`, as W96-W111). The dry run is not a try.
Shown cells are reported in the gate row and the record.

## Guesses (before any number)

- Dose acf1 about 0.8 (US), 0.8-0.9 (Japan); rule (b) out of scope on acf in at least one
  country.
- Pooled t between -2.5 and +0.5; P(pass) about 10%.

## Counting (proposal; the lead decides)

- **Proposed new mechanism:** bank credit supply as a cash-flow signal (Chava, Gallmeyer and Park
  2015). Reviewer options: W39 / W38's credit and bad-times premium (the same input class read as
  a premium, with the opposite sign), or the bank-balance-sheet doses of W99 / W100 (H.8).
- Count carried in (`gate-null.md` on `main` 08e4f545): **141 mechanisms, 30 tested by a
  strategy, none passed; 112 gates, seven kill-only passes, bar 0.10 / 141 = 0.00071.** As
  proposed here: +1 gate, +1 mechanism.
- Do not redo after the fact: no other series, transforms, horizons, controls, return sources or
  country sets once a gate number is seen; shown cells are shown, not gates.

## Amendment (2026-12-08, about 17:50 UTC, before any number; written while coding the reader)

1. **US release date.** The Board's release pages print no "release date" line; each prints
   "Last update: <date>" and the window "responses were due by <date>". The page went public on
   release, so its last update is on or after the release: it is used as `d`, which can only
   date a round too late, never too early. Guard against a page edited long after: if the last
   update is more than 75 days after the responses-due date, or either date is missing, `d` =
   the responses-due date + 60 days (later than every release I know of, 3-5 weeks after the
   due date `[memory]`); if neither is printed, the pre-1997 quarter rule. The dry run prints
   how many rounds each rule dated.
2. **Calendar slot** (for the DK sums and the joint bootstrap) = the round's **data quarter**
   (the US XML quarter; the BoJ API quarter), not the release quarter: each country then has
   exactly one round per slot and the slots are consecutive. A US and a Japanese round of the
   same quarter are surveyed within weeks of each other.
3. **Bootstrap blocks** (4 slots): a target block that holds a Japanese row draws its source
   start from the slots both countries share (2000 Q2 onward, circular there), so both
   countries take residuals from the same source quarters; a block of US-only slots (before
   2000 Q2) draws from the whole US range (circular).

## Review note (after the run; the card above is unchanged)

`WLS` on this card is gate **W115** (number assigned by the lead at review, 2026-12-08).
