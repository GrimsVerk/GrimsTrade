# survey-mfg-1: factory managers' six-months-ahead expectations before the US market's next-month excess return (gate `survey-mfg`)

**In plain words: no. When the Philadelphia Fed's factory managers were more optimistic about
the next six months than usual, the US stock market did not do worse in the following month
(the predicted sign); if anything it did slightly better, and not by more than chance would give.
The gate fails on its sign, its t and both placebo families; the idea is dead for this survey
and this channel.**

Lane `survey-mfg-1` (desktop lead 2, 2026-12-08 evening; inputs-wide-1's find 2). Branch
`survey-mfg-1`, PR #453. Card `research/cards/survey-mfg-1.md` pushed (6d88400) before any
number; code and tests pushed (`research/lib/surveymfg1.py`, `tests/test_surveymfg1.py`); dry run
pushed (d2a34fb, `results/survey-mfg-1-dry.md`) before the one real run
(`results/survey-mfg.md`). Gate id: not given in the brief; the lead assigns the W number.

## Design (as carded)

- **Dose.** The Manufacturing Business Outlook Survey's general activity, **future** (six months
  ahead), diffusion index, **not seasonally adjusted** (`gafdfna`; respondents' shares, never
  revised), minus the mean of the same calendar month in the five previous years (an as-known
  seasonal correction that uses no later data). Picked from the literature: Campbell and Diebold
  (2009, JBES 27(2); Livingston expected business conditions, 1952:1-2003:2) find depressed
  expected business conditions followed by high excess returns, so **predicted b < 0**.
- **As-known date.** Survey month M is released on M's third Thursday (the Philadelphia Fed's
  FAQ; no source found for the release dates before about 2000, so shown cell 4 adds a month).
  The answers are collected inside M, so the outcome (month M+1) cannot leak into the dose in
  any era. Row m reads survey m+1; y = French Mkt-RF of m+2; controls c12, c1, rv; NW 2; 629
  rows 1973-04 .. 2025-08 (surveys 1973-05 .. 2025-09; outcomes to 2025-10).
- **Nulls.** 40 earlier-dose calendars (k = 25 .. 103 odd months; earlier only, because managers'
  answers respond to the market) and 40 surrogates (IAAFT gating: dose acf1 0.907 >= 0.8, end
  gap 1.03 > 1; phase shown). Pass needs b < 0, t <= -2 and rank <= 2 of 41 in both families
  (SQ-both). Kill-only (smallest rank p 1/41).
- **Rule (b).** The gate's outcome is one month, so it is out of (b)'s scope (DECISIONS
  2026-12-08); the check is printed: STEP no (dose break 1981-04, far from 2009), FLAG no
  (Delta_x +0.13 SD, Delta_y +0.18 SD, favours b > 0). The 12-month shown cell is in scope:
  STEP no, FLAG no, (b) does not act.

## Result

| Statistic | Value |
|---|---|
| b | +0.0046 % a month per diffusion point (+0.13 % per SD 27.5) |
| NW t | **+0.67** (predicted <= -2) |
| Rank among 41 earlier-dose calendars (most negative = 1) | 28 (median -0.20, SD 1.08, 5-95% -1.70 .. +1.57) |
| Rank among 41 IAAFT surrogates (gating) | 27 (median -0.32, SD 1.37) |
| Rank among 41 phase surrogates (shown) | 30 (median +0.09, SD 1.17) |
| Verdict | **FAIL** (sign, t and both ranks) |

Dry-run diagnostics: corr(dose, c12) +0.18 (the managers' optimism follows the market's past
year, F2 as expected; controlled), corr(dose, rv) -0.07, corr(dose, c1) +0.05; rho_k -0.16 ..
-0.42 for k 25-55 (the business cycle's half-wave), near 0 beyond; regime lines at 2009-01-01 and
1999-07-01 no flag.

Shown cells (not gating; t): 12-month horizon +0.25; no controls +0.76; outcome one month later
(survey M before M+2, safe under any publication delay) -0.01; 12-month change +1.39 (the
sketch in inputs-wide-1); raw unadjusted level +1.01; adjusted level +0.91; future capital
expenditures -1.11 (Lamont's channel; W101 dead); current general activity -0.88; without the
2008-09 surveys +0.40; without 2020-03 .. 2021-12 +0.45.

**By era:** surveys 1973-05 .. 2003-02 (Campbell-Diebold's years, a different survey) t -0.44;
surveys 2003-03 .. 2025-09 (after their sample) **t +2.86 on the wrong side**. Step 6 of the gate
procedure: a shown cell with |t| near 3 in a design whose placebo SD is 1.1-1.4 is noted only,
and it is the opposite of the carded sign, so it is evidence against the channel in the
out-of-sample years, not a lead. Testing b > 0 on those years now would be a sign chosen after
seeing the data: not done, not proposed.

## Reading

- The Campbell-Diebold counter-cyclical reading does not carry from professional forecasters to
  firms' own monthly expectations: W104 (SPF recession probability, t +0.20) and now this gate
  (t +0.67) both land on the wrong side of zero. wide-62's note ("the professional-survey
  direction looks spent for next-month equity timing") extends to the factory survey.
- Power: 629 rows of a persistent dose (acf1 0.91), about 50-120 effective months by
  inputs-wide-1's estimate; no power run was carded. The true t is on the other side of zero,
  so power is not what decides this verdict.

## Counting (proposal; the lead decides)

- **Proposed under W36's mechanism** (counter-cyclical / output-gap premium; W104 was counted
  there): +1 gate, no mechanism. On `main` e1ba0e5 (after R111): 141 mechanisms, 30 tested by a
  strategy, none passed; 112 gates. **As proposed: 141 mechanisms, 113 gates, seven kill-only
  passes (W32, W36, W45, W53, W73, W99, W111), all seven killed by their replications; family bar
  p < 0.10 / 141 = 0.00071.** The register counts only `variant` and `baseline` rows, so the
  gate's `note` row leaves N for a new pick unchanged (1,448).

## Data, requests, limits

- Inputs: inputs-wide-1's cached survey file (`<cache root>/inputs-wide-1/2026-12-08/philly-mbos/
  bos_history.csv`, sha256 `3bdc12e5...7305`, not re-fetched; Federal Reserve Bank of
  Philadelphia, "informational, educational, and research purposes only"; never committed, no row
  printed here) and the cached French factors (`snaps.FRENCH_PIN`). Downloads 0 bytes; no
  network for data (two web searches and no fetch for the literature and the release schedule);
  no Yahoo request; no P8 file.
- Limits: release dates before about 2000 are not documented (cell 4 covers a delay of up to a
  month); the survey covers one Federal Reserve district's manufacturers; Campbell and Diebold
  read from the abstract only (full text not read).
- Tries: one `note` row in `tries.md` (2026-12-08 16:53). Gate-null: one appended section.

## Follow-ups

- None on this survey or this channel (do not redo with other series, transforms, norms, lags or
  horizons). The EC industry survey replication (inputs-wide-1 find 3) was conditional on a pass:
  not needed.
