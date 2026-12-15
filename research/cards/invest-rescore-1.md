# Card invest-rescore-1: invest-1's train period without the interpolated yields

Lane `invest-rescore-1` (DEEPER), written 2026-12-02 ~12:45 UTC, **before any number of this
rescore was computed**. Seen so far: invest-1's published record and tables
(`research/invest-1.md`, `research/results/invest-1.md`), smooth-screen-1's finding (PR #246,
`research/smooth-screen-1.md` on its branch) and data-long-2's note on Shiller's bond series.
Research only: fake money, cached keyless data (no fetch), no change to the gym, the runner or
the live strategies. The protocol's held-out year (2025-11..2026-11) is not loaded (invest-1's
loader stops at 2025-10).

## Why

smooth-screen-1 found that Shiller's 10-year yield column before 1953-04 is a straight line between
January values (acf(1) of monthly changes +0.92, 92% of steps equal to the previous one).
data-long-2 had documented it on 2026-11-18, after invest-1 ran (2026-11-13). invest-1 built,
from that series, the monthly bond return and the yield inputs of `ecy`, `term`, `real`, the
bond `mom12` / `sma10` and `xmom` in its train period 1927-01..1989-12. A yield read at month t
already moves toward next January's value, and the bond return of t+1 lies on the same line:
look-ahead in about 26 of the 63 train years.

invest-1's verdict ("no slow signal passed") cannot flip: a pass also needed the clean
1990-2025 sample, which uses month-end `H.15 RIFLGFCY10_N.B`. What can change is the train evidence behind
"`ecy-trend` parked, not dead": train Sharpe 0.62 against `tsmom12-m`'s 0.53, **+0.09, p 0.002**
(and `ecy-tilt` +0.08 against 60/40, p 0.002).

## Question

Without the interpolated yields, does each invest-1 rule keep its train evidence (excess-Sharpe
gain and paired bootstrap p against `6040` and against `tsmom12-m`)? Above all `ecy-trend`
against `tsmom12-m`.

## Method: invest-1's code unchanged, only the data input

Everything runs through `research/lib/invest1.py` as committed: `load()`, `signals()`, the
rules (`BASELINES`, `VARIANTS`), `simulate()` (10 bps per side), `sharpe_m`, `max_dd`, and
`pval` (paired stationary block bootstrap, mean block 24 months, 2,000 draws, seed 0,
one-sided). A new script `research/lib/investrescore1.py` imports it, takes `load()`'s `Raw`,
replaces only `y` (10-year yield) and `B` (bond return) as below, and calls the same functions.
Stocks (French), T-bills (French RF), CPI, P and E are untouched.

Two ways, plus one sensitivity and one window check:

**(a) `post53`: bonds and yield signals only from 1953-04.** `y` = NaN before 1953-04 (from
1953-04 Shiller's monthly 10-year yield as before, `H.15 RIFLGFCY10_N.B` month-end from 1962 as before). `B` =
`bond_returns(y)`, so the first bond return is 1953-05. Train window for **every** rule:
return months 1953-05..1989-12 (36.7 years). Consequences, stated now: `ecy`, `term`, `real`
start in 1953-04, so their expanding percentile has its own history only from then and stays
0.5 (plain 60/40) until 120 months exist, i.e. the yield tilts are 60/40 until 1963-04; the
bond `mom12` starts in 1954-05 (sleeve held until then, invest-1's rule for missing data). The
yield signals therefore act over about 27 years (1963-1989): low power, a failure here may be
power rather than absence.

**(a-win) window check, not a correction:** invest-1's original inputs on the same window
(1953-05..1989-12). The returns in this window are clean; only the percentile reference
history (and the bond `mom12` of 1953-54) still reach back into the interpolated years. Set
against (a), it shows how much of any change is the shorter window and how much the data.

**(b) `jan-points`: 1927-1953 with the January yields only.** Before 1953-04, `y` at month t
is Shiller's 10-year yield of the **January of t's year** (known at the end of January, the decision of
that month on: signals update once a year). From 1953-04 on, `y` is unchanged. Bond returns:
no cached monthly US long-bond series before 1953 is free of the interpolation (checked:
P8 `H.15 RIFLGFCY10_N.M` and publisher A 10-year government bond yield (MEI IRLTLT01; P8 copy) start 1953-04, publisher B Treasury bill rate (P8 copy) only from 1950-01 and at a
much lower level (1.09% in 1950-01, so not a 10-year yield); publisher D US long-term government bond yield (P15 m) was never cached and publisher D's data host forbids scripts; JST and
Damodaran are annual, and spreading an annual return over months is interpolation again). So
**bonds are excluded before 1953**: for return months through 1953-04 the bond sleeve earns the
T-bill rate (`B` = RF), in every rule alike (`6040` is 60% stocks / 40% bills there). From
1953-05, `B` = `bond_returns(y)` as in invest-1. Train window 1927-01..1989-12, as in invest-1.
Before 1953 this measures the signals' stock timing and stock/cash tilt, not any bond view. The
bond `mom12` of the cash sleeve is positive, so the sleeve is "held" (in bills) pre-1953.

**(b-lag12) sensitivity:** as (b), but the January point of year Y is used only from the end
of December of Y (as if Shiller's January anchor were an annual average of Y, known at year
end). Shiller does not document which point in the year his pre-1953 values (from Homer)
refer to; if they are annual averages, (b) still carries up to 11 months of look-ahead and
(b-lag12) does not.

**Also run, not decisive:** the OOS period (1990-01..2025-10) under (a) and (b). invest-1's
OOS had no look-ahead (the percentile history only reaches into the past); under (a) and (b)
the yield percentiles get a different reference history, so the OOS numbers can move a
little. Shown so the status line uses the same signal definition in both periods.

Each (scheme, rule, period) is one `tries.md` row of kind `robustness`, idea
`invest-rescore-1`, variant `<rule> @<scheme>`, same columns as invest-1's rows: (a) 11
train + 11 OOS, (a-win) 11 train, (b) 11 train + 11 OOS, (b-lag12) 11 train = **66 rows**.
Each configuration is run once; nothing is tuned.

## What counts (fixed now)

For each rule and scheme: excess Sharpe, gain against `6040` and against `tsmom12-m`, their
one-sided p (invest-1's `pval`), max drawdown, train decades ahead of `6040` inside the window.

A rule's train evidence **survives** a scheme if its gain is > 0 and p < 0.10 against the same
comparator invest-1 used for the claim (`ecy-tilt`: `6040`; `ecy-trend`: `6040` and
`tsmom12-m`; the others: `6040`, where they were already dead).

**New status line for `ecy-trend`** (from its train test against `tsmom12-m`; original
+0.09, p 0.002):

- **still parked (unchanged):** survives in both (a) and (b), and the gain in (b) is at least
  +0.045 (half the original).
- **unchanged-but-weaker (stays parked, evidence weaker):** survives in exactly one of (a) and
  (b); or in both with the gain in (b) below +0.045; or (b) survives and (b-lag12) does not.
- **dead:** survives in neither (a) nor (b). With OOS p 0.13 and the ETF check -0.03 (invest-1),
  nothing would then support it.

The same reading is given for `ecy-tilt` against `6040` (original +0.08, p 0.002). invest-1's
"no pass" verdict is restated, not re-decided: it rested on the OOS bar, which this rescore
does not change.

## Kill rule and limits

- If any scheme cannot be run with invest-1's functions unchanged (only the data input), stop
  and say so instead of editing `invest1.py`.
- About 10 independent decades in all; (a) has about 3.7 train decades and the yield tilts act
  for under 3 of them. A non-survival in (a) alone is weak evidence.
- Bonds pre-1953 are cash in (b), so (b) cannot say whether the bond sleeve's timing helped in
  1927-1953; no clean monthly source for that is cached.

## Outputs

`research/lib/investrescore1.py`, `research/results/invest-rescore-1.md`,
`research/invest-rescore-1.md` (record), 66 `tries.md` rows, a test that the January-point and
post-1953 inputs use no yield after the decision month, and a one-line forward pointer at the
end of `research/invest-1.md` (old text unchanged; precedent: the "Later correction" line in
`parked-gates-1.md`).
