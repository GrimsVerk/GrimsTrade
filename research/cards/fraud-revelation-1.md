# fraud-revelation-1 card: does a surge in the SEC's published accounting-fraud actions forecast the US market's excess return? Gate `fraud-revelation` (id W-new, the lead assigns)

Lane `fraud-revelation-1` (desktop lead 2, 2026-12-08; ideas-triage-1's CARD-NEXT #4, wide-24's
Q8, `ideas.md` row "fraud-revelation"), written 2026-12-08 about 17:00-17:20 UTC, **before any
release list beyond the three format probes below was downloaded and before any count, dose or
dose-outcome number was computed**. Gate id: **W-new (the lead assigns)**.

## What was read before this card (no counts, no statistics)

All SEC pages were fetched by `research/lib/fraudrev1_fetch.py` with the declared User-Agent
"GrimsTrade research <project contact>" (contact read only from `<private_dir>/contact.toml`, key
`contact_email`, per the 21:15 UTC ruling of 2026-12-07; never printed or stored), one request
every 3 s at most, cached under `<cache>/sec/fraud-revelation-1/2026-12-08/` with the cache
manifest (path, URL, bytes, SHA-256).

- `www.sec.gov/robots.txt` (re-read 2026-12-08 17:0x UTC, the real file: 2,736 bytes, starts
  with the standard Drupal header and has the "#SEC" block): a single group `User-agent: *`; no
  crawl delay; disallows `/core/`, `/profiles/`, `/admin/`, `/search/`, `/search?`, `/node`,
  `/cgi-bin`, `/bin`, `/Archives/bin`, `/Archives/etc`, `/Archives/usr`, user pages and a few
  files; allows `/Archives/edgar/data`. **No path used here is disallowed**
  (`/enforcement-litigation/...`, `/litigation/litreleases/...`, `/divisions/enforce/...`). No
  Claude or AI agent is named (not Tier 1; not Tier 2).
- SEC privacy and security policy (`/privacy`, now served at `/about/privacy-information`):
  "Current guidelines limit users to a total of no more than 10 requests per second, regardless
  of the number of machines used to submit requests."; "We reserve the right to block IP
  addresses that submit excessive requests."; "The SEC does not allow "unclassified" bots or
  automated tools to crawl the site."; "Information presented on sec.gov is considered public
  information and may be copied or further distributed by users of the web site without the
  SEC's permission. Please consider appropriate citation to the SEC as the source."
- SEC developer resources (`/about/developer-resources`): "please use efficient scripting,
  downloading only what you need and please moderate requests to minimize server load. Current
  guidelines limit each user to a total of no more than 10 requests per second".
- SEC "Accessing EDGAR Data": "Current max request rate: 10 requests/second."; "Please declare
  your user agent in request headers: ... User-Agent: Sample Company Name
  AdminContact@<sample company domain>.com".
