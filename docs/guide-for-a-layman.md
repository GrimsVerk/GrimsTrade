# GrimsTrade in plain words: a guide for newcomers

Who this is for: someone who has never read this repo and wants to know what it does, how it
decides whether an idea works, what it has found so far, and what the words in the records mean.
Every claim below points to the file it comes from; numbers are the ones on `main` on 2026-12-15.
When a number here and the file disagree, the file wins: counts move fast, so count on `main`
before quoting (`research/SUMMARY.md`, "Lessons").

## 1. What this project is

- **A trading robot that plays with fake money on real prices** (`README.md`). Once a day after
  the US close it fetches prices, asks each strategy what it wants to hold, writes that down,
  and "trades" at the next day's opening price with realistic fees (`docs/DESIGN.md`, "Summary").
- **No real money, ever, from the agents.** No real-money broker and no code that could connect
  one (`AGENTS.md`, "This project"; `docs/VISION.md`, priority 2). The daily runner is plain
  Python on GitHub Actions, with no language model in it (`AGENTS.md`; `docs/VISION.md`,
  priority 3).
- **A research side** reads the literature and other fields for ideas that might beat a simple
  rule, and tests them by fixed rules (`docs/VISION.md`, "What this is for";
  `research/protocol.md`).
- **The first priority is an honest record**: no peeking at the future, no rewritten history,
  every try counted. "A worse but honest result beats a better one we can't trust"
  (`docs/VISION.md`, priority 1).
- The live rule, and the plain rule every new idea must beat, is `tsmom12`: hold an asset while
  its price is above where it was a year ago, otherwise hold cash (`research/SUMMARY.md`, first
  lines; `research/protocol.md`, "Baselines and plain twins"). Being the bar does not make it a
  proven edge (section 4).

## 2. How an idea becomes a test

The path, from cheapest to most expensive. Most ideas die early, and that is the point.

