# Wide 60: the banking system's balance sheet as a risk-appetite state, screened on data and look-ahead before any number; two gated: W99 `bank-safe-share` passes kill-only (banks' Treasury and agency share of bank credit against its own ten years forecasts the US market's next month, t +2.71, rank 1 of 41 in both nulls), but unreplicated, and its sign reverses after 2008 (post hoc, t -1.77); W100 `noncore-funding` dead (t -1.44, ranks 16 and 5 of 41)

Lane `wide-60` (WIDER, desktop lead), 2026-12-07 (UTC, about 20:30-21:05). Branch `wide-60`
(from `main` fb2c570), PR #391 into `main`. Research only: fake money, keyless public data, no
change to the gym, the daily runner or the live strategies. Train only: no dose month after
2025-08, French data read to 2025-10. **Downloads 8.6 MB** to `<cache>/wide-60/` (not committed;
`research/lib/wide60_fetch.py`): six P8 graph CSVs (0.10 MB) and P8 vintage month-end vintages of
the same six H.8 series (113 files, 8.54 MB); scratch probes of coverage (about 0.3 MB) in the
lead's scratch dir. robots.txt read for both hosts (P8: all agents allowed but graph images,
the graph landing page and search, crawl delay 1 s; P8 vintage: the same, crawl delay 2 s, kept).
curl's default User-Agent, no contact e-mail. Cached: French factors. **No Yahoo file and no
request to any Yahoo host.**

- Card [`cards/wide-60.md`](cards/wide-60.md), pushed before any number (fa74953, 20:39:37
  UTC); addendum a4ef9ff before any number (W100's P8 vintages start 2012-08 and 2019-08, so
  its as-known cell is short and a cell 2c was added). Before the card only dates, counts, file
  sizes and HTTP status codes were printed (listed on the card).
- Code `research/lib/wide60.py` (wide-28's monthly design through `wide55.Gate` / `run_gate`,
  as W96-W98), offline tests `tests/test_wide60.py` (4), post hoc split
  `research/lib/wide60_posthoc.py`.
- Output [`results/bank-safe-share.md`](results/bank-safe-share.md),
  [`results/noncore-funding.md`](results/noncore-funding.md) (dry run
  [`results/wide-60-dry.md`](results/wide-60-dry.md), pushed a0ac287 before the real run).
- **One fix between the first and second dry run, before any outcome number:** P8 serves H.8
  borrowings (`H.8 B3094NCBAM`) in USD millions and the other five series in billions; the first
  dose-only dry run showed W100's dose SD at 0.0035 (the share near 1), the units were checked
  (dose magnitudes only) and borrowings divided by 1,000. The pushed dry run is the second one.
  One real run; no code changed between the pushed dry run and the real run.

