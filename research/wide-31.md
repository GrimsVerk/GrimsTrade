# Wide 31: seven mechanisms from operations management, population ecology, epidemiology, labour economics, transport, energy economics and labour-market flows, scored before any price, the top two gated

Research run wide-31, 2026-12-02 (WIDER lane, from about 11:52 UTC). Branch `wide-31` (from
`main` 495759b), PR into `main`. Research only: fake money, keyless public data, no change to
the gym, the daily runner or the live strategies. Train only: no bar or event after
2025-10-31 is used.

Fields already mined are left out (the headers of `wide-1` .. `wide-30`; wide-27 lists them
in full, wide-28 .. wide-30 added theirs). The brief named epidemiology (influenza-like
illness), hydrology/energy, transport/logistics, sociology/demography, public-record
linguistics and ecology as candidates; most of these are already in the record, so each was
checked mechanism by mechanism (step 1) and only untested channels were scored.

**New fields tonight**: operations management (inventory investment), population ecology
applied to the bank population; plus re-checks in epidemiology, labour economics, transport,
energy economics and labour-market flows.

**Count carried in** from `main` after wide-30 = **114 / 29 / 45**. Family bar with this
run's two gates: p < 0.10 / 116 = 0.00086. Another lane holds W50; if any gate lands before
this PR, the count paragraph in `gate-null.md` is re-based at merge.

Method as wide-21 .. wide-30 (wide-11 filters F1/F2, wide-10 points, keyless data, a
duplicate check; `research/gate-null.md` gates with gate-null-2's "both families" rule
adopted by each card). `[memory]` marks a literature fact not checked tonight.

## Step 1. What the record already holds near these fields

Searched `research/` and `docs/` on 2026-12-02 for: influenza, flu, ILI, epidemic,
hydrology, river, reservoir, electricity, freight, shipping, Baltic, Cass, demography,
birth, marriage, linguistics, ecology, predator, Lotka, inventory, overtime, labour share,
Tuzel, oil price, energy share, de novo, charter, vehicle, miles travelled, claims, permit,
q-theory, investment rate, capex.

- Influenza: wide-23 C8 `flu-absenteeism` (ILI as an absenteeism shock) scored, parked with
  cause 0 (index reach and size). Not re-scored as new.
- Electricity demand: W36 `grid-load-premium` (kill-only pass, killed by R36). Freight:
  wide-22 T1 `freight-gauge` parked as a duplicate of W36's output-gap premium. River stage:
  wide-21 S3 `river-freight` parked (size). Road deaths (a driving trace): wide-28 P4,
  cause 0. Hydropower and reservoirs: wide-26.
- Demography, sociology, word counts, official-document linguistics: wide-20, wide-22,
  wide-25. Ecology: wide-1, wide-16, wide-17 (critical slowing, patch-leaving, taylor-law and
  others), none on a population of firms or banks.
- Oil: `oil` rule (yt-1) dead; info-1 and slow-1 screened `oil_13w`; wide-15 X5.
- Credit expansion: W39 (JST leverage minus its trailing mean) dead. Firm births on the
  exchange: W46 `ipo-heat` dead. Household credit: wide-30 Q2 `card-credit` parked (FRED was
  not reachable from that lane's script; it is reachable today).
- **Not found**: any inventory or q-theory investment variable, any count of new banks,
  manufacturing overtime, vehicle miles, the energy share of consumer spending, JOLTS quits.

## Step 2. Seven mechanisms, scored (2026-12-02, about 11:55-11:58 UTC, before any price was read)

**Timing and disclosure.** This table was drafted before the cards and pushed with them
(the commit time is in git). Before the table: robots.txt of fred.stlouisfed.org,
alfred.stlouisfed.org, www.eia.gov (read), gis.cdc.gov and api.fdic.gov (404), census.gov
(200, not read further: not used) and bls.gov (403); FRED `ISRATIO` header and first two
rows; the coverage of `INVCMRMTSPL` and of the FDIC institutions file (see the cards). No
return, dose or statistic was computed.

| # | Mechanism (field) | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Prior |
|---:|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| S1 `inventory-build` | fast real inventory growth marks a low cost of capital, so lower later returns (operations management; q-theory; Jones and Tuzel 2013 `[memory]`) | pass (b) | with controls (involuntary build-ups when sales fall) | 1 | 2 | 0 (published; 2010-2024 post-sample) | 1 (monthly 1967-2025; 1973-1989 for a replication) | 1 | 1 (no investment-based predictor in the record) | -1 | **5** | 5% |
| S2 `bank-births` | waves of new commercial banks overshoot the bank population; the die-off follows (population ecology) | pass (b) | with controls (entry follows bank profits) | 1 | 2 | 1 (no aggregate-return paper known `[memory]`) | 1 (monthly 1940-2025; 1950-1989 for a replication) | 1 | 0 (close to W46 entry timing and W39 credit expansion, both dead) | -1 | **5** | 3% |
| S3 `flu-season` | severe influenza seasons (ILINet weighted %ILI above baseline) as an activity shock (epidemiology) | pass (a) | pass | 0 (wide-23 C8: absenteeism too small for the index) | 1 | 1 | 0 (ILINet from 1997, back-filled after release) | 0 | - | 0 | - | filtered (duplicate of wide-23 C8; dating) |
| S4 `overtime-hours` | manufacturing overtime hours as the first margin firms adjust: a tight-capacity meter (labour economics) | pass (b) | with controls | 1 | 2 | 0 (the output-gap premium is published) | 1 | 1 | **0** (same output-gap premium as W36, killed by R36; freight-gauge parked as its duplicate) | -1 | 4 | filtered (duplicate channel of W36) |
| S5 `vehicle-miles` | FHWA vehicle miles as real-time consumption (transport) | pass (b) | pass | 0 (a late trace of activity; wide-28 P4 scored the same channel 0) | 1 | 0 | 1 | 1 | 0 (W36 class) | 0 | - | filtered (duplicate) |
| S6 `energy-burden` | energy's share of consumer spending as a household squeeze (energy economics) | pass (b) | with controls (oil and stocks move together in demand shocks) | **0** (no single signed channel: a squeeze raises the premium (b > 0), slow reaction to oil shocks lowers returns (b < 0)) | 2 | 1 | 1 | 1 | 0 (oil rule dead) | -1 | 3 | 1% |
| S7 `quits-confidence` | JOLTS quits rate as workers' confidence (labour-market flows) | pass (b) | with controls | 1 | 2 | 1 | **0** (JOLTS from 2000-12: no earlier years for a replication) | 1 | 0 (W36 class) | -1 | - | filtered (power) |

**Picked by the rule.** S1 and S2 tie at 5; both have keyless data that the market could date
(S1: BEA releases eight weeks after the month, entry at the end of m+3; S2: openings public
on the day, quarterly FDIC counts within about four months, entry at the end of m+4). **Gated:
S1 as W48 `inventory-build`** ([card](cards/wide-31.md), replication R48) **and S2 as W49
`bank-births`** ([card](cards/wide-31b.md), replication R49). Both cards were pushed before
any number.
