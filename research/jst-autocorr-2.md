# jst-autocorr-2: where does the autocorrelation of early JST annual equity returns come from?

Lane `jst-autocorr-2`, 2026-11-25 (UTC). Branch `jst-autocorr-2`. Descriptive; nothing is
selected or tuned. Card: [`cards/jst-autocorr-2.md`](cards/jst-autocorr-2.md), pushed before
the documentation was re-read and before any number was computed. The labels were committed
(3d3b79a) before the first run. Tables: [`results/jst-autocorr-2.md`](results/jst-autocorr-2.md).
Code: `lib/jstautocorr2.py`; tests: `tests/test_jstautocorr2.py`. Statistics only. JST R6 is
CC BY-NC-SA 4.0 (Jorda, Schularick and Taylor 2017; Jorda, Knoll, Kuvshinov, Schularick and
Taylor 2019). The Bank of England's "A millennium of macroeconomic data" v3.1 monthly sheet
(datahub mirror, 6 MB; not OGL; free to download; the Bank's website terms allow personal or internal non-commercial use; no series republished) is read locally and not committed.

## The answer on one screen

**Averaging is ruled out by the documentation, and no documented flag explains the
autocorrelation.** By the card's rule, none of averaging/interpolation, war/closure/
hyperinflation, thin market, or the three together explains it. The remaining autocorrelation
sits in data with no flag, and its origin is open: it could be real, or it could come from
construction the documentation does not describe. A post-hoc description (added after the first
run, not on the card) puts roughly half to two-thirds of it in a component common across
countries.

- **No source is documented as an annual average.** This is the basis for "averaging ruled
  out". The documentation (JST appendix, plus the original sources found keyless) states a
  single point in time for every source whose price timing is stated:
  - year-end: Sweden from 1891, Germany (Ronge), Switzerland 1926-1959 (Pictet), Norway from
    1921. Three more are judgement calls: Switzerland 1900-1925 (Moore) and Madrid 1927-1940
    are labelled year-end from JST's war-closure footnote ("December 1913-July 1914",
    "end-1936"), and France (Le Bris-Hautcoeur, "first Friday of each month", chained January
    to January) is counted year-end in substance. These labels feed only the descriptive
    timing groups; none of them enters the averaged flag;
  - a December average: the US (Shiller) and Australia (Brailsford et al.). A one-month average
    adds about +0.01 of lag-1 autocorrelation (Working's formula with averaging over 1/12 of the
    year: (1/72) / (1 - 1/36) = 0.014).
  - The ranking by timing label does not separate them (description). On the card's
    undisrupted pairs: year-end +0.14 (258 pairs), unknown timing +0.21 (643), December average
    +0.03 (112). On all pairs the year-end group shows +0.25 (316), but about 48% of its
    autocovariance comes from Germany's Ronge 1914-1959 run (35 pairs), whose war and
    hyperinflation years have 4-10 times the normal variance; that figure is not a usable
    ranking.
- **Flag tests on insure-1870-1's decisive sample.** Pooled lag-1 acf of log returns over bills
  is A0 = +0.138 over 1,218 pairs. The 1966-2020 value on the same pairing is +0.033.

  | Flag | Acf flagged (pairs) | Acf rest (pairs) | Perm. p | Card reading |
  |---|---:|---:|---:|---|
  | averaged / interpolated | -0.00 (138) | +0.15 (1080) | 0.84 | not explained |
  | thin market | +0.26 (275) | +0.12 (943) | 0.19 | not explained |
  | disrupted (wars, closures, hyperinflation) | +0.06 (205) | +0.18 (1013) | 0.75 | not explained |
  | union of the three | +0.08 (520) | +0.19 (698) | 0.76 | not explained |

  Thin-market pairs are more autocorrelated than the rest (+0.26). The difference is not significant
  across the 46 shuffle units (46 source runs from 40 source periods; p 0.19), and the rest
  stays at +0.12, above its nominal noise line of 0.05. That line assumes independent pairs;
  pairs within a run and across countries in the same year are not independent, so the margin
  is smaller than it looks. War and closure years *lower* the autocorrelation: the undisrupted
  pairs show +0.18.
