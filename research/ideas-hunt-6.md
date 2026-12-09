# ideas-hunt-6: daily and event-level doses do not get N_eff in the thousands on our yardstick unless the dose differs across many markets. Two candidates look new by channel (central banks' financial-stability report tone; influenza incidence), both with counting calls and heavy or unruled data. Most daily mechanisms in the literature are already among the 148 or were filtered

Literature lane `ideas-hunt-6`, 2026-12-09 (UTC). Branch `ideas-hunt-6` from `main` 88a3a629.
Reading, web search and arithmetic only. **No statistic on any outcome, no card, no gate, no data
download, no host fetched** (web searches only, so no robots copies were needed). Nothing is
re-scored, no count or verdict changes. In `ideas.md` this lane only appends sketch rows and a
pointer line. One `note` row is added to `tries.md`. Template: `ideas-hunt-4.md` and
`ideas-hunt-5.md` (same power method, same marks).

**Counts on `main`** (eb20e07c): `research/lib/ledgerconsistency1.py` prints **148 mechanisms, 30
tested by a strategy, 130 gates, ten kill-only passes**. Mechanism bar p < 0.10 / 148 = 0.000676,
one-sided z 3.205. Pick bar z 4.84 (`BAR.md`). No candidate below gets near the pick bar.

## In plain words

- The brief hoped that a **daily** dose gives an N_eff in the thousands, so that power at IR 0.15
  becomes real. **On this project's yardstick it does not, for a single market.** The IR is the
  annual information ratio of the gate's implied position (tally-4), so the test's t is about
  IR x sqrt(independent unit-years). Days raise the number of rows, not the number of years. A daily
  US dose over 100 years has N_eff about 100, and power at IR 0.15 of **0.035** (0.34 at IR 0.30).
  gate-power-3 says the same in other words: the daily gates' 100% power at r 1% "says nothing
  about a plausible effect", because a partial R^2 of 1% on thousands of days is a huge effect.
- **Where daily data does buy power**: when the dose is dated differently in many markets (a local
  event, local weather, a local report), so that each market-year is close to an independent unit.
  Then N_eff is market-years: 40 markets x 30 years with half of them effectively independent
  gives about 600. Power at IR 0.15 needs N_eff of about **530 for 50%** and **850 for 80%**; at
  IR 0.30, **180 for 70%** (the re-test rule's line). JKP's daily market returns for 95 countries
  (CC BY-NC 4.0, on disk since `data-wide-3`, used by W118) make such designs possible.
  (`ideas-hunt-4.md` says daily non-US index returns are not open; that is wrong for JKP's market
  series, which are daily.)
- The kinds the brief named are almost all taken. Scheduled-announcement premia are ann-1's
  mechanism (Savor-Wilson, pre-FOMC, international FOMC days) or W105's (central-bank policy
  news); the FOMC cycle and option expiry were tested as strategies; open daily attention and
  uncertainty indices map onto W27 (EPU, also its daily form), W25 (GPR), W123 (daily news tone)
  and `attention-peak` (page views); weather mood (sunshine, temperature, pollution) is the mood
  class of W31 and was filtered on F1 by wide-17; daylight saving and seasonal affective disorder
  were filtered on F1 as calendars (wide-17 Y7, wide-20 P7 / P8), and a 22-market study with 1,150
  clock changes found no daylight-saving effect at all; order-flow-free liquidity proxies put the
  asset's own return in the dose (F2) or are `turnover-xc` (ideas-hunt-4).
