# Backlog: grimstrade

Ideas not started yet. Move one to `next-steps.md` when you start it; delete it when done.

- More universe: a few more liquid crypto (SOL, ...) and ETFs (IWM, EFA, ...).
- Crypto funding-rate carry (long spot, short perpetual, collect funding). Needs a short-perp leg
  and funding cash flows in the gym first. Keyless source: Kraken Futures
  `https://futures.kraken.com/derivatives/api/v3/historical-funding-rates?symbol=PF_XBTUSD`
  (check the exact path when building; Binance/Bybit block US IPs, i.e. GitHub runners).
- A second daily run just after 00:00 UTC for crypto-only strategies, so a crypto signal fills
  ~22 hours sooner (see DECISIONS, execution timing). Changing the timing of a live strategy is a
  new try: register it under a new name. Measured (`research/lagcost-1.md`, 2026-11-24): not
  worth it now; for `crypto_mean_reversion` it would recover +0.07 Sharpe (95% -0.17..+0.34) on
  2012-2025, and it needs a gym change to fill at a price after a 00:15 run.
- Late daily starts (`research/eng-latecron-1.md`, 2026-12-08): once the runner asks no Yahoo
  host, add a second `daily.yml` cron entry inside 00:15-13:30 UTC (off the hour) and, in the
  same PR, a fixed information cut (decide on bars closed by 00:15 UTC of the run's UTC day) in
  `run_daily` and `reconcile.check_lines`, with tests for each start-time row of the record's
  table. Every start before 13:30 UTC then gives the same decision, and later ones skip. Measured
  cost of doing nothing: mean 1.6 bp over the four late runs of 2026-12-01..04.
- P2 market data as an extra source (keys via Actions secrets; private mode, still off:
  `docs/data-sources.md`). P8 is retired (#406, 2026-12-08: its terms forbid caching); its US
  series now come from their own public-domain publishers (#414); third-party series are not
  public domain.
- Macro and cycle research lane (owner idea, 2026-11-12). Investors watch slow, years-long forces;
  test whether knowing which phase we are in helps the agent. Tested since (`research/SUMMARY.md`,
  2026-12-08): policy surprises, Fed statement tone, money growth, surveys and other new inputs
  were gated and none survived (at low power, #591); the halving rule failed train and its one
  forward window is spent (#397). Candidates as first listed, each a card with its pass bar fixed first:
  - Fed policy: hiking vs cutting, level and direction of the fed funds rate (P8 `H.15 RIFSPFF_N.M`,
    `H.15 RIFSPFF_N.D`), real rates, yield curve (`H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B`). Cheap money tends to lift asset prices.
  - Money supply / liquidity: M2 growth (`H.6 M2.M`), Fed balance sheet (`H.4.1 RESPPMA_N.WW`), "money printing".
  - Bitcoin's ~4-year cycle around the halvings (2012, 2016, 2020, 2024): phase since the last
    halving as a signal. Warning: only ~3 full cycles of data, so very easy to fool ourselves;
    out-of-sample check is hard. Treat any result with deep suspicion.
  - Credit spreads (`lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy)`, high-yield OAS) as a risk-off warning.
  Honesty traps: macro data is published late and revised (use release dates / P8 vintages,
  never today's revised numbers, or it is look-ahead); few cycles means few independent tests.
  Bar to beat: the 12-month trend rule, which already reacts to these cycles with a lag.
- Own reinforcement-learning trading agent (owner's main interest, 2026-11-12). Train it on the
  5080 in the gym (environment: `grimstrade.gym_env`, docs/gym-env.md); the classic strategies
  are the baselines it must beat, and their data is its training data. Daily bars are thin for
  RL (about 30 years of ETFs, 12 of crypto), so better data comes first (next item). Ladder
  rung 4 in `docs/DESIGN.md`. Tried since: rl-7 (#209), a policy gradient on past-price features,
  not shown (it relearns trend); learning from prices alone stays closed, reopen only with other
  inputs (`research/SUMMARY.md`).
- Data search lane (owner, 2026-11-12, "we really really need"): hunt for more and better data:
  longer history, more assets, intraday bars, order books, crypto funding, on-chain, macro, news,
  sentiment. Free and keyless first. Paid only if very, very cheap: list it with its price for the
  owner, who alone decides; agents never sign up or pay.
- Investing agent (owner, 2026-11-12): a second agent in this repo with a long horizon (months to
  decades), next to the trading agent (hours to days; minutes for crypto). Same gym, ledger and
  honesty rules; only the horizon differs.
- Where GPU models run (decide when M3 starts): small models are trained on the 5080 and their
  weights committed, so the Actions runner (no GPU) can use them. Big ones (a local news LLM)
  run on the owner's PC and write a dated signal file before the daily run (scheduled 22:30 UTC,
  started by GitHub at about 02:00-06:15 UTC the next day: DECISIONS 2026-11-24); if the PC is
  off, those strategies skip that day. "No LLM in the runner" is about Claude and about not
  needing the desktop, not about models in general.
- Idea sources from the owner (2026-11-12), to read for hypotheses, never as truth:
  - Finance YouTube channels, fetched with GrimsVerk/YT-Harvest (the channel list is kept
    outside this repo: `yt-channels.toml` in `private_dir` from `local.toml`, see
    `local.toml.example`; transcripts stay local, never in git; cite video + timestamp on each card).
  - FOSS trading repos (from one repo-review video): TauricResearch/TradingAgents,
    ZhuLinsen/daily_stock_analysis, HKUDS/Vibe-Trading, anthropics/financial-services,
    freqtrade/freqtrade, Jakeschincariol/day-trader-skill, virattt/ai-hedge-fund,
    LuckyOne7777/LLM-Trading-Lab. Read code and docs for ideas; never run their code here.
