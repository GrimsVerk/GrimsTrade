# german-lit-1: 12-1 momentum on Berlin shares 1900-1914 is already published (from other data); 1876-1899 and the CFS database itself are untested for any trading signal; a 41-item audit checklist for the files once they land

Lane `german-lit-1`, 2026-12-08 (UTC). Branch `german-lit-1` (from `main` 579486be).
A literature check and an audit design only, for the sketch `german-mom-1871` in
`research/ideas.md` (from data-hunt-check-1). No card, no backtest, no gate, no tries row, no
number on returns of any data. The database's host was not contacted (CoS ruling 2026-12-08:
its robots.txt disallows AI crawlers, so the owner fetches the nine files by hand). Nothing was
downloaded into the data cache. Nothing was deleted.

## In plain words

Momentum (buy the shares that rose most over the past year, sell those that fell most) has
already been tested on Berlin shares before the First World War. A 2025 paper (Braggion,
Driessen and Moore) built its own Berlin price set from 1900 and reports a strong prewar
momentum profit, about 1.1% a month with a t-statistic of about 6. Two older, smaller studies
(1881-1913 and 1904-1910) found none. Momentum has also been found in the same era in
Brussels, St Petersburg and, in the 2025 paper, seven other markets. So the era as a whole is
not untouched for momentum, and the years 1900-1914 in Berlin are already used.

What nobody seems to have done: a 12-1 momentum test on German shares **before 1900**, and any
trading-signal test on the CFS six-exchange database itself (its builders used it for indices,
efficiency and IPO work). So a test on 1876-1899 would still be new. It is shorter (24 years),
so by data-value-1's arithmetic it can pass the mechanism bar only if the effect is near its
published size. The 1900-1914 part can serve as a replication of the 2025 paper on different
data, labelled as such.

Second part: a checklist (41 items, below) that a later lane runs on the files before any card:
counts only, no returns.

## Part 1: literature check

Searched on 2026-12-08 with a web search tool and a web fetcher. Robots.txt was read for the
hosts fetched, for some only after the first page request (OUP, EconStor, IDEAS/RePEc, the Cambridge economic-history site (404, no file),
the SAFE data-center site (404), De Gruyter); none of these names Claude agents. **Breach, reported:** one
Caltech repository record page (Bossaerts and Fohlin, below) was fetched once before its
robots.txt was read; that file gives ClaudeBot, Claude-Web and anthropic-ai `Disallow: /`. No
further request went to that host, and its PDF was not fetched; the abstract is cited from the
one page already read. SSRN (403), SpringerLink (login redirect), Semantic Scholar (403) and De
Gruyter's article pages (405) refused; their content is cited from other pages or search-result
snippets, marked as such. GESIS's data pages need a login or sit behind a bot check: not used.
PDFs read were saved to the lead's scratch folder only (not committed).

### Papers found, by what they test

