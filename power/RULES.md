# Day-ahead paper desk: rules and reference numbers (researched 2026-12-21)
PAPER ONLY. Tags: [O] official/primary page, [S] secondary source, [U] unverified or my inference.
Method limit: most hosts were blocked from this session, so everything except the GitHub READMEs was read as search extracts of the linked page, not the full page. Re-check any number that matters on the page itself.
## 1. Auction deadlines (D-1). CET/CEST = local clock; UTC = CET-1 in winter, CEST-2 in summer
| Market | Closes, local | UTC winter | UTC summer | Results | Product |
|---|---|---|---|---|---|
| MK (MEMO) | **10:35** CET [S1]; a vendor glossary says 10:00 [S2]. Conflict | 09:35 (09:00) | 08:35 (08:00) | not found [U] | hourly [U] |
| ME (MEPX/BELEN) | **10:15** CET [S3] | 09:15 | 08:15 | rules say by 13:00 [O4] | hourly [O4] |
| GB (EPEX 60-min) | **09:20** UK time [S5] | 09:20 | 08:20 | not found [U] | hourly |
| GB (Nord Pool N2EX) | **09:50** UK time [O6] | 09:50 | 08:50 | by 10:00 UK [O6] | hourly |
| GB (EPEX 30-min) | 15:30 UK time [O7] | 15:30 | 14:30 | not found [U] | 30 min |
| RS (SEEPEX) | **11:00** CET [O8] | 10:00 | 09:00 | shortly after 11:10 [O8] | 60 min [O8] |
| CH (EPEX) | **11:00** CET [O9] | 10:00 | 09:00 | from 11:10 [O9] | 15 min since 3 Nov 2026 trading day [O10] |
| SDAC, 25 countries below | **12:00** CET [O11] | 11:00 | 10:00 | preliminary normally 12:55, see below [O12] | 15 min |
| IE (SEMOpx, inside SDAC) | 11:00 Irish time = 12:00 CET [O13] | 11:00 | 10:00 | own docs say prelim from 11:45 Irish [O13] | **30 min** [O14] |

- SDAC members in our list (25) [U, standard membership; see O15]: AT BE BG HR CZ DK EE FI FR DE GR HU IE IT LV LT NL NO PL PT RO SK SI ES SE.
- Outside SDAC (5): CH, GB [O7], RS, ME, MK [S16]. No binding coupling date for RS/ME/MK [S16]; one report puts Serbia near Q1 2029 [S17].
- SDAC results: 12:55 is the regular time for preliminary results in the 2026 operator training pack; delay notice 13:10; full
  decoupling deadline 14:20 [O12]. Older documents say 12:45/12:57. Poll from 13:00 CET, treat missing at 14:30 CET as an incident.
- 15-minute prices: SDAC trading day 30 Sep 2025, **delivery 1 Oct 2025** [O18]. 15/30/60-min orders are all accepted [O11].
- SDAC price floor is **-600 EUR/MWh** from delivery 29 May 2026 (was -500) [O19]. SEEPEX negative prices from delivery 6 May 2026, floor -500 [S20].
**Rule to use:** one lock for all 30 at **09:45 CET/CEST = 08:45 UTC winter, 07:45 UTC summer**. That precedes every sourced close above
(the unconfirmed 10:00 MK time included). Compute deadlines from `Europe/Berlin` and `Europe/London`, never fixed UTC. Optional second lock at
11:45 CET for SDAC only; score it separately. An on-time log needs an outside timestamp (e.g. a pushed commit) [my suggestion].
## 2. Fees
| Item | Number | Source |
|---|---|---|
| Nord Pool 2026 (Nordic/Baltic schedule), standard | 0.040 trading + 0.015 clearing = **0.055 EUR/MWh**; 21,500 EUR/yr | [O21] |
| Nord Pool 2026, small participant | 0.125 + 0.015 = **0.140 EUR/MWh**; no annual fee but **3,000 EUR/yr floor** | [O21] |
| Nord Pool client access | 1,500 EUR/yr | [O21] |
| ECC clearing (EPEX NL/DE/FR), day-ahead | **0.015 EUR/MWh** | [S22] cites ECC list |
| EPEX NL/DE/FR exchange and membership fee | **NOT FOUND** (public list not accessible) | [S22] says the same |
| Optimiser / route-to-market share | **5-15% of gross revenue** | [S23] directory site |

