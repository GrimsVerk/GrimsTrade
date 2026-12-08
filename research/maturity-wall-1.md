# maturity-wall-1: the short-term share of US corporate debt does not predict the US market (gate W116 `maturity-wall`, FAIL)

Lane `maturity-wall-1`, 2026-12-08 (desktop lead 2; ideas-triage-1 rank 3, PR #468). Card
`research/cards/maturity-wall-1.md`, pushed (d625da84, 17:09 UTC) before any number; code
`research/lib/maturitywall1.py` and its fetcher; dry run `research/results/maturity-wall-1-dry.md`
(pushed 296e73fb before the real run); results `research/results/maturity-wall.md`; tests
`tests/test_maturitywall1.py`. Gate id: **W116** (assigned by the lead at review; the card and code call it `maturity-wall`).

**Verdict: FAIL, a clean kill.** When more of US non-financial corporate debt falls due within a
year than over the past five years, the US market's next-year excess return is not higher: t
-0.10 over 708 monthly rows 1965-2024 (predicted b > 0), in the middle of both placebo families,
and the real-time check on the Board's archived releases has the wrong sign too. Rollover risk
of the corporate sector, read from the Financial Accounts, is dead as a market-timing input.

## 1. What was tested

The short-term share of non-financial corporate debt (the Board's Z.1 series `FL104140006.Q`,
percent), against its own past five years, as a priced rollover-risk state (He and Xiong 2012).
Row m enters at the end of month m+1 and uses the latest quarter known by then; the outcome is
French Mkt-RF over months m+2 .. m+13 (NW 12). Controls: the market's own past year, last month
and realised variance (c12, c1, rv), the term spread (H.15, 10-year minus 3-month, month m+1:
firms choose maturity by the curve; Baker, Greenwood and Wurgler 2003) and industrial production
growth (G.17, to month m: the cycle, as wide-50 asked). F1 (b) risk premium; F2 with controls.

**Dating.** Z.1 is revised, and the Board's archive holds data files only from 2016-09. So the
values are today's vintage (DDP package, 2026-12-08), each quarter dated by the day of its first
Z.1 release: the Board's release-dates page lists all 119 releases 1996-09-12 .. 2026-03-19, one
for each quarter 1996Q2 .. 2025Q4 (lag 64-107 days, median 71; the longest, 107 days, is the
January 2004 release of 2003Q3). The 180 earlier quarters are dated at quarter end + 107 days.
A fail on today's vintage is read as a kill (revisions usually help a signal); the card made a
real-time check on the 39 archived releases a pass condition.

## 2. Results

| Item | Value |
|---|---|
| Gate rows | 708 (1965-10 .. 2024-09); dose SD 2.91 pp; acf1 0.989; end gap 0.12 |
| b, t | -0.058 % per pp (-0.17 % per SD), **NW t -0.10** (predicted > 0) |
| Earlier-dose calendars (40, k 25..103 months) | rank 17 of 41; median -0.52, SD 0.79, 5-95% -1.03 .. +1.06 |
| Phase surrogates (gating) | rank 23 of 41 (median -0.06, SD 1.31); IAAFT shown: 18 |
| Rule (b) | in scope (518 / 190 rows around 2009-01-01, acf1 0.989); STEP no (break 1987-01), FLAG no: does not act |
| Real-time check (iii), 98 rows 2016-08 .. 2024-09 | b -0.35 (t -0.26): **not met** |
| Verdict | **FAIL** on all three conditions |

Pre-window line (descriptive): the dose before the window sits +0.31 SD from the gate rows;
shifted median t -0.52, rotation median -0.48. #272 regime lines: no flag at 2009-01-01 (dose
+0.11 SD, outcome +0.56 SD) or at 1995-07-01.

**Shown cells (not gating):** wide-28's three controls only t -0.12; no controls +0.06; 3-month
horizon -0.36; rows to 1995-06 +0.49, from 1995-07 -0.87, **from 2012-07 -4.16** (147 rows); the
98 archived-vintage rows with today's dose -2.05 against the real-time dose -0.26; raw share
-0.72; every quarter dated by the 107-day rule -0.11; without 2007-07 .. 2009-12 +0.54; without
2020-21 -0.07.

