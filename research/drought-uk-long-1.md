# drought-uk-long-1 (step 1; STOP): on the untouched leg 1767-1961 the re-test guard fails, 38.5% at pooled IR 0.30 (slow-noise cell, direct-Sharpe reading) against 70% needed; 80% on independent noise; no outcome read, no gate

Lane `drought-uk-long-1` (DEEPER, lead 4), 2026-12-15 (UTC). Branch `drought-uk-long-1` from
`main` 871268db, PR #604. Card [`cards/drought-uk-long-1.md`](cards/drought-uk-long-1.md), pushed
8e5a57ec (15:50:32 UTC) before the rainfall file was fetched and before any number. **Step 1 only:
no consol return, no short rate and no statistic involving the outcome was read or computed; the
Bank of England workbook was not opened.** No gate ran; no gate id was reserved. Counts unchanged
(150 mechanisms, 30 tested, 132 gates, ten kill-only passes; bar 0.10 / 150 = 0.000667, z 3.209).
Code `research/lib/droughtuklong1.py` (run under `p8audit.py`; reuses
`shortrateuklong1.guard_power` and `powercalib1.design_power`); tests
`tests/test_droughtuklong1.py` (6, offline, synthetic); numbers
[`results/drought-uk-long-1-step1.md`](results/drought-uk-long-1-step1.md) / `.json`. 3 worker
processes, under a minute of wall time. Source: `longdata-hunt-1` (#596) rank 1.

## In plain words

- **The idea:** weather that ruins the English harvest raises food prices and (in the gold-standard
  era) drains bullion and raises short rates, so consols should earn less over bills in the
  quarter after it. A re-test of `drought-inflation` (W32, dead after R32), moved from US drought
  and TLT to English rainfall and consols.
- **The sign is wet, not dry.** English agrarian history names excess summer rain, not drought,
  as the main threat to the wheat harvest (Martinez-Gonzalez 2015, citing Jones 1965 and Bowden
  1967, and his own 1645-1740 wheat regressions; Solomou and Wu 1999 for Britain 1850-1913: "The
  worst combination of weather effects on production was high rainfall and low temperatures").
  So the card fixed the dose as standardised 6-month rainfall, wet positive, predicted slope
  negative. That flips W32's literal sign; whether this is still W32's mechanism is the lead's
  counting call (the card treats it as W32's channel). A long shot either way.
- **The dose is fine; the power is not.** 2,336 monthly rows (outcome months 1767-05 .. 1961-12,
  194.7 years), no month missing. At a pooled IR of 0.30 (paper size) the design has **80%** power
  when the outcome's noise is independent from month to month (Gaussian or fat-tailed, both
  readings), but **38.5%** when a fifth of the noise variance is slow and the IR is read as the
  direct annualised Sharpe of the implied position. The card fixed the guard as the lowest over
  its three noise cells and both readings, so **the guard fails: 38.5% < 70%. STOP at step 1.**
- Same pattern as `short-rate-uk-long-1` (#586: 80.5% vs 40.4%): the quarterly-averaged dose is
  persistent (acf1 0.94), so with slow noise the implied position's monthly returns are
  autocorrelated, and the sqrt(12)-annualised Sharpe overstates what the t can see. The open
  follow-up on that annualisation (#586) would decide whether any long monthly design with a
  persistent dose can pass; this lane does not change the card's rule after the fact.
- The analytic figure on this leg is 0.80 at the simulated critical value (#596 said 0.79 at
  c 3.40); the earlier best (W32 0.6%, R32 0.5%, `power-floor-1`) never binds.

## Data and terms (read 2026-12-15)

- **Dose:** Met Office HadUKP, England and Wales precipitation (HadEWP), monthly totals,
  1766-01 .. 2026-11 on file (3,131 months; the 2026 row's later months are missing, marked
  -99.9). One named file from the download page's own link,
  `https://www.metoffice.gov.uk/hadobs/hadukp/data/monthly/HadEWP_monthly_totals.txt`, fetched
  once (26,195 bytes, sha256 `b2dbd444...b2f158`), saved with a manifest under
  `<cache_root>/drought-uk-long-1/hadukp/` (with copies of the robots file and the two pages
  below). **Not committed.** Four requests to the host in all (robots, terms page, download page,
  the file), a few seconds apart.
- **robots.txt** of `www.metoffice.gov.uk` (a real robots file, 21 lines, sha256
  `5ce28ffa...d7e4d3`): `User-agent: *` disallows `/alive/`, `/brand/`, `/conference/`, `/images/`,
  `/lib/`, `/public/data/`, `/public/weather/lib/` and a few others, **not `/hadobs/`**; no AI
  agent is named (`proximic` alone is barred from all). Unchanged in substance from #596's
  reading. The older `hadleyserver` host (data paths disallowed) was not touched.
- **Terms** (`/hadobs/hadukp/terms_and_conditions.html`, "Last updated: 11/1/2022", sha256
  `16d0e66e...218e3b`), current and as #596 quoted: "HadUKP data are freely available for use under
  Open Government License. However, please acknowledge the source if the data are used in any
  report or product." Citation asked: **Alexander, L.V. and Jones, P.D. (2001) Updated
  precipitation series for the U.K. and discussion of recent extremes. Atmospheric Science
  Letters doi:10.1006/asle.2001.0025; source www.metoffice.gov.uk/hadobs.** Open (OGL); this
  record cites it as asked; no value of the series is published here (only our statistics).
- The download page: "EWP monthly values start in 1766"; "the last 6 months' values are subject to
  change as a result of quality control" (irrelevant before 1962). The file's header cites Wigley
  and Jones (1987), Gregory et al. (1991), Jones and Conway (1997) and Alexander and Jones (2001).
- **Outcome (not opened):** consols and the short rate from the Bank of England's "A millennium of
  macroeconomic data" v3.1 (free to download; the Bank's website terms allow personal or internal
  non-commercial use; reuse or republication needs permission; open in our sense, not OGL). The
  coverage mask (every month present 1767-1961) is taken from `xtsmom-uk-long-1`'s recorded splice
  table, not from the file.

## The untouched leg (re-checked)

1767-1961: W32 (US, 2002-2025) and R32 (US, 1962-2002) years are cut by the lead's ruling
(2026-12-15) although neither used UK data. No gate in `gate-null.md` used English rainfall or
UK consols with a weather dose (weather-1 / weather-2: US degree days and forecasts on UNG; W29
global temperature on SPY; W19 ENSO on DBC). Searches (2026-12-15) found harvest-weather studies
on English yields and prices and the 1847 harvest-crisis narrative (Dornbusch and Frenkel, NBER WP
1039), but no study lining rainfall up with consol returns or yields in any span `[search]`.

## The dose (properties only)

D(m) = standardised 6-month rainfall total (calendar-month climatology over dose months
1767-01 .. 1961-10), wet positive; Dq(t) = mean of D(t-4), D(t-3), D(t-2) (the next quarter after
the skip month, in its non-overlapping monthly form).

| Window | Dose months | acf1 | acf3 | acf6 | acf12 | Rows (Dq) | acf1 Dq | acf3 Dq | acf12 Dq |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **6-month (card)** | 2,338 | 0.841 | 0.515 | 0.014 | -0.010 | 2,336 | 0.937 | 0.599 | -0.015 |
| 3-month (shown) | 2,338 | 0.683 | 0.036 | -0.001 | 0.000 | 2,336 | 0.850 | 0.242 | -0.000 |
| 12-month (shown) | 2,338 | 0.924 | 0.763 | 0.504 | -0.046 | 2,336 | 0.972 | 0.818 | -0.013 |

By era (6-month dose, against the 1767-1961 climatology): to 1815 mean -0.09, SD 1.02; 1816-1846
+0.03, 0.86; 1847-1913 -0.03, 1.00; 1914-1961 +0.11, 1.04; acf1 0.81-0.85 in every era. The
early gauge network (before 1873) shows no drop in the dose's spread.

## Power (synthetic outcomes; `powercalib1.design_power` on the true dose grid)

Pooled per-year IR (R1); reading (i) mean t / sqrt(years), reading (ii) the direct annualised
Sharpe of the implied position; power at the design's own null critical value (100,000 null draws
for the guard cells, 20,000 for the shown cells); 2,000 draws per power cell. Power in %.

| Design | Cell | Years | Own crit | IR 0.15 (i) / (ii) | **IR 0.30 (i)** | **IR 0.30 (ii)** | IR 0.50 (i) / (ii) | analytic 0.30 |
|---|---|---:|---:|---|---:|---:|---|---:|
| **untouched 1767-1961 (guard)** | Gaussian | 194.7 | 3.318 | 11.7 / 11.9 | 80.2 | 80.6 | 100.0 / 100.0 | 80.7 |
| untouched (guard) | t(4) | 194.7 | 3.316 | 12.1 / 13.7 | 79.8 | 83.7 | 100.0 / 100.0 | 80.8 |
| untouched (guard) | **slow20** | 194.7 | 3.398 | 11.5 / 4.0 | 77.2 | **38.5** | 100.0 / 94.2 | 78.5 |
| untouched, 3-month dose (shown) | Gaussian | 194.7 | 3.212 | 14.0 / 14.8 | 82.7 | 84.6 | 100.0 / 100.0 | 83.5 |
| untouched, 12-month dose (shown) | Gaussian | 194.7 | 3.187 | 14.1 / 14.1 | 82.4 | 82.3 | 100.0 / 100.0 | 84.1 |
| outcome months to 1846-06 (shown) | Gaussian | 79.2 | 3.523 | 2.1 / 2.2 | 19.5 | 23.1 | 80.8 / 84.5 | 19.7 |
| whole span 1767-2015 (shown; includes W32 / R32 years) | Gaussian | 248.2 | 3.222 | 20.2 / 20.9 | 93.6 | 94.2 | 100.0 / 100.0 | 93.4 |

The shown cells never decide: the 3- and 12-month doses were not run in the slow cell, and the
whole span includes years the lead's ruling counts as seen.

## Step-1 stop rule (card)

- Guard figure (lowest at pooled IR 0.30 over the three cells and both readings, untouched leg,
  own critical value): **38.5%** (slow20, direct-Sharpe reading).
- Needs at least 70% and at least twice the earlier best (W32 0.6%, R32 0.5%: 1.2%).
- **Verdict: STOP at step 1.** No outcome read, no gate, no gate id needed; counts unchanged.
  On the independent-noise cells alone the figure would be 79.8%; using them now would be a post
  hoc change of the guard cell, as #586 said for its own design.

## Limits

- The coverage mask assumes the outcome exists in every month 1767-1961 (#585's splice table);
  the as-known volatility scaling of the outcome is not modelled (synthetic outcomes are already
  unit-scale).
- The sign rests on English agrarian history `[read: Martinez-Gonzalez 2015 pp. 3, 13; Solomou and
  Wu 1999 WP p. 6]` and Brunt's papers `[search: signs by season not read]`.
- Like #586, the slow20 cell is a stress cell; how slow real monthly consol noise is was not
  measured (that would read the outcome).

## Follow-ups

- DEEPER (lead's call, shared with #586): a ruling on reading (ii)'s sqrt(12) annualisation when
  the implied position's returns are autocorrelated. Under the present rule, long monthly designs
  with a persistent dose fail in the slow cell at about 195-200 years (#586 40.4%, here 38.5%).
- No step 2 is proposed from this lane. A design with a less persistent dose (an annual harvest
  event: one summer-rain value a year, outcome the following quarter) would need its own card and
  would have fewer informative periods; not pursued here.
