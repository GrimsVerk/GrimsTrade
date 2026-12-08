# ideas-triage-2: eight card candidates that are ready today; one has real power at the mechanism bar (partisan governments across countries), and the most useful next test of W114's family is a Japanese replication of W117

Meta lane `ideas-triage-2`, 2026-12-08 (UTC). Branch `ideas-triage-2` (from `main` dc8cd6a5,
`main` merged again at 21:50 UTC). Reading and arithmetic only: **no statistic on any outcome, no
card, no gate, no `tries.md` row, no download.** Structure checks only: which files are in the cache,
their names and column headers. No value was read. Nothing is re-scored and no count or verdict
changes. Rows in `ideas.md`: dated notes were appended to status cells and new sketch rows were added
at the end. No existing text was rewritten.

Counts as briefed: **142 mechanisms, bar p < 0.10 / 142 = 0.000704 (z 3.193).** On `main` after
W115 (#476) and W116 (#471), both counted new by the lead, the count is 144 and the bar 0.000694
(z 3.197). No chance below moves by more than 0.003 between the two. Pick bar: z 4.78 (register
N 1,448, N_eff 656). No candidate here gets close to it.

## In plain words

- The four CARD-NEXT rows of ideas-triage-1 are all used up: the Lisbon audit PARKED it, W115
  lending standards failed, W116 maturity wall failed, and fraud revelation is running. Other
  lanes since then: W112 CFO survey (dead), W113 factory survey (dead), R106b money as first
  printed (clean kill), ip-asknown-1 (W83 outside the US, wrong sign, dead), W114 consumer
  confidence (a kill-only pass, then R114 failed it on 16 other countries; PR #480 is not merged
  yet), and **W117, EC industry confidence: a kill-only pass, counted under W114's mechanism.**
- I searched the whole list again. I also searched the follow-ups of every record merged today
  and the open files now on disk: the Goyal-Welch-Zafirov real-time files, TANKAN, ParlGov's
  terms, the EC surveys, the Dallas Fed vintages and American Stories. **Only eight candidates
  meet all four conditions** (open data today, F1 passed or waived, no dead mechanism re-run, a
  stated sign). Of these eight, **only one has better-than-even power at an information ratio of
  0.3 or more: partisan government and country stock returns.** It reaches that power because it
  pools about 20 countries over 50 years, with a country-specific dose. The published evidence
  outside the US is weak, so its prior is low.
- **W114's family.** W117 (industry confidence) is now the open kill-only pass in the family, and
  it needs its replication. Of the tests not already running, the most informative is **R117,
  W117's frozen design on R114's 16 EC countries**. The data are on disk, and the protocol
  requires it. Beyond R117, the most informative is **Japan's TANKAN business-conditions index,
  1975-2025, as first published.** It is the only test ready today with a business cycle that
  does not move with Europe's. Each of these has about a 1-in-9 chance at IR 0.3.
- **The month-end bond rally** still has the most raw data behind it (yields-hunt-1 found open
  daily curves for the UK, Japan, Switzerland and Canada). But it fails F1, and the lead PARKED
  it. It is left out of the eight.
- The list is close to used up. Most of what is left in `ideas.md` either repeats a dead
  mechanism or failed F1/F2 (ideas-triage-1, ranks 7-73). data-value-1's message still holds:
  power comes from new countries and new eras, not from new inputs on the same US years.

## Method

- **Conditions.** (1) Open data on disk, or one polite fetch from a host whose robots and terms
  allow it (Tier 1 and Tier 2 hosts, the OECD (hand download only), P1, P2, P7-P19: not ready).
  (2) F1 passed, or waived as an information-class input (`inputs-map-1.md`; the waiver is not
  retroactive for rows filtered earlier); F2 not waived. (3) Not a re-run of a mechanism whose
  gates are all dead. W114's mechanism counts as open, because W117 passed and R117 is not run.
  (4) A predicted sign, from a paper where one exists.
- **Power** follows data-value-1's form, on the brief's grid: P = Phi(IR x sqrt(N_eff) / 1.08 - 3.193),
  with IR the annual information ratio per independent unit-year (W114's own size, about
  0.44 % a month per SD on a 20 % annual country SD, is about IR 0.26 per country-year).
  **N_eff** = independent unit-years for the design. For pooled designs: non-overlapping horizon
  windows times the participation ratio of the outcomes, as W114 and R114 measured it (27 and
  51). For a single market: its years. Numbers marked *assumed* are guesses with the stated
  basis. At a fixed IR, power depends only on N_eff, so the ranking orders N_eff first. Prior and
  risk break ties and set the CARD-NEXT marks.
- Published t-values and signs marked `[memory]` were not checked against the paper in this
  lane. A card must check them first.

Power at the mechanism bar for the N_eff values used (z 3.193):

| N_eff | IR 0.2 | IR 0.3 | IR 0.45 |
|---:|---:|---:|---:|
| 120 (80-350) | 0.12 (0.06-0.61) | 0.44 (0.24-0.98) | 0.92 (0.70-1.00) |
| 55 | 0.034 | 0.13 | 0.46 |
| 51 | 0.031 | 0.11 | 0.41 |
| 50 | 0.030 | 0.11 | 0.40 |
| 38 | 0.020 | 0.069 | 0.27 |
| 30 | 0.015 | 0.047 | 0.18 |
| 20 | 0.009 | 0.026 | 0.092 |
| 11 | 0.005 | 0.012 | 0.035 |

## The eight, ranked

| Rank | Candidate | One-line mechanism | Data (open; on disk or one fetch) | Predicted sign; source | N_eff | Power IR 0.2 / 0.3 / 0.45 | Counts under | Biggest risk | Call |
|---:|---|---|---|---|---:|---|---|---|---|
| 1 | `partisan-xc` | Partisan cycles: voters elect the left when risk aversion is high, so expected returns are higher under left governments (Pastor and Veronesi 2020, JPE; the US "presidential puzzle", Santa-Clara and Valkanov 2003, JF) | ParlGov 2024 release (CC0; the Harvard Dataverse terms page is saved under `manual-2026-12-08/parlgov/`, **the data files are not yet on disk**: one fetch, robots of the host to be read first; if it refuses scripts, a CoS browser item). Returns: Ken French international country files 1975-2025 (on disk, data-long-4); JST R6 annual 1946-2020 as a second era | b > 0 on the cabinet's left share (seat-weighted left-right position, sign flipped), country 12-month return, month fixed effects. US claim t about 2-3 `[memory]`; **outside the US the published evidence is mostly null** (Bohl and Gottschalk 2006 `[memory]`) | about 120 *assumed* (about 20 countries x about 6 independent government switches each; up to about 350 if the demeaned outcomes behave as about 7 independent countries over 50 years; down to about 80) | 0.12 / 0.44 / 0.92 (range 0.06-0.61 / 0.24-0.98 / 0.70-1.00) | New (partisan risk-aversion premium), or W27's (Pastor-Veronesi policy-uncertainty premium; W27, W41, W111/R111 dead): **the lead rules before the card** | Low prior: the international null is published, so a plausible IR is nearer 0.1 than 0.3. F2 with controls (incumbents lose after crashes). ParlGov's party positions come from later expert surveys (small look-ahead; parties' positions move little) | **CARD-NEXT** (after the counting ruling and the fetch) |
| 2 | `ec-industry-rep` (R117) | W117's claim (high business confidence before lower 12-month country returns) on countries W117 never used | All on disk: the EC industry indicator in inputs-wide-1's `main_indicators_sa_nace2.zip` (CC BY 4.0); JKP country returns and Eurostat controls as cached by sentiment-eu-rep-1 | b < 0; W117 (new prediction, following Schmeling 2009's contrarian reading; no paper tests the EC industry indicator) | about 51 (R114's measured participation ratio, 2.69 of 16, x 19 windows) | 0.031 / 0.11 / 0.41 | W114's mechanism (mandatory replication of the open kill-only pass W117) | R114 found the same countries' consumer dose short of its joint null (5.8th percentile). These markets move less with each other, so the null is narrower, but many have short histories (Eurostat 10-year yields from the 2000s) | **CARD-NEXT** (protocol: every kill-only pass gets its replication) |
| 3 | `tankan-xc` | The same business-confidence contrarian reading in a business cycle that does not move with Europe's | On disk: TANKAN large-manufacturer business-conditions DI (actual), first-published values, 1974 Q2-2026 Q3 (`<cache>/tankan-api-1/`; Bank of Japan, credited). Returns: French Japan country file 1975- (on disk) | b < 0; W117's sign. No paper read that tests TANKAN against later Japanese returns | about 50 (one country, 50 years) | 0.030 / 0.11 / 0.40 | W114's mechanism (second, independent replication of W117) | W113 (US factory managers' expectations, 1973-2025) failed with the wrong sign, so the business leg already has one failure. The 1986-1991 bubble and bust is one episode that can dominate 50 years. Release dates exist only from 2004 (tankan-api-1's conservative rule before that) | **CARD-NEXT** (after R117, or beside it) |
| 4 | `beige-book-tone` (ideas.md L461) | The Board's regional anecdotes reach prices slowly: a fixed-word-list tone of the national summary, dated by release, before the next month's US excess return | Board site 1996-2025 (public domain; robots 404; about 240 documents, a polite fetch). The 1970-1995 archive at a regional Fed: robots and terms not read (another fetch) | b > 0 (diffusion) by the card's stated channel; **no paper found that tests Beige Book tone against returns** (Armesto, Hernandez-Murillo, Owyang and Piger 2009 find little reaction on release days `[memory]`) | 55 (1970-2025) or 30 (Board years only) | 0.034 / 0.13 / 0.46 (30: 0.015 / 0.047 / 0.18) | New (slow diffusion of official economic anecdotes), or W105's (policy-news drift, dead three times), or W36's if the sign is contrarian (dead): **the lead rules before the card** | The row's own note (wide-25): "scheduled release, priced on the day; narrative-text channel dead (W34)". No published return source; the sign is argued, not found | **CARD-NEXT** (weak; only if the lead counts it new) |
| 5 | `swiss-consumer` | W114's consumer reading outside the EC survey | A national consumer-sentiment survey of the Swiss federal economics office (quarterly from 1972 `[memory]`): one fetch, robots and terms not read. Returns: French Switzerland 1975- (on disk) | b < 0; Schmeling 2009 (whether Switzerland is in his 18 countries is not checked) | about 50 *assumed* | 0.030 / 0.11 / 0.40 | W114's mechanism | **R114 just failed the consumer dose on 16 countries.** A third consumer panel would re-test the leg that died, and Switzerland moves with Europe (little independent information) | listed (not CARD-NEXT) |
| 6 | `news-pessimism-day` | Media pessimism pushes prices down for a day or two, then they recover (Tetlock 2007, JF; Garcia 2013, JF) | On disk: American Stories, 1925-1963 only (39 yearly files, `<cache>/panic-words-1/americanstories/`; CC BY 4.0 `[memory]`). Outcome: French daily Mkt 1926-1963 | Reversal: high pessimism on day d, then higher returns over d+2..d+5. Garcia's sample 1905-2005 covers these years (seen era) | 38 (one market; daily events, but IR is annual) | 0.020 / 0.069 / 0.27 | W114's (sentiment reversal) or W34's (`panic-words`, the same corpus, dead): the lead rules | Dating: evening papers print the same day's close, so day d+1 is not clean (skip a day). W34 already spent this corpus. Only 1925-1963 is cached; earlier years would be a large download, not one fetch | listed |
| 7 | `accruals-agg` | High aggregate accruals mean high discount rates, so higher later market returns (Hirshleifer, Hou and Teoh 2009, JFE; sample 1965-2005) | On disk: Goyal-Welch-Zafirov real-time file `accrul_A.csv` (open by precedent; the CoS's 06:00 UTC ruling) | b > 0 `[memory]`; t about 3 in-sample `[memory]` | 20 (post-publication 2006-2025, one market, annual) | 0.009 / 0.026 / 0.092 | New (no earnings-quality or accruals gate) | Too short to decide anything. Goyal, Welch and Zafirov (2024) already report it out of sample to about 2021, so the "unseen" years are mostly read by the literature | listed (cleaner negative at best) |
| 8 | `short-interest-agg` | Short sellers are informed: high aggregate short interest comes before lower market returns (Rapach, Ringgenberg and Zhou 2016, JFE; sample 1973-2014) | On disk: Goyal-Welch-Zafirov real-time file `shtint_M.csv` (detrending done in real time) | b < 0; strongest predictor in their sample `[memory]` | 11 (2015-2025) | 0.005 / 0.012 / 0.035 | New, or W107's (insiders' private information, dead): the lead rules | Eleven post-publication years cannot decide anything. The same literature-seen problem as rank 7 | listed (cleaner negative at best) |

Ranks 2 and 3 have about the same power. R117 comes first because the protocol requires a
replication for every kill-only pass. Rank 4 is marked CARD-NEXT only because nothing better is
left. If the lead counts it under W105 or W36, the fourth slot stays empty: no fifth candidate is
better than "listed".

## Left out, with the reason

| Row | Why it is not in the eight |
|---|---|
| `month-end-bonds` (L193) | The best raw data: four open daily curves 1990-2025, about 1.4 effective markets x 35 years, so N_eff about 50 (0.030 / 0.11 / 0.40). But it **fails F1** (public dates and extension sizes) and is post hoc. Its dose form died as W10. The lead PARKED it (yields-hunt-1). Re-open only if the lead rules it a liquidity premium (F1 (b)) for a mechanism-only card |
| `fed-record-tone` (sketch) | Data on disk and dated (policy-calendar-1). But W105's mechanism is dead three times (W105, W109, W110) and the class is closed |
| As-known macro outside the US (Dallas Fed vintages) | Money: dead three times (W106, R106, R106b). Production on variance: W83 dead, and ip-asknown-1 failed with the wrong sign. The other variables (unemployment, retail sales, trade) map to W36, W38 or W61 (all dead) |
| TANKAN lending-attitude and financial-position DIs | W115's mechanism (bank credit supply; Japan was already in W115's pool): dead |
| US investor sentiment (Goyal-Welch-Zafirov `sntm`, the Baker-Wurgler index in real time) | W114's family, but the components are prices (closed-end discount, turnover, first-day returns): F2. It also contains W46's IPO dose (dead). Its out-of-sample record is published to about 2021 |
| Other Goyal-Welch-Zafirov series | `tail`, `skvw`, `avgcor`, `rdsp`, `tchi`: price-path doses (F2). `vrp`, `impvar`, `rsvix`, `vp`: built on option-implied variance (P10's class, frozen). `crdstd` W115; `disag` W24/W103; `ogap`, `ygap` W36; `ndrbl` W48; `govik` W102; `house` W55/W56; `gpce`, `pce` W38; `wtexas` oil (dead); `fbm` term premium (W76/W78/W79) |
| OECD consumer confidence for the non-EC countries | The cleanest consumer-side family test, but OECD files are hand downloads only, and the US series derives from a private-id survey (P18). Not ready for a lane |
| Pre-1926 newspaper text against Goyal-Welch's monthly index from 1871 | An unseen era, but the text is not on disk before 1925 (a large download, not one fetch). Shiller-type monthly prices are monthly averages (Working's bias), so the outcome must skip a month |
| P1 follow-ups (corporate and railway bonds), P19 39 markets | Private (P1) or not on disk (P19). Not "open data" for this list, though data-value-1 ranks long multi-country history as the strongest class |

