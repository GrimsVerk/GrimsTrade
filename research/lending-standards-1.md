# lending-standards-1: banks' net tightening of lending standards (US and Japanese loan-officer surveys, dated by release) does not forecast the next quarter's equity excess return: t -1.31, bootstrap p 0.11; gate W115 fails

**Verdict: FAIL.** Pooled over the US (1990-2025) and Japan (2000-2025), more net tightening
went with a lower next-quarter excess return (b -1.02% per country-SD), as predicted, but the
Driscoll-Kraay t is -1.31 (needs -2) and the joint block bootstrap p is 0.113 (needs 0.049). Only
the earlier-dose calendar condition held (rank 2 of 41). In the US years after the published
sample (2012-2025) the sign turns (t +0.86). Rule (b) is out of scope in both countries (dose
acf1 below 0.9). Nothing changes in the book.

Gate **W115** (label `WLS` on the card; the lead assigned the number at review).

Lane `lending-standards-1`, 2026-12-08 (UTC). Branch `lending-standards-1`, PR #476. Card
[`cards/lending-standards-1.md`](cards/lending-standards-1.md), pushed before any number
(fca43972; amendment before any number 37f79e3f). Code `research/lib/lendstd1.py` (gate),
`research/lib/lendstd1_fetch.py` (fetch); offline tests `tests/test_lendstd1.py` (10); dry run
[`results/lending-standards-1-dry.md`](results/lending-standards-1-dry.md) pushed before the real
run (e955608b); result [`results/lending-standards-1.md`](results/lending-standards-1.md). One
real run: `uv run python -I research/lib/lendstd1.py real` (single process).

## In plain words

Banks tell their central bank each quarter whether they have made it harder to borrow. A
published paper found that when US banks tighten, US stocks do worse over the next quarter. We
tested that on the US and Japan together, using only what was public at the time: each survey
counts from the day it was released (or later, where the release date is not known). The
direction was the published one, but the effect was too weak to tell apart from chance, and in
the US it went the other way after the paper's sample ended. Canada's survey could not be used
yet: its data may be read by script, but the dates it was released are on pages that refuse
scripts.

## 1. Terms and robots (read 2026-12-08, quoted)

All three sources are free, need no account, and allow our use (non-commercial research, no
data republished). They are open and named here. No private source and no Z-label are needed;
nothing went to the private notes. Raw files stay in the cache and are never committed.

| Source | robots.txt | Terms (verbatim) | Route | Verdict |
|---|---|---|---|---|
| Federal Reserve Board, SLOOS | `www.federalreserve.gov/robots.txt`: the site's "Page not Found" page (404), no rules | https://www.federalreserve.gov/disclaimer.htm: "Unless otherwise indicated, information on Board's website is in the public domain and may be copied and distributed without permission. Please cite to the Board as the source of the information." The page has no rule on automated access. | release data package `FRB_SLOOS_xml.zip`; 123 release pages (3 s apart) | open (public domain; cite the Board) |
| Bank of Japan, Senior Loan Officer Opinion Survey on Bank Lending Practices at Large Japanese Banks | `www.boj.or.jp` and `www.stat-search.boj.or.jp`: both the sites' own 404 pages, no rules | The API notice and the copyright page, quoted in full in `tankan-api-1.md` (#463): "This API is available for use by anyone"; prohibited: "Excessive access frequency or other acts that interfere with the operation of the API"; copyright page: "The information included in the site may be copied or reproduced with the exceptions below. When copying or reproducing, the source, the Bank of Japan, should be explicitly credited. i. The copying or reproduction of the content for commercial purposes. [...]" | BOJ Time-Series Data Search API, DB `LA05` (1 metadata and 1 data call); the release list and three notices | open (non-commercial; credit: "This service uses the API provided by the "Bank of Japan Time-Series Data Search." The Bank of Japan does not guarantee the content of the service.") |
| Bank of Canada, Senior Loan Officer Survey | A script gets 403 ("Access Denied", the CDN's block page) for `/robots.txt` and for the SLOS page; read through the web-fetch tool, the file is `User-agent: *` / `Disallow: /wp-admin/` / `Allow: /wp-admin/admin-ajax.php` (no rule naming AI agents) | https://www.bankofcanada.ca/terms/ (read through the web-fetch tool): "the Bank permits you to freely use, copy, distribute and transmit its website content under the following terms:" 1.1 "You must attribute the Bank of Canada as the source of the content, and indicate if changes were made."; 1.2 "You must exercise due diligence in ensuring the accuracy of any content you reproduce."; prohibited: "Circumvent such limit or limits imposed by the Bank with respect to the number or frequency of requests made to a Bank Site, including the retrieval of financial data and information using Bank of Canada services (e.g., the Valet API)." | Valet API (answers scripts, 200): group `SLOS` and three series, 4 calls | data open (attribution); the **pages are tier 2** (they refuse scripts): no release dates read by script |

Two-tier rule (CoS 16:57 UTC): no host here names Claude or AI agents (no tier 1). The Bank of
Canada's web pages refuse scripts (tier 2): the fetch script's one request each for
`/robots.txt` and the SLOS publication page got the CDN's 403 block page (397 bytes, no content;
kept as `robots/boc-slos-probe.html`), and no other page was requested by script; only its
robots.txt and terms page were then read once through the web-fetch tool to settle the source
test. No Canada value enters the gate or any shown cell.
Its Valet API, which its terms name as a service for retrieving data, answered normally.

