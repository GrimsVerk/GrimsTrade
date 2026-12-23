#!/usr/bin/env bash
# Sets up a fresh machine: sh grid/setup.sh DATA_FOLDER   (about 2.5 GB, 5 to 10 minutes)
# Needs: uv, git, and access to github.com, pypi.org, huggingface.co, us.aws.cdn.hf.co.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; cd "$1"; export GRID_DATA=$PWD
mkdir -p src
[ -d src/openstef ] || git clone -q https://github.com/OpenSTEF/openstef.git src/openstef
git -C src/openstef checkout -q 14c1cf453684cade18d060bbda092f7fa11a32e1
[ -d venv ] || uv venv -q --python 3.12 venv
(cd src/openstef && UV_PROJECT_ENVIRONMENT=$GRID_DATA/venv uv sync -q --frozen --no-default-groups --group features-cpu)
uv pip install -q --python venv/bin/python openvino==2026.5.1 jax==0.12.2 onnx pytest
export PYTHONPATH=$here; p=venv/bin/python
$p "$here/fetch.py" data
for s in tiny small; do $p "$here/fetch.py" model $s; done
# convert each model once now: jobs that start together would otherwise all convert it and fail
$p -c "import openvino as ov, zeroshot as z; [z.ir_file(ov.Core(), str(z.DATA / f'models/chronos-3-{s}/chronos-3-{s}.onnx')) for s in ('tiny', 'small')]"
$p "$here/table.py"; $p "$here/market.py"      # inputs per station, tomorrow's price forecast
$p -m pytest -q "$here/test_leak.py"
echo "ready: export GRID_DATA=$GRID_DATA PYTHONPATH=$here"
