# ip-asknown-1 card: does as-known industrial production forecast market variance outside the US? W83's gate (`slow-variance-load`) on production as printed in OECD Main Economic Indicators (Dallas Fed real-time vintages), 17 candidate countries, rows 1986-11 .. 1999-01

Lane `ip-asknown-1` (WIDER follow-up of money-asknown-1, desktop lead 2, 2026-12-08 evening).
Written **before any dose value was printed and before any dose, variance or return number of
this test was computed**. Only coverage was read (see "What was read"). Gate id: **W118** (lead's
call at review; the card as pushed said "W-new, lead assigns").

Sources (all open; files never committed; no re-fetch):

- Dose: Real-Time Historical Database for the OECD, Federal Reserve Bank of Dallas (Fernandez,
  Koenig and Nikolsko-Rzhevskyy 2011); underlying data OECD Main Economic Indicators (OECD). Cited
  both (CoS ruling 2026-12-08). Dallas Fed terms: reproduction "provided it is not distributed for
  the purpose of private gain and is appropriately credited to the Bank". Industrial production
  sheets (`*indProd.xls`, 24 files) cached by inputs-wide-1 under
  `<cache>/inputs-wide-1/2026-12-08/dallasfed-oecd/`, each checked against that folder's
  `manifest.jsonl` sha256 before use.
