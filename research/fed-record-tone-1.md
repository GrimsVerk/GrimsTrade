# fed-record-tone-1: word-list tone of the FOMC Record of Policy Actions, 1967-1992 (gate W120 `fed-record-tone`)

**Verdict: FAIL (kill-only gate). A Record whose directive reads more hawkish than the last one is
not followed by weaker 10-year Treasury returns: t -0.64, rank 5 of 41 shifted calendars and 8
of 41 random same-weekday days (pass needed t <= -2 and rank <= 2 in both).**

Lane `fed-record-tone-1` (DEEPER, desktop lead 2, 2026-12-08). Card
[`cards/fed-record-tone-1.md`](cards/fed-record-tone-1.md) pushed e7c6fa1a before any tone,
H/D count or number; dry run pushed 68a95e6d before the real run; the one real run 17:20 UTC.
Numbers: [`results/fed-record-tone-1.md`](results/fed-record-tone-1.md). PR #478. This branch
merged `policy-calendar-1` (PR #460, merged to `main` since): its calendar
(`results/policy-calendar-1.csv`), code (`lib/policycal1.py`) and cached text layers are the
inputs.

## In plain words

- **The question:** fed-text-1 (W110) found that the tone of FOMC statements 1994-2025 carries no
  drift for the long bond. Does the same frozen word list, applied to the Committee's older
  public documents, the Records of Policy Actions 1967-1992 (released 4 weeks to 3 months after
  each meeting), do any better in an era no one fitted it on?
- **What was done:** for each of the 269 meeting Records the code (no language model, no person
  reading the texts) rejoins words split at line ends exactly as policy-calendar-1 does, cuts out
  the first paragraph of the domestic policy directive, and counts fed-text-1's word pairs
  ("inflation rose", "growth slowed"). The dose is the change in tone against the previous
  release, dated by the Board's printed release day; the outcome is the 10-year Treasury's
  excess return over the 4 weeks after the first close at which the text could act.
- **Result:** no effect. b -0.17 % per unit of tone (-0.09 % per dose SD), t -0.64; the placebo
  calendars give t's as negative as that often (rank 5 and 8 of 41). Every shown variant has
  abs(t) below 1.3. Two eras of FOMC text (1967-1992 and 1994-2025) now say the same: the word
  list's tone change does not predict bond returns.

## Inputs

- Text layers: policy-calendar-1's cache (`<cache>/policy-calendar-1/2026-12-08/layout/`, 272
  files, 7.5 MB, manifest with sha256), from the Board's Record PDFs (federalreserve.gov, public
  domain, "please cite to the Board"). No new request, no new host.
- Release dates: `results/policy-calendar-1.csv` (printed press-release dates; 3 rule-derived).
- Returns: H.15 Selected Interest Rates release file (`fed-h15/2026-12-08`, Board of Governors,
  public domain): daily 10-year, 20-year and 1-year constant-maturity yields and the 3-month bill
  (secondary market). French daily Mkt-RF (`french/2026-11-12`) for one shown cell. No private
  source, no P8 file, no Yahoo request. Downloads 0 bytes.
- The texts were read by code only; nothing of a text was printed or committed (counts only).

## Method (as carded; deviations listed below)

- **Dictionary and counting:** `fedtext1.pairs` and `fedtext1.tone`, imported unchanged (28
  targets, 114 direction words, nearest direction word within 4 tokens in a sentence).
- **Rejoin:** `fedrecord1.rejoin_lines` applies `policycal1.rejoin`'s decision (same `vocab0`:
  system word list + fed-text-1 statement vocabulary + the word list) with punctuation kept. Check:
  for all 269 Records the joined words and the token stream equal `policycal1.rejoin`'s (also a
  test on the cache). Median line-break splits rejoined per Record: 6-14 by era.
- **Text unit:** from the colon after "the following (current economic policy / domestic policy
  / economic policy) directive" to the first paragraph break (indentation, same page), the vote
  line, the next lead-in or 600 tokens.
- **Dating:** release = printed date; rule-derived Records at the next Record's printed date (none
  ended up the latest of its release, so none enters a dose); a release's text = its latest
  Record with a unit; day 0 = the release day or the next session (6 moved); the first usable
  close is day +1; outcome days +2..+20.
