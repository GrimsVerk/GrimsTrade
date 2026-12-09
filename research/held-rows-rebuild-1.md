# held-rows-rebuild-1: three held gate-power rows rebuilt on open doses as new labelled rows (W90-rb 50.8% at r 1%, W83-rb 41.0%, W82-rb 21.8%), outside every aggregate; the other 11 held rows have no open copy on disk, each with its route

**Verdict, plainly:**
- **Rebuilt rows (new, labelled, not cures).** W82, W83 and W90 now each have a rebuilt power
  row on an open Philadelphia Fed Real-Time Data Set dose, computed with gate-power-2's method
  unchanged. They stay **outside every aggregate**; the recorded rows stay held as #550 / #554
  left them. Rule (b) / (a) power at a planted partial R^2 of 1%:
  - **W90-rb 50.8%** (held W90 as recorded 50.0%): the same rows (608), the same reading
    ("realistic"); the open CPI vintages change W90's power by less than a point.
  - **W83-rb 41.0%** (held W83 53.3%): fewer rows (753 from 1962-10, against 1,020 from 1940-07,
    because the open vintages start in 1962-11), so "moderate" instead of "realistic".
  - **W82-rb 21.8%**, rule (a) as the held row (held W82 24.9%); its known-family secondary
    (40 shifts, rule (b)) 14.0%. "Large only" either way.
- **No aggregate, verdict or count changes.** #550 / #554's figures stand (65 gate-power-2 rows,
  median 46.3% at r 1%; 84 kept rows 41.5%). The rebuilt t's (W82-rb +0.515, W83-rb -1.367,
  W90-rb -0.580) only identify the fits; W82, W83 and W90 failed and stay failed.
- **Open routes for the other 11 held rows: none on disk.** BEA rows (W48, W96, W97, W102) wait
  for fetch-list item 3 (CoS browser agent, tier 2); publisher A rows (W63, W66, W78, W73, R73)
  for owner hand downloads (W73 / R73 also have a possible open route at the Dallas Fed, not
  fetched, coverage unknown); R99 for the owner's hand export from publisher B; W51 for a fetch
  lane on the Board's G.19 release archive after its robots.txt is re-read (section 3).