1. **Write the idea down as a mechanism.** A mechanism is a reason why something might predict
   returns: who is forced to trade, which risk is being paid for, which information spreads
   slowly. Ideas from other fields often turn out to be an old idea in new words
   (`research/wide-1.md`, "What was done"). A candidate is scored and passed through two filters
   before anything is computed: F1 "not announced" (the market cannot simply price it in advance)
   and F2 "not price-driven" (the input must not be driven by the asset's own recent prices)
   (`research/wide-11.md`, "The filters"). F1 is waived for one class of information inputs, which
   must state an economic channel instead; F2 is never waived (`docs/DECISIONS.md`, 2026-12-08,
   inputs-map-1).
2. **Card first.** Before any number of the new test is computed, a card is written, committed
   and pushed: the claim, why it should hold, the exact test and the pass bar
   (`research/README.md`, "Layout"; `research/cards/`). Changing a rule after seeing a result is
   not allowed; a new rule gets a dated section and applies only to later tests
   (`research/protocol.md`, opening lines).
3. **A cheap gate.** Before building a full strategy, a gate asks whether the raw effect is in the
   data at all, usually as an event study or a regression of a later return on the input (the
   "dose") (`research/wide-6.md`, method paragraph). The gate's result is judged against placebos
   built from the same data, not against a textbook bell curve, because in these designs the
   textbook curve is far too narrow (`research/gate-null.md`, "The problem, in numbers" and "The
   procedure").
4. **A pass at the gate is only "not dead yet".** A gate built on a handful of independent
   episodes cannot reach the project's bar honestly, so it is labelled kill-only: a fail kills
   the idea, a pass sends it to a replication on new data (`research/gate-null.md`, step 7 and
   "First pass, and what the procedure did with it").
5. **The full strategy test.** Only then does the idea become a strategy, run on the training
   years under the protocol's pass bar: it must beat its plain twin with bootstrap p < 0.10, lead
   in most eras, not lose much more in its worst fall, keep its sign on assets it was not designed
   on, and beat equal weight (`research/protocol.md`, "Pass bar"). It must also clear the
   project-wide pick bar (section 3 below).
6. **The held-out year, once.** Only an idea that passed on the training years is checked on the
   held-out year, and only once; the harness refuses a second look (`research/protocol.md`,
   "Periods").
7. **Paper trading.** An idea that passes both could become a paper candidate and run forward in
   the daily record (`research/protocol.md`, "Pass bar"; section 5 below).

Every configuration run in step 5 is logged as a row in `research/tries.md` the moment it runs,
also when the result is bad, and rows are never edited (`research/tries.md`, header). Dead ideas
stay counted (`docs/DESIGN.md`, "Idea lab").

## 3. The bar, and why it is so high

**The problem is luck.** If you try enough rules on the same past prices, the best of them looks
good by chance alone. An early example: the best of 52 machine-learning versions beat "hold
everything" by 0.22 Sharpe, while luck alone would give about 0.24 (`research/README.md`, "Both
runs"). So every result is judged against how many ideas were tried, not on its own.

The project keeps two counts, each giving a bar:

- **The family bar, per mechanism.** On `main` there are **150 mechanisms, 30 of them tested by a
  full strategy, none passed** (`research/gate-null.md`, "Count after W133"). The next
  strategy test must reach p < 0.10 / 150 = **0.00067** (same section; the rule's origin:
  `research/wide-6.md`, "Family count").
- **The pick bar, per try.** The register collects every try from every pushed branch: about
  **6,000 distinct tries** (the exact, current count is in `research/register/BAR.md`, "Counts"),
  of which the ones that could have been picked, plus search rows at their
  stated size, plus **12 live strategies**, give **N = 1,761** for a new pick
  (`research/register/BAR.md`, "Counts"). Tries are correlated (average correlation 0.55), so
  they count as **N_eff = 798** effectively independent trials. To pass, a new rule needs
  **z >= 4.84** for a deflated Sharpe of 0.95: a Sharpe edge over `tsmom12` of about **+0.31**
  for a rule close to it and **+0.58** for a rule far from it, on the 32-year primary test;
  Bonferroni p <= 6.3e-05 (`research/register/BAR.md`, "The bar for a new pick at N = 1,761").
  How the count is measured is itself uncertain (from 17 to 798 effective trials, by method); the
  bar takes the cautious end (same file, "How many independent trials").

Why the gate needs **kill-only** and **replication** on top: a gate usually compares the true
result with 40 placebos. The best it can say is "the true result beats all 40", a p of about
0.024, far above 0.00067, and a design with about ten independent episodes cannot honestly claim
more (`research/gate-null.md`, step 7). So a gate pass is not evidence; only a replication on
independent data that also passes would be (`research/SUMMARY.md`, "Lessons").

Since 2026-12-08, new single-series gates in a defined scope also face **rule (b)**, a kill-only
check for a step in the input around 2009 that lines up with the outcome's own post-2008 shift
(glossary below; `docs/DECISIONS.md`, 2026-12-08, first entry).

## 4. What the record shows so far

**Nothing has passed.** In plain numbers on `main` (`research/gate-null.md`, "Count after
W133", recounted on 2026-12-15 and again on 2026-12-16; `research/SUMMARY.md`, "Verdicts of
2026-12-09/15", the four "Verdicts of 2026-12-15" sections and "Verdicts of 2026-12-15/16"):

- 150 mechanisms written down, 30 tested by a full strategy, none passed.
- 134 gates run. Ten passed kill-only (W32, W36, W45, W53, W73, W99, W111, W114, W117, W123),
  and **all ten were killed by their replications** (R32, R36, R45, R53, R73, R99, R111, R114,
  R117, R123). W114 and W117 were one survey-confidence signal.
- The first seven passes, at a rank p near 0.024 each, are "about what chance gives"
  (`research/SUMMARY.md`, "Lessons").
- **The past gates had almost no chance to find an effect of realistic size**
  (`research/power-floor-1.md`, "Verdict, plainly"; post hoc, nothing re-scored). "Power" is the
  chance that a test detects an effect that is really there. Measured on the scale the project
  now uses for it (the yearly Sharpe of the position a gate implies; `docs/DECISIONS.md`,
  2026-12-09, CoS ruling R1), the 75 past gates that can be put on that scale had a median power
  of about **2%** to detect an effect as large as published papers report (a yearly Sharpe of
  0.30), and under 1% for a realistic live one (0.15). None reached 50%. If every one of them had
  carried an effect of paper size, only about 4 to 5 would have been expected to show it (figures of
  2026-12-15 with two repaired gates added, gate-power-5; were 73 gates and about 4).
- **So "nothing passed" says little about whether the ideas were wrong.** The record still
  rules out large effects, but it is nearly silent on effects of the size papers report. It does
  not show that any idea works either: a test too weak to see an effect is no evidence for one
  (`research/SUMMARY.md`, "What we know now", the power bullet).
- **What follows** (same bullet): fewer tests, each with its power shown on the card before any
  result, since every test raises the bar for the next; long data, because on this scale a test
  needs about 155 years to reach the required 70% power at a paper-sized effect, and only years
  no earlier study used count; and the daily forward record, which nobody can have fitted but
  which grows only a year per year (section 5).
- A dead idea may be tested again only with a design that has real power, shown before any
  result (`docs/DECISIONS.md`, 2026-12-09). The first two such re-tests (W125, W126) both failed,
  and so did the two new ideas tested after them (W127 share turnover, W128 top income share).
  After the power scale was corrected, no gate ran for a while: every new candidate, including four
  re-tests on UK data back to the 1700s, stopped before any result was read, on power or on a
  missing as-known route (`research/xtsmom-uk-long-1.md`, `research/short-rate-uk-long-1.md`,
  `research/drought-uk-long-1.md`, `research/cabinet-uk-long-1.md`,
  `research/longpanel-data-2.md`). The first gates after that pause, W132 and W133 on 2026-12-15, are
  in the next bullets.
- **Even the longest unseen data found does not rescue designs that hold a position for months,
  as the power rule is read today** (`research/SUMMARY.md`, "What we know now", the power bullet,
  point 2). The first two UK re-tests (shares and consols; the short rate) stopped because the
  years no earlier study had seen were too few. The next two had about 200 unseen years each, the
  longest found and more than the 155 the rule asks for. They had enough power when the noise in
  returns was assumed independent from month to month, but only 38.5% and 46.8% (70% is needed)
  when a fifth of the noise was assumed slow (a case the cards fix in advance): a position held
  for several months then gains or loses with that slow drift, and the yearly Sharpe the rule
  reads overstates what the test can see. Whether the rule should be read that way was settled
  on 2026-12-15 (`docs/DECISIONS.md`): future tests read it in a way that allows for that slow
  drift, but only with a stricter pass line; the stopped designs stay stopped, and the first pass
  under the new reading counts only after it is repeated on separate data.
- **On the same years, designs that hold a position for about a month do have enough power, as
  the rule is read today** (2026-12-15; `research/longdata-shorthold-1.md`; planning only, no result read).
  For example, one month's rainfall held for one month reaches about 80% where the six-month
  version reached 38.5%. The lead picked one such design per idea before any result was read. Each
  one that is run counts as a new test, whatever it finds. Enough power says nothing about whether
  the effect is there; for the designs that hold a position in only a few months (one month a year,
  or 42 months in 216 years) the effect would have to be large in those months, which is the
  long shot.
- **The first of them ran and failed** (2026-12-15; `research/drought-uk-short-1.md`, section
  "Step 2"; gate W132). W32's rainfall idea, one month's rain held one month, on UK government
  bonds 1767-1961 (2,336 months nobody had tested it on): the test statistic was -0.35, far from
  the -3.31 it needed to pass. "W32 stays dead." This is the first test on long data that had enough power as the
  rule is read today: an 80% chance to show an edge of the size papers report (a yearly Sharpe of
  0.30). So an edge that large in this design is unlikely. A smaller one is not ruled out, and
  one failed design is not proof that the idea has no edge at all.
- **The second ran and failed too** (2026-12-15; `research/cabinet-uk-short-1.md`, section
  "Step 2"; gate W133). W41's idea, UK shares in the month held after a change of Prime Minister
  outside an election, on 1721-1920 plus 1960-1975 (years nobody had tested it on): the test
  statistic was +2.2, on the predicted side, but below the 3.6 it needed. "W41 stays dead." The
  design had a 73.5% chance to show an edge of paper size, so an effect of that size would likely
  have been detected; a smaller effect is not ruled out. Under the old rule (a test statistic of
  at least 2 plus the placebo check) the same numbers would have read as a first, kill-only pass;
  the bar set before the run turned that into a fail. That is the stricter bar working as
  designed. It is not evidence of an edge. Both ideas' short-hold routes are now used (one design
  per idea).
- **A check on the test itself flagged no recorded pass, but did not check five** (`research/r1-persistence-map-1.md`, section 4; `research/gate-size-persist-1.md`;
  as of 2026-12-15). When part of the noise is slow and the input persistent, the gates' own test
  raises false alarms more often than it should (13% instead of 5% in one simulated case with a very persistent input).
  The check of the past gates used a deliberately harsh noise case (a stress case, slower than
  real returns usually are). There, the simplest part of the gates' test (a test statistic of at
  least 2) raised false alarms more than twice as often as it should in 54 of 60 gates with a
  persistent input. Every gate also had to beat its own placebo checks on the real data, which
  help only in part. Of the ten past passes the check could simulate six (W32, W36, W45, W111,
  W114, W117); the three most exposed by that measure among them (W32, W36, W111) had already
  been killed by their replications. Four (W53, W73, W99, W123) were not simulated, and all ten
  were killed by their replications anyway. No recorded pass was flagged at that point; five pass rows of other
  kinds were not checked then (they were checked later: next bullet). No past result has been
  changed.
- **The follow-up checks found two different things** (`research/gate-size-deeper-1.md`,
  `research/pass-size-check-1.md`, `research/pass-size-check-2.md`; as of 2026-12-16). With all
  the placebo checks the gates really used, the gates' test kept its false-alarm rate close to
  what it should be in the noise cases modelled (the harsh stress case aside), for the gates
  checked; the one row flagged was a gate that had failed anyway. Four of the ten earlier
  kill-only passes, and most gates checked only against calendars, were not part of that check. The five pass rows left out before were then checked on
  made-up data, and all five were flagged by the check's own rule in at least one noise case (two
  of them only just, at the line).
  The noise was the same in both checks; what differs is the test. The gates compared each
  result with placebo versions built on the same data, which carry the same memory; the five pass
  rules compared it with simpler yardsticks that do not. The figures hold for the made-up data
  only, and nobody has yet measured whether the real data carry this kind of memory. No result is changed, but by
  the project's rule those five passes should not be relied on until they are repeated on new
  data; the records suggest checking the real data for this kind of memory as part of that.
