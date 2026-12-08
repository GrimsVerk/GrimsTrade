# Card tankan-xc-1: does high Japanese business confidence (TANKAN, as first published) predict lower 12-month returns in Japan, 1979-2025?

Lane `tankan-xc-1`, 2026-12-08 UTC, branch `tankan-xc-1` (from `main` 3f94d4dd, merged with
d75c01ff). Written and pushed **before any statistic of this test was computed or read**: no DI
value, no dose statistic, no return statistic, no dose-outcome number. Read before this card:
series codes, first and last survey labels and counts of the two large-manufacturer series, the
keys of the release-date file (91 surveys, 2004-03 .. 2026-09), the first date with a 10-year
value in the Ministry of Finance JGB file (1986-07), and the file names in the French
international zip. Gate label **TK1** (gate id: "W-new (lead assigns)"). Source of the idea:
`research/ideas-triage-2.md`, rank 3 (`tankan-xc`, CARD-NEXT), the second, independent
replication of W117's claim; data facts from `research/tankan-api-1.md` (#463).

## The claim and its sign

- **Claim:** when Japan's large manufacturers report business conditions that are good relative
  to their recent normal, the Japanese stock market's raw local-currency return over the next 12
  months is **lower**.
- **Predicted sign: b < 0.** W117's sign (EC industry confidence, kill-only pass, 11 European
  markets 2006-2025), which follows W114's contrarian reading (Schmeling 2009, *JEF* 16(3), for
  consumer confidence). **No paper read here tests the TANKAN DI against later Japanese
  returns**, so this is a new prediction. The economic channel (F1 waived for information-class
  inputs; F2 not waived, shown cell 9): business confidence follows the cycle, and expected
  returns are high near troughs and low near peaks (Fama and French 1989, *JFE* 25). Both readings
  predict b < 0; the test cannot tell them apart.
- **Why this test:** Japan's business cycle moves least with Europe's of anything on disk, so a
  pass here is evidence W117's European panel cannot give (its years share 2008-09, 2011-12, 2020,
  2022). The values are as first published, which W117's dose (today's vintage) is not.
- **Against it, named now:** W113 (US factory managers' six-month expectations, 1973-2025) failed
  with the wrong sign, so the business leg of this family already has one failure. In Japan the
  1986-1991 bubble and bust is one episode that can dominate 45 years (shown cell 6).

## Data (all cached; no new request)

- **Dose:** Bank of Japan, TANKAN (Short-term Economic Survey of Enterprises in Japan),
  business-conditions diffusion index, **large enterprises, manufacturing, actual result**
  (`TK99F1000601GCQ01000`; "favorable" minus "unfavorable", % points, not seasonally adjusted),
  from the BOJ Time-Series Data Search API, cached by tankan-api-1
  (`<cache>/tankan-api-1/2026-12-08/data/getDataCode_QUARTERLY_000_00.json`, sha256 in its
  manifest; the run checks it). Survey labels 1974 Q2 .. 2026 Q3, 210 quarters, no gaps. The API
  holds the **first-published** value at every sample revision checked (tankan-api-1). Credit, as
  the Bank asks: "This service uses the API provided by the "Bank of Japan Time-Series Data
  Search." The Bank of Japan does not guarantee the content of the service." Source: Bank of
  Japan. Non-commercial research; no data republished.
- **Release dates:** from the March 2004 survey, the Bank's Summary archive as parsed by
  tankan-api-1 (`meta/release_dates.json`, 91 surveys). Before 2004, tankan-api-1's conservative
  rule: the survey labelled quarter Q is known at the end of the month after Q's last month (Q1
  at the end of April, Q4 at the end of January). That is later than every release seen
  2004-2026 and later than any old-schedule (Feb/May/Aug/Nov) release.
- **Outcome:** Ken French's international country files (`snaps.DATA_LONG4_FRENCH_PIN`, cached
  2026-11-24 by data-long-4), `Japan.Dat`, block "Value-Weight Local Returns, All 4 Data Items
  Not Reqd", column `Mkt` (W117's outcome definition); the without-dividend file for the dividend
  yield; the dollar block for shown cell 8. Returns from 1975-01.
- **Controls source:** Ministry of Finance, JGB par yields (`jgbcme_all.csv`, daily from
  1974-09, cached by zc-curve-1 under `<cache>/zc-curve-1/2026-12-02/jp/`; government open data,
  credited). The last trading day of each month is used.
- No Yahoo file or request, no P8 (FRED/ALFRED-origin) file, no private-id source, no ECB API
  call. Files never committed; statistics only.

