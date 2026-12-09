# Wide 61: the real economy's physical side, screened on data and look-ahead before any number; both gates dead (W101 `invest-rate`: the business fixed-investment rate as known does not forecast the US market's next month, t -0.54, rank 31 of 41; W102 `public-capital`: the government investment rate has the wrong sign, t -0.05)

Lane `wide-61` (WIDER, desktop lead), 2026-12-07 (UTC, about 20:25-21:00). Branch `wide-61`
(from `main` fb2c570), PR #390 into `main`. Research only: fake money, keyless public data, no
change to the gym, the daily runner or the live strategies. Train only: no dose month after
2025-08, French data read to 2025-10. **Downloads 0.5 MB** to `<cache>/wide-61/` (not committed;
`research/lib/wide61_fetch.py`): Philadelphia Fed RTDSM quarterly vintages of real business fixed
investment and real output (487 KB) and seven P8 graph CSVs (30 KB). robots.txt read for both
hosts (P8: all allowed but graph images and search, crawl delay 1 s; philadelphiafed.org:
`/api/`, error pages and search disallowed). Generic User-Agent. Cached: French factors. **No
Yahoo file and no request to any Yahoo host.** The sibling lane wide-60 worked the
financial-plumbing pool; this lane stayed on physical activity.

- Card [`cards/wide-61.md`](cards/wide-61.md), pushed before any number (bddd119, 20:38:56 UTC;
  time stamp in d5e0ec6, before any number). Before the card only dates, counts, vintage labels
  and lags were printed (listed on the card).
- Code `research/lib/wide61.py` (wide-28's monthly design through `wide55.Gate` / `run_gate`,
  as W96, W98), offline tests `tests/test_wide61.py` (5).
- Output [`results/invest-rate.md`](results/invest-rate.md),
  [`results/public-capital.md`](results/public-capital.md) (dry run
  [`results/wide-61-dry.md`](results/wide-61-dry.md), pushed 6c5f640 before the real run). One
  dry run, one real run; no code changed between them.

**Count carried in** (`gate-null.md` on `main` at launch, recounted): **134 mechanisms, 29
tested by a strategy, none passed; 94 gates, five kill-only passes (W32, W36, W45, W53, W73),
each killed by its replication; bar 0.10 / 134 = 0.00075.** Pending: #387 (wide-59, W97 and W98).

## Step 1. Screen on data and look-ahead (before any number)

Most physical-activity meters were already spent: electricity (W36, R36), capacity utilisation
(W81), inventory growth (W48), industrial production (W80, W83), housing starts (W98), freight
and trade volume (parked under W36), vehicle miles (wide-31), firm births (wide-28). Fixed
investment in plant and equipment had never been read; public investment was wide-50's
unspent P1. Grepped terms and the full table are on the card.

| # | Candidate | Data | Look-ahead | Decision |
|---|---|---|---|---|
| S1 | `invest-rate` (Cochrane 1991; Goyal-Welch `ik`) | RTDSM quarterly vintages 1965Q4-, P8 BEA A008RC quarterly, BEA A191RC quarterly, private stock | **as known** | **W101** |
| S2 | `public-capital` (Belo and Yu 2013) | P8 quarterly 1947-, annual stock 1925- | revised; no separate series in real time before 1996 `[memory]` | **W102** |
| S3 | inventory-to-sales ratio | 1967- / 1992- | revised | W48's class |
| S4 | new orders / shipments (Jones and Tuzel 2013) | 1992- only | revised | short; W48's |
| S5 | light-vehicle sales | 1976- | low | W36's / W38's premium |
| S6 | rail carloads, truck tonnage | 2000- only | low | short; parked under W36 |
| S7 | non-energy mining output | IP component | revised | no premium reading of its own |
| S8 | business formation (BFS) | 2004- | back-filled | short, look-ahead |
| S9 | billion-dollar disasters (NOAA) | 1980-, retired 2025 `[memory]` | **high** (selection by later cost estimates) | look-ahead; W30's channel |

## Step 2. W101 `invest-rate`

