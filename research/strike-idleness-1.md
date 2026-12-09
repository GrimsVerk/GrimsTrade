# strike-idleness-1: US labour-dispute idleness as a priced state, gated; dead (W108 `strike-idleness`: BLS major work stoppages, days idle over the past twelve published months against their own past ten years, do not forecast the US market's next month, t +0.02)

Lane `strike-idleness-1` (WIDER, Lane queue 4, desktop lead; unparked 2026-12-07), 2026-12-08
(UTC, about 00:35-01:10). Branch `strike-idleness-1` (from `main` 1cfb647e), PR #413 into
`main`. Research only: fake money, keyless public data, no change to the gym, the daily runner or
the live strategies. Train only: no stoppage month after 2025-08 (2025-07 in the gate), no annual year after 2024, French
data read to 2025-10. Sketch: wide-20 P12 (`research/wide-20.md`; scored 4, parked on data since
2026-11-24 because BLS asks automated clients for a contact).

- **Data.** BLS work stoppages flat files from `download.bls.gov/pub/time.series/ws/` (six files,
  **167 KB**, to `<cache>/strike-idleness-1/bls-ws/2026-12-08/`, not committed;
  `research/lib/strike1_fetch.py`). Source: U.S. Bureau of Labor Statistics, retrieved
  2026-12-08 (public domain; BLS asks to be cited). BLS.gov cannot vouch for the data or analyses
  derived from these data after the data have been retrieved from BLS.gov. Cached, no download:
  French factors (`snaps.FRENCH_PIN`), P8 BLS LNS14000000 (cached 2026-11-13, one shown cell). **No Yahoo
  file and no request to any Yahoo host.**
- **Rules read first** (quoted on the card): `www.bls.gov/robots.txt` (only admin, script and
  print paths disallowed), `download.bls.gov/robots.txt` (404, no rules), the BLS policies page
  (no excessive robots, no requests several times a second, BLS may block robots without contact
  information), the copyright page (public domain, cite BLS), the API terms (not used; their
  citation sentence is carried here). Seven requests, 3 s apart, no API, no key.
- **Contact.** The User-Agent carries the project contact read only from
  `<private_dir>/contact.toml` (key `contact_email`, owner ruling 2026-12-07). The fetcher fails
  clearly when the file or key is missing (the message names the path and key, never a value),
  scrubs it from error messages, and never prints, logs or stores it (the cache manifest holds the
  URL only). `tests/test_strike1.py` runs the fetcher with a dummy address and checks that it is
  sent but appears in no printed output, log record, cached file, manifest or error.
- Card [`cards/strike-idleness-1.md`](cards/strike-idleness-1.md), pushed before any number
  (bc50fd91, 00:49:14 UTC). Before the card only file names, series ids, coverage dates and counts
  were printed.
- Code `research/lib/strike1.py` (wide-28's monthly design through `wide55.Gate` / `run_gate`, as
  W96-W102), offline tests `tests/test_strike1.py` (14, dose and contact).
- Output [`results/strike-idleness.md`](results/strike-idleness.md) (dry run
  [`results/strike-idleness-dry.md`](results/strike-idleness-dry.md), pushed 57bdd508 before the
  real run). One dry run, one real run; no code changed between them.

**Count carried in** (`gate-null.md` on `main` at launch, recounted): **137 mechanisms, 29 tested
by a strategy, none passed; 100 gates, six kill-only passes (W32, W36, W45, W53, W73, W99), five
killed by their replications, W99 pending R99; bar 0.10 / 137 = 0.00073.**

## What the sketch got wrong

wide-20 wrote "monthly days idle from 1947". The BLS series of major stoppages (1,000 workers or
more) is **annual 1947-1980 and monthly only from 1981-01** (`ws.txt`). With a ten-year
comparison window and the 103-month earlier-dose calendars, the monthly gate starts in 1990-08
(421 rows). The long annual history is shown as cell 7 (708 rows from 1966-09).