## TK1 design (W117's, for one country and a quarterly survey)

- **Survey value** DI(q): the first-published large-manufacturer business-conditions DI of the
  survey labelled q (actual result, not the forecast).
- **Dose per survey** d(q) = DI(q) minus the mean of DI over the previous **min(40, available)**
  surveys (up to ten years), defined once at least **20** previous surveys exist (first d at the
  1979 Q2 survey). The previous surveys are the joined first-published series as the API stores it
  (old basis to 2003 Q4, new basis from 2004 Q1).
- **The exact analogue, stated.** W117 does **not** subtract a trailing mean: its dose is the
  level of the indicator z-scored within country over the fit's rows, with a country intercept,
  so the level is measured against the country's own mean over the whole 2006-2024 window. For
  one country the exact analogue is the DI level with a constant (shown cell 4). The brief asks
  for the dose minus its own trailing mean; that is the primary here, for three reasons: over 45
  years a full-window mean uses the future level (W117's 19-year window had the same look-ahead,
  but less of it); the joined series has a design break in 2004 and a level step at each sample
  revision, which a trailing mean absorbs gradually; and Japan's DI level drifts with its long
  stagnation. The ten-year window is about half of W117's 19-year mean window. The verdict is the
  primary's; shown cell 4 is reported beside it.
- **Timing:** survey q is known at the end of month K(q): its release month from 2004 (8:50 JST
  releases on day 1-3 of the month after the survey month for March, June, September; 13-16
  December for December; September 2010 inside September), the conservative rule's month before.
  Monthly row m carries x(m) = d(q*), q* the newest survey with K(q) <= m (held between releases).
  The outcome starts at m+1, so it never contains the release day.
- **Outcome** y_k(m) = (1/k) x sum of French Japan local value-weighted `Mkt` (%) over
  m+1 .. m+k; **primary k = 12**.
