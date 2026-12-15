# bea-fetch-1: the BEA tables for the held BEA rows are on disk (16 table views, current vintage); they cover W48, W96, W97 and W102 in full as "today's vintage" doses, and none of them can give an as-known dose

**Verdict, plainly:**
- **Fetched.** Every table of fetch-list item 3, with the CoS corrections (Fixed Assets 7.1,
  Underlying Detail 2.4.5U, 1BU and 1AU2), is in the local cache: 16 table views (each NIPA table
  in the frequencies the held rows read), each saved as the table view's own data answer (JSON)
  and as its Download button's CSV. 46 requests to apps.bea.gov, all on robots-allowed `/iTable/`
  paths, at least 5 s apart; 82 MB. Never committed.
- **Coverage.** Every line a held row's dose reads is there, without gaps, over the full span the
  gate needed (section 3). W48's inventories come in two pieces, 1AU2 (SIC, 1967-01 .. 1997-12)
  and 1BU (NAICS, 1997-01 .. 2026-09); their 12 shared months differ by up to 3.1% in level, so a
  rebuild has to splice them and state how on its card.
- **Vintage.** The interactive tables serve one vintage only, the current one: NIPA tables
  "Last Revised on: November 25, 2026", Fixed Assets and 5.9.5 September 30, 2026, 1AU2
  September 28, 2023. **No as-known dose can be built from them** for any held row. The four
  held rows used today's vintage anyway (their records say so), and every table's revision date is
  before the gates' runs (W48 2026-12-02; W96, W97, W102 2026-12-07), so the tables carry the same
  BEA vintage those gates read. Whether the P8 copies matched BEA cell for cell was not checked,
  because reading the P8 copies is not allowed for this.
- **A782RC** is NIPA Table 3.9.5, line 3 "Gross investment", quarterly from 1947Q1. The table's
  footnote 2 defines it as "Gross government investment", and A782RC is a quarterly series. The
  other candidate, 5.9.5 line 1 "Gross government fixed investment", is annual only; its annual
  figures equal 3.9.5's annual line 3 in all 97 years (1929-2025).
- No outcome was read: no dose was set against any return and no gate statistic was computed.
  No gate, no count change.

Data lane `bea-fetch-1`, 2026-12-09 (UTC, about 23:05-23:30). Brief: CoS ruling of 2026-12-09
23:03-23:10 UTC, relayed 23:12 (the lane fetches the listed tables itself through the interactive tables' own download
requests, not the BEA API, which needs a key), browser round 7 item 4 and its CoS addendum,
fetch-list item 3 (`next-steps.md`), and held-rows-rebuild-1 section 3. Code:
`research/lib/beafetch1.py` (fetch stages and a coverage report); tests
`tests/test_beafetch1.py` (offline). Coverage numbers: `results/bea-fetch-1.json`. This lane has
no card: it computes no test number, only dates, line labels and counts.

**Source.** U.S. Bureau of Economic Analysis, Interactive Data (NIPA tables, NIPA underlying
detail, Fixed Assets tables), https://apps.bea.gov/iTable/ (accessed 2026-12-09). US government
statistics. BEA's citing guidelines (read in browser round 7) say "Citations are appreciated and
appropriate." and suggest the form U.S. Bureau of Economic Analysis, "Table name," URL
(accessed date), and say that a reference must not suggest BEA's endorsement. None is suggested: BEA has not reviewed or endorsed anything
in this repo. A public-domain sentence was not found on a BEA page (round 7). Raw files stay in
the local cache and are never committed.

## 1. Robots, route and requests

- **robots.txt** of apps.bea.gov re-read by this lane first (HTTP 200, text/plain, 335 bytes, 17
  lines; the real file, not a block page): `User-agent: *` `Disallow: /` with `Allow:` for
  `/iTable/`, `/itable/`, `/api/`, `/API/`, `/histdatacore/` and a few others. No agent is named.
  The copy is identical (same sha256) to browser-list-1's copy of 2026-12-08. It is saved as
  `<cache>/bea-fetch-1/2026-12-09/robots/apps.bea.gov.txt`.
- **Route.** The table page (`/iTable/`) gets each table view by posting JSON to
  `/iTable/core/data/app/GetSteps` (`{appid, steps, data}`, with data the page's own prompt pairs:
  `categories`, the table key, `First_Year`, `Last_Year`, `Series`, `Select_all_years`). The
  answer holds the whole table. The Download button posts that table back (base64) to
  `/iTable/core/data/app/Downloads` with `format=csv` and gets the CSV. Both requests are the
  page's own (read from its scripts `scripts.js`, `Table.js` and `promptKeyData.js`, saved under
  `probe/`). The lane sent both for every table view. No `/api/` request (it needs a key), and
  nothing outside `/iTable/`: `allowed()` in the script refuses every other URL, and every
  request passes `p8exit.refuse(url)` first.
