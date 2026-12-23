#!/usr/bin/env bash
# bash grid/queue.sh grid/jobs/1-check.txt [JOBS_AT_ONCE]
# Runs a list of jobs, one core each, several at once (default 4). A line is: NAME | COMMAND
# Finished jobs are remembered in $GRID_DATA/jobs/done, so the same call carries on after a stop.
# GRID_FIRST_CORE=4 gives each job a core of its own from core 4 on. Without it OpenVINO puts every job on
# the same core, and two jobs each run at half speed. Two queues at once: give each its own range.
# Exit code 75 means "progress saved, not finished": the job is started again at once.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); list=$(realpath "$1"); n=${2:-4}
: "${GRID_DATA:?set GRID_DATA to the data folder first}"
export here GRID_DATA PYTHONPATH=$here PATH=$GRID_DATA/venv/bin:$PATH HF_HUB_DISABLE_XET=1 PYTHONWARNINGS=ignore
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENSTEF_MLFLOW_STORAGE=false
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
mkdir -p "$GRID_DATA/jobs/done" "$GRID_DATA/jobs/logs"; cd "$here/.."
one() {
  name=$(echo "${1%%|*}" | xargs); cmd=${1#*|}; log=$GRID_DATA/jobs/logs/$name.log
  [ -e "$GRID_DATA/jobs/done/$name" ] && { echo "done before: $name"; return; }
  pin=(); [ -n "${GRID_FIRST_CORE:-}" ] && pin=(taskset -c $((GRID_FIRST_CORE + SLOT)))
  while :; do
    echo "start $(date +%T)" >> "$log"; "${pin[@]}" bash -c "$cmd" >> "$log" 2>&1; rc=$?
    echo "end $(date +%T) rc=$rc" >> "$log"; [ $rc = 75 ] || break
  done
  [ $rc = 0 ] && touch "$GRID_DATA/jobs/done/$name"; echo "$name: rc $rc, log $log"
}
export -f one
grep -v '^ *\(#\|$\)' "$list" | tr '\n' '\0' | xargs -0 --process-slot-var=SLOT -P "$n" -I{} bash -c 'one "$1"' _ {}
