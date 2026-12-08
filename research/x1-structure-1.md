# x1-structure-1: the CMVM Lisbon files hold weekly (Wednesday) trade, bid and ask prices for every listed share line 1900-1974 (41-152 a year), but only a fifth of firm-weeks have a trade, dividends sit in the index-sample files, and after 1977 only a 14-65-firm sample exists; alone it is a low-power, new-era momentum test (about 1-7% at the mechanism bar)

Data lane `x1-structure-1`, 2026-12-08 (UTC). Branch `x1-structure-1` (from `main` 2371f679).
**Structure only**: file types, sheets, headers, counts, coverage shares and dates. No return,
no return statistic, no price row printed or recorded, no backtest, no gate, no card, no tries row.

**Source.** CMVM (Comissao do Mercado de Valores Mobiliarios, the Portuguese securities
regulator), "Indice da Bolsa de Lisboa desde 1900". The data are by Jose Rodrigues da Costa,
Maria Eugenia Mata and David Justino (*The Lisbon Stock Exchange in the Twentieth Century*), who
gave them to the CMVM. Cite as: CMVM, Indice da Bolsa de Lisboa desde 1900 (data by Costa, Mata
and Justino). Terms (CMVM site notice, see `x1-fetch-1.md`): free use with the source named, no
commercial or offensive use. Our use is non-commercial research; no file is committed or
republished. The files' own primary source (sheet "Ler Primeiro"): the Lisbon exchange's
*Boletins de Cotacoes* held by Euronext Lisbon, with shares outstanding and par values for the
early years taken from company annual reports and the official gazette.

## Files (8 of the 9 linked; all sha256 match the CoS manifest)

Hand-downloaded by the CoS browser agent (`<cache_root>/manual-2026-12-08/x1/`). Missing: the
methodology note for the foundational data (the CoS retries). The site-notice and library-page
copies also match their manifest lines.

| File (link group) | Type, size | Content (structure) |
|---|---|---|
| `1900 a 1987.zip` (foundational data) | zip, 7.97 MB: 44 legacy .xls (one to three years each), 26.2 MB unpacked | One sheet per year (85 years: 1900-1974, 1978-1987) plus a "read first" sheet in some files. Each year sheet: weekly rows (Wednesday) and per share line a block of six columns: `V. Nom` (par), `Qt Adm` (shares admitted), `Cotacao` (traded price), `Compra` / `Venda` (best bid / best offer of the session), `D. L. Pago` (net dividend paid); `D. Bruto` (gross dividend) in a few 1970-1973 blocks; `Qt Trans` (shares traded) added from 1978. Firms are split over 1-5 stacked tables per sheet (column limit), each repeating the dates. |
| `Quinquénio 1900-1987.zip` (weekly index computation) | zip, 9.46 MB: 17 .xls, one per five years (1975-1977 absent), 29.8 MB unpacked | The index sample: same firm blocks for the firms in the index each year ("amostra com N empresas", split home / overseas), then the capitalisation of each firm, the auxiliary adjustment table (`Sum`, `Aum Capital`, `T. Div. Brutos`, `Divid`, `1 Zero`, `Enter`, `Leave`, for the general and the overseas index) and the two weekly index columns `INDICE GERAL` and `INDICE OVERSEAS`. |
| `Série Final 1900 a 2013.xlsx` (complete series) | xlsx, 0.88 MB; sheets "INDICES (em Valor Absoluto)" 5,762 x 10 and "INDICES (em Log Nat)" | Title "Indices de valorizacao de accoes (com dividendos brutos)". Weekly (Wednesday) General Index 1900-01-03 to 2014-02-19 (5,756 rows) and Overseas Index 1900-01-03 to 1974-04-24 (3,869 rows), base 1,000 on 3 Jan 1900; a second column block holds the same General Index rebased to 1,000 on 5 Jan 1988. The log sheet repeats both (to 2014-01-02). |
| `Cálculo da Série de 1900-2013.xlsx` (complete series) | xlsx, 2.72 MB; 3 sheets | "BVL-Geral desde 1988": the exchange's official daily index 1988-01-05 to 2015-04-22 (6,792 rows; close, open, high, low, number of stocks), "Grupos de 5 anos" (the five-year index blocks), "Calculos da Serie Completa" (chained weekly series, logs, 7-day changes and the authors' own summary statistics per sub-period, not read). |
| `Índice de ações com dividendos - nota metodológica.pdf` | pdf, 4 pages (Dec 2024) | Method of the index with dividends (below). |
| `Impacto das nacionalizações.pdf` | pdf, 3 pages (Jan 2025) | The 1974-1977 closure and how the index bridges it (below). |
| `Cálculo das Indemnizações Corrigido.xls` | xls, 3 sheets | The compensation bonds per nationalised issuer (issue, quantity, par, coupon, maturity, price, yield) valued at 4 Jan 1978 by estimated yields to maturity and by estimated spot rates. |
| `Comparação entre as Capitalizações 74-78.xls` | xls, 2 sheets | Per firm: par, shares, last price before 24 Apr 1974 and Jan 1978 prices; summary by sector: 154 listed firms in April 1974 (25 insurers, 17 banks, 9 electric, 4 water, 61 diverse, 4 textile, 34 overseas), 35 in January 1978 (4 of them new). |

