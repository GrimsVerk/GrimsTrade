# gate-size-deeper-1 (methods; no count change): with every condition the gates had, the kill-only rule's size stays under 2 x nominal in every non-stress cell in 45 of 46 rows run; the one flag (W84, stale 5.23%) is a failed gate. In slow20 (stress) the full rule is above 2 x nominal in 10 of 46, among them the kill-only passes W32 (5.44%) and W111 (5.94%), and just over it for W114 and W117 (upper bounds; under the gates' real #284 rule likely under it); the dose surrogates and the #284 joint null cut slow20's median size from 9.6% (t alone) to 3.4%. Nothing standing rests on any of these rows

**Card rule (from `research/cards/gate-size-deeper-1.md`, pushed c88098f4 before any number).**
Size of the FULL kill-only rule (t >= 2 on the predicted side AND the calendar rank AND the
dose-surrogate rank AND, where the gate had it, the #284 joint null) under #618's four noise
cells (Gaussian, t(4), slow20 stress, stale) on the gates' own captured designs; 10,000 null
draws per row and cell. Nominal 2.275% (the t condition's level). **Flagged**: the full rule's
size above 2 x nominal (4.55%) in a non-stress cell (Gaussian, t(4) or stale). **Stress note**
(not a flag): slow20 above 2 x nominal, or above 2 x the row's own Gaussian size, with the
non-stress cells under 2 x nominal. Methods only (CoS ruling 2026-12-15): a flag changes no
verdict; a flagged PASS would need a replication before anyone leans on it.

Methods lane `gate-size-deeper-1`, 2026-12-15 (UTC), lead 4 (DEEPER follow-up of #618), PR #628.
Simulation only; synthetic outcome noise on each design's own dose grid, calendars, DK lags and
effects; outcome and controls replaced by zeros before any use; no outcome read, no gate, no
verdict, nothing re-scored, **no count change, no SUMMARY figure changed**, no download. Code
`research/lib/gatesizedeeper1.py` (offline tests `tests/test_gatesizedeeper1.py`); every table in
`research/results/gate-size-deeper-1.md` and the JSON beside it.

## In short

- **Rows: 50** (#618's 47 with a surrogate, #284 or permutation condition, plus W32, W36 and
  W111, whose full rule is t >= 2 and the calendar rank). **Run: 46.** Not run: W64 and R64
  (rule not modelled: calendar-year permutations plus a tercile book with a block bootstrap),
  W121 and W126 (two-way #284 panels of 9,225 and 17,445 rows): **not run (time)**; both ran
  for about 34 minutes without finishing and were stopped. Every design loaded under the P8 open-audit hook, flag unset, no
  refusal.
  Out of scope by the card: the other 25 of #618's 28 calendar-only rows (their full rule is
  rule (b), which #618 measured in Gaussian and slow20 only; W29, W35 and W24 are above 4.55% in
  slow20 there). The counts here (45 of 46, 10 of 46) are about these 46 rows, not every kept
  gate (review2-628).
- **Check against #618.** The t condition alone on this lane's draws matches #618's 100,000-draw
  figures within Monte Carlo error in every row (e.g. W87 slow20 29.07% vs 29.26%; W32 8.80% vs
  8.77%), and rule (b) (t plus calendar rank) matches #618's rule (b) (W32 slow20 5.44% vs 5.54%;
  W111 5.94% vs 6.17%).
- **Full rule, median over 46 rows (max):** Gaussian **2.21%** (3.80%, W117), t(4) **2.23%**
  (3.81%), slow20 **3.48%** (5.94%, W111), stale **2.99%** (5.23%, W84). Above 2 x nominal:
  Gaussian 0, t(4) 0, stale 1, slow20 10.
- **Flagged: one row, W84** (stale 5.23%, MC SE about 0.22 points, so about 3 SE over the 4.55%
  line; its own Gaussian full-rule size is 3.03%, stale 1.7 x that). Second review
  (review2-628, scratch, same code path, ten other seeds of 4,000 draws, P8 open-audit hook, flag
  unset): stale **4.82%** over 40,000 draws (SE 0.10; single seeds 4.42-5.47%, three of ten under
  the line), so the flag holds (about 2.6 SE over 4.55%) but 5.23% is a high draw; Gaussian
  2.89%, slow20 4.71%. Drawing one surrogate set per batch of 200 draws does not widen the MC
  error here (batch-clustered SE 0.97-1.10 x the binomial SE). W84 is a **failed** gate
  (shifted rank 4 of 41): an oversized test that failed changes nothing. Its t condition alone
  is already 5.2% under Gaussian noise (249 weekly rows, a short sample).
- **Stress notes (slow20 only): 18 rows**: W32, W111, W114, W117 (kill-only passes), W102, W97,
  W87, W122, W88, W93, W106, W44, W72, W85, W96, W118, W113, W103. Nine of them are above 4.55%
  in slow20 (W32, W111, W114, W117, W122, W106, W44, W72, W85); the tenth row above 4.55% in
  slow20 is W84, which is the flagged row (on stale), not a stress note. The
  rest are above 2 x their own Gaussian size but under 4.55% (several have a Gaussian size near
  0.8-1.5%, where the surrogate and calendar ranks are conservative).
- **What the surrogate conditions do.** In the 35 rows with 40 dose surrogates, slow20's median
  size goes from **9.6%** (t alone) to **5.8%** (plus the calendar rank) to **3.4%** (plus the
  surrogate rank); their Gaussian median is 2.1%. In the 8 rows with the #284 joint null, slow20
  goes from 7.0% to **4.3%** (an upper bound: the #284 condition is modelled one-sided only, and
  the calendar is not modelled in five of them; see section 2). In the three
  calendar-only kill-only passes the full rule is rule (b): slow20 median 5.4%. So #618's open
  question has an answer on these synthetic worlds: the surrogate and #284 conditions hold most
  of the slow20 excess, the calendar rank alone does not.
- **Kill-only passes** (all already killed by their replications R32, R36, R45, R111, R114,
  R117; nothing standing rests on them), full rule Gaussian / t(4) / slow20 / stale, %:
  - **W32** 2.45 / 2.40 / 5.44 / 3.81 (slow20 2.2 x own Gaussian): stress note.
  - **W36** 2.41 / 2.42 / 4.29 / 3.72: no flag, no note.
  - **W45** 1.87 / 1.93 / 2.38 / 2.48: no flag, no note (its IAAFT rank holds slow20).
  - **W111** 2.16 / 1.94 / 5.94 / 3.55 (slow20 2.8 x own Gaussian): stress note.
  - **W114** 3.37 / 3.18 / 4.59 / 3.88: stress note (slow20 just over 4.55%); an **upper bound**,
    its panel calendar rank is not modelled (#618's captured design has no recovered shifts for
    it) and its #284 condition is modelled one-sided only (correction below).
  - **W117** 3.80 / 3.81 / 4.74 / 4.48: stress note (slow20 just over); an **upper bound** as
    W114; its stale cell 4.48% sits 0.07 points under the flag line (MC SE about 0.21), and its
    Gaussian size is the largest of the 46 (t alone 4.90% under Gaussian noise).
  - None of these six kill-only passes is flagged in a non-stress cell. They are six of #618's
    ten: W53, W73, W99 (P8 custody, not loaded; recorded dose acf1 0.98, 0.96, 0.998, the most
    persistent doses) and W123 (daily, no period calendar) are not simulated here, as in #618,
    so this lane says nothing about their full rule (review2-628).
- **No verdict, count or SUMMARY figure changes.**

## 1. Method (as carded)

- **Designs**: `gatesizepersist1.setup` (power-floor-1's `load_built`, W96's open copy, W97 /
  W102 held-rows-cure-4 open-copy pickles), the outcome and controls set to zeros.
- **Noise**: `powercalib1.synth_noise` per DK period and market, #618's four cells (common share
  0.40): Gaussian, t(4), slow20 (a fifth of the variance in an AR(1) with annual autocorrelation
  0.5; stress), stale (60% in an AR(1) with monthly autocorrelation 0.5). Seed [4242, 3, D, M,
  cell]; 10,000 draws per row and cell, in batches of 200.
- **Conditions** on each draw: (1) DK t of the k = 0 dose <= -2 (predicted side, #618's
  convention); (2) calendar rank among the recovered shifts <= need of 1 + K (rows with >= 20
  recovered shifts, as #618); (3) dose-surrogate rank <= 2 of 41 among 40 surrogates of the
  design's own dose grid in the gate's gating family (IAAFT 50 rounds, phase, or shared-phase for
  W118); (4) the #284 joint null (shared-phase, not re-demeaned) or W122's 1,000-phase condition,
  **with 200 surrogates and rank <= 10 of 201**, one-sided only (the gates' condition also
  needed |t| above the null's 95% |t| quantile: see the correction in section 2) (card departure for time, fixed before any
  number). Surrogate sets are drawn afresh for each batch of 200 draws, so each figure averages
  over sets where the gate drew one set once.
- The gating family was read from each gate's placebo cell in `gate-null.md` (tested parser;
  list in the results table's "conditions" column).

## 2. Rows whose figure is an upper bound

Fewer than 20 recovered shifts, so the calendar rank is **not modelled** (it can only remove
passes): W114, W117, R114, R117, W122, W69, R53, R45, W57, R106b. For W114, W117, R114 and R117
the gates' calendar rank was on the panel (rank <= 2 of 41 earlier-dose calendars); what ran on
the cross-country means was the regime-step check (rule (b) of #422). The calendar is not
modelled here because #618's captured design has no recovered shifts for these rows. W122's 40
calendars (443 rows from 1988-02) are likewise a gate condition not modelled.

**All eight #284 rows are upper bounds as well**: W114, W117, R114, R117, W122, W125, W127,
W128 (the #284 condition is modelled one-sided only; see the correction below). For W114 and
W117 the slow20 stress note would likely vanish under the gates' real rule.

**Correction (2026-12-16, from review-628; the card file stays unchanged).** The card (Method,
item 4) and section 1 above describe the original #284 / 1,000-surrogate condition as a rank at
"the 5% level". The gates' own cards (sentiment-eu-1, invest-rate-xc-1 and tankan-xc-1, item 4)
and DECISIONS 2026-12-02 define it as two parts: t below the S null's 5% quantile **and** |t|
above the S null's 95% |t| quantile. This lane modelled only the first part (one-sided rank <= 10
of 201), so the modelled rule is looser than the gate's and every #284 row's figure is an upper
bound. Review evidence (the reviewer's scratch check on W117, 2,000 draws, own seed, under the
P8 open-audit hook; not this lane's run): the gate's actual rule (1,000 surrogates, both parts)
gave **3.15% Gaussian and 2.45% slow20**, against this lane's 4.25% and 4.35% on the same draws.
The cut from 1,000 to 200 surrogates by itself is **not conservative in slow20**: on paired draws
the one-sided rule gave 4.35% with 200 and 4.80% with 1,000, so the cut alone can read slightly
low. The omitted |t| part dominates (1.1 points Gaussian, 1.9 points slow20), so the net figure
is an upper bound. No flag is missed.

**Second review (review2-628, 2026-12-16; scratch check, not this lane's run).** The nearest
non-stress miss is W117 stale (4.48%), which the first review's check did not cover. W117 stale,
4,000 draws, own seeds, under the P8 open-audit hook, flag unset, calendar not modelled as here:
t alone 6.18%; this lane's rule (200, rank <= 10 of 201) 4.58%; 1,000 surrogates one-sided
4.80%; the gate's two-part rule (1,000) **3.20%**. Pooled over this lane's 10,000 draws, the
first review's 2,000 and these 4,000, this lane's one-sided rule reads about 4.6% in W117 stale,
at the flag line, and the 1,000-surrogate one-sided rule is over it; only the |t| part brings it
under. So no flag is missed for W117, but "upper bound" for the #284 rows is a net reading
checked on W117 alone (the 200 cut reads low, the omitted |t| part reads high), not a bound that
holds by construction.

**Demeaning.** The shared-phase surrogates use each design's own `demeaned` setting (the card
says "not re-demeaned, as W73's #284 row"; DECISIONS 2026-12-02 says demeaned by period). In
every design that used them here (W114, W117, R114, R117, W125, W127, W128, and W118's
multivariate family) the setting is False, so no surrogate was re-demeaned by period. W122 uses
phase surrogates, where the setting does not apply.

## 3. Reading

- On these synthetic worlds the kill-only rule as the gates ran it is close to its nominal level
  under Gaussian, heavy-tailed and stale noise (medians 2.2%, 2.2%, 3.0% against 2.275%), and
  the dose-surrogate and #284 ranks carry most of that: they draw doses with the real dose's
  spectrum, so a slow part in the noise inflates the surrogates' t's as much as the true dose's.
- Under the slow20 stress cell the full rule is still 2.0-2.6 times nominal in 10 rows. The
  calendar-only rules (W32 5.44%, W111 5.94%) and rows whose calendar is not modelled (W114,
  W117, W122) are among them; the five over the line with both a calendar and a surrogate rank
  sit at 4.6-4.9% (W106, W44, W84, W72, W85).
- slow20 is a stress cell, not a measurement (#618 section 4; a one-year variance ratio about
  2.7 monthly and 9 weekly for a return outcome, real returns near 1). Whether the gates' real
  outcomes carry a slow part is the other open follow-up of #618 (needs a card).
- None of this touches a standing verdict: the stress-noted kill-only passes were already killed
  by replication, and the flagged row is a failed gate.

## 4. Housekeeping

- Runs: `gatesizedeeper1.py run` then `report`, under `research/lib/p8audit.py`, flag unset,
  3 worker processes, one BLAS thread each, no GPU; per-row outputs in
  `<cache>/gate-size-deeper-1/full/` (not committed). The 46 rows took about 15 minutes; the
  #284 rows 100-200 s each.
- Departures: #284 / 1,000-surrogate conditions at 200 surrogates and rank <= 10 of 201 (card);
  W64 and R64 not modelled (card); W121 and W126 ran last, as the card ordered, and were stopped
  unfinished at the time limit.
- tries.md: one methods-note row (precedent #591, #614, #618).

## Follow-ups

- DEEPER: W121 and W126 (two-way #284 panels; more than 34 CPU minutes each at 10,000 draws
  and 200 joint surrogates: fewer draws or a cheaper projection); W114 / W117 / R114 / R117 with their panel calendar rank (#618's captured design has no
  recovered shifts for them); the eight #284 rows with the gates' two-part condition;
  W64 / R64's permutation-plus-book rule.
- Still open from #618: whether real outcomes carry a slow part (spectrum check of the outcomes
  the gates used, outcome statistics only, needs a card).
