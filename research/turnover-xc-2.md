# turnover-xc-2: TX1 (gate W127) fails. Markets whose share turnover rose above its own past earned somewhat lower dollar excess returns the year after the figure was published (b < 0, as predicted), but the effect is far from the bar: DK t -1.40, rank 4 of 21 earlier-dose calendars, 19th percentile of the shared-phase null. The market-wide liquidity premium is dead on this panel (+1 mechanism, +1 gate)

**Verdict: FAIL** (kill-only conditions 2, 3 and 4 missed). Dead; no re-run.

Lane `turnover-xc-2`, 2026-12-09 UTC, branch `turnover-xc-2`, PR #534. Card
`research/cards/turnover-xc-2.md`, pushed in d83e1d0e (08:18:03 UTC) before any outcome number;
the one real run at 08:18:44 UTC (`uv run python -I research/lib/turnoverxc2.py run`), output
`research/results/turnover-xc-2.md`. Dose-only design output (before the card):
`research/results/turnover-xc-2-design.md`. Step 1: `research/turnover-xc-1-step1.md` (#523).
Gate id: **W127** (card label "W-new"; number given by the lead at review, filled in at review in
the tries row, the gate-null row, this record and next-steps; the card is unchanged).

## In plain words

- **The question:** when a market's shares change hands more than usual (trading is cheap), do
  investors accept a lower premium, so that its stock market earns less the next year? (Amihud
  and Mendelson 1986; Jones 2002 on the US.)
- **The test:** 84 markets, 1,170 market-years, returns 1999-2022. Turnover from the World Bank
  (World Federation of Exchanges data) **as first published**, used only from the year after it
  appeared. Each market's turnover is compared with its own past five years and with the other
  markets in the same year. Outcome: the market's dollar return over the US bill (JKP) in the
  year after publication. Controls: the market's own returns and volatility in the turnover year;
  country and year effects.
- **The answer:** the sign is the predicted one (one SD more turnover, about 1.7 percentage points
  a year less return), but the t is -1.40, four earlier-dated placebo turnover series do as well
  or better (rank 4 of 21), and 19% of random shared-phase dose series give a t at least as
  negative. Not distinguishable from noise.
- **What it does not say:** the gate was under-powered at a realistic effect size (stated on the
  card: about 8% at IR 0.15 on the assumed N_eff 169; 6% on the card's own rows). A fail rules out
  a paper-size effect on this panel, not a small one.
- **Shown cells point the same way as the noise reading:** with today's revised turnover (not
  as-known) the sign flips (t +0.49); developed markets +0.60, emerging -1.53; the later half of
  return years (2010-2022) t -0.09. Only the level form (not as-known demeaning, shown only)
  reaches t -2.02.

## Numbers

| Item | Value |
|---|---|
| Rows | 1,170 market-years, 84 markets, return years 1999-2022 (23; none in 2015, 2023, 2024) |
| Dose | SD 0.532 log points on gate rows; corr with own return of t +0.13, with ln realised variance of t +0.06 |
| **b, t** | **-1.72 % a year per dose SD (-3.23 per log point), DK t -1.40** (2 lags; 1 lag -1.29, 4 lags -1.70) |
| Earlier-dose calendars (k 6..25 years) | **rank 4 of 21** (needs 1); median +0.24, 5/95% -1.62/+1.39, extremes -2.63 (k 24) / +1.98 (k 25); rows 128-846, return years 12-22 |
| #284 shared-phase null (1,000, seed 2302) | median +0.08, SD 1.47, 5% -2.22, 95% abs t 2.60; true t at percentile 19.4; P(abs t >= 2) 0.18 |
| Conditions | 1 b < 0 yes; 2 t <= -2 NO; 3 rank 1 NO; 4 #284 NO |

The shared-phase null is wide (SD 1.47, 18% of draws past |t| 2): with 23 return years, two DK
lags and a dose common across markets, the DK t is oversized, as panel-dk-size-1 (#284) and gate-power
warned for short panels; the condition does its job.

Shown cells (never gating; full table in the results file): no controls -1.30; without the
volatility control -1.40; country effects only -1.18; dose not year-demeaned -1.40; today's WDI
values (841 rows) +0.49; level form -2.02; developed (363 rows) +0.60; emerging (807) -1.53; dose
years <= 2014 -1.04, >= 2015 (6 return years) -1.71; own return of R-1 added -1.38; outcome R+1
-0.98; winsorised -1.58; return years < 2010 -1.29, >= 2010 -0.09; each market alone b < 0 in 31
of 71.

## Design notes and deviations

- Everything as on the card; one launch; no code change after the card (commit 6edbfdc0 adds
  tests only).
- The `tries.md` row's To cell says 2024 (the card's last allowed return year); the rows end in
  2022 (no data year was first published in 2022 or 2023). The row is not edited (append-only).
- Calendars: 20 (k 6..25 years), not the house's 40 of k >= 25: the as-known dose begins with
  data year 1991. Pass needed rank 1 of 21 (size 0.048, like 2/41). Stated on the card.
- Rule (b) out of scope (annual panel). No #272 line (single-series rule).

## Source and licences

- "The World Bank: World Development Indicators (and WDI Database Archives): Stocks traded,
  turnover ratio of domestic shares (%): World Federation of Exchanges", CC BY 4.0 (series
  metadata `License_Type: CC BY-4.0`); terms quoted in step 1. Cached by turnover-xc-1; no new
  fetch in this lane. Never committed.
- Jensen, Kelly and Pedersen (2023, JF) country market returns, CC BY-NC 4.0; statistics only, no
  rows printed or committed.

## Counting

**+1 mechanism (market-wide liquidity premium), +1 gate, fails** (lead's ruling 1). Counts on
`main` before: 148 mechanisms, 30 tested by a strategy, 130 gates, ten kill-only passes; after:
**149 / 30 / 131**, bar 0.10 / 149 = 0.000671. Gate row W127 in
`research/gate-null.md` with its count note "Count after W127" (appended at review at the lead's
request). No pick, no strategy, no change to the
live book.

## Follow-ups

- None required. A replication would only make sense on a pass.
- WIDER (low value): the 107 intra-year archive vintages would date values to the month; with
  b's t at -1.40 it cannot change the verdict and would be a re-run (not allowed).
