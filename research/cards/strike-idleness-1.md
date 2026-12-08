# strike-idleness-1 card: gate W108 `strike-idleness` (does US labour-dispute idleness, BLS major work stoppages as published, against its own past ten years, forecast the US market's next-month excess return?)

Lane `strike-idleness-1` (WIDER, Lane queue 4, desktop lead, unparked 2026-12-07), written
2026-12-08 (00:35-00:49 UTC; pushed bc50fd91 at 00:49:14 UTC, the first commit of branch
`strike-idleness-1`), **before any dose-outcome number was read or computed and before
any dose value was printed**. Gate id **W108** (given by the lead in the brief). Sketch: wide-20
P12 (`research/wide-20.md`, scored 4, parked on data until 2026-12-07); conventions of wide-21..24
(series dated as the market could know them) and the wide-28 / wide-59 monthly design and gate.

## What was read before this card (coverage only; dates, counts, rules, no values)

- **BLS rules.** `www.bls.gov/robots.txt` (read 2026-12-08): for every agent it disallows only
  `/scripts`, `/crs`, `/_private`, `/iisadmin`, `/srchadm`, `/advisory/members/`, `/idcf` and URLs
  containing "print". `download.bls.gov/robots.txt`: HTTP 404 (no rules). `www.bls.gov/bls/pss.htm`
  (policies): "excessive robot activity on BLS websites is prohibited"; "BLS will block robots that
  access the website in any way that BLS considers excessive or malicious", e.g. "robots that
  attempt to access or download survey information multiple times per second"; "BLS also reserves
  the right to block robots that do not contain information that can be used to contact the owner."
  `www.bls.gov/bls/linksite.htm`: "everything that we publish, both in hard copy and
  electronically, is in the public domain" (except copyrighted photographs and illustrations);
  "You are free to use our public domain material without specific permission"; "we do ask that you
  cite the Bureau of Labor Statistics as the source." `www.bls.gov/developers/termsOfService.htm`
  (API terms; no API is used here): users "should cite the date that data were accessed or
  retrieved", must state that "BLS.gov cannot vouch for the data or analyses derived from these
  data after the data have been retrieved from BLS.gov", and "may not modify or falsely represent
  content accessed through BLS.gov and still cite the source as BLS.gov". Source: U.S. Bureau of
  Labor Statistics, work stoppages flat files, retrieved 2026-12-08; BLS.gov cannot vouch for the
  data or analyses derived from these data after the data have been retrieved from BLS.gov.
- **Contact.** The fetcher `research/lib/strike1_fetch.py` sends a User-Agent with the project
  contact read only from `<private_dir>/contact.toml` (key `contact_email`; owner ruling
  2026-12-07); it fails clearly if the file or key is missing and never prints, logs or stores the
  value. No API key. Requests: one listing plus six files, 3 s apart.
- **Files** (`download.bls.gov/pub/time.series/ws/`, cached under
  `<cache>/strike-idleness-1/bls-ws/2026-12-08/`, not committed): `ws.data.1.AllData` 154,629 B,
  `ws.txt`, `ws.series`, `ws.footnote`, `ws.measure`, `ws.period`; **total 167 KB**.
