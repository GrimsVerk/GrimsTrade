# Wide 56: fourteen mechanisms on the live book's assets from fields and doses no wide lane used (no positioning reports), scored before any number; one gated, dead (W89 `foreign-tide`: foreigners' net purchases of US stocks, as published by the Treasury's TIC system, do not forecast the US market's next-month return; t -1.11, the wrong sign, low in both nulls); W92 not used

Lane `wide-56` (WIDER, desktop lead), 2026-12-07 (UTC, about 14:40-14:55). Branch `wide-56`
(from `main` 2763e3c), PR #367 into `main`. Research only: fake money, keyless public data, no
change to the gym, the daily runner or the live strategies. Train only: nothing after
2025-10-31 read. **One download**: the Treasury's TIC file `s1_globl.txt` (3.2 MB, 2026-12-07
14:45 UTC, `ticdata.treasury.gov`, which serves no robots.txt) to
`<cache>/treasury/tic-wide-56/`; one coverage probe of fiscaldata's `auctions_query` (bond
auctions; robots.txt allows all; about 60 KB in the scratch directory, not used further). French
factors from the desktop cache. **No request to any Yahoo host.**

- Card [`cards/wide-56.md`](cards/wide-56.md), pushed before any number (f7e3e93, 14:48:53 UTC;
  time stamp fixed in 0b2d051, before any number).
- Code `research/lib/wide56.py` (wide-28's monthly design: `wide28.build`, `fit`; a TIC parser
  and the dose), offline tests `tests/test_wide56.py` (4), pushed before the dry run.
- Output [`results/wide-56.md`](results/wide-56.md) (dry run:
  [`results/wide-56-dry.md`](results/wide-56-dry.md), pushed 277b219 before the real run). The
  first dry-run attempt stopped on quoted amounts in the file (a parser error, before any value
  was used); the parser fix went into the dry-run commit. One dry run, one real run; no code
  changed between them. After the real run, at the review's merge of `main`, the French paths
  were switched to `snaps.FRENCH_PIN` (eng-pins-1's test; the same folder); the re-run gives
  byte-identical result files.

**Count carried in** (brief, `main` at launch): **131 mechanisms, 29 tested by a strategy, none
passed; 87 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by its
replication; bar 0.10 / 131 = 0.00076.**

## Step 1. Fourteen mechanisms, scored before any number

The brief: wide-54's rules (10-14 candidates, at least half on a held asset's return; all
fourteen here), but **no positioning-report doses** (wide-54 found the COT / TFF premia spent),
doses from fields no wide lane used, and no overlap with wide-55 (parallel; its card on
`origin/wide-55` was read and its doses left alone). Full table and reasons on the card.

