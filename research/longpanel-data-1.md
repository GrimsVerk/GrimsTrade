# longpanel-data-1: two long open-data leads, step 1 (hosts, licences, coverage, planning)

Lane `longpanel-data-1`, 2026-12-09 (UTC), PR #573. Step 1 only: no card, no gate, no return
statistic, no file of either lead read (none could be fetched by an agent). Names, hosts, URLs and
licence quotes are in the private lane file (`<private_dir>/longpanel-data-1.md`); this record
uses plain-words labels and the ids PROPOSED to the CoS (P20-P22, not yet in the registry).

## The answer in plain words

- **Both leads have a data deposit, and two of the three deposits carry a public-domain (CC0)
  dedication in their registry metadata.** But every route to the files is closed to agents:
  the deposits for P20 and P22 sit on a university data repository that answers scripts with a
  bot check (Tier 2), and P21's copies sit on a Tier 2 author host and a Tier 1 repository. So
  nothing was fetched; three CoS browser items follow (below). Until the CoS has read the hosts'
  own terms pages, all three stay private (licence not confirmed on the host).
- **The sovereign-bond panel (P20) is less independent of P1 than hoped.** By its paper's own
  source list, its 1869-1929 London prices come mostly from the same source as P1. Its
  modern prices (from 1989) are a licensed index vendor's bond-level data, which a public-domain label on
  the deposit may not cover. The independent parts are London 1815-1868, London 1930-1980 (two
  newspapers, incomplete coverage) and New York from 1905, mostly 1927-1978 outside P1's years.
- **The commodity leads (P21, P22) are annual.** That suits only multi-year slumps, and annual
  real spot prices are not an investable return. No open monthly commodity price source before
  1960 turned up in this lane.

## Leads and hosts

| Proposed id | Plain-words label | Deposit licence (registry metadata) | Route for files | Status |
|---|---|---|---|---|
| P20 | long external sovereign-bond price panel from 1815 to the 2010s (about 90 borrowers, London and New York, monthly) | CC0 1.0 and "open access" | university data repository: bot check on every script request, generic `Disallow: /` (Tier 2) | private; CoS browser item 1 |
| P21 | long-run annual real commodity prices from 1850 (a few dozen commodities, updated to recent years) | none in the repository record; the author's own page reportedly offers the data free to all, with a citation request (seen only as a search-engine snippet) | author host: bot check (Tier 2); repository copy: Tier 1; the author's old university page is gone (404) | private (licence silence on the host); CoS browser item 3 |
| P22 | four-century annual real commodity prices (about two dozen commodities) | CC0 1.0 and "open access" | same repository as P20 (Tier 2) | private; CoS browser item 2 |

How this was established (2026-12-09, plain curl, a generic user agent with no contact address):
robots.txt read on 10 hosts (copies kept; two hosts served a bot-check page instead of a
robots file, which is itself the Tier 2 sign, and two have none). The registry metadata of
four DOIs and three title searches came from a metadata API with no robots file whose metadata
is CC0. Two open hosts each supplied one paper PDF or item page: the bond paper's working-paper
PDF and the paper's item page at an international organisation's repository, whose "link to data
set" field is empty. One request to a third open host timed out and was not retried. No Tier 1
host was touched. The one Tier 2 host that got a request beyond robots served a bot-check page
and was then left alone. The terms of the five hosts that got a request beyond robots were
checked after those requests, not before (a slip in order): the three open hosts' terms (paper
PDF host, the organisation's repository, the old university page's host) were read and do not
forbid automated access or our reading; the bot-check catalog host's and the timed-out host's
terms were not read, and neither host was touched again. 28 requests in all, 4.51 MB, sha256
manifest under the cache root (`longpanel-data-1/2026-12-09/MANIFEST.sha256`, 28 files), nothing
committed.

## Structure and coverage (from the papers' own text, not from the files)

**P20 (sovereign bonds).** It holds foreign-currency (sterling and dollar) bonds of central
governments, and the prices are end-of-month quotes. Colonial, sub-national, local-currency and
guaranteed bonds are excluded. Default and haircut data cover a few hundred restructurings;
most defaulters have price series. Coverage by era, rounded from the paper's own table:

| Era | Countries | Bond-month prices | Currency | Source class |
|---|---|---|---|---|
| 1815-1869 | about 30 | about 10 thousand | sterling | London periodicals |
| 1870-1913 | dozens | tens of thousands | sterling (a few dollar) | London, mostly the P1 source |
| 1914-1945 | about 50 | tens of thousands | sterling and dollar | London (P1 source to 1929, then two newspapers) and New York |
| 1946-1980 | dozens | tens of thousands | mostly dollar | London newspapers and New York |
| 1989-2010s | dozens | tens of thousands | dollar | a licensed index vendor's bond-level data |

There is a gap from 1981 to 1989 (the bank-loan era). After 1939, bonds of enemy states were
barred from trading in London and New York, so their falls are not seen.

Overlap with P1's span (P1 sovereign pool 1870-1926, p1-bonds-1): the 1870-1929 London part is
the same source, so it is a re-measurement, not an independent sample. Outside P1's years there
are 1815-1868 (about 54 years, about 30 countries) and 1930-1980 (about 51 years, dozens of
countries, two markets).