- Outcome and controls: Jensen, Kelly and Pedersen global factor data, country market returns,
  daily, value-weighted capped (`all_countries_mkt_daily_vw_cap`, CC BY-NC 4.0, non-commercial;
  cached by data-wide-3 under `<cache>/data-wide-3/jkp/2026-12-08/`, sha256 checked against that
  folder's manifest). Statistics only; rows never printed or committed.
- No Yahoo file or request, no P8 file, no private-id source.

## W83 (the design followed)

W83 `slow-variance-load` (wide-51, `cards/wide-51.md`, `research/wide-51.md`): US rows 1940-07 ..
2025-06; dose G(m) = 100 ln(IP(L) / IP(L-12)), IP = `G.17 IP.B50001.S` in the P8 vintage of the
end of m+1 (L the last month <= m, staler than m-1 dropped); outcome y(m) = ln of the sum of squared daily Mkt-RF
over months m+2 .. m+4; controls rv (ln RV of m-1 .. m+1), rv12 (ln RV of m-10 .. m+1), c12, c1;
NW 3; pass b < 0, t <= -2, rank of -t <= 2 of 41 among 40 earlier-dose calendars (G(m-k), k 25
.. 103 odd) and <= 2 of 41 among 40 surrogates (family by the end-gap rule, gating if the dose's
lag-1 acf >= 0.8; seed 5183). W83 **failed** (b -0.0058, t -1.54, shifted rank 1, phase rank 3).
Claim (unchanged here): after weak as-known production growth, the market's variance over the
next three months is higher than its own past variance predicts (**predicted b < 0**).

## What was read (coverage only; no values)

- IP sheets: one column per MEI issue (Feb, May, Aug, Nov issues, every 3 months), quarterly rows
  (quarter, year in columns B and C), index levels; header row with the base (e.g. "1953=100"),
  which changes between issues, so growth is computed **inside one issue only** (money-asknown-1's
  rule). Issues 1962-05 .. 1998-11 for 15 countries; Austria from 1973-08, Spain 1967-08, Greece
  1968-02, Ireland 1968-08, Switzerland 1966-05, Japan 1964-05, Netherlands to 1998-08. Denmark has
  3 issues (1962-1963), Finland none between 1974-05 and 1994-05, Mexico, New Zealand and Turkey
  only from 1994-1995. Publication lag (issue month minus the end month of the newest quarter in
  that issue): mostly 5 months, sometimes 2 or 8, a few stale issues 11-35.
- JKP daily file: columns and, per country, first and last date, day counts and the minimum
  number of stocks per year 1986-1998 (no return value). Non-US daily series start 1986-01 for
  most countries (Portugal 1986-07, Greece 1988-08); early years are thin (e.g. Luxembourg 1-4
  stocks throughout, Ireland 2-15, Portugal 1-38, Austria 3-45). Returns are in USD, in excess of
  the US one-month bill (JKP documentation: `ret_exc`), so their variance includes currency
  variance.
- Nothing else. money-asknown-1's money results are known (other dose, other outcome).

## Countries (fixed)

Candidates: the 18 countries other than the US with IP issues from 1978 or earlier **and** a JKP
daily series from 1986: AUS, AUT, BEL, CAN, CHE, DEU, ESP, FRA, GBR, GRC, IRL, ITA, JPN, LUX, NLD,
NOR, PRT, SWE. Denmark, Finland, Mexico, New Zealand and Turkey are out (no dose for the
earlier-dose calendars, see below). **Data rule (stated now):** a country-month's daily returns
count only if every trading day in it has n_stocks >= 10 and the month has >= 10 trading days;
other months are missing (rows that need them drop). A country enters the gate if it keeps at
least 24 gate rows. Luxembourg never reaches 10 stocks, so **17 candidates**; the run prints which
enter and their rows. The US is left out (W83 is the US gate); a US-only cell is shown.

## Dose (frozen)

- **As known at the entry date.** Row m enters at the end of month m+1 (W83). An MEI issue dated
  month v is known from month v+1 (inputs-wide-1's conservative rule), so at the end of m+1 the
  newest known issue is the latest v <= m. In that issue, L = the newest quarter with both L and
  L-4 present, and **G_i(m) = 100 ln(IP(L) / IP(L-4))** (four-quarter log growth, the quarterly
  form of W83's twelve-month growth). L's growth is that issue's first print of it in almost all
  cases.
- **Staleness (W83's "staler than m-1 dropped", quarterly form):** G_i(m) is missing if the newest
  known issue is older than m-2 (a skipped issue) or if L ends more than 8 months before v (a stale
  issue; the normal lag is 2-8 months). So the dose is 5-11 months old at entry, against W83's 1-2
  months: the main forced deviation (MEI printed quarterly IP with a lag).
- Units: percentage points of four-quarter growth, pooled raw as W83 (no per-country z-score).
  b is reported per point and per SD of G on the gate rows.

## Outcome and controls (W83's, per country)

From country i's JKP daily excess returns (%): y_i(m) = ln sum of squared daily returns over
months m+2 .. m+4; rv = ln RV of m-1 .. m+1; rv12 = ln RV of m-10 .. m+1; c12 = sum of monthly
excess returns m-10 .. m+1 and c1 = that of m+1 (monthly = compounded daily excess returns,
since W83's French monthly file has no country analogue here). All needed months must be valid
under the data rule.

## Rows (forced by the data)

m from **1986-11** (rv12 needs daily returns from 1986-01) to **1999-01** (the last issue,
1998-11, stays the newest known issue up to m = 1999-01 by the staleness rule); outcome months to
1999-04. At most 147 months per country. W83 ran 1940-07 .. 2025-06 (1,020 months, one series).

## Statistic (W83's, in panel form)

Pooled OLS of y_i(m) on G_i(m), rv, rv12, c12, c1 and **country dummies** (no constant), with a
**Driscoll-Kraay t by month, 3 lags** (`gatepower.dk_fit`, period = the month index: errors of all
countries in one month correlate freely, and 3 lags cover the 3-month overlap; W83's NW 3 on one
series). Deviation forced by the panel: country dummies (variance levels differ by market) and DK
in place of NW.

## Nulls and rule (W83's)

- **Earlier-dose calendars (gating):** 40 calendars G_i(m-k), k = 25, 27, .. 103 months, same
  controls, rows where the shifted dose exists (the as-known dose exists back to about 1966-1974,
  so these calendars are feasible: k 103 at m 1986-11 needs 1978-04). Rank of -t among them.
- **Surrogates (gating if the pooled lag-1 acf of the monthly dose >= 0.8):** 40 surrogate panels,
  seed 5183 (W83's). Panel form (deviation forced by the panel): **multivariate** surrogates on a
  common monthly grid 1977-01 .. 1999-01, all gate countries together: phase family = shared
  random phase offsets added to each country's own Fourier phases (Prichard and Theiler 1994),
  which keeps each country's spectrum and the cross-country correlations; IAAFT family = the
  multivariate IAAFT of Schreiber and Schmitz (2000) (same values per country, spectra and
  relative phases kept). Missing months inside the grid are filled by carrying the last value
  forward (the first value backward) for the surrogate input only; surrogates are read on the gate
  rows. Family by W83's end-gap rule on the median across countries of |end - start| / SD (> 1:
  IAAFT, else phase); the other family is shown.
- **Pass (kill-only):** b < 0, DK t <= -2, rank of -t <= 2 of 41 earlier-dose calendars, and (if
  gating) rank <= 2 of 41 surrogates. Smallest honest p 1/41: a pass is a kill-only pass, not a
  finding against the family bar; W83 stays dead either way (W83 failed on its own rows). A pass
  would be reported with a replication proposal (no as-known non-US IP after 1998 is open here).
- **Rule (b) (DECISIONS 2026-12-08):** out of scope: no gate rows after 2009-01-01 (rows end
  1999) and the outcome is a panel, not one series. Not applied; SQ rule as above.
- **R83-style replication:** none planned in this lane (no earlier rows with daily non-US returns).

## Effective N and dependence (printed with the result)

Rows about 17 x 120-147 (about 2,000). They are far from independent: the outcome windows overlap
(3 months), the dose changes only once a quarter (about 49 updates per country), and market
variance and production growth co-move across countries. The DK t clusters by month, so inference
rests on about 147 months, i.e. about 49 non-overlapping quarters; the run prints the mean
pairwise cross-country correlation rho of the dose and N_eff per month = p / (1 + (p - 1) rho),
and the pooled lag-1 acf. The nulls (calendars and multivariate surrogates) keep the cross-country
dependence by construction.

## Dry run (pushed before the real run; dose-only and coverage numbers)

Countries entering, rows per country, months, dose SD (all and gate rows), pooled lag-1 acf,
end-gap per country and the family, rho and N_eff, rows per shifted calendar (min / max), corr
(G, rv12) pooled (W83 printed it), stale-dose drops, smoothing screen class per country on the
last-print quarterly ln IP changes (`smoothscreen1`), and the regime line at the halves cut
1993-01-01 (Delta_x, Delta_y on pooled rows; shown, since rule (b)'s 2009 cut has no rows).

## Shown cells (not gating; W83's list, adapted)

1. h 1 (DK 0) and h 6 (DK 6).
2. No rv12. 3. No controls (country dummies kept).
4. Halves: rows m <= 1992-12 / >= 1993-01 (W83 split 1982/1983; that year is before these rows).
5. W83's post-sample cell (2011-2025): **dropped**, no rows.
6. **Last print in the database** as the dose (W83's "today's revised series"): for the same L as
   the gate row, G from the latest issue holding L and L-4. Not as known.
7. Without rows whose outcome window touches 1987-10 .. 1987-12 (the crash; W83 dropped
   2008-2009 and 2020, outside these rows); without rows touching 1998-08 .. 1998-10.
8. W83's cell with W82's unemployment gap: **dropped** (no as-known unemployment in this source).
9. Level outcome RV (not log). 10. **Return cell:** country excess return over m+2 .. m+4 (%,
   summed monthly) on G with c12, c1, rv, country dummies, DK 3.
11. Panel-only: month dummies added (cross-country slope only, the common variance cycle
    removed); per-country slopes (how many negative); **US alone** on the same months (MEI's
    as-known US IP, JKP US daily; W83's country with this source and years).

## Tries and counting (proposal; the lead decides)

- One `gate` row in `research/tries.md` (eleven cells, no vertical bar); shown cells in the
  results file and the record.
- Proposal: **no new mechanism** (W83's `slow-variance-load`); one more gate under W83's
  mechanism, id **W118** (lead's call at review: under W83's mechanism, +1 gate, no new mechanism). Count on `main` at launch (`gate-null.md`, latest count
  section "Count after R111", plus the R106b row): 141 mechanisms, 30 tested by a strategy, 113
  gates; bar 0.10 / 141 = 0.00071. This gate would make 114 gates, bar unchanged. Only the gate
  row is added to `gate-null.md`; a summary lane recounts.
- Do not redo after the fact: no other countries, thresholds, dating rules, horizons, splits or
  data rules once a number is seen; shown cells are shown.

## Guesses (before any number)

- t between -2.5 and +1.0 (W83's controls absorbed two thirds of its slope; here the dose is
  older and the sample short); P(pass) 5%.
- Without controls the slope is negative (Schwert's fact holds abroad); with month dummies it is
  close to zero (the link, if any, is the common cycle).
- The return cell is flat.

## Files

- Code: `research/lib/ipasknown1.py` (imports `parse_sheet`, `check_manifest`, `mi`, `qi` from
  `moneyasknown1`; dose, JKP parser, panel fit, multivariate surrogates). Tests:
  `tests/test_ipasknown1.py` (offline, synthetic).
- Dry run: `DRY=1 uv run python -I research/lib/ipasknown1.py`; real run without `DRY`.
- Results: `research/results/ip-asknown-1.md`. Record: `research/ip-asknown-1.md`.
- Workers: one process (no pool).

## Dry-run output (appended and pushed before the real run; dose and coverage numbers only, plus the regime line as W83 printed it)

- countries entering (17): AUS 120, AUT 96, BEL 101, CAN 147, CHE 131, DEU 147, ESP 140, FRA 144, GBR 147, GRC 69, IRL 45, ITA 147, JPN 147, NLD 144, NOR 113, PRT 84, SWE 112; left out (< 24 rows): LUX 0
- gate rows 2034, months 1986-11 .. 1999-01 (147 distinct); US cell rows 147
- months in the row span without an as-known dose (stale or skipped issue): AUS 27, AUT 15, BEL 15, CHE 3, FRA 3, GRC 3, NLD 3, PRT 6
- dose age at entry (end of m+1 minus L's end month, months): {3: 51, 4: 51, 5: 51, 6: 554, 7: 557, 8: 558, 9: 69, 10: 70, 11: 73}
- dose on gate rows: mean +2.32, SD 4.22 pp; pooled lag-1 acf 0.927 (gating surrogates: True)
- end gap |end - start| / SD per country on 1977-01 .. 1999-01: median 0.98 (min 0.01, max 4.54); family phase
- dependence: mean pairwise cross-country dose corr +0.29 (136 pairs); N_eff per month 17 / (1 + 16 rho) = 3.0; DK by month: about 147 months, 49 non-overlapping quarters
- shifted calendars: rows min 1977, max 2002
- corr(G, rv12) pooled +0.071
- regime line at 1993-01 (shown; rule (b) out of scope): Delta_x -0.03, Delta_y -0.50
- smoothing screen (last-print quarterly ln IP changes): AUS stale, AUT raw, BEL stale, CAN mild, CHE stale, DEU stale, ESP raw, FRA stale, GBR stale, GRC raw, IRL raw, ITA raw, JPN smoothed, NLD stale, NOR stale, PRT raw, SWE stale

Notes: the surrogate family is phase by the rule (median end gap 0.98, just under 1); IAAFT is shown. The smoothing classes are descriptive (W83 printed its class too); no rule depends on them.
