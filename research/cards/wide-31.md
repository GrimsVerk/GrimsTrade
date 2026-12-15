# wide-31 card: `inventory-build`, does the US market earn less after firms build inventories fast?

Lane wide-31, written 2026-12-02 (about 11:58 UTC), **before any return was read for this
rule** (card pushed first; the commit time is in git). Field: operations management /
production economics (inventory investment read through the q-theory of investment).
Candidate S1 of `research/wide-31.md`. Gate **W48** (W47 was wide-30; another lane holds W50),
replication **R48** fixed below. A second gate, W49 `bank-births`, has its own card
(`cards/wide-31b.md`).

## What was seen before this card (disclosed)

- P8 series `BEA real manufacturing and trade inventories (P8 copy)` (BEA real manufacturing and trade inventories, chained 2017
  dollars, seasonally adjusted, monthly), downloaded 2026-12-02 11:56 UTC with P8's graph CSV
  (keyless; robots.txt read first: all robots allowed, crawl delay 1 s), 16,271 bytes, sha256
  `0152e943c727e3650db9a2904e5fdc7afa49faa149e9259b072c58d5ab2de713`. Seen: the header, the
  first and last month (1967-01, 2026-09), the row count (717) and the series page's
  "updated Nov 25, 2026" (the 2026-09 value was public at the end of month m+2). No value,
  growth rate or dose was printed or computed. A probe of Census total business inventories-to-sales ratio (P8 copy) printed its header and
  first two rows (1992-01 and 1992-02: 1.56, 1.56); it is not used.
- Ken French monthly and daily factors (cached 2026-11-12): read by other lanes many times,
  never against inventories.
- No lane in the record used inventories, inventory investment or any q-theory investment
  variable (searched `research/` and `docs/` 2026-12-02 for inventor, q-theory, investment
  rate, i/k, Tuzel, capex).

## Hypothesis

In the q-theory of investment, firms invest more when their cost of capital is low. Inventory
is the most flexible form of investment, so fast aggregate inventory growth marks a low
discount rate, and the market's excess return afterwards is lower. Jones and Tuzel (2013,
"Inventory investment and the cost of capital", Journal of Financial Economics) report that
aggregate inventory growth predicts lower excess market returns over the following year,
1958-2009 quarterly `[memory]`. **When real inventory growth is high relative to its own
past five years, the US market's excess return over the next twelve months is lower:
b < 0.** Published (post-sample 0); the gate's 1991-2024 rows overlap their sample by about
19 years; 2010-2024 is post-sample.

Filters (wide-11): F1 passes as a premium (b), a state, not an announced event. F2 passes
only with controls: inventories also pile up involuntarily when sales fall at the start of a
recession (2008), and inventory investment follows the business cycle, which also moves
prices; the gate carries the market's past 12-month return, last month's return and its
realised variance; placebo calendars use earlier doses only.

## Data (keyless, cached under `wide-31/<P8>/2026-12-02/`)

- `BEA real manufacturing and trade inventories (P8 copy)`, monthly I(m), 1967-01 .. 2026-09; months after **2025-10** are cut (train
  window). Latest vintage (the BEA re-bases chained dollars and revises growth rates in
  annual and benchmark revisions; first-release values are not used; see "Dating").
- **Dating.** The BEA's real manufacturing and trade inventories for month m are published
  about eight weeks after m ends (2026-09 on 2026-11-25). **Row m enters at the end of month
  m+3** (one month of slack).
- Returns: French factors, monthly `Mkt-RF` and daily `Mkt-RF`, up to **2025-10**.

## Rule (frozen)

- **Dose.** G(m) = ln I(m) - ln I(m-12) (year-on-year real inventory growth); H(m) = G(m)
  minus the mean of G over months m-60 .. m-1 (five-year detrended, past only). Defined where
  all months are present (from 1973-01).
- **Outcome.** y(m) = Mkt-RF(m+4) + ... + Mkt-RF(m+15), % (twelve months after entry).
- **Controls**: c12(m) = sum of Mkt-RF over m-8 .. m+3; c1(m) = Mkt-RF(m+3); rv(m) = ln of
  the sum of squared daily Mkt-RF over m+1 .. m+3. Constant.
- **Rows.** m = **1991-01 .. 2024-07** with H, controls and y defined (403 months if all are).
- **Statistic.** OLS of y on H, c12, c1, rv, constant; t of b with Newey-West (Bartlett) 12
  lags (`gatepower.dk_fit`, through wide-28's builder with the dose re-indexed to m' = m + 2);
  b in % over twelve months per unit of H (one log point of year-on-year growth).
- **Predicted sign: b < 0.** Ranks are taken on -t (the most negative t ranks 1).

## Placebo nulls (as wide-28 .. wide-30)

- **Shifted family**: H_k(m) = H(m - k), k = 25, 27, ..., 103 (40, odd); same rows and
  controls.
- **Surrogate family**: 40 surrogates of the full H series, `gatenull2.surrogate_doses`,
  seed 2748: phase, or IAAFT if the dry run shows |end - start| of H above one SD of H. The
  family gates if the dry run's lag-1 acf of H is 0.8 or more; otherwise shown only.

## Gate (pass only if all hold)

1. b < 0.
2. t <= -2.
3. -t ranks among the 2 highest of 41 in the shifted family **and** (when gating) among the 2
   highest of 41 in the surrogate family.

**Kill-only** (gate-null step 7): the smallest p a rank shows is 1/41 = 0.024, above the
family bar (0.10 / 115 = 0.00087 with this card; 0.10 / 116 = 0.00086 with W49) and the
register's 9.8e-5. A slow monthly dose's false-pass rate may exceed the nominal one
(gate-family-1, #234); the replication is the guard.

**Replication R48, fixed now, run only if the gate passes** (earlier, non-overlapping
years): the same rule on rows m = **1973-01 .. 1989-12** (outcomes end 1991-03, before the
gate's first outcome month 1991-05), against the same 40 surrogates (earlier-dose shifts
cannot be built before 1973). Pass: b < 0, t <= -2, -t among the 2 highest of 41. (R48 lies
inside Jones and Tuzel's sample: it checks the gate's stability, not post-publication life.)

## Shown, not gating

- Horizons 3 months (NW 3) and 6 months (NW 6); no controls; without rv.
- Quarterly-growth dose: ln I(m) - ln I(m-3) minus its past 60-month mean (closer to the
  paper's quarterly growth).
- Halves: rows 1991-01 .. 2007-12 and 2008-01 .. 2024-07; post-publication rows 2010-01 ..
  2024-07; without rows 2008-01 .. 2009-12 (the involuntary build-up and liquidation of the
  financial crisis).
- The null's width in both families.

## Power and my guess (written before any number)

Twelve-month excess returns have an SD near 16%; year-on-year inventory growth is slow (acf
near 0.98) and its big swings are four recessions (1991, 2001, 2008-09, 2020) and the 2021-22
restocking, so the result rests on a handful of stretches. Involuntary build-ups at the start
of recessions push the other way (high growth, then a crash, then a rally). **Guess: b
negative, t between -2.0 and +0.5, middle ranks; pass 5%.**
