# ideas-hunt-7: three candidates for broad country panels with as-known open doses. One looks new and reaches 0.76 at IR 0.30: the carbon-transition premium (`carbon-xc`, World Bank API vintages). The country-risk premium (`country-risk-xc`) has power but a counting call that can stop it. Tax capitalisation (`tax-wedge-xc`) is new by search but just under 0.70

Literature and data lane `ideas-hunt-7`, 2026-12-09 (UTC). Branch `ideas-hunt-7` from `main`
969ba565. Reading, web search, arithmetic and **dose-only coverage**. **No statistic on any
outcome, no return read, no card, no gate.** Network: eight small requests to `api.worldbank.org`
(series metadata and dose coverage, about 20 MB, sha256 manifest in
`<cache>/ideas-hunt-7/2026-12-09/api/manifest.jsonl`). Robots and terms for that host were
read and quoted by `turnover-xc-1-step1.md` the same day (robots.txt is a 404, no restriction;
World Bank Terms of Use for Datasets: CC BY 4.0 unless labelled otherwise, API access expressly
allowed). No other host was fetched. In `ideas.md` this lane only appends sketch rows and a
pointer line. One `note` row is added to `tries.md`. Template: `ideas-hunt-4.md` to `-6.md`
(same power method, same marks).

**Counts on `main`** (969ba565): `research/lib/ledgerconsistency1.py` prints **150 mechanisms,
30 tested by a strategy, 132 gates, ten kill-only passes**. Mechanism bar p < 0.10 / 150 =
0.000667, one-sided z **3.209**. No candidate below gets near the pick bar.

## In plain words

