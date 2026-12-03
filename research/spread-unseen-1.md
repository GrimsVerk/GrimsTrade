# spread-unseen-1: the own term spread on unseen samples: JP 1986-2024 passes every condition, US 1952-1990 misses t (W79 fails, t +1.70 / +3.16)

Lane `spread-unseen-1` (WIDER), 2026-12-03 (UTC, from about 08:24). Follow-up of tp-country-1
(#330): "WIDER: a carded time-series term-spread gate on unseen data (JP zeros, US
McCulloch-Kwon 1946-1991)". Branch `spread-unseen-1` (from `main` 34559b9), PR into `main`.
Research only: fake money, keyless cached data (zc-widen-1's and zc-curve-1's caches, no
download, 0 bytes), no change to the gym, the daily runner or the live strategies. Train only: no
curve after 2025-09.

- Card [`cards/spread-unseen-1.md`](cards/spread-unseen-1.md), pushed before any number (9b8b39f,
  08:26 UTC).
- Code `research/lib/spreadunseen1.py` and offline tests `tests/test_spreadunseen1.py` (3)
  pushed before the dry run (08fc382).
- Dry run [`results/spread-unseen-1-dry.md`](results/spread-unseen-1-dry.md) (commit a2eef06,
  made before the real run; its first push failed on a transient error and the retry reached
  origin a few seconds after the real run had started). Every design check held. One real run:
  [`results/spread-unseen-1.md`](results/spread-unseen-1.md) (7869957). After it only line
  lengths changed in the code (ruff); both results files were byte-identical on a rerun.

## Design (the card's)

- **Dose** S(m) = y10(m) - y1(m), own country, zero yields (continuous, month-end): US
  McCulloch-Kwon (zc-widen-1's splice), JP MoF par bootstrapped to zeros (zc-widen-1).
- **Outcome**: own 10-year zero's monthly excess over cash (US the 1-month zero, JP the 1-year
  zero: MoF quotes nothing shorter), summed over m+2 .. m+13, percent.