- **Common across countries (post hoc description, added after the first run).** The
  equal-weighted cross-country mean return has lag-1 acf +0.38 in 1872-1965 (93 years). By era
  it is +0.26 in 1872-1913, +0.42 in 1919-1938 and +0.29 in 1946-1965; in 1966-2020 it is
  -0.02. Take each country's return minus that year's cross-country mean: the remainder has
  acf +0.066, against +0.138 for the raw returns, a ratio of 0.48. Measured on the lag-1
  autocovariance instead, the idiosyncratic part is 36% of the total, so the common part is
  nearer two-thirds. The thin periods keep more idiosyncratic autocorrelation (+0.136), which
  is what country-specific stale prices would produce. The common part cannot be one country's
  index construction. It could be real multi-year co-movement (the 1920s boom and the 1929-32
  slide, post-war re-rating), or construction that was common to many early indices.
- **Independent UK series (description; the Jan-Jan column was fixed after the first run, when
  it had been one year out of step).** JST's UK capital gain is not the Bank of England's
  spliced monthly index. JST is closer to a point-in-time sample of it than to an annual
  average:
  - 1871-1907: correlation 0.69 with the Dec-Dec change, 0.71 with Jan-Jan and 0.46 with the
    annual average.
  - 1908-1963: 0.86, 0.86 and 0.63.
  - 1964-2016: Dec-Dec 0.996.

  The BoE index sampled in December is itself autocorrelated: +0.42 in 1871-1907 and +0.19 in
  1908-1963, against JST's +0.21 and +0.20. So the UK autocorrelation also shows up in a second
  series sampled at year-end. How the BoE index is built before 1914 was not read.

**Recommendation for timing tests on JST annual data.** One rule: a *pooled* timing test across
countries or source periods before 1966 always needs an autocorrelation-preserving null; a
*single-source* test may use a standard null only on the rows cleared in point 4.

