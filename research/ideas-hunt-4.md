# ideas-hunt-4: two mechanisms look new and have real power on long open panels: the top income share (wealth moves to the rich, the premium falls) and aggregate turnover (market liquidity premium). Both need the lead's counting call and a source ruling. Everything else found is either one of the 148, filtered, or weak

Literature and data lane `ideas-hunt-4`, 2026-12-09 (UTC). Branch `ideas-hunt-4` from `main`
b91da7df (merged with `main` dcaf7de6 during the lane). Reading, web search and arithmetic only.
**No statistic on any outcome, no card, no gate, no data download.** Network use: robots.txt
files of six hosts (saved copies in `<cache>/ideas-hunt-4/2026-12-09/robots/`), one page each
from wid.world, datacatalog.worldbank.org and the Chinn-Ito page at web.pdx.edu (licence and
coverage only), and web searches. No data file was fetched, so no format sample either: a card
lane fetches. Nothing is re-scored, no count or verdict changes. In `ideas.md` this lane only
appends sketch rows and a pointer line. One `note` row is added to `tries.md`.

**Counts on `main`** (dcaf7de6): `gate-null.md` "Count after summary-31" gives 148 mechanisms, 30
tested by a strategy, 128 gates, ten kill-only passes. W125 `invest-rate-xc` (#512) was added
after it, under W48's mechanism by the lead's call, so by my count: **148 mechanisms, 129 gates;
mechanism bar p < 0.10 / 148 = 0.000676, one-sided z 3.205.** Pick bar z 4.84 (N 1,761, N_eff
798). `research/lib/ledgerconsistency1.py` currently prints 149 / 129. W125 has no count section,
so the script falls back to "new". Its verdict-table row says it is under W48. The next summary
lane should add the count section. No candidate below gets near the pick bar.

## In plain words

- The brief asked for mechanisms that are **not** among the 148 and can be tested with real
  power. I checked each idea against `gate-null.md` (all 129 gates, with the lead's
  classification), `ideas.md`, the filtered sets of the wide runs and the survey notes, using
  keyword searches. I found **two mechanisms that, by that search, nobody here has gated or
  filtered**:
  1. **`top-share-xc`**: when the top 1% income share rises, the equity premium falls, because
     the rich hold more stocks and are less risk-averse (Toda and Walsh, RFS 2020). The data are
     long country panels: the World Inequality Database (free, no account, robots allow) against
     JST returns, 16 countries, from about 1910. A second, modern leg uses the same database
     against JKP returns for markets outside JST, 1990-2023. That leg can serve as the untouched
     replication sample a kill-only pass would need. Power at IR 0.30 is about 0.58 (range
     0.15-0.88) on the long leg.
  2. **`turnover-xc`**: high aggregate share turnover comes before low market returns; high
     spreads come before high returns (Jones 2002, US 1900-2000; Baker and Stein 2004). Turnover
     ratios for about 45 markets with JKP returns, 1988-2021, come from the World Bank's Global
     Financial Development Database (CC BY 4.0). Power at IR 0.30 is about 0.49 (0.24-0.82).
     **Published evidence against it exists**: across emerging markets, Bekaert, Harvey and
     Lundblad (2007) find that turnover does *not* predict returns, while a zero-return liquidity
     measure does. That measure needs firm-level daily data, which is not open.
- Ranks 3 and 4 are weak: the US long turnover series (the data source is not yet ruled; one
  persistent series, power 0.15) and capital-account liberalisation (Chinn-Ito index; few
  episodes in markets with return data, power under 0.1).
- **Counting is the lead's call, as always.** `top-share-xc` could be argued to be W38's
  (consumption) or W114's (sentiment) mechanism. I think it is neither: the channel is the wealth
  distribution across agents with different risk aversion, and none of the 148 uses it.
  `turnover-xc` could be argued to be W9's (dealer liquidity provision, Grossman-Miller) or
  W114's (Baker-Stein read turnover as a sentiment gauge). The card must take the
  liquidity-premium reading, both for F1 and to stay clear of W114.
- About thirty other ideas I looked at map onto one of the 148, failed F1 or F2 earlier, or have
  no open data. They are listed with reasons below, so the next hunt does not repeat them.

## Method

- **Novelty check.** For each idea: keyword searches over `research/` (gate names and channels
  in `gate-null.md`, rows of `ideas.md`, the wide-run filtered sets, survey-2..9, the triage
  records), plus the gate list with classifications printed by `ledgerconsistency1.gates()` and
  `classify()`. The match is by **channel**, the way the lead counts (same channel, same
  mechanism), not by data set.
- **Power**: triage-2/3's analytic method, unchanged.
  P = Phi(IR x sqrt(N_eff) / 1.08 - 3.205), IR = annual information ratio per independent
  unit-year. N_eff = years x the effective number of independent markets. It is capped by the
  dose's own independent observations, rows x (1 - rho) / (1 + rho), when the dose is
  persistent. **Every N_eff here is assumed.** Computing one would mean reading rows. The nearest
  measured analogue is W125 (#512, the same JST annual design). Its card showed analytic power
  0.83 at IR 0.30, which implies N_eff about 224 for 1,585 rows. So the JST N_eff below are
  scaled from W125 by rows and by the dose's persistence.
- **Paper size.** Toda and Walsh report R^2 about 9% for the one-year US regression [search
  snippet, not re-read]. An R^2 of 9% is an IR of about sqrt(0.09 / 0.91) = 0.31 per year. So
  IR 0.30 is about the paper's in-sample size, and IR 0.15 is the realistic live size (half the
  paper, the usual decay after publication).
- **Sources.** Robots.txt first, saved copies checked to be the real file. Then the licence
  text, from the host's own page. "Open" means the owner's test: free, no account or special
  status, terms allow non-commercial use without republication. Where no licence text exists,
  I say so and leave the ruling to the CoS. The precedent is Goyal-Welch: "no licence, posted
  publicly: OPEN".
- Claims marked `[memory]` were not re-read. `[search snippet]` means read only in a search
  result's summary. A card must check both against the paper first.

Power at the mechanism bar (z 3.205) for the N_eff values used:

| N_eff | IR 0.15 | IR 0.30 | IR 0.50 |
|---:|---:|---:|---:|
| 250 | 0.16 | 0.88 | 1.00 |
| 220 | 0.13 | 0.82 | 1.00 |
| 150 | 0.066 | 0.58 | 0.99 |
| 130 | 0.052 | 0.49 | 0.98 |
| 100 | 0.035 | 0.34 | 0.92 |
| 80 | 0.025 | 0.24 | 0.83 |
| 60 | 0.017 | 0.15 | 0.65 |
| 40 | 0.010 | 0.074 | 0.39 |
| 25 | 0.006 | 0.035 | 0.19 |
| 15 | 0.004 | 0.017 | 0.079 |

## The ranked candidates

Data root `<cache>` = the repo's cache root. JST = Jorda-Schularick-Taylor Macrohistory R6
(CC BY-NC-SA 4.0; on disk, `<cache>/data-long-4/jst/`). JKP = Jensen-Kelly-Pedersen country market
returns (CC BY-NC 4.0; on disk, `<cache>/data-wide-3/jkp/2026-12-08/`; 95 markets, 35 by 1990,
49 by 2000, per `data-wide-3.md`). Raw files are never committed.

| Rank | Candidate | Mechanism, and why it is not one of the 148 | Paper and sign | Open data (host, licence, history, units, as-known dating) | Rows; N_eff (range) | Power IR 0.15 / 0.30 / 0.50 (range at 0.30) | F1 / F2 | Main risk |
|---:|---|---|---|---|---|---|---|---|
| 1 | `top-share-xc` (long leg) | **Wealth-distribution premium.** With heterogeneous risk aversion (or beliefs), a shift of wealth to the agents who hold more stocks lowers the market price of risk. The searches found no gate, filtered set or ideas row on inequality, top shares or the wealth distribution. The nearest mechanisms: W38 (aggregate consumption cycle: a different state variable, aggregate rather than distributional), W114 (consumer sentiment: a survey of beliefs), W96 (labour share: the factor split of income, not its split across households). The lead rules | Toda and Walsh, "The Equity Premium and the One Percent", RFS 33(8), 2020, 3583-3623 (EconPapers also lists Van Nieuwerburgh as an author; the working paper lists two, so check). US: a rise in the top 1% income share comes before lower one-year excess market returns, robust to the price-dividend ratio and cay, out of sample, and with estate-tax changes as an instrument. A cross-country panel shows the same inverse relation, stronger in emerging markets [search snippet]. **b < 0** | **World Inequality Database** (wid.world). Robots: `User-agent: * / Disallow:` (empty, allows all; saved copy). No licence or terms text on the data page (fetched 2026-12-09), only a privacy page. Free, no account, a "Download full dataset" button. Open by the Goyal-Welch precedent if the CoS agrees. Top 1% fiscal-income share, annual, in %. Long series [memory]: US 1913-, France 1900-, UK 1908- (gaps), Japan 1886-, Sweden 1903-, Netherlands 1914-, Denmark 1903-, Norway 1875- (gaps), Finland 1920-, Switzerland 1933-, Australia 1921-, Spain and Portugal 1930s-, Germany 1891- (gaps), Italy 1974-. As known: tax statistics appear 1-3 years after the income year, and the long series are modern reconstructions (Piketty-Saez style), the same caveat the lead accepted for JST. Timing: dose of year t against the return of t+3 (one year more than R106's t+2, for the tax lag). Returns: JST `eq_tr` and `bill_rate` | about 1,100 country-years with dose and return (14 countries, wars excluded as the card fixes them); **150 (60-250)**. The dose is the share minus its trailing 10-year mean (W125's form), acf about 0.7 assumed. A detrended level, as the paper uses, is more persistent (rho 0.9 -> cap about 60) | **0.066 / 0.58 / 0.99** (0.15-0.88) | F1 (b): a risk premium (aggregate risk aversion), no waiver needed. F2: **passes with controls**. Top fiscal incomes include dividends, and in the US series capital gains, so the dose follows the market. Use the series without capital gains where it exists, and control for own excess returns of t and t-1 (fixed on the card) | **Seen data**: the US years to about 2015 and the paper's international panel. Which countries and years that panel holds is not known here: the card lane reads the paper first, and the unseen part (likely pre-1960 outside the US) is named before any number. Reverse causality through capital gains. The tax-data lag makes as-known dating rough. A slow dose with few independent swings per country |
| 2 | `top-share-wide` (replication leg of rank 1) | The same mechanism as rank 1: +1 gate under it, not a new mechanism | As rank 1 (the international panel, stronger in emerging markets) | World Inequality Database, top 1% pre-tax national income share (its distributional national accounts), about 70 markets from 1980 [memory]. Many are modelled from surveys and interpolated, so the series are smooth and not as known. JKP market returns (USD over the US T-bill, as R111) for markets outside JST | about 750 market-years (30 markets x 25 years, 1990-2023); 100 (60-150) | 0.035 / 0.34 / 0.92 (0.15-0.58) | as rank 1 | Modelled, smoothed doses (more persistent, fewer independent swings). The years overlap the paper's panel. Best used as the untouched sample for rank 1's replication: the card fixes this split before any number |
| 3 | `turnover-xc` | **Market liquidity premium**: when the market is liquid (high turnover, low spreads), investors accept a lower premium. The searches found no gate, filtered set or ideas row on aggregate equity liquidity. `volume-1` screened the six ETFs' own weekly volume (a screen, not a gate, not a mechanism; nothing found). The nearest mechanisms: W9 / W88 (dealer inventory and price pressure around Treasury auctions) and W114 (sentiment; Baker and Stein read turnover as sentiment). The lead rules | Jones (2002), "A century of stock market liquidity and trading costs" (Columbia working paper): high turnover predicts low, and high spreads high, excess returns up to three years ahead, US 1900-2000 [search snippet]. Baker and Stein (2004, JFM): market liquidity as a sentiment indicator, the same sign `[memory]`. **b < 0 for turnover.** Against it: Bekaert, Harvey and Lundblad (2007, RFS 20(6)) find, in emerging markets, that their zero-return measure predicts returns and that "alternative measures such as turnover do not" [search snippet] | **World Bank Global Financial Development Database**, `GFDD.EM.01` stock market turnover ratio (value traded / average market capitalisation, %). Data catalogue page (fetched 2026-12-09): "License: Creative Commons Attribution 4.0". Public, bulk CSV and Excel zips. Robots of datacatalog.worldbank.org: only a sitemap line, allows all (saved copy). Annual, 214 economies, about 1988-2021 for markets with exchanges; the original source is the World Federation of Exchanges and S&P. The database is discontinued after 2021 (successor FinData). As known: exchange statistics are monthly and near real time, so year t is known early in t+1. Timing: t against t+2 (R106's). Returns: JKP market returns | about 1,300 market-years (45 markets, outcome years 1992-2023); **130 (80-220)**. Dose: log turnover minus its trailing 5-year mean, with year effects (the world turnover wave of the 2000s), acf about 0.6 assumed | **0.052 / 0.49 / 0.98** (0.24-0.82) | F1 (b) only on the **liquidity-premium** reading (Amihud and Mendelson; Pastor and Stambaugh). The sentiment reading is mispricing and would fail F1. The card must state the premium channel. F2: **passes with controls**. Turnover rises after gains (Statman, Thorley and Vorkink 2006 `[memory]`), so control for own past returns at 1 and 2 years. Price enters both the numerator and the denominator of the ratio and mostly cancels | Published negative evidence in emerging markets (BHL 2007). A trend break from electronic and high-frequency trading (turnover rose for reasons that have nothing to do with premia; year effects help, country-specific breaks do not). The data stop in 2021. The WFE-sourced series carry the World Bank's CC BY 4.0 label: the card lane re-reads the series metadata for any third-party restriction before use |
| 4 | `turnover-us-long` | As rank 3 (the same mechanism; +1 gate under it). Jones's own market and era | Jones (2002), as above. **b < 0** | US exchange turnover (shares traded / shares listed) 1900-2025, annual. **Source not ruled**: a historical exchange statistics series. Jones's own file may be posted on a university host whose robots.txt names Claude agents with a partial Disallow (query URLs, search, user pages) and a 10-second crawl delay (saved copy). The tier is the CoS's call. Details in the private lane file | 125 years, one market; **60 (15-100)**. Change of log turnover, acf about 0.2 assumed. A persistent level would cap N_eff near 15 | **0.017 / 0.15 / 0.65** (0.017-0.34) | as rank 3 | 1900-2000 is the paper's sample; unseen 2001-2025 sits entirely in the electronic and high-frequency era (a level break). A cleaner negative at best |
| 5 | `liberalisation-xc` | **Market-integration premium**: opening the capital account lets foreigners share local risk, so the required return falls. A permanent premium change, not the announcement jump. The searches found nothing on liberalisation, capital controls or integration | Henry (2000, JF): equity prices revalue upward ahead of stock-market liberalisations, as the cost of capital falls; Bekaert and Harvey (2000, JF): dividend yields fall and the cost of capital drops after liberalisation `[memory]`. **b < 0** (a rise in openness is followed by lower excess returns, after the revaluation window) | **Chinn-Ito capital-account openness index** (KAOPEN), 181 countries, 1970-2023, annual (updated 2026-01-18). Page (fetched): "When you use the index, please acknowledge the following paper as the data source" (Chinn and Ito 2006, JDE), "All rights reserved", no registration. Robots of web.pdx.edu: none (404, saved copy). Built from the IMF's annual restrictions report: it appears about a year later and the index is a later construction. Use is invited with citation, but nothing may be republished: the CoS confirms "open". Returns: JKP | about 40 markets with returns and a KAOPEN change; **40 (25-70)** distinct opening episodes | **0.010 / 0.074 / 0.39** (0.035-0.19) | F1 (b): a premium change; the announcement jump is priced at once and the card excludes the window. F2: passes with controls (liberalisation follows good years) | Most liberalisations (1986-1995) come before or at the start of JKP coverage for those markets. De jure index steps do not match effective dates. Few episodes: a cleaner negative at best |