- **Controls (W117's five, where they exist for Japan in open cached data):**
  - dp = sum of (with-dividend Mkt - without-dividend Mkt) over m-11 .. m (trailing 12-month
    dividend yield, French's two files), as W117;
  - term = JGB 10-year par yield minus 1-year par yield at the end of m (the 9-year yield before
    the 10-year exists, i.e. before 1986-07); W117 used 10-year minus 3-month;
  - str = 1-year par yield at the end of m minus its mean over the ends of m-6 .. m-1 (the 1-year
    JGB stands in for W117's 3-month rate, which is not held openly for Japan over 1979-2025);
  - **inflation and industrial-production growth: dropped.** No open monthly Japanese CPI or
    production series covering 1979-2025 is in the cache: the Dallas Fed real-time production
    vintages end in the late 1990s, and the copies that exist are FRED/ALFRED-origin (P8, not
    used). Not fetched (brief: compute from the cache). Named under Limits.
- **Gate rows:** months m with x(m), all three controls and the full outcome present, dose
  months **1979-07 .. 2024-12** (m + 12 <= 2025-12). About 546 rows.
- **Fit:** OLS of y_12 on z x, z dp, z term, z str and a constant (each z over the fit's rows);
  **Newey-West t, 12 lags** (`gatepower.dk_fit` with one unit per month, which is Newey-West);
  b in % a month per 1 SD (x 2 printed for W114/W117's paper units).
- **Phase-surrogate null (single country; #284's analogue):** 1,000 phase surrogates of the
  quarterly dose series d(q) over the surveys behind the gate rows (`paneldksize1.shared_phase`
  with one market, `demeaned=False`, rank-remapped to d's own values), seed **8112** (W114's and
  W117's); each surrogate is held monthly by the same release calendar, z-scored on the gate rows
  and refitted exactly as the true dose.
- **Earlier-dose calendars:** x(m - s), s = 25, 27, ..., 103 months (40, W117's set), controls at
  m. W117 ran them on exactly the primary rows; here the dose starts only 1979-07, so a shift of
  103 months does not exist on the first rows. The calendars therefore run on **the primary rows
  where all 40 shifted doses exist (dose months from 1988-02)**, and the true dose is refitted on
  exactly those rows for the rank. Both the full-row t and the calendar-row t are printed.
- **Rule (b) (DECISIONS.md 2026-12-08), kill-only:** `gatenull6.regime_step_check` on the
  monthly gate rows (one outcome series, monthly, horizon 12, predicted sign -1,
  `sq_both` = conditions 1-4). In scope if its own checks hold (dose acf1 >= 0.9 on the gate rows,
  >= 24 rows each side of 2009-01); if out of scope the record says so and the gate stays on
  conditions 1-4.

## Pass (all; kill-only)

1. b < 0;
2. Newey-West t <= -2;
3. rank of the true t <= 2 of 41 among the earlier-dose calendars on the calendar rows (most
   negative = 1);
4. t below the phase-surrogate null's 5% quantile and |t| above its 95% |t| quantile;
5. rule (b) does not kill.

**TK1 pass:** "kill-only pass: high Japanese large-manufacturer business conditions, as first
published, were followed by lower 12-month returns in Japan, 1979-2025"; no pick (the smallest
attainable calendar p, 1/41, is far above the bar 0.10 / 141 = 0.00071). **TK1 fail (any
condition missed):** W117's claim does not replicate in Japan; no re-run on another horizon,
window, size class, industry, forecast DI, control set or dating rule.

## Shown cells (fixed here; never gating)

1. k = 1 (NW 2 lags), 6 (6), 24 (24) on the gate rows (k = 24: m + 24 <= 2025-12).
2. No controls.
3. Dividend yield the only control.
4. **W117's exact analogue:** the DI level (no trailing mean), z over the fit's rows, constant,
   three controls, rows from the first month with the level and all controls (about 1975-12)
   to 2024-12.
5. **The 2004 break, one cell on each side.** (a) Old basis: rows whose dose comes from surveys
   up to 2003 Q4 (dose months to 2004-03); (b) new basis: rows from the first new-basis release
   (2004-04) on. Each side twice: the primary trailing dose, and the level dose with its own
   constant (each side's level against its own mean, so the break's level step cannot enter).
6. Without dose months 1986-01 .. 1991-12 (bubble and bust).
7. Without 2008-01 .. 2009-12; without 2020-01 .. 2021-12.
8. Dollar returns (French's dollar block).
9. F2: the market's own past 12-month and 1-month local return added as controls.
10. W117's own years: rows 2006-01 .. 2024-12.
11. Diagnostics, printed in the dry run before any fit: rows, dose acf1 (monthly and quarterly),
    `gatepower.n_eff` of the quarterly dose, share of rows dated by the archive vs the
    conservative rule, and whether the trailing window crosses 2004 for each row (count).

## Effective N and power (before any number)

- One country, about 546 monthly rows, but the dose changes once a quarter and the outcome
  overlaps 12 months: about **45 non-overlapping years, so effective N about 45** (one country,
  N_eff 1 across markets). The dry run prints `gatepower.n_eff` of the quarterly dose.
- ideas-triage-2's power at N about 50 and the mechanism bar: 3% at IR 0.2, **11% at IR 0.3**,
  40% at IR 0.45. A pass at the kill-only level is easier than that (it needs t <= -2 and the
  null's 5% tail, not the bar), but no pick is possible. A fail is a weak negative.
- The NW t is likely oversized (W117: P(|t| >= 2) 0.37 under its joint null); the evidence is the
  surrogate percentile and the calendar rank, not the t.
- Guess: t between -3 and +1; P(pass) about 15%.

## Limits named in advance

- **Dating before 2004 is conservative**, one to three months later than the real releases. That
  makes the dose staler (less power), not earlier (no look-ahead).
- **Breaks.** The 2004 redesign (size classes from employees to capital; the Bank says there is no
  continuity) and level steps at each sample-revision March (2007, 2010, 2015, 2018, 2022, 2024,
  2026), because the API keeps the December values as first released. The trailing mean takes up
  to ten years to absorb a step; shown cell 5 splits at 2004. The revision steps are not sized
  here.
- Inflation and production growth are missing from the controls; the 1-year JGB stands in for the
  3-month rate; the 9-year yield for the 10-year before 1986-07.
- One market: no cross-country null, and one episode (1986-1991) can carry the slope.
- French's country files are rebuilt from time to time; the outcome is today's file.

## Counting

One gate (TK1, "W-new (lead assigns)"). **Mechanism: under W114's**, as W117 (survey business
confidence as a contrarian predictor of country returns): the same channel as W117, by the lead's
same-channel rule (ideas-triage-2, "Lead's call"). Note for the lead: W113 (US factory managers'
expectations) was counted under W36's mechanism (output gap, dead); this card argues W114's,
because TK1 is W117's design and claim on another survey, and the lead decides. +1 gate, no new
mechanism. One `note` row in `research/tries.md` for this pick and one for the gate. One design row
in `research/gate-null.md` with gate id "W-new (lead assigns)"; no count section.
