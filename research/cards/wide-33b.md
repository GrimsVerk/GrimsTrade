# wide-33 card B: `settlement-fails`, do long Treasuries earn less after a spike in dealers' fails to deliver?

Lane wide-33, written 2026-12-02 (about 17:10 UTC), **before any return was read and before any
dose was computed for this rule** (card pushed first; the commit time is in git). Field:
securities settlement logistics (fails as backorders). Gates wide-15's parked X11
`settlement-fails` (scored 5, parked because the fails files have several formats). Gate
**W58**, replication **R58** fixed below. Card A (`cards/wide-33.md`) is W57.

## What was seen before this card (disclosed)

- `markets.newyorkfed.org/robots.txt`: 404 (no rules); `www.newyorkfed.org/robots.txt`: only
  three unrelated paths disallowed.
- NY Fed Markets API, primary-dealer statistics: the series list (`/api/pd/list/timeseries.json`,
  current form only), the series breaks (`/api/pd/list/seriesbreaks.json`: 1998-01-28,
  2001-07-01, 2013-04-01, 2015-01-01, 2022-01-05, 2024-07-03) and the whole history as one CSV
  (`/api/pd/get/all/timeseries.csv`, 27 MB, 768,051 rows, as-of dates 1998-01-28 .. 2026-11-18),
  cached under `wide-33/nyfed/`. Seen: key names and their first and last dates and row counts;
  the Treasury fails-to-deliver key `PDFASUFDA` runs weekly without a gap from 1998-01-28 to
  2013-03-27 (792 weeks) and `PDFTD-USTET` (Treasuries excluding TIPS) from 2013-04-03; the
  eight Treasury and agency fails values of one week (2005-01-05) were printed to tell the "A"
  and "C" key variants apart (Treasury fails to deliver: A 338,285, C 230,785, USD m). The "C"
  variants start only 2001-07, so the card uses "A". No dose or statistic was computed.
- Search results (2026-12-02): the NY Fed has collected these fails since July 1990 but **first
  released them to the public on 2004-03-25**, with history to mid-March 2004 (Fleming and
  Garbade, NY Fed Current Issues 11-9, 2005 `[memory of the search snippet]`). The 1990-1997
  weekly file was not found at a script-readable address.
- TLT, IEF daily closes and P8 `H.15 RIFLGFCY10_N.B` (research cache): read by many lanes, never against a
  fails dose.

## Hypothesis

Dealers fail to deliver Treasuries when the securities are scarce: when collateral is in short
supply (and repo specialness is high, or rates are near zero so failing is cheap), fails pile
up. Scarce safe collateral carries a convenience premium: Treasuries trade rich (Duffie, JF
1996, special repo rates; Krishnamurthy and Vissing-Jorgensen, JPE 2012, the convenience yield
of Treasuries `[memory]`). Rich bonds earn less afterwards as the scarcity passes. **TLT's
return over the four weeks after a week's fails are public is lower, the further that week's
fails sit above their own past year: b < 0.**

Filters (wide-11): F1 passes as a premium (b): the fails are published, but they measure a
state (scarcity), not a scheduled flow. F2 passes only with controls: fails surge in flights to
quality, when TLT has just rallied; the gate carries TLT's past 4-, 13-, 26- and 52-week returns,
and the shifted placebo calendars use earlier doses only. Literature: fails studies (Fleming and
Garbade 2002-2005) end about 2004 `[memory]`; nobody is known to have timed bond returns on
fails `[memory]`.

## Data (keyless) and dating