- **Requests: 46**, one at a time, at least 5 s apart, generic User-Agent, no contact address:
  robots 1, entry page 1, page scripts 4, table lists 6 (the first three, posted to `GetStep`,
  answered HTTP 500 and are kept as `lists/*.json` with their status; the page's link route
  `GetSteps` answered), one table view twice to learn the format (`probe/`), and the 16 table
  views x 2 (view and CSV).
- **Files.** `<cache>/bea-fetch-1/2026-12-09/`: 46 answers plus 46 `.status` files, 82,254,381
  bytes in all (the largest is 2.4.5U monthly: 47.7 MB JSON, 1.9 MB CSV). Each file (answers and
  `.status` files) has one line in the cache root's sha256 manifest (92 lines); the folder's own
  `SHA256SUMS` has one line per answer (46 lines, not the `.status` files). Nothing
  was deleted.

## 2. The tables (current vintage)

| Stem | BEA table | Frequency, span | Revised (as the table says) |
|---|---|---|---|
| nipa-1.1.5-q / -a | NIPA 1.1.5 Gross Domestic Product | Q 1947Q1 .. 2026Q3; A 1929 .. 2025 | November 25, 2026 |
| nipa-1.1.6-q | NIPA 1.1.6 Real GDP, chained (2017) dollars | Q 1947Q1 .. 2026Q3 (lines below GDP from 2007Q1) | November 25, 2026 |
| nipa-2.4.5-a / -q | NIPA 2.4.5 PCE by Type of Product | A 1929 .. 2025; Q 1947Q1 .. 2026Q3 (detail from 1959Q1) | November 25, 2026 |
| nipa-2.6-m | NIPA 2.6 Personal Income and Its Disposition, Monthly | M 1959-01 .. 2026-10 | November 25, 2026 |
| nipa-3.9.5-q / -a | NIPA 3.9.5 Government Consumption Expenditures and Gross Investment | Q 1947Q1 .. 2026Q3; A 1929 .. 2025 | November 25, 2026 |
| nipa-5.3.5-q | NIPA 5.3.5 Private Fixed Investment by Type | Q 1947Q1 .. 2026Q3 | November 25, 2026 |
| nipa-5.3.6-q | NIPA 5.3.6 Real Private Fixed Investment, chained dollars | Q **2007Q1** .. 2026Q3 | November 25, 2026 |
| nipa-5.9.5-a | NIPA 5.9.5 Gross Government Fixed Investment by Type | A 1929 .. 2025 | September 30, 2026 |
| underlying-2.4.5U-m | Underlying Detail 2.4.5U PCE by Type of Product | M 1959-01 .. 2026-10 | November 25, 2026 |
| underlying-1BU-m | Underlying Detail 1BU Real Manufacturing and Trade Inventories (chained 2017 dollars, 1997 forward, NAICS) | M 1997-01 .. 2026-09 | November 25, 2026 |
| underlying-1AU2-m | Underlying Detail 1AU2 (same, chained 2017 dollars, 1967-96, SIC) | M 1967-01 .. 1997-12 | September 28, 2023 |
| fa-4.1-a | Fixed Assets 4.1 Current-Cost Net Stock of Private Nonresidential Fixed Assets | A 1925 .. 2025 (yearend) | September 30, 2026 |
| fa-7.1-a | Fixed Assets 7.1 Current-Cost Net Stock of Government Fixed Assets | A 1925 .. 2025 (yearend) | September 30, 2026 |

Next NIPA release named on the tables: December 23, 2026. NIPA 2.8.5 (monthly PCE by major type)
was not fetched: 2.6 line 29 and 2.4.5U line 1 already carry monthly PCE.

## 3. Per held row: coverage and dose

"Today's vintage" means the dose the gate actually used, as its record says; "as known" means
the dose a market could have had at each row's date.