- Direct+-style tariff: nothing found. NL/DE/FR exchange fees are [U]; the Nord Pool small rate is a proxy, not their price.
- Floor check (my arithmetic): 1 MW/2 MWh, 1 cycle/day trades about 1,463 MWh/yr on both legs. At 0.14 that is 205 EUR, so the 3,000 EUR floor
  binds, about **2.05 EUR/MWh traded**. A lone 1 MW battery should go through an optimiser instead.
- **Use:** 0.14 EUR/MWh on each leg + 10% of positive gross margin. Stress: 2 EUR/MWh each leg + 15%. Zero-fee result shown beside it.
- Excluded, and material in real life: grid tariffs, taxes, balancing-party fee, collateral, capex.
## 3. What the paper trader owns
Keep the default: 1 MW / 2 MWh battery, price-taker, buys and sells in the same auction, both legs settled at the published price.
| Setting | Use | Range seen |
|---|---|---|
| Round-trip efficiency (AC) | **88%**, sqrt split per leg | 86% [G1], 88% [G2, G3], 90% [G4] |
| Wear cost | **5 EUR/MWh discharged**; stress 10 | 5 [G2, G4], 10 [G3] |
| Cycles per day | **max 1.0** full cycle; report 1.5 and 2 as variants | 1 [G2], 2 [G1] |
| State of charge | start and end each day empty | empty start [G1, G2] |

