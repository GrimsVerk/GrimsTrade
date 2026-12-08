# Wide 54: twelve mechanisms on when to hold or reduce risk in the trend book, from vascular surgery, ichthyology, urban economics, oncology, sleep science, hematology, mycology, ophthalmology, seed science and speleology plus wide-53's carried `dealer-cushion`, scored before any number; one gated, dead (W88 `dealer-cushion`: dealers' net long in E-mini S&P 500 futures does not forecast SPY's four-week return, t +1.42, mid-pack in both nulls; the lean is the 2008-09 crisis); W89 not used

Lane `wide-54` (WIDER, desktop lead), 2026-12-07 (UTC, about 14:10-14:55; cut off once by the
5-hour usage limit before the card was pushed, resumed). Branch `wide-54` (from `main` 71b2d48),
PR #364 into `main`. Research only: fake money, keyless public data, no change to the gym, the
daily runner or the live strategies. Train only: nothing after 2025-10-31 read. **No download**:
every input came from the desktop cache (CFTC TFF futures-only zips; the Yahoo daily files of
SPY, QQQ, TLT cached 2026-11-12, read as cached: **no new request to any Yahoo host**, by the
lead's rule of 2026-12-07; US equity implied-volatility index (P10 a) history cached 2026-11-12).

- Card [`cards/wide-54.md`](cards/wide-54.md), pushed before any number (865af44, 14:36:35 UTC).
- Code `research/lib/wide54.py` (W86's design from `wide53.py` with the dose swapped; its
  helpers imported, a TFF parser with asset managers' columns added), offline tests
  `tests/test_wide54.py` (2), pushed before the dry run.
- Output [`results/dealer-cushion.md`](results/dealer-cushion.md) (dry run:
  [`results/wide-54-dry.md`](results/wide-54-dry.md), pushed 357fea0 at 14:38:22 UTC, before the
  real run at 14:38:23).
- One dry run, one real run; no code changed between them.

**Count carried in** (brief, `main` at launch): **131 mechanisms, 29 tested by a strategy, none
passed; 87 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by its
replication; bar 0.10 / 131 = 0.00076.**

## Step 1. Twelve mechanisms, scored before any number

The brief: new hypotheses for when to hold or reduce risk in the live book, from fields no wide
lane used, at least half on the **return** of a held asset (all twelve here), with wide-53's
unpicked N4 `dealer-cushion` allowed. Scores by wide-11's filters and wide-10's six points plus
the brief's filter (a mechanism already tested in other words is filtered). Full table and
reasons on the card.

| # | Candidate (field x object x dose) | Outcome | Score | Status |
|---|---|---|---:|---|
| N1 | `dealer-cushion` (wide-53's N4; nephrology: Michaelis-Menten clearance x TFF dealers' net in E-mini S&P; Grossman-Miller inventory premium) | SPY return | **4** | **gated as W88: fails** |
| N12 | `coin-dealer-cushion` (nephrology, as N1 x TFF dealers' net in CME Bitcoin futures) | BTC return | 4 | same mechanism as N1: fixed as R88 (not run: W88 failed) |
| N2 | `yen-carry-load` (vascular surgery: Laplace's law x TFF leveraged funds' net short in yen futures) | SPY return | 3 | not gated: killed in other words by W86 |
| N7 | `treasury-cushion` (hematology: days of supply x TFF dealers' Treasury futures net) | TLT return | 2 | shown as W88's cell 10; `dealer-treasury-position`, W9 |
| N9 | `dividend-hedge` (ophthalmology x TFF dealers in S&P 500 dividend futures) | SPY return | 2 | not gated (no stated path; little power) |
| N10 | `dollar-load` (seed science x TFF leveraged funds' net in dollar index futures) | GLD return | 2 | not gated; W22 / W85 |
| N11 | `rate-bet-load` (speleology x TFF leveraged funds' net in Eurodollar futures) | TLT return | 2 | not gated; W22, W87 |
| N6 | `event-pressure` (sleep science: two-process model x nine-day implied-volatility index (P10 e) / US equity implied-volatility index (P10 a)) | SPY return | 1 | seen in other words (info-1's `iv_term`) |
| N3 | `small-trader-load` (ichthyology: Vicsek order parameter x TFF non-reportables in E-mini) | SPY return | - | filtered F1 (contrarian reading of a public count) |
| N4 | `fee-pressure` (urban economics: Vickrey bottleneck x on-chain fee share) | BTC return | - | filtered F1 (public on-chain number read as frenzy) |
| N5 | `futures-saturation` (oncology: Gompertz growth x CME Bitcoin open interest) | BTC return | - | filtered F1 (public adoption news, no premium) |
| N8 | `address-growth` (mycology: network growth exponent x unique addresses) | BTC return | - | filtered F1; info-1's `tx_growth` |

Four of twelve fail F1, one is seen in other words, five more score 2-3. N1 and N12 tied at 4;
they are one mechanism, so N12 became N1's replication. **W89 not used**: no other candidate
scores above 3, and the one at 3 repeats W86's argument.

## Step 2. W88 `dealer-cushion`

**Mechanism.** The kidney clears a load in proportion until its filtration capacity saturates.
Dealers absorb customers' net index-futures selling; holding that inventory uses scarce balance
sheet, and whoever holds it is paid by a higher return later (Grossman and Miller 1988;
intermediary asset pricing). Claim: the larger dealers' net long in E-mini S&P 500 futures as a
share of open interest, the higher SPY's return over the next four weeks beyond its own past
returns and variance (b > 0).

**Rule (frozen).** TFF report dates T 2008-06-17 .. 2025-09-23 (shutdown windows dropped). Dose
D(T) = (dealers long - short) / OI, E-mini S&P 500 (13874A). Outcome: SPY log return from the
first bar >= T+7 (after the Friday release) to the first bar >= T+35. Controls rv4, rv52, c4,
c52; NW 4. Earlier-dose calendars k 27..105 weeks (odd); 40 surrogates (seed 5388). A
single-series gate: #284's S-null kill and the panel MDE line do not apply.

**Dry run.** 886 rows (714 with all 40 shifted doses defined). **Dealers net short in 88% of
rows** (net long in 12%; mean D -0.153). D: SD 0.114, lag-1 acf 0.969 (surrogates gate), end
gap 0.96, so **phase** surrogates gate (IAAFT shown). corr(D, c52) -0.20 (dealers shorter after
rallies), corr(D, rv4) +0.09. rho_k +0.50 at 27 weeks falling through 0 at 59 weeks to about
-0.25 at 77-85 weeks. Smoothing screen: class "raw". Regime line (mid-sample cut 2017-01-01): no
flag (the shifts favour b < 0); at the #272 cut 2009-01-01 (shown; 28 rows before it): **FLAG,
easy side** (dose +1.01 SD and outcome +1.39 SD after the cut: the post-crisis rally with dealers
less short favours b > 0).

### Gate W88: fails

**W88: b +0.0395 log return per unit of D (+0.0045 per SD of 0.114, about +0.45% over four weeks
per SD), NW t +1.42 against predicted b > 0, 886 rows; rank of t 20 of 41 earlier-dose calendars
and 8 of 41 phase surrogates (both gating); IAAFT 5 of 41 shown. FAIL on the t and both ranks.
Dead by the gate.** R88 not run (only after a pass).

Nulls: shifted SD 0.78, **median +1.34** (range -0.41 .. +2.31; 6 of 40 shifted t at or above
2); phase SD 1.26, median +0.10; IAAFT SD 1.30, median -0.07.

| Cell (log return per unit of D unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | +0.0395 | **+1.42** | 886 |
| 1. Horizon 1 week (NW 0) | +0.0105 | +1.10 | 886 |
| 2. Horizon 13 weeks (NW 12) | +0.0556 | +0.78 | 877 |
| 3. No rv52 | +0.0429 | +1.55 | 886 |
| 4. No controls | +0.0414 | +1.63 | 886 |
| 5. Nasdaq-100 mini dealers -> QQQ | -0.0090 | -0.68 | 886 |
| 6a. Rows 2008-06 .. 2017-01 | +0.0936 | +2.63 | 446 |
| 6b. Rows 2017-02 .. 2025-09 | -0.0165 | -0.44 | 440 |
| 7. Without rows 2008-09 .. 2009-06 | -0.0076 | -0.29 | 842 |
| 8. S&P 500 consolidated (13874+, from 2010-06) dealers as the dose | -0.0122 | -0.49 | 782 |
| 9. Asset managers' net / OI as the dose (predicted b < 0) | -0.0503 | -1.61 | 886 |
| 10. Bond twin: Treasury dealers' net -> TLT (inventory reading b < 0) | +0.0334 | +0.43 | 886 |
| 11. ln US equity implied-volatility index (P10 a) added as a control | +0.0406 | +1.44 | 886 |
| 12. Variance cell: ln RV of SPY (ln-variance units; no predicted sign) | -1.0896 | -2.37 | 886 |

**Reading.**

- **Dealers' position in index futures does not tell what SPY earns next month.** The gate's
  slope has the predicted sign but sits mid-pack in its nulls (20 of 41 shifted, 8 of 41
  phase), and the whole of it is the 2008-09 crisis: drop September 2008 .. June 2009 (44 rows)
  and t goes to -0.29; the first half of the sample (+2.63) carries it and the second half is
  negative (-0.44). The same dose on the Nasdaq-100 mini (cell 5) and on the consolidated S&P
  500 contract from 2010 (cell 8) is flat to negative. For the live book: no dealer-positioning
  input for the stock dial.
- **The 2009 regime flag and the shifted null say the same thing.** Dealers were less short and
  SPY rose after the crisis; any slow dose that moved with that shift "predicts" SPY's return,
  which is likely why the shifted family leans positive (median +1.34; at 27-43 weeks the
  shifted doses still correlate +0.28 to +0.50 with the true one). The rank against it is the guard that
  worked here (#248's case, a post-2009 break seen through a slow dose).
- **Dealers are the short side, not the inventory holder.** They were net short in 88% of rows,
  the mirror of asset managers' long (cell 9 is roughly the gate's mirror, -1.61). The card's
  prior (dealers' index futures hedge swap and option books rather than hold inventory) fits:
  the futures position is likely not their risk (not tested here).
- **The variance cell** (t -2.37: the more net long the dealers, the calmer the next month
  beyond past variance) is one shown cell, a variance outcome whose null sizing on this design
  is unverified, seen after the fact: **noted only, post hoc**; it may be the options-hedging
  channel (dealers long gamma in calm markets; untested). Not a lead without its own card and
  new data.

**Guesses against results.** Dealers net short in most rows (**right**, 88%); acf above 0.9
(**right**, 0.969), but surrogates gated by the phase family, not IAAFT as the card's wording
implied (end gap 0.96 < 1; the card fixed the rule, not the family); corr(D, c52) negative
(**right**, -0.20); t between -1.5 and +1.5 (**right**, +1.42); cell 9 the mirror (**right**,
-1.61); the crisis cell not far from the gate (**wrong**: without 2008-09 .. 2009-06 the slope
is gone, -0.29); pass 2% (no pass).

## Caveats

- The gate uses cached Yahoo adjusted closes (SPY, QQQ, TLT), not the gym's bars; the four-week
  windows start at T+7, three to four trading days after the Friday release (wide-11's timing).
- TFF categories are the CFTC's classification of reporting traders; "dealers" include banks'
  swap and option desks whose futures hedge other books. Cell 8 uses the consolidated contract
  (13874+, which nets in the big and micro contracts) from 2010 only, without the crisis rows.
- Shifted fits lose rows where a shift falls into the 2013 or 2018-2019 shutdown windows (714 of
  886 rows have all 40 shifts), as in W85-W87.

## Count

**Lead's call after review (reversible by the owner): W88 counted under W9's mechanism**
(`dealer-backlog`: the Grossman-Miller premium paid to a liquidity provider holding an
imbalance), not new; the card's proposal, against the reviewer options new (the
intermediary-inventory premium on the equity index) or W22's (a group's net position in one COT
market, as W85-W87). **After this lane: 131 mechanisms, 29 tested by a strategy, none passed; 88
gates (87 plus W88), five kill-only passes (W32, W36, W45, W53, W73), each killed by its
replication; family bar p < 0.10 / 131 = 0.00076.** W89 not used: returned unused to the lead.

## Follow-ups

- **Do not redo** W88 with other windows, horizons, contracts, groups or sample cuts (the cells
  were seen). Do not gate the dealers' variance cell (cell 12) on these rows.
- **WIDER**: the TFF family is now spent on its stated premia (leveraged funds in US equity implied-volatility index (P10 a) and
  Treasury futures, dealers in E-mini); the remaining TFF ideas on the card (N2 yen carry, N10
  dollar, N11 rate bets) repeat W22 / W86 / W87's argument and should stay parked. A next wide
  lane needs a dose outside the COT reports (the card's F1 failures show what not to try: public
  counts read as sentiment). wide-52's M7 `position-concentration` stays parked, unseen.
- **DEEPER (method, for the shift-wave work)**: W86 (shifted family all negative) and W88
  (shifted median +1.34, positive rho_k at 27-43 weeks) show the shifted null on weekly
  four-week SPY outcomes leaning to whichever side the slow dose's post-2009 shift favours; a
  check of the shifted family's centre against the #272 regime line on these TFF designs would
  say whether the line predicts the lean.
- Parked with the reason: N2, N7, N9, N10, N11 (scores 2-3, killed in other words or no stated
  path), N6 (seen); filtered: N3, N4, N5, N8 (F1).

Rows logged in `tries.md`: 1 `screen` (W88 with its cells), 2 `note` (the pick, the count).
