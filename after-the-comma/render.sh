#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p sound frames cuts
python3 prepare_dialogue.py
python3 score.py
bash cut.sh 01 0 17.5
bash cut.sh 02 17.5 37.5
bash cut.sh 03 37.5 63.75
bash cut.sh 04 63.75 87.5
bash cut.sh 05 87.5 120
bash assemble.sh