## 2. Release dates (as known)

- **Japan:** the Bank's release list gives one date for each of the 107 rounds (April 2000 ..
  October 2026); they map one to one, in order, onto the API's quarters (107 of 107 survey
  months fall in the API quarter). Releases come 16-30 days after the survey quarter starts.
- **US:** the Board's list links 123 release pages (January 1997 .. October 2026; three
  quarters have a special second survey: 1998 Q3, 2001 Q1, 2020 Q3). The pages print no release
  date, only "Last update" and, from 2009, "responses were due by". Per the card's amendment:
  last update when within 75 days of the due date (61 gate rows); due date + 60 days for one
  page edited a year later (the April 2018 survey); otherwise (no due date printed: every page
  before mid-2009, the September 2020 special) the conservative rule, the last day of the month
  after the data quarter (79 gate rows, including all 27 rounds of 1990-1996, which have no page
  online). The later date wins where a quarter has two surveys. Check: no dated release came
  later than the conservative rule (0 of 120 quarters), so the 1990-1996 rows stay in the gate.
- **Cost of the conservative dates:** for 1997-2009 the Board's pages show releases about
  1-2 months after the quarter starts, but the rule dates them about 4 months after (median US
  lag 119 days from quarter start, against 21 days for Japan). The US outcome window therefore
  starts about two months later than in Chava, Gallmeyer and Park's quarterly design for most
  pre-2009 rows. This is the price of not using a date we cannot show; it may cost power if the
  effect is short-lived.
- **Canada:** the Bank's publication series started in 2008 (volume 1; "Vol. 10.1, 3 April
  2017" in a search result), so earlier rounds were not public when surveyed; the dated release
  list sits on pages that refuse scripts. The leg waits for the CoS browser agent.

## 3. The test (as carded)

Dose: US `SUBLPDCILS_N.Q` (net % of domestic banks tightening standards on C&I loans to large and
middle-market firms); Japan minus `DLLSLPPB` (BoJ DI for credit standards, large firms; positive
DI means easing), each divided by its SD over the country's gate rows. Outcome: the country's JKP
capped-value market excess return (USD, %) over the three months after the release month.
Controls: c12 and rv per country (country slopes), country intercepts, one common b. DK t by data
quarter, 2 lags. 243 rows: 141 US (1990 Q2 .. 2025 Q2), 102 Japan (2000 Q2 .. 2025 Q3).

Dry run (before the real run): US dose SD 23.6 points, acf1 0.859, n_eff 23.2, corr with c12
-0.60 and with rv +0.53 (banks tighten after falls and in turbulence: F2 matters); Japan SD 4.2
DI points, acf1 0.737, n_eff 14.0, corr with c12 -0.34, with rv -0.02. The two doses correlate
+0.36 on 101 shared quarters. Effective N: about 23 + 14 = 37 independent dose observations,
less than that jointly (they co-move).

## 4. Results

| Gate condition | Needed | Got |
|---|---|---|
| sign of b | b < 0 | **b -1.021** (% per country-SD) |
| DK t | <= -2 | **-1.31** (fail) |
| joint earlier-dose calendars, k 8..47 quarters | rank <= 2 of 41 | **2** (placebo median +0.32, min -1.43, max +2.25) |
| joint block bootstrap under b = 0 (999, blocks 4, seed 1161) | p <= 0.049 | **0.113** (fail; t* 5% quantile -1.82) |
| rule (b) per country (kill-only) | - | out of scope in both (acf1 0.859 / 0.737 < 0.9); STEP no, FLAG no in both |

**Verdict: FAIL.**

Regime lines (descriptive): US dose post-2008 shift -0.10 SD, outcome +0.24 SD, no flag; Japan
+0.63 / +0.31, favours b > 0, no flag. Pre-window gap n/a (each dose starts with its gate rows);
shifted median t +0.33 (US) and +0.19 (Japan).

Shown cells (not gating; as fixed on the card):