## W114's family: which further test is most informative

Where it stands (records and branches read by 21:50 UTC):

- W114 (consumer confidence, 11 EC countries, 2006-2024): kill-only pass, joint-null percentile
  0.4%, N_eff about 27.
- R114 (the same design on 16 other EC countries): **fails**, percentile 5.8% (it needed 5%).
  The slope was 81% of W114's (-0.36 against -0.44 % a month per SD), DK t -2.10, N_eff about 51.
  PR #480 is not merged. The lead's review decides.
- W117 (EC industry confidence, W114's design): **kill-only pass, counted under W114's
  mechanism** (the lead). The industry and consumer doses correlate +0.65 within country, so W117
  is not independent of W114's evidence.
- Running: the as-published dose check (`sentiment-eu-vintage-1`).
- Against the family: W113 (US factory managers' six-month expectations, 1973-2025) has the wrong
  sign. W112 (CFO return expectations) fails on its rank.

**Most informative next test: R117 (rank 2), then TANKAN (rank 3).**

1. **R117** is required by the protocol: W117 is an open kill-only pass, and every one of the
   seven earlier ones died at replication. It is ready (all files on disk, design frozen). It
   also answers the obvious question R114 leaves: did the consumer dose fail on these 16 countries
   because the effect is absent there, or because this panel has less signal? The business dose
   on the same rows gives a direct comparison. Power at IR 0.3: about 11%.
2. **TANKAN** is the most informative test **beyond** R117. Japan's cycle is the least
   correlated with Europe's of anything on disk, so it adds independent evidence where the EC
   panels share 2008-09, 2011-12, 2020 and 2022. The values are as first published, which answers
   the vintage objection over 50 years instead of the as-published lane's 2006-2018. It has its
   own 1975-2005 years, which no published contrarian test has used for this survey (as far as
   this lane found). Power at IR 0.3: about 11%. Against it: W113 already failed for US business
   expectations, so a TANKAN pass would be the business leg's second success and a fail its
   second failure. Either way it tells us whether W117's effect is European or general.
3. Not recommended: a third consumer-dose panel (`swiss-consumer`, or the OECD series by hand).
   R114 already failed that leg. Another consumer test would re-test the dose that died, on
   countries that move with Europe. Also not recommended: any pooled re-fit of W114 and R114 rows.
   It reads seen data and has no pass line.

## What the next run should do first

1. R117 (data and design ready; mandatory).
2. The lead's counting ruling for `partisan-xc` (new, or W27's), then the ParlGov fetch (robots
   first) and its card. It is the only candidate where a plausible-size effect has a fair chance
   at the mechanism bar (44% at IR 0.3). The published international null makes IR 0.3 optimistic.
   Say so on the card.
3. `tankan-xc`, carded with tankan-api-1's release-date rule, as W117's second replication.
4. `beige-book-tone` only if the lead counts it new. Otherwise nothing else in the list earns a
   card before new data (P19 once on disk, the Swedish monthly files once hand-downloaded, or
   the German or other national firm-level sets).

## Lead's call (2026-12-08, after review)

R117, `partisan-xc` and `tankan-xc` are launched now. `beige-book-tone` waits. Counting is
decided on each card by one rule: if the card's economic channel is the same as an earlier
gate's, the test counts under that gate's mechanism; otherwise it is new. The open counting
questions above (`partisan-xc` new or W27's; `beige-book-tone` new, W105's or W36's) are settled
that way on the card, before any number.

## Inputs read

`ideas-triage-1.md`, `ideas.md`, `INDEX.md` (records list), `data-value-1.md`, `inputs-map-1.md`
("How to read"), `wide-11.md` (F1/F2), `inputs-wide-1.md`, `tankan-api-1.md`,
`sentiment-eu-1.md`, `survey-mfg-1.md`, `cfo-survey-1.md`, `policy-calendar-1.md`,
`stockholm-hunt-1.md`, `p1-joint-null-1.md`, `lisbon-audit-1.md`, `money-asknown-1.md`,
`data-wide-4.md`, `gate-null.md` (latest counts). Branches (records as pushed, some since
merged): `sentiment-eu-rep-1` (R114), `ec-industry-1` (W117), `lending-standards-1` (W115),
`maturity-wall-1` (W116), `yields-hunt-1`, `ip-asknown-1`. Cache: directory listings and file
headers only (Goyal-Welch-Zafirov zip member names; ParlGov folder; American Stories folder;
TANKAN folder; Dallas Fed folder).

Counts unchanged by this lane. No try logged (a triage computes nothing on outcomes; the
protocol asks for no row).