- **Gate:** OLS of the 10-year par bond's excess return (W110's `polsurp1.excess_returns`, bill =
  H.15 3-month) on the dose, HC1 t; families S (forward shifts k = +21..+99, doses carried) and R
  (same-year same-weekday draws, seed 13101), both gating; kill-only.

## Extraction check (counts only, before any tone)

| Era (by meeting) | Records | With a unit | Tokens per unit min / median / max | End: paragraph / vote line / end of text / cap |
|---|---|---|---|---|
| 1967-01 .. 1975-02 | 107 | 107 | 47 / 187 / 382 | 96 / 10 / 1 / 0 |
| 1975-03 .. 1976-03 | 13 | 12 | 106 / 124 / 309 | 12 / 0 / 0 / 0 |
| 1976-04 .. 1981 | 61 | 61 | 77 / 140 / 600 | 60 / 0 / 0 / 1 |
| 1982 .. 1992 | 88 | 87 | 79 / 159 / 319 | 87 / 0 / 0 / 0 |

- Two Records have no lead-in the rule recognises (18 March 1975, 9 February 1983) and so no
  unit; their releases fall back as the card says. Three units (1982-1992) used the fallback
  lead-in; two units had no colon before the sentence end.
- **A code bug fixed before any tone (not a rule amendment):** the first check counted the
  lead-in line, which ends at the colon and holds no word of the unit, in the indentation
  baseline; since the directive is printed indented, 56 units were cut at their first sentence
  (under 60 tokens). The card's rule speaks of the unit's own lines; the fix makes the code do
  that. After it, 12 of 267 units (4.5%) end at the vote line, the text's end or the cap, under
  the card's 10% amendment trigger: the rule was not amended.

## Dry run (pushed before the real run)

269 meeting Records, 267 with a unit; 6 units with H + D = 0 (2 before 1970). 255 releases, 12
of them with several Records (26 Records: the combined January-April 1967 release, the
Decembers released with November, the rule-derived ones). **252 events, 1967-07-31 ..
1993-02-05**; sessions between events min 8, median 24; 36 pairs of consecutive windows overlap
by some sessions. Dose SD 0.570, acf1 across events -0.262 (no surrogate family needed); tone
level acf1 +0.506. Family S 170-240 events per calendar; family R 252 per draw, shortfall 0.
Rule (b) out of scope (event rows, a one-month outcome, no row after 2009); #272's regime line
not applicable (cut 2009).

## Result

- **Gate:** b -0.166 % per unit of tone (-0.094 % per dose SD), **HC1 t -0.64**, n 252
  (predicted b < 0).
- **Family S** (40 forward-shifted calendars): **rank 5 of 41**; null SD 1.11, median +0.57,
  5/95% -1.07 / +2.47. The shifts k = +53..+71 give t +1.9..+2.9 (a run of positive t's 2.5-3.5
  months after the release; not studied).
- **Family R** (40 same-weekday draws): **rank 8 of 41**; null SD 0.86, median +0.35, 5/95%
  -1.35 / +1.33.
- **FAIL** on t alone (t > -2) and on both ranks.

## Shown cells (not gating)

| # | Cell | b | t | n |
|---|---|---:|---:|---:|
| 1 | dose: tone level | +0.211 | +0.85 | 252 |
| 2 | 20-year par bond (windows with data, to 1986) | -0.523 | -1.28 | 202 |
| 3 | 1-year par bond | +0.000 | +0.00 | 252 |
| 4 | US market (French Mkt-RF), no sign predicted | -0.437 | -0.95 | 252 |
| 5 | release pricing: 10-year, days 0..+1 | -0.050 | -0.47 | 252 |
| 6 | releases before 24 May 1976 (old text) | +0.109 | +0.36 | 104 |
| 6 | releases from 24 May 1976 | -0.317 | -0.88 | 148 |
| 7 | window +2..+10 | -0.193 | -1.18 | 252 |
| 8 | Newey-West t, 1 event lag | -0.166 | -0.63 | 252 |
| 9 | control: 10-year return days -19..0 | -0.099 | -0.38 | 252 |
| 10 | control: 10-year return meeting to day 0 | -0.173 | -0.67 | 252 |
| 11 | text unit: the whole Record | +0.069 | +0.15 | 252 |
| 12 | one-Record releases only | -0.206 | -0.78 | 241 |

