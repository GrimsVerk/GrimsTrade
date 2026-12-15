# Wide 59: housing as consumption and as construction, screened on data and look-ahead before any number; both gated, both dead (W97 `shelter-share`: the housing share of consumption has the predicted sign, t -1.42, but every earlier-dose calendar is more negative, rank 41 of 41; W98 `starts-gap`: housing starts as known do not forecast the US market's next month, t -0.17)

Lane `wide-59` (WIDER, desktop lead), 2026-12-07 (UTC, about 20:00-20:25). Branch `wide-59`
(from `main` ab4d90e), PR #387 into `main`. Research only: fake money, keyless public data, no
change to the gym, the daily runner or the live strategies. Train only: no dose month after
2025-08, French data read to 2025-10. **Downloads 1.8 MB** to `<cache>/wide-59/` (not committed;
`research/lib/wide59_fetch.py`): Philadelphia Fed RTDSM housing-starts vintages (1.77 MB) and
seven P8 graph CSVs (47 KB); scratch probes of the same files (about 1.8 MB) in the lead's
scratch dir. robots.txt read for both hosts (P8: all allowed but graph images and search,
crawl delay 1 s; philadelphiafed.org: `/api/`, error pages and search disallowed). Generic
User-Agent. Cached: French factors. **No Yahoo file and no request to any Yahoo host.**

- Card [`cards/wide-59.md`](cards/wide-59.md), pushed before any number (67a7806, 20:15:37 UTC;
  time stamp fixed in 38033c5, before any number). Before the card only dates, counts, vintage
  labels and lags were printed (listed on the card).
- Code `research/lib/wide59.py` (wide-28's monthly design through `wide55.Gate` / `run_gate`,
  as W96), offline tests `tests/test_wide59.py` (5).
- Output [`results/shelter-share.md`](results/shelter-share.md),
  [`results/starts-gap.md`](results/starts-gap.md) (dry run
  [`results/wide-59-dry.md`](results/wide-59-dry.md), pushed 6cd26e4 before the real run). One
  dry run, one real run; no code changed between them.

**Count carried in** (`gate-null.md` on `main` at launch, recounted): **134 mechanisms, 29
tested by a strategy, none passed; 94 gates, five kill-only passes (W32, W36, W45, W53, W73),
each killed by its replication; bar 0.10 / 134 = 0.00075.**

## Step 1. Screen on data and look-ahead (before any number)

Housing appeared in the record only as house prices (W55, W56). Grepped terms and the full table
are on the card.

