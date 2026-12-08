# yields-hunt-1: open daily non-US government yields exist for five markets from 1974-1988 (three already on disk); month-end-bonds is PARKED (lead 2026-12-08): it fails F1

Data lane `yields-hunt-1`, 2026-12-08 (UTC, about 17:10-18:30). Branch `yields-hunt-1` (from `main`
625ac436). A data hunt only, for the `month-end-bonds` row of `ideas.md` (NEEDS-DATA in
`ideas-triage-1.md`: 30-52% power at the mechanism bar if open daily non-US government yields
exist). **No statistic, no card, no gate, no tries row.** No return, mean or test was computed on
any yield. Nothing was bought, no account made, nobody contacted. Sources whose status is unsure go
by labels Z1-Z7 here; their details are in the private notes (`<private_dir>/yields-hunt-1.md`).

## In plain words

Yes, open daily government-bond yields outside the US exist, and for long enough. Five markets
have daily data that start before the 1990s and are free to use for our kind of research: the UK
(Bank of England fitted curve, daily from 1979), Japan (finance ministry yields, daily from 1974,
10-year from 1986), Switzerland (central bank fitted curve, daily 1988-2025, plus an older daily
average yield 1942-2001), Canada (central bank zero curve, daily from 1986) and Germany (central
bank fitted curve, daily; its host only lets a browser in). Three of these are already on disk
from earlier lanes. The Swedish central bank's open database adds daily 10-year benchmark yields
for nine more markets from 1982-1990, but those come from a commercial vendor and are benchmark
bonds, whose yields jump when the benchmark changes. Spain's central bank has daily
transaction-based yields too (start not yet checked). No open total-return index was found;
returns would be built from the fitted curves.

The data are therefore not the blocker. The blocker is the idea: the month-end bond rally is a
calendar effect found after the fact, its dose form already died (W10), and it fails filter F1
(the dates, and through index extension the size, are public in advance). It is worth at most one
card, and only as a mechanism-only test, a "does the effect exist outside the US" check that
cannot become a pick, if the lead accepts that framing. Otherwise park it.

**Lead's verdict (2026-12-08, review of #481): PARK.** month-end-bonds fails F1 strictly (the
month-end dates and the index-extension sizes are public in advance), it was found after the
fact, and its dose form died as W10, so it can never become a pick. No card, not even a
mechanism-only one. `ideas.md` marks the row "PARK (lead 2026-12-08, yields-hunt-1)". The
source table below stays as the map of open daily non-US curves for any other bond idea.

## Method

For each host: robots.txt fetched once with a generic User-Agent and saved as returned (status,
final URL, content type and sha256 in the manifest; a block page is recorded as a block, not a
robots file); the two-tier rule applied (Tier 1: robots names Claude or AI agents with Disallow;
Tier 2: generic disallow or a host that refuses scripts). After a refusal no second try with
another User-Agent was made. Terms read on the host where robots allows, otherwise from search
results (marked). At most one small structure sample per source, fetched only where robots
allows: the Riksbank's series list, the last 64 KiB of the Bank of England daily archive (its zip
directory, to read the file names), the first 20 KB of the Bank of Spain daily file (column
headers), one Statistics Denmark table description. Held files were opened for structure only
(dates and missing-value counts, no yield statistic).

Cache: `<cache_root>/yields-hunt-1/2026-12-08/` (`robots/` 39 files, `files/` 6 samples,
`manifest.jsonl` with sha256; 0.8 MB in all). Nothing downloaded is committed.

## Ranked table (value for month-end-bonds)

Value = years of daily data in the index era (about 1990 on, when month-end index extension
flows exist), a long maturity, a fitted or constant-maturity curve (no benchmark jumps), terms
that allow our use, and whether an agent may fetch it.

