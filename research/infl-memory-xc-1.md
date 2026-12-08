# infl-memory-xc-1: inflation memory across countries; W63 fails (DK t -0.70, wrong sign)

Lane `infl-memory-xc-1`, 2026-12-02 (UTC, from about 20:00). DEEPER/WIDER follow-up of wide-35
(#275), where W60 `inflation-memory` failed on the US alone (NW t -0.62, wrong sign). Branch
`infl-memory-xc-1` (from `main` fd06794), PR into `main`. Research only: fake money, keyless
cached data (no new download, 0 bytes), no change to the gym, the daily runner or the live
strategies. Train only: no return after 2025-09 and no CPI after 2025-09.

- Card [`cards/infl-memory-xc-1.md`](cards/infl-memory-xc-1.md), pushed before any number
  (2827d76, 20:04:33 UTC; header time then corrected to the commit clock, no rule text changed).
- Code `research/lib/inflmemxc1.py` and offline tests `tests/test_inflmemxc1.py` (6) pushed
  before the first run (ee2f30a, 20:07:38 UTC). Then one dry run (counts, acf, screen, regime
  lines) and the one real run, no code change in between.
- Output [`results/inflation-memory-xc.md`](results/inflation-memory-xc.md) (statistics only).

## Question

Wright (2011) found that inflation uncertainty explains term premia across countries. W60 asked
the narrower question on one series: is the US term premium higher when US inflation has longer
memory (DFA-1 Hurst exponent over 120 months, minus its past 60-month mean)? It was not (t
-0.62), and its worst months were 2021-2023, when persistence rose everywhere while long bonds
fell everywhere. This lane asks the cross-country version, which removes that common swing:
**do a country's 10-year bonds earn more over local bills, relative to the other countries'
bonds, in the year after its inflation shows more long memory than theirs?** Gate **W63**,
counted under W60's mechanism (a second dose, as W53 under W51).

## Design (card)

- Panel: JP, GB, CH, CA, DE, SE, NO. The US is left out of the gate (W60 saw its rows); AU and
  NZ have quarterly CPI only, so no monthly DFA.
- Dose: W60's DFA exponent per country on BIS monthly CPI (data-long-4; not seasonally adjusted,
  past-only seasonal adjustment as W60), the card's stale rule (a window with more than 25% exactly
  zero monthly changes gives no dose), minus its own past 60-month mean, demeaned across the
  countries by month. CPI of month m is used at the end of m+1 (every one of these countries
  publishes within m+1; `long_macro.available` codes the 1st of m+2).
