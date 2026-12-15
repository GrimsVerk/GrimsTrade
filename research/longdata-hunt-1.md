# longdata-hunt-1: as far as the searches reach, open data long enough for R1's guard on an untouched leg exists only where the claim is modern and the dose is exogenous or political; for trend, momentum, carry, value, seasonality and dividend-yield claims the published studies found have already used the open long spans

Desk lane `longdata-hunt-1` (WIDER, lead 4), 2026-12-15 (UTC). Branch `longdata-hunt-1` from
`main` 3cdc0cc5, PR #596. **Literature, publisher pages and arithmetic only: no card, no gate, no
outcome read, no data file opened, nothing downloaded** (robots files only, kept in the lead's
scratch folder; three pages read after their robots, listed under "Hosts"). Counts unchanged
(150 mechanisms, 30 tested by a strategy, 132 gates on `main` 3cdc0cc5). Builds on
`ideas-hunt-9` (#579), `longpanel-data-2` (#584), `xtsmom-uk-long-1` (#585),
`short-rate-uk-long-1` (#586) and `power-floor-1` (#591); does not repeat their candidates or the
earlier data hunts (`data-long-1` to `-4`, `data-wide-1` to `-4`, `data-hunt-check-1`,
`longpanel-data-1`, `yields-hunt-1`, `stockholm-hunt-1`, `lit-small-mkts-1`).

## In plain words

- **The years needed** (R1: pooled per-year IR, t about IR x sqrt(years)), from
  `powercalib1.formula_power` (inverted, checked against the helper): power 0.70 at pooled IR
  0.30 needs **155 years** at the bar z 3.209, **171** at a simulated null of 3.40, 176 at 3.45
  (the 174-year annual commodity design's own value, #584); with the helper's default SE
  inflation k 1.08: 181 / 200 / 205. At pooled IR 0.15: **619 years** (z 3.209), 685 (3.40),
  722 to 819 with k 1.08. **Nothing open reaches 0.70 at IR 0.15 except a 700-year annual rate
  panel whose returns are not tradable** (below).
- **More markets do not buy years** (arithmetic below). The one way a cross-section shortens the
  wait is a union of untouched legs that sit in different eras; for the claims in our register
  the untouched parts are all "before the literature's sample", so they overlap and add nothing.
- **Where the untouched leg binds.** For the classic signals the published long-history studies
  have used every open long span: trend back to the 13th century (a book built on a paid vendor's
  reconstructed prices), momentum, value, carry and trend across asset classes 1800-2016, the
  dividend yield 1629-2015, the Halloween effect 1693-2009, the rent-price ratio 1650-2005, the US
  partisan premium two centuries. **The lead's 2026-12-09 ruling that commodity trend has an
  untouched leg 1675-1799 (#584) is challenged here**: the trend book reports pre-1800 wheat and
  rice markets (search level; the book was not read). Only claims first made on modern data,
  whose dose is exogenous or political and whose long open outcome exists, keep an untouched leg
  of 150-250 years.
- **Top candidates (analytic, pooled IR 0.30, z 3.209 / c 3.40; lower R1 readings not yet
  simulated). Re-ranked after review (fa1b979f) and the lead's W41n ruling:**
  1. `drought-inflation` (W32) re-test: England and Wales monthly rainfall (Met Office HadEWP,
     from 1766, **Open Government Licence**, quoted) on the consol excess return, untouched
     1767-1961: **195 years, 0.84 / 0.79**. No own gate touched UK data. Search found harvest and
     grain-price studies, none on bond returns. Risk: in England wet summers, not droughts, hurt
     wheat; a drought dose may carry the opposite channel (F1, a card question). The reviewer's
     and this lane's choice to card first: **step 1 only, R1's lower reading simulated on the
     dose before any outcome**. A long shot.
  2. `cabinet-collapse` (W41) re-test on UK shares after mid-term changes of ministry. **Lead's
     ruling (2026-12-15, review of #596): years our own gates have seen are seen whatever the
     sign tested.** W41n (`cabinet-drift`, `w41-neg-1`, counted under W41's mechanism) used the
     same mid-term cabinet-start dose on annual equity returns 1921-1959 with the UK in the panel,
     so those years are cut, as #584 and #586 cut seen years. Untouched: 1721-1920 plus
     1960-1975 = **216 years, 0.89 / 0.84** (k 1.08: 0.81 at z); from 1826 (three-share index
     dropped): 95 + 16 = **111 years, 0.48 / 0.41**. **Rank 2 clears 0.70 only with the stale
     three-share index of 1721-1825 in, and the event rule before 1832 (ministries fell without
     elections as a rule) is unsettled.** Event dose (short persistence), so the direct-Sharpe
     reading should be close to the mean-t one.
  3. `inflation-memory` (W60) re-test on UK monthly producer prices (BoE workbook, from 1790) and
     consols: the dose (DFA over 120 months minus its past 60-month mean) starts about 1805, so
     untouched about 1805-1990: **about 185 years, 0.81 / 0.75**; about 155 years (0.70 / 0.63)
     if only post-1846 prices count as known. A persistent dose: the direct-Sharpe reading may
     fall far below the analytic one, as in `short-rate-uk-long-1` (40.4% on the direct-Sharpe
     reading in its slow-noise cell, against 74.5% mean-t in that cell and 80.5% on independent
     noise; analytic about 0.85 at its 202 years). Weakest of the three on R1's lower reading.
- **Browser items for the CoS:** 3 (below). The Allen-Unger commodity price database is CC0 /
  CC BY-SA 4.0 by its catalogue records [search], but both of its hosts refuse scripts (Tier 2);
  the monthly UK government bond panel 1694-2017 of Ellison and Scott sits in a Tier 1
  repository (owner by hand only).

## Method

- **Spans** are each source's documented coverage (publisher pages, papers, earlier records), not
  counted rows. Untouched leg = the years of the span that no published test of the same claim
  (the register's channel) has used, as far as the searches reach, and that none of our own gates
  under the same mechanism has used, whatever the sign it tested (lead's ruling, 2026-12-15);
  marked [search] when read only in search results.
- **Power** = Phi(IR x sqrt(years) / k - c) via `powercalib1.formula_power` (k 1 as in
  `ideas-hunt-9` and `longpanel-data-2`'s analytic column; k 1.08 shown for the helper's default).
  Script: lane scratch `longdata-hunt-1-power.py` (standard arithmetic plus the helper; not
  committed; every input is in the tables). These are **analytic** figures. R1's guard is the
  simulated lower of the mean-t and direct-Sharpe readings against the design's own null; earlier
  lanes found the lower reading 0.00-0.19 under the analytic one on panels (#584) and about 0.45
  under it on a persistent monthly dose with slow noise (#586: 40.4% against an analytic 0.85). A card simulates on its own dose
  (`powercalib1.design_power`, null at least 100,000 draws).
- **Re-test guard** (DECISIONS 2026-12-09): power >= 0.70 and >= twice the earlier best. For every
  candidate below the earlier best is under 0.35 on the pooled yardstick. `power-floor-1`'s lower
  readings at IR 0.30: W41 10.5%, W41n 2.7%, W32 0.6%, R32 0.5%, W60 0.9% (analytic, for
  comparison: W32 / R32 at 24 and 41 years about 0.04 and 0.10, W60 at 34 years about 0.07). The
  0.70 floor binds either way.
- **Openness** follows the owner's test (free to anyone, no account or special status, terms
  allow non-commercial research that republishes no data); licence silence = not open. Robots and
  terms read before any page fetch; Tier 2 / Tier 1 hosts untouched beyond robots.

## Cross-sections: arithmetic

With M markets whose position returns have per-market annual Sharpe s and mean correlation r,
the pooled portfolio's annual Sharpe is IR_p = s x sqrt(M / (1 + (M - 1) r)), and the pooled t
over T years is about IR_p x sqrt(T). R1 states the guard at IR_p = 0.30 (and 0.15), whatever M,
so **T for 0.70 is 155 years (z 3.209) for one market or forty**; markets lower the per-market
effect that a given IR_p implies, not the years. Two consequences:

1. A wide panel cannot pass with fewer years. `longpanel-data-2` showed it on data: the sovereign
   panel had sixteen times the rows of the pre-1877 commodity design and under half its power.
2. Untouched legs of one claim in **different, non-overlapping eras** do add: T = the number of
   calendar years with at least one untouched market. Example: an untouched leg A in 1700-1799 and
   B in 1850-1949 give T = 200 (power 0.84 at IR 0.30), each alone 100 (0.42). For every claim
   checked here the untouched years are the early ones (before the claim's paper), so legs
   overlap and the union is no longer than the longest leg. No pairing found that beats this.

## Ranked candidates

Analytic power at pooled IR 0.15 and 0.30 (z 3.209 / c 3.40), k 1.

| Rank | Candidate (mechanism) | Source, span, frequency | Open status (quote) | Untouched leg | Years | IR 0.15 | IR 0.30 | Main risks |
|---:|---|---|---|---|---:|---|---|---|
| 1 | `drought-inflation` (W32, kill-only pass killed by R32): consol excess return next quarter on an England-and-Wales drought dose (rainfall deficit) | Dose: Met Office HadEWP monthly totals from 1766. Outcome: consol yield 1753-2015 and short rate (BoE workbook, on disk) | HadUKP terms page (read 2026-12-15): "HadUKP data are freely available for use under Open Government License. However, please acknowledge the source if the data are used in any report or product."; cite Alexander and Jones (2001) | 1767-1961 (W32 2002-2025, R32 1962-2002). Harvest-weather studies (Brunt, English wheat yields 1690-1871; Esper et al. 2017, grain prices and drought 14th-18th c., r about -0.2) [search]; no bond-return test found | 195 (all 1767-2015: 249) | 0.13 / 0.10 | **0.84 / 0.79** (all: 0.94 / 0.91) | Channel sign: in England wet, cool summers cut wheat yields more than droughts [search]; if the card defines the dose as "bad harvest weather" it is a new claim, not W32's. A rainfall deficit is persistent over 12 months: simulate the lower reading. Rainfall totals were compiled later from gauge records kept at the time (the weather itself was public) |
| 2 | `cabinet-collapse` (W41, dead; Pastor-Veronesi political-uncertainty premium, b > 0): UK share excess return over the six months after a ministry change outside a general election | Outcome: BoE millennium workbook monthly share index 1709-2017 and short rate (on disk). Dose: dates of UK ministries (open public lists, e.g. the UK government's list of past Prime Ministers under the Open Government Licence; to be read by the card's lane after robots and terms) | Workbook: open in our sense, not OGL (free to download; the Bank's website terms allow personal or internal non-commercial use; no series republished). Dose: public historical facts | 1721-1920 plus 1960-1975: W41 used 1976-2022 and **W41n** (`w41-neg-1`, same dose, annual equity returns 1921-1959, UK in the panel) used 1921-1959, both cut by the lead's ruling; Pastor-Veronesi's era is post-war; event studies of consol volatility since 1729 and of consol prices in the 1830s exist [search], none of post-change equity returns found | 216 (from 1826: 111) | 0.16 / 0.12 | **0.89 / 0.84** (from 1826: 0.48 / 0.41) | Few events (roughly 40-60 mid-term changes); the share index before 1825 is three shares and stale (lag-1 autocorrelation +0.25 to +0.50, insure-1709-1); **clears 0.70 only with the stale 1721-1825 three-share index in**; "mid-term" is unsettled for the pre-1832 era (ministries fell without elections as a rule) |
| 3 | `inflation-memory` (W60, dead): consol excess return over months m+2..m+13 on the DFA exponent of monthly inflation over 120 months minus its past 60-month mean | BoE workbook monthly producer prices from 1790, consols, short rate (on disk) | as rank 2 | about 1805-1990: the dose needs 120 + 60 months of prices (W60 and W63 used 1991-2024). Long UK inflation-persistence studies model inflation only (Nason and Smith; Benati) [search]; no bond-return test found | about 185 (post-1846 prices only, dose from about 1861: about 155) | 0.12 / 0.09 | **0.81 / 0.75** (post-1846: 0.70 / 0.63) | Dose very persistent (rolling 120-month window): R1's direct-Sharpe reading likely far below analytic (#586's case: 40.4% direct-Sharpe against 74.5% mean-t in the slow-noise cell, 80.5% on independent noise); pre-1846 price index is a later reconstruction (ideas-hunt-9); consol overpricing and conversions in the 19th century [search] |
| 4 | `ts-carry` (dead; W76, W79): Norwegian government bond excess return on the yield minus a short rate | Norges Bank Historical Monetary Statistics (data-wide-2, on disk): bond yields monthly 1820-05..2005, short-term rates (span to be read from the cached file's header), stocks 1914- | free, cite Eitrheim, Klovland and Qvigstad (2004); disclaimer (data-wide-2) | 1820-2005 for Norway [no test found by name]; but the multi-asset carry study covers bond carry from 1800 in several countries, Norway's inclusion not checked | 186 | 0.12 / 0.09 | 0.81 / 0.76 | F2 fails as written (own-yield dose, as `ideas-hunt-9` rank 4, kept only on the `ts-carry` precedent); a thin pre-1914 market; the UK consol-slope leg (ideas-hunt-9 rank 4) covers the same years, so no union gain |
| 5 | `enso-commodity` (W19, dead): annual real commodity price change on a lagged ENSO index from a non-price proxy reconstruction (tree rings, corals) | Outcome: four-century commodity panel 1674-2005 (CC0, on disk, #584). Dose: paleo ENSO reconstructions at NOAA NCEI's paleoclimate archive (US government work; robots allow the /pub path, terms not yet read) | panel CC0; dose not ruled | 1675-1949 for non-grain commodities only: a 2026 study (Nature Food; preprint "El Nino amplified food insecurity in early modern Europe") links tree-ring ENSO to European grain prices 1500s-1800s (+6.5% after a year) [search] | about 275 | 0.24 / 0.18 | 0.96 / 0.94 | Grain leg seen; dropping grain is carving the sample after a reading of the literature (a lead call); annual null wider (c 3.3-3.45 at 200-330 years, #584); a reconstructed dose, not "as known" (no prices enter it, but contemporaries had no ENSO index) |
| 6 | Any rate claim (`ts-carry`, `inflation-memory`) on the eight-century real-rate panel (Schmelzing 2020, BoE Staff Working Paper 845) | annual 1311-2018, 8 economies, long "safe" rates and inflation | same host and website terms as the millennium workbook (personal or internal non-commercial use); a third-party mirror labels it OGL v3, which this lane does not rely on (the workbook had the same wrong label) | 1311-1990 untouched for return predictability [search: the papers study trends, r-g] | 708 (1311-1699: 389) | 0.78 / 0.72 | 1.00 / 1.00 | No tradable return: forced loans, annuities and later bonds spliced into one "safe rate" per country; a bond return needs an assumed coupon and maturity; the series are partly the author's compilation of third-party sources (CoS ruling on use) |

**Ranking (after review and the W41n ruling).** Rank 1 (`drought-inflation`) is cleanly open
(OGL, robots-allowed route), its outcome is on disk, no own gate touched UK data, and a step-1
dose-only simulation of R1's lower reading is cheap; the channel's sign in English agronomy is
unsettled, so it is a long shot. Rank 2 (`cabinet-collapse`) has an event dose (least R1 haircut
expected), but after the W41n cut its guard rests entirely on the stale three-share index of
1721-1825 (from 1826: 0.48), and the pre-1832 event rule is unsettled. Rank 3 has the span but a
dose that R1's lower reading punishes. Ranks 4-6 fail a non-power test (F2, a seen leg, or no
tradable return).

## Where the untouched leg binds (span already used by the literature)

| Claim (our mechanism) | Long open series that would carry it | Published test over that span |
|---|---|---|
| Trend / time-series momentum (`tsmom12`, commodity trend of #584) | BoE workbook 1709-; four-century commodities 1674-; Allen-Unger grain from the 13th century | A trend-following book (Greyserman and Kaminski 2014) runs a multi-asset trend rule back to 1223 on a paid vendor's reconstructed prices, including medieval English wheat and Osaka rice [search]; Lemperiere et al. "Two centuries of trend following" (1800-); Hurst, Ooi and Pedersen (1880-). **Challenges #584's untouched 1675-1799** (the lead decides; the book was not read) |
| Cross-asset momentum, value, carry, trend, seasonality (`xtsmom`, `ts-carry` across assets, `halloween`) | BSV premia 1800-2016 (on disk); BoE workbook | Baltussen, Swinkels and van Vliet (1800-2016); Geczy and Samonov (1800-2014); Zhang and Jacobsen (UK 1693-2009) |
| Dividend-yield predictability | Golez-Koudijs annual 1629-2015 (no open copy found) | the same paper |
| Rent-price ratio and house returns (house-value lanes) | Amsterdam canal-house index 1628-1973 (no open copy checked) | Ambrose, Eichholtz and Lindenthal (2013), 355 years |
| US partisan premium (W121's mechanism) | open US files from 1926; P1 before | "Two centuries of presidential puzzles" (ideas-hunt-9) |
| Short rate on UK shares (`fed-hiking`) | BoE workbook | Stuart (2022) 1876-1913; #586 stopped |
| Sovereign spreads and returns | sovereign panel 1815-2016 (on disk) | the deposit's own paper |

## Rejected

| Source or idea | Reason |
|---|---|
| Allen-Unger commodity prices for commodity trend before 1675 | Seen by the trend book [search]; also mostly annual. Kept only as a browser item (the licence is open by its catalogue records [search]) for the ENSO and drought legs |
| Swedish annual stocks and bonds 1856/1870- | 152-167 years (0.68-0.75 at IR 0.30, z) and inside JST and the long-run yearbooks: no untouched leg |
| French monthly index 1854- (as in jst-autocorr-2) | 171 years, under 171 at c 3.40; same years as UK, so only a check leg for rank 2 (French cabinet falls 1870-1958 were frequent) |
| Petram's monthly VOC share prices 1602-1698 | A thesis with a no-download-without-consent notice [search]: not open |
| Amsterdam and London share prices 1698-1823 (Neal's series) | In a Tier 1 repository behind an account; not open |
| Golez-Koudijs four-century file | No public data found [search]; and the span is seen for its claim |
| Central England temperature 1659- (W29) | ideas-hunt-9: local temperature is not W29's channel; also its data path is disallowed for all agents on the Met Office's older host |
| Sunspots (W35), geomagnetic storms (W16) | W35's re-test guard needs twice 0.69 (ideas-hunt-9); W16 is a daily claim with no long open daily stock series |

## Hosts (robots first, then terms; plain curl, generic research UA)

| Host | robots.txt (real file?) | Tier | Touched |
|---|---|---|---|
| www.metoffice.gov.uk | real; `User-agent: *` disallows /public/data/ and a few other paths, not /hadobs/ | open | the HadUKP download page (`/hadobs/hadukp/data/download.html`) and its terms page (`/hadobs/hadukp/terms_and_conditions.html`, page dated 2022-01-11), read via the web fetcher. Data route: the monthly file `/hadobs/hadukp/data/monthly/HadEWP_monthly_totals.txt` on this www host (robots-allowed; not downloaded) |
| hadleyserver.metoffice.gov.uk | real; `User-agent: *` disallows /hadukp/data/ and /hadcet/data/ | Tier 2 for those paths | robots only |
| www.ncei.noaa.gov | real; `User-agent: *` disallows /data* and /orders*, not /pub/ | open for /pub/ (terms not read) | robots only |
| ssh.datastations.nl (DANS data station) | real; `User-agent: *` `Disallow: /` | **Tier 2** | robots only |
| dataverse.nl | no answer to two requests (connection, then 60 s time-out) | **Tier 2** (refuses scripts) | robots attempts only |
| www.bankofengland.co.uk | real; disallows database chart apps, /search, /forms only | open (ruled earlier) | robots only |

## Browser items for the CoS (Tier 2 / Tier 1 hosts; nothing fetched by this lane)

1. **Allen-Unger commodity prices** (DataverseNL doi:10.34894/IPVXMW, CC BY-SA 4.0 per its catalogue
   record; DANS doi:10.17026/dans-zsu-xavf, CC0 1.0 per its record [search]): read the licence /
   terms tab of each record and the readme; note which series are monthly and their spans. If the
   terms allow our use, download the readme and the file list only (no bulk) into
   `<cache root>/manual-<date>/allen-unger/`; a lane decides whether any series is needed.
2. **The trend book's coverage** (Greyserman and Kaminski 2014): the chapter-1 preview on
   www.oreilly.com (`/library/view/trend-following-with/9781118890974/`; the search result shows
   the chapter, the full text sits behind a subscription login) or the publisher's Wiley "look
   inside" pages. Tier: not checked by this lane (no robots read); the text sits behind a login or
   a preview viewer that scripts cannot use, so it is a browser item, read-only, a few pages.
   Wanted: which markets and years before 1800 the book used. Settles whether #584's
   commodity-trend leg 1675-1799 is untouched (text only).
3. **Ellison and Scott (2020) UK government bond panel, monthly 1694-2017** (AEJ: Macroeconomics
   replication package): the repository is Tier 1 for agents; the owner may look by hand whether
   the bond-level prices are in the package and under which licence. Value: a second UK bond
   series for ranks 2-3 and for any `ts-carry` re-test; nothing here depends on it.

## For the lead

- A counting call: is #584's "commodity trend untouched 1675-1799" still right given the trend
  book (browser item 2)? It changes nothing now (the lane is parked) but affects any later card.
- The W41n ruling is applied (rank 2: 1921-1959 cut; 216 years, 0.89 / 0.84; from 1826 111 years,
  0.48 / 0.41).
- If a card is wanted, rank 1 (`drought-inflation`) first, step 1 only: fix W32's dose and sign on
  the card, then simulate R1's lower reading on the HadEWP dose (dose only, at least 100,000 null
  draws) before any outcome. Rank 2 second, only if the lead accepts the three-share 1721-1825
  index as the guard cell and a pre-1832 event rule is fixed first.

## Sources (search results; pages not read unless listed under Hosts)

- Schmelzing (2020), "Eight centuries of global real interest rates, R-G, and the 'suprasecular'
  decline, 1311-2018", BoE Staff Working Paper 845 (bankofengland.co.uk working-paper page).
- Allen-Unger Commodities Dataset: B2FIND catalogue records for DataverseNL doi:10.34894/IPVXMW
  and DANS doi:10.17026/dans-zsu-xavf.
- Golez and Koudijs (2018), "Four centuries of return predictability", JFE 127(2), 248-263.
- Met Office HadUKP pages: www.metoffice.gov.uk/hadobs/hadukp/data/download.html and
  www.metoffice.gov.uk/hadobs/hadukp/terms_and_conditions.html (read 2026-12-15; terms page dated
  2022-01-11).
- Greyserman and Kaminski (2014), *Trend Following with Managed Futures*, Wiley (summaries);
  Lemperiere et al. (2014), "Two centuries of trend following" (arXiv 1404.3274).
- "El Nino amplified food insecurity in early modern Europe" (preprint, EarthArXiv
  10.31223/x5gr1q; news reports of the Nature Food version, 2026-11); Esper et al. (2017),
  Climate Research 72(1), 39-52.
- Brown, Burdekin and Weidenmier (2006), consol volatility since 1729 (JFE; working-paper
  version); a UCSD working paper on consol prices and the 1830s suffrage crisis; Bogart on
  political instability after 1689.
- Nason and Smith on UK inflation since the 13th century; Ellison and Scott (2020), "Managing the
  UK national debt 1694-2017", AEJ: Macroeconomics 12(3).
- Petram (2011), thesis on the Amsterdam share market 1602-1700 (core.ac.uk copy, search only).
