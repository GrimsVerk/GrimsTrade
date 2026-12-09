# top-share-xc-1 step 1: the top 1% income share is a new mechanism by my count (not W38's), the World Inequality Database passes the source test by its own open-access statement, and the JST long leg has moderate power (0.47 at IR 0.30, 0.05 at IR 0.15); the paper's international panel is still unknown

Lane `top-share-xc-1`, 2026-12-09 (UTC). Branch `top-share-xc-1` from `main` 40841423 (merged
with `main` 07f4cbf9 during the lane). Source: `research/ideas-hunt-4.md`, ranks 1 and 2
(`top-share-xc`, `top-share-wide`). **Step 1 only: no card, no gate, no outcome number.** No
return, control or outcome value was read. JST and JKP return columns were tested for presence
only, to count rows. JST `cpi` was read only for the house hyperinflation drop rule. Script:
`research/lib/topsharexc1_step1.py`. Output: `research/results/top-share-xc-1-step1.md`.
Counts are unchanged: 148 mechanisms, 129 gates, bar 0.10 / 148 = 0.000676 (`gate-null.md`,
"Count after W125").

## In plain words

- **Counting.** Toda and Walsh's channel is the **distribution of wealth across investors who
  differ in risk aversion**: when the rich, who hold more stocks, get a larger share, the price of
  risk falls. W38's mechanism is the **aggregate consumption cycle**, a different state variable
  that does not depend on who holds the wealth. My call is **new mechanism**. The lead rules. If
  the lead counts it under W38's mechanism, the re-test guard **fails**, so the lane would stop
  there (section (a)).
- **Source.** WID's robots.txt allows all agents. No formal licence exists. WID's own pages call
  the data "open-access datasets" and "open access data ... for researchers, civil society,
  business and political communities". The test passes: free, no account, and the stated use
  covers ours. **Ruled open** (section (b)). Raw files are never committed.
- **Coverage.** The long fiscal (tax-data) series exist for all 16 JST countries, but with gaps.
  Six countries have long runs: USA 1913-2019, AUS 1912-2019, JPN 1886-2025, FRA 1900-2014,
  SWE 1903-2013 and NOR 1875-2011. The long pre-tax series for most countries are annual only
  from 1980 (from 1910-1960 for eight). All 77 JKP markets outside JST have the modern pre-tax
  series from 1980 at the latest. In many emerging markets that series is linearly interpolated
  between survey years and held constant at the ends, which puts look-ahead into the dose.
- **Paper.** The published abstract (RFS 2020) fixes the sign: **b < 0**. The horizon is the
  one-year excess market return, and "it also holds in international markets". **Which
  countries and years that international panel holds is not knowable without a copy I may
  fetch.** Two items: a CoS browser item for the 2017 working paper, and an owner hand item for
  the published version and its Internet Appendix. MPRA was not touched.
- **Power (N_eff measured on the dose alone).** The gate leg is the JST long panel, fiscal share,
  dose of year T-3. It has 680 rows and **N_eff 127**, which gives power **0.05 / 0.47 / 0.98 at
  IR 0.15 / 0.30 / 0.50**. The untouched replication leg is the modern WID series × JKP outside
  JST, outcome years 2017 onward. It has 651 rows and N_eff 101, so **0.035 / 0.34 / 0.93**.
  The gate can only see an effect of the paper's size. At a realistic live size it is blind.

## Step 1

### (a) Counting: a new mechanism, not W38's (lead to rule); guard check for the other reading

- **W38 exactly** (`cards/jst-gates-1.md`, "W38 `consumption-cycle`"; Atanasov, Moller and
  Priestley JF 2020; Melone WP 2022): "Does consumption below its own trend at the end of year t
  predict a higher equity excess return in year t+1". The dose is the Hamilton-filter gap of log
  real consumption per head. The channel is the counter-cyclical price of risk of a
  representative consumer (habit, consumption surplus). Gates later counted under it: W59
  (income growth), W71 and W73 (+R73; contraction prevalence), W77 (employment turnover). Every
  one of them uses an **aggregate** activity or consumption state.
