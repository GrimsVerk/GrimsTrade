# Card perp-learn-1: a learned market-neutral policy on hundreds of perpetual contracts

Written 2026-12-22, after the rebuild of the three-signal mix and after looking at single features on the
training years, before any learned policy was scored on January 2025 or later. Pretend money only.

**Claim.** A policy trained on profit after costs, over all USDT perpetual contracts ever listed on one
exchange (dead ones included), beats an equal mix of three simple signals after fees, spread and funding.

**Rival.** The mix: funding carry held 24 h, buying pressure held 168 h, 30-day momentum skipping the last week
held 168 h; ranks divided by volatility, half bought and half sold. It scored 1.0 a year on January 2025 to
November 2026 at 0.10% per unit traded.

**Data periods.** Fit: 2020-09 to 2024-12. Settings are chosen by leave-half-year-out tests inside the fit years.
Practice: 2025-01 to 2026-11, already seen by the trial, so it can choose but not prove. Sealed: 2026-12 on,
written to a folder nothing here reads; the coordinator scores it once.

**Rules fixed now.**
- Universe: top 150 by trailing 30-day dollar volume, 30 days old or more, renewed daily at 00:00 UTC. Contracts
  on stocks, funds, metals, energy and indexes are left out by what they track (public at listing) and by a
  test of weekend volume on past bars only.
- Decide at the close of a bar, fill one hour later. Funding is charged to the position held into the payment.
- Costs in the headline: 0.10% per unit traded. Costs measured on real trades are shown beside it.
- Equal amounts bought and sold, 1x capital in total.

**Three training goals, then stop.**
1. Profit minus risk and trading cost, solved in closed form over linear and random nonlinear features.
2. Yearly return for risk after costs, by gradients through the simulated account (recurrent policy).
3. Predicted profit per contract from boosted trees, traded by a rule that knows the cost.

**Pass on practice, for a policy to be frozen:** return for risk at least 0.5 above the mix on the same days and
the paired difference at least 1.65 standard errors plus the allowance for the number of policies scored there.
**Pass overall:** 2 or more and clearly above the mix on sealed data, then a locked paper record.
**Stop rule:** if all three goals miss the practice bar, learning stops and the mix is prepared for paper.

**Count.** Every policy scored on any period gets a row, the bad ones too. The number scored on practice sets the
allowance; the project-wide count (`research/register/BAR.md`) is quoted beside it.

**Peeking test.** Scramble every bar after a date and rebuild all inputs and positions: nothing up to that date may change.

## Addendum, 2026-12-22, before goals 2 and 3 were scored on practice

- Goal 1 has been scored on practice: 0.72 against 1.08 for the mix. It misses the bar. Its leave-half-year-out score was 2.93.
- Choice rule for goals 2 and 3, fixed here: the setting with the highest leave-out score over the whole fit
  period (2020-09 to 2024-12) is refitted once on all fit years and gets one scored look at practice.
- Goal 2 is the learned trading rule on the trees' forecasts, or the small network on the raw inputs, whichever scores higher.
- Goal 3 is the boosted-tree forecast with the hand-set rule. It may use open interest and long/short ratios.
- Goals 2 and 3 share the same forecasts, so they are not two independent chances.
