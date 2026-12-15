# Card tax-wedge-xc-1: after a market's statutory corporate tax rate rises (against its own rate three years earlier), is its next-year equity excess return higher? JKP markets, rates as first published by the Tax Foundation where editions exist, 1983-2024

Lane `tax-wedge-xc-1`, 2026-12-09 UTC, branch `tax-wedge-xc-1` from `main` 24681687.
**Step 1 only (dose side). Written and pushed before any statistic of this test was computed or
read**: at the time of this commit no rate value has been parsed (only the CSV header line of
three editions was read, to learn the column layout), no JKP file has been opened, no coverage
count, no dose statistic, no return. The gate itself needs the lead's go after step 1. Gate label
**TW1** (gate id: "W-new (lead assigns)").

Source of the idea: `research/ideas-hunt-7.md` rank 3 (`tax-wedge-xc`), with the **alternative
source for corporate rates** named in the lane's private note instead of the OECD hand download.
That source passes the owner's source test (section "Data"), so it is named here.

## What the brief asks (carried as given)

1. Robots and terms of the source host first; fetch only named files, politely, with a sha256
   manifest under the cache root; never delete downloads.
2. Card first (this file), pushed before any number: mechanism (new, or a re-test under the
   nearest of the mechanisms with the re-test guard written first), as-known dating of rate
   changes, the untouched leg.
3. Step 1 = dose side only: coverage, N_eff on the dose, power at IR 0.15 / 0.30. **No return
   read.** Then stop: the gate (TW1) waits for the lead's go.

## The claim, the sign, and an honest note on the mechanism

- **Claim (TW1):** when a market's standard top statutory corporate income tax rate has risen
  against its own rate three years earlier (relative to the other markets in the same year), the
  required return on its listed equity is higher, so its equity excess return in the following
  calendar year is **higher**. **Predicted sign: b > 0.**
- **Mechanism, as tested: a corporate-tax risk wedge** (F1: a premium for bearing risk, earned on
  public information). Two routes, both `[memory; not re-read]`: (i) **asymmetric taxation**: the
  state takes a share of profits but refunds losses only partly, so it holds something like a
  call on the firm's profits and shareholders keep more of the downside per unit of value; a
  higher rate makes the equity claim riskier per dollar of price (Majd and Myers 1987, NBER WP
  on tax asymmetries; Green and Talmor 1985 on the same asymmetry); (ii) **leverage**: a higher
  rate raises the value of the debt tax shield, firms borrow more, and levered equity carries
  more risk (Graham 2000, JF, on the tax benefits of debt). Both say b > 0.
- **The weakness, stated before any number.** ideas-hunt-7 proposed Sialm's (JF 2009) wedge:
  investors need a higher pre-tax return where **equity income is taxed at the investor level**
  (dividends, capital gains). A corporate rate is not that tax: JKP's returns are already after
  corporate tax, and under the textbook view a corporate rate change moves the price once, when
  it is enacted, and leaves the later required return unchanged. So the Sialm channel does not
  carry over to this dose; only routes (i) and (ii) do, and they are second-order. The source
  covers only corporate rates, which is why the claim is restated here rather than tested as
  Sialm's. **Prior: low.** Guess before any number: P(kill-only pass) about 4%.
