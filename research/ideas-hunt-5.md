# ideas-hunt-5: on bonds, currencies and commodities, one mechanism looks new and has some power on long open panels: the business-cycle currency premium (strong economies' currencies earn more). Its counting call can block it. Everything else found is one of the 148, filtered, contradicted by its own author, or weak

Literature and data lane `ideas-hunt-5`, 2026-12-09 (UTC). Branch `ideas-hunt-5` from `main`
e6af11a3 (merged with `main` 778929d7 during the lane). Reading, web search and arithmetic only.
**No statistic on any outcome, no card, no gate, no data download.** Network use: robots.txt
files of seven hosts (saved copies in `<cache>/ideas-hunt-5/2026-12-09/robots/`), one abstract
page (EconPapers, robots allow the path), and web searches. No data file was fetched and no raw
row was read. Nothing is re-scored, no count or verdict changes. In `ideas.md` this lane only
appends sketch rows and a pointer line. One `note` row is added to `tries.md`. The template is
`ideas-hunt-4.md` (same power method, same marks).

**Counts on `main`** (778929d7): `research/lib/ledgerconsistency1.py` prints **148 mechanisms,
30 tested by a strategy, 130 gates, ten kill-only passes** (W126 `policy-rate-xc`, #515, counted
under fed-hiking's mechanism, lead's call). **Mechanism bar p < 0.10 / 148 = 0.000676, one-sided
z 3.205.** Pick bar z 4.84 (`BAR.md`: N 1,761, N_eff 798). No candidate below gets near the pick
bar.

## In plain words

- The brief asked for mechanisms that predict **bond, currency or commodity** returns, are
  **not** among the 148, and can be tested with real power on long open panels. The ground is
  well trodden here. Carry, momentum, value and trend in all three asset classes are already
  mechanisms (`ts-carry`, the `xs-century-1` style book, `tsmom12`). Hedging pressure (W22),
  storage (W72), the term spread and term premium (W76, W78, W79), inflation uncertainty (W24),
  inflation memory (W60), bond supply (W69, W91), foreign official flows (W23), external deficits
  (W57), money growth (W106), policy news (W105) and gold's opportunity cost (W90) are gated. Most
  published bond predictors are transforms of yields, which fail F2.
- I found **one mechanism that, by my search, nobody here has gated or filtered and that has some
  power**:
  **`cycle-fx-xc`**: currencies of economies whose output is above trend (a high output gap)
  earn higher excess returns than currencies of weak economies. The authors read this as a risk
  premium for business-cycle risk, mostly through the spot rate, and unrelated to carry
  (Colacito, Riddiough and Sarno, JFE 2020). The long panel is JST: 16 currencies against the
  dollar, 1870-2020, with GDP for the gap and short rates for the interest leg. Power at IR 0.30,
  at an assumed N_eff, is about **0.44** (range 0.11-0.82). A modern monthly leg (open BIS
  exchange rates and policy rates, Dallas Fed real-time industrial production) can serve as the
  replication sample.
