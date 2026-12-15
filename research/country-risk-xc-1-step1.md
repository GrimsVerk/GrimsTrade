# country-risk-xc-1 step 1: design A has no as-known route. The governance scores enter the open World Bank archive only in its December 2023 vintage, so a first-published design has two return years (2024-2025, 177 market-years); its power at IR 0.30 is at most 0.69 and the re-test guard fails. The current release would have N_eff 356 (0.98 at IR 0.30) but is revised: the dose's first-published and current values correlate only 0.83

Lane `country-risk-xc-1`, 2026-12-09 (UTC), branch `country-risk-xc-1` from `main` 24681687.
Idea: `research/ideas-hunt-7.md` rank 2 (`country-risk-xc`), design A (Worldwide Governance
Indicators, WGI). Card: `research/cards/country-risk-xc-1.md` (pushed at 37cf4063, before any
N_eff, persistence, correlation or power number). **Step 1 only, dose side only: no return
value was parsed or read.** From the JKP country file only `location`, `date`, `freq` and
whether `ret` is present were read (coverage). No gate, no try. Counts unchanged: 150
mechanisms, 30 tested by a strategy, 132 gates, ten kill-only passes
(`research/lib/ledgerconsistency1.py` on 24681687); bar 0.10 / 150 = 0.000667, z 3.209.

Code: `research/lib/countryriskxc1_fetch.py` (polite API fetch), `research/lib/countryriskxc1_step1.py`
(coverage, vintages, revisions, dose N_eff and power; prints statistics only; output
`research/results/country-risk-xc-1-step1.md`), test `tests/test_countryriskxc1.py`. Data: 231 MB
under `<cache>/country-risk-xc-1/2026-12-09/`: 51 scripted API files with a sha256 line each in
`api/manifest.jsonl`, 9 hand-fetched files (robots copies, four WGI pages, API source list and
metadata) in `MANIFEST-extra.jsonl`, plus one size probe not saved. 61 requests in all, one at a
time, 2-3 seconds apart. Nothing downloaded is committed.

## In plain words

- **Host (step 1): no tier, open.** The WGI's own domain has no robots file: its `/robots.txt`
  redirects to the WGI home page on `www.worldbank.org`. That host's robots file is
  `User-agent: * / Allow: /` with platform, search and retired-news disallows; no Claude or AI
  agent is named; the WGI pages and files are on allowed paths. Terms: the World Bank "Terms of
  Use for Datasets" (CC BY 4.0 unless labelled otherwise, API access allowed; read and quoted by
  turnover-xc-1 the same day) and the WGI "Usage Advisory" (quoted below). The six aggregate
  estimates carry `License_Type: CC BY-4.0` in their series metadata, both in the current
  release (API source 3) and in the WDI Database Archives (source 57). **Ruling: open** for the
  aggregate estimates. The rescaled values of five third-party sources inside the WGI's
  source-level files are restricted (own analysis only, no redistribution); this lane does not
  use them.
- **The WGI site posts only the current release** (2026 update, data 1996-2025). Its FAQ: "each
  annual WGI update supersedes previous vintages". No past-release archive is posted there.
- **The open archive starts too late.** The WDI Database Archives on the already-ruled API hold
  the six estimates in **no annual vintage from 1998-04 to 2022-12**, then in 2023-12 (data to
  2022), 2024-12 and 2025-12 (data to 2023); the 2026-11 vintage no longer carries them under these
  codes. So the first-published design (A1: last archive vintage of year Y, return year Y + 1)
  has **return years 2024 and 2025 only: 90 markets, 177 rows**.
- **A1 cannot carry a gate.** With two years the N_eff formula is not defined (no pair
  correlation, no acf1), and a Driscoll-Kraay t by year cannot be formed. Even the upper bound
  (every row independent: N_eff 177) gives **0.087 / 0.687 at IR 0.15 / 0.30**, below the card's
  line under W27 (0.74) and under W41 (0.70). At the dose correlation measured on the long panel
  (0.05), N_eff would be about 32 (power about 0.05 at IR 0.30). **The re-test guard fails;
  the idea stops at step 1 on design A.**
- **The current release looks powerful but is not as-known.** On the 2026 release (A2: data
  year t, return year t + 2, 92 markets, 1,922 rows, return years 2004-2025) the dose has acf1
  0.52, mean pairwise correlation 0.052, 16.2 effective markets: **N_eff 356, power 0.278 / 0.979
  at IR 0.15 / 0.30.** But the 2026 values are revised: against the values first held in the
  archive (2023-12 vintage), the level G correlates 0.9955 (as the FAQ says) while **the dose D (a
  change) correlates only 0.83; the revision's SD (0.060) is 57% of D's SD (0.105)**, about a third
  of D's variance. Sources are added back in time and a methodology revision came in 2025, so the
  revisions can carry later information. A2 stays a size check, as the card fixed.