## The 1900-1987 company base (foundational zip)

- **Frequency: weekly**, one session a week: Wednesday, else the nearest Tuesday or Thursday,
  Monday or Friday only in extreme cases ("read first" note 2). Week spacing: 7 days in 4,052 gaps,
  5-9 days in about 270, two longer gaps (below). Rows: 51-54 a year; 1974 has 17 (2 Jan to 24 Apr).
- **Prices: trade, bid and ask** are separate columns: `Cotacao` is the price agreed in trades
  (the methodology note: if several official prices that day, their simple mean was used for the
  index 1900-1974), `Compra` / `Venda` the best buy and sell offers of the session.
- **Share lines**: 41-61 blocks a year in 1900-1909, 46-88 in the 1910s, 79-132 in the 1920s,
  77-96 in the 1930s, 78-89 in the 1940s, 84-128 in the 1950s, 128-149 in the 1960s,
  145-151 in 1970-1974; then 15-27 in 1978-1986 and 65 in 1987 (titled a sample of 29 firms). A block is a share line (bearer
  and registered, ordinary and preference shares of one firm are separate blocks). The 1974
  sheet is titled "all the firms (109) listed on the Lisbon exchange"; the April 1974 sector
  summary has 154. **From 1978 the base holds only the index sample** (the 1978-1986 sheets are
  titled "sample of 14-27 firms"), not the full list.
- **Count of firms**: 775 distinct normalised names over 85 years; linking names that vanish and
  reappear with a spelling change the next year (similarity >= 0.85, greedy one-to-one) removes
  150, so **about 625 share lines** (an approximation: name changes beyond spelling and
  firm-to-class mapping are not resolved). Median life 4 listed years per name; 250 names appear
  in one year only (part of them unlinked spelling variants).
- **Share lines with at least one traded price, by decade**: 1900s 81 (of 170 listed), 1910s 126
  (188), 1920s 210 (259), 1930s 130 (154), 1940s 91 (111), 1950s 130 (201), 1960s 116 (169),
  1970s 138 (184; 1970-1974 plus the 1978-1979 sample), 1980s 70 (74). Per year the median is
  27 (1900s), 36 (1910s), 79 (1920s), 61, 55, 54 and 58 (1930s-1960s), 93 (1970-1974), 18 (1978-1987).
- **Missing data**: of 370,903 firm-weeks, **19.9% have a traded price, 28.9% only a bid and/or
  ask, 51.1% neither** (no trade and no quote). The trade share stays at 10-29% a year through
  1972 (43-47% in 1973-1974, 9-75% in 1978-1987). Many listed lines rarely or
  never trade.
- **Dividends**: the `D. L. Pago` column exists from 1900, but in the foundational base it is
  **empty for every firm 1900-1926** (one firm in 1927, then 12-77 lines a year with a dividend
  entry 1928-1972, none in 1943, 22 in 1973, 3 in early 1974). Dividend entries are 0.8% of firm-weeks (dividends are paid
  once or twice a year).
- **Shares and capitalisation**: shares admitted and par are filled in 18-36% of firm-weeks in
  1900-1909, 35-50% in 1910-1922, 60-69% in 1923-1925, then mostly 87-99% from 1926 (73% in 1987) (the bulletins did
  not print them early; sheet note "the bulletin is silent on par values and quantities").
  Capitalisation (price x shares) is therefore computable for most lines only from about 1926;
  for the index sample from 1900. Volume (`Qt Trans`) only 1978-1987.
