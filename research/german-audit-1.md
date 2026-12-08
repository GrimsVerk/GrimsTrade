# german-audit-1: the 1870-1914 German share database records almost no exits (143 firm endings in 44 years, none of the 1870s crash failures) and gives no reason for 73% of the few it has; NO-GO for a momentum card, sketch `german-mom-1871` parked

Lane `german-audit-1`, 2026-12-08 (UTC). Branch `german-audit-1` (from `german-lit-1`, PR #432,
whose checklist this lane runs). Coverage and structure statistics only: **no return, momentum,
reversal, dividend-yield sort or any signal-vs-return statistic was computed, and no price row
was printed.** No card, no gate, no tries row. Nothing fetched: the files were downloaded by hand
by the owner; no request went to the database's host. Nothing deleted.

Data: "Historische Geld- und Kapitalmarktdatenbank, Center for Financial Studies (compiled by
Eube and Weigt)", Goethe University repository, CC BY-SA 4.0. Six exchange workbooks, the notes
file and two description files under `<cache_root>/manual-2026-12-08/goethe-de/`. No data file
and no firm-level derived table is committed (owner rule 2; ShareAlike would bind it too).
Derived files (notes text, exits list, `audit.json`) sit in `<cache_root>/german-audit-1/`.

Code: `research/lib/germanstocks.py` (parser plus audit), tests `tests/test_germanstocks.py`
(9, synthetic sheets and notes, offline). One run, about 2 s:
`uv run python -I research/lib/germanstocks.py audit <cache_root>/manual-2026-12-08/goethe-de <cache_root>/german-audit-1`
(the notes text is made first with `pdftotext -layout Anmerkungen.pdf anm_layout.txt` in the
output folder).

## In plain words

The question was whether this database is clean enough to test momentum (buy last year's
winners, sell the losers) on German shares before 1900. It is not. The database barely records
firms that disappear. Of 1,275 firms, only 143 stop being quoted before June 1914, and only 5
of those stop in the 1870s. Yet a published count of Berlin share issues finds that half of the
firms that came to market in 1872 failed within five years. In this database, none of the 141
Berlin firms first quoted in 1872 stops within five years. So the firms that failed in the
1873 crash are simply not in it: the data are built mostly from firms that survived. For the
few firms that do disappear, the notes give no reason for 73% of them. Momentum's losers are
exactly the firms most likely to vanish, so a momentum test on these data would be biased in a
direction we cannot bound well. The checklist's own rules say: no card. The sketch is parked.

## Go / no-go (rules fixed in `german-lit-1.md` before any value was looked at)

| Rule | Result | Pass? |
|---|---|---|
| B4: a start month with at least 100 eligible firms in every month to 1899-12 | 1888-01 (minimum 83 eligible in 1877-1899; under 100 in 1880-81 and 1887) | passes, but the primary window shrinks to 12 years |
| B5: 1872 Berlin cohort ending within 5 years at least 25% (benchmark: half failed) | **0 of 141 (0%)** | **fails**: survivor-biased; window would move to 1884-01 |
| B5 repeat: 1870-83 cohort at least 20% (benchmark 40%) | **0 of 224 (0%)** | **fails** |
| C5: class-9 (no recorded outcome) share of exits at most 50% | **104 of 143 = 72.7%** overall; 24 of 37 = 64.9% for exits in 1877-1899 | **fails** (over 50%: "cannot carry a momentum card") |
| C8: blind second-pass agreement at least 80% | 20 of 20 (100%) | passes |
| A3 / A4: price unit and Stückzinsen rule settled | unit settled except 9 series in Mark per share (listed); dividend year and Stückzinsen **not** in the shipped documents | **not settled** |