- The brief asked for up to three **new** mechanisms with power of at least 0.70 at IR 0.30, on
  open data, using ideas-hunt-6's lesson: N_eff counts unit-years, so the dose must differ
  across many markets. I took the method the recent cards use (turnover-xc-2, top-share-xc-2):
  N_eff = min(dose cap, years x effective markets), cap = rows x (1 - rho) / (1 + rho),
  effective markets M / (1 + (M - 1) x mean pairwise dose correlation). Two lessons follow.
  **A level dose that hardly moves (a country's carbon intensity, its tax rate, its rating)
  has almost no N_eff by this rule** (acf 0.98 gives a cap of about 18 on 1,800 rows), so every
  design below uses a change or a deviation from the country's own past. **And a dose that moves
  with the world cycle loses its markets**: turnover-xc-2 had 88 markets but 5.3 effective ones
  (mean pairwise correlation 0.17), so N_eff 141-169 and 0.54-0.66 at IR 0.30.
- **Rank 1, `carbon-xc` (new by my search).** Countries whose economy becomes more carbon-intensive
  carry more carbon-transition risk and should earn more (Bolton and Kacperczyk, JF 2023, firms
  in 77 countries). The dose is the change in log CO2 per unit of real GDP, **as first published**:
  the World Bank API holds both the series and the WDI Database Archives (vintages since 1989),
  all under CC BY 4.0 or CC BY-NC 4.0. Measured on the dose alone: the vintages of April 2000,
  December 2010 and December 2019 end with data years 1996, 2007 and 2014 (a lag of 3-5 years);
  the current release (EDGAR-based, last updated 2026-11-11 per the API) ends with 2024 (a lag of
  about 2 years); vintages 2020-2025 were not fetched, so when the lag shortened is not known. Assumed N_eff 200
  (150-300): power **0.11 / 0.76 / 1.00** at IR 0.15 / 0.30 / 0.50. **Main risk: Zhang (JF
  2025) finds that once the emissions data are dated by their release, carbon returns are
  negative in the US and insignificant globally.** So this is likely a clean negative, and
  the lead may count it under W29 (climate risk); the re-test guard would then still pass at
  the central N_eff (see the table).
- **Rank 2, `country-risk-xc` (the counting call decides).** Riskier countries earn more (Erb,
  Harvey and Viskanta 1996; Zaremba 2018: 75 countries 1999-2015, risky minus safe about 0.50%
  a month [search snippet]). Open doses: the Worldwide Governance Indicators through the same
  World Bank API (CC BY 4.0 in the series metadata; current release only, past values are
  revised) or the OECD country risk classification (dated by meeting and never revised, but
  emerging markets only, and OECD files are a hand download). The WGI design has N_eff about
  300 (power 0.95 at IR 0.30); the OECD design about 150 (0.58). **If the lead counts it under
  W57's external-financing premium or W27's policy-uncertainty premium, the re-test guard fails
  at once** (their best earlier gates already have about 0.5-0.75), as trilemma-shock-xc-1's did.
  Under W41's political-uncertainty premium, W25 or W30, only the WGI design passes the guard.
  Review: a precedent leans to W27 / W41: `fragmentation-premium` (wide-25's P4, a level of
  political risk that earns a premium) was parked as the same premium as W27 and W41; under W27
  the guard fails.
- **Rank 3, `tax-wedge-xc` (new by search; ideas-hunt-4 called it "possibly new" and rejected
  it only for power on one US series).** Investors need a higher pre-tax return where equity
  income is taxed more (Sialm, JF 2009). OECD's overall statutory tax rate on distributed
  profits (38 markets, 2000-2025 [memory]) gives the cross-country breadth: assumed N_eff 170
  (120-240), power **0.08 / 0.66 / 1.00**, just under the 0.70 line. The marginal investor in
  open markets is often foreign or tax-exempt, so the channel may be weak. OECD files are a hand download.
- **The family readings warn about IR 0.30.** tally-11-open puts the equity IR95 at 0.249 (0.237
  with additions) for a common effect across the tested equity gates. A new mechanism is not
  bound by that, but IR 0.15 is the realistic size, and at IR 0.15 none of the three reaches
  12% power (rank 2's WGI design reaches 21%). They are gates that can see a paper's size, not a realistic one.
- Everything else I found on the on-disk data (BIS DSR, GLI and credit gap; JST; IHPD; WID;
  the EC surveys; IRR regimes; OSAP; JKP factors) is one of the 150, filtered, without a signed
  claim, or too few events (table below). `cycle-fx-xc` (new by the lead's ruling, parked on
  power 0.44) is not new here; a monthly design on BIS XRU (on disk) plus as-known industrial
  production is a follow-up for the lead, not a candidate.

## Method

As `ideas-hunt-6.md`, with the dose-based N_eff of the recent cards:

- **Novelty check.** Keyword searches over `research/` (gate names and channels in `gate-null.md`,
  every row of `ideas.md`, the wide-run filtered, parked and screened sets, `inputs-map-1.md`,
  the hunt and triage records) for: carbon, emission, transition risk, Bolton, country risk,
  credit rating, sovereign rating, Institutional Investor, political risk, governance, rule of
  law, corporate tax, tax rate, debt service, global liquidity, privatisation, FDI, remittance,
  index inclusion, MSCI, exchange-rate regime, peg, election, publication, short-sale ban,
  capital control, tariff, openness, minimum wage. Hits are named in the tables. The match is by
  **channel**, the way the lead counts.
- **Power**: P = Phi(IR x sqrt(N_eff) / 1.08 - 3.209). N_eff = min(cap, years x M_eff), cap =
  rows x (1 - rho) / (1 + rho), M_eff = M / (1 + (M - 1) x c), c the mean pairwise dose
  correlation. **Rows are counted from records and the dose coverage below; rho and c are
  assumed** (no dose statistic beyond coverage was computed, as the brief allows). The ranges
  come from the rho and c ranges. N for 0.70 at IR 0.30 is **181**; N for 0.50 at IR 0.15 is
  **534**.
- **Re-test guard** (DECISIONS 2026-12-09), where a counting call could put a candidate under a
  dead mechanism: every earlier gate of that mechanism, with (a) analytic power at IR 0.30 from
  its recorded design size and (b) gate-power-2's simulated power read off its grid at the
  gate's own "IR at r 1%" (r scales with IR squared; interpolated between the grid points,
  rough; gate-power-2's aggregates are provisional under gate-power-custody, these rows are not
  held). A card's step 1 must recompute both.
- **Sources.** Robots and terms first (World Bank: read and quoted by turnover-xc-1 the same day).
  Licence silence = not open. Hosts not ruled are listed in the private lane file.
- `[memory]` = not re-read; `[search snippet]` = read only in a search result's summary. A card
  must check both against the paper first. Paper claims in the rejected table are `[memory]`
  unless marked.

Power at the mechanism bar (z 3.209):

| Assumed N_eff (unit-years) | IR 0.15 | IR 0.30 | IR 0.50 |
|---:|---:|---:|---:|
| 500 | 0.46 | 1.00 | 1.00 |
| 400 | 0.33 | 0.99 | 1.00 |
| 300 | 0.21 | 0.95 | 1.00 |
| 250 | 0.16 | 0.88 | 1.00 |
| 220 | 0.13 | 0.82 | 1.00 |
| 200 | 0.11 | 0.76 | 1.00 |
| 185 | 0.093 | 0.72 | 1.00 |
| 170 | 0.081 | 0.66 | 1.00 |
| 150 | 0.066 | 0.58 | 0.99 |
| 120 | 0.046 | 0.43 | 0.97 |
| 100 | 0.034 | 0.33 | 0.92 |
| 85 | 0.027 | 0.26 | 0.86 |
| 40 | 0.010 | 0.073 | 0.39 |
| 33 | 0.008 | 0.053 | 0.29 |
| 21 | 0.005 | 0.026 | 0.14 |

## Dose-only coverage (World Bank API, 2026-12-09)

Counts only; no value was printed or looked at.

| File | Series | Licence (series metadata) | Countries and areas with a value | Data years | Latest data year in the vintage |
|---|---|---|---:|---|---|
| WDI archive, vintage 2000-04 | CO2 emissions (kt), legacy series | CC BY-NC 4.0 | 208 | 1960-1996 | 1996 (lag about 3.3 years) |
| WDI archive, vintage 2010-12 | same | CC BY-NC 4.0 | 224 | 1960-2007 | 2007 (lag 3 years) |
| WDI archive, vintage 2019-12 | same | CC BY-NC 4.0 | 252 | 1960-2014 | 2014 (lag 5 years) |
| WDI current | CO2 emissions excluding LULUCF (EDGAR) | CC BY 4.0 | 251 (247 with an ISO3 code) | 1970-2024 | 2024 (release 2026-11-11: lag about 2 years) |
| WGI (source 3), metadata only | Political stability estimate | CC BY 4.0 | - | - | current release only (2025 revision) |

The legacy series' current metadata names Climate Watch (World Resources Institute) as its
source and CC BY-NC 4.0; older vintages carried other sources (the card must read each
vintage's note). Non-commercial use without republication passes the owner's source test (as
JKP's CC BY-NC 4.0 does). The counts include aggregates (regions, income groups); the JKP
markets are a subset of about 88 (turnover-xc-1: 88 markets, 1,657 market-years on the WDI
dose; data-wide-3: 35 JKP markets by 1990, 49 by 2000, 95 in all).

## The ranked candidates

Outcome for all three: JKP country market return in USD over the US bill (monthly file, on
disk, `<cache>/data-wide-3/jkp/2026-12-08/`, CC BY-NC 4.0; raw files never committed), the
return year starting after the dose's release, with year effects (or minus the equal-weight
world), so the world factor does not enter.

| Rank | Candidate | Mechanism, and why it is not one of the 150 | Paper and sign | Open inputs, on disk or not | Dose timing (as known) | Rows; assumed N_eff (range) | Power at the assumed N_eff, IR 0.15 / 0.30 / 0.50 (range at 0.30) | F1 / F2 | Counting call | Main risk |
|---:|---|---|---|---|---|---|---|---|---|---|
| 1 | `carbon-xc` | **Carbon-transition risk premium**: holders of claims on carbon-heavy production bear the risk of future climate policy and demand compensation; a rising carbon intensity raises that exposure. Not W29 (`temperature-premium`: long-run physical temperature risk, the global temperature anomaly against one US market series), not `carbon-cost` (wide-32 V3, filtered: the EU carbon price as a cost shock, a public price), not `terms-of-trade` (filtered). No gate, row or filtered set on transition risk or emissions (keyword search) | Bolton and Kacperczyk, "Global pricing of carbon-transition risk", JF 78(6), 2023, 3677-3754: a carbon premium (higher returns for higher emission levels and growth) in 77 countries, uneven across countries, larger after the Paris Agreement [search snippet]. **b > 0** (more carbon-intensive, higher later return). **Against**: Zhang, "Carbon returns across the globe", JF 80(1), 2025, 615-645: lagging emissions to their release makes carbon returns negative in the US and insignificant globally; lower in developed than in emerging markets [search snippet]; Aswani, Raghunandan and Rajgopal (RoF 2024): the premium rests on vendor-estimated emissions [memory] | **Dose**: World Bank API (open, CC BY 4.0 / CC BY-NC 4.0 per series metadata): CO2 emissions and real GDP (`NY.GDP.MKTP.KD`) from the same WDI vintage, current release and WDI Database Archives (144 vintages since 1989). **Not on disk** except the current CO2 series and three test vintages (this lane); one vintage a year x 2 series is about 55 small requests (about 250 MB) to a host whose robots and terms pass. Outcome JKP: on disk. A currency leg on BIS XRU (on disk) adds outcome breadth but not dose N_eff | Change of log CO2 per real GDP between the two latest data years **of the latest vintage dated before the return year** (both years from one vintage, so source switches do not enter). Lag of 3-5 years in the 2000, 2010 and 2019 vintages, about 2 years in the current release (2026-11); vintages 2020-2025 not checked (coverage above) | About 1,800 market-years (about 88 JKP markets, return years 1992-2025). rho 0.2-0.3 (cap 970-1,200); c 0.10-0.20 (M_eff 4.8-9.1, years x M_eff 158-299). **200 (150-300)**. The level form (acf about 0.98, cap about 18) is not testable on this rule | **0.11 / 0.76 / 1.00** (0.58-0.95) | F1 (b): a risk premium. F2: emissions do not answer the country's share prices, but emissions follow output and output follows the market: **passes with controls** (own past 12-month return, GDP growth as known in the same vintage) | **New by my search; the lead rules.** If under W29: W29 is the only gate of that mechanism (no gate is counted under it). W29: US monthly, 393 months, analytic 0.053 at IR 0.30 (N_eff 33); gate-power-2 about 0.31 (40.7% at r 1%, IR at r 1% 0.37). Guard: at least 0.70 and twice 0.31 = 0.62: **passes at the central N_eff** (0.76), fails at the low end (0.58) | Zhang (2025): the as-known design is exactly the one that kills the premium, so a clean negative is the likely outcome. Country carbon intensity mostly measures the energy and materials share: the card must control for the local market's energy weight or oil's own move (`oil`, oil-diffusion-xc). The stale dose before 2020 weakens the growth reading. Seen data: Bolton-Kacperczyk end 2018, Zhang about 2021 [memory]: only 2022-2025 is unseen by both |
| 2 | `country-risk-xc` | **Country credit and political risk premium**: investors need compensation for expropriation, transfer and institutional risk in a market. Not W41 / W27 (premium for uncertainty about policy choice around cabinet changes or legislation), not W25 (geopolitical threat index), not W57 (current-account deficit as external financing need), not `crisis-premium-xc` (premia after a banking crisis). No gate or row on country risk ratings or governance (keyword search: no hit for country risk, Institutional Investor, governance, rule of law). **But a precedent points to W27 / W41**: wide-25's P4 `fragmentation-premium` (`ideas.md`: "a level of political risk that earns a premium") was parked as "same Pastor-Veronesi premium as W27 and W41 (both dead)"; ideas-hunt-6 rejected sovereign rating actions on data (not open). The credit and economic parts of the country-risk score have no such precedent (review) | Erb, Harvey and Viskanta, "Political risk, economic risk and financial risk", FAJ 52(6), 1996, 29-46: country risk measures carry information about expected returns; financial risk the most, political risk the least; portfolios formed after the risk data are out, rebalanced every six months [search snippet]; Erb, Harvey and Viskanta (1996), credit ratings of 135 countries [search snippet]; Zaremba, "Country risk and expected returns across global equity markets", Czech Journal of Economics and Finance 68(4), 2018, 374-398: 75 markets 1999-2015, risky minus safe about **+0.50% a month** [search snippet]. **b > 0** (riskier, higher later return) | **Design A**: Worldwide Governance Indicators (World Bank API source 3, CC BY 4.0 per the series metadata; six estimates; the metadata names the 2025 revision; 1996-2024, biennial to 2002 [memory]). Not on disk; six small requests. **Current release only: past values are revised** (the release archive's host is not ruled: private lane file). **Design B**: OECD country risk classification (0-7, dated by meeting since 1999, never revised [memory]; OECD open with attribution, **hand download only**: CoS item); classifies no high-income OECD or euro-area country | A: release year (September-October) for the previous data year; the return year starts after release; revisions make the current file look-ahead (A needs the release archive). B: the classification in force on the first day of the return window | **A**: about 2,000 market-years (88 markets, 24 releases). Mean of the six estimates minus its own mean over the previous three releases; rho 0.5-0.7 (cap 350-670); WGI is normalised each year, c 0.02-0.05 (years x M_eff 390-770). **300 (200-500)**. **B**: about 1,200 market-years (about 50 classified JKP markets); rho 0.7-0.85 (cap 100-210). **150 (100-220)** | **A: 0.21 / 0.95 / 1.00** (0.76-1.00). **B: 0.066 / 0.58 / 0.99** (0.33-0.82) | F1 (b): a risk premium. F2: ratings and survey-based governance scores react to market stress (crises): **passes with controls** (own past 12- and 24-month returns, as W57's card did) | **The lead rules; it can stop the idea.** Under **W57** (external financing): W57 (21 markets, annual, 710 rows): analytic about 0.58-0.76 (N_eff 150-200), gate-power-2 about 0.50 (56.1% at r 1%, IR at r 1% 0.32): twice is 1.0 or more, **guard fails**. Under **W27** (W27, W75, W111, R111): W27 0.05 analytic (gate-power-2 degenerate), W75 0.026 analytic (gate-power-2 about 0.26), W111 analytic at most 0.32 (gate-power-2 about 0.73), R111 analytic about 0.37 (gate-power-2 about 0.3-0.5): best about 0.73, **guard fails**. Under **W41** (W41, W41n): W41 analytic about 0.26 (event months; gate-power-2 about 0.1-0.2, IR at r 1% 1.38), W41n analytic 0.33 (gate-power-2 about 0.42): need 0.84: **A passes, B fails**. Under **W25** (analytic 0.073, gate-power-2 about 0.25) or **W30** (0.026, about 0.20): A passes, B fails | A's revisions (no as-known file without the release archive). The premium is close to a fixed emerging-market tilt; a deviation dose removes that but leaves mostly measurement noise (WGI changes are often inside the estimates' margins [memory]). Erb et al. found political risk the least informative part |
| 3 | `tax-wedge-xc` | **Tax capitalisation**: where equity income is taxed more, investors need a higher pre-tax return (a required-return wedge earned on public information, like a premium). ideas-hunt-4 rejected Sialm only for power on one US series and called it "possibly new"; no gate, row or filtered set on tax rates (keyword search: tax hits are `tax-drain`, `refund-runoff` W28, `wash-sale-echo` W14: flows, not a wedge) | Sialm, "Stock market valuation and taxes", JF 2009: US 1913-2006, valuations fall as effective equity tax rates rise [search snippet]. **b > 0** (higher tax on distributed profits, higher later pre-tax return). Sikes and Verrecchia [memory: authors and venue]: the capital-gains-tax link to expected returns weakens or reverses when market risk premia are high, 25 countries 1990-2004 [search snippet]. Against the corporate-rate form: Wang and Macy (Applied Economics Letters 28(6), 2021): larger corporate tax cuts, higher world-adjusted returns, 54 countries 2002-2017, read as underreaction [search snippet] (that is W124's slow diffusion and fails F1, so the corporate rate is not the dose) | **Dose**: OECD Tax Database, overall statutory tax rate on distributed profits (corporate plus personal, 38 markets, 2000-2025 [memory]). OECD open with attribution, **hand download only** (CoS item). Not on disk. Outcome JKP: on disk | The rate in force in year t is enacted before t (budget laws); retroactive changes exist and must be checked market by market on the card | About 950 market-years. Rate minus its own value three years earlier; rho 0.6-0.7 (cap 170-240); c 0.05-0.10 (years x M_eff 200-330). **170 (120-240)** | **0.081 / 0.66 / 1.00** (0.43-0.86) | F1 (b): the wedge is earned on public information. F2: tax policy reacts to markets only weakly: passes outright, or with controls if the card finds booms before cuts | **New by my search** (no mechanism of the 150 is a tax wedge); the lead rules | **Under the 0.70 line at the central N_eff.** In open markets the marginal investor is often foreign or tax-exempt, so the domestic personal rate may not price anything. Few changes per market; dividend-tax reforms cluster around 2000-2010 |

**Ranking.** Rank 1 first: new by search, the dose is on an already-ruled host with as-known
vintages, and it clears 0.70 at the central N_eff; its weakness is strong counter-evidence
(likely a clean negative). Rank 2 has the most power but the counting call probably stops it,
and its strong design needs a release archive that is not ruled. Rank 3 is new but under-powered
at the centre and needs a hand download.

**What a card lane for rank 1 must settle first** (step 1, no number): the lead's counting call
(new, or W29's: then the guard above, recomputed); read Bolton-Kacperczyk and Zhang for the
dose, the lag and their seen years; fetch one WDI vintage a year for CO2 and real GDP (about 55
requests, under the World Bank terms); then measure rho, c and N_eff on the dose alone and state
power at IR 0.15 and 0.30 under rule (b) before any outcome. Fix the energy-weight control
first.

## Rejected, with the reason

| Idea (paper) | Reason |
|---|---|
| Debt-service ratio (Drehmann and Juselius; BIS DSR, on disk) | No return-predictability claim found (search: the BIS work is about crisis warning); the credit-burden channel is W51's / W54's |
| Credit-to-GDP gap (BIS, on disk) | W51's credit boom (W68 `credit-boom-breadth` under it) |
| Dollar credit to non-banks by country (BIS GLI, on disk; Bruno and Shin) | Currency composition of external debt: W57's channel by ideas-hunt-4's precedent (Della Corte, Riddiough and Sarno) or W23's foreign flows |
| De facto exchange-rate regime and anchor (Ilzetzki, Reinhart and Rogoff; on disk under `fx-peg-1/`) | No published signed return claim; regime breaks are few and cluster (ideas-triage-3's reading of JST `peg`) |
| Statutory corporate tax cuts (Wang and Macy 2021) | Public law, underreaction: F1 fails, W124's slow diffusion; the Sialm wedge is rank 3 instead |
| Net share issuance by country (change in shares outstanding; International Review of Financial Analysis 2023 [search snippet]) | W46's market-timing channel (S7 of wide-59 is the same) |
| Option-implied risk measures by country | F2; implied-volatility data private (P10) or commercial |
| Social unrest index (IMF reported social unrest index) | W41's political-uncertainty premium or W25; IMF data hand download only (P13) |
| Conflict deaths (UCDP) | W25's geopolitical risk (ideas-hunt-4 rejected country GPR the same way) |
| Macroprudential actions (IMF iMaPP) | Credit supply: W115's or W51's; IMF hand download only |
| Central-bank balance-sheet growth across countries | W20's purchase dose or W91's duration supply |
| Pension-fund assets to GDP (GFDD) | F2: marked to market; as a flow it is public before the window (F1) |
| Trade openness and tariffs (globalization risk premium, Barrot, Loualiche and Sauvagnat 2019) | A firm-level cross-sectional claim; no signed country-level claim; confounded with `liberalisation-xc` (opposite sign) |
| Natural-resource rents, energy import dependence | Commodity prices drive them: `terms-of-trade` filtered (F1), `oil-diffusion-xc` / W124 |
| Night lights, port calls (on disk under `data-wide-1/portwatch/`) | Real-activity news: W124's / W36's; port data start 2019 |
| Short-sale bans (Beber and Pagano 2013) | Few events (2008, 2011, 2020); a mispricing story with a public dose (F1) |
| Index reclassification (emerging to developed) | A flow on a published schedule: F1 |
| Coups, leader deaths (Jones and Olken 2005) | Few events in markets with returns; W41's or W30's channel |
| Central-bank independence reforms | W24's inflation-risk premium; few dated reforms |
| Fiscal consolidation plans (Alesina, Favero and Giavazzi) | Fiscal / external channel (W57); author-posted, licence not yet ruled; 16 markets |
| Post-publication decay of anomalies (McLean and Pontiff 2016; OSAP on disk) | Done: `osap-bar-1` (do not redo) |
| Local sentiment and anomaly returns across countries (JKP factors; Stambaugh, Yu and Yuan) | W114's sentiment channel, and a mispricing story (F1) |
| Betting-against-beta and local funding stress | The intermediary channel (W39, W99; dead) |
| EC survey components: economic uncertainty indicator, selling-price expectations, factors limiting production, capacity, savings intentions | W27 / W80; W24 / W60; W115 / W36; W36; W38 (W114, W117 used the same survey) |
| National saving rate | The complement of the consumption ratio: W38's |
| FDI inflows | W23's foreign flows |
| IMF growth-forecast revisions | W124's slow diffusion (or W104); IMF hand download only |
| Elections (ParlGov dates) | F1: scheduled (ideas-triage-3) |
| Military expenditure | W45's channel (`arms-fear`) or W102 |
| Political stability alone (WGI) | Part of rank 2 |
| Renewable share, climate-law counts (a climate-law database, licence not ruled) | Same mechanism as rank 1; a possible second leg or replication for its card, not new |
| `cycle-fx-xc` modern monthly leg (BIS XRU on disk, as-known industrial production on disk) | Not new (lead's ruling on ideas-hunt-5: new mechanism, parked on power 0.44); a monthly as-known design may raise its power: follow-up for the lead |

## Browser and hand items for the CoS

| Item | Host status | Why |
|---|---|---|
| OECD country risk classification history (1999-) | OECD: open with attribution, hand download only | Rank 2, design B |
| OECD Tax Database, overall statutory tax rate on distributed profits | Same | Rank 3 |
| WGI release archive (past releases, for as-known values) | Not ruled (private lane file) | Rank 2, design A |
| Zhang (2025), Bolton and Kacperczyk (2023), Zaremba (2018), Sialm (2009): dose definitions, lags, seen years | Not fetched (search snippets only) | All ranks |

## Inputs read

`ideas-hunt-4.md`, `ideas-hunt-5.md`, `ideas-hunt-6.md` (format, rejects, lead's rulings),
`ideas.md` (every idea name; sketch rows of the hunts), `gate-null.md` (verdict table, counts
after W128), `docs/DECISIONS.md` (re-test rule), `tally-11-open.md` (custody re-tally),
`gate-power-custody.md` on branch `gate-power-custody-2` (#550: held rows; none used here),
`results/gate-power.md` (W25, W29, W30, W41, W41n, W57, W75, W111, R111),
`cards/top-share-xc-2.md` and `cards/turnover-xc-2.md` (the N_eff method), `turnover-xc-1-step1.md`
(World Bank robots, terms, archives), `wide-11.md` (F1 / F2), `wide-32.md`, `fx-peg-1.md`,
`inputs-map-1.md`. Web: search results only (cross-country predictors; corporate and dividend
tax; debt-service ratio; Erb, Harvey and Viskanta; Zaremba; Bolton and Kacperczyk; Zhang).
Fetched: eight World Bank API files (above).

Counts unchanged by this lane. One `note` row in `tries.md` (no try, no gate).