Cell 13 (backward shifts k = -3..-41, dose carried; a description, not a null, per the
protocol's 2026-12-08 lesson note): median t -1.14, range -2.20 .. +0.87, most negative at k =
-13..-19. The same sign as W110's much stronger backward pattern (-2.6 .. -5.1): a more hawkish
Record tends to follow weeks of falling bond prices, weakly here. The dose correlates -0.13 with
the bond's return over days -19..0 and +0.57 with the whole-Record tone change.

## What it means

- The word list carries no drift in this era either. No cell comes near the bar; the closest
  (20-year to 1986, t -1.28; window +2..+10, t -1.18) are the expected scatter of 13 cells.
- The old-text era (releases before May 1976, text 45-90 days old) has the wrong sign; the
  1976-1992 era the right sign at t -0.88. Neither is a lead.
- Effective N: 252 events, dose acf1 -0.26, windows overlapping a little (Newey-West t -0.63 vs
  HC1 -0.64): close to 250 for the slope.

## Deviations from the card and from W110

1. **Forced (stated on the card):** 10-year par bond instead of W110's 20-year (H.15 has no daily
   20-year 1987-1993; the Treasury par curve starts in 1990); the bill is H.15's 3-month
   secondary-market rate (discount basis) instead of the par curve's 3-month.
2. **Real-run start:** the first start of the real run (twice, the second to read the error)
   stopped before printing anything, at the French file path (the shared loader reads another
   config file); fixed in 9f860070 to pass the cache root from `local.toml`, then run once. No
   number was seen before the fix.
3. The extraction-code fix above (before any tone).

## Tests

`tests/test_fedrecord1.py` (12 tests, offline; one reads the cache and checks the rejoin on all
269 Records, skipped without it): the rejoin matches `policycal1.rejoin` and keeps punctuation;
the unit rule (paragraph break, vote line, next lead-in, the last lead-in for the combined 1967
text, no unit without a lead-in or under 20 tokens, a foreign-currency lead-in refused); meeting
files and rule-derived dating; releases, latest Record, day-0 move; overlaps, forward shifts,
same-weekday draws; the Newey-West t at 0 lags equals HC1. `ruff`, `mypy` clean;
`tests/test_no_downloaded_data.py` passes.

## Counting (proposal; the lead decides)

- **Under W105's mechanism ("policy-news drift"), as W110:** +1 gate, no new mechanism. On `main`
  at the card (d8715076, after W112 and R106b): 142 mechanisms, 30 tested by a strategy, 114
  gates. On `main` at the last merge (after W113 under W36's mechanism, W114, W115 and W116 new,
  the lead's calls as logged in `tries.md`): 145 / 30 / 118; with this gate **145 mechanisms,
  30 tested by a strategy, none passed; 119 gates; bar 0.10 / 145 = 0.00069** (the summary lane
  recounts). Gate id: "W-new (lead assigns)". Row in `research/tries.md` (kind `note`, as
  W110's) and a pick note; one row in `research/gate-null.md`; no count section.
- **Lead's call (review, 2026-12-08):** gate id **W120** (W119 is held for another PR); counted
  under W105's mechanism (policy-news drift), as W110 is counted in `gate-null.md` (+1 gate, no
  new mechanism). The card's "W-new" label is replaced by W120 in this branch's unmerged files
  (the card keeps its pushed text plus a mapping note). On `main` at the review merge (after W117
  under W114's mechanism and W118 under W83's, +1 gate each): 145 / 30 / 120; with W120 **145
  mechanisms, 30 tested by a strategy, none passed; 121 gates; bar 0.10 / 145 = 0.00069** (the
  summary lane recounts). Only the W120 gate row goes into `gate-null.md`; no count section.

## Follow-ups

- None proposed. The class stays closed (fed-text-1's lead call): no other word lists, text
  units, windows or maturities on FOMC texts. Do not redo.
- If a pre-1994 central-bank text test is ever wanted, a different bank's dated record with its
  own long bond would be the only new information (card first); value low after two nulls.