- **So, as of 2026-12-15, the project has no near-term way to confirm or refute a modest edge.**
  The past tests were too weak, long data at the lengths found is closed for designs that hold
  for months under today's reading (open only for short-hold designs, one per idea; the two run
  so far, each with at least 73.5% power at a paper-sized effect, both failed), and
  the daily forward record would need decades (section 5).

**Why that is still useful:**

- **It tells you what not to trade.** Without the replication step, ten gate passes that did
  not hold up on new data would have looked like discoveries. The replication step stopped every
  one (`research/gate-null.md`, "First
  pass, and what the procedure did with it": "Keep the replication step for every future pass").
- **It explains what the simple rule really does.** `tsmom12` is crash insurance, not an edge: it
  earns about what holding the same assets earns, loses less in long bear markets, and pays for
  that in late buy-backs and false alarms in calm markets (`research/SUMMARY.md`, "What we know
  now", first bullets).
- **It improves the method.** Many records are method notes that measured where a test is too
  generous (placebos that look into the outcome, slow inputs, a shared break around 2009) and
  fixed the rule for later tests without re-scoring old ones (`research/gate-null.md`, the method
  sections; `research/protocol.md`, the dated sections).
- **Every try raises the bar for the next one**, so a future pass, if it comes, will mean
  something (`research/register/BAR.md`).

## 5. The daily paper-trading record

**How it works** (`README.md`; `docs/DESIGN.md`, "Summary", "Timing rules", "Where the record
lives"):

- Each run fetches the day's closed bars, asks every live strategy for target weights, and
  appends the decisions to an append-only ledger, committed **before** the outcome exists.
- The simulated broker (the gym) fills each decision at the **next** bar's open, with fees and
  slippage; it is long-only with no leverage, and every strategy starts with 10,000 fake USD.
- A decision sees only bars that closed before it. A committed line counts from its commit time,
  so a line added later with an old timestamp gains nothing. Stored price rows are never changed;
  if a source later shows other prices, the difference is logged, not written over.
- If an old ledger line is changed, the robot notices and refuses to carry on (`README.md`;
  `AGENTS.md`).
- The record lives on the `paper-trail` branch (data, ledger, state, reports); the one-screen
  weekly summary is `reports/weekly.md` there, and the scoreboard is `reports/scoreboard.md`
  (`README.md`, "Where to look").
- The yardsticks it must beat: hold Bitcoin, hold SPY, 60/40 stocks and bonds, equal weight of
  the universe (`docs/DESIGN.md`, "Benchmarks").

**What it does prove:** that the decisions were written down before the prices that judge them
existed, so the forward record cannot be fitted to its own outcome. That is the one sample nobody
can have looked at (`docs/forward-registry.md`, "Why").

**What it does not prove:**

- **Not skill, yet.** The record is only weeks old: the late-start audit counted 26 scheduled
  daily runs, 2026-11-12 to 2026-12-07 (`research/eng-latecron-1.md`, section 1;
  `docs/DECISIONS.md`, 2026-12-08, eng-latecron-1). The graduation bar asks for at least six
  months of forward paper trading, beating the yardsticks after costs, and a deflated Sharpe
  significant given the number of strategies tried, before real money is even discussed
  (`docs/DESIGN.md`, "Graduation bar"). How long a record must be: even five years of weekly
  returns would need an annual Sharpe of about 2.15 against zero at the current count
  (`research/register/BAR.md`, "The bar per record length"). Put the other way round, a book
  with an edge of the size papers report (a yearly Sharpe of 0.30) needs about 30 years of record
  for an even chance of showing it at the usual 5% level, and over a century at the project's
  own bar; the books move together, so pooling them hardly helps; each has about a month
  (`research/forward-record-power-1.md`, "Plainly").
- **A stop rule can catch only large failures.** A rule for stopping a live book has been
  designed but not yet applied (`research/killswitch-card-1.md`): it would stop a broken book
  (one losing heavily every month) within a year almost always, and a healthy book by mistake
  about 4% of the time in ten years, but a book with no edge at all only about 14% of the time
  in ten years. Faster checks that a book runs as written are the daily reconcile's job.
- **Not real fills.** Costs are modelled (fees, a spread, a rebalance band), not real trades
  (`docs/DESIGN.md`, "Costs").
- **Not every live book is its final rule yet.** For example, `own_vol_70` holds a fixed 70%
  until its own 52-week volatility exists, about 2027-01 (`research/SUMMARY.md`, "What we know
  now", sizing bullet).

A separate, proposed forward registry would freeze candidate rules by hash and judge them only on
data that arrives after the freeze (`docs/forward-registry.md`; `docs/DECISIONS.md`, 2026-11-18).

## 6. How data is chosen

- **Free and open first, and only as the host allows.** Sources are used only as their robots.txt
  and terms allow; otherwise another free source or an allowed way is found, and a disallowed use
  is never kept (`docs/DECISIONS.md`, 2026-12-07, "who decides"). One economic-data aggregator was
  retired because its terms forbid caching; its old files are kept on disk but not used
  (`docs/DECISIONS.md`, 2026-12-08, p8-exit-1).
- **Downloaded data never goes on GitHub.** Raw files live in a local cache; the repo holds code,
  records and our own computed results. A test enforces it: `tests/test_no_downloaded_data.py`.
- **Sources that are not fully free and open are never named in this repo.** They are referred to
  by an opaque id (P1, P2, ...); names, hosts and licence texts sit in a private registry outside
  the repo (`docs/data-sources.md`, owner rules of 2026-12-08; the same test checks for names when
  the registry is present).
- **Dated by when it was known.** A number is used only from the day after it became public;
  revised series use the vintage that was current then (`research/protocol.md`, "Macro tests").
- **No language model that has read the future scores old text.** A model trained after the test
  period has, in effect, read the outcome, so a text input is a word or count measure fixed on the
  card in advance, or text read by a model whose training cut-off precedes the test period
  (`research/cards/inputs-map-1.md`, rules; `research/SUMMARY.md`, "Data and rule changes of the
  run"; an example: `research/fed-text-1.md`).

## 7. Glossary (33 terms)

Each term in one or two sentences, with the file that defines it.

1. **Card.** The plan of a test (claim, why, test, pass bar), committed before any number of that
   test is computed. `research/README.md` ("Layout"), `research/cards/`.
2. **Try.** One configuration run through the harness, logged as a row in `research/tries.md`
   (kinds such as `variant`, `baseline`, `robustness`), never edited or deleted.
   `research/tries.md` (header), `research/protocol.md` ("Counting tries").
3. **Ledger.** The append-only logbook of live decisions (`ledger/decisions.jsonl`) and of every
   live strategy ever tried (`ledger/tries.jsonl`) on the `paper-trail` branch. `docs/DESIGN.md`
   ("Parts"), `AGENTS.md`.
4. **paper-trail.** The data-only branch that holds the daily record: bars, ledger, state and
   reports, written by the daily runner (reviewed data corrections also go in through the runner).
   `docs/DESIGN.md` ("Where the record lives", `corrections.py`).
5. **Live strategy.** A strategy the daily runner calls (`LIVE` in `src/grimstrade/strategies/`);
   12 count in the register. `docs/DESIGN.md` ("Parts"), `research/register/BAR.md`.
6. **Yardstick and twin.** Yardsticks are the benchmarks a strategy must beat (hold BTC, hold SPY,
   60/40, equal weight); a twin is the plain rule an exotic idea must beat, such as `tsmom12` (hold
   while the 365-day return is positive). `docs/DESIGN.md` ("Benchmarks"), `research/protocol.md`
   ("Baselines and plain twins").
7. **Sharpe.** Return per unit of risk (higher is better); here from daily returns, 365 days a
   year. `research/protocol.md` ("Conventions"), `research/SUMMARY.md` (first lines).
8. **Train and held-out.** Train is the period ideas are tested on; the held-out year is checked
   at most once per idea, only after a pass on train. `research/protocol.md` ("Periods").
9. **Walk-forward.** Anything fitted is fitted only on data before each decision, refitted on a
   fixed schedule. `research/protocol.md` ("Conventions").
10. **Look-ahead.** Using information that was not available at the decision; ruled out by
    deciding on closed bars and filling at the next open. `docs/DESIGN.md` ("Timing rules").
11. **Mechanism.** A written-down reason why something might predict returns; several gates can
    test one mechanism, and the count sets the family bar. `research/wide-1.md`,
    `research/gate-null.md` ("Current counts").
12. **Family bar.** The p-value the next strategy test must beat: 0.10 divided by the number of
    mechanisms (0.10 / 150 = 0.00067). `research/gate-null.md` ("Count after W133"),
    `research/wide-6.md` ("Family count").
13. **Register and N.** The register collects every try from every pushed branch; N for a new
    pick is the selectable tries plus search rows at their stated size plus live strategies
    (1,761). `research/register/BAR.md`, `src/grimstrade/register.py`, `research/protocol.md`
    ("Register counting").
14. **N_eff.** The number of effectively independent trials once the correlation between tries is
    allowed for (798 at average correlation 0.55). `research/register/BAR.md`.
15. **Pick bar.** The z a new rule needs for a deflated Sharpe of 0.95 at N_eff (4.84), i.e. a
    Sharpe that beats what the best of that many lucky tries would show. `research/register/BAR.md`,
    `research/dsr-1.md`.
16. **Gate.** A cheap first test of whether the raw effect exists in the data, before any strategy;
    gates are numbered W1, W2, ... and their replications R32, R36, .... `research/wide-6.md`
    (method), `research/gate-null.md`.
17. **Dose.** The input series a gate tests (an index, a count, a spread), set against a later
    return, the outcome. `research/gate-null.md` ("The procedure" and the gate tables).
18. **Placebo.** The same test on a version of the design where the mechanism predicts nothing
    (events moved, dates shifted); 40 by default, computed by the same code as the true result.
    `research/gate-null.md` ("The procedure", steps 1-3).
19. **Shifted null.** Placebos made by moving the dose's calendar by k steps, earlier only for a
    dose prices can move, so a placebo never sees the outcome window (also called earlier-dose
    calendars). `research/gate-null.md` (step 1; "Method change, 2026-11-19").
20. **Rank.** Where the true result sits among itself plus the placebos; a pass needs the top 2 of
    41 (about p 0.05) with t >= 2 on the predicted side. `research/gate-null.md` (step 4).
21. **Phase null.** Placebos made by phase-randomised surrogates of the dose: the same spectrum
    (how slow it is), random timing. `research/gate-null.md` ("Cyclic doses need another placebo
    family", "Proposed rule ... second placebo family").
22. **IAAFT.** A surrogate that keeps both the dose's spectrum and its exact set of values (useful
    when the dose is skewed or mostly zeros) and scrambles its timing. `research/gate-null.md`
    ("Proposed rule ... second placebo family"), `research/acf-rule-1.md`.
23. **"Both" rule (SQ-both).** The status-quo pass rule: t >= 2, shifted rank <= 2, and, when the
    dose's lag-1 autocorrelation is 0.8 or more, a pass in the surrogate family too.
    `research/regime-null-4.md` ("Question"), `research/gate-null.md` ("Proposed rule ...").
24. **Shared-phase (S) null.** For gates across many markets: surrogates that keep each market's
    values and slowness but change the timing for all markets together; the true |t| must also
    beat this null's 95% quantile (kill-only). `research/gate-null.md` ("Panel gates: the DK t is
    oversized"), `research/protocol.md` ("Own-vol k rule and panel-gate diagnostic").
25. **Kill-only.** A gate whose design cannot honestly reach the card's bar: a fail kills the idea,
    a pass only means "not dead yet" and needs a replication. `research/gate-null.md` (step 7).
26. **Replication.** The same mechanism tested again, carded before its number, on independent data
    (another period or other markets); every kill-only pass so far died here.
    `research/gate-null.md` ("First pass ..."), `research/SUMMARY.md` ("Lessons").
27. **Rule (b).** A kill-only check, adopted 2026-12-08 for new single-series gates in a defined
    scope: a gate that passes SQ-both fails if STEP and FLAG both hold. `docs/DECISIONS.md`
    (2026-12-08, first entry), `research/protocol.md`, `research/regime-null-5.md`.
28. **STEP and FLAG.** STEP: the dose's mean from 2009-01-01 on differs from its earlier mean by
    at least 0.5 SD, and its best single mean break lies within 24 months of 2009-01-01. FLAG:
    the dose's and the outcome's shifts at 2009-01-01 (at least 0.25 and 0.10 SD) alone point to
    the predicted sign. `docs/DECISIONS.md` (2026-12-08), `research/gate-null.md` ("Crisis-dominated weekly
    doses ..."), helper `gatenull6.regime_step_check`.
29. **Private id.** An opaque label (P1, P2, ...) for a data source that is not fully free and
    open; the name itself never appears in the repo. `docs/data-sources.md` (first section),
    `tests/test_no_downloaded_data.py`.
30. **Post hoc.** A finding made after seeing the data, outside the card; reported as such and
    never a verdict, at most a hypothesis for a new card. `research/protocol.md` (opening lines),
    `research/wide-1.md` (the month-end bond pattern, "a hypothesis for a new card, not a result").
31. **Power (pooled IR scale).** The chance a test detects an effect that is really there.
    Since 2026-12-09 it is stated for the yearly Sharpe of the position the test implies, pooled
    over its markets (the "pooled IR"; 0.30 is paper size, 0.15 realistic live), simulated on the
    test's own design. `docs/DECISIONS.md` (2026-12-09, CoS ruling R1), `research/power-calib-1.md`,
    `research/power-floor-1.md`.
32. **Slow (persistent) noise.** Random movement in returns that drifts over months instead of
    changing independently from one month to the next. Power checks simulate it as one of their
    noise cases (a fifth of the variance); under it a test of a position held for months has far
    less power on the direct-Sharpe reading the rule uses, and loses little on the mean-t reading
    (`research/drought-uk-long-1.md`: 77.2% against 80.2%). `research/short-rate-uk-long-1.md`, `research/drought-uk-long-1.md`,
    `research/cabinet-uk-long-1.md`.
33. **Size (false-alarm rate).** How often a test passes when there is nothing there. A test set
    at 5% should pass about 5% of the time on pure noise; one that passes more often
    "over-rejects", and its passes are weaker evidence than they look. `research/r1-persistence-map-1.md`
    (section 4).
