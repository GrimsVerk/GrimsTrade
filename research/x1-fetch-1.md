# x1-fetch-1: the CMVM Lisbon stock-exchange files (1900-1987 company data, index 1900-2013) are open for non-commercial use with the source named, but a script cannot download them: the links open a JavaScript app, so they go on the CoS browser list

Data lane `x1-fetch-1`, 2026-12-08 (UTC). Branch `x1-fetch-1` (from `main` 9bfb9258). A data
fetch and structure check only: no backtest, no gate, no return statistic, no tries row, no card.
Nothing was bought, no account was made, nobody was contacted.

**Source** (data-hunt-check-1's candidate X1, ruled OPEN by the CoS 2026-12-08 11:32 UTC): CMVM
(Comissao do Mercado de Valores Mobiliarios, the Portuguese securities regulator), "Indice da
Bolsa de Lisboa desde 1900". The data come from the book *The Lisbon Stock Exchange in the
Twentieth Century* by Jose Rodrigues da Costa, Maria Eugenia Mata and David Justino, who gave them
to the CMVM. The file list is linked from the NOVA SBE library page
`https://library.novasbe.pt/databases/lisbon-stock-exchange-in-the-twentieth-century/`.
Cite as: CMVM, Indice da Bolsa de Lisboa desde 1900 (data by Costa, Mata and Justino).

## Result in short

- **robots.txt**: `https://www.cmvm.pt/robots.txt` is the real file (HTTP 200, `text/plain`, no
  redirect, 559 bytes). It allows Googlebot, Bingbot and DuckDuckBot (the last two with
  `Crawl-delay: 5`), disallows five named SEO crawlers, and for `User-agent: *` disallows only
  `/PInstitucional/css/extra.css`. No rule names Claude or AI agents; the download path is
  allowed. The library host has no robots.txt (HTTP 404 nginx page, kept as such).
- **Notice on the linking page** (library page, quoted): "A informação divulgada sobre o índice
  da Bolsa de Lisboa desde 1900 e das séries que permitiram o seu cálculo até 2013 foi cedida à
  CMVM por José Rodrigues da Costa, Maria Eugénia Mata e David Justino, autores do livro “The
  Lisbon Stock Exchange in the Twentieth Century”." and "A compreensão da informação estatística
  requer a leitura prévia dos documentos explicativos e notas metodológicas" and "A CMVM
  encontra-se a atualizar as séries até 2024 e disponibilizará esses dados ao público logo que
  possível." No licence or terms text on that page.
- **Site notice** (CMVM page "Proteção de dados e Segurança", section "Segurança", saved by the
  CoS browser agent 2026-12-08 11:26 UTC; the site footer has no separate terms page): "A
  informação disponível neste site é gratuita, podendo ser utilizada livremente, desde que seja
  mencionada a fonte de informação. No entanto, é proibida a sua utilização para fins comerciais
  ou ofensivos." (The information on this site is free and may be used freely if the source is
  named; commercial or offensive use is forbidden.) Our use is non-commercial research with the
  source named; files are never committed or republished.
- **Fetch: no.** The page links **nine** files, not ten (the "ten" in the brief over-counts; the
  English explanatory text the page mentions is not linked). `research/lib/x1fetch1.py` asked
  for each once, 6 s apart, generic User-Agent, at 14:52-14:55 UTC. Every answer was the same
  2,352-byte HTML shell of a JavaScript (low-code) app ("JavaScript is required"), sha256
  `7ff170ca...6223`, not a file and not a block page: the download runs in the browser. Calling
  the app's internal services by script was not attempted (it would mean driving an
  undocumented API). Per the brief, the nine files go to the CoS browser list
  (`next-steps.md`, "Fetch list for the CoS browser agent", item 18). The nine HTML answers stay
  on disk with their manifest lines (`<cache_root>/x1-fetch-1/2026-12-08/`, marked
  `.html-answer`; about 21 KB in all).
- **Structure: not inspected** (nothing on disk). What follows is the page's own description.

