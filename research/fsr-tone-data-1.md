# fsr-tone-data-1: step-1 data check for `fsr-tone-xc`

**Verdict (plain words).** The data exist but are scattered: of 71 central-bank hosts for the 70
JKP markets (plus the euro-area central bank), 26 cannot be touched by an agent (2 Tier 1, 24 Tier
2), 21 have robots and terms that look usable, and the other 24 need a terms reading or ruling first.
The fixed dictionary is open (Federal Reserve Board, public domain: 391 words). The **re-test guard
is not settled and leans to fail**: the earlier W105-mechanism gates are weak (best 0.05 at IR
0.30), so "twice the best" is easy, but 0.70 needs N_eff >= 181, and a panel of FSR tones reaches
that only if the cross-market correlation of the dose c is below about 0.07 (40-70 markets over
the 16 unseen years; below 0.02 with the 14 or so markets usable by script today). FSR tone follows the global financial cycle, so c is likely
higher. c can only be measured on the texts (dose only). No text measure, no outcome read.

Lane `fsr-tone-data-1`, 2026-12-09. Kind: WIDER, step 1, new data source. No text measure is
computed and no outcome is read in this lane.

## Plan (fixed and pushed before any host was fetched)

The idea (`research/ideas-hunt-6.md`, rank 1): the tone of a central bank's financial stability
report (FSR) predicts the local stock market over the following weeks. The lead counted it under
W105's mechanism (policy-news drift), so a gate is a re-test of a dead mechanism and needs the
re-test guard (`docs/DECISIONS.md`, 2026-12-09) before any card.

1. **Universe, fixed from JKP coverage only.** JKP country market returns, daily, value-weighted
   (`data-wide-3/jkp/2026-12-08`, structure read under the audit hook: first and last date and the
   number of days per location; no return read). A market is in if its daily series starts on or
   before 2000-12-31, runs to at least 2025-06-30, and has at least 5,000 days. Result: **70
   markets**. Each market's central bank is one host; the euro-area markets also get the euro-area
   central bank's host as a second source (its FSR covers the whole area).
2. **Per host, before any other request**: robots.txt (saved with sha256 under the cache root;
   checked to be the real file, not a redirect or block page), then the host's terms / legal
   notice. Tier by the CoS rules: Tier 1 = robots names Claude or AI agents with a Disallow on
   the paths we need (or all); Tier 2 = generic `User-agent: *` Disallow /, or the host refuses
   scripts (403 / bot check). Tier 1: the owner by hand only. Tier 2: a CoS browser item, no
   agent access. Hosts whose terms forbid automated access: a CoS browser item too.
3. **Archive index pages only**, on hosts that are allowed by robots AND terms: the number of
   FSRs and their publication dates by year. No PDF bulk download; at most two pilot PDFs from one
   allowed host, to check that text extracts (page count and extractable-character count only; no
   word counted).
