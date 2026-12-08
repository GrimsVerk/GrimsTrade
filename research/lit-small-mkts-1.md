# lit-small-mkts-1: no published cross-sectional test on Lisbon shares was found (momentum, value or size, any year before 1988); index-level time-series momentum on Lisbon 1900-2020 is published, but on monthly averages of a weekly index; the Dutch, Swiss, French and Belgian markets before 1926 are already tested for momentum, size and beta

Lane `lit-small-mkts-1`, 2026-12-08 (UTC). Branch `lit-small-mkts-1` (from `main` e1ba0e5a).
A literature check only, before anyone cards `lisbon-mom-1900` (from `x1-structure-1`) or a
similar test on a small historical market. No card, no backtest, no gate, no tries row, no
statistic computed on any data, no data file read. Counts unchanged.

## In plain words

**Lisbon.** No paper was found that sorts Lisbon shares on past returns, dividend yield or size,
for any period before 1988. The only test that uses the 1900-2013 Lisbon data (Lobão and
Rosário 2023) works on the market index alone. It reports strong time-series momentum, but
it first turned the weekly index into monthly *averages*. Averaging a random walk alone makes
next-month returns look predictable (Working 1960), and the paper's best rule uses exactly that
1-month signal. So the result says little about trend on Lisbon. A stock-level test on the
CMVM files would be the first of its kind, as far as this search reaches. The authors' own 2017
book could not be read: its host does not resolve.

**Other small markets.** Before 1926 the ground is well covered:
- 12-1 momentum: the Dutch and Swiss markets 1900-1925 (with Paris, London, New York, Canada, Sydney,
  Berlin and Vienna; Braggion, Driessen and Moore 2025), Brussels 1873-1914 (Annaert and Mensah
  2014), St Petersburg 1865-1914 and London 1820-1930. Momentum is positive almost everywhere.
- Size, beta and long-term reversal: tested in the same 1900-1925 markets and, apart from
  reversal, in Brussels.

After 1926 and outside the US and UK, the search found almost nothing at stock level:
- No momentum, value or size test on Madrid or Bilbao. The one Madrid stock-level paper studies
  liquidity, and the 1900-1987 Madrid series are index-level.
- None on Milan or Genoa (no stock-level price base found), Stockholm 1912-1978, Helsinki
  1912-1969, Oslo or Copenhagen before 1940, Brussels between the wars, or the Dutch market after 1925.

**For `lisbon-mom-1900`:**
- The market is new. The era is only half new.
- 1901-1925 is a period in which momentum has been confirmed in eight or more markets. A
  positive result there adds little, and a null would be the news. The card should use
  data-value-1's 0.5 haircut there, not the 0.74 new-era one.
- 1926-1973 is the part with no stock-level evidence outside the US and UK.

## Method and access

Searched on 2026-12-08 with a web search tool and a web fetcher. robots.txt was read before the
first page request to every host that was fetched; copies are kept in the lead's scratch folder
(`lit-small-mkts-1-robots/`, not committed). No breach: every fetched host was checked first.

