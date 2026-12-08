# money-growth-1: money growth as a gate, dead on both legs (W106 `money-growth`: US M2 growth as first known, against its own past ten years, does not forecast the US market's next month, t +0.08, rank 10 of 41; R106: JST broad money in 15 other countries has the wrong sign, t -1.09, clean kill)

Lane `money-growth-1` (WIDER, desktop lead 2026-12-08; a new input class as a continuous dose,
the owner's theme "money supply"; inputs-map-1's sketch 4, PR #408), 2026-12-08 (UTC, about
00:30-01:10). Branch `money-growth-1` (from `main` 8b0850b), PR #411 into `main`. Research only:
fake money, keyless public data, no change to the gym, the daily runner or the live strategies.
Train only: no dose month after 2025-08, French data read to 2025-10.

- **Downloads 0.72 MB** to `<cache>/money-growth-1/phil/2026-12-08/` (not committed;
  `research/lib/moneygrowth1_fetch.py`): the Philadelphia Fed Real-Time Data Set M2 file
  (`m2QvMd.xlsx`; quarterly vintages 1971Q2-2026Q4 of monthly M2, the Federal Reserve Board's
  H.6 numbers as known). robots.txt of `www.philadelphiafed.org` read 2026-12-08 (`/api/`,
  error pages and search disallowed); the site's terms read 2026-12-08: content "may be used for
  informational, educational, and research purposes only", no clause on caching or scripted
  access. Generic User-Agent. Two documentation PDFs (60 KB) read in the lead's scratch folder.
- **No FRED or ALFRED file read or fetched** (fred-exit-1, PR #406: no new use of cached FRED
  data); the cached ALFRED `M2SL` vintages were not opened. **No Yahoo file and no request to
  any Yahoo host.** Cached: French factors (`snaps.FRENCH_PIN`), JST R6 (CC BY-NC-SA 4.0;
  statistics only).
- Card [`cards/money-growth-1.md`](cards/money-growth-1.md), pushed before any number (4922e7d,
  00:44:47 UTC). Before it only coverage was printed: vintage labels, first and last observed
  month, counts, lags, the JST header.
