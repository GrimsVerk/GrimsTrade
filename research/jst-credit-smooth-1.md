# jst-credit-smooth-1: JST credit to GDP is not benchmark-interpolated; of ten post-1950 smoothing flags, six are real persistence by the card's rule (two only on BIS VR(6)), three JST-specific, one disagree

Lane `jst-credit-smooth-1` (DEEPER, data quality), 2026-12-02 (UTC). Branch
`jst-credit-smooth-1`, PR #287. Descriptive: no rule run, no gate id, no verdict changes.
Cached keyless data only (new downloads: 0 bytes). Card:
[`cards/jst-credit-smooth-1.md`](cards/jst-credit-smooth-1.md) (b173c39, 21:44 UTC, before any
number; the card's header says "~21:55", the push was 21:44:52, the header is wrong and left as
written); code `lib/jstcreditsmooth1.py` and nine offline tests `tests/test_jstcreditsmooth1.py`
(f9bd94f, before the first run); tables
[`results/jst-credit-smooth.md`](results/jst-credit-smooth.md). JST R6 is CC BY-NC-SA 4.0:
statistics only.

Question (wide-38, PR #286): `smoothscreen1` flags 8 of 12 JST credit-to-GDP series
(ln(tloans/gdp)) as `smoothed` after 1950 (CAN, DEU, DNK, FIN, GBR, ITA, SWE, USA; ten
country-periods). Real persistence, or interpolation in the JST sources?

## The answer on one screen

**No JST credit series is interpolated between benchmark years in the sense the card fixed.**
At the card's tolerance (second difference within 0.1% of the level, the log, or the ratio, in
runs of at least two years), the 12 W65 countries have **at most 2 interpolated years in any
country-period** (CAN 2004-2005 in logs, CHE 1964-1965 and ITA 1967-1968 in the ratio, NOR
2018-2019 in levels; at most 6% of a period, the card's line is 25%). JST GDP has one 2-year stretch (GBR, 1% of its years), none elsewhere.
BIS credit to GDP over the same years gives 0% everywhere. thh and tbus (17 countries) have five
short stretches in total (thh GBR 1959-1962, BEL 1965-1966, SWE 1872-1873; tbus DEU 1983-1984,
JPN 1974-1975).

**Labels of the ten flagged post-1950 country-periods (card rules, first match wins):**

| Label | Country-periods | Evidence (matched years, annual Q4) |
|---|---|---|
| real persistence | GBR, ITA, USA 1985-2017; ITA 1950-1984; and, only on BIS VR(6) >= 2 (BIS acf1 +0.28, +0.03): DNK 1985-2017 (on 1995-2017), USA 1950-1984 | BIS also `smoothed`; change corr +0.68 to +0.97. acf1 of the log change JST / BIS: USA +0.76 / +0.75, GBR +0.69 / +0.59, ITA +0.40 / +0.41 (1985-2017) |
| JST-specific smoothing | CAN, FIN, SWE 1985-2017 | BIS Q4 `raw` on the same years (acf1 +0.13, +0.26, +0.48 against JST +0.41, +0.61, +0.60); change corr +0.78, +0.46, +0.76. CAN also has 2 interpolated years (partly interpolated) |
| both persistent, series disagree | DEU 1985-2017 | both flagged only by VR(6) >= 2 (long swings; acf1 +0.09 / +0.16), change corr +0.45 |

So the screen's post-1950 flags are **not interpolation**. Six of ten are persistence that the
BIS annual Q4 series shows too by the card's rule (two of them only on BIS VR(6), see below) (the long post-1985 credit booms). Three (CAN, FIN, SWE
1985-2017) are more persistent in JST than in the BIS year-end series. These countries' JST
series correlate with BIS at +0.46 to +0.78, so they track the same credit stock, but with
smoother annual changes. Two edge cases pass "real persistence" only on a VR(6) flag of BIS:
DNK (JST acf1 +0.67 against BIS Q4 +0.28 over 1995-2017) and USA 1950-1984 (+0.34 against
+0.03). On lag-1 persistence alone they look more like the JST-specific group.

**Pre-1950 flags** (AUS 1881-1913 and 1914-1949, CHE 1914-1949, DEU 1914-1949, DNK 1881-1913,
ITA 1881-1913, USA 1914-1949) are `undetermined` by the card (no BIS; no interpolated year at
0.1%).