- **Toda and Walsh's claim** (published abstract, below): "in a general equilibrium model with
  heterogeneity in risk aversion or belief, shifting wealth from an agent who holds comparatively
  fewer stocks to one who holds more reduces the equity premium". The state variable is the
  **cross-sectional wealth distribution**. With aggregate consumption held fixed, moving wealth to
  the top still moves the premium. The two can co-move, because top shares are pro-cyclical in
  parts of the sample, but they are different channels. A keyword search of `gate-null.md`,
  `ideas.md` and `docs/DECISIONS.md` for inequality, top shares, the wealth distribution and
  heterogeneous agents found no gate, ideas row or filtered set (ideas-hunt-4 found the same).
  W96 (labour share) is the split of income between factors, not across households. W114 is a
  survey of beliefs.
- **Call: new mechanism** (+1 mechanism, +1 gate if gated). The lead rules.
- **If the lead counts it under W38's mechanism, the re-test guard fails** (DECISIONS
  2026-12-09: power at IR 0.30 of at least 0.70 and at least twice the best earlier gate, every
  earlier gate). Power at IR 0.30 of the earlier gates of W38's mechanism:

  | Gate | gate-power-2 simulated (t >= 3.19, read at IR 0.30 by `investratexc1.interp_power`) | analytic, triage method on gate-power-2's N_eff |
  |---|---:|---:|
  | W38 | 21% | 0.72 (N_eff 185) |
  | W59 | 24% | **1.00** (N_eff 661) |
  | W71 | 27% (extrapolated past r 4%) | 0.07 |
  | W73 | 23% | 1.00 (N_eff 513) |
  | R73 | 24% | 1.00 (N_eff 603) |
  | W77 | **34%** | 0.13 |
  | W82 (if counted there) | 28% | 0.05 |

  Re-check (gate-power-custody, 2026-12-09): W73, R73 and W82 are held (their gate-power-2 runs
  read P8-origin copies after #406). Without them the best simulated earlier gate is still W77's
  34% (twice: 0.68 > 0.47) and the analytic best is still W59's 1.00, so the guard fails on both
  readings as before. Nothing changes (the lead later counted the idea new, W128).

  The analytic method caps the best earlier gate (W59) at 1.00 at IR 0.30, so "twice" cannot be
  met. On the simulated numbers, twice W77's 34% is 0.68, and condition one asks for 0.70. This
  design has **0.47**. **The guard fails on both readings**, so under W38 the lane stops here.

### (b) Source: World Inequality Database (wid.world): ruled open by its own statement

- **Robots** (fresh copy 2026-12-09, checked to be the real text/plain file): `User-agent: *`,
  `Disallow:` (empty). No AI agent is named.
- **Its own conditions statements**, searched as the CoS 04:41 rule asks. The bulk-download
  readme (served by the site's bulk endpoint, and the README.md inside each per-country zip), the
  file headers, the methodology page, the codes dictionary, the about, transparency and credits
  pages: structure and method only, **no licence and no restriction**. The conditions-type
  statements are WID's own open-access declarations:
  - home page: "DATA TABLES Download our open-access datasets"; "Open access data, easy-to-use
    visualization tools and transparent methodology for researchers, civil society, business
    and political communities"; "Support independent research and open data on global
    inequality."
  - about page: the database began in 2011 "with the aim of providing convenient and free access
    to all the existing series".
  - WID publishes R and Stata packages that download the data directly, and the site has a
    public "Download full dataset" button and per-country bulk files.
- **Owner's source test.** Free for anyone: yes. No account or special status: yes. Terms allow
  non-commercial use without republication: WID's own words declare the data open access for
  researchers (and even business), and nothing restricts it. **Ruling (this lane, under the CoS
  04:41 delegation): OPEN.** Cite WID (wid.world) and each series' own source (metadata). Raw
  files are never committed. Copies of the saved pages are under
  `<cache>/top-share-xc-1/2026-12-09/pages/`. The CoS may override. Until then, nothing here
  republishes WID values.
- **Fetch.** The 95 per-country bulk zips for every JKP market (which include all 16 JST
  countries), fetched politely at one every 3 s with a generic research User-Agent. 318 MB,
  sha256 manifest `MANIFEST.jsonl` beside them, under `<cache>/top-share-xc-1/2026-12-09/wid/`.
  Nothing committed. The 820 MB whole-database zip was not fetched.

### (c) Coverage, construction, units

Full tables are in `results/top-share-xc-1-step1.md`. Unit: **share of total income held by the
top 1%** (a fraction; the dose below is in percentage points). Group percentile `p99p100`.

- **Fiscal income** (`sfiinc`; income reported on tax returns; the concept of the paper's US
  series, Piketty-Saez): one population unit per country, the longest series, no splicing.
  - Long, nearly annual: USA 1913-2019 (tax units, **includes capital gains**), AUS 1912-2019,
    JPN 1886-2025 (one gap), FRA 1900-2014 (13 missing years, excludes capital gains), SWE
    1903-2013 (29 missing; includes capital gains), NOR 1875-2011 (55 missing).
  - Long with large gaps: DEU 1871-2017 (52 missing; territorial breaks 1891, 1925, 1935, 1950,
    1960, 1991), DNK 1870-1968, GBR 1918-1989 (tax-unit break at 1990), NLD 1914-2014, CHE
    1933-2014, FIN 1920-1969.
  - Short: BEL 1990-2013, ESP 1981-2012, ITA 1974-2009, PRT 1976-2005.
  - Most fiscal series stop between 2005 and 2019 (they are no longer updated). WID marks gaps as
    missing; the fiscal series are not interpolated.
- **Pre-tax national income** (`sptinc992j`; distributional national accounts, adults, equal
  split): one point in 1820, decennial points, then annual from 1980 for most countries. It is
  annual earlier for USA 1913, AUS 1910, FIN 1920, FRA 1915, PRT 1936, SWE 1943, JPN 1947, NOR
  1957 and GBR 1962. The metadata say that before 1980 the series "is constructed based on the
  trend observed in the fiscal income data available". So the long pre-tax series are a model
  built on the fiscal ones (DINA back-casts), not independent data.
- **JKP markets outside JST** (77 markets): every one has the pre-tax series. It is annual from
  1980 for most, earlier for CAN and NZL (1920), KOR (1933), IND (1947), SGP (1956), GRC (1967)
  and some others. 28 also have a fiscal series, few of them long (CAN, NZL, IND and KOR are).
  For many emerging markets the metadata say the shares come from corrected survey tabulations,
  are "interpolated linearly" between survey years, and are "extrapolated backwards to 1980 and
  forwards to 2025 by keeping income shares constant". WID gives a data-quality score from 0 to 5
  per country and year. On the replication rows, the dose year scores 0-2 in 880 of 1,979 rows,
  and 4-5 in 491.
- **As-known caveats (fixed now, before any number).**
  1. All long series are **later reconstructions** from historical tax tabulations (Atkinson and
     Piketty volumes, 2007-2010, and later updates), with Pareto interpolation inside the
     tabulations. This is the caveat the lead accepted for JST, W38, W39 and R106.
  2. Tax statistics for income year t were published one to three years later, so the proposed
     timing uses the dose of year t for the outcome of year t+3. That is one year more than the
     house rule of t+2 (W125, R106). t+2 is shown only.
  3. **Look-ahead in interpolated doses.** A linearly interpolated year uses the next survey, and a
     held-constant tail uses no new information at all. The modern pre-tax series in
     low-quality markets are therefore not as-known. The replication card must restrict to dose
     years with quality of at least 4, or to fiscal or tax-based series, and state this before
     any number.
  4. Capital gains are inside the US and Swedish fiscal series, so the dose partly follows the
     market. This is F2, handled by controls (section (e)).

### (d) The paper: sign and horizon fixed from the published abstract; the international panel is not knowable yet

- **Published:** Toda, Walsh and Van Nieuwerburgh (the journal adds the third author), "The
  Equity Premium and the One Percent", *Review of Financial Studies* 33(8), 2020, 3583-3623,
  doi 10.1093/rfs/hhz121. The abstract was read on its RePEc/IDEAS page (robots allow): "...
  shifting wealth from an agent who holds comparatively fewer stocks to one who holds more
  reduces the equity premium ... when the U.S. top (1%) income share rises, subsequent 1-year
  excess market returns significantly decline. This negative relation is robust to controlling
  for classic return predictors, predicting out-of-sample, and instrumenting inequality with
  estate tax rate changes. It also holds in international markets."
- **Sign: b < 0. Horizon: the one-year excess market return.**
- **Other copies checked (MPRA never touched):**
  - The 2014 conference version ("Asset Pricing and the One Percent", posted on a conference
    site whose robots and terms allow it; read once). US only: Piketty-Saez top 1% share
    1913-2012, with and without capital gains, detrended (two-sided HP with lambda 100; one-sided
    HP and Kalman checks), one- and five-year horizons. **No international panel in that
    version.**
  - The 2017 working paper on the AEA 2017 annual-meeting page. The AEA site terms forbid
    collecting content "through any automated means, including ... harvesting bots, robots,
    spiders, or scraping programs", but allow personal download in a browser. Not fetched:
    **CoS browser item** (one PDF).
  - A discussant's slides on a personal site behind a bot check (Tier 2): not fetched.
  - The SSRN abstract, from a search result only: "stronger in relatively closed economies than
    in economies with low home bias". The arXiv export host disallows all agents. The authors'
    own page links only to the journal DOI.
- **Owner hand item.** The published paper and its Internet Appendix (journal paywall): the
  countries and years of the international panel, the dose form (level, detrended or change),
  and its source (WID or the older World Top Incomes Database). If the CoS browser item (the
  2017 working paper) settles the panel, this item becomes a check of the published version.
- **What is seen data until then.** The US 1913 to about 2015 for certain. The international
  panel probably uses the same top-income-share country series (a guess). So the long leg's
  overlap with the paper is unknown, and a card cannot name the unseen part yet.

### (e) Power, with N_eff measured on the dose alone

Method: ideas-triage-3's analytic power, P = Phi(IR x sqrt(N_eff) / 1.08 - 3.205) (z 3.205 =
the mechanism bar 0.10 / 148, one-sided). **N_eff = min(cap, distinct years x M_eff)**, where:
- cap = rows x (1 - rho) / (1 + rho), with rho the pooled within-country lag-1 acf of the dose
  on the dose years the rows use;
- M_eff = M / (1 + (M - 1) x mean pairwise correlation of the dose across markets).

Every input comes from the dose and the presence of cells. The dose is the share minus the mean
of its latest 10 kept values in t-15..t-1 (at least 8), in pp. This is W125's form with the
house drop rule (wars, closures, hyperinflation, interpolated return years). Controls are the
JST panel gates' set: the market's own excess return of T-1, its sum over T-3..T-1, and `eq_dp`
of T-1. The fiscal share's dose has acf 0.69, the pre-tax share's 0.81.

| Leg | Rows | Markets / outcome years | rho / M_eff | cap / years x M_eff | **N_eff** | **Power IR 0.15 / 0.30 / 0.50** |
|---|---:|---|---|---|---:|---|
| **Gate: JST long, fiscal share, dose of T-3** | 680 | 16 / 1882-2020 (121) | 0.69 / 3.1 | 127 / 369 | **127** | **0.050 / 0.47 / 0.98** |
| JST long, fiscal share, dose of T-2 (shown) | 692 | 16 / 1881-2020 (124) | 0.69 / 3.1 | 129 / 382 | 129 | 0.052 / 0.48 / 0.98 |
| JST long, pre-tax share, dose of T-3 (shown) | 985 | 16 / 1882-2020 (121) | 0.81 / 3.2 | 105 / 389 | 105 | 0.037 / 0.36 / 0.94 |
| **Replication (untouched): JKP outside JST, pre-tax, dose of T-3, outcome years >= 2017** | 651 | 76 / 2017-2025 (9) | 0.73 / 11.5 (full-window values; the 9-year window's own acf 0.50 is biased low) | 101 / 103 | **101** | **0.035 / 0.34 / 0.93** |
| JKP outside JST, pre-tax, all years 1990-2025 (overlaps the paper) | 1,979 | 77 / 1990-2025 (36) | 0.73 / 11.5 | 306 / 413 | 306 | 0.22 / 0.95 / 1.00 |
| the same, dose-year quality >= 4 | 491 | 33 / 1990-2025 (36) | 0.48 / 3.5 | 174 / 128 | 128 | 0.051 / 0.47 / 0.98 |

- **Reading.** The gate leg sees only an effect of the paper's size: an in-sample R^2 near 9% for
  the US is an IR near 0.31, and that gives 0.47. At a realistic live size (IR 0.15) it is
  blind (0.05). A fail would say "no paper-size top-share effect in the long panel", not "no
  effect". The untouched replication window is short and smooth (0.34 at IR 0.30). The modern
  all-years panel has real power (0.95), but it overlaps the paper's international panel and
  its low-quality doses contain look-ahead. With quality >= 4 its power falls to 0.47.
- **Who the gate rows are.** JPN 95, USA 82, AUS 73, FRA 68, NOR 62 and SWE 60 rows make up 65%
  of the 680. PRT has 3 rows, BEL 16, CHE 19. The cross-country correlation of the dose is 0.28.
- **New mechanism: no guard applies.** Power is stated for the card, as gate-power-2's DEEPER
  item asks. Under W38's mechanism the guard fails (section (a)).

## Proposed card outline (not the card; for the lead after the counting call and the panel item)

- **Label** TS1; the gate id comes from the lead. Kill-only (the smallest calendar p is 1/41,
  far above 0.000676). +1 gate whatever it finds. +1 mechanism if the lead counts it new.
- **Claim and sign.** Toda, Walsh and Van Nieuwerburgh (RFS 2020): a rise in the top 1% income
  share comes before lower one-year excess market returns. **b < 0.**
- **Dose.** WID top 1% fiscal-income share (`sfiinc`, the country's longest single-unit series,
  no splicing). d(i, t) = 100 x [share(t) minus the mean of its latest 10 kept values in
  t-15..t-1, at least 8]. Trailing only; not z-scored. The paper's two-sided HP detrending is
  not as-known and is shown only, as its own one-sided variant.
- **Timing.** Dose of year t for the outcome of year **T = t + 3** (tax-statistics lag). T = t + 2
  is shown.
- **Outcome.** JST ln(1 + eq_tr) - ln(1 + bill_rate) of year T. Outcome years 1882-2020, minus
  the house drop list.
- **Controls (F2: the dose holds capital gains for the USA and SWE).** The country's own excess
  return of T-1, its sum over T-3..T-1, and eq_dp of T-1. Shown: the ex-capital-gains series
  where WID has one.
- **Fit.** Country and year effects, pooled OLS, Driscoll-Kraay t by outcome year with 2 lags
  (the W125 house setting).
- **Nulls (deciding).** 40 earlier-dose calendars k = 5..44, and the #284 shared-phase joint null
  (1,000 draws). Rule (b) is out of scope for an annual panel with year effects (as W125).
- **Pass (all).** b < 0; DK t <= -2; calendar rank <= 2 of 41; shared-phase condition; b < 0 in
  both halves (<= 1950 / >= 1951); b < 0 without the suspect periods.
- **Seen and unseen.** The US 1913-2015 is seen. The paper's international panel must be named
  first (owner and CoS items); the card lists the countries and years it did not use, and shows
  the gate without the seen rows.
- **Assumed N_eff and how it was chosen (stated before any outcome): 127.** It is the smaller of
  the acf cap (680 x (1 - 0.686) / (1 + 0.686) = 127) and distinct outcome years x M_eff
  (121 x 3.1 = 369), both measured on the dose alone. Power 0.05 / 0.47 / 0.98 at IR 0.15 /
  0.30 / 0.50. The range at IR 0.30 is 0.47-0.68 (cap 127 with the pooled acf, 174 with the
  two-way-demeaned acf 0.59).
- **Replication (fixed with the card, untouched data).** WID pre-tax share x JKP market USD
  excess returns over the US bill (as R111), markets outside JST. Outcome years after the last
  year of the paper's panel (2017+ by the 2017 working paper; moved if the published panel runs
  later). Dose years with quality >= 4 only, or tax-based series only, chosen on the card.
  Analytic power is about 0.34 at IR 0.30 before the quality filter, so a fail there is weak.
- **Shown cells (never gating).** T = t+2; pre-tax share as dose; without USA and SWE (the
  capital-gains series); the paper's level detrending (one-sided HP); per-country slopes;
  without the year effects; outcome years >= 1950.

## Items

- **For the lead.** (1) Counting call: new mechanism (my call) or W38's. Under W38's the guard
  fails and the idea stops. (2) Whether a 0.47-at-IR-0.30 gate is worth a slot. It is "moderate"
  by gate-power-2's classes, and blind at IR 0.15.
- **CoS browser item.** The 2017 working paper of Toda and Walsh, from the AEA 2017
  annual-meeting paper page (one PDF; the site terms forbid scripts). Wanted: the international
  panel's countries, years, dose form and source.
- **Owner hand item** (only if the browser item does not settle it). The published RFS 2020
  version and its Internet Appendix (journal paywall), for the same facts.
- **CoS.** Confirm or override this lane's WID ruling (open by its own open-access statement;
  quotes in (b)).

