# wide-31b card: `bank-births`, does the US market earn less after a wave of new banks?

Lane wide-31, written 2026-12-02 (about 12:10 UTC), **before any return was read for this
rule** (card pushed first; the commit time is in git). Field: population ecology
(overshoot of a population above its carrying capacity, then die-off) applied to the
population of US commercial banks. Candidate S2 of `research/wide-31.md`. Gate **W49**
(W48 is `inventory-build`, `cards/wide-31.md`; another lane holds W50), replication **R49**
fixed below.

## What was seen before this card (disclosed)

- FDIC BankFind institutions API (`api.fdic.gov/banks/institutions`, keyless; robots.txt
  answers 404, so no rule restricts it), all institutions with an establishment date ESTYMD
  in 1940-01-01 .. 2025-12-31, fields CERT, ESTYMD, INSDATE, ENDEFYMD, ACTIVE, BKCLASS,
  downloaded 2026-12-02 11:57 UTC in two pages (13,431 rows, 1.9 MB, cached under
  `wide-31/fdic/2026-12-02/`). Seen: the row count, and in a format probe the first three
  institutions established in 1985-01 (41 in that month). No monthly count, dose or other
  statistic was computed.
- Ken French monthly and daily factors (cached 2026-11-12).
- The record's nearest gates: W46 `ipo-heat` (firm births on the exchange, issuer timing;
  failed) and W39 (JST credit expansion; failed). No lane counted bank charters
  (searched 2026-12-02 for de novo, charter, bank births).

## Hypothesis

A population that grows fast in good times overshoots its carrying capacity and then dies
back. New banks are chartered when lending looks profitable: entry waves come late in credit
booms (the 1980s, 1998-2000, 2004-07), the new banks lend into the boom and fail in the bust
(the 1980s and 2009-12 failure waves), and the die-off cuts credit. If the market does not
price the overshoot, a wave of new banks is followed by lower excess market returns. **When
the twelve-month count of new commercial banks is high relative to its own past five years,
the US market's excess return over the next twelve months is lower: b < 0.** No
aggregate-return paper on bank entry is known to me `[memory]` (post-sample 1); the
mechanism is close to W46 (entry when capital is cheap) and W39 (credit expansion), both
dead, which lowers the prior.

Filters (wide-11): F1 passes as a premium (b), a state. F2 passes only with controls: bank
entry follows bank profits and the market; the gate carries the market's past 12-month
return, last month's return and its realised variance; placebo calendars use earlier doses
only.

## Data (keyless, cached)

- **A birth** is an institution in the FDIC file with BKCLASS in {N, NM, SM} (commercial
  banks, FDIC-insured since 1934, so their list is complete; savings institutions are left
  out because thrifts that failed under the FSLIC before 1989 may be missing), insured within
  365 days of its establishment (INSDATE - ESTYMD in 0 .. 365 days: a de novo bank, not an
  old bank joining the FDIC late), and not ended within 180 days of its establishment
  (ENDEFYMD - ESTYMD > 180 days: drops interim charters made only to carry out a merger). It
  counts in its ESTYMD month. B(m) = births in month m; months with none count 0, from
  1940-01 to 2025-10.
- **Dating.** A bank opening is public on its day (charter notices, deposit-insurance
  approvals); the FDIC's quarterly banking profile reports new charters about eight weeks
  after the quarter. **Row m enters at the end of month m+4** (the first month of a quarter
  is reported at most about four months after it ends). The file is today's vintage; an
  opening's date does not get revised in substance, but BKCLASS is the latest class (a
  commercial bank that later became a thrift is missed; a thrift that became a commercial
  bank is counted).
- Returns: French factors, monthly `Mkt-RF` and daily `Mkt-RF`, up to **2025-10**.

## Rule (frozen)

- **Dose.** N(m) = ln(1 + B(m-11) + ... + B(m)); H(m) = N(m) minus the mean of N over months
  m-60 .. m-1 (past only). Defined from 1945-12.
- **Outcome.** y(m) = Mkt-RF(m+5) + ... + Mkt-RF(m+16), % (twelve months after entry).
- **Controls**: c12(m) = sum of Mkt-RF over m-7 .. m+4; c1(m) = Mkt-RF(m+4); rv(m) = ln of
  the sum of squared daily Mkt-RF over m+2 .. m+4. Constant.
- **Rows.** m = **1991-01 .. 2024-06** with H, controls and y defined (402 months if all are).
- **Statistic.** OLS of y on H, c12, c1, rv, constant; t of b with Newey-West (Bartlett) 12
  lags (`gatepower.dk_fit`, through wide-28's builder with the dose re-indexed to m' = m + 3,
  as wide-30); b in % over twelve months per unit of H.
- **Predicted sign: b < 0.** Ranks are taken on -t (the most negative t ranks 1).

## Placebo nulls

- **Shifted family**: H_k(m) = H(m - k), k = 25, 27, ..., 103 (40, odd); same rows and
  controls.
- **Surrogate family**: 40 surrogates of the full H series, `gatenull2.surrogate_doses`,
  seed 2749: phase, or IAAFT if the dry run shows |end - start| of H above one SD of H. The
  family gates if the dry run's lag-1 acf of H is 0.8 or more; otherwise shown only.

## Gate (pass only if all hold)

1. b < 0.
2. t <= -2.
3. -t ranks among the 2 highest of 41 in the shifted family **and** (when gating) among the 2
   highest of 41 in the surrogate family.

**Kill-only** (gate-null step 7): 1/41 = 0.024 is above the family bar (0.10 / 116 = 0.00086
with W48 and W49) and the register's 9.8e-5. Replication is the guard.

**Replication R49, fixed now, run only if the gate passes** (earlier, non-overlapping
years): the same rule on rows m = **1950-01 .. 1989-12** (outcomes end 1991-04, before the
gate's first outcome month 1991-06), against the same 40 surrogates (earlier-dose shifts
are not used: k > 49 cannot be built at 1950-01). Pass: b < 0, t <= -2, -t among the 2 highest of 41.

## Shown, not gating

- Horizons 3 months (NW 3) and 6 months (NW 6); no controls; without rv.
- All classes: the same count with savings institutions (BKCLASS SB, SA, SI and any other)
  included.
- Halves: rows 1991-01 .. 2007-12 and 2008-01 .. 2024-06; without rows 2009-01 .. 2013-12
  (the de novo drought after the financial crisis, when births fell to almost none while the
  market rallied).
- The null's width in both families.

## Power and my guess (written before any number)

The dose is slow (twelve-month counts, acf near 0.98); its big stretches are the late-1990s
entry wave, the 2005-07 wave and the near-zero births of 2010-2020. The last of these, a long
low dose during a long rally, alone could give a negative b, which the surrogates are meant
to judge. **Guess: b negative, t between -2.5 and 0, middle-to-high ranks; pass 7%.**