**Count carried in** (`gate-null.md` on `main` at launch, recounted): **134 mechanisms, 29
tested by a strategy, none passed; 94 gates, five kill-only passes (W32, W36, W45, W53, W73),
each killed by its replication; bar 0.10 / 134 = 0.00075.** wide-59 (#387, W97 and W98) was not
yet on `main` at launch; it merged during the lane (main after #387: 135 mechanisms, 96 gates, bar
0.00074, recounted at the merge of `origin/main` into this branch).

## Step 1. Screen on data and look-ahead (before any number)

Grepped terms and the spent list are on the card. Margin debt, fund flows, money-market funds,
auction bid-to-cover, the bill share and debt maturity, the Fed's balance sheet, foreign flows,
positioning, issuance and credit-boom quantities were all spent; the **composition** of bank
assets and of bank funding was never read.

| # | Candidate | Data | Look-ahead | Decision |
|---|---|---|---|---|
| S1 | `bank-safe-share` (Treasury and agency securities / bank credit; Bernanke-Blinder, Adrian-Shin) | P8 H.8 monthly 1947- | revised; P8 vintages from 2000-01 | **W99** |
| S2 | `noncore-funding` (large time deposits plus borrowings / deposits plus borrowings; Hahm, Shin and Shin 2013) | P8 H.8 monthly 1973- | revised; P8 vintage from 2012-08 (2019-08 for borrowings) | **W100** |
| S3 | commercial paper / financing mix (Kashyap, Stein and Wilcox) | P8 from 2001 only | low | not gated: short |
| S4 | broker-dealer asset growth (Adrian, Moench and Shin) | Z.1 quarterly 1945- | revised | not gated: quarterly; follow-up |
| S5 | Treasury auction tails | when-issued yields not keyless | - | not gated; bid-to-cover is W9 / W88's |
| S6 | excess bond premium (Gilchrist and Zakrajsek) | Fed CSV 1973- | **re-estimated on the full sample** | not gated: look-ahead |
| S7 | bank loan growth, loans to deposits | H.8 | revised | W51 / W54 / W68's mechanism |
| S8 | C&I loan share | H.8 1947- | revised | W36's channel (lagging cycle meter) |
| S9 | bank cash assets, reserves | H.8, H.3 | 2008 break | `liquidity`'s ground |
| S10 | money funds, margin debt, fund flows, bill share | - | - | spent |

## Step 2. W99 `bank-safe-share`

French Mkt-RF of month m+2 (row m enters at the end of m+1) on D(m) = ln x(m) minus the mean of
ln x over m-120 .. m-1, x = H.8 B1003NCBAM / (H.8 B1002NCBAM + H.8 B1020NCBAM) (H.8, all commercial banks, SA, P8
today's vintage); controls c12, c1, rv; NW 2; 721 rows 1965-08 .. 2025-08; predicted b > 0 (a
high safe share, risk-averse banks, a high premium).

- Dry run: D 1957-01 .. 2025-08 (824 months), acf1 0.998, end gap 1.89, so IAAFT surrogates gate
  (phase shown); rho_k +0.73 (k 25) falling to +0.39 (k 103); corr(D, c12) **+0.38** (the card
  guessed negative: the safe share rises after market gains, as loans lag), corr(D, rv) -0.06;
  regime line at the mid-sample cut 1995-08-01 no flag, **at 2009 FLAG (easy side)**: the dose
  sits 0.98 SD higher after 2009 and the outcome 0.19 SD higher; smoothing screen `smoothed`
  (a 120-month detrend of a stock ratio); the as-known dose (P8 vintage, 308 rows 2000-01 ..) has
  correlation +0.997 with today's.
- **Gate: b +2.31 % a month per unit of D (+0.44 % per SD 0.19), NW t +2.71; rank of t 1 of 41
  earlier-dose calendars (most positive = 1; shifted median +0.56, SD 0.78, 5-95% +0.02 .. +2.29;
  the nearest calendars k 25..37 reach +2.07 .. +2.41) and 1 of 41 IAAFT surrogates (gating;
  median -0.18, SD 1.11; phase 1 of 41 shown). PASS (kill-only), unreplicated.**
- Shown cells: 12 months t +2.99; **as known (P8 vintages) 2000-01 .. 2025-08 +2.87** (today's same
  rows +2.80); all securities over bank credit +1.82; no controls +2.49; halves 1965-1995
  **+1.54** / 1995-2025 +2.60; without 2008-09 .. 2009-06 +2.61; level ln x +1.92. Every cell
  has the predicted sign; revisions do not matter (as known and today's agree to 0.07 in t).
- **Post hoc (not carded; prompted by the dry run's 2009 flag; verdict unchanged):** rows
  1965-08 .. 2008-12 **t +2.41**, rank 1 of 41 earlier-dose calendars (max +2.24), n 521; rows
  2009-01 .. 2025-08 **t -1.77**, rank 41 of 41 (all 40 shifted t higher), n 200. The full-sample
  pass comes from 1965-2008; after 2008 the within-period relation has the other sign. The full
  sample's t sits between the two because the post-2009 rows add a level shift on the easy side
  (dose and returns both higher), which the flag warned of. A plausible reason is regulatory:
  from 2009 (Fed purchases, reserves, then the liquidity coverage ratio from about 2015
  `[memory]`) banks hold Treasuries and agency MBS because rules and ample reserves make them,
  not because their risk appetite fell, so the dose no longer reads risk appetite.

## Step 3. W100 `noncore-funding`

French Mkt-RF of month m+2 on D(m) = ln x(m) minus the mean of ln x over m-120 .. m-1, x = (large
time deposits + borrowings) / (deposits + borrowings), H.8, P8 today's vintage; controls c12,
c1, rv; NW 2; 409 rows 1991-08 .. 2025-08; predicted b < 0.

- Dry run: D 1983-01 .. 2025-08 (512 months), acf1 0.998, end gap 1.76, IAAFT gating (phase
  shown); rho_k +0.67 (k 25) to +0.13 (k 103); corr(D, c12) -0.25, corr(D, rv) +0.18; regime lines
  at the mid-sample cut 2008-08-01 and at 2009 **FLAG (easy side)** (dose 1.5 SD lower after the
  cut: wholesale funding collapsed when QE flooded banks with deposits); smoothing screen
  `smoothed`; as-known corr +0.999 (74 rows from 2019-07), large time deposits / deposits as known
  +0.998 (158 rows from 2012-07).
- **Gate: b -1.48 % a month per unit of D (-0.31 % per SD 0.21), NW t -1.44; rank of t 16 of 41
  earlier-dose calendars (shifted median -0.90, SD 0.75, 5-95% -2.06 .. -0.05) and 5 of 41 IAAFT
  surrogates (gating; phase 8 shown). FAIL on the t and both ranks.**
- Shown cells: 12 months -1.53; as known 2019-07 .. +2.02 (today's same rows +1.93; 74 rows,
  the other sign); large time deposits / deposits as known 2012-07 .. +0.62 (today's +0.60);
  large time deposits / deposits on all rows -2.08; no controls -1.44; halves -1.36 / -0.35;
  without 2008-09 .. 2009-06 -1.36; level -1.48.
- The shifted null leans negative (median -0.90; k 25..41 near -2.0): noncore funding two to
  three years earlier lines up with the next month as well as today's does. Slow-dose width, not
  a lead; the predicted sign lives in the pre-2008 rows and the easy-side regime shift.

## Verdicts

- **W99 `bank-safe-share`: kill-only pass, unreplicated, and fragile.** t +2.71 clears 2 and
  ranks first in both nulls, with every shown cell on the predicted side and the as-known dose
  agreeing. But it is one series in one market; the nearest earlier calendars come within 0.3 of
  the true t; the dry run flagged the 2009 cut on the easy side; and post hoc the relation is
  t +2.41 in 1965-2008 and t -1.77 in 2009-2025. A kill-only pass does not reach the family bar
  (smallest rank p 1/41 = 0.024 against 0.10 / 137 = 0.00073): nothing changes in the book. As
  with the five earlier kill-only passes, it needs a replication fixed before it is run (below).
- **W100 `noncore-funding`: dead.** The noncore share of bank funding does not forecast the US
  market's next month beyond what its own earlier values and its surrogates do; the as-known
  post-2012 cells have the other sign.

## Limits

- **Both gates use revised data, today's vintage.** H.8 levels are benchmarked and
  break-adjusted (structure changes, the 2010 consolidation of securitized loans `[memory]`).
  As-known checks: W99's P8 vintage cell covers 2000-01 .. 2025-08 (308 rows) and agrees with today's
  (t +2.87 vs +2.80, dose corr +0.997); before 2000 no vintage is on P8 vintage, so 1965-1999 rows
  are revised-only. W100's series were renamed on the H.8 and P8 vintage holds them only from 2012-08
  (borrowings 2019-08); borrowings were revised substantially (a 2019 vintage shows January 2007
  about 15% below today's value, seen while checking units), so W100's pre-2012 rows rest on
  today's vintage alone.
- **Publication lag.** The H.8 monthly level for month m appears in the release in the second
  week of m+1 `[memory]`; the vintage dated the last day of m+1 holds month m in every P8 vintage
  file read (checked by dates). The row enters at the end of m+1, so the lag is covered.
- **Borrowings units:** P8 serves `H.8 B3094NCBAM` in USD millions (the other series in
  billions); converted before the pushed dry run. Borrowings are taken as P8 serves them
  (no seasonal adjustment applied).
- **The 2009 regime:** both doses shift by about 1 to 1.5 SD after 2008 (ample reserves, QE,
  liquidity regulation), on the easy side for both predicted signs (`gatenull6` FLAG). The flag is
  descriptive by rule; for W99 the post hoc split above is the honest reading.
- No replication was fixed on the card for either gate (no cached bank balance-sheet series for
  another market).
- P8 use is under review by a separate lane (p8-exit-1; owner rule 2026-12-07:
  only uses the terms allow); no action here, the verdicts are not expected to change.

## Counting

- Card's proposal: **W99 new** (intermediary balance-sheet quantities: the composition of bank
  assets as the price of risk; reviewer options W39's `bank-capital-premium` or W51's credit-boom
  mechanism); **W100 under W99's mechanism** (the same risk appetite read from the funding side;
  reviewer option W39's for both).
- **Lead's call after review (Desktop lead 2026-12-07, reversible by the owner): W99 counted new
  (intermediary risk appetite read from bank portfolio composition); W100 under W99's
  mechanism.** On `main` after wide-61 (#390; 136 mechanisms, 98 gates): **137 mechanisms, 29
  tested by a strategy, none passed; 100 gates, six kill-only passes (W32, W36, W45, W53, W73,
  W99): five killed by their replications, W99 pending its replication R99 (queued as a lane,
  carded before any number: another country's bank government-securities share against that
  market, pre-2008 rows gating); bar 0.10 / 137 = 0.00073.** Nothing changes in the book.

## Follow-ups (not done here)

- **DEEPER (needed for W99): a replication R99, carded before any number.** Options, in order of
  independence: (a) another country's monthly bank balance sheet (government securities over
  bank credit) against that country's market return; candidate keyless sources must be checked
  for robots and terms first (the ECB Data Portal disallows scripts, wide-32; the Bundesbank,
  Bank of England and Bank of Canada / Statistics Canada are untested here); (b) forward rows
  from 2025-09, too few for years. The post hoc 2009 reversal should be part of R99's card: a
  replication sample after 2008 would be expected to fail under the regulatory reading, so a
  pre-2008 foreign sample is the fair test, with the post-2008 rows a shown cell.
- WIDER: S4 broker-dealer asset growth (Adrian, Moench and Shin; Z.1 quarterly 1952-), only as
  a quarterly design and under W99's mechanism (W99 counted new, lead's call).
- DEEPER for W100: none. Do not redo W99 or W100 with other windows, shares, detrending lengths,
  horizons, vintages or sub-periods; the post hoc split is shown, not a gate.