**Consequence for the JST credit gates.** By the card's cells (each country's own values), none
rests on interpolated stretches. **But the card's cells do not match the gates' doses** (post
hoc, from the review of #287, results section 6b): W65's dose r(t) reads all 12 countries'
L(t-30..t), so **49 of 66 dose years (74%) read an interpolated tloans year** (CHE 1964-65,
ITA 1967-68, CAN 2004-05) and **61 of 66 (92%) with W65's own bridged gap years**, at or above
the card's 25% line. R53/R54's doses are demeaned across countries, so each cell reads every
country's x at s and s-3: **R53 118 of 415 cells (28%; via GBR 1959-62 and BEL 1965-66)**,
**R54 24 of 364 (7%; via JPN 1974-75; DEU 1983-84 lies after R54's signal years)**. Caveat
for all three: a touched value enters with weight about 1/N (1/12 in W65's r(t)), and each
stretch is 2 years, so a touch is a small part of the dose; nothing here says the touches moved
any result. Card cells as carded:

| Gate | Credit series, values used per dose cell | Cells | Touch an interpolated year | Card label |
|---|---|---:|---:|---|
| R53 (hh-credit-1) | 100 thh/gdp at s and s-3 | 415 | 3% (BEL 17% of its cells, GBR 9%) | no |
| R54 (corp-credit-1) | 100 tbus/gdp at s and s-3 | 364 | 1% (JPN 8%) | no |
| W65 (wide-38), dose years 1952-2017 | ln(tloans/gdp) at t and t-5, + W65's own bridged gap years | 792 | 2% (CAN, CHE, ITA 6%, AUS 2%) | no |
| W65 input span, 1910-2017 (shown) | same | 1296 | 3% (DEU 15%, NOR 10%: mostly W65's bridge across war gaps; interpolated years alone 1%) | no |

W53 and W54 use BIS, not JST (out of scope). No other `research/lib` module reads `tloans`,
`thh` or `tbus`. R53/R54's signal years (1878-1975) lie almost entirely before the BIS
series start, so for them only the linearity test applies. For W65, the JST-specific
persistence of CAN, FIN and SWE after 1985 enters the dose (the phase of a smoother series
lags). W65's shown cell "without the 8 screen-smoothed countries" already covers that, and W65
is dead anyway; no verdict changes.

## Agreement of JST with BIS (card statistic 3, full overlap)

- **tloans vs BIS private non-financial (H + N), annual Q4:** level corr +0.86 (USA) to +0.98
  (AUS); change corr +0.39 (AUS), +0.40 (FIN), +0.43 (CHE, 1999-2020), +0.54 (DEU), +0.65
  (DNK), +0.68 (NOR) and +0.70 to +0.84 (JPN, USA, GBR, SWE, CAN, ITA). SD of JST changes /
  BIS changes: 0.81 (DNK) to 1.60 (AUS). The concept gap (JST = bank loans, BIS = all
  lenders, including corporate bonds) is the plain reason for imperfect agreement; nothing in it
  points to interpolation.
- **thh vs BIS households (H):** level corr +0.82 to +1.00, change corr +0.43 (AUS) to +0.90
  (SWE), across 17 countries.
- **tbus vs BIS non-financial corporations (N):** weaker, as expected (corporate bonds and
  non-bank credit are in BIS but not JST): level corr from -0.62 (BEL) and -0.39 (IRL) to
  +0.94 (DNK); change corr +0.10 (IRL) to +0.82 (ITA).
- BIS quarterly native screen 1985Q1-2017Q4 (shown): 9 of 12 `smoothed` (USA acf1 +0.64);
  quarterly credit to GDP is persistent everywhere. CHE and DEU `raw`, ITA `stale` (the
  quarterly series has repeated values).

## Shown after the first run (post hoc, section 7 of the results; not used for any label)

- **DEU 1914-1949's `1d` flag (equal steps) is wide-38's own bridge.** Screened without the
  bridge (gaps stay gaps), DEU 1914-1949 is `smoothed` on 1b 1c only, acf1 +0.33 (bridged
  +0.55, 1a 1b 1c 1d 3a). Every other country-period has the same class with or without the
  bridge. A linear bridge across war gaps is itself interpolation; it is W65's, not JST's.
- **Looser tolerances:** at 0.5% the share of interpolated tloans years is 1-9% per country
  (1881-2017); at 1% it is 7-32%. Near-linear runs at 1% are mostly chance in smooth ratios. On
  the BIS overlap, ratio only, BIS / JST share: AUS 14/5, CAN 19/4, DEU 16/22, FIN 10/0, GBR
  0/4, ITA 10/11, NOR 0/0, SWE 17/15, USA 19/18. The exceptions where JST is clearly higher are
  short or single overlaps: CHE 0/23 (1999-2020), DNK 0/11 (1994-2020), JPN 7/19.
- **Timing (1985-2017).** JST's change correlates no better with the BIS four-quarter mean than
  with the Q4 value, in any country (gains of at most +0.03: AUS, DNK). So "JST is a
  year-average stock" is not supported. But the BIS four-quarter mean is about as persistent as
  JST: acf1 FIN +0.52 vs JST +0.60, SWE +0.53 vs +0.58, DNK +0.63 vs +0.67. So averaging of
  that size would explain the JST-specific persistence; it is not shown to be the cause.
  **FIN:** corr(JST change of t, BIS Q4 change of t+1) is +0.69, above the same-year +0.46 (no
  other country shows a gap that large: USA +0.71 vs +0.70). This points to a one-year timing
  offset in FIN, probably around the early-1990s crisis, in one of the two sources. Post hoc, one
  country: a pointer, not a finding.

## Limits

- The linearity test catches only linear or geometric interpolation (in levels, logs or the
  ratio). Interpolation along an indicator series (e.g. deposits, or Chow-Lin) leaves no zero
  second differences and would not be found. Before 1950 there is no independent series in the
  cache to compare with, so the pre-1950 flags stay `undetermined`.
- The card's chance baseline (section 1) set JST ratio + ln(credit) against BIS ratio + ln
  ratio, which is not like for like. At 0.1% both are about 0%, so it does not matter there;
  the 1% sensitivity above uses the ratio only on both sides.
- BIS = latest FRED vintage (break-adjusted), JST R6 = one release; level differences are
  concept, not error.
- Runs of at least 2 near-linear years cannot see single interpolated years (benchmarks two
  years apart). The reviewer's count of isolated near-linear years, 42 of 568 for JST against
  21 of 568 for BIS, is not like for like (different transforms) and is inconclusive.
- Small code points (review of #287, no cell affected): the rounding unit is set to 0 rather
  than 1e-6 when values carry 6 or more decimals (negligible); the "JST-specific smoothing"
  branch would also fire when BIS is `stale` (no cell is). Card statistic 2's whole-overlap
  screen was missing in the first run and was added after the review (results section 2; e.g.
  CAN, FIN, SWE: JST `smoothed`, BIS Q4 `raw` over 1969/1970/1980-2020).
- BIS overlap before 1985 is short for most countries (CHE, DNK from the 1990s), so the
  1950-1984 labels rest on USA (from 1947) and ITA (from 1960) only.

## Do not redo

Benchmark-interpolation (second-difference) and BIS-agreement checks of JST R6 `tloans`, `thh`,
`tbus` over GDP against cached BIS credit to GDP (H, N, H + N), 1947-2020, at these or looser
tolerances.

## Follow-ups (not run)

- DEEPER: FIN's one-year lead of JST over BIS (corr +0.69 at t+1 against +0.46 same-year,
  1985-2017). Compare JST's FIN `tloans` and `gdp` separately with BIS-implied credit (ratio x
  JST GDP) to see whether the credit stock or the GDP denominator is shifted. It matters only
  if a later JST credit gate uses FIN.
- DEEPER: the pre-1950 flags (AUS, CHE, DEU, DNK, ITA, USA) have no external check here. A
  keyless independent historical bank-credit series for one of them (e.g. US all-bank loans
  from the Fed's All-Bank Statistics) would settle one `undetermined` cell. Check the source's
  robots and licence first.
- Method: for new JST credit cards, screen the **unbridged** series (`smoothscreen1`) and count
  bridged years separately. A linear bridge triggers the screen's equal-step flag by
  construction (DEU 1914-1949).
