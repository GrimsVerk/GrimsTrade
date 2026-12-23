# Handover: day-ahead load forecasts for Dutch grid stations

**The project's one look was taken on 23 December 2026: pass. See the last section of `PROGRESS.md`. The text below
is the state before that work and is kept as it was.**

Written 23 December 2026 for an agent that knows nothing of the first session. Paths are relative to
the repository. `$GRID_DATA` is a data folder of your choice, outside the repository.

## Goal and pass rule

Forecast the load of 55 Dutch stations, transformers, solar and wind parks a day ahead, better than
the public record, on OpenSTEF's public "Liander 2024" benchmark with its own unchanged scoring code.
Lower is better. The number that counts is `rCRPS_sample_weighted`, the mean over the 55 stations.

1. Reproduce both published scores: **0.067** (OpenSTEF's best trained model, its "ensemble") and
   **0.054** (Chronos-3 small, used as it comes).
2. Reach **0.049 or lower**, from forecasts that could have been made at 06:00 UTC the day before.
3. Say how many extra megawatts each station could take without passing its limit more often.

Checkpoint: both published scores reproduced and our first score beside them. Stop rule: if two days
of work cannot get below 0.054 on all 55 stations, publish the comparison and stop. The real test is
2025 and 2026 data that nobody here has. A request for it is drafted; only the owner may send it.

Read `grid/PROTOCOL.md` first. It fixes the rules that were set before any data was seen. Then
`AGENTS.md`. An independent critic is checking this code; the coordinator will pass on the findings.
**Do not start lists 4 and 5 below before you have them.**

## Stations that stay closed

19 stations are for development, 36 are held back. `dev_keys()` in `grid/gridlib.py` decides which,
and `--dev` restricts a script to the 19. Do not score, plot or print anything for the other 36 until
the final design is frozen. Then score all 55 once.

One slip to report at the end: six held-back stations were already looked at, for Chronos-3 tiny
only: SS Harlingen (feeder), OS Doetinchem and RS Surhuisterveen (transformers), and the wind parks
Dronten, Leeuwarden and Arnhem Nijmegen. Trial `t0` was scored on four of them (all but Harlingen and
Leeuwarden). It is in `grid/tries.jsonl` with stations "all", which there means the 8 stations ready at
the time, not 55. No choice was based on it. Report the 30 untouched stations separately as well.

## What is known (all practice scores, full year from 1 March to 31 December 2024)

Neither published score is reproduced yet. Published for all 55: tiny 0.057, mini 0.056, small 0.054,
base 0.055; tiny to small therefore gains about 5%. The 19 development stations are easier than the
55, so never compare a score below with a published one.

| On the 19 development stations | Score |
|---|---|
| Chronos-3 tiny, as it comes (benchmark's own code) | 0.05275 |
| Chronos-3 tiny, tilted toward peaks ("lean") | 0.05046 |
| + tree model on every quantile, trained on 25 stations (`t1`; benchmark's own code) | 0.04961 |
| + one tree model that shifts all quantiles, half strength, trained on 19 (`trials/mean_shift.py`, 31 leaves) | 0.04980 |

- **Tilting** (`lean` in `stack.py`) gave 3.6% on 23 stations (0.0593 to 0.0572). The metric weighs
  quarter-hours by the size of the outcome, so the best forecast is not the honest one. It makes the
  unweighted score worse. Always report Chronos-3 + tilt as its own rival, and ours without tilt.
- **History length matters.** On every third day, 14 or 15 development stations: 14 days 0.0590,
  28 days 0.0565, 60 days 0.0548 (tilted). Averaging the three was worse than 60 days alone. The
  model takes up to 341 days; OpenSTEF's published run stops at 60. The data starts on 1 January
  2024, so a longer history only helps later in the year. Not measured yet: this is deciding test 1.
- **The correction gives only 1 to 2% so far.** From 0.054, tilt should give about 0.052; 0.049 needs
  about 6% more. First session's guess: an even chance.
- The mean-shift trials all landed between 0.0498 and 0.0503. Half strength beat full strength each
  time. More tuning of that kind looks pointless; new information or a different learner is needed.
- Error is spread over many days (the worst 5% of days hold 14 to 24% of it). Wind parks and
  OS Middenmeer (0.105) are worst.
- Tomorrow's prices are published after 06:00, so they may not be used. `market.py` forecasts them
  instead: average miss 18 euro, against 27 for yesterday's price. No scored model has used it yet.
- Our quick scorer (`fast_scores`) gives the same numbers as the benchmark's own code to five decimals, on
  real data, for all 19 development stations: `grid/results/tiny-dev.json`. Not yet checked: that our cheap
  way of making the forecasts (06:00 only, half precision) matches the benchmark's own (list 2).
- OpenSTEF publishes no forecasts and no scores per station; checked in its repository and on its
  Hugging Face page. It does publish a box plot of the **unweighted** rCRPS
  (`docs/source/images/guides/liander2024_rcrps_by_group.png` in its repository). Each park group has five
  members, so the plot shows all five values. Read off by eye for its ensemble: solar 0.043, 0.044,
  0.045, 0.048, 0.055; wind 0.069, 0.075, 0.079, 0.086, 0.093. Rerunning the ten parks (2 core-hours)
  therefore checks the ensemble well without the other 45 (9 core-hours).

## Set up

Needs an x86 machine, best with Intel AMX (`grep amx_bf16 /proc/cpuinfo`; without it Chronos-3 takes about
twice as long), 16 GB of memory, 15 GB of disk, and the hosts github.com, pypi.org, huggingface.co and
us.aws.cdn.hf.co.

```
bash grid/setup.sh ../grid-data          # written from the steps taken, never run start to finish
export GRID_DATA=$(realpath ../grid-data) PYTHONPATH=$PWD/grid PATH=$(realpath ../grid-data)/venv/bin:$PATH
```

Licence: the dataset is CC BY 4.0. Credit Liander, Open-Meteo, ENTSO-E and Energiedatawijzer on any
page. Downloaded data and forecasts never go into git or onto a page; averages and scores may.

## Next commands, in order

No shared queue here: `grid/queue.sh` runs a list with four jobs at once, one core each, and carries on
where it stopped. Run it in the background; logs are in `$GRID_DATA/jobs/logs`.

```
bash grid/queue.sh grid/jobs/1-tiny.txt      # 0.8 core-hours: tiny on the 19 stations
bash grid/queue.sh grid/jobs/2-check.txt     # 0.8: our scorer and forecasts against the official ones
bash grid/queue.sh grid/jobs/3-decide.txt    # about 4 (estimate): the tests that decide on 0.049
python grid/trials/blend.py c3t-base c3t-c120 c3t-base+c3t-wide c3t-base+c3t-nb   # dev only, tilted
# --- wait here for the critic's findings ---
bash grid/queue.sh grid/jobs/4-openstef.txt  # 2: OpenSTEF's ensemble on ten parks (includes held-back ones)
bash grid/queue.sh grid/jobs/5-small.txt 3   # 13: Chronos-3 small, all 55 stations, every day
python grid/zscore.py save c3s-base && python grid/official.py score zs-c3s-base   # reproduces 0.054?
```

Lists 4 and 5 touch held-back stations with the published models only. That is needed to reproduce
their scores. Do not look at the scores per held-back station while you still tune ours.

How to read the deciding tests:
1. History: compare `c3t-c120` and `c3t-c300` with `c3t-base` using `python grid/zscore.py A B --common --dev`.
   Worth it if 120 days gains 1.5% or more. It then doubles the 13 hours for small (300 days: about five
   times), so the longer run could cover only days from about April on: before that there is no more history.
2. Inner state: `nn-hidden` against `nn-plain`. If it gains, small's inner state is saved by the same run,
   at no extra cost.
3. Inputs and averaging: `blend.py` above, and `trees-19` against the 0.0498 in the table.
If 1 and 2 both give nothing, 0.049 is unlikely. Say so plainly.

After that: freeze the design, train the correction on all 55 stations (allowed: only past outcomes of
other stations are used), average different learners, write the forecasts with `save_run`, score once with
`python grid/official.py score NAME`, then `python grid/headroom.py RUN1 RUN2 ...` for the megawatts. Our
own model's runs are written by `train.py` and `nn.py` under the `--name` you give.

## Core-hours per job (measured unless marked)

| Job | Core-hours |
|---|---|
| Tiny, 60 days: 0.40 to 0.48 core-seconds per station-day; 19 stations | 0.8 |
| Small, 60 days: 2.8 core-seconds per station-day; 55 stations | 13 |
| OpenSTEF ensemble: about 12 minutes per station (estimated from a made-up station) | 11 for 55 |
| Tree correction, 25 stations, 11 refits | 0.2 |
| Tree correction, 55 stations | 0.5 (estimate) |
| Official scoring: about 6 core-seconds per station | 0.1 for 55 |

## Traps

- **The speed-up is not bit-identical.** `--engine mix` (the default) runs the large matrix products in half
  precision. Against full precision the output moved by 0.1% of a station's range or less, and the error by
  about 0.0001 (0.00015 at most), on four stations. Half precision everywhere (`--engine ov`) ruins the forecast: never
  use it. `--engine ov32` is exact and twice as slow. For the claim of reproducing 0.054, run a few
  stations with `ov32` or `official.py chronos-3-small` too.
- **Memory.** Small needs about 3.6 GB at batch 1 and passed 6 GB at batch 2. On 16 GB run at most 3
  at once. Loading two copies in one program reached 11 GB.
- `--days-part k/n` saves every n-th day as `NAME.k`; the loader joins all parts of a name. Never keep
  `NAME` and `NAME.k` of the same name side by side: days would count twice.
- Solar and wind parks report two days late and are scaled to 0..1. The `avail` column carries this. Their
  results have no megawatts.
- The dataset's limits are not real. They are the 98th and 2nd percentile of the year's own load, so every
  station passes them about 2% of the time by construction. Say this next to every megawatt.
- Wind speeds are in km/h. The folders `weather_measurements` and `weather_forecasts` carry no time of
  publication: do not use them.
- The first correction appears after 21 days of outcomes; before that our forecast is the tilted
  zero-shot one.
- The 2024 data is public and Chronos-3 was trained on data up to January 2025. Its source list does not
  name Liander, but the first session did not read the list to its end.
- A data folder with "synth" in its name is treated as made-up data: nothing is logged in `tries.jsonl`.

## Still to do besides the scores

- Every model tried is a line in `grid/tries.jsonl`. Commit it, and count the tries in the report. The
  comparison of history lengths was not logged there: add it.
- The private page is not started. It should show the scores beside both rivals, let the owner pick a
  station type and a risk and see the megawatts offered, say what failed, credit the sources, and ask for
  the 2025 and 2026 data.
- The repository's full checks (`uv sync && uv run ruff check . && uv run ruff format --check . && uv run mypy
  && uv run pytest`) have not been run on this branch. `ruff` on `grid/` passes.
- `headroom.py` has only run on made-up data, and was changed since.
- `nn.py` has not finished a run on real data; it trained without errors for nine refits.

## Trial scripts (`grid/trials/`)

`mean_shift.py ZS TAG [CONFIG ...]`, `blend.py RUN RUN+RUN ...` (both development stations only),
`where_errors.py RUN` (prints every station that has forecasts, so only use it on a run made with `--dev`),
`same_forecast.py SIZE asis ENGINE ...` (do two engines give the same forecasts?).

## Running on a graphics card, or on a processor without AMX

For a machine with 20 free threads, 10 GB of memory and a graphics card with about 15 GB.

**What the speed-up means there.** `mix`, the default engine, gains only from half-precision matrix units (AMX;
AVX512-BF16 may help a little, not measured). Look for `amx_bf16` or `avx512_bf16` in `/proc/cpuinfo`. Without
either, pass `--engine ov32 --threads N`. The core-hour figures above were measured with AMX and do not hold.
Memory is the limit on the processor, not threads: at full precision small also peaks near 3.6 GB, so run one
or two at a time with more `--threads` each. `queue.sh` runs four jobs at once by default: pass a lower
number for lists that run Chronos-3. The job lists carry no engine: add `--engine ...` to their lines.

**The card.** `--engine cuda` runs the same network file in ONNX Runtime at full precision. It needs an NVIDIA
card with a driver new enough for CUDA 13 (`nvidia-smi` shows the version). It has NOT been run: there was no
card here. On another make of card it will not work as it is. The scripts are for Linux; on Windows use WSL2.

```
uv pip uninstall --python $GRID_DATA/venv/bin/python onnxruntime     # both packages fill the same folder
uv pip install --python $GRID_DATA/venv/bin/python "onnxruntime-gpu[cuda,cudnn]" onnx
python grid/trials/same_forecast.py tiny asis cuda --batch 16        # quick look first
python grid/trials/same_forecast.py small asis cuda --batch 16       # must end in PASS
python grid/zeroshot.py --size small --engine cuda --dev --out c3s-base --minutes 600
```

- `asis` is ONNX Runtime with the published file on the processor. That is the yardstick, not `ov32`.
- `same_forecast.py` compares six days on four development stations. PASS allows an average difference of
  0.15% of the station's range and 0.00015 in the error. Full precision on the card should be far inside
  that: expect a largest difference around 0.00001, and find out why if it is much more.
- Measured on the processor with tiny, against `asis`: the extra output (`ort`) changes nothing, also with
  batches of 7 and two threads; `ov32` differs by 0.000002 at most; `mix` by 0.1% of the range on average and
  1.6% at worst, and **`mix` fails** on one of the four (the wind park: its error moves by 0.00015, just over
  the line). So use `cuda` or `ov32` for any score that is published. The same comparison for small was
  still running when this was pushed; the coordinator has the outcome.
- PASS shows that the engines agree. It does not show that our inputs equal the benchmark's own. For that,
  run `official.py chronos-3-tiny` on a feeder, a transformer and a wind park (`2-check.txt` has the feeder).
- The program stops if ONNX Runtime falls back to the processor at the start. Still watch `nvidia-smi`.
- One job at a time on the card. Start at `--batch 16` (64 rows), then double while memory allows; repeat the
  test with the batch size you settle on.
- A later `uv sync` or `setup.sh` puts the processor package back: repeat the first two lines.

**Bug found and fixed in this commit.** With `mix`, a last batch shorter than the others was computed in half
precision throughout, with errors of several percent. It touched the last two days (30 and 31 December) of
stations run in batches of 4, so only the tiny runs behind the scores above, by a hair. Small ran in batches
of 1 and was not touched. Short batches are now filled up. Delete tiny forecasts made with older code.

**Files used so far.** Repository `OpenSTEF/chronos-3-onnx`, commit `7b654706722285d2df1b00eed64c39b310157d31`.
SHA-256: tiny `c9bb5cf2c8e47f9190b5a7c0e17dcee6f2f7cf1a1555f640f32529845df3b8bd`, small
`31303573c6c8cc82416bb007ba42b4210c3f0cfa4c56a3714f6dab328fe6b514`..
