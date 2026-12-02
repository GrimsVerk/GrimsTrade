# conformal-1: an adaptive-conformal loss cap against own-vol sizing

Lane `conformal-1`, 2026-12-02 (UTC). Branch `conformal-1`, PR #251. Research only: fake money,
cached keyless data (no download; the six's price cache copied from the ownvol-anatomy-1
worktree, 32 MB, git-ignored; French daily factors from the local cache), no change to the gym,
the daily runner, the scoreboard, the workflows, the live strategies or the `own_vol_70` paper
book. Nothing after 2025-10-31 read; the held-out year untouched. Card (pushed before any
number, not amended): [`cards/conformal-1.md`](cards/conformal-1.md). Tables:
[`results/conformal-1.md`](results/conformal-1.md) (+ `.json`). Code: `lib/conformal1.py`;
tests `tests/test_conformal1.py`. New to the record: `grep -il conformal research/` found
nothing before this lane.

## The answer on one screen

**Dead by the card's kill rule (K1 and K2).** Sizing `tsmom12` so that an adaptive-conformal
(ACI, Gibbs and Candes 2021) upper bound on next week's loss, times the share, stays under a
1.5% weekly cap does **not** give fewer cap breaches or a shallower worst drawdown than own-vol
at the same average exposure. On the six, 1997-02..2025-10 (`aci-main`, alpha 0.10, gamma 0.005,
mean share 0.77) against the weekly own-vol twin matched to the same share:

| Six, 1997-02-01..2025-10-31 | `aci-main` | Own-vol twin, same share | `own_vol_70` (frozen, share 0.66) | Fixed share 0.77 |
|---|---:|---:|---:|---:|
| Cap breaches (weeks with book loss > 1.5%) | 112 of 1,500 (7.5%) | 109 (7.3%) | 80 (5.3%) | 151 (10.1%) |
| Worst drawdown | 19.8% | 17.2% | 15.4% | 27.9% |
| Sharpe | 1.059 | 1.059 | 1.014 | 0.918 |
| d, `aci-main` minus it (SE) | | -0.000 (0.027) | +0.045 (0.039) | +0.141 (0.080) |

