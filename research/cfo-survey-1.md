# cfo-survey-1: the CFO Survey's expected S&P 500 return before the next year's US excess return (gate W112 `cfo-survey`): F2 can be met, the gate fails

**Verdict: FAIL.** The CFOs' expected return points the published way after Greenwood and
Shleifer's sample (b < 0, NW t -3.21, first of 41 earlier-dose calendars), but it ranks only
4th of 41 phase surrogates, and that family gates (rank 2 or better needed). Dead by the card's
rule. It was kill-only anyway: about 13 effective years, smallest rank p 1/41 against a bar of
0.00071.

Gate id **W112** (assigned by the lead at review; the card, pushed before the id was given,
calls it `cfo-survey`). Lane `cfo-survey-1` (desktop lead 2, 2026-12-08 evening; inputs-wide-1's find 5). Branch
`cfo-survey-1` from `main` e1ba0e5, PR #462. Research only: no strategy, nothing in any book.

- Card [`cards/cfo-survey-1.md`](cards/cfo-survey-1.md), pushed 32a19ef before any number.
- Code: `research/lib/cfosurvey1_fetch.py` (archive fetch), `research/lib/cfosurvey1_dates.py`
  (date parsers), `research/lib/cfosurvey1.py` (gate; newsunc1's machinery imported
  unchanged). Pushed d25102a before the dry run. Offline tests `tests/test_cfosurvey1.py` (7).
- Dry run [`results/cfo-survey-1-dry.md`](results/cfo-survey-1-dry.md), pushed 4b73826 before
  the real run. Output [`results/cfo-survey.md`](results/cfo-survey.md). One dry run, one real
  run, no code change between them.

## Part 1. The F2 problem (answered before the card's gate)

**What F2 needs.** wide-11: the dose must not be a function of the asset's own prices; a dose
whose maker reacts to price passes only **with controls** fixed beforehand for the asset's
past returns at the horizons of the reaction. For a survey of expected returns that means
(1) the claim is about the part of the expectation the market's own past does not explain,
and (2) each wave's dates are known, so that the controls end where the answers were given and
the outcome starts after they were public. wide-50 also asked about a stale printed base level
(Livingston).

**Answers.**

1. **Expectations do follow past returns, measurably.** Each wave's expectation (design
   demeaned) on the market's excess return over the 12 months before the month it closed:
   slope +0.03 points of expected return per point of past return, NW(4) t +2.77, corr +0.37
   (93 waves). On gate rows corr(X, c12) is +0.60. The gate controls c12, c1 and rv, so F2 is
   met **with controls**, not outright (the card's own caveat: if the lead reads the
   extrapolation story itself as "the dose follows prices", a pass would have meant "the
   residual of a price-following dose").
2. **Dates before 2020 can be established from the survey's own documents, at monthly
   resolution.** Of 97 waves with a value: **65 dated by a release document** (40 Duke press
   releases 2004-2014 printing the release day and usually the close day; 25 Richmond Fed
   releases 2020-2026 matched to the workbook's close days); **23 dated by the archive page's
   release month** (2004Q1, 2014Q1, 2014Q3-2019Q4: no dated release; known at the end of the
   month after the page month, one month more than the dated waves ever needed); **9 by a
   fallback** (2001Q4-2003Q4, before the archive: end of the month after the quarter; these
   feed only placebos and shown cells). Checks on the 40 dated Duke waves: every release is on
   or before the end of its page month; all 35 close days found fall in the workbook quarter
   the page maps to. Close to release: 2 to 20 days, median 6 (60 waves). One header misprints
   its year (March 2008 reads 2007; the page year is used). The January 2004 page is a special
   one-topic survey and is skipped.
3. **No stale base level.** The questionnaire asks for a return in percent; the only number it
   prints is the 10-year Treasury yield on a stated day one to three weeks before the release
   (e.g. "On November 29, 2004 the annual yield on 10-yr treasury bonds was 4.3%"; "On
   August 19, 2014 ... 2.5%"). Nothing in the answer is the market's move since a printed index
   level.

**Hosts and terms.** `cfosurvey.fuqua.duke.edu`: robots.txt answers 404 (no file); no terms or
use notice found on the host or by a web search for Fuqua website terms; public press material.
Richmond Fed: robots as read by inputs-wide-1 (`/research/` allowed; the archive page fetched is
under it, no query string); terms as quoted by inputs-wide-1: the Bank "hereby grants permission
to reproduce written materials in which the Federal Reserve Bank of Richmond owns the copyright
... provided however, that reproduction is not for the purpose of private and/or commercial gain
and ... appropriately credited" (https://www.richmondfed.org/terms_and_conditions). This use is
non-commercial research; no survey row is reproduced. Data credited here: The CFO Survey, Duke University's
Fuqua School of Business and the Federal Reserve Banks of Richmond and Atlanta; historical data
from the Duke CFO Global Business Outlook. No raw file committed.

## Gate W112 `cfo-survey` (the card's design, frozen)

X(m) = the mean one-year expected S&P 500 return of the latest wave public by the end of month
m+1, minus its own design's mean (Duke 2001Q4-2019Q4; new survey from 2020Q3). Outcome French
Mkt-RF over m+2 .. m+13; controls c12, c1, rv; NW 12. Gate rows 2012-02 .. 2024-08 (waves closed
from 2012, after Greenwood and Shleifer's CFO sample, Oct 2000 to Dec 2011): 151 rows, about
51 waves, about 13 non-overlapping years.

**Dry run.** Dose 2001-12 .. 2024-08 (273 months, no gap; the 2019Q4 wave carried to the
2020Q3 release). SD 1.37 points (gate rows 1.20). Lag-1 acf 0.864, end gap 0.14: phase
surrogates, gating. All 151 rows have all 40 shifted doses. corr(X, c12) +0.60, corr(X, rv)
-0.29, corr(X, c1) -0.03. rho_k swings between -0.31 and +0.33 over k 25..103 (a dose with a
cycle of about five years). Regime lines: cut 2018-07 no flag; cut 2020-07 (design change) no
flag. Smoothing screen: class "stale" (zero share 0.68), as expected for a quarterly step
carried monthly. Rule (b): **out of scope** on the gate (no row before 2009; acf1 0.871 < 0.9).

| Cell (% over twelve months per point of X unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** (2012-02 .. 2024-08) | -3.879 | **-3.21** | 151 |
| rank among 41 earlier-dose calendars (most negative = 1) | | **1** | |
| rank among 41 phase surrogates (**gating**) | | **4** | |
| rank among 41 IAAFT surrogates (shown) | | 1 | |
| 1. All rows 2001-12 .. 2024-08 | -2.172 | -1.51 | 273 |
| 2. Rows before the gate (waves to 2011: Greenwood-Shleifer's years) | +1.985 | +0.73 | 122 |
| 3. No controls (the raw Greenwood-Shleifer regression) | -4.141 | -2.76 | 151 |
| 4. c24 added (the year before c12's window) | -2.578 | -2.95 | 151 |
| 5. Horizon 3 months, NW 3 | +0.160 | +0.20 | 151 |
| 6. Raw level (no design demeaning) | -2.796 | -2.26 | 151 |
| 7. Ten-year expectation (design-demeaned) | -11.283 | -2.53 | 151 |
| 8. Without rows 2020-01 .. 2021-12 | -2.831 | -2.77 | 127 |
| 9a. Duke waves of the gate (rows 2012-02 .. 2020-08) | -4.160 | -3.24 | 103 |
| 9b. New survey (rows 2020-09 .. 2024-08) | -5.672 | -2.73 | 48 |
| 10. Every wave one month staler | -4.589 | -3.36 | 151 |

Nulls: earlier-dose t's median +0.09, **SD 2.05**, 5-95% -2.53 .. +3.32 (from +3.69 at k 79 to
-2.72 at k 49); phase SD 2.09, median -0.28; IAAFT SD 1.78. Cell 1's rule (b) line
(descriptive): STEP yes (dose break 2007-09), FLAG yes on the predicted side; out of scope
(acf1 0.860).

**Reading.**

- **The NW t is not the evidence; the nulls are.** With about 13 independent years and a dose
  that cycles, a t of -3 is ordinary: the shifted calendars' t's have an SD of 2.05 and the
  phase surrogates' 2.09, so the true t sits 1.4 (phase) to 1.6 (shifted) null SDs from their medians. Three of 40
  phase surrogates are more negative.
- **Greenwood and Shleifer's own years point the other way** (cell 2, t +0.73), and all years
  together give t -1.51 (cell 1). The negative relation lives in 2012-2024 only, a span in which
  the dose fell after 2008 while returns rose (cell 1's FLAG, on the easy side for b < 0).
- **No short-horizon trace** (cell 5, t +0.20 at three months): the 12-month b is not built up
  month by month the way a slow reversal would be.
- Robust inside the gate span: the controls hardly matter (cell 3), c24 (cell 4), the raw level
  (cell 6), the ten-year answer (cell 7), dropping 2020-21 (cell 8), both designs (cell 9), a
  month's extra staleness (cell 10) all keep t between -2.3 and -3.4. That is one sample's
  shape, not independent confirmation.
- Prior check: the card guessed t between -2 and +1, P(pass) 4%; the t came out more negative
  than guessed, the verdict as guessed.

## Counting (proposal; the lead decides)

- **Proposed: +1 gate, +1 mechanism** (survey sentiment of expected stock returns predicting
  reversal: no gate has tested this class; inputs-map-1 listed it "never tested"). Reviewer
  option: under W45's or W34's appetite premium (then +1 gate, no mechanism).
- Count carried in (`gate-null.md` on `main` e1ba0e5): 141 mechanisms, 30 tested by a strategy,
  none passed; 112 gates, seven kill-only passes, all seven killed; bar 0.10 / 141 = 0.00071.
  As proposed: 142 mechanisms, 113 gates, no new kill-only pass, bar 0.10 / 142 = 0.00070.
- One `note` row in `research/tries.md`.

### Lead's calls (Desktop lead 2026-12-07, at review of #462; reversible by the owner)

- Gate id **W112**.
- **New mechanism, "survey return expectations"** (W34's panic words and W45's arms fear are
  different mechanisms): +1 gate, +1 mechanism. Against main's R111 count (141 mechanisms, 112
  gates, bar 0.10 / 141 = 0.00071) that gives 142 mechanisms, 113 gates, bar 0.10 / 142 =
  0.00070, if nothing else merges first. No count section is appended to `gate-null.md` here:
  several gate PRs merge at the same time, so a summary lane recounts and appends one section.
- **F2 "with controls" is accepted** for this gate (c12, c1, rv fixed on the card).
- Review re-ran the gate offline from the cache: identical output (t -3.21, shifted rank 1/41,
  phase rank 4/41: FAIL).

## Tests

`tests/test_cfosurvey1.py` (7, offline): both press-release header styles, close days with the
year from the release (and the December-before-January wrap), the questionnaire's yield-quote
day, quarter and fallback days, release-page document order (US first; a file named "Duke..."
is not mistaken for a UK release, a bug caught by the test), the Richmond archive parser and
matching, page-month to quarter mapping and the year-misprint fix. Lane checks: ruff, ruff
format, mypy (repo-wide), `tests/test_cfosurvey1.py` and `tests/test_no_downloaded_data.py`.

## Requests made

`cfosurvey.fuqua.duke.edu`: robots.txt (404), 66 release pages, their US and foreign press
releases and the early questionnaires; one 2014 key-numbers PDF and 2014Q3 questionnaire pages
by hand while checking where the dates are; a second pass for the 2014-2020 questionnaire page
chains (cross-check of fielding months; partial: later questionnaires are laid out
differently and only the 2014 waves gave a dated yield quote: 2014Q1 Feb 17, 2014Q3 Aug 19,
2014Q4 Nov 17, each inside its page's quarter and before its page month ended). Generic User-Agent, at
least 2.5 s apart. `www.richmondfed.org`: the CFO Survey archive page, once. About 11 MB under
`<cache>/cfo-survey-1/2026-12-08/` with `manifest.jsonl` (sha256; the hand-fetched 2014 files and
the robots answer were added to it afterwards, marked). No Yahoo, P8 or P10 request; no account.

## Follow-ups

- DEEPER (optional, no re-gating): exact release days for 2014Q3-2019Q4 from Duke's dated
  news pages (robots and terms of that host first) to replace the page-month rule; a dating
  audit only.
- None for the idea: FAIL by the card's rule; no replication is due.