**Verdict: NO-GO.** Three of the five go conditions fail (B5, C5, A4). The most important finding
is B5, not C5: the problem is not only that exits lack outcomes, but that the exits are missing.
Firm endings per period: 1870-1875 4, 1876-1883 6, 1884-1896 21, 1897-1914 112 (the last mostly
mergers and takeovers of 1910-1914 plus series ending near the stop). Burhop, Chambers and
Cheffins (2016) count 101 failed Berlin IPOs of 1870-83 within five years. Even the later
cohort, where they find 91% five-year survival, shows 0 of 190 endings here. Moving the window to
1884 (B5's fallback) does not cure it. Of the 831 firms quoted before 1900, 717 (86%) are still
quoted in 1914.

Not run, as the checklist says for a no-go: no card, no return of any kind, no delisting-return
calculation. The delisting sensitivity range (I2) stays as fixed: base (class 3 and 4 at the
last price, class 5 at -100%, class 9 at -30%), optimistic (3, 4, 9 at 0%, 5 at -50%),
pessimistic (3, 4 at -30%, 5 and 9 at -100%), classes 2 and 6 at their documented terms. It
would apply to 143 exits, 104 of them class 9; it cannot repair firms that are not in the data.

**Lead's calls (Desktop lead 2026-12-07, at review 2026-12-08):** NO-GO accepted; the sketch
`german-mom-1871` stays parked. It is reopened only with a source for the failed firms of the
1870s and 1880s (a hand collection joined to these prices, see "What would change the verdict").
The Leipzig June-1914 gap (H2: 107 series in 1914-06, none in 1914-07) is noted for any future
use of these files. Fresh review re-ran B5 and C5 from the files with this code (same numbers,
`audit.json` byte-identical) and an independent raw `xlrd` scan: every text cell has the shape
digits-comma-digits and converts, no placeholder column holds a value, no data row is skipped,
and all 145 Berlin columns first quoted in 1872 hold at least 24 month-ends in 1873-1877, so
the 0% is not a parser artefact.

## Results by checklist item

### A. Intake

- **A1.** All nine files re-hashed against the owner's `MANIFEST.txt`: all match (sha256). The
  second copy of `datadescr.doc` named in the checklist is not in the folder; the manifest lists
  one copy. Nothing moved, renamed or deleted.
- **A2.** Licence CC BY-SA 4.0 (manifest and repository page); cited above.
- **A3.** Price basis settled by the description (traded month-end prices within two exchange
  days, else blank; percent of par after 1875; earlier quotes converted). Series whose notes say
  quotes switch to Mark per share ("Mark/Stück", "M/Stück"): 9 name codes (AVZWICK, BOCKAG,
  DEULEBEN, FORTSCHR, FRIEDEN, HILBANK, INDUNTER, NEUSS, TEUTONIA), mostly liquidation quotes.
  The year a row-88 dividend belongs to (profit year or payment year) is stated nowhere in the
  description, the layout note or the notes file (0 mentions of "Geschäftsjahr"). Open.
- **A4.** Stückzinsen: no word in any of the three documents. Open (library route to Eube 1998
  or Weigt 2005, or a contemporary exchange rule).
- **A5.** Parsed with `xlrd`: 1,843 columns (Berlin 939, Frankfurt 326, Hamburg 195, Köln 126,
  Leipzig 156, München 101); 1,834 kept after A6; 1,691 hold at least one price. Price
  firm-months (all exchanges, cross-listings counted per exchange): 376,913 (Berlin 201,400,
  Frankfurt 60,140, Hamburg 27,708, Köln 36,458, Leipzig 30,279, München 20,928), against the
  description's "ca. 300.000 Kurse" and "1831 Titel". Text cells: 34,167, all of the shape
  digits-comma-digits (Berlin only), all converted; no other text cell; no zero or negative
  price; every MONAT value is 1-12, 77, 88 or 99.
- **A6.** Dropped, all holding no value: `BE`, `BA`, `LG` (bare headers) and four placeholder
  columns (three `XXXXXXXXXX`, one `HSXXXXXXXX`, in the Köln and Hamburg workbooks). The
  repeated München codes `MPMANZ` and `MPLITHART` have their prices in disjoint months in the
  two copies (0 overlapping months; 312 and 284 months in one copy only); the first copy is kept
  and the second's months are not merged in this audit (a card would merge them). No code's
  industry letter differs from its sheet's (München's insurance sheet is spelled "Vesicherung"
  and was not checked).

### B. Universe and coverage

Series with at least one price per year, by exchange, and deduplicated firms (by name code):

