# money-asknown-1: R106 did not depend on revised data (money growth as first printed in OECD Main Economic Indicators, 15 countries, outcome years 1967-1999: wrong sign again, DK t -2.68, clean kill)

**Verdict: clean kill, as R106. Money growth as people first saw it predicts the next-but-one
year's equity excess return with the wrong sign (b < 0, t -2.68), as the revised series does; the
original result was not an artefact of revised data.**

Lane `money-asknown-1` (desktop lead 2, 2026-12-08 evening, about 16:40-17:10 UTC). Branch
`money-asknown-1` (from `main` e1ba0e5a), PR #451 into `main`. Research only: fake money, public
data, no change to the gym, the daily runner or the live strategies.

- Card [`cards/money-asknown-1.md`](cards/money-asknown-1.md), pushed before any number
  (d2a0a6b5). Before it only coverage was read (issue dates, counts of quarters per issue, header
  text); two UK level cells were printed once while reading the layout (said on the card). Code
  `research/lib/moneyasknown1.py` and offline tests `tests/test_moneyasknown1.py` (9: parser,
  first and last print, as-known dating, demeaning, fresher dose, correlations) pushed before the
  run (201d3e22). One real run; output
  [`results/money-asknown-1.md`](results/money-asknown-1.md).
- **Data.** No new request. Money supply sheets of the Real-Time Historical Database for the OECD
  (Federal Reserve Bank of Dallas; Fernandez, Koenig and Nikolsko-Rzhevskyy 2011), underlying data
  OECD Main Economic Indicators (OECD): cited both, as the CoS ruling asks. Files cached by
  inputs-wide-1 under `<cache>/inputs-wide-1/2026-12-08/dallasfed-oecd/`; the 15 files read were
  checked against that manifest's sha256; never committed (Dallas Fed terms: reproduction for no
  private gain, credited to the Bank). Outcome and controls: JST Macrohistory R6 (CC BY-NC-SA 4.0;
  Jorda, Schularick and Taylor 2017), statistics only. **No Yahoo file or request, no P8 file, no
  private-id source.**

## Design (R106's, with the dose as known)

Dose of year t: 100 ln(M(t Q4) / M(t-1 Q4)), both levels from the earliest MEI issue holding both
quarters (growth never across issues: definitions and units change between issues), used for the
outcome of year t+2 only if that issue was known (issue month + 1) by December of t+1; minus its
mean over t-10..t-1 (at least 8 years, each printed no later); z-scored per country, clipped at 4.
Outcome, controls (own return of t+1, its sum t-1..t+1, eq_dp of t+1), country dummies, pooled
OLS with Driscoll-Kraay t by year (2 lags), AR(1) bootstrap (B 199), seeds and verdict logic are
R106's (`jstgates1`, `moneygrowth1`, unchanged). Two stated substitutions: R106's earlier-dose
calendars (k = 5..44 years) fall before the first 1962 issue, so its own phase-surrogate null (40)
decides the rank, same threshold; halves split at 1983/1984 (R106's 1970 split leaves four years).

**Panel and effective N.** The 23 countries with money issues from 1975 or earlier, intersected
with R106's JST outcome panel: the same 15 countries as R106 (AUS, BEL, CHE, DEU, DNK, ESP, FIN,
FRA, GBR, ITA, JPN, NLD, NOR, PRT, SWE); 416 country-years, outcome years 1967-1999 (33). Six
first prints since 1964 came too late and were left out. Dependence: mean cross-country dose
correlation +0.12, so a cross-sectional N_eff of about 5.5 per year; the DK t clusters by year and
the bootstrap draws whole years, so inference rests on about 33 independent years.

## Result

| | b per SD (sign-adjusted) | DK t | rows | rank |
|---|---|---|---|---|
| **R106-AK, as first printed (gate)** | **-0.0338** | **-2.68** | 416 | phase 41 of 41 |
| last print in the database (after about two years of OECD revisions; shown) | -0.0432 | -3.05 | 419 | phase 41 of 41 |
| R106's JST (revised) dose on R106-AK's rows (shown) | -0.0462 | -3.41 | 393 | - |
| R106's JST dose, all rows 1967-1999 (shown) | -0.0546 | -2.93 | 457 | phase 41 of 41 |
| fresher as-known dose (newest issue by November of t+1; shown, other horizon) | -0.0268 | -2.06 | 442 | phase 40 of 41 |
| R106 as published (JST, 1925-2020) | -0.0128 | -1.09 | 1,095 | shift 32 of 41 |

Bootstrap p (predicted side) 0.985. Halves -1.86 / -1.46, without suspect periods -1.82, no
controls -2.72, 1 of 15 countries with a positive own slope, bond excess as outcome -2.26. Dose
agreement: as known against last print corr +0.93 (OECD's own revisions are small); as known
against JST's dose only +0.38 (JST's broad money is a different, later-spliced aggregate from
MEI's printed one, whose definition changed across issues). Feedback cell: past returns predict
the money dose (t +3.08 on the return of the year before), as the 1970s literature reported
(returns lead money).

**Plain reading.** Revisions do not explain R106. Whether money growth is read as first printed,
after OECD's revisions, or from JST's revised series, its sign in 1967-1999 is negative and the
slope is close in size; as known it is a little weaker (t -2.68 against -3.41 on the same rows).
The idea's predicted sign (b > 0) fails in every version. The wrong-sign t of -2.68 lies outside
the 40 phase surrogates (extremes -1.95 / +1.88) and at the 1.5% tail of the bootstrap; that is a
post hoc observation on a sign nobody carded, not a finding: a "money growth predicts lower
returns" test would be a new card on unseen years and countries, and the returns-lead-money
feedback (t +3.08) is a ready confounder for it. Not proposed.

## Count (proposal; the lead decides)

Count carried in (`gate-null.md` on `main` e1ba0e5a, latest section "Count after R111"): **141
mechanisms, 30 tested by a strategy, none passed; 112 gates, seven kill-only passes, all seven
killed by their replications; bar 0.10 / 141 = 0.00071.** Proposal: no new mechanism (W106's);
R106-AK is the same idea on data not used before, so **one more gate under W106's mechanism (113
gates)**, as R-legs count; alternative reading: a robustness re-run of R106 with no gate (as
dose-rebuild-1). Either way the bar stays 0.10 / 141 = 0.00071. `gate-null.md`, `SUMMARY.md` and
the register are left to the lead and the summary lanes.

**Lead's call (Desktop lead 2026-12-07, after review of #451, reversible by the owner):** R106-AK
is a replication of W106's mechanism under a new data vintage, counted as gate **R106b**: +1 gate,
no new mechanism (on `main` 625ac436 after R111 and W112 (#462): 142 mechanisms, 30 tested by a
strategy, 114 gates; bar 0.10 / 142 = 0.00070). `gate-null.md` gets the R106b row only; no count section here,
a summary lane recounts after the parallel merges. Review re-ran R106b from cache: identical
output.

## Follow-ups

- None in this class (money growth now dead three times: W106, R106, R106-AK).
- WIDER (value per inputs-wide-1): the same vintage files carry industrial production as printed
  for 24 countries; an as-known IP gate outside the US (W83's design) would use the parser here
  unchanged (`parse_sheet`, `q4_growth`).