- **Closures**: 1914: rows for 5 Aug to 23 Sep 1914 exist with no price or quote in any line
  (the note: closed 8 weeks, 4 Aug to 29 Sep 1914). 1974-1977: no rows between 24 Apr 1974 and
  4 Jan 1978. Other empty weeks: 1919-12-31 and 1923-03-28 (base); 1912-08-04, not a Wednesday, in the sample file.
- **Entries and exits** are visible as lines appearing in or vanishing from the year's list
  (after the spelling links: 0-44 entries and 0-36 exits a year before 1974; 136 lines vanish at
  1978). **No exit reason, no delisting value** and no last-trade flag are recorded.
- **Format quirks**: dates are Excel dates in most years and text `d.m.yy` in 1959-1973; a
  1962 cell carries a stray 1963 date (4 rows dropped by the reader's year filter); 1965-1966 has
  an extra `tests` sheet; five text entries sit in price cells in the whole base.
  Colour carries meaning (methodology note section 8: net dividends red, gross black; overseas
  firms blue; changed share counts highlighted): **a values-only read loses it**.

## The index-sample files (weekly zip)

- Same block layout and weekly rows, for the index sample only: 14 firms in 1900 (11 home, 3
  overseas), 14-25 a year in 1900-1914, 28-51 in 1920-1922, 59-67 in 1925-1926, 40-60 a year 1927-1972,
  85 in 1973, 75 in early 1974, 14-27 in 1978-1986, 63 in 1987 (stated "amostra" counts; the
  blocks agree within a few). 505 names, about 363 share lines after spelling links.
- Coverage is much better than the full list: of 198,708 firm-weeks, **44.7% trade, 42.7%
  bid/ask only, 12.6% neither**. Dividends are recorded from 1900 (gross `D. Bruto` and net
  columns; 8-14 firms a year in the 1900s, 19-52 a year 1918-1969, but only 4-5 in 1970-1972 and 0-3 a
  year 1978-1987 in the firm columns), and the auxiliary table logs
  every dividend, capital increase, entry, exit and single-week fill the index used (for example
  12-50 nonzero dividend cells a year 1900-1973, 2-16 in 1978-1987).
- **Caveat for any test**: the "read first" note says some listed firms were left out of the
  index "for lack of sufficient information over long periods (most often, lack of liquidity)".
  The sample was chosen with knowledge of later trading, so it carries look-ahead; a test should
  use the full list (foundational base), not the sample.

## How the index and its dividends were built (methodology note, pdftotext)

- Method of the exchange's own BVL-Geral index (from 5 Jan 1988): each week the summed market
  capitalisation of the index portfolio is compared with the same portfolio's capitalisation the
  previous Wednesday; the index chains these ratios. Base 1,000 on 3 Jan 1900; a second series
  is set to 1,000 on 5 Jan 1988. Capitalisation = traded price x shares available to investors
  (blocks held long-term by large holders excluded). Cap-weighted, weekly, chained.
- **Total return, gross of tax**: on the ex-dividend week the total gross dividend paid by the
  issuer is added back to that week's portfolio capitalisation (gross: before withholding tax;
  the authors estimated the withholding rate where they could and mark it in the dividend
  column).
