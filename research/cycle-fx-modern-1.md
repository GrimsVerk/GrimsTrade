# cycle-fx-modern-1: the as-known monthly route for the business-cycle currency premium has power 0.08 at IR 0.30 (measured N_eff 42); `cycle-fx-xc` stays parked

Lane `cycle-fx-modern-1`, 2026-12-09 UTC. Step 1 only (WIDER, new data route). Card
`research/cards/cycle-fx-modern-1.md`, pushed (9b8463c3) before any statistic. Code
`research/lib/cyclefxmodern1.py`, tests `tests/test_cyclefxmodern1.py` (8, synthetic), output
`research/results/cycle-fx-modern-1.md`. **No outcome was read**: no exchange-rate return, no
interest differential, no dose-outcome number. No gate, no count change (150 mechanisms / 30
tested / 132 gates / 10 kill-only passes, recounted on main 24681687).

## 1. Result in plain words

- The lead reopens `cycle-fx-xc` only with a design whose power at IR 0.30 is at least 0.70 on a
  measured N_eff. The monthly as-known design on the Dallas Fed's real-time OECD industrial
  production (MEI issues 1962-1998) **reaches 0.079** (planning N_eff 42). **It stays parked on
  this route.** The decision rule was fixed on the card before the numbers.
- Why so low, though the panel has 4,379 currency-months: (1) the relative gap moves together
  across currencies (mean pairwise correlation 0.57, so about 1.7 effective currencies; part of
  it is the common US gap subtracted from every currency); (2) the dose is very persistent
  (monthly lag-1 autocorrelation 0.978: a gap from a trailing 10-year trend moves slowly, and
  the issues come quarterly), so the persistence cap alone is about 50.
- **Even full credit does not rescue it.** Removing month effects (not credited by the rule)
  makes the currencies nearly independent, but the persistence cap then binds at 67: power 0.17
  at IR 0.30. Any design on these 25 years tops out near N_eff 50-70 (wording corrected,
  section 6).
- The part the paper did not see (decision months 1974-1982) has N_eff 15 (power 0.016).
- What would change the answer: more months, not more currencies. The OECD revisions database
  (monthly MEI vintages from 1999) would add 1999-2026 as known, the years after the paper's
  sample included; the CoS ruled OECD downloads hand-only, so it is a CoS item (section 5). Even
  then, a rough scaling (N_eff about proportional to years at this persistence) gives about
  90-100 for 1974-2026 (after 1999 the euro members are one currency, so M_eff does not grow),
  i.e. power near 0.27-0.33 at IR 0.30: a long shot. My reading: park the mechanism, do not spend a hand download on it unless the lead wants
  the annual JST leg's doubt (exchange-rate averaging) settled for its own sake.

## 2. Sources

- **Dose**: Real-Time Historical Database for the OECD, Federal Reserve Bank of Dallas
  (Fernandez, Koenig and Nikolsko-Rzhevskyy 2011, Dallas Fed working paper 96); underlying data
  OECD Main Economic Indicators. On disk from inputs-wide-1 (2026-12-08), sha256 checked against
  its manifest at every read. **No request to www.dallasfed.org** in this lane (robots copy of
  2026-12-08: `User-agent: *`, Disallow `/api/`, `/Search`, `/forms/` only, no AI agent named;
  CoS ruling 2026-12-08 11:42 UTC: open, cite the Dallas Fed and OECD MEI). Vintages are named by
  the MEI issue's release month (the documentation quotes this), so the dose is dated by release.
- **Coverage only**: BIS US-dollar exchange rates (`WS_XRU`, data-wide-4's copy of 2026-12-08)
  and BIS central-bank policy rates (`WS_CBPOL`, bis-vintage snapshot of 2026-12-09); read for the
  presence of a value per area and month, never the value. BIS terms as quoted in
  `research/bis-vintage-1.md` (open; cite the BIS). No new request to any BIS host in this lane.
- **`WS_XRU` added to `research/lib/bisvintage.py`'s `FLOWS`** (brief; bis-vintage-1's WIDER
  follow-up). The 2026-12-09 snapshot was already complete, so the tool makes no request today;
  the first snapshot holding `WS_XRU` is the next run's (by the cadence note in
  `research/bis-vintage-1.md` section 9, near 2027-01-12; the card said "2026-12-10 or later"),
  after the tool's own robots and terms checks. A gate lane reads the monthly end-of-period series
  (`FREQ` M, `COLLECTION` E) from that snapshot. The existing snapshot re-verifies (`verify`: ok);
  the reader test now uses `WS_GLI` as the flow a snapshot does not hold.

Citations: Federal Reserve Bank of Dallas, Real-Time Historical Database for the OECD (OECD Main
Economic Indicators); Bank for International Settlements, BIS Data Portal (US-dollar exchange
rates, central-bank policy rates). No endorsement by or affiliation with either implied.