- Outcome: publisher A monthly-average 10-year yield rebuilt as a par bond, minus the local 3-month
  rate (`long_x_build`'s `GOV10-<cc>`, data-long-3), relative to the other countries' mean,
  months **m+3 .. m+14** (averaged yields need data-long-2's one-month gap).
- Controls own relative excess 12 and 36 months to entry, country dummies; Driscoll-Kraay t by
  month, 18 lags. Rows 1991-01 .. 2024-07.
- Gate: b > 0, t >= 2, rank top 2 of 41 among 40 earlier-dose calendars (k = 25..103 months,
  W60's) and, if the pooled dose acf1 is at least 0.8, among 40 IAAFT surrogates per country.
  Kill-only (smallest rank p 0.024 > family bar 0.0008); replication R63 on rows 1966-1989.

## Dry run

| Country | dose (own-detrended) from | gate rows | stale months (raw p windows above 25% zeros) |
|---|---|---:|---:|
| CA | 1982-11 | 403 | 646 |
| CH | 1944-01 | 402 | 0 |
| DE | 1980-09 | 267 | 267 |
| GB | 1938-01 | 403 | 290 |
| JP | 1969-08 | 392 | 13 |
| NO | 1986-02 | 191 | 659 |
| SE | 1977-06 | 403 | 73 |

2,461 gate rows. **Pooled within-country lag-1 acf of D on the gate rows 0.694**, below the
card's 0.8 line, so the surrogate family is shown only and the shifted family alone gates
(W58's and W62's situation). The DFA exponent moves more from month to month than its 120-month
window suggests: the box grid starts at the window's first month, so it shifts by one month each
month. D's SD 0.076; the exponent averages 0.54 (SD 0.13) on the gate rows. 5,635 of 98,440
(row, shift) pairs have no shifted dose (stale gaps) and drop out of those fits.

**Stale rule.** BIS's series rebase each national index, which is published rounded to 0.1, so
low-inflation months show exact zero changes: the screen's zero share is 0.10-0.20 for DE, GB,
JP and NO in 2000-2019 and 0.33-0.45 for CA, GB and NO in 1962-1979. The card's 25% rule was
written for quarterly data spread over months; it also removed DE's and NO's low-inflation
windows (267 and 191 rows of about 400). These are today's national series (their current base's
rounding), so the rule was applied as written; historical releases on older bases may have
rounded differently; the rounding also adds white noise to p, which pulls the DFA
exponent toward 0.5 in the low-inflation windows that remain.

**Smoothing screen** (monthly log CPI levels; table in the output): `stale` (flag 2, the
rounding) in most country-periods; `smoothed` in CA, CH, DE, NO, SE and US 1980-1999 and in
CH, DE, SE and US 2020-2025; `raw` for CH and SE 2000-2019. As W60 said: persistence is the
property the dose measures; the IAAFT surrogates keep it.

**Single-series regime check** (`gatenull6.dry_run_line`, descriptive, local excess on the own
dose per country): no flag in any of the 7; in every country the dose rose after 2008 (+0.33 to
+1.09 SD) and the local excess return fell (-0.24 to -0.72 SD), so the regime shift alone
favours b < 0, against the card.

## Result: fails

**b -1.97% over twelve months per unit of D (-0.15% per SD of 0.076), DK t -0.70 against a
predicted b > 0; rank of t 24 of 41 earlier-dose calendars (gating) and 29 of 41 IAAFT surrogates
(shown). Dead; R63 not run.**

| Cell (% over twelve months per unit of D) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | **-1.966** | **-0.70** | **2461** |
| No controls | -0.772 | -0.28 | 2461 |
| + term spread (10y - 3m, m+1), demeaned | -1.629 | -0.56 | 2461 |
| + 12-month CPI inflation, demeaned | -1.677 | -0.71 | 2461 |
| Level dose a(m), demeaned | -2.229 | -1.00 | 2461 |
| AR(4) sum of coefficients, own-detrended, demeaned | +0.003 | +0.00 | 2461 |
| Horizon 6 months (DK 9) | -2.838 | -1.48 | 2462 |
| Rows 1991-01 .. 2007-12 | -4.393 | -1.49 | 1181 |
| Rows 2008-01 .. 2024-07 | -4.371 | -1.25 | 1280 |
| Without rows 2020-01 .. 2023-12 | +0.970 | +0.40 | 2125 |
| Absolute: local excess, own dose not demeaned, dummies | +1.266 | +0.27 | 2461 |
| With the US (8 countries; US rows seen in W60) | -1.663 | -0.70 | 2864 |
| Fama-MacBeth (monthly slopes, NW 12; 403 months) | +0.631 | +0.28 | - |

Per country (local excess on the own dose, constant, NW 18): CA +0.20, CH +1.73, DE -1.56,
GB -0.75, JP +0.74, NO -1.33, SE +0.72 (t); three negative, four positive, none past 2.

Nulls (t): shifted SD 0.75, median -0.42, 5/95% -1.38/+0.91, extremes -1.87/+1.28, none past
|2|; IAAFT SD 1.10, median 0.00, 10% past |2|.

**Panel diagnostic** (`panelnull.diagnostic_block`, descriptive): dropping Japan's outcome
years 1990-1998 gives t -0.64 (2,379 rows) and moves the shifted median from -0.42 to -0.13
(Japan carried most of this small lean; in W53-W55 it carried a third to a half). Within-country rho_k is +0.12 to +0.18
at k 25-33 (t_k -0.92 to +1.28) and inside +-0.15 beyond; the most negative placebos (k 61-63,
t -1.79/-1.87) have rho_k +0.04/+0.03, so they are not echoes. Full table in the output.

Reading (no rule): no sign of a relative persistence premium across countries. The gate's
slope is negative and small, the halves agree in sign (t -1.49, -1.25), and only removing
2020-2023 turns it slightly positive (t +0.40), as in W60. The absolute version (local excess,
not demeaned, so the common swings stay in) and Fama-MacBeth are near zero (+0.27, +0.28), and
the second persistence estimator (AR(4) sum) gives about zero (b +0.003, t +0.00). The yield-curve and inflation
controls change nothing, so the dose is not the term spread or the inflation level in disguise.
panel-cycle-1's oversizing note does not matter here: the DK t is small, and the shifted null is
narrower (SD 0.75) than a unit normal.

Do not redo: inflation persistence (DFA, Hurst or AR-sum) as a cross-country term-premium dose
on monthly CPI at a twelve-month horizon, relative or absolute.

## Caveats

- The outcome is built from monthly-average yields (publisher A), smoothed and half a month late; the
  one-month gap removes the overlap with entry but leaves the averaging noise. Long rates are the
  2025-11-10 vintage (publisher A revises them rarely).
- BIS CPI is today's vintage of not seasonally adjusted indices (the treatment W60 and
  data-long-4 used). The card called it not revised in substance; that is wrong for at least
  two panel countries. Germany's rebasing to 2020 = 100 (published in early 2023) revised the
  monthly rates back to 2020, and Japan's rebasing to 2020 = 100 (published in 2021) revised the
  2020-2021 rates (method and weight changes, not only a rescaling). So for DE decision months
  about 2020-01 .. 2023-01 and JP about 2020-01 .. 2021-07 the dose uses values an investor did
  not see at the time. All of those rows sit inside the shown "without rows 2020-01 ..
  2023-12" cell (t +0.40, 2,125 rows), so the verdict stands; other countries' rebasings were not
  checked. The rounding of national indices to 0.1 makes many monthly changes zero; the stale
  rule removed the worst windows and cut DE and NO.
- Seven countries with a common inflation-targeting regime after 1991; cross-country differences
  in persistence are small (D's SD 0.076 against the exponent's 0.13), so power is limited.
  Wright's own dose was survey-based inflation uncertainty, not persistence; this lane tests
  W60's dose, not Wright's.
- The 3-month rate is publisher A interbank or call money (publisher B T-bill or discount rate in early years),
  not a T-bill everywhere.

## Count

W63 is a second dose under W60's mechanism: **125 mechanisms, 29 tested by a strategy, none
passed; 61 gates, four kill-only passes (W32, W36, W45, W53), each killed by its replication;
family bar p < 0.10 / 125 = 0.0008.**

## Data size

No new download (0 bytes): BIS CPI (data-long-4), publisher A long and short rates via P8 vintage
(data-long-3). Runtime about 9 seconds.