- Entries: a new firm enters from its second week (the first week's ratio excludes it). Exits:
  the previous week's capitalisation is recomputed without the leaving firm. One missing week:
  last price carried; two or more: the firm is removed and re-entered later (both copied from the
  exchange's own practice).
- Splits, reverse splits, bonus shares and reserve capitalisations need no adjustment
  (capitalisation is unchanged). Rights issues: the fresh cash is added to the previous week's
  capitalisation; separately traded rights never occurred.
- Two indices: General (all sample firms) and Overseas (firms operating in the colonies), each
  with its own auxiliary table. The 1988+ part of the General Index follows the official
  BVL-Geral (daily, closing prices since continuous trading).

**1974-1977 closure** (nationalisations note and the two workbooks): exchanges shut from 25 Apr
1974 to 27 Feb 1977, and liquidity stayed too thin to compute the index until 4 Jan 1978. The
bridge from 24 Apr 1974 to 4 Jan 1978 is **one level step**: the capitalisation of **all** firms
listed on 24 Apr 1974 (in the index or not) against that of the firms still listed on 4 Jan 1978
(excluding four new listings), plus the government's compensation bonds (issued 1975 for the
three issuing banks, 1979-1980 for the rest, listed 6 Aug 1981) valued at 4 Jan 1978, discounted
by estimated yields to maturity (first version) or by estimated spot rates (March 2014 version).
The source's own figures: capitalisation left 1.38% of April 1974; compensation 14.72%; an
estimated loss of 83.89% in the first version. Coupons received before 1978 are ignored. The
Overseas Index ends on 24 Apr 1974.

## Value in data-value-1's terms (planning arithmetic only, no data return used)

- **Independent years for a stock-level test**: 1900-1973, **74 years**, weekly, full list (the
  1914 closure is 8 weeks). 1974 is four months; 1978-1987 is a 14-27-firm sample after a 98%
  wipe-out and gives no usable cross-section.
- **Effective instruments**: tradeable lines a year are about 25-35 before 1920 and 50-90 after;
  with residual correlation 0.02-0.05 (data-value-1's single-stock range) N_eff = N / (1 + (N - 1)
  rho) is **about 10 (20 lines, 0.05) to 25 (50 lines, 0.02)**. Thin trading (a fifth of
  firm-weeks traded) pushes it to the low end and makes costs high.
- **Chance**, data-value-1's yardstick (per-line edge from its B2 row: plausible top 0.20 / 7 per
  line after costs; new-era case 0.74 / 0.5 of that; k 1.08; mechanism bar z 3.19 at 0.10 / 141;
  pick bar z 4.72): book IR 0.09-0.14 (plausible) or 0.13-0.21 (new era) over N_eff 10-25;
  **P(mechanism bar) 0.7-2.0% plausible, 1.7-6.7% new era; P(pick bar) at most 0.12%**. MDE80
  over 74 years: book IR 0.51 (mechanism), 0.70 (pick). A null would rule out the published size
  only at N_eff >= 15 (published book 0.28-0.36 against a one-sided UB95 near 0.21-0.25).
- **Class**: a small non-US slice of B2 and a "new era" in data-value-1's sense (no published
  stock signal was fitted on Lisbon 1900-1973, as far as known; a literature check is still
  owed). Its power is at or below B1 (6% at the mechanism bar): more years than B1, far fewer
  effective bets than B2. Label: **cleaner negatives only** (could pass only at the new-era
  haircut and the top of the N_eff range). That is below x1-fetch-1's guess (5-20%), which
  assumed more traded firms.
- **Index**: a weekly total-return (gross dividends) index for one market, 1900-2013 with the
  1914 gap and a single level step over 1974-1977. At annual frequency Portugal is already in the
  long annual panel the project uses (jst-autocorr-1 lists its Portugal source period as Lisbon
  microdata), so the new part is the weekly frequency of one series: N_eff 1 added to a panel
  capped near 4; marginal power for D1/D2-type rows is near zero.

**Is a pre-registered test worth carding?** Not as a stand-alone card now: the chance is at or
below B1's, the cross-section is thin and illiquid, and exits carry no outcome (#437's lesson:
a database without its failed firms' fates cannot test momentum). Unlike the German base, this
one lists every listed line each year whether it traded or not, so exits are at least visible;
that is the one reason it is worth a sketch with a kill-only pre-card audit, as an independent era
to pool with others. One sketch added to `ideas.md` (`lisbon-mom-1900`): no card, no gate.

## Reproduce

- Code: `research/lib/x1structure1.py` (reads paths from the gitignored `local.toml`; verifies
  hashes, reads zip members into the lane scratch, parses blocks, prints counts only; never run by
  tests). Run: `uv run --with openpyxl --with xlrd python -I research/lib/x1structure1.py report`
  (about 3 s, one process). Methodology text: `pdftotext -layout` on the two PDFs.
- Local only (never committed): `<cache_root>/x1-structure-1/` with `src/` (byte copies of the
  downloaded files; the originals untouched), `unz/` (zip members, 56 MB) and `structure.json`
  (the counts above, per year).

## Follow-ups

- DEEPER (before any card): pre-card audit of the full list 1900-1973, fixed in advance: share of
  exits with a trade or quote within 8 weeks before leaving; exits that match a merger or rename;
  stale-price runs; firm-to-share-line map; colour-coded cells read with xlrd formatting
  (net vs gross dividends); dividends for non-sample firms 1900-1926 (none in the base).
- WIDER: the missing foundational methodology note (CoS retry); a literature check for published
  momentum or other cross-sectional work on these data.

Counts unchanged: no mechanism, gate or bar change. No try logged.