| Year | Berlin | Frankfurt | Hamburg | Köln | Leipzig | München | Firms | Price months (all) |
|---|---|---|---|---|---|---|---|---|
| 1871 | 0 | 19 | 8 | 0 | 9 | 5 | 21 | 373 |
| 1872 | 146 | 22 | 16 | 70 | 11 | 12 | 200 | 2,640 |
| 1875 | 182 | 35 | 20 | 62 | 25 | 15 | 259 | 3,275 |
| 1876 | 188 | 36 | 18 | 57 | 27 | 16 | 261 | 3,782 |
| 1880 | 208 | 48 | 24 | 69 | 35 | 14 | 295 | 4,100 |
| 1885 | 230 | 61 | 42 | 73 | 47 | 22 | 357 | 5,126 |
| 1890 | 320 | 114 | 64 | 72 | 70 | 42 | 515 | 7,603 |
| 1895 | 379 | 137 | 75 | 73 | 85 | 51 | 595 | 8,748 |
| 1900 | 549 | 194 | 91 | 83 | 100 | 76 | 817 | 11,562 |
| 1905 | 670 | 214 | 102 | 82 | 113 | 84 | 951 | 13,657 |
| 1910 | 826 | 234 | 112 | 81 | 120 | 87 | 1,105 | 16,264 |
| 1913 | 896 | 224 | 111 | 82 | 112 | 85 | 1,144 | 16,908 |

- **B1.** Firm entries (first quote anywhere) per period: 1870-75 270 (174 in 1872), 1876-83
  89, 1884-96 341, 1897-1914 575. Endings (last quote anywhere more than 3 months before
  1914-06): 4, 6, 21, 112. Full per-year counts in `audit.json`.
- **B2.** Firms with a home-exchange price per month: 1870 at most 1; 1871 12-21; 1872 89-185;
  1873 199-223; 1874 64-239; 1875 172-240; 1876 237-249.
- **B3.** Eligibility as coded: holding month t is eligible when the 13 month-ends t-13..t-1
  are all valid after E2 (the 12-1 window and the holding month's starting price; the holding
  month's own price is not required, so survival is not looked ahead), using month-ends from
  1875-12 on. Berlin firms by first Berlin quote: 224 in 1870-83, 190 in 1884-96, 468 in
  1897-1914 (IPO benchmark 251, 161, 407; the 1870-83 figure here includes firms listed before
  the data start).
- **B4.** Eligible firms in January: 1877 102, 1880 97, 1884 172, 1887 94, 1888 177, 1890 223,
  1895 350, 1899 475, 1905 590, 1910 755, 1914 843. First month from which every month to
  1899-12 has at least 100: **1888-01**. Minimum over 1877-1899: 83.
- **B5.** See the table above: 0% against benchmarks of 50% and 40%.
- **B6.** 831 firms quoted before 1900; 717 of them (86%) quoted to 1914.

### C. Exits and terminal outcomes

143 firm-level exits (last quote on any exchange before 1914-03, so a gap of up to 3 months
before the stop is not an exit; C4). Classes by keyword search of each firm's notes block, rules
of C1, fixed vocabulary in the code:

| Class | 1870s | 1880s | 1890s | 1900s | 1910s | All |
|---|---|---|---|---|---|---|
| 2 merger with terms | 0 | 0 | 2 | 2 | 2 | 6 |
| 3 merger without terms | 0 | 0 | 0 | 3 | 4 | 7 |
| 4 liquidation | 0 | 2 | 0 | 3 | 5 | 10 |
| 5 bankruptcy | 0 | 0 | 1 | 3 | 0 | 4 |
| 6 nationalised / city purchase | 0 | 5 | 3 | 4 | 0 | 12 |
| 9 no recorded outcome | 5 | 9 | 15 | 25 | 50 | 104 |
| Class-9 share | 100% | 56% | 71% | 63% | 82% | **73%** |

- **C1.** 33 of the 104 class-9 exits have no notes row at all; 71 have one with no reason (12
  of those say only "Notiz eingestellt" or "Einstellung der Notiz"; many give only the quoted
  years, an entry date or capital changes). Class 1 (rename) and class 8 (reorganisation with
  the series continuing) do not occur among exits by construction (the series did not continue).
  Dated note: the keyword vocabulary was widened once, after reading the free text of the
  first pass's class-9 exits and before C8 ("durch die Stadt", "Konkours", "Verschmelzung",
  "Rückzahlung", "Verkauf des Gesellschaftsvermögens"; the first pass dropped keyword lines whose
  year was more than two years from the exit). This moved class 9 from 118 to 104 of 143. No
  price or return was involved. In 7 exits the keyword line's nearest year is more than three
  years from the last quote (kept as classed).
