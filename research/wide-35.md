# Wide 35: cross-field survey (ecology, hydrology, physics, epidemiology, seismology); W60 `inflation-memory`

Research run wide-35, 2026-12-02 (WIDER lane, from about 18:00 UTC). Branch `wide-35` (from
`main` 6c20f95), PR into `main`. Research only: fake money, keyless public data, no change to the
gym, the daily runner or the live strategies. Train only: no return after 2025-10 and no data
release dated after 2025-11-30 is used.

Task (run lead): bring in hypotheses from other fields (ecology, physics, epidemiology,
seismology, signal processing, hydrology) that the record has not tried; score 3-5 with the
`ideas.md` convention; card and gate the best one or two as W60 / W61.

**Count carried in**: `main` after #268 = 122 mechanisms / 29 tested by a strategy / 56 gates;
PR #274 (wide-34, open) adds W59 (counted under W38) and leaves W60 unused, so this run takes
**W60** (and W61 if a second candidate is gated).

## Step 1. What the suggested directions already have in the record

Searched `research/ideas.md`, `tries.md`, `gate-null.md` and the write-ups on 2026-12-02 for
slowing, AC1, flicker, Omori, aftershock, Hurst, DFA, entropy, contagion, prevalence, epidemic,
synchron, quake, persistence, inflation. Every price-based version of the suggested directions
is done or filtered:

| Direction (field) | In the record | Status |
|---|---|---|
| Critical slowing down before crashes: rising AC1, variance, skew of returns (ecology; Scheffer et al. 2009) | `critical-slowing`, wide-6 event-study gate on the six assets | dead: AC1 trend t 1.4 / 0.1; variance adds nothing once the level of volatility is controlled |
| Flickering before a regime shift (ecology) | wide-17 Y10 | filtered (F2: a function of the price path) |
| Omori aftershock decay of volatility to time re-entry (seismology) | `omori-clock` (omori-1 step 1), wide-24 Q3 `aftershock-renewal` | dead (overlap): the fitted rate is a smoothed volatility plus time since the shock |
| Hurst / DFA / entropy regime of returns (hydrology, econophysics) | `hurst-entropy-gate` (parked, F2), wide-18 `perm-entropy`, `tail-index` | filtered or overlap (functions of the price path) |
| Contagion across the panel; share of markets in a drawdown as a prevalence (epidemiology) | `contagion-catchup` (tested, dead), breadth records (breadth-1, breadth-screen, breadth-anatomy-1) | dead or filtered: a drawdown share is a transform of the panel's prices (F2) |
| Earthquakes as shocks (seismology) | W40 `quake-drift` (wide-24) | dead |
| Epidemics (epidemiology) | W30 `outbreak-premium`, `attention-peak`, wide-31 S3 `flu-season` | dead or filtered |

So the only untried ground is the same tools applied to **non-price state variables** with a
signed channel that passes F1 (wide-11: a flow that is not public, or a risk premium) and F2
(the dose is not a transform of the asset's own price).

## Step 2. Candidates and scores (written before any dose or return was computed)

Score columns as wide-10 (cause 1, dose 2, post-sample 1, power 1, unseen 1, not killed 1),
minus 1 when F2 passes only with controls (wide-11). Cause is 0 when the mechanism has no single
signed channel (wide-31's S6 convention).

| # | Mechanism (field) | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Prior |
|---:|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| K1 `inflation-memory` | the long memory of US inflation (DFA exponent, the hydrologist's Hurst exponent of the Nile, Hurst 1951; DFA, Peng et al. 1994) sets how long an inflation shock lasts; the more persistent, the more inflation risk a long nominal bond carries, so the term premium and later bond excess returns are higher (Cogley and Sargent 2002/2005 on drifting persistence; Wright 2011 on inflation uncertainty and term premia, sample to 2009 `[memory]`) | pass (b): a premium | pass (CPI does not follow bond prices; the gate still carries the bond's own past returns) | 1 | 2 | 1 (2010-2024 after Wright's sample) | 1 (CPI from 1913, daily 10-year yield from 1962; 1964-1989 for a replication) | 1 | 1, with a risk: persistent inflation came with high yields (1970s-80s), so it may be the yield-level family (`ts-value`, `mortgage-convexity`) in disguise; shown with the yield change as a control | 0 | **7** | 2% |
| K2 `claims-slowing` | critical slowing down of the labour market: rising lag-1 autocorrelation of weekly initial claims (detrended in a 52-week window) before a recession (ecology early-warning signals; Scheffer et al. 2009, Dakos et al. 2012) | only on a premium reading (shocks that last longer carry a higher premium, b > 0); the ecology reading (a crash warning in public data, b < 0) fails F1 | with controls (claims and the market both follow the cycle) | 0 (two opposite signed channels) | 2 | 1 | 1 (claims weekly from 1967) | 1 | 1 (wide-6 tested CSD on prices only) | -1 | 5 | 1% |
| K3 `cycle-sync` | phase synchronisation of national business cycles (Kuramoto order parameter, coupled oscillators): a synchronised world diversifies worse, so the world equity premium is higher | pass (b) | with controls | 1 | 2 | 1 | 0 (one world series; OECD CLIs are heavily revised, as-known only via ALFRED in recent years; the cycle phase needs a two-sided filter) | 1 | 1 | -1 | 5 | 1% |
| K4 `contraction-prevalence` | epidemiological prevalence: the share of the 21 markets' economies with rising unemployment as a global bad-times dose for the world premium | pass (b) | with controls | 1 | 2 | 1 | 1 | 1 | 0 (the countercyclical premium of W38 / W59, counted another way; both dead) | -1 | 5 | 1% |
| K5 `drawdown-prevalence`, `omori-reentry`, `hurst-returns`, `flicker-returns` | the suggested directions on prices | - | fail (transforms of price paths) | - | - | - | - | - | - | - | filtered | - |

**Picked by the rule: K1 `inflation-memory`** (score 7) as **W60**. K2-K4 tie at 5; the
tie-break (fewest data fetches) goes to K2 (one keyless FRED file), to be gated as W61 only if
time allows after W60 and only with the premium sign (b > 0) fixed on its own card.