## Tries and counting

One `note` row in `tries.md` (not a try, no gate). Counts are unchanged: 148 mechanisms, 129
gates, bar 0.000676.

## Lead's ruling, 2026-12-09

Reviewed on PR #532 (head bd0c0c17). The step-1 checks hold: the WID ruling quotes WID's own
open-access statements and records that the CoS may override; the script reads JST and JKP
return columns for presence only (`investratexc1.keys`, `jkp_presence`), and JST `cpi` only for
the drop rule; MPRA and the AEA page were not fetched; N_eff is measured on the dose alone and
the card outline states the assumed N_eff. Rulings:

- **(a) Counting: NEW mechanism**, "wealth-share heterogeneity premium" (the cross-sectional
  wealth distribution across investors who differ in risk aversion or beliefs), not W38's
  aggregate consumption cycle. No re-test guard applies. When gated: +1 mechanism, +1 gate.
  Counts are unchanged until then: main after W126 (#515) is 148 mechanisms, 130 gates, bar
  0.10 / 148 = 0.000676 (`gate-null.md`, "Count after W126").
- **(b) No card yet.** A gate on the JST fiscal share alone (power 0.47 at IR 0.30, 0.05 at
  IR 0.15) is not worth the slot on its own. The card waits for the paper's international panel
  definition (the CoS browser item: the 2017 working paper; the owner hand item only if that
  does not settle it). Then the gate can be placed on JKP markets and years the paper did NOT
  use, with the JST long panel as the untouched replication, or the other way round. Which leg
  gates and which replicates is decided on the card, with its power, before any outcome number.
- **(c) Dose look-ahead.** Only dose years with WID data-quality score >= 4, or tax-based
  (fiscal) series, enter any leg, as section (c) item 3 says. Interpolated and held-constant
  survey years never enter.
- **Note for the card (not a ruling).** Step 1's own numbers temper the hope in (b): with (c)
  applied, JKP outside JST over 1990-2025 keeps 491 rows in 33 markets, N_eff 128, power 0.47 at
  IR 0.30, the same as the JST fiscal leg, and dropping the paper's international markets and
  years lowers it further. The card must measure the power of the chosen gate leg after both
  filters (quality and the paper's panel) and say so; a gain over JST alone is not given. Adding
  the fiscal series of the JKP markets outside JST (28 have one; CAN, NZL, IND, KOR long) is the
  place where extra rows can come from.

## Re-read note (power-scale-recompute-1, 2026-12-09; post hoc)

The figures above (0.47 at IR 0.30, and W128's later 0.826 against the lead's 0.60 rule,
`top-share-xc-2.md`) are on the **per-row** scale. On the **pooled per-period scale** of CoS ruling
R1 (`docs/DECISIONS.md`, #575): P = Phi(0.30 x sqrt(109 years) - 3.209) = **0.469** for W128's
design, below both 0.60 and 0.70. The re-test guard under W38 failed on both scales; W128 ran as a
new mechanism under the per-row rule of its day. **Results stand and count as counted** (W128,
+1 mechanism, +1 gate, failed).
