# turnover-xc-1 step 1: new mechanism by my reading (market liquidity premium), source open (World Bank WDI turnover ratio, CC BY 4.0, with past vintages from 1998), analytic power 0.66 at IR 0.30 and 0.08 at IR 0.15 on N_eff 169 measured on the dose alone. If the lead counts it under W9 or W114 (both dead), the re-test guard fails (0.66 < 0.70)

Lane `turnover-xc-1`, 2026-12-09 (UTC), branch `turnover-xc-1` from `main` 40841423 (merged
with later `main`). Idea: `research/ideas-hunt-4.md` rank 3 (`turnover-xc`, PR #521).
**Step 1 only. No outcome number: no return value was parsed or read.** From the JKP country
file only the `location` and `date` columns of rows that carry a return were read, to count
coverage. No card, no gate, no try. Counts unchanged: 148 mechanisms, 30 tested by a strategy,
129 gates (`gate-null.md` "Count after W125"; `ledgerconsistency1.py` agrees). Bar
0.10 / 148 = 0.000676, z 3.205 (z 3.207 at 149 if this becomes a new mechanism).

Code: `research/lib/turnoverxc1_fetch.py` (polite API fetch), `research/lib/turnoverxc1_step1.py`
(coverage, vintages, dose persistence, power; prints statistics only). Data: 210 MB under
`<cache>/turnover-xc-1/2026-12-09/`: 40 scripted API files with a sha256 line each in `api/manifest.jsonl`,
17 hand-fetched files (robots copies, terms pages, metadata) in `MANIFEST-extra.jsonl`. Nothing
downloaded is committed.

## In plain words

- **Counting (lead's call).** "High market turnover, lower later returns", read as a
  **market liquidity premium** (when the whole market is cheap to trade, investors accept a
  lower premium; Amihud and Mendelson 1986, Amihud 2002, Jones 2002), is in my reading **not**
  W9's mechanism and **not** W114's. W9 (`dealer-backlog`) and W88 under it are the
  Grossman-Miller payment to a liquidity provider who absorbs a specific order imbalance and is
  paid by the reversal over days. W114 is consumer-survey sentiment as a contrarian signal.
  Neither uses the market's trading cost or activity as a priced state. The nearest earlier
  items are not gates: wide-1's Q3 (an Amihud premium, killed in a brainstorm as "moves with
  volatility", no number) and `volume-1` (the six ETFs' own volume, a screen). W106 ("money
  growth as a priced liquidity state") shares the word, not the state variable (the money
  stock, not the cost of trading shares).
- **If the lead puts it under W9 or W114 anyway**, the re-test rule applies. Both mechanisms
  are dead. Every earlier gate of each is far below 0.70 at IR 0.30 (best: R114 / R117 at 0.11),
  so "twice the best" is easy, but the candidate itself has 0.66 on the as-known design, under
  the 0.70 floor. **The guard fails and the idea stops**, unless the lead credits year
  effects (see Power: that number is mechanical and I do not credit it).
- **Source: open.** The brief named GFDD `GFDD.EM.01`. GFDD's turnover series is a copy of the
  WDI series (log correlation 0.985, median absolute difference 0.000 on 2,154 shared values),
  ends with data year 2020 and has no past vintages in the API. Its metadata names an S&P
  product as a source and carries no licence field. **The card should use WDI
  `CM.MKT.TRNR` instead**: the same World Federation of Exchanges data, an explicit
  `License_Type: CC BY-4.0` in the series metadata (current and archive), data 1975-2024, and
  **past vintages in the WDI Database Archives** (144 vintages listed; the series is in them
  from the April 1998 vintage on).
- **As-known dating matters.** Values first published before the December 2015 switch from
  S&P to WFE data differ from today's values: median absolute log difference 0.157, 60% differ
  by more than 10% (data years 1989-2014). From 2015 on, 10% differ by more than 10%. The
  publication lag is 2 years for data years 1996-2003 (April vintages) and 1 year for most
  later years; the 2021 data first appear in the 2024 vintage.
- **Power** (triage-2/3's analytic method, N_eff measured on the dose only): **0.080 / 0.656 /
  0.998 at IR 0.15 / 0.30 / 0.50** on the proposed as-known design (88 markets, 1,657
  market-years, dose years 1991-2022, N_eff 169). Realistic live effect (IR 0.15): about 8%.
  It is a gate that can see the paper's size, not a realistic one.
- **Contrary evidence**: Bekaert, Harvey and Lundblad (2007, RFS 20(6)) find in emerging
  markets that a zero-return liquidity measure predicts returns and turnover does not
  `[memory and ideas-hunt-4's search snippet; not re-read]`.

## (a) Counting

Mechanisms read exactly (`gate-null.md`, `wide-1.md`, `wide-5.md`, `wide-54.md`,
`cards/sentiment-eu-1.md`, `sentiment-eu-rep-1.md`, `ec-industry-rep-1.md`):

| Mechanism | Gates | Channel as recorded | Same as turnover-xc? |
|---|---|---|---|
| W9 `dealer-backlog` | W9 (wide-5, fails, wrong sign), W88 `dealer-cushion` (wide-54, fails; lead: under W9) | "a liquidity provider who absorbs an order imbalance is paid by the reversal that follows, and more the larger the imbalance" (Grossman-Miller); dose: dealers' unexpected share of a Treasury auction, or dealers' net position; horizon 5 sessions / 4 weeks | No: a payment for absorbing one imbalance, over days. turnover-xc's dose is the market's trading activity as a proxy for its trading cost, and the claim is a premium level over 1-3 years |
| W114 `sentiment-eu` | W114, R114, W117, R117, W122 (all dead or failed) | consumer (and business) survey confidence as a contrarian predictor of country returns (Schmeling 2009) | No on the liquidity-premium reading. Yes on Baker and Stein's (2004) reading, where turnover measures irrational investors' presence (sentiment). That reading is mispricing and would also fail F1, so the card must take the premium reading |
| W106 `money-growth` | W106, R106, R106b, W-trilemma stopped | money growth as a priced liquidity state (portfolio balance, excess liquidity) | No: the money stock, not the trading cost of shares |

Earlier non-gate items: wide-1 Q3 "Waiting time (price impact per dollar traded) earns a
premium | Amihud ratio | Kill. Moves with volatility" (a brainstorm kill, no number, not a
mechanism in the count); wide-1 G4 / Q2 (provider payment, hourly reversal; W9's family);
`volume-1` (the six ETFs' own volume, a screen). Q3's reason is a real risk for the card:
turnover rises with volatility, so the card controls for the market's own realised volatility
of year t (see outline).

**My call: new mechanism** (aggregate equity-market liquidity as a priced state). The lead
decides.

**Re-test guard if the lead counts it under a dead mechanism** (DECISIONS 2026-12-09; every
earlier gate; same analytic formula, z 3.205; N_eff from each gate's own record):

| Gate | Mechanism | N_eff (record) | P at IR 0.15 / 0.30 / 0.50 |
|---|---|---:|---|
| W9 | W9 | about 17 (one series, auctions 2008-2025) | 0.004 / 0.020 / 0.097 |
| W88 | W9 | about 14 (886 weeks, dose acf 0.969: cap 886 x 0.031 / 1.969) | 0.004 / 0.015 / 0.070 |
| W114 | W114 | about 27 country-years | 0.007 / 0.039 / 0.212 |
| W117 | W114 | about 27 | 0.007 / 0.039 / 0.212 |
| R114 | W114 | about 51 | 0.013 / 0.111 / 0.540 |
| R117 | W114 | about 51 | 0.013 / 0.111 / 0.540 |
| W122 | W114 | about 44 years | 0.011 / 0.087 / 0.447 |
| **this candidate** (as-known design) | - | 169 (measured, below) | 0.080 / **0.656** / 0.998 |

Condition 2 (at least twice the best earlier gate, 2 x 0.111 = 0.22) is met; condition 1
(at least 0.70) is **not**. Under W9 or W114 the idea stops at step 1.

## (b) Source

**Robots** (real copies saved and checked, `<cache>/turnover-xc-1/2026-12-09/robots/`):
`api.worldbank.org/robots.txt` returns HTTP 404 (a JSON "Resource not found", no file: no
restriction); `datacatalog.worldbank.org` has only a `Sitemap:` line; `www.worldbank.org` has
`User-agent: * / Allow: /` plus disallows for platform, search and retired news paths (the legal
pages used here are allowed); `databank.worldbank.org/robots.txt` redirects to an error page (no
file; not used). No file names Claude or AI agents. Tier: none.

**Terms** (saved, `terms/`): World Bank "Terms of Use for Datasets"
(`www.worldbank.org/ext/en/legal/terms-conditions/datasets`, fetched 2026-12-09), quoted:

> "Unless specifically labeled otherwise, these Datasets are provided to you under a Creative
> Commons Attribution 4.0 International License (CC BY 4.0), with the additional terms below."

> "You may use our application programming interfaces ("APIs") to facilitate access to the
> Datasets, whether through a separate Web site or through another type of software
> application."

> "Some datasets and indicators are provided by third parties, and may not be redistributed or
> reused without the consent of the original data provider ... Where applicable, these
> conditions are included in the dataset or indicator metadata."

The additional terms are a mediation/arbitration clause and an attribution format ("The World
Bank: Dataset name: Data source (if known)"). Automated API access is expressly allowed.

**Series metadata** (API, saved): `CM.MKT.TRNR` (WDI, source 2, and WDI Database Archives,
source 57): `License_Type: CC BY-4.0`, `License_URL: https://datacatalog.worldbank.org/public-licenses#cc-by`,
source "World Federation of Exchanges database", reference period 1975-2024; methodology:
electronic-order-book domestic shares traded / month-end domestic market capitalisation, monthly
average x 12; "Stock market data were previously sourced from Standard & Poor's until they
discontinued their "Global Stock Markets Factbook" and database in April 2013. Time series have
been replaced in December 2015 with data from the World Federation of Exchanges". `GFDD.EM.01`
(source 32): no licence field; source "World Federation of Exchanges; Global Stock Markets
Factbook and supplemental S&P data, Standard & Poor's"; last updated 2022-09-23.

**Ruling (owner's source test): OPEN.** Free, no account, CC BY 4.0 labelled on the series
itself, API use allowed. Prefer WDI `CM.MKT.TRNR` over GFDD `GFDD.EM.01`: the WDI series carries
the explicit label (no third-party exception), runs two more data years and has vintages.
Cite "The World Bank: World Development Indicators (and WDI Database Archives): Stocks traded,
turnover ratio of domestic shares (%): World Federation of Exchanges". Files are never committed;
the licensed-data rule applies (agents see statistics only).

**Fetch** (`turnoverxc1_fetch.py`): one request at a time, 2-second gap, cached files never
re-fetched, a generic User-Agent; 40 scripted requests (current WDI, final GFDD, the version list,
the last archive vintage of each of the 37 calendar years with a vintage, 1989-2026) plus 17 by
hand (robots files, two terms pages, indicator and source metadata, one test page).

**Coverage** (economies with a value; ISO3 codes, aggregates dropped):

| Series | Economies | Values | Years | Economies per year |
|---|---:|---:|---|---|
| WDI `CM.MKT.TRNR` (current, 2026-11-11 release) | 145 | 4,205 | 1975-2024 | 1975: 14, 1980: 37, 1985: 49, 1990: 51, 1995: 100, 2000: 110, 2005: 112, 2010: 119, 2015: 104, 2020: 117, 2022: 116, 2024: 109 |
| GFDD `GFDD.EM.01` (final, 2022-09) | 95 | 2,225 | 1975-2020 | 1990: 27, 2000: 66, 2010: 75, 2020: 62 |
| JKP country market returns (full calendar years) | 95 | - | to 2025 (89 markets have 2025) | - |

87 WDI economies have JKP returns (85 for GFDD). On the proposed design (dose with five past
years, return year as below, within JKP), 88 markets enter (vintages hold some markets that the
current release has dropped); markets per dose year: 1995: 23, 2000: 55, 2005: 73, 2010: 85,
2015: 48, 2020: 49, 2022: 48. The fall after 2014 is the S&P-to-WFE switch (WFE covers fewer
exchanges).

**Vintages (as-known dating).** The WDI Database Archives list 144 vintages, 1989-04 to
2026-11. The turnover series is absent from the 1989-1997 vintages and present from 1998-04
(data years 1986-1996) on. Publication lag (year of the first year-end vintage that holds the
value minus the data year): data years 1985-1995 are first seen in the 1998 vintage (lag 3 to
13, so not as-known for those years); 1996-2003: 2 (April vintages, so published about April
of t+2); 2004-2020: mostly 1; 2021: 3; 2022: 2; 2024: 1. Revisions, first published against
today's value (abs log difference): all 4,201 pairs median 0.076, 90th percentile 0.78, 46% above
0.10; data years 1989-2014 median 0.157 (60% above 0.10); 2015-2025 median 0.000 (10% above
0.10). The large pre-2015 revisions are the December 2015 replacement of the S&P series by WFE
data. **The card must use first-published vintages**; today's file would mix a definition the
market never saw.

Not done: the intra-year vintages (only the last vintage of each calendar year was fetched), so
the publication month is known only to the year. The card lane may fetch the 107 others (about
5.7 MB each) to date each value to its month; the outline below uses a conservative yearly rule
instead.

## (c) Power

Method as triage-2/3 and trilemma-shock-xc-1: P = Phi(IR x sqrt(N_eff) / 1.08 - z), z 3.207
(149 mechanisms). N_eff = dose years x effective markets, where effective markets =
M / (1 + (M - 1) x mean pairwise correlation of the dose across markets, pairs with at least 10
shared years), capped by rows x (1 - acf1) / (1 + acf1). **Everything is measured on the dose;
no return was read.**

Dose: d(m, t) = log TR(m, t) minus the mean of log TR(m, t-5..t-1), all six values taken from the
same vintage (the first that holds year t). Return year for coverage only: t + 2 (R106's timing).

| Design | Markets | Rows | Dose years | Pair corr | Eff. markets | acf1 | N_eff | P at IR 0.15 / 0.30 / 0.50 |
|---|---:|---:|---|---:|---:|---:|---:|---|
| current WDI values (not as-known) | 81 | 1,479 | 1990-2023 | 0.276 | 3.51 | 0.40 | 119 | 0.046 / 0.431 / 0.968 |
| as-known, return year t + 2 | 88 | 1,701 | 1991-2023 | 0.179 | 5.31 | 0.47 | 175 | 0.086 / 0.681 / 0.998 |
| **as-known, return year max(t + 2, first-vintage year + 1)** (proposed) | 88 | 1,657 | 1991-2022 | 0.180 | 5.28 | 0.47 | **169** | **0.080 / 0.656 / 0.998** |
| as-known, only values published by the end of t + 1 | 87 | 988 | 2004-2020 | 0.252 | 3.84 | 0.38 | 61 | 0.017 / 0.152 / 0.664 |
| as-known + year effects (upper bound, not credited) | 88 | 1,701 | 1991-2023 | -0.021 | 88 | 0.45 | 646 (cap) | 0.627 / 1.000 / 1.000 |
| current + year effects (upper bound, not credited) | 81 | 1,479 | 1990-2023 | -0.015 | 81 | 0.41 | 612 (cap) | 0.591 / 1.000 / 1.000 |

- Removing year means drives the dose's mean pairwise correlation to about -1/(M-1) by
  construction, so the formula counts every market as independent. Whether that is true depends
  on the returns' residual co-movement after year effects, which step 1 may not read. **I do not
  credit it**: the planning N_eff is 169.
- The dose is not persistent (acf1 about 0.47 after own-past demeaning; the cap, about 600, never
  binds). The binding factor is the common world turnover wave (mean pair correlation 0.18:
  about 5.3 effective markets).

**Structural break (electronic and high-frequency trading).** Turnover rose for reasons
unrelated to premia, at different dates in different markets. The proposed demeaning uses past
values only: (1) the own trailing five-year mean of log turnover (the same vintage), which removes
a level shift after five years and half of it after about two and a half; (2) the cross-market
mean of the dose in year t (year effects; the same-year cross-section, no later value), which
removes the common wave. No break date is estimated from the data; country-specific dates of the
move to electronic order books are not in this source, so no dummy. The 2015 S&P-to-WFE change
is handled by taking the whole dose inside one vintage. Post-2007 the WFE definition counts
electronic-order-book trades only, which lowers measured turnover in markets with much
off-book trading; the own-past demeaning absorbs it inside a vintage.

## Proposed card outline (not the card)

- **Claim and sign**: high market turnover (a liquid market) is followed by lower excess market
  returns; b < 0 (Jones 2002, US 1900-2000; to be re-read on the card). Channel: the market
  liquidity premium (F1 (b), a premium for bearing aggregate illiquidity); the sentiment reading
  is excluded as the channel.
- **Seen data, honestly**: Jones (2002) on the US 1900-2000; Bekaert, Harvey and Lundblad (2007)
  on emerging markets (negative for turnover); Baker and Stein (2004). The card names which
  markets and years those papers used (BHL: their emerging markets to about 2003) and treats the
  rest as unseen.
- **Dose**: as in Power, first-published vintage, own trailing 5-year mean removed, then year
  effects (year dummies in the fit). z-scored once over the panel's dose rows.
- **Outcome**: JKP country market return (USD, value-weighted) of the return year minus the US
  T-bill, as R111; return year = max(t + 2, year of the first year-end vintage holding t, plus 1);
  rows only where the return year is a full JKP year, to 2025.
- **Controls, fixed now (F2 with controls)**: own excess return of years t and t - 1 (turnover
  rises after gains: Statman, Thorley and Vorkink 2006 `[memory]`); the market's own realised
  volatility of year t from JKP monthly returns (wide-1 Q3's volatility objection); market fixed
  effects.
- **Fit and nulls**: pooled OLS, Driscoll-Kraay by year; earlier-dose calendars and shared-phase
  joint surrogates of the dose as in R114 (#284), both gating; rule (b) sized as the 2026-12-08
  rule.
- **Assumed N_eff for power: 169**, chosen as the dose-measured value of the exact proposed
  design (as-known values and timing), without credit for year effects; range 61 (only values
  published by t + 1) to 175. Power at that N_eff: 0.080 / 0.656 / 0.998 at IR 0.15 / 0.30 / 0.50.
  The card shows rule (b) power at IR 0.15 and 0.30 before any number.
- **Count**: +1 gate; +1 mechanism if the lead rules new. A pass is a kill-only pass needing its
  own replication on untouched data, which this panel does not leave (every market is used):
  the card should hold out a block fixed now (for example the markets that enter only from
  2000) or accept that a replication waits for new years.

## Follow-ups and items for the lead

1. **Counting call**: new (my reading) or under W9 / W114. Under either dead mechanism the
   guard fails (0.66 < 0.70) and the idea stops here.
2. Rank 4 `turnover-us-long` (Jones's own data host, US exchange turnover after 2000) was not
   part of this brief and nothing was fetched. Under the CoS refinement of 04:41 UTC its host
   (names Claude agents, disallows only query, search and user paths) is usable for a small
   named file list at a 10-second minimum gap after reading the terms; a separate lane does it.
3. If the card lane wants monthly as-known dating, fetch the remaining archive vintages (107
   files, about 610 MB at 5.7 MB each) with the same script, still under the 2 GB lane budget.

## Re-read note (power-scale-recompute-1, 2026-12-09; post hoc)

The figures above (0.66 / 0.08 at IR 0.30 / 0.15) are on the **per-row** scale. On the **pooled
per-period scale** of CoS ruling R1 (`docs/DECISIONS.md`, #575): P = Phi(0.30 x sqrt(24 years) -
3.209) = **0.041**. The conditional re-test guard fails on both scales. W127 ran later as a new
mechanism, stated under-powered; **its result stands and counts as counted**.
