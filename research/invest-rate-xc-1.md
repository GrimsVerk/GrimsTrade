# invest-rate-xc-1: a high investment rate came before slightly lower equity returns in 16 countries, 1880-2020, but far too weakly to pass; IX1 (W125) fails, W48's mechanism stays dead

**Verdict: FAIL (dead).** The predicted sign holds (b < 0), but DK t is -1.31, the calendar rank
5 of 41 and the shared-phase percentile 17.2%: three of the six kill-only conditions are missed.
It counts as +1 gate under W48's mechanism, no new mechanism (lead's rulings 1 and 3; CoS
condition 2).

Lane `invest-rate-xc-1`, 2026-12-09 UTC, branch `invest-rate-xc-1`, PR #512. Card
`research/cards/invest-rate-xc-1.md`, pushed in cee01b48 (03:38:56 UTC) with the power figures
and the guard check, **before any outcome number**. The run code and tests were pushed in
afe0f12f (03:40:40 UTC), the single real run started at 03:40:46 UTC, and its results were pushed
in 5b5c6d2c (03:41:21 UTC). Results: `research/results/invest-rate-xc-1.md`. Source: ideas-triage-3,
rank 1.

## In plain words

- The question: in years when a country invests more of its GDP than in its own previous decade,
  are its stock returns over bills lower in the next full year (Cochrane 1991)? Tested on 16
  countries of the Jorda-Schularick-Taylor database, 1,585 country-years, 1880-2020, net of year
  effects (the world cycle), country effects and past returns.
- The answer: the sign is the predicted one almost everywhere (14 of 16 countries alone, both
  halves, every shown cell), but the effect is small: one SD of the dose (2.9 points of GDP)
  goes with about 0.6 percentage points lower log excess return the next year, t -1.31. Five of
  the 40 earlier-dose calendars give a more negative t, and 17% of the shared-phase surrogates
  do. That is consistent with no effect, or with a small one this test cannot separate from
  noise.
