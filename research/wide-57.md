# Wide 57: twelve methods from other sciences as timing doses for the live trend book, scored before any number; one gated, dead (W93 `fear-quake`: a heavier upper tail of the US equity implied-volatility index (P10 a)'s daily jumps, the fear gauge's Gutenberg-Richter b-value, does not forecast SPY's four-week return, t +1.21, rank 8 of 41 phase surrogates; both halves near zero); W94 not used

Lane `wide-57` (WIDER, desktop lead, run 7-10 Dec 2026), 2026-12-07 (UTC, about 14:55-15:15).
Branch `wide-57` (from `main` 94f8c35), PR #370 into `main`. Research only: fake money, keyless
public data, no change to the gym, the daily runner or the live strategies. Train only: nothing
after 2025-10-31 read. **No download**: every input came from the desktop cache (US equity implied-volatility index (P10 a) and
implied-volatility-of-volatility index (P10 b) histories cached 2026-11-12; the Yahoo daily file of SPY cached 2026-11-12, read as cached:
**no new request to any Yahoo host**, by the lead's rule of 2026-12-07). CPU only, one process,
well under 1 GB.

- Card [`cards/wide-57.md`](cards/wide-57.md), pushed before any number (a507ba8, 14:59:43 UTC;
  its header time was corrected to the commit clock in d491163, no rule text changed).
- Code `research/lib/wide57.py` (W88's design from `wide53.py` / `wide54.py` with the dose and
  the timing swapped; outcome from the first bar >= T+1, since the US equity implied-volatility index (P10 a) is known at T's close),
  offline tests `tests/test_wide57.py` (4: the Hill estimator recovers a Pareto exponent, ignores
  non-positive values, the daily statistic uses only past bars, weekly keeps the week's last
  bar), pushed before the dry run (6e9c2e3).
- Output [`results/fear-quake.md`](results/fear-quake.md) (dry run:
  [`results/wide-57-dry.md`](results/wide-57-dry.md), pushed 1385a0c at 15:02:00 UTC, before the
  real run at 15:02:05).
- One dry run, one real run; no code changed between them. After review the P10 path was
  routed through `snaps.p10_index` (main's pin test; the same folder): a rerun wrote identical
  output files.

**Count carried in** (`main` at 94f8c35, after #364): **131 mechanisms, 29 tested by a
strategy, none passed; 88 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by
its replication; bar 0.10 / 131 = 0.00076.**

## Step 1. What the record already had, and twelve candidates scored before any number

The brief's examples (critical slowing down, Omori, Gutenberg-Richter, a reproduction number,
permutation entropy, Hurst) were searched first. The record has run or dismissed every one of
them **on prices**: W11 `critical-slowing` (dead), W61 `claims-slowing` (CSD on a non-price
series, dead), wide-17 Y10 flickering (F2), `omori-clock` and wide-24 Q3 (overlap / F1), wide-18
`tail-index` and `perm-entropy` (overlap), `hurst-entropy-gate` and `dfa-grid-1`,
`contagion-catchup` and the breadth records, and wide-55's P12 `token-contagion` (F1). Applied to
the book's own prices they are F2 fails in this repo (a transform of the asset's own price), and
the brief's own filter (no rewording of realised-volatility or trend signals) agrees. Only the
Gutenberg-Richter b-value was absent everywhere, and no tail, skewness or slowing statistic had
been computed on the **US equity implied-volatility index (P10 a)'s own daily changes** (the US equity implied-volatility index (P10 a) entered only as a level).

| # | Candidate (field x method x data) | Outcome | Score | Status / nearest old gate |
|---|---|---|---:|---|
| A1 | `fear-quake` (seismology: Gutenberg-Richter b-value by Aki's MLE = Hill index, k 25 of 252 daily US equity implied-volatility index (P10 a) rises; jump-tail premium reading) | SPY return | **5** | **gated as W93: fails**; wide-18 P2, implied-volatility-level inputs |
| A10 | `fear-skew` (ecology: rising skewness before a transition, on US equity implied-volatility index (P10 a) changes) | SPY return | 5 | same tail by moments: W93's cell 9 |
| A3 | `credit-slowing` (ecology: CSD of daily lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy) changes, premium reading) | SPY return | 4 | not gated: W61's mechanism |
| A2 | `fear-aftershock` (seismology: Omori-Utsu p of the US equity implied-volatility index (P10 a)'s excess after its largest spike) | SPY return | 3 | not gated: `omori-clock` |
| A7 | `ordered-flow` (information theory: permutation entropy of TFF asset managers' flow, signed) | SPY return | 3 | not gated: W22, info-1 `cot_am` |
| A4 | `curve-flicker` (ecology: bimodality of H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B) | SPY return | - | F1 fail (public recession warning) |
| A5 | `hash-slowing` (ecology: CSD of BTC hash rate) | BTC return | - | F1 fail (wide-54 N8's ground) |
| A12 | `putcall-flicker` (ecology: bimodality of the put-call ratio) | SPY return | - | F1 fail (wide-20's ground) |
| A6 | `drawdown-R` (epidemiology: renewal-equation R_t of drawdowns across ETFs) | book stocks | - | F2 fail; `contagion-catchup` |
| A8 | `hurst-drift` (hydrology: R/S Hurst of the held asset's returns) | held asset | - | F2 fail; `dfa-grid-1` |
| A9 | `perm-entropy` (information theory on the held asset's returns) | held asset | - | F2 fail; wide-18 |
| A11 | `yield-quake` (seismology: Hill of 30-year yield rises) | TLT return | - | F2 fail (TLT's own yield) |

**Picked: A1 as W93** (prior 3%). W94 not used: the only other candidate above 3 is A3, killed
in other words by W61.

## Step 2. W93 `fear-quake` (frozen on the card)

SPY log return from the first bar >= T+1 to the first bar >= T+29 (T = the week's last US equity implied-volatility index (P10 a) bar)
on D(T) = Hill index (k 25) of the positive daily log changes of the US equity implied-volatility index (P10 a) close among the 252 bars
ending at T; controls rv4, rv52, c4, c52 of SPY; NW 4; 1,652 weekly rows 1994-02-04 ..
2025-09-26; predicted b > 0 (a heavier upper tail of fear jumps, a lower b-value, is a
jump-tail risk the holder is paid for). Placebos: 40 earlier-dose calendars (k 27..105 weeks,
odd) and 40 surrogates (family by the end-gap rule), both gating when acf1 >= 0.8.

### Dry run (pushed before the real run)

- Dose 1991-01-04 .. 2025-10-31, 1,818 weeks, no gap; SD 0.108; mean on gate rows 0.444 (a tail
  exponent, the b-value for magnitudes M = log10 of the rise, near 2.3).
- **corr(D, ln US equity implied-volatility index (P10 a) at T) -0.02** (1,652 rows): the dose is not the US equity implied-volatility index (P10 a) level, as the card argued
  (the card guessed -0.6 to 0: wrong in size). corr(D, ln implied-volatility-of-volatility index (P10 b)) +0.32 (1,015 rows), corr(D, c52)
  +0.23, corr(D, rv4) -0.08.
- lag-1 acf 0.972; end gap 0.44 -> **phase** surrogates, gating. rho_k 0.52 at k 27 falling to
  0.10 at k 105 (the 252-bar window overlaps the shorter shifts).
- `gatenull6` regime line at the #272 cut 2009-01-01: dose +0.83 SD after the cut, outcome +0.14
  SD, **FLAG (easy side)**; at 2017-01-01 (shown) no flag. Descriptive only.
- `smoothscreen1` on the weekly dose: class `stale` (flag 2: 37% of weekly changes are exactly
  zero). Expected from the estimator, not a data fault: the Hill index changes only when a US equity implied-volatility index (P10 a)
  rise enters or leaves the top 26 of the 252-bar window. The phase surrogates keep the dose's
  spectrum, not its steps; IAAFT is shown.

### Result (one real run)

**W93 fails on the t and the surrogate rank: b +0.0177 log return per unit of D (+0.0019, about
0.2 points of four-week return, per SD), NW t +1.21 (predicted b > 0); rank of t 1 of 41
earlier-dose calendars, 8 of 41 phase surrogates (gating), 12 of 41 IAAFT (shown). R93 not run.**

| Null family | SD | median | 95% | max |
|---|---:|---:|---:|---:|
| shifted (k 27..105) | 0.78 | -0.63 | +0.68 | +0.86 |
| phase | 1.36 | -0.11 | +1.95 | +2.27 |
| IAAFT (shown) | 1.56 | +0.20 | +2.58 | +3.38 |

The shifted family is narrow and leans away from the predicted sign (median -0.63; k 53-81 all
between -0.97 and -1.63), so rank 1 there says little: the phase family, which keeps the dose's
persistence without its calendar, puts t +1.21 at rank 8 (95% at +1.95). This is the pattern
#248 and #355 describe: the shifted rank alone is mis-sized for persistent doses.

Shown cells (not gating; full table in `results/fear-quake.md`):

| Cell | t |
|---|---:|
| 1 week / 13 weeks | +1.17 / +1.24 |
| no rv52 / no controls | +1.36 / +1.52 |
| ln US equity implied-volatility index (P10 a) added / ln implied-volatility-of-volatility index (P10 b) added (2007-03 on, 970 rows) | +1.17 / +0.56 |
| k 13 / k 50 | **+2.02** / +1.28 |
| A10: skewness of US equity implied-volatility index (P10 a) changes as the dose | -0.24 |
| price-tail twin: Hill of SPY's own daily losses | +1.51 |
| rows 1994-2009 / 2010-2025 | **+0.33 / +0.45** |
| without 2008-09 .. 2009-06 / without 2020-02 .. 06 | +1.57 / +1.29 |
| ln RV of SPY over the window (variance cell) | **-2.05** |

### Reading

- **Dead.** The predicted sign shows throughout, but nowhere near the bar, and **both halves are
  near zero (+0.33, +0.45) while the full sample is +1.21**: much of the full-sample slope is the
  level step between the halves (the dose sits 0.83 SD higher after 2009, when SPY's four-week
  return was also higher), which is what the regime line flagged on the easy side. With implied-volatility-of-volatility index (P10 b) as a
  control the slope halves (+0.56): what is left after 2007 travels with the price of US equity implied-volatility index (P10 a)
  options.
- **k 13 reaches t +2.02**: one of two shown k's, not a gate, and its phase rank was not drawn.
  Choosing it now would be the forking path the card forbids.
- **The skewness form (A10) is flat** (-0.24), so the two estimates of the same tail disagree;
  the Hill estimate's noise (wide-18's objection, an SE near a third of itself at k 25) is a
  plausible reason, and another reason not to read the Hill sign as a mechanism.
- **The price-tail twin is no weaker** (+1.51 on SPY's own losses): the fear gauge's tail adds
  nothing the price's own tail does not have, and that twin is an F2 fail by construction.
- **Variance cell, post hoc, noted only:** a heavier implied-volatility-jump tail came with *lower* SPY
  variance over the next four weeks (t -2.05 with rv4 and rv52 as controls; ln-variance units,
  variance-null sizing unverified). Seismology's reading (a low b-value before the large event)
  has the opposite sign. A heavy upper tail of US equity implied-volatility index (P10 a) rises is most likely a calm year with a few
  sharp spikes from a low base: the implied-volatility-of-volatility index (P10 b) correlation and the post-2009 step fit that. Not a
  candidate: seen, one cell of fourteen, no card.

## Counting

- Card's proposal: W93 as a new mechanism (a jump-tail premium read off the fear gauge's own
  tail shape; no gate or strategy in the record priced tail shape); reviewer option: under W11
  `critical-slowing` (an early-warning statistic of a volatility path).
- **Lead's call after review (reversible by the owner): W93 counted as a new mechanism** (the
  jump-tail premium read from the US equity implied-volatility index (P10 a)'s tail shape, not W11's critical slowing): +1 mechanism,
  +1 gate. On `main` after wide-55 (#365: W90 under `ts-carry`'s, W91 new) and wide-56 (#367:
  W89 under W23's): 132 mechanisms, 91 gates; after W93: **133 mechanisms, 29 tested by a
  strategy, none passed; 92 gates (main's 91 plus W93),
  five kill-only passes, each killed by its replication; bar 0.10 / 133 = 0.00075.** W94
  returned unused to the lead. The direction "methods from other sciences applied to the book's
  own prices" is closed: no further lanes on it.

## Follow-ups

- **WIDER:** the direction "methods from other sciences applied to the book's own prices" is
  closed (lead's call: no further lanes; F2, and every one has a record). The credit-spread CSD
  (A3) is W61 again and stays parked.
- **DEEPER (methods):** a weekly dose built from an order statistic of a trailing window (Hill,
  quantiles, maxima) moves in steps (37% zero weekly changes here); phase and IAAFT surrogates
  are smooth. Check whether the surrogate families are sized right for such step doses (a small
  calibration with synthetic step doses, as #272 did for spike doses).
- Do not redo: no other k, window, fear gauge, horizon or outcome for W93 after this number.
