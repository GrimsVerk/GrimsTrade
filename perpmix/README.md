# The three-signal mix

A paper trader for perpetual coin contracts. **Pretend money only**: nothing here can send an order.
It is off, and has no record yet.

Three signals, equal parts: hold what is cheap to hold, buy what buyers push, follow the last
month's winners. Always as much long as short, over the 150 most traded contracts. How it was
found, and how three learned traders failed to beat it: `research/perp-learn-1.md`.

Once a day a robot on GitHub:

1. downloads the public hourly bars of about 530 contracts, up to midnight UTC,
2. runs the frozen mix, which says what share of the pretend capital each contract gets,
3. pushes a fingerprint of those weights to the `perp-trail` branch before 11:55 UTC. The time GitHub
   received the push is the proof that the decision came first,
4. fills them, on paper, at the price of 13:00 UTC, and goes back to the same weights every 6 hours
   until the next day's fill,
5. scores finished days: price, funding, and 0.10% cost on everything traded.

## What the fingerprint does, and what it does not

It proves that the weights were fixed before the prices were known and not changed later. **It hides
nothing**: anyone can run this public code on the publisher's public files and get the same weights.
It is used because the publisher's terms are strict about handing strategy output to others, so the
record publishes as little as it can. No secret is involved.

To score a day, the robot computes the weights again from the same files, which the record names, and
compares fingerprints. If they differ on every try for 5 days, because the publisher changed a file,
the day is marked as not scored, with the reason. The day after it is lost too, since its trades start
from those weights. Among 71,171 files of October and November 2026
none was certainly changed after its first release; four times files came days late.

**One setting publishes the weights as well**: the repository variable `PERP_WEIGHTS` = `public`. It
counts from the next decision on. Older days keep their fingerprint only.

## When it can work

The publisher put yesterday's files out between 07:26 and 11:40 UTC on 162 of 183 days (June to
November 2026; judged by each file's last change, so a later correction looks like a late file). On
the other 21 days there is no decision: the last weights stay, and the day is scored with them.
GitHub starts jobs hours late, so the workflow is started every hour. The first start between 06:00
and the deadline does the work; the others stop within seconds.

If the publisher refuses GitHub's machines (HTTP 401, 403 or 451), the job stops. Its terms forbid
getting around that. Whether it does is not known: a manual start of the workflow asks, and
nothing else.

Funding rates of the running month are not out yet, so the mix sees rates rebuilt from the premium.
On the practice years (2025 to November 2026) that scores 1.11, against 1.17 with the real ones.
Each day is scored twice for the same reason: at once, and next month with the published rates.

## What is where

- `*.py`: the mix, byte-for-byte as frozen on 2026-12-22. `FROZEN.json` lists the fingerprints
  (`perp_gym.py`, the simulator that scores, is in `src/grimstrade/`). **Never edit them**: the
  robot refuses to run. Some of their code serves the closed learning project and is not used here.
- `history.json`: how many hours each contract had traded up to 31 August 2026 and for how many USD,
  split into weekends and weekdays, rounded to 4 digits. The mix uses it to leave out contracts that
  sleep at weekends (hidden stocks). It replaces six years of downloads a day. No prices.
- `requirements.txt`: exact package versions with hashes, Python 3.13, kept apart from the repo's own.
- The keeper of the record: `src/grimstrade/perp_trail.py` (append-only check, hash chain, deadline).
  Downloads, arrays and scores: `src/grimstrade/perp_desk.py`. Schedule: `.github/workflows/perp.yml`.

## Check the record yourself

```sh
git worktree add perp-trail origin/perp-trail
uv run python -m grimstrade.perp_trail verify --trail perp-trail
```

This recomputes the chain, checks that no commit ever changed a file, and that each decision was
committed before its deadline. A commit's own clock can be set by hand; GitHub's list of pushes to
the branch (repository page, Activity) cannot.

## Start the record (once, by a person)

```sh
git worktree add --orphan -b perp-trail perp-trail
uv run python -m grimstrade.perp_trail start --trail perp-trail
uv run python -m grimstrade.perp_trail publish --trail perp-trail --message Start
```

Then set the repository variable `PERP_TRAIL` to `on` (Settings, Secrets and variables, Actions,
Variables), and protect the branch against force pushes and deletion (Settings, Rules). Any other
value of the variable switches it off again. To stop for good, leave the branch as it is.

## Source

Binance Vision, data.binance.vision, CC BY-NC-SA 4.0 plus terms of its own. Not endorsed by it. The
files are used and thrown away with the machine: never in this repo, the record, a cache or an
artifact. Weights and scores are derived from them, so they carry the same licence.
