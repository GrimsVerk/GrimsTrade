# Brief for the session that continues this project

You take over the whole project from an agent that shared a crowded machine. You are the only one writing to `claude/grid`. Read `AGENTS.md`, `grid/HANDOVER.md` and `grid/PROTOCOL.md` first. `grid/setup.sh` sets everything up; it has never run start to finish, so check each step.

**Goal.** Forecast the load of the 55 stations of the public Liander 2024 benchmark better than anyone published, with the benchmark's own scoring code. Published, lower is better: OpenSTEF's own model 0.067, Chronos-3 small 0.054. Goal: under 0.049. Then turn it into extra megawatts per station without passing the limit more often. Stop rule: if two days of work cannot get below 0.054, stop and say so.

**Order** (list numbers are those in the handover)
1. Set-up, then the checks and the deciding tests on development stations only: the lists before "wait here for the critic's findings".
2. Meanwhile, a graphics-card path for Chronos-3 small: first prove on a few development stations that it gives the same forecasts as the exact processor version (`ov32`).
3. WAIT for `grid/CRITIC.md`, an independent check of this code for leaks and unfair comparisons. It arrives on this branch: `git pull` now and then. Settle its findings before going on.
4. The long runs, lists 4 and 5, on the graphics card where that is proven.
5. The final design, frozen in a commit. The held-back stations stay closed until then. Write "FROZEN" and the commit in `grid/PROGRESS.md` and wait for the go in `grid/CRITIC.md` before the one final score.

Use at most 20 threads and 10 GB of memory in all, so at most 2 processes of Chronos-3 small at once on the processor. One job at a time on the graphics card, through the machine's lock.
Hours in the handover were measured or estimated on 4 slow cloud cores. Save per station, so any job can stop and resume.

**Rules, all binding**
- This repository is public. Nothing personal in it: no name, email address, domain, machine name, home-folder path, or anything about other work on your machine, in code, notes, logs, commit messages or authorship. Before the first commit, for this repository only: `git config user.name Claude` and `git config user.email noreply@anthropic.com`.
- Push only to `claude/grid`, ordinary pushes, after `uv run --locked pre-commit run --from-ref origin/main --to-ref HEAD` passes. Never force, never skip hooks, no pull request. Never touch `main`, `paper-trail`, `ledger/`, `data/bars/` or a live strategy.
- Downloaded data, models and raw forecasts never go on GitHub; keep them on the machine. Code, notes and small tables of our own scores may.
- Use a source only if its terms and robots.txt allow programs. Yahoo and Ember are out.
- Pretend money only: no accounts, orders, payments, or messages to anyone.
- Every score looked at counts as a try and is written down. Say "practice" and on how many stations. Compare with the strongest rival.
- Never stop a process you did not start.

**Report** in `grid/PROGRESS.md`, pushed after each stage: scores and on how many stations, hours left, what is next.