| Cell | b per SD | t | n | calendar rank of 41 |
|---|---:|---:|---:|---:|
| 1. US alone | -1.525 | -1.09 | 141 | 3 |
| 1. Japan alone | -0.568 | -0.58 | 102 | 5 |
| 2. US from the January 1997 survey | -1.584 | -0.92 | 114 | 6 |
| 3. US 2012 Q1 on (after the paper's sample) | +1.613 | +0.86 | 54 | not computed |
| 4. Pooled, no controls | -0.525 | -0.67 | 243 | 6 |
| 5. US, French Mkt-RF outcome and c12 | -1.240 | -1.13 | 141 | 4 |
| 6. Pooled, without 2008-09..2009-06 and 2020-02..2020-06 windows | -0.808 | -1.26 | 230 | 1 |
| 7. US small firms + Japan large | -1.064 | -1.23 | 243 | 2 |
| 7. US large + Japan medium-sized | -0.861 | -1.11 | 243 | 5 |
| 7. US large + Japan small | -0.947 | -1.25 | 243 | 3 |
| 8. 12-month horizon, DK 4 | -0.789 | -0.56 | 237 | 11 |

Reading: every cell but the post-publication US one points the predicted way, and none comes
near t -2. The sign is consistent with Chava, Gallmeyer and Park; its size is not distinguishable
from zero on as-known dating, two countries and the controls. The unseen US years (2012-2025)
go the other way. Japan alone adds little (t -0.58). No cell is a gate.

## 5. Tests and checks

- `tests/test_lendstd1.py` (10, offline, synthetic): conservative date rule; release-page rules
  (update / due+60 / quarter); the later survey of a quarter wins; BoJ list parsing; rows start
  after the release month; DK variance equals HC0 with no lags and sums scores within a slot;
  a planted slope is recovered and the calendars shift jointly (rank 1); bootstrap blocks stay
  inside the shared range and the bootstrap is seeded. `tests/test_no_downloaded_data.py`
  passes. ruff, ruff format and mypy (tests) pass.
- Code fix before the real run, found in the dry run (no dose-outcome number seen): the survey
  month was first read from page titles, and some 2004 and 2013-2015 titles name the wrong
  month; the code now maps each page by the Board's own list label, as the card says. After the
  fix every 1997-2026 data quarter has a page, and no release is later than the conservative
  rule.

## 6. Count (lead's call at review)

The card proposed a new mechanism (bank credit supply as a cash-flow signal), with W39 / W38's
premium as the reviewer's option. **Lead's call: W115 is +1 gate and +1 new mechanism, bank
credit supply as a cash-flow signal.** W39 `bank-capital-premium` (jst-gates-1) reads bank equity
capital over decades, not credit supply; W38 is consumption. The review searched `research/` for
lending standards, credit supply, SLOOS and senior loan officer: no earlier gate tests either;
the loan-officer surveys were only screened and parked (wide-32 V2, wide-33, wide-44, wide-59
S6). The nearest gated idea, W99 `bank-safe-share` (wide-60), reads banks' safe-asset share of
bank credit as intermediary risk appetite with a premium sign (b > 0), a different input and
channel. No kill-only pass. The count section is left to the summary lane, which recounts on
main after W113 (#453, under W36's mechanism) and W114 (sentiment-eu-1, new). The Canada
replication leg is not needed (Canada may run as a shown cell once its release dates are on
disk).

Review note on times: the card and its amendment state writing times ("from about 17:20", "about
17:50 UTC") later than their commits (fca43972 at 17:14:13 UTC, 37f79e3f at 17:15:31 UTC); the
commit and push times govern. Order on the branch: card, amendment, code and dry run (e955608b,
17:19:29), then the real run (results written 17:19:36); the title-parsing fix (section 5) was in
the code before its first commit, so git cannot show it separately; the record's statement that no
dose-outcome number was seen before it stands as the lane's word.

## 7. Data and requests

Cache `<cache_root>/lending-standards-1/2026-12-08/`, `manifest.jsonl` (144 lines, path, url,
bytes, sha256, UTC time), 7.5 MB: `robots/`, `fed/` (data package, landing and about pages, 123
release pages), `boj/` (metadata, data, release list, notices), `boc/` (Valet group and three
series). About 145 requests in all, at least 3 s apart per host, generic User-Agent, no contact
address. No Yahoo request, no P8 file, no private source. JKP and French files read from the
existing snapshots.

## 8. Follow-ups

- **Canada (shown only now):** the CoS browser agent saves the Bank of Canada's SLOS release list
  pages (tier 2, a few named pages: the publication list from 2008 and the release notices from
  2020); then the card's Canada leg runs as a shown cell. It cannot rescue W115 (the gate failed).
- Do not redo with other series, dates, horizons or countries; the post-2012 US sign is the
  forward test's answer so far.
