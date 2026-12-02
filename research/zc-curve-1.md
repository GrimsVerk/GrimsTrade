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
series are rounded to 0.1 pp in 1987-1989 (partly 1990). BoE and BoC yields are treated as
continuously compounded (their conventions were not checked; the effect on a duration-neutral
monthly return is a few basis points a year and mostly a level that country dummies absorb).

## Step 2: gate W70 (card first)

See `cards/zc-curve-1.md` (pushed before any number) and the result section below once run.