- K1 (breaches at least 20% fewer than the twin's): 112 against 109, **fails**.
- K2 (worst drawdown at least 1 point shallower): 19.8% against 17.2%, 2.6 points *deeper*,
  **fails**.
- K3 (Sharpe not worse by more than one SE): d -0.000, SE 0.027, holds.

The independent US market 1930-07..1993-12 (US-A, not needed for the verdict) points the same
way: breaches 260 against 258, worst drawdown 30.7% against 27.9%, d +0.004 (SE 0.021). On
1994-2025 (US-B, shown) d is -0.022 (SE 0.013). **Nothing changes anywhere; the conformal
quantile adds nothing that the volatility forecast does not already give.**

## Why (descriptive, post hoc)

- **The bound is calibrated on average and fails exactly where it was meant to help.** The ACI
  bound on the sleeve's next-week loss missed 9.7% of weeks on the six (9.9% US-A, 10.0% US-B)
  against the 10% target, inside Gibbs and Candes' deterministic bound everywhere. In the weeks
  of the fixed fast crashes it missed 21% (six; 34 weeks), 27% (US-A; 22 weeks) and 38% (US-B;
  34 weeks), 2-4 times the target. Static split conformal (gamma 0) missed the same crash weeks
  (21%, 27%, 41%).
- **ACI reacts after the miss, which in a fast crash is after the fall.** A miss moves the
  target level by gamma x 0.9 = 0.0045. Over 1997-2025 the ACI quantile moved within 0.76..1.34
  (5th..95th percentile; sd of log q 0.17) against 1.01..1.20 for the static one. In 1987 it
  was 1.10 before the peak, 1.34 at the trough and 1.29 eight weeks later; in 1998 1.19, 1.42,
  1.36. So it cuts the share *after* the trough, into the rebound, which is why its drawdowns
  are not shallower. The quicker step (gamma 0.02) moves q more (sd of log q 0.30-0.35) but does
  no better: six breaches 108, drawdown 17.8%, d -0.025 (SE 0.028) against its twin; US-B d
  -0.071 (SE 0.029).
- **The rest of the rule is own-vol.** Share = min(1, C / (q x sigma52 / sqrt 52)) is own-vol's
  min(1, k / sigma52) with k = C sqrt 52 / q. With q nearly constant the two books are the same
  (Sharpe 1.059 both; `aci-main` against `aci-static` d -0.002, SE 0.021). What varies, q, is
  noise around the volatility forecast at best.
- **What does work is volatility sizing itself, as known.** Against a fixed share at the same
  exposure, every volatility-sized book leads on the six (+0.14, SE 0.08) and on US-A (+0.10,
  SE 0.04; aci-a05 +0.14, SE 0.06) and is about even on US-B (+0.003, SE 0.047), with far fewer
  breaches and shallower drawdowns (six: 27.9% for fixed against 17-20%). That is own-vol's
  known risk channel (#172), not a conformal effect.

## Robustness (stated on the card, not deciding)

| Six, S | Share | Breaches | MDD | d against its twin (SE) |
|---|---:|---:|---:|---:|
| `aci-g02` (gamma 0.02) | 0.77 | 108 against 110 | 17.8% against 17.2% | -0.025 (0.028) |
| `aci-a05` (alpha 0.05) | 0.58 | 58 against 59 | 13.1% against 10.7% | +0.003 (0.030) |
| `aci-main-lag2` (one more day of delay) | 0.77 | 112 against 108 | 20.0% against 17.4% | -0.002 (0.027) |

No setting gets fewer breaches by the 20% the card asked for, and every one has a deeper
worst drawdown than its twin. The extra day of delay changes nothing; but D+2 is a Sunday, so for the ETFs and the French
index after 1952 (no weekend sessions) it adds no delay at all (the US-B lag-2 rows equal
`aci-main`'s): lag-2 tests a one-day delay only for the coins and pre-1952 Saturday sessions.

**Fast crashes** (book total return in the window, from the tables): six 2020 -16.5%
(`aci-main`) against -14.3% (twin) and -12.7% (`own_vol_70`); 1998 -9.4% against -11.9% and
-8.6%; US-A 1987 -19.6% against -20.6% and -16.7%. Mixed, small, one history each. The protocol's
2008 and 2022 windows: six -2.7% / -5.4% (`aci-main`) against -2.7% / -4.3% (twin).

## Side observation (post hoc, not a try, not deciding)

The weekly own-vol twin at share 0.77 has Sharpe 1.059 on the six against `own_vol_70`'s 1.014
(monthly resets, share 0.66): d +0.045 (SE 0.029). On US-A it is -0.013 (SE 0.032), on US-B
+0.006 (SE 0.022). Weekly instead of monthly own-vol resets look like noise too; the comparison
also mixes exposure (0.77 against 0.66). Not a lead.

## Card against run (deviations)

- The card's header says "written ~13:05 UTC"; it was pushed at 12:45:35 UTC (before any
  code or number). The twin's k is solved on the full scored window S to match the conformal
  book's realised mean share: an in-sample comparator level, as the card states.

- None in the data, rules, settings, cap, windows, measures or kill rule.
- Windows came out as the card's start rule gave them: six S = 1997-02-01 (own-vol's k first
  solved; ACI's 52 scores were in by then), US-A = 1930-07-01..1993-12-31. US-A therefore does
  not cover the 1929 crash (both rules were in warm-up then).
- The card asked for a test that the overlay reproduces `riskmenu_run.mix`. The unit tests check
  the overlay's cost, drift and keep rules on a small example without importing the risk-menu
  chain (research imports leaking into the runner tests broke main before, #247); the exact
  reproduction was checked on the real six instead: this overlay's `own_vol_70` against
  `riskmenu3_run.vt_expanding`, max daily gap 1.7e-21 (`conformal1.repro_check`).
- The cap C = 1.5% was set from own-vol's published k (0.084, whole train window: a level
  look-ahead, disclosed on the card). It gave a mean share of 0.77, not 0.70, because the
  sleeve's weekly score quantile ran below the normal 1.28 (median q 1.00 on the six). The twins
  are matched to the realised share, so this does not touch the verdict.
- No week sent a book to cash (the ACI level never reached 0: minimum 0.079 at gamma 0.005,
  0.016 at gamma 0.02 on US-A).

## Counts

42 rows in `tries.md`: 1 `variant` (`aci-main@six-S`), 10 `baseline` (the six's twins, fixed
shares, `aci-static`, `own_vol_70` re-scored on S), 31 `robustness` (the three robustness
settings on the six and every US-A and US-B book). The project bar (`research/register/BAR.md`:
N_eff 510, z >= 4.70) is not approached and was never in reach; `register/BAR.md` not edited.

## Caveats

- One history per data set; drawdowns and breach counts carry no standard error. The breach
  difference (112 against 109) is far inside any plausible noise; the card's 20% margin was
  set so that a tie fails.
- Only one score (realised loss / own-vol's own 52-week sigma) and one horizon (a week) were
  tried, by design. A faster forecast in the score (e.g. a 10-day EWMA) or a daily horizon would
  be a different rule; the crash-week misses suggest the problem is the forecast's speed, which
  ACI cannot fix because it learns only from misses.
- The US sleeve is a paper `tsmom12` on an index with fills at the signal's close (protocol
  caveat for indexes), the same for every book.

Later check (vol-reset-1, PR #263, 2026-12-02): weekly minus monthly sigma52 own-vol with k
rule, share, lag, band and costs held equal: US 1930-1993 +0.002, pooled-41 -0.006, six -0.009:
no effect.

Later check (kfair-1, PR #267, 2026-12-02, methods check): with the weekly twin's k re-solved
monthly from past sigmas (target still aci-main's share), the twin loses 0.047 Sharpe (SE 0.023)
on the six and `aci-main` is 0.047 ahead (SE 0.038), but the twin then runs at a lower share
(0.72 against 0.77) and wins K1 (112 against 99 breaches) and K2 (19.8% against 14.6%) by more:
the verdict stands.