French Mkt-RF of month m+2 (row m enters at the end of m+1) on D(m) = r(L) minus the mean of r
over L-40 .. L-1, r = ln(real business fixed investment / real output) in the latest RTDSM
quarterly vintage dated by the middle of m+1, L its last quarter; controls c12, c1, rv; NW 2; 616
rows 1974-05 .. 2025-08; predicted b < 0 (a high investment rate, a low cost of capital).

- Dry run: D 1965-10 .. 2025-08 (719 months, all real time, no gaps), acf1 0.984, end gap 0.26,
  so phase surrogates gate (IAAFT shown; the card guessed phase); rho_k +0.41 (k 25) falling
  through zero near k 67 to -0.46 (k 103): an investment cycle of about eleven years;
  corr(D, c12) -0.06, corr(D, rv) +0.17; regime line at the mid-sample cut 2000-01-01 no flag, at
  2009 FLAG (easy side: the post-2009 rows favour b < 0); smoothing screen `stale` (the
  quarterly step, as designed).
- **Gate: b -1.23 % a month per unit of D (-0.11 % per SD 0.085), NW t -0.54; rank of t 31 of 41
  earlier-dose calendars (most negative = 1; shifted median -1.30, SD 0.73, 5-95% -2.43 ..
  -0.21) and 17 of 41 phase surrogates (gating; IAAFT 13 shown). FAIL on the t and both ranks.**
- The shifted null leans negative: calendars k 79..89 months give t -2.0 .. -2.5. They sit in
  the anti-phase of the eleven-year cycle (rho_k -0.2 .. -0.3), so it is slow-dose width again,
  as W97 and W98; the true dose is less negative than three quarters of its own past.
- Shown cells: 12 months t -0.54; **Cochrane's level ln(BEA A008RC quarterly / private nonresidential stock of
  the year before), today's vintage, -1.42**; today's nominal BEA A008RC quarterly / BEA A191RC quarterly detrended -0.50; no
  controls -0.32; **rows 1974-05 .. 1999-12 +1.88, 2000-01 .. 2025-08 -2.84**; without 2008-09 ..
  2009-06 -0.38; as-known four-quarter investment growth -0.25; newest vintage -0.83.
- Post hoc, not a test: the sign flips between the halves (wrong sign to 1999, the predicted
  sign after 2000, the side the 2009 regime line flags as easy). A forecast that works in one
  half with the opposite sign in the other is what the shifted family's width already says:
  no stable timing. Cochrane's own level form (-1.42) was not ranked against any null; it is a
  shown cell, not a second try, and the gated form was fixed for the as-known vintages.

## Step 3. W102 `public-capital`

French Mkt-RF of month m+2 on D(m) = ln(gross government investment of quarter q* / government
net stock of year(q*) - 1), q* the latest quarter whose last month is <= m-1 and whose prior
year's stock is out (from October of year(q*)), P8 today's vintage; controls c12, c1, rv; NW 2;
832 rows 1956-05 .. 2025-08; predicted b > 0.

- Dry run: D 1947-10 .. 2025-08 (935 months), acf1 0.995, end gap 2.29, so IAAFT gates (phase
  shown; as guessed); rho_k +0.93 (k 25) .. +0.35 (k 103); corr(D, c12) -0.09, corr(D, rv)
  -0.37; regime lines at the mid-sample cut 1991-01-01 and at 2009 no flag (both favour b < 0,
  against the prediction: the rate fell by 1.3-1.7 SD while returns rose slightly); smoothing
  screen `stale` (the quarterly step).
- **Gate: b -0.04 % a month per unit of ln rate (-0.01 % per SD 0.211), NW t -0.05 (predicted
  b > 0); rank of t 4 of 41 earlier-dose calendars (most positive = 1; shifted median -0.47, SD
  0.22, 5-95% -0.74 .. -0.03) and 18 of 41 IAAFT surrogates (gating; phase 24 shown). FAIL on the
  sign, the t and both ranks.** The shifted rank 4 only reflects a narrow, wholly negative
  shifted null (the level moves so slowly that every calendar reads the same downward drift).