- **Format probes (disclosed; three pages, read for their HTML layout only, no count taken):**
  (1) the old AAER year page `/divisions/enforce/friactions/friactions2005.shtml` redirects to
  `/enforcement-litigation/accounting-auditing-enforcement-releases?aId=edit-year&year=2005&month=All`,
  a table of 100 rows per page, each with a `<time datetime=...>` publish date, the respondent
  names and "Release No." values such as `33-8647, 34-53012, AAER-2358`; (2) the same list
  without a year filter has a pager of 34 pages (`?page=0` .. `?page=33`); (3) the litigation
  release archive page `/litigation/litreleases/litrelarchive/litarchive2005.shtml` is one table
  per year (release number `LR-nnnnn`, date "Jul. 18, 2005", names, sometimes "Other Release
  No.: AAER-nnnn"); it links year pages 1995 .. 2019. A handful of row dates and names were seen
  on screen while reading the layout; no count, no per-month tally, no market number.
- Cached, no download: French factors monthly and daily (`snaps.FRENCH_PIN`). **No Yahoo file
  and no request to any Yahoo host; no P0, P2 or P8 input.**

## Mechanism (white-collar criminology x trust; F1 pass (a), F2 with controls)

Galbraith's "bezzle": undiscovered embezzlement grows in booms and is revealed in busts
(Povel, Singh and Winton, RFS 2007, model fraud that rises in good times and is uncovered when
monitoring rises). Revealed corporate frauds lower investors' trust in the market and their
participation: Giannetti and Wang (JF 2016) find households in states where a corporate fraud
is revealed cut their stock holdings, also in firms not involved; Guiso, Sapienza and Zingales
(JF 2008) tie participation to trust `[memory]`. Lower participation means fewer holders must
bear the same equity risk, so the **equity premium rises** after a burst of revelations: lower
prices now, higher expected returns afterwards (wide-24 Q8: "a trust shock that raises the
equity premium").

**Revelation channel used here:** the SEC's own public announcements of accounting and auditing
fraud actions, the **Accounting and Auditing Enforcement Releases (AAERs)**, the standard
public record of corporate financial-reporting fraud (Dechow, Ge, Larson and Sloan, CAR 2011,
use AAERs as their fraud sample `[memory]`). An AAER is a public, dated SEC statement that a
named issuer, officer or auditor committed reporting violations; each one is news about the
honesty of US corporate accounts. Caveat stated in advance: AAERs often come months or years
after the first news of the fraud (Karpoff and co-authors on revelation lags `[memory]`), so
this dose measures the SEC's public revelation flow, not the first moment of discovery.

**Claim: the more AAERs the SEC published in the last three months, relative to the same three
months a year before, the higher the US market's excess return in the month after it is known
(b > 0).**

- **F1** pass (a): the release dates are not announced in advance; they are the SEC's.
- **F2**: the dose is a count of enforcement releases, not a price, but frauds come out after
  falls (busts): the market's own past 12-month and 1-month returns and its realised volatility
  are controls (c12, c1, rv), and the null is earlier-dose calendars and surrogates. Earlier
  calendars only, so the W110 lesson (a backward-moved window measuring the outcome before a
  dose that follows it) is not in play: every shifted dose is at least 25 months older than the
  outcome's month.
- **Effective N (honest):** fraud revelations cluster in a few waves (the 2001-2004 wave after
  the large accounting failures of 2001-2002; 2008-2010 after the crisis; the SEC's later
  campaigns). The YoY ratio removes slow trends, but the number of independent episodes behind
  any t is a handful (guess 3-6), far below the about 200 monthly rows. A pass would be
  kill-only and unreplicated (below), never evidence by itself.

## Event list (frozen)

- **Source:** the SEC's AAER list, `https://www.sec.gov/enforcement-litigation/accounting-auditing-enforcement-releases?page=N`,
  N = 0 .. last (100 rows per page, newest first), fetched once, 3 s between requests, pages
  already cached skipped. Raw pages never committed (owner rule 2); SEC cited as the source.
- **An event** = one list row whose "Release No." field holds at least one `AAER-<number>`;
  deduplicated by the smallest AAER number in the row (a row listing several numbers counts
  once; the same AAER number on two rows counts once, at its earliest date). Dated by the row's
  `<time datetime>` publish date (UTC date; the SEC's release date), **not** by when the fraud
  happened or was first reported.
- **A(m)** = number of events published in calendar month m. **Coverage start M0** = January of
  the first calendar year from which every month up to 2025-08 has at least one event (the dry
  run prints it; guess 1999 or 2000). Months before M0 are not used.
- Events published after 2025-08-31 are not read (train only; French data cached to 2025-10).

## Dose (frozen)

- A3(m) = A(m-2) + A(m-1) + A(m). **D(m) = ln(1 + A3(m)) - ln(1 + A3(m-12))**: a year-on-year
  log ratio, which removes the SEC fiscal-year pattern (actions bunch before the 30 September
  year end) and slow changes in SEC staffing. Defined from M0 + 14 months.

## Design (wide-28 / insider-tell-1 monthly timing; machinery unchanged)

- Row m enters at the **end of month m+1** (releases through month m, one more month of delay
  than strictly needed). **Outcome** y(m) = French Mkt-RF (%) of month m+2 (h = 1).
  **Controls** c12 = sum of Mkt-RF over m-10 .. m+1; c1 = Mkt-RF of m+1; rv = ln of the summed
  squared daily Mkt-RF over m-1 .. m+1; constant. **NW t, 2 lags.** Predicted sign **+1**.
- **Earlier-dose calendars: the protocol's k = 25, 27, ..., 103 months (40)**, rows from the
  first m with D(m - 103) defined to **2025-08**. Fallback fixed now: if that leaves fewer than
  150 rows (coverage starting after 2001), k = 13, 14, ..., 52 (insider-tell-1's short-data
  family) with rows from the first m with D(m - 52) defined.
- **Surrogates:** 40 (`gatenull2.surrogate_doses`) of D on its full monthly series, IAAFT if
  |end - start| / SD > 1, else phase; **gating if the dry run's lag-1 acf of D >= 0.8**; the other
  family shown.
- Seed **5808**. Regime line cut **2017-03-01** (`gatenull6` via `wide55.dose_head`, predicted
  sign +1; descriptive).
- **Pass (all):** b > 0; NW t >= +2; rank of t <= 2 of 41 earlier-dose calendars (most positive
  = 1); rank <= 2 of 41 surrogates when gating. **Kill-only** against the family bar: the
  smallest rank p, 1/41 = 0.024, cannot reach 0.10 / 141 = 0.00071. Single-series gate: #284's
  S-null kill does not apply.
- **Rule (b) (DECISIONS 2026-12-08, `gatenull6.regime_step_check`):** the gate's outcome is one
  month, so (b) is **out of scope** by its own text ("1-month outcomes stay on SQ-both"); the
  record prints the helper's line anyway (freq monthly, horizon 1) and, for the 12-month shown
  cell, the helper's STEP / FLAG line (descriptive there: shown cells never gate).
- **Dry run** (printed and pushed before the real run): events and coverage (M0, events per
  year, months with zero events, rows dropped by the dedup), D's coverage, SD, acf1, end gap,
  family, rho_k for every k, corr(D, c12), corr(D, rv), the regime line, the rule (b) line,
  the smoothing screen. No dose-outcome fit.
- Machinery: `wide55.Gate` / `run_gate` / `dose_head` / `cell` / `result_block`, `wide28.build` /
  `fit`, unchanged.

## Shown cells (not gating; in the record and the tries row only)

1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12; with the rule (b) helper's line.
2. **Litigation releases instead of AAERs:** the same D built from all SEC litigation releases
   (civil actions filed in federal court, every kind of securities fraud, not only accounting),
   dated by the release date on the yearly archive pages
   `/litigation/litreleases/litrelarchive/litarchive{YEAR}.shtml` (1995 .. 2019) and the
   year-filtered list `/enforcement-litigation/litigation-releases?year={YEAR}&month=All&page=N`
   (2020 .. 2025), deduplicated by LR number, coverage start by the same M0 rule.
3. Twelve-month window: ln(1 + A12(m)) - ln(1 + A12(m-12)).
4. Level without the year-on-year step: ln(1 + A3(m)).
5. No controls.
6. All dose rows (from M0 + 14 to 2025-08; no shifted null).
7. Without the rows 2001-10 .. 2004-12 (the post-2001 accounting-scandal wave).

**Industry outcome: not tested** (the brief allows market or industry; no finance-only industry
series is cached and the trust channel is market-wide). **No replication fixed** (no comparable
dated fraud-action list for another market is in reach). A pass would stand as "kill-only pass,
unreplicated".

## Tries

One gate row in `research/tries.md` (kind `note`, as W107) and one pick note. Shown cells go in
the gate row and the record, not as separate tries. No count note and no count section (the
lead assigns the id and the classification).

## Guesses (before any number)

M0 about 1999-2000; about 150-250 events a year early on, fewer later; acf1 of D about 0.6-0.75
(overlapping windows, YoY) so not gating; end gap below 1 (phase family); corr(D, c12) slightly
negative (revelations after falls); t between -1.5 and +1.5. **P(pass) 1%** (wide-24's prior
0.5%; the papers measure participation, not index returns, and AAER timing lags the news).

## Counting (proposal; the lead decides)

- **Proposed: a new mechanism** (trust / participation shock from revealed corporate fraud; no
  gate has read a fraud, enforcement or trust series: `gate-null.md` and `ideas.md` have no
  "trust" or "participation" gate). Reviewer option: a sentiment-type mechanism, if the lead
  counts one.
- Count carried in (`gate-null.md` on `main` at launch, after R111): **141 mechanisms, 30 tested
  by a strategy, none passed; 112 gates, seven kill-only passes, all killed by their
  replications; bar 0.10 / 141 = 0.00071** (brief: register N 1,448, N_eff 656, pick-bar z
  4.78). As proposed: +1 mechanism, +1 gate; the lead assigns the id and recounts.
- Do not redo after the fact: no other windows, release types, dates, horizons, scalings, delays
  or calendars once the gate's number is seen; shown cells are shown, not gates.

## Amendment 1 (2026-12-08 about 17:35 UTC, after the list download, before any dose, dose-outcome or market number)

What was seen, and only this: the first dry-run attempt stopped at the coverage rule (no M0), and
a coverage print gave parsed rows, events per year and the months with zero events (no dose
value, no market number, no fit). AAERs: 3,351 list rows, 3,309 events; a few stray releases
1965-1968 and 1997, 22 in 1999 (zero in 1999-01 .. 1999-09), then 64-223 a year 2000-2024 and 16
in 2025 to August; zero-event months from 2000 on: 2024-07, 2025-07, 2025-08. Litigation
releases: the archive pages for 2000 (upper-case HTML tags) did not parse, and the 2007-2019
archive URLs redirect to the year-filtered new list, of which only page 0 (100 rows) had been
fetched.

Changes (mechanical; no window, sign, horizon, control, calendar or threshold changes):

1. **Coverage start M0** = January of the first calendar year all of whose 12 months have at
   least one event (was: every month from M0 to 2025-08). The first rule was meant to skip the
   sparse early coverage; it failed only on real zero months at the end (2024-07, 2025-07,
   2025-08), which `ln(1 + A3)` handles. Expected AAER M0: 2000-01, so D from 2001-03 and the
   gate rows from 2009-10 (k up to 103), about 191 rows (>= 150: the protocol family stands).
2. Litigation releases (shown cell 2): the archive parser reads tags case-blind; for the
   redirected 2007-2019 years the remaining pages (`...litigation-releases?year={YEAR}&month=All&page=N`,
   N = 1 .. the pager's last, 42 pages) are fetched at the same pace and parsed as the new list.

## Review note (after the run; the card above is unchanged)

`W-new` on this card is gate **W119** (number assigned by the lead at review, 2026-12-08),
counted as a new mechanism (a trust shock from fraud revelation; no earlier gate reads a fraud,
enforcement or trust series). Amendment 1's header time "about 17:35 UTC" is wrong: it was
committed and pushed at 17:24 UTC (b196651), before any dose or market number.