1. **Pooled tests before 1966: never a rotation or random-date null.** The pooled
   autocorrelation (+0.14 to +0.19 depending on pairing) is not explained by any documented
   construction feature, and (post hoc description) a large part of it is common across
   countries, which a per-country null does not remove. A rotation null assumes zero
   autocorrelation and so turns it into "timing" (jst-autocorr-1: most of insure-1870-1's gap).
   Use an AR(1)-matched or block-bootstrap null that keeps each country's and the common lag-1
   structure. This holds even when every pooled row is one of point 4's.
2. **Drop these years from any timing test:**
   - war, closure and hyperinflation years: 1914-1918 and 1939-1945 everywhere, plus the
     documented closures, the Spanish civil war, the Portuguese revolution, German and
     Australian price controls, and CPI above 50%;
   - the interpolated or non-calendar years: Switzerland 1914-16, the Netherlands 1944-46,
     Spain 1937-40, Portugal 1975-77.
3. **Exclude these periods, or use them only with an AR-preserving null and flag them as
   suspect.** Each has a high acf on the undisrupted pairs, above its noise line:
   - Norway 1881-1920 (JST Oslo microdata, thin: 22 shares quoted monthly in 1881): +0.65.
     Stale prices likely.
   - Belgium 1870-1914 (SCOB, thin): +0.38. Annaert and Van Hyfte (2006): "Infrequent trading
     of stocks induces serial correlation in the indices".
   - Germany 1890-1913 (Eube, labelled broad by the card's rule: 415 titles): +0.42. Eube notes
     that his replacement of missing prices "zu einer Versteifung des Indextrends
     (Autokorrelation) führt", but for at most 1% of prices, so this is no full explanation.
   - Portugal 1870-1987 (JST Lisbon microdata): +0.38. Timing and depth not stated; no
     mechanism documented.
   - Spain IGBM 1941-2017: +0.29. Timing and depth not stated; no mechanism documented.
4. **Cleared for a single-source test with a standard null by the card's rule** (documented
   year-end, broad, undisrupted acf at or below its noise line): Switzerland 1926-1959 (Pictet)
   and Germany 1871-1889 and 1914-1959 (Ronge). That is 91 scored years, 71 after dropping the
   war and price-freeze years as point 2 requires. Two more meet the substance of the rule but
   not its letter:
   - the US (Shiller, December average of daily closes; the card rule says "averaged", but the
     smoothing is about 0.01; acf +0.06);
   - Norway 1921-2000 (Klovland, latest bid of December, acf -0.09; thin label unknown).
5. **All other rows: AR-preserving null only, also for a single-source test.** By class (scored
   years 1871-2020, undisrupted years in brackets): labels unknown 1,308 (1,210); acf above its
   noise line 291 (261); thin 191 (181); too short to judge 28 (18); averaged or interpolated
   271 (248, which point 4 discusses for the US). Rows with unknown labels are not cleared even
   where their own acf is small: Denmark 1923-1999 +0.01, Japan 1887-1940 +0.02, Netherlands
   1901-1995 +0.16.

**For insure-1870-1 and the SUMMARY claim.** jst-autocorr-1's reading stands, now with the
source question answered as far as the documentation allows. The early timing evidence
(p_S 0.020) is "consistent with autocorrelation that is not documented as an averaging
artefact, of unknown origin (highest in thin markets; by a post-hoc description largely common
across countries)". It is not independent evidence of timing. A re-test would need the
AR-preserving null of point 1. Nothing changes for the live rule.

## How sure

- **Most labels are "unknown".** A label needed a quote. Timing is stated for 12 of 56
  source periods (plus four interpolated spans), and thin/broad for 17. The Italian,
  Japanese, Portuguese, Dutch and Danish sources, Grossman (2002), Barclays and the IGBM were
  not reachable keyless or say nothing.
  The flag tests therefore compare documented-flagged data against a mix of unflagged and
  unknown data, and an undocumented averaged source hidden in "unknown" cannot be excluded.
  On undisrupted pairs "unknown" is the *more* autocorrelated group (+0.21 against +0.14
  for documented year-end), so a hidden averaged or stale source in "unknown" is possible; the
  documentation simply does not say.
- **Power.** The thin split has 275 flagged pairs and 46 shuffle units (source runs; 40 source
  periods). A real thin-market
  effect of the observed size (+0.13) is not significant at that size, so "not explained" is
  partly "not shown". The other flags point the wrong way (flagged acf lower), so more data
  would not turn them into explanations.
- **Pairing differs from jst-autocorr-1.** Pairs here never cross a documented source change,
  and each (segment, source) run is demeaned on its own, so A0 is +0.138 here against
  jst-autocorr-1's +0.165-0.170. Shorter runs bias each run's acf down a little (about
  -1/n per run).
- **Choices made after the card, before any number** (all in commit 3d3b79a, before the first
  run):
  - **Source periods split at documented construction changes:** Sweden 1891 (Aurell lists to
    ten year-end stocks) and 1902; Belgium 1915 (the thin-trading statement covers 1832-1914);
    Australia 1936 (47 stocks by 1935); Denmark 1914 (yearbook index); Madrid 1927 (Moore to
    the BdE archive). jst-autocorr-1 had shown acf for the unsplit periods.
  - **Thin rule refined:** a documented missing-price share counts as "thin" only if material.
    France carries forward 16% of 19th-century prices and is thin; Eube replaces at most 1%
    and is broad.
  - Australia's 1941-47 price controls (Brailsford et al.) and Germany's price freeze to 1948
    (Ronge) were added to the disruption years.
- **Added after the first run (post hoc, in 0a1ebaf and the review fix):**
  - the idiosyncratic split (each return minus the year's cross-country mean) and the world-mean
    acf by era;
  - the UK Jan-Jan column fix: the first run compared January y-1 to January y with year y, one
    year out of step; now January y to January y+1;
  - after review: the timing groups on undisrupted pairs, and the usability tally without the
    disrupted years.
  None of these changes a label, a flag test or a card reading.
- **Card time.** The card says "written ~21:15 UTC"; its commit (467f9b3) is 21:09:21 UTC. It
  was in any case pushed before the documentation was re-read and before any number.
- **Versions of the JST documentation disagree.** The QJE appendix (`RORE_documentation.pdf`,
  used here) splits the UK at 1908 and Norway at 1921. The 2017 FRBSF working-paper appendix
  splits the UK at 1929, Norway at 1915 and Denmark at 1893, and its Table A.29 also gives the
  UK at 1929. Which version R6 follows was not checked against the data.
- **The common-component and UK checks are descriptions, not tests.** The world mean changes
  composition as countries enter. The BoE index's own early sources were not read.

## Documentation behind the labels

Each country lists its stated price timing, then its stated market depth, then the source.
"Not stated" means no keyless text said it. JST's paper-wide line ("equity prices ... compare
end-of-year prices of shares") is not counted as a statement for any one source, per the card.

- **US, 1870-2020 (Shiller)**
  - Timing: December average. Shiller's prices are "monthly averages of daily closing prices",
    and JST matches Dec-Dec (jst-autocorr-1).
  - Market depth: not stated.
  - Source: Shiller data page; jst-autocorr-1.
- **Australia, 1882-2008 (Brailsford, Handley and Maheswaran)**
  - Timing: December average. "Each data point in the index series represents the average
    value of the index in December of that year" (1882-1957: the average of December high and
    low prices).
  - Market depth: thin to 1935. "only five stocks included in the index in 1875, twelve in
    1905 and forty seven in 1935". Price controls ran Nov 1941 to Feb 1947.
  - Source: the 2007/08 predecessor of BHM 2012 (AEMC annexure).
- **Australia, 1870-1881 (London listings in a historical periodical)**: timing not stated; depth not stated.
- **France, 1870-2010 (Le Bris and Hautcoeur)**
  - Timing: year-end in substance. "monthly prices ... for the first Friday of each month";
    the index is chained "from January to January".
  - Market depth: thin. "when a price was missing, the previous listed price was used ...
    almost 16 per cent of the total [19th century], compared to only 4.5 per cent after 1914".
  - Source: Le Bris and Hautcoeur 2009 version (PSE).
- **UK, 1870-1907 (Grossman 2002)**
  - Timing: not stated. Full text was not reachable. Grossman's 2015 indices are
    end-of-January.
  - Market depth: not stated.
  - Source: Grossman 2015 (Wesleyan WP 2014-001).
- **UK, 1908-1963 (Barclays)**: timing not stated; depth broad (the largest 30).
- **Switzerland, 1900-1925 (Moore)**
  - Timing: year-end, with 1914-16 non-calendar. "for 1914 the December 1913-July 1914
    return, for 1915 the July 1914-July 1916 return".
  - Market depth: not stated.
  - Source: JST paper, footnote 22.
- **Switzerland, 1926-1959 (Pictet / Raetzer)**
  - Timing: year-end. "valeurs de l'indice ... relevées à la fin des années étudiées".
  - Market depth: broad. "50 titres cotés à Zurich et choisis au hasard".
  - Source: Pictet 1998 study, reprint.
- **Spain, 1927-1940 (Madrid, BdE archive)**
  - Timing: year-end, with 1937-40 interpolated. "we take the prices of securities in
    end-1936 and end-1940".
  - Market depth: not stated.
  - Source: JST paper, footnote 22.
- **Spain, 1900-1926 (Moore) and 1941- (IGBM)**: timing not stated; depth not stated.
- **Germany, 1870-1889 and 1914-1959 (Ronge)**
  - Timing: year-end. The index runs "ab Ultimo 1870 bis Ultimo 1959" on weekly weekend
    closes, with annual horizons "bei Desinvestition zum Jahresende".
  - Market depth: broad. "30 Standardwerten" by market cap. No trading July 1914 to Nov 1918;
    price freeze 1943-1948.
  - Source: Ronge 2002 (HISTAT ZA 8281 excerpt).
- **Germany, 1890-1913 (Eube)**
  - Timing: not stated for the annual figure. Prices are "in der Regel Monatsendwerte", from
    actual trades only.
  - Market depth: broad. 415 titles; replaced missing prices at most 1%, and Eube notes they
    add autocorrelation.
  - Source: Eube 1998 (HISTAT ZA 8467, OCR).
- **Sweden, 1871-1890 (Aurell lists)**
  - Timing: not stated ("bi-monthly prices").
  - Market depth: thin. "Trading activity was quite low ... 10 to 30 [firms] in the 1870s".
  - Source: Waldenström 2014 (IFN WP 1027).
- **Sweden, 1891-1901 (ten most traded)**
  - Timing: year-end. "year-end market prices ... were collected".
  - Market depth: thin (ten stocks).
  - Source: same.
- **Sweden, 1902-2002**
  - Timing: year-end. "the market value of listed stocks at the end of the measurement
    period".
  - Market depth: not stated.
  - Source: same.
- **Belgium, 1870-2015 (SCOB)**
  - Timing: not stated ("gathered on a monthly basis").
  - Market depth: thin to 1914. "many stocks on the BSE ... did not trade very frequently".
  - Source: Annaert and Van Hyfte 2006; Annaert 2010.
- **Norway, 1881-1920 (JST Oslo microdata)**
  - Timing: not stated.
  - Market depth: thin. "monthly quotations of 22 shares" in 1881, 82 by 1913.
  - Source: Klovland 2004, ch. 8 (same exchange lists).
- **Norway, 1921-2000 (Klovland)**
  - Timing: year-end. "the latest bid price of the month"; JST matches Dec-Dec
    (jst-autocorr-1).
  - Market depth: not stated.
  - Source: Klovland 2004.
- **Finland, 1895-1912 (Poutvaara)**
  - Timing: not stated for the annual figure ("last monthly bid price").
  - Market depth: thin. "quotations for three banks".
  - Source: Nyberg and Vaihekoski (EFMA 2009).
- **Finland, 1913-1990 (Nyberg and Vaihekoski)**
  - Timing: not stated for the annual figure ("from month-end to month-end").
  - Market depth: broad (53 series a month on average). Closures got zero returns.
  - Source: same.
- **Denmark, 1873-1900 (Green)**: timing not stated; depth not stated.
- **Denmark, 1901-1913 (yearbook selection)**
  - Timing: not stated. The yearbook gives "den første Notering i hver Maaned" (the first
    quotation of each month).
  - Market depth: thin ("selection").
  - Source: Statistisk Aarbog 1914.
- **Denmark, 1914-1922 and 1923-1999 (LoN / UN / publisher B)**: timing not stated; depth not stated.
  Nielsen-Risager's own returns run December to December, but JST takes its price index
  elsewhere.
- **Netherlands, 1900-1995 (Eichholtz, Koedijk and Otten)**: timing not stated ("details from
  the authors on request"); depth not stated; 1944-46 non-calendar.
- **Italy, all sources**: timing not stated. Genova 1870-1887 is "selected stocks" (thin);
  the other sources' depth is not stated.
- **Japan, 1882-1940 (Fujino and Akiyama)**: timing not stated; depth not stated; weighted by
  clearing volumes.
- **Portugal, 1870-1987 (JST Lisbon microdata)**: timing not stated; depth not stated;
  1975-77 interpolated.

Blocked or unavailable (each fetched once, never evaded):
- Cambridge Core (Annaert et al. 2011, Grossman 2002, Moore);
- NBER working-paper appendix PDF (403);
- CEPR RePEc (403);
- core.ac.uk (403);
- HAL (bot challenge);
- econstor (bot challenge);
- BoF and utupub (403);
- CESifo (challenge);
- the Atlanta Fed Grossman PDF (404);
- P8 graph CSV (timed out).

## Logged

`tries.md`: six `note` rows, idea `jst-autocorr-2`: the pooled acf, the four flag splits and the
usability tally. No strategy try, nothing selectable. Downloads in this lane: about 6 MB for the
BoE monthly CSV plus about 53 MB of source PDFs and their text (local cache only; the JST
documentation copies came from jst-autocorr-1's cache, not re-fetched).
