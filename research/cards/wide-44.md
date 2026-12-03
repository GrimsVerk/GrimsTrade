# wide-44 card: W72 `storage-premium`, physical inventories against their five-year norm as a commodity-futures risk-premium dose (gate WTI crude 1996-2023, replication natural gas 1994-2023)

Lane `wide-44` (WIDER), written 2026-12-03 (UTC) **before any value of the dose or of the
outcome was read** (card pushed first; the commit time is in git). Candidate: wide-22's E2
`storage-premium` (`research/ideas.md`, wide-22 table; `tries.md` note row 2026-11-25 21:10,
score 5, parked on power and F2 cost).

Gate id **W72**, replication **R72**. `main`'s `gate-null.md` ends at W71 (W42, W52, W67 unused).
If another lane lands a W72 first, the merging lead renumbers; the card keeps W72.

## Why this candidate (the pick)

The task: the highest-scored untested candidate in `ideas.md` whose mechanism is new and that
can be tested on keyless data. Score 6 rows: `patent-surge` (gated W50) and `deficit-premium`
(gated W57) are done; `quake-supply-spillover` is parked on power 0 and input-output weights
that are not keyless. Score 5 rows, untested:

| Candidate | Why not picked |
|---|---|
| `lending-standards` (wide-32 V2) | US SLOOS is keyless (FRED), but the candidate as scored ("tightening predicts **lower** returns", Chava, Gallmeyer and Park, JME 2015, who trace it to cash-flow news) is an under-reaction to a public quarterly survey: not a premium, so it fails F1 on a strict reading; the premium reading (tightening, then **higher** returns) is the intermediary / bad-times premium of W39 and W38/W59/W71, not a new mechanism. Its own row says power 1 needs euro-area BLS data, whose host disallows scripts and AI agents; BoE IADB disallows `/boeapps/iadb` in robots.txt. |
| `river-freight` (wide-21 S3) | fails its own size check (stated in its row) |
| `crackdown-shock`, `fraud-revelation`, `jackpot-substitution` | no keyless dated data (their rows) |
| `scotus-business` / `news-novelty` | cause 0 / narrative channel dead (W34) |
| **`storage-premium` (wide-22 E2)** | **picked**: a risk premium (F1 (b)), a mechanism no gate has touched (below), and keyless data that are longer than its row assumed: EIA publishes NYMEX contract-1 and contract-2 daily prices (crude from 1983-85, natural gas from 1994) and weekly / monthly inventories, so the outcome is a real futures excess return, not UNG's 2007-on ETF |

## What was seen before this card (disclosed)

- `www.eia.gov/robots.txt` (2026-12-03): `User-agent: *`, `Allow: /`, a list of disallowed
  paths that does not include `/dnav/`; no crawl delay (requests sent 2 s apart). EIA data are
  US government work (public domain).
- Downloaded 2026-12-03 02:50 UTC with curl's default user agent to the local cache
  `wide-44/eia/2026-12-03/` (2.0 MB; sha256 in the record): `RCLC1d.xls`, `RCLC2d.xls` (Cushing
  WTI futures contracts 1 and 2, daily), `RNGC1d.xls`, `RNGC2d.xls` (Henry Hub natural gas
  futures contracts 1 and 2, daily), `WCESTUS1w.xls` (US crude stocks excluding the SPR,
  weekly), `N5020US2m.xls` (US working gas in underground storage, monthly), `MCESTUS1m.xls`
  (monthly crude ex SPR; starts 2005, not used). **Seen: sheet names, the header text, first and
  last dates, row counts and the dates of blank cells only; no value was printed.** RCLC1
  1983-04-04 .. 2024-04-05; RCLC2 1985-01-02 .. 2024-04-05; RNGC1 1994-01-13 .. 2024-04-05;
  RNGC2 1994-01-12 .. 2024-04-05 (EIA stopped the futures series in April 2024); WCESTUS1
  1982-08-20 .. 2026-11-27, no blanks; N5020US2 1973-01 .. 2026-09, blank 1973-01 .. 1975-08
  (29 months), complete after.
- Read before by other lanes: Yahoo `CL=F` and `USO` (the dead `oil` rule and screens,
  `oil_13w` in info-1 / slow-1), never against an inventory dose. No EIA inventory or futures
  file has been read in this repo before (grep of `research/` for `WCESTUS1`, `N5020`, `RCLC`,
  `RNGC`: none).
- **From general knowledge, before any number (a stated expectation, not a reading):** crude
  inventories were far above their five-year norm in 2015-2017 (the shale glut) and in 2020
  (the pandemic, contract 1 below zero on 2020-04-20, positive again at the April month end);
  both came with price crashes and steep contango, and prices recovered in 2016-2017 and from
  May 2020. Natural gas storage was very high in 2012 and 2015-2016 and very low after the
  2014 and 2022 winters. Because the outcome window starts two months after the stock month,
  these episodes can fall on either side; the shown cells below take them out.
