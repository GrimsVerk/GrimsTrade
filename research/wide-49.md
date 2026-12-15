# Wide 49: thirteen mechanisms from physiology, insurance mathematics, control engineering, soil science, traffic flow, forestry, evolutionary game theory, epidemiology of information, immunology, acoustics, optics and central-bank linguistics, scored before any price; the top one gated (W80 `output-variability`, fails, wrong sign)

Lane `wide-49` (WIDER, cloud lead), 2026-12-07 (UTC, about 06:05-06:50). Branch `wide-49` (from `main`
829905f), PR into `main`. Research only: fake money, keyless public data, no change to the gym,
the daily runner or the live strategies. Train only: no return after 2025-10.

**First research lane in the cloud container.** The data cache started empty; every input was
fetched there on 2026-12-07 (7 MB under `wide-49/`, the French factor files under
`french/2026-12-07/`; nothing raw in git). Hosts outside the cloud's allowed list are refused by
its proxy and were not worked around.

- Card [`cards/wide-49.md`](cards/wide-49.md), pushed before any number (1a48d74, 06:19:05
  UTC; its first time stamp, "about 06:30", was a slip, fixed before any number).
- Code `research/lib/wide49.py` (gate), `research/lib/wide49_fetch.py` (French, P8, its vintage archive),
  offline tests `tests/test_wide49.py` (10), pushed before the dry run (e0692b9).
- Output [`results/output-variability.md`](results/output-variability.md) (dry run:
  [`results/output-variability-dry.md`](results/output-variability-dry.md), pushed before the
  real run, 748ef5c).
- One dry run, one real run; no code changed between them.

**Count carried in** (`gate-null.md`, "Count after W79"): 127 mechanisms, 29 tested by a
strategy, none passed; 78 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by
its replication; bar 0.10 / 127 = 0.00079. Project bar (`register/BAR.md`, rows through
2026-12-03): 5,438 tries, N 1,178, N_eff 534, z >= 4.72.

## Step 1. Fields

