# zc-curve-1: keyless government yield curves for W66's panel, and gate W70 (curve trade)

Lane `zc-curve-1` (WIDER), 2026-12-02 (UTC, from about 22:40). Next-steps 16(h), from wide-40
(#294): Wright's (2011) term-premium claim needs a duration-neutral trade on a curve with mid
maturities, which the 7-country 10y + 3m cache lacks. Step 1: find and cache keyless curves.
Step 2 (only if at least 5 countries are covered from about 1995): a carded gate. Branch
`zc-curve-1` (from `main` 0a314d0), PR into `main`. Research only: fake money, no keys, no
accounts, no change to the gym, the daily runner or the live strategies.

## Step 1: data (done)

Downloaded 2026-12-02 into `~/data/grimstrade/zc-curve-1/2026-12-02/<cc>/` (local cache, not in
git; **48 MB in all**, file list with SHA-256 prefixes and sizes in the cache's `SOURCES.txt`).
robots.txt read before the first fetch to each host. Loader `research/lib/zccurve1.py`
(parsers are pure functions of file text, tested offline on tiny fixtures in
`tests/test_zccurve1.py`); it reads the cache root from `local.toml` `[cache] root` (default
`~/data/grimstrade`, no new config).

| Country | Source (keyless) | Kind | robots.txt / terms |
|---|---|---|---|
| US | Federal Reserve, Guerkaynak-Sack-Wright curve `feds200628.csv` (daily Svensson parameters) | zero, cont. comp. | no robots.txt (404); staff research product, public |
| GB | Bank of England GLC nominal month-end curves `glcnominalmonthedata.zip` (3 .xlsx; spot 0.5-25y, short end by month) | zero | allowed (only the IADB database paths are disallowed; not used) |
| CH | SNB data portal API, cube `rendopar` (daily Svensson parameters of the Confederation spot curve) | zero, cont. comp. | allowed |
| CA | Bank of Canada zero-coupon curves (`/stats/results/csv`, all dates; 0.25-30y by 0.25) | zero | allowed |
| JP | Ministry of Finance JGB yields `jgbcme_all.csv` (daily par yields 1-40y) | par | no robots.txt (404); government open data with attribution |
| SE | Riksbank SWEA API (no key): SEGVB2YC / 5YC / 10YC, SETB1MBENCHC, SETB3MBENCH | par (benchmarks) | api.riksbank.se has no robots.txt; www.riksbank.se's `*.xls` were not touched; calls paced 15-20 s (one 429, retried) |
| DE | Riksbank SWEA API foreign benchmarks DEGVB5Y, DEGVB10Y | par (benchmarks) | as SE |
| NO | Norges Bank: synthetic par yields 3/5/10y and T-bills (`.xlsx`, 1985-2021-06, discontinued), generic yields (API `GOVT_GENERIC_RATES`, 2019-), zero-coupon yields (API `GOVT_ZEROCOUPON`, 2015-) | par (zero 2015-) | data.norges-bank.no allows all (`ai-train=no`, not relevant); www crawl-delay 5 s kept |

Not used: **Bundesbank** (both `api.statistiken.bundesbank.de` and `www.bundesbank.de` answer
every script request with a bot challenge, `/.enodia/challenge`; not bypassed, so Germany has no
2-year rate and uses the Riksbank's 5y/10y benchmark series); **Statistics Canada** (bot check);
**BoJ** time-series search (form-based; MoF covers JP). The SNB's monthly cube `rendoblim` is
the month-end curve in annual compounding (it equals exp(y) - 1 of the month-end Svensson yield
to 0.01 pp at 1988-01, 1999-06, 2010-03, 2022-12), so the loader uses the daily parameters
(continuous compounding). The GSW parameters reproduce `SVENY10` to 4 decimals. Norway's
synthetic and generic 5y/10y overlap 2019-01 .. 2021-06 with mean difference 0.001 pp (max
0.05); the loader splices at 2019-01.

**Coverage (month-end, from 1985; `uv run python -I research/lib/zccurve1.py`):**

| Country | kind | 2y | 5y | 10y | short end in the source |
|---|---|---|---|---|---|
| CA | zero | 1986-01 .. 2026-11 | 1986-01 .. 2026-11 | 1986-01 .. 2026-11 | 3m 1986-01 .. 2026-11 |
| CH | zero | 1988-01 .. 2025-07 | 1988-01 .. 2025-07 | 1988-01 .. 2025-07 | none (W66 cached 3m) |
| DE | par | - | 1987-02 .. 2026-12 | 1987-02 .. 2026-12 | none (W66 cached 3m) |
| GB | zero | 1985-01 .. 2026-11 | 1985-01 .. 2026-11 | 1985-01 .. 2026-11 | BoE short end: 1m 1997-03 .. 2012-12; 3m 1985-04 .. 2024-10 (210 gaps) |
| JP | par | 1985-01 .. 2026-11 | 1985-01 .. 2026-11 | 1986-07 .. 2026-11 | none (W66 cached 3m) |
| NO | par | 2015-01 .. (zero) | 1985-03 .. 2026-12 (2 gaps, 1986-11/12) | 1985-01 .. 2026-12 (same) | 3m 2003-01 .. |
| SE | par | 1987-01 .. 2026-12 | 1985-01 .. 2026-12 | 1987-01 .. 2026-12 | 1m and 3m 1985-01 .. |
| US | zero | 1985-01 .. 2026-11 | 1985-01 .. 2026-11 | 1985-01 .. 2026-11 | none (GSW not fitted below 1y; W66 cached 3m) |

(2026-12 is a partial month, data to 2026-12-01; the research window ends 2025-09.)

**Verdict of step 1:** 5-year and 10-year yields at month ends for **all seven W66 countries
and the US from 1988 or earlier**; a 2-year rate for six of them (not DE; NO only from 2015).
A 1-month or 3-month rate comes from the curve source for CA, GB, SE and NO (2003-); for
uniformity the gate uses W66's cached 3-month rate for every country (the same short rate W66
used). Coverage clears the brief's bar (>= 5 countries from about 1995), so step 2 runs.

Caveats: SE, DE, JP and NO are par/benchmark yields, not zero curves (returns by the par-bond
rebuild, no roll-down; zero curves get roll-down from the (n - 1/12) point). DE's Riksbank
series are rounded to 0.1 pp in 1987-1989 (partly 1990). BoE yields are continuously
compounded (BoE yield-curve page, checked at review); BoC yields are treated as continuously
compounded (convention not confirmed; the effect on a duration-neutral monthly return is a few
basis points a year).

## Step 2: gate W70 `inflation-uncertainty-curve` (fails, wrong sign)

- Card [`cards/zc-curve-1.md`](cards/zc-curve-1.md), pushed before any number (2e303ba,
  23:00:08 UTC; a time-stamp typo fixed before any number, next commit).
- Code `research/lib/zccurve1gate.py` and a test pushed before the run (26e99ab); one dry run
  (counts, acf, data checks), then the one real run, no code change after it.
- Output [`results/inflation-uncertainty-curve.md`](results/inflation-uncertainty-curve.md).

**Dry run.** 2,471 gate rows 1991-01 .. 2024-07 (W66: 2,461); per country CA, GB, JP, SE 403,
CH 401, DE 267, NO 191 (the dose's stale rule and W66's spans limit DE and NO, as in W66).
Pooled within-country lag-1 acf of D 0.966: **IAAFT gates** (acf rule). D SD 0.077. The trade
outcome y has SD 2.30% against W66's 3.86% and correlates **-0.15** with W66's y on 2,460
common rows: a different outcome, not W66 again. Data check: monthly local unhedged 10-year
excess from the curve vs W66's OECD rebuild correlates 0.62-0.76 (month-end vs monthly-average
yields; CH 0.996, whose OECD series behaves like a month-end yield), as expected.

**Result.** **W70: b -2.53% over twelve months per unit of D (-0.19% per SD of 0.077), DK t
-2.49, 2,471 rows; rank of t 41 of 41 earlier-dose calendars and 40 of 41 IAAFT surrogates
(gating): FAIL (wrong sign).** Shared-phase S null (1,000 draws, seed 7072): true t at the
**1.5th percentile**, P(|t| >= 2) 5.3%, 95% |t| 2.03 (near nominal). Shifted null SD 0.73,
median -0.51; IAAFT SD 1.14, median +0.17.

| Cell (% over twelve months per unit of D) | b | t | rows |
|---|---:|---:|---:|
| **Gate** (5y-10y, relative, controls, dummies) | -2.53 | **-2.49** | 2471 |
| No controls | -1.80 | -1.74 | 2471 |
| Level dose u(m), demeaned | -0.59 | -0.68 | 2471 |
| Rows 1991-01 .. 2007-12 | -0.03 | -0.01 | 1192 |
| Rows 2008-01 .. 2024-07 | -2.13 | -1.90 | 1279 |
| Without rows 2020-01 .. 2023-12 | -2.66 | -1.73 | 2135 |
| + 12-month CPI inflation, demeaned | -2.34 | -2.02 | 2471 |
| Absolute (local trade, x not demeaned, dummies) | +0.65 | +0.41 | 2471 |
| With the US (8 countries) | -1.54 | -1.11 | 2874 |
| 2y-10y trade, CA CH GB JP SE | -5.79 | -2.40 | 2013 |
| Fama-MacBeth (NW 12, n = months) | -0.58 | -0.28 | 403 |

Per country (local trade, own-detrended dose, NW 18): CA t -0.07, **CH -2.11**, DE -1.52,
GB +1.02, **JP +2.03**, NO -0.08, SE +1.14: three of seven positive; the pooled negative
leans on CH and DE. Panel diagnostic: dropping Japan 1990-98 t -2.60; near shifts (k 25-33,
rho_k +0.48 to +0.35) have t_k +0.8 to +1.1, far shifts (k 65-103, rho_k near 0) -0.5 to -1.5.

**Reading.** Wright's long-horizon channel predicted b > 0 (the forward premium rising more
than duration where inflation uncertainty is high). The trade went the other way: where
uncertainty was relatively high, the duration-neutral 10y-vs-5y position (and the 2y-10y one)
did **worse** relative to the other countries. The gate is kill-only and one-sided, so this is a
plain FAIL; the negative is not a finding. It is a two-sided post hoc observation at the S
null's 1.5th percentile (beyond its 95% |t| of 2.03), but it vanishes in 1991-2007 (t -0.01),
in the absolute version (+0.41) and in Fama-MacBeth (-0.28), and is carried by CH and DE among
seven series; no replication sample exists. **It comes largely from mixing zero (roll-down)
and par (no roll-down) pricing** (reviewer's post hoc check, reproduced with the lane's code, not
gating): priced uniformly, or within each pricing group, the slope is near zero or positive:

