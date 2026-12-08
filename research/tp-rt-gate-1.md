# tp-rt-gate-1: the real-time ACM term premium does not predict relative bond excess returns (W78, t -0.35)

Lane `tp-rt-gate-1` (WIDER), 2026-12-03 (UTC, from about 08:04). Follow-up of affine-tp-1 (#309)
and tp-realtime-1 (#315): the real-time model term premium as a predictor of the four countries'
relative bond excess returns, W66's return design, the S null. Branch `tp-rt-gate-1` (from `main`
3ec4d0c), PR into `main`. Research only: fake money, keyless cached data (no download, 0 bytes),
no change to the gym, the daily runner or the live strategies. Train only: no curve or return
after 2025-09.

- Card [`cards/tp-rt-gate-1.md`](cards/tp-rt-gate-1.md), pushed before any number (309ec7f, 08:06:16 UTC; the card's own
  "about 08:10" is an estimate written before the commit and left unchanged, as the card is frozen).
  Gate id W78 (W77 is wide-48's, merged as #324 during this lane).
- Code `research/lib/tprtgate1.py` and offline tests `tests/test_tprtgate1.py` (4) pushed before
  the dry run (951d328). It imports `affinetp1` (the frozen #309 model, `realtime_tp10`,
  `country_data`, `excess_returns`), `inflmemxc1` (W66's outcome, rows, fit, shifts), `wide39`
  (S null), `hhcredit1` (IAAFT) and `panelnull` (diagnostic) unchanged.
- Dry run [`results/tp-realtime-return-dry.md`](results/tp-realtime-return-dry.md) (8c667eb):
  every design check held. One real run, no code change in between (after review only the
  scratch file's naming changed, below):
  [`results/tp-realtime-return.md`](results/tp-realtime-return.md) (98c2e0c).
- The real-time and full-span TP series were computed once by the dry run and kept in a scratch
  file outside the repo. After review its name is keyed to `tprtgate1.snapshot_key()`, the sha256
  of `affinetp1.py`, `zccurve1.py` and the zero-curve cache snapshot:
  `161dada16be0353559cbbfa60ce076bddc63b6a532926ae97bc2ed153e40d0cb` (the code and cache used by
  both runs; neither changed after them, so the outputs stand without a rerun). The real run read that file (same code, deterministic
  fits).

## Design (the card's)

- **Dose** D(i, m): real-time ACM TP10 of country i at month m (ACM model, K = 5, fitted on the
  country's zero curves up to month-end m, at least 120 months), minus the mean over the panel
  countries defined at m, only where at least three of the four are defined. Level dose; country
  dummies absorb country means.
- **Outcome**: W66's, the country's relative publisher A 10-year par-bond excess over the 3-month rate,
  summed over m+3 .. m+14; controls c12, c36 (relative past excess); country dummies; DK t by
  month, 18 lags.
- **Gate**: b > 0, t >= 2, rank <= 2 of 41 shifted (k 25..103) and of 41 IAAFT, t above the S
  null's 95% |t| (#284). Kill-only, no replication sample.

## Dry run

1,351 gate rows 1995-12 .. 2024-07 (CA, GB, US 344 each, CH 319 from 1997-12). Real-time series
start 1994-12 (GB, US), 1995-12 (CA), 1997-12 (CH); four months with abs RT TP > 5 pp (CA 2, GB 2,
as in tp-realtime-1). Pooled acf1 of D 0.883: IAAFT gates. SD of D 0.946 pp. Real-time against
full-span dose on the gate rows: correlation +0.504. Shifted (row, k) pairs with no dose 10,240 of
54,040 (the dose starts late; each shifted fit has fewer early rows).

## Gate W78 `tp-realtime-return`: fails

**b -0.167% over twelve months per pp of relative real-time TP10 (-0.158% per SD of 0.946 pp),
DK t -0.35, 1,351 rows; rank 26 of 41 earlier-dose calendars and 27 of 41 IAAFT surrogates (both
gating); shared-phase S null (1,000 draws, seed 7879): percentile 40.9, P(|t| >= 2) 24.4%, 95%
|t| 3.34. FAIL on sign, t, both ranks and the S kill.**

Nulls: shifted SD 1.92, median +1.99, 55% past |2| (t_k is +1.9 to +4.0 for k 25..69, with
the within-country rho_k of the dose with its shift +0.30 to -0.03, then t_k falls; rho_k stays near
0 until k 87 and is negative from k 89); IAAFT SD
1.30, median -0.08, 15% past |2|. The S null is very wide (24% of draws past |2|): a persistent
level dose on four countries and an overlapping 12-month outcome.

| Cell (% over twelve months per pp of relative TP10) | b | t | rows |
|---|---:|---:|---:|
| **Gate (real-time TP10)** | -0.167 | **-0.35** | 1351 |
| 1. Full-span TP10 dose (shown, look-ahead in its level) | +1.970 | +2.57 | 1611 |
| 2. No controls | -0.164 | -0.33 | 1351 |
| 3. Outcome m+2 .. m+13 | -0.133 | -0.27 | 1352 |
| 4. Horizon 6 months (DK 9) | -0.102 | -0.39 | 1352 |
| 5. Zero-curve 10y excess over the 1-month rate | -0.124 | -0.19 | 1350 |
| 6. + relative term spread (10y - 3m, m+1) | -0.405 | -0.79 | 1351 |
| 7. Dose months with abs RT TP10 > 5 pp left out | -0.018 | -0.04 | 1343 |
| 8a. Rows 1991-01 .. 2007-12 (from 1995-12) | -0.958 | -3.29 | 556 |
| 8b. Rows 2008-01 .. 2024-07 | +0.990 | +0.86 | 795 |
| 8c. Without rows 2020-01 .. 2023-12 | -0.470 | -1.20 | 1159 |
| 9. Without CA / CH / GB / US | +0.63 / -0.73 / +0.22 / +1.00 | +0.95 / -1.59 / +0.22 / +1.59 | 957-1032 |
| 10. Fama-MacBeth (four countries a month, NW 12) | +0.845 | +1.36 | 319 months |

Cell 1's own S null (full-span dose's draws, seed 7880): percentile 98.3, P(|t| >= 2) 12.1%,
95% |t| 2.58. Pooled correlation of D with the relative term spread: +0.351. Per country (local
excess on own real-time TP10, not demeaned, NW 18, uncalibrated): CA +0.60, CH +4.13, GB +1.25,
US +3.40. The diagnostic block's Japan 1990-98 drop removes no row (no JP in this panel; the
warning line was expected on the card); shifted lean +1.04 SDs, the true t ranks 16 of 41 from
the bottom.

## Reading

**The real-time model term premium does not predict which of the four countries' 10-year bonds
earn more over bills in the next year: t -0.35, at the 41st percentile of an S null whose 95% |t|
is 3.34.** The cells agree in having |t| well inside that band, except the 1995-2007 half (t
-3.29, wrong sign; the early real-time months are the noisiest, tp-realtime-1's R3) and the
per-country time-series fits (CH +4.13, US +3.40), which are uncalibrated single-series NW t
on a slow level dose (no S null; a likely cause, not checked: in each country both series drift with the long
fall in yields), so they read as shown, not as evidence.

Later check (tp-country-1, #330, 2026-12-03): the per-country cells are unusual under own IAAFT
(CH P 0.8%, US 1.8%) and a linear trend leaves them (+4.16 / +3.13), so 'drift' is not the cause;
post hoc, the own term spread as a control takes them to +1.25 / +0.94. The line above is left as
written.

The **full-span** TP dose, which knows the later sample through the VAR's estimated long-run mean
(tp-realtime-1), gives t +2.57, at its own S percentile 98.3 but just under that null's 95% |t|
(2.58). It would have failed the #284 kill too, by 0.01, and it is not a series a reader had. The
contrast (real-time -0.35, full-span +2.57) is what the look-ahead in the full-span level predicts
and is the second time a real-time re-estimation has turned an ACM-TP cell around on this panel
(W74's cell 7). R4's rule (real-time gates, full-span shown) decided this card's verdict only in
the sense that the shown cell would also have failed.

## Guess against result

The card guessed t between -1.5 and +2.0 (**right**, -0.35), IAAFT gating (**right**, acf 0.883),
S-null 95% |t| 2.4-3.2 (**wrong**: 3.34, wider), pass 3% (no pass, **right**), full-span cell more
positive than real-time 60% (**right**: +2.57 against -0.35).

## Caveats

- Real-time means re-estimated parameters on today's curve files (market yields are not revised);
  the model, short-rate rules and BoC compounding convention are inherited from #309.
- The outcome is W66's publisher A par 10-year (monthly-average yields), while the dose comes from
  month-end zero curves: a different pricing of the same bonds. Cell 5 (the zero-curve 10-year
  over the model's one-month rate) gives the same answer (t -0.19).
- Four countries, 29 years of rows, an overlapping 12-month outcome: low power (card: Power 0). The
  S null is the yardstick; at 24.4% past |2| the plain DK t would mislead here.
- The shifted family uses W66's offsets (k 25..103) on a dose that starts in 1995: each shifted fit
  loses up to 412 early rows. Its strong positive lean for k 25..69 coincides with rho_k of
  +0.30 to -0.03 (mostly positive), i.e. in large part shifted doses that still carry the true dose.

## Count

W78 counts under **`ts-carry`'s mechanism** (the card's call: a curve-based bond risk premium
predicting bond excess returns, as W76; not W74's, which is W24's inflation-uncertainty premium):
**127 mechanisms (unchanged), 29 tested by a strategy, none passed; 77 gates** (main's 76 after
W77, #324, plus W78), five kill-only passes (W32, W36, W45, W53, W73), each killed by its
replication; family bar p < 0.10 / 127 = 0.00079. One `tries.md` row.

Do not redo: the ACM 10-year term premium (real-time expanding >= 120 months, or full-span) as a
predictor of relative 10-year bond excess returns over bills (publisher A par or the zero curve's own
10-year) on the CA / CH / GB / US panel, 6- or 12-month horizons, with or without the term spread.

## Data size

No new download (0 bytes): zc-curve-1's cached zero curves (`affinetp1.country_data`), publisher A
10-year yields and short rates and BIS CPI via `inflmemxc1.load()`. About 1,430 ACM fits for the
real-time series (computed once), then 1,000 + 1,000 S-null fits, 40 IAAFT, 40 shifted and the
shown cells.

## Follow-up ideas (not run)

- **DEEPER (methods)**: the same gate with tp-realtime-1's stabilised real-time TP (long-run mean
  anchored to an expanding factor mean, or a Bauer-Rudebusch-Wu bias-corrected VAR), card first:
  if the stabilised real-time series lands nearer the full-span one, does the full-span cell's
  +2.57 survive in real time? Low prior: the full-span cell itself misses the S kill.
- **WIDER (data)**: the same real-time TP gate on a wider cross-section once zc-widen-1's curves
  (JP, IL, US long history) are merged; four countries are too few for a slow level dose (S 95%
  |t| 3.34).
- **DEEPER (methods)**: a time-series S null for the per-country cells (CH +4.13, US +3.40 on own
  real-time TP), to check whether they are more than two slow series drifting together.
