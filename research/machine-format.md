# World files for the testing machine (machine-1)

A *world* is one whole research programme with hidden answers. Any program may write worlds; the
scoring command reads them. Made-up data only.

    uv run python research/lib/machinescore1.py score DIR --json OUT.json

`DIR` holds two files per world. The part of the name before the last `-` is the group: worlds of
one kind are reported together (`calm-0000`, `calm-0001`, ...). About 200 worlds per group give a
gain to within roughly a fifth; a world takes about two seconds.

## `NAME.npz`: what the rules may see

| Array | Shape | Meaning |
|---|---|---|
| `budget` | scalar | leg tests that may be run (today's programme: 134) |
| `ideas` | (ideas, 4), float | `parent`, `family`, `open_t`, `hold` |
| `legs` | (legs, 6), int | `idea`, `leg`, `market`, `start`, `months`, `fresh` |
| `x`, `y` | (sum of months), float16 or wider | the legs' monthly input and outcome, end to end in the order of `legs` |

- `parent`: -1 for an idea in the queue from the start, in order of arrival. Otherwise the row
  number of an earlier idea: the idea is a follow-up, and exists only once the first test run on
  its parent gave a house t of at least `open_t`. This is how ideas depend on earlier results.
- `family`: one number per mechanism. Siblings and follow-ups share it. Finds are counted once per
  family.
- `hold`: 1, or 12 for a gate that judged overlapping yearly outcomes.
- `leg`: 0, 1, 2 ... in order. Leg 0 is the test today's rules run first; leg 1 is today's
  replication.
- `fresh`: 1 if no study and no earlier idea used these outcomes. 0 means the leg may flatter the
  idea. Follow-ups have `fresh` 0 on leg 0, because the parent's result inspired them.
- Two legs with equal `market`, `start` and `months` share their outcomes' noise.
- The predicted sign is always plus: flip `x` if an idea predicts a fall.
- `y` is the outcome of month m, already lined up with the `x` known before it. At least 48 months.

## `NAME.truth.npz`: the answers

`real` (one per idea, 0 or 1) and `ir` (yearly information ratio of holding `x`, 0 for a false
idea). The command opens these only after every rule has run on every world.

## Making worlds with the generator here

    uv run python research/lib/machinesim1.py make DIR KIND N SEED [knob=value ...]

Kinds and knobs are the `KINDS` and `BASE` tables in `research/lib/machinesim1.py`: share real,
effect size, overlap, slow noise, spare legs, picked-over legs, follow-ups. For a sealed test,
choose knobs and a seed the designer has not been told.
