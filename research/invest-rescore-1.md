# invest-rescore-1: invest-1's train period without the interpolated yields

Lane `invest-rescore-1` (DEEPER), 2026-12-02, PR #250. Card: `cards/invest-rescore-1.md`
(commit 0fb59df, pushed before any number). Tables: `results/invest-rescore-1.md`. Code:
`research/lib/investrescore1.py` (calls `research/lib/invest1.py` unchanged; only the 10-year
yield and the bond return inputs are replaced). Test: `tests/test_investrescore1_inputs.py`.
66 `robustness` rows in `tries.md`, idea `invest-rescore-1`. No download (0 bytes); cached
Shiller, French, P8 and Yahoo files only. Held-out year not loaded. Research only, fake money.

## Why

smooth-screen-1 (#246) found that Shiller's 10-year yield column before 1953-04 is a straight line between
January values, so a monthly yield carries part of the next January's value (look-ahead).
invest-1 (2026-11-13) built its train-period (1927-1989) bond returns and the yield inputs of
`ecy`, `term`, `real`, bond `mom12` / `sma10` and `xmom` from it. Checked here on the cached
file: all 82 January-to-January segments 1871-1952 are straight lines, and 1953-02 / 1953-03 are
still on the line toward the January 1954 point (2.83, 2.80, 2.77, then the real 2.83 in April),
so 1953-04 is the right boundary.

## In plain words

- **`ecy-trend`'s train evidence survives without the interpolated yields.** Against the trend
  rule `tsmom12-m` it was +0.09 Sharpe (p 0.002). With pre-1953 yields read only at their
  January points (and bonds as bills before 1953) it is **+0.11 (p 0.001)**; with the January point
  used only from December of its year (in case it is an annual average) also +0.11 (p 0.001);
  on the clean post-1953 years alone, with yield signals that start from scratch in 1953, **+0.06
  (p 0.099)**, just inside the card's p < 0.10.
- **The look-ahead did not make the edge.** In 1927-1953 alone `ecy-trend` beat the trend rule
  by +0.13 (p 0.017) with the interpolated yields and bonds as bills (`orig-bills`, a control
  added after review) and by +0.13 (p 0.017) on January points: removing the look-ahead
  moves the gain by less than 0.01 (+0.129 to +0.133; whole train +0.108 to +0.110). The rise
  from invest-1's +0.08 (p 0.12) before 1953 (+0.09 to +0.11 over the whole train) comes from
  taking the bond sleeve out, not from the yields. A likely reason the yields matter so little
  (my reading, not tested): the tilt moves mostly with CAPE and 10-year inflation, which the
  yield data do not touch, and an annual yield changes its percentile little.
- **New status: `ecy-trend` still parked, unchanged.** It meets the card's "still parked" rule
  (survives in both ways, gain in (b) at least +0.045). It is still not a pass: out of sample
  1990-2025 it beat the trend rule by +0.04 (p 0.13 in invest-1, 0.14 / 0.23 under the
  rescored percentile histories) and trailed it on ETFs 2003-2025. invest-1's verdict ("no slow
  signal passed") stands.
- **`ecy-tilt` (against 60/40): parked, evidence weaker by the card's letter.** January points
  +0.09 (p < 0.001; +0.086, the same as `orig-bills`, against invest-1's +0.081) and +0.08
  (p 0.001) with the 12-month lag, but on the clean post-1953 years +0.03 (p 0.24). The same
  years with invest-1's full signal history give +0.06 (p 0.015), so the miss comes from the
  tilt having no history of its own until 1963 (it is plain 60/40 for its first ten years), not
  from look-ahead; still, by the rule written down first, it survives one of the two ways.
- **The dead stay dead.** `term-tilt`, `real-tilt`, `infl-regime`, `xmom`, `6040-sma10` and
  `cape-tilt` reach p < 0.10 against 60/40 in no rescore.

## Method (card unchanged)

| Scheme (tables) | Card | Yield before 1953-04 | Bond return before 1953-05 | Train window |
|---|---|---|---|---|
| `orig` | - | interpolated (invest-1) | from interpolated yields | 1927-01..1989-12 |
| `orig-bills` | - (control) | interpolated (invest-1) | T-bill rate (bonds out), as in (b) | 1927-01..1989-12 |
| `post53` | (a) | none | none | 1953-05..1989-12 |
| `orig-win53` | (a-win) | interpolated (only in the percentile history) | not in the window | 1953-05..1989-12 |
| `jan-points` | (b) | January point of the year, from that January's decision | T-bill rate (bonds out) | 1927-01..1989-12 |
| `jan-points-lag12` | (b-lag12) | January point of year Y from December of Y | T-bill rate | 1927-01..1989-12 |

`orig` reproduces invest-1's train table to the last digit (not logged again). `orig-bills`
(added after review; descriptive, not logged) changes only (b)'s bond input, so (b) minus
`orig-bills` is the effect of de-interpolating the yields alone. Bootstrap and
costs as invest-1: paired stationary bootstrap, mean block 24 months, 2,000 draws, seed 0,
one-sided; 10 bps per side. In (b) the bond sleeve of every rule sits in bills before 1953, so
`6040` is 60% stocks / 40% bills there: 1927-1953 measures the signals' stock timing and stock
tilt, not any bond view. No cached monthly US long-bond series before 1953 is free of the
interpolation (card).

## Results (train, excess Sharpe gain and one-sided p)

| Rule | Comparator | `orig` | `post53` (a) | `orig-win53` | `jan-points` (b) | `-lag12` | Survives (a) / (b) |
|---|---|---:|---:|---:|---:|---:|---|
| `ecy-trend` | `tsmom12-m` | +0.09 (0.002) | +0.06 (0.099) | +0.09 (0.005) | **+0.11 (0.001)** | +0.11 (0.001) | yes / yes |
| `ecy-trend` | `6040` | +0.21 (0.040) | +0.03 (0.414) | +0.05 (0.316) | +0.20 (0.042) | +0.20 (0.043) | no / yes |
| `ecy-tilt` | `6040` | +0.08 (0.002) | +0.03 (0.235) | +0.06 (0.015) | **+0.09 (0.000)** | +0.08 (0.001) | no / yes |
| `real-tilt` | `6040` | +0.05 (0.191) | +0.02 (0.358) | +0.02 (0.229) | +0.05 (0.155) | +0.05 (0.161) | no / no |
| `term-tilt` | `6040` | -0.03 (0.917) | -0.05 (0.881) | -0.04 (0.776) | -0.04 (0.920) | -0.03 (0.897) | no / no |
| `cape-tilt` | `6040` | +0.02 (0.274) | -0.02 (0.627) | -0.02 (0.627) | +0.02 (0.202) | +0.02 (0.202) | no / no |
| `infl-regime` | `6040` | +0.00 (0.442) | +0.03 (0.243) | +0.03 (0.243) | +0.01 (0.332) | +0.01 (0.332) | no / no |
| `6040-sma10` | `6040` | +0.10 (0.182) | +0.03 (0.384) | +0.03 (0.393) | +0.09 (0.216) | +0.09 (0.216) | no / no |
| `xmom` | `6040` | +0.10 (0.232) | +0.00 (0.497) | +0.01 (0.470) | +0.11 (0.196) | +0.11 (0.196) | no / no |
| `tsmom12-m` | `6040` | +0.12 (0.166) | -0.03 (0.642) | -0.03 (0.656) | +0.09 (0.228) | +0.09 (0.228) | no / no |

Sharpe levels (train): `ecy-trend` 0.62 / 0.46 / 0.48 / 0.59 / 0.59; `tsmom12-m` 0.53 / 0.40 /
0.39 / 0.48 / 0.48; `6040` 0.41 / 0.43 / 0.43 / 0.39 / 0.39 (same column order). Max drawdown
of `ecy-trend`: 19% (`orig`), 15% (a), 24% (b) against `tsmom12-m`'s 19%, 15%, 24%. Decades
ahead of 60/40 (train): `ecy-trend` 3 of 6 (b), 4 of 6 (b-lag12), 2 of 4 (a).

Split of the (b) run at 1953-04 (descriptive, not logged): `ecy-trend` against `tsmom12-m`
+0.13 (p 0.017) in 1927-01..1953-04 and +0.09 (p 0.005) in 1953-05..1989-12; the same split of
invest-1's own run gives +0.08 (p 0.122) and +0.09 (p 0.005), and of `orig-bills` +0.13
(p 0.017) and +0.09 (p 0.005). The pre-1953 part of the edge got larger because the bond sleeve
left both rules, not because the yields lost their look-ahead: with bonds as bills,
`tsmom12-m`'s own gain over 60/40 before 1953 drops from +0.30 to +0.23, while `ecy-trend`'s
moves only from +0.38 to +0.35 (`orig-bills`) / +0.36 (b).

Out of sample 1990-2025 under the rescored inputs (only the yield percentiles' reference
history differs from invest-1): `ecy-trend` against `tsmom12-m` +0.04 (p 0.136, (b); 0.231,
(a)) against invest-1's +0.04 (p 0.128); `ecy-tilt` against `6040` +0.06 (p 0.155) and +0.05
(p 0.229) against +0.06 (p 0.153).

## Status lines (card rules)

- **`ecy-trend`: still parked (unchanged).** Survives (a) (+0.06, p 0.099) and (b) (+0.11 >=
  +0.045, p 0.001), and (b-lag12) (p 0.001). The (a) survival is at the edge of the bar.
- **`ecy-tilt`: parked, unchanged-but-weaker.** Survives (b) and (b-lag12), not (a); the
  window check points to the shortened signal history, not to look-ahead.
- **Others: dead, unchanged.**
- **invest-1's verdict: unchanged** ("no slow signal passed"; nothing adds to the trend rule
  out of sample).

## How sure

- This removes one doubt; it adds no new years. The train evidence is still 63 years of one
  market, about 6 independent decades, with a bootstrap of 2,000 draws per comparison. Out of
  sample, the edge over the trend rule remains unproven (p 0.13-0.23).
- The (a) result rests on about 27 years in which the yield tilt acts (1963-1989): low power;
  its p 0.099 could as easily have been 0.12, and the bootstrap's own Monte Carlo SE at p near
  0.10 with 2,000 draws is about 0.007, so the draw count alone could put it on either side.
- (b)'s +0.11 against the trend rule is two changes at once: bonds out before 1953 and the yields
  de-interpolated. `orig-bills` separates them: the yields' share is < 0.01 (+0.108 to +0.110).
- (b) cannot say whether the bond sleeve's timing helped before 1953: bonds are bills there.
- Six scheme-period sets were run on the same years (66 rows). They are robustness checks of fixed
  rules, not new variants, so they do not add to the selectable try count; a reader who counts
  them as tries should note that none could turn the verdict into a pass.

## Deviations from the card

- invest-1's loader takes the last-sorted folder under `<cache>/yahoo-1d`, which is now another
  lane's folder (`combo2-spgsci`) without `^GSPC`. The first launch failed in `load()` before
  any number or row. The run used `GRIMSTRADE_DATA` pointing at a local view of the cache that
  holds only `shiller`, `french`, `<P8>` and `yahoo-1d/2026-11-12` (symlinks); `orig`
  reproduces invest-1's train table exactly, so the inputs are the same. `invest1.py` is not
  changed.
- Not on the card, descriptive and not logged: the `orig` reproduction run, the `orig-bills`
  control (added after review) and the train split at 1953-04 (like invest-1's decade table).
- The card's header says it was written "~12:45 UTC"; its commit (0fb59df) is from 12:37:44 UTC,
  still before any number.
- (a-win) is named `orig-win53` in the tables.
- Checked in passing: Shiller's E is a straight line between quarter ends in every era (220 of
  220 quarters before 1926) and not between Januaries (3 of 55 years), so invest-1's 6-month
  earnings lag covers its interpolation.

## Follow-ups

- DEEPER: which input carries `ecy-trend`'s train edge (CAPE yield, 10-year inflation, the bond
  yield, the trend overlay), each frozen in turn on the (b) inputs; if the yield adds nothing, a
  simpler `cape-infl-trend` would be the rule to park instead.
- DEEPER, owner data: a clean monthly US long-bond yield 1919-1944 (publisher D US long-term government bond yield (P15 m), manual
  download only) would let the bond sleeve back into 1927-1953 for a full (b).
- WIDER: the same "is the series interpolated before date X" check for every other annual-
  to-monthly series a scored record used, if smooth-screen-1 (#246) left any out.
