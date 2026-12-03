# wide-46 card: W75 `rule-intensity`, a burst of final federal rules as a regulatory-risk premium on the US market (gate 2004-2025, no replication sample)

Lane `wide-46` (WIDER), written 2026-12-03 (about 03:15 UTC) **before any value of the dose or
of the outcome was computed against each other, and before any monthly dose value was read**
(card pushed first; the commit time is in git). Candidate: wide-15's X9 `rule-intensity`
(`research/ideas.md`, wide-15 table, score 4, parked; `research/wide-15.md` step 2).

Gate id **W75** (W72 wide-44, W73 wide-45, W74 affine-tp-1 are in review; `main`'s family ends
at W71; W42, W52, W67 unused). If another lane lands a W75 first, the merging lead renumbers;
the card keeps W75.

## Why this candidate (the pick)

The task: the next highest-scored untested `ideas.md` candidate whose mechanism is new and that
is testable on keyless data. Score 6: `patent-surge` (W50) and `deficit-premium` (W57) done;
`quake-supply-spillover` parked on power 0 and non-keyless weights. Score 5: `settlement-fails`
done (W58); `storage-premium` taken by wide-44 (W72, PR #310); wide-44 set aside
`lending-standards`, `river-freight`, `crackdown-shock`, `fraud-revelation` and
`jackpot-substitution` (reasons in `research/wide-44.md` on branch `wide-44`): not redone.
What is left, in score order:

| Candidate (score) | Why not picked |
|---|---|
| `scotus-business` (wide-23 C4, 5 with cause 0) | F1 only partly (opinion days are announced and a case outcome is priced as a probability on the day, so it is an event, not a dose a premium can attach to); index-level reach near zero (decisions hit single firms), as its own row says |
| `flu-absenteeism` (wide-23 C8, 5 with cause 0) | not a new mechanism: the outbreak / activity-shock premium died in W30 `outbreak-premium`; wide-31 filtered its twin `flu-season` as a duplicate; ILINet is back-filled after release (not as-known) |
| **`rule-intensity` (wide-15 X9, 4)** | **picked**: keyless daily-dated data (Federal Register API), a premium reading (F1 (b)), and a channel no gate has measured (below) |
| `volcanic-veil` (4) | six eruptions since 1871: power 0; its food-price link died in W32/R32 |
| `fragmentation-premium` (4) | its own row: the Pastor-Veronesi premium of W27 and W41, both dead |
| `dev-activity`, `fed-research-tone`, `road-deaths` (4) | cause 0 / no keyless dated corpus |
| `approval-mood`, `margin-leverage`, `strike-idleness` (4) | data blocked (robots.txt disallows AI agents; Cloudflare; BLS wants a contact e-mail in the user agent) |
| `mass-casualty-mood`, `overtime-hours`, `energy-burden` (4) | a dead channel renamed (W31 mood; W36 output gap) / no signed channel |

## What was seen before this card (disclosed)

- `www.federalregister.gov/robots.txt` (2026-12-03): `User-Agent: *` disallows
  `/documents/search`, `/articles/search` and a few account paths; `/api/v1/` is not
  disallowed; no crawl delay (requests sent 2-3 s apart, curl's default user agent). The API
  is documented, keyless; Federal Register content is US government work (public domain).
- One structure probe: the notices of 1994-01-03 (`count` 66, field `significant` null).
- **Coverage checks, which show dose levels (disclosed):** annual counts of documents of type
  RULE 1994-2026 (1994: 128; 1995-2024 between about 2,900 and 5,000 a year, falling over
  time; 2025 about 2,400), and of RULE documents with `significant` = 1 and = 0 per year (the
  flag is set on a minority of rules: 1 in 96 (1995) to 486 (2016) a year, 0 on 332-1,644; most
  rules have it null); monthly RULE counts 1994-01 .. 1996-03: **1994 is nearly empty** (89 in
  January, then 0-26 a month), **complete from 1995-01** (about 300-500 a month). No monthly
  value after 1996-03 was printed, no growth or dose was computed, and nothing was set against
  any return.
- Downloaded 2026-12-03 03:11 UTC to the local cache `wide-46/fedreg/2026-12-03/` (38 KB):
  `rule_monthly.json` (`/api/v1/documents/facets/monthly?conditions[type][]=RULE`, sha256
  2de3e44a...) and `rule_sig1_monthly.json` (same with `conditions[significant]=1`, sha256
  8af01e73...): 396 months each, 1994-01 .. 2026-12 (December 2026 partial, not used). Read:
  key count and first and last keys only.
- Ken French `F-F_Research_Data_Factors_CSV.zip` and `_daily_CSV.zip` (cached 2026-11-12): read
  by many lanes (W44, W45, W61 ...), never against a Federal Register dose. No lane has fetched
  the Federal Register (grep of `research/` for `federalregister`: only data-wide-1's inventory
  row 15 and wide-15's idea).
- From general knowledge, before any number (an expectation, not a reading): outgoing
  administrations publish bursts of rules in their last weeks ("midnight regulations": Dec 2000
  - Jan 2001, late 2008, late 2016, late 2020, late 2024); the bank rules of 2010-2014 followed
  the 2008 crisis; the 2017-2020 administration cut new rules. Shown cells 5 and the second era
  line take these out or mark them.
- Literature `[memory]`: Kalmenovitz (Review of Financial Studies 2023, "Regulatory intensity
  and firm-specific exposure"): firm-level regulatory intensity from the Federal Register and
  agency agendas lowers investment and hiring; Pastor and Veronesi (JF 2012, JFE 2013): policy
  changes and political uncertainty carry a risk premium; Baker, Bloom and Davis (QJE 2016):
  the regulation category of policy uncertainty. A monthly test of aggregate final-rule bursts
  against the next months' market premium is not in them `[memory]`.

## Prior work, and why this is a new mechanism

| Record | What it measured | Status | How W75 differs |
|---|---|---|---|
| W27 `congress-workload` (wide-15) | weekly House and Senate roll-call counts within session weeks as a political-uncertainty premium (Pastor-Veronesi) on SPY | dead (t -0.19, wrong sign) | the nearest. W27 measures **legislative deliberation**: votes on bills, most of which never become law, i.e. uncertainty about which policy will be chosen. W75 measures **binding executive-branch regulation already adopted**: final rules carry compliance costs, enforcement and litigation risk that land on firms after adoption (Kalmenovitz's regulatory intensity), a different branch, stage and meter; wide-15 scored X8 and X9 as two candidates (X9 "unseen 1, not killed 1" while X8 was on the same card) |
| W41 `cabinet-collapse`, W41n | government falls across countries (political instability) | dead | instability of the government itself, not the volume of rules it adopts |
| `fragmentation-premium` (wide-25, parked) | party-system fragmentation | parked as the W27/W41 channel | a persistent political state, not regulatory output |
| W20 Fed purchase dose | central-bank asset purchases (a flow) | dead | a market flow, not regulation |
| W44 `revision-noise` | statistical-agency revisions | dead | data quality, not rules |
| `fomc-dissent` (parked, 3), `beige-book-tone` (parked, 3) | monetary-policy committee signals | parked | monetary policy, scheduled meetings |

**Count (argued now).** No earlier gate uses regulatory output. The channel (a burst of new
binding rules raises the regulatory risk that equity holders bear, which earns a premium over
the following months) is the **regulatory-risk premium: a new mechanism**, one gate row. Main
after W71 reads 127 mechanisms, 29 tested by a strategy, 68 gates; with W75 alone: **128
mechanisms, 29 tested by a strategy, 69 gates; family bar p < 0.10 / 128 = 0.00078**. W72-W74
are in review (PRs #310, #311, #309); the lead reconciles the counts at merge. If the lead
files W75 under W27's mechanism (a broad "government-policy premium" reading), the mechanisms
stay at 127 (bar 0.00079) and the gate count still rises by one.

## F1 and F2

**F1 (b), a risk premium.** Final rules are public the day they are published (and most were
pre-announced in the Unified Agenda and on public inspection the day before, data-wide-1). The
premium reading needs no one to miss them: holders are paid for bearing the extra regulatory
risk over the months after a burst, whether or not they read the Register. A reading that
relies on the market overlooking the rules would fail F1; the card does not use it.

**F2 with controls (-1).** Rule waves follow crises (the 2010-2014 bank rules after 2008) and
political turnover (midnight rules), which follow markets with lags of months to years. The gate
controls for the market's own past 12-month and last-month excess return and its realised
variance over the last three months (W45's controls, `wide28.build`); the multi-year crisis lag
is not controlled, so halves and the transition-window cell are shown.

## Score (ideas.md convention: wide-10 columns, wide-11 filters; before any number)

| Cause | Dose | Post-sample | Power | Unseen | Not killed | F2 cost | Score | Prior |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| 0 | 2 | 0 | 1 | 1 | 1 | -1 | **4** | 0.5% |

Same as wide-15's row. **Cause 0:** no signed size argument ties aggregate rule counts to the
index premium; most rules are routine (safety directives, local designations). **Dose 2:** a
graded count dated by publication day, never revised. **Post-sample 0:** the regulatory-intensity
literature runs to about 2018 `[memory]`. **Power 1:** about 250 monthly rows 2004-2025. Prior
0.5%; a kill is the expected outcome (wide-15: "a lane that runs them should expect a kill").

## Hypothesis and sign (fixed before any number)

After a burst of final rules (more than a year earlier in the same three calendar months), the
US market's excess return over the following months is higher: **predicted sign b > 0**. Ranks
are taken on t (the largest t ranks 1). A negative t is reported as wrong-sign and passes
nothing.

## Rule (frozen)

- **Count:** N(m) = number of Federal Register documents of type RULE (the "Rules and
  Regulations" section: final and interim final rules, including corrections and technical
  amendments the API types as RULE) published in month m, from the cached monthly facet (the
  facet groups by publication date; assumption stated). Months 1995-01 .. 2026-11 (1994 is
  incomplete in the API; December 2026 is partial). As known: a published document is never
  removed or re-dated.
- **Dose:** D(m) = ln[N(m-2) + N(m-1) + N(m)] - ln[N(m-14) + N(m-13) + N(m-12)], the
  year-on-year log growth of three months of final rules (the same form as W45, `wide28.dose_series`,
  window 3), which removes the calendar season and the slow decline in rule counts. Known at the
  end of m. D defined from 1996-03.
- **Entry** at the end of m+1. **Outcome** y(m) = French Mkt-RF summed over months m+2 .. m+4
  (%). Return months up to 2025-10 (train; the held-out year is not read).
- **Controls** (known at entry, W45's `wide28.build`): c12 = sum of Mkt-RF over m-10 .. m+1;
  c1 = Mkt-RF of m+1; rv = ln of the sum of squared daily Mkt-RF over months m-1 .. m+1.
  Constant.
- **Rows (gate):** m = **2004-10 .. 2025-06** with y and the controls defined (every one of the
  40 shifted doses is then defined: 2004-10 - 103 = 1996-03); about 249 rows; the count is
  printed.
- **Statistic:** OLS of y on D and the controls; t of b with Newey-West **3 lags**
  (`gatepower.dk_fit`); b in % over three months per unit of D (log points).

## Placebo nulls

- **Shifted (earlier-dose calendars):** D_k(m) = D(m - k), k = 25, 27, ..., 103 (40), on the
  gate rows. Each placebo dose is at least 25 months older than the real one; the real lag is 2-4
  months and the smallest placebo lag 27-29 months, so no placebo recreates the real alignment.
  The year-on-year dose can echo at multiples of 12 months: the shifts are odd (never a whole
  number of years) and the dry run prints rho_k = corr(D(m), D(m - k)) on the gate rows
  (descriptive). Rules answer markets only with long lags (F2), so earlier shifts are the clean
  side; no later dose is used.
- **Surrogates:** 40 of the full D series (1996-03 .. 2026-11), `gatenull2.surrogate_doses`,
  seed 4675: IAAFT if |end - start| of D exceeds one SD in the dry run, else phase. **Gating if
  the dry run's lag-1 acf of D is 0.8 or more** (gate-null-2 practice), otherwise shown only.
  The other family is shown.
- **Pass (kill-only):** b > 0, t >= 2, rank of t <= 2 of 41 in the shifted family and (when
  gating) <= 2 of 41 surrogates. Smallest honest p 1/41 = 0.024, far above the family bar: **a
  pass only says "not dead yet"; a fail kills the idea.**

## Replication

**None is available now, said plainly.** The API's complete monthly record starts 1995, so
there are no earlier independent years, and the dose is one country's. A pass would be
parked as "not dead yet" until a forward read on return months after 2026-11 (at least five
years, card then); no R75 is run now.

## Shown cells (not gating; on the gate rows unless said)

1. Horizons 1 month (NW 0), 6 months (NW 6), 12 months (NW 12).
2. No controls.
3. Significant final rules only: D_sig built the same way from `rule_sig1_monthly.json` (months
   1996-01 on; the flag is set on a minority of rules and may have been filled in after
   publication, so this cell is **not as-known**).
4. Halves 2004-10 .. 2014-12 and 2015-01 .. 2025-06.
5. Without the presidential-transition windows: rows m in Nov(T) .. Mar(T+1) or Nov(T+1) ..
   Mar(T+2) for T = 2008, 2016, 2020, 2024 (the rows whose current or year-ago three-month
   window holds a midnight-rule month), dropped.
6. Without rows 2019-10 .. 2020-12 (the pandemic crash and rebound in the outcome window).
7. Slower dose: year-on-year log growth of twelve months of rules (window 12; D12 defined from
   1996-12, all gate rows covered).

## Diagnostics (descriptive, printed in the dry run before the real run; no b or t)

- Rows, D's mean, SD, lag-1 acf (decides the surrogates' role, written down before the real
  run), |end - start| / SD, rho_k for k = 25..103.
- `smoothscreen1` on monthly ln N in 1995-2009 and 2010-2025 (a count, not an index: a
  `smoothed` flag is noted, not acted on).
- **Era lines** (`gatenull6.regime_flag` / `dry_run_line`, sign +1): the house cut 2009-01-01
  and a second descriptive cut 2017-01-01 (the start of the 2017-2020 deregulatory push, from
  general knowledge). If either FLAGs (the step alone favours b > 0), a positive gate t is read
  against cells 4 and 5.

## Process

Dry run (`DRY=1`: counts, acf, rho_k, screen, era lines; no b or t), then one real run. Code
`research/lib/wide46.py` and offline tests `tests/test_wide46.py` pushed before the first run.
Statistics only in the repo; raw API files stay in the local cache. One `screen` row in
`tries.md` for W75 and one `note` row for the pick.