## Timing

`ws.txt`: "Updates become available about 3 weeks after the end of each month. All monthly
figures are preliminary until final monthly and annual figures are issued in February." The dose
uses months to m-1 at an entry at the end of m+1 (two full months old) and annual figures from
the row after their February release. **Limit:** BLS keeps no vintages; the database holds final
values, so up to twelve months of each window were preliminary when first readable. Not removed;
expected small (major stoppages are rarely missed for long).

## Gate W108 `strike-idleness` (frozen on the card)

- D(m) = ln(1 + I12(m)) minus the mean of ln(1 + A(Y)) over the ten latest published years;
  I12 = WSU001 days idle summed over m-12 .. m-1, A = annual WSU001 (thousands of days).
  Outcome French Mkt-RF of month m+2; controls c12, c1, rv; NW 2; predicted b > 0 (a
  labour-conflict / distribution-risk premium).
- **Dry run:** dose 1982-01 .. 2025-08 (524 months, no gaps), SD 0.98; lag-1 acf 0.975 (surrogates
  gate), end gap 1.05 (IAAFT; phase shown); corr(D, c12) -0.05, corr(D, rv) +0.04; rho_k at most
  +0.39; regime line no flag at the mid-sample cut 2008-02-01, FLAG (easy side) at the shown 2009
  cut.
- **Result: FAIL.** b +0.005 % per unit of D (+0.005 % per SD 1.05), **NW t +0.02**, n 421; rank
  of t 18/41 earlier-dose calendars (median -0.17, SD 1.02), 21/41 IAAFT surrogates (gating),
  22/41 phase (shown).
- **Shown cells:** horizon 12 months t +0.79; workers involved +0.08; no controls +0.02; newest
  month m -0.06; halves 1990-2008 -0.89 / 2008-2025 +0.55; without 2008-09 .. 2009-06 +0.11;
  annual step dose on 1966-09 .. 2025-08 (708 rows) +0.86; residual on the unemployment gap +0.58.
  None reaches 2; the long annual cell, the only one with the pre-1990 strike waves, has the
  predicted sign but t under 1.

Reading: in the US since 1990, major work stoppages carry no information about next month's
market excess return beyond its own past; the long annual series (from the 1950s strike waves)
does not rescue it. The guess on the card (t between -1 and +1.5, P(pass) 3%) held.

## Counting (lead's call)

The card proposed **W108 under W96's mechanism** (labour's claim on output as a priced risk: W96
the share paid, W108 the conflict over it); reviewer option new (labour-conflict / distribution
risk, Danthine and Donaldson 2002). **Lead's call after review (Desktop lead 2026-12-07, reversible
by the owner): W108 counted under W96's mechanism, +1 gate, no new mechanism.** Recounted on the
merged head (current `main` after #405 R99, #411 W106 / R106 and #416 bsv-bar-1 (BAB a new
mechanism, tested by a strategy), plus engineering and other lanes without gates; #410 W105 and
#412 W107 not merged yet): main has 139 mechanisms, 30 tested by a strategy, 105 gates; after
W108: **139 mechanisms, 30 tested by a strategy, none passed; 106 gates, six kill-only passes
(W32, W36, W45, W53, W73, W99), all six killed by their replications; bar 0.10 / 139 =
0.00072.** Whichever of #410, #412 merges after this PR recounts on top of it.

## Follow-ups

- None proposed for this mechanism: both available quantities (days idle, workers involved) and
  the long annual series were read, all near zero.
- WIDER (only if a lane needs a labour-conflict input): a cross-country panel (ILO strike
  statistics, annual) would be the only out-of-US test; low value after this null.
- The contact helper in `strike1_fetch.py` (`contact_email`, `get`, `scrub`) can be lifted into
  `src/grimstrade/` for the other contact hosts (SEC EDGAR, `insider-tell`) if the lead wants one
  shared helper.
