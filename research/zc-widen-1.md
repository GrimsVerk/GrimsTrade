# zc-widen-1: more keyless zero curves (JP bootstrapped 1974-, US TNC 1976-, US McCulloch-Kwon 1946-1991, Israel 2008-)

Lane `zc-widen-1` (WIDER, data), 2026-12-03 (UTC, from about 07:42). Next-steps follow-ups
"WIDER (affine-tp-1): more keyless zero curves (ECB AAA, Norges Bank, bootstrapped JGB) to widen
the cross-section" and "WIDER (wide-47): further keyless historical zero curves before 1990".
Branch `zc-widen-1` (from `main` b4d614f), PR into `main`. Research only: fake money, no keys,
no accounts, no change to the gym, the daily runner or the live strategies.

**Data only: no hypothesis was tested, no gate, no return test, no card.** The numbers below are
sanity checks of the curves (levels, changes, pricing). One `note` row in `research/tries.md`
(data lanes' precedent: data-long-3, data-wide-2); not a try, no count change.

Loader `research/lib/zcwiden1.py` (zc-curve-1's pattern: parsers and the bootstrap are pure
functions of file text or sheet rows; files under `<cache root>/zc-widen-1/<YYYY-MM-DD>/<src>/`,
picked by `snaps.latest_dated`; cache root from `local.toml` `[cache] root`, default
`~/data/grimstrade`). Offline tests `tests/test_zcwiden1.py` (11, tiny inline fixtures, no
network). Sanity tables: `uv run python -I research/lib/zcwiden1.py`.

**Downloads: 4.4 MB in all** (cache `zc-widen-1/2026-12-03/`, file list with SHA-256 prefixes
and sizes in its `SOURCES.txt`). robots.txt read before the first fetch to each host.

## Sources added

| Curve | Source (keyless) | Basis | Frequency | Span (month-end unless noted) | robots.txt / terms |
|---|---|---|---|---|---|
| JP zero, bootstrapped | MoF `jgbcme_all.csv` (zc-curve-1's cache, no new download) | zero, continuous (from semiannual par) | daily, read at month ends | 1y, 2y, 5y 1974-09 ..; 10y 1986-07 .. 2026-11 | mof.go.jp has no robots.txt (404); government open data, attribution |
| US Treasury TNC | U.S. Treasury, Office of Economic Policy, TNC yield curve, end-of-month spot rates (`home.treasury.gov/system/files/226/tnceom_<yy>_<yy>.xls[x]`, 11 files, 1.6 MB) | zero, printed bond-equivalent (semiannual); loader converts to continuous | month-end | 0.5-100y by 0.5, 1976-01 .. 2026-10 | `User-agent: * Allow: /`; U.S. government work (public domain) |
| US McCulloch-Kwon | McCulloch, J. H. and H.-C. Kwon (1993), "U.S. Term Structure Data, 1947-1991", Ohio State University Working Paper 93-6; data https://www.asc.ohio-state.edu/mcculloch.2/ts/mcckwon/ (`zeroyld1`, 1946-12 .. 1985-08, callable bonds used; `zeroyld2`, 1985-08 .. 1991-02, without), 0.27 MB | zero, continuous (as published) | month-end (last business day, afternoon) | 0-40y (56 points; 10y from 1946-12), 1946-12 .. 1991-02 | www.asc.ohio-state.edu: no robots.txt (404); the data page allows reproduction by any means provided the working paper is cited. Academic, not official |
| IL nominal zero | Bank of Israel SDMX API (`edge.boi.gov.il`, dataflow ZCM, series `ZC_TSB_ZND_<nn>Y_MA`), 2.6 MB (whole dataflow, incl. real curve and inflation expectations) | zero, compounding as published (not confirmed) | **monthly average** | 1, 2, 3, 4, 5, 7, 10, 15y, 2008-01 .. 2026-11 | edge.boi.gov.il has no robots.txt (404); www.boi.org.il sits behind a bot page (not touched); reuse terms not checked: check before reusing Israel numbers outside research |

**JP bootstrap.** MoF describes its series as "the semiannual compound interest rate on a constant
maturity basis", read off a yield curve through selected JGBs' yields to maturity (MoF Q&A page).
The bootstrap treats it as a par curve with semiannual coupons (zc-curve-1 already priced JP as
par bonds): par yields linearly interpolated at every half year (flat at the 1-year yield for 0.5y;
MoF quotes nothing shorter), discount factors stripped one half year at a time, zero yields
reported continuously compounded (`zccurve1.zero_return`'s convention) on `zccurve1.ZERO_GRID`
(2, 5, 10 years and each minus one month) plus 1 year. Before 1986-07 MoF quotes 1-9 years only,
so the 10-year zero starts 1986-07; the 2- and 5-year zeros go back to 1974-09 (a pre-1990 zero
curve for a third country next to GB 1970 and the US 1961).

**TNC.** The US already has the Fed's GSW curve; TNC is an independent fit (Treasury's spline on
coupon issues) sampled at month ends, from 1976. **McCulloch-Kwon** extends a US zero curve back
to 1946-12 (GSW from 1961); the loader splices at 1985-08 (file 2 from there; 1985-08 file 1 -
file 2: 2y +0.006, 5y -0.061, 10y -0.043 pp). In 1946-1985 the long end rests on callable bonds
treated as non-callable (the source's caveat).

## Sanity tables (cache of 2026-12-03, research window to 2025-09 where marked)

**JP bootstrapped zero.** Round trip: par rebuilt from the zeros at the quoted tenors matches the
interpolated par input to 2e-14 pp (an algebraic self-check of the strip, not a test of the data). Zero minus par (both continuous), mean by decade:

| decade | 2y | 5y | 10y | months |
|---|---:|---:|---:|---:|
| 1970s | -0.004 | -0.012 | - | 64 |
| 1980s | +0.002 | +0.013 | +0.108 | 120 |
| 1990s | +0.001 | +0.024 | +0.056 | 120 |
| 2000s | +0.000 | +0.005 | +0.032 | 120 |
| 2010s | +0.000 | +0.000 | +0.010 | 120 |
| 2020s | +0.000 | +0.003 | +0.016 | 83 |

| Overlap (month-end) | months | level corr | change corr | mean diff pp |
|---|---:|---:|---:|---:|
| JP zero 5y vs MoF par 5y (continuous) | 627 | 0.9999 | 0.9980 | +0.007 |
| JP zero 5y vs Riksbank JP 5y benchmark (zc-curve-1 cache; third-party, compounding unknown) | 477 | 0.9987 | 0.9745 | +0.023 |
| MoF par 5y (continuous) vs Riksbank JP 5y benchmark | 477 | 0.9989 | 0.9751 | +0.014 |

Pricing check (the zc-curve-1 artefact): the duration-neutral 10y-5y trade (`zccurve1.trade`,
cash at the bootstrapped 1-year zero for both, 1986-08 .. 2025-09, 470 months) priced on the
bootstrapped zeros (with roll-down) vs on MoF par yields (no roll-down): monthly corr 0.986, mean
**-0.33%/yr (zero) vs +0.14%/yr (par)**: the pricing basis moves the trade's mean by about 0.5
pp a year in JP, the same order as the zero/par mix that drove W70's sign.

**US TNC vs GSW** (month-end, 1976-01 .. 2025-09):

| Tenor | months | level corr | change corr | mean TNC - GSW pp (TNC continuous) | same, TNC as printed |
|---|---:|---:|---:|---:|---:|
| 2y | 597 | 1.0000 | 0.9982 | +0.006 | +0.099 |
| 5y | 597 | 0.9999 | 0.9959 | +0.003 | +0.105 |
| 10y | 597 | 0.9996 | 0.9894 | -0.056 | +0.055 |

The conversion from semiannual to continuous removes the 2y/5y level gap (+0.10 pp to below
0.01), which supports the bond-equivalent reading. But the duration-neutral 10y-5y zero trade
(cash at TNC's 0.5y for both, 1976-02 .. 2025-09, 596 months) correlates only **0.86** between
the two fits (mean -0.74%/yr TNC, -0.63%/yr GSW): curve trades are sensitive to the fitting
method even where levels agree to 0.9999.

**US McCulloch-Kwon** overlaps (month-end):

| vs | tenor | months | level corr | change corr | mean MK - other pp |
|---|---|---:|---:|---:|---:|
| GSW (1961-06 .. 1991-02) | 2y | 357 | 0.9989 | 0.9892 | +0.072 |
| GSW | 5y | 357 | 0.9992 | 0.9883 | +0.067 |
| GSW | 10y | 357 | 0.9989 | 0.9463 | +0.066 |
| TNC (1976-01 .. 1991-02) | 2y | 182 | 0.9996 | 0.9936 | +0.040 |
| TNC | 5y | 182 | 0.9992 | 0.9879 | +0.055 |
| TNC | 10y | 182 | 0.9974 | 0.9853 | +0.123 |

(The weaker 10y change corr against GSW partly reflects GSW itself: zc-curve-1's loader evaluates
the GSW Svensson parameters at 10 years in every month, but the Fed publishes `SVENY10` only from
1971-08; before that GSW's 10y is an extrapolation. Worth a check before any pre-1971 US use.)

**IL** (monthly averages; no other IL curve cached to compare): mean levels 2008-01 .. 2025-09
1y 1.64, 2y 1.84, 5y 2.52, 10y 3.37, 15y 3.86%. Monthly averages are not month-end yields
(zc-curve-1's SNB `rendoblim` lesson), so IL serves levels and slopes, not monthly returns.

## Not added (blocked or unsuitable)

- **ECB euro-area AAA curve** (`data-api.ecb.europa.eu`, Svensson parameters daily from
  2004-09): the host's robots.txt (redirected to the data portal's) disallows `ClaudeBot`,
  `Claude-Web` and `anthropic-ai` site-wide under a heading "Anthropic (Claude)", and
  `ChatGPT-User`. The lane fetched the parameter and spot files (7.9 MB) before reading the AI
  section of that robots.txt, then **deleted them unused**; no number from them is in this repo.
  A manual download by a person is the way if the curve is wanted.
- **Norges Bank full zero-coupon set** (API `GOVT_ZEROCOUPON`, 6M-10Y, 2015-): robots.txt of
  `data.norges-bank.no` now lists `Claude-User`, `ClaudeBot`, `anthropic-ai` and `Claude-Web` as
  `Disallow: /` (besides `User-agent: * Allow: /` with `ai-train=no`). Fetched (1.5 MB) before
  that was read, **deleted unused**. **For the reviewer:** zc-curve-1 (#303) cached Norges Bank
  files on 2026-12-02 with a Claude agent and recorded the host as "allows all"; whether the
  Claude lines were there then is not known here. The lead may want to decide whether those
  cached NO files stay in use.
- **Danmarks Nationalbank** (Statistics Denmark API, keyless, no robots.txt): table DNRENTM has
  central-government bullet-bond yields 2/5/10y, 1987-01 .. 2012-11 (par benchmark yields, no
  zero curve); not cached. Could join the par panel (JP, SE, DE, NO) if a par gate needs a fifth
  country.
- Bootstrapping SE, DE or NO par yields: their sources quote 2/5/10 years (NO 3/5/10) only, too
  sparse to strip a curve.
- RBA (Australia): robots.txt answered 403 to this lane's request; wide-47 had already found F17
  zero curves only from 2017. Bundesbank: bot challenge (zc-curve-1). Bank of Israel's main site:
  bot page (the separate SDMX API used above has no challenge).

## What this widens (zero curves, month-end, for returns)

| Country | zero source | 2y/5y from | 10y from |
|---|---|---|---|
| US | McCulloch-Kwon, then GSW (and TNC from 1976) | 1946-12 | 1946-12 |
| GB | BoE GLC (zc-curve-1) | 1970 | 1970 |
| JP | MoF bootstrapped (this lane) | 1974-09 | 1986-07 |
| CA | BoC (zc-curve-1) | 1986-01 | 1986-01 |
| CH | SNB Svensson (zc-curve-1) | 1988-01 | 1988-01 |

So the uniformly-zero-priced panel of affine-tp-1 and wide-47 grows from four to **five**
countries (JP from 1986-07 for 10y legs), and a pre-1986 zero panel for 2y-5y trades now has
three countries (US, GB, JP from 1974-09). Israel adds a sixth zero curve for levels and slopes
only (monthly averages, 2008-).

## Caveats

- MoF's yields are constant-maturity yields to maturity of selected coupon JGBs, not true par
  yields; the bootstrap inherits the coupon effect. Linear interpolation of par yields between
  quoted tenors (10y-15y-20y gaps) shapes the long end; the 2/5/10-year grid points rest on
  annual quotes and are not affected by the 10y+ gaps.
- JP 0.5-year point is flat at the 1-year yield (no MoF quote below 1 year): it enters the
  stripping of every longer maturity (on a flat 5% curve a 50 bp error at 0.5y moves the 1y zero
  by 0.6 bp, the 2y by 0.3 bp, the 5y by 0.1 bp).
- TNC's bond-equivalent basis is taken from Treasury's TNC documentation and the GSW overlap
  (above), not from a re-read of the methodology paper in this lane.
- IL's compounding convention and reuse terms were not confirmed.
- McCulloch-Kwon is an academic dataset (cited working paper), not an official one; its tax
  adjustment and callable-bond treatment before 1985-08 differ from GSW and TNC.
