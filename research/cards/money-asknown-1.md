# money-asknown-1 card: did R106 depend on revised money data? R106 re-run on money as first printed in OECD Main Economic Indicators (Dallas Fed real-time vintages), same statistic, horizon and kill-only rule

Lane `money-asknown-1` (desktop lead 2, 2026-12-08 evening). Written **before any dose value was
printed and before any dose-outcome number was computed**. Only coverage was read (vintage dates,
counts of observed quarters per vintage, header text length): see "What was read". No new gate
number: this is R106 run again on other data; label **R106-AK** (as known).

Source (open; CoS ruling 2026-12-08): Real-Time Historical Database for the OECD, Federal Reserve
Bank of Dallas (Fernandez, Koenig and Nikolsko-Rzhevskyy 2011); underlying data OECD Main Economic
Indicators (OECD). Both are cited wherever this is used. Dallas Fed terms: reproduction allowed
"provided it is not distributed for the purpose of private gain and is appropriately credited to
the Bank". Files cached by inputs-wide-1 under `<cache>/inputs-wide-1/2026-12-08/dallasfed-oecd/`
(sha256 in that folder's `manifest.jsonl`); never committed; no re-fetch planned. Outcome and
controls: JST Macrohistory R6 (CC BY-NC-SA 4.0; Jorda, Schularick and Taylor 2017), as R106.

## The question

R106 (money-growth-1, #411) put JST broad money growth (an annual series revised and spliced
decades later) against the next-but-one year's equity excess return in 15 countries other than the
US and found the wrong sign (t -1.09, clean kill). If money growth predicts returns only as people
saw it at the time, the revised series could hide it; if revised money carries look-ahead, it
could fake it. Here the dose is the money growth **as first printed**, dated by the OECD issue
that printed it. Everything else is R106's.

## What was read (coverage only; no values)

- Money supply sheets of the 26 country files: each sheet has one column per MEI issue (vintage),
  the issue month in header row 4 (an Excel date: Feb, May, Aug, Nov issues), quarterly rows
  1956Q1..2007Q4 (quarter and year in columns B and C), levels at end of quarter; missing cells
  are `.` or blank. Vintages 1962-05..1998-11; 23 countries have money vintages from 1975 or
  earlier (19 from 1962-05; Japan 1964-05, Finland 1970-02, Australia 1972-11, New Zealand
  1974-08), as inputs-wide-1 counted. Each issue holds 5-31 quarters (most 8-11 after 1965).
- Header text shows **definition and unit changes between issues** (e.g. a narrow aggregate
  replaced by a broad one, million to billion units). So growth is only ever computed from two
  levels **inside one issue**, never across issues.
- Some issues repeat the previous issue's window (a stale print); the rules below handle that.
- The UK sheet's first two data cells were printed once while reading the layout (two 1956
  levels); nothing else.

## Countries (fixed)