- Literature: Gorton, Hayashi and Rouwenhorst (Review of Finance 2013): low inventories go with
  backwardation, high spot volatility and **higher futures risk premiums**, 31 commodities,
  about 1969-2006 `[memory]`; Kaldor (1939), Working (1949), Brennan (1958) on the theory of
  storage; Keynes / Hicks normal backwardation. Their time-series test on one commodity with
  2007-2023 data is not in them `[memory]`.

## Prior work, and why this is a new mechanism

| Record | What it measured | Status | How W72 differs |
|---|---|---|---|
| `ts-carry` (survey-4) | carry (dividend yield, bond yield minus bills; KMPV's carry is the futures basis for commodities) as a trend filter on SPY, QQQ, TLT | dead | carry is a **price** (F2 would fail for a basis dose); W72's dose is a **physical quantity** (barrels, cubic feet in storage), and its asset is a commodity future |
| `oil` rule, `oil_13w` screens (info-1, slow-1) | oil price momentum as an input for stocks and bonds | dead / flat | a price path, other assets |
| W48 `inventory-build` (wide-31) | US business inventories (manufacturing and trade) as a countercyclical equity-premium dose | dead (wrong sign) | macro inventories of all goods, equity premium; W72 is the storage of one storable commodity and the premium of its own futures (the theory of storage, not the business cycle) |
| W36 `grid-load-premium` (wide-22) | electricity sales growth as an equity-premium dose | dead by R36 | energy **demand** for the equity premium; W72 is energy **stocks** for the futures premium |
| W32 / R32 (food prices), W19 `enso-commodity` | weather to commodity prices | dead | weather, not inventories |
| `petro-recycling` (wide-15 X5) | oil exporters' asset sales | parked | a flow into financial assets |

**Count (argued now).** No earlier gate uses physical inventories, and no earlier gate's outcome
is a commodity futures excess return with an own-market dose. The channel (hedgers' price risk
that speculators must absorb is larger when stocks are thin, so the futures risk premium is
higher; Gorton, Hayashi and Rouwenhorst) is the theory of storage: **a new mechanism**, one
gate row (R72 a second row if it runs). Main reads 127 / 29 / 68; after this card **128
mechanisms, 29 tested by a strategy, 69 gates; family bar p < 0.10 / 128 = 0.00078**.

## F1 and F2

**F1 (b), a risk premium.** Inventories are public (EIA weekly since 1982, monthly before); the
mechanism is compensation for bearing commodity price risk that is larger when inventories are
low, earned over the window whether or not the dose is known. A forecast that relies on the
market ignoring the EIA report would fail F1; the card does not need that reading.

**F2 with controls (-1).** Storage answers prices: holders store more when the curve is in
contango (the futures spread pays storage), and prices fall when stocks pile up. Fixed now: the
gate controls for the future's own excess return over the past 12 months and the last month and
its realised variance (12 months of monthly returns). As W69 left the term spread out (the price
of the premium would absorb it), **the gate has no basis control**; the cell with the basis
(contract 2 over contract 1) is shown: it says whether the quantity adds anything to the curve,
and decides nothing.

## Score (ideas.md convention: wide-10 columns, wide-11 filters; before any number)

| Cause | Dose | Post-sample | Power | Unseen | Not killed | F2 cost | Score | Prior |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| 1 | 2 | 1 | 0 | 1 | 1 | -1 | **5** | 1% |

Same as wide-22's row. **Cause 1:** storage is a physical buffer whose size sets how much price
risk hedgers carry; signed. **Dose 2:** graded, dated by the EIA release. **Post-sample 1:** GHR
end about 2006; 2007-2023 is post-sample (about 60% of the gate rows). **Power 0:** one
commodity, a handful of glut and shortage episodes: kill-only. **Unseen 1**, **not killed 1**
(above). Prior 1% (the full-sample basis already carries most of what storage says).

## Hypothesis and sign (fixed before any number)

When a storable commodity's stocks are high against their seasonal five-year norm, the risk
premium on its futures is low (and the curve in contango): **predicted sign b < 0** (higher
dose in month m, lower futures excess return over months m+2..m+4). Ranks are taken on -t (the
most negative t ranks 1). A positive t is reported as wrong-sign and passes nothing.

## Rule (frozen)

- **Futures excess return** (no collateral yield; a futures position is already an excess
  return): r(n) = ln F1(n) - ln F2(n-1), with F1(n), F2(n) the contract-1 and contract-2
  settlement prices on the last day of month n with both quoted. The contract that is second
  at the end of month n-1 is first at the end of month n for both WTI (expiry about the 20th
  of the month before delivery) and Henry Hub gas (expiry three business days before the
  delivery month), so r(n) is the return of one held contract (assumption stated; a dry-run
  check prints the share of months with a month-end on or after the 25th). In %, 100 r(n).
  A month with a missing or non-positive month-end price gets no return.
- **Crude dose (gate):** S(m) = WCESTUS1 of the last week ending in month m (released the
  following Wednesday, so known by the end of m+1). D(m) = ln S(m) - mean over j = 1..5 of
  ln S(m - 12 j) (the five-year same-month norm, EIA's own presentation); undefined if any of
  the six is missing.
- **Entry** at the end of m+1. **Outcome** y(m) = 100 [r(m+2) + r(m+3) + r(m+4)], %, crude.
- **Controls** (known at entry): c12 = 100 sum of r over m-10 .. m+1; c1 = 100 r(m+1);
  rv = ln of the sum of (100 r)^2 over m-10 .. m+1. Constant.
- **Rows (gate):** m = **1996-03 .. 2023-11** with y and the controls defined (every one of the
  40 shifted doses below is then defined: D starts 1987-08 and 1996-03 - 103 = 1987-08);
  about 333 rows; the count is printed.
- **Statistic:** OLS of y on D and the controls; t of b with Newey-West **3 lags**
  (`wide28.fit`, `gatepower.dk_fit`); b in % over three months per unit of D (log points).

## Placebo nulls

- **Shifted (earlier-dose calendars):** D_k(m) = D(m - k), k = 25, 27, ..., 103 (40), on the
  gate rows. Each placebo dose is at least 25 months older than the real one and its outcome
  window never overlaps the real dose's (the real lag is 2-4 months; the smallest placebo lag is
  27-29 months), so no placebo recreates the real alignment. A seasonal dose could echo at
  multiples of 12 months: the dose is already measured against the same month's five-year
  norm, the shifts are odd (never a whole number of years), and the dry run prints
  rho_k = corr(D(m), D(m - k)) on the gate rows (descriptive).
- **Surrogates:** 40 of the full D series (1987-08 .. last), `gatenull2.surrogate_doses`, seed
  4472: IAAFT if |end - start| of D exceeds one SD in the dry run, else phase. **Gating if the
  dry run's lag-1 acf of D is 0.8 or more** (gate-null-2 practice), otherwise shown only. The
  other family is shown.
- **Pass (kill-only):** b < 0, t <= -2, rank of -t <= 2 of 41 in the shifted family and (when
  gating) <= 2 of 41 surrogates. Smallest honest p 1/41 = 0.024, far above the family bar
  0.00078: **a pass only says "not dead yet"; a fail kills the idea.**

## Replication R72 (fixed now; runs only if W72 passes)

**Natural gas**, same rule with: futures RNGC1 / RNGC2; dose from N5020US2 (monthly; published
in the Natural Gas Monthly about two months after the stock month, so the stock of month m is
used from the end of m+2: D_gas(m) = D_N5020(m - 1) in the same build, entry at the end of m+1);
rows m = **1994-02 .. 2023-11** with y and controls defined (the gas dose starts 1980-09
and lagged 1980-10; every shift is defined); the same 40 shifts, 40 surrogates of D_gas (seed
4472, family and gating by its own dry-run acf). Pass: b < 0, t <= -2, ranks <= 2 in the gating
families. Disclosed: GHR's sample includes natural gas futures to about 2006 (one commodity of
31). If W72 fails, R72 is not run and no gas b or t is computed.