Meta lane `held-rows-rebuild-1`, 2026-12-09 (UTC). Brief: the lead's ruling 1 of
gate-power-cure-1 (#554, section 5): W82 and W90 stay held; rebuilt rows are a later, separate
lane, outside the aggregates. Card [`cards/held-rows-rebuild-1.md`](cards/held-rows-rebuild-1.md),
pushed before any rebuilt t or power number (cb0cf206). Descriptive and post hoc: no new gate, no
re-score, **no count change**. Code: `research/lib/heldrebuild1.py` (designs, draws, report),
`research/lib/heldrebuild1_fetch.py` (one fetch); tests `tests/test_heldrebuild1.py`. Results:
[`results/held-rows-rebuild-1.md`](results/held-rows-rebuild-1.md) and `.json`.

**P8 rule.** Every step (designs, eight draw runs, report) ran under the open audit
(`research/lib/p8audit.py`) with `GRIMSTRADE_P8_REPRODUCE` unset: exit 0 each time, no P8-origin
path opened or listed. Nothing under `gate-power-2/` was read. The held rows' figures are quoted
from `results/gate-power.json` as recorded; comparisons with the recorded doses are quoted from
gate-power-cure-1 and dose-rebuild-1, not recomputed.

**Download.** One file: the RTDS total industrial production index, monthly vintages
(`iptMvMd.xlsx`, 2,875,448 bytes, 769 vintages 1962-11 .. 2026-11) into
`<cache>/held-rows-rebuild-1/phil/2026-12-09/` (manifest line with sha256). Same host and path as
the RTDS files fetched before; robots.txt (copy of 2026-12-08) disallows only `/api/`, error and
search pages; source ruled open (2026-12-08); terms as quoted by money-growth-1 ("may be used for
informational, educational, and research purposes only"), no clause on scripts. Generic
User-Agent. Never committed. Cite: Federal Reserve Bank of Philadelphia, Real-Time Data Set for
Macroeconomists.

## 1. The rebuilt rows (card: designs)

| Row | Open dose | Rows (first .. last) | Open t (identifies the fit) | Held row as recorded |
|---|---|---|---:|---|
| W82-rb | RTDS unemployment rate, quarterly vintages (gate-power-cure-1's loader); wide-51's `gap12` as-known dose | 105 (1966-07 .. 2023-02) | +0.515 | t +0.425 on 176 rows |
| W83-rb | RTDS industrial production, monthly vintages dated the 15th of their month; wide-51's `growth12` as-known dose | 753 (1962-10 .. 2025-06) | -1.367 | t -1.543 on 1,020 rows |
| W90-rb | H.15 10-year (Board copy) minus CPI y/y from the RTDS CPI vintages, as dose-rebuild-1 built it | 608 (1975-01 .. 2025-08) | -0.580 | t -0.606 on 608 rows |

The W82-rb and W90-rb t's equal the open-copy t's already recorded by gate-power-cure-1 (+0.5146
on 105 rows) and dose-rebuild-1 (-0.58), so the designs are the ones those lanes ran. W83-rb's
rows start at the first as-known month of the open vintages; months before enter only as
placebo-shift doses (wide-51's rule).

## 2. Power (gate-power-2's method, card steps 1-6)

Capture of the gate's own fit at k = 0 and its 40 shifts, `gatepower2.build` unchanged (adapter
t equal to the captured t within 1e-12 or better), `panelpower1` draws: 1,000 per r, seed
[4417, crc32(label)], rule (b) (or (a) with fewer than 20 shifts) and rule (d).

| Row | N | N_eff | K/need | size r 0 | 0.5% | 1% | 2% | 4% | rule (d) r 0 / 1% / 4% | t >= 3.19 at 1% / 4% | IR at 1% | r50 | r80 | class |
|---|---:|---:|---|---:|---:|---:|---:|---:|---|---|---:|---|---|---|
| **W82-rb** | 105 | 27 | none | 5.9 | 15.9 | 21.8 | 33.9 | 50.1 (a) | 2.2 / 12.1 / 36.3 | 4.3 / 17.6 | 0.13 | 3.99% | > 4% | large only |
| W82 held, as recorded | 176 | 32 | none | 9.5 | 19.5 | 24.9 | 33.6 | 50.1 (a) | 4.1 / 11.7 / 29.6 | 7.8 / 22.0 | 0.13 | 3.99% | > 4% | large only |
| **W82-rb-kf** (secondary) | 105 | 27 | 40/2 | 4.0 | 9.6 | 14.0 | 22.4 | 37.5 | 1.8 / 6.8 / 25.4 | 5.6 / 22.5 | 0.14 | > 4% | > 4% | large only |
| **W83-rb** | 753 | 60 | 40/2 | 4.7 | 26.4 | 41.0 | 66.5 | 91.7 | 2.6 / 31.0 / 86.7 | 16.2 / 72.3 | 0.24 | 1.35% | 3.07% | moderate |
| W83 held, as recorded | 1,020 | 83 | 40/2 | 3.6 | 30.5 | 53.3 | 83.1 | 98.1 | 2.7 / 47.3 / 97.6 | 17.3 / 88.8 | 0.25 | 0.93% | 1.90% | realistic |
| **W90-rb** | 608 | 7 | 40/2 | 2.7 | 33.0 | 50.8 | 74.8 | 94.2 | 1.2 / 37.2 / 89.3 | 26.3 / 88.4 | 0.33 | 0.98% | 2.54% | realistic |
| W90 held, as recorded | 608 | 7 | 40/2 | 3.2 | 31.3 | 50.0 | 75.8 | 94.1 | 1.4 / 38.2 / 89.3 | 24.9 / 88.3 | 0.33 | 1.00% | 2.46% | realistic |

Reading (post hoc, as gate-power-2):
- **W90**: the open dose leaves the power reading unchanged within draw noise (50.8% against
  50.0% at r 1%). Had W90 been cured, the aggregates would barely move; it is not cured (its t
  differs, -0.58 against -0.61), so they do not move at all.
- **W83**: the open vintages start 22 years later than the held row's rows, so the rebuilt row
  has 26% fewer rows and N_eff 60 instead of 83: power at r 1% 41.0% instead of 53.3%. The held
  figure rests on P8 vintages before 1962 that no open source here matches.
- **W82**: under gate-power-2's shift recovery the rebuilt row, like the held one, recovers no
  shift (its trend-negative rows sit in sparse spells, so the value matching finds too few
  overlaps), so rule (a) is the main figure (21.8% against 24.9%). The card's secondary gives the
  gate's own 40 shifts directly (all 40 adapter t's equal the gate's placebo t's within 2e-13):
  with the shifted-rank condition the power at r 1% is 14.0%. Rule (a) is an upper bound; on the
  rebuilt design the rank condition cuts it by about a third (21.8% to 14.0%).
- Size at r 0: W82-rb 5.9% (held 9.5%), the others under 5%.

## 3. Open routes for all 14 held rows

"Fetch" means a lane may fetch by script under the repo's rules (robots AND terms read, host
cleared). Fetch-list items are those of `next-steps.md`, "Fetch list for the CoS browser agent".

| Held row | Input read through P8 | Open copy | On disk? | Route under the rules | Status here |
|---|---|---|---|---|---|
| W82 | US unemployment rate vintages | RTDS `rucQvMd.xlsx` (quarterly vintages) | yes | done | **rebuilt: W82-rb** (not a cure: quarterly vintages cannot give release-day doses; RTDS serves no monthly-vintage file for this variable) |
| W83 | US industrial production vintages | RTDS `iptMvMd.xlsx` (monthly vintages from 1962-11) | yes (fetched here) | fetch (Philadelphia Fed, cleared) | **rebuilt: W83-rb** (not a cure: rows before 1962-10 have no open vintage) |
| W90 | CPI vintages | RTDS `pcpiMvMd.xlsx` | yes | done | **rebuilt: W90-rb** (not a cure: t -0.58 against -0.61) |
| W48 | BEA real manufacturing and trade inventories | BEA interactive tables (`apps.bea.gov/iTable/`, Download CSV) | no | **CoS browser item**: fetch-list item 3 (tier 2, named files; robots allows `/iTable/` only, API needs a key) | listed |
| W96 | BEA wages and PCE (labour share) | as W48 | no | CoS browser item 3 | listed |
| W97 | BEA housing and total PCE, annual | as W48 | no | CoS browser item 3 | listed |
| W102 | BEA government investment and government net capital stock | as W48 (NIPA government investment; Fixed Assets government net stock: check that item 3 names the table) | no | CoS browser item 3 | listed |
| W51 | Board G.19 revolving consumer credit, as known at each month end 1996-12 .. 2025-10 | the Board's G.19 release archive (one page per release, public domain) | no (only today's G.19 package) | **fetch lane, after a robots check**: the saved robots.txt copy for the Board's site (inputs-wide-1) is a 404 page, not the file; re-read it first. About 350 release pages: not a small named list | listed |
| W73, R73 | unemployment rates of 21 markets, publisher A vintages from 2013-06 | publisher A's revisions database (fetch-list item 5) | no | **owner by hand** (item 5; Data Explorer shows a human check) | listed |
| W73, R73 (second route) | same | Dallas Fed real-time database for the OECD, one `<country>unemp.xls` per market (ruled open 2026-12-08; robots.txt disallows only `/api/`, search and forms) | no (inputs-wide-1 fetched only the industrial production and money files) | fetch (small named list, about 21 files); **coverage unknown**: the documenting working paper is from 2011, so the files may end before the 2013-06 vintages W73 needs | listed (follow-up) |
| W63, W66, W78 | publisher A ten-year yields | publisher A's financial-market dataflow (bond-resource-1's hand-download item, private notes) | no | **owner by hand** | listed |
| R99 | publisher B Canada Treasury bill rate | publisher B's IFS export (fetch-list item 2) | no | **owner by hand** (terms forbid automated bulk download) | listed |

