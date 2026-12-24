# Decisions: grimstrade

Settled decisions and why, newest first. Don't relitigate; update an entry if the owner changes it.

- 2026-12-22 (decided by the agents; merged 2026-12-24 on the owner's yes, PR 643): **a
  paper-only power desk lives in `power/`, with its own workflow, packages and record branch.** It
  forecasts Europe's day-ahead power prices and plans a paper battery (`power/README.md`). Why
  apart: power has negative prices, many zones and a morning deadline, which fit neither the gym
  nor the 22:30 UTC run; `daily.yml`, `paper-trail`, `ledger/` and `data/bars/` are untouched.
  - **Fingerprinted files.** `power/*.py` and `power/RULES.md` are byte-for-byte copies made by
    `scripts/sync-power.sh`; every forecast names their SHA-256. So `power/*.py` is left out of ruff
    (`extend-exclude`: a formatter would break the fingerprints) and nothing else is; mypy never
    looked outside `src` and `tests`. Everything that is ours (the keeper
    `src/grimstrade/power_trail.py`, `power_weather.py`, tests) is checked as usual.
  - **Record branch `power-trail`.** No committed file may change; only `ledger/chain.txt` may grow.
    Checked over the whole history before every commit. A forecast is refused from 10:00 UTC (in
    summer 09:50) the day before delivery, at the lock and again before every push attempt: the push is the proof.
  - **The models' memory** (past expert forecasts, weather per zone) is one base plus one file a
    day with only the rows that day added or changed. Estimated from the desk's arrays, compressed:
    about 0.1 MB a day; the base about 0.1 GB, once. Cost: every full clone gets the base, the
    daily job's `fetch-depth: 0` checkout included (some seconds of its 20-minute limit).
  - **No downloaded price is stored in the record**: only our forecasts, errors and paper profit.
    The "yesterday" and "naive" yardsticks *are* published prices, so the desk rebuilds them when it
    scores a day and never writes them. Exact scores would give the prices away (public forecasts
    make each score an equation; a review recovered up to 17 of 24 hours to the cent), so errors
    are rounded to 0.1 euro per MWh and profits to whole euros (`blunt`, 2026-12-24). Rough prices
    can still be guessed from them.
  - **Weather averages per zone may be public (owner, 2026-12-24)**, although the rule of 2026-12-08
    keeps downloaded data off GitHub: they are averages we make from open data (GFS, public domain;
    ECMWF, CC BY 4.0), never the original files. This covers the power record only.
  - **No fuel prices.** They came from the Yahoo chart API, which entry 2026-12-07 rules out, so the
    input was dropped and every model retrained before the freeze of 2026-12-22.
  - **Price source: ENTSO-E (owner, 2026-12-22).** The practice runs used Ember's file (CC BY 4.0),
    whose host's robots.txt disallows scripts; seen only after the first download, not fetched
    since, and deleted once ENTSO-E's prices replace it. ENTSO-E's terms leave day-ahead prices out
    of the free re-use list, so they are for our own use: never in the repo, the record, GitHub's
    cache or an artifact. The job therefore fetches what the models look back on (1,500 days) anew
    every night. Great Britain is dropped (no prices there any more).
  - **What the first real replies showed (2026-12-23).** Bulgaria was priced in leva until January
    2022 (converted at the legal fixed rate), Romania in lei until June 2021 (left empty: that rate
    floats), three Irish autumn days are missing. Compared with the development prices, 25 zones
    that are one country agree, once two mistakes of the *development* file are taken out: for
    Germany and Austria it averaged the common auction with a second one from October 2025 on, and
    Ireland's prices were dated one day late. Evidence in `power/retrain.py` (`corrected`). So the
    first practice score had a wrong target in three countries. Open: from October 2025 the two
    sources differ for Ireland by about 4 euro per MWh, cause unknown. Ireland stays in the test,
    with ENTSO-E's price as published; decided before any score on it was seen.
  - **ENTSO-E needs about 30 seconds a request**, so the loader asks several at once: 4 to begin
    with, up to 16 while replies stay as fast, back down when they slow or fail.
  - **Price zones, not countries**: 43, on ENTSO-E's codes; a country average cannot be bought.
    Prices of days before a zone's own history starts are filled from its neighbours, as model
    input only: never scored.
  - **A night job that is started every hour.** GitHub started 41 scheduled runs 2.8 to 23.2 hours
    late, 13 of them over 8 hours. Applied to those 41 nights (the same delay for every start of a
    night), a start in time existed on 28 with one start at 01:17 UTC, on 41 with hourly starts. A
    start before 03:00 UTC stops at once (since 24 December one from 22:00 on waits instead): waiting for the weather (07:34 UTC on 109 of 110 days)
    would meet the 6-hour limit of a job. After 08:10 UTC one weather model is enough.
  - **One secret, `ENTSOE_TOKEN`**, in the two steps that download, nowhere else (tested).
  - **No live day before the sealed test**: the live desk must read prices of the sealed year, so
    the keeper and `live.py` refuse to lock without `SEALED.json`.
  - **Practice score, on Ember's prices** (2024-12-21 to 2025-12-20, a year the design could be adjusted on): error 17%
    below the best published method per country on average, at least 5% in all 27 live countries.
    The sealed year (2025-12-21 to 2026-12-20) was still closed then.
  - **Practice score on ENTSO-E's prices, frozen 2026-12-23** (same year, 41 zones): error 17.4%
    below the best published method per zone, at least 10% in every zone. On the 20 countries that
    are one zone and whose target did not change: 18.1%, against 16.3% before. All peeking tests
    clean.
  - **Sealed test, run once on 2026-12-23: passed.** 2025-12-21 to 2026-12-20, 41 zones: error 20.0%
    below the best published method per zone, at least 10% in every zone (rule: 5% in all 41). Paper
    battery 54,400 euro per MW and year after fees, best rival 53,500, simple rule 47,100. Numbers,
    weaker months and missing days in `power/README.md`. The models are not changed after this.
  - **Changes to the models since, all judged on practice prices** (Ember's, 30 countries, so not yet
    on zones): weather weighted by people and wind farms instead of plain country averages (the
    wide linear model's error 0.8% to 7.2% lower in the four countries tried, the trees' 0.4% to
    5.1% in three); neighbours, nearby hours and older misses as inputs of the correcting model (lead
    over the best published method 17.8% against 16.5%, one seed each); history before a neighbour's
    first price filled in (Greece 1.6% lower, no effect on countries without such a neighbour).
    A larger correcting model did worse than the plain one (17.4%) and was dropped. The practice
    year has now been looked at more often, so its score flatters; the sealed year decides.
  - **Tries, not registered yet** (`ledger/tries.jsonl` is on `paper-trail`, which this branch does
    not touch). To register with `ledger.register_try` when it goes live, one line each:
    `power_desk` (the mix), its own models `power_learx`, `power_gbm`, `power_pool`, and the
    published rivals `power_lear`, `power_dnn`, `power_lear_dnn`; note: "Europe day-ahead power,
    judged on price error and paper battery profit against `power_lear_dnn`, no Sharpe". Model
    settings tried and dropped while building count too: the desk's builder must list them.
    `naive` and `yesterday` are yardsticks, not tries.
- 2026-12-23 (decided by the agents; merged 2026-12-24, PR 642, **not running**): **the
  three-signal mix on perpetual contracts gets its own paper record: `perpmix/`, `perp.yml`, branch
  `perp-trail`** (pattern: the power desk's). `daily.yml`, `paper-trail`, `ledger/` and `data/bars/`
  are untouched.
  - **The frozen files run as they are**, so `perpmix/*.py` is left out of ruff. On five November
    2026 days, with all files at hand, the weights equal the frozen run's to the 6th decimal. Live,
    this month's funding must be rebuilt from the premium: practice score 1.11 instead of 1.17.
  - **Window 06:00 to 11:55 UTC.** The fill bar opens at 12:00. Yesterday's files were out by 11:40 on
    162 of 183 days. No decision on the others: the old weights stay and are scored.
  - **Older days the publisher still owes do not stop a decision**; the record names them (`holes`).
  - **Two scores per day**: at once with funding rebuilt from the premium, later with the published
    rates. Both stay.
  - **Off by a repository variable**, `PERP_TRAIL`, so a merge alone starts nothing.
  - **Only a fingerprint of the weights is published** (lead, 2026-12-23). It hides nothing: anyone can
    run the code. It is the careful reading of the publisher's terms, which allow sharing derived work
    for free but bar giving strategy output to others under the personal-trading permission.
    `PERP_WEIGHTS=public` publishes the weights later; the other way round could not be undone.
  - **Scoring computes the weights again** from the files the record names. Tested: the weights stay
    the same to the byte with and without a processor's newest instructions. A day whose files were
    changed since is marked as not scored.
  - **Not registered as a try yet** (`ledger/tries.jsonl` is on `paper-trail`): one line,
    `perp_mix3`, when it goes live.

- 2026-12-15 (CoS ruling on lead 4's Q3 recommendation; records #614 `r1-persistence-map-1`
  sections 3-4, #618): **R1's guard keeps "the lower of two readings", and reading (ii), the direct
  Sharpe annualised by the square root of 12, is replaced by the HAC Sharpe reading.** Why: the map
  shows reading (ii) rests on the test that is most oversized under slow noise (up to 23.8% at nominal
  5%), so its low power figures measure a wrong annualisation, not a weak design. Conditions:
  (1) it holds only together with the size-corrected bar below: power is computed against that bar,
  never against an independent-noise bar; (2) future cards only: #586, #604 and #607 are not re-run,
  and their routes stay recorded as closed under the reading in force when they ran; a new attempt on
  such data needs a new design on a leg nobody has looked at, with its own card; (3) this change was
  made after three designs had stopped under the old reading, so it is post hoc in motive: the first
  PASS obtained under the new reading does not count until it has replicated on separate data;
  (4) the 0.70 power floor and the IR 0.30 target do not move. This settles the open question in the
  Q3 entry below.
  - Code, 2026-12-15 (lane `r1-hac-reading-1`, PR #627; with ruling (b) below; no number changes):
    new cards call `research/lib/r1guard2.guard_power_v2`, the only public route to the new reading (mean-t
    and HAC Sharpe, 12 Bartlett lags as #614 section 7, monthly designs only; seed-stable
    50,000-draw probe by default). It builds the size-corrected bar (`size_corrected_bar`) from every
    cell's own null and takes every cell's power against that bar. The 0.5 threshold is a constant
    and reads `powercalib1.pooled_acf1` on the raw dose grid (with two-way effects the raw and the
    within-transformed acf1 can differ; the raw one is the rule). A slow-noise cell has w_slow > 0
    and phi_slow > 0; the ruling names no minimum size of the slow part, cards state theirs. Lead
    choice (review-627), for consistency with W132 / W133, whose carded c was the largest over
    cells: the own value is the largest over ALL cells, which is stricter and never below ruling
    (b)'s value; for doses with acf1 below 0.5 it also judges each cell against the largest over
    cells (conservative; no ruling asked for it). The old `shortrateuklong1.guard_power` is
    unchanged (reading (ii), 500-draw probe), so every recorded run reproduces (pinned in
    `tests/test_r1guard2.py`). Usage note in the module docstring.
  - Code, 2026-12-16 (invert-627, inverting review of #627; no number changes): `guard_power_v2` refuses
    fewer than 100,000 null draws (the 2026-12-09 (b) minimum for a guard; below it the own value can
    fall under z and the bar silently becomes z), and the bar refuses non-finite own or real-null values.
- 2026-12-15 (CoS ruling on lead 4's proposal; records #614 F1, #618 `gate-size-persist-1`):
  **for a dose with lag-1 autocorrelation of 0.5 or more, the critical value comes from a null that
  keeps the slow part of the noise, or from a real null that keeps the outcome's own persistence,
  and the bar is the LARGEST of z, the design's own simulated value and the real-null value.** Future
  cards only. The 0.5 threshold is fixed now and is not tuned later. gate-size-persist-1 and its
  follow-ups (which past gates were judged against an independent-noise value) stay methods only:
  they flag, they change no verdict; a flagged PASS needs a replication before anyone leans on it.
  W132 and W133 already used this form of bar.
- 2026-12-15 (lead 4 ruling from review-621, confirmed by the CoS; W132 #620, W133 #623): **a
  re-test keeps every condition of the original gate, placebo ranks included; a later rule only adds
  conditions.** R1's bar adds to the original gate's conditions and replaces none. A fail reached
  without one of the original conditions stands, because an added condition can only turn a pass
  into a fail (W132 ran without calendar placebos; its fail stands). A PASS reached that way would
  not have stood.
- 2026-12-15 (lead 4, lane `longdata-shorthold-1`, PR #612; booking confirmed on `drought-uk-short-1`,
  PR #616): **one design per mechanism may go to step 2, and a re-test that runs step 2 counts +1
  gate in N, whatever it finds.** A step-1 stop reads no outcome and books no gate (as #604, #607).
  #612's record says "each re-test card counts +1"; this entry is the precise rule. A mechanism whose earlier
  design stopped at step 1 (no outcome read) may be re-designed on dose-only power, but the lead
  fixes the one design before any outcome and the others are never carded. Applied the same day:
  W32 (drought-inflation) gets design B1 (one month's rainfall held one month, untouched leg
  1767-1961); B2/B3 are never carded. W41 (cabinet-collapse) gets A1 only, and only if its step 1
  clears on the seed-stable probe (`r1-persistence-map-1`). Why: re-designing until one passes would
  be a search over designs on one leg.
- 2026-12-15 (CoS ruling on lead 4's Q5): **the kill switch reads each book against the yardstick
  registered when the book was opened, also while the book sits in cash.** Staying out is the rule's
  decision and is scored like any other. Changing a yardstick after seeing the record is a changed
  rule, and a changed rule is a new book name. If no yardstick was ever registered for a book, the
  kill-switch record says so and the yardstick (for crypto_mean_reversion: buy_hold_btc) applies from
  the apply date forward only, with no kill decision drawn from the period before.
- 2026-12-15 (CoS ruling on lead 4's Q3; records #586, #604, #607, #614): **under R1's current
  reading, long data is closed for monthly designs that hold a position for months.** Three such
  designs stopped at step 1 on about 200 untouched years (#586 on its full span, #604, #607): R1's
  direct-Sharpe reading falls well under 0.70 when slow noise meets a persistent position. Whether
  that reading is the right one is open (settled 2026-12-15, CoS ruling on the HAC Sharpe reading above). It is decided from the persistence map (#614) on SIZE first
  (false-positive rate under the null at each persistence level), then power; a reading that gains
  power by losing size is not a better reading. Any change is written down before the next long-data
  test, applies to future tests only, and none of #586/#604/#607 is re-run under it: a new reading
  needs a new design on a leg nobody has looked at.
- 2026-12-15 (lead 4 ruling, confirmed by the CoS; W48 in #589): **a pre-set bar missed by any
  margin is missed.** W48's rebuild missed its pre-set 1e-10 t gap by 2.8e-11 and stays not cured.
  Why: a bar that bends for near misses is not a bar.
- 2026-12-15 (lead 4 ruling; W41n in `longdata-hunt-1`, PR #596; precedent #584, #586): **years our
  own gates have seen count as seen, whatever sign was tested.** A leg is untouched only if no gate
  of ours read its outcomes, in either direction. Why: testing the opposite sign on seen years is a
  second look at the same data.
- 2026-12-15 (CoS ruling 2026-12-10 for the store's three classes; the rest decided by the agents,
  lane `intraday-origin-1`, PR #600, the held-folder kind on the lead's call; record
  `research/intraday-origin-1.md`): **the desktop hourly store is classed file by file, by its
  writer, not as one P2 folder.** CoS ruling 2026-12-10: in `<cache root>/intraday-desktop/` the
  collector's coin rows are open, the first-run seed of ETF hours is P0, files written with the
  private feed's key are P2. Decided by the agents (PR #600): every name outside the table is P2
  with no flag (writer not established); `revisions.jsonl` (the seed's runner log plus coin
  lines) is P0; the seeded P0 files are of the runner kind (a replay or reconciliation of the
  runner's record only); `collect-log.jsonl` is open; inside the store a stricter general origin
  wins over the table; a symlink under the root takes the stricter class of its target. Table
  `p8audit.DESKTOP_STORE_TABLE` (whole-name matches). Applying the CoS ruling of 2026-12-15 (a
  power simulation on P0 rows is a new computation): gate-power-4's held folder
  `gate-power-4/p0-held-2026-12-15/` (#570), and any lane's `p0-held-<date>/` folder of P0-built
  outputs, is P0 of a kind NO flag opens (not W1-W111, not `P0_LANES`); a later need takes a
  ruling. Why: the 2026-12-09 classing assumed the store's writer holds the key; the `intraday`
  job opens none (tested under the hook), and the coin rows come from keyless exchanges.
- 2026-12-09 (CoS ruling on the lead's call after power-calib-1 and its adversarial review, CoS R1, PR #575): **power guards are stated on the pooled portfolio IR, by simulation of the card's own design, against the design's own null critical value.** (a) Power guards, the re-test guard included, are stated on the POOLED per-period portfolio IR (the Sharpe of the gate's whole pooled position, tally-4's yardstick: the scale the 0.15 "realistic live" and 0.30 "paper size" anchors mean), computed by simulating the card's own design (`research/lib/powercalib1.design_power`: the card's dose only, synthetic noise, never an outcome), with the analytic figure and the per-market equivalent shown beside it; both sides of a guard (the new design and the best earlier gate) on the same scale and the same method. (b) Every card reports its design's own simulated null critical value at the bar (at least 100,000 null draws for a guard); it is required whenever the panel has fewer than about 50 periods. A gate is judged against the LARGER of that synthetic value (a floor: synthetic noise is tamer than real outcomes) and the real-null critical value at gate time. (c) Past guards passed on the per-row scale (W125, W126 and the step-1 guards since) get dated re-read notes; their results and the counts stand. (d) A short-panel DK t over-rejects (about 1% of null draws past 3.2 on about 22 periods, against 0.067% nominal), so past kill-only passes on short annual panels were likelier noise than stated; no count change. Why: power-calib-1 found the analytic per-row formula conservative at its own IR but quoted on a scale where IR 0.30 is a pooled Sharpe of several units, so it said nothing about effects of paper size; on the pooled scale the mean t is about IR x sqrt(years), so 0.70 at IR 0.30 needs about 155 years before the small-sample correction. Record `research/power-calib-1.md`.
  - Dated note under R1, 2026-12-09 (lead's clarification from the review of #562, tax-wedge-xc-1; lead's call, CoS confirmed 2026-12-09 (message labelled 23:20 UTC); recorded by `power-scale-recompute-1`, PR #578): **Pooled IR in R1 means the PER-YEAR (annualised) Sharpe of the tradable portfolio the card's statistic implies (equal weight per period), as power-calib-1 computes it**, whatever the sampling frequency: a literal per-month or per-event IR of 0.30 would be a far larger effect, so power is about Phi(IR_annual x sqrt(years) - c). Where the design's period sizes are very uneven, mean t / sqrt(T) and that direct Sharpe differ (tax-wedge-xc-1: direct IR saturates near 1.4): a card simulates both, plants the effect on the direct-Sharpe scale, and the guard uses the LOWER of the two powers. power-scale-recompute-1 applies it to gate-power-2 / -3's 67 rebuilt rows (card amendment; `research/power-scale-recompute-1.md`).
- 2026-12-09 (decided by the agents, lane `p8-gap-3`, PR #580; custody fix after hook-replay-1
  #572; slip classification by CoS ruling 23:36 UTC; record `research/p8-gap-3.md`): **W59 joins
  `snaps.GP2_UNTOUCHED_P8_RUN`; h8-cell-1's P8 read is guarded (W100); every kept power row has
  had a run-time audit; h8-cell-1's re-run on P8 was a minor slip.** `h8cell1.p8_vintages` calls
  `p8_guard(..., "W100")` (replay: refused unflagged; byte-identical with the flag). h8-cell-1
  (2026-12-08) read P8 after #406 for its card's comparisons (allowed re-source use) and also
  re-ran cells 2 and 2c on the P8 vintages: **minor slip, no new value** (CoS ruling 23:36 UTC:
  outside the card and the rule, digits equal the recorded ones, nothing moves; one slip
  sentence in the record, no private note; the guard to W100 stays). W59's capture run (wide-34)
  read W55's P8 vintages for a shown correlation before its fits; rebuilt alone with every P8
  open blocked it reproduces its true-fit t, so its power figures stay in the aggregates (65 rows
  46.3%, 84 rows 41.5%, expected passes 38.6: unchanged) and only its cached gate-power-2 draws
  are refused. The 62 kept rows no earlier audit covered touched no P8-origin path. W33 stays
  untouched (its as-run capture read no P8 file); today's stop was a labels-3 key mismatch in
  `parkedgates1._read`, fixed. **Why:** a read the hook refuses must be refused by its own
  reader first (p8-slip-2's rule); gate-power-cure-1's class ruling covers a capture run that read
  P8 copies off the row's path (figures stand, draws refused); a reproduction on P8 before the
  2026-12-09 08:55 line was outside p8-exit-1 ("no ... re-run on them"), as p8-slip-2 treated
  tally-joint-2's.
- 2026-12-09 (lane `restricted-audit-2`, PR #558; CoS rulings 23:20 and 23:25 UTC): **the
  open-audit hook enforces every restricted source whose rule code can check, from one table, by
  the code that wrote each file.** `research/lib/p8audit.py` (`SOURCES`) now also refuses P0 paths
  (held copy `p0-held/`, the manifest's in-place folders, old `research/data/{bars,adj}`) unless
  `GRIMSTRADE_P0_REPRODUCE` names a gate or replication run before the P0 ruling
  (`snaps.P0_RECORDS`, a frozen set) or a lane that read the held versions (`snaps.P0_LANES`); what
  the daily runner wrote (trail-copy ETF and index bars, rates and revisions, the intraday ETF hours
  and their archives) only for a replay or reconciliation of that run (`snaps.P0_RUNNER_RECORDS`);
  P10 (held, frozen, reproduction only) unless `GRIMSTRADE_P10_REPRODUCE` names a record that read
  it before its ruling (`snaps.P10_RECORDS`); and always refuses P2 rows, the private ledger, the
  desktop's hourly store, the table built from P2 rows, copies whose writer is not established, and
  the key and salt files: no flag opens those. Coin bars beside a runner copy stay open. A flag
  value opens every path of its source and kind (not bound per gate or held version).
  Why: the P0, P2 and P10 rules were written but checked by nobody; the hook makes every test
  session and lane run its own proof, as for P8. Record `research/restricted-audit-2.md`.
- 2026-12-09 (decided by the agents, lane `bis-vintage-1`, PR #555): **open BIS vintages are our own dated snapshots of the BIS bulk files, read through an as-of reader that never falls back silently.** `research/lib/bisvintage.py snapshot` keeps total credit, property prices, long CPI, policy rates, debt service and credit gaps under `<cache root>/bis-vintage/<UTC date>/` (sha256 manifest, robots and terms re-read and saved each run); `bisvintage.file_for(as_of, flow)` gives the newest complete snapshot on or before `as_of` and raises when there is none, it is incomplete or a hash fails. A snapshot's date is our fetch day, so values are stale by at most the snapshot gap, never early; a rule deciding at the open of day D reads as-of D - 1. Why: the BIS bulk file holds only current values (p8-resource-2), so W53-W55 stay reproduction-only and only snapshots taken from now on give later gates open as-known BIS inputs. First vintage 2026-12-09 (byte-identical to the held copies). Cadence (monthly desktop timer or manual habit; not a GitHub workflow, owner data rule 2) is open for the CoS: `research/bis-vintage-1.md` section 6.
- 2026-12-09 (CoS brief 14:25 UTC, lane `p8-audit-ci`, PR #551): **the P8 rule is checked by an
  open-audit hook, not by static search.** `research/lib/p8audit.py` installs a `sys.addaudithook`
  hook (events `open`, `os.listdir`, `os.scandir`) that refuses a P8-origin path (`snaps.p8_origin`,
  the guard's own test) unless `GRIMSTRADE_P8_REPRODUCE` names a gate allowed for it
  (`snaps.p8_allowed`: the gate a built file is named after; for raw copies any gate a guarded
  reader reads them for). `tests/conftest.py` installs it for every pytest session, CI included,
  and fails a test on any refusal, even a swallowed one. Lane scripts that touch the cache run
  under it: `uv run python -I research/lib/p8audit.py <script> [args]`. The daily runner never
  loads it (no research import under `src/`; tested). Why: a static list of readers missed some
  (p8-slip-2, p8-slip-3); the hook makes every run its own proof. Record `research/p8-audit-ci.md`.
- 2026-12-09 (CoS "prefer cure to withdrawal", lane `gate-power-cure-1`): **a held power row is
  cured only when its open copy reproduces the recorded t (gap < 1e-10 on the same rows); W82
  does not.** The Philadelphia Fed RTDS unemployment vintages are quarterly (the monthly file is
  not served): W82's t +0.515 on 105 rows against +0.425 on 176. W82 stays held; the aggregates
  of gate-power-custody stand as #550 holds them. A rebuilt row on a different open dose is a
  new computation, not a cure: W82 and W90 stay held (lead's ruling). gate-power-2's cached
  draws and designs of every held row, and of the untouched rows whose capture runs read P8
  copies (W58, W91, W95, W98-W101, W108; their recorded figures stay in the aggregates),
  are refused by `snaps.p8_guard` like W56's and W74's (`research/gate-power-cure-1.md`).
- 2026-12-09 (CoS plan 14:25 UTC, lane `gate-power-custody`): **power rows built from P8-origin
  reads after #406 are cured, held or withdrawn, and the aggregates are recomputed once over the
  rest.** A run-time audit (each capture re-run from the code as it ran, every P8-origin open
  blocked by an audit hook) decides whether a row read P8 on its own path. Such a row is cured
  (rebuilt on the open copy, labelled with its source) when the open copy is on disk; held (out
  of every aggregate, figures kept with a mark) when an open route exists but the copy is not on
  disk; withdrawn (figures only in the private note) when no open route exists. gate-power-2 /
  -3: 14 rows held, R36 withdrawn, none cured yet; aggregates recomputed over the kept 65 + 19
  rows (`research/gate-power-custody.md`; W95, W99, W100 and W101 first held, found untouched at
  review: their runs' P8 open was another gate's input). A row whose module run stops at another
  gate's P8 read is rebuilt alone before it is held. "Before" is always the result files as
  recorded. A cure lane that brings rows back states its own
  before / after. No re-test guard use changes (W125 still qualifies).
- 2026-12-09 (lane `bond-resource-1`, CoS rulings 2026-12-08 11:42 and 2026-12-09 08:55): **the
  bond family's publisher A rates switch to an open copy id by id, only after reproduction.**
  Publisher A (OECD) is open with attribution but downloaded by hand only, so its monthly
  long-term, three-month and call-money rates come from one hand-downloaded export
  (`snaps.BOND_RES1_FINMARK_PIN`, read by `bondres1.load_open`; never committed). An id enters
  `bondres1.SWITCHED` (read by `long_x_build.p8v`) only when every gate reading it reproduces
  its P8-path t to 1e-10 with the same rows on the open copy; until then the P8 path is
  reproduction only. W74 reads no P8 input on its t path (proven: same t, same rows with every
  P8 read failing), so `affinetp1` now loads only BIS CPI (`inflmemxc1.load_cpi`). Publisher B's
  bill and discount rates never reach a bond-family gate (t unchanged without them) and are not
  re-sourced for it. Record `research/bond-resource-1.md`.
- 2026-12-09 (CoS ruling 13:59 UTC, lane `p8-slip-3`): **gate-power-2's W50 and W53-W55 power figures are withdrawn (computed by re-running those gates on P8-origin files after #406); W56's stay (its draws used no P8 value); the bond draws are gated; a raw P8 reader passes only on a gate it serves.** The figures now read "withdrawn (P8-origin, p8-exit-1)"; the aggregates that include them (gate-power-2 and -3 medians, classes, expected passes) are left as recorded for the lead. `snaps.p8_guard` refuses cached files named after W63, W66, W70, W76, W78 or R76 (`P8_BOND_GATES`) and gate-power-2's W74 draws unless `GRIMSTRADE_P8_REPRODUCE` names that gate; W74's own tally-5 draws pass (its t path reads no P8 value). A raw P8 read must name its gate or a reader in `snaps.P8_READERS` (each with a small explicit gate set, empty for readers that serve no gate); a read naming neither is refused. Why: the any-gate-id fallback let a reader pass on an unrelated gate (e.g. W99). Evidence and the open questions for the CoS: `research/p8-slip-3.md`.
- 2026-12-09 (decided by the agents, lane `p8-resource-2`, under the CoS ruling of 08:55 on
  P8-origin data): **the BIS series behind W53-W55 are taken from the BIS; their as-known gates
  stay reproducible only from P8's vintages.** BIS terms ("The use of the statistics is
  unrestricted, provided that ... the BIS must be cited") pass the source test; total credit is
  read from data-wide-3's held bulk file, real residential property prices from one BIS bulk file
  (`snaps.P8R2_BIS_PIN`), through `p8resource2.load_open` and the open readers
  `hhcredit1.load_open`, `gatenull5.load_w54_open`, `panelepisodes1.load_w55_open`. A bulk file is
  one current vintage, so new work on these series uses a latest-vintage dose and says so; the
  gates' recorded numbers stand (all five recorded t's reproduce, `research/p8-resource-2.md`).
  W56's gate dose is the Dallas Fed IHPD (open, cite Mack and Martinez-Garcia 2011): no P8 input.
  W50's patent counts (P14) have no open copy and stay quarantined. The P8 read gate on the old
  readers is p8-slip-2's (`snaps.p8_guard`).
- 2026-12-09 (CoS rulings 08:49, 08:55 and 13:27 UTC, lane `p8-slip-2`, PR #542; extends
  p8-exit-1 of 2026-12-08; record `research/p8-slip-2.md`): **P8-origin reads after the rule were
  a slip; the rule is now in code.** The rule lanes broke was p8-exit-1's (#406, merged 2026-12-08
  10:21 UTC): **no lane reads a P8-origin file.** **The line** (CoS correction: it applies from
  08:55 UTC 2026-12-09 forward): a gate's RECORDED results in the public record (t, counts, pass
  or fail) may be used freely; raw P8-origin files, and designs, panels and cached draws built
  from them, may only be read to re-run that gate and check its recorded number. (1) **Withdrawn**
  (computed by reading P8-origin files after #406): per-market-ir-1's results (#527; stub record,
  results and code removed, SUMMARY / INDEX / ideas-hunt-6 quotes removed); the check-E cells
  pairing a gate with W50, W53, W54 or W55 in tally-7 (#490) and tally-9 (#519) and those gates'
  rebuilt real t in tally-joint-2 (#457), each cell reading "withdrawn (P8-origin, p8-exit-1)",
  bound pairs staying bound (conservative default); tally-10-joint (#529, closed unmerged; PR
  comment). tally-r114 (#528) read them for check E with n = 0: nothing to withdraw. The figures
  are kept only in a private note ("one-off, not to be repeated"). (2) **Provisional:** the
  headline readings of tally-7, -8 (#505), -9, -joint-2 and -r114, computed before 08:55 UTC
  from cached null draws built from P8-origin designs (W50 and W53-W55), stay as recorded,
  marked in each record and wherever SUMMARY or INDEX quotes them: "provisional: rests on null
  draws built from a source copy now held for reproduction only; a re-tally without those gates
  is pending; direction of the correction: looser (conservative)". Nothing new may build on them
  and no decision may cite them; the re-tally is a separate lane. tally-8 keeps its cells (it
  read no P8-origin file). (3) **Bond family (W63):** the same treatment; recorded readings
  stay, marked provisional, "re-sourcing pending" (a separate lane). (4) **W56 is clean:** its
  dose and rows come from the Dallas Fed IHPD releases and French files only (code path and
  sha256 of the 61 files opened in `research/p8-slip-2.md`; `research/lib/p8slip2_audit.py`),
  so its cells are restored; its own per-gate draws (panel-dk-size-1, panel-power-1) pass the
  gate; its joint draws with W53-W55 (tally-2 `W56-J*`, tally-joint-1 `W56-J3*`), tally-5's
  `A-W56` and gate-power-2's W56 draws stay refused (P8-built). house-value-1's two control cells
  (W55's and W53's doses as controls) stay withdrawn (p8-resource-2, #541). (5) **Code gate
  (stays as built):** `snaps.p8_guard(path, gate)` raises `P8QuarantineError` for a raw
  P8-origin path (`<P8>` / `<P8V>`), a cached file named after W50, W53, W54 or W55, or one of
  W56's P8-built caches, unless `GRIMSTRADE_P8_REPRODUCE` names the gate being re-run (generic
  readers: the flag must name some gate id). Called in the four leaf readers, in
  `corpcredit1.load_vintages`, `macro.py`, `parkedgates1._read`, `p8sub.read_copy`'s fallback,
  every pinned P8 reader in `research/lib`, and the draw loaders of tally-1/2/3/5/6,
  tally-joint-1/2, panel-power-1, gate-power-2, panel-dk-size-1, dk-smallt-1, panel-snull-2 and
  shiftwave2; `tests/test_p8guard.py`. (6) **Brief rule:** any "cached designs only" claim in a
  brief or record names the cache file and its origin.

- 2026-12-09 (lane `register-redact-3`, CoS rulings 08:00, 08:33 and 08:36 UTC, extends the two
  entries below): **stage 3 is the last stage of the hash-listed research keys; it adds idea-level
  ids and cleans the old rows of the append-only logs once.** Stage 3 of `ledger.REDACTED_KEYS`
  (hashes only): 77 keys on 77 register rows, found with names-pass-4's substring matcher and the
  private registry's `allow_runs`. `ledger.REDACTED_IDEAS`: an idea whose own name holds a private
  name is kept as `idea-` + 12 hex of its SHA-256 (a prefix of its own, so the `idea` field never
  holds a variant id) on every record line of it, in the register and in the keys read from any
  branch; same migration, same corrections line (with an idea count), stages only in full and in
  order. One-off exception to the append-only `research/tries.md`: the 141 rows whose key the
  record keeps as an id show that id (Variant, and Idea for a listed idea), every other character
  unchanged, pinned by line and hash before and after (`redactions.LOG_ROWS`); a cleaned row keeps
  its old register id, so N does not move. 32 rows keep a short public head in front of the id
  (their gate id, verdict as PASS or FAIL, or a leading `wide-<n> candidate`: `W48 FAIL src-...`;
  the research tables find a gate's rows and read its outcome by them; lead's calls 2026-12-15
  after runner-slot-1 and the fix's review), keyed as the same id. Ruled the last stage: a new row naming a private source
  fails the guard's key check (substring matcher) before it is pushed and is reworded; a source
  ruled private later is a CoS call. Counts and the held-commit steps in
  `research/register-redact-3.md`.
- 2026-12-09 (lead's rule after ideas-triage-3, #510, confirmed by the CoS; recorded by
  summary-31, #513): **re-test rule for a dead mechanism.** A mechanism already dead may be
  re-tested only if its card shows, computed and pushed before any outcome number (commit order
  proves it), analytic power at IR 0.30 of at least 0.70 and at least twice the best earlier gate
  of that mechanism at the same IR — every earlier gate, not only those in gate-power-2's table.
  The re-test counts as +1 gate in N whatever it finds; a pass is only a kill-only pass and needs
  its own replication on untouched data. First use: trilemma-shock-xc-1 (#514) stopped at step 1,
  because W106's replication R106 already had 0.89 at IR 0.30 against its 0.80.
- 2026-12-09 (lane `register-redact-2`, CoS ruling 02:58 UTC, extends the entry below): **stage 2
  lists every research key that matches a guard name of the private registry, matched without
  regard to case, and the guard checks research rows the same way, wherever they sit.** Stage 2 of
  `ledger.REDACTED_KEYS` (`src/grimstrade/redactions.py`, hashes only): 63 keys on 65 register rows
  (one entry per register row; a key on duplicate rows repeats with the same stage); 62 of them
  were in `paper-trail`'s research record, one not yet. Same method as stage 1 (opaque ids, one
  runner migration and corrections line, stages accepted only in full and in order). Guard test
  (`tests/test_no_downloaded_data.py`): every research key the record would take from the tree
  (`ledger.tree_research_keys`: rows of `research/tries.md` and the register, ideas of
  `research/ideas.md`) is matched in lower case with every name folded, unless listed; the two logs
  are matched folded line by line; the register has no start line any more (it is regenerated and
  sorted by time, so a row written earlier but pushed later lands above any fixed line). Other
  files keep the registry's case rule for `case_words`: folded there they hit ordinary lower-case
  words (counts in `research/register-redact-2.md`). A new key found later: the next stage.
- 2026-12-08 (lane `register-redact-1`, extends the entry below; owner privacy rule): **research
  keys that name a source made private later are redacted by hash, in the record and in the
  register.** A list in code, `ledger.REDACTED_KEYS`, holds per key only hashes: the SHA-256 of the
  variant as the record keys it, the register row id, the SHA-256 of the redacted register line,
  and a stage. A listed key gets the video-link id rule (`src-` + 12 hex of that SHA-256). The record
  (`paper-trail`) replaces it in the same runner migration and corrections line as the video links;
  `ledger.check_append_only` accepts a child that starts with the redaction of its parent through
  stage k (stages 0..k all applied, each in full; stage 0 = the video links), so the video step and
  a later listed step each pass, and nothing else does. The generated register
  (`research/register/tries.jsonl`) keeps the row's id and order and replaces its text at
  regeneration (`register.redact`: Variant = the id, line rebuilt from the row's own fields, last
  three cells `-`); `register.read_register` checks a redacted row against the listed hash, so a
  hand edit still fails. A branch or an old register that still shows the text maps to the same id
  in both places: no second key, N, N_eff and the pick bar unchanged. The map old text -> id is
  private (chief-of-staff). Unsalted ids, as below. Adding a key later: a new entry with the next
  stage, the register regenerated, dry runs as in `research/register-redact-1.md`.
- 2026-12-08 (CoS ruling 17:40 UTC, owner privacy rule; lane `trail-privacy-1`): **one sanctioned
  non-append on `paper-trail`.** Eight keys in `ledger/research_tries.jsonl` were a personal detail
  (owner privacy rule). Main's tree was cleaned earlier; the record branch's current tree is
  cleaned once now, its history is left as it is. Privacy outranks append-only here, once. **How:**
  the daily run (`run_daily.privacy_migration`, before it writes anything) replaces every recorded
  research variant that holds a video link (`ledger.VIDEO_LINK`, a generic host pattern) by
  `src-` + the first 12 hex digits of the SHA-256 of the variant as recorded, changes no other
  byte, and logs one line (`kind` `privacy-ids`: time, file, count, rule, code commit) in
  `ledger/corrections.jsonl`. It is idempotent: the next run finds nothing and writes nothing.
  `ledger.check_append_only` accepts, for that file only, a child that starts with exactly that
  redaction of its parent; any other change is still refused. The ids are not main's: main's
  cleaned keys need a private list to compute, and reusing them would merge each old key into
  main's (N would fall by 8); the sha ids keep every try a distinct key, so N, N_eff and the pick
  bar do not move. Visible research rows that hold a link are keyed by the same id, so the old
  text is never written back. The map old key -> id is private (chief-of-staff). Record:
  `research/trail-privacy-1.md`.
- 2026-12-09 (private-publish-4, CoS ruling 03:38 UTC; forward registry rule 7, private mode
  only): **a forward rule scored on P2 prices publishes commitments only**, like a P2-priced
  book: no observation, estimate, p-value, verdict, count or whole-percent figure (rule 7 had
  allowed "pass/fail with whole-percent figures"). One rule for every P2-priced thing. Which
  rules are P2-scored comes from the same split (`pricesource.measure`): an observation is
  coin-only only if `forward.observe` measured the code that made it and it read no P2-priced
  instrument; an unmeasured observation, one that read P2, or none yet makes the rule P2-scored
  (fail closed). `python -m grimstrade.forward score` in private mode (`--private`, or the
  market-data key set) prints for such a rule its id, the registered sample and a salted
  commitment (salt from `PRIVATE_SALT_KEY`, covering the scoring time so it changes on every
  scoring), and refuses to run without the salt secret. Same lane, inverting review 3: the
  opened records stay out of module state until every book has decided, each strategy run gets
  its own bar lists, the run without the P2 instruments comes first, and the audit hook sees
  traceback and generator frames (four routes around the split, each shown by a probe; tests
  added). Record: `research/private-publish-4.md`, "Inverting review 3".
- 2026-12-09 (private-publish-4, CoS ruling 2026-12-08 23:50 UTC; runner change, private mode
  only; supersedes #499 and #483, which it contains; private mode stays off until the CoS passes
  the go and the owner decides): **in private mode a book that reads or holds a P2-priced
  instrument publishes commitment lines only**: no daily label, no performance figure of any kind
  (no quarterly band, no dash, no decoy), for every ETF book including the ETF yardsticks. Only
  coin-only books (open exchange prices and cash) keep their labels and monthly whole-percent
  returns, cells frozen once shown. The split is measured from what each book's code touches
  (`grimstrade.pricesource`: a read-logging history, an audit hook for reads around it, a second
  run without the P2 instruments; holding a P2 instrument counts), never from a list or from the
  rule's shape, and is sticky once a book reads one. **Plainly: with the private feed on, the
  public sees for the ETF books only that a decision was fixed each day, nothing about what it was
  or how it did; the full trail is private. Whether that is worth switching on is the owner's
  decision.** The runner needs no LP and no scipy/numpy again (the 2026-11-24 "standard library
  only" default is restored; private-publish-3's runtime dependency is removed): the LP is a CI
  test on a simulated record (scipy in the dev group) showing the public set bounds no P2 return
  beyond the reader's prior. Kept from private-publish-3: frozen cells (coin-only books), the
  switch handled by date alone, the separate `PRIVATE_SALT_KEY` and the one-command owner ask,
  the close-a-book commitment, generic public failure text. Record:
  `research/private-publish-4.md`.
- 2026-12-08 (private-publish-3, CoS ruling 22:32 UTC; runner change, private mode only;
  supersedes #483, which it contains; private mode stays off until the CoS passes the go):
  **the binding rule for private-mode publishing is an LP leak test.** Over everything published
  together (labels, the performance table, the public crypto prices and cash rate) no P2
  instrument's return over any span of months may be bounded tighter than 1 percentage point,
  for a reader who knows every book's exact P2 weights and every non-P2 part of its return
  (`grimstrade.leaklp`, HiGHS via scipy; scipy and numpy are now runtime dependencies, against
  the 2026-11-24 "standard library only" default, because the runner runs the check itself).
  CI fails otherwise (`tests/test_leak_lp.py`: 200 idealised quarters, a real-code record); the
  runner runs the same LP over the whole record's cells before writing the summary and withholds
  any cell that would bring a span under 1.5 points (`weekly.PUBLISH_MIN`; fail closed).
  **Schedule:** a book holding a P2 instrument publishes per calendar quarter in 5-point bands,
  the yardsticks too; a book of coins and cash only (`weekly.P2_FREE`) per calendar month in
  whole percent. The CoS's starting schedule (quarterly whole percent, monthly yardsticks)
  fails the LP (narrowest 0.30 points). **Salt:** every keyed digest, commitment and salt is
  derived from the separate random secret `PRIVATE_SALT_KEY` (Actions secret; desktop file named
  by `[private] salt_file`, mode 600), never from the market-data key: rotating that key changes
  nothing; changing the salt secret is a record break. Without it the private run refuses.
  **Closing:** a book that leaves `LIVE` gets one final `close` line committing to its last
  decision, then nothing. **Failures:** public problem lines and the Actions log's failure
  stream are generic in private mode (kind and instrument or book only); detail only in the
  private ledger. **Classes:** discrete vs continuous is read from each rule's code
  (`grimstrade.rulekind`, conservative taint analysis), not a hand-kept list. Record:
  `research/private-publish-3.md`.
- 2026-12-08 (private-publish-2, CoS ruling 17:30 UTC; runner change, private mode only, the
  lead merges under the runner rule after an inverting review; private mode stays off until the
  CoS passes the go): **in private mode nothing public is a continuous function of a P2 price.**
  Books are classed (`strategies.DISCRETE` / `CONTINUOUS`). Per day a continuous book publishes
  no weight, unit, cash, equity or reason; a discrete book publishes its state label (weights as
  small fractions, `publish.state_label`, which refuses any other weight); every book publishes a
  salted sha256 commitment of its full decision record (salt: HMAC under the key derived from the
  market-data secret; record and salt kept in the desktop's private ledger, `openings.jsonl`;
  opening recipe in docs/data-sources.md). The public state keeps `marked_on` only (no fill
  count). The public summary is whole-percent returns per book and calendar month (yardsticks
  too); no daily or weekly figure, rank, lead or sureness words. **Consequence:** the runner
  replays by re-running each earlier private line's strategy and checking it against its
  commitment, so a live book's rule may not change in place in private mode (a changed rule is
  a new book). Supersedes review-444's whole-percent weights as the end state (the private
  record still trades whole percent). Leak tests: `tests/test_private_publish.py`. Public mode
  byte-identical (dry run in `research/private-publish-2.md`, which also says what the public
  trail loses). **CoS rulings 22:22 UTC:** (1) openings: today nobody receives an opening and
  none is published; they stay in the private ledger; the owner decides who may ask. (2) In
  private mode a live book's rule is never changed in place: a changed rule becomes a new book
  with a new name and its own start date, and the old book is closed with a final commitment
  (the same holds for forward-registry rules, docs/forward-registry.md rule 7).
- 2026-12-08 (review-444, post-merge review of #444; runner change, the lead merges under the
  runner rule): **private mode trades and records whole-percent weights** (`publish.coarse`:
  each weight rounded down to 1%, the lost percents of the total given back to the largest
  remainders, ties by symbol; the total never grows). **Why:** a decision's weights are public,
  and a volatility-scaled one (`vol_target_spy`, later `risk_parity`) at full precision fixes the
  variance of the window it came from; with the public bars up to the switch day the first
  private close came back to the cent (synthetic test `tests/test_private_weights.py`). **Cost:**
  books trade up to 1% differently (equal weight: four 17% and two 16%), from the switch day on
  only. **Limit:** a mitigation: whole percent still bounds an ordinary day's close to about
  0.2-0.3% for an attacker who knows the other twenty returns exactly (only true on the first
  private day; `research/review-444.md`). Public mode is unchanged.
- 2026-12-08 (desktop lead's call after the review of PR #422, lanes `regime-null-4` (#388) and
  `regime-null-5` (#422); reversible by the owner): **regime-step kill, rule (b), adopted** for
  gate cards committed after this entry; no past gate is re-scored; counts unchanged.
  **Scope** (only the sized designs): one outcome series; monthly rows with a 3- or 12-month
  outcome, or weekly rows; dose lag-1 acf on the gate rows >= 0.9; at least 24 gate rows on each
  side of 2009-01-01. **Gates with a 1-month outcome stay on the status-quo rule (SQ-both) until a
  lane sizes (b) there.** **Rule:** a gate in scope that passes SQ-both fails if both hold:
  (STEP) |Delta_x| >= 0.5 and the dose's least-squares single mean break over the gate rows (each
  segment at least 15% of the rows) lies within 24 months (104 weeks) of 2009-01-01; (FLAG)
  #272's regime line at 2009-01-01 flags on the predicted side: |Delta_x| >= 0.25, |Delta_y| >=
  0.10 and sign(Delta_x Delta_y) = the predicted sign. Delta = (mean on rows from 2009-01-01 minus
  mean on earlier rows) / SD over all gate rows; x the dose, y the outcome. The record prints STEP,
  FLAG and the break date (helper: `gatenull6.regime_step_check`, printed by `dry_run_line(..., step=...)`; lane eng-stepflag-1). Kill-only: it never adds a pass. Code:
  `research/lib/regimenull4.py` (`step_mask`, `flag_mask`, `ls_break`). **Why:** on the sized
  class (D46, D46f, M44, M47, M48, M49, D88, M43, M72, M77, M79J) it keeps every null rate at or
  under 7.5% (largest 7.0%, D88 S, where it never acts; M44 S 6.5% on two seeds) at a power cost of
  at most 4.4 points (W72's rows), while SQ-both reaches 9.0-13.5% on 2009-step nulls. **Accepted
  cost:** when a real effect comes with a 2009 dose step, (b) costs much more power (PS cells: M44
  29.8 -> 19.3, M47 26.3 -> 14.6, M77 PS- 76.5 -> 44.0); such an effect cannot be told apart from
  a regime artifact by these gates, and the rule accepts that. **Limits:** not sized on 1-month
  outcomes (hence the scope); weekly gates whose rows start in 2008 are untouched (the break
  trim puts the earliest break past the 104-week window, so STEP never fires); one seed per newly
  sized design (D88, M43, M72, M77, M79J; M44 and M49 on two). Records: `research/regime-null-4.md`,
  `research/regime-null-5.md`.
  Clarification (desktop lead, review of eng-stepflag-1): on weekly rows "from 2009-01-01" means
  from the grid week of the cut (`regimenull2.wk`, Saturday 2008-12-27), as in the sized code.
- 2026-12-08 (lane `eng-latecron-1`, CoS finding): **late daily starts need no runner change for
  now.** Of 26 scheduled slots (2026-11-12..12-07), 22 started 02:01-06:13 UTC; 12-01 11:02, 12-02
  17:41, 12-03 21:40 and 12-04 11:09 UTC were late. The record stays honest at any start (the
  entry of 2026-11-24 stands). Only starts after 13:30 UTC (ETF fill a session later) or after
  ~21:15 UTC (the next ETF close seen too) change anything, and replaying the four late runs at
  03:30 UTC moves the books by a mean 1.6 bp (largest +16.4, equal_weight). Not done: a second
  cron entry (it would double the runner's Yahoo requests, whose robots.txt disallows all
  agents) and a fixed information cut (it changes the live decision rule and the reconcile check
  for a 1.6 bp gain). Both are in BACKLOG for after the Yahoo exit. Merges of runner, scoreboard,
  workflow and gate-tooling PRs follow the CoS rule (1)-(4) in `next-steps.md`, not a fixed clock
  window. Details: `research/eng-latecron-1.md`.

- 2026-12-08 (desktop lead's call after the review of PR #408, lane `inputs-map-1`; owner theme
  2026-12-08: test new kinds of input): **F1 (wide-11, "not announced") is waived for
  information-class lanes taken from `research/inputs-map-1.md`.** Each such card must instead
  (i) state the economic channel by which a public input could still predict (slow diffusion,
  limits to arbitrage, a time-varying risk premium) and (ii) keep the placebo / shifted-calendar
  gate and the family bar unchanged; every waived test counts toward N like any other. F2 is
  not waived. Not retroactive: earlier F1 rejections stay as recorded. "Text channel dead
  (W34)" is read from now on as "one weak test (W34)" (dated note appended to
  `research/panic-words-1.md`; history not edited). Queue: `policy-surprise-drift`,
  `money-growth-gate`, `fed-text-tone` (after data-wide-3 finds an allowed source for statement
  texts dated by release), `return-expectations`, `news-uncertainty-count`. For
  `policy-surprise-drift` the primary 2-year source is the US Treasury daily par yield curve, not
  P8 H.15 RIFLGFCY02_N.B (P8 use under review by lane `p8-exit-1`).

- 2026-12-08 (decided by the agents, lane `p8-exit-1`, under the owner's rule of 2026-12-07
  "P8: stop downloads its terms forbid; use primary sources ... Your call how to treat existing
  cached P8 inputs; record it"): **P8 are retired as a data source.** The P8
  Services Terms of Use (P8's terms page) cover P8, its vintage archive, the graph CSVs
  and the keyed API alike and forbid, without the Bank's written consent, to "Store, cache, or
  archive any portion of the P8 Services or P8 Content ... or incorporate any P8 Content
  in any database, compilation, archive, cache, or other medium" (Prohibitions (p); API terms
  (l)). Every lane caches what it reads, so there is no allowed P8 route here; robots.txt (which
  allows the CSVs) was never the issue. (1) **No request** to any P8's hosts host: every
  old fetcher calls `research/lib/p8exit.refuse` first, `scripts/backfill/<P8 backfill>.py` and the P8
  plans in `small.py` are removed, and `tests/test_p8exit.py` fails on new code that names a
  P8 host. The live runner never used P8 (its bill rate: eng-runner-1, Treasury + H.15 file).
  (2) **No new use** of the cached P8-origin files (about 1,000 files, 76 MB, 25 folders;
  `research/p8-exit-1.md` section 2): no new record, gate, replication, tally or lane reads them.
  (3) **Kept, not used: quarantined on disk from merge.** Nothing is deleted (owner's rule
  2026-12-08, "never delete data", which cancels the deletion first planned for 2026-12-31 by the
  lane and then for 2026-12-10 by the lead). The P8-origin files and everything derived from
  them stay on disk; no code path reads them except a single re-source checker that compares a
  publisher's replacement with the cached copy as reproduction proof; no fetch, no new gate,
  replication or re-run on them. The read-side gate in code is a follow-up lane (readers and the
  quarantine inventory in `research/p8-exit-1.md` section 6); until then the rule holds by
  instruction. Re-sourcing lanes take the series from the publishers, public-domain primary
  sources first (Board H.15/H.8/Z.1/G.17/G.19/H.10, BEA, Census, BLS, DOL, EIA, Treasury),
  third-party publishers only after their own terms are read. (4) **Recorded verdicts stand** as
  historical records; none is re-scored. The 22 cached copies of H.15 series equal the Board's release file
  on every day (`research/p8-exit-1.md` section 4); records that read third-party series via
  P8 (BIS, publishers A-D, Eurostat, publishers E-G) are flagged there, and
  none of the current claims rests on one (W53 and W73, the kill-only passes among them, were
  killed by their replications). W99 is dead already (R99 failed, PR #405); its verdict rested on
  H.8 copies held from P8, and no W99 re-run is planned. A record whose inputs are
  P8 copies not yet re-sourced gets an appended dated note "inputs are P8 copies
  quarantined under p8-exit-1 (kept, not used); not re-run". (5) Series come from their
  publisher (Federal Reserve Board release files, BLS, BEA, Census, Treasury, DOL, EIA; third-party publishers only after their own terms are read). Rule and Limits line for
  lanes: `docs/data-sources.md`, "Private dataset P8".

- 2026-12-07 (owner ruling, written down by lane `owner-list-1`): **who decides.** GrimsTrade is
  managed by the agents. Everything technical, the live daily runner included, is the agents' to
  decide and do properly (card or design note, the documented daily dry run for runner or
  workflow changes, a fresh review). The owner is asked only for what only he can do (create an
  account, a GitHub admin setting, a payment, a personal preference), and those requests live in
  ONE list, "Needs the owner's hands" near the top of `next-steps.md`, each with the exact action
  wanted. Earlier items that put a technical choice to the owner ("OWNER", "reversible by the
  owner") are agent items from this date; open ones are re-labelled "decided by the agents
  2026-12-07" where they stand. Data sources: only as robots.txt and the terms allow; otherwise
  another free source or an allowed way; a disallowed use is never kept.

- 2026-12-07 (owner ruling, written down by lane `owner-list-1`): **P1 data (International
  Center for Finance at P1: London listings, NYSE 1815-1925, St Petersburg)
  may be used for rule tests.** The owner accepts P1's terms ("supplied solely for academic
  research purposes; any commercial use or redistribution without the authorization of the
  authors and the P1's publisher is prohibited") on these conditions:
  use is non-commercial research only (fake-money rule tests; only statistics are published);
  raw files are never committed or redistributed (local cache only); every record that uses the
  data cites P1 as its source. Replaces the block of 2026-11-25 (#206: "no rule test until
  the owner decides"). The P1 lanes (data-wide-2 ranks 1 and 2, the raw NYSE 1815-1870 months)
  are queued.

- 2026-12-07 (owner ruling via the Chief of Staff, written down by lane `owner-list-1`): **a
  contact for data hosts that require one (SEC EDGAR, BLS) is a project address kept outside
  this repo.** It lives in `contact.toml` in the private folder (`private_dir` in `local.toml`),
  key `contact_email`. Code reads it from there only and fails with a clear error when the file
  or the key is missing; the value never appears in any repo file, commit, PR text, record,
  tries row, cache metadata or log (never printed). Only hosts whose access policy requires a
  contact get it; every other host still gets none. No personal address, ever.
  `local.toml.example` carries only a commented note. The lanes that waited on it
  (`insider-tell`, wide-56 M5; `strike-idleness`, Lane queue 4) are unparked.

- 2026-12-07 (owner ruling, written down by lane `owner-list-1`): **sites that refuse scripts are
  fetched by the Chief of Staff's browser agent**, through a browser, where the site's terms
  allow it; lanes never fetch those hosts themselves. Files land in a dated folder under the
  cache root (`<cache_root>/manual-2026-12-07/<source>/`, never committed) with a manifest, and
  the lanes that need them start once the manifest lists them. The list of what to fetch is in
  `next-steps.md`, "Fetch list for the CoS browser agent". Replaces "manual browser download,
  owner only".

- 2026-12-07 (desktop lead's call after the review of PR #360, built by lane `eng-dryline-1`;
  reversible by the owner): **Pre-window dry-run line: adopted in principle 2026-12-07 (#360),
  implemented (PR #376); descriptive only.** For every new single-series gate the dry run passes
  `pre=gatenull6.pre_window_check(dose, rows, shifts, ts_shift, fit_t)` to `dry_run_line`, which
  appends one sentence to the #272 line: the dose's mean over the largest-shift span before the
  first gate row against its gate-row mean (in gate-row SD), the shifted family's median t and the
  window-rotation (regime-null-1's F1: the dose rotated by k inside the gate rows' own span)
  median t beside it; a gap of 1 SD or more is marked as a shifted family that may carry the
  pre-window regime, and when the regime check is computable it says whether the shifted median
  sits on the side the post-2008 shifts favour. **Never a pass or kill condition, never changes a
  verdict**; without `pre` the line is byte-identical to the #272 line, so existing callers and
  old records are unchanged (not re-run). Why: W86's shifted family (all 40 negative, median
  -1.28) leaned because the dose sat +3.28 SD above its gate-row mean before the window and the
  shifted calendars paired it with the 2008-09 rows; inside the window (F1) the median is -0.34
  (`research/regime-null-1.md`). `pre_window_check` reproduces those three numbers exactly on
  W86 through wide53's own fit. Tests (`tests/test_gatenull6.py`) show wide53's and wide55's
  verdict code gives byte-identical results with and without the line.

- 2026-12-07 (agents' call under the owner's rule of 2026-12-07, built by lane `eng-ownvol-1`;
  answers the `own_vol_70` forward-record item of ownvol-gap-1, #357): **the reports show
  `own_vol_70`'s fixed-70% stretch apart and count its own-vol record from its first decision
  with an active sigma.** Reports only (`report.py`, `weekly.py`): the rule (`own_vol.py`, its
  fingerprint), the record branch, `report.live_results`, `state/portfolio.json` and the daily
  reconcile are unchanged. (1) Label: while the book's decisions read "no sigma yet" or
  "warm-up", its row in `scoreboard.md`, `weekly.md` and `backtest.md` is "own_vol_70 (fixed
  70%)" (weekly: "Trend at a fixed 70% (own-vol not active yet)"), with a note saying what the
  stretch is. That row is scored (return, Sharpe, drawdown) but has no deflated Sharpe, is not
  in the spread of Sharpes the other rows are deflated with, is not judged against the
  yardsticks and is not counted among the weekly page's judged strategies. (2) Record start:
  **the in-force time of the book's first decision whose reason shows an active sigma**
  ("(sigma x%, k ...)", a kept share included), not the first whole month with a sigma. From
  then on the row `own_vol_70` is the book restarted with fresh cash at that time (as the
  yardsticks are, `report.restarted`), and its yardsticks restart there too; the fixed row is
  the book's own record to the end of the day before. Everything after the start counts, a later
  decision without a sigma included (none is expected: the sigma window only moves forward). Why
  the first decision, not the first whole month: the share is set per month from a sigma that
  either exists for the whole month or not at all, so in normal running the first active
  decision is the month's first decision and the two definitions coincide; they differ only
  when a decision was missed or the code changed mid-month, and then the rule truly runs from
  that decision, so dropping its days would throw away real record for nothing (the forward
  Sharpe is a daily measure and needs no month alignment). The backtest replay over the stored
  bars (from 2024-12) is labelled fixed 70% while the book has no sigma on the last stored day
  (the replay then never had one). Tested in `tests/test_ownvol_report.py` (sigma starting
  mid-month). Counts unchanged: no try, gate or mechanism.

- 2026-12-07 (lane `eng-runner-1`, agents' call under the owner's 2026-12-07 rule; source
  change noted for the record): **the ETF bars have no fallback source any more: the P9
  fallback is removed.** Why: P9's robots.txt disallows every agent but two search
  engines, and the runner asked it on every run that found no new session at Yahoo (it answered
  Actions with a bot-check page and never served a stored row: 0 P9 lines in
  `data/sources.jsonl`; yahoo-alt-1, `docs/yahoo-alternatives.md`). A disallowed use is not kept.
  Failure policy unchanged (2026-11-25 entry, `run_daily` docstring): Yahoo failing for an ETF is
  one problem line (`SPY: all sources failed: yahoo: ...`), nothing is stored for it, the rest
  of the run goes on and the job exits 1; an empty Yahoo answer is "nothing new" and no other
  host is asked; after two missed sessions the overdue line names the stall. Yahoo itself stays
  the ETFs' only source until a replacement is decided (its robots.txt conflict is open, see
  `next-steps.md`).

- 2026-12-07 (lane `eng-runner-1`, same rule; replaces the source rules of the 2026-11-24 entry,
  "second bill-rate source"; source change noted for the record): **the cash rate comes from the
  US Treasury's Daily Treasury Bill Rates CSV (primary) and the Fed's H.15 (fallback); Yahoo
  `^IRX` is no longer asked.** Why: the Yahoo chart API's robots.txt disallows all agents.
  Treasury: `home.treasury.gov` robots.txt "Allow: /", a US government work (public domain), the
  site policy sets no reuse limit. Fed: `www.federalreserve.gov` has no robots.txt (404); the
  Board's website policy: "information on Board's website is in the public domain and may be
  copied and distributed without permission. Please cite to the Board as the source". P8 is
  not used (its terms forbid scraping and storing), nor the Data Download Program (its custom
  builder was retired 2026-11-12, its packages go 2027-03-31, the pages 2027-07-01).
  - Convention: the **bank discount rate of the 13-week (3-month) bill, in percent**, as `^IRX`
    quoted it. Treasury column "13 WEEKS BANK DISCOUNT" (not the coupon equivalent beside it);
    H.15 series `RIFSGFSM03_N.B`, "3-month Treasury bill secondary market rate, discount basis",
    from the release file `releases/h15/data/FRB_h15_xml.zip` (about 4 MB, the release's whole
    history; read as a stream, only status "A" observations). Stored as published (two
    decimals); **no conversion**.
  - Rules (`rates.fetch`): the Treasury first; H.15 only when the Treasury lacks a settled
    weekday since the newest stored rate, and only for those days; the Treasury wins a day both
    have. Problem lines as before with the roles swapped: `rates not fetched: ...` only when
    neither answered; a session missing before the newest stored row while H.15 failed is said
    ("a holiday, or a gap that stays"). Store format, settling, append-only and the per-row
    source log (`"source":"treasury"` or `"h15"`) unchanged. Stored rows are never rewritten:
    the record's `rates.csv` is Yahoo `^IRX` to 2026-12-04 (plus two Treasury days, 2025-01-09
    and 2026-04-03) and Treasury/H.15 from the next session on.
  - How the series agree (stored `^IRX` rows read from `paper-trail` as they are, no new Yahoo
    request; Treasury CSVs 2024-2026 and the H.15 zip fetched 2026-12-07):

    | a minus b | days (2024-12-11 to 2026-12-03) | mean | median | SD | largest | within 0.03 | within 0.05 |
    |---|---|---|---|---|---|---|---|
    | stored `^IRX` minus Treasury 13-wk discount | 492 | -0.0127 | -0.0100 | 0.0096 | 0.080 | 93.9% | 99.4% |
    | stored `^IRX` minus H.15 3-month discount | 492 | -0.0127 | -0.0100 | 0.0096 | 0.080 | 93.9% | 99.4% |
    | Treasury minus H.15 | 494 | 0 | 0 | 0 | 0 | 100% | 100% |
    | stored `^IRX` minus Treasury coupon equivalent | 492 | -0.106 | -0.105 | 0.014 | 0.190 | 0% | 0% |

    Level difference recorded: the new series sits **about 0.013 percentage points above**
    `^IRX` (last 30 common days: 0.016), i.e. idle cash earns about 1.3 basis points a year
    more from the switch on; small against every other assumption in the cash rate. The two new
    sources are the same quotes (identical on every common day), so which one fills a day does
    not matter. Days only `^IRX` had: Columbus and Veterans Day (bond market closed) and
    2026-12-04 (Treasury and H.15 not yet published on 2026-12-07 at 21:00 UTC: both can lag a
    business day or more; the gym carries the last rate forward meanwhile). Days only the
    Treasury has: bond-market sessions with the stock market closed (2025-01-09, 2026-04-03).

- 2026-12-07 (agents' call, owner rule 2026-12-07; lane `eng-divwire-1`): **dividend
  corrections, and the distribution check in the daily run.**
  (1) The record is written only by the runner. A distribution its source never gives (TLT's
  2026-12-01 ex-date: Yahoo's answer lacked it) is corrected by a row in
  `corrections/dividends.csv` on `main`
  (`symbol,ex_date,amount,pay_date,source,accessed,reason`), added through a reviewed PR like any
  code. How to add one: verify the amount, ex-date and pay date from a source whose robots.txt
  AND terms allow the way it is read (owner rule 2026-12-07): the issuer's published data, read
  by script only where its terms allow scripts, else by the CoS browser agent where they allow
  that (next-steps "Fetch list for the CoS browser agent"); never from a copy someone fetched by
  script against the terms; a row lands only once its figure is confirmed that way. Put the
  source's URL in `source` and the date read in `accessed`, run
  `uv run pytest tests/test_divwire.py`, and do the daily dry run on a local copy of
  `paper-trail` to show the row and the score changes.
  The next daily run (`grimstrade.corrections`) applies each row once: stored if the record has no
  row for that day and it passes the fetched rows' checks (`data.dividend_problem`); not stored if
  a row for that day exists (a stored row is never rewritten; a wrong stored amount stays and is
  only noted) or a check refuses it (also a problem line); waits while its ex-date is after the
  newest stored bar. Each applied row, stored or not, gets one dated line in the append-only
  `ledger/corrections.jsonl` (run time, row, source, outcome), checked like the other ledger
  files; a row with such a line is never applied again, so a correction cannot be applied twice.
  The runner's own fetch runs first, so a source that lists the day the same night
  wins and the correction is noted "not stored". Why not a hand commit to `paper-trail`: only the
  runner writes the record, so every row in it comes from code reviewed on `main`, and the note
  dates when the row went in (it pays out from its ex-date in every replay, as a late-fetched
  row would; strategies do not see distributions, so no decision changes). First use: TLT
  2026-12-01, 0.325283 per share, all income, record date 2026-12-01, pay date 2026-12-04, from
  the issuer's distribution table on its TLT product page, read on 2026-12-08 05:44 UTC by the
  Chief of Staff's browser agent, by eye, with no scraping or automated download (owner ruling
  2026-12-07: sites that refuse scripts are read through the browser agent). No allowed scripted
  source existed: BlackRock's terms forbid automated access; Nasdaq's quote API and Data Link are
  disallowed by robots.txt; the P2 account's licence forbids redistribution and feeding its
  data to AI tools; no US press release was found, and SEC filings show fund distributions only
  in the periodic reports, months later. The figure had first been read from a copy of the issuer
  page fetched by script, which was not an allowed use; that copy is deleted and is not the
  source. In the dry run of 2026-12-08 the row raises `sixty_forty` by 15.60 USD (+0.16%),
  `risk_parity` 12.57 (+0.14%), `equal_weight` 3.63 (+0.04%), no other book (`own_vol_70`'s
  yardstick column stays "-" until its own-vol record starts, #396).
  (2) The daily run calls `grimstrade.divcheck` (ex `scripts/check-distributions.py`, which
  stays as its command line) after the distributions and corrections are stored, and prints
  `WARNING distribution check: ...` (missing month, off-window row, a paying ETF with at least 4
  stored distributions it cannot check, or a record it cannot read) or `NOTE distribution
  check: ...` (a young ETF, fewer than 4 stored: exit 3 expected) lines and a summary line with
  the command line's exit code; on Actions each warning is also a `::warning::` annotation.
  Never a problem line, never a stop: the run's exit code does not depend on it. Why not a
  problem line: a missing distribution is fixed by a correction, not by the next run, and a red
  run every night until then would hide real source failures.

- 2026-12-07 (lead's call after the review of PR #348, written down by lane `panel-power-1`;
  reversible by the owner): **every new panel gate card states its design's minimum detectable
  effect** from one PS run of `research/lib/panelpower1.py` (planted lag-0 slope on shared-phase
  surrogates of the gate's own dose, nested S 1,000; the partial R^2 at which the full panel rule
  reaches 50% and 80% power, and its pass rate at r = 1%). **Descriptive only: no pass or kill
  condition, never changes a verdict**; old records are not re-scored. Why: on W39 / W55 / W56 /
  W53 the full rule passes 54.5 / 43.2 / 31.5 / 35.8% at partial R^2 1% (MDE at 80% power
  1.8-3.8%), so a fail reads as "no effect above the MDE", not "no effect"
  (`research/panel-power-1.md`). #284's proposal 2 (shifted + S rank) is **not adopted**; a
  size-matched check against the full rule is queued first.

- 2026-12-07 (desktop lead's call, built by lane `eng-ci-3`; reversible by the owner): **the
  daily count keys a misshapen tries row on its whole line.** A `research/tries.md` row with more
  cells than its table's header (eleven), and a register row whose `line` has more than eleven,
  gets its whole stripped line as its variant in `ledger._visible_research`, so two distinct
  misshapen rows are never merged; well-formed rows, and rows with fewer cells, keep their
  (idea, variant) exactly. "More cells than the header", not the literal "not eleven" (lead's
  call): a bar can only add cells, every misshapen row on record (13 or 15 cells) is covered, so
  on real data both rules give the same keys, and narrower test tables keep theirs.
  Why: a literal `|` inside a cell cut the Variant cell at the bar, and fourteen panel-tdrop-1
  rows equal up to it counted as ONE try (eng-rows-1). Strict direction. On 2026-12-07 the count
  over every branch with the record's floor rose by 30, the stable figure (absolute counts depend
  on the refs present): +27 visible keys, all panel-tdrop-1 (28 distinct whole lines replace one
  cut key; cycle-sync and panel-dk-size-1 swap one key for one), plus the three old cut keys,
  which stay in the append-only `ledger/research_tries.jsonl` on `paper-trail` and keep counting
  (lead's call: a small over-count accepted rather than editing the record). Thirteen of the 28
  lines are the 22:30 re-logs of 22:08 rows: a misshapen row's key includes its time cell, so they
  count twice, as the register (which counts by line hash) does too. The register's own ids, N
  and the bar are unchanged. Rows stay as logged.

- 2026-12-02 (lead decision after the review of PR #284, written down by lane `panel-dk-size-1`;
  reversible by the owner): **for panel gates (cross-country panels with a Driscoll-Kraay t)
  whose cards are committed after #284 is merged; cards committed earlier are old records and are
  not re-scored**: (1) the card shows the true t as a percentile of a shared-phase surrogate (S)
  null of the gate's own dose (`research/lib/paneldksize1.py` `shared_phase`, 1,000 draws: each
  market's values kept, Fourier phases shifted by one random phase per frequency common to all
  markets, demeaned by period) beside the DK t, descriptive; (2) **an extra kill condition**: the
  true |t| must also exceed that S null's 95% |t| quantile, on the predicted side. **Kill-only:
  it can only remove passes, never add one**; every other condition of the gate stays. Open,
  untested and not adopted: S surrogates replacing the per-market IAAFT family as a gating family
  (#284's proposal 2). Why: under S nulls of their own doses the panel gates' DK t is past |2| in
  6-35% of draws (33% W53, 35% W56) and the full "both" rule passed falsely about 10% of the time
  for W53's and W56's doses (line 5.9%), because neither the shifted calendars nor the per-market
  IAAFT family keeps the dose's real cross-market timing (`research/panel-dk-size-1.md`). W53, the
  only past panel pass (killed by R53), would have failed (|t| 2.71 against 3.47). Power of the
  threshold is not measured.

- 2026-12-02 (run lead 2's call after the review of PR #272, written down by lane `gate-null-6`;
  adopted without owner review because nobody was available, the owner may reverse it): **a
  regime-shift line in the dry run of every new single-series gate** (gates whose cards are
  committed after #272 is merged; cards committed earlier are old records and are not re-run), as
  gate-null-4 (#248) suggested and gate-null-6 built (`research/gate-null-6.md`, Part B). The dry
  run prints `research/lib/gatenull6.py` `dry_run_line(gid, regime_flag(dates, dose, y, sign),
  sign)`: the dose's and the outcome's post-2008 mean shift on the gate rows (in SD, cut
  2009-01-01), r_break, the sign those shifts alone favour, and FLAG when the predicted sign is the
  favoured one (|Delta_x| >= 0.25, |Delta_y| >= 0.10; n/a with fewer than 24 rows a side); the
  record shows the line next to the verdict. **Descriptive only: it never changes a verdict**; the
  gate's verdict rules are unchanged, and the line is not a kill or a pass condition. Why:
  gate-null-4 measured that a slow monthly dose whose post-2008 shift agrees with the outcome's
  gets about 2-3x the nominal false-pass rate on that sign only, and no remedy met the size and
  power bar; the line lets a reader see at once whether a gate sits on the easy side. Over 18
  computable old gates it flags six (W26, W29, W33, W35, W44, W49), all failed; the kill-only passes
  W32 and W36 are not flagged.

- 2026-12-02 (run lead 2's call, written down by lane `conventions-1`; adopted without owner review
  because nobody was available, the owner may reverse it): **a k convention for own-vol books, the
  default for cards committed after this entry is merged (2026-12-02, about 18:00 UTC); cards
  committed earlier, including calm-drag-2's (#269), are old records**, as kfair-1 proposed
  (`research/kfair-1.md`, PR #267). (1) Headline numbers of an own-vol style book use **rule X**: k
  re-solved at the first step of each calendar month from the book's own earlier sigmas only, one
  year of warm-up at the target share (`research/lib/kfair1.py`, `expanding_k_x`; works on day grids
  and session data). A rule-C k (one k solved over the whole scored window) is never quoted as
  achievable. (2) **Never mix k rules inside a compared pair**: both books get the same rule and
  target, and a rule-C book is never compared with a book that is tradable as it stands
  (`own_vol_70`, ACI): the other side uses rule X. (3) **A crash, drawdown or breach condition
  carries an exposure statement on the card**: judged per unit of mean share, or with a labelled
  rule-C run as a secondary check for that condition only. (4) **A count condition (K4-style)
  carries a margin or reports the count under both k rules.** Why: rule C flatters a book's own
  Sharpe by +0.03 to +0.06 on the six (about 2 SE) and a mixed-rule difference by 0.035-0.047,
  always toward the rule-C side; same-rule differences move by at most 0.026; rule X lets the
  realised share drift (0.62-0.80 at targets 0.66-0.70), which moves crash conditions; one count
  verdict (fastcap-stocks-1 K4, 8 vs 9 of 23) turned on the k rule alone. No old record is
  re-scored: past verdicts stand as written, with kfair-1's table as their note.

- 2026-12-02 (run lead 2's call, written down by lane `conventions-1`; adopted without owner review
  because nobody was available, the owner may reverse it): **a descriptive diagnostic beside every
  new 21-market panel gate** (gates whose cards are committed after this entry is merged, 2026-12-02
  about 18:00 UTC; cards committed earlier are old records), as panel-episodes-1 suggested
  (`research/panel-episodes-1.md`, PR #262). A gate with an earlier-dose ("shifted") null on
  `hhcredit1`'s design shows, next to its verdict, (1) the within-market rho_k for each shift k
  beside t_k and (2) a "drop Japan 1990-98" cell (true t and shifted median with JP's outcome years
  1990-1998 left out): `research/lib/panelnull.py`, `diagnostic_block`, returns both. Any future
  "without 2008-2010" cell also shows the random pseudo-episode benchmark
  (`panelnull.pseudo_episodes`, Lane queue 14(f)). **Descriptive only: it never changes a verdict**;
  the gate's verdict rules are unchanged, and the diagnostic is not a kill or a pass condition. New
  gates only; W53-W56 are not re-run. Why: one episode (Japan's 1990s bust) carried a third to a
  half of the shifted nulls' lean in W53-W55, and the within-market rho_k is the version that
  matches the market-dummy regression, so a reader can see at once whether a lean or a true t rests
  on one bust.

- 2026-12-02 (run lead's call, the owner may reverse; applied first by lane `patent-gate-1`,
  W50 `patent-surge`): **a fixed, conservative release lag may stand in for missing as-known
  vintages, for annual count series that are not revised in substance.** For P8's patent release (P14 data)
  (US utility patents by country of first inventor, annual 1992-2020; P8's vintage first vintage is
  2021-03-19 for the whole history, so no vintages exist): the count for year t is usable from
  **1 July of year t+1** (wider than the ~3-month lag the first vintage suggests); a robustness
  row uses 1 January t+2. Why: grants are public weekly in the Official Gazette and annual
  counts are aggregates of dated grants, so the only risk is later reclassification, which a
  lane must check against older published tables before its gate. patent-gate-1 could not:
  no older USPTO table was reachable from this machine (`research/patent-gate-1.md`), so for
  W50 the convention is an unverified assumption. Not a general licence: a series with substantive
  revisions (macro aggregates, anything benchmarked) still needs vintages.

- 2026-11-25 (lane `registry-moments-1`; before any freeze, the registry holds no line): two
  follow-ups to `registry-lrv-1`. (1) **A line is sized with an upper value of the measured
  lrv, not its estimate.** `measure_lrv` keeps the estimate (ratio / c) as `point` and sets
  `lrv` = max(1, point nu / chi2_nu(1 - `LRV_LEVEL`)), nu = 1.5 / b from `_ref` (the verdict's
  fixed-b degrees of freedom), Wilson-Hilferty quantile (`lrv_upper`); with no lags `lrv` is 1.
  `LRV_LEVEL` = 0.65, sized by a deterministic simulation (`research/registrymoments1.py`,
  numpy PCG64 from SeedSequence per cell): the smallest level on a 0.05 grid at which the
  expected power, averaged over the train record's measurement noise, reaches the plan's 0.80
  in every weekly AR(1) cell (phi 0, 0.2, 1/3, 0.5, 0.6; five and ten years; 4,000 records).
  With the point estimate it was 0.70-0.77 for every dependent cell (a power target met only
  on average across lines, the review of #200); with 0.65 it is 0.81-0.84. The level is a
  tuning value, not a coverage (the value is below the truth in 35-39% of records). The
  intended effect: dependent lines now wait on average 1.16-1.36 times the sample their true
  lrv needs (was 0.94-1.04 times). Why an
  upper value and not shrinkage toward a prior: shrinking pulls the high measurements down,
  which is the direction that under-sizes the dependent lines; and no prior for the next rule's
  lrv is known well enough (the store's variance ratios run 1 to 3.3). Cost: a line with no
  dependence waits about 21% (five years of train) or 12% (ten) longer than before. Sized at
  power 0.80; a plan at 0.90 is not checked. Still short: 8 events a year with strong
  dependence (0.77 at phi 0.5) and dependence slower than a year (0.57), which no noise rule
  fixes; there the caller must set a larger `lrv`. (2) **Skew and kurtosis are measured on the
  train record for `sharpe` lines** (`measure_moments`, kept under `moments_train` with the
  same sha256 as `lrv_train`). Direction: a plan whose Mertens factor k = 1 - skew sr +
  (kurtosis - 1) / 4 sr^2, at the plan's own effect, is below the measured pair's k is
  optimistic; `entry` replaces the pair by the measured one, a larger k stays, and `freeze`
  refuses a line without the measurement, from other values, or with a smaller k
  (`MomentsNotMeasured`). k, not skew and kurtosis one by one, because only k enters the sample
  and a pair can be worse in one and better in the other. No upper value for k: its sampling
  sd is 0.02-0.10 on a crash-prone weekly record (skew -1, kurtosis 6.5), a few percent of the
  sample. `mean` (sized by `sd`) and `win_rate` (exact sign test) measure no moments; `Plan`
  now refuses a raw kurtosis below 1 + skew^2 (impossible). Old lines without the new fields
  read and score as before (skew 0, kurtosis 3, lrv 1). The daily runner does not import
  `grimstrade.forward`.

- 2026-11-25 (lane `runner-faults-2`, fixing PR #161's open findings): how the daily run
  treats a source answer that is data but cannot all be stored. (1) A crypto answer that leaves
  out a day (it starts after the day after the newest stored bar, or skips a day inside) is not
  used while the next source may have the day (`sources.skipped_day`, `fetch_from`): BTC/ETH go
  to Coinbase when Kraken lacks a day. Only if no source has an unbroken answer is the first
  broken one taken, as before: the days before the hole are stored and the rest is a problem
  line (the store can never hold a crypto gap). The bars stored then come from Coinbase
  (`data/sources.jsonl` says so); Kraken's own hole still shows as "kraken lists no such day"
  in the revision check. Trade-off on a first run (nothing stored yet): only a gap inside an
  answer counts, but a Kraken hole there sends the run to Coinbase, which serves about 300 days
  instead of Kraken's 700. (2) An answer that lists one day twice with different numbers is
  **refused** (`check_sane`: like a nonsense bar, the next source is asked; if every source
  does it, nothing is stored and it is one "all sources failed" line). Why refuse rather than
  store one version and log the other: stored rows are never rewritten, so a wrong pick stays
  for good, and nothing in the answer says which version is right (first, last, or neither);
  the answer contradicts itself, so the rest of it is not trusted either. A refused fetch costs
  one day's delay at worst (the next run asks again; the overdue line names it), a wrong row
  costs the record. But a source that keeps sending the same twin every day (with the other
  source down) stalls that symbol until a person acts; the daily problem line and then the
  overdue line show it. The same bar listed twice is harmless and stored once, as before. (3) A
  cash-rate session with no row before the newest stored one, while the Treasury request
  failed, is a problem line ("a holiday, or a gap that stays"): with the Treasury down a
  holiday and a hole in Yahoo's answer look the same, and the gap would otherwise be silent.
  (4) All fetching in one run is capped at `run_daily.FETCH_CAP` = 600 s (`--fetch-cap
  SECONDS`; `sources.Budget`): later calls fail without being sent, as problem lines, and the
  run still decides on what is stored, instead of the 20-minute job timeout killing it between
  the bars and the decisions. The runner's requests (`sources.runner_get`, the default of
  `run_daily.run`) also get `sources.REQUEST_CAP` = 90 s each for the body: `http_get(cap=...)`
  reads with `read1` (returns as soon as some bytes arrive) and checks the time between reads,
  so a body trickled byte by byte stops at the cap plus at most one socket timeout (30 s, if
  the server then goes silent). `urlopen`'s 30 s timeout alone is per socket operation, so a
  trickled body was unbounded. Not covered: a server trickling the status line or headers
  (only the per-operation socket timeout applies there; the overall cap stops further calls).
  Scripts and the intraday step call `http_get` without a cap, as before (large downloads). A
  body that ends before its Content-Length still raises `IncompleteRead`, as `read()` did (with
  or without a cap): a CSV cut inside its newest row must never pass as data. A normal run
  fetches in well under a minute.

- 2026-11-25 (lane `registry-lrv-1`; before any freeze, the registry holds no line): the
  forward registry measures `lrv` on the train record at every freeze instead of assuming it.
  `forward.measure_lrv(train, per_year)`: Bartlett long-run variance at the verdict's own lag
  rule (`lag(n, per_year)`, one year) over the sample variance, divided by the fixed-b mean
  factor c = 1 - b + b^2 / 3 that the verdict's p-value already assumes (`_ref`; at five years
  of weekly bars c = 0.81, so the raw ratio would understate the truth by about a fifth and
  under-size the sample), floored at 1. A record shorter than a year of lags needs (4 (round(
  per_year) - 1) values) is refused rather than measured with fewer lags. `entry(...,
  train=...)` keeps the measurement under `lrv_train` (n, lags, raw ratio, c, lrv, sha256 of
  the values, so anyone with the record can re-check it) and sizes `min_sample` with
  `lrv` = max(plan's lrv, measured); `freeze(..., train=...)` re-measures and refuses a `mean`
  or `sharpe` line that lacks it, was measured on other values, or carries a smaller `lrv`
  (`LrvNotMeasured`). **Caller-supplied lrv: allowed only at or above the measurement.** A
  larger value stays (dependence longer than a year, which a one-year window cannot see:
  forward-se-1's 104-week blocks rejected 6.5% at 10 years); a smaller one is raised to the
  measurement in `entry`, and a line edited down is refused at `freeze`. Why not refuse the
  smaller value in `entry`: the plan's default 1.0 cannot be told from an explicit 1.0, and
  raising it is the point; the line shows both numbers. `win_rate` (exact sign test) does not
  use `lrv`, so it needs no train record. Proposals (`candidates.jsonl`, no train values) keep
  their lrv-1 numbers and are marked not frozen; their real samples are known only at freeze.
  Old lines without `lrv` read as 1. The daily runner does not import `grimstrade.forward`.

- 2026-11-25 (lane `reconcile-reuse-1`, review of #153): the daily reconcile takes each
  day's cash rate and its interest from `gym.cash_rate` and `gym.interest` instead of its own
  copies, so a deliberate change to the rate lookup (carry forward, floor at 0) or the day count
  (rate / 365) cannot make every run report problems. Which days accrue (from the first
  decision's day, the marked day not yet) and the rest of the rebuild (fills, distributions,
  costs) stay re-derived in `reconcile.py`, so it still checks the gym's event loop. The cost is
  that a bug in those two small functions would no longer be seen by reconcile; both are
  tested in `test_cash_interest.py` (`cash_rate` directly, `interest` through the replay).
  No behaviour change: `tests/test_reconcile_pin.py` pins the rebuilt state to the bit, taken
  before the change, and a daily dry run on a copy of `paper-trail` still reports 0 problems.

- 2026-11-25 (lane `forward-se-1`; fixed before any live verdict: the forward registry holds no
  frozen line): the forward registry's `mean` and `sharpe` verdicts use a dependence-robust
  standard error. Rule (`forward.hac_t`, `forward.lag`, recorded as `"se": "bartlett-1y"` on each
  new line): Bartlett (Newey-West) long-run variance with L = min(round(per_year) - 1, n // 4)
  lags, i.e. one year of observations (51 for weekly bars, 7 for 8 events a year), scaled by
  n / (n - 1); p from Student-t with nu = 1.5 / b after scaling T by sqrt(1 - b + b^2 / 3),
  b = (L + 1) / n (fixed-b, Kiefer and Vogelsang 2005, bandwidth M = L + 1; the approximation's
  97.5% critical value is within 1% of theirs, and its 95% one within 1.2%, at b <= 0.1, and
  conservative at b = 0.25); with L = 0 it is the ordinary t-test. `sharpe` tests with the same
  T (Lo 2002 at the null Sharpe 0). `min_sample` uses that test's critical value at n and a new
  plan field `lrv` (long-run variance ratio assumed true, at least 1, default 1; measure it on
  the train record at each freeze). `win_rate` keeps its exact sign test. Why one year, fixed:
  the store's dependence shows at 52 weeks (variance ratio median 1.34, `tsmom12` 3.3;
  evalue-forward-1), a data-driven bandwidth would choose about 5 lags at 10 years of weekly
  data and miss it, and a rule chosen after seeing a verdict could be chosen to pass it. A
  registration frozen before this change (none exists) keeps its recorded alpha and
  `min_sample`; only the standard error changes. The four proposals in
  `research/forward/candidates.jsonl` (not frozen) got new numbers at lrv 1: `carry-3-band@1`
  752 weeks (14.5 years, was 12.7), `fomc-bond-drift@1` 639 events (79.9, was 78.1),
  `coin-stop-0.25@1` unchanged (42), `eu-monthly-vs-weekly@1` 1732 weeks (33.3, was 31.5).
  **Card kill condition met (3 cells > 0.040); adopted anyway by the night lead as an
  improvement over the old iid test (every resampled cell falls, iid controls keep their
  level); a deviation from the card, reversible by the owner.** Measured level
  (research/forward-se-1.md): on 52-week block-resampled store nulls at nominal 2.5% it rejects
  4.3-5.8% at 10 years and 3.1-3.6% at 100 years for a book against `tsmom12` (iid SE: 6.1-6.4%
  / 4.6-4.7%), and 1.0% / 2.3% for `tsmom12` against zero (iid: 8.1% / 8.3%). The rest at 10
  years is the skewness of yearly sums (difference series median -0.3, `tsmom12` +1.8): about
  10 yearly sums make a one-sided t lopsided whatever the standard error. A 10-year forward
  verdict on a difference against `tsmom12` is therefore read as about a 5%-level test, not
  2.5%. Against zero the one-sided upper test is very conservative (0.9% above +cv against
  11.7% below -cv at 10 years), and with lrv left at 1 a trend-like book is under-powered (0.65
  instead of 0.80), so `lrv` must be measured at each freeze. The daily runner does not import
  the registry; the scoreboard is unchanged.

- 2026-11-24 (lane `reconcile-daily-1`): every daily run reconciles the record it just wrote
  (`grimstrade.reconcile`, a light permanent form of `research/reconcile-1.md`). (1) Every book,
  whole record: each fill of the replay is at the open of a stored bar of its asset, after a
  decision that counts (`ledger.in_force`), at open x (1 +/- slippage), with the tier fee; and
  `state/portfolio.json` as stored is rebuilt from those fills at the rule prices and fees, the
  stored distributions and cash rate: cash and equity to the cent, units, fill count, never below
  zero. (2) Each ledger line this run appended holds what its strategy returns on the bars stored
  now, visible at the line's time. A failure is a problem line (`ledger/problems.jsonl`, exit 1,
  the record is still committed), one per broken fill or gap, at most 3 per book and check plus
  a count; never an exception. Why: research assumes live == gym and reconcile-1 showed it once;
  without a standing check a later runner or gym bug would corrupt the record silently. It
  re-derives the rules (cost table, interest, distributions) rather than calling
  `gym.simulate`, so a rule change in the gym needs the same change here, or every run reports
  it (since `reconcile-reuse-1` the day's cash rate and its interest are the gym's own
  functions). Cost on the record of 2026-11-24: about 0.05 s.

- 2026-11-24 (lane `daily-nodev-1`): the daily job installs only the runtime dependencies
  (`uv sync --locked --no-dev`, and `uv run --no-dev` for both run steps, since a plain `uv run`
  syncs `dev` back in). Why: `grimstrade.run_daily` and `grimstrade.intraday` use only the
  standard library (pyproject `dependencies = []`), and every dev package (mypy, numpy,
  scikit-learn, gymnasium, ...) is one more way for the unattended run to fail on install. CI
  (`ci.yml`) still installs `dev` for the checks. `tests/test_daily_deps.py` keeps it true: it
  fails on any import reachable from the two entry points that is neither stdlib nor in
  `dependencies`, imports both under `python -S` (no site-packages), and checks the workflow
  flags. A runtime dependency added later goes in `dependencies`, not `dev`.

- 2026-11-24 (own-vol 70% paper book, lane `ownvol70-1`; owner-decisions C2, answered by its
  default): one new live paper book, `own_vol_70` (`src/grimstrade/strategies/own_vol.py`),
  next to the presets; no live strategy changed. What: `tsmom12` (equal slots over the assets
  with a year of bars, a slot held while its 12-month return is positive, decided on Fridays)
  times a monthly share min(1, k / sigma), the rest in cash. sigma = `tsmom12`'s own volatility
  over the 52 complete weeks before the month; k solves mean(min(1, k / sigma_m)) = 70% over
  every monthly sigma known by the month's 1st (expanding window); share 70% until 24 sigmas
  exist or while the month's sigma is unknown; a sigma of 0 keeps the previous share; capped at
  100% (no leverage). This is exactly the no-look-ahead rule of risk-menu-3 (PR #110,
  `research/cards/risk-menu-3.md`, `research/lib/riskmenu3_run.py` `vt_expanding`); tests check
  the Friday weights, sigma and monthly share against that code on a fixture. Why: C2's default
  ("keep the presets, add one own-vol 70% book, no-look-ahead form"); the research form with
  look-ahead (k fitted on the whole window) is not used. Not an edge: on 1994-2025 its Sharpe
  lead over `tsmom12` (+0.10) is about one paired SE; it is a risk level (2007-2025: realised
  share 0.61, worst loss 15.7% against 24.6% for `tsmom12` at a fixed 70%,
  `research/risk-menu.md`).
  - Start window (assumption): the stored bars begin 2024-12, so the book's own sigma first
    exists for 2027-01 and the 24-sigma warm-up would hold it at a fixed 70% until about 2029,
    which would make it C2's option 2, not 3. So the expanding window starts with the research
    run's 362 monthly sigmas 1995-03..2025-10 (`PRIOR`, from `research/lib/ownvol_prior.py`,
    rounded to 6 decimals; k on them 0.083779, `vt_expanding`'s own last k on this checkout; the
    0.083859 risk-menu-3 printed predates the fee-tier and dividend gym changes). All of them
    come from bars that closed before 2025-11, so no decision sees past itself. Until 2027-01
    the book holds `tsmom12` at 70% ("no sigma yet"); from then the live sigmas join the window.
  - Small differences from the research harness: the live sigma uses close-to-close returns of
    the stored bars, without costs or the T-bill rate (the research sleeve was costed, measured
    over bills, on dividend-adjusted prices); a month's share is used from the first decision
    dated in that month, its date being the day of the latest close it sees (the harness's
    `View.today`): the late run due on the month's last day (02:00-06:13 UTC on the 1st, entry
    below) already uses the new share; a Friday's weights count once its ETF close is stored, so
    the late run due Thursday keeps the week before's (tests cover both); between resets the gym
    holds share x weights (1% band) instead of letting the share drift.
- 2026-11-24 (second bill-rate source; #61 open question 3, decisions-1 A2c; **source rules
  replaced 2026-12-07**: Treasury primary, H.15 fallback, no Yahoo, see that entry): The cash rate gets
  a fallback: the US Treasury's Daily Treasury Bill Rates (home.treasury.gov, keyless, public
  domain, one CSV per year: `daily-treasury-rates.csv/<year>/all?type=daily_treasury_bill_rates`),
  column "13 WEEKS BANK DISCOUNT". The bank discount rate, not the coupon-equivalent column
  beside it, because that is what `^IRX` quotes (the cash-interest entry below relies on the
  discount rate being the cautious side). Rules (`rates.fetch`):
  - Yahoo `^IRX` stays primary. The Treasury is asked only when Yahoo's answer lacks a settled
    weekday since the newest stored rate (Yahoo down or late, or a holiday), and fills only the
    days Yahoo lacks; for a day both have, Yahoo's rate is stored. Same settling and append-only
    rules as before; a stored row is never replaced by the other source's rate.
  - The store keeps its format (`date,rate,seen`; no new column, so no stored row or header is
    rewritten). Which source gave each stored row goes in `data/sources.jsonl`, one line per run
    and run of consecutive rows from one source, `"symbol":"rates"`, `"source":"yahoo"` or
    `"treasury"`. Rows stored before this change have no line there: all of them are Yahoo's.
  - Problem lines: only when no source answered (both failed, or Yahoo failed with nothing for
    the Treasury to fill) is it `rates not fetched: ...`, and the last rate carries forward as
    before. Yahoo failing while the Treasury answers is a stderr line only: the rate is not
    missing, and the Treasury is the official source.
  - How the two agree (fetched 2026-11-24, 721 sessions both have, 2024-01-02 to 2026-11-23):
    Yahoo minus Treasury mean -0.012 percentage points, 95% of days within 0.03, largest 0.08.
    Treasury-only days are bond-market days the stock market was closed (2025-01-09, Good Friday
    2026-04-03), so the fallback stores a rate for them too; harmless (a real rate, a weekday).
    Yahoo-only days are Columbus Day and Veterans Day (bond market closed).

- 2026-11-24 (delayed schedule, owner-decisions D1, taken by default): the daily job is
  scheduled for 22:30 UTC (`cron: "30 22 * * *"` in `.github/workflows/daily.yml`, unchanged),
  but GitHub starts scheduled runs hours late. Observed (`gh run list --workflow daily.yml`,
  all 13 scheduled runs so far, 2026-11-12 to 2026-11-24): every one started the next UTC day,
  between 02:01 and 06:13 UTC; 12 of the 13 between 02:01 and 04:41 (earliest 02:01:45 on
  11-15, latest 04:40:42 on 11-17, then 06:13:08 on 11-24). Accepted as is; the schedule is not
  moved (moving the cron does not stop the delay). What it means:
  - No look-ahead: a live decision is stamped with the time it really ran (`now`) and counts
    from its commit (`ledger.in_force`); it sees only bars closed by then and fills at each
    asset's first open after it (DESIGN, "Timing rules"). A late run sees more, never fills
    earlier (`docs/audits/honesty-2026-11.md`, "A late run cannot cheat").
  - Which bars a run at 02:00-06:13 UTC on day D+1 (the run due D 22:30) sees and fills at:
    ETF bar D (closed 21:00 UTC on D), filled at the next ETF open (13:30 UTC on D+1 on a
    weekday), as at 22:30; crypto bar D too (closed 00:00 UTC on D+1, one bar more than a 22:30
    run sees), filled at the open of D+2 (00:00 UTC), about 18-22 hours after the decision
    instead of 1.5. In bars the crypto lag is the same as in backtests (`gym.DECIDE_AT` =
    22:30): a signal from bar d fills at the open of d+2 either way (entry of 2026-11-12). What
    differs from a backtest: the ETF leg now fills about 10.5 hours before the crypto leg
    instead of 13.5 hours after it, so an ETF buy paid for by a crypto sale waits for that sale
    (unpaid buys wait for cash, entry of 2026-11-17, audit G2) and fills at a later ETF open;
    and each live decision pairs ETF bars through D with crypto bars through D, which no 22:30
    backtest decision does. The gym is tested at both decision times
    (`tests/test_audit_gym.py`, cases `22:30` and `late-cron-03:00`).
  - The ordering holds while a run starts after 00:15 UTC (crypto bar D stored) and before
    13:30 UTC (the next ETF open). A run that ever starts on time (before 00:00 UTC) sees one
    crypto bar fewer and fills crypto a day earlier; a dispatched run can too. Compare the live
    record with backtests with this gap in mind; it is not a reason to rerun anything.
  - A second, crypto-only run just after 00:00 UTC stays in BACKLOG.

- 2026-11-18 (PROPOSED by lane forward-1, not yet decided by the owner): a forward-only shadow
  registry (`docs/forward-registry.md`, `src/grimstrade/forward.py`). A candidate rule is frozen
  as an append-only line in `research/forward/registry.jsonl`: sha256 of its code files,
  parameters and data source, one-sided metric, alpha, power, the effect assumed, and the minimum
  sample and years that effect needs. It counts as frozen from the commit that holds the line;
  it is scored only on bars that start after that; the verdict is read once, on exactly the
  first `min_sample` observations; a changed rule is a new id. Alpha is shared across a batch
  (four rules at 0.025 = 0.10 one-sided). Freezing a rule already counted in `research/tries.md`
  is not a new try. It runs as a separate offline command, never in the daily runner. Why:
  published effects vanished after publication three times in one night, held-out years are
  spent, and several candidates can only be judged on the future. Proposed first batch (not
  frozen): `carry-3-band@1` (~13 years needed), `fomc-bond-drift@1` (~78), `coin-stop-0.25@1`
  (~26), `eu-monthly-vs-weekly@1` (~32). Owner: adopt, and freeze which?

- 2026-11-18 (cash interest): Idle cash earns the 13-week US Treasury bill rate. Why: the gym
  paid nothing on cash, while a real account can park cash in T-bills (or a T-bill fund) and
  every backtest in the literature credits it; a book that sits in cash (e.g. trend models out
  of trend) looked worse than it would be. The rules, the same for the live record and backtests
  (`gym.simulate(rates=...)` is the one place interest is computed):
  - Rate (sources since 2026-12-07: the Treasury and H.15, same convention; entry of that day):
    Yahoo's `^IRX` daily close (keyless, the same chart API as the ETF bars), the 13-week
    bill's discount rate in percent, used as an annual rate. A discount rate is a little below
    the bill's true yield (about 0.1 percentage point at 4%), which roughly pays for a T-bill
    fund's fee: the cautious side. A rate below zero is used as zero (US brokers and bill funds
    don't charge on cash).
  - Accrual: every calendar day (weekends and holidays too), on the cash held at the end of the
    UTC day, at rate / 365 (the repo's 365-day convention), credited into cash when the replay
    moves past that day, so it compounds daily. The last day of a replay (possibly still open)
    is credited by the next run. Interest is credited only once a strategy has a decision.
  - No look-ahead: the rate for day d is the newest rate known at d 00:00 UTC. A rate is known
    from its session's close (`data.close_time` for an ETF day, 21:00 UTC) in backtests, and in
    the live record from the later of that and the time the row was stored (`seen`), the way a
    decision counts from its commit (`ledger.in_force`). So the live record earns interest only
    from the day after the first run with this code; nothing earlier changes there.
  - Missing data: the last known rate carries forward (holidays, a failed fetch). Before the
    first known rate: no interest. A failed fetch is a problem line on every run until it works.
  - Negative cash (only float dust; the gym never borrows) is charged at the same rate, never
    credited.
  - Store: `data/rates.csv` (`date,rate,seen`) on the record branch, append-only like the bars:
    rows are only appended for sessions that closed at least 15 minutes ago, never rewritten.
    The first run fills it from the first stored bar (for the backtest report); `check_record`
    refuses rows no run writes (dates out of order, a weekend, a rate outside -5..30%, stored
    before its session closed or after now).
  - Sharpe is now measured above the cash rate the gym pays (the zero risk-free rate of
    2026-11-11 stays where no rate is passed). Without this a strategy that only holds cash
    would show a huge Sharpe from interest with almost no variance. Total return, drawdown and
    equity include the interest.
  Every score is replayed each run, so this changes backtests once (research train period
  1994-2025, `tsmom12` and `sixty_forty`: see PR `cash-interest`); no ledger line, bar or other
  stored row changes. Not modelled: a broker's spread below the bill rate (Interactive Brokers
  pays the benchmark minus 0.5% and nothing on the first 10,000 USD; a T-bill fund avoids that),
  and margin interest (the gym never borrows).

- 2026-11-18 (crypto fee tiers, replaces the flat 0.60% of audit G3): A crypto fill pays Kraken
  Pro's spot taker fee for the strategy's crypto volume in the 30 days before the fill (fills at
  the same open not counted). Each strategy is its own account; ETF trades are elsewhere and
  do not count. Schedule (kraken.com/pro/fees, read 2026-11-18, same as on 2026-11-12), 30-day
  spot volume in USD -> taker: 0 -> 0.80%, 2,500 -> 0.60%, 10,000 -> 0.38%, 25,000 -> 0.35%,
  50,000 -> 0.30%, 100,000 -> 0.25%, 250,000 -> 0.22%, 500,000 -> 0.20%, 1M -> 0.18%, 2.5M ->
  0.15%, 5M -> 0.12%, 10M -> 0.10% (and lower above 50M; all in `gym.KRAKEN_TAKER`). Not
  modelled: the page's 0.02% discount on "selected pairs" (it does not say whether BTC/USD and
  ETH/USD are among them; leaving it out charges more, the cautious side) and reaching a tier
  through assets held or futures volume (out of reach at 10,000 USD). Kraken's public
  `AssetPairs` endpoint lists empty fee tables now, so the page is the source. Why: the flat
  0.60% was the tier of the busiest live crypto strategy; a 10,000 USD account's tier really
  moves with what it trades: its first purchase pays 0.80%, and one that turns its crypto over
  about twice a month pays 0.38%. Every score is replayed with this table, so past results
  change once (record to 2026-11-17: `buy_hold_btc` live -17 USD, `equal_weight` -7,
  `risk_parity` and `xs_momentum` -3; backtests: `crypto_mean_reversion` +3.8% (it trades
  often enough for 0.38%), `equal_weight` -0.5%, `buy_hold_btc` -0.2%). Change the table only
  with a new entry here, giving the date the page was read.

- 2026-11-17 (audit G2): An unpaid buy waits for cash. Two rules in `gym._execute`, the same for
  live and backtests. (a) A buy the cash cannot fully pay for at its open stays pending with its
  target weight and is tried again at that asset's next open (re-sized to the equity then, band
  applied, buying only, never turned into a sell), until it fills or a newer decision of the
  same strategy replaces it. (b) At an open, when the decision's buys still pending and outside
  the band (any asset, at the latest known prices) need more than the cash on hand, every asset
  opening then that is above its target is sold down to it, even inside the 1% band. Why: each
  asset filled once at its next open and the rest was dropped. Crypto opens at 00:00 UTC, the
  ETFs at 13:30, so a switch from an ETF to crypto sat in cash until a later decision, and a
  fully invested `equal_weight` could never top up crypto that fell 1-1.6% behind: the buy found
  no cash and each ETF, alone inside the band, was never sold (health check 2026-11-17). Rule
  (b) is what a rebalancer does (sell to fund buys); with the live cron late (decision about
  03:00 UTC, ETFs open first) it is what makes the top-up happen at all. No look-ahead: every
  fill is still at an open after the decision, and a waiting buy fills at an open after the cash
  arrived. The record is not touched: every score is replayed from the ledger and the bars on
  each run, so past results change once, at the first run with this code (on the record to
  2026-11-17: `equal_weight` live +1.78 USD, `xs_momentum` +1.58, others unchanged; 700-day
  backtests of `equal_weight` -0.6% from more crypto top-ups and their fees). Not chosen:
  netting a decision into one batch at the first open (would fill ETFs at a crypto time).

- 2026-11-17 (audit G4): ETF distributions are paid into the gym as cash, on the ex-date, at
  that day's open, on the units held before the open (a unit sold at that open is paid, one
  bought there is not). Source: Yahoo's chart API with `events=div` (keyless, the same host as
  the bars; amounts per unit, split-adjusted like its prices). Stored append-only in
  `data/dividends.csv` (`symbol,ex_date,amount`) on the record branch; each daily run asks for
  the whole stored span of each ETF and appends what is new, so a failed or late answer is
  caught up next run (a failure is still a problem line). Refused, and a problem line: an
  ex-date with no stored session on and before it, an amount over 10% of the previous close.
  `check_record` refuses rows no run writes (a second payout for one day, a crypto symbol, a
  bad day or amount). Why the ex-date, not the pay date: the raw price drops at the ex-date's
  open, so paying then keeps a holder's equity whole on the day the drop shows; Yahoo gives no
  pay date. The price: the cash is spendable early (TLT and QQQ pay about a week after, SPY
  about six weeks after), at most one quarterly payout (about 0.3% of the position) a few
  weeks early, which is far smaller than the 1-4% a year missing before. The cash is not
  reinvested by itself: it sits in cash until the strategy's next decision buys back to target
  (band applied), as for a real account without automatic reinvestment. Meanwhile it earns the
  cash rate like any cash (since 2026-11-18, cash interest). Strategies do not see dividends (they decide on raw bars as before). Every score is
  replayed from the stored record each run, so stored payouts change past backtests once (700
  days to 2026-11-17: buy-and-hold SPY +2.1%, 60/40 +4.9%, equal weight +2.4%); the live
  record had no ex-date yet (it began 2026-11-11).

- 2026-11-13 (ingest 2): The finer data the daily job now collects (`grimstrade.intraday`:
  Coinbase 1-hour BTC-USD/ETH-USD, Yahoo 1-hour SPY/QQQ/GLD/TLT, Kraken Futures funding
  PF_XBTUSD/PF_ETHUSD) is **not published**: none of it goes on `paper-trail`. Terms read
  2026-11-13: Kraken Global Terms (last updated 2026-11-06) section 8 allows its content "only for
  your own benefit" and section 9 forbids to "distribute" or "make available to any third party";
  Yahoo's terms forbid using the services "to create any database, archive, ... data feed" and to
  "reproduce ... distribute" (OTOS 2(d)(10), 2(h)), and its API terms claim the API output;
  Coinbase's Market Data Terms of Use (they govern the Exchange market data API) answered 403 to
  our fetch, so unread, and unclear counts as no. Where it lives instead: a **GitHub Actions
  cache** of this repo, restored and re-saved under a new key (`intraday-<run>-<attempt>`) by the
  daily job after the record is pushed (four best-effort steps, `continue-on-error`). Why a
  cache: nobody outside can download it (there is no download API; only this repo's workflows
  restore it, and outside pull requests are off). Not artifacts: in a public repo anyone signed in
  to GitHub can download them, which is publishing, and they expire within 90 days. How long it
  survives: GitHub deletes a cache entry not read for 7 days and caps a repo at 10 GB; the daily
  job reads it every day and saves a full new copy (a few MB), so it lives as long as the daily
  job runs. A missed restore must not let a shorter fresh copy become the newest entry:
  `scripts/intraday-store.sh` skips the day when a store exists but did not restore. If the job
  stops for over a week the store is gone; the owner's local snapshots
  (`scripts/snapshot_rolling.py`, `docs/data-inventory.md`) are the backup. A cache can't be
  downloaded to a PC directly: reading it locally needs a manual job that encrypts it with a key
  the owner adds as a secret (not built; owner's call). Compared with the daily bars on
  `paper-trail`: those come from the same sources under the same terms but are public, permanent
  and tamper-evident in git, which the record needs (every score is recomputed from them); that
  existing practice stays the owner's call (`docs/data-sources.md`). The intraday files are not
  part of the record: nothing that trades or scores reads them (`tests/test_intraday_wiring.py`),
  so they need no tamper evidence. Yahoo's terms also frown on automated collection as such; the
  project already fetches Yahoo daily bars, so this adds no new kind of risk. The repository
  variable `INTRADAY_COLLECT=off` turns the collection off.

- 2026-11-12 (honesty audit 1, second review): What the record must look like, or the daily run
  refuses it (`run_daily.check_record`). One line of commits, never a merge; no commit dated
  before the one under it or in the future; no record file or folder that is a symbolic link;
  bar files with dates in order, no ETF bar on a weekend, no bar that has not closed. Only the
  daily job (`github-actions[bot]`) pushes to `paper-trail`, and only from the tip of `main`;
  any other push stops the next run until a person has looked and set `TRAIL_REVIEWED_UNTIL`.
  Accepted events are kept for good in `ledger/acknowledged-rewrites.txt`. Why: each of these
  was a way to show a result that never happened with every older check green. The price: one
  bad push stops the record until a person acts. A stopped record beats a doubtful one.
- 2026-11-12 (honesty audit 1, G3): The crypto fee is 60 bps (was 25). Why: fills at the open are
  market orders and pay the taker fee. Kraken Pro's fee page on 2026-11-12 (as served outside
  the US) lists taker 0.80% under 2,500 USD of 30-day volume, 0.60% from 2,500, 0.38% from
  10,000, 0.35% from 25,000, 0.30% from 50,000; 25 bps is below all of them. The busiest live
  crypto strategy turns its book over about 10 times a year (about 9,000 USD a month): the
  0.60% tier. One flat number is still a simplification: slower accounts really pay 0.80%,
  faster ones 0.38% or less (replaced by volume tiers on 2026-11-18, above). Every score is recomputed with
  today's cost table, so changing it changes all past results too: change it only with a new
  entry here. If the owner would trade elsewhere, set that venue's taker fee.
- 2026-11-12 (honesty audit 1): Scoring conventions. (a) Every day in a record has a return, the
  first measured from the start cash, so a fill on the first day counts in Sharpe and drawdown.
  (b) Sharpe and turnover are annualised by the real time span (365 per year when there is a
  point every day). (c) No Sharpe is printed under 30 days; after that it carries its standard
  error. (d) `weekly.md` compares a strategy with each yardstick restarted with fresh cash at the
  strategy's own start (`report.restarted`), not with the yardstick's own curve. Why: each of the
  four made a number say more, or something else, than the record supports.
- 2026-11-12 (honesty audit 1): Stored bars are never corrected, but each run asks the
  first-choice source again for the last 5 stored days and appends every price difference to
  `data/revisions.jsonl`; the scoreboard counts them. Why: bars are stored about an hour after
  the close, before the source is final (the first stored day already differed).
- 2026-11-12 (honesty audit 1): The daily job runs only from `main`, never starts a new record
  unless started by hand with "start a new record", and first asks GitHub's activity log whether
  `paper-trail` was force-pushed, deleted or fed a back-dated commit
  (`scripts/check-trail-activity.sh`; the owner acknowledges an event with the repository
  variable `TRAIL_REVIEWED_UNTIL`). Why: nothing inside the branch can prove the branch itself
  was not replaced.
- 2026-11-12 (honesty audit 1): A decision counts from the time its commit was made, when that
  is later than its own timestamp (`ledger.in_force`, used by every score). Why: "append-only" did
  not stop a line being added afterwards with an old timestamp and filled at an open already
  known; the commit is the only evidence of when a line was written. Lines not yet committed
  (the run scoring its own fresh decisions) keep their timestamp. A decision recorded more than 30
  minutes after its timestamp is reported as late on the scoreboard. A decision is left out if a
  later line of the same strategy counts from the same moment or earlier. Commit dates can be
  forged by whoever can push, so GitHub's push log stays the outside witness (audit report, L1).
- 2026-11-12 (honesty audit 1): Ingest refuses a bar that opens more than 40% from the previous
  close (`data.MAX_GAP`) and any bar that fails `sources.check_sane`; an empty Yahoo day followed
  by priced days is an error. Why: stored rows can never be corrected, so a split, a glitch or a
  hole must be stopped and reported before it becomes permanent. Largest real gap in two stored
  years: 6%.
- 2026-11-12: Counting tries for the deflated Sharpe (N). N = strategies in `ledger/tries.jsonl`
  (benchmarks included; live strategies count before their first run) + the research lane's
  tries. Research tries = distinct (Idea, Variant) rows of any markdown table in
  `research/tries.md` (columns found by header name; every Kind counts, baselines and robustness
  runs included; a held-out run of a variant already counted is not a new try) + ideas in
  `research/ideas.md` whose Status is anything but `new` and that have no row in `tries.md`. Both
  files are unioned over the code checkout, `main` (local and remote) and every local/remote
  `research-*` branch. The daily runner appends every research try it sees (idea, variant, train
  Sharpe, time) to `ledger/research_tries.jsonl` on the record branch, and N and the Sharpes come
  from the union of that file and what is visible, so a deleted or unfetched branch cannot hide
  tries. Reports only read. Dead tries stay counted forever. Why:
  overcounting only makes us more cautious; undercounting is the dishonest direction.
  `ledger.research_tries` / `ledger.total_tries` implement it. (Revised after a Fable review
  found undercounting paths in the first version.)
- 2026-11-18 (register-1, draft PR; revises the entry above): research tries are read from the
  code checkout and every local and remote branch except `paper-trail` and symbolic refs
  (`ledger.research_refs`), no longer `main` and `research-*` only, and also from the register
  `research/register/tries.jsonl` (same row rule). Why: lanes stopped using the `research-*` name
  on 2026-11-13, so the live N stopped at 307 tries while the project had logged 2,811 (dsr-1).
  A name pattern fails silently; every branch cannot. On 2026-11-18 the widened read gives 2,829
  research tries (was 285) and 534 train Sharpes (was 78). Any branch can only raise N: the
  cautious direction.
- 2026-11-12: Deflated Sharpe inputs. Per-day Sharpe, skew and raw kurtosis of each strategy's
  daily equity returns; the variance of Sharpes across trials is the larger of 1/T (pure luck over
  T days) and the sample variance of the per-day Sharpes on the same table together with the
  research variants' logged train Sharpes (`research/tries.md`, Kind `variant`, Period `train`,
  divided by sqrt(365)). Mixing Sharpes of different lengths inflates that variance, the cautious
  direction. Shown only after 30 days. The backtest report is deflated with the same N.

- 2026-11-12: M1 classic strategies use the papers' standard parameters, never tuned on our data
  (every tuning run would be a hidden try). Where the paper doesn't fit a 6-asset, long-only,
  unlevered gym, the textbook default was picked once, here:
  - `ts_momentum` (MOP 2012): 12-month return sign, 40% vol target, EWMA vol with 60-day center
    of mass, 1/N per asset; negative signal = cash (no shorts); per-asset size capped at 1/N.
  - `xs_momentum` (J&T 1993): J=6/K=6, month-end formation, no skip week; winners = top third
    (a decile of 6 assets is empty); losers not shorted.
  - `vol_target_spy`: SPY only, Harvey et al. (2018) style: inverse vol toward a 10% target,
    re-decided daily, 21-trading-day equal-weight realized vol, capped at 100%. Not Moreira &
    Muir (2017), who scale by inverse variance of the past month, rebalance monthly and lever up
    in calm markets.
  - `risk_parity` (AFP 2012): inverse vol over the whole universe, 3-year window of daily
    returns, an asset joins after 1 year of history; unlevered (the paper levers).
  - `crypto_mean_reversion`: Connors RSI(2) < 10 (the common looser variant; the book's tested
    system uses < 5), close above 200-day SMA, exit when close above 5-day SMA, windows counted
    in daily crypto bars (calendar days); BTC and ETH, half each.
  - Vol is annualised per asset class: 365 bars/yr crypto, 252 ETFs (MOP use 261; the
    difference is under 2%). The Sharpe convention (365 days) is unchanged.
- 2026-11-12: Every strategy re-decides every day; the papers' monthly rebalancing (MOP 2012,
  AFP 2012) is not copied. The gym's 1% band is the only damping (more turnover, more whipsaw near
  a zero signal). `xs_momentum` still forms cohorts at month ends. Why: one daily decision time
  for all strategies keeps the runner simple; changing it would be a new try.
- 2026-11-12: Execution timing. Decisions run once a day, scheduled for 22:30 UTC (in practice
  GitHub starts them at about 02:00-06:15 UTC the next day: entry of 2026-11-24), and fill at
  the next open.
  Crypto daily bars close at 00:00 UTC, so a crypto signal from bar d is filled at the open of
  d+2: about one day later than Connors' close-of-signal execution. `crypto_mean_reversion` is
  therefore "RSI(2) with one-day-delayed execution"; this costs it some edge and is the honest
  version of what we can run. A second, crypto-only run just after 00:00 UTC is in BACKLOG.
  `xs_momentum` counts a month as complete only once every crypto asset has its bar for that
  month end (a Fable review caught cohorts being re-picked the next day).
- 2026-11-12: Funding-rate carry is not built in M1. A keyless source exists (Kraken Futures
  `historicalfundingrates`), but carry needs a short perpetual leg and the gym is long-only spot.
  In BACKLOG.

- 2026-11-11: Daily bot writes to the `paper-trail` branch, not `main`. Why: `main` requires PRs;
  a data-only branch keeps the record's history clean and CI quiet.
- 2026-11-11: Bars and ledger are CSV/JSONL, stdlib only. Why: diff-able in git (the tamper
  evidence), no dependencies to break the unattended runner.
- 2026-11-11: Prices are raw (not dividend-adjusted). Why: adjusted history changes
  retroactively, which breaks append-only data. Dividends are paid separately as cash since
  2026-11-17 (audit G4, above).
- 2026-11-11: Sharpe uses 365 calendar days and a zero risk-free rate. Why: crypto trades every day;
  one convention for all strategies. (Since 2026-11-18 the risk-free rate is the cash rate the
  gym pays, see "cash interest".)
- 2026-11-11: No real-money broker, ever, without the owner's explicit decision. No keys in git.
- 2026-11-11: License is MIT. Why: owner's ruling.
- 2026-11-12: All three risk presets from the risk map run in paper side by side (owner: fake money,
  so no need to pick one yet). Careful and Middle are `preset_careful` / `preset_middle`, copied
  rule for rule from `research/lib/risk_map.py`; Bold is the `equal_weight` benchmark. The pick
  only matters for graduation.
- 2026-11-12: This repo is where the owner's unused usage goes. On a usage run, only the owner or
  an agreed stop (limit reset, set time) ends the work. Running out of ideas is not a stop: finish
  what is in flight, then widen the search (new fields, theories, data, new maths). Never redo
  finished analyses just to spend usage.
