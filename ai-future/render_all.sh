#!/bin/bash
# Run from the project root. Captions and final voices are included; no neural model download needed.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work mix deliver text
python3 prepare_dialogue.py
python3 scripts/type.py
bash scripts/build.sh
bash scripts/render.sh 0 1800 act1
bash scripts/render.sh 1800 3900 act2
bash scripts/render.sh 3900 6600 act3
bash scripts/render.sh 6600 8700 act4
bash scripts/render.sh 8700 11400 act5
OPENBLAS_NUM_THREADS=1 python3 scripts/sound.py >work/mixlog
bash scripts/finish.sh
python3 scripts/verify.py
