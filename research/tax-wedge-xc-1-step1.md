# tax-wedge-xc-1 step 1: the corporate-rate dose is open (Tax Foundation, CC BY-NC 4.0, non-commercial use) and broad (90 JKP markets), but at the pooled per-year portfolio scale the gate's actual statistic has power 0.11 at IR 0.30 (simulated): the lane stops at step 1, no TW1 gate

Lane `tax-wedge-xc-1`, 2026-12-09 (UTC), branch `tax-wedge-xc-1` from `main` 24681687. Idea:
`research/ideas-hunt-7.md` rank 3 (`tax-wedge-xc`), on the **alternative source for corporate
rates** instead of the OECD hand download. **Step 1 only. No outcome number: no return value was
parsed or read.** From the JKP country file only `location`, `date`, `freq`, `n_stocks` and
whether `ret` is present were read. Card `research/cards/tax-wedge-xc-1.md` pushed first
(8601fc1e). Counts unchanged: 150 mechanisms, 30 tested by a strategy, 132 gates, ten kill-only
passes (`ledgerconsistency1.py` on main 24681687).

Code `research/lib/taxwedgexc1_step1.py` (tests `tests/test_taxwedgexc1_step1.py`); numbers
`research/results/tax-wedge-xc-1-step1.md`. Data: about 0.45 MB under
`<cache>/tax-wedge-xc-1/2026-12-09/` (eight `rates_final.csv` editions with commit sha and
sha256 in `manifest.jsonl`; robots, terms and readme copies in `MANIFEST-extra.jsonl`). Nothing
downloaded is committed or deleted.

## In plain words

- **Source: open, named.** The Tax Foundation's "Corporate Tax Rates around the World" dataset
  (statutory top corporate income tax rates, about 225 jurisdictions, 1980 to the edition year).
  Its copyright notice: "Work by the Tax Foundation, unless otherwise noted, is licensed under a
  Creative Commons Attribution NonCommercial 4.0 International License." The repository has no
  licence file and its README says the dataset "is made available as a resource for research";
  the site-wide notice governs. Same footing as JKP (CC BY-NC 4.0, ruled open). The CoS may
  overrule; quotes and dates are in the card.
- **Access was polite and allowed.** `taxfoundation.org` robots names Anthropic and Claude agents
  with a 5-second crawl delay and no Disallow (two pages read, four guessed terms addresses gave 404; 6-second gaps). `github.com`
  robots names Claude agents and disallows some paths (raw, tree, archives, commits); **no
  github.com page was fetched**: every file came through the GitHub REST API, which GitHub's
  Acceptable Use Policies separate from scraping and allow for research whose publications are
  open access (ours are). About 50 small API requests (listings, commit and branch metadata,
  eight data files, readme and policy texts).
- **As-known dating is good from 2019 on.** One branch per annual edition (2019-2026) gives the
  rate of year t as first published in December of t. Only 8 of 1,801 data years 2019+ were first
  printed a year late. Earlier years come from the 2019 compilation (law in force, not a first
  print); first-edition values differ from today's in **107 of 7,431 cases (84 by more than 1
  percentage point)**, so revisions are rare but not nil.
- **Breadth is the opposite of the level-dose problem ideas-hunt-7 warned about.** Rate changes
  are country-specific (mean pairwise correlation of the year-demeaned dose 0.01-0.04), so
  effective markets stay high. On the card's dose (rate minus its rate three years earlier):
  - whole panel: 90 markets, 2,337 rows, return years 1984-2024, **N_eff 640** (the acf cap
    binds: acf 0.57), power **0.62 / 1.00 at IR 0.15 / 0.30**;
  - **untouched leg** (return years 1984-2002 and 2019-2024, outside Wang and Macy's 2002-2017
    sample): 1,110 rows, **N_eff 378**, power **0.31 / 0.99**;
  - stricter event-count reading (each rate change one observation; 55% of rows are zero
    changes): untouched leg 274 one-year changes, power **0.18 / 0.92**.
- **By the card's fixed rule the untouched leg alone is TW1's gate** (it reaches 0.70 at IR 0.30
  by itself); the touched years 2003-2018 are shown only.