- Fails: F(w) = cumulative fails to deliver in US Treasury securities by the primary dealers in
  the week ending Wednesday w, USD m: key `PDFASUFDA` for w <= 2013-03-27, `PDFTD-USTET` (Treasuries
  excluding TIPS) from 2013-04-03 (the NY Fed's own cut between report forms).
- **Series segments.** The six NY Fed series breaks above start new segments (definitions and
  reporting panels changed); a dose never mixes weeks of two segments.
- **Public date.** The NY Fed releases week w's statistics on the Thursday after the next
  (w + 8 days, 4:15 pm `[memory]`). Entry is at the close of the first bar dated **w + 9 days or
  later** (the Friday). **Nothing before 2004-03-25 was public**: gate weeks start at
  w = 2004-03-17 (the last week in the first public release).
- Returns: TLT daily closes from the research cache (`harness.load_history("train")`, as W23),
  last bar 2025-11-10.

## Rule (frozen)

- **Dose.** x(w) = ln F(w) minus the mean of ln F(w') over the weeks w' = w - 52 .. w - 1 that are
  in the same segment as w; defined when at least 26 such weeks exist and every F > 0.
- **Outcome.** y(w) = ln(close at the first bar >= w + 37 days / close at the first bar >= w + 9
  days) (four weeks); NaN if the exit bar is later than w + 44 days or after 2025-11-10.
- **Controls.** TLT's log return over the 28, 91, 182 and 364 days to the last bar <= w + 8
  (`wide11_events.past_return`), constant.
- **Rows.** Wednesdays w = **2004-03-17 .. 2025-10-01** with x, y and the controls defined.
- **Statistic.** OLS of 100 y on x, the four controls and a constant; t of b with Newey-West
  (Bartlett) 4 lags over weeks (`wide11_events.ols_dk` with one row per week). b in % over four
  weeks per unit of x (log points of fails above the past year).
- **Predicted sign: b < 0.** Ranks on -t.

## Placebo nulls

- **Shifted family, earlier only (fails respond to prices): x_k(w) = x(w - 7k days), k = 27, 29,
  ..., 105 weeks** (40, odd, so never a whole number of years: 52 and 104 are left out), same
  rows and controls. Pre-2004 doses may serve as placebo doses (a placebo needs no public date).
- **Surrogate family: 40 IAAFT surrogates** (`gatenull2.iaaft_surrogates`, seed 5858) of the
  dose's defined values in time order (the gaps at segment starts are skipped, values mapped
  back to their weeks). IAAFT, not phase: a spike dose is skewed. **The family gates if the dry
  run's lag-1 acf of x is 0.8 or more** (gate-null-2's "both" rule); otherwise shown only.

## Gate (pass only if all hold)

1. b < 0.
2. t <= -2.
3. -t among the 2 highest of 41 shifted calendars, **and** of 41 surrogates when that family
   gates.

**Kill-only** (gate-null step 7): large fails episodes in 2004-2025 are a handful (2008-09, 2020,
a few squeezes of single issues `[memory]`); the smallest p a rank shows is 1/41 = 0.024,
above the family bar (0.10 / 122 = 0.00082).

**Replication R58, fixed now, run only if the gate passes** (earlier, non-overlapping years; a
mechanism check, not a tradable rule, because these fails were not public then): the same dose
for Wednesdays w = **1998-07-29 .. 2004-02-04** (outcomes end before the gate's first entry),
outcome the four-week log return of a par 10-year Treasury from P8 `H.15 RIFLGFCY10_N.B` (TLT starts
2002-07): bought at par at the yield y0 of the first business day >= w + 9 with a value, valued
at the first business day >= w + 37 at yield y1 as a semi-annual bond with coupon y0 and maturity
10 - tau years (tau = days held / 365.25), plus accrued coupon y0 x tau; controls the same
proxy's past 4/13/26/52-week returns; NW 4. 40 IAAFT surrogates of that window's dose (seed
5859). Pass: b < 0, t <= -2, -t among the 2 highest of 41.

## Shown, not gating

- Horizons one week (exit w + 16) and thirteen weeks (exit w + 100, NW 13).
- No controls; entry one week later (w + 16, exit w + 44).
- Fails to receive instead (`PDFASUFRA`, `PDFTR-USTET`).
- IEF instead of TLT; the par 10-year proxy over the gate weeks.
- Weeks after 2009-05-01 only (the TMPG fails charge changed the cost of failing `[memory]`);
  without 2008-09-01 .. 2009-04-30; without 2020-03-01 .. 2020-06-30; halves 2004-2014 and
  2015-2025.
- Each null's width.

## Power and my guess (written before any number)

TLT's four-week return has an SD of about 4%; the dose is spiky with a few episodes; a pass
needs a slope that survives the controls for the flight-to-quality rally. Specialness sits in a
few issues (on-the-run notes), not in TLT's long bonds, which weakens the link. **Guess: t
between -1.5 and +1.5, middle ranks; prior of a pass 1%.**

## On the outcome

Pass: drop each calendar year (shown), then R58. Fail: dead, one `screen` row and `robustness`
rows in `research/tries.md`; R58 not run.
