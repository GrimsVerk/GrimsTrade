# Design: grimstrade

## Summary

Every day after the US close a GitHub Actions job fetches daily bars, asks every live strategy for
target weights, appends those decisions to an append-only ledger and commits it **before** the
outcome exists. The gym fills each decision at the **next** bar's open with fees and slippage and
keeps score per strategy against the benchmarks.

## Core flows that must always work

- Daily run: fetch -> decide -> append ledger -> replay portfolios -> scoreboard -> commit.
- Ledger lines are never rewritten (a test and the runner both check git history).
- A decision never sees a bar that closed after it, and never fills at a price from before it.

## Parts (`src/grimstrade/`, each removable)

- `data.py`: `Bar`, universe, bar timing, CSV store (`data/bars/<SYM>.csv`, append-only), ETF
  distributions (`data/dividends.csv`, append-only).
  `sources.py`: keyless public fetchers (Kraken, Coinbase for crypto; Yahoo chart for ETFs, no
  fallback: P9 removed 2026-12-07, robots.txt).
- `gym.py`: simulated broker. Event replay over bar opens/closes. Long-only, no leverage,
  fractional units, 10,000 USD start. `backtest()` makes historical decisions with the same rules.
- `strategies/`: one file per strategy, `decide(history) -> (weights, reason)`. `LIVE` lists the ones
  the runner calls.
- `rates.py`: the cash rate (13-week T-bill bank discount rate: US Treasury daily bill rates, the
  Fed's H.15 for sessions the Treasury lacks; Yahoo `^IRX` until 2026-12-07), `data/rates.csv`,
  append-only.
- `ledger.py`: `ledger/decisions.jsonl` (one line per decision) and `ledger/tries.jsonl` (one line
  per strategy ever tried, for the deflated Sharpe).
- `report.py`: scoreboard (return, Sharpe, max drawdown, turnover) per strategy.
- `register.py`: the project-wide tries register and its bar (`research/register/`; not used by
  the daily runner, which only reads the register through `ledger.py`).
- `run_daily.py`: the entry point, `uv run python -m grimstrade.run_daily --root trail`.
- `corrections.py`: reviewed corrections to the record's data. A distribution the source never
  gave goes in `corrections/dividends.csv` on `main` (with its issuer URL and access date); the
  next daily run stores it once in `data/dividends.csv` and writes a dated line in
  `ledger/corrections.jsonl`. It never rewrites a stored row. The only way to amend the record
  besides the runner's own fetches; how to add one: `docs/DECISIONS.md` (2026-12-07, dividend
  corrections).
- `divcheck.py`: flags expected ETF distributions the record lacks (cadence learned from the
  stored history); the daily run prints its WARNING / NOTE lines in its log (never a stop), and
  `scripts/check-distributions.py` runs it by hand.
- `power_trail.py`, `power_weather.py`: the keeper of the separate paper power desk in `power/`
  (branch `power-trail`, workflow `power.yml`; `power/README.md`). The daily runner never imports
  them.
- `perp_trail.py`, `perp_desk.py`: the keeper of the separate paper record of the frozen three-signal
  mix in `perpmix/` (branch `perp-trail`, workflow `perp.yml`, off; `perpmix/README.md`). The daily
  runner never imports them.
- `gym_env.py`: a Gymnasium environment for RL agents over the same replay, train data only by
  default (`docs/gym-env.md`; optional `rl` dependency group, never imported by the runner).

## Timing rules (no look-ahead)

- Crypto daily bar `d` (UTC) opens `d 00:00` and closes `d+1 00:00`.
- ETF bar `d` is treated as open at `d 13:30 UTC` (earliest real open) and closed at `d 21:00 UTC`
  (latest real close), so both DST cases are conservative.
- A strategy at decision time `T` sees only bars with close <= `T`. Its order for each asset fills at
  the open of that asset's first bar with open > `T`. Crypto trades every day; ETFs only on bars
  that exist (weekends/holidays just have no bar).
- Ingest stores only bars that have closed (plus 15 min), and never changes stored rows.
  When a source later shows other prices for a stored day, the difference is appended to
  `data/revisions.jsonl` and counted on the scoreboard; the stored row stays.
- A committed decision counts from its commit time (`ledger.in_force`), not from its own
  timestamp, if that is later: only the commit shows when a line was written. In a normal run
  the two are seconds apart. A line appended later with an old timestamp gains nothing.

## Where the record lives

The `paper-trail` branch (orphan, data only) holds `data/`, `ledger/`, `state/`, `reports/`. The
daily job checks it out into `trail/`, runs, and pushes it. Code changes go to `main` via PRs, so the
`main` PR rule never blocks the bot. Locally: `git worktree add trail paper-trail`.

## Costs (defaults in `gym.py`)