- **Rows**: US 1952-01 .. 1990-01 (457), JP 1986-07 .. 2024-08 (458). OLS y ~ 1 + S, NW t 18 lags.
- **Gate** per country: b > 0, t >= 2, rank <= 2 of 41 shifted (k 25..103 odd, all clean) and of
  41 IAAFT (gating if acf1 >= 0.8). **W79 passes only if both countries pass** (two single
  series with 43 common months; no panel, so no #284 S kill). Kill-only.

## Dry run

US: dose from 1946-12, S mean 0.60 pp (SD 0.94), y mean 0.55% (SD 11.7); acf1 of S 0.917 (IAAFT
gating); shifted fits keep 91-100% of rows; #272 regime line n/a (no row after 2008). JP: dose
from 1986-07, S mean 0.96 pp (SD 0.74), y mean 2.93% (SD 6.1); acf1 0.976 (gating); shifted fits
keep 78-95% of rows; **#272 regime line FLAG (easy side)**: dose post-2008 -1.02 SD, outcome
-0.45 SD, r_break +0.110.

## Gate W79 `term-spread-unseen`: fails (US fails, JP passes)

| Country | b (% / 12 m per pp) | per SD | NW t | rank shifted | rank IAAFT | verdict |
|---|---:|---:|---:|---:|---:|---|
| **US** 1952-01 .. 1990-01 | +3.42 | +3.20 | **+1.70** | 1 / 41 | 7 / 41 | **fail** (t < 2, IAAFT rank) |
| **JP** 1986-07 .. 2024-08 | +3.46 | +2.55 | **+3.16** | 1 / 41 | 1 / 41 | pass |

Nulls. US: shifted t median -0.46, SD 0.61, none past |2| (all 40 negative from k 25 to k 97,
lowest -1.97 at k 33; S is mean-reverting: rho_k -0.22 at k 49, -0.16 at k 73); IAAFT median
-0.04, SD 1.22, 7% above +2. JP: shifted median +0.44, SD 0.52, none past |2| (rho_k +0.47 at
k 25); IAAFT median +0.20, SD 1.67, 20% above +2 (a slow dose with acf1 0.976: the surrogate
family is wide, and the true t still ranks first).

| Shown cell (not gating) | US b | US t | JP b | JP t |
|---|---:|---:|---:|---:|
| 1. Outcome m+1 .. m+12 | +3.53 | +1.85 | +3.70 | +3.41 |
| 2. Dose y5 - y1 | +5.82 | +2.39 | +5.91 | +4.29 |
| 3a. First half (US 1952-1970, JP 1986-2004) | -0.36 | -0.22 | +3.39 | +1.64 |
| 3b. Second half (US 1971-1990, JP 2005-2024) | +4.08 | +1.73 | +2.39 | +2.05 |
| 4. + c12 (own past 12-month excess) | +5.25 | +2.89 | +4.14 | +3.43 |
| 5. One month (m+2), NW 3 | +0.21 | +0.85 | +0.47 | +2.85 |
| 6. JP without rows 1986-07 .. 1990-12 | | | +3.36 | +4.07 |
| 8. US excess over the 1-year zero (JP's cash) | +3.31 | +1.66 | | |
| 7. Two-country stack (dummy, NW 18 on month sums, 915 rows) | +3.43 | +2.62 | | |

## Reading

**W79 fails, on the US leg.** On McCulloch-Kwon zeros 1952-1990 (the literature's own sample,
an independent zero fit) the spread's slope has the predicted sign and the size the literature
reports (about 3.4% over a year per pp), but NW t +1.70 and the IAAFT rank 7 of 41 miss the
gate. The US effect sits in 1971-1990 (t +1.73); 1952-1970 has none (-0.22), when the spread
moved little. The shown cells that clear 2 (y5 - y1 +2.39, + c12 +2.89) are post-gate variants
and cannot change the verdict.

**JP passes every per-country condition**: t +3.16, first of 41 shifted calendars and first of
41 IAAFT surrogates; both halves are positive (+1.64, +2.05) and dropping the bubble years
raises t to +4.07. Two caveats keep this from being more than a lead: the #272 regime line
flags JP (the spread and the bond excess both fell after 2008, the side that favours b > 0;
descriptive, never a kill), and the JP cash leg is the 1-year zero (the dose's own short end),
so outcome and dose share y1. It is the third zero-curve sample (after tp-country-1's post hoc
CA / CH / GB / US 1995-2024 cells) where the own spread predicts the own long bond's excess
return, and the first where a carded gate's per-country conditions all held.

The conjunction was the card's choice (stricter than either leg; one claim, one gate). It
decides the verdict: under a JP-only gate this would have been a kill-only pass. That is noted,
not acted on: the card fixed the rule before the numbers.

**Tradable edge: low prior, unchanged.** In-sample time-series predictability of bond excess
returns by the spread is a forty-year-old finding; the TLT book timed by the spread (`ts-carry`)
is dead, and nothing here addresses costs, the book's slots, or post-2025 data.

## Guess against result

US t +1.5 to +4.0 (**right**, +1.70); JP t 0 to +3.0 (**wrong**, +3.16, just above); IAAFT
gating in both (**right**); shifted family leaning positive, median > +1, in both (**wrong**:
US -0.46, JP +0.44); W79 pass 10% (no pass; most likely failure "a rank above 2 in at least one
country": **partly right**, US failed on t and the IAAFT rank).

## Caveats

- 12-month overlapping outcomes on a persistent dose: NW t at 18 lags with 457 rows is
  oversized in this setting (the repo's size work: nw-fixedb-1, common-dose-size-1); the placebo
  ranks are the yardstick, and JP's held.
- McCulloch-Kwon before 1985-08 treats callable bonds as non-callable (the source's caveat); its
  10-year zero is a fit to few long bonds in the 1950s.
- JP's 10-year zero starts 1986-07 and rests on MoF constant-maturity yields bootstrapped as par
  (zc-widen-1); its 0.5-year point is flat at the 1-year yield.
- The US sample is not unseen by the field (Fama-Bliss, Campbell-Shiller): only by this repo.

## Count

W79 counts under **`ts-carry`'s mechanism** (the card's call, as W76 and W78): **127 mechanisms
(unchanged), 29 tested by a strategy, none passed; 78 gates (main's 77 plus W79), five kill-only
passes (W32, W36, W45, W53, W73), each killed by its replication; family bar p < 0.10 / 127 =
0.00079.** Two `tries.md` rows (dry run note, real run screen).

Do not redo: the own 10y - 1y zero spread predicting the own 10-year zero's excess return
(m+2..m+13, NW 18) on US McCulloch-Kwon 1952-1990 or JP bootstrapped zeros 1986-2024.

## Data size

No new download (0 bytes): zc-widen-1's McCulloch-Kwon files and zc-curve-1's MoF file. 2 x (1 +
40 + 40) fits plus 16 shown cells; seconds.

## Follow-up ideas (not run)

- **WIDER (data)**: the same carded rule on the other unseen zero samples in the cache: GB BoE
  1970-01 .. 1994-12 (tp-country-1 used GB from 1995) and JP 1974-09 .. 1986-06 with y5 - y1 on
  the 5-year zero (the 10-year starts 1986-07). Low prior that either changes anything: they
  would show whether the JP leg's pass recurs or the US leg's miss does.
- **DEEPER (methods)**: a single-series size check for this design (NW 18 on 12-month overlap,
  persistent spread, ~460 rows) under IAAFT and AR(1) null doses, to put the US t +1.70 and the
  JP t +3.16 on a calibrated scale (the IAAFT family here is only 40 draws).
- **DEEPER (method, from the result)**: the conjunction rule (both countries must pass) as a
  convention for multi-sample single-series gates: write down when a lane may card it instead of
  a panel, since here it alone decided the verdict.