## Shown cells (not gating; on the crude gate rows unless said)

1. Horizons 1 month (NW 1), 6 months (NW 6), 12 months (NW 12).
2. No controls.
3. With the basis control q(m) = ln F2(m+1) - ln F1(m+1) (the curve at entry; contango > 0).
4. Halves 1996-03 .. 2009-12 and 2010-01 .. 2023-11.
5. Without rows 2014-06 .. 2017-12 (the shale glut and crash) and, separately, without rows
   2019-10 .. 2020-12 (the pandemic glut and the negative contract-1 day).
6. Dose also detrended by its own mean over m-60 .. m-1 (the house's usual form, `wide30.detrend`).
7. Channel check (storage theory's first link): corr(D(m), q(m)), all gate rows.

## Diagnostics (descriptive, printed in the dry run before the real run)

- Rows, D's mean, SD, lag-1 acf (decides the surrogates' role, written down before the real
  run), |end - start| / SD, rho_k for k = 25..103, the month-end day check above.
- `smoothscreen1` on monthly ln S levels in 1982-1995, 1996-2009, 2010-2026 (crude) and
  1975-1993, 1994-2009, 2010-2026 (gas). Reported; a `smoothed` flag is noted, the surrogate
  family (which keeps the dose's spectrum) is the answer.
- **Era lines** (annual-size-1 asks for one; `gatenull6.regime_flag` / `dry_run_line`):
  the house cut 2009-01-01, and a second descriptive cut 2014-07-01 (the start of the shale-era
  glut, from general knowledge). Both use dose and outcome on the gate rows (the outcome's
  regime mean is a descriptive number read in the dry run; no b or t). If either FLAGs
  (the step alone favours b < 0), a negative gate t is read against cells 4 and 5.

## Process

Dry run (`DRY=1`: counts, acf, rho_k, screen, era lines; no b or t), then one real run. Code
`research/lib/wide44.py` and offline tests `tests/test_wide44.py` pushed before the first run.
Statistics only in the repo; raw EIA files stay in the local cache. One `screen` row in
`tries.md` for W72 (R72 a second only if it runs) and one `note` row for the pick.