- **Two candidates look new by channel**, both with a counting call for the lead and both with a
  data problem:
  1. **`fsr-tone-xc`**: the tone of a central bank's **financial stability report** predicts the
     local market over the following weeks (Born, Ehrmann and Fratzscher 2014: FSRs have a
     significant and possibly lasting effect on stock returns, 37 central banks). The dose is
     country-dated, so the panel has real breadth: power at IR 0.30 about **0.99**, at IR 0.15
     about **0.34**, at an assumed N_eff of 400. A fixed published dictionary exists (Correa,
     Garud, Londono and Mislang: 391 words). But: the lead may count it under W105 (central-bank
     text), the Bank of England found no abnormal returns for UK financials around its own FSRs,
     and the texts sit on 30-35 central-bank hosts (some 1,500-2,000 PDFs), which is a data lane
     of its own.
  2. **`flu-xc`**: high influenza incidence lowers trading and returns (McTier, Tse and Wald 2013,
     US, with international data said to agree). wide-23 already listed it (C8, parked, scored
     against W30's dead outbreak channel). A cross-country weekly design reaches power 0.77 at IR
     0.30 at an assumed N_eff of 200, but the international surveillance data's licence is not yet
     ruled (terms not read; private lane file), flu is seasonal (a calendar confound with Halloween and the SAD
     story) and the dose is weekly, not daily.
- **The better use of daily breadth may be re-tests, not new mechanisms.** Two dead mechanisms
  could meet the re-test rule (power at IR 0.30 of at least 0.70 and twice the best earlier gate)
  with a country-dated daily design on JKP: W31's mood class through exchange-city cloud cover
  (the Hirshleifer-Shumway design, 26 exchanges 1982-1997, unseen 1998-2025), and W123's daily
  news tone through country-coded event tone in GDELT. Both are the lead's call; wide-17's F1
  filter on weather mood is not retroactive.

## Method

As `ideas-hunt-5.md`, with one clarification for daily doses:

- **Novelty check.** Keyword searches over `research/` (gate names and channels in
  `gate-null.md`, rows of `ideas.md`, the wide-run filtered sets, `inputs-map-1.md`, survey-2..9,
  the triage and hunt records), plus `ledgerconsistency1.gates()`. The match is by **channel**,
  the way the lead counts.
- **Power**: P = Phi(IR x sqrt(N_eff) / 1.08 - 3.205), IR = annual information ratio per
  independent unit-year (tally-4's yardstick). **For a daily or event dose, N_eff counts
  unit-years, not days**: one market contributes at most its number of years; a panel contributes
  years x the effective number of independent markets. An event dose with no persistence is not
  capped further; a persistent dose is capped by rows x (1 - rho) / (1 + rho). For a panel the
  effective number of markets is below the count, because the world factor and shared event dates
  are common. **Every N_eff here is assumed**: no row was read. None could be measured from a small
  sample without a fetch, and the two event doses have no persistence by construction (the cap
  does not bind), so the uncertainty is in the effective breadth, not in an autocorrelation.
- **Breadth check** (`per-market-ir-1`, #527, merged while this lane ran): its breadth figures are
  **withdrawn under p8-exit-1** (p8-slip-2, 2026-12-09: they rested on designs rebuilt from P8-origin
  files), so the B / N of 0.4 below is an assumption, not a measured value. A country-dated event dose should do better,
  because the shared world move drops out of a relative outcome, but nothing here measures that.
  At B / N of 0.4, rank 1's assumed N_eff would fall from 400 to about 220 (power 0.82 at IR 0.30,
  0.13 at IR 0.15), near the low end of its range. Rank 2's 200 already assumes about 10 effective
  of 40 markets (B / N 0.25), because flu seasons are hemisphere-synchronised.
- **IR for an event dose**: a dose active on a few windows a year needs a large per-window effect
  to reach a given annual IR. IR 0.15 with two report windows a year means a per-window Sharpe of
  about 0.11 (for example a 10-day mean of 0.4% against a 10-day SD of about 3.5%). The paper sizes
  below are not known in these units, so IR 0.15 / 0.30 / 0.50 are shown as a grid, not anchored.
- **Sources.** No host was fetched. Data openness is from earlier records (JKP, NOAA, GDELT, CDC)
  or left to the CoS (private lane file). Licence silence = not open.
- `[memory]` = not re-read; `[search snippet]` = read only in a search result's summary. A card
  must check both against the paper first. Paper claims in the rejected table are all `[memory]`
  unless marked.

Power at the mechanism bar (z 3.205):

| Assumed N_eff (unit-years) | IR 0.15 | IR 0.30 | IR 0.50 |
|---:|---:|---:|---:|
| 1,500 | 0.98 | 1.00 | 1.00 |
| 850 | 0.80 | 1.00 | 1.00 |
| 600 | 0.58 | 1.00 | 1.00 |
| 530 | 0.50 | 1.00 | 1.00 |
| 400 | 0.34 | 0.99 | 1.00 |
| 300 | 0.21 | 0.95 | 1.00 |
| 200 | 0.11 | 0.77 | 1.00 |
| 180 | 0.090 | 0.70 | 1.00 |
| 100 | 0.035 | 0.34 | 0.92 |
| 60 | 0.017 | 0.15 | 0.65 |
| 30 | 0.007 | 0.046 | 0.25 |
| 16 | 0.004 | 0.018 | 0.088 |

The last rows are what single-market daily designs give: US daily from 1926 (100 years), the
unseen part of a paper's sample (16-30 years).

## The ranked candidates

Outcome for both: JKP daily (or weekly-aggregated) country market returns in USD over the US bill,
minus the equal-weight world return of the day (or with date effects), so the world factor does
not enter. JKP: CC BY-NC 4.0, on disk (`<cache>/data-wide-3/jkp/2026-12-08/`); raw files never
committed.

| Rank | Candidate | Mechanism, and why it is not one of the 148 | Paper and sign | Open data (host, licence, history, as-known dating) | Rows; assumed N_eff (range) | Power at the assumed N_eff, IR 0.15 / 0.30 / 0.50 (range at 0.30) | F1 / F2 | Main risk |
|---:|---|---|---|---|---|---|---|---|
| 1 | `fsr-tone-xc` | **Financial-stability communication**: the central bank's published reading of systemic risk is information the market prices only gradually (slow diffusion, as W124 argues for real-activity news) or a signal of a change in banking-sector risk (a premium shift). Not W105 (monetary-policy news: market-implied policy surprises; W110 and W120, statement and minutes tone, are under it), not W124 (Beige Book real-activity tone), not W27 (policy uncertainty). No gate, filtered set or ideas row on financial stability reports. **The lead rules**: "central-bank text tone" as one mechanism would put it under W105 | Born, Ehrmann and Fratzscher, "Central bank communication on financial stability", Economic Journal 2014 [memory: volume and pages]; ECB WP 1332: more than 1,000 FSRs and speeches of 37 central banks over 14 years; **FSRs have a significant and potentially long-lasting effect on stock returns** and lower volatility; speeches matter little outside crises [search snippet]. **b > 0** for tone (more optimistic report, higher later local return) [memory: the sign by tone]. Against: Harris, Karadotchev, Sowerbutts and Stoja (Bank of England SWP 2019): no abnormal returns of 73 UK financial firms on FSR days on average; sentiment and policies were predictable [search snippet] | **Dose**: net tone of each FSR by the Correa, Garud, Londono and Mislang dictionary (Fed IFDP 1203, 2017; Review of Finance 2021: 391 words, 96 positive and 295 negative [search snippet]), fixed on the card (no language model reads the texts: the LLM rule), minus the bank's own previous report. **Dated by the release day** (published on the bank's site; the card takes the first trading day after release). **Texts**: about 30-35 central-bank hosts, robots and terms not read, licence not yet ruled (private lane file); about 1,500-2,000 PDFs since the late 1990s. Outcome: JKP, days 1-20 after release | Events: about 35 markets x 1-2 reports a year; unseen 2010-2025 (Born et al. end about 2009-10): about 560 market-years, 800-1,000 reports; **400 (200-560)**. Release dates differ by country, so the world factor drops out of the relative outcome | **0.34 / 0.99 / 1.00** (0.77-1.00) | F1: an information-class input (central-bank text is inputs-map-1 class 6, "honestly untested", so the waiver applies; the card states the channel). F2 passes outright: a text, not a price; the card controls for the market's own return over the previous 20 days (the report may describe it) | **Counting** (W105). **Data cost**: a lane of its own, host by host. Own-era counter-evidence (BoE 2019). The effect may live in crises only (2008-09 is in Born et al.'s seen sample). Reports are partly predictable from public data, so the surprise is small |
| 2 | `flu-xc` | **Labour-supply shock to market makers and institutions**: influenza keeps traders away, lowers liquidity and depresses prices while it lasts. Already listed by wide-23 as C8 `flu-absenteeism` (scored 5, parked, its outbreak point scored 0 as W30's dead channel). Not W30 (rare-disaster premium from outbreak reports), not W9 (dealer inventory from supply), not W31 (mood). **The lead rules**: W30's if "disease" is the channel | McTier, Tse and Wald, "Do stock markets catch the flu?", JFQA 48(3), 2013, 979-1000: in the US a higher flu incidence goes with less trading, lower volatility, **lower returns** and wider spreads; trading and volatility follow New York-area flu, spreads and returns national flu; **international data confirm the fall in trading and returns** [search snippet]. **b < 0** (high known flu, lower next-week return) | **US**: CDC FluView ILINet (keyless, US government, weekly 1997-; as in wide-23), published the Friday after the week. **International**: an international influenza surveillance database (weekly by country, about 1995-); **licence not yet ruled** (terms not read): private lane file, CoS item. Dose: incidence minus the country's own trailing 5-season mean for the same week (removes the seasonal calendar), known one to two weeks after the week. Outcome: JKP weekly country returns | about 40 markets x 20-25 years of weeks; the dose is persistent within a season (weekly acf about 0.8-0.9 assumed), and seasons are hemisphere-synchronised; **200 (80-400)**. US alone: about 25 unit-years, power 0.035 at IR 0.30 | 0.11 / 0.77 / 1.00 (0.24-0.99) | F1 (b) if read as a liquidity premium paid while capacity is low; the flu numbers are published, so as a flow it fails (wide-23's reading). F2 passes outright: flu does not answer prices | **Seasonality**: flu peaks in winter, so any residual calendar pattern (Halloween, SAD) leaks in; the seasonal adjustment must be fixed on the card. **Data terms** for the international leg. The paper's effect is mainly contemporaneous; an as-known lag of 1-2 weeks may miss it. Counting (W30) |

No third candidate passed the screen: everything else found is one of the 148, filtered earlier,
contradicted by a broad panel, or without open data (table below). Rank 1 comes first: real breadth,
an untested input class and a fixed dictionary; its blockers are the counting call and a large data
job. Rank 2 is a weekly, seasonal dose with unruled data.

**What a card lane for rank 1 must settle first** (step 1, no number): the lead's counting call
(new, or W105's; if W105's, the re-test rule applies: W105's best earlier power at IR 0.30 is the
benchmark, and twice it must be met). Then a data lane: the list of central banks with FSRs and
first issue dates (from Correa et al.'s appendix), each host's robots and terms, a fetch plan in
batches. Then read Born et al. for the window, the tone measure and the seen years, and name the
unseen part. Then the card with rule (b) power at IR 0.15 and 0.30 before any number.

## Re-tests that daily breadth would allow (not new mechanisms; the lead's call)

Both mechanisms are dead and counted, so these would be +1 gate under them, allowed only by the
re-test rule (DECISIONS 2026-12-09).

| Dead mechanism | Design on JKP daily | Assumed N_eff; power at IR 0.15 / 0.30 | Best earlier gate's power at IR 0.30 (analytic) | Blockers |
|---|---|---|---|---|
| W31 mood class (W18 under it) | Morning cloud cover at each exchange city (NOAA integrated surface data, US government) against the next session's relative return, about 40 markets 1998-2025 (Hirshleifer and Shumway 2003 used 26 exchanges 1982-1997) | about 500 (250-800); 0.46 / 1.00 | W31: one market, about 18 years, about 0.02. W18 (25 markets on held P0 bars, about 20 years) about 1.00, which blocks a re-test if W18 is counted as the mechanism's best | wide-17 Y7 filtered weather mood on F1 (not retroactive); W18's power; the as-known timing (weather at 06:00 is known after the previous close, so the outcome is open-to-close or the next session) |
| W123 daily news tone | Country-coded average event tone in GDELT (free and open; about 2 hours late, so a next-session outcome), 2015-2025 for about 40 markets | about 250 (120-400); 0.16 / 0.88 | W123: 10 years, 0.01; R123: 27 years, 0.04 | GDELT country coding is noisy; news is global, so breadth is lower than the market count; contaminated-text rule (tone from GDELT's fixed dictionary, not a model) |

## Rejected, with the reason

| Idea (paper) | Reason |
|---|---|
| Macro announcement premium (Savor and Wilson 2013, 2014), pre-announcement drift before NFP and ISM (Hu, Pan, Wang and Zhu 2022), world premium on FOMC days (Brusa, Savor and Wilson 2020) | ann-1's mechanism (`announcement-premium` dead by event study). Brusa et al. find local central banks' announcements carry far less premium than FOMC days: counter-evidence for a local-release panel. Pre-announcement uncertainty is measured by the implied-volatility index (P10 a): private and F2 |
| Predictors that work only on announcement days (Gafka, Savor and Wilson, AFA 2024 [search snippet]) | A design on ann-1's mechanism plus old predictors, not a new mechanism |
| FOMC cycle (Cieslak, Morse and Vissing-Jorgensen 2019); monetary momentum (Neuhierl and Weber) | `fomc-cycle` tested as a strategy (dead); policy-path drift is W105's |
| Option-expiration week | `opex-pin` tested (dead) |
| Turn of the month, payday, tax dates, coupon and dividend reinvestment (Hartzmark and Solomon, predictable price pressure) | `month-end-liquidity`, W6, W2, W4 (`coupon-dose`): scheduled income flows; F1 fails for a flow whose date and size are public |
| Treasury and euro-area auction cycles (Lou, Yan and Zhang 2013; Beetsma et al. 2016) | W9's dealer inventory premium (`auction-concession`, `dealer-backlog`) |
| Pension and FX-hedge month-end rebalancing (Melvin and Prins 2015) | `rebalance-pressure` (dead); the dose is a function of returns (F2) and the flow is computable in advance (F1) |
| Daily EPU, Twitter EPU, trade-policy and monetary-policy uncertainty | W27's mechanism (W111, R111 under it) |
| Daily geopolitical risk, conflict events, terror | W25 (country GPR already rejected by ideas-hunt-4); `mass-casualty-mood` already listed |
| Daily news sentiment (SF Fed), Twitter mood, FEARS search index (Da, Engelberg and Gao 2015), NYT columns (Garcia 2013) | W123's daily news-tone price pressure. Google Trends terms forbid automated access |
| Wikipedia and Google attention (Moat et al. 2013; Preis, Moat and Stanley 2013) | `attention-peak` (tested, dead) |
| Sunshine, cloud cover, temperature, wind, air pollution (Saunders 1993; Hirshleifer and Shumway 2003; Cao and Wei 2005; Heyes, Neidell and Saberian 2016) | The mood class of W31; wide-17 Y6 / Y7 filtered on F1. See the re-test table |
| Daylight saving (Kamstra, Kramer and Levi 2000) | F1 (wide-20 P7: a calendar without a dose); and Gregory-Allen, Jacobsen and Marquering (JFR 2010): no effect in 22 markets, 1966-2005, 1,150 clock changes [search snippet]. A broad panel already says no |
| Seasonal affective disorder (Kamstra, Kramer and Levi 2003); summer vacations (Hong and Yu 2009) | F1 (wide-20 P8, wide-17 Y7); Jacobsen and Marquering show SAD measures the Halloween effect [search snippet]: `halloween` (tested, dead) |
| Ramadan, religious and national holidays | Calendars without a dose (F1); the mood class |
| Sports results, World Cup inattention (Ehrmann and Jansen 2017) | W18; inattention gives no signed index-return claim |
| Market Amihud illiquidity, high-low and Roll spreads, Corwin-Schultz | F2: the asset's own returns in the dose; firm-level inputs are not open (ideas-hunt-4) |
| Treasury yield-curve noise (Hu, Pan and Wang 2013) | No signed index-return claim (a priced factor in the cross-section); the series is author-posted without a licence |
| Funding-stress spreads (TED, repo minus policy rate, CIP basis) | The intermediary channel (W39, W99; dead) |
| Financial stress indices (OFR FSI, NFCI) | F2: built from spreads, volatility and valuations |
| Foreign investors' daily net buying (Froot, O'Connell and Seasholes 2001; Richards 2005) | W23's mechanism (W89 under it); exchange hosts not open to scripts (`data-wide-3`) |
| Daily margin-financing balances | W33 / `margin-leverage` (parked) |
| Daily short-sale disclosures, aggregate short interest (Rapach, Ringgenberg and Zhou 2016) | `short-interest-agg` already listed (ideas-triage-2) |
| ETF creations and redemptions (Brown, Davies and Ringgenberg 2021) | Flows chase returns (F2, `fund-flows` filtered); issuer data hosts forbid automated access |
| Sovereign rating actions (Kaminsky and Schmukler 2002; Brooks et al. 2004; Hooper, Hume and Kim 2008) | Dated rating histories are not open (rating agencies' sites need accounts or forbid reuse); the open fiscal-space panel has annual ratings only |
| Overnight drift and close imbalances (Boyarchenko, Larsen and Whelan 2023); intraday momentum (Gao, Han, Li and Zhou 2018) | Intraday futures data not open (P2 may not be read by agents); F2 |
| Temperature shocks and industry earnings (Addoum, Ng and Ortiz-Bobea) | Industry, not index; at country level the slow diffusion of real-activity news is W124's |
| Withheld taxes in the Daily Treasury Statement, weekly economic index, WARN notices, business applications | No signed return claim found; real-activity news is W124's / W36's |
| Climate-news indices (Engle et al. 2020) | A hedge-portfolio claim in the cross-section, no signed index claim |
| Eclipses, Friday the 13th, auspicious days | F1 calendars (wide-21 S7) |

## Browser and hand items for the CoS

None of these was fetched by this lane.

| Item | Host status | Why |
|---|---|---|
| Terms of the international influenza surveillance database | Not read (private lane file) | Rank 2's international leg; without it rank 2 is US only |
| Born, Ehrmann and Fratzscher (2014): window, tone measure, seen years, sign by tone | ECB working-paper host not checked (the ECB data API host is Tier 1; the publications host is a different host) | Rank 1's seen / unseen split and sign |
| The central-bank FSR hosts (30-35) | Not checked; a list in the private lane file | Rank 1's data; a data lane of its own, if the lead wants it |

## Inputs read

`ideas-hunt-4.md`, `ideas-hunt-5.md` (templates and rejects), `gate-power-3.md`,
`results/gate-power.md` (the IR table), `tally-4.md` (the IR yardstick), `gate-null.md` (verdict
table, count after summary-31; gate list through `ledgerconsistency1.py`), `SUMMARY.md` ("What we
know now"), `wide-11.md` (F1 / F2), `docs/DECISIONS.md` (F1 waiver, re-test rule),
`inputs-map-1.md` (input classes), `data-wide-3.md` (JKP daily, EPU, SF Fed coverage), `wide-17.md`,
`wide-20.md`, `wide-23.md` (filtered and parked mood, calendar and flu ideas), `ann-1.md` and the
`ideas.md` rows on announcement, FOMC cycle, opex and attention; keyword searches over `research/`
for every ranked and rejected idea. Web: search results only (Born et al.; Correa et al.; the
macro-announcement literature; McTier et al.; Gregory-Allen et al.; a general search for daily
cross-country predictors). No page was fetched.

Counts unchanged by this lane. One `note` row in `tries.md` (no try, no gate).

## Lead's ruling, 2026-12-09

- **Rank 1 `fsr-tone-xc`: counted under W105's mechanism** (central-bank text tone -> returns;
  the tone of a financial-stability report is the same channel as statement and minutes tone,
  W110 and W120). So the re-test rule (DECISIONS 2026-12-09) applies: +1 gate under W105, not a
  new mechanism. **PARKED**: it needs a separate data lane first (30-35 central-bank hosts,
  about 2,000 PDFs, each host's robots and terms read; licence not yet ruled) and a power guard
  against every earlier W105-mechanism gate (W105, W109, W110, W120 and any other under it:
  power at IR 0.30 of at least 0.70 and twice the best of them), stated before any card.
- **Rank 2 `flu-xc`: PARKED** until the CoS reads the international surveillance database's
  terms (CoS item above). The counting call (new, or W30's) is deferred to its step 1.
- **Re-tests not queued**: W31 via exchange-city cloud cover (wide-17's F1 filter on weather mood
  and W18's power as the best earlier gate under the mood class block it); W123 via GDELT tone
  (W123 is already killed by R123).
- **The record's correction stands**: on the annual-IR yardstick a daily dose's N_eff counts
  unit-years (years x effective independent markets), not days; a single-market daily design
  cannot reach power at IR 0.15.
- Counts unchanged.
