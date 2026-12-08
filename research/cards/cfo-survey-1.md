# cfo-survey-1 card: do chief financial officers' expected S&P 500 returns, as made public, forecast the US market's next-year excess return with the sign Greenwood and Shleifer found (high expectations, low returns)? First the F2 question; then gate `cfo-survey`, fixed here

Lane `cfo-survey-1` (desktop lead 2, 2026-12-08 evening; inputs-wide-1's find 5). Written
2026-12-08 (UTC), **before any survey value was printed into this lane's work beyond the
workbook's header rows, and before any dose-outcome number was computed** (see "What was
read"). Gate id: **not given in the brief**; the record calls the gate `cfo-survey` until the
lead assigns a W number. No replication leg is carded (US only; see Follow-ups).

## Part 1. The F2 problem, answered first

**What F2 asks** (wide-11, not waived for information-class lanes, DECISIONS 2026-12-08): the
dose must not be a function of the asset's own recent prices. A dose whose maker is known to
react to price **passes with controls** only if the rule fixes, before any number, controls
for the asset's own past returns at the horizons the reaction is known at, so that the dose
counts as its part not explained by them. It **fails** if the dose is a transform of the price
or if the story is that the dose follows prices. inputs-wide-1 and inputs-map-1 carried two
problems over from wide-50's Livingston reading:

1. **Expectations follow past returns** (Greenwood and Shleifer 2014: survey expectations are
   extrapolative, correlated with past returns and the price level). Answer: the claim tested
   here is about the **part of CFO optimism not explained by the market's own path**, and the
   rule controls for it: c12 (Mkt-RF summed over the 12 months to entry), c1 (the entry month)
   and rv (realised variance), the controls wide-28's frame and every monthly gate since W96
   use, so the dose counts net of the market's past year. Greenwood and Shleifer's extrapolation
   evidence is at the 12-month horizon `[memory]`; a shown cell adds the year before that (c24).
   The dry run prints the size of the feedback (each wave's expectation on the market's
   12 months before it closed). F2 is therefore met **with controls** (wide-11's 1-point cost),
   not outright; if the lead reads Greenwood-Shleifer's story itself as "the dose follows
   prices", the honest label of a pass would be "the residual of a price-following dose", and
   the gate should be read that way.
2. **Dates: when were the answers given and when were they public?** Controls and the outcome
   window can only be placed if each wave's dates are known. The workbook gives open and close
   dates only from 2020. Answer: **yes, from the survey's own primary documents, at the
   monthly resolution the gate needs**, as follows (cached by `research/lib/cfosurvey1_fetch.py`,
   parsed by `research/lib/cfosurvey1_dates.py`, dates only, no survey value):
   - **Host checks.** `cfosurvey.fuqua.duke.edu` (the Duke survey's own archive, "View data for
     any Quarter back to 2004"): robots.txt answers 404 (no file, so no restriction); no terms
     or use notice on the host or linked from it; a web search found no Fuqua website terms
     page. The pages are public press material. Requests: generic User-Agent, at least 2.5 s
     apart; 66 release pages plus their press releases and questionnaires, about 11 MB, sha256
     manifest under `<cache>/cfo-survey-1/2026-12-08/`. The Richmond Fed archive page (robots
     as read by inputs-wide-1: `/research/` is not disallowed; terms quoted there) was read once.
   - **2004-2014 (Duke):** each wave's US press release prints its release day in the header
     ("FOR IMMEDIATE RELEASE: Thursday, Dec. 9, 2004"; "HOLD FOR RELEASE: 4:45 p.m. EDT ...")
     and usually the day the survey closed ("The December survey was concluded Dec. 5").
     **40 Duke waves are dated this way**; close to release 2-20 days (median 6, all waves
     with both, both eras). Each archive page is labelled with its release month; on all 40
     dated waves the release falls on or before the end of the page month, and every close
     day found (35 waves) lies in the workbook quarter the page maps to (the page month's quarter; an April
     page is Q1). One header misprints the year (March 2008's reads 2007; read with the page's
     year). The January 2004 page is a special one-topic survey, not a quarterly wave.
   - **2014Q3-2019Q4 (Duke, 21 waves) and 2004Q1, 2014Q1:** the archive pages carry no dated
     press release, only the release month in the page name (and the questionnaire, whose
     yield question is dated, e.g. "On August 19, 2014 the annual yield on 10-yr treasury bonds
     was 2.5%", which places the fielding). Rule: such a wave is known **at the end of the
     month after its page month** (one month later than the 40 dated waves show is needed).
   - **2020Q3 on (new survey, 25 waves):** close day from the workbook's `CFO_survey_dates`
     sheet, release day from the Richmond Fed's archive page (each release links a dated
     `yyyymmdd_data_and_results` page); known on the first release on or after the close.
   - **2001Q4-2003Q4 (9 waves, before the archive):** no dated document. Fallback: known at the
     end of the month after the wave's quarter. These waves feed only the earlier-dose
     placebos and shown cells, never a gating row.
   - **Stale base level (wide-50's second Livingston point) does not arise.** The CFO question
     asks for a return in percent ("During the next year, I expect the S&P 500 return will be:
     ... Best Guess: I expect the return to be: %"); the only number printed on the
     questionnaire is the 10-year Treasury yield on a stated day one to three weeks before the
     release, not an index level, so no part of the answer is the market's own move since a
     printed base.

**Verdict on F2: can be met** (with controls; dates from primary documents, conservative where
only the month is known). So the card goes on.

## What was read before this card

- **The CFO Survey current and historical data** (Duke University and the Federal Reserve
  Banks of Richmond and Atlanta), `current_historical_cfo_data.xlsx`, cached by inputs-wide-1
  (`<cache>/inputs-wide-1/2026-12-08/richmond-cfo/`, 188,861 bytes, sha256 `1b4e215c...6bca`).
  Terms (Richmond Fed, quoted by inputs-wide-1): reproduction allowed when not for private or
  commercial gain and credited. The file is never committed; no row is printed into a record.
  Read: sheet names, header rows and the first data rows of each sheet (this printed the
  first four new-survey rows of `CFO_SP500`, 2020Q3-2021Q2, on screen; no statistic), the
  dictionaries, and coverage counts: `through_Q1_2020` (Duke) has `sp_1_exp` and `sp_10_exp`
  ("expected S&P return over the next year / next 10 years", means) for **72 quarters
  2001Q4-2019Q4** (2019Q1 and 2020Q1 without them); `CFO_SP500` (new survey) has
  `sp_12moexp_2` and `sp_10yrexp_2` ("expectation for S&P return over the next 12 months /
  10 years", means) from **2020Q3**, 25 waves to 2026Q3; `CFO_survey_dates` open and close
  dates from 2020.
- The survey's archive and the Richmond Fed archive page (Part 1), dates only.
- **French factors** monthly and daily (`snaps.FRENCH_PIN`), as W111 and survey-mfg-1. No
  Yahoo file, no request to any Yahoo host. No P8 file.
- Records read: `inputs-wide-1.md` (find 5), `inputs-map-1.md` (class 8, sketch 3),
  `wide-50.md` (M8, the Livingston F2 points), `wide-11.md` (F1/F2), the survey-mfg-1 card on
  its branch (the sibling design copied here), `money-growth-1` card, `protocol.md` (rule (b),
  the lesson note on backward shifts), DECISIONS 2026-12-08.

**Seen before (the honest list).** Greenwood and Shleifer (2014) report, for six surveys
including this one (their CFO sample Oct 2000 to Dec 2011, via their internet appendix read
through a web search on 2026-12-08), that expectations correlate positively with past returns
and negatively with model-based expected returns, and that high expectations precede low
returns, significantly for some surveys `[memory]`. I know in broad strokes that US stocks did
well in 2012-2021 and 2023-2024 and fell in 2022 `[memory]`. No gate, try or record in
`research/` uses this survey (grep for `cfo`, `Graham-Harvey`, `sp_1_exp`: inputs-wide-1
only). W104 (SPF output-fall probability, a professional survey; dead) and survey-mfg (factory
managers' expected activity, pending) are other surveys of other quantities.

## Literature and the predicted sign

- Greenwood and Shleifer (2014), "Expectations of Returns and Expected Returns", *Review of
  Financial Studies* 27(3), 714-746: survey expected returns are extrapolative and **negatively**
  related to subsequent returns `[memory, not re-read]`.
- Graham and Harvey's own reports on this survey: CFOs' one-year forecasts have almost no
  relation to realised returns and are miscalibrated (Ben-David, Graham and Harvey, QJE 2013)
  `[memory]`: a reason to expect a weak result.
- Against a negative sign: expected-return surveys of informed agents could carry the rational
  premium (a positive sign); Adam and Nagel's review of survey expectations finds the
  negative relation fragile outside a few samples `[memory]`.
- **Predicted sign fixed: b < 0.** CFOs' mean one-year expected S&P 500 return higher than its
  design mean, lower US excess return over the next twelve months, beyond what the market's own
  past year explains.

## Channel (F1 as for information-class lanes; F2 above)

The lead's F1 waiver covers information-class lanes from inputs-map-1 (this is its sketch 3,
`return-expectations`, on a different survey). Channel: **sentiment that moves prices away from
value and reverts slowly** (Greenwood and Shleifer; the extrapolation models of Barberis,
Greenwood, Jin and Shleifer 2015 `[memory]`), with **limits to arbitrage** in timing the whole
market on a quarterly survey (Shleifer and Vishny 1997 `[memory]`). Corporate managers are also
actors on this channel (equity issuance and buybacks follow their view of valuation; Baker and
Wurgler 2000 `[memory]`).

## Gate `cfo-survey` (frozen)

- **Waves.** e(s) = the mean one-year expected S&P 500 return of wave s: `sp_1_exp` (Duke,
  2001Q4-2019Q4), `sp_12moexp_2` (new survey, 2020Q3 on). Each wave carries its as-known day
  from Part 1.
- **Design demeaning.** The two designs differ (panel, wording "best guess" against
  "expectation", sample frame). The dose is e(s) minus the mean of e over its own design's
  waves known by the end of the last row's entry month (2024-09). This equals a design dummy
  in the true fit; it uses the later waves' level, a per-design constant, as a dummy would.
  The raw level is a shown cell.
- **Row dose.** wide-28's monthly frame: row m enters at the end of month m+1. **X(m) = the
  demeaned e of the latest wave whose as-known day is on or before the last day of month
  m+1.** X is a step series that changes about once a quarter; it carries the last Duke wave
  (2019Q4) through the 2020Q1-Q2 gap until the 2020Q3 wave is released (2020-10-07).
- **Outcome and controls.** y(m) = French Mkt-RF (%) summed over months m+2 .. m+13 (h = 12,
  the question's own horizon, Greenwood and Shleifer's). Controls c12 (Mkt-RF over m-10 ..
  m+1), c1 (m+1), rv (ln summed squared daily Mkt-RF over m-1 .. m+1); constant. NW t, 12 lags.
- **Rows (gating).** From the first row whose wave **closed in 2012 or later** (after
  Greenwood and Shleifer's sample; expected 2012-02, reading the 2012Q1 wave released
  2012-03-07) to **2024-08** (outcome to 2025-10; French data read to 2025-10; train only).
  About 151 monthly rows, **about 51 waves and about 12.6 non-overlapping years: the effective
  N is about 13, not 151**. Seed **1201**.
- **Placebos** (gate-null steps 1-5). (1) Earlier-dose calendars X(m - k), **k = 25, 27, ...,
  103 months (40, odd)**, controls at m; **only earlier doses**: the CFOs' answers respond to the
  market (the lesson note of 2026-12-08: backward shifts are not a null for such a dose). Every
  gate row has all 40 shifted doses (the dose starts 2001-12; the first gate row minus 103 is
  2003-07). (2) 40 surrogates (`gatenull2.surrogate_doses`) of X on its full monthly series
  (2001-12 .. 2024-08), IAAFT if |end - start| / SD > 1, else phase; **gating if the dry run's
  lag-1 acf of X >= 0.8**; the other family shown.
- **Pass (all; SQ-both).** b < 0; NW t <= -2; rank of t <= 2 of 41 earlier-dose calendars
  (most negative = 1); rank <= 2 of 41 surrogates when gating. **Kill-only**: the smallest rank
  p (1/41 = 0.024) is far above the family bar 0.10 / 141 = 0.00071 and the register's pick bar
  (N 1,448, N_eff 656, z 4.78); a pass says "not dead yet", nothing changes in any book. Single
  series: #284's S-null kill does not apply.
- **Rule (b) (regime-step kill, DECISIONS 2026-12-08).** The gate has monthly rows and a
  12-month outcome (the sized class), but **every gate row is after 2009-01-01**, so (b)'s
  scope condition "at least 24 rows each side of 2009-01-01" fails and **(b) is out of scope by
  its letter**; the verdict is SQ-both. The dry run still prints
  `gatenull6.regime_step_check(X, y, rows, -1, "monthly", 12)` on the gate rows (expected: out
  of scope, 0 rows before) and on the all-rows shown cell 1 (2001-12 .. 2024-08, in scope if
  its dose acf1 >= 0.9), descriptive: it cannot touch the verdict. #272's regime line is
  printed with cuts 2018-07-01 (mid gate sample) and 2020-07-01 (the design change), since
  2009 has no gate rows before it.
- **Kill-only verdict rule.** FAIL (any condition missed) kills the idea for this survey; PASS
  (kill-only) needs a replication carded before any number (another survey of expected stock
  returns with dated releases outside these years) before anything else.
- **Dry run** (printed and pushed before the real run): the dates block (counts by dating
  rule, close-to-release days, checks), the F2 feedback line, X's coverage, SD, acf1, end gap,
  family and gating, rows with all 40 shifted doses, rho_k for every k, corr(X, c12), corr(X,
  rv), corr(X, c1); regime lines; `regime_step_check` (gate and cell 1); smoothing screen.

## Shown cells (not gating; fixed here)

1. All rows 2001-12 .. 2024-08 (includes Greenwood and Shleifer's years), with the rule (b)
   line (descriptive).
2. Rows before the gate (waves to 2011: their years, seen).
3. No controls (the raw Greenwood-Shleifer regression; the F2 contrast).
4. c24 added (Mkt-RF over m-22 .. m-11, the year before c12's window: longer extrapolation).
5. Horizon 3 months (Mkt-RF m+2 .. m+4), NW 3.
6. Raw level (no design demeaning).
7. Ten-year expectation (`sp_10_exp` / `sp_10yrexp_2`), design-demeaned.
8. Without rows 2020-01 .. 2021-12.
9. By design: Duke-wave rows of the gate and new-survey rows (each tiny; descriptive).
10. Every wave's as-known day moved to the end of the following month (timing robustness).

## Tries

The gate is one row in `research/tries.md` (kind `note`, as W103-W111; eleven cells, no
vertical bar inside a cell). The dry run is not a try. Shown cells are reported in the gate row
and the results file.

## Guesses (before any number)

- acf1 of X about 0.9 (a quarterly step); end gap below 1, so phase surrogates; gating.
- F2 feedback: e on the past-12-month market return positive, t above +3.
- Gate t between -2 and +1; P(pass) 4% (about 13 effective years, a published sign, a
  survey Ben-David, Graham and Harvey found nearly uninformative).

## Counting (proposal; the lead decides)

- **Proposed new mechanism**: survey sentiment (extrapolative expected returns) predicting
  reversal, a channel no gate has tested (inputs-map-1: "survey expectations of stock returns:
  never tested"). Reviewer option: under W45's or W34's appetite / fear premium (wide-50's
  remark that a "low-premium state" reading is the appetite premium in other words).
- Count carried in (`gate-null.md` on `main` e1ba0e5, after R111): **141 mechanisms, 30 tested
  by a strategy, none passed; 112 gates, seven kill-only passes (W32, W36, W45, W53, W73, W99,
  W111), all seven killed by their replications; bar 0.10 / 141 = 0.00071.** As proposed: +1
  gate (113), +1 mechanism (142), bar 0.10 / 142 = 0.00070.
- Do not redo after the fact: no other survey columns, transforms, horizons, row spans or
  dating rules once the gate number is seen; shown cells are shown, not gates.

## Follow-ups (not part of this test)

- Exact release days for 2014Q3-2019Q4 (Duke's news office or the Fuqua news pages printed a
  dated release per wave `[memory]`; robots and terms of those hosts first) would replace the
  page-month rule; no re-gating, a dating audit only.
- Replication only after a pass: AAII (scripts refused, info-1) or Livingston (F2 and base
  problems, dropped) are not available; a non-US survey of expected returns would be needed.