| # | Candidate | Data | Look-ahead | Decision |
|---|---|---|---|---|
| S1 | `shelter-share` (Piazzesi, Schneider and Tuzel 2007) | P8 annual PCE housing / PCE 1929-2025 (no monthly housing-only series) | revised NIPA, today's vintage | **W97** |
| S2 | `starts-gap` (housing cycle, output-gap premium) | Philadelphia Fed RTDSM vintages 1968-, real time from 1973 | **as known** | **W98** |
| S3 | durables share (Yogo 2006) | P8 BEA PCE durable goods, monthly 1959- | revised NIPA | not gated (S1's composition class; follow-up dropped after review) |
| S4 | world trade volume (CPB) | monthly from 1991 | heavy revisions | not gated: short; W36's channel |
| S5 | freight (Cass 1990-, Baltic not keyless) | short | - | parked duplicate of W36 (wide-22 T1) |
| S6 | SLOOS | quarterly 1990- | low | parked (wide-32, wide-44) |
| S7 | equity issuance (Baker-Wurgler share; Z.1) | no stable keyless host for the share | revised | W46's mechanism |
| S8 | EIA energy production / stocks | 1973- | low | W72, W36 |
| S9 | MY ratio | annual | none | filtered F1 (wide-20) |

## Step 2. W97 `shelter-share`

French Mkt-RF of month m+2 (row m enters at the end of m+1) on D(m) = ln s(Y), s = PCE housing
over total PCE (P8 annual `BEA DHSGRC annual` / `BEA DPCERC annual`), Y the latest year known by June of Y+1;
controls c12, c1, rv; NW 2; 944 rows 1947-01 .. 2025-08; predicted b < 0 (a low housing share,
high composition risk, a high premium).

- Dry run: D 1930-06 .. 2025-08 (an annual step series, 1,143 months), acf1 0.996, end gap 0.61,
  so phase surrogates gate (IAAFT shown; the card guessed IAAFT); rho_k +0.94 (k 25) .. +0.50
  (k 103); corr(D, c12) -0.01, corr(D, rv) +0.25; regime line at the mid-sample cut 1986-05-01
  no flag (the step favours b > 0), at 2009 no flag; smoothing screen `stale` (the annual step,
  as designed; step-dose-1 found the full rule keeps its size on step doses).
- **Gate: b -1.42 % a month per unit of ln s (-0.16 % per SD 0.113), NW t -1.42; rank of t 41 of
  41 earlier-dose calendars (most negative = 1; shifted median -2.27, SD 0.30, 5-95% -2.67 ..
  -1.82) and 4 of 41 phase surrogates (gating; IAAFT 8 shown). FAIL on the t and both ranks.**
- **Every one of the 40 earlier calendars (k 25..103 months) has a more negative t (-1.70 ..
  -2.83) than the true dose.** The level of the share moves so slowly (rho_k 0.5 even at 8.6
  years) that a two- to nine-year-old share "forecasts" as well or better: the negative t is the
  low-frequency co-movement of the share's level with the market's slow drift (the dry run shows
  the level about 1.3 SD higher after 1986 than before), not a timing signal. This is exactly what the shifted
  family exists to catch; a naive t-test would have read t -1.42 (or -1.66 at 12 months) as a
  near-miss for Piazzesi, Schneider and Tuzel.
- Shown cells: 12 months t -1.66; detrended (minus the previous ten years) **+1.02**; no
  controls -0.66; quarterly housing-and-utilities share 1959- **+2.27 (the wrong sign)**; rows
  1947-2001 -1.46, **2002-2025 +0.39** (after the paper's sample: the wrong sign); annual
  housing-and-utilities share -1.43; without 2008-09 .. 2009-06 -1.51. The predicted sign holds
  only in the paper's own era and only for the slow level; the detrended, quarterly and
  post-publication forms point the other way.

## Step 3. W98 `starts-gap`

French Mkt-RF of month m+2 on D(m) = ln mean S(L-2..L) minus the mean of ln S over L-122 .. L-3,
S housing starts in the RTDSM vintage labelled m+1 (L the last observed month, m or m-1);
controls c12, c1, rv; NW 2; 529 rows 1981-08 .. 2025-08; predicted b < 0.

- Dry run: D 1973-01 .. 2025-08 (632 months, all real time), acf1 0.991, end gap 1.30, so IAAFT
  surrogates gate (phase shown); rho_k +0.56 (k 25) falling to -0.48 (k 103); corr(D, c12)
  +0.22, corr(D, rv) -0.19; regime line at the mid-sample cut 2003-08-01 and at 2009 no flag;
  smoothing screen `smoothed` (the three-month mean, as designed).
- **Gate: b -0.11 % a month per unit of D (-0.04 % per SD 0.337), NW t -0.17; rank of t 36 of
  41 earlier-dose calendars (shifted median -0.94, SD 0.76, 5-95% -2.20 .. +0.20) and 15 of 41
  IAAFT surrogates (gating; phase 20 shown). FAIL on the t and both ranks.**
- Shown cells: 12 months t -0.50; today's Census NRC starts total SAAR -0.10; today's permits -0.03; no controls
  -0.22; halves -0.37 / +0.14; without 2008-09 .. 2009-06 +0.12; as-known 12-month change
  +0.95; today's Census NRC starts total SAAR on rows 1977-10 .. 2025-08 +0.01. No cell reaches abs t 1. Vintage or
  today's series makes no difference (the revisions to starts are small).
- The shifted null leans negative at k 29..53 months (t -1.5 .. -2.3): starts two to four years
  earlier line up with the market's next month because the starts cycle has a period near
  eight years (rho_k turns negative near k 49). Slow-dose width again, not a lead.

## Verdicts

- **W97 `shelter-share`: dead.** The housing share of consumption does not forecast the US
  market's next month beyond what any slow-moving series with its spectrum and level drift
  does; the sign itself turns in the post-2001 rows and in the detrended and quarterly forms.
- **W98 `starts-gap`: dead.** Housing starts as known, against their own ten years, carry no
  forecast of the US market's next month or year in 1981-2025; permits and today's series agree.
- Neither was replicated (none fixed: no other market's series cached). Both are kill-only
  gates; with both failing, nothing changes in the book.

## Limits

- **W97 is revised data, not as known.** The housing share uses today's NIPA vintage (annual and
  comprehensive revisions, which also re-measure housing services `[memory]`); P8 vintage holds older vintages of the annual series, not checked. The June-of-Y+1
  delay covers the advance Q4 release (late January) and the July annual revision `[memory]`, but
  pre-1947 years are a later reconstruction never available in real time; they enter only
  earlier-dose calendars and surrogates, not gate rows (rows from 1947). A revision is unlikely
  to move t -1.42 past every one of the shifted calendars, whose t's share the same vintage.
- **W97's June rule is not checked against first-publication dates (review).** Since 2023 the
  NIPA annual update comes in late September `[memory]`, so "entry after the annual revision"
  holds only to 2022; the year's first estimate (late January, and the monthly underlying PCE
  detail) is still out before the end-of-July entry. In the early decades the annual housing
  line first appeared in the July national-income issue of the Survey of Current Business
  `[memory]`, about at the row's entry, not safely before it. Unverified either way; with
  today's vintage and a fail on every rank, the verdict does not depend on it.
- **step-dose-1 studied a daily step dose** (W93's SPY rows), not a monthly series with annual
  steps; carrying its "the full rule keeps its size" finding to W97 is an extension, not a result.
- **W97's surrogates are drawn on the monthly step series** (smooth surrogates of an annual
  step), as step-dose-1 studied; the shifted family, which keeps the steps, decides here anyway
  (rank 41).
- **W98 is as known** from vintage 1973-02 (the RTDSM vintage of m+1, taken as of the middle of
  m+1, before the row enters at its end). Shutdown vintages (1995-12, 2013-10, 2019-01, 2025-10 ..
  2026-03) carry a two-month lag, allowed by the card's staleness rule. Shown cells 2, 3 and 8
  use today's series. Review recount of the vintage label minus its last observed month: 1 in
  694 vintages; 2 in 8 (1995-12, 1996-01, 2013-10, 2019-01, 2019-02, 2025-10, 2026-02, 2026-03);
  3 in 3 (2013-11, 2025-11, 2026-01); 4 in 1 (2025-12). The card's list missed 1996-01, 2019-02
  and the lag-3 vintages. A lag of 3 is L = m-2 for row m, inside the staleness rule; the lag-4
  vintage serves a row after 2025-08. No gate row breaks the rule.
- No monthly housing-only PCE series is on P8, so W97's dose is annual (Piazzesi, Schneider and
  Tuzel's own frequency); the quarterly cell includes utilities.

## Counting

- Card's proposal: **W97 new** (housing-composition risk; reviewer options W96's or W38's
  mechanism); **W98 under W36's mechanism** (the output-gap / counter-cyclical premium through
  another activity meter, as W81; reviewer option new).
- **Lead's call after review (Desktop lead 2026-12-07, reversible by the owner): W97 counted as a
  new mechanism** (housing-composition risk in the SDF, Piazzesi, Schneider and Tuzel 2007): +1
  mechanism, +1 gate. **W98 counted under W36's mechanism** (the output-gap channel): +1 gate, no
  mechanism.
- On `main` after W95 and W96 (wide-58, #381; unchanged by #382 and #383): 134 mechanisms, 94 gates. After
  this lane: **135 mechanisms, 29 tested by a strategy, none passed; 96 gates (main's 94 plus W97
  and W98), five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; bar
  0.10 / 135 = 0.00074.**

## Follow-ups (not done here)

- WIDER: S3 durables share (Yogo 2006) **dropped** (lead's call after review: W97's result, a
  slow level whose sign turns after 2001 and in the detrended and quarterly forms, argues against
  spending a gate on the composition class again). A cross-country housing-starts panel (publisher A)
  only if a lead appears; none did.
- DEEPER: none. Both doses are spent: do not redo with other windows, detrending lengths,
  frequencies, vintages or housing aggregates.