- **Untouched leg** (return years 2016-2025, A2 only): 91 markets, 889 rows, N_eff 275, power
  0.183 / 0.919. At a correlation of 0.10 the full A2 falls to N_eff 200 (0.765 at IR 0.30), at
  0.18 to 116 (0.416): the normalisation that makes D's correlation small is the source's own,
  and returns may co-move more than the dose does.

## (a) Counting (from the card, unchanged)

Counted, in doubt, as a re-test under **W27's mechanism** (policy-uncertainty premium: W27, W75,
W111, R111), the nearest by the latest precedent: wide-25's `fragmentation-premium` ("a level of
political risk that earns a premium") was parked as the same premium as W27 and W41, and
ideas-triage-3 (#510) read it as W27's. The WGI composite has no economic or external-financing
part, so W57 is not the nearest. Guard lines fixed on the card before any number: **W27 0.74**
(twice R111's analytic 0.37, ideas-hunt-7), **W41 0.70**; under W57 the line is above 1. A1's
best case, 0.687, fails both. The lead rules on the counting; no ruling changes the outcome for
design A, because even a new mechanism needs 0.70 at IR 0.30.

## (b) Source: robots and terms of the design-A host

**Robots** (copies under `robots/`, checked to be the real files or the redirect they are):
the WGI domain's `/robots.txt` answers 302 to the WGI home page on `www.worldbank.org` (saved as an
HTML page, not a robots file: the domain has none). `www.worldbank.org/robots.txt` (real file,
ASCII): `User-agent: *` / `Allow: /`; disallows `/apps/`, `/conf/`, `/misc/`, `/wbg/services/`,
`/wbg/aem/`, `/fragments/`, `/fragment/`, `/downloadstats/`, `/content/search`, `/*/search`,
`/*/webarchives/archive`, `/*.print` and retired news templates. No user agent other than `*` and
an Adobe crawler (allowed) is named. **Tier: none.** `api.worldbank.org`: no robots file (404;
turnover-xc-1).

**Terms.** World Bank "Terms of Use for Datasets" (quoted in `turnover-xc-1-step1.md`): "Unless
specifically labeled otherwise, these Datasets are provided to you under a Creative Commons
Attribution 4.0 International License (CC BY 4.0) ..."; "You may use our application programming
interfaces ("APIs") to facilitate access to the Datasets ..."; third-party conditions, "where
applicable, ... are included in the dataset or indicator metadata". Series metadata (API, saved):
source 3 `GOV_WGI_PV.EST` and source 57 `GE.EST`: `License_Type: CC BY-4.0`,
`License_URL: https://datacatalog.worldbank.org/public-licenses#cc-by`; source 57's note: "The WGI
are produced by Daniel Kaufmann ... and Aart Kraay ... Please cite Kaufmann, Daniel, Aart Kraay
and Massimo Mastruzzi (2010)." WGI "Usage Advisory" page (saved, read 2026-12-09), quoted:

> "The WGI are intended for research and policy analysis purposes. WGI data are not intended to
> serve as definitive criteria for use in credit assessments, sovereign credit ratings,
> investment risk, or other critical financial decisions."

> "Certain data sources used in the Worldwide Governance Indicators (WGI) are provided under
> license or other data access agreements with third-party organizations ... The standardized,
> rescaled values derived from these five sources may be used only for users' own analysis,
> research, or educational activities. Users may not redistribute, republish, or otherwise make
> these standardized, rescaled values publicly available ..."

FAQ (saved), quoted: "historical WGI estimates may differ across vintages of the dataset, and
each annual WGI update supersedes previous vintages. Typically, revisions to historical data and
estimates are very limited. For the current update, the correlation between the historical WGI
estimates in the current and previous vintages rounds to either 0.99 or 1.00 for every year and
across all six WGI dimensions."

**Ruling (owner's source test): OPEN** for the six aggregate estimates (free, no account, CC BY
4.0 on the series, API use allowed; research use is the stated intended use). Not used and not
fetched: the source-level files (third-party rescaled values: own analysis only). Cite "The World
Bank: Worldwide Governance Indicators (via World Development Indicators and the WDI Database
Archives)" and Kaufmann, Kraay and Mastruzzi (2010). Files are never committed; agents see
statistics only.

## (c) Coverage, as-known lags and revisions (dose only)

| Source | Economies | Data years | Latest data year (held by) | Lag to the vintage |
|---|---:|---|---|---|
| Current release (source 3, updated 2026-09-25) | 205 with all six | 1996, 1998, 2000, 2002-2025 | 2025 | release about September of t + 1 |
| Archive 1998-04 .. 2022-12 (last vintage of each year; intra-year vintages not checked) | none | - | - | - |
| Archive 2023-12 | 205 | 1996-2022 (24) | 2022 (203) | 1 year |
| Archive 2024-12 | 205 | 1996-2023 (25) | 2023 (201) | 1 year |
| Archive 2025-12 | 205 | 1996-2023 (25) | 2023 (201) | 2 years (the 2025 WGI update not taken in) |
| Archive 2026-11 | none under these codes | - | - | - |

JKP: 95 markets with full return years, last full year 2025; 93 have WGI values.

Revisions (same market and data year): archive vintage against the current release, level G:
n 4,729-4,930, correlation 0.9955, median absolute difference 0.051, 90th percentile 0.14 (in
standard-normal units). Dose D (G minus the mean of its three previous data years): correlation
0.834-0.835, revision SD 0.060 against D's SD 0.105. The three archive vintages agree with each
other exactly on D (correlation 1.000): the archive took in the 2023/2024 WGI releases and then
stopped; the change to the current values is the 2025 methodology revision plus the 2026 update.

## (d) N_eff and power on the dose

Method as turnover-xc-1 / ideas-hunt-7: N_eff = min(rows x (1 - acf1) / (1 + acf1), years x M /
(1 + (M - 1) x c)), c the mean pairwise correlation of D across markets (pairs with at least 10
shared years); P = Phi(IR x sqrt(N_eff) / 1.08 - 3.209).

| Design | Markets | Rows | Return years | c | Eff. markets | acf1 | N_eff | P at IR 0.15 / 0.30 / 0.50 |
|---|---:|---:|---|---:|---:|---:|---:|---|
| **A1 as-known** (archive vintage of Y, return year Y + 1) | 90 | 177 | 2024-2025 | not defined | - | not defined | **at most 177** | **at most 0.087 / 0.687 / 0.998** |
| A1 at c 0.10 / 0.18 | 90 | 177 | 2024-2025 | 0.10 / 0.18 | - | - | 18 / 11 | 0.004 / 0.021; 0.003 / 0.011 |
| A2 current release, return year t + 2 (not as-known) | 92 | 1,922 | 2004-2025 | 0.052 | 16.2 | 0.52 | 356 | 0.278 / 0.979 / 1.000 |
| A2 at c 0.10 / 0.18 | | | | | | | 200 / 116 | 0.107 / 0.765; 0.044 / 0.416 |
| A2 untouched leg | 91 | 889 | 2016-2025 | 0.026 | 27.5 | 0.48 | 275 | 0.183 / 0.919 / 1.000 |
| A2 annual data years only | 92 | 1,843 | 2005-2025 | 0.051 | 16.2 | 0.50 | 340 | 0.259 / 0.972 / 1.000 |

The level G has acf1 0.58 and pair correlation 0.04 on the JKP markets (the WGI is re-normalised
across countries every year).

**Guard verdict (card): fails** under W27 (0.687 < 0.74) and under W41 (0.687 < 0.70), on the
most generous reading of A1. ideas-hunt-7's assumed WGI N_eff of 300 (200-500) is confirmed only
for the revised current release.

## Follow-ups and items for the lead

1. **Stop design A at step 1** (guard fails; a two-year panel cannot form the gate's own t).
   It gains one return year a year: with the 2026 WGI release in an archive vintage before
   2027, A1 would have three years (still far under the line).
2. **Counting call** stays the lead's (W27 by this card; W41 or new are the alternatives); it does
   not change the verdict for design A.
3. **The only as-known routes left for design A need past WGI releases from elsewhere**, none
   ruled here: copies of the WGI's past dataset files in a web archive (a new host: robots and
   terms first, likely a CoS browser item, about 20 files), or a third-party governance compilation
   that keeps each year's release (licence not read). Either would give return years from about
   2004 and an N_eff near A2's 356, if the files are what they claim to be. Worth a CoS check only
   if the lead wants the idea alive; the counting precedent (W27) and the 0.74 line remain.
4. Design B (OECD country risk classification, hand download) is still at ideas-hunt-7's 0.58,
   under both lines: not a route under W27 or W41.
5. No CoS browser item is needed for step 1 (no Tier 1 or Tier 2 host met). Host ruling for the
   private registry: the WGI's own domain (named in the private ideas-hunt-7 file) is a redirect to
   `www.worldbank.org`, robots open, aggregate estimates CC BY 4.0: it may be moved to "open".

## Re-read note (power-scale-recompute-1, 2026-12-09; post hoc)

The guard figures above are on the **per-row** scale (analytic, N_eff in unit-years). On the
**pooled per-period scale** of CoS ruling R1 (`docs/DECISIONS.md`, #575) power is about
Phi(0.30 x sqrt(years) - 3.209): with two as-known return years it is nil, and even the
revised current release over about three decades of years would sit near 0.05. The guard
fails on both scales; **the stop stands**, no count changes.