The fields of wide-1 .. wide-48 are listed on the card. Picked here because no wide lane had
taken a macro mechanism from them: physiology (heart-rate variability), insurance mathematics,
control engineering as a macro mechanism (wide-18 used it for the book's rules only), soil
science, traffic flow, forestry, evolutionary game theory on survey beliefs (wide-1 and wide-17
killed its price forms), epidemiology of information spread, immunology, acoustics, optics /
astrometry and the linguistics of central-bank text (wide-25 parked the Beige Book's tone).

## Step 2. Thirteen mechanisms, scored before any price

Claims, doses, sources, dating and outcomes are on the card, one paragraph each. Score by
wide-11's filters and wide-10's six points (cause 1, dose 2, post-sample 1, power 1, unseen 1,
not killed 1; passing F2 only with controls costs 1).

| # | Candidate (field) | Score | Counts under | Status after this lane |
|---|---|---:|---|---|
| M1 | `output-variability` (physiology: loss of heart-rate variability; macro-volatility premium) | **6** | new (card) | **gated as W80: fails, wrong sign** |
| M6 | `capacity-drop` (traffic flow: flow falls beyond a critical density; a hinge of capacity utilisation) | 5 | W36 `grid-load-premium` (output gap) | not gated; data reachable (P8 `G.17 CAPUTL.B50001.S`, 1967 on) |
| M2 | `underwriting-cycle` (insurance mathematics: scarce insurer capital in a hard market) | 4 | W39 `bank-capital-premium` | parked: blocked in the cloud: `api.bls.gov`; no P8 series found |
| M3 | `order-bullwhip` (control engineering: delay amplifies orders over shipments) | 4 | W48 `inventory-build` | not gated; P8 Census M3 total manufacturing new orders / Census M3 total manufacturing shipments (P8 copy) from 1992 only |
| M5 | `bottleneck-minimum` (soil science: Liebig's law of the minimum on industry capacity) | 4 | W36 / W32 | not gated; sign not clear in advance |
| M8 | `forecaster-switching` (evolutionary game theory: share of extrapolating forecasters, Livingston Survey) | 4 | new | not gated; F1 contested; about 146 surveys (kill-only) |
| M4 | `policy-gain` (control engineering: the policy rule's loop gain) | 3 | W24 | parked: three or four regimes; a yield transform for bonds |
| M13 | `fomc-novelty` (central-bank text: distance between consecutive statements) | 3 | W27 | parked: priced on the day; text channel dead (W34) |
| M7 | `building-rotation` (forestry: even-aged stock, echo cycles) | 2 | W55 | parked: about five cycles |
| M9 | `narrative-r0` (epidemiology of information spread) | 2 | W34 | parked: blocked in the cloud: `wikimedia.org` |
| M10 | `crash-immunity` (immunology: waning immunity) | filtered | W64 | F2: the dose is a transform of the price path |
| M11 | `cycle-beats` (acoustics: beats of two cycles) | filtered | W62 | F1: phases need two-sided filters |
| M12 | `gdi-parallax` (optics / astrometry: income-side against expenditure-side output) | filtered | W44 | F1: a published statistic read as news |

Twelve of the thirteen are a tested mechanism in other words or fail a filter; that is the
main finding of the scoring step. Only M1 and M8 would be new, and M8 is contested on F1.

**Data reality in the cloud (2026-12-07).**

- Reachable and allowed by robots.txt: P8's host and P8's host
  (every agent allowed; crawl delays 1 s and 2 s), `www.philadelphiafed.org` (only `/api/` and
  search disallowed), `mba.tuck.dartmouth.edu` (the data library is not disallowed),
  `www.federalreserve.gov` (no robots.txt, 404), `shillerdata.com` (only `/404` disallowed).
- P8 answer `curl` with its default User-Agent only; a named generic User-Agent
  got an empty reply (the repo's standing fallback in `parkedgates1._get` is the same).
- **publisher D's data host is on the allowed list but its robots.txt disallows every path for every
  agent**: not fetched (Open decisions item 10).
- **Shiller's `ie_data.xls` is not reachable from the cloud**: `www.econ.yale.edu` reset the
  connection twice, and `shillerdata.com` links the file on `img1.wsimg.com`, which is blocked.
- Blocked by the proxy (one attempt each, 403): `api.bls.gov`, `wikimedia.org`, `www.acli.com`,
  `img1.wsimg.com`.

## Step 3. Reproduction before the gate (the cloud's data rule)

The card named W47 `payout-ratio` (needs Shiller's file) with a French-only number as the
fallback. Shiller's file is not reachable and no earlier gate is French-only, so the lane
reproduced **W51 `card-credit`** (wide-32), which runs on the same two sources as W80 (P8 vintage
vintages and the French factors): from files re-fetched on 2026-12-07, **b -12.39, t -0.416,
406 rows, -t rank 16 of 41 shifted calendars; published b -12.4, t -0.42, 406 rows, rank 16 of
41. No difference at the published precision.** (`REPRO=1 uv run python -I
research/lib/wide49.py`; logged as a note row.)

## Step 4. W80 `output-variability`

**Mechanism.** In cardiology a loss of beat-to-beat variability marks a regulating system
without reserve. Translated to the economy's "beats", monthly changes of industrial production:
low variability lulls (stability on quantities, not on prices), high variability is the
macro-volatility risk that long-run-risk models price. Both readings predict a higher market
excess return after high variability (b > 0).

**Data.** P8 vintage `G.17 IP.B50001.S`, one vintage per month-end 1927-01-31 .. 2024-10-31 (1,174 vintages,
each with the history from 1919-01), so every dose month is read as it was known at the end of
the following month. French Mkt-RF monthly and daily, months to 2025-10.

**Rule (the card's, frozen).** V(m) = SD of the twelve monthly log changes of production in the
vintage of the end of m+1; D(m) = ln V(m) minus the mean of ln V over m-60 .. m-1 (each from its
own vintage). Entry at the end of m+1; outcome Mkt-RF over m+2 .. m+13; controls c12, c1, rv
**and the cycle G(m)** (twelve-month production growth, same vintage); NW 12; rows 1940-07 ..
2024-09. Pass: b > 0, t >= 2, rank <= 2 of 41 earlier-dose calendars (k 25..103), rank <= 2 of
41 surrogates if the acf of D >= 0.8.

**Dry run** (06:28 UTC). 1,011 rows; every vintage present; the last observed month is m in
1,165 rows and m-1 in 9. V peaks at 9.90% in 1934-01; decade means fall from 4.6% (1930s) to
0.47% (1990s), 1.65% in the 2020s. Rounded early vintages: the latest monthly change is exactly
zero in 10-20% of months before 1960, under 6% after (a caveat, below). D: SD 0.525, **lag-1 acf
0.959 (the surrogates gate)**, |end - start| / SD 1.23, so the gating family is **IAAFT** (phase
shown). corr(D, G) -0.46, corr(D, rv) +0.23. rho_k -0.22 .. +0.03. **Regime line (#272, cut
2009): FLAG, easy side for b > 0** (dose shift +0.28 SD, outcome +0.39 SD); cut 1984 (shown) no
flag. A pass would have carried that flag.

### Gate W80: fails (wrong sign)

**W80: b -3.36% over twelve months per unit of D (-1.76% per SD), NW t -1.20, 1,011 rows
1940-07 .. 2024-09; rank 41 of 41 shifted calendars and 39 of 41 IAAFT surrogates (both gating);
phase (shown) 33 of 41. FAIL on the sign, the t and both ranks. Dead by the gate.** (Kill-only in
any case: smallest rank p 1/41 = 0.024 against the bar.) No replication was run (R80 was fixed
to run only after a pass).

Nulls: shifted SD 1.32, median +0.74, 23% past abs 2, range -0.98 .. +3.30; IAAFT SD 0.94, 3%
past abs 2; phase SD 1.19, 5%.

| Cell (% over twelve months per unit of D unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | -3.356 | **-1.20** | 1,011 |
| 1. Horizon 3 months (NW 3) | -1.436 | -1.92 | 1,011 |
| 2. Horizon 6 months (NW 6) | -2.419 | -1.51 | 1,011 |
| **3. No cycle control (c12, c1, rv)** | -1.201 | -0.44 | 1,011 |
| 4. No controls | -0.858 | -0.31 | 1,011 |
| 5a. Rows 1940-07 .. 1982-12 | -9.401 | -2.63 | 510 |
| 5b. Rows 1983-01 .. 2024-09 | +3.375 | +0.96 | 501 |
| 6. Post-sample rows 2009-01 .. 2024-09 | -4.435 | -1.90 | 189 |
| 7. Current-vintage dose (P8 2026-12-07, L = m) | -1.952 | -0.73 | 1,011 |
| 8. Without rows 2019-10 .. 2021-12 | -5.185 | -1.80 | 984 |
| 9. Without rows 2008-01 .. 2009-12 | -4.215 | -1.51 | 987 |
| 10. Level dose ln V (no detrending) | +2.961 | +1.42 | 1,011 |
| 11. 24-month window for V | -5.811 | -2.10 | 1,011 |
| 12. Crash cell (pp of a 20% fall within a year, per unit of D; predicted b < 0) | -2.688 | -0.64 | 1,011 |

**Reading.**

- **No premium on output variability.** After production has been more variable than its
  five-year norm the market earned a little less over the next year, not more: the predicted
  sign is absent on the gate and on ten of the thirteen shown cells (present on 5b, on the
  level dose and, weakly, on the crash cell). Without any control the slope is flat (t -0.31).
- **The cycle control matters in the direction wide-48 found.** Variability is high when
  production falls (corr -0.46 with G), and returns lean high after production falls (G's own
  slope in the gate cell has t -1.50: the sign, not a significant effect; reviewer's rerun).
  Leaving the cycle out (cell 3) moves the dose's t from -1.20 to -0.44; what is left of variability
  beyond the cycle leans the other way. Nothing here is a separate premium.
- **The negative lean is not a lead either.** As a b < 0 claim the gate's t is -1.20, the most
  negative of the 41 shifted calendars but only third from the bottom of 41 among the IAAFT
  surrogates, and it sits in 1940-1982 (t -2.63) with the opposite sign after (+0.96). Cells 1, 5a, 6 and 11 (abs t
  1.9 to 2.6) are **noted only**: the shifted family's SD is 1.32.
- **The physiological claim itself (cell 12) shows nothing**: a 20% fall within the year is not
  rarer after high variability (t -0.64).
- **Vintage effect.** Today's revised series gives -0.73 against the as-known -1.20: same
  sign, smaller. The as-known dose is the honest one; the difference is within noise.
- **The shifted family has a wave in k** (t_k +2.3 to +3.3 at k 39..55 with rho_k only -0.12 ..
  -0.22, and -0.5 to -1.0 at k 65..75), as in W46, W76 and W77: a slow dose against a 12-month
  overlapping outcome. Its largest member (+3.30 at k 49) is the maximum of 40 placebos, not a
  finding.

**Guess against result.** The card guessed t between -1.0 and +1.5 (**wrong**, -1.20, just
outside), rank in the middle third (**wrong**, last and third from last), cell 3 more positive
than the gate (**right**), pass 4% (no pass).

## Caveats

- Early vintages are rounded to whole index points: before 1960 the latest monthly change is
  exactly zero in 10-20% of months, which adds rounding noise to V in the first third of the
  rows. Used as published (the card's rule); the 24-month window (cell 11), which averages more
  of it, gives the same sign.
- The dose is a contrast of one year against the previous five, so it turns negative about
  four years after a spike by construction (rho_k to -0.22); the shifted family is off-centre
  for that reason, and the IAAFT family is the cleaner yardstick.
- A vintage "as of the month-end" is P8's vintage record of what was published by then; the early
  ones (1920s-1940s) were not checked against the printed releases.
- One market, about 85 years, overlapping twelve-month outcomes: kill-only by design.
- The reproduction check covers the P8 vintage and French pipeline, not Shiller's file (not
  reachable from the cloud).

## Count

W80 counted as a **new mechanism** (the card's call: the cycle is controlled inside the gate
cell, so the cell tests variability apart from W38's cycle): **128 mechanisms, 29 tested by a
strategy, none passed; 79 gates** (main's 78 plus W80), five kill-only passes (W32, W36, W45,
W53, W73), each killed by its replication; family bar p < 0.10 / 128 = **0.00078**. The reviewer
may count it under W38's or W44's (uncertainty premium) instead: then 127 and 0.00079.

Rows logged in `tries.md`: 1 `screen` (W80 with its cells), 3 `note` (the pick with all
thirteen candidates, the reproduction check, the count).

## Follow-ups

- **Do not redo W80** with other windows, horizons, detrending or sample halves: the gate
  failed on the sign, and cells 5a, 10 and 11 were seen.
- **WIDER**: M6 `capacity-drop` (score 5; P8 `G.17 CAPUTL.B50001.S` 1967 on, reachable in the cloud) as a hinge
  term beside linear utilisation, cycle control in the gate cell; counts under W36's mechanism,
  low prior.
- **WIDER**: M8 `forecaster-switching` on the Livingston Survey (Philadelphia Fed, reachable):
  about 146 half-yearly surveys, kill-only; settle the F1 question on the card first (a
  published survey passes only as a low-premium state).
- **WIDER**: M3 `order-bullwhip` if a keyless pre-1992 orders and shipments series exists on an
  allowed host (not looked for); counts under W48's mechanism.
- **DEEPER (method)**: the wave in k of the shifted family on single-series gates with a
  60-month-detrended slow dose and a 12-month outcome (W46, W77, W80): a size study with planted
  nulls would say whether the detrending window itself makes it (the dose anti-correlates with
  itself at 4-5 years) and whether shifts should stop short of the window.
- **DEEPER (cloud data)**: Shiller's `ie_data.xls` cannot be fetched in the cloud
  (`www.econ.yale.edu` resets, the file sits on `img1.wsimg.com`), publisher D's data host forbids every
  agent in robots.txt, and BLS (`api.bls.gov`) is not on the allowed list: lanes that need
  them (W47's line, publisher D series, W77's line) wait for the desktop or for the
  owner to widen the list.
- Parked from the pick, with the reason: M2 (BLS blocked), M9 (`wikimedia.org` blocked), M4,
  M7, M13 (score 3 or less), M5 (sign unclear); filtered: M10 (F2), M11 (F1), M12 (F1).