The 23 countries with money vintages from 1975 or earlier, **intersected with R106's outcome
panel** (JST R6 countries other than the US with equity returns, bill rates and `eq_dp`): AUS,
BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, PRT, SWE (15, the same 15 as R106).
The US is left out as in R106 (W106's leg). Austria, Canada, Greece, Iceland, Ireland, New Zealand
and Turkey have vintages but no JST outcome (R6 has no CAN or IRL returns): out, as the statistic
needs JST returns.

## Dose R106-AK (frozen)

- **Annual growth as first printed.** g1(i, t) = 100 ln(M(t Q4) / M(t-1 Q4)), both levels from
  the **earliest issue** (by issue date) that holds both quarters. Its print date p(i, t) = that
  issue's month.
- **As-known dating.** An issue dated month v is known from month v+1 (inputs-wide-1's
  conservative rule). R106 uses money of year t for the outcome of year t+2; here d(i, t) is used
  for outcome year t+2 only if **p(i, t) + 1 month <= December of t+1** (known before the outcome
  year starts), else d(i, t) is missing.
- **Demeaning.** d(i, t) = g1(i, t) minus the mean of g1(i, u) over u = t-10..t-1 (at least 8 of
  the 10), each g1(i, u) with p(i, u) <= p(i, t) (printed no later than the current value);
  hyperinflation years left out as R106 (`jstgates1.hyper_years`, JST CPI). Then **z-scored per
  country over all its dose years** (R106: 1880-2019, i.e. all), clipped at +/-4 (`jstgates1`
  `trail_dev`-style, `zscore`, R106's CLIP).
- **Feed.** As R106: z(i, t+1) = -d(i, t) into `jstgates1.stat`, b and t reported sign-adjusted
  (positive = faster money growth, higher return). Predicted sign **b > 0**.
- First possible dose year: g1 from 1957 (the 1962-05 issue holds 1956-1961) for 1962 countries,
  so d from about 1965 (8 trailing years); last: 1997 (1998 Q4 is never printed). Outcome years
  therefore about 1967-1999; Finland, Australia and Japan start later.

## Statistic, horizon, nulls and rule (R106's, with the stated substitutions)

- **Same:** outcome ln(1 + eq_tr) - ln(1 + bill_rate) of year t+2 (`jstgates1.excess`); controls of
  year t+1 (own excess return of t+1, its sum over t-1..t+1, eq_dp of t+1); country dummies;
  pooled OLS; Driscoll-Kraay t by year, 2 lags; rows dropped by `jstgates1.dropped`; outcome-year
  list R106's (1925-2020 without 1939-1946), which the dose limits to about 1967-1999; AR(1)
  bootstrap under H0, B 199, years drawn jointly, y span 1871-2020 as R106; 40 phase surrogates;
  seeds R106's (6107, 61071); `jstgates1.verdict` logic, sign-adjusted.
- **Substitution 1 (rank null).** R106's deciding null is 40 earlier-dose calendars k = 5..44
  years. The as-known dose spans about 33 years (1965-1997), so k >= 5 calendars mostly fall before
  the first vintage and the k > 30 calendars have no rows at all. The deciding rank null here is
  **R106's own third null, the 40 shared-phase surrogates** (`jstgates1.phase_panel` on the as-known
  dose, grid = its dose years), with R106's kill threshold (rank > 10 of 41 = kill). The shift t's
  for k = 5..12 are shown (fewer rows), not deciding.
- **Substitution 2 (halves).** R106's halves split at outcome year 1970/1971, which leaves about
  four years in half 1 here. Halves: outcome years **<= 1983 / >= 1984**.
- **Rule (kill-only, R106's).** Clean kill if b <= 0 or phase rank > 10 of 41. "Not dead yet" only
  if phase rank <= 2, t >= +2, both halves b > 0, b > 0 without suspect periods, and bootstrap
  p <= 0.05. Otherwise "fail, not a clean kill". No pass of the family bar is possible (smallest
  rank p 1/41), as in R106.

## Effective N and dependence (stated with the result)

- Rows, countries, outcome years. Dependence: the DK t clusters by year (all countries' errors in
  one year correlate freely; 2 lags of serial correlation), and the bootstrap draws whole years
  jointly, so the effective sample for inference is about the number of outcome years (about 33),
  not the rows.
- Reported: mean pairwise cross-country correlation of the dose rho (pairs with >= 10 common
  years) and the cross-sectional N_eff per year = 15 / (1 + 14 rho); the pooled lag-1 acf of the
  dose.

## Shown alongside (not gating): isolating the revision effect

1. **Last print in the database:** g from the **latest** issue (up to 1998-11) holding both Q4s
   (the money figure after about two years of OECD revisions), same demeaning, z-scoring, rows
   filter; b, t, rows, phase rank. Not as known.
2. **R106's revised JST dose** (`moneygrowth1.jst_money_dose`, unchanged) on **the same
   country-year rows** as R106-AK (and on R106-AK's outcome years with all JST rows): b, t, rows.
   This is "latest vintage" in the sense that matters for R106 (the series R106 used).
3. Agreement of the doses: correlation of the as-known d with the last-print d and with JST's d on
   common country-years (pooled, and the median of per-country correlations).
4. R106-AK without controls; dose a year older (`stat` k = 1); without suspect periods; common
   rows; per-country sign count; bond excess as outcome (`jstgates1.shown`, sign-adjusted).
5. **Fresher as-known dose:** the newest issue known before the outcome year (dated <= November
   of t+1), its last quarter L, g = 100 ln(M(L) / M(L-4)) in that issue, minus the mean of g1 over
   the ten years before L's year (>= 8, printed no later), z-scored and clipped as above, for
   outcome year t+2 (L's year is t+1 when the print is timely). A different horizon (fresher);
   shown only.
6. Shift t's k = 5..12 (rows per k).

## Tries and counting (proposal; the lead decides)

- One `note` row in `research/tries.md` for R106-AK (eleven cells, no vertical bar). Shown cells
  sit in that row and the results file.
- Proposal: **no new mechanism** (W106's mechanism). R106-AK tests the same idea on data not used
  before (as-first-printed money, 1965-1999), so it counts toward N; proposed **one more gate**
  under W106's mechanism, as R-legs count (R64, R99, R106); the alternative reading is a
  robustness re-run of R106 with no gate (as dose-rebuild-1). Count on main at launch (e1ba0e5a),
  recounted before the record: as in `research/gate-null.md`'s latest count section.
- Do not redo after the fact: no other countries, aggregates, dating rules, splits or horizons
  once a number is seen; shown cells are shown.

## Guesses (before any number)

- First-printed and revised annual money growth correlate highly within these years (about 0.7-0.9
  for d); R106-AK's b has R106's sign (negative) with t between -2 and +1; P(not dead yet) 3%.
- If the sign does flip, the shown last-print cell tells whether OECD's own two-year revisions or
  JST's later splicing made the difference.

## Files

- Code: `research/lib/moneyasknown1.py` (parser of the Dallas Fed money sheets, first-print and
  last-print growth, as-known filter, doses; the run reuses `jstgates1` and `moneygrowth1`
  unchanged). Tests: `tests/test_moneyasknown1.py` (offline, synthetic sheets).
- Results: `research/results/money-asknown-1.md`. Record: `research/money-asknown-1.md`.
- Run: `uv run python -I research/lib/moneyasknown1.py` (xlrd is a dev dependency).