| Reviewer's post hoc check (pricing of the legs; same rows, dose, fit) | b | t | rows |
|---|---:|---:|---:|
| Base (gate: zero curves with roll-down, par curves without) | -2.53 | -2.49 | 2471 |
| Zero-curve countries without roll-down (priced as the par countries' legs) | -0.91 | -0.90 | 2471 |
| All seven priced as par bonds | -0.20 | -0.24 | 2471 |
| Zero-curve countries only (CA, CH, GB), relative among them | +1.20 | +0.38 | 1203 |
| Par countries only (DE, JP, NO, SE), relative among them | +1.86 | +0.71 | 1264 |

Do not trade it or reopen it as a "flattener" signal without a fresh sample. The verdict stays
FAIL: the mixed construction was carded before any number.

**#284's extra kill condition (correction).** The card says #284 (panel-dk-size-1) was not
merged; it was merged at 22:54:09 UTC, six minutes before the card was pushed (23:00:08 UTC):
the lane checked `docs/DECISIONS.md` on its own branch base (0a314d0) at about 22:47 and did not
re-fetch. The rule therefore applies to W70 (card committed after the merge): the true |t| must
also exceed the S null's 95% |t| **on the predicted side**. W70's S null is `wide39.shared_phase`
(the same construction as `paneldksize1.shared_phase`, seed 7072, 1,000 draws): 95% |t| 2.03;
the true t -2.49 is on the wrong side, so the extra condition fails as well. The verdict is the
same (FAIL); the condition is kill-only and could not have added a pass.

Counted under **W24's mechanism** (no new mechanism; one more gate): **127 mechanisms, 29
tested by a strategy, none passed; 68 gates, on `main` after W71 (#304).** Downloads 48 MB.

## Guess against result

The card guessed t in -1.5..+1.5, middle ranks, shared-phase 95% |t| 2.0-2.6, pass 2%:
**t wrong** (-2.49, the lowest rank), 95% |t| right (2.03), no pass right.

## Caveats

- The trade isolates fp(10) - 2 fp(5), not the term-premium level: a dose that raises the price
  of level risk only would leave b at zero (card). The negative sign says the long end did
  worse per unit of duration than the 5-year where uncertainty was high; it does not test an
  affine-model TP level (still not estimated; the curves now allow it).
- SE, DE, JP, NO trades use par/benchmark yields and the par rebuild (no roll-down); CA, CH, GB
  use zero curves with roll-down. "Country dummies absorb level differences" (the card's and
  step 1's wording) understates it: roll-down varies over time with the curve's slope, in 3 of
  the 7 countries only, and the reviewer's post hoc check (table above, repeated here) shows the
  gate's negative is largely this mix:

| Reviewer's post hoc check (pricing of the legs; same rows, dose, fit) | b | t | rows |
|---|---:|---:|---:|
| Base (gate: zero curves with roll-down, par curves without) | -2.53 | -2.49 | 2471 |
| Zero-curve countries without roll-down (priced as the par countries' legs) | -0.91 | -0.90 | 2471 |
| All seven priced as par bonds | -0.20 | -0.24 | 2471 |
| Zero-curve countries only (CA, CH, GB), relative among them | +1.20 | +0.38 | 1203 |
| Par countries only (DE, JP, NO, SE), relative among them | +1.86 | +0.71 | 1264 |

- Riksbank benchmark series (SE, DE) follow a benchmark bond that is switched from time to time;
  a switch moves the quoted yield (maturity and issue change) and shows up as a one-month return
  jump in the par rebuild (not checked per switch).
- DE's series come from the Riksbank's SWEA API, whose metadata names Refinitiv as the source:
  the reuse terms for these third-party series were not checked (SE's own series are Riksbank
  data).
- Short rate: W66's cached 3-month rate for all (cash leg h - 1 = 1 unit for zeros), so the
  1m-3m term spread enters each trade once.
- DE's 1987-1990 benchmark yields are rounded to 0.1 pp (controls of early rows only).
- Everything else inherits W66's dose caveats (BIS CPI vintage, DE and JP rebasing, rounding).