| Row | Lines the dose reads | Coverage here (no gaps in any) | Needed by the gate | Today's-vintage dose | As-known dose |
|---|---|---|---|---|---|
| **W48** `inventory-build` (wide-31) | 1AU2 line 1 "Manufacturing and trade" + 1BU line 1 "Manufacturing and trade industries", monthly, chained 2017 dollars | 1967-01 .. 1997-12 and 1997-01 .. 2026-09 | 1967-01 .. 2025-10 (dose from 1973-01; rows 1991-01 .. 2024-07) | **yes**, after a splice: the 12 shared months of 1997 differ by up to 3.1% (log); the classification change (SIC to NAICS) falls inside the gate rows, so the card must state the splice (e.g. ratio-link at 1997-01) before any number. How the P8 copy was joined is unknown | **no**: one vintage; chained-dollar re-basing changes the whole history at each comprehensive revision |
| **W96** `wage-cover` (wide-58) | 2.6 line 3 "Wages and salaries" (BEA A576RC) over 2.6 line 29 "Personal consumption expenditures" (DPCERC monthly) | 1959-01 .. 2026-10 | 1959-01 .. 2025-08 (dose from 1969-01; rows 1977-08 .. 2025-08) | **yes** | **no** |
| **W97** `shelter-share` (wide-59) | 2.4.5 annual line 50 "Housing" (DHSGRC annual) over line 1 PCE (DPCERC annual); also line 49 "Housing and utilities" (DHUTRC) annual and quarterly | 1929 .. 2025 (quarterly detail 1959Q1 .. 2026Q3; monthly housing in 2.4.5U line 153, 1959-01 .. 2026-10) | years to 2024 (Y known by June of Y+1; rows 1947-01 .. 2025-08) | **yes** | **no**; housing services were also re-measured in comprehensive revisions (wide-59's note) |
| **W102** `public-capital` (wide-61) | 3.9.5 quarterly line 3 "Gross investment" (A782RC) over Fixed Assets 7.1 line 1 "Government fixed assets" (government net stock, yearend) | 1947Q1 .. 2026Q3; 1925 .. 2025 | quarters from 1947 and yearend stocks to 2024 (dose from 1947-10; rows 1956-05 .. 2025-08) | **yes**; the stock is in billions here (the P8 copy was in millions: a constant in ln, no effect on b, t or rank, wide-61) | **no**; and before the 1996 comprehensive revision government investment was not published apart from consumption at all (wide-61's note, `[memory]` there), so no source can give an as-known dose for those years |
| W101 `invest-rate` (wide-61; **not held**: its gate is as known from the Philadelphia Fed vintages; BEA fed only its shown cells) | 1.1.5 lines 1 and 9 (A191RC, A008RC), 1.1.6 line 1 (A191RX), 1.1.6 line 9 / 5.3.6 line 2 (A008RX), Fixed Assets 4.1 line 1 | nominal 1947Q1 .. 2026Q3; real GDP 1947Q1 ..; **real nonresidential investment only from 2007Q1**; private stock 1925 .. 2025 | shown cells over 1965 .. 2025 | nominal cells yes; **the real-investment cell only from 2007** (the interactive table shows chained-dollar components only from 2007; BEA's note: chained dollars = quantity index x 2017 value / 100, so the quantity-index tables 1.1.3 / 5.3.3 would give the earlier years; not fetched) | not needed (the gate's dose is as known from the Philadelphia Fed) |

**What this means for a rebuild.** A rebuild lane can now build W48, W96, W97 and W102's doses
from primary BEA tables with gate-power-2's or the gates' own code. Because the BEA vintage is the
one the gates read, a rebuilt t may come close to the recorded t. Whether it meets the cure bar
(the same t within 1e-10 on the same rows) depends on how the P8 copies rounded, scaled and
spliced. Only that lane can check it, and it must not read the P8 copies to do so (P8-origin
rule) unless it is reproducing that gate under the flag. W48's splice is the most likely source
of a difference.

## 4. Limits

- **One vintage.** The interactive tables serve today's numbers only, so no row gets an
  as-known dose here. BEA's own archive of past releases sits under `apps.bea.gov/histdatacore/`
  (robots allows it). It was not opened (out of this brief), so whether it holds the vintages
  these rows need, and in what form, is unknown.
- **Underlying detail** tables (2.4.5U, 1BU, 1AU2) are presented by BEA apart from the
  published NIPA tables, with a caveat that they rest on less complete source data `[memory]`;
  the tables' own notes read here do not say this.
- The JSON answers carry no BEA series codes. Lines are tied to the P8 ids by their labels and
  frequency only (A782RC through 3.9.5's footnote 2; the others by their standard labels).
- Values were not compared with the P8 copies (not allowed for this lane).

## Follow-ups

- WIDER (rebuild lane): rebuilt rows W48-rb, W96-rb, W97-rb and W102-rb on these tables with
  held-rows-rebuild-1's method. For W48, the splice rule goes on the card first. These rows still
  use today's vintage: they are rebuilt rows, not as-known cures.
- WIDER (fetch lane, small): BEA's release archive `apps.bea.gov/histdatacore/`. Read its pages
  and terms, then check whether it holds past vintages of 2.6, 2.4.5, 3.9.5 and the inventory
  tables. This is the only BEA route to as-known doses for these rows.
- DEEPER (small fetch, only if a lane needs W101's real-investment cell before 2007): NIPA 1.1.3
  and 5.3.3 (quantity indexes) through the same route.

## Rows in `tries.md`

One note row (no gate, no outcome, no count change).