| # | Candidate (field x object x dose) | Outcome | Score | Status |
|---|---|---|---:|---|
| M1 | `foreign-tide` (irrigation engineering: Muskingum routing x TIC foreigners' net purchases of US stocks over gross) | US market | **5** | **gated as W89: fails** |
| M4 | `vault-flow` (silo engineering: Janssen's curve x central banks' gold purchases) | gold | 4 | parked: data (publisher B statistics' new portal, keyless history not verified) |
| M5 | `insider-tell` (signals intelligence: traffic analysis x SEC aggregate insider trades) | US market | 4 | parked: data (1-2 GB; SEC asks for a contact e-mail in the User-Agent) |
| M2 | `auction-concession` (orthopaedics: Wolff's law x Treasury auction bid-to-cover) | TLT | 3 | killed in other words (W9, W88: the inventory premium) |
| M3 | `foreign-duration` (obstetrics: Fick transfer x TIC foreign net purchases of Treasuries) | TLT | 3 | killed in other words (W23); shown as W89's cell 7 on stocks |
| M9 | `reserve-gasp` (pulmonology: FEV1/FVC x discount-window credit) | US market | 2 | killed in other words (W26, W39) |
| M8 | `dissent-count` (philology: stemmatics x FOMC dissents) | US market | 2 | killed in other words (W66 / W70 / W74) |
| M10 | `issue-bearing` (pomology: alternate bearing x Z.1 net equity issuance) | US market | 2 | killed in other words (W46) |
| M11 | `allocation-share` (cartography: Tissot x Z.1 equity allocation) | US market | - | filtered F2 (a transform of the price level) |
| M6 | `miner-stress` (viticulture: crop water stress x miner revenue per hash) | BTC | - | filtered F2 (a transform of BTC's price) |
| M7 | `holder-basis` (radiology: dose register x MVRV) | BTC | - | filtered F2 (a transform of BTC's price path) |
| M12 | `oxygen-reserve` (mountaineering physiology x money-fund assets) | US market | - | filtered F1 (contrarian count) |
| M13 | `burn-rate` (pyrotechnics: Vieille's law x ETH burn) | ETH | - | filtered F1 (on-chain news) |
| M14 | `coin-rush` (philately x US Mint gold-coin sales) | gold | - | filtered F1 (contrarian count) |

**W92 not used**: the two candidates at 4 are parked on data the lane could not get cleanly
under its rules; every other candidate is killed in other words or filtered.

## Step 2. W89 `foreign-tide`

**Mechanism.** A release upstream reaches the fields as a routed, persistent wave. Foreign
investors' net buying of US stocks persists month to month and pushes prices while it lasts
(Froot, O'Connell and Seasholes 2001); the flow is published six to seven weeks after the month,
but the coming months' flow is not public. Claim: the larger foreigners' net purchases of US
stocks as a share of their gross trading, the higher the US market's excess return in the month
after it is known, beyond the market's own past returns and variance (b > 0).

**Rule (frozen).** D(m) = sum of net purchases ([4] - [10]) over flow months m-4 .. m-2 over the
sum of gross ([4] + [10]), TIC S Grand Total; row m enters at the end of m+1 (the newest flow
month three full months old); outcome French Mkt-RF of month m+2; controls c12, c1, rv
(wide-28's); NW 2; rows 1985-12 .. 2023-03. Pass: b > 0, t >= 2, rank <= 2 of 41 earlier-dose
calendars (k 25..103 months, odd) and, if acf1 >= 0.8, of 41 surrogates (seed 5689).

**Dry run** (`results/wide-56-dry.md`): D 1977-05 .. 2023-03 (551 months), SD 0.035 (gate rows
mean +0.0095, SD 0.026; D > 0 in 70% of rows); acf1 0.915, end gap 2.21: **IAAFT surrogates,
gating**; 448 gate rows, all 40 shifted doses defined on each; corr(D, c12) +0.22 (positive,
as guessed; return chasing is one reading), corr(D, rv) +0.03; rho_k from -0.03 to +0.32
(highest at k 47-51 and 97-99 months). #272 regime line: at the mid-sample cut 2005-01-01 the dose falls 0.48 SD and the
outcome rises 0.02 SD, favours b < 0: no flag; at the 2009 cut (shown) also b < 0, no flag.
Smoothing screen on D: class mild (3a), acf1 of first differences +0.36, as a three-month sum
makes it by construction.

**Result.**

| | b (% Mkt-RF per unit D) | per SD | NW t | rank, shifted | rank, IAAFT (gating) | rank, phase (shown) |
|---|---:|---:|---:|---:|---:|---:|
| W89 | -10.64 | -0.27 | **-1.11** | 38 of 41 | 36 of 41 | 33 of 41 |

Nulls: shifted t median -0.30, SD 0.81, 5-95% -1.14 .. +1.61; IAAFT median +0.06, SD 1.10; phase
median +0.26, SD 1.16. **W89 fails on the sign, on t and on both ranks. R89 (US residents' net
purchases of foreign stocks against EFA) not run.**

**Shown cells (not gating; results file).** Every cell on the full rows has a negative t
(-0.57 to -1.50): 3-month horizon -1.50; one-month dose -1.17; no controls -0.90; one month
less delay -1.22; first half 1985-12 .. 2004-07 -1.21, second half 2004-08 .. 2023-03 +0.78;
without the 2008-09 crisis -1.25; flow scaled by the 12-month mean of gross -1.17; all defined
rows from 1977 -0.57; Total Europe alone -1.28. Cell 7 (M3, foreigners' net purchases of
Treasuries, no predicted sign): +1.63.

**Timing caveat (review).** The release lag used (six to seven weeks) is the modern monthly
TIC press-release schedule; the lane did not check when the 1977-1990s months were first public
(then in the Treasury Bulletin), so "the extra margin covers the older Bulletin schedule" (card)
is unverified, and the early rows may not be strictly as known, besides the vintage caveat
(today's revised amounts). Either would favour a pass, not the wrong-sign fail seen.

**Reading (post hoc, descriptive).** No sign that known foreign buying is followed by higher US
returns; the lean is the other way in the first half and in most cells, and the second half is
positive but weak (t +0.78), so neither a persistent-flow premium nor its reverse is shown. The
dose follows the market's past year (corr with c12 +0.22); reading that as Bohn and Tesar's
return chasing rather than a hidden-flow premium is interpretation, not tested here. The
Treasury-flow cell's +1.63 is one of eleven shown cells and was killed in other words before any
number (W23); it is not a lead.

## Counting

- The card proposed new (cross-border portfolio flow pressure on the US stock market; no earlier
  gate read a foreign flow into stocks), with W23's mechanism as the reviewer option. **Lead's
  call after review (reversible by the owner): W89 under W23's mechanism** (`custody-selling`:
  foreign capital flow price pressure on one US asset class), as the TFF gates went under W22's.
  It adds one gate and no mechanism. W92 returned unused to the lead.
- After this lane (on `main` after W90 and W91, wide-55 #365): **132 mechanisms, 29 tested by
  a strategy, none passed; 91 gates, five kill-only passes, bar 0.10 / 132 = 0.00076.**

## Follow-ups

- WIDER: M4 `vault-flow` (central banks' gold purchases to gold's return, score 4) if a keyless
  history of official gold reserves exists (publisher B's new data portal or a static file); one fetch,
  card first.
- OWNER (parked, lead's call): M5 `insider-tell` (score 4) needs SEC's insider-transaction data
  sets; SEC's access policy asks for a contact e-mail in the User-Agent, which lane rules forbid.
  Only with a project bot address the owner approves.
- DEEPER (low priority): none. The TIC file stops at the February 2023 series break; extending
  W89 past it would be a redo after the number (card's "do not redo").

## Do not redo

W89 on any other window, delay, scaling, horizon, country group or security type (the shown
cells are shown, not gates); the Treasury-flow cell as a gate (killed in other words by W23).