Any copy that lands later gives at best a rebuilt row unless it reproduces the recorded t (the
cure bar of gate-power-cure-1, 1e-10 on the same rows): today's BEA tables and the publishers'
current exports are later vintages than the P8 copies the gates read.

## Follow-ups

- WIDER (fetch lane): the Board's G.19 release archive for W51's as-known vintages, after a real
  robots.txt copy of the Board's site is saved and read (the saved copy is a 404 page).
- WIDER (small fetch): the Dallas Fed `<country>unemp.xls` files for W73 / R73's 21 markets; first
  check their last vintage against W73's 2013-06 .. vintages; then a rebuilt W73-rb / R73-rb.
- When fetch-list item 3 (BEA) lands: rebuilt rows for W48, W96, W97, W102 with this lane's code
  (one design function each).
- For the lead: whether rebuilt rows should ever enter an aggregate (this lane kept them out, per
  ruling 1). If the lead prefers a "best available" aggregate, W90-rb changes nothing visible and
  W83-rb lowers one realistic row to moderate.

## Rows in `tries.md`

One note row (no gate, no count change).

## Note added 2026-12-09 (held-rows-rebuild-2, from #561's review)

**W90-rb's early doses are not truly as-known.** The RTDS CPI vintages start in 1998-11. For
observations before the first vintage, `macro.vintage_records` back-fills each month with the
**first vintage's value**, counted as public 45 days after the observation month (the protocol's
macro rule, "Observations older than a series' first vintage"). So W90-rb's rows from 1975-01 up
to the first vintage (about 286-287 of its 608 rows by month count, roughly half; the review said
about 300) use CPI as revised by late 1998, not as first known. This is the same rule as the
recorded W90 row and dose-rebuild-1's publisher dose, so the comparison in section 2 is like for
like; it is a limit of all three, not a difference between them. No number changes.

Note added 2026-12-09 (held-rows-rebuild-2, after the review of #576): the exact count is **286 of
608** rows (the reviewer recomputed it with the dose taken at each row's month end and the first
vintage dated 1998-11-15); it replaces "about 286-287" above.