**P21 (commodities, author's update).** Annual real prices of a few dozen commodities from 1850
to recent years, plus price indices from 1900 (repository description; the per-commodity start years are not
known until the file is read).

**P22 (commodities, four centuries).** Annual real prices of about two dozen commodities from
the 17th century to the 2000s. The start years per commodity are not known. The deposit is
small (plain-text files).

## Planning arithmetic (no data read; every cluster count below is ASSUMED, not counted)

**(a) An independent test of p1-bonds-1's credit-slide timing outside P1's years (on P20).**

- P1's yardstick (p1-bonds-1, primary): 13 linked clusters and 41 falls on 10,795 country-months
  over 57 years. That is 0.23 clusters a year and 3.8 falls per 1,000 country-months.
- The 1815-1868 window (54 years) holds about ten thousand bond-months across about 30 countries. That is too thin
  for p1-bonds-1's 3-priced-loans index rule. A card would have to use its check-4 rule (one
  priced loan or more). Assumed country-months: 4,000-8,000, which at P1's rate means 15-30
  falls. At P1's yearly rate the window would have about 12 clusters. Assumed: 6-12, because
  fewer simultaneous borrowers link fewer falls.
- The 1930-1980 window (51 years): bond-months are in the tens of thousands for 1946-1980, plus an
  unknown share of 1914-1945's (fewer than 200 traded bonds after 1939). Assumed country-months:
  15,000-25,000. P1's yearly rate gives about 12 clusters, but single linkage would likely merge
  the 1931-33 default wave into one cluster, and the war years are unobserved for enemy
  borrowers. Assumed: 4-10 clusters. This window holds sterling and dollar bonds, so the card
  needs a currency rule.
- What a cluster count buys (one-sided sign test across clusters, as p1-bonds-1 reported):

  | Clusters | p if all positive | p if all but one positive |
  |---:|---:|---:|
  | 5 | 0.031 | 0.19 |
  | 6 | 0.016 | 0.11 |
  | 8 | 0.0039 | 0.035 |
  | 10 | 0.0010 | 0.011 |
  | 12 | 0.0002 | 0.0032 |

  Fewer than 5 clusters is p1-bonds-1's "too few falls". Each window alone sits near that line at
  the low end of its assumed range. Both windows together (assumed 10-22 clusters) would carry
  the card's checks.
- The modern part (from 1989) is not counted. Its vendor data is not open unless the deposit's readme
  shows otherwise.

**(b) Commodity crash insurance before 1960 (on P21 or P22).**

- Units: P21 has at most about 40 commodities x 110 years (1850-1959), under 5,000
  commodity-years. Fewer are likely, since not all series start in 1850. P22 has about two dozen
  commodities over about three centuries before 1960.
- The data are annual. A 12-month trend rule becomes a one-observation sign rule, so only falls
  spanning two or more annual observations can be avoided at all. A within-year crash (1920-21,
  1929-30 at their monthly speed) shows up as one annual drop that no rule can step out of.
- Breadth: commodity prices share the deflator and the world cycle. At an assumed mean
  correlation of 0.3, 40 series are worth about 3.2 independent units (2.0 at 0.5). The cluster
  count, not the number of series, limits the test.
- Assumed clusters on annual real prices, 1850-1959, at a 20% fall threshold: 8-12. These are
  assumed from general economic history (the 1870s, 1890s, 1920-21, 1929-32, 1937-38 and the
  post-Korea slump), not from the files. The test reaches the 8-cluster line, but on annual
  timing that cannot reproduce p1-bonds-1's monthly design.
- Verdict for planning: (b) is weak on annual data. An open monthly commodity source before 1960
  is still missing; the monthly series known to the project are private (P15) or start in 1960
  (the World Bank's monthly commodity prices).

## Items for the CoS (browser; Tier 2 hosts; exact pages in the private lane file)

1. P20's deposit: read the Terms tab and the readme; if the public-domain dedication stands with
   no restricting terms, download the deposit as one zip (size in the private file). Record whether
   the modern vendor prices are inside.
2. P22's deposit: Terms tab, then one zip.
3. P21: the author's data page. Quote its conditions with the date; download the data file if
   they allow our use. The Tier 1 repository copy is owner-by-hand only and not needed if the
   author page works.

Then the CoS rules open or private, assigns the ids, and a follow-up lane reads structure under
the p8audit hook.

## What this lane did not do

There was no card, no return or price statistic and no file of any lead opened. No Tier 1 host
was touched. Nothing was committed besides this record, the tries note and next-steps. No count
changes (150 mechanisms / 132 gates on main 24681687, untouched).

## Follow-ups

- WIDER (after the CoS items): `longpanel-data-2`, structure and coverage from the files under
  the hook. That covers country-months per window with one or more priced loans, months per
  country, the default and war coverage, and the overlap with P1's months. It also re-does (a)'s
  arithmetic with counted country-months (still no fall counted before a card).
- DEEPER: if the 1930-1980 window has fewer than 5 assumed clusters once counted, the (a) test
  rests on 1815-1868 alone. The lead should decide whether one window is worth a card.
- Commodity (b): park unless an open monthly source before 1960 is found.