- **Fetched (robots allow):** ideas.repec.org, econpapers.repec.org, academic.oup.com (the
  Braggion-Driessen-Moore article page), repositorio-aberto.up.pt (the Lobão-Rosário PDF, CC
  BY-NC-ND 4.0; saved to the lead's scratch folder only, not committed, not deleted),
  ugspace.ug.edu.gh (record page only, no full text).
- **Disallow Claude agents in robots.txt (no agent access; a person may read by hand):**
  cepr.org (Braggion, Driessen and Moore, CEPR DP18850), repository.uantwerpen.be (the Antwerp
  SCOB papers on Brussels), link.springer.com (Cliometrica: Nyberg and Vaihekoski 2014, Fohlin
  and Reinhold 2010; the Swiss Journal of Economics and Statistics), run.unl.pt (Mata, Costa and
  Justino, Nova SBE WP 543), ceeol.com (a listing of Lobão and Rosário; read from the Porto
  repository instead).
- **Refused or unreachable (not retried):**
  - core.ac.uk: robots allow it, but the PDFs returned 403.
  - papers.ssrn.com, www.sciencedirect.com and www.cambridge.org: 403 already on robots.txt.
  - www.nber.org: no response.
  - ap1.sib.uc.pt: the Coimbra repository that hosts the 2017 book; its name does not resolve.
  - directory.doabooks.org: the connection dropped.
  - dataverse.harvard.edu: robots.txt came back as an empty 202 (a bot check), so it was not
    used.
- Content from those hosts is cited from abstracts on RePEc or from search-result snippets,
  marked "(snippet)". `[memory]` marks items cited from background knowledge, not checked
  today.

## The table

Window = years of the test. **New era for us?** applies data-value-1's sense ("no published
signal was fitted on these data"):
- "no": the market and years are used up for that signal.
- "replication": a test on other data of a published result.
- "yes": no published test was found.

### Portugal

| Paper | Data, window | Method | Result | New era for us? |
|---|---|---|---|---|
| Mata, Costa and Justino (2017), *The Lisbon Stock Exchange in the Twentieth Century*, Coimbra University Press, doi 10.14195/978-989-26-1303-1, open access (not read: host unreachable) | Lisbon bulletins, weekly 1900-1987, the data given to the CMVM (X1) | Index building (cap-weighted, gross dividends), equity premium, market history | Index and premium; per catalogue snippets, chapters on the exchange's history, share indices and the trading week. **No cross-sectional sort known (snippet-level only; a person should check the chapters)** | - |
| Mata, Costa and Justino (2009 WP 543; 2012 *Historical Social Research*) (snippet) | Lisbon daily quotes 1978-2009 | Index, equity premium (about 8%) | Market level | - |
| Lobão and Rosário (2023), "Time-Series Momentum in a Small European Stock Market: Evidence from a New Historical Financial Dataset", *Scientific Annals of Economics and Business* 70(3), 335-352, doi 10.47743/saeb-2023-0021 (read: Porto repository PDF) | Mata et al. (2017) index 1900-1974 and 1978-2013, then PSI Geral to 2020; "converted to a monthly basis" by the "average data value" method (quoted); risk-free from Mata et al.; Europe factors 1990-2020 as a proxy | Index-level TSMOM (Moskowitz, Ooi and Pedersen 2012), look-backs and holds of 1-48 months | Alpha t up to 9.93 (1-month look-back, 12-month hold); 12-1 TSMOM t 2.18. Mean monthly returns: TSMOM_12_1 0.93% (1900-1974: 0.83%), TSMOM_1_12 4.31% (3.72%). Sharpe 1.99 against 0.37 for buy-and-hold. **Caveat (ours):** averaging weekly levels into months induces positive first-order autocorrelation (Working 1960), so the 1-month look-back's strength is probably partly mechanical. Not a cross-sectional test. | Index trend on Lisbon: **no** (published, though weak). Stock-level: not touched. |
| Soares and Serra (2005); Lobão and Lopes (2014); Lobão and Azeredo (2018), as cited by Lobão and Rosário 2023 | Portuguese stocks 1988-2003 / 1988-2012 / 1988-2015 | Jegadeesh-Titman cross-sectional momentum (with value in 2018) | Weak (2005) to significant at 3-12-month holds (2014, 2018) | Modern era only: **no** for 1988+ |

### Belgium

| Paper | Data, window | Method | Result | New era for us? |
|---|---|---|---|---|
| Annaert and Mensah (2014), "Cross-sectional predictability of stock returns, evidence from the 19th century Brussels Stock Exchange (1873-1914)", *Explorations in Economic History* 52, 22-43 (abstract via EconPapers) | Brussels stocks 1873-1914 (SCOB database, Antwerp `[memory]`) | Portfolio sorts and Fama-MacBeth on beta, size, momentum, dividend yield, total risk | No link of returns to beta, size or total risk. Momentum "strongly present" in the whole set and in size sub-samples. Weak dividend-yield value effect. | Brussels 1873-1914: **no** for momentum, size, beta, DY. |
| Annaert and co-authors (2011-2012; authors and year `[memory]`), "Are blue chip stock market indices good proxies for all-shares market indices? The case of the Brussels Stock Exchange 1833-2005", *Financial History Review* (snippet) | Brussels 1833-2005 | Index building | Index | - |
| Buelens and Marysse (2009) (snippet) | 17 colonial firms in Brussels, 1919-1938 | Return to colonial FDI | Not a signal test | Interwar Brussels stock-level: **yes**, nothing found |

### Netherlands and Switzerland

| Paper | Data, window | Method | Result | New era for us? |
|---|---|---|---|---|
| Braggion, Driessen and Moore (2025), "The Cross-Section of Stock Returns Around the World in the Early Twentieth Century", *Review of Asset Pricing Studies* 15(1), 46-73; CEPR DP18850 (article page read, first half and part of the second) | Nine markets 1900-1925, nearly every stock, every four weeks: the Netherlands, Canada, London, New York, Paris, Sydney, Zurich (baseline); Berlin and Vienna apart. Sources: Dutch prices, "Nieuw Algemeen Effectenblad"; Zurich, bid/ask and dividends from the "Kursblatt der Zürcher Effektenbörse" (quoted). Replication data on Harvard Dataverse, doi 10.7910/DVN/7GODO2 (not accessed). | Value-weighted long-short quintile and decile sorts (terciles as a check): momentum, long-term reversal, size, beta, volatility, short-term reversal | Momentum alpha a month: Dutch market 1.12% (t 4.24), Zurich 0.17% (t 1.20); pooled seven markets 0.74% (t 6.59). Size alpha: Dutch market 1.23% (t 4.36), Zurich 0.40% (t 2.87). Beta sort: -0.63% (t -3.23), -0.69% (t -4.16), so low beta wins. Long-term reversal: -0.27% (t -1.01), -0.46% (t -2.07), so no reversal. Short-term reversal mixed. | Dutch, Swiss, French markets 1900-1925: **no** for momentum, size, BAB/low vol, LT reversal. |
| Golez and Koudijs (2018), "Four centuries of return predictability", *JFE* `[memory]` | Dutch, UK, US market level, 1629-2015 | Dividend-price ratio predicting market returns | Index-level predictability | Index-level only |
| Ammann and Steiner (year `[memory]`); Rey and Schmid (2007) (snippets) | Swiss stocks 1990-2005; 1994- blue chips | Factor premia, momentum | Momentum strong, size negative | Modern only |
| Nothing found | Dutch stock-level after 1925 or before 1900; Zurich or Geneva after 1925 | - | - | **yes** (gaps) |

### Spain and Italy

| Paper | Data, window | Method | Result | New era for us? |
|---|---|---|---|---|
| Moore (2010), "Financial market liquidity, returns and market growth: evidence from Bolsa and Börse, 1902-1925", *Financial History Review* 17(1), 73-98 (snippet) | Madrid Bolsa and a Börse (one listing says Zurich; not verified), 1902-1925 | Liquidity and cross-sectional returns | The liquidity level of securities "was an important determinant of cross-sectional returns" (snippet) | Madrid 1902-1925: liquidity only. Momentum, value, size: **yes** (none found). |
| Battilossi, Houpt and Artola Blanco (2025), "Spanish stock returns, growth and inflation 1900-2020" / H-IBEX, *Economic History Review* (snippet; data on openICPSR, not checked) | Madrid 1900-1987, monthly | Index building, long-run returns | Index-level | - |
| Houpt and Rojo Cagigal; Battilossi and Houpt, Bilbao 1891-1936 and 1916-1936 (snippets) | Bilbao exchange | Integration, risk, return and volume | No signal sort seen | Bilbao: **yes** (none found) |
| Nothing found | Milan, Genoa, Rome stock-level before 1950 (IMITA.db holds firm balance sheets 1900-1983, no prices) | - | - | **yes**, but no price base was found either |

### Nordics

| Paper | Data, window | Method | Result | New era for us? |
|---|---|---|---|---|
| Rydqvist and Guo (2021), "Performance and development of a thin stock market: the Stockholm Stock Exchange 1912-2017", *Financial History Review* 28(1), 26-44 (snippet) | Own daily prices 1912-1978 linked to Findata from 1979; official lists 1912-2007 at the Swedish House of Finance | Index building, thin-trading treatment | Value-weighted index robust to missing prices; break near 1979 | Stockholm stock-level signals: **yes** (none found) |
| Nyberg and Vaihekoski (2010-2014; *Cliometrica* 2014) (snippets) | Helsinki 1912-1970, own firm data (prices, dividends, capital, issues, splits) from newspapers | Value-weighted total-return index, equity premium (10.14% a year to 2009) | Index-level. data-hunt-check-1: only year-end indices are posted. | Helsinki stock-level: **yes** (none found; data not public) |
| Klovland (Norges Bank 2004); Nielsen and Risager (2001) (snippets) | Norway 1914-2003 index; Denmark 1922-1999 returns | Index building | Index-level | Oslo, Copenhagen stock-level pre-1940: **yes** (none found) |

### Other pre-war markets (context)

| Paper | Data, window | Method | Result | New era for us? |
|---|---|---|---|---|
| Goetzmann and Huang (2018), "Momentum in Imperial Russia", *JFE* 130(3) (via german-lit-1) | St Petersburg 1865-1914 | 12-1 momentum | About modern size | **no** |
| Chabot, Ghysels and Jagannathan (2008), NBER w14500 (snippet) | 1,808 London stocks 1866-1907 | Momentum | "Pervasive" in the Victorian age | **no** |
| Trigilia and Wang (2019), "Momentum, Echo and Predictability: Evidence from the London Stock Exchange (1820-1930)", SSRN 3373164 (cited by Lobão and Rosário; SSRN refused) | London 1820-1930 | Momentum, echo | Not read | **no** (London) |
| German papers (Braggion et al. Berlin 1900-1914; Fohlin and Reinhold 1904-1910; Bossaerts and Fohlin 1881-1913; Burhop and Gelman 1892-1913) | see [german-lit-1.md](german-lit-1.md) | | Berlin prewar momentum t 6.16; two small earlier studies null | Berlin 1900-1914: **no** |
| Geczy and Samonov (2016), "Two Centuries of Price-Return Momentum", *FAJ* 72(5) `[memory]`; Baltussen, Swinkels and van Vliet (2021) | US stocks 1801-1926; country indices 1800-2016 | 12-1 momentum, stocks and indices | Positive | US pre-1926 stock-level and index level: **no** |

## Which of our mechanisms are already tested on which historical markets

Our own tests (records) beside the published ones found above. "Stock-level" means sorts of
single shares. "Index-level" means country or market indices.

| Our mechanism | Our own tests | Published, small or pre-war markets | Still untested (as far as this search reaches) |
|---|---|---|---|
| Cross-sectional stock momentum (12-1; the stock leg of xs-century-1) | US stock-level 1927-2025 (xs-century-1, fails net of costs); country-index Momentum EQ 1800-2016 (bsv-bar-1, loses to trend); `german-mom-1871` parked NO-GO (german-audit-1) | London 1820-1930, St Petersburg 1865-1914, Brussels 1873-1914, Berlin 1900-1914, the Netherlands, Paris, Zurich, Canada, Sydney, NY 1900-1925, Vienna; Portugal 1988+ | **Lisbon 1900-1973** (all of it); Madrid, Bilbao, Italy, Stockholm, Helsinki, Oslo, Copenhagen before 1950s; Brussels 1919-1939; the Dutch and Swiss markets after 1925; Germany 1876-1899 (parked for data) |
| Value (HML; dividend yield) | US HML 1926- (xs-century-1); country-index Value EQ (bsv-bar-1, aqr-century-bar-1) | Brussels DY 1873-1914 (weak); Germany B/M 1881-1913 (reversed sign; Bossaerts and Fohlin) and 1904-1910 (negative); 1900-1925 DY pooled check (Braggion et al., robustness only, per german-lit-1) | Lisbon DY: possible only for 1928-1972 in the full list (dividends empty 1900-1926 outside the index sample, x1-structure-1). No book values. |
| Size | No size-premium strategy test in our records (the word in `annual-size-1` etc. means test size, not firm size) | the Dutch and Swiss markets 1900-1925 (small beats big, t 4.36, 2.87); Brussels 1873-1914 (none); Berlin prewar (negative) | Lisbon: shares outstanding mostly from 1926 only (x1-structure-1) |
| Betting against beta / low risk | BAB, country-index and multi-asset (bsv-bar-1: new mechanism, fails against trend); AQR defensive (aqr-century-bar-1) | the Dutch and Swiss markets and others 1900-1925 (low beta wins); Brussels 1873-1914 (flat beta) | Lisbon; the other small markets after 1925 |
| Long-term reversal | W64 country-index reversal on JST 1880-1977, which holds Portugal, Belgium, the Netherlands, Switzerland, Spain, Italy and the Nordics: fails; R64 on emerging markets: fails | 1900-1925 nine markets: no reversal | Stock-level reversal on any small market after 1925 |
| Trend / `tsmom12` (index) | JST annual 1871-1965, 15 countries incl. the small ones (insure-1870-1); UK 1709-1866 (insure-1709-1); London-quoted 1869-1926 (p1-stocks-1, p1-bonds-1); country indices 1800-2016 (bsv-bar-1) | Portugal 1900-2020 (Lobão and Rosário 2023, monthly averages); century trend studies `[memory]` | Weekly Lisbon index trend: new frequency only (x1-structure-1: near-zero marginal power) |

## What this means for our next tests

1. **`lisbon-mom-1900` stays the right sketch, with a sharper label.**
   - No stock-level test exists on these files, so the market is new.
   - Split the era in the card:
     - **1901-1925 is a replication era.** Eight or more markets show momentum then. Use the
       0.5 haircut there; there is no Braggion et al. Lisbon leg to replicate.
     - **1926-1973 is the new part.** No non-US, non-UK stock-level momentum test was found for
       it in a small market.
   - Suggestion for the lead: make 1926-1973 the primary window (48 years) and report 1901-1925
     beside it. It also has better share counts (capitalisation from about 1926), so a
     value-weighted sort like Braggion et al.'s is possible.
   - Power then drops below x1-structure-1's 74-year figure. By data-value-1's arithmetic,
     MDE80 scales with 1/sqrt(years): book IR about 0.63 at the mechanism bar for 48 years,
     against 0.51 for 74. That is a cleaner-negative test at best.
   - The pre-card audit (exits, stale prices, share-line map) still comes first and can kill it.
2. **Don't spend a test on:**
   - momentum, size, beta or long-term reversal in the Dutch, Swiss, French, UK, German or Austrian markets
     Vienna for 1900-1925;
   - momentum, size, beta or dividend yield in Brussels for 1873-1914;
   - momentum in St Petersburg or Victorian London.
   - A test there is at most a replication on other data. It does not count as new-era evidence
     and should not be carded as such.
3. **Don't cite Lobão and Rosário (2023) as trend evidence.** Its monthly series are averages
   of weekly levels, and its best rule is the 1-month look-back that averaging favours. A cheap
   check is possible on X1: point-sampled month-end against averaged monthly returns. It would
   need a card, as it computes a return statistic. It is low value: Portugal is already in
   insure-1870-1 at annual frequency.
4. **Value and size on Lisbon are weak add-ons.** Dividend yield is only possible for 1928-1972,
   and the Brussels prewar evidence was weak. Size needs share counts, which exist mostly from
   1926. If the momentum card goes ahead, these can be reported beside it, not gated.
5. **The open gaps are data, not ideas.** Stock-level momentum after 1925 is untested in:
   - Stockholm 1912-1978 (official lists at the Swedish House of Finance; robots.txt allows
     agents; format and terms not checked);
   - Helsinki 1912-1969 (the Nyberg-Vaihekoski firm data, not posted);
   - Madrid and Bilbao (only index-level data found);
   - Brussels 1919-1939 (SCOB, Antwerp host: agents disallowed).

   Each would be a new-era test of the same mechanism, pooled with Lisbon to raise N_eff. None is
   on disk. A data-hunt lane should check Stockholm first, as it is the only one with a known
   public archive.
6. **No new idea row.** Everything above is the same momentum mechanism on new data, or a check
   of a paper. The `lisbon-mom-1900` row in `ideas.md` gets this verdict added to its status.

## For a person (hosts closed to agents, or unreachable)

- The 2017 book (Coimbra repository, ap1.sib.uc.pt; open access): check its chapters for any
  sort of Lisbon shares by past return, dividend yield or size. This is the one remaining check
  that could change "no published cross-sectional test".
- cepr.org DP18850 (the working-paper version; its data section gives firm counts per market
  and the delisting treatment).
- repository.uantwerpen.be: SCOB papers (any interwar Brussels signal test; SCOB data access
  terms).
- link.springer.com: Nyberg and Vaihekoski (2014, *Cliometrica*), for whether their firm-level
  Helsinki data are available.
- run.unl.pt: Mata, Costa and Justino, Nova SBE WP 543.

## Reproduce

Searches and fetches are listed above, with each host's robots outcome. No code. The robots
copies and the one PDF read sit in the lead's scratch folder (`lit-small-mkts-1-robots/`,
`lit-small-mkts-1-pdf/`); nothing deleted, nothing committed.

Counts unchanged: 141 mechanisms, 112 gates, bar 0.10/141 = 0.00071 (gate-null.md on `main`
e1ba0e5a). No try logged.
