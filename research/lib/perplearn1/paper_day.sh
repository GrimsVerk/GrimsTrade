#!/bin/bash
# The mix's daily paper record. Run once a day between 10:00 and 11:30 UTC. usage: paper_day.sh FOLDER_WITH_DAILY_FILES RECORD_DIR
set -euo pipefail; cd "$(dirname "$0")/.."; py=venv/bin/python; new=tmp/paper_panel
$py code/seal.py "$1"; $py code/extend.py panel "$1" $new 2026-12-01; $py code/paper_day.py $new "$2"; rm -rf $new
