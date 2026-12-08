# insider-tell-1 card: does aggregate net buying by US corporate insiders (SEC Form 4 filings, dated by filing) forecast the US market's excess return? Gate W107 `insider-tell` (wide-56 M5)

Lane `insider-tell-1` (WIDER, desktop lead 2026-12-07; wide-56's M5, score 4, unparked
2026-12-07), written 2026-12-08 (about 00:45-01:00 UTC), **before any SEC data file was
downloaded and before any dose or dose-outcome number was read or computed**. Gate id **W107**
(given to this lane by the lead, 00:50 UTC).

## What was read before this card (no data values)

- `www.sec.gov/robots.txt` (read 2026-12-08 via a web reader): one group `User-agent: *`; no
  crawl delay; disallows `/admin/`, `/search/`, `/cgi-bin`, `/Archives/bin`, `/Archives/etc`,
  `/Archives/usr`, `/node`, user pages and a few files; allows `/Archives/edgar/data`. The data
  set path `/files/structureddata/data/insider-transactions-data-sets/` is not disallowed.
- SEC "Accessing EDGAR Data" (`/search-filings/edgar-search-assistance/accessing-edgar-data`):
  "Current max request rate: 10 requests/second."; "Please declare your user agent in request
  headers: Sample Company Name AdminContact@<sample company domain>.com"; "please use efficient
  scripting ... Download only what you need and please moderate requests to minimize server
  load."; "The SEC does not allow botnets or automated tools to crawl the site."
- SEC developer resources (`/about/developer-resources`): "Current guidelines limit each user to
  a total of no more than 10 requests per second"; "we reserve the right to block IP addresses
  that submit excessive requests"; "The SEC does not allow "unclassified" bots or automated tools
  to crawl the site."
- SEC privacy and security policy (`/privacy`): the same 10 requests/second "regardless of the
  number of machines"; "Information presented on sec.gov is considered public information and may
  be copied or further distributed" "without the SEC's permission" (asks for citation of the SEC
  as the source; the seal, logos and EDGAR trademark need a licence).
- The data set page (`/data-research/sec-markets-data/insider-transactions-data-sets`):
  quarterly zips `{YEAR}q{N}_form345.zip` from **2006 Q1** to 2026 Q3, about 7.5-16.5 MB each;
  filings received after 5:30 pm Eastern on a quarter's last business day go into the next
  quarter. Disclaimer: "we cannot guarantee the accuracy of the data sets ... it is not a
  substitute for such filings."
- The data set readme (`/files/insider_transactions_readme.pdf`, text extracted): tab-delimited
  UTF-8 tables; `SUBMISSION` (ACCESSION_NUMBER, FILING_DATE DD-MON-YYYY, DOCUMENT_TYPE 3, 3/A, 4,
  4/A, 5, 5/A, issuer fields), `NONDERIV_TRANS` (ACCESSION_NUMBER, TRANS_DATE, TRANS_CODE,
  TRANS_SHARES, TRANS_PRICEPERSHARE, TRANS_ACQUIRED_DISP_CD, ...), `REPORTINGOWNER` and others;
  "XML data submitted from January 2006 through current period".
- Cached, no download: French factors monthly and daily (`snaps.FRENCH_PIN`). **No Yahoo file;
  no request to any Yahoo host.**

