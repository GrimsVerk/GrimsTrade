# wide-48: compositional turnover of US industry employment (ecology's beta diversity) as a reallocation-risk premium (gate W77 `employment-turnover`, fails)

Lane `wide-48` (WIDER, lead 3), 2026-12-03 (UTC, from about 07:40). Branch `wide-48` (from `main`
b4d614f; `main` merged in after the run, with #319-#321), PR into `main`. Research only: fake
money, keyless BLS data (1.4 MB in the local cache `wide-48/bls/2026-12-03/`, nothing raw in
git), no change to the gym, the daily runner or the live strategies. Train only: no return after
2025-10.

- Card [`cards/wide-48.md`](cards/wide-48.md), pushed before any number (57933e1, 07:49:38 UTC;
  its "about 08:12 UTC" time stamp was a slip, fixed before any number, d477363).
- Code `research/lib/wide48.py` (gate), `research/lib/wide48_fetch.py` (BLS API v1), offline
  tests `tests/test_wide48.py` (6: zero turnover under equal growth; turnover = half the L1
  share change; BLS parsing; the detrend reads only the past window; clean offsets for every
  shift; employment growth) pushed before the dry run (2c6197a).
- Output [`results/employment-turnover.md`](results/employment-turnover.md) (dry run:
  [`results/employment-turnover-dry.md`](results/employment-turnover-dry.md)).
- One process note: the first real invocation stopped with a KeyError in shown cell 7 (the
  extra control was passed to `wide28.build`) **before printing any gate statistic** (only the
  dry-run header lines had printed); the cell was fixed
  (6d67837) and the run repeated. No gate code changed; nothing was seen between the two.

## Mechanism and pick

From community ecology: temporal turnover / beta diversity, the Bray-Curtis dissimilarity of
relative abundances between two dates (Whittaker 1960; Magurran 2004; Dornelas et al. 2014),
which measures how fast a community is reorganised apart from its total size. Translated to US
payroll employment across 13 BLS supersectors and read as Lilien's (1982) reallocation risk:
faster reorganisation of the industry mix means more reallocation risk, so a higher premium and
higher market returns over the next year (b > 0). Five candidates were scored (card table): C1
`employment-turnover` 6 (picked), C2 `goodwin-cycle` (Lotka-Volterra on labour share and
employment) 4, C3 `sector-synchrony` (Moran / portfolio effect; W62/W65's mechanism) 4, C4
`flu-absenteeism` 3 (already listed, wide-23 C8), C5 `granular-zipf` filtered (F2: market caps are
prices). The card counted C1 as a **new mechanism**, with the explicit option for the reviewer to
reassign it to W38's business-cycle mechanism if the cycle cell showed the dose is the cycle
(see the reading: it does).

## Data

BLS Current Employment Statistics, seasonally adjusted all employees, keyless public API v1,
current vintage (not as-known). Thirteen supersectors present from 1939-01 (transportation and
warehousing, 1972 on, and utilities, 1964 on, left out by the card so the "species list" is fixed).
French Mkt-RF monthly and daily (cached), last return 2025-10.

## Rule (the card's, frozen)

T(m) = 100 x 1/2 sum |p_i(m) - p_i(m - 12)| over the 13 shares; D(m) = ln T(m) minus the mean of ln T
over m - 60 .. m - 1. Entry at the end of m+1; outcome Mkt-RF over m+2 .. m+13; controls c12, c1,
rv; NW 12; rows 1954-01 .. 2024-09. Pass: b > 0, t >= 2, rank <= 2 of 41 earlier-dose calendars (k
25..103), rank <= 2 of 41 surrogates if the acf of D >= 0.8.

**Dry run.** 849 rows. T peaks at 8.88% in 1946-02 (demobilisation); decade means fall from 3.0%
(1940s) to 0.57% (2010s), 1.14% in the 2020s (the shutdown). D: SD 0.466, **lag-1 acf 0.939 (the
surrogates gate)**, |end - start| / SD 0.24, so the gating family is **phase** (the card's W75
convention; IAAFT shown). **corr(D, 12-month employment growth) -0.63**: turnover is high when
employment falls, as Abraham and Katz (1986) argued. rho_k -0.21 .. +0.09. Regime lines: cut
2009 no flag (favours b > 0, dose shift +0.16 SD below 0.25); cut 1984 (shown) no flag.

## Gate W77 `employment-turnover`: fails

**W77: b +4.29% over twelve months per unit of D (+2.0% per SD), NW t +1.42, 849 rows; rank 8 of
41 shifted calendars and 7 of 41 phase surrogates (gating); IAAFT (shown) 7 of 41. FAIL on the t
condition and both ranks.** (Kill-only in any case: smallest rank p 1/41 = 0.024 against the bar.)

Nulls: shifted SD 1.54, median -0.29, 30% past |2| (a wave in k: t_k +2.2 to +2.5 at k 43-51 and
-2.2 to -2.7 at k 65-77, with rho_k only -0.04 .. -0.13: the 12-month overlapping outcome on a slow
dose, as in W46/W76); phase SD 1.25, 10% past |2|; IAAFT SD 0.98, 3%.

| Cell (% over twelve months per unit of D unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | +4.290 | **+1.42** | 849 |
| 1. Horizon 3 months (NW 3) | +1.627 | +1.77 | 849 |
| 2. Horizon 6 months (NW 6) | +3.778 | +2.12 | 849 |
| 3. No controls | +5.134 | +1.75 | 849 |
| 4a. Rows 1954-01 .. 1988-12 | +8.104 | +2.37 | 420 |
| 4b. Rows 1989-01 .. 2024-09 | +0.469 | +0.09 | 429 |
| 5. Without rows 2019-10 .. 2021-12 | +4.485 | +1.34 | 822 |
| 6. Raw T, own-detrended | +4.023 | +1.71 | 849 |
| **7. Cycle control: + 12-month employment growth** | **-2.337** | **-0.77** | 849 |
| 8. Level dose ln T (no detrending) | +6.875 | +2.18 | 849 |
| 9. Without rows 2008-01 .. 2009-12 | +3.765 | +1.19 | 825 |

**Reading.** The predicted sign is there on the gate and on every cell but one, and it is weak
(t +1.42, ranks 7-8 of 41). The one exception decides the reading: **with aggregate employment
growth as a control (cell 7) the slope turns negative (t -0.77)**. Turnover correlates -0.63 with
employment growth, and what it carries about future returns is the countercyclical premium
(returns are high after employment falls), not a separate reallocation premium: the Abraham-Katz
objection to Lilien holds here too. The effect also sits in 1954-1988 (t +2.37) and is absent
after (t +0.09). The level dose (cell 8, t +2.18) and the 6-month horizon (cell 2, +2.12) are
alternatives looked at after the fact (forking paths) and are not a pass; cell 7 was run on the gate specification only; whether the cycle control also
removes cells 2 and 8 was not checked. Nothing here is a lead.

**Mechanism count (recommendation for the reviewer).** The card counted a new mechanism, with
the option to reassign it to W38's if cell 7 showed the dose to be the cycle. It does, so this
record **recommends counting W77 under W38 `consumption-cycle`'s mechanism (business cycle)**:
127 mechanisms unchanged. The counts below follow that recommendation; if the reviewer keeps the
card's new-mechanism call instead, they read 128 mechanisms and bar 0.10 / 128 = 0.00078.

## Guess against result

The card guessed t between -0.5 and +2.0 (**right**, +1.42), rank in the upper half (**right**,
8 and 7 of 41), cell 7 weaker than the gate (**right**, and more: it flips sign), pass 5% (no
pass).

## Caveats

- Current-vintage CES data, not as-known: benchmark revisions move a few months of shares
  slightly; seasonal factors in the current vintage are estimated with later data (two-sided);
  the 12-month share change mostly cancels them.
- Thirteen supersectors: a coarse "species list". Finer industries (CES three-digit, 1990 on)
  would raise measured turnover and might separate reallocation from the cycle better; not tried.
- The gating surrogate family is phase, not IAAFT, by the card's |end - start| / SD rule (0.24
  < 1); IAAFT gives the same rank (7 of 41).
- No replication sample was run (nothing passed).

## Count

W77 counted under **W38 `consumption-cycle`'s mechanism** (recommended above; card's own call:
new): **127 mechanisms (unchanged), 29 tested by a strategy, none passed; 76 gates** (on `main`
after R76, #319: main's 75 plus W77), five kill-only passes (W32, W36, W45, W53, W73), each killed
by its replication; family bar p < 0.10 / 127 = 0.00079.

## Follow-ups

- **WIDER**: turnover on finer industries (CES three-digit or four-digit, 1990 on) with the cycle
  control **in the gate** (carded as such), so that only reallocation beyond the cycle can pass;
  a short sample (about 400 rows), so kill-only and low power.
- **DEEPER (method)**: any future gate on a macro dose that co-moves with the cycle (|corr| with
  employment growth above 0.5 in the dry run) should card the cycle control in the gate cell, not
  as a shown cell; W77's no-control and with-control slopes have opposite signs.
- Parked from the pick: C2 `goodwin-cycle` (Lotka-Volterra phase of labour share and employment;
  needs the quarterly labour share; FRED graph CSV bot-blocked today; the card's C2 row words this
  as "bot-blocked from this machine today": the card is frozen, read it as "bot-blocked today").