## What the files are (from the library page, unverified until downloaded)

| Group on the page | File (link text) | Page's description |
|---|---|---|
| Série completa | Série final 1900 a 2013.xls | The index series: General Index and Overseas Index, 1900-2013 |
| Série completa | Cálculo da Série.xls | The computations behind the index values |
| Dados fundacionais 1900 a 1987 | Base de dados fundacional ... nota metodológica.pdf | Methodology note (Portuguese) |
| Dados fundacionais 1900 a 1987 | Informação estatística.zip | Company-level base: listed companies, shares listed, traded volumes, executed prices, bid/ask offers, cash dividends |
| Cálculo semanal do índice | Índice de ações com dividendos ... nota metodológica.pdf | Methodology note for the weekly index with dividends |
| Cálculo semanal do índice | Informação estatística.zip | Weekly index computation files |
| Suspensão entre 1974 e 1977 | Impacto das nacionalizações.pdf | Text on the nationalisations |
| Suspensão entre 1974 e 1977 | Cálculo das Indemnizações Corrigido.xls | Compensation for nationalised firms |
| Suspensão entre 1974 e 1977 | Comparação da Capitalizações entre 1974 e 1978.xls | Market capitalisation 1974 vs 1978 |

Instruments: stocks (company level) and two price indices; whether bonds are in the base, and
whether the company data are weekly or monthly, is not stated (the index is computed weekly).
Sizes, sheets, headers and series counts: to be read once the files are on disk.

## Value in data-value-1's terms (planning arithmetic, no data read)

- **Independent years**: 1900-1987 is 88 calendar years, less the 1974-1977 closure, so about
  84 years of company data; the index adds 1988-2013 (about 26 more years, index level only).
- **Effective instruments**: one small market. If a few dozen firms are listed at a time and
  their residual correlation is about 0.02-0.05 (data-value-1's range for single stocks), N_eff is
  about 15-25, below the 49 data-value-1 assumes for a broad stock market; the count of firms is
  unverified until the zip is opened.
- **Class**: stock-level prices with dividends in a pre-1990 non-US market: a small slice of
  data-value-1's B2 ("US + international individual stocks") and of the "new era" idea (data no
  published stock-level signal was fitted on). Alone it is closer to B1 (one region, few
  effective bets): data-value-1 gives B1 about 6% at the mechanism bar and below 0.1% at the pick
  bar with 35 years and N_eff 2.1; X1 has more years and more names but a single market, so its
  chance at the mechanism bar for a plausible-top stock signal is of the order of B1-B2
  (roughly 5-20%), and near zero at the pick bar.
- **Index**: one more country at weekly/monthly frequency from 1900 for the century-long
  multi-asset rows (D1/D2). It adds one series to a panel whose N_eff is already capped near 4 by
  correlation, so its marginal power is small.
- **Verdict**: worth the browser download (open, small, citable, a stock-level history outside
  the US before 1990), **not** worth a test sketch yet: no file has been opened, the firm count,
  frequency and dividend coverage are unknown, and alone it cannot reach the pick bar. Nothing
  added to `research/ideas.md`. Re-value once the files are on disk (structure read only: file
  types, sheets, headers, date ranges, number of firms, frequency).

## Files and reproducibility

- Code: `research/lib/x1fetch1.py` (file list, GUIDs, 6 s delay, manifest with url, bytes, sha256,
  content type; marks HTML answers; never run by tests). Run: `python -I research/lib/x1fetch1.py`.
- Local only (never committed): `<cache_root>/x1-fetch-1/2026-12-08/` with `robots/` (the real
  cmvm.pt robots.txt and the library host's 404 page), `pages/` (the library page HTML),
  `files/` (nine HTML answers) and `manifest.jsonl` (nine lines). The CoS copy of the site notice
  is `<cache_root>/manual-2026-12-08/x1/terms.txt`.
- Requests to cmvm.pt: robots.txt once, the nine links once each. To the library host: robots.txt
  and the page once each.

Counts unchanged: no mechanism, gate or bar change.
