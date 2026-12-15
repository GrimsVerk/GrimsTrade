# smooth-screen-1: which historical series are smoothed, averaged, interpolated or stale?

Lane `smooth-screen-1` (DEEPER, data quality), 2026-12-02 (UTC). Branch `smooth-screen-1`, PR
#246. Descriptive: no rule run, no rerun of any past result, nothing selected, no gate id.
Cached keyless data only, no download. Card: [`cards/smooth-screen-1.md`](cards/smooth-screen-1.md)
(commit bb7f910, before any number). Full table (606 series-periods):
[`results/smooth-screen-1.md`](results/smooth-screen-1.md) (+ `.json`). Code:
`lib/smoothscreen1.py` (statistics and classes, numpy only, no I/O, no project loader; tests
`tests/test_smoothscreen1.py`, offline, synthetic), `lib/smoothscreen1_run.py` (reads the cache
with the existing parsers; `uv run --with xlrd python research/lib/smoothscreen1_run.py`, 4 s).

## The answer on one screen

**One past result can carry look-ahead from a graduated series: invest-1's train period
(1927-1989) built bond returns and yield signals from Shiller's 10-year yield, which is a straight line
between January values before 1953-04 (acf(1) of monthly changes +0.92, 92% of steps equal to
the previous one against 2% shuffled).** invest-1 (2026-11-13) predates data-long-2's finding
(2026-11-18) and used the 10-year yield from 1926. Its verdict ("no slow signal passed") cannot turn into a
pass, because the pass also needed the clean 1990-2025 sample. But the train-period evidence
behind "`ecy-trend` parked, not dead" (train p 0.002 against the trend rule; `ecy-tilt` train p
0.002 against 60/40) could depend on it. **Every other scored verdict either never used a flagged month, already applied a
gap or an autocorrelation-preserving null that covers the flag, or would only get stronger if
the flagged series were fixed.** Flagged but harmless to verdicts: BoE shares 1811-1825
(Gayer-Rostow-Schwartz, smoothed beyond averaging: insure-1709-1's fall 6), six of pooled-2's
seven PPI commodity series (sticky list prices; shown, not judged), the GB and FR publisher D pieces of
e4-indep-1 / ownvol-indep-1 (covered by their own "g = 1 everywhere" check; for own-vol
that covers signal staleness only, so "unlikely": at most 14% of its months), Norway's bond
yields and the 1914-1926 consols (stale; "Too few falls"), and the pegged FX months (fx-peg-1's
filter).

| Class (card thresholds) | Series-periods | Examples |
|---|---:|---|
| smoothed or interpolated | 45 | US railroad stock price index, smoothed (P15 b) railroads (acf +0.97/+0.92, VR(6) 5.5, leads the Dow), Shiller 10-year yield and bond return before 1953-04 (+0.92, steps 0.92), BoE shares 1811-1825 (+0.50/+0.26, VR 2.7), BoE corporate bond yields 1854-1913 (steps 0.71), PPI steel/metals/all (+0.49..+0.59), JST housing (26 of 36), Damodaran real estate and T-bill |
| stale | 43 | datahub gold 1833-1970 (95% zero months), publisher D FR 1899-1914 (31%, whole-number index), Norway bond yields (9-23%), consols 1914-1926 (10%), pegged FX (USD/GBP 13-22%, NOK/USD 49%), PPI crude/coal/natgas (8-33%), WTI-avg (40%), Shiller and BoE 1914 closure |
| mildly averaged / lagged | 56 | Shiller P both eras (+0.27..+0.29, Working-consistent), datahub gold 1971- (+0.26), GOV10 9 of 9, publisher A share prices 11 of 11, the 10-year yield after 1953 (+0.31), publisher D DE 1890-1913, Frickey, JST equity NOR/PRT/SWE before 1966 |
| raw | 461 | Schwert's Dow (+0.02), all French daily and monthly US series, French country files (19 of 21), Yahoo indices and ETFs (most), FX month-end (8 of 9), UST rebuilds 5/10/30, JST equity and bonds (most), P1 NYSE 1815-1925 |
| too short | 1 | JST housing PRT before 1966 |

Two of the 45 "smoothed" rows (AQR commodity excess and excess spot return, 1913-, flag 1e only
against PPI) are a mid-month timing artefact of the reference, not smoothing of AQR (see the
flagged-series table).

## Method (card, unchanged)

Per series and source period, on log changes (yields: first differences; returns: log(1+r)):
acf(1), acf(2) with a heteroskedasticity-robust 95% CI; Lo-MacKinlay variance ratios at 2, 3, 6
periods; share of exactly-zero changes and the longest zero run; "step share" (consecutive
equal level steps, the interpolation signature) against a shuffled baseline; Working's
signature (0.25 inside acf(1)'s CI, 0 outside); and where a reference overlaps, corr(x_t,
ref_t), lead corr(x_t, ref_{t+1}) and lag corr(x_{t+1}, ref_t). Classes, first match wins:
smoothed/interpolated (1a acf(1) >= 0.5; 1b acf(1) >= 0.3 and acf(2) >= 0.2; 1c VR(6) >= 2;
1d step share >= 0.25 and >= 3x shuffled; 1e lead >= 0.2 against a point reference), stale
(zero share >= 5% or a zero run >= 3), mildly averaged/lagged (acf(1) >= 0.10 with CI low >=
0.05, or lag >= 0.2 against a point reference), else raw. Daily series screened daily and on
month-end levels.

**Synthetic tests (offline, seeded):** a random walk gives acf(1) within 0.04 of 0 and reads raw;
a 21-day average of a daily random walk gives acf(1) = Working's 0.249 +- 0.04, acf(2) ~ 0,
VR(2) 1.25, and reads mildly averaged; a centred 7-month moving average gives acf(1) > 0.8,
VR(6) > 3 and reads smoothed; a two-sided smoother leads a point reference (lead > 0.3), a
trailing average only lags it (lag > 0.25, lead ~ 0); an annual value repeated 12 times reads
stale; a yield interpolated between Januaries reads interpolated (step share > 0.8 against
< 0.3 shuffled). 12 tests, all pass.

## Self-check against the known cases (card)

| Known case | Expected | Screen | Agrees? |
|---|---|---|---|
| US railroad stock price index, smoothed (P15 b) railroads 1857-1870 | smoothed | acf +0.97 / +0.92, VR(6) 5.46, steps 0.87; 1871-1929 also leads Schwert's Dow (lead +0.34, same-month +0.36) | yes |
| Schwert Dow month-end 1885-1925 | raw | acf +0.02, VR(6) 1.11 | yes |
| Shiller P 1885-1925 (Cowles) | mildly averaged, Working | acf +0.29 [Working-consistent], lag against the Dow +0.51, lead -0.02 (trailing averaging, no look-ahead) | **class "stale" in the letter**: the 1914 exchange closure is four unchanged months (Aug-Nov 1914), which trips the zero-run rule. Every averaging statistic reads as expected. Reported, thresholds not changed. |
| datahub gold 1833-1970 | stale | 95% zero months (an annual value repeated) | yes |
| Shiller 10-year yield before 1953-04 | interpolated | steps 0.92 against 0.02 shuffled; acf +0.92 / +0.84 | yes |

The zero-run rule also fires on single closures elsewhere (BoE shares 1908-1963: 1914; ^GSPC
daily: three days in 1943; ^N225 daily: 20 filled days in 1972-04), and on daily yields quoted to
two decimals (H.15 RIFLGFCY10_N.B, ^TNX, ^FVX, ^IRX: unchanged days are real, not stale prices). Those are
listed as "stale" in the table and read as harmless below.

## Flagged series, with a reading (post hoc: the mechanism is my reading, the class is the card's)

| Series (period) | Key numbers | Reading | Scored by |
|---|---|---|---|
| Shiller 10-year yield and monthly bond return, 1871-1953-03 | acf +0.92 / +0.84, VR(6) 5.1, steps 0.92 | **interpolated** between January values (data-long-2): each month carries the next January's yield | **invest-1 (train 1927-1989)**; trend-where-long and eu-6 used only 1953-04 on |
| publisher D US railroad stock price index, smoothed (P15 b) US railroads, 1857-1929 | acf +0.97, lead +0.34 vs Dow | **two-sided graduation** (Macaulay; rail-1) | none (rail-1 ran no rule) |
| BoE shares, Gayer-Rostow-Schwartz 1811-03..1825-03 | acf +0.50 / +0.26, VR(6) 2.71, 6% zero | smoothed beyond within-month averaging (acf(2) 0.26 is what an AR(1) of 0.5 gives; Working averaging gives 0); construction "not stated" in insure-1709-1's sources | insure-1709-1 |
| BoE corporate bond yields 1854-1913 | acf +0.60, steps 0.71 against 0.05 | interpolated | none (data-wide-2 fall counts only) |
| publisher D GB industrial share index, second segment (P15 g) GB 1919-1924 | acf +0.26 / +0.18, VR(6) 2.16, 7% zero, n 71 | short, borderline (1c only); end-month then mid-month figures | e4-indep-1, ownvol-indep-1, rl-7 (GB to 1927-06) |
| Norges Bank stocks 1914-1920 | acf +0.47 / +0.31, VR(6) 2.80, n 80 | wartime boom and bust in a thin market; not shown to be construction | none (jst-autocorr description) |
| PPI all / metals / steel / nonferrous | acf +0.47..+0.59, acf(2) +0.20..+0.39, 12-24% zero, steel zero runs up to 40 months | sticky list prices (staleness that accumulates), not a published smoother | pooled-2 (steel: shown, not judged), rl-7, data-long-3 |
| PPI crude / coal / natgas / grains / prim. nonferrous | 2.6-33% zero, crude runs of 31 months | administered and posted prices | pooled-2 (shown), rl-7 |
| AQR commodity aggregate 1913- | acf +0.13; flag 1e: lead +0.50 against PPI, same-month +0.27 | **reference-timing artefact, not look-ahead**: PPI is a mid-month price, so AQR's month-end return of t overlaps PPI's change of t+1. On its own statistics AQR 1913- reads mildly averaged; 1877-1912 reads raw (acf +0.12, CI low below 0.05) | stale-checks-1 (c) used 1877-1912 only |
| JST housing_tr (26 of 36 periods) | acf up to +0.81, VR(6) up to 4.5 | appraisal and transaction-index smoothing (known for house prices) | none (no lib reads `housing_tr`) |
| Damodaran real estate, T-bill (annual) | acf +0.68, +0.93 | appraisal smoothing; bill yields are persistent by nature | none (data-long-2 cross-check only) |
| Yahoo ^BVSP month-end 1993- | acf +0.37 / +0.32, VR(6) 2.45; daily raw (+0.03) | nominal index through Brazil's 1993-94 inflation, not smoothing | pooled-1 / insure-2 (weekly, daily data) |
| datahub gold 1833-1970 | 95% zero | fixed or annual price | none after 1971 (trend-where-long, pooled-2, eu-6 start 1971-72) |
| publisher D FR stock price index (P15 k) FR 1899-1914 | 31% zero, acf -0.13 | index printed as whole numbers (~1.3% per point), plus "adjusted slightly to have its annual averages the same as" an annual index (a two-sided benchmark, publisher D doc) | e4-indep-1, ownvol-indep-1, rl-7 (g 0) |
| publisher D GB industrial share index, third segment (P15 h) GB 1925-1934 | 12% zero | mid-month figures, coarse | e4-indep-1 etc. (to 1927-06) |
| Norges Bank bond yields 1822-1984 (A4) | 9-23% zero, runs to 14 months | quotations abroad, regulated market | insure-bonds-1 |
| BoE consols 1914-08..1926-12 | 10% zero, run 5 | wartime controls | insure-bonds-1 (C3) |
| USD/GBP 1791-1971, NOK/GBP 1819-1914, NOK/USD 1914-1970 | 13-49% zero; NOK/USD runs of 110 months, acf +0.41 (Table A2 is a monthly average) | pegs and metallic standards; NOK/USD also averaged | fx-peg-1 (filters pegs) |
| WTI-avg 1946- | 40% zero, runs of 64 months | posted prices before the 1970s | none (pooled-2 dropped it) |

Mildly averaged series of note (no verdict at stake unless a rule reads them without a gap):
Shiller P and total return in both eras (Working-consistent, lag against a point reference
+0.51 to +0.60, lead about 0: trailing averaging, no look-ahead); datahub gold 1971- (+0.26,
lag +0.56 and lead -0.07 against GLD month-end); 10-year yield 1953- (+0.31) and UST10-avg (lag +0.61
against the month-end rebuild); all 9 GOV10 (+0.17..+0.34); FX-EUR (+0.20, the mark's monthly
average before 1999); all 11 publisher A share price indices (+0.13..+0.29, lag +0.22..+0.60 against
French's month-end country returns); publisher D GB 1867-1914 (+0.20 on documented end-of-month data:
thin-market staleness), DE 1890-1913 (+0.34), FR 1919-1939 (+0.23), Frickey (+0.30, lag +0.49
against the Dow); BoE shares 1825-1866 (+0.23) and 1964-2016 (+0.29); SNB equity (+0.18) and
bonds (+0.28); JST equity NOR (+0.40 / capital gain +0.45), PRT (+0.37), SWE (+0.36) and JST
bonds PRT (+0.39) before 1966, as #204 found; ^JKSE daily (+0.15).

**Raw where it matters:** Schwert's Dow, every French US series (monthly market +0.09, daily
industries +0.00..+0.09), French country files (except BE, FI: +0.16, +0.21), FX month-end for 8
currencies (-0.04..+0.09), UST5/10/30 rebuilt from month-end yields, the P1 NYSE 1815-1870
(+0.10, CI includes 0; 1871-1925 tracks Schwert's Dow at 0.78 with lead +0.06), St Petersburg
(-0.00), AQR 1877-1912, BoE consols outside 1914-1926, JST equity and bonds outside the three
countries above.

## Past verdicts that touch a flagged series (none rerun)

| Record (PR) | Flagged series in the months it scored | Could the verdict depend on it? |
|---|---|---|
| **invest-1** (2026-11-13) | Shiller 10-year yield 1926-07..1953-03 (interpolated): bond return and the yield inputs of `ecy`, `term`, `real`, bond `mom12` / `sma10`, `xmom` in train 1927-1989 (about 26 of the 63 train years) | **Yes, for the train-period evidence.** A signal on y(t) at month t reads a yield that already moves toward next January's value, and the bond return of t+1 lies on the same straight line. The published verdict ("no slow signal passed"; nothing adds to the trend rule) cannot become a pass, since the pass also needed 1990-2025, which uses month-end H.15 RIFLGFCY10_N.B. But `ecy-tilt` train p 0.002, `ecy-trend` train p 0.04 against 60/40 and p 0.002 against `tsmom12-m`, and "parked, not dead", rest partly on these years. **Follow-up DEEPER:** rescore invest-1's train with bonds from 1953-04 only, or with pre-1953 yields read once a year at their January points. |
| insure-1709-1 (#212) | BoE shares 1811-03..1825-03 (smoothed by 1a/1b/1c); fall 6 (1809-11..1816-09, S 0.86) has its trough there | **Unlikely.** The count is 7 of 7 (p 0.008); without fall 6 it is 6 of 6 (p 0.016). The verdict already reads "timing not separable from autocorrelation" (block bootstrap p 0.115), and its AR(1) null used this period's own acf (+0.50). Follow-up only if someone re-claims timing on 1709-1866: drop 1811-1825 or use a block null per source period. |
| e4-indep-1 (#198), ownvol-indep-1 (#231), rl-7 (#209) | publisher D GB 1919-1924 (1c), GB 1925-1927 (stale), FR 1899-1914 (stale by rounding), GB 1867-1914 / DE 1890-1913 / FR 1919- / Shiller (mild); GB and FR 1899-1914 read with g = 0 | **No for e4-indep-1 and rl-7; Unlikely for ownvol-indep-1.** Positive autocorrelation of uncorrected series favours `e4`'s short legs, so the flags bias toward `e4`, against "contradicted". Both records ran "g = 1 for every series": `e4` D -0.124 (more negative), own-vol D -0.009 (unchanged reading). For own-vol that check only covers signal staleness: g = 1 does not undo smoothing of the scored returns themselves (lower measured volatility, more persistent sigma). The smoothed or stale pieces (GB 1919-1924, GB 1925-1927, FR 1899-1914) span at most 286 of its about 2,050 market-months (14%, an upper bound from the series spans; warm-up months drop some), and the rest is raw or mild. rl-7's learner "not shown" (D +0.016): stale series (PPI, publisher D) favour a learner that can pick up persistence, so the flags cannot produce its negative reading. |
| pooled-2 (#159), xs-century-1 (#170) | 9 GOV10 and FX-EUR (averaged), gold 1971- (averaged), 7 PPI commodities (6 flagged smoothed or stale) | **No for the judged verdicts** (bonds and currencies: monthly gap 1 for averaged series, publisher A gap 3 in xs-century-1). **Yes for pooled-2's shown, not judged commodity numbers**: own-vol +0.056 (z 2.15) comes from PPI steel (+0.24) and primary nonferrous (+0.15), both flagged; pooled-2 already said so. |
| trend-where-long (data-long-2), asset-ledger-1 (#214), eu-6 | gold 1971- and 10-year yield 1953- (mild, Working-consistent) | **No**: one-month gap used; data-long-2's own "-lag0" sensitivity and asset-ledger-1's "averaging flatters" note measure the effect. |
| insure-bonds-1 (#219) | Norway A4 yields, all periods (stale); consols 1914-1926 (stale) | **No**: verdict "Too few falls" for both. Staleness hides falls; it cannot create a pass. The bond timing description (p_rot 0.069) could depend; it decides nothing. |
| fx-peg-1 (#222) | USD/GBP and NOK pegs (stale); NOK/USD 1914- is a monthly average (acf +0.41) | **Unlikely**: the filter removes the pegged months, and the premium verdict already reads "not separable from autocorrelation". A rescore should give NOK/USD from 1914 a one-month gap. |
| insure-1870-1 (#186), stale-checks-1 (#220), jst-gates-1, w41-neg-1, insure-jstbonds-1 | JST equity NOR/PRT/SWE before 1966 (mild); no JST equity or bond period is smoothed or stale at the card's annual thresholds | **No new information**: #192/#204 already require an AR-preserving null before 1966 and #220 ran the year-older signal. |
| pooled-1 (#142), insure-1 / insure-2 | daily: ^TA125 (25% repeated closes 1992-2013, non-trading Fridays), ^N225 (20 filled days 1972-04), ^AORD, ^GSPC (one 3-day run), ^JKSE (acf +0.15 daily); ^BVSP monthly (inflation) | **Unlikely**: a repeated close carries no later information; weekly decisions; each is one of 41 markets. |
| rail-1 (#242) | US railroad stock price index, smoothed (P15 b) (smoothed) | No rule was run; confirmed. |

## How sure

- Card before numbers; one run of the screen after one code fix (the Shiller bond column is a
  gross monthly return; the first run read it as a level; corrected before any reading was
  written). Thresholds not changed after the table.
- The classes are thresholds on noisy statistics. Annual series have SE about 0.1, so "raw" at
  annual frequency means "not shown to be smoothed". The robust CI can be wide in fat-tailed
  periods (BoE shares 1709-1811: acf +0.25 but CI low below 0.05, so "raw").
- "Smoothed" by 1a-1c does not separate a data construction (graduation, interpolation,
  appraisal) from a persistent economic series (bill yields, inflation, sticky list prices).
  The reading column says which, by documentation or by the step statistic; for trend tests
  both are a warning, because a rule can harvest the persistence without it being tradable.
- Reference pairs are only as good as the reference's timing: PPI is mid-month, so 1e on AQR is
  an artefact (stated). French country returns and Schwert's Dow are month-end.
- The "used by" mapping comes from searching `research/lib/` for each cache path and loader and
  reading the records' data sections; a record that copied a file elsewhere could be missed.

## Follow-ups for a DEEPER lane

1. **invest-1 train rescore** without interpolated 10-year yield (bonds from 1953-04, or pre-1953 yields
   only at January points with a 12-month hold): does `ecy-trend`'s "parked, not dead" survive?
2. A one-month gap for NOK/USD (Norges Table A2, monthly average) in any rescore of fx-peg-1.
3. Before any new rule on BoE shares 1811-1825, BoE corporate bonds 1854-1913, Norges stocks
   1914-1920 or any PPI commodity: treat them as smoothed (gap and an AR-preserving null), or
   leave them out.
4. The P1 NYSE 1815-1870 reads raw (acf +0.10, CI includes 0): if the owner allows P1
   data, it is the clean pre-1871 US stock series that US railroad stock price index, smoothed (P15 b) is not.

## Review fixes (2026-12-02)

- The robust variance-ratio statistic z* lacked its sqrt(n) factor (Lo-MacKinlay's delta(j)
  already carries n), so every z* in `results/smooth-screen-1.json` was too small by sqrt(n).
  Fixed in `lib/smoothscreen1.py`, with tests (a random walk gives |z*| < 3 and sd about 1 over
  200 draws; a Working-averaged and a centred-MA series give z* > 3). The JSON was regenerated:
  only z* values changed. z* feeds no class and is not in the `.md` table, so no class, flag or
  table row changed.
- ownvol-indep-1 in the past-verdicts table: "No" became "Unlikely" (its g = 1 check covers
  signal staleness, not smoothing of the scored returns). Noted that 2 of the 45 "smoothed" rows
  (AQR 1913- against PPI) are a timing artefact of the reference.

## Logged

`tries.md`: notes (kind `note`, idea `smooth-screen-1`; not selectable, no strategy try).
Downloads: none. Cache read: about 150 MB of already-cached files.

## Correction note (2026-12-15, p8-treasury-prefix-1)

`load_long_x` chose "yield" or "price" for its daily raw rows by testing P8's id prefix. labels-3
(2026-12-08) renamed the ten-year key to `H.15 RIFLGFCY10_N.B`, after which the code would have
screened the ten-year yield as a price (log changes) on a re-run; the committed table predates
that and shows it as a yield. The kind is now declared (`smoothscreen1_run.DAILY_RAW`). The three
daily raw rows recomputed from the open H.15 and H.10 files with the corrected code equal the
committed JSON rows in every field, so **no row, class or count of this record changes**.
Details: `research/p8-treasury-prefix-1.md`.
