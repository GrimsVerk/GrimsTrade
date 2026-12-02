# Wide 32: `card-credit` reopened with an as-known ALFRED dose (W51, fails); four cross-country or non-US mechanisms scored, none gateable

Research run wide-32, 2026-12-02 (WIDER lane, from about 12:24 UTC). Branch `wide-32` (from
`main` 6dd3940), PR into `main`. Research only: fake money, keyless public data, no change to
the gym, the daily runner or the live strategies. Train only: no bar, vintage or event after
2025-10-31 is used (the shown latest-vintage cell uses the vintage of 2025-11-30, whose last
month is 2025-09).

**Count carried in** from `main` (6dd3940) = **114 / 29 / 45**. wide-31 (#245, W48-W49) and
patent-gate-1 (#244, W50) were open when this lane started; the count paragraph in
`gate-null.md` is re-based at merge if they land first.

Method as wide-21 .. wide-31 (wide-11 filters F1/F2, wide-10 points, keyless data, a duplicate
check; `research/gate-null.md` gates with gate-null-2's "both families" rule adopted by the
card). `[memory]` marks a literature fact not checked tonight.

## Part 1. W51 `card-credit`, reopened with an as-known dose

wide-30 parked Q2 `card-credit` (household finance, scored 4) because its script could not
reach FRED and the latest vintage is revised. Both are fixed now:

- **FRED and ALFRED answer scripts** with curl's default User-Agent (robots.txt read
  2026-12-02: `alfredgraph.csv` allowed, crawl delay 2 s).
- **ALFRED holds `REVOLSL` vintages from 1996-12-06.** One `alfredgraph.csv` request returns up
  to **12 vintages** (a first try with 30 per request silently returned 12; refetched). 29
  requests, 3 s apart, gave the series as known on the last calendar day of every month
  1996-12 .. 2025-10, plus 2025-11-30. Its last month was e - 2 in 346 of 347 months (e - 3
  once). The units changed from millions to billions on 2025-02-06; the dose is a log growth
  within one vintage, so the change does not matter.
- **Before 1996-12 there are no vintages**: the card uses the first vintage with one month of
  extra lag (L = e - 3) and says those values are not as-known (71 of 406 gate rows, and all of
  R51's rows).

Card: [`cards/wide-32.md`](cards/wide-32.md), pushed before any dose or return (50de364, 12:28
UTC). Code: `research/lib/wide32.py` (fetch, as-known dose, gate; pure functions tested offline
in `tests/test_wide32.py`; it reuses wide-28's row builder with the dose re-indexed to
m' = e - 1). Results: `research/results/card-credit.md`.

### Dry run (counts only, 12:32 UTC)

348 vintages. Dose defined for decision months 1974-04 .. 2025-10 (619, contiguous). **Gate rows
406 (1991-01 .. 2024-10)**, every shift defined. **Lag-1 acf 0.947**: the surrogate family
gates. |end - start| **0.95 SD**: **phase** surrogates, as the card says.

### What came out (one real run, 12:33 UTC)

**W51 fails (t -0.42; -t ranks 16 and 16 of 41). Dead.** After fast revolving-credit growth the
US market earned a little less, not clearly: b -12.4% over twelve months per unit of the dose
(-1.4% per SD, SD 0.112), t -0.42, 406 months 1991-2024. R51 not run.

| Cell (US Mkt-RF, % over months e+1 .. e+12, per unit of H; controls c12, c1, rv; NW 12, unless named) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-12.386** | **-0.42** | **406** |
| Horizon 3 months (NW 3) | -12.585 | -1.26 | 406 |
| Horizon 6 months (NW 6) | -21.783 | -1.19 | 406 |
| No controls | -15.769 | -0.55 | 406 |
| Without rv | -14.977 | -0.50 | 406 |
| As-known rows only (1996-12 .. 2024-10) | -34.825 | -0.96 | 335 |
| Latest-vintage dose (2025-11-30, L = e - 2) | -7.899 | -0.29 | 406 |
| Rows 1991-01 .. 2007-12 | -33.894 | -0.50 | 204 |
| Rows 2008-01 .. 2024-10 | -33.109 | -1.42 | 202 |
| Without rows 2008-07 .. 2010-12 | +6.661 | +0.21 | 376 |
| Without rows 2020-03 .. 2021-06 | -7.113 | -0.22 | 390 |

- **No cell is near -2.** The strongest (horizon 3 months, t -1.26; 2008-2024, t -1.42) are
  ordinary under either null.
- **What sign there is comes from 2008-10**, as the card feared: credit shrank for two years
  while the market crashed and rallied; dropping those rows turns b positive (t +0.21). Dropping
  the pandemic paydown also weakens it (t -0.22).
- **Revisions matter a little, not for the verdict.** The as-known dose gives t -0.42; today's
  revised series with a fixed two-month lag gives t -0.29. The as-known rows alone give -0.96.
- **The nulls.** Earlier-dose calendars: SD 0.96, none past |t| 2, 5/50/95% -1.57 / -0.02 /
  +1.34, a slow wave across k (k 69-81 near -1.5, k 95-103 near +1.3). Phase surrogates: SD 1.53,
  23% past 2, 5/50/95% -2.05 / +0.35 / +2.62. The true t sits in the middle of both.
- My guess (b negative, t -2.5 .. +0.5, middle-to-high ranks; pass 8%) matched.

Label: **fail** (gate-null: b < 0 holds, t > -2, ranks 16 and 16).

## Part 2. A new mechanism with a non-US or cross-country dose: scored, none gateable

Brief: a new field, preferably a non-US or cross-country dose (gate-family-1, #234: slow monthly
US doses have a high false-pass rate), not one of wide-31's activity-trace duplicates (flu,
overtime, vehicle miles, energy burden, quits).

**Step 1, the record.** Searched `research/` and `docs/` on 2026-12-02 for: current account,
imbalance, net foreign, balance of payments, terms of trade, carbon, lending standards, loan
officer, SLOOS, Chava, household credit, sovereign rating, credit rating, policy uncertainty,
consumer confidence, Schmeling, money growth, M1/M2, skyscraper, Bank of Japan, ETF purchase.
Already in the record: consumer sentiment (wide-20 P10), money growth (`liquidity` card,
macro-1), skyscrapers (wide-20, wide-28), policy uncertainty (cabinets, W41; FOMC dissent).
**Not found**: current account or any balance-of-payments variable, terms of trade, carbon
price, bank lending surveys.

**Step 2, scored (12:40-12:50 UTC, before any price was read).** Before the table: the ECB and
OECD robots.txt (below) and the coverage (first and last date, row count; no values) of 19
FRED current-account series.

| # | Mechanism (field) | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Status |
|---:|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---|
| V1 `deficit-premium` | a widening current-account deficit (against the country's own past five years) means dependence on foreign financing, a sudden-stop risk the country's equities must pay for: higher USD returns relative to other markets (international macroeconomics; Della Corte, Riddiough and Sarno 2016 for currencies `[memory]`) | pass (b) | with controls (deficits widen in booms) | 1 | 2 | 1 (equity version not known to be published `[memory]`) | 1 (about 19 countries) | 1 | 1 | -1 | **6** | **parked: data** |
| V2 `lending-standards` | banks tightening credit standards (net % in loan-officer surveys) predict lower returns (bank credit supply; Chava, Gallmeyer and Park 2015 `[memory]`) | pass (b) | with controls | 1 | 2 | 0 (published, US 1990-2011) | 1 if euro countries; 0 US only | 1 | 1 | -1 | 5 | **parked: data** |
| V3 `carbon-cost` | EU carbon-price jumps as a cost shock to carbon-heavy European markets (environmental economics) | **fail** (a public price, no flow or premium) | - | 1 | 2 | 1 | 1 | 1 | 1 | 0 | - | filtered (F1) |
| V4 `terms-of-trade` | commodity terms-of-trade shocks by country, slowly priced into the country's market (international trade) | **fail** (public prices; slow diffusion is neither a flow nor a premium) | - | 0 | 2 | 1 | 1 | 1 | 1 | 0 | - | filtered (F1) |

**Why V1 and V2 are parked, not gated.**

- **V1 data.** FRED's OECD MEI series `BPBLTT01<CC>Q188S` (current account, % of GDP,
  quarterly) exist for 19 countries but **all end in 2013-10 .. 2014-04**, and 13 of them start
  only in 1987-1997 (US, UK and Australia from 1960, Germany 1971, Switzerland and Norway
  1980-81). That leaves about 17 years for
  most countries and nothing after 2014. The OECD's own SDMX API (`sdmx.oecd.org`) answers
  scripts with a Cloudflare challenge, even for robots.txt. Not gated. A later lane could use
  IMF or national BoP files, if one is keyless, script-allowed and dated.
- **V2 data.** The ECB Data Portal (`data-api.ecb.europa.eu`, redirected to `data.ecb.europa.eu`)
  has euro-country Bank Lending Survey results, but its **robots.txt disallows `curl` and AI
  agents by name** (`ClaudeBot`, `anthropic-ai`, `GPTBot` and others). **Disclosure**: the
  lane's first robots.txt request got the 301 without following it and read no rules; two data
  requests went out before the redirected robots.txt was read (a wildcard BLS query: 404, no
  series; a series-key list: blocked with an HTML 400 page). No data were received; the two
  files were deleted. The US SLOOS alone (FRED, quarterly from 1990) is the slow US dose the
  brief asks to avoid, with no earlier years for a replication.

**For the lead.** Earlier lanes fetched from the ECB data API by script (`research/lib/eu1_data.py`,
`research/lib/eu8.py`). The robots.txt now disallows `curl` and AI agents: those fetchers should
not run again, and the eu-1 .. eu-8 caches stay local.

No W52 was gated, so the gate id W52 is unused.

## Family count and status

One mechanism added and closed (W51 `card-credit`, fails). The four Part 2 candidates are
parked (V1, V2) or filtered (V3, V4) and **not counted**; each has a `note` row in `tries.md`
and a line in `ideas.md`.

**Count:** carried in from `main` = 114 / 29 / 45; **after W51 = 115 mechanisms, 29 tested by a
strategy, none passed, 46 gates, three kill-only passes (W32, W36, W45), each killed by its
replication.** Family bar p < 0.10 / 115 = 0.00087. With wide-31 (W48, W49) and patent-gate-1
(W50) merged first it would read 118 / 29 / 49 (re-based at merge). Published effects tested
after publication: none new (Mian, Sufi and Verner's household-debt result is close but not the
same dose).

**Data terms.** ALFRED/FRED `REVOLSL` (Federal Reserve G.19, public domain; 29 vintage files,
1.5 MB); FRED `BPBLTT01<CC>Q188S` coverage for 19 countries (OECD data via FRED, 0.1 MB; only
dates were read); Ken French Data Library factors (cached 2026-11-12). Raw files are in the
local cache under `wide-32/` (about 1.6 MB); only statistics are committed.

Rows logged in `tries.md`: 1 `screen` (W51), 10 `robustness` (shown cells), 4 `note` (V1-V4).

**Engineering finding (not fixed here).** With a `local.toml` holding only `[cache] root` in
the worktree root (needed by `grimstrade.cache.cache_root` for the research scripts), 23 runner
tests (`test_run_daily`, `test_runner_faults`, `test_audit_data`, `test_golden_simulate`,
`test_intraday_wiring`, `test_reconcile_daily`) fail with "yahoo: blocked; stooq: blocked":
those tests read the repo's real `local.toml` instead of an isolated one. Without the file all
pass. The lane removed its `local.toml` before the final checks.

## Next

1. **Do not redo W51** with other windows, doses or horizons: t -0.42 on the as-known dose, and
   the sign rests on 2008-10.
2. **ALFRED's 12-vintage limit**: `alfredgraph.csv` returns at most 12 series per request
   without an error; batch 12 at a time.
3. **WIDER, cross-country**: V1 `deficit-premium` (score 6) needs a keyless, script-allowed
   quarterly balance-of-payments source after 2014 (IMF or national central banks); check
   robots.txt and dating first.
4. **DEEPER, cross-country**: the household-credit mechanism across countries (BIS total credit
   to households, quarterly, on FRED for about 40 countries) is Mian, Sufi and Verner's own
   design: a replication of W51's mechanism with many more independent episodes, not a new
   mechanism. It would need ALFRED vintages or a stated BIS release lag.