| Paper | Data | Sample | Signals | Result (quoted where marked) |
|---|---|---|---|---|
| Braggion, Driessen and Moore (2025), "The Cross-Section of Stock Returns Around the World in the Early Twentieth Century", *Review of Asset Pricing Studies* 15(1), 46-73 ([OUP](https://academic.oup.com/raps/article/15/1/46/7879348)) | Own hand-collected prices: "Berlin prices come from Amtliches Kursblatt der Berliner Fondsböerse and Norddeutsche Allgemeine Zeitung"; dividends and capital from "Saling's Börsen-Papiere (Berliner Börse)" (quoted). The CFS database is not named. | Nine markets 1900-1925, every fourth Friday; Berlin (and Vienna) in a separate section because of the war closure and hyperinflation; prewar sub-sample to July 1914. | 12-1 momentum, 60-1 long-term reversal, size, beta (BAB), volatility, short-term reversal; dividend-yield sorts as a pooled robustness check. | Berlin momentum prewar alpha 1.11% a month (t 6.16), full sample 0.66% (t 1.47); long-term reversal prewar -0.70% (t -3.95), i.e. no reversal: "In neither market do we find evidence of long-term reversal" (quoted); size prewar -0.27% (t -2.12); beta prewar -0.69% (t -4.78). Pooled seven markets: momentum alpha 0.74% a month (t 6.59). Berlin firm count not given in the pages read. |
| Fohlin and Reinhold (2010), "Common stock returns in the pre-WWI Berlin Stock Exchange", *Cliometrica* 4(1), 75-96 ([IDEAS](https://ideas.repec.org/a/afc/cliome/v4y2010i1p75-96.html)) | "monthly stock prices for a random sample of German firms" (abstract, paraphrased by the fetcher); source of prices not stated in the abstract. | 1904-1910 | Three-factor model (beta, size, book-to-market), E/P, momentum portfolio. | Returns rise with beta, book-to-market enters negatively, size and E/P weakly positive; a momentum portfolio "earns returns not different from zero, on average" (quoted in a search-result snippet of the abstract). |
| Bossaerts and Fohlin (2000), "Has the Cross-Section of Average Returns Always Been the Same? Evidence from Germany, 1881-1913", Caltech SSWP 1084 ([Caltech record](https://authors.library.caltech.edu/records/dn4fv-8ve95); also SSRN 259282, refused) | Annual returns of German common stock; per a search-result snippet, about 50 firms and a survivor-biased sample. | 1881-1913, annual | Beta, size, book-to-market, residual momentum. | "Market beta is hardly important, and its explanatory power is swamped by size and the ratio of book value to market value"; the size effect "appears to be caused by selection bias in the sample"; "the book-to-market effect is opposite that of the recent U.S. experience"; a momentum portfolio on the three-characteristic model's error "does not generate significant returns" (quoted from the abstract). Not 12-1 raw momentum. |
| Burhop and Gelman (2010), "Transaction costs, liquidity and expected returns at the Berlin Stock Exchange, 1892-1913", MPI Collective Goods preprint 2010/20 ([EconStor](https://www.econstor.eu/bitstream/10419/38855/1/627563600.pdf); SSRN 1617202) | Daily prices of "a sample of 27 continuously traded corporations" from Gelman and Burhop (2008) (quoted). Not the CFS database. | 1892-1913; Fama-MacBeth on monthly total returns, 26 stocks | Transaction costs, size, beta and a "momentum" that is the "first-order autocorrelation coefficient of daily price percentage changes" (quoted). | "the CAPM does not hold for the period 1892-1913, whereas the size and momentum effects are present" (quoted). Their momentum is not 12-1 momentum; their sample is survivors by construction ("continuously traded"). |
| Gelman and Burhop (2008), "Taxation, regulation and the information efficiency of the Berlin stock exchange, 1892-1913", *European Review of Economic History* 12, 39-66 ([IDEAS](https://ideas.repec.org/a/cup/ereveh/v12y2008i01p39-66_00.html)) | Own daily index. | 1892-1913 | Weak-form efficiency (index autocorrelation). | Cited by Burhop and Gelman (2010) as showing "the weak information efficiency of the Berlin Stock Exchange" (quoted). Not a cross-sectional signal. |
| Weigt (2005), *Der deutsche Kapitalmarkt vor dem Ersten Weltkrieg: Gründerboom, Gründerkrise und Effizienz des deutschen Aktienmarktes bis 1914*, CFS monograph series 21 (book; not read) | The CFS database (Weigt is one of its builders). | 1871-1914 | Per Burhop and Gelman (2010): cross-exchange price differences, transaction costs, and a risk-return (CAPM-type) test: "Weigt (2005: 224) demonstrates that stock prices reflected the risk and return characteristics of the shares quite well" (quoted). Per Burhop, Chambers and Cheffins (2016): IPO performance of "288 IPOs carried out between 1882 and 1913" (quoted). | No momentum, value or dividend-yield sort reported in the citing papers. Its IPO sample "only includes firms which survived to 1913, suffers from considerable survivor bias" (Burhop, Chambers and Cheffins 2016, footnote 16, quoted). |
| Eube (1998), *Der Aktienmarkt in Deutschland vor dem Ersten Weltkrieg: eine Indexanalyse* (book; not read) | The CFS database. | 1871/1876-1914 | Price and performance indices. | Index work; cited for dividends being "around one-third of the overall return prior to 1913" (Burhop, Chambers and Cheffins 2016, quoted). |
| Burhop, Chambers and Cheffins (2016), "The rise and fall of the German stock market, 1870-1938", Cambridge Working Papers in Economic and Social History 25 ([PDF](https://www.econsoc.hist.cam.ac.uk/docs/CWPESH_number_25_Sept_2016.pdf)); a later version is ECGI WP "Law, Politics and the Rise and Fall of German Stock Market Development, 1870-1938" | Own Berlin IPO database; market return from the Eube-Weigt index. | IPOs 1870-1938 | IPO survival and long-run abnormal returns (no trading signal). | Key audit benchmark: of 251 Berlin IPOs in 1870-83, 101 failed within five years (survival 60%); "In 1872, the year in which the most IPOs occurred (168) fully half of companies going public failed within five years"; survival 91% for 1884-96 and 99% for 1897-1914; "only twelve of the 155 failed firms disappeared due to merger or acquisition" and "Mergers and acquisitions were unimportant in Germany before the late 1890s" (all quoted). "Stock market total return estimates incorporating dividend payments are only available for the period January 1871 to July 1914 (Eube, 1998; Weigt, 2005)" (quoted). |
| Burhop and Selgert (2025/2026), "Dividend policy: An empirical analysis for imperial Germany", *German Economic Review* 27 ([EconStor](https://www.econstor.eu/bitstream/10419/339549/1/1967416125.pdf)) | 91 firms from older balance-sheet sets plus Saling. Not the CFS database. | 1871-1913 | Dividend policy (Lintner model); no return test. | "In the German Empire, corporations almost always paid a dividend to their shareholders" (quoted). Relevant to the dividend checks below. |
| Lehmann-Hasemeyer and Opitz (2024), "Data Sources on the 19th and Early 20th Century German Capital Market: Challenges and Opportunities", *German Economic Review* 25(4), 371-391 ([IDEAS](https://ideas.repec.org/a/bpj/germec/v25y2024i4p371-391n1005.html)) | Survey of sources. | - | None. | Full text refused (405). Per a search-result snippet: the Eube-Weigt index covers "Frankfurt, Hamburg, Leipzig, Munich und Cologne" as well as Berlin, and "Their index also did not account for Stückzinsen" (snippet text, not verified on the page). Its reference list (IDEAS) holds IPO, political-event and geography papers, no momentum paper. |
| Buchner and Jopp (2019), "Full steam ahead: Insider knowledge, stock trading and the nationalization of the railways in Prussia around 1879", EHES WP 151 ([IDEAS](https://ideas.repec.org/p/hes/wpaper/0151.html); not opened: host unreachable, robots unread) | Daily Berlin prices of seven Prussian railways 1875-1884. | 1875-1884 | Event study, insider trading. | Relevant only to the audit: Prussia nationalised most private railways from late 1879 to 1884, a large exit class in the 1870s-1880s market. |

Same-era momentum elsewhere (context, not this database): Annaert and Mensah (2014),
"Cross-sectional predictability of stock returns, evidence from the 19th century Brussels Stock
Exchange (1873-1914)", *Explorations in Economic History* 52, 22-43
([EconPapers](https://econpapers.repec.org/RePEc:eee:exehis:v:52:y:2014:i:c:p:22-43)):
momentum "pronounced" in the full sample and size sub-samples, a weak dividend-yield value
effect, no beta or size effect (per search-result snippets). Goetzmann and Huang (2018),
"Momentum in Imperial Russia", *Journal of Financial Economics* 130(3), 579-591
([NBER w21700](https://www.nber.org/papers/w21700)): momentum of about modern size in St
Petersburg 1865-1914 (per the abstract as summarised in a search result). Multi-century US and
index-level momentum and trend studies also exist (Geczy and Samonov; Baltussen, Swinkels and
van Vliet; Hurst, Ooi and Pedersen) `[memory]`; their German legs are index-level, not stock-level.

Also searched, nothing found: a published 12-1 momentum, long-term reversal, value, trend or
dividend-yield sort on German shares before 1900; any asset-pricing paper naming the
"Historische Geld- und Kapitalmarktdatenbank" or the Eube-Weigt firm-level data as its source.
A search cannot prove absence: German-language theses and the two CFS books (Eube 1998, Weigt
2005) were not read, and Weigt's book may hold sorts the citing papers do not mention.

### Verdict: (b), partly done, with a clear untested part

- **12-1 momentum on Berlin 1900-1914 is done** (Braggion, Driessen and Moore 2025, strongly
  positive prewar). On the CFS data that window is a **replication on different data** (other
  source, six exchanges, month-end), not out-of-sample evidence. Rough literature arithmetic:
  t 6.16 over about 14.5 prewar years is an annual alpha IR of about 1.6 (derived here from the
  published t, not a statistic of any data we hold).
- **12-1 momentum on German shares 1876-1899 is untested** as far as this search reaches. The
  only touch is Bossaerts and Fohlin (2000): annual data, about 50 survivor-biased firms, a
  residual-momentum variant, null. That does not use up the window.
- **Untested on any German data before 1900, and on the CFS database at all:** 12-1 momentum,
  60-1 long-term reversal, dividend yield (the database has dividends and capital; it has no
  book values, so no book-to-market), size on six exchanges, and an index-level trend rule on
  the Eube-Weigt index before 1900 (index-level trend studies probably include Germany from
  other sources `[memory]`; check before any trend card).
- **The era is not untouched for momentum as a class.** Brussels 1873-1914, St Petersburg
  1865-1914 and nine markets 1900-1925 all show it. So a positive 1876-1899 German result
  would be one more confirmation in a known era, not a first sighting; a null would be the news.
  The card must say this, and data-value-1's "new-era haircut" (0.74 x published) is too kind
  for this era; its plausible top (0.5 x published) fits better.

Power, by data-value-1's formulas (t = IR sqrt(Y) / 1.08; mechanism bar z 3.19, pick bar 4.73;
arithmetic only): MDE80 for 24 years (1876-1899) is IR 0.89 at the mechanism bar and 1.23 at
the pick bar. Chance to pass the mechanism bar: 1% at IR 0.20, 7% at 0.37, 18% at 0.50 (for
28 years from 1872: 1%, 8%, 23%; for the full 43.5 years: 2%, 18%, 45%). The 1900-1914 Berlin
estimate above is far larger than these IRs, but published effects shrink, so the card should
not plan on it.

Proposal for the later card (not adopted; the lead decides): primary window from the first
month that passes audit item B4 (expected 1876 or later) to 1899-12, pre-registered as the
out-of-sample test; 1900-01 to 1914-06 reported separately as a replication of Braggion,
Driessen and Moore (2025), not pooled into the primary test statistic. If the lead wants one
statistic over 1871-1914, the card must say that 1900-1914 is a used window.

## Part 2: coverage and terminal-outcome audit (checklist for a later lane)

Runs once the owner's nine files are on disk, before any card. **Counts and data properties
only: no returns of any portfolio, no signal-sorted statistic.** Raw rows are never printed
into an agent's context or committed (owner data rules); the code prints counts, shares and
lists of firm ids. The output is a record `research/<lane>.md` with the tables named below.
Every threshold is fixed here, before the files are seen; a change needs a dated note saying why.

### A. Intake and documentation (5)

- [ ] A1. Files: nine (six exchange workbooks, notes PDF "Anmerkungen", two description files,
  per data-hunt-check-1) in the owner's manual-download folder under `<cache_root>`. Write
  `manifest.jsonl` (name, bytes, sha256); compare sizes with data-hunt-check-1 (Berlin 2.8 MB,
  Frankfurt 1.0 MB, the other four 0.5-0.65 MB, notes 1.5 MB). Never delete or move them.
- [ ] A2. Licence: record the licence text shipped with the files (CC BY-SA 4.0 per the
  repository page). Cite "Historische Geld- und Kapitalmarktdatenbank, Center for Financial
  Studies (compiled by Eube and Weigt)". No derived firm-level table is committed (owner rule 2;
  ShareAlike would also bind it).
- [ ] A3. From the description files, write down before parsing: price unit (percent of par or
  Mark per share), which quote is the month-end value (last trade, settlement price, bid or
  ask), quote-type flags (traded / bid "G" / ask "B" / nominal, if present), missing-value codes,
  the dividend unit and the year it refers to (fiscal or payment year), the capital unit.
- [ ] A4. Stückzinsen: find whether share quotes are flat or exclude accrued dividend interest
  that the buyer paid, per exchange and period (the 2024 survey snippet says the Eube-Weigt
  index ignored it). Record the rule and its source page; it decides the return formula in F2.
- [ ] A5. Parse all six workbooks (13 industry tabs each). Report series counts per exchange
  and tab, firm-months with a price, and total data points against the repository's "about
  700,000"; report the firm count against data-hunt-check-1's unverified 1,459.

### B. Universe and coverage (6)

- [ ] B1. Per exchange and month: firms with a valid month-end price. Per year: first quotes
  (entries) and last quotes before 1914-06 (endings).
- [ ] B2. 1871-1875: the GESIS record calls these years very incomplete (search snippet). Report
  firms per month in 1871-1875 separately; no extrapolation.
- [ ] B3. Entries: a firm enters the eligible universe only after 13 consecutive valid
  month-ends (12-1 signal plus the holding month); its first quoted month never counts as a
  return. Count entries per year and compare with the Berlin IPO counts of Burhop, Chambers and
  Cheffins (2016, Table 4: 251 in 1870-83, 161 in 1884-96, 407 in 1897-1914).
- [ ] B4. Window start: the primary window starts in the first month from which, for every
  month to 1899-12, at least 100 deduplicated firms are eligible (B3, D2, E2). Report that
  month. If none, the test is not run.
- [ ] B5. Survivor-bias benchmark (decisive): of Berlin firms first quoted in 1872, the share
  whose series ends (any exit class except name change or move to another exchange) within
  five years. Burhop, Chambers and Cheffins (2016) find "fully half" failed within five years.
  If the database share is below 25%, the database is treated as survivor-biased for the
  1870s: the primary window then starts at 1884-01 (their survival is 91% or more from then on)
  and the record says so. Repeat for the 1870-83 cohort (benchmark 101 of 251 failed, 40%;
  threshold 20%).
- [ ] B6. Weigt's own IPO sample was survivors only (footnote 16 of the 2016 paper). Check for
  the same in the database: count firms quoted at any time before 1900 whose series runs to
  1914-06, against all firms quoted before 1900. Report; no threshold (B5 decides).

### C. Exits and terminal outcomes (8)

- [ ] C1. List every deduplicated firm whose last valid price is before 1914-06. For each,
  search the notes PDF and record one class: (1) name change or conversion: the series
  continues (chain to the successor series); (2) merger into a firm in the database, with terms;
  (3) merger or takeover without terms, or into an unlisted firm; (4) voluntary liquidation;
  (5) bankruptcy ("Konkurs"); (6) nationalisation (Prussian railways 1879-1884 and any other
  state purchase), with terms if given; (7) moved: still quoted on another of the six exchanges
  (not a firm exit; D2 handles it); (8) capital reorganisation ("Sanierung", "Zusammenlegung")
  with the series continuing after a break; (9) no note found.
- [ ] C2. Report exit counts by class, exchange and year; the 1879-1884 railway exits apart.
- [ ] C3. Terminal values, fixed now. Class 1 and 8: no exit (adjust per G1). Class 2 and 6
  with terms: value of what holders received (acquirer shares at the next month-end price, state
  bonds at their quoted price, or cash), at the month of the last quote. Class 3: last price
  (0%), sensitivity -30%. Class 4: last price, sensitivity -30%. Class 5: -100%, sensitivity
  -50%. Class 9: base -30% (roughly Shumway's 1997 performance-delisting mean for US stocks
  `[memory]`), range 0% to -100%.
- [ ] C4. A terminal value is booked in the month after the last valid price; a firm with
  no price for more than 3 months and no note is class 9 from its last price.
- [ ] C5. Share of class 9 among all exits, per decade. If over 25%, the card must report the
  0% and -100% bounds as co-headlines, not only the base case. If over 50%, the database cannot
  carry a momentum card (losers are the likely vanishers) and the lane recommends parking it.
- [ ] C6. Mergers before the late 1890s should be rare (2016 paper: 12 of 155 failed Berlin
  IPOs). If class 2 plus 3 is over 30% of pre-1897 exits, re-read the notes: class 9 or 5 cases
  may have been misread.
- [ ] C7. The 1873 crash ("Gründerkrise"): report exits by class for 1873-1879 apart; they
  dominate early exits and the B5 benchmark.
- [ ] C8. Spot check: 20 random exits re-classified blind by a second pass (another agent or
  the reviewer) from the notes; report agreement. Below 80%, the classification rules are
  rewritten and C1 is redone before any card.

### D. Cross-listed duplicates (5)

- [ ] D1. Match firms across the six exchanges. Keys: normalised name (drop legal-form words
  "Actien-Gesellschaft", "AG", "A.-G.", "Gesellschaft"; fold umlauts and old spellings such as
  C/K and "Cöln"/"Köln"), industry tab, share capital (the same firm has the same capital on
  every exchange), dividend history (identical). Same firm if the names match after
  normalising and capital agrees in at least 90% of overlapping years, or dividends agree in
  all overlapping years. Fuzzy name matches go to a review list.
- [ ] D2. One quote per firm: a fixed home exchange for the firm's whole life, Berlin if it was
  quoted in Berlin in at least half of its listed months (Berlin was the dominant exchange),
  else the exchange with the most valid month-ends. Never mix exchanges inside one return or
  one signal window. Sensitivity (named now, run with the card): the exchange of the firm's seat.
- [ ] D3. Fill: if the home exchange lacks a month-end price but another exchange has one, the
  month counts as missing (no switch-filling) in the primary; a filled variant is a sensitivity.
- [ ] D4. Consistency: for firm-months quoted on two exchanges, report the distribution of the
  absolute log price ratio. Pairs above 5% in more than a quarter of their months are checked
  for a wrong match or a different share line.
- [ ] D5. Share lines: the database holds ordinary shares; flag names with "Prioritäts",
  "Vorzugs", "Genuss" or "junge Aktien" and exclude preference, profit-share and not-yet-merged
  new-share lines from the universe. Report counts.

### E. Stale prices (4)

- [ ] E1. Stale = month-end price exactly equal to the previous month-end on the same exchange.
  Report the share of stale firm-months per exchange and year, by market-cap tercile (counts,
  no returns), and the run-length distribution.
- [ ] E2. Eligibility: a firm-month is excluded from formation and holding if the price is part
  of a run of 3 or more equal month-ends, or if the price is a bid- or ask-only quote (where A3
  finds flags). A firm-year with more than half of its month-ends stale is excluded.
- [ ] E3. Report how many firms and firm-months E2 removes, per year, and whether removal is
  concentrated in small firms or the non-Berlin exchanges.
- [ ] E4. If, after E2, more than 20% of eligible firm-months in the primary window are still
  equal to the previous month, the card must use a stricter rule (2 equal month-ends) as its
  primary and say so.

### F. Dividends (5)

- [ ] F1. Units: dividend in percent of par (expected) or Mark; make it match the price unit.
  Flag dividends above 50% of par, dividends with no price that year, and firms with dividends
  missing in years they were quoted. "Almost always paid" (Burhop and Selgert): a zero
  dividend is a value, a blank is missing.
- [ ] F2. Return formula, fixed on the card from A4: flat quotes: R = (P_t + D_t) / P_{t-1} - 1
  in the payment month; quotes ex accrued interest: the card writes the accrual formula from
  the documentation. A price-only return is a named sensitivity.
- [ ] F3. Payment month: the database gives annual dividends without dates. Fix a convention
  from the description files or the notes (for example, the month after the usual general
  meeting), not from price behaviour. If no source gives it: month 5 after the fiscal year end,
  sensitivity months 3 and 7. Never chosen by looking at returns.
- [ ] F4. Fiscal years: count firms with a non-calendar fiscal year where the files show it
  (sugar, brewing and mining often differ); apply F3 relative to each firm's year end where known.
- [ ] F5. Report dividend coverage: share of eligible firm-years with a recorded dividend, per
  exchange and decade.

### G. Capital changes and price breaks (3)

- [ ] G1. From the notes: capital increases at par or above, reductions, share consolidations
  ("Zusammenlegung"). Where par per share or quote basis changes, adjust the series so a return
  across the change is economic. Record each adjustment.
- [ ] G2. Unexplained jumps: list firm-months with an absolute monthly log price change above
  0.7 (about +100% or -50%); match each to a note. Unmatched jumps are checked for unit or
  transcription errors; if still unexplained, the firm-month is set to missing (not winsorised).
  Report counts.
- [ ] G3. Market cap = price (in percent of par) x capital, for size terciles in reporting and
  for the value-weight sensitivity; report its coverage.

### H. War stop and calendar (3)

- [ ] H1. Last formation month 1914-05, last holding month 1914-06 (returns end at the 1914-06
  month-end). July 1914 is dropped: the exchanges closed at the end of July 1914. Series ending
  in 1914-07 are not exits.
- [ ] H2. Report quote counts in 1914-06 and 1914-07 per exchange (a check that June is normal).
- [ ] H3. Month-end dates: confirm one date per month across exchanges (the month-end
  settlement date where documented); flag months with a mid-month value.

### I. Survivorship summary and sensitivity range (2)

- [ ] I1. One table: exits by class (C1) x decade x exchange, with the class-9 share, the
  B5 benchmark result, and the share of firms that vanish with no outcome.
- [ ] I2. The card's delisting sensitivity is fixed from C3: base (C3 values), optimistic (all
  class 3, 4 and 9 at 0%, class 5 at -50%), pessimistic (classes 3, 4 at -30%, 5 and 9 at
  -100%). The card reports all three for the headline book. No other value may be picked later.

## Go / no-go for a card (built from the items above, not extra items)

The later lane recommends a card only if all hold: B4 gives a start month (100 eligible firms);
B5 passes or the window moves to 1884; C5's class-9 share is 50% or less; C8 agreement is 80%
or more; A3 and A4 settle the price unit and the Stückzinsen rule. Otherwise it records why and
parks `german-mom-1871`.

## Rules followed

- No request to the database's host; no file of it on this machine. No `claude -p`, no sudo,
  no GPU. One CPU process at a time.
- Robots.txt read for the fetched hosts; one breach on the Caltech repository (one page,
  before reading its robots file, which disallows Claude agents), reported above.
- Nothing downloaded into the data cache; three paper PDFs were extracted to text in the lead's
  scratch folder. Nothing committed but this record and the two status lines.

## Follow-ups

- DEEPER: when the files land, run this checklist (one lane), then the card with the window
  split proposed above, or park the sketch per the go/no-go.
- DEEPER (cheap, before the card): read the description files' and notes' own wording on price
  basis and Stückzinsen (A3, A4) by hand; the survey by Lehmann-Hasemeyer and Opitz (2024) and
  Weigt (2005) through a library route, to close the "search cannot prove absence" gap.
- WIDER: dividend-yield and 60-1 reversal sorts on the same data are untested before 1900, but
  each is one more test toward N; only after the momentum card's result, and only if the lead
  wants them.