- **C2.** By home exchange, class 9 of all exits: Berlin 19 of 25, Frankfurt 14 of 30, Hamburg 38
  of 43, Köln 13 of 15, Leipzig 18 of 24, München 2 of 6. Railway exits 1879-1884: 4 class 6
  (nationalised), 3 class 9.
- **C3/C4.** Terminal-value rules kept as fixed; not applied (no returns). Interior gaps of more
  than 3 months inside home series: 1,592 (these are blanks, not exits, and break eligibility).
- **C5.** 72.7% overall, 64.9% in 1877-1899 (37 exits): over the 50% stop.
- **C6.** Mergers (class 2 plus 3) among pre-1897 exits: 6.5% (under the 30% re-read trigger).
- **C7.** 1873-1879: 5 exits, all class 9. Home series that end while the firm stays quoted on
  another exchange (class 7 at series level): 13.
- **C8.** 20 exits drawn with a fixed seed (20261208) and re-classified blind by a second agent
  from the notes text alone: 20 of 20 agree (14 class 9). The second pass flagged two borderline
  cases (a merger whose only price term belonged to an earlier event, classed 3 by both; a
  railway nationalised two years before its last quote, classed 6 by both).

### D. Cross-listed duplicates

- **D1.** 1,275 firms with prices: 1,010 on one exchange, 202 on two, 41 on three, 11 on four,
  7 on five, 4 on six. Of the 265 multi-exchange codes, 156 go to the review list: dividends
  disagree in some overlapping year for 118 (the rule asks for agreement in all years), capital
  agrees in under 90% of overlapping years for 88, the industry letter differs for 22. The search
  for one firm under two codes (slash codes, renames) was not run (moot after the no-go).
- **D2.** Home exchange (Berlin if quoted there in at least half of the firm's listed months,
  else the exchange with most month-ends): Berlin 850, Frankfurt 132, Hamburg 96, Leipzig 91,
  München 62, Köln 44.
- **D3.** Primary rule as fixed (no filling from other exchanges); no filled variant built.
- **D4.** 98,151 firm-months quoted on two exchanges (all pairs): in 6.9% the absolute log price
  ratio exceeds 5%; 32 firms exceed it in more than a quarter of their shared months (to check
  for a wrong match or a different share line before any use).
- **D5.** Share-line words in the notes: "Vorzugs"/"Vz.Akt" 12, "Lit. A/B" 9, "Prioritäts" 0,
  "Genuss" 0, "junge Aktien" 0.
- **D6.** Notes rows matched to a price code: 1,053; firms with prices but no notes row: 222;
  exchange marks in the notes row differ from the exchanges with a price column for 92 codes.

### E. Stale prices

- **E1.** Month-ends equal to the previous month-end, all series: 10.2%. By exchange (1870s /
  1880s / 1890s / 1900s / 1910s): Berlin 9.9 / 7.5 / 5.4 / 4.5 / 4.7%; Frankfurt 10.5 / 9.8 /
  8.5 / 11.1 / 10.9%; Hamburg 7.9 / 12.0 / 17.0 / 15.6 / 13.1%; Köln 27.5 / 29.6 / 30.9 / 24.8 /
  22.3%; Leipzig 14.9 / 14.4 / 15.1 / 12.5 / 13.4%; München 24.0 / 9.2 / 13.4 / 11.9 / 15.2%. By
  market-cap tercile (home series, price times capital, per year): small 15.2%, mid 8.2%, large
  5.5%. Runs of equal month-ends (length: count): 2: 19,188; 3: 3,666; 4: 1,231; 5: 558; 6: 318;
  7-12: 469; 13-24: 30; 25 or more: 7 (longest 80).
