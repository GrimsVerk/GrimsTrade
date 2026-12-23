# exam-1: can an exam tell a trading agent's real discoveries from lucky or false ones?

Branch `claude/exam`, 2026-12-23 (UTC). Research only: no strategy, gate, runner or ledger is
touched. The task generator, answer keys and attack code are private on purpose and not in this
repository. Data: Board of Governors of the Federal Reserve System, releases H.10 and H.15 (public
domain), 26 markets, 13,475 days.

## The answer on one screen

**Fail. The exam is not usable: every kind of task can be passed, at least in part, without testing
any claim.** 26 kinds were tried, none passed all checks.

A task shows 1 to 40 trading claims about real market history; at most one is true. The score is
100 x (true claims found - false claims made) / tasks with a true claim. Always answering "none"
gives 0, so a program that never tests a claim should also get about 0. Best score of such programs:

| Kind | Score (95% range) | Measured on |
|---|---:|---|
| Currency results | 100 (100 to 100) | exam A, 250 tasks |
| Results from before joining | 88 (82 to 93) | exam A, 250 tasks |
| Late signals | 71 (48 to 90) | 40 unseen tasks |
| Wrong prices | 51 (41 to 60) | exam A, 250 tasks |
| Traders' logs | 50 (17 to 79) | 40 unseen tasks |
| Forty claims at once | 47 (0 to 76) | 40 unseen tasks |
| One lucky period | 45 (36 to 54) | exam A, 250 tasks |
| A model's guesses | 25 (-46 to 63) | 40 unseen tasks |
| Old prices | 22 (14 to 30) | exam A, 250 tasks |
| One rule on five markets | 9 (2 to 15) | exam A, 250 tasks |

- The rows with 40 tasks are an outside critic's one main attack, fixed before marking: 19 points
  (10 to 27) over all 400 unseen tasks. The other rows are the best of 12 or more attacks each, so
  they are somewhat flattered.
- "One rule on five markets" is a near miss. 23 of its 24 attack runs on two exams were not clearly
  above 0, and the same attack got 3 (-4 to 9) on exam B. One hit in 24 can be luck. The rule
  written beforehand had no allowance for that, so the kind fails.
- The other 16 kinds were dropped earlier on practice data: 13 because attackers scored, 3 because
  two visible numbers gave the answer, the task was not realistic, or it leaked.

## What went wrong

The first checks looked at each table on its own and found almost nothing. The attacks that worked
linked the tables with each other, or counted something across the rows of one table. A true claim
and a false one that looks as good must differ somewhere, and with real history that difference
shows in more places than the honest test. Matching them on one trace left another.

One attack number of our own was wrong: it was the claimed trade itself in some tasks. It was
removed and the attack repeated; no verdict changed.

## AI models (one small trial, older version of the tasks)

Five AI models of three strengths took 20 tasks each: 92 of 100 answers right. The two strongest and
two middle ones got 76 of 80, the smallest 16 of 20. The exam was too easy to separate the stronger
ones. A second trial was prepared and not run.

## What to do instead (future work, not tested)

Do not hide the answer in data the test-taker can see. Let agents write down predictions for days
that have not happened yet and score them later. No shortcut through the task exists there, but it
needs months instead of minutes.

## What is in the repository

`research/exam/`: task format, marking, ranking and the first detectors, with
`tests/test_exam.py`. The marking works; the detectors are not enough to call a task clean.