No sixth candidate is new, has open data and has a signed claim. Rank 1 comes first: the largest
N_eff, a premium channel without F1 doubt, and a built-in replication sample (rank 2). Rank 3
has comparable power but published counter-evidence. Ranks 4 and 5 are informative only at
IR 0.5 or more.

**What a card lane for rank 1 must settle first** (step 1, no number): read Toda and Walsh's
international section: its countries, years and dose, and whether it uses the level or the
change of the share. Name the unseen part. Fix the as-known lag (t+3 proposed). Fix war
exclusions and the capital-gains handling. Fix the split between the long leg (gate) and the
modern leg (replication). Then the lead's counting call (new, or under W38's), then the card,
with rule (b) power at IR 0.15 and 0.30 shown before any number (gate-power-2's DEEPER item).

## Rejected, with the reason

| Idea (paper) | Reason |
|---|---|
| Gold-to-platinum ratio (Huang and Kilic 2019, JFE) | Already listed (`gold-platinum`, survey-8; triage-1 rank 10): one global dose, gold fixed before 1971, about 7 unseen years. Dead on power |
| War and crisis disaster risk (Berkman, Jacobsen and Lee 2011, JFE; International Crisis Behavior data) | The rare-disaster premium is W30's channel (`outbreak-premium`: "the perceived chance of a pandemic, a rare disaster"), with W25 (`act-haven`, geopolitical acts) and W45 (fear premium) nearby. A re-test would need power of at least 0.70 and twice the best earlier gate's (DECISIONS 2026-12-09) |
| Country geopolitical-risk indices (Caldara and Iacoviello 2022, 44 countries) | W25's channel. wide-12/13 parked D3 `geopolitical-premium` on the same index |
| World Uncertainty Index (Ahir, Bloom and Furceri; 143 countries) | W27's policy-uncertainty premium. R111 already had realistic power (81% at r 1%), so the re-test rule blocks it |
| Inflation illusion (Modigliani and Cohn 1979; Campbell and Vuolteenaho 2004; Cohen, Polk and Vuolteenaho 2005, QJE) | Mispricing, not a premium: F1. wide-62's S7 recorded "inflation illusion (F1) or W24's premium". The inflation level as a risk is W24's / W60's |
| Short rate across countries (Ang and Bekaert 2007, RFS; Hjalmarsson 2010, JFQA) | The monetary-environment channel: `fed-hiking`'s (a strategy, dead) or W106's; term spread: `ts-carry`'s |
| Output gap (Cooper and Priestley 2009, RFS); end-of-year growth (Moller and Rangvid 2015, JFE); cyclical consumption (Atanasov, Moller and Priestley 2020, JF) | W36's counter-cyclical premium (W81 capacity is Cooper and Priestley's own proxy), or W38's |
| Consumption volatility (Bansal, Khatchatrian and Yaron 2005) | W80's macro-uncertainty channel |
| Durables or housing share (Yogo 2006; Lustig and Van Nieuwerburgh 2005) | W97's composition risk / W55's |
| Sunshine and weather mood (Saunders 1993; Hirshleifer and Shumway 2003); air pollution mood | The mood class (W31, W18 under it). wide-17 Y7 filtered sunshine ("sunshine is mood"), and wide-20 the pollution mood. Daily non-US index returns are not open (the old price host is banned; P9 is private) |
| Sports results (Edmans, Garcia and Norli 2007) | W18 |
| Seasonal affective disorder and clock changes (Kamstra, Kramer and Levi 2000, 2003) | F1: calendars without a dose (wide-17 Y7) |
| US lead-lag (Rapach, Strauss and Zhou 2013, JF); trade-partner returns (Rizova 2010) | The dose is a public price (F1, no premium story), and slow diffusion is W124's channel |
| Zero-return liquidity (Bekaert, Harvey and Lundblad 2007); market Amihud illiquidity | Needs firm-level daily data, which is not open (JKP publishes factors and market returns only). Amihud's measure puts the absolute return in the dose (F2) |
| International equity issuance share (Henderson, Jegadeesh and Weisbach 2006, JFE) | W46's market-timing channel. Issuance data are commercial |
| First enforcement of insider-trading laws (Bhattacharya and Daouk 2002, JF) | An information-asymmetry premium step, possibly new, but there are few events inside return coverage (most of them 1990-2000). N_eff under 30, power under 5% at IR 0.3 |
| Equity tax burden (Sialm 2009, JF) | Possibly new (tax capitalisation), but one US series of persistent rates: N_eff about 20-40, power under 10% at IR 0.3. Long rates for other countries are hand-download only (OECD) or private (P15) |
| Net foreign assets and currency premia (Della Corte, Riddiough and Sarno 2016, RFS) | W57's external-financing channel (`deficit-premium`). The external-wealth data sit on an IMF host (P13, hand download only) |
| Union density and labour power (Chen, Kacperczyk and Ortiz-Molina 2011, JFQA) | W96's operating-leverage channel (W108 strikes is under it) |
| Populist leaders (Funke, Schularick and Trebesch 2016, 2023) | No return-predictability claim found; the partisan class is W121's |
| Investor experience (Malmendier and Nagel 2011, QJE) | F2: a function of past market returns |
| New orders / shipments (Jones and Tuzel 2013, RFS) | W48's investment-lag channel |
| Baltic Dry Index (Bakshi, Panayotov and Skoulakis 2011) | Proprietary index; slow diffusion is W124's channel. Kilian's freight-based activity index is the same channel |
| Real-exchange-rate overvaluation | A public price (F1); no clean signed equity claim found |
| Democracy and political regimes (V-Dem, Polity) | No clean signed return claim found; a slow dose |
| Top **wealth** share (instead of income) | F2: wealth is marked to market, so the dose contains the asset's own price |
| Age structure | Done by `demography-xc-1` (#516): power 0.03-0.08, F1-filtered by wide-20 |

## Browser and hand items for the CoS

None of these was fetched by this lane.

| Item | Host status | Why |
|---|---|---|
| Toda and Walsh working paper, for the international-panel section (countries, years, dose form) | The economics working-paper archive that hosts it (MPRA, Munich) names ClaudeBot, Claude-User and Claude-SearchBot with `Disallow: /` (saved copy). **Tier 1: owner by hand only.** The journal version is behind a paywall. Alternative: the authors' own pages (not checked; a card lane checks robots first) | Rank 1's step 1 needs the seen / unseen split |
| Jones (2002) data file, if posted | A university host whose robots.txt names Claude agents with a partial Disallow (query URLs, search, user pages) and a crawl delay of 10 (saved copy). **The CoS rules the tier** (no full Disallow, but Claude agents are named). Details in the private lane file | Rank 4's dose, 1900-2000 |
| US exchange turnover after 2000 | Not checked (details in the private lane file) | Rank 4's unseen years |
| WID licence ruling | wid.world robots allows all; no licence text found; free, no account. **CoS: open by the Goyal-Welch precedent?** If yes, a card lane fetches by script (per-country files, not the whole bulk zip, to keep the download small) | Ranks 1 and 2 |
| Chinn-Ito ruling | "All rights reserved" plus "When you use the index, please acknowledge ...". **CoS: open (use invited, no republication)?** | Rank 5 |

The GFDD (rank 3) needs no browser: CC BY 4.0, robots allow, bulk CSV zip. A card lane fetches
it by script.

## Inputs read

`ideas-triage-3.md`, `gate-power-2.md`, `SUMMARY.md` ("What we know now", the 2026-12-09
verdicts), `gate-null.md` (count sections after summary-30 and summary-31, the W125 entry; gate
list and classifications through `ledgerconsistency1.py`), `docs/DECISIONS.md` (F1 waiver, re-test
rule), `wide-11.md` (F1/F2), `demography-xc-1.md`, `ideas.md` (the rows named above), keyword
searches over `research/` for every rejected and ranked idea, `data-wide-3.md` (JKP coverage),
`volume-1.md`. Web: search results for Toda and Walsh, Jones (2002), Bekaert, Harvey and Lundblad
(2007), the WID licence and the GFDD licence; pages fetched: wid.world/data, the GFDD data
catalogue entry, the Chinn-Ito page.

Counts unchanged by this lane. One `note` row in `tries.md` (no try, no gate).
