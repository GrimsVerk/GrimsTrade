# tankan-api-1: the Bank of Japan statistics API passes the source test (no key, anyone may use it, no rate number); it gives the TANKAN business-conditions DIs from 1974 (small manufacturers from 1967), quarterly, as first published, with no release dates; release dates exist online only from the March 2004 survey

Data lane `tankan-api-1`, 2026-12-08 (UTC). Branch `tankan-api-1` (from `main` e1ba0e5a), PR #463.
Follow-up of `inputs-wide-1.md` find 6. **Structure only**: series, codes, start and end
periods, frequency, release dates, breaks, and whether stored values match published ones
(printed as true/false, never as values). No return, no statistic on the data, no backtest, no
gate, no card, no tries row. While working out the layout of the 2009 break file, a few of its
rows were printed once to the agent's screen. Nothing from them is used or recorded here.

**Source.** Bank of Japan, BOJ Time-Series Data Search (`www.stat-search.boj.or.jp`), DB `CO`
(TANKAN), through its API (`/api/v1/getMetadata`, `/api/v1/getDataCode`), plus the TANKAN pages
on `www.boj.or.jp`. Credit as the Bank asks: "This service uses the API provided by the "Bank of
Japan Time-Series Data Search." The Bank of Japan does not guarantee the content of the
service." Source: Bank of Japan.

## In plain words

The API is free, needs no account or key, and its notice forbids only overloading it. Our use is
non-commercial research that republishes no data, so the source passes the test. One metadata
call and two data calls fetched all 372 business-conditions diffusion-index series: every
company size and industry, actual and forecast. Large manufacturers run from the May 1974 survey
to the September 2026 survey, 210 quarters with no gaps. Small manufacturers start in 1967.

Three things matter for any later test:

- **The API's dates are not release dates.** The "actual" DI is dated by the survey quarter. The
  "forecast" DI is dated by the quarter it forecasts, so the forecast filed for quarter Q
  appears at Q but was made one survey earlier.
- **The API holds no release dates.** The Bank's online archive of releases starts with the
  March 2004 survey. The March, June and September surveys came out 1-3 days after the survey
  month ended (one exception: September 2010, a day before). December surveys came out on 13-16 December, inside the survey month.
- **Values are the first published ones, and the series have breaks.** For large manufacturers,
  in every revision year checked (2004 and the seven regular sample revisions 2007-2026), the
  API holds the December figure as it was first released, not the restated one. Each
  sample-revision March therefore steps from the old sample to the new one. The 2004 redesign
  is a real break: size classes changed from employees to capital. The API joins both sides of
  it into one code, and every series carries the Bank's note that there is no continuity across
  it.

## Source test (2026-12-08)