- The guard did its job: at IR 0.30 the design had 83% power (W48's best was 19%), so an
  in-sample paper-size effect would probably have shown. **Post hoc, not a test:** the t
  corresponds to an IR of about 0.09 (1.31 x 1.08 / sqrt(226)), in the range where the design
  had about 10% power. A fail here says "no paper-size investment-return link in the long panel",
  not "no link at all".
- The mechanism now has three dead gates (W48, W101, IX1). No re-run.

## Design (as the card fixed it)

Dose d(i, t) = 100 x (iy(i, t) minus the mean of its latest 10 kept values in t-15 .. t-1, at
least 8), trailing only; war, closure, hyperinflation and interpolated years left out of the dose
and its mean. Outcome ln(1 + eq_tr) - ln(1 + bill_rate) of year t+2 (the first full year after
the dose is published). Controls of t+1: own excess return, its 3-year sum, eq_dp. Country and
year effects, pooled OLS, Driscoll-Kraay t by year, 2 lags. Predicted b < 0. Rule (b) out of
scope (annual panel with year effects).

Data: Jorda-Schularick-Taylor Macrohistory Database R6 (CC BY-NC-SA 4.0; Jorda, Schularick and
Taylor 2017, "Macrofinancial History and the New Business Cycle Facts", NBER Macroeconomics
Annual 31), read from the cache; never committed; statistics only.

## Results

| Item | Value |
|---|---|
| Rows; countries; outcome years | 1,585; 16 (AUS BEL CHE DEU DNK ESP FIN FRA GBR ITA JPN NLD NOR PRT SWE USA); 125 (1880-2020) |
| **b, DK t** | **-0.00211 log excess return per pp of GDP (-0.0060 per SD 2.87 pp); t -1.31** |
| Earlier-dose calendars k 5..44 | rank 5 of 41 (most negative = 1); shifted median -0.14, SD 0.91, 5-95% -1.71 .. +1.16; rows 1,400 (k 5) .. 879 (k 40) |
| #284 shared-phase null (1,000 draws, seed 4801) | true t at percentile 17.2; null 5% quantile -2.48; 95% quantile of abs(t) 2.81; median -0.01 |
| Halves (outcome years <= 1950 / >= 1951) | b -0.00337 t -1.60 (568 rows) / b -0.00144 t -0.57 (1,017 rows) |
| Without suspect periods | b -0.00290, t -1.89 |

Kill-only conditions: 1 b < 0 met; 2 t <= -2 **missed**; 3 calendar rank <= 2 **missed** (5);
4 shared-phase **missed**; 5 halves b < 0 met; 6 without suspect periods b < 0 met.

Shown cells (not gating; t values): no controls -1.52; country effects only -2.58; CPI-deflated
real total return -1.87; dose one year fresher (look-ahead) -1.14; without the US -1.11; outcome
years >= 1950 -0.52; dose years 1946-1950 out -1.51; per-country b < 0 in 14 of 16; Cochrane's
undemeaned level (not as known) -1.97; DK 4 lags -1.32; bond excess return as outcome -2.89;
dose winsorised at 1/99% -1.09.

Notes on the shown cells (post hoc, not tests): without year effects the t reaches -2.58; the
world investment cycle and world returns then enter, which is the common-cycle confound the year
effects were put in to remove (the card's design choice, fixed before any number). The bond
excess return (t -2.89) is a different outcome, not a gate; the card's do-not-redo note forbids
turning it into one after the fact. The effect is weaker after 1950 (t -0.52), where national
accounts are closest to what was known at the time.

## Power and the guard (from the card, before any number)

Analytic power (ideas-triage-3's method), N_eff 226 (1,585 rows, dose acf 0.750): IR 0.15 0.13,
IR 0.30 0.83, IR 0.50 1.00. Best earlier gate of the mechanism at IR 0.30 (family-bar t, gate-power-2):
W48 18.8%, W101 12.8%. Guard: 0.83 >= 0.70 and >= 2 x 18.8%: passed. (Re-check, gate-power-custody
2026-12-09: W48's row is held, built from a P8-origin read after #406; W101's is untouched. With
W101's 12.8% and the card's analytic 2.9% for W48, 0.83 >= 2 x 12.8%: the guard still passes, so the
re-test still qualifies.)

Every earlier gate of the mechanism (lead's later request): `gate-null.md` and `tries.md` hold
only W48 and W101 under W48's mechanism, both in gate-power-2's table and both in the card's guard
table before the run; none needed the analytic fill-in. The explicit list was added to the card
after the run (dated addendum); the comparison values were on it before.

## Rulings recorded (as on the card)

- Lead (1): the re-test was allowed by the power guard, shown before any number; +1 gate under
  the old mechanism, no new mechanism. Lead (2): not a redo of W101 (15 other countries, 1880-2020
  annual JST data; the US 1974-2020 overlaps W101's era on other data, so shown cell 5 drops the
  US: t -1.11). Lead (3): counted under W48's mechanism.
- CoS (1): power and guard on the card, pushed before any outcome number (commit order above).
  CoS (2): +1 gate in N whatever it found; a pass would have been kill-only and would have needed
  its own replication.

## Caveats

- **As known:** JST `iy` is a modern reconstruction, not what investors saw at the time; the t+2
  timing covers only the publication lag. The lead accepted this for W38, W39, W69 and R106.
- The DK t with 125 year clusters and two-way effects can be oversized; the shared-phase null
  (median -0.01, 95% abs(t) 2.81) is the check, and the true t sits well inside it.
- N_eff is an analytic estimate (cap from the dose's persistence), not measured with planted
  effects.

## Tests

- `tests/test_investratexc1.py` (offline, synthetic): the dose is trailing (a later value never
  changes an earlier dose) and skips war years; at least 8 trailing values; the two-way fit
  recovers a planted negative slope; shifted calendars drop rows without a shifted dose; the
  shared-phase surrogates keep each country's own values and refit like the true dose; the
  verdict conditions; the power formula reproduces triage-3's table; the interpolation
  reproduces its input points.
- `uv run ruff check`, `ruff format --check`, `mypy`: clean. `pytest`: see the PR.

## Counting

**W125 (card label W-new; number given by the lead): +1 gate under W48's mechanism, no new
mechanism.** Gate label IX1. One `note` row in `research/tries.md` ("IX1 (W125, ...", so the id
reads in ledger-consistency-2's label-plus-parenthesis format). One gate row in
`research/gate-null.md` (first cell "W125"); no count section.

## Follow-ups

- None for this mechanism: three dead gates (W48, W101, IX1). Do not redo with other windows,
  demeaning lengths, horizons, deflators, country sets, war rules or controls.
- Not proposed: the post hoc bond-excess result (t -2.89) is a shown cell; turning it into a gate
  after seeing it would be a redo after the fact.

## Re-read note (power-scale-recompute-1, 2026-12-09; post hoc, nothing re-scored)

The guard's 0.83 was read on the **per-row** scale (analytic formula, N_eff 226 unit-years),
while the earlier gates' 18.8% (W48) and 12.8% (W101) are gate-power-2 figures on the **pooled
per-period** scale (`gatepower2.ir_at`: mean t shift / sqrt(years)): the guard set two different
effect sizes side by side (power-calib-1, #575). On the pooled scale of the CoS ruling of
2026-12-09 the same analytic form gives P = Phi(0.30 x sqrt(125 years) - 3.209) = **0.558** at
IR 0.30 (0.063 at IR 0.15), before any small-sample correction; 0.558 is below 0.70, so on that
scale the guard would not have passed (it would still be more than twice W101's 12.8%). W101's
cached gate-power-2 draws are refused by the code gate (`snaps.GP2_UNTOUCHED_P8_RUN`), so this
lane has no new figure for it; W48's row is held. **The result stands and counts as it was
counted** (W125, +1 gate under W48's mechanism, failed); no count changes.
R1 (`docs/DECISIONS.md`, #575) would state this guard by simulating the card's design
(`powercalib1.design_power`, at least 100,000 null draws for the critical value, a floor under the
real-null value); not done here, and the analytic figure above is before that correction, so if
anything high. Lead's ruling (2026-12-09, review of #578): this dated re-read note only, no re-statement of the
guard; results and counts stand. Details: `research/power-scale-recompute-1.md`.
