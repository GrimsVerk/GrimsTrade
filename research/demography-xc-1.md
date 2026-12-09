# demography-xc-1: stopped at step 1, no statistic: the middle-aged / young ratio is a new mechanism and its data pass the source and dating tests, but the dose is so persistent that a 16-country JST panel has 2-8% analytic power at IR 0.30 (N_eff 17-41, 180 needed for 0.70); and wide-20 already filtered the idea on F1, which triage-3 missed

Lane `demography-xc-1`, 2026-12-09 (UTC). Branch `demography-xc-1` from `main` 85dd8759 (#513).
Source: `research/ideas-triage-3.md`, "Need a fetch or a browser item first" (`demography-xc`).
**Verdict: not run. Step 1 passes (a) counting and (b) data, and fails on (c) power, with a
counting-rule conflict (F1) the lead must rule on. No card, no gate, no outcome number. Counts
unchanged: 148 mechanisms, 128 gates, bar 0.10 / 148 = 0.000676.**

No return value was read. The JST return columns were tested for presence only (to count gate
rows); `cpi` was read only for the house hyperinflation drop rule. Script:
`research/lib/demographyxc1_step1.py` (offline, reads the cache; prints counts, correlations and
power only).

## Step 1

### (a) Counting: a new mechanism, never gated, but filtered on F1 by wide-20

- **The claim.** Life-cycle demand for equities: people save in middle age and dissave when
  young or old, so a high ratio of middle-aged to young adults raises equity prices and lowers
  later returns (Geanakoplos, Magill and Quinzii 2004; Favero, Gozluklu and Tamoni 2011, JFQA
  46(5): 1493-1520; Poterba 2001 finds weak US evidence `[memory]`). Favero et al.'s abstract
  (repository records, re-read through a search) says the log dividend-price ratio has a slowly
  evolving trend determined by MY, the ratio of the middle-aged (40-49) to the young (20-29), as
  an overlapping-generations model predicts, and that putting MY and the dividend-price ratio
  together into long-horizon return regressions explains the mixed evidence on dividend-price
  predictability.
- **Sign for future returns** (fixed here for the record; the paper's own regression table was
  not re-read, so `[memory]`): high MY means a high price level (a low dividend-price trend), and
  because MY mean-reverts over a demographic cycle of about 40 years, a high MY comes before
  **lower** later returns on its own: **b < 0 for the MY level**. Conditional on the
  dividend-price ratio, MY enters with the opposite sign (it corrects d-p's mean), so a test with
  `eq_dp` as a control would mix the two readings; a card would have had to choose (the level
  form, without `eq_dp`, is the paper's univariate sign).
- **Earlier gates.** Searched `gate-null.md`, `tries.md`, `ideas.md`, SUMMARY and every wide run
  for demography, age structure, MY, middle-aged, life-cycle, Poterba and Favero. **No gate has
  tested an age-structure dose.** The idea appears three times, never gated: wide-20's P5
  `my-ratio` (**filtered on F1**: "the age structure is known decades ahead; a slow demand shift
  the market can price, neither a surprise flow nor a premium"), wide-22's D1 `prime-age-inflow`
  (filtered), and wide-59's S9 (not gated, "filtered F1 by wide-20"). W12 `rmd-december` was a
  calendar sale by retirees, a different channel. Filtered ideas do not enter the mechanism count
  (wide-20: "only mechanisms that get a gate or a strategy test enter the count"). So by the
  count it would be **new (+1 mechanism, +1 gate)**, and the re-test rule's power guard does not
  apply.
- **The conflict.** ideas-triage-3's own condition (2) requires F1 passed or waived, and the F1
  waiver covers only information-class lanes and is "not retroactive" (ideas-triage-1 rows 72-73;
  triage-3 ruled out `terms-of-trade` on exactly that). triage-3 listed `demography-xc` as
  "probably a new mechanism" without noting wide-20's F1 filter. A case for F1(b) exists: in the
  overlapping-generations model the MY effect is an equilibrium expected-return variation that no
  generation can arbitrage away, closer to a premium than to a front-runnable flow. That is a
  re-scoring of a filtered idea, the lead's call, not this lane's.

### (b) Data: passes the source test; dating is defensible

- **Source.** UN DESA Population Division, World Population Prospects 2024, population by
  five-year age group and sex, both sexes, 1 July, medium variant; estimates 1950-2023 (later
  years are projections and were not used). File
  `WPP2024_PopulationByAge5GroupSex_Medium.csv.gz` (29.9 MB). **Licence**, quoted from the
  download page's own file list (`assets/downloads.json`): "Copyright (c) 2024 by United
  Nations, made available under a Creative Commons license CC BY 3.0 IGO". Archive editions:
  "Copyright (c) 1992-2024 ... CC BY 3.0 IGO". The general UN terms of use (saved copy) allow
  download and copying for "personal, non-commercial use, without any right to resell or
  redistribute", "subject to ... more specific restrictions that may apply to specific Material";
  the WPP files carry the more permissive CC BY 3.0 IGO. Our use (non-commercial research,
  statistics only, no file committed or republished) fits both. Free, no account, no special
  status: **open** by the owner's source test. Cite: United Nations, Department of Economic and
  Social Affairs, Population Division (2024), World Population Prospects 2024.
- **robots.txt.** `population.un.org/robots.txt` answers 301 to
  `www.un.org/development/desa/pd/robots.txt`, a real text/plain robots file (the same bytes as
  `www.un.org/robots.txt`): `User-agent: *`, `Crawl-delay: 10`, Disallow only on CMS paths
  (`/includes/`, `/admin/`, `/search/` and similar). No Claude or AI agent is named, no generic
  `Disallow: /`: neither tier applies. RFC 9309 has crawlers follow a robots redirect, so the
  redirected file is the one that governs; noted because the CoS asked that redirects be checked.
  Requests kept 10 s apart; generic User-Agent.
- **Fetched** (2026-12-09, 03:56-03:59 UTC; 9 requests): the two robots files, the WPP index
  page and its two JS bundles (to find the file list), `downloads.json`, the UN terms page, the
  WPP 2024 file above, and the oldest CSV archive edition `WPP1998-CSV-data.zip` (10.2 MB).
  About 41 MB in all, under `<cache>/demography-xc-1/2026-12-09/` (`raw/`, `pages/`, `robots/`)
  with a sha256 manifest. Never committed.
- **JST already has no age data** (only total `pop`), as triage-3 said; nothing usable was cached
  before this lane.
- **Past editions exist.** The archive holds every revision back to 1992 (Excel) and 1998 (CSV):
  1992, 1994, 1996, 1998, 2000, ..., 2022. An as-known dose (the latest edition published before
  the outcome year) is possible from 1993 on. Before 1992 only hindsight estimates exist.
- **What hindsight costs** (dose only, WPP 1998 against WPP 2024, 18 JST countries, estimate
  years 1950-1995, 828 cells): correlation of MY levels +0.988; median |log revision| 1.0%
  (90th percentile 3.9%, max 14.8%); correlation of the two-way residuals (the variation a panel
  with country and year effects uses) +0.988, residual SD 0.113 vs 0.115, SD of their difference
  0.018; correlation of five-year changes +0.974. The age structure of adults is fixed by births
  20-49 years earlier and was counted by censuses and registers soon after, so the revisions are
  small. A card would have used current estimates for 1950-1992 with this caveat (as the lead
  accepted for JST reconstructions) and vintages as a shown cell from 1993: **defensible**.

### (c) Power: FAILS (2-8% at IR 0.30)

Method as triage-3 and the two lanes before this one: P = Phi(IR x sqrt(N_eff) / 1.08 - 3.205);
N_eff = dose years x effective markets, capped by the dose's own independent observations,
rows x (1 - rho) / (1 + rho). All inputs are dose-side.

- Rows by presence (dose of T - 2, JST house drop rule, controls of T - 1 present): **1,070
  country-years, 16 countries, outcome years 1952-2020** (AUS BEL CHE DEU DNK ESP FIN FRA GBR ITA
  JPN NLD NOR PRT SWE USA; no Canadian or Irish returns in R6).
- Effective markets on the dose: MY levels' mean pairwise correlation +0.587, **M_eff 1.63**;
  after country and year means the residuals are nearly uncorrelated (M_eff 73), so the cap, not
  the markets, decides.

| Dose form | Lag-1 acf (within; two-way) | Cap on N_eff | Years x M_eff | Power IR 0.15 / 0.30 / 0.50 (two-way acf) |
|---|---|---:|---:|---|
| MY level (the paper's dose) | 0.968; 0.955 | 17-25 | 113 | 0.006 / **0.034** / 0.18 |
| MY one-year change (GMQ's return equation is in changes) | 0.927; 0.925 | 40-41 | 249 | 0.010 / **0.078** / 0.41 |
| MY five-year change | 0.957; 0.954 | 22-23 | 225 | 0.006 / **0.031** / 0.17 |

- **N_eff needed for 0.70 at IR 0.30: 180.** The best form reaches 41. Even with no cap at all,
  the level form (113) would give 0.40.
- The as-known form from vintages (outcome years 1995-2020, 26 years) would be smaller still.
- Reading: one or two demographic waves per country in 70 years, as wide-20 already wrote ("one
  or two demographic waves"). With year effects the panel compares the timing of national baby
  booms (Japan's earlier, Southern Europe's later), and those differences are themselves slow.
  A gate here could not see an effect even of paper size; a fail would say nothing, and a pass
  would be mostly chance under a +1 mechanism.

## Decision

Stopped after step 1. The brief's explicit stop conditions (dead mechanism with a failed guard;
data failing the source or dating test) are not met: the mechanism is new and the data pass.
The lane stopped anyway, for two reasons it reports rather than decides:
1. **F1:** the idea was filtered on F1 by wide-20, and the triage conditions say the waiver is
   not retroactive, so by the house rules it is not eligible until the lead re-scores F1.
2. **Power:** 2-8% at IR 0.30 on every dose form. Running it would add one mechanism (the bar
   for every later pick moves from 0.10/148 to 0.10/149) and one gate for no information.

If the lead rules F1(b) and wants the gate regardless of power, the step-1 script has the dose,
rows and power ready; the card would take the MY level, b < 0, outcome T = t + 2, country and
year effects, no `eq_dp` control (see (a)), DK t, earlier-dose calendars and the #284 shared-phase
null, with vintages as a shown cell. No card was written, so no design is fixed by this record.

No card, no gate number, no `tries.md` try row (one `note` row records the stop).

## For the lead

1. Rule on F1 for `my-ratio` / `demography-xc` (wide-20 filtered it; triage-3 missed that).
2. Even with F1(b), the panel is too short in demographic waves: drop `demography-xc` from the
   queue unless a much longer age panel exists. Candidates are not open by the owner's test: the
   Human Mortality Database (long national age series, some from the 1800s) needs a registered
   account.
3. The WPP files and their vintages (CC BY 3.0 IGO, robots allow with a 10 s delay) are now on
   disk and recorded; any later lane needing age structure can start from them.

## Files

- Script: `research/lib/demographyxc1_step1.py` (dose-side only).
- Cache: `<cache>/demography-xc-1/2026-12-09/` with `MANIFEST.sha256` (never committed).
- Sources: Favero, Gozluklu and Tamoni (2011), JFQA 46(5), abstract via
  <https://researchonline.lse.ac.uk/id/eprint/45245> and <https://wrap.warwick.ac.uk/44789/>;
  UN WPP 2024 (CC BY 3.0 IGO), <https://population.un.org/wpp/>.
