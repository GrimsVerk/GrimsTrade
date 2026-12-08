# Patent gate 1: W50 `patent-surge` fails; no older USPTO table was reachable for a revision check

Research run patent-gate-1, 2026-12-02 (WIDER lane, next-steps queue item 7(a)). Branch
`patent-gate-1` (from `main` 495759b), PR #244 into `main`. Research only: fake money, keyless
public data, no change to the gym, the daily runner or the live strategies. Train only: no
return after 2025-10 is used.

Task (run lead): card and run gate W50 for wide-27's O1 `patent-surge` (scored 6), parked since
patent-1 because P8's patent release (P14 data) has no as-known vintages. The lead decided (2026-12-02,
`docs/DECISIONS.md`, the owner may reverse) that a fixed, conservative release lag may stand in
for vintages: the count for year t is usable from 1 July t+1; robustness row from 1 January t+2.
Before the gate: check how much the counts could have been revised.

**Outcome: W50 fails. A country whose US utility-patent grants grew faster than its peers' did
not beat the other developed markets in the following year: b +2.44% over twelve months per unit
of relative log growth (+0.19% per SD of the dose), t +0.39, 534 country-years, signal years
1993-2020. The true t ranks 4 of 13 among earlier-dose calendars and 12 of 41 among IAAFT
surrogates. Dead by the gate; R50 is not run (it could not have been: no pre-1992 table was
reachable).** The revision check could not be done: no older published table answered.

## Revision check (before the real run): not possible from this machine

Planned (card): compare P8's counts (first vintage 2021-03-19) with USPTO's PTMT table
`cst_utl.htm` ("Patent Counts by Country/State and Year, Utility Patents") as archived in
2004, 2008 and 2012. What happened, 2026-12-02 11:55-12:25 UTC, one request at a time:

| Source | robots.txt | Result |
|---|---|---|
| archive.org availability API | allowed (disallows only `/control/`, `/report/`) | 200: snapshots of `cst_utl.htm` exist at 2004-10-23, 2008-05-31, 2012-06-01 |
| web.archive.org (CDX index; the 2004, 2008 snapshots) | no robots.txt (404) | **429 on every request for 30 minutes** (about 19 requests 11:54-12:25 UTC, 13 of them in a 2-minute retry loop, curl's default UA). The archive refused every request from this network (429), not a request rate. Not evaded. |
| www.uspto.gov PTMT pages (`cst_utl.htm`, `cst_utlh.htm`, `cst_all.htm`, `reports.htm`, `apat.htm`) | allowed | 404 (the PTMT reports are gone from the live site; the statistics page links no country table) |
| archive.ph | allowed for capture pages | a CAPTCHA page: stopped |
| arquivo.pt | `/wayback` disallowed | not fetched |

So **no older published table was reachable keylessly and robots-allowed** from this machine.
The lead's lag decision stands as the stated assumption, unverified. What is known without the
check: annual grant counts are sums of dated grants published weekly in the Official Gazette,
so the year-t count can only change through later clean-up of the first inventor's country
code or withdrawn grants; how large that has been is not measured here. The dose is the
one-year change of the log count relative to the peers' mean, so a level revision that is
similar in adjacent years would mostly cancel. The lag itself (1 July t+1) is about three months
wider than P8's own first vintage of the 2020 count suggests (2021-03-19), and PTMT's country
tables were, by memory, out in the first months of t+1 `[memory]` (the archived snapshot
dates above would have shown this; not read).

A later lane on a network the archive accepts can do the check in a few requests (the snapshot
URLs are above; parse the country rows, compare 1992-2003 with P8).

## Card, rule and design

Card `cards/patent-gate-1.md`, pushed before any return (e011e07, 11:57 UTC; header times
corrected in bd73a37, no rule change). Code `lib/patentgate1.py`, tests
`tests/test_patentgate1.py` (b3b59d5). Result table `results/patent-surge.md`.

- Dose D(i, t): ln P(i, t) - ln P(i, t-1) of P8 the per-country utility patent series (P14, P8 copy) (P(i, t-1) >= 100),
  minus the year's mean over the countries with a value. 21 Ken French international markets.
- Outcome: the country's French USD market (log) minus the mean of the other French markets,
  summed July t+1 .. June t+2. Controls: the same excess over the 12 and 36 months before entry;
  country dummies. OLS, Driscoll-Kraay by signal year, 1 lag.
- **Annual data give too few shifted calendars for the standard rank rule** (said on the card
  before any number): the dose exists only for 1993-2020, so earlier-dose calendars k = 2..13
  years (12; each costs k years of rows) with a pass needing rank 1 of 13, plus 40 IAAFT
  surrogates per country (seed 5050) with rank <= 2 of 41; both gating, plus b > 0 and t >= 2.

### Dry run (counts only, 2026-12-02 11:59 UTC)

534 rows, signal years 1993-2020 (outcomes 1994-07 .. 2022-06). 16 markets have all 28 years;
Hong Kong, New Zealand and Singapore enter from 1999, Ireland from 2001 (counts under 100 before);
Malaysia has no row (100 grants only after its returns end in 2001). SD of D 0.076. Pooled
autocorrelation of D: lag 1 -0.123, lag 2 +0.085 (a growth rate, as expected; gate-null-2's
acf rule would not have required surrogates; the lead's brief asked for both families anyway).
Rows per shift fall from 494 (k 2) to 274 (k 13).

## What came out (one real run, 2026-12-02 12:25 UTC)

| Cell (% over twelve months per unit of D; DK by year, 1 lag) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** (usable from 1 July t+1) | **+2.437** | **+0.39** | **534** |
| Usable from 1 January t+2 (lead's robustness row) | -2.416 | -0.31 | 534 |
| Three-year growth, signal years 1995-2020 | +1.881 | +0.54 | 494 |
| No controls | +2.060 | +0.35 | 534 |
| No country dummies | +1.909 | +0.36 | 534 |
| Signal years 1993-2006 | -2.470 | -0.34 | 254 |
| Signal years 2007-2020 | +12.683 | +1.35 | 280 |
| Local-currency returns | +6.179 | +1.29 | 534 |
| Fama-MacBeth (28 yearly slopes) | +3.507 | +0.45 | 28 years |

- **Nothing near a pass.** Every cell has |t| at most 1.35; the lead's later lag turns the sign
  (t -0.31). The two halves disagree in sign.
- **The nulls are wide.** Earlier-dose calendars: SD 1.47, 17% past |t| 2, 5/50/95%
  -1.86 / +0.19 / +2.23, extremes -2.78 (k 11) / +3.41 (k 9). IAAFT surrogates: SD 1.28, 12%
  past 2, 5/50/95% -2.11 / -0.17 / +1.54, extremes -4.21 / +2.19. About 20 countries in 28
  annual cross-sections with outcomes that co-move within a year: the plain t overstates
  precision, as gate-null.md describes for clustered designs; a placebo calendar reached t
  +3.41. The rank rule, not t >= 2 alone, was the right judge.
- **Power, measured.** SE(b) about 6.2% per unit of D, **0.47% a year per SD of D**, better
  than the card's guess (1-1.5%). One-sided upper 95% bound about +0.97% a year per SD of
  relative patent growth: a country premium of the size a pass needed (about 0.9% a year per
  SD at t 2) is unlikely; one of a few tenths of a percent is not excluded.
- My guess (b near 0, t within +-1.5, middle ranks, shifted null wider than normal, prior 2%)
  was right on all four; the power guess was too pessimistic.

Label: **kill-only** by `gate-null.md` step 7 (smallest p 1/41 = 0.024, above the family bar
0.10 / 117 = 0.00085 and the register's 9.8e-5). R50 not run (no pass; and no pre-1992 table
was reachable).

## Family count

One mechanism added and closed by its gate (W50 `patent-surge`). **Count:** carried in from
`main` after wide-31 (#245, W48 and W49) = 116 / 29 / 47; **after W50 = 117 mechanisms, 29
tested by a strategy, none passed, 48 gates, three kill-only passes (W32, W36, W45), each
killed by its replication.** Family bar p < 0.10 / 117 = 0.00085. Gate id W50 was reserved by
the run lead (W48-W49 are wide-31's). The card was written on main's 114 / 29 / 45 (bar
0.10 / 115); re-based here when #245 landed during the lane.

**Data terms.** P8's patent release (P14 data) (P8's publisher; source USPTO), 21 CSV
files, 10 kB in total, cached under `patent-gate-1/<P8>/2026-12-02/`. Ken French Data Library
international country returns (cached 2026-11-24 by data-long-4). Only statistics are
committed. Download size for this lane: about 10 kB (plus a few HTML error pages and the USPTO
sitemap, under 3 MB).

Rows logged in `tries.md`: 1 `screen` (`patent-surge`), 8 `robustness` rows (the shown cells),
1 `note` row (the revision check).

## Next

1. `patent-surge` is closed at the country level with a one-year horizon. Do not redo it with
   another lag or a smoothed growth dose (both shown here, no sign of an effect).
2. The revision check (and the lag check) is open: on a network the Wayback Machine accepts,
   compare the 2004/2008/2012 PTMT snapshots with P8 (a few requests). Worth doing only if a
   later lane wants the fixed-lag convention for another annual USPTO count.
3. Data lesson for other lanes: web.archive.org refuses the lane's network outright (429 to
   every request); archive.org's availability API still answers, so snapshot lists can be had,
   not snapshot pages.