- **Contrary evidence:** Wang and Macy (Applied Economics Letters 28(6), 2021; 54 countries,
  2002-2017 `[ideas-hunt-7's search snippet; not read]`): larger corporate tax **cuts** are
  followed by **higher** world-adjusted returns, read as underreaction. That is b < 0 on this dose
  and a slow-diffusion channel (W124's), which fails F1 as a premium. A one-sided b > 0 gate
  cannot pass on their finding; if their result holds out of sample, TW1 fails by sign.

## Counting (my call; the lead rules) and the re-test guard, written first

- **My call: NEW mechanism ("corporate-tax risk wedge").** No gate, try row or filtered set is
  on tax rates as a priced state (ideas-hunt-7's keyword search over `research/`: the tax hits
  are `tax-drain`, `refund-runoff` W28 and `wash-sale-echo` W14, all flows, not a wedge; the
  OECD-dividend-rate sketch `tax-wedge-xc` in `ideas.md` is this idea's own row, no gate). Main
  at 24681687: **150 mechanisms, 30 tested by a strategy, 132 gates, ten kill-only passes**
  (`research/lib/ledgerconsistency1.py`). If counted new: 151, bar 0.10 / 151 = 0.000662,
  one-sided z **3.211** (used for all power below).
- **Nearest gated mechanism: W124's slow diffusion of real-activity news** (`beige-book-tone`,
  dead), because the only published cross-country result on this dose (Wang and Macy) is an
  underreaction reading. The claim here has the opposite sign and a risk channel, so I do not
  count it there. Other neighbours, not the same state: W27 (policy-uncertainty premium: the
  uncertainty of policy, not the level of a tax), W121 (partisan risk-aversion premium: who is in
  power), W105 (policy-news drift: central-bank news).
- **Re-test guard, in case the lead counts it under W124** (DECISIONS 2026-12-09; every earlier
  gate of W124; same analytic formula, z 3.211): W124 is the only gate of that mechanism.

| Earlier gate | N_eff (its record) | P at IR 0.15 / 0.30 / 0.50 |
|---|---:|---|
| W124 (`beige-book-tone-1`) | about 42 years | 0.010 / **0.079** / 0.417 |
| (W124 at the card's upper figure, ideas-triage-2) | 55 | 0.015 / 0.125 / 0.588 |

  Guard for TW1 under W124: power at IR 0.30 **at least 0.70 and at least 2 x 0.125 = 0.25** (the
  upper figure, to be strict). Condition 2 is easy; condition 1 needs N_eff >= 181 on the dose.
  Step 1 computes TW1's N_eff and states whether the guard passes.

## Data

- **Dose source: OPEN (licence found and quoted).** Tax Foundation, "Corporate Tax Rates around
  the World" dataset (standard top statutory corporate income tax rates, about 225 jurisdictions,
  1980 to the edition year), posted by its publisher on GitHub
  (`github.com/TaxFoundation/worldwide-corporate-tax-rates`, one branch per annual edition).
  - The repository's README: "The dataset we compiled for the years 1980 to 2023 is made available
    as a resource for research." The repository has no licence file (GitHub's licence field is
    empty), so the publisher's site-wide notice governs.
  - Tax Foundation "Copyright Notice" (taxfoundation.org/copyright-notice/, read 2026-12-09):
    "Work by the Tax Foundation, unless otherwise noted, is licensed under a Creative Commons
    Attribution NonCommercial 4.0 International License. Materials, including reports and
    graphics, may be reproduced and distributed for non-commercial purposes only, provided that
    clear attribution is given to the Tax Foundation and, where applicable, a URL to the relevant
    Tax Foundation web page is included. There is no licensing or reproduction fee required
    provided materials are used solely for non-commercial use."
  - Owner's source test: free download, no account or special status, CC BY-NC 4.0 allows our
    non-commercial, no-republication use (the precedent is JKP's CC BY-NC 4.0, ruled open
    2026-12-08 05:42). Raw files are never committed. Cite: "Tax Foundation, Corporate Tax Rates
    around the World (dataset, editions 2019-2026), CC BY-NC 4.0". The dataset compiles rates
    from accounting-firm guides, OECD and government sources; the rates are statutory law, the
    compilation is the Tax Foundation's. **The CoS may overrule this reading**; until then the
    name stands as open.