- Shown cells: 12 months -1.31; detrended +0.93; no controls -1.05; **rows 1956-05 .. 2010-12
  +0.86, 2011-01 .. 2025-08 -1.60**; rows 1996-01 .. 2025-08 -1.81; without 2008-09 .. 2009-06
  +0.08; ln(government investment / GDP) +0.57; W101's rows -0.77. The predicted sign shows
  weakly only in Belo and Yu's own era (t +0.86, not significant); after their sample, and on the
  rows where the series existed in real time, the sign is wrong.

## Verdicts

- **W101 `invest-rate`: dead.** The business fixed-investment rate as known, against its own ten
  years, carries no forecast of the US market's next month or year in 1974-2025 beyond what its
  own past values give; investment growth and the newest vintage agree.
- **W102 `public-capital`: dead.** The government investment rate does not forecast the US
  market with the predicted positive sign; after 2010 and from 1996 it leans the other way.
- Neither was replicated (none fixed). Both are kill-only gates; with both failing, nothing
  changes in the book.

## Limits

- **W102 is revised data, not as known.** Today's NIPA and fixed-asset vintages; government
  investment was first published apart from government consumption in the 1996 comprehensive
  revision `[memory]`, so rows before 1996 read a series no investor had (cell 5 keeps only the
  rows after). P8 vintage holds vintages of the investment series only from 2012-13 (wide-50); not
  used.
- **W102's dose is scaled by 1,000** (investment in billions over a stock in millions): a constant
  added to ln s, which moves no b, t or rank; the dry run's mean -9.60 reads as ln(0.068). The
  same holds for W101's cell 2.
- **W101's vintage dating** (the middle of the quarter's second month) is from memory `[memory]`,
  supported by the coverage (vintage 2025Q4 lacks the shutdown-delayed 2025Q3). If a vintage
  were dated later in its quarter, a row could read it up to about two weeks early; the dose is a
  quarterly step with acf1 0.98, so this cannot move t -0.54 into a pass.
- W101 uses real (chained) investment over real output within each vintage; chained ratios are
  not shares, which is why the dose is taken against its own ten years. Cell 3 (nominal, today's)
  agrees (-0.50).
- Cochrane's level (cell 2) and Belo and Yu's own I/K use today's capital stocks, which are
  revised and appear about nine months after the year `[memory]`.
- W102's dose came from P8; the run's P8-use review (lane p8-exit-1, owner rule
  2026-12-07: only uses the terms allow) may re-source it from primary BEA tables; the verdict is
  not expected to change.

## Counting

- Card's proposal: **W101 under W48's mechanism** (q-theory: investment reveals the cost of
  capital; W48 read inventory investment; reviewer options new or W36's, since the investment rate
  is the most cyclical part of output and many physical-activity doses honestly belong under
  W36's output-gap premium); **W102 new** (public capital as a shared input raising private
  firms' risk exposure; reviewer option W48's).
- **Lead's call after review (Desktop lead 2026-12-07, reversible by the owner): W101 counted
  under W48's mechanism** (q-theory: firms' investment reveals their cost of capital): +1 gate, no
  mechanism. **W102 counted as a new mechanism** (public capital as a shared input, Belo and Yu
  2013): +1 mechanism, +1 gate.
- On `main` after W97 and W98 (wide-59, #387; unchanged by #378 and #389): 135 mechanisms, 96
  gates. After this lane: **136 mechanisms, 29 tested by a strategy, none passed; 98 gates
  (main's 96 plus W101 and W102), five kill-only passes (W32, W36, W45, W53, W73), each killed by
  its replication; bar 0.10 / 136 = 0.00074.**
- Honest note on the pool: of nine physical-side candidates, seven were short, look-ahead-bound
  or already one of W36's / W48's meters. The physical side is close to spent as a source of
  single-series US market-timing gates.

## Follow-ups (not done here)

- WIDER: none in this pool with long keyless as-known data. A cross-country investment-rate panel
  (publisher A quarterly national accounts) would be the only new power, and only if a lead appears;
  none did.
- DEEPER: none. Both doses are spent: do not redo with other windows, detrending lengths, levels,
  horizons, vintages, investment aggregates (equipment, structures, I/K) or government levels.
