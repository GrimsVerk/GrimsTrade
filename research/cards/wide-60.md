# wide-60 card: the banking system's balance sheet as a risk-appetite state, screened on data and look-ahead before any number; gates W99 `bank-safe-share` (does the share of bank credit held as Treasury and agency securities, against its own past ten years, forecast the US market's next-month excess return?) and W100 `noncore-funding` (does the share of bank funding raised from large time deposits and borrowings, against its own past ten years, forecast it?)

Lane `wide-60` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (20:30-20:45 UTC), **before
any dose-outcome number was read or computed and before any dose value of either gate was
printed**. Gate ids **W99** and **W100** (held by the lead for this lane). Sibling lane wide-61
works the real-economy / physical pool; this lane stays in the financial system's plumbing and
balance sheets.

What had been read before this card (coverage only; dates, counts and file sizes, no values):

- **P8 graph CSVs** (P8's robots.txt read 2026-12-07: every agent allowed
  except graph images, the graph landing page, search and widgets; crawl delay 1 s kept), probes
  to the lead's scratch dir (prefixed `wide-60`): `H.8 B1002NCBAM` (securities in bank credit), `H.8 B1003NCBAM`
  (Treasury and agency securities), `H.8 B1020NCBAM` (loans and leases in bank credit), the C&I loans series of
  bank credit (P8's own id), all commercial banks, monthly 1947-01 .. 2026-10 (958 months each); H.8 bank credit, all commercial banks, weekly (P8 copy) (weekly,
  1973-); `H.8 B1072NCBAM` (large time deposits), `H.8 B1058NCBAM` (deposits),
  `H.8 B3094NCBAM` (borrowings), H.8 cash assets, all commercial banks, monthly (P8 copy) (cash assets), monthly 1973-01 .. 2026-10 (646
  each); Board commercial paper outstanding, weekly (P8 copy) (commercial paper, weekly 2001-01 ..); Z.1 FL664090005.Q (P8 copy),
  Z.1 FL664190005.Q (P8 copy) (security brokers and dealers, quarterly 1945Q4 .. 2026Q2). Two P8 series
  pages read for their titles only.
