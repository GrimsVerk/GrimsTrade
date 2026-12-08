# sentiment-eu-vintage-1: W114 on consumer confidence as the Commission published it at the time

Lane `sentiment-eu-vintage-1`, 2026-12-08 (UTC), branch `sentiment-eu-vintage-1`, PR #484. Research
only: no strategy, no pick, no change to the runner or live books. Card
[`cards/sentiment-eu-vintage-1.md`](cards/sentiment-eu-vintage-1.md) pushed (34947512) before any
number; fetch `lib/sentimentvint1_fetch.py`, parser and run `lib/sentimentvint1.py`, offline tests
`tests/test_sentimentvint1.py` (5); tables
[`results/sentiment-eu-vintage-1.md`](results/sentiment-eu-vintage-1.md). Label **W114-AP** (as
published): a kill-only robustness re-run of W114 (sentiment-eu-1, PR #461), not a new gate.

**MOOT (lead, after the run): W114 is dead. Its replication R114 (PR #480) killed it, and R117
(#491) killed W117 (counted under W114's mechanism). This check was finished before that news reached
the lane and no longer decides anything; it is kept as a data-vintage note only. It neither revives
nor strengthens W114: a kill-only check that W114 passes cannot outweigh a failed replication.**

**Verdict (as computed, now moot): W114 survives the as-published dose. Re-run on the confidence balances the Commission
printed in each month's press release (real-time seasonal adjustment, no later level
corrections), W114's design gives b -0.43 % a month per SD, DK t -4.72, and the true t sits at the
0.5th percentile of the shared-phase joint null (card threshold 5%). Rule (b) does not act. W114
did not depend on revised survey data. This changes no count and is not a pick.**

## The vintage archive

An open vintage archive exists: DG ECFIN's monthly Business and Consumer Survey press releases
(European Commission; re-use with acknowledgement, CC BY 4.0). Every release prints a table "Monthly
survey of consumers (s.a.)" with each country's seasonally adjusted balances for the last 12 months
as published that day.

- 2006-2015: the archive index on `ec.europa.eu`
  (`/economy_finance/db_indicators/surveys/archive_publications/index_en.htm`); 2016-01..09: the
  same folder, linked from neither index; 2016-10 on: the press-release page on
  `economy-finance.ec.europa.eu`. Robots.txt of both hosts read 2026-12-08 (copies in the cache
  under `robots/`; re-read from those copies in review): `ec.europa.eu` has "User-agent: *" with
  "Disallow:" lines such as "/archives/", "/cgi-bin/", "/eclas/" and none under
  "/economy_finance/"; `economy-finance.ec.europa.eu` has "User-agent: *" with "Disallow: /admin/",
  "/search/", "/user/login/" and similar, none under "/document/"; neither sets a Crawl-delay. All
  fetched URLs are under `/economy_finance/db_indicators/` (133) or `/document/download/` (95).
  Terms: the Commission's legal notice (reuse policy, Commission Decision 2011/833/EU) licenses its
  content under CC BY 4.0 with acknowledgement of the source; cited here: source European
  Commission, DG ECFIN, Business and Consumer Survey press releases, CC BY 4.0. Only statistics are
  published here, no release values.
- 223 release files for 2005-12 .. 2025-01 (plus one alternative file for 2024-05, whose first
  link was the four-page press release, not the annex), 155 MB in all, cached under
  `<cache>/sentiment-eu-vintage-1/2026-12-08/` with `manifest.jsonl`. Not committed. The second
  host answered HTTP 429 once at 2.5 s spacing (two sample files); the full fetch then ran at 20 s
  spacing without a refusal.
- The Commission's whole-file vintages (`series/nace2_ecfin_YYMM/`) go back only to about 2023-07;
  not used.
- **No release for 7 of the 228 dose months:** 2017-01 and 2021-09 .. 2022-02. Those rows are
  dropped (card).

## The dose and the checks on it

dose_AP(i, m) = (Q2 + Q4 - Q7 + Q11) / 4 from the column for month m in the release of month m:
W114's pre-2019 definition and timing.

- **Parser.** All 223 releases read (letter-spaced text, decimal commas and EU27 rows handled).
  Country-months with no as-published value beyond the 7 missing releases: France every August
  (no survey that month), Italy 2020-04 (survey suspended), Ireland 2008-05 .. 2012-04 and
  2015-05 .. 2018-12 (the release printed ":" for Ireland's current month; in 2015-2018 Ireland
  appears one release later), Ireland and Spain in W114's filled months (dropped by rule), and a
  few single months for AT, DE, NL and ES (not printed or not read). Ireland keeps 107 of 221
  months.
- **Against the printed headline (2006-2018):** the rebuilt dose correlates 0.9995-0.9999 with the
  confidence indicator printed in the same release in every country; the largest gap is 0.75, the
  rounding of integer-printed balances before about 2012. (The card's 0.15 misread flag assumed
  one-decimal printing and fires on 460 integer-era months; the gaps never exceed rounding.)
- **Against the second print** (release m+1, column m): correlation 0.995-1.000.
- **Against today's file (W114's dose):** correlation 0.92 (IE) to 0.994 by country; mean level
  gaps as published minus today: ES -10.1, FI +3.3, DE +2.5, SE +2.0, IT -1.2, others within
  +-0.9. These are the Commission's later level corrections W114's review named; the
  within-country z-score absorbs a constant level shift.

## Result (the card's decision)

| Kill condition (any kills; kill-only) | Value | Kills |
|---|---|---|
| 1. b >= 0 | **b -0.430 % a month per SD** (-0.86 per 2 SD; W114 -0.44) | no |
| 2. DK t > -2 | **t -4.72** (2,294 rows, 2006-01 .. 2024-12; W114 -4.67 on 2,486) | no |
| 3. #284 joint null not met | t at the **0.5th percentile** of 1,000 shared-phase draws (W114 0.4%); null 5% quantile -3.10, 95% abs t 3.43; P(abs t >= 2) 0.305 | no |
| 4. rule (b) kills | in scope (acf1 0.943; 36 / 185 rows); STEP no (Delta_x -0.32 SD, break 2020-03); FLAG yes; does not act | no |

## Shown cells (not gating)

| Cell | b per 2 SD | DK t | rows |
|---|---:|---:|---:|
| W114's today's dose on exactly W114-AP's rows | -0.87 | -4.85 (null percentile 0.1%) | 2,294 |
| W114 as recorded | -0.88 | -4.67 | 2,486 |
| Missing months filled with the second print | -0.84 | -4.70 | 2,333 |
| Dose months 2006-01 .. 2018-12 only | -0.88 | -4.56 | 1,597 |
| Printed headline indicator, 2006-2018 | -0.89 | -4.61 | 1,603 |
| Earlier-dose calendars (spliced dose) | rank 1 of 41; median -0.23, 5% -2.05 | | |
| Each country alone | 10 of 11 with b < 0 (IT +0.29, t +0.66; IE -0.23, t -0.34 on 107 rows) | | |

## Reading

- The vintage makes almost no difference. On the same rows, today's dose gives t -4.85 and the
  as-published dose -4.72; the slope is the same to 0.01. Real-time seasonal adjustment and the
  later back-cast corrections are not what produced W114's pass. W114's review had already removed
  the seasonal factors (unadjusted balances, t -4.77); this check removes the revisions too.
- What it does not change: W114 was one cycle-dominated sample with about 27 effective
  country-years; its replication R114 (#480) has since killed it, so the vintage question is moot.
- The same-month link between dose changes and returns (Stambaugh direction, W114's review) is a
  property of the survey, not of its vintage; it is not re-checked here.

## Counting

No gate row, no new mechanism, no change to the bar (as R106-AK for R106). One `note` row in
`tries.md`. W114 itself is dead (R114, #480; W117 dead by R117, #491); this result neither revives nor strengthens it.

## What was seen before the card

The two index pages, the table layout of five sample releases with numbers masked, and a few
table lines of three samples printed while finding headings. During parser debugging (after the
card) a few raw table lines of one 2009 release were printed; no dose series was built and nothing
was fitted before the one run.

## Follow-ups

- None. Reusable for any later survey gate: the Commission's press-release archive gives
  as-published consumer (and business) survey balances by country from 2002, parser in
  `lib/sentimentvint1.py`.
