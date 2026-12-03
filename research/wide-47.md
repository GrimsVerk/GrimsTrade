# wide-47: carry of a duration-neutral 5y-10y zero-curve trade across four countries (gate W76 `curve-carry`, fails on #284's S-null condition)

Lane `wide-47` (WIDER), 2026-12-03 (UTC, from about 03:30). Next-steps 16(h2), from zc-curve-1
(#303): the 5y-10y trade (`zccurve1.trade`) as the outcome for a dose that is **not
inflation-based**, with **one pricing convention for every country** (the lesson of #303's
review: W70's negative t came largely from mixing zero-curve legs with roll-down and par legs
without). Branch `wide-47` (from `main` ab66cba), PR #316 into `main`. Research only: fake money,
keyless data, no change to the gym, the daily runner or the live strategies. Train only: no curve
or return after 2025-09.

- Card [`cards/wide-47.md`](cards/wide-47.md), pushed before any number (c38180b, 03:36:43 UTC;
  a time-stamp typo fixed before any number, bcd6c3a).
- Code `research/lib/wide47.py` and offline tests `tests/test_wide47.py` (5: carry equals the
  trade's return when the curve does not move; flat-curve and par carry; clean offsets for every
  gating shift; outcome and control windows; missing maturities) pushed before the dry run
  (9159b72, 03:39:28 UTC). One dry run (counts, acf, data checks), then the one real run, no code
  change in between or after.
- Output [`results/curve-carry.md`](results/curve-carry.md) (dry run:
  [`results/curve-carry-dry.md`](results/curve-carry-dry.md)).

## Dose choice and mechanism

The card weighed four doses against the family list (table there): **curve carry** (chosen), curve
value (shown cell), government-debt supply (W69's mechanism; no keyless monthly cross-country
maturity data at hand) and a business-cycle dose (W38's; no signed prediction for a 5y-10y curve
position). Carry is the one dose with a direct, signed, documented prediction for this outcome
(Koijen, Moskowitz, Pedersen and Vrugt 2018; Brooks and Moskowitz 2017, both cited from memory)
and needs no new data. **Counted under `ts-carry`'s mechanism** (carry; no new mechanism).

## Data

zc-curve-1's cached month-end **zero curves only**: CA (BoC), CH (SNB Svensson), GB (BoE GLC), US
(Fed GSW); W66's cached 3-month rates (US: `long_x_build.us_short`). Every leg priced as a zero
bond with roll-down from the (n - 1/12) point of the next month's curve. One new download, not
used by the gate: the RBA's F17 zero curve for Australia (robots.txt allows
`/statistics/tables/`; `f17hist.xlsx` and `f17-yields.csv`, **2.3 MB**, cache
`wide-47/2026-12-03/au/`): it holds 2017-01 on only ("data previously published under Table F17
have been removed for commercial reasons"), too short, so the panel is the four countries. No
other keyless zero curve with history is known here (Bundesbank: bot challenge; JP, SE, DE, NO:
par only, kept for the replication R76).

## Rule (the card's, frozen)

Carry C(i, m) = 12 x the one-month excess return of the trade (long one 10-year zero, short two
5-year zeros, cash at the 3-month rate) if the month-m curve does not move; dose D = C minus the
four-country mean at m. Outcome: the country's trade return minus the other three's mean, summed
over **m+2 .. m+13** (a one-month skip, so no curve observation is shared between dose and
outcome). Controls: own relative trade return over the 12 and 36 months before the outcome
window; country dummies; Driscoll-Kraay t by month, 18 lags. Rows m = 1991-01 .. 2024-08.

**Dry run.** 1,614 rows (CA, GB, US 404 each; CH 402, its curve ends 2025-07). Pooled within-
country lag-1 acf of D 0.921: **IAAFT gates**. D SD 0.893 pp a year; outcome SD 2.66%. Carry and
the 5y-10y zero slope correlate **-0.52** (a reading, not checked: carry is roughly
(y10 - y5) - (y5 - r) plus roll-down, so it falls when the short end of the curve steepens,
which tends to come with a steeper 5-10 segment). Clean shifts k 25..103: all
clean (the placebo's real outcome window ends by m - 12).

## Gate W76 `curve-carry`: fails (on #284's S-null condition alone)

**W76: b +0.749% over twelve months per pp a year of relative carry (+0.67% per SD of 0.893), DK
t +2.67, 1,614 rows; rank of t 1 of 41 clean shifted calendars and 1 of 41 IAAFT surrogates
(gating); shared-phase S null: percentile 96.1, P(|t| >= 2) 18.7%, 95% |t| 2.99. The true t
(+2.67) does not exceed 2.99: FAIL** under #284's kill condition (`docs/DECISIONS.md` top entry),
which the card applied. Conditions 1-4 (sign, t >= 2, both ranks) hold. Kill-only in any case
(smallest rank p 1/41 = 0.024 > 0.00079). **R76 (par countries) not run**, as the card fixed for a
fail.

Nulls: shifted SD 1.78, median -0.48, 40% past |2| (t_k runs -2.6 to -3.5 at k 25-41 with
within-market rho_k +0.20 to -0.07, and +1.9 to +2.1 at k 95-103: a wide family for a slow
dose on a 12-month overlapping outcome); IAAFT SD 1.26, median +0.07, 12% past |2|; S null 18.7%
past |2| (95% |t| 2.99): **the DK t on this dose-outcome pair is oversized by a factor of about
3.7 at |t| = 2** (W70, a different dose on seven countries with mixed pricing: 5.3%, 2.03; the
zero-only outcome on four countries is a thin cross-section). Reviewer's check at review (not
carded, verdict unchanged): S-null seeds 1-3 give 95% |t| 2.78-2.88, and trimming the S dose to
1986+ / 1988+ gives 3.10 / 2.97, all above 2.67: the FAIL does not hang on the seed or on the
early dose months.

| Cell (% over twelve months per pp a year of carry) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | +0.749 | **+2.67** | 1614 |
| 1. No controls | +0.275 | +1.00 | 1614 |
| 2. No country dummies (constant) | +0.770 | +3.14 | 1614 |
| 3. No skip: outcome m+1 .. m+12 | +0.810 | +2.98 | 1615 |
| 4a. Rows 1991-01 .. 2007-12 | +0.928 | +2.23 | 816 |
| 4b. Rows 2008-01 .. 2024-08 | +0.202 | +0.76 | 798 |
| 5. Without rows 2020-01 .. 2023-12 | +0.778 | +2.68 | 1422 |
| 6. Value dose: relative 5y-10y slope | +2.484 | +2.89 | 1614 |
| 7. Carry own-detrended (60 months), demeaned | +0.949 | +3.66 | 1590 |
| 8. Without CA / CH / GB / US | +0.905 / +0.974 / +0.692 / +0.764 | +2.15 / +3.24 / +1.71 / +2.81 | 1206-1212 |
| 9. Fama-MacBeth (monthly slopes, 4 countries, NW 12; 402 months) | +0.192 | +0.74 | - |
| 11. 2y-10y trade on its own carry | +0.391 | +1.69 | 1614 |

Per country (local trade on own carry, NW 18; time-series carry, uncalibrated): CA +0.87, **CH
+2.37**, GB +1.42, US +0.17. Diagnostic block: dropping the 2008-09 outcome months leaves t +2.72
(shifted median moves from -0.48 to -0.08).

**Reading.** The sign the carry papers predict is there on every cell and every country, and the
gate's t ranks first in both card families, but the S null, which keeps the dose's real
cross-country timing, puts t +2.67 at its 96th percentile with a 95% |t| of 2.99: by the adopted
rule this is a fail, not a lead. Three things weaken it beyond the rule: (1) **without the
controls t is +1.00**: the carry slope shows mainly conditional on the trade's own past relative
return (why was not checked; one possibility is that a past curve move shows up both as past
return and as current carry); (2) **it is a 1991-2007 effect** (t +2.23 there, +0.76 after
2008) and Fama-MacBeth, which weights months equally, gives +0.74; (3) the shifted family is wide
(40% past |2|), so rank 1 of 41 says less than it seems. The shown cells with larger t (own-
detrended carry +3.66, value +2.89, no dummies +3.14) are alternatives looked at after the fact
and are not to be read as a pass (forking paths). The between-country carry spread (cell 2)
does not weaken it. Nothing here is a lead to trade.

## Guess against result

The card guessed t between -1.0 and +2.0 (**wrong**: +2.67), middle-to-upper ranks (**wrong**:
rank 1 in both), S-null 95% |t| 2.2-3.0 (**right**, 2.99), pass 6% (no pass, right, but by the
S-null condition only).

## Caveats

- The dose is demeaned over the countries with a curve at each month; GB (1970) and the US (1961)
  have carry long before CA (1986) and CH (1988), so the shifted placebos' early dose months are
  demeaned over two or three countries (as the card's rule says; gate rows from 1991 have all
  four); those early months also feed the IAAFT and S surrogates (the reviewer's 1986+ / 1988+
  trims of the S dose give 95% |t| 3.10 / 2.97, verdict unchanged).
- CA's BoC curve and GB's BoE curve are read at the (n - 1/12) points by linear interpolation on
  0.25- and 0.5-year grids (as W70); BoC's compounding convention is unconfirmed (inherited).
- The short rate is W66's cached 3-month rate for all four (as W70); the 1m-3m spread enters the
  cash leg.
- With four countries the relative outcome of one country is minus a third of the others' sum: a
  thin cross-section, and the DK t is oversized (S null 18.7% past |2|).
- R76 (JP, SE, DE, NO, par-priced carry and trades) was fixed on the card and not run; the par
  sample stays unused for carry (it was used by W70 with another dose).

## Count

W76 counts under **`ts-carry`'s mechanism** (carry): **127 mechanisms (unchanged), 29 tested by a
strategy, none passed; 74 gates** (on `main` after W75, #314: main's 73 plus W76), five
kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; family bar p < 0.10 / 127 = 0.00079.

## Follow-ups

- **DEEPER**: R76 as its own carded gate on the par countries (JP, SE, DE, NO, every leg priced as
  par; carry = coupon accrual minus cash, no roll-down) with the S-null condition, card first and
  written knowing W76's result (so it is a confirmation test on markets W76 did not use, not a
  replication of a pass); its weakness is the Riksbank benchmark switches.
- **DEEPER (method)**: why the DK t is oversized on relative 12-month outcomes with four
  countries (S null 18.7% past |2| here vs 5.3% for W70, a different dose on seven countries); a cross-section-size grid with
  the shared-phase null, before any more four-country panel gates.
- **WIDER**: a longer zero-curve panel for carry: keyless zero curves before 1990 exist for GB
  (1970) and the US (1961); a two-country 1972-1990 carry check is too thin for a gate, so look
  for further keyless historical zero curves (central-bank research files) first.