| Rank | Source | Series | Daily from | Robots / tier | Terms (quoted or summarised) | On disk | Issues | Value |
|---:|---|---|---|---|---|---|---|---|
| 1 | Bank of England, GLC nominal curve (`glcnominalddata.zip`, 39.4 MB; 8 xlsx: 1979-84, 1985-89, 1990-94, 1995-99, 2000-04, 2005-15, 2016-24, 2025-) | fitted spot (zero) curve, 0.5-25 years and longer | 1979-01 (file names; first date not opened) | allowed (`User-agent: *`; only the IADB database paths are disallowed, not used) | Legal page: download "for personal use or internal use"; "typically grants permission for non-commercial re-use"; database data under the Open Government Licence. Yield-curve page: "there would be no objection to electronic storage" if used per those conditions; "data are subject to revisions" | month-end file and the current-month daily file (zc-curve-1); daily archive not yet | fitted curve smooths single bonds; re-fits can revise; very long end starts later | **high**: longest open daily curve in the index era; agent fetch allowed; never read daily by us |
| 2 | Japan, Ministry of Finance (`jgbcme_all.csv`) | constant-maturity JGB yields 1-40 years | 1974-09-24 (10y 1986-07; 20y+ later) | no robots.txt (404) | Notice page: Public Data License 1.0 (attribution) | **yes** (zc-curve-1, 2026-12-02) | read off a curve through selected coupon bonds, not true par; 0.5y missing | **high**: held, 40 years daily |
| 3 | Deutsche Bundesbank, daily term structure of listed Federal securities (Svensson; series `BBSIS.D.I.ZST.ZI.EUR.S1311.B.A604.R<nn>XX.R.A.A._Z._Z.A`, and the six daily Svensson parameters), plus daily yields of current Federal benchmarks (`BBSSY.D.REN.EUR.A640.000000WT<nnnn>.A`) | fitted spot curve 1-30 years | daily start not verified (monthly from 1972-09 `[memory; check]`; daily `[memory]` from 1997) | **Tier 2**: both hosts answer scripts with a bot challenge (HTTP 400, "Enodia Verification"); no AI agent named | Search results (host not opened): statistics "offered free of charge for reuse" with the source credited, not modified | no | a browser agent may fetch at most 15 named files: the six daily parameter series, or 10y and 20y daily spot | **high if fetched**: euro core market, index era |
| 4 | Swiss National Bank: data portal cube `rendopar` (daily Svensson parameters of the Confederation curve); historical file `histz_rd.n.xls` table 3.1 (daily average yield of Confederation bonds) | fitted spot curve; average yield to maturity of all Confederation bonds | 1988-01-04 to 2025-07-31 (cube as cached; published 2025-09-01, so it lags); table 3.1: 1942-01-05 to 2001-11-30 | allowed (`User-agent: *`, no disallow) | Copyright page (data-hunt-check-1): "may be saved, translated (with reference to the source), transmitted or used in other ways, for non-commercial purposes" | **yes** (zc-curve-1; data-hunt-check-1) | table 3.1: yield to maturity has values on 72% of days in 1942-49, about 95% in 1950-89, then stops (230 of 3,110 days in 1990-2001); the "total" column (bonds 5-12 years) runs 1980-2001; an average over a changing basket can jump when bonds enter or leave | **medium-high**: curve held; the 1942-1989 daily series is a pre-index placebo era, not a test era |
| 5 | Bank of Canada, zero-coupon curves (`/stats/results/csv`) | zero curve 0.25-30 years | 1986-01 (first rows empty) to 2026-11 | **Tier 2 now**: robots.txt answers 403 "Access Denied" to scripts (zc-curve-1 fetched it on 2026-12-02) | Search result of the terms page: "permits you to freely use, copy, distribute and transmit its website content", attribution required; third-party content excluded | **yes** (17 MB) | cannot be refreshed by script now | **medium-high**: held, index era |
| 6 | Riksbank SWEA (open per CoS 16:28) | Swedish benchmark yields 2/5/7/10y; foreign 10-year benchmarks DE, NL, GB, JP (1987), FR (1988), DK (1982), FI, NO (1990), euro area (1999); 5-year for several | 1982-1999 by series; series list fetched (117 series) | `api.riksbank.se` has no robots.txt (404); the main site disallows `*.xls` only | Riksbank: "freely available and may be further used without any special consent or agreement being required. Enter source, Sveriges riksbank and date"; 5 calls/min | SE 2/5/10, DE 5/10, GB 5, JP 5 (zc-curve-1) | every series lists a commercial data vendor as source; benchmark (on-the-run) yields jump when the benchmark bond changes, and those changes can fall near month ends | **medium**: wide, but benchmark jumps hit exactly the window the idea measures |
| 7 | Banco de España, daily interest rates (`ead002.csv`, dataset BDE-D-000026) | secondary-market yields of government bonds 1-2, 3, 5, 10, 15 years ("Conjunto del mercado"), computed from all market trades | file starts 1979-01-02; bond series start not verified | allowed (`datos.bde.es`, `www.bde.es`) | Terms: statistics "made available to the public free of charge, with open access and use"; cite "Source: Banco de España website" or "Own elaboration based on data from the Banco de España website" | header only (20 KB) | transaction averages, not a fitted curve | **medium**: periphery market, likely from the late 1980s |
| 8 | Norges Bank synthetic yields (`government-bonds-synthetic-business-day.xlsx`) | synthetic par yields 3/5/10y | 1985 to 2021-06 (discontinued) | main site allowed (`Crawl-delay: 5`); the **data host is Tier 1** (names ClaudeBot, anthropic-ai, Claude-Web, Claude-User) | not read (the main site's disclaimer page was not opened) | synthetic `.xlsx` yes (zc-curve-1, main site); the generic and zero-coupon API files are quarantined (below) | the generic/zero files came from the Tier 1 data host: quarantined 2026-12-08, kept, not used | **low-medium** |
| 9 | Reserve Bank of Australia, table F2 daily | government bond yields 2/3/5/10y | 1995 (RBA computed to 2013-05; a commercial source after) | **Tier 2**: robots.txt 403 "Access Denied" | Search result of the copyright page: CC BY 4.0 except third-party material (the post-2013 vendor data) | no | vendor-sourced after 2013 | **low-medium**: browser only, short open part |
| 10 | Danmarks Nationalbank via Statistics Denmark (`api.statbank.dk`) | daily table DNRENTD has policy and money-market rates only; bond yields only monthly (DNRENTM 1987-2012) | - | no robots.txt (404) | not needed | no | no daily bond yields | none (Denmark daily only via SWEA) |
| 11 | ECB main site | daily curves only through the data API host | - | main site allowed (`Crawl-delay: 5`); the data API host is Tier 1 | - | no | - | none for agents |
| - | Z1-Z7 | a central bank portal that needs a registered key (Z1); hosts that refused scripts or answered with a bot check, terms unread (Z2-Z6); a portal not checked for time (Z7) | - | - | - | no | - | unknown; see the private notes |

No open **total-return index** for any of these markets was found; the national index families
are vendor products. Returns would be built from fitted zero curves (exact for a zero-coupon
bond, roll-down included) or, for benchmarks, by duration approximation.

## What was ruled out or left alone

- No retry with a different User-Agent after a refusal (Bank of Canada, RBA and Z3 answered
  403; several hosts dropped the connection). Those are Tier 2: browser
  agent only.
- Tier 1 hosts: the Norges Bank data host and the Reserve Bank of New Zealand were touched for
  robots.txt only; the ECB data API host was not touched at all.
- Debt offices: the UK debt office (no robots.txt) and the German finance agency (allowed) were
  not searched further: the central banks' fitted curves cover their markets better.

## Is month-end-bonds worth a card?

(The lane's own assessment; the lead then PARKED the idea, see "In plain words".) At most one, and only as a mechanism-only test. The case for: daily fitted curves exist for
the UK (1979), Japan (1974/1986), Switzerland (1988), Canada (1986) and, through a browser fetch,
Germany, and none of these has been read at daily frequency by this project. The triage's 30-52%
at the mechanism bar is therefore reachable on data. The case against is strong. (1) F1 fails
strictly: month ends are public and the index-extension size is published, so a pass could
never become a pick, and the F1 waiver covers only information-class lanes. Unless the lead rules
that the effect is a liquidity premium (F1 (b)), it is filtered. (2) It was found after the fact
in US data, and its dose form (W10) died. (3) Non-US month ends fall on the same dates as the seen
US month ends, and government-bond returns are correlated across markets, so part of the "new"
data is the seen US effect again. The card would have to test the non-US excess over the US move,
or accept a smaller effective sample. (4) The mechanism (bond index rebalancing) predicts nothing
before index investing became large (about 1990), so pre-1990 daily data serve only as a placebo
era. If carded, the data set would be: the 10-year (and 20-year where it exists) zero-coupon
return over the last four sessions of each month against the other four-session windows, from
the Bank of England daily GLC curve, the Japanese finance ministry yields (bootstrapped as
zc-widen-1 did), the SNB daily Svensson curve and the Bank of Canada zero curve, 1990-2025,
with Germany added if the browser fetch succeeds. Pre-1990 years (UK 1979-89, Japan 1986-89,
Swiss average yield 1942-89) form the placebo era. The SWEA benchmark series only as a check,
because of benchmark jumps.

## Quarantine of the Norway data-host files (lead call, 2026-12-08)

The Norges Bank data host (`data.norges-bank.no`) names Claude agents with `Disallow: /` in its
robots.txt (Tier 1). Every file any lane had cached from it was moved (not copied, not deleted)
on 2026-12-08 into `<data root>/quarantine/2026-12-08/norway-host/`, with a `NOTE.md` there
(what, from where, why, date, original paths, sha256) and a pointer file in the original
folder. Precedent: the ECB data API host (CoS 11:42 UTC: cached files from a Tier 1 host are
kept, not used). What moved: 5 files, 1.38 MB, all from zc-curve-1's 2026-12-02 cache
(`no/`): the generic-yield API files (all tenors, monthly and business-day) and the 2-, 5- and
10-year zero-coupon API files. No other lane's cache held a file from this host (manifests,
source lists and file names searched); zc-widen-1's 2026-12-03 fetch was deleted at the time.
The two synthetic-yield workbooks in the same folder came from the main site (robots allows,
crawl-delay 5) and stay. **Any future use of the data-host series needs the owner's hand
download.** Effect: `research/lib/zccurve1.py` can no longer build Norway (it reads the
generic file from 2019-01 and the 2-year zero file); past results that used Norway are
reproducible only from the quarantined copies, which no agent reads for new work.

## Follow-ups

- WIDER (data, only for another bond idea; month-end-bonds is parked): the Bank of England
  daily GLC archive (39.4 MB, allowed); not done here (one structure sample per source).
- WIDER (data): CoS browser agent, Bundesbank: the six daily Svensson parameter series of
  listed Federal securities (or the 10y and 20y daily spot series), with the start date checked.
- Decided by the lead (2026-12-08): month-end-bonds PARKED (no card); Norway data-host files
  quarantined (section above).
- Lead: `zccurve1.py` Norway now fails at the missing files; Norway either leaves the
  zc-curve panel or waits for an owner hand download (the main-site workbooks end 2021-06).
