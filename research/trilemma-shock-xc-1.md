# trilemma-shock-xc-1: stopped at step 1, no statistic: the paper's sign (a tightening raises the equity risk premium, b > 0) puts the re-test under W106's mechanism, and W106's own JST replication R106 already had more analytic power than this test would have, so the power guard (>= 0.70 and >= 2x the best earlier gate) cannot be met

Lane `trilemma-shock-xc-1`, 2026-12-09 (UTC). Branch `trilemma-shock-xc-1` from `main` bcb0a229
(#510). Rank 2 of `ideas-triage-3.md` (`trilemma-shock-xc`). **Verdict: not run. Step 1 fails on
(c), the power guard. No card, no gate, no try, no outcome number. Counts unchanged.**

No return column was read. The only data read was dose-side JST R6 columns (`JSTtrilemmaIV`,
`peg`, `peg_type`, `peg_base`, `stir`, `money`, `cpi`), and only counts, shares and correlations
were printed, never a raw value. Script: `research/lib/trilemmashock1_step1.py` (offline, reads
the cache). JST Macrohistory Database R6, CC BY-NC-SA 4.0. Cite Jorda, Schularick and Taylor
(2017). The file is never committed. No download, no fetch. One web search was used to check the
abstract quoted below.

## The lead's rulings applied (CoS-confirmed)

A dead mechanism may be re-tested only if the card shows analytic power at IR 0.30 >= 0.70 AND
at least twice the best earlier gate of that mechanism at the same IR. Both must be computed and
pushed before any outcome number. A re-test counts as +1 gate in N whatever it finds, and a pass
is only a kill-only pass that needs its own replication on untouched data. Step 1 decides sign,
look-ahead and power first, and stops with no statistic if any check fails.

## Step 1

### (a) Sign: b > 0, which puts the test under W106's mechanism

- **Source.** The JST trilemma shock series is documented in JST R6 as taken from Jorda,
  Schularick, Taylor and Ward (2019), "Global financial cycles and risk premiums", IMF Economic
  Review 67(1): 109-150. It uses the identification of Jorda, Schularick and Taylor (2020), "The
  effects of quasi-random monetary experiments", JME 112: 22-40 (JST R6 documentation, the
  section "Exogenous monetary policy shocks", re-read). The abstract of the 2019 paper (re-read
  through a search-engine snippet, not the full text) says: "fluctuations in risk premiums, and
  not risk-free rates and dividends, account for a large part of the observed equity price
  synchronization after 1990 ... U.S. monetary policy has come to play an important role as a
  source of fluctuations in risk appetite across global equity markets. These fluctuations are
  transmitted across both fixed and floating exchange rate regimes, but the effects are more
  muted in floating rate regimes."
- **Direction** `[memory]`, not re-read in the full text. In the body, a monetary tightening
  lowers risk appetite: equity prices fall and the equity risk premium (expected excess return)
  rises. This agrees with Bernanke and Kuttner (2005, JF; US, daily) `[memory]`: most of the stock
  price fall after a surprise tightening comes from higher expected future excess returns.
- **Fixed sign.** An exogenous tightening in year t means a higher real total equity return in
  t+1: **b > 0**. The fall comes on impact, in year t. The higher premium is then earned the next
  year, and the real rate also rises. The literature gives a clear sign through the risk-premium
  reading. The opposite reading (slow diffusion, b < 0) has no source paper for this instrument
  that I know of, so it is not the paper's mechanism.
- **Counting.** By the lead's mapping, b > 0 goes **under W106's mechanism**. W106 is money
  growth as a priced liquidity state, with W106, R106 and R106b. The reason: the channel is
  monetary conditions as a priced state variable that shifts required returns. It is not the
  slow absorption of policy news, which is W105's mechanism (policy-news drift: W105, W109, W110,
  W120). One tension, stated: W106's money dose predicted that looser money means higher later
  returns, while the trilemma risk-premium reading predicts that tighter policy means higher later
  returns. So the same mechanism family carries opposite directions of monetary policy. The
  mapping is the lead's, and this record does not change it.

### (b) Look-ahead: passes (no full-sample fit in the column on disk; one caveat)

- The R6 variable list calls `JSTtrilemmaIV` the "JST trilemma instrument (raw base rate
  changes)". The papers' own instrument also takes out a predicted base-rate change from
  base-country controls (a regression) `[memory]`. The column on disk does not.
- Checked from columns on disk (`trilemmashock1_step1.py`). 2,073 cells, 18 countries,
  1871-2020. All 710 cells of type FLOAT are zero, and the 1,301 non-zero cells are all of type
  PEG. For the 1,832 cells with a GBR, USA or DEU base, **1,363 (74.4%) equal exactly
  peg(t) x peg(t-1) x the change in the base country's `stir`**. Each of the other 469 is that
  product times a weight on a 1/8 grid (0.125 ... 0.875), all in 1951-2012. This looks like a
  de jure capital-openness index in 12.5-point steps (`[memory]`: the 2020 paper scales by capital
  mobility). That index is not in R6. 59 non-zero cells have a hybrid or missing base and were
  not compared.
- So **no full-sample regression enters the column**. Peg status and the base change are known
  at the end of year t, and the openness weight is a de jure annual coding. An as-known rebuild
  from columns on disk is possible for the unweighted form (peg(t) x peg(t-1) x d base stir). The
  weight could only be copied, not rebuilt.