4. **Dictionary**: the source and licence of the fixed published FSR dictionary (Correa, Garud,
   Londono and Mislang). Dictionary word counts only, no language model (owner's text rule).
5. **Re-test guard**: every earlier gate under W105's mechanism in `research/gate-null.md`, with
   analytic power at IR 0.30 (P = Phi(IR x sqrt(N_eff) / 1.08 - z), z of the current mechanism
   bar) and gate-power's simulated power where an open row gives one; then the planned panel's
   N_eff (reports x markets, capped by years x M_eff; the cross-market correlation c is ASSUMED
   and stated as such) and whether its power is >= 0.70 AND >= twice the best earlier gate.

Hosts whose status is not ruled are named only in a private lane file (the chief-of-staff
private folder); this record uses counts and plain words.

## 1. Hosts: robots and terms (counts; host names in the private lane file)

Robots: one request per host (`research/lib/fsrtonedata1.py robots`, host list from the private
folder, generic User-Agent, no contact), 71 hosts, copies and sha256 manifest under
`<cache root>/fsr-tone-data-1/robots/2026-12-09/`. Each copy was checked to be the real file
(status 200, not HTML, a `User-agent` line); one real file served as text/html was read by hand.
Terms and FSR archive index pages of the 45 robots-open hosts were read by four web-fetch helpers
(HTML pages on the same host only, no PDF, at most 6 pages per host, crawl delays kept); the
helpers stopped at once on any refusal or bot check.

| Status | Hosts | What it means |
|---|---:|---|
| Tier 1: robots names Claude / Anthropic agents with Disallow / | 2 | owner by hand only |
| Tier 2: generic `User-agent: *` Disallow / | 3 | CoS browser item, no agent access |
| Tier 2: refuses scripts or no real robots file (403 / 418 / 503, bot challenge, HTML page instead of robots, TLS or DNS failure; not retried, TLS never bypassed) | 19 | CoS browser item (save robots.txt and the legal notice) |
| Tier 2: robots open, but the home page answered with a bot check | 2 | CoS browser item |
| Robots open (or no robots file) and terms allow reuse with the source named, no clause on automated access (quoted in the private file) | 21 | usable by script once the CoS rules the terms; 2 are CC BY 4.0, 6 limit use to non-commercial |
| Robots open; terms read only in part or by paraphrase | 4 | re-read verbatim |
| Robots open; terms require the bank's consent to copy or reproduce | 7 | CoS ruling (is a local word-count copy "copying"?) or drop |
| Robots open; terms page not found or not read (JavaScript-only pages, empty bodies, not reached) | 13 | licence silence = private; terms to locate (the euro-area central bank is here) |

Euro area: of the 20 euro-area markets in the universe, 10 national central banks are Tier 2; the
euro-area central bank's own host is robots-open (crawl delay 5 s) with terms not yet read.

## 2. Archive index pages: reports and dates

Index pages only (no report opened, except the two pilots below). What the 45 robots-open hosts'
index pages show, as the helpers read them (approximate where the list is paginated):

- Long series (first issue 2003-2007, one or two a year to 2026) on 7 hosts: 46, about 48, about
  43, 36, 27 and >= 20 issues, and one with two a year from 2011 plus irregular issues from 2005.
  A spring / autumn rhythm is common.
- Short current-site series (first issue listed 2013-2019): 10 hosts with 10-20 issues each; their
  older issues sit in separate archives or were not listed.
- Not counted: 28 (dynamic listings, query-URL pagination, service errors, archives elsewhere,
  terms or index not reached).
- One host's index was read by this lane itself (CC BY 4.0): 46 issues, 2004-03 .. 2026-10, two a
  year; its page shows the month of release, the exact day is on each issue page.

So the index pages give release months for a core of about 12-15 markets with 2010-2025 coverage
among the hosts usable today; exact release days need each issue page (one request per report).
Correa et al. (below) report 64 institutions publishing FSRs and 982 reports in 2000-2015; Born,
Ehrmann and Fratzscher's sample is 37 central banks over about 14 years to about 2009-10, so the
unseen years are 2010-2025 (16).

Pilot (2 PDFs, one host, CC BY 4.0; `<cache root>/fsr-tone-data-1/pilot/2026-12-09/`, sha256):
2004-09 issue 67 pages, 169k characters extracted by pdftotext; 2025-10 issue 64 pages, 195k
characters. Text extracts cleanly from both an early and a current report. No word was counted.

## 3. The dictionary

Correa, Garud, Londono and Mislang (2017), "Sentiment in central bank's financial stability
reports", Federal Reserve Board IFDP 1203 (later Review of Finance 2021). Online appendix
`ifdp1203-appendix.xlsx` on www.federalreserve.gov (Board website: public domain, "Please cite to
the Board", fed-text-1's reading; robots 404). Structure checked (no word printed here): sheet
"1 FS Dictionary" has **391 words, 96 positive and 295 negative**, version 2017-03-21; a further
sheet lists 1,093 neutral words. Built from 982 English FSRs of 2000-2015: the dictionary has seen
the years up to 2015, but it is a fixed published word list (no model, no fit on returns), so a
card would use it as is (the owner's text rule: dictionary counts only). Copy with sha256 in
`<cache root>/fsr-tone-data-1/dictionary/2026-12-09/`; never committed.

## 4. The re-test guard

The rule (`docs/DECISIONS.md`, 2026-12-09): power at IR 0.30 >= 0.70 AND >= twice the best earlier
gate of the mechanism. Method as trilemma-shock-xc-1: P = Phi(IR x sqrt(N_eff) / 1.08 - z),
z = 3.209 (0.10 / 150 mechanisms, recounted on this branch with `ledgerconsistency1.py`:
150 / 30 / 132 / 10). For event doses N_eff counts unit-years (ideas-hunt-6).

Earlier gates under W105's mechanism (`gate-null.md`; `ledgerconsistency1` calls: W109, W110,
W120 under W105). All are open-data US event designs (none P8-origin):

| Gate | Design | Events, years | N_eff (unit-years) | Analytic P at IR 0.30 | gate-power simulated |
|---|---|---|---:|---:|---|
| W105 | policy surprise, bond days +2..+20 | 253, 1994-2025 | 32 | 0.05 | no IR row (event periods); 36.1% at r 1% |
| W109 | high-frequency surprise | 253, 1994-2025 | 32 | 0.05 | no IR row; 37.4% at r 1% |
| W110 | FOMC statement tone | 222, 1994-2025 | 32 | 0.05 | no IR row; 30.4% at r 1% |
| W120 | Record of Policy Actions tone | 252, 1967-1993 | 26 | 0.04 | no IR row; 35.9% at r 1% |

Best earlier: 0.05, twice = 0.10. That condition is easy; the binding one is 0.70, which needs
**N_eff >= 181**.

Planned design (ASSUMED values, no text read): one row per report and market, the tone change
against the bank's previous report, market return over the following weeks. An event dose with
little persistence, so the rows cap (about 1.5 reports a year x years x markets) does not bind and
N_eff = years x M_eff, M_eff = M / (1 + (M - 1) c), with c the mean pairwise cross-market
correlation of the dose on a common half-year grid; no credit for time effects (turnover-xc-1's
rule).

| Markets M | Years | c = 0 | 0.05 | 0.10 | 0.20 | 0.30 |
|---|---|---|---|---|---|---|
| 14 (usable by script today) | 16 (2010-2025, unseen) | 224, **0.83** | 136, 0.51 | 97, 0.32 | 62, 0.15 | 46, 0.09 |
| 40 | 16 | 640, **1.00** | 217, **0.81** | 131, 0.49 | 73, 0.20 | 50, 0.11 |
| 70 (every host, browser items included) | 16 | 1,120, **1.00** | 252, **0.88** | 142, 0.54 | 76, 0.21 | 52, 0.11 |
| 40 | 26 (2000-2025, seen years in) | 1,040, **1.00** | 353, **0.98** | 212, **0.80** | 118, 0.43 | 82, 0.24 |

Cells: N_eff, power at IR 0.30 (bold >= 0.70). At IR 0.15 only the c = 0 cells with 40+ markets
exceed 0.5. Break-even c for 0.70 on the unseen years: 0.018 (14 markets), 0.065 (40), 0.075 (70);
never above 0.089 however many markets. ideas-hunt-6's assumed N_eff of 400 had no deflation for c.

**Reading.** FSR tone is driven by a global financial cycle (2008-09, 2020, 2022 move most
reports the same way), so a c above 0.1 is the likely case and the guard would then fail at any
market count. A c near 0.05 would pass with 40+ markets. This is an assumption, not a
measurement: c can only be measured from the texts. The guard is therefore NOT met on present
knowledge and cannot be met without a dose-only measurement.

## 5. Lead's call (no gate, no count change)

- **Drop** (this lane's lean: the guard needs a c that FSR tone is unlikely to have), or
- **A dose-only fetch lane** first: on the hosts the CoS rules usable, fetch the reports
  2010-2025 (about 14 markets x 1-2 a year x 16 years, roughly 300-400 PDFs, one host at a time,
  crawl delays kept), compute the fixed-dictionary tone (no language model, no outcome read),
  measure rho and c, and apply the guard to the measured N_eff. Go to a card only if power at IR
  0.30 >= 0.70 on the measured values. The CoS items (terms rulings, browser items) come first.

Downloads: 71 robots.txt files, 3 index pages, 2 pilot PDFs (5.0 MB), the dictionary paper and
appendix (1.1 MB); 8.2 MB in all, under the cache root, never committed. No Yahoo, no P8, no
private-ledger path touched; every cache-touching script ran under `p8audit.py`.