- **Coverage.** Series (major stoppages, 1,000 workers or more, one full shift or longer): WSU001
  days of idleness in effect (thousands), WSU010 workers involved in stoppages beginning in the
  period (thousands), WSU100 stoppages beginning; WSU002 idleness as % of working time (archived
  after 2024-04); WSU020, WSU200 (in effect). **Monthly values from 1981-01 only** (550 months,
  1981-01 .. 2026-10; the last ten months flagged P, preliminary); **annual values 1947 .. 2025**
  (79 years) for WSU001, WSU010, WSU100. The sketch's "monthly days idle from 1947" is wrong: before
  1981 the series is annual only (`ws.txt`: "annual data from 1947 through 1981 and annual and
  monthly data thereafter"; not comparable with the terminated six-workers-or-more series).
- **Timing** (`ws.txt`): "Updates become available about 3 weeks after the end of each month. All
  monthly figures are preliminary until final monthly and annual figures are issued in February."
  The BLS home page for the program showed October 2026 (p) on 2026-12-08, November not yet.
  Annual figures: news release in February of Y+1 (2025's on 2026-02-20).
- **Cached, no download**: French factors monthly and daily (`snaps.FRENCH_PIN`, as wide-59); P8
  BLS LNS14000000 (`<P8>/api/latest/BLS LNS14000000/2026-11-13.json`, cached 2026-11-13) for one shown cell. No
  Yahoo file is used; **no request to any Yahoo host**.

## Spent directions and overlap

Grepped `ideas.md`, `gate-null.md`, `tries.md`, cards: strikes appear only as this parked P12 and
its screen notes (wide-24, wide-25, wide-46, wide-58 S4, parked-gates-1). Nearest gate: **W96
`wage-cover`** (wage disbursements over PCE: the labour-share / operating-leverage premium). W108
reads labour's bargaining power through open conflict, not the share already paid.

## Mechanism (predicted sign with the economic channel)

Waves of strikes mark a rise in labour's bargaining power and in conflict over the division of
output: a risk to the profit share (distribution risk) and to operating leverage, for which
equity holders should demand a higher premium afterwards (wide-20 P12; labour relations and
asset returns, Danthine and Donaldson, RES 2002 `[memory]`; unionised industries carry a higher
cost of equity, Chen, Kacperczyk and Ortiz-Molina, JFQA 2011 `[memory]`; firm-level strike
announcements cut the struck firm's value, Becker and Olson 1986 `[memory]`). No aggregate
time-series test of strike idleness against market returns is known to me `[memory]`.
F1 (wide-11) is waived for information-class lanes (lead 00:45 UTC); the channel is a premium,
not news: strikes are reported in the press as they happen, so the BLS tally is not a surprise,
and the claim is that a high conflict state predicts a high required return.
**Claim: the higher US work-stoppage idleness over the past twelve months as published, against
its own previous ten years, the higher the US market's excess return in the month after it is
known (b > 0).** Cyclical confound: strikes rise in tight labour markets, i.e. in booms (wide-20's
"with controls"), so the market's own past return and volatility are the common controls and an
unemployment-gap residual is a shown cell.

## Design (wide-28's monthly timing, as W96-W102)

- **Quantity.** I(t) = WSU001, days of idleness from major stoppages in effect in month t
  (thousands; the database's current values). A(Y) = WSU001's annual value for year Y.
- **Dose.** I12(m) = sum of I(t) over t = m-12 .. m-1 (the newest month m-1, two full months old at
  the row's entry at the end of m+1, against a release about three weeks after the month).
  D(m) = ln(1 + I12(m)) minus the mean of ln(1 + A(Y)) over the ten years Y = Y0-9 .. Y0, where Y0
  is the latest year whose annual figure is out by the row: the largest Y with mi(Y+1, 2) <= m
  (February of Y+1; entry at the end of March or later). Both in thousands of days a year;
  ln(1 + x) keeps zero years and windows defined. Defined from row **1982-01** (the first full
  twelve published months); contiguous to 2025-08.
- **Rows.** m from **1990-08** (the first m whose every earlier-dose calendar, D(m - 103), is
  defined) to **2025-08** (outcome month m+2 <= 2025-10, French data read to 2025-10): about 421
  rows. No dose month after 2025-07 and no annual year after 2024 enters (no preliminary 2026
  value is read).
- **Outcome.** y(m) = French Mkt-RF (%) of month m+2 (h = 1). **Controls** (wide-28's): c12 = sum
  of Mkt-RF over m-10 .. m+1; c1 = Mkt-RF of m+1; rv = ln of the summed squared daily Mkt-RF over
  m-1 .. m+1; constant. **NW t, 2 lags.**
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`, **seed 5708**) of D on its full
  monthly series 1982-01 .. 2025-08, IAAFT if |end - start| / SD > 1, else phase (the end-gap
  rule); **gating if the dry run's lag-1 acf of D >= 0.8**; the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 earlier-dose calendars (most positive =
  1); rank <= 2 of 41 surrogates when gating. Kill-only against the family bar (smallest rank p
  1/41 = 0.024 cannot reach it). Single-series gate: #284's S-null kill does not apply.
- **Dry run** (printed and pushed before the real run): rows, D's coverage, SD, acf1, end gap,
  family, rho_k for every k, corr(D, c12), corr(D, rv), the regime line (`gatenull6`, predicted
  sign +1) at the **mid-sample cut 2008-02-01** and at the #272 cut 2009-01-01 (shown), the
  smoothing screen.
- Machinery: `wide55.Gate` / `run_gate` / `dose_head` / `cell` and `wide28.build` / `fit`,
  unchanged.

## Timing and revisions (limits stated)

- Release: about three weeks after the month (`ws.txt`); the dose's newest month is two full months
  old at entry, a margin of about five weeks. Annual figures enter one to two months after their
  February release.
- **As revised, not as first published.** BLS keeps no vintages of these series; the database
  holds final values ("preliminary until final monthly and annual figures are issued in
  February"; revisions add or correct stoppages found later, handbook: "Published monthly data
  may be revised if data sources are later found"). At a row, up to twelve of the window's months
  were still preliminary when the market could have read them. The gate cannot measure this; a
  stoppage of 1,000 workers or more is rarely missed for long, so the error is expected to be
  small, but it is a look-ahead limit of the gate, not removed.
- Before 1981 there is no monthly series: the gate starts in 1990. A long annual cell is shown.

## Shown cells (not gating)

1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12.
2. Workers involved (WSU010, stoppages beginning in the period) in place of days idle, the same
   dose.
3. No controls.
4. Newest month m (one full month old at entry, the three-week release) in place of m-1.
5. Rows 1990-08 .. 2008-01 / 2008-02 .. 2025-08.
6. Without rows 2008-09 .. 2009-06.
7. Long annual step dose: D_A(m) = ln(1 + A(Y0)) minus the mean of ln(1 + A(Y)) over Y0-10 ..
   Y0-1, Y0 as above (a step series from 1958-02), on rows **1966-09 .. 2025-08** (fit only).
8. D residualised on the unemployment gap (P8 BLS LNS14000000 of m-1, today's vintage, minus its mean
   over m-120 .. m-1), the residual from one full-sample OLS of D on that gap (a look-ahead in the
   coefficient; shown only).

## Replication

None fixed (no cached work-stoppage series for another market). A pass stands as "kill-only pass,
unreplicated"; cell 7's pre-1990 rows are the only out-of-gate sample.

## Tries

The gate is one row in `research/tries.md` (kind `note`, as wide-55 to wide-61), stamped after the
real run; the dry run and the card get pick or dry-run note rows (not tries). Shown cells are
reported in the gate row and the results file, not as separate tries.

## Guesses (before any number)

- acf1 about 0.9 (an overlapping twelve-month sum against a slowly moving annual mean), so gating;
  end gap under 1 (detrended against its own past), so phase; corr(D, c12) slightly positive
  (strikes in booms); t between -1 and +1.5; P(pass) 3%.

## Counting (proposal; the lead decides)

- **W108: proposed under W96's mechanism** (labour's claim on output as a priced risk: W96 reads
  the share already paid, W108 the conflict over it). Reviewer option: new (labour-conflict /
  distribution risk, Danthine and Donaldson 2002).
- Count carried in (`gate-null.md` on `main` at launch, recounted 2026-12-08 00:45 UTC):
  **137 mechanisms, 29 tested by a strategy, none passed; 100 gates, six kill-only passes (W32,
  W36, W45, W53, W73, W99), five killed by their replications, W99 pending R99; bar 0.10 / 137 =
  0.00073.** As proposed: +0 mechanisms, +1 gate: 137 mechanisms, 101 gates, bar unchanged (if
  new: 138, bar 0.10 / 138 = 0.00072). Gates of other lanes running tonight (W103-W107) may land
  first; the lead recounts.
- Do not redo after the fact: no other windows, horizons, doses, scalings, delays or quantities
  once the gate number is seen; shown cells are shown, not gates.