- **Re-test guard if the lead counts it under W124** (slow diffusion; Wang and Macy's reading):
  0.986 (event check 0.917) against the floor 0.70 and twice W124's best 0.125: **passes**.
- **The caveat that matters more than power: the mechanism is weak in theory.** ideas-hunt-7's
  wedge (Sialm 2009) is a tax on investors' equity income. A corporate rate is not that: JKP
  returns are already after corporate tax, and in the textbook view a corporate rate change moves
  the price once when enacted and leaves the later required return alone. The card therefore
  tests a second-order risk wedge (asymmetric loss offset; the debt tax shield raising leverage),
  b > 0. The only cross-country evidence on this dose (Wang and Macy 2021, search snippet) has
  the opposite sign (cuts followed by higher returns). Prior P(kill-only pass) about 4%. **The
  gate can detect a modest effect, but there is little reason to expect one.**

## Step 1b (lead's call after step 1; card amendment 1, pushed before any draw)

The lead counted TW1 **new for now** (the CoS may overrule; the guard passes either way) and
reserved gate id **W131**, with no go yet. The reason: the analytic power above treats rows as
independent, while TW1's DK t rests on 25 return-year sums. Step 1b simulates TW1's exact
statistic on synthetic outcomes. It uses the untouched leg's real rows and real dose, the
two-way projection, DK t with 2 lags, and 2,000 seeded draws per cell in one process. **Still
no return value was read.**

- **Simulated power (central noise), P(b > 0 and DK t >= 3.211): 0.918 at IR 0.15, 0.9995 at
  IR 0.30.** With i.i.d. noise (shown only): 0.929 and 1.000.
- **Guard met at the per-row scale: 0.9995 >= 0.70.** (Superseded: at the pooled scale the guard
  fails and the lane stops; next section.) The analytic figures above are superseded for the guard.
- **Size under the null:** 1.1% of draws reach t >= 3.211, against a nominal 0.066%. 12.6% reach
  |t| >= 1.96, against 5%. The DK t on 25 year sums is liberal; the calendar-rank and #284
  conditions are what hold the gate's size.
- **Read with care:** the planted IR is per row. IR 0.30 means a mean t / sqrt(25) of 2.3 per
  year, and IR 0.15 means 1.2, both very large for country returns. High simulated power says the
  statistic is not the bottleneck. **The caveat and prior below stand as written.** The mechanism
  is weak in theory, the only cross-country evidence points the other way, and the prior is about 4%.

## Step 1b at the pooled scale (lead's scale call, confirmed by the CoS): **the lane stops at step 1; no TW1 gate**

power-calib-1 (#575) found that the house guard had been computed at IR per row, while the anchors
0.15 / 0.30 are pooled per-year portfolio IRs. The CoS confirmed the lead's call: guards cite the
pooled per-period portfolio IR simulated on the card's design, and each card reports its design's
own simulated null critical value. Card amendments 2 and 3 were pushed before these draws.

- **Per-row scale (as carded in amendment 1):** 0.918 / 0.9995 at IR 0.15 / 0.30 (above). It is
  kept as run. It is no longer the guard's scale.
- **Pooled scale (the guard):** per-row IR = pooled IR / 7.65, fixed in advance from step 1b's
  mean t / sqrt(25). **P(b > 0, DK t >= 3.211) = 0.043 at pooled IR 0.15 and 0.109 at pooled IR
  0.30** (central noise; i.i.d. 0.035 / 0.101). **Guard not met (0.109 < 0.70).**
- **Conversion check:** the simulated portfolio's direct per-year IR is lower than t / sqrt(years).
  The years have unequal sizes: 1984-1987 have 1-2 rows. So k = 7.65 plants a direct IR of
  0.25 rather than 0.30. A post hoc cell with k = 3.83 overshoots to 0.48 and gives 0.42. At a
  direct 0.30, interpolated power is about 0.18. **No reading reaches 0.70.**
- **The design's null:** SD of t 1.30. 0.97% of null draws reach t >= 3.211 (nominal 0.066%).
  **The simulated critical value at 1 - 0.10 / 151 is 4.81.** At that value, power at pooled 0.30
  is 0.01-0.11.
- **Verdict:** under the lead's scale call, **tax-wedge-xc-1 stops at step 1. There is no TW1
  gate, and W131 is not used by this lane.** Counts are unchanged. The step 1b per-row result
  above ("guard met; TW1 gets the go after review") is superseded by this section.
- The caveat and the prior of about 4% stand as written. Even with the power, the theory was weak.
- **Source terms (CoS confirmed):** the Tax Foundation dataset is open for our **non-commercial,
  no-republication** use under CC BY-NC 4.0. No commercial use, and raw files are never committed
  or republished.

## For the lead

1. **Counting:** the lead's call was new for now (W131 reserved; the CoS may overrule). Under W124
   the guard would pass too. Either way +1 gate if run.
2. (Superseded by the pooled-scale verdict: no TW1.) **Go or no go for TW1** on the untouched leg (card design fixed: country and return-year
   effects, own past two years' returns as controls, Driscoll-Kraay t, 20 earlier-dose calendars,
   #284 shared-phase null, seed 2311). Given the weak theory, a no-go and parking it is a
   reasonable call too; the dose is cheap to keep (cached, open).
3. **WIDER (not done):** the OECD dividend-income rate (Sialm's actual wedge) stays a CoS hand
   download; with it the combined tax on distributed profits could be tested the way ideas-hunt-7
   proposed. The Tax Foundation's International Tax Competitiveness Index repository (same
   publisher) may hold dividend tax rates by country; not checked (licence footing would be the
   same notice).

## For the CoS

- (Confirmed by the CoS 2026-12-09: open for non-commercial, no-republication use.) Confirm the open reading of the Tax Foundation dataset (CC BY-NC 4.0 by the site-wide
  copyright notice; no licence file in the repository; the rates are compiled from accounting-firm
  guides, OECD and government sources). No browser item: nothing was refused or blocked.