- Code `research/lib/moneygrowth1.py` (W106 through wide-28's monthly design and `wide55.Gate` /
  `run_gate`, as W96-W102; R106 through `jstgates1`'s W39 machinery), offline tests
  `tests/test_moneygrowth1.py` (9).
- Output [`results/money-growth.md`](results/money-growth.md) (W106),
  [`results/money-growth-jst.md`](results/money-growth-jst.md) (R106); dry run
  [`results/money-growth-1-dry.md`](results/money-growth-1-dry.md), pushed 1a11d9e before the
  real run. One dry run, one real run. After the real run only two labels in the R106 output
  were rewritten into money-growth terms (the verdict's "b >= 0" of jstgates1's -d feed, and the
  feedback cell's name); no number changed and nothing was re-run.

**Count carried in** (`gate-null.md` on `main` 1cfb647, recounted): **137 mechanisms, 29 tested
by a strategy, none passed; 100 gates, six kill-only passes (W32, W36, W45, W53, W73, W99), five
killed by their replications, W99 pending R99; bar 0.10 / 137 = 0.00073.**

## Why this lane (the lead's waiver)

Money supply had been tried once, as the yes/no `liquidity` switch (real M2 growth below zero,
six assets since 1994; dead, `macro-1.md`). wide-11's F1 filter would reject a public monthly
number; the lead waived F1 for this information-class lane and kept the placebo gate and the
family bar. The card states the channels that could let a public number predict a month ahead:
a countercyclical risk premium, slow diffusion of a low-attention release, portfolio-balance
spill-over of excess money, and limits to arbitrage on a market-timing bet. Predicted sign b > 0
from the excess-liquidity papers (Baks and Kramer 1999 and others, memory-based priors on the
card); the efficiency papers (Rozeff 1974, Cooper 1974) and the inflation-proxy reading (Fama
1981) predicted zero or b < 0.

## W106 `money-growth` (US, real time)

Dose D(m): in the newest Philadelphia Fed M2 vintage dated no later than the middle of month m+1
(vintage YYQn dated the 15th of the quarter's middle month) that holds the whole window, with L
its last month: the 12-month log growth g(L) in percent minus the mean of g over the previous 120
months. Rows using the 1981Q1 and 1981Q2 vintages (short history) fall back to 1980Q4, as carded.
Outcome French Mkt-RF of month m+2; controls c12, c1, rv; NW 2; 529 rows 1981-08 .. 2025-08.

| Item | Value |
|---|---|
| Dose | 632 months 1973-01 .. 2025-08, no gap; SD on gate rows 3.93 pp; lag-1 acf 0.971; end gap 1.13 (IAAFT gating, phase shown) |
| corr with controls | c12 +0.06, rv +0.30 |
| **b, t** | **+0.0039 % per pp (+0.015 % a month per SD), NW t +0.08** (predicted b > 0) |
| Rank, 41 earlier-dose calendars (k 25..103) | **10** (shifted median -0.43, SD 0.75, 5-95% -1.85 .. +0.88) |
| Rank, 41 IAAFT surrogates (gating) | **25** (median +0.21, SD 0.72) |
| Rank, 41 phase surrogates (shown) | 20 (median -0.07, SD 0.91) |
| Regime lines (2004-01, 2009-01) | no flag |
| **Verdict** | **FAIL** (t far below +2; ranks 10 and 25) |

Shown cells (not gating): 12-month horizon t -0.37; no controls +0.42; rows 1981-08 .. 1993-12
(years no money test used) +0.02 (149 rows); rows 1994-01 .. 2025-08 (`liquidity`'s years) +0.06
(380 rows); today's vintage on 1970-01 .. 1993-12 (the sketch's years, revised data) -0.17 (288
rows), on the gate rows +0.28; without 2020-03 .. 2021-12 -1.11; without 2008-09 .. 2009-06 -0.26;
raw 12-month growth (not demeaned) +0.21.

Reading: there is no money-growth signal for next month's US excess return in any cell. The seen
history of 2020-2023 (an M2 surge, then the first annual fall, with the market up then down),
which leaned toward b > 0, shows as the gap between the full rows (+0.08) and the rows without
2020-03 .. 2021-12 (-1.11): one episode, not a pattern. The shifted null sits a little below zero
(median -0.43; rho_k of -0.1 to -0.2 at k 25-45 months), so the dose's own slow cycle is not
what keeps the true t near zero.

## R106 `money-growth` on JST (15 countries other than the US)

Dose d(i, t) = 100 ln growth of broad money (`money`) minus its mean over t-10 .. t-1
(hyperinflation years left out), z-scored per country 1880-2019, clipped at +/-4; used for the
log equity excess return over bills of year t+2; controls the market's own return of t+1, its sum
over t-1 .. t+1 and `eq_dp` of t+1; country dummies; Driscoll-Kraay t by year, 2 lags; outcome
years 1925-2020 without 1939-1946. The card expected 17 countries; JST R6 has no equity or bill
returns for Canada and Ireland, so 15 remain (noted in the dry run before the real run).

| Item | Value |
|---|---|
| Rows | 1,095 (AUS 84, BEL 31, CHE 62, DEU 65, DNK 88, ESP 77, FIN 81, FRA 70, GBR 88, ITA 76, JPN 75, NLD 65, NOR 88, PRT 57, SWE 88); dose acf1 +0.50 |
| **b, t** | **-0.0128 log excess return per SD, DK t -1.09** (predicted b > 0: wrong sign) |
| Rank, 41 earlier-dose calendars (k 5..44 years) | **32** from the predicted side (null SD 1.19, median -0.14 sign-adjusted) |
| AR bootstrap under H0 (B 199) | p 0.870 |
| Phase surrogates (shown) | rank 37 of 41 |
| Halves | outcome years to 1970 +0.61 (388 rows); from 1971 -1.43 (707 rows) |
| **Verdict** | **KILL (clean): b <= 0 for money growth** |

Shown cells (sign-adjusted): no controls t -1.58; dose one year older -2.54; narrow money
(`narrowm`) -0.96 (rank 33 of 41); without suspect periods -1.00; common rows -1.04 (rank 31);
2 of 15 countries with a positive own slope; government bond excess return as the outcome -2.17;
money growth of year s on the market return of year s +1.25, on that of year s+1 -2.06.

**Post hoc (not carded, not a gate; do not redo as a test on these data):** the replication's
cells lean toward the opposite reading. Faster money growth than the country's own norm goes with
lower later excess returns on stocks (dose one year older, t -2.54) and on government bonds (t
-2.17), the sign of the inflation-proxy story (Fama 1981). These are shown cells on a design
whose gate already failed; a test of that reading would need its own card and unseen data.

## Lead's ruling on the vintage source (Desktop lead 2026-12-07, after review)

**The Philadelphia Fed Real-Time Data Set is an allowed vintage source.** It is the Federal
Reserve Bank of Philadelphia's own product, published under its own terms, not FRED content, so
fred-exit-1's quarantine of cached FRED / ALFRED files does not reach it. The terms clause the
lane read before the fetch (the site's "Online Terms of Use and Privacy Notice", read
2026-12-08): "The content provided on this website may be used for informational, educational,
and research purposes only"; no clause on caching or scripted access; robots.txt disallows only
`/api/`, error pages and search. Use stays research only, raw file never committed, the Federal
Reserve Bank of Philadelphia cited. W106 stands as a real-time gate.

Background (as the lane recorded it): fred-exit-1's ruling, relayed after the real run, was to
take M2 first-release values from the Board's own H.6 archive, or, without an allowed vintage
source, to card the test on today's vintage with "revised data" as a Limit.

- **No FRED or ALFRED file was opened, computed from or fetched at any point** (the cached
  `M2SL` vintages were never read). Nothing had to be discarded.
- The Philadelphia file's high-frequency source is the Board's H.6 release (deep history from the
  Board's money stock revisions), collected as known on the 15th of each quarter's middle month.
- **The Board's own H.6 pages were checked after the message** (2026-12-08, about 01:10 UTC):
  `www.federalreserve.gov/robots.txt` returns the site's "page not found" page (no rules
  published); the H.6 landing page links only the current release and a data package
  (`FRB_h6_xml.zip`, today's vintage), with no dated archive list. Dated release pages exist only
  for recent decades `[memory: from about 1996]`, so they cannot give first-release values for the
  1970s-1980s that the gate's earlier-dose calendars need.
- No re-run on another source (switching source after the gate numbers were seen would be a
  second try at the same question).

## Verdicts

- **W106: FAIL.** US M2 growth as first known, against its own past ten years, does not forecast
  the next month's US excess return (t +0.08; ranks 10 and 25 of 41).
- **R106: clean kill.** The same dose on JST broad money in 15 other countries has the wrong
  sign (t -1.09; rank 32 of 41; bootstrap p 0.87).
- Money supply as an input is now tested in three forms (the `liquidity` switch, a real-time US
  gate, a 15-country annual panel); none shows the predicted effect. Nothing changes in the book.

## Limits

- **Gating years.** The sketch wanted 1959-1993 gated with real-time values. The first M2 vintage
  with ten years of history is 1973Q1 and the 40 earlier-dose calendars move the first row to
  1981-08, so the gate covers 1981-2025, including the years `liquidity` used and the 2020-2023
  history seen before the card. The 1981-1993 cell (+0.02) and the revised-data 1970-1993 cell
  (-0.17) cover the unused years only as shown cells.
- **Vintage frequency.** Quarterly vintages make D a step that can be up to about five months old
  (the newest month in a vintage is one or two months before its dating month). Monthly H.6
  releases would give a fresher dose; the Philadelphia file is the only allowed real-time source
  found (fred-exit-1 rules out ALFRED; the Board's web archive is short `[memory]`).
- **Nominal only.** No as-known CPI was used (the brief's nominal dose); real money growth is
  not a cell. The 10-year demeaning removes slow inflation trends, not inflation surprises.
- **Definitions.** M2 was redefined in 1980; each vintage is used in its own definition, so the
  demeaned growth is consistent within a vintage, not across the 1980 break.
- **Power.** A dose with acf1 0.97 over 529 months carries roughly 8 independent observations
  (T(1 - rho)/(1 + rho)); the gate could only ever be kill-only. R106's annual dose (acf1 0.50)
  carries far more, and it is the leg with the wrong sign.
- **JST.** 15 countries, not 17 (no Canadian or Irish equity returns in R6); whether `money` is a
  year-end or an average stock is not stated, hence the t+2 timing, which costs power if any
  effect is fast; the per-country z-score uses the full span's mean and SD (a scaling
  look-ahead, as W39; the mean is absorbed by the country dummies).
- **Sources.** Philadelphia Fed data used for research only, as its terms allow; raw files never
  committed. JST R6 CC BY-NC-SA 4.0: statistics only. Literature priors on the card are from
  memory, marked `[memory]`; no paper was re-read in this lane.

## Counting

- Card's proposal: W106 new (money growth as a priced liquidity state: the portfolio-balance and
  excess-liquidity channel; the dose is the banks' monetary liabilities, not their lending or
  their asset mix); reviewer options W99's mechanism (bank balance sheets) or W51's (credit
  cycles); R106 proposed as no new gate.
- **Lead's calls (Desktop lead 2026-12-07, after review, reversible by the owner):** W106 counted
  **new** (money growth as a priced liquidity state; distinct from W99's bank-portfolio
  composition and W51's credit cycles). **R106 counts as one gate** (no mechanism), consistent
  with R64 (`gate-null.md`, "Count after R64": "82 gates (main's 81 plus R64)", under W64's
  mechanism) and R99. No follow-ups in this class; the post hoc JST bond lean is noted only.
- **Count on `main` after W103 and W104 (wide-62, #394: 137 mechanisms, 102 gates): 138
  mechanisms, 29 tested by a strategy, none passed; 104 gates (plus W106 and R106), six kill-only
  passes (W32, W36, W45, W53, W73, W99), five killed by their replications, W99 pending R99;
  family bar 0.10 / 138 = 0.00072.** If #410 (W105) or #405 (R99) merges first, its gates add to
  this count (for example 139 / 106 / 0.10 / 139 = 0.00072 after both, with W105 new).

## Follow-ups (not done here)

- None in this class as a single-series US or annual JST gate: do not redo with other aggregates
  (M1, M3, the monetary base), windows, deflators, horizons or countries.
- The post hoc inflation-proxy lean (money growth before lower stock and bond excess returns in
  JST) would need its own card and data unseen here (for example a non-JST panel); low prior, not
  queued.
- If a monthly real-time M2 source appears that the terms allow (monthly H.6 vintages), the
  vintage-staleness limit above could be closed; it would not change the verdicts' sign.