## 3. What the numbers say

- No sign of the premium anywhere it was looked for; the full-sample t is zero with or
  without the curve and cycle controls, so the controls did not hide anything.
- **The post-2012 t of -4.16 is the opposite of the prediction**, found in a shown cell after
  the fact, on about twelve overlapping years (a handful of dose swings). It is not a lead:
  testing it now would be choosing the sign and the window after seeing them. And it shrinks to
  t -0.26 on the real-time dose over 2016-2024, where today's dose gives -2.05 on the same rows:
  **Z.1 revisions alone move this kind of result by about two t units.**
- **Revisions are large for this series.** On the 39 archived releases the share as first
  published correlates 0.75 with today's value (mean absolute difference 1.37 percentage points,
  largest 3.56; the dose SD is 2.9), and the dose computed inside each release correlates 0.89
  with today's (mean difference 0.20 dose SD, largest 0.52). Any future Z.1 gate on today's
  vintage should carry this number: the look-ahead caveat is not cosmetic here.

## 4. Data, hosts, downloads

- Board of Governors of the Federal Reserve System, public domain (site policy: copy and
  distribute without permission; cite the Board). www.federalreserve.gov `robots.txt` answers
  404 (re-read 2026-12-08; the saved answer is the site's HTML not-found page). Generic
  User-Agent, requests 3 s apart, write-once with the cache's sha256 manifest.
- Fetched here, under `<cache>/maturity-wall-1/z1-archive/2026-12-08/`: the release-dates page
  (186 KB), the robots answer, and the 39 archived `z1_csv_files.zip` (2016-09-16 .. 2026-03-19;
  260.7 MB). Every archived release carries `FL104140006.Q` in `csv/l103.csv` (the
  short-term-debt and total-debt parts were not needed; in today's package 100 x their ratio
  equals the series to 0.0004 pp).
- Read from earlier lanes' caches: the Board's Z.1, H.15 and G.17 packages (p8-resource-1,
  2026-12-08) and the French factors (`snaps.FRENCH_PIN`). No Yahoo file or request; no P8 file
  (the wide-50 coverage check had used P8's copy of the series; it is retired and was not read).
- Nothing committed but code, the card, this record and our own statistics.
- One naming fix after the push: the card's "seen before" list had named the P8 copy's series
  code; it now reads "the P8 copy's series code" (names-to-ids rule; no other change).

## 5. Tries and counts

One `note` row in `research/tries.md` (the gate with its cells). The dry run is not a try.
Counting, lead's call at review: a new mechanism, corporate rollover risk (the refinancing risk of the corporate sector's debt falling due); W38 (a business-cycle consumption premium), W46 (firms timing equity issues) and W91 (Treasury duration supply on bond returns) test other channels: +1 gate, +1 mechanism; the count section is left to the summary lane.
The card's proposal was the same (reviewer options W38's, W46's or W91's). Count at launch (`main` 08e4f545, in the card): 141 mechanisms, 112 gates. Recount on `main` after
merging it into this branch (gate-null.md, R106b row, after W112 #462 and R106b #451): **142 mechanisms, 30 tested by a
strategy, none passed; 114 gates; seven kill-only passes, all killed; bar 0.10 / 142 = 0.00070.** Main has moved since; the summary lane recounts. No pass, so nothing changes in
any book.

## 6. Tests

`tests/test_maturitywall1.py` (9 tests, offline): release days and data-zip days from the page;
a release is matched only more than 45 days after the quarter (Q3 2003 to the January 2004
release, Q4 2003 to March); quarters before the list get the L_max rule; year-end-only years
dropped; the five-year demeaning; the step dose uses only quarters known by the end of m+1; the
archived L.103 parser (series or parts); the dose as computed inside a release and its real-time
step; control timing (ts of m+1, ip to m). The full suite, ruff and mypy pass.

## 7. Follow-ups

- WIDER: none from this idea (dead). The revision size is a general lesson for Z.1-based gates
  (W33 used today's vintage too): a revision audit from the archived releases is cheap (the 39
  files are cached) if a Z.1 gate ever passes.
- Not worth a card: the post-2012 negative sign (post hoc; real-time t -0.26).