Day-ahead-only revenue, 1 MW / 2 MWh, k EUR per MW per year (before exchange fees unless noted):
| Zone, period | Perfect foresight | With a forecast | Settings | Source |
|---|---|---|---|---|
| DE 2023 / 2024 / 2025 | 65.7 / 77.2 / 86.1 | 51.9 / 63.4 / 72.7 (yesterday's prices) | 86%, 2 cycles | [G1] |
| DE 2025, 1 cycle | 73.1 | 86% of that | 86%, 1 cycle | [G1] |
| DE Nov 2025-Oct 2026, hourly | **84.9** | **82.5** model, **75.2** naive | 88%, 1 cycle, wear 5 | [G2] |
| Same, 15-min prices | 89.8 | 85.1 model, 78.4 naive | same | [G2] |
| DE 2023 / 2024 / 2025 | 52 / 63 / 72 | - | 88%, wear 10 | [G3] |
| DE 12 months to 19 Oct 2026 | - | 85.0 (80.2 at 1.1 cycles) | 90%, fee 1, wear 5; in-sample | [G4] |
| DK1 / DK2 / FI, annualised from Jan-May 2026 [U] | 74.0 / 82.3 / 54.1 | 70.0 / 77.8 / 42.2 | 90% | [G5] |
| NL, 30 days to Dec 2026 | 8.7 per month, about 106 a year if annualised (my arithmetic) | - | 90%, 1 cycle | [S25] |
| 13 European markets | - | 40-70 | not stated | [S26] |

- Sanity band: DE should land at about **75-90** a year. Above the perfect-foresight line means a bug or a leak.
- Do not compare with full-stack figures: NL 2 h about 303-305 [S27] and DE 2 h 205 (Jul 2026) [S28] include reserves and intraday.
- FR and most other zones: no day-ahead-only benchmark found. A widely quoted "98k for 2025" is attributed to DE by one extract and NL by another: do not use.
**Is there a better paper trade?** None found that is cleaner. Options considered [my judgement]:
- Day-ahead vs first intraday auction (IDA1, closes 15:00 D-1 [O29]): two real auction prices and a purer directional test, but free IDA1 prices
  were not confirmed, and IDA1 had many 2026 cancellations and decouplings [O29]. Possible phase 2.
- Country-to-country spread: not something a participant can buy in a coupled auction. Reject.
- Long/short against our own forecast: no second real price. Reject; use as an accuracy score only.
## 4. ENTSO-E API token (free) [S30; official help article O31, extract only]
1. Register at https://transparency.entsoe.eu and confirm the email address.
2. From that same address email **transparency@entsoe.eu**, subject **"Restful API access"**, with the registered address in the body.
3. Wait for the approval email: within 3 working days per the help article [O31].
4. Log in, My Account, generate the Web API security token (a new one replaces the old).
5. Call `https://web-api.tp.entsoe.eu/api?securityToken=...`. Reported limit 400 requests a minute [S30].
The user must do steps 1-4 (it is an account). Late-2026 menu wording not confirmed.
Token-free alternatives: Energy-Charts API covers AT BE CH CZ DE-LU DK1 DK2 FR HU IT-North NL NO2 PL SE4 SI [S32]; licence varies by zone, some are
private/internal use only [O33]. GB N2EX hourly CSV from NESO [O34]. SEEPEX, MEPX and MEMO: no free machine feed confirmed.
**This session's network refused api.energy-charts.info.** ENTSO-E and NESO were not tested. The desk needs a price host allowed.
## 5. Published accuracy to compare against (all self-reported; no live public leaderboard found)
| Zone, test period | MAE EUR/MWh | rMAE vs naive | Source |
|---|---|---|---|
| DE hourly, Nov 2025-Oct 2026: naive / LEAR / GBM / average | 33.6 / 16.3 / 16.0 / **14.3** | 1.00 / 0.49 / 0.48 / **0.43** | [G2] |
| DE 15-min, same year, average + shape | 15.5 | - | [G2] |
| DE 15-min, Oct 2025-Feb 2026, LEAR | 12.06 | - | [S35] bachelor thesis |
| DK1 / DK2 / FI, Jan-May 2026 | 15.9 / 18.9 / 21.5 | 0.60 / 0.62 / 0.62 (24 h persistence) | [G5] |
| DE AT BE NL FR, Sep 2025-Sep 2026 | 16.2 17.8 16.9 16.8 17.5 | - | [G6] |
| ES PT DK1 DK2, same | 13.9 13.8 16.4 18.4 | - | [G6] |
| SE1 SE2 SE3 SE4, same | 14.6 14.0 17.6 20.2 | - | [G6] |

- [G6] prints ct/kWh (units given elsewhere in its README); I multiplied by 10. It used actual past weather, so it flatters.
- Academic: 2024 test on DE FR NL AT BE found no pre-trained model beat a simple seasonal model (MSTL) [O36]; 2021-25 test on DE PL ES found only
  TabPFN beat the specialist benchmarks everywhere [O37]. Their MAE tables were not readable.
- Expect rMAE about 0.43-0.62. Below 0.40 on an honest test: look for a leak first. Compare rMAE only when the naive rule is the same.
## 6. What this changes in the design
1. **Profit alone proves nothing.** Naive prices already earn 88.6% of perfect foresight; the best model 97.2% [G2]. Report profit minus naive profit
   (about 7k EUR/MW/yr in DE) and % of perfect foresight, with confidence intervals. Rank order of hours matters more than MAE.
2. Trade zones, not countries: IT, NO, SE and DK have several prices, and a country average cannot be bought [U].
3. Hourly trades stay valid: settle an hour at the mean of its four quarter-hours. 15-min schedules added about 2.6k EUR/MW/yr in [G2].
4. Any input must have been public before 08:45 / 07:45 UTC. ENTSO-E wind and solar forecasts may arrive after the auction: log the fetch time [U].
5. RS, ME, MK are thin; 1 MW could move the price, so mark those results lower confidence [U]. Handle 23- and 25-hour days.
## Sources
S1 https://www.jao.eu/sites/default/files/2025-10/PC%20report%20-%20MK-RS.pdf | S2 https://www.dynvolt.com/glossary | S3 https://www.jao.eu/sites/default/files/2025-11/PC%20report%20-%20ME-RS.pdf
O4 https://belen-spot.me/wp-content/uploads/2023/03/II.2a-Day-ahead-market-rules.pdf | S5 https://modoenergy.com/research/en/wholesale-trading-markets-explainer-gb-n2ex-epex-dayahead-intraday
O6 https://support.nordpoolgroup.com/support/solutions/articles/8000088463-about-the-n2ex-day-ahead-auction | O7 https://epexspot.com/en/brexit
O8 https://seepex-spot.rs/sites/default/files/media/file/2025/12/OPERATIONAL-RULES-v3.3.pdf , https://seepex-spot.rs/spot-markets
O9 https://epexspot.com/sites/default/files/2024-12/_Trading%20brochure%202024%20December%20%281%29.pdf | O10 https://www.epexspot.com/en/15-minute-products-market-coupling , https://www.epexspot.com/sites/default/files/download_center_files/2026-12-02_EPEX%20SPOT_Power%20Trading%20Results%2011-2026_0.pdf
O11 https://support.nordpoolgroup.com/support/solutions/articles/8000121859-about-sdac-15-minute-member-test | O12 https://www.nemo-committee.eu/assets/files/decoupling-training-session-with-market-participants-25th-november-2026.pdf , https://www.nemo-committee.eu/assets/files/sdac-fallback-manual.pdf
O13 https://www.semopx.com/sites/semopx/files/2025-03/SEMOpx%20Auction%20Timings%20and%20Market%20Messages_v1.3.pdf | O14 https://www.semopx.com/market-messages/15min-mtu-sdac-30min-mtu-sem-implemented | O15 https://www.nemo-committee.eu/sdac
S16 https://serbia-energy.eu/serbia-montenegro-and-north-macedonia-lack-binding-date-for-eu-power-coupling/ | S17 https://cbam.clarion.engineer/serbia-expects-eu-electricity-market-coupling-to-slip-to-q1-2029/ | O18 https://www.exaa.at/uber-exaa/neuigkeiten/15-minute-mtu-in-sdac-was-implemented/ | O19 https://www.ote-cr.cz/en/about-ote/ote-news/harmonised-minimum-clearing-price-for-sdac-to-be-set-to-600-eur-mwh-starting-from-the-28th-may-2026-trading-date
S20 https://serbia-energy.eu/negative-pricing-launch-on-seepex-redefines-risk-revenues-and-strategy-across-serbias-power-market/ , https://www.energy-community.org/news/Energy-Community-News/2026/5/8.html
O21 https://www.nordpoolgroup.com/4a7ad8/globalassets/trading-and-services/nord-pool-fee-schedule-2026-nordic-and-baltic-market.pdf | S22 and G4 https://github.com/H4ys05/Energy-Arb-Strat | S23 https://europeanbessindex.com/best-bess-optimizers
S25 https://voltcast.com/battery-revenue/nl | S26 https://therewnewableguru.substack.com/p/developers-and-investors-beware-too | S27 https://modoenergy.com/research/en/dutch-bess-benchmark-wholesale-trading-duration | S28 https://modoenergy.com/research/germany-revenue-bess-benchmark-july-2026-summer-solar-spreads-afrr-fcr-day-ahead-scarcity | O29 https://www.nemo-committee.eu/ida
S30 https://voltstack.energy/insights/entsoe-api-guide , https://progrunners.com/entso-e-api/ | O31 https://transparencyplatform.zendesk.com/hc/en-us/articles/12845911031188
S32 https://docs.evcc.io/en/tariffs/energy-charts-market-price/ | O33 https://api.energy-charts.info/ | O34 https://www.neso.energy/data-portal/day-ahead-power-exchange-prices-nordpool | S35 https://github.com/Ebtehal-AL/electricity-price-forecasting | O36 https://arxiv.org/abs/2506.08113 | O37 https://arxiv.org/html/2609.00089v1
READMEs read directly on GitHub (relevant parts, code not checked): G1 https://github.com/JeelSwami/battery-arbitrage-backtest | G2 https://github.com/DataWithSyed/de-day-ahead-price-forecasting | G3 https://github.com/michaelserikov/de-power-market-ppa | G5 https://github.com/davidsanzdeandino/nordic-power-price-forecast | G6 https://github.com/b3nn0/EpexPredictor
