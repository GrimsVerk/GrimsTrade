# wide-45 card: W73 `contraction-prevalence-monthly`, the share of economies with rising harmonised unemployment, known in real time, as a world bad-times dose for the 21-market French equity panel (gate 1984-2024, replication 1971-1983)

Lane `wide-45` (WIDER), written 2026-12-03 (UTC) **before any value of the dose or of the
outcome on the gate rows was computed or read** (card pushed first; the commit time is in git).
wide-43's WIDER follow-up (`research/wide-43.md`, Follow-ups): W71's prevalence idea on a
monthly, real-time unemployment panel, so that the trough-to-rebound months the annual one-year
lag skipped are inside the test.

Gate id **W73**, replication **R73**. `main`'s `gate-null.md` ends at W71; W72 is reserved for
lane wide-44 and W74 for lane affine-tp-1, so this card takes W73 and keeps it whatever order
the PRs land in. W42, W52 and W67 are unused.

## What was seen before this card (disclosed)

- **W71's whole record** (`research/wide-43.md`, `results/contraction-prevalence.md`): the same
  idea on JST annual data, 1951-2016, fails (b +0.106, NW t +1.58, rank 4 of 41). **Its shown
  half-sample cell 8b, dose years 1984-2016, has t +3.53 (8a, 1951-1983: -0.96).** This gate's
  rows (dose months 1984-2024) cover the same years as that shown cell, with another dose
  source, frequency, lag and outcome; a pass here would partly re-find a seen cell. That is why
  the replication R73 is fixed on the pre-1984 years (where W71's half was negative) and why the
  S-null kill condition (#284) applies. Treated as a prior in favour of a positive t on these
  years, not as evidence.
- **The outcome was read before.** The 21-market French USD returns entered W53-W59 (relative to
  the other markets); the absolute USD excess over the US bill entered W53's shown cell "USD
  excess over US bill (not relative)" (on a household-credit dose). No unemployment dose has been
  set against this panel.
- **The dose data, presence only.** P8 copy of the publisher A harmonised unemployment rate (MEI LRHUTTTT)
  (all persons, monthly, seasonally adjusted): first and last month and the observation count per
  economy, no value (one stray value was printed by a probe: the US rate of 1955-01, a month
  outside every window here). Monthly series: US, CA, JP from 1955-01; AU 1978-02; BE, DK, FR, GB,
  IE, IT, NL, SE 1983-01; ES 1986-04; FI 1988-01; NO 1989-01; DE 1991-01; AT 1993-01; no gaps. NZ
  and CH have only quarterly series (1986, 1999); HK and SG have none. **P8 vintages exist from
  2013-06-03 for all 17 monthly economies (no earlier vintage: 404 on 2013-06-02);** in that first
  vintage the last month is 2013-03 or 2013-04 for 15 of them and 2013-01 for GB and NO. For R73,
  presence only: publisher A registered-unemployment rates (MEI LMUNRRTT; P8 copy) start AT, GB 1955-01; DE
  1969-01; CH, DK 1970-01; BE 1979-01 (NL 1988, NO 1995); HUR for US, CA, JP, AU as above.
- **From general knowledge, before any number (an expectation, not a reading):** the share of
  economies with rising unemployment should spike in 1990-93, 2001-03, 2008-09 and 2020, and in
  Europe 2011-13; a 12-month change sampled monthly is persistent (lag-1 acf likely above 0.8,
  so the IAAFT family should gate). World equity rebounds started near unemployment peaks
  (2003, 2009, 2020), inside a 12-month window that starts four months after the data month.
- Literature `[memory]`: Fama and French (1989), Campbell and Cochrane (1999) (countercyclical
  expected returns); Cooper and Priestley (2009) (output gap predicts returns, also
  internationally); Rapach, Strauss and Zhou (2013) (US returns lead other markets). None uses the
  cross-country prevalence of rising unemployment.

## Mechanism and count (decided now)

The channel is W71's: the **countercyclical risk premium** (in widespread bad times marginal
utility is high and risk-bearing capacity low, so required world equity returns rise). That is
**W38's mechanism** (`consumption-cycle`), under which W59 (`income-growth`) and W71
(`contraction-prevalence`) are already counted. W73 is the same dose concept (W71's prevalence)
measured monthly and in real time on another data set: a new gate, **not a new mechanism**. It is
not W51/W53/W68 (credit stocks with a crash sign), W61 (persistence of one country's claims
shocks) or W62 (phase synchronisation), for the reasons given on W71's card.

**Count after this gate (on `main` after W71): 127 mechanisms (unchanged), 29 tested by a
strategy, none passed; 69 gates** (70 if R73 runs). W72 and W74 add their own rows when they
land; the lead reconciles the order.

## F1, F2 and the outcome choice

- **F1:** harmonised unemployment rates are public monthly statistics; F1 passes only under
  **(b), a risk premium** (knowing that bad times are widespread does not remove the compensation
  for bearing risk then). An under-reaction reading fails F1 and is not tested.
- **F2 with controls (-1):** falling markets and rising unemployment come together, and low prices
  alone predict higher returns. Controls fixed now: each market's own USD excess return over the
  last 12 and 36 months; a shown cell adds the world (cross-market mean) 12-month excess.
- **Outcome: world, not relative (decided now).** The dose B(m) is one number per month, common to
  every market. With market dummies, a relative outcome (market minus the others' mean) has a
  cross-market mean of about zero in every month, so a common dose cannot move it: the slope would
  be near zero by construction and would test nothing. The claim (widespread bad times raise the
  required return on world equity) is a world claim. So the outcome is each market's **absolute**
  USD excess return over the US bill, pooled across the 21 markets with market dummies and a
  Driscoll-Kraay t by month (the panel design of W53, minus the relative step). With a common dose
  this is close to one world time series; the single-series version is a shown cell. A
  country-level relative variant (own rising unemployment against the panel share) is a shown
  cell only.

## Score (ideas.md convention; before any number)

| Cause | Dose | Post-sample | Power | Unseen | Not killed | F2 cost | Score | Prior |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| 1 | 2 | 1 | 0 | 0 | 0 | -1 | **3** | 1% |

Power 0 (about 40 years, five or six world downturns). Unseen 0 (W71 is the same idea and its
post-1984 shown cell was seen). Not killed 0 (W38, W59, W71 dead). Gated because the lead
assigned it, not because it beat other ideas.

## Hypothesis and sign (fixed before any number)

When a larger share of the developed economies have higher unemployment than a year earlier, as
known from published data at the end of month m, the 21 equity markets earn more over the US bill
in months m+1..m+12. **Predicted sign: b > 0.** Ranks are on t (most positive ranks 1). A
wrong-sign t passes nothing.

## Data (keyless; P8 graph CSVs, robots.txt read, 2.5 s apart; train only)

- **Unemployment:** publisher A harmonised unemployment rate (MEI LRHUTTTT; P8 copy) for the **17 dose economies** AT, AU, BE, CA, DE, DK, ES,
  FI, FR, GB, IE, IT, JP, NL, NO, SE, US (every economy of the panel with a monthly publisher A
  harmonised series; NZ and CH have only quarterly series, HK and SG none: they stay in the
  outcome panel but not in the dose). P8 vintages: the first (2013-06-03), every month-end
  2013-06-30 .. 2024-10-31, and 2025-11-30 (the last vintage this project's train rule allows:
  nothing after 2025-11-30). Today's P8 latest files (fetched for coverage only) are not used.
- **Equity:** `hhcredit1.load_rets(0)`, unchanged: Ken French international country files (USD,
  20 markets, Malaysia left out as in W53) plus the US (Mkt-RF + RF from the French factors), RF
  = the French one-month US bill; months to 2025-10.

## Rule (frozen)

- **Flag:** f(i, m) = 1 if u(i, L) > u(i, L - 12) + 1e-9 (strictly higher than twelve months
  earlier, both from the same vintage), else 0; undefined if either month is missing.
  - **As-known regime, dose months m = 2013-06 .. 2024-10:** the P8 vintage of the last day of
    m; L = that vintage's last month for economy i; undefined if m - L > 6 (stale).
  - **Fixed-lag regime, m <= 2013-05:** the first vintage (2013-06-03) with **L = m - 4** for every
    economy (one month wider than the slowest lag in that first vintage, GB and NO at five months
    from 2013-01 to the start of 2013-06; revisions between the true release and 2013 are not
    seen: disclosed revision risk, see Limits).
- **Dose:** B(m) = mean of the defined f(i, m) over the 17; **undefined with fewer than 12**
  defined flags (12 economies have flags from L = 1984-01, so B starts about 1984-05).
- **Outcome:** e(i, k) = ln(1 + r(i, k)) - ln(1 + RF(k)), r the market's USD return
  (`hhcredit1.usd_excess`). y(i, m) = 100 x sum of e(i, k) over k = m+1 .. m+12 (all twelve
  required).
- **Controls:** c12(i, m) = sum of e(i, k) over m-11 .. m, c36 over m-35 .. m (all required);
  market dummies, no constant.
- **Rows (gate):** every (i, m) with i among the 21 markets, m in **1984-01 .. 2024-10** with
  B(m) defined (the first is expected at 1984-05), y, c12, c36 defined. Outcome months end
  2025-10. The count is printed.
- **Statistic:** pooled OLS of y on B(m), c12, c36 and market dummies; **Driscoll-Kraay t by
  month, 18 lags** (`gatepower.dk_fit`, as W66 for twelve-month windows); b in % over twelve
  months per unit of B (B runs 0..1; per SD of B printed).

## Placebo nulls (clean offsets only)

- **Shifted family (earlier-dose calendars, gating):** placebo k fits y(i, m) on B(m - k) with
  the same controls and dummies, **k = 13 .. 52 months (40)**, the same function as the true fit
  (k = 0). Rows whose B(m - k) is undefined drop (B starts about 1984-05; up to 52 of about 486
  months), each placebo's row count is printed.
- **Clean offsets, no re-created alignment.** The real pairing is B(s) with outcome months
  s+1..s+12. Placebo k pairs B(s) (s = m - k) with outcome months s+k+1..s+k+12, which for k >= 12
  start after s's own real window ends; for k >= 13 the placebo dose's input months (L-12..L,
  shifted by k) are also disjoint from the real dose's. A test checks both for every k. Echoes of
  the dose's own cycle are shown by `panelnull.diagnostic_block` (t_k beside rho_k).
- **IAAFT family:** 40 IAAFT surrogates of B over the gate months (asserted contiguous;
  `gatenull2.iaaft_surrogates`, seed **7373**), each applied to every market (B is common). **By
  the acf rule:** it gates if the lag-1 acf of B over the gate months is >= 0.8 (expected), else
  it is shown only.
- **Shared-phase S null (#284 convention, docs/DECISIONS.md top entry):** 1,000 draws of
  `paneldksize1.shared_phase` on B as a one-column grid over the gate months, **not demeaned by
  period** (B is common to all markets, so demeaning by month would set it to zero; panel-snull-2
  demeaned only where the gate's own dose is demeaned), seed **7374**. With a single common series
  this is a rank-remapped phase surrogate of B, applied to every market. Printed beside the DK t:
  the true t's percentile in S (share of draws with t <= true t), P(|t| >= 2), the S 95% |t|.

## Gate (pass only if all hold; kill-only)

1. b > 0. 2. DK t >= 2. 3. t ranks <= 2 of 41 among the shifted calendars, and <= 2 of 41 among
the IAAFT surrogates when that family gates. 4. **(#284) t > the S null's 95% |t| quantile.**

Smallest honest p: 1/41 = 0.024 from the ranks, far above the family bar 0.10 / 127 = 0.0008.
**Kill-only.** A fail kills this design; a pass only sends the idea to R73.

## Replication R73 (fixed now; runs only if W73 passes)

Dose months **1971-05 .. 1983-05** (the last R73 outcome month is 1984-05; the gate's first
dose month is 1984-05 at the earliest, because flags need L - 12 >= 1983-01 with L = m - 4, so
its first outcome month is 1984-06 at the earliest: the outcome windows are disjoint; a test
checks).
Economies: US, CA, JP, AU (harmonised rate, as above) and AT, GB, DE, CH, DK, BE (publisher A registered
unemployment rate (P8 copy), a national administrative definition; only the sign of
its 12-month change is used), all from the P8 vintage 2025-11-30, L = m - 4; B undefined with
fewer than 6 flags (8 economies have flags from L = 1971-01). Outcome: the **US** market's USD
excess over the bill (French factors), months m+1..m+12 (the French international panel starts
1975-01, too late for 36-month controls), controls own c12, c36, constant, Newey-West 18 lags
(`dk_fit` with one row per month). Family: 40 IAAFT surrogates of B (seed **7375**; no shifted
family: B starts 1971-05). Pass: b > 0, t >= 2, rank <= 2 of 41. Disclosed now: about 145
monthly rows, two world downturns (1974-75, 1980-82), a US-only outcome, registered rates for six
economies, latest vintage: weak evidence either way. If W73 fails, R73 is not run and no b or t
on 1971-1983 is computed.

## Shown cells (not gating; on the gate rows unless said)

1. Horizon 3 months (m+1..m+3; DK 6 lags). 2. Horizon 6 months (m+1..m+6; DK 9 lags).
3. One world series: W(k) = mean of e(i, k) over the markets with a return in month k; y = sum of
   W over m+1..m+12; controls W's own 12/36-month sums; constant; Newey-West 18 (`dk_fit`, one row
   per month).
4. Dose window 6 months (u(L) > u(L - 6)).
5. Dose: cross-economy mean of u(L) - u(L - 12) (pp; b per pp), same economies and regimes.
6. Dose: fixed set of the 12 economies with flags from 1984 (AU, BE, CA, DK, FR, GB, IE, IT, JP,
   NL, SE, US).
7. Dose: the latest allowed vintage (2025-11-30) with L = m - 4 for every month.
8. Dose: fixed-regime lag L = m - 3 instead of m - 4 (as-known regime unchanged).
9. As-known rows only (m >= 2013-06).
10. Halves: m 1984-01 .. 2004-07 and 2004-08 .. 2024-10.
11. No controls. 12. No market dummies (constant).
13. Plus the world 12-month excess (cross-market mean of c12 at m) as a control (the price
    channel, F2).
14. Country-level relative variant (another claim, W59-like; shown only): D(i, m) = f(i, m) -
    B(m) for the 17 markets with a dose economy, outcome and controls relative (market minus the
    other 20's mean, `wide25.excess`, as W53), market dummies, DK 18. Predicted b > 0.
15. Descriptive: corr(B(m), the world 12-month excess at m) (F2: does the dose move with past
    prices?), B's mean and SD, the as-known lag m - L distribution.

## Diagnostics (printed in the dry run before the real run; no b or t)

- Rows, months, markets, first and last m; economies with a flag per year; B's mean, SD, lag-1
  and lag-12 acf over the gate months (decides the IAAFT role); placebo row counts; rho_k = corr(B(m),
  B(m - k)) for k = 13..52; the as-known lag distribution.
- Regime line `gatenull6.dry_run_line` on (m, B(m), cross-market mean of y at m), cut 2009.
- After the real run, with the verdict: `panelnull.diagnostic_block` (t_k beside the
  within-market rho_k; drop Japan 1990-98), descriptive (DECISIONS 2026-12-02).

## Limits known now

- Pre-2013 doses come from the 2013 vintage, not from what was published then (publisher A harmonised
  rates are revised: seasonal factors, LFS re-benchmarks, Germany's 1991 start, Italy's and
  Spain's LFS redesigns); only the sign of a 12-month change is used, which revisions move less
  than levels. The as-known-only cell (9) has about 137 months.
- Changing composition (12 to 17 economies by 1993) and an unbalanced equity panel.
- A common dose: about 40 years and five or six world downturns are the real sample; 21 markets
  add little independent information.

## Power and my guess (before any number)

About 486 months and 8,000-9,500 market-months. W71's post-1984 lean and the monthly design that
keeps the rebound months suggest a positive t; the S null of a slow common dose against world
returns is likely wide (W71's phase surrogates: SD 1.71), so the S 95% |t| is probably near 3.
**Guess: t between 0 and +3, shifted rank in the top ten, S percentile 70-95, pass 2%.**

## Process

Dry run (`DRY=1`: counts, acf, rho_k, regime line; no b or t), then one real run. Code
`research/lib/wide45.py` and offline tests `tests/test_wide45.py` pushed before the first run.
New downloads about 1-2 MB (P8 CSVs) in the local cache `wide-45/`; statistics only in
the repo.