Crypto: Kraken Pro's taker fee for the strategy's 30-day crypto volume (0.80% from 0 USD, 0.60%
from 2,500, 0.38% from 10,000, ...; DECISIONS) + 5 bps half-spread/slippage. ETFs: 0 fee + 2 bps. A trade smaller than 1% of
equity is skipped (rebalance band), except full exits. A buy the cash cannot fully pay for waits
and buys the rest at that asset's next open, until a newer decision replaces it; while a
decision's buys need more cash than there is, assets above target are sold down to it even inside
the band (DECISIONS, audit G2). ETF distributions are paid as cash at the ex-date's open on the
units held before it (DECISIONS, audit G4). Cash, distributions paid out included, earns the
13-week T-bill rate, accrued daily; Sharpe is measured above it (DECISIONS, 2026-11-18, cash
interest).

## Benchmarks (what "making money" must beat)

Buy-and-hold BTC, buy-and-hold SPY, 60/40 SPY/TLT, equal weight of the universe.

## Strategy ladder

1. Baselines: the benchmarks through the gym (M0).
2. Classic: time-series momentum (Moskowitz, Ooi, Pedersen 2012), cross-sectional momentum
   (Jegadeesh & Titman 1993), volatility targeting, risk parity, crypto short-term mean reversion,
   crypto funding-rate carry.
3. ML: gradient boosting on engineered features, purged + embargoed CV (López de Prado).
4. Deep / GPU (5080): fine-tune a time-series foundation model (Chronos / TimesFM / Moirai class) in
   bf16; RL (PPO) in the gym for sizing and combining signals (experiment, raw-price RL overfits).
   NVFP4 mainly to run a ~30B local LLM for reading news.
5. LLM research desk: Claude sessions write theses with dated, checkable predictions, scored in the
   ledger (hit rate, Brier score).

## Idea lab

`research/ideas.md`: one line per idea with status (new / testing / live / dead + why); dead ideas
stay counted. Each idea gets a hypothesis card: claim, why, test, pass bar. Protocol: backtest on a
train period, check the held-out period once, forward-paper only if it passes. Mine first: Kelly /
fractional Kelly, random matrix theory, HMM regimes, Hawkes processes, fractional differentiation,
path signatures, optimal stopping, information theory, TDA; then econophysics and ecology. Sources:
arXiv q-fin, SSRN, JF/JFE classics, AQR and Man Group research.

Gate rules in force (2026-12-15; full text in `docs/DECISIONS.md` and `research/protocol.md`):
the card is pushed before any number; a card's power guard (for a re-test of a dead mechanism:
at least 0.70 at a pooled IR of 0.30 and twice its best earlier gate) is computed in step 1 on
R1's scale (the lower of two readings) before any outcome is read, and a design that misses it
stops there and books no gate. New cards compute it with `research/lib/r1guard2.guard_power_v2`
(#627; mean t and a HAC Sharpe, monthly designs only) against a size-corrected bar: for a dose
with lag-1 autocorrelation of 0.5 or more, the largest of z, the design's own value from a null that keeps
slow noise, and the real-null value. The first PASS under the HAC reading counts only after it
replicates on separate data. A re-test keeps every condition of the original gate, placebo ranks
included; a later rule only adds conditions. At most one design per mechanism goes to step 2, and
a re-test that runs step 2 counts +1 gate in N whatever it finds. Size checks of past gates flag only; a flagged PASS
needs a replication before anyone leans on it.

### Project-wide count and bar (PROPOSED 2026-11-18, register-1; not settled)

Lanes log tries on their own branches; each one only sees its own family, so "passed its bar"
can hide a search of thousands. Proposed convention, until the owner settles it:

- `research/register/tries.jsonl` holds every distinct try on every pushed branch (dedup rule in
  `src/grimstrade/register.py`); `research/register/BAR.md` states the project-wide count, the
  selectable count, N for a new pick and the deflated Sharpe / Bonferroni bar at that N. One
  command regenerates both: `git fetch origin && uv run python -m grimstrade.register`.
- Every card quotes, before any number is computed, the project-wide count and N from BAR.md
  (with the commit of BAR.md it read, or the regenerated numbers if newer) and the bar at that N:
  the z needed for a deflated Sharpe of 0.95 and the Bonferroni p. The card's own family bar
  stays; it is the lane's question.
- Every result reports its deflated Sharpe at the project-wide N next to its family bar.
  "Passed its family bar" without the project-wide number is not a lead.
- The night lead regenerates the register once per night in one PR; the file only grows (ids
  already in it stay), and `.gitattributes` merges it by union so the PRs never conflict.
- The live scoreboard counts the same tries: `ledger` reads every branch (except `paper-trail`)
  and the register (DECISIONS 2026-11-18).

## Graduation bar (before real money is even discussed)

At least 6 months of forward paper trading, beats the benchmarks after costs, deflated Sharpe
significant given the number of strategies tried, max drawdown the owner can stomach. Then the owner
decides. Six months is a minimum: for an even chance of confirming an edge at a pooled
IR of 0.30 a book needs about 30 years of forward record (`research/SUMMARY.md`, 2026-12-15, #594).

## Milestones

- **M0** scaffold, data ingest for the starting universe, gym, ledger, daily runner, benchmarks live.
- **M1** classic strategies live in paper; deflated Sharpe; weekly one-screen scoreboard on the Desk.
- **M2** idea lab running; first token-burn research run.
- **M3** ML + GPU models (5080); LLM research desk with scored predictions.