## 3. The dose (as on the card)

Per country and MEI issue v: a log IP chain from issue v's own quarters, extended back with
one-quarter growth from the newest issue on or before v that holds both quarters; a four-quarter
average (seasonal guard); the gap = that average minus its trailing 40-quarter least-squares
line, at the issue's newest quarter. Issue v counts from month v + 1, and only while at most 6
months old. x_i(m) = gap_i - gap_US. Decision months 1974-01 .. 1998-11.

## 4. Dose-only statistics (`research/results/cycle-fx-modern-1.md`)

Bar z = 3.209 (0.10 / 150). Power = Phi(IR sqrt(N_eff) / 1.08 - z). N_eff = dose years x M_eff,
capped by sum_i T_i (1 - rho_i) / (1 + rho_i) (turnover-xc-1's rule).

| Rows | Currencies | Rows | c | M_eff | rho (pooled) | years x M_eff | cap | N_eff | Power IR 0.15 / 0.30 / 0.50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| all dose rows | 17 | 4,786 | 0.566 | 1.69 | 0.978 | 42 | 55 | 42 | 0.011 / 0.080 / 0.419 |
| **primary rows** (planning) | 16 | 4,379 | 0.568 | 1.68 | 0.978 | 42 | 50 | **42** | 0.010 / **0.079** / 0.416 |
| primary, unseen 1974-1982 | 15 | 1,454 | 0.581 | 1.64 | 0.961 | 15 | 40 | 15 | 0.004 / 0.016 / 0.077 |
| quarterly sampling, primary | 16 | 1,453 | 0.569 | 1.68 | 0.936 (lag 1 quarter) | 14 | 50 | 14 | 0.004 / 0.015 / 0.069 |
| month effects removed, primary (not credited) | 16 | 4,379 | -0.055 | 88.8 | 0.972 | 2,212 | 67 | 67 | 0.019 / 0.174 / 0.717 |

(The monthly rule counts dose years, so the quarterly sampling gives the same years x M_eff on a
third of the rows, hence its 14; shown as a sensitivity only.)

Coverage (primary rows): 16 currencies. Austria, Belgium, Canada, France, Germany, Italy, Japan,
Portugal, Sweden, United Kingdom 1974-01 .. 1998-11 (about 299 months each); Greece from
1976-06, Spain 1975-12, Switzerland 1974-09, Netherlands 1974-12; Norway 1986-03 on (BIS policy
rate starts then); Australia 1981-12 .. 1991-05 only (its issue gaps break the chain about 1988,
so later issues lack 43 chained quarters). Out: Ireland (dose 261 months, no BIS policy rate
in the file), Finland (issues 1970 then a 20-year gap), New Zealand, Mexico and Turkey (issues
from 1994-1995, too short for a 10-year trend). Per-currency monthly rho 0.94-0.99.

Not run: rule (b) power via `gatepower2.py` (the outcome is one month, out of (b)'s scope; and
`gatepower2` replays recorded gate designs, which this design does not have). The card says so.

## 5. Follow-ups and items

- **Lead's call**: keep `cycle-fx-xc` parked (my reading; the card's rule says so). Reopening
  needs a longer as-known sample, not a different sort or panel form.
- **CoS hand item (only if the lead wants it)**: OECD MEI Original Release Data and Revisions
  Database, industrial production, monthly vintages from 1999, for the countries above (OECD:
  open with attribution, hand download only). It splices onto this database (the authors'
  advice) and adds the unseen 2017-2026.
- WIDER (cheap, no download): the annual JST leg's exchange-rate averaging doubt (`wide-37.md`)
  can be checked against BIS month-end rates (now in `FLOWS`) by coverage and a level
  comparison without reading any return; only worth it if the lead keeps the JST leg alive.
- The bis-vintage tool now fetches `WS_XRU` (about 10 MB) with every snapshot.

## 6. Notes

- **2026-12-09 (review-nits-1): wording.** Section 1's "Any design on these 25 years tops out
  near N_eff 50-70" says more than was shown: read "this dose on these 25 years tops out near
  N_eff 50-70". Only this dose's designs (all rows, primary rows, quarterly, month effects
  removed) were measured; another signal on the same years has its own persistence and
  correlation. No number changes.
- **2026-12-09 (review-nits-1): sha256 of the two BIS files.** `cyclefxmodern1.py` read the BIS
  exchange-rate and policy-rate files for presence without a hash check. It now checks them
  before reading (`check_bis`): `WS_XRU` against data-wide-4's `manifest.jsonl`, `WS_CBPOL`
  against the bis-vintage snapshot's `complete.json`; test in `tests/test_cyclefxmodern1.py`.
  Re-run under `research/lib/p8audit.py` (exit 0, nothing refused): both hashes match and
  `research/results/cycle-fx-modern-1.md` is byte-identical.