- **Robots and terms of the hosts (read 2026-12-09, copies saved, real files checked):**
  - `taxfoundation.org/robots.txt` (HTTP 200, text): names `anthropic-ai` and `Claude-Web` with
    `Crawl-delay: 5` and **no Disallow**; `User-agent: *` disallows only search, query-filter and
    `wp-json` paths. Tier: not 1 or 2 (CoS 04:41 refinement: named, only some paths disallowed;
    the open paths are allowed with the crawl delay as minimum gap). Fetched there: two pages
    only (privacy policy, copyright notice; 6-second gaps; four terms-page guesses returned 404).
  - `github.com/robots.txt` names ClaudeBot, Claude-SearchBot and Claude-User with `Crawl-delay:
    1` and disallows some paths (`/*/raw/`, `/*/tree/`, archives, commits pages, search), not the
    repository API. **No page of github.com was fetched.** All files came through the **GitHub
    REST API** (`api.github.com`, authenticated as the project's bot account), the access route
    GitHub's terms name for automated collection. GitHub Acceptable Use Policies, section 7
    (read from GitHub's own `site-policy` repository): "Researchers may use public, non-personal
    information from the Service for research purposes, only if any publications resulting from
    that research are open access." and "Scraping does not refer to the collection of information
    through our API." Our records are public. `raw.githubusercontent.com` (robots 404) was not used.
- **Files fetched (named only, 2-second gaps):** `rates_final.csv` (rates by ISO3 and year,
  wide) of eight editions: 2019 (master commit of 2019-12-09), and the branch tips `2020-update`,
  `2021-Update`, `2022-Update`, `2023-Update`, `2024-Update`, `2025_Update`, `2026_update`; plus
  README, source documentation and the policy texts above. About 0.45 MB in all, under
  `<cache>/tax-wedge-xc-1/2026-12-09/` with `manifest.jsonl` (edition, commit sha, path, bytes,
  sha256) and `MANIFEST-extra.jsonl` (robots and terms copies).
- **Outcome source (open, CC BY-NC 4.0):** Jensen, Kelly and Pedersen (JF 2023) country market
  returns, `snaps.DW3_JKP_PIN`, file `all_countries_mkt_monthly_vw_cap.zip`, monthly rows,
  `location` (ISO3), `date`, `ret` (value-weighted, capped, USD, already over the US one-month
  bill, as the other JKP lanes) and `n_stocks`. **Step 1 reads only `location`, `date`, `freq`,
  `n_stocks` and whether `ret` is present** (coverage). No return value is parsed in step 1.
- No Yahoo, no P0-P19 file, no P8-origin file.

## As-known dating of rate changes (fixed here)

- **Edition year E** of a file = the year its branch was published (2019 ... 2026; the 2025
  edition's tip is dated 2026-01-02 and the 2026 edition's 2026-12-02: E is the edition's name,
  and the 2025 edition's data year 2025 is treated as known only from **2026-01-02**).
- **First edition** F(m, t) = the earliest edition holding a value for market m and data year t.
  For t >= 2019, the value is the rate **as first published** (the edition of year t, or later
  if the market was added later). For t <= 2018, the earliest edition (2019) is a backfill: the
  value is the statutory rate in force in year t as compiled in 2019, not a first print. A
  statutory rate is law, public when enacted (normally before or during year t); the risk is a
  compilation error later corrected or a retroactive change, not hidden information. Step 1
  **counts how many values differ between editions** (revisions) as a dose-side check.
- **Dose year t, return year R = t + 1**, but never before the edition that holds the value is
  public: R >= F(m, t) + 1 for t >= 2019 (so R = t + 1 holds for values first published in
  their own year's December edition; a value first published later moves R later), and R = t + 1
  for t <= 2018 (law in force, public by the end of t). For the 2025 edition (published
  2026-01-02) the rule makes R >= 2027, outside the data.
- **Both values of a dose come from one edition** (the first edition of the later year t), so
  a revision between editions cannot enter as a fake change.
- **Return years R <= 2024**: November and December 2025 lie in the protocol's held-out window
  (train ends 2025-11-09), so return year 2025 is not used (as turnover-xc-2).

## TW1 design (fixed here; run only after the lead's go)

- **Dose.** d(m, t) = CIT(m, t) - CIT(m, t - 3), percentage points, both from edition F(m, t);
  then the same-year cross-market mean over the gate's markets is removed (all year-t values are
  public by R - 1, so the demeaning uses nothing later). z-scored once over the gate rows.
  Markets without a corporate income tax (rate 0 in both years) stay in with d = 0.
- **Rows.** JKP markets (ISO3 match) with the dose and all 12 monthly returns of R, t - 1 and t
  (controls) and `n_stocks` >= 10 in each month of R. **Dose years 1983-2023, return years
  1984-2024.**
- **Outcome** y(m, R) = sum of the 12 monthly JKP `ret` x 100 of calendar year R.
- **Controls (F2: tax changes may follow booms or busts):** r0 = summed `ret` x 100 of year t, r1
  = the same of t - 1.
- **Fixed effects:** country and return year (exact two-way projection, as `policyratexc1.fit`).
  **Fit:** pooled OLS, Driscoll-Kraay t by return year, 2 Bartlett lags (house annual setting).
- **Untouched leg (replication, fixed here).** The only cross-country paper on this dose (Wang
  and Macy) saw return years about 2002-2017 in 54 countries (list not read). **Touched = return
  years 2003-2018 for every market** (their dose years 2002-2017, plus one year; markets not
  known, so all are treated as touched). **Untouched leg = return years 1984-2002 and 2019-2024.**
  The 2019-2024 part uses rates as first published (editions 2019-2023). Sialm saw only the US
  (personal taxes); no other paper on corporate rates and later index returns was found.
- **Which set gates** is decided in step 1 from the dose-side power only, by this rule fixed now:
  if the untouched leg alone reaches **>= 0.70 at IR 0.30**, it is the gate and the touched years
  are shown only; otherwise the **whole panel is the gate** and the untouched leg is a sign check
  (pass condition 5) and the replication waits for new return years. If even the whole panel is
  under 0.70 at IR 0.30, step 1 says so and the lead decides whether to stop (as a new mechanism
  there is no floor; under W124 the guard would fail).

## Nulls (fixed here)

- **Earlier-dose calendars (deciding):** d(m, t - k), k = 4, 5, ..., 23 (20 calendars; k >= 4 so
  the shifted change shares no year with the true change), y and controls unchanged, as-known
  rule unchanged; a row drops from a calendar if the shifted dose does not exist. Rank of the
  true t among the 21, **most positive = 1**. Pass needs rank 1 of 21 (size 0.048).
- **#284 shared-phase joint null (kill-only):** 1,000 surrogates from
  `paneldksize1.shared_phase` (`demeaned=False`), masked to the gate rows, seed **2311**, each
  refitted like the true dose. Printed: the true t's percentile, the null's 95% quantile of t and
  95% quantile of |t|.
- **Rule (b): out of scope** (annual panel with year effects; DECISIONS 2026-12-08). Stated only.

## Pass (all; kill-only)

1. b > 0; 2. DK t >= +2; 3. calendar rank 1 of 21; 4. #284: t above the null's 95% quantile of t
**and** |t| above its 95% |t| quantile; 5. (only when the whole panel gates) b > 0 on the
untouched leg alone.

A pass is a kill-only pass ("markets whose corporate rate had risen against three years earlier
earned higher dollar excess returns the next year, net of country and year effects and past
returns"); no pick is possible (smallest attainable p 1/21 and 1/1,001). A pass needs its own
replication on untouched data (new return years from 2026 on, rates first published). **Fail
(any condition missed): dead;** no re-run on another lag length, horizon, market set, controls,
edition rule or dose form.

## Shown cells (fixed here; never gating)

1. No controls. 2. Country effects only. 3. Dose not year-demeaned. 4. One-year change
CIT(t) - CIT(t - 1). 5. Five-year change. 6. Today's values (2026 edition) instead of first
editions. 7. Developed (PRX1's list of 24) and emerging separately. 8. Untouched leg alone and
touched years alone. 9. Cuts only (d < 0 rows against zero-change rows) and rises only. 10. DK
lags 1 and 4. 11. Outcome R + 1. 12. Dose winsorised at 1% / 99%.

## Step 1 (this PR): dose side only

Code `research/lib/taxwedgexc1_step1.py` (reads the eight editions and JKP coverage columns;
prints statistics only, never a rate row or a return). It reports, before any outcome:

- coverage: markets and market-years with a dose, the JKP overlap (presence of 12 returns only),
  rows per return year, the whole panel and the untouched leg;
- revisions: how many (market, year) rates differ between editions (counts and the share over
  1 percentage point), and how many data years t >= 2019 were first published later than
  edition t;
- dose persistence and breadth: pooled acf1, mean pairwise dose correlation, effective markets,
  cap rows x (1 - acf1) / (1 + acf1), N_eff = min(years x effective markets, cap) (the
  turnover-xc-1 / ideas-hunt-7 method, `turnoverxc1_step1.n_eff`), the share of zero-change
  rows;
- power P = Phi(IR x sqrt(N_eff) / 1.08 - 3.211) at IR 0.15 / 0.30 / 0.50 for the whole panel and
  the untouched leg, the one-year and five-year forms as shown alternatives; the re-test guard
  verdict under W124.

## Limits named in advance

- The corporate rate is not the investor-level tax of Sialm's wedge (above); the mechanism
  tested is second-order.
- Statutory top rates only: no special regimes, reduced small-firm rates, surtaxes that the
  dataset omits, or effective rates. Tax-exempt and foreign marginal investors are not modelled.
- Pre-2019 values are a 2019 compilation (law in force), not first prints.
- Rate changes cluster (1980s-2000s cuts), so the dose is sparse: many zero-change rows.
- Dollar returns: currency moves are in the outcome; year effects remove only the common part.

## Tries and counting

- Step 1 adds one `note` row to `research/tries.md` (no try, no gate). The run (after the lead's
  go) adds the gate row as "TW1 (card label W-new; ...)".
- **Counting if run: +1 gate; +1 mechanism if the lead agrees it is new** (151 / 133, bar
  0.000662); under W124, +1 gate only, and only if the guard passes.

## Amendment 1 (2026-12-09, lead's call after step 1; written and pushed before any draw of step 1b)

The lead counted TW1 **new for now** (the CoS may overrule; the guard passes either way) and
reserved gate id **W131**, with **no go yet**. The reason is that step 1's analytic power treats
the 1,110 untouched rows as independent, while TW1's DK t rests on the return-year sums (25
return years). **Step 1b** simulates the gate's actual statistic on synthetic outcomes. **Still
no return value is read** (no JKP `ret`).

- **Rows and dose:** the exact 1,110 rows of the untouched leg from step 1 (89 markets, return
  years 1984-2002 and 2019-2024; the empty years 2003-2018 are kept as empty Bartlett periods)
  and the real dose: the three-year change of the first-edition rate, same-year mean over these
  rows removed, z-scored once over them (the card's TW1 dose, no winsorising).
- **Statistic, exactly as TW1:** OLS of y on the dose, r0 and r1 after the exact two-way
  (country and return-year) projection (`policyratexc1.twoway_basis`), Driscoll-Kraay t by
  return year with 2 Bartlett lags over calendar-year distance (`gatepower.dk_fit`). r0 and r1
  are synthetic: draws of the same noise model as y for years R - 1 and R - 2 (sharing those
  years' world factor), independent of the planted effect. They keep the regressor count.
- **Noise (central, used by the guard):** as carbon-xc-1 amendment 2: e(i, R) = s_i (beta_i f_R
  + u(i, R)), f_R ~ N(0, 1) per calendar year, beta_i ~ N(1, 0.5^2), s_i = exp(N(0, 0.4^2)) per
  market, u Student t with 5 df scaled to unit variance; all redrawn every draw. **Shown only:**
  i.i.d. N(0, 1) noise.
- **Planted effect:** y = b z(d) + e with b = IR x SD of the two-way-projected noise in that draw
  (IR = per-row signal-to-noise of what the gate sees). Levels: IR 0 (size), 0.15, 0.30.
- **Draws:** 2,000 per level and noise model, seeds 131001 (central) and 131002 (i.i.d.), plus
  the IR level x 100 (as carbon-xc-1); one process.
- **The guard's number (fixed now): the share of the 2,000 central draws at IR 0.30 with b > 0
  and DK t >= 3.211.** If it is **>= 0.70**, TW1 gets the lead's go after a fresh review merges
  #562. If it is below, **the lane stops at step 1** and nothing is counted. Reported with it:
  the same share at IR 0.15; the size under the null (shares with t >= 3.211, t >= 2, |t| >=
  1.96); the share with t >= 2 at each IR; the i.i.d. rows; and, shown only, mean t / sqrt(25).
  The calendar-rank and #284 conditions are not simulated: they can only lower a pass rate.
- The analytic numbers of step 1 stay in the record as computed, marked as superseded for the
  guard by the simulated number.

## Amendment 2 (2026-12-09, lead's scale call pending the CoS; written and pushed before any draw at the new scale)

power-calib-1 (#575, in review) found that the house guard was computed at IR **per row**, while
the anchors 0.15 / 0.30 are **pooled per-year portfolio** information ratios. The lead's call
(pending the CoS): guards cite the pooled per-year portfolio IR, simulated on the card's own
design. Step 1b therefore reports both scales.

- **Per-row scale (as carded in amendment 1):** the numbers already run stand and are reported
  as they are.
- **Pooled scale (the guard's number from now on):** IR_pool = the per-year information ratio
  of the dose's portfolio. Each return year's portfolio return is the sum over that year's rows of
  the projected dose (country and year effects and the two controls removed) times the outcome.
  IR_pool is that series' mean over its SD across the 25 non-empty return years.
- **Conversion (fixed now):** per-row IR = IR_pool / k, with k = sqrt(effective markets per
  year), taken from the simulation of the card's design. Step 1b's central run at per-row IR
  0.30 gave mean t / sqrt(25) = 2.294, so **k = 2.294 / 0.30 = 7.65** (about 58 effective markets
  per year). The pooled targets are **per-row IR 0.0392 (pooled 0.30) and 0.0196 (pooled
  0.15)**. Check, reported: the mean direct IR_pool of the simulated portfolio at those levels.
- **Draws:** 2,000 per level and noise model, the same seeds as amendment 1 plus 1,000
  (central 132001 + level x 100, i.i.d. 132002 + level x 100), same rows, dose, statistic and
  noise models. The null run of amendment 1 gives the size (share over the bar, SD of t).
- **Guard (fixed now): the share of central draws at pooled IR 0.30 with b > 0 and DK t >=
  3.211.** Unless it is **>= 0.70**, the lane stops at step 1 under the lead's scale call and
  there is no TW1 gate. W131 is then not used by this lane.

## Amendment 3 (2026-12-09, CoS confirmation; written and pushed before any draw at the new scale)

The CoS confirmed the scale ruling: guards use the pooled per-period portfolio IR simulated on the
card's design (amendment 2 stands as written), and **every card reports its design's own simulated
null critical value**. Added to the same run, fixed now: **20,000 central null draws (seed
133001)**. The run reports the SD of t, the share at t >= 3.211, and the 0.95, 0.99 and
1 - 0.10 / 151 quantiles of t (the last is the design's own critical value). It also shows power
at that simulated critical value beside the share at 3.211. The guard's number is unchanged:
amendment 2's share at 3.211. The CoS also confirmed the Tax Foundation dataset as open for our
non-commercial, no-republication use (CC BY-NC 4.0): no commercial use, raw files never
republished.