| Test | Result |
|---|---|
| robots.txt | `www.stat-search.boj.or.jp/robots.txt` and `www.boj.or.jp/robots.txt` both 404 (re-checked today; each is the site's real "page cannot be displayed" HTML, not a redirect or block page). No rule. |
| Free for anyone, no account | Help page: "the Bank provides the Application Programming Interface service for BOJ Time-Series Data Search (API). This API is available for use by anyone and enables users to retrieve time-series data in formats such as JSON and CSV." No key parameter exists in the manual. Our requests went through with no key. |
| API terms ("Notice Regarding the Use of the API Service", `info/api_notice_en.pdf`) | Quoted below. Notice (I) and credit (II) apply when "a user releases a service which uses the API". We release no service. We still credit the Bank in this record. |
| Rate limit | No number stated. Notice III.3: "The Bank may limit access depending on the load status of the API." Notice IV: "Excessive access frequency or other acts that interfere with the operation of the API" are prohibited. Manual I.2: "Caution: Excessive access frequency may result in a restriction of access. Please avoid excessive requests." Manual II.4.(3): "ensure that there is sufficient interval between requests to avoid high-frequency access." Limits per request: 250 series codes, 60,000 data points (series x periods), 1,250 series codes per layer request. We kept at least 3 s between calls and accepted gzip, as the manual advises. |
| Reuse of content | BoJ copyright page (`www.boj.or.jp/en/about/copyright.htm`): "The information included in the site may be copied or reproduced with the exceptions below. When copying or reproducing, the source, the Bank of Japan, should be explicitly credited. i. The copying or reproduction of the content for commercial purposes. [...]" Commercial use needs permission. Ours is non-commercial, and we republish no data. |
| **Verdict** | **Passes.** Free, no account or key, terms allow non-commercial research that republishes no data. Raw files stay in the cache and are never committed. |

The API notice, verbatim except that the Bank's e-mail address is left out:

> When using the API (Application Programming Interface) provided by the "Bank of Japan
> Time-Series Data Search" (hereinafter referred to as the "API"), please follow the instructions
> below. The Bank of Japan may revise the instructions without prior notice to users.
>
> I. Notification on the Release of Services using the API. If a user releases a service which
> uses the API, please notify the Research and Statistics Department of the Bank of Japan about
> the service release via email, using the subject line provided below. We may contact you at a
> later date as needed. [address omitted] Subject: [Release of the service using the API]
>
> II. Credit. In releasing any service which uses the API, please clearly acknowledge the use of
> the API. Specifically, we kindly request the use of the following credit. "This service uses
> the API provided by the "Bank of Japan Time-Series Data Search." The Bank of Japan does not
> guarantee the content of the service." There is no specific requirement for the display
> location as long as it can be easily referenced by users of the service.
>
> III. Condition of the API Service Provision. 1. The API may be suspended or its performance may
> deteriorate without notice. 2. The Bank reserves the right to suspend the API and change its
> specifications without prior notice. 3. The Bank may limit access depending on the load status
> of the API.
>
> IV. Prohibitions. 1. Users shall not engage in any of following acts. Act of interference with
> regards to the operation of the API. Excessive access frequency or other acts that interfere
> with the operation of the API. 2. The Bank reserves the right to suspend the API to users if
> the Bank determines users are committing or are likely to commit any of the above-mentioned
> acts.
>
> V. Disclaimer. [liability for suspension, performance and services released by users]

If we ever release a service that uses the API (for example a public page fed by it), notice I
applies: write to the Bank and show the credit line. A research record is not such a service.

## Requests and cache

46 requests: 36 to `www.boj.or.jp`, 10 to `www.stat-search.boj.or.jp` (three of those to the
API). One of the 36 was a 301 redirect, so the manifest has 45 lines. None was refused or
rate-limited. 108.6 MB on disk, 99.1 MB of it the DB `CO` metadata JSON (166,513 series).
Cache: `<cache_root>/tankan-api-1/2026-12-08/`, with `manifest.jsonl` (path, url, bytes, sha256,
UTC time) and folders `robots/`, `terms/` (terms, manual, FAQ, explanation),
`meta/` (metadata; `selected.json`, `structure.json` and `release_dates.json` are computed by
our code), `data/` (two `getDataCode` JSON files), `release/` (archive pages and 15 Summary
PDFs) and `long/` (two break files). The extracted members of `long/dansa_tk3a.zip`
(`dansa_tk3a/`) and the `.txt`/`.utf8.html` reading copies are ours and are not in the manifest.
Code: `research/lib/tankanapi1.py`, never run by tests. Steps, in order: `manifest-existing`,
`extras`, `meta`, `select`, `data`, `summary`, `releases`, `breaks`, `release-dates`.

## What the API holds (DB `CO`)

- **Size.** 166,513 series: 65,848 annual (fiscal year), 61,296 half-yearly, 39,369 quarterly.
  Judgment-survey DIs are quarterly.
- **Business conditions DI.** 340 live series and 32 discontinued ones (industries dropped in
  the 2010 reclassification, "through December 2009"). All quarterly, unit "% points"
  ("favorable" minus "unfavorable", not seasonally adjusted). They are listed in
  `meta/selected.json`. Selection rule, fixed before any value was read: names containing
  "Business Conditions", minus the percentage-share and reporting-count series.
- **Code pattern.** `TK99F` + four industry digits (`0000` all industries, `1000` manufacturing,
  `2000` nonmanufacturing, others industries) + `0601GCQ` + one digit (`0` actual result,
  `1` forecast) + one size digit (`0` all, `1` large, `2` medium-sized, `3` small) + `000`.
  Large manufacturers: `TK99F1000601GCQ01000` (actual) and `TK99F1000601GCQ11000` (forecast).
  Financial institutions have their own codes from 2004.
- **Spans** (from the data, which match the metadata). None of the 372 series has a gap inside
  its span.

| Series | Actual from | Forecast from | Last (actual / forecast) | Quarters |
|---|---|---|---|---:|
| Large manufacturers | 1974 Q2 | 1974 Q3 | 2026 Q3 / 2026 Q4 | 210 |
| Large nonmanufacturers, large all industries | 1983 Q2 | 1983 Q3 | same | 174 |
| Medium-sized manufacturers; all enterprises, manufacturing and all industries | 1974 Q2 | 1974 Q3 | same | 210 |
| Small manufacturers | 1967 Q3 | 1967 Q4 | same | 237 |
| Large-enterprise manufacturing industries (17 old-classification lines) | 1974-1975 | | same, or through 2009 Q4 (discontinued) | |
| Industries added in the 2004 and 2010 reclassifications | 2004 Q1 / 2010 Q1 | | same | |

  Start years of the 340 live series: 1967 (24), 1974 (118), 1975 (6), 1983 (60), 1988 (14),
  1992 (8), 1993 (9), 1994 (1), 2004 (60), 2010 (40).
- **Dating.** Labels are year + quarter (`197402` = 1974 Q2). "Actual" is dated by the survey
  quarter. "Forecast" (conditions "three months hence") is dated by the quarter forecast. This
  holds against every March Summary checked (8 of 8: the March actual is at `YYYY01`, the March
  forecast at `YYYY02`) and against the Bank's 2009 break file. The forecast stored at Q is
  therefore known with the survey of Q-1.
- **API response.** JSON `RESULTSET` items with `SURVEY_DATES` and `VALUES` lists, plus
  `LAST_UPDATE` (for these series 2026-10-02, the September 2026 survey). Nothing gives the
  date a value was first released.

## Breaks and revisions

- **Judgment DIs are not revised** after release, except for corrections (explanation PDF:
  "data would not generally be corrected, for example, where responding enterprises revise their
  figures after the release").
- **2004 redesign (March 2004 survey).** Size classes switched from employees to capital, the
  sample grew from 8,204 to 10,562 firms, and the Principal Enterprises Tankan ended. Every
  series' metadata says: "There is no continuity between the figures up to the December 2003
  survey and those from the March 2004 survey." The FAQ (2-4) says: "these data series are
  treated as continuous in the "BOJ Time-Series Data Search," for the convenience of users."
  The 1974-2003 part of an API series is therefore the old All Enterprises Tankan on the
  employee-size basis, and the part from 2004 is the new survey, under one code.
- **Other design breaks.** Survey of nonmanufacturing greatly enlarged in 1983 (large
  nonmanufacturing series start 1983 Q2), larger samples in 1993, the 2010 industry
  reclassification (new codes from 2010 Q1, old ones end 2009 Q4), the 2018 change of
  stratification from employees to sales, and some items' calculation changes listed in the
  explanation (CP issuance 2014, exchange rates 2020; not business conditions).
- **Regular sample revisions** (March survey): 2007, 2010, 2015, 2018, 2022, 2024, 2026 (FAQ
  chronology). The March Summary of each such year restates the December survey on the new
  sample ("Figures are based on sample enterprises after the March [year] revision"), and the
  published quarterly "changes" use that restated December figure.
- **Which December the API stores** (`tankanapi1.py breaks`; large manufacturers, actual and
  forecast; true/false only):

| Revision | Restated Dec = original Dec (actual, forecast) | API = original (actual, forecast) | API = restated | March survey matches API |
|---|---|---|---|---|
| 2004 | no, no | yes, yes | no, no | yes |
| 2007 | yes, yes | yes, yes | yes, yes | yes |
| 2010 | no, no | yes, yes | no, no | yes |
| 2015 | yes, yes | yes, yes | yes, yes | yes |
| 2018 | no, no | yes, yes | no, no | yes |
| 2022 | no, yes | yes, yes | no, yes | yes |
| 2024 | no, yes | yes, yes | no, yes | yes |
| 2026 | no, yes | yes, yes | no, yes | yes |

  "Original" for 2007-2026 is the December Summary as released. For 2004 it is the old-basis
  block of the Bank's 2009 break file (`dansa/tk3a.zip`, `gq601101.txt`), because the December
  2003 Summary is not in the online archive. That file holds the old basis up to December 2003,
  then a marker line, then the new basis starting with the restated December 2003. So **the API
  holds first-release values at every revision checked**. A change across a revision quarter
  computed from the API (March minus December) mixes two samples. It differs from the published
  change in 2004, 2010, 2018, 2022, 2024 and 2026. Sizes of those steps were not computed. Only
  large manufacturers were checked: other sizes and industries are probably handled the same way
  but were not verified.

## Release dates

- **The API gives none.** The metadata carries `LAST_UPDATE` (the latest update only), and the
  manual says data appear "at around 8:50 a.m." on release day.
- **From 2004: the Bank's Summary archive** (`www.boj.or.jp/en/statistics/tk/gaiyo/<group>/index.htm`)
  lists the release date of every survey from March 2004 to September 2026 (91 surveys;
  parsed by `tankanapi1.py release-dates` into the cache's `meta/release_dates.json`). Days from
  the end of the survey month to release: March, June and September surveys 1-3 days after
  (median 1; one September survey, 2010, one day before the month ended). December surveys
  15-18 days **before** the month ended (released on 13-16 December). Release time is always
  8:50 a.m. JST, before the Japanese market opens. Dates for the next 12 months are announced around the
  end of June and December.
- **Before 2004: no online release archive was found.** Early surveys were in other months: the
  FAQ chronology dates surveys to May 1974, May 1983, Nov. 1989 ("corresponding to the present
  December survey") and Nov. 1993. That fits a February / May / August / November schedule
  `[memory: switched to March / June / September / December in the late 1990s; not verified]`.
  The API labels each survey by its calendar quarter either way. A safe dating rule for
  1974-2003: treat the survey of quarter Q as known at the end of the month after Q's last month
  (for example Q1 at the end of April). That is later than any release seen 2004-2026 and later
  than any old-schedule release. From 2004 use the archive dates. The finer alternative, the
  Bank's printed releases, would need a library, which is out of scope here.

## Older history outside the API

- **Principal Enterprises Tankan, business-conditions DI** (`long_syu/cdbf0040.txt`, discontinued
  after the December 2003 survey): by industry, actual and forecast, rows 1965 Q2 to 2003 Q4
  (forecast to 2004 Q1). It is a different, much smaller survey of major listed firms (524 firms
  at its 1957 start), not the large-enterprise series of the All Enterprises Tankan. It would add
  1965-1974 as a separate series and cannot be spliced onto the API series. The FAQ says this
  survey began in 1957. This file starts in 1965.
- **"Discontinuity in the Data" files** (`dansa/`, dated 2 April 2009): judgment-survey DIs with
  the old and new basis around the 2004 break (used above for the 2004 check).
- **Discontinued long-term series** (`long_zen/`): annual-projection items through December
  2003. Not fetched, as they are not judgment DIs.

## Value (data-value-1's terms; arithmetic on assumptions, not on the data)

TANKAN is a new **input** (business expectations of Japanese firms) read against prices we
already hold (Japanese equities in the 13-market monthly set). It adds no new market and no new
years of returns (data-value-1, "New kinds of input"). One market gives N_eff 1. Y about 52
(1974 Q2 to 2026 Q3, large manufacturers). At the mechanism bar (141 mechanisms, p < 0.10 /
141 = 0.00071, z 3.19, k 1.08): MDE80 IR 0.60. The chance to pass is 3% at a true annual IR of
0.2, 12% at 0.3 and 43% at 0.45 (Y 61 with the Principal Enterprises years: 4%, 15%, 53%). The
first-release-only part from 2004 (22 years) has MDE80 0.93. No pick-bar chance is worth
quoting. I know of no published IR for a TANKAN timing rule on Japanese equities, so the
plausible size is unknown. Label: **cleaner negatives only, unless the true effect is large**. The
channel, a business-cycle or counter-cyclical premium, is most likely W36's (output-gap)
mechanism, so a gate would probably be counted under it (the lead decides).

**No idea sketch was added to `ideas.md`.** It is not clearly worth one: one market, about 52
years, mechanism-bar chance at most about 12% at plausible sizes, and probably an existing
mechanism. If a later lane wants it anyway, the card's facts are here: large-manufacturer DI
actual (and forecast minus actual), API codes above, the "known" date per the release-date rule
above, and one level step at each sample revision.

Counts unchanged by this lane: 141 mechanisms, 30 tested by a strategy, 112 gates, family bar
0.10 / 141 = 0.00071 (from `gate-null.md` on main).

## Follow-ups (not done here)

- DEEPER (only if a TANKAN gate is ever queued): check the other sizes' and industries'
  revision-quarter handling the same way (Summary PDFs already cached for 2004-2026), and size
  the steps at each sample revision.
- DEEPER: the pre-2004 survey months and release dates (the switch from February / May / August
  / November), from the Bank's Japanese pages or printed releases. Until then use the
  conservative rule above.
- WIDER: the same API holds other judgment DIs (lending attitude, financial position, output and
  input prices, employment), firms' inflation outlook (from 2014) and the other BoJ databases
  (money stock, flow of funds, prices). Any of them can be fetched under this same source test,
  observing the 250-code and 60,000-point limits.