- **Its counting call can block it.** The state variable is the output gap, and W36's mechanism
  is "the output-gap premium" (Cooper and Priestley), dead. I think the channel is different: W36
  is the counter-cyclical equity premium (a high gap is followed by *low* returns), while here a
  high relative gap is followed by *high* currency returns, as compensation for exposure to the
  global cycle. If the lead counts it under W36, the re-test rule applies (power at IR 0.30 of at
  least 0.70 and twice W36's best earlier gate), and 0.44 does not meet it. Then it is dead before
  a card.
- **A data risk comes first**: JST's dollar exchange rate may be an annual average rather than a
  year-end rate in some years (`wide-37.md`). Averaged rates blur annual returns and can make a
  slow dose look predictive. The card lane checks this against BIS month-end rates before any
  number.
- Ranks 3-6 are weak, each for a stated reason. The US fiscal cycle and the dollar (Jiang 2021)
  is one series, and its own author finds that **foreign** fiscal conditions do not predict, so a
  country panel is contradicted in advance. Inflation experience and bond returns (Malmendier and
  Nagel 2016) is a belief channel (F1 ruling needed) with a very smooth dose. Open-interest growth
  (Hong and Yogo 2012) is probably W22's channel, and the CFTC's main web host now refuses AI
  agents (the held files stay usable). Fiscal cyclicality (Jiang 2022) is a slow cross-section
  of 16 countries.
- **Commodities: nothing new with open data.** Every commodity predictor I found is carry,
  momentum, hedging pressure, storage, the cycle (W36, W38), inflation (W24, W60), weather (W19,
  W29, W32) or slow diffusion of public prices (W124, F1).
- About forty other ideas map onto one of the 148, failed F1 or F2 earlier, or have no open data.
  They are listed with reasons below, so the next hunt does not repeat them.

## Method

As `ideas-hunt-4.md`, unchanged:

- **Novelty check.** Keyword searches over `research/` (gate names and channels in
  `gate-null.md`, rows of `ideas.md`, the wide-run filtered sets, survey-2..9, the triage and
  hunt records, `bsv-bar-1.md` and `aqr-century-bar-1.md` for the style families), plus the gate
  list printed by `ledgerconsistency1.gates()`. The match is by **channel**, the way the lead
  counts (same channel, same mechanism), not by data set or asset class.
- **Power**: P = Phi(IR x sqrt(N_eff) / 1.08 - 3.205), IR = annual information ratio per
  independent unit-year. N_eff = years x the effective number of independent markets, capped by
  the dose's own independent observations, rows x (1 - rho) / (1 + rho), when the dose is
  persistent. **Every N_eff here is assumed**: computing one would mean reading rows. The anchor
  is W125 (#512, JST annual, 1,585 rows, analytic power 0.83 at IR 0.30, so N_eff about 224).
  Currency rows in fixed-rate years (gold standard, Bretton Woods) carry little spot variance, so
  JST currency N_eff are set well below that scaling.
- **Paper size.** Colacito, Riddiough and Sarno report a high-minus-low Sharpe ratio of 0.72
  before costs, 1983-2016 [search snippet]. Spread over an effective breadth of about five
  independent currency bets, that is an IR of about 0.72 / sqrt(5) = 0.32 per unit-year. So IR
  0.30 is about the paper's in-sample size and IR 0.15 the realistic live size (half, the usual
  decay after publication).
- **Sources.** Robots.txt first, saved copies checked to be the real file. Licence text from the
  host's own page. "Open" means the owner's test. Licence silence = not open (CoS 04:41): such a
  source stays private until its own conditions of use are found. Tier rules as in the lane
  rules (CoS 16:57 and 04:41).
- `[memory]` = not re-read; `[search snippet]` = read only in a search result's summary. A card
  must check both against the paper first. Paper claims in the rejected table carry no mark and
  are all `[memory]`.

Power at the mechanism bar (z 3.205) for the assumed N_eff values used:

| Assumed N_eff | IR 0.15 | IR 0.30 | IR 0.50 |
|---:|---:|---:|---:|
| 220 | 0.13 | 0.82 | 1.00 |
| 120 | 0.046 | 0.44 | 0.97 |
| 80 | 0.025 | 0.24 | 0.83 |
| 50 | 0.013 | 0.11 | 0.53 |
| 45 | 0.012 | 0.090 | 0.46 |
| 40 | 0.010 | 0.074 | 0.39 |
| 30 | 0.007 | 0.046 | 0.25 |
| 20 | 0.005 | 0.025 | 0.13 |
| 15 | 0.004 | 0.017 | 0.079 |
| 10 | 0.003 | 0.010 | 0.041 |

## The ranked candidates

Data root `<cache>` = the repo's cache root. JST = Jorda-Schularick-Taylor Macrohistory R6
(CC BY-NC-SA 4.0; on disk, `<cache>/data-long-4/jst/`; 18 countries, annual 1870-2020). BIS =
BIS US-dollar exchange rates and central-bank policy rates (open: "Users may download, display,
print out, photocopy or redistribute any BIS Material for non-commercial purposes", per
`data-wide-3.md`; monthly exchange rates for about 150 economies from before 1960, per
`data-wide-4.md`). World Bank Pink Sheet (CC BY 4.0, on disk). Raw files are never committed.

| Rank | Candidate | Mechanism, and why it is not one of the 148 | Paper and sign | Open data (host, licence, history, units, as-known dating) | Rows; assumed N_eff (range) | Power at the assumed N_eff, IR 0.15 / 0.30 / 0.50 (range at 0.30) | F1 / F2 | Main risk |
|---:|---|---|---|---|---|---|---|---|
| 1 | `cycle-fx-xc` (long leg) | **Business-cycle currency premium**: a currency whose economy is strong relative to the base is more exposed to global business-cycle risk and earns a premium, mostly through the spot rate. The searches found no gate, filtered set or ideas row on output gaps or business cycles in currencies. The nearest: **W36** (output-gap premium in equities, counter-cyclical: a high gap is followed by low returns; dead), W62 / W65 (cycle synchronisation), `ts-carry` (interest differentials), W57 (external deficits), W124 (slow diffusion of real-activity news). The lead rules; see "In plain words" for why a W36 call blocks it | Colacito, Riddiough and Sarno, "Business cycles and currency returns", JFE 137(3), 2020, 659-678. 27 developed and emerging economies, monthly 1983-2016: sorting on the output-gap differential to the US gives monotonically higher spot and excess returns; HML Sharpe 0.72 before costs, 0.50 after costs (1999-2016); uncorrelated with carry and other currency factors [search snippet]. **b > 0** (a higher relative gap, a higher later currency excess return) | **JST**: real GDP per country for the gap; exchange rate per USD and short-term rate for the excess return, log(1 + i) - log(1 + i_US) + the change of log USD per unit [memory: column names and coverage, the card lane checks]. Gap: log real GDP minus its trailing 10-year log-linear trend (one-sided, no full-sample filter), minus the US gap. As known: GDP for year t is known early in t+1 in the modern era; the long series are modern reconstructions (the caveat the lead accepted for JST). Timing: gap of t against the currency excess return of t+2 (R106's lag) | about 1,900 currency-years (16 currencies x about 120 non-war years); **120 (50-220)**. Pegged years (1870-1914, 1950-1971) add rows with little spot variance; the information sits in floats (1919-1939 in part, 1971-2020) and devaluations. Gap acf about 0.6 assumed | **0.046 / 0.44 / 0.97** (0.11-0.82) | F1 (b): a risk premium. F2 passes outright: GDP is not the exchange rate. Control for the interest differential (carry) so the test is not `ts-carry`'s, fixed on the card | **Counting** (W36 call -> blocked by the re-test rule). **JST exchange rates may be annual averages** in some years (`wide-37.md`): averaging blurs and can fake predictability; check against BIS month-end rates first. **Seen data**: CRS's 1983-2016 for most of these 16 currencies (all likely in their 27); the unseen part is 1870-1982 and 2017-2020, mostly pegs and the 1970s. A t+2 lag dilutes a monthly-horizon effect |
| 2 | `cycle-fx-modern` (replication leg of rank 1) | The same mechanism as rank 1: +1 gate under it, not a new mechanism | As rank 1 | **BIS** monthly USD exchange rates and policy rates (policy rates stand in for money-market rates; CIP gaps after 2008 noted). **Dallas Fed real-time OECD database** (open by the CoS's ruling of 11:42 UTC 2026-12-08; cite the Dallas Fed and the OECD) for industrial-production vintages, so the gap is as known: one-sided trend on the vintage of month m [memory: vintage start about 1999 and country list; the card lane checks]. Robots of www.dallasfed.org: `User-agent: *`, disallows only `/api/` and `/Search` (saved copy) | Unseen part only: currencies outside CRS's 27 and all months after 2016, about 30 currencies; **45 (20-80)**, monthly gap acf about 0.95 | 0.012 / 0.090 / 0.46 (0.025-0.24) | as rank 1 | Mostly seen: 1999-2016 for CRS's currencies is their sample. Which 27 economies they used is not known here: the card lane reads the paper first and names the unseen part. Best used only as the replication sample for rank 1, split fixed on the card |
| 3 | `us-fiscal-fx` | **Reserve-asset fiscal channel**: when the US fiscal position weakens, the supply of reserve assets falls, intermediaries' reserve constraints tighten and global risk premia shift; a stronger US fiscal condition predicts a higher dollar excess return. Not W57 (current account, not the budget), not W69 / W91 (bond supply and maturity as a term-premium channel); nearest W99 (intermediaries' safe-asset holdings, dead). The lead rules | Jiang, "US fiscal cycle and the dollar", JME 124, 2021, 91-106: a stronger US fiscal condition predicts higher next-year dollar excess returns against foreign currencies, more so against high-dollar-beta currencies. **A stronger foreign fiscal condition has no such power** (EconPapers abstract, fetched 2026-12-09). **b > 0** | US federal surplus / GDP: JST revenue minus expenditure, or US Treasury fiscal data (keyless, already used by an earlier lane). Dollar excess return against an equal-weight JST basket. The reserve currency differs by era (sterling before 1914, the dollar after 1945): the card fixes the issuer and years. As known: fiscal-year accounts are known within months; t against t+1 | about 75 dollar-years 1946-2020 (pegged to 1971); one series; **30 (15-60)** | 0.007 / 0.046 / 0.25 (0.017-0.15) | F1 (b): a premium shift through intermediaries' constraints. F2 passes with controls (revenue follows the cycle and asset prices; control for own past dollar returns) | One series; the floating years are largely Jiang's sample. **His own result contradicts a country panel** (foreign fiscal does not predict), so no cross-country widening is allowed. A cleaner negative at best |
| 4 | `infl-experience-bonds` | **Experience-based inflation beliefs**: people weight the inflation of their own lifetimes; when experienced inflation is high, expected inflation and yields are too high, and long bonds later earn more. Not W60 (inflation memory: the Hurst persistence of inflation itself), not W24 (inflation uncertainty premium). Nearest W114 (sentiment: a belief error). The lead rules | Malmendier and Nagel, "Learning from inflation experiences", QJE 131(1), 2016, 53-87: experience-based expectations help predict survey forecast errors and the excess returns of long nominal bonds [search snippet; the bond regression's sign and form not seen]. **b > 0** (assumed from the reading: high experienced inflation, high later excess bond return) | **JST** CPI for the dose; bond total return minus bill rate for the outcome, 17 countries. Dose: experience-weighted past inflation with MN's weights for a representative cohort, fixed on the card (no yield in the dose). CPI from 1870 allows full lifetime windows only from about 1920. As known: CPI of t is known in t+1 | about 1,400 country-years 1920-2020 (wars excluded); **40 (20-80)**: a lifetime average is very smooth (acf above 0.95) | 0.010 / 0.074 / 0.39 (0.025-0.24) | **F1 (b) fails as written**: a belief error, not a premium (wide-62's S7 filtered inflation illusion on F1). Needs the lead's ruling, as W112 / W114 got. F2 passes outright: CPI is not the bond's price | Slow dose, few independent swings. Ideas-hunt-4 rejected investor experience for equities on F2 (past returns); here the dose is past inflation, so only F1 is at issue |
| 5 | `fiscal-cyclicality-fx` | **Fiscal-risk exposure of currencies**: currencies are priced like claims on government surpluses; countries whose surpluses load more on a common fiscal factor have higher interest rates and higher currency returns. Not rank 3's channel (exposure to a common fiscal factor, not reserve supply); not `ts-carry` if the interest leg is controlled. The lead rules | Jiang, "Fiscal cyclicality and currency risk premia", RFS 35(3), 2022, 1527-1552: higher surplus loading, higher interest rates and currency returns, in developed countries [search snippet]. **b > 0** | **JST** revenue minus expenditure over GDP, 16 countries; loading on the cross-country mean surplus over a trailing 20-year window; currency excess returns as rank 1 | about 1,500 currency-years; **20 (10-40)**: a rolling 20-year loading barely moves | 0.005 / 0.025 / 0.13 (0.010-0.074) | F1 (b): a premium. F2 passes with controls (surpluses follow the cycle) | Very slow characteristic; mostly explains the carry cross-section, so after the interest control little may be left. Cleaner negative at best |
| 6 | `oi-growth` | **Open-interest signal**: with limited risk-absorption capacity in futures markets, expected growth raises hedging demand and open interest; open interest growth then predicts commodity returns (+) and bond returns (-). **Probably W22's channel** (hedging pressure in futures markets, dead; W85-W88 positioning gates under it or near it). The lead rules | Hong and Yogo, "What does futures market interest tell us about the macroeconomy and asset prices?", JFE 105(3), 2012, 473-490: commodity open-interest movements predict commodity returns, bond returns and the short rate, beyond known predictors [search snippet]. **b > 0** (commodities), **b < 0** (bonds) | Futures open interest from the **CFTC legacy Commitments of Traders** files already held in the shared cache (1986-2025; public domain). **New**: www.cftc.gov refuses AI agents since about 2026-12-09 (see "The CFTC host" below); the held copy stays usable (CoS 08:14 UTC). No new fetch. Outcomes: Pink Sheet monthly commodity price index change (a spot proxy; futures excess returns are not open) and US Treasury excess returns from Board yields | about 200 months unseen (2009-2025; the paper's sample ends about 2008 [memory]); one aggregate series, 12-month growth acf about 0.9; **20 (10-40)** | 0.005 / 0.025 / 0.13 (0.010-0.074) | F1: an information signal (needs the information-class waiver) or W22's premium. F2 passes with controls (open interest follows prices) | Counting (W22, dead, re-test rule). Spot prices instead of futures returns. New files only through the public-reporting host after its terms are read |

Rank 1 comes first: the only candidate with power above 0.3 at IR 0.30, a premium channel, a
non-price dose and a built-in replication sample (rank 2). It stands or falls with the counting
call. Ranks 3-6 are informative only at IR 0.5 or more, and each has a second problem (own-author
counter-evidence, F1, slowness, W22).

**What a card lane for rank 1 must settle first** (step 1, no number): the lead's counting call
(new, or W36's; if W36's, stop: the re-test guard cannot pass). Then read the paper: its 27
economies, years, gap definition (filter, one-sided or not) and horizon; name the unseen part.
Check, from counts and dates only, which JST exchange-rate years are averages (BIS month-end rates
overlap from the 1950s for most currencies, from 1791 for sterling). Fix the war exclusions, the
peg handling (keep pegs, or floats only), the carry control and the lag (t+2 proposed). Then the
card, with rule (b) power at IR 0.15 and 0.30 shown before any number.

## Rejected, with the reason

| Idea (paper) | Reason |
|---|---|
| Currency carry, forward premium, dollar carry (Lustig, Roussanov and Verdelhan 2014: the average forward discount predicts the dollar) | `ts-carry`'s mechanism (interest differentials); BSV and AQR century carry are under it (`bsv-bar-1.md`) |
| Currency, bond and commodity momentum; time-series trend | The `xs-century-1` style book and `tsmom12` (`bsv-bar-1.md` family mapping) |
| Currency value (PPP, real exchange rate), bond value (real yield) | `xs-century-1`'s value; `fx-value-real-1` dead; `ts-value` row |
| Forward-rate factor (Cochrane and Piazzesi 2005), forward spread (Fama and Bliss 1987), cycle factor (Cieslak and Povala 2015), survey-minus-yield premia (Piazzesi, Salomao and Schneider 2015) | F2: transforms of the bond's own yields; the term-spread / term-premium channel is `ts-carry`'s (W76, W78, W79) |
| Macro factors for bond premia (Ludvigson and Ng 2009); consumption-income ratio for bonds (Pozzi, long-run panel); growth and inflation uncertainty (Gargano, Pettenuzzo and Timmermann 2019) | W36's / W38's cycle channels; inflation uncertainty is W24's |
| Inflation disagreement, inflation-risk premia | W24's mechanism (W66, W70, W74, W103 under it) |
| Demographics and the yield curve (Favero, Gozluklu and Yang 2016: the middle-aged / young ratio) | The age-structure mechanism of `demography-xc-1`: F1-filtered by wide-20, power 0.03-0.08 |
| Government debt supply and maturity (Greenwood and Vayanos 2014); MBS duration and convexity hedging (Hanson 2014; Malkhozov, Mueller, Vedolin and Venter 2016) | W69's preferred-habitat supply / W91's duration supply; `bond-supply-xc` is already sketched (ideas-triage-3) |
| Pension and insurer demand for long bonds (Greenwood and Vissing-Jorgensen 2018) | Preferred habitat from the demand side: W69 / W91 |
| Debt-issue maturity (Baker, Greenwood and Wurgler 2003) | W46's market-timing channel |
| Foreign official holdings of Treasuries; reserve accumulation and FX intervention | W23's mechanism (W89 and W95 under it) |
| Net foreign assets and currency premia (Della Corte, Riddiough and Sarno 2016) | W57 (already rejected by ideas-hunt-4) |
| Broker-dealer balance sheets and commodity returns (Etula 2013), and currencies | The intermediary channel (W39, W99; dead), re-test rule |
| Producer default risk and hedging demand (Acharya, Lochstoer and Ramadorai 2013); index-investor positions in oil (Hamilton and Wu) | W22's hedging pressure; W85 crowding |
| Inventories, convenience yield, basis | W72 storage (dead); basis is `ts-carry`'s |
| Real interest rates and commodity prices (Frankel) | W90 gold's opportunity cost; carry |
| Industrial production growth, inflation and money as commodity predictors (the 140-year commodity predictability papers); commodity-futures state variables 1877- (Levine, Ooi, Richardson and Sasseville 2018: backwardation, inflation) | W36 / W38 (cycle), W24 / W60 (inflation), W106 (money), `ts-carry` (backwardation) |
| Commodity export prices and currencies (Jeanneret and Sokolovski 2025; Chen, Rogoff and Rossi 2010) | Slow diffusion of public prices: F1, W124's channel; `commodity-currency` already listed (survey-8) |
| Economic momentum in currencies (Dahlquist and Hasseltoft 2020) | Slow diffusion of macro news: W124's channel |
| Taylor-rule fundamentals (Molodtsova and Papell 2009) | The monetary environment (`fed-hiking`'s, W126 under it) plus rank 1's gap; not separate |
| Commodity trade and the carry trade (Ready, Roussanov and Ward 2017); trade-network centrality (Richmond 2019); country size (Hassan 2013) | Explanations of the interest-rate cross-section (`ts-carry`'s); very persistent characteristics; the trade data need registration or sit on an IMF host (P13, hand download only) |
| Sovereign CDS and ratings for currencies (Della Corte, Sarno, Schmeling and Wagner 2022) | Commercial data |
| FX order flow (Evans and Lyons 2002; Menkhoff, Sarno, Schmeling and Schrimpf 2016) | Commercial data |
| Global FX volatility, downside risk, option skew | F2: functions of prices |
| Rare disasters in currencies (Farhi and Gabaix 2016) | W30's rare-disaster premium |
| Geopolitical risk and gold or oil | W25 |
| ENSO, temperature, drought, monsoon | W19, W29, W32 / W43; `monsoon-gold` parked |
| Gold: festivals, official flows, gold-platinum ratio | W13, W95, `gold-platinum` (dead on power) |
| Elections, partisanship, cabinet collapse for bonds and currencies | W121, W41 |
| Credit booms for bonds | W51 |
| Banking crises and risk premia in bonds and currencies (Muir 2017) | `crisis-premium-xc` already sketched (ideas-triage-3 rank 6); a bond or currency leg is +1 gate under it, not new |
| Top income share and real rates (Mian, Straub and Sufi 2021) | No signed return claim; would sit under ideas-hunt-4's `top-share-xc` |
| External sovereign bonds since 1815 (Meyer, Reinhart and Trebesch 2022) | No non-price predictability claim (spreads are prices, F2; debt is W69). Data set: licence not yet ruled; a data lead only (private lane file) |
| Long commodity price panels (Jacks 2019; Harvey, Kellard, Madsen and Wohar 2010) | No non-price signed claim that is not one of the above; data: licence not yet ruled (private lane file) |
| US fiscal condition, cross-country version | Contradicted by Jiang (2021) himself (rank 3) |

## Browser and hand items for the CoS

None of these was fetched by this lane.

| Item | Host status | Why |
|---|---|---|
| **CFTC main host refuses AI agents** | See "The CFTC host" below | Ruled by the CoS (08:14 UTC): Tier 1; refreshes by the owner's hand only |
| Colacito, Riddiough and Sarno working paper: the 27 economies, years, gap filter and horizon | Hosts in the private lane file (robots not checked). The journal version is behind a paywall | Rank 1's seen / unseen split |
| Jiang (2021) full text: sample years, fiscal measure | Journal paywall; working-paper host in the private lane file (not checked) | Rank 3's seen years |
| Malmendier and Nagel (2016): the bond regression (sign, weights, horizon) | Journal paywall; working-paper copies in the private lane file (not checked) | Rank 4's sign |
| Dallas Fed real-time OECD database: vintage start, country list | Open (CoS 11:42 UTC 2026-12-08); robots allow except `/api/` and `/Search` | Rank 2's dose; a card lane fetches |

BIS (ranks 1-2) needs no browser: open terms, data.bis.org robots allow all. JST and the Pink
Sheet are on disk.

## The CFTC host

- **www.cftc.gov refuses AI agents since about 2026-12-09.** This lane's saved copy of its
  robots.txt (2026-12-09 07:57 UTC) disallows the whole site for Claude agents. As far as the
  records tell, the change came after 2026-12-08 00:35 UTC: `data-wide-3` read robots.txt first
  on every host and then fetched the disaggregated files from that host at 00:35-00:36 UTC; its
  copy of robots.txt was not saved, so the exact date of the change is not known.
- **Earlier fetches predate our reading of the new file**: the legacy and financial-futures
  zips (`<cache>/cftc/`, file dates 2026-11-13, no manifest) and the disaggregated zips
  (`<cache>/data-wide-3/cftc/2026-12-08/`, manifest times 2026-12-08 00:35-00:36 UTC, data
  through 2026-12-01).
- **CoS ruling (2026-12-09 08:14 UTC)**: the host is Tier 1; no agent, script or browser agent
  touches it again; refreshes by the owner's hand only. **The held copy stays fully usable**, for
  reproduction and new tests (public-domain US government files; the source stays open and
  named). Cards using it state the data end date (held copy frozen as above). New fetches go
  through the separate public-reporting host (publicreporting.cftc.gov) only after a lane has read
  its terms and found nothing against automated use, honouring its crawl delay.

## Inputs read

`ideas-hunt-4.md` (template), `ideas-triage-3.md`, `gate-null.md` (count sections after
summary-31, W125 and W126; gate list through `ledgerconsistency1.py`), `bsv-bar-1.md` (family
mapping), `wide-11.md` (F1 / F2), `wide-37.md` (the JST exchange-rate averaging caveat),
`data-wide-3.md` and `data-wide-4.md` (BIS terms and coverage), `ideas.md` (rows on bonds,
currencies and commodities), `gate-power-2.md`, `SUMMARY.md` ("What we know now"), keyword
searches over `research/` for every ranked and rejected idea. Web: search results for the four
ranked papers and for long-run bond and commodity predictability; one page fetched (the
EconPapers abstract of Jiang 2021).

Counts unchanged by this lane. One `note` row in `tries.md` (no try, no gate).

## Lead's ruling, 2026-12-09

- **Rank 1 `cycle-fx-xc`: a NEW mechanism, the business-cycle currency premium** (relative output
  gap -> later currency excess return, a cross-sectional compensation for exposure to the global
  business cycle). It is not W36's mechanism (output gap -> equity returns, counter-cyclical).
  Counted only when it is first gated; no count changes now.
- **PARKED**: power 0.44 at IR 0.30 rests on an assumed N_eff, and the JST exchange-rate
  averaging doubt (`wide-37.md`) is open. It is reopened only with a design whose power at IR
  0.30 is at least 0.70, stated with a measured N_eff (counts and dose autocorrelation only)
  before any outcome number.
- **Rank 2 `cycle-fx-modern`: PARKED** with rank 1, as its replication leg only (power 0.090 at
  IR 0.30 alone).
- **Rank 3 `us-fiscal-fx`: DROPPED**: one series, power 0.046 at IR 0.30, and the author's own
  result rules out a country panel; a cleaner negative at best.
- **Rank 4 `infl-experience-bonds`: DROPPED**: fails F1 as written (a belief error, not a
  premium) and its dose is very smooth (power 0.074 at IR 0.30).
- **Rank 5 `fiscal-cyclicality-fx`: DROPPED**: power 0.025 at IR 0.30, a nearly constant
  characteristic that mostly restates carry.
- **Rank 6 `oi-growth`: DROPPED**: probably W22's channel (dead, re-test rule) and power 0.025
  at IR 0.30. The held CFTC files stay usable (CoS 08:14 UTC); that does not change the call.
- Counts unchanged.