- **Caveat.** After 1940 the peg dummy is the de facto classification of Ilzetzki, Reinhart and
  Rogoff, coded after the fact from exchange-rate behaviour (JST R6 documentation). A card would
  have had to state this mild hindsight in classification.

### (c) Power guard: FAILS

The method is triage-2/3's analytic one: P = Phi(IR x sqrt(N_eff) / 1.08 - z), at z 3.205
(0.10 / 148 mechanisms, `main` as counted by ideas-triage-3). N_eff = years x the effective
independent markets, capped by T(1 - rho)/(1 + rho) summed over markets. The effective markets
are now **measured on the doses** (dose-side only), not assumed: M / (1 + (M - 1) x mean pairwise
cross-country correlation).

| Gate (mechanism W106) | Years | Effective markets (dose) | Dose acf1 | N_eff | P at IR 0.30 |
|---|---:|---:|---:|---:|---:|
| this candidate (trilemma IV, 17 countries) | <= 136 (dose years 1871-2019 without war years; an upper bound) | 1.56 (mean pairwise corr 0.619) | 0.13 | 212 | **0.80** |
| R106 (JST broad money, 15 countries, outcome years 1925-2020 without 1939-46) | 88 | 2.92 (corr 0.301; 17 money countries) | 0.59 (record: 0.50) | 257 (cap 365) | **0.89** |
| R106b (money as first printed, 15 countries, 1967-1999) | 33 | about 2.9 (R106's) | - | 96 | 0.32 |
| W106 (US M2, monthly) | 44 | 1 | 0.971 | about 8 (record) | 0.01 |

- **The candidate clears 0.70 (0.80), but the best earlier gate of the mechanism is R106 at
  0.89.** Twice that is 1.79, which no test can reach. Power above 0.5 in any earlier gate makes
  the second condition impossible, and R106 is above 0.5 whenever its N_eff >= 133, that is
  >= 1.5 effective markets over 88 years. Its measured dose gives 2.92.
- **Robust to the assumptions.** With one common assumption for both (1 to 3.5 effective
  markets, triage-3's range), the guard fails at every value. At 1 market, the candidate has 0.51
  (< 0.70) and R106 0.27. At 1.5 markets, 0.78 against 0.49 (x2 = 0.99). At 2.5 markets, 0.97
  against 0.82. The trilemma dose is more common across countries than the money dose (the same
  base shock hits every pegged country in a year), so its effective N is, if anything, the
  smaller one. That is what the measured values show.
- **Why triage-3 missed it.** Its "nearest measured analogue" column cited R106b and W106 from
  gate-power-2. R106, the same annual JST 15-country design over 88 years, was not re-run by
  gate-power-2 (its record t was not among the captured fits), so it had no row in that table.
  On the analytic method R106 is the mechanism's strongest gate.
- If the lead had mapped the test under W105's mechanism (b < 0), the guard would pass. Those
  gates are US event panels of about 26-32 years, with analytic power about 0.05 at IR 0.30.
  But the paper's sign is b > 0, and the brief fixes the mapping by the sign. Choosing the sign to
  pass the guard is exactly what the rule forbids.

## Decision

Stopped after step 1, as the brief orders. No card, no outcome statistic, no gate number, no
`tries.md` try row (one `note` row records the stop). Counts unchanged: 148 mechanisms, 128
gates, bar 0.10 / 148 = 0.000676.

## For the lead

1. `trilemma-shock-xc` is closed under the current rulings. Re-opening it would need a different
   counting call. A new mechanism would be "monetary-policy risk premium", which triage-3 named as
   an option. The record above gives the reasons it maps to W106. With a new mechanism the guard
   would not apply, and the analytic power would be 0.80 at IR 0.30.
2. The same R106 check applies to triage-3's rank 1, `invest-rate-xc`, under W48's mechanism.
   W48 and W101 are US gates, so the guard is likely met there. Its card should still list every
   earlier gate of W48's mechanism, not only gate-power-2's rows.
3. gate-power-2's table has no R106 row. Any guard computed from that table alone understates
   the best earlier gate of W106's mechanism.

## Checks

- Commit order: this record and the script are the lane's only research commits. No card was
  written, because no outcome number exists.
- Guard test `tests/test_no_downloaded_data.py` passes. No data file committed.
- Place names: only historical and market facts (base countries as ISO codes).

## Re-read note (power-scale-recompute-1, 2026-12-09; post hoc, nothing re-scored)

This guard compared two analytic figures on the **per-row** scale (candidate 0.80, R106 0.89).
On the **pooled per-period scale** of CoS ruling R1 (`docs/DECISIONS.md`, #575), the same
analytic form P = Phi(0.30 x sqrt(years) - 3.205) gives the candidate at most **0.615** (136
years, an upper bound) and R106 **0.348** (88 years); this lane's simulation of R106's own design
on real surrogates gives 40.2% at the bar and 28.0% against its own null critical value (3.64) at
pooled IR 0.30 (`research/power-scale-recompute-1.md`). The candidate stays below the 0.70 bar on every reading, so **the stop stands** on that bar alone
(it would clear twice R106 against R106's own critical value, 2 x 28.0% = 56% < 0.615, but not
the 0.70 floor); no count changes.