**Access plan (follows the clauses above).** One quarterly zip per request, 2006q1 .. 2025q3 (79
files, about 0.8-1 GB, under the lane's 2 GB), at most one request every 2 seconds (0.5/s, a
twentieth of SEC's limit), skipping files already cached; User-Agent "GrimsTrade research
<contact>" where the contact is the project address read only from `<private_dir>/contact.toml`,
key `contact_email` (`docs/DECISIONS.md`, 2026-12-07); the fetch fails with a clear error naming
the missing file or key and never prints, logs or stores the value. Raw zips go to
`<cache>/sec/insider-tell-1/2026-12-08/` (manifest line: path, URL, size, SHA-256; no header),
never committed. The 2025q3 file is read only up to filing date 2025-08-31.

## Mechanism and economic channel (F1 waived for information-class lanes; the channel instead)

Signals intelligence reads intent from traffic volume without reading content: here the "traffic"
is the count of insiders' own open-market trades. Officers, directors and large holders see their
firms' orders, margins and pipelines before the market does; summed across thousands of firms,
their net buying is a read of the coming cash flows of the whole corporate sector, and they trade
with their own money. Aggregate net insider purchases forecast the market's return over the next
months (Seyhun, J. Business 1988 and 1992; Lakonishok and Lee, RFS 2001, aggregate net purchase
ratio; `[memory]`). Part of the effect is contrarian timing: insiders buy after prices fall (Jiang
and Zaman, 2010 `[memory]`), so the market's own past return and volatility are controls and the
claim is the part beyond them. **Claim: the higher insiders' net purchase ratio over the last
three filing months, the higher the US market's excess return in the month after it is known
(b > 0).** F2: the dose counts trades, it is not a price; but insiders react to prices, hence the
controls (c12, c1, rv) and earlier-dose calendars.

## Dose (frozen)

- **Filings.** From `SUBMISSION`, filings with DOCUMENT_TYPE exactly `4` (original Form 4s;
  amendments 4/A and the annual Form 5 are excluded: late or corrective), deduplicated by
  ACCESSION_NUMBER, each dated by its **FILING_DATE** (when the market could know it), not by any
  transaction date.
- **Counts.** For filing month f: P(f) = number of those filings with at least one row in
  `NONDERIV_TRANS` with TRANS_CODE `P` (open-market or private purchase); S(f) = number with at
  least one row with TRANS_CODE `S` (open-market or private sale). A filing with both counts in
  both. Counting filings (insider-firm trade reports), not rows (one trade split into many fills)
  and not dollars (dominated by a few large holders' sales).
- **D(m)** = (sum P - sum S) / (sum P + sum S) over filing months m-2, m-1, m (Lakonishok and
  Lee's net purchase ratio; wide-28's three-month dose window). All three months must have
  filings. Bounded in [-1, 1]; no trailing baseline in the gate (the trailing-window form is a
  shown cell). Defined from 2006-03.

## Design (wide-28 / wide-59 monthly timing, as W97-W102)

- Row m enters at the **end of month m+1** (filings through month m, one more month of delay
  than strictly needed). **Outcome** y(m) = French Mkt-RF (%) of month m+2 (h = 1).
  **Controls** c12 = sum of Mkt-RF over m-10 .. m+1; c1 = Mkt-RF of m+1; rv = ln of the summed
  squared daily Mkt-RF over m-1 .. m+1; constant. **NW t, 2 lags.**
- **Earlier-dose calendars: k = 13, 14, ..., 52 months (40).** A deviation from wide-28's k = 25,
  27, ..., 103, fixed here before any number, because the data sets start in 2006: k up to 103
  would leave about 130 gate rows (2014-10 on); k up to 52 leaves about 180 (2010-07 on, as
  wide-28's 182). k >= 13 keeps every shifted three-month window a full year away from the true
  one. The protocol's own family (k 25..103 on the rows where all of it is defined) is a shown
  cell.
- **Surrogates.** 40 (`gatenull2.surrogate_doses`) of D on its full monthly series, IAAFT if
  abs(end - start) / SD > 1, else phase; **gating if the dry run's lag-1 acf of D >= 0.8**; the
  other family shown.
- **Rows.** m from **2010-07** (the first m with D(m - 52) defined) to **2025-08** (French data
  read to 2025-10; no filing after 2025-08-31 read; train only). Seed **5707**. Mid-sample regime
  cut **2018-02-01** (`gatenull6`, predicted sign +1).
- **Pass (all).** b > 0; NW t >= +2; rank of t <= 2 of 41 earlier-dose calendars (most positive
  = 1); rank <= 2 of 41 surrogates when gating. Kill-only against the family bar (smallest rank p
  1/41 = 0.024 cannot reach 0.10 / N). Single-series gate: #284's S-null kill does not apply.
- **Dry run** (printed and pushed before the real run): monthly Form 4 filing counts by year
  (coverage), D's coverage, SD, acf1, end gap, family, rho_k for every k, corr(D, c12), corr(D,
  rv), the regime line, the smoothing screen. No dose-outcome fit.
- Machinery: `wide55.Gate` / `run_gate` / `dose_head` / `cell`, `wide28.build` / `fit`,
  unchanged.

## Shown cells (not gating; reported in the result and the tries row only)

1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12.
2. Value-weighted ratio: (value of P rows - value of S rows) / (sum), value = TRANS_SHARES x
   TRANS_PRICEPERSHARE over the code-P / code-S rows of the same filings (rows without a price
   skipped), three filing months.
3. One filing month (m only) instead of three.
4. Against its own trailing window: D(m) minus the mean of the one-month ratio over filing
   months m-26 .. m-3 (24 months).
5. No controls.
6. All dose rows 2006-03 .. 2025-08 (includes the 2008-2009 buying burst; no shifted null).
7. Without rows 2020-02 .. 2020-06 (the pandemic buying burst).
8. The protocol's earlier-dose family k = 25, 27, ..., 103 on the rows where all of it is
   defined (2014-10 on): b, t and the rank of t.

**No replication fixed** (no insider series for another market in reach). A pass would stand as
"kill-only pass, unreplicated".

## Tries

One row in `research/tries.md` (kind `note`, as wide-55 to wide-61), plus a pick note and a count
note. Shown cells go in the gate row and the results file, not as separate tries.

## Guesses (before any number)

acf1 about 0.85 (overlapping three-month windows), so gating; end gap below 1 (phase family) or
just above; corr(D, c12) clearly negative (insiders buy after falls); t between -1 and +1.5;
P(pass) 4%: the literature's samples end before 2000 and the post-2000 aggregate effect is
reported weaker `[memory]`, and the gate rows start after the 2008-2009 burst.

## Counting (proposal; the lead decides)

- **W107: proposed new mechanism** (insiders' private information about the corporate sector's
  cash flows, read from their own-money trades; no gate read insider trades). Reviewer option:
  W46 `ipo-heat`'s mechanism (insiders' market timing, there through issuance by firms).
- Count carried in (`gate-null.md` on `main` at launch, recounted): **137 mechanisms, 29 tested
  by a strategy, none passed; 100 gates, six kill-only passes (W32, W36, W45, W53, W73, W99);
  bar 0.10 / 137 = 0.00073.** (W105, W106 are held by parallel lanes and may land first.) As
  proposed: +1 mechanism, +1 gate.
- Do not redo after the fact: no other windows, counting rules, forms, horizons, scalings, delays
  or calendars once W107's number is seen; shown cells are shown, not gates.