- **E2/E3.** The E2 rule (runs of 3 or more, and firm-years more than half stale or blank over
  the firm's listed months) removes 24,737 of 287,359 home firm-months (8.6%): Berlin 4.0%,
  Frankfurt 11.8%, Hamburg 19.7%, Köln 32.7%, Leipzig 15.8%, München 13.7%. By decade: 1870s
  2,775, 1880s 3,967, 1890s 6,524, 1900s 7,787, 1910s 3,684.
- **E4.** After E2, 4.0% of eligible firm-months in 1877-1899 have a formation price equal to the
  month before (under the 20% trigger).

### F. Dividends

- **F1.** 26,631 home firm-years with a price: 21,396 with a row-88 value, 5,235 without; no
  zero dividend recorded anywhere (so a passed dividend may be stored as blank, against Burhop
  and Selgert's "almost always paid": unresolved); 280 values above 50 (percent of par); 508
  dividend years with no price that year.
- **F2-F4.** Not settled (A4 open, no payment month or fiscal-year information in the files).
- **F5.** Dividend coverage of home firm-years (1870s / 1880s / 1890s / 1900s / 1910s): Berlin
  73 / 87 / 94 / 88 / 67%; Frankfurt 63 / 90 / 94 / 89 / 72%; Hamburg 33 / 48 / 63 / 76 / 69%;
  Köln 27 / 40 / 76 / 80 / 54%; Leipzig 75 / 80 / 78 / 89 / 65%; München 27 / 76 / 78 / 84 / 72%.
  (The 1910s include 1914, whose dividends would be paid after the stop.)

### G. Capital changes and price breaks

- **G1/G4.** Capital-change rows in the notes (year plus signed change plus new capital): 2,110;
  "Zusammenlegung"/"zusammengelegt" 61; rows with a subscription ratio and an issue price: 26
  (most rights issues give the price without the ratio). Price series adjustment for rights
  issues: not determinable from the files; not done.
- **G2.** Home firm-months with an absolute monthly log price change above 0.7: 88; 36 have a
  note dated in that or the prior year, 52 do not (count only; the months were not looked at).
- **G3.** Capital recorded for 97.9% of home firm-months (so market cap is available for size
  terciles).

### H. War stop and calendar

- **H1.** Kept as fixed (last holding month 1914-06).
- **H2.** Series quoted in 1914-05 / 06 / 07: Berlin 859 / 859 / 846; Frankfurt 213 / 213 /
  210; Hamburg 82 / 79 / 67; Köln 81 / 80 / 69; Leipzig 87 / **107** / **0**; München 81 / 80 /
  57. Five series hold values after 1914-07 (Berlin 3, Hamburg 2). Leipzig's jump in June and
  empty July need a look before any use of June 1914.
- **H3.** The files store month and year only; the day of each month-end quote cannot be checked.

### I. Survivorship summary

- **I1.** Exits by class, decade and exchange: tables above. Class-9 share 72.7%; B5 0% against
  50%; firms that vanish with no recorded outcome: 104 of 1,275 firms (8.2%), but the larger
  gap is the failures that never entered the database (B5).
- **I2.** Sensitivity range fixed as listed under the verdict; not computed.

## What would change the verdict

Only a source that adds the missing failures: a firm list of the 1870s and 1880s (e.g. Saling's
yearly handbooks or the Berlin IPO database of Burhop, Chambers and Cheffins) joined to these
prices, with each lost firm's last quote and outcome. That is a hand-collection project, not a
lane. A momentum test on this database as it stands, even after 1900, would rank survivors; for
1900-1914 Braggion, Driessen and Moore (2025) already did it on other data.

## Rules followed

- No request to the database's host or any other host; the owner's hand-downloaded files only.
- Counts, shares, date ranges and run lengths only; no return, signal or signal-sorted
  statistic; no price row printed (the notes' free text, which holds terms of exits, was read
  for classification).
- No data file committed; derived files outside the repo. Nothing deleted. CPU: one process at a
  time, about 2 s per run, a few hundred MB.

## Follow-ups

- PARKED: `german-mom-1871` (reason above). Not to be reopened without a source for the missing
  failures.
- WIDER (only if the lead wants it): the same survivor problem kills dividend-yield and 60-1
  reversal sorts on these data; an index-level question (e.g. the Eube-Weigt market index) does
  not need firm exits but inherits the same survivor bias in its constituents.