- **P8 vintage** (P8's robots.txt read: as P8, crawl delay 2 s kept): vintages of
  `H.8 B1002NCBAM`, `H.8 B1020NCBAM` at 1985-01-31, 1995-01-31 (empty: no vintage yet), 2000-01-31 (history
  1973-01 .. 1999-12), 2005-01-31 (1947-01 .. 2004-12), 2010-01-31 (1947-01 .. 2009-12). So the
  vintage dated the last day of month m+1 holds month m. Printed: column names, first and last
  dates, row counts. No value.
- **Cached, no download**: French factors monthly and daily (`snaps.FRENCH_PIN`, as wide-58 and
  wide-59). No Yahoo file is used; **no request to any Yahoo host**.

Downloads planned (under `<cache>/wide-60/`, not committed, by `research/lib/wide60_fetch.py`):
six P8 CSVs (about 0.1 MB) and P8 vintage monthly vintages 2000-01-31 .. 2025-09-30 of the same six
series (12 vintages a request, about 160 requests, a few MB). Sizes go in the record.

## Brief and spent directions

The financial system's plumbing and balance sheets, as state variables with a risk-premium
reading. Grepped `gate-null.md`, `ideas.md`, the wide records and cards on 2026-12-07 for H.8,
bank credit, loans and leases, securities, commercial paper, money-market fund, MMF, bid-to-cover,
auction, tail, maturity, bill share, margin debt, FINRA, mutual-fund flow, P7, deposit, M2,
reserves, TGA, repo, SLOOS, issuance, Greenwood, Vayanos, C&I. Spent and not redone: margin debt
(W33 `margin-susceptibles`; wide-29 Q3 data-blocked), fund flows (wide-30 Q5, P7 not keyless),
money-market fund assets (wide-56 M12, filtered as "cash on the sidelines"), Treasury auction
bid-to-cover (W9, W88 and wide-56 M2: the inventory premium), debt maturity and the bill share
(W91, wide-55 P8), the Fed's balance sheet and M2 (`liquidity`, W91), foreign custody and TIC
flows (W23, W89), official reserves (W95), positioning (wide-54, W88), equity issuance (W46),
bank, household and corporate credit booms (W51, W53, W54, W68), bank capital (W39), bank
failures (W26), bank births (W49), discount-window borrowing (wide-56 M9), the loan-officer
survey (parked by wide-32 and wide-44), Treasury settlement fails (W58). Nobody read the
**composition** of the banking system's assets (safe securities against loans) or of its funding
(noncore against core deposits), and nobody cited Adrian and Shin or Hahm, Shin and Shin.

## Screen (data and look-ahead first; no outcome number)

| # | Candidate | Data (keyless, robots, length) | Look-ahead risk | Decision |
|---|---|---|---|---|
| S1 | `bank-safe-share`: Treasury and agency securities over bank credit, against its own past ten years (banks' flight to safe assets) | P8 H.8 monthly 1947-01 .. (958 months) | revised (benchmarks, break adjustment); P8 vintages from 2000-01, so as known 2000- only; month m out in the H.8 release in the second week of m+1 `[memory]`, inside the vintage dated the end of m+1 (checked, dates only) | **W99** |
| S2 | `noncore-funding`: large time deposits plus borrowings over deposits plus borrowings, against its own past ten years (Hahm, Shin and Shin's noncore liabilities) | P8 H.8 monthly 1973-01 .. (646 months) | as S1 | **W100** |
| S3 | commercial paper volume / the financing mix (Kashyap, Stein and Wilcox 1993 `[memory]`) | P8 Board commercial paper outstanding, weekly from 2001 only | low | not gated: short (< 25 years) |
| S4 | broker-dealer asset growth (Adrian, Moench and Shin 2010 `[memory]`) | Z.1 quarterly 1945Q4 .. | revised Z.1, today's vintage | not gated: quarterly (the brief asks for a monthly state); follow-up, and S1's mechanism |
| S5 | Treasury auction tails | fiscaldata 1979-; a tail needs the when-issued yield, not keyless | - | not gated: data; bid-to-cover killed in other words (W9, W88) |
| S6 | excess bond premium (Gilchrist and Zakrajsek 2012 `[memory]`) | Fed CSV monthly 1973- `[memory]`, not probed | **look-ahead**: the premium is a residual re-estimated on the full sample at each release `[memory]` | not gated: look-ahead; a credit-spread price, not a balance-sheet quantity |
| S7 | bank loan growth, loans to deposits | H.8 | revised | not gated: credit-boom quantity, W51 / W54 / W68's mechanism |
| S8 | C&I loan share | H.8 1947- | revised | not gated: a lagging cycle meter (firms draw lines in downturns), W36's channel |
| S9 | bank cash assets share, reserves | H.8 1973-, H.3 | 2008 regime break (ample reserves) | not gated: break; `liquidity`'s ground |
| S10 | money-market funds, margin debt, fund flows, bill share | - | - | spent (above) |

Both gated doses are ratios of two balance-sheet stocks of the same banks in the same month,
neither a transform of the market's price (wide-11's F2); both are cyclical (bank composition
follows the credit cycle), so the market's own past return and volatility are controls.

## Mechanisms

- **W99 `bank-safe-share`.** Banks are marginal holders of credit risk. When their risk
  appetite (value-at-risk budget, capital cushion, expected loan losses) falls, they shift the
  margin of their balance sheet from loans into Treasury and agency securities: the safe-asset
  share rises when intermediaries are risk-averse and credit supply is tight (Bernanke and Blinder
  1992 on securities rising and loans falling after a tightening `[memory]`; Kashyap and Stein 2000
  on liquid bank balance sheets `[memory]`; the balance-sheet-quantity view of the risk premium,
  Adrian and Shin 2010, Adrian, Moench and Shin 2010 `[memory]`). In intermediary asset pricing a
  risk-averse marginal intermediary means a high price of risk. **Claim: the higher banks' safe
  securities share of bank credit against its own previous ten years, the higher the US market's
  excess return in the month after it is known (b > 0).** No published paper reads this ratio
  as a return predictor that this lane knows of: the prior is low.
- **W100 `noncore-funding`.** In a boom banks outgrow their core (retail) deposits and fund the
  gap with noncore, wholesale liabilities (large CDs, repo, Federal Home Loan Bank and other
  borrowings); the noncore share is high when intermediaries' leverage and risk appetite are high
  and the price of risk compressed (Hahm, Shin and Shin, JMCB 2013, noncore liabilities as the
  credit-cycle stage and a vulnerability indicator `[memory]`; Adrian and Shin's procyclical
  leverage). **Claim: the higher the noncore share of bank funding against its own previous ten
  years, the lower the US market's excess return in the month after it is known (b < 0).**

## Common design (both gates; wide-28's monthly timing as W96, W97, W98)

- Row m enters at the **end of month m+1**. **Outcome** y(m) = French Mkt-RF (%) of month m+2
  (h = 1). **Controls** (wide-28's): c12 = sum of Mkt-RF over m-10 .. m+1; c1 = Mkt-RF of m+1;
  rv = ln of the summed squared daily Mkt-RF over m-1 .. m+1; constant. **NW t, 2 lags.**
- **Dose from the H.8 month m** (published in the second week of m+1, before the row's entry),
  **today's P8 series** in the gate (revised data; the as-known P8 vintage dose is shown cell 2).
- **Detrended form, frozen:** D(m) = ln x(m) minus the mean of ln x(u) over u = m-120 .. m-1 (all
  121 months present), x the share. The shares have long one-way drifts (banks' war-era
  Treasuries in 1947, deregulation of large CDs in 1973), so the level is a shown cell, not the
  gate.
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`) of D on its full monthly series,
  IAAFT if |end - start| / SD > 1, else phase (the end-gap rule); **gating if the dry run's lag-1
  acf of D >= 0.8**; the other family shown.
- **Pass (all).** b with the predicted sign; NW t >= 2 in that direction; rank of t <= 2 of 41
  earlier-dose calendars (the predicted side = 1); rank <= 2 of 41 surrogates when gating.
  Kill-only against the family bar (smallest rank p 1/41). Single-series gates: #284's S-null
  kill does not apply.
- **Dry run** (printed and pushed before the real run): rows, D's coverage, SD, acf1, end gap,
  family, rho_k for every k, corr(D, c12), corr(D, rv), the regime line (`gatenull6`, predicted
  sign) at the mid-sample cut and at the #272 cut 2009-01-01 (shown), the smoothing screen, and
  the as-known dose's coverage and its correlation with today's dose on the shared rows (a dose-only
  number).
- Machinery: `wide55.Gate` / `run_gate` / `dose_head` / `cell` and `wide28.build` / `fit`,
  unchanged. Data read to 2025-10 (French), no dose month after 2025-08 (train only).

## W99 `bank-safe-share` (frozen)

- **Share.** x(m) = H.8 B1003NCBAM(m) / (H.8 B1002NCBAM(m) + H.8 B1020NCBAM(m)): Treasury and agency securities over bank
  credit (securities plus loans and leases), all commercial banks, seasonally adjusted, P8
  today's vintage.
- **Dose.** D(m) as above, defined from 1957-01. **Predicted b > 0.**
- **Rows.** m from **1965-08** (the first m whose D(m - 103) is defined) to **2025-08**. Seed
  **5699**. Mid-sample regime cut **1995-08-01**.
- **Shown cells (not gating).** 1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12. 2. As known:
  D(m) from the P8 vintage dated the last day of m+1 (the newest month in that vintage must be
  m or m-1, used as "x(m)"), rows 2000-01 .. 2025-08; and today's dose on the same rows (2b). 3.
  All securities: H.8 B1002NCBAM / (H.8 B1002NCBAM + H.8 B1020NCBAM) as x. 4. No controls. 5. Rows 1965-08 .. 1995-07 /
  1995-08 .. 2025-08. 6. Without rows 2008-09 .. 2009-06. 7. Level: ln x(m).
- **No replication fixed** (no cached bank balance-sheet series for another market). A pass
  stands as "kill-only pass, unreplicated".

## W100 `noncore-funding` (frozen)

- **Share.** x(m) = (LTD(m) + BOR(m)) / (DEP(m) + BOR(m)): LTD large time deposits
  (`H.8 B1072NCBAM`), DEP deposits (`H.8 B1058NCBAM`), BOR borrowings (`H.8 B3094NCBAM`), all
  commercial banks, P8 today's vintage (deposits seasonally adjusted; borrowings as P8 serves
  them).
- **Dose.** D(m) as above, defined from 1983-01. **Predicted b < 0.**
- **Rows.** m from **1991-08** to **2025-08**. Seed **5700**. Mid-sample regime cut
  **2008-08-01**.
- **Shown cells (not gating).** 1. Horizon 12 months, NW 12. 2. As known from P8 vintage (as W99's
  cell 2), rows 2000-01 .. 2025-08; 2b today's dose on the same rows. 3. Large time deposits only:
  LTD / DEP as x. 4. No controls. 5. Rows 1991-08 .. 2008-07 / 2008-08 .. 2025-08. 6. Without rows
  2008-09 .. 2009-06. 7. Level: ln x(m).
- **No replication fixed.** A pass stands as "kill-only pass, unreplicated".

## Tries

Each gate is one row in `research/tries.md` (kind `note`, as wide-55 to wide-59), plus a count
note. Shown cells are reported in the gate row and the results file, not as separate tries.

## Guesses (before any number)

- W99: acf1 about 0.98, end gap above 1 (the share fell for decades and rose after 2008), so
  IAAFT gating; corr(D, c12) negative (safe share up after market falls); t between -1 and +1.5;
  P(pass) 3%.
- W100: acf1 about 0.98, gating; corr(D, c12) positive; the 2008-09 collapse of wholesale funding
  dominates; t between -1.5 and +1; P(pass) 3%.

## Counting (proposal; the lead decides)

- **W99: proposed new** (intermediary balance-sheet quantities as the price of risk: the
  composition of bank assets, Adrian and Shin's quantity view; no gate read a balance-sheet
  composition). Reviewer options: W39's mechanism (`bank-capital-premium`, intermediary
  risk-bearing capacity) or W51's (credit booms: a low safe share is a loan-heavy bank sector).
- **W100: proposed under W99's mechanism** (the same intermediary risk appetite read from the
  funding side). Reviewer option: W39's mechanism for both.
- Count carried in (`gate-null.md` on `main` at launch, recounted 20:35 UTC): **134 mechanisms,
  29 tested by a strategy, none passed; 94 gates, five kill-only passes (W32, W36, W45, W53, W73),
  each killed by its replication; bar 0.10 / 134 = 0.00075.** wide-59 (#387, W97 and W98) is not
  yet on `main`; if it lands as proposed (135 / 96), this lane's proposal makes **136 mechanisms,
  98 gates, bar 0.10 / 136 = 0.00074**; on today's `main` alone, 135 / 96 / 0.00074.
- Do not redo after the fact: no other windows, horizons, doses, scalings, delays or vintages once
  a gate number is seen; shown cells are shown, not gates.

## Addendum before any number (2026-12-07, about 20:55 UTC; data coverage only)

The fetch showed that P8 vintage holds no vintage of W100's three series before their H.8 renaming:
the first month-end vintages are **2012-08** for `H.8 B1072NCBAM` and `H.8 B1058NCBAM` and
**2019-08** for `H.8 B3094NCBAM` (found by bisection on HTTP status codes; no value read). W99's
three series have vintages from 2000-01, as carded. So W100's shown cell 2 (as known, the full
noncore share) covers rows **2019-07 .. 2025-08** only, and a cell **2c** is added: large time
deposits over deposits as known (vintages from 2012-08, rows 2012-07 .. 2025-08), next to today's
same ratio on the same rows. The gate itself (today's series) is unchanged. No dose or outcome
number had been computed when this was written.
