# money-growth-1 card: does M2 growth as first known, against its own past ten years, forecast the US market's next-month excess return? Gate W106 `money-growth` (US, real-time vintages) and its replication R106 (JST broad money, 17 countries other than the US), both fixed here

Lane `money-growth-1` (WIDER, desktop lead 2026-12-08; a new input class as a continuous dose,
the owner's theme "money supply"; inputs-map-1's sketch 4, PR #408). Written 2026-12-08
(00:30-00:44 UTC; pushed 4922e7d at 00:44:47 UTC, the first commit of branch `money-growth-1`), **before any dose value was printed and before any dose-outcome number was
computed**. Gate id **W106** (given by the lead; no branch or record used W106 at launch); its
replication is **R106**, run whatever W106 shows (the brief asks for it as the R-leg).

## What was read before this card (coverage only; no values)

- **Philadelphia Fed Real-Time Data Set, M2** (`m2QvMd.xlsx`, 0.72 MB, under
  `<cache>/money-growth-1/phil/2026-12-08/` by `research/lib/moneygrowth1_fetch.py`).
  robots.txt read 2026-12-08 (disallows `/api/`, error pages, search only). Terms read
  2026-12-08 (the site's "Online Terms of Use and Privacy Notice"): "The content provided on this
  website may be used for informational, educational, and research purposes only"; no clause on
  caching or scripted access. Use: research only; the raw file is never committed; cite the
  Federal Reserve Bank of Philadelphia. The series documentation (`specific_documentation_M2.pdf`)
  says: billions of dollars, seasonally adjusted; quarterly vintages, monthly observations; first
  vintage 1971Q2; first observation 1964-01 (1959-01 in vintages from 1973Q1); high-frequency
  source the Federal Reserve Board's H.6 release, deep history from the Board's money stock
  revisions; vintage YYQn holds the data available on the 15th of the quarter's middle month
  (Feb 15, May 15, Aug 15, Nov 15). Coverage printed (first, last observed month, count, gaps;
  no value): 223 non-empty vintages 1971Q2 .. 2026Q4, none with an internal gap; vintages 1971Q2
  .. 1972Q4 start 1964-01; 1981Q1 starts 1977-01 and 1981Q2 starts 1980-01 (missing deep-history
  reports, as the documentation says); every other vintage starts 1959-01; each vintage ends
  in the month before its dating month or the one before that (1973Q1 ends 1973-01, 2001Q1 ends
  2000-12, 2026Q4 ends 2026-09).
- **Why not the Board's H.6 archive or ALFRED.** fred-exit-1 (PR #406, draft) decides no new use
  of cached FRED / ALFRED files, so the cached `M2SL` vintages are not read. The Board's own H.6
  web archive covers only recent releases `[memory]`; scanned older releases would need OCR.
  The Philadelphia Fed file is the Board's H.6 numbers, collected as they were known.
- **JST Macrohistory R6** (cached `data-long-4/jst/JSTdatasetR6.xlsx`, CC BY-NC-SA 4.0): header
  checked, columns `money` (broad money, nominal, local currency) and `narrowm` (narrow money)
  exist (documentation `JST_documentationR6.txt`, lines 191-192). No value printed.
- **French factors** monthly and daily (`snaps.FRENCH_PIN`, as wide-59 / wide-61). No Yahoo file;
  no request to any Yahoo host.
- Earlier money work read: `cards/liquidity.md` and `macro-1.md` (the yes/no `liquidity`
  strategy, real M2 growth below zero on six assets since 1994: Sharpe 0.95 against `tsmom12`'s
  1.05, dead); inputs-map-1 class 3 and sketch 4; the W99 / W100 records (bank balance-sheet
  quantities, wide-60).

Seen before (the honest list): the `liquidity` result above; the public history that M2 jumped
about a quarter in 2020-21 while stocks rose, then fell year on year in 2022-23 while stocks fell
`[memory]`. Both sit in the years 1994-2025, which the gate uses (see "Rows" for why), and both
lean toward the predicted sign. Pre-1994 money and market history is known to me only in broad
strokes (the 1979-82 monetarist experiment, the 1980s M2 redefinition) `[memory]`.

## Lead's waiver and the economic channel

wide-11's F1 filter (an input must be an unscheduled flow or a risk premium, not a public number
priced on the day) is **waived by the lead for this information-class lane**. The placebo gate
(earlier-dose calendars, surrogates) and the family bar stay unchanged, and the test counts toward
N. Why public money growth could still predict a month ahead:

1. **Risk premium.** Fast M2 growth relative to its own norm comes with easing into weak times
   (deposits swell as rates fall and investors flee to safe, liquid claims); expected returns are
   high in those states (a countercyclical premium). The market controls c12 and rv take out
   only the part the market's own path already shows.
2. **Slow diffusion.** Monetary aggregates left the policy spotlight after the early 1990s
   `[memory]`; a low-attention monthly release may be absorbed slowly (gradual information
   diffusion, Hong and Stein 1999; Hong, Torous and Valkanov 2007 for slow cross-market
   diffusion `[memory]`).
3. **Portfolio balance.** Excess money balances are rebalanced into other assets over months, not
   on the day (Friedman and Schwartz 1963; Brunner and Meltzer; the "excess liquidity" papers
   below) `[memory]`.
4. **Limits to arbitrage.** Timing the whole market on a slow, noisy signal is a single
   undiversifiable bet with long losing spells (Shleifer and Vishny 1997), so a small premium can
   survive public knowledge.

## Literature and the predicted sign (memory-based priors, marked)

- For b > 0: Sprinkel (1964) and Homa and Jaffee (JF 1971): money growth leads stock prices
  `[memory]`; Baks and Kramer (IMF WP 99/168, 1999): excess money growth across the G7 goes with
  higher subsequent real stock returns `[memory]`; Jensen, Mercer and Johnson (JFE 1996):
  expected returns are higher in expansive monetary environments `[memory]`; Belke, Orth and
  Setzer (2010): global liquidity and asset prices `[memory]`.
- Against (zero or negative): Cooper (JF 1974), Rozeff (JFE 1974) and Rogalski and Vinso (JF
  1977): once lags are handled, past money growth does not forecast returns; returns lead money
  `[memory]`. Pearce and Roley (JF 1985): stocks fall on announced money surprises in 1977-82,
  read as expected tightening `[memory]`. Fama (AER 1981): money growth matters for stocks
  through real activity and inflation (a proxy reading; inflation hurts real returns) `[memory]`.
  Schularick and Taylor (AER 2012): after 1945 money and credit decouple and credit, not money,
  carries the financial cycle `[memory]`.
- **Predicted sign fixed: b > 0** (faster money growth than its own past ten years, higher US
  excess return the month after it is known). The opposite reading (money follows weak activity
  and inflation, so b <= 0) is stated and would fail the gate.
- Prior after the haircut: weak (inputs-map-1 scored P 1: "mixed; not robust in the published
  record"). Most supportive papers are in-sample and older than the 1990s.

## W106 `money-growth` (frozen)

- **Vintage of row m.** The latest Philadelphia Fed M2 vintage dated no later than the middle of
  month m+1 (vintage YYQn dated the 15th of the quarter's middle month) **that holds every month
  the dose needs** (below); in practice 1981Q1 and 1981Q2 lack the history, and rows that would
  use them take the newest earlier vintage that has it (1980Q4), a real-time but staler value.
- **Dose.** In that vintage, L = its last observed month, used only if L >= the vintage's dating
  month minus 3. g(j) = 100 ln(M2(j) / M2(j-12)), the 12-month log growth in percent. **D(m) =
  g(L) minus the mean of g over L-120 .. L-1** (the ten years before; needs M2 for L-132 .. L in
  that vintage). D is a step series that changes when a new vintage arrives (quarterly). The
  dose is nominal (as the brief); real money growth is not a cell (no as-known CPI here outside
  FRED).
- **Real time.** D is defined from row **1973-01** (vintage 1973Q1, the first holding 1959-01;
  the 1971Q2 .. 1972Q4 vintages start 1964-01, too short for the window).
- **Outcome and controls** (wide-28's monthly design, as W96-W102): row m enters at the end of
  month m+1; y(m) = French Mkt-RF (%) of month m+2 (h = 1). Controls c12 = sum of Mkt-RF over
  m-10 .. m+1; c1 = Mkt-RF of m+1; rv = ln of summed squared daily Mkt-RF over m-1 .. m+1;
  constant. NW t, 2 lags.
- **Rows.** m from **1981-08** (the first m whose D(m - 103) is defined) to **2025-08** (French
  data read to 2025-10; no dose month after 2025-08; train only). Seed **6106**. Mid-sample
  regime cut **2004-01-01**; the #272 cut 2009-01-01 shown.
- **Why not the sketch's gating years 1959-1993.** inputs-map-1 proposed gating on 1959-1993 (no
  money test here used them) with real-time values. Both cannot hold: the first M2 vintage
  holding ten years of history is 1973Q1, and the 40 earlier-dose calendars push the first row to
  1981-08. The card keeps the brief's real-time dose (the look-ahead guard) and gates on every
  real-time row; 1981-08 .. 1993-12 (years no money test used) and 1994-01 .. 2025-08
  (`liquidity`'s years; seen history leans toward b > 0) are both shown cells, and today's-vintage
  M2 on 1970-01 .. 1993-12 (the sketch's years, revised data) is a shown cell.
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`) of D on its full monthly series
  (1973-01 .. 2025-08), IAAFT if |end - start| / SD > 1, else phase (the end-gap rule); gating if
  the dry run's lag-1 acf of D >= 0.8; the other family shown.
- **Pass (all).** b > 0; NW t >= +2; rank of t <= 2 of 41 earlier-dose calendars (most positive =
  1); rank <= 2 of 41 surrogates when gating. Kill-only against the family bar (smallest rank p
  1/41 is far above 0.10 / N). Single-series gate: #284's S-null kill does not apply.
- **Dry run** (printed and pushed before the real run): rows, D's coverage, SD, acf1, end gap,
  family, rho_k for every k, corr(D, c12), corr(D, rv), the regime line (`gatenull6`, b > 0) at
  2004-01-01 and at 2009-01-01 (shown), the smoothing screen.
- Machinery: `wide55.Gate` / `run_gate` / `dose_head` / `cell` / `result_block` and
  `wide28.build` / `fit`, unchanged; RTDSM column parsing as `wide61`, for monthly rows.
- **Shown cells (not gating).** 1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12. 2. No
  controls. 3. Rows 1981-08 .. 1993-12 / 1994-01 .. 2025-08. 4. Today's vintage (2026Q4): D(m) =
  g(m) minus the mean of g over m-120 .. m-1, on rows 1970-01 .. 1993-12, and on the gate rows.
  5. Without rows 2020-03 .. 2021-12 (the pandemic surge, one episode). 6. Without rows 2008-09
  .. 2009-06. 7. Raw g(L) (not demeaned) as the dose.

## R106 `money-growth` on JST (frozen; run as the R-leg whatever W106 shows)

Template: jst-gates-1's W39 design (`research/lib/jstgates1.py`, pooled with country dummies,
Driscoll-Kraay t by year, 2 lags), functions reused unchanged.

- **Countries.** The JST R6 countries other than the US (the US leg is W106; leaving it out keeps
  the replication off the gate's data): every one with a dose, expected 17.
- **Dose.** g(i, t) = 100 ln(money(i, t) / money(i, t-1)), broad money (`money`); g is left
  undefined for a year t if t or t-1 is a hyperinflation year (CPI up more than 50% in a year,
  `jstgates1.hyper_years`). d(i, t) = g(i, t) minus the mean of g over t-10 .. t-1 (at least 8 of
  those 10), z-scored per country over 1880-2019 (`trail_dev`, `zscore`), then clipped at +/-4.
- **Timing.** Dose year t is used for the outcome of year **t+2** (money of year t is published
  during t+1; JST does not say whether `money` is a year-end or average stock `[memory]`, so
  t+1 would risk a few months of look-ahead). Implemented as the lagged panel z(i, t+1) = d(i, t)
  fed to `jstgates1.stat`, so the controls are those of year t+1: the outcome's own log excess
  return of t+1, its sum over t-1 .. t+1, and `eq_dp` of t+1.
- **Outcome.** ln(1 + eq_tr) - ln(1 + bill_rate) of year t+2 (`jstgates1.excess`); rows dropped
  by `jstgates1.dropped` (wars, closures, hyperinflation, interpolated years).
- **Sign.** The predicted sign is b > 0. jstgates1's verdict is written for b < 0, so the code feeds
  **-d** and reports b for money growth as minus the fitted slope (and t likewise); ranks are
  counted for the predicted side.
- **Outcome years** 1925-2020 without 1939-1946 (W39's); halves outcome years <= 1970 / >= 1971.
  No crisis control (W39's was for bank leverage). The 1914 dummy the sketch named: every true
  dose year here is after 1914, so the dummy is constant in the true fit and adds nothing;
  era-fix-1's remedy was proposed for pre-1939 world gates, not this frame; not applied.
- **Placebos.** 40 earlier-dose calendars k = 5..44 years (deciding); a returns-side AR(1)
  bootstrap under H0, B 199 (pass condition p <= 0.05); 40 shared-phase surrogates (shown).
  Seeds (6107, 61071).
- **Pass (jstgates1's verdict, sign-adjusted).** Clean kill if b <= 0 or shift rank > 10 of 41;
  "not dead yet" if rank <= 2, t >= +2, both halves b > 0, b > 0 without suspect periods, and
  bootstrap p <= 0.05; otherwise "fail, not a clean kill".
- **Shown cells:** jstgates1's `shown` list (no controls, dose one year older, without suspect
  periods, halves, feedback of returns on the dose, common rows, per-country sign count, bond
  excess as outcome), sign-adjusted; plus narrow money (`narrowm`) as the dose.

## Tries

W106 and R106 are one row each in `research/tries.md` (kind `note`, as wide-55 to wide-61). The
dry run is not a try. Shown cells are reported in the gate rows and the results files.

## Guesses (before any number)

- W106: acf1 about 0.97 (a quarterly step), end gap below 1 (demeaned growth), so phase gating; t
  between -1 and +2; P(pass) 4%.
- R106: acf1 about 0.5-0.6 (annual demeaned growth); t between -1.5 and +1.5; P(pass) 5%.

## Counting (proposal; the lead decides)

- **W106 proposed new**: money growth as a priced liquidity state (the portfolio-balance and
  excess-liquidity channel; the dose is the money stock, the banks' monetary liabilities, not
  their lending or the composition of their assets). Reviewer options: W99's mechanism
  (intermediary risk appetite read from bank balance sheets; W100's noncore funding sits there,
  and M2 is mostly core deposits, the other half of the same liability side) or W51's (credit
  cycles; money and credit moved together before 1945, Schularick and Taylor 2012). The
  `liquidity` strategy was a 0/1 phase on a six-asset book, never a gate, so it gives no mechanism
  of its own.
- R106 is W106's replication: no new gate, no new mechanism.
- Count carried in (`gate-null.md` on `main` 1cfb647, recounted at launch): **137 mechanisms, 29
  tested by a strategy, none passed; 100 gates, six kill-only passes (W32, W36, W45, W53, W73,
  W99), five killed by their replications, W99 pending R99; bar 0.10 / 137 = 0.00073.** As
  proposed here: +1 gate (101), +1 mechanism (138), bar 0.10 / 138 = 0.00072.
- Do not redo after the fact: no other windows, horizons, doses, vintage rules, deflators or
  countries once a gate number is seen; shown cells are shown, not gates.
