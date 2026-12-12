#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p sound frames cuts
python3 prepare_dialogue.py
python3 textures.py
python3 glyph.py
bash build.sh
python3 mix.py
bash produce.sh 01   0      8
bash produce.sh 02   8     22
bash produce.sh 03  22     30
bash produce.sh 04a 30     40
bash produce.sh 04b 40     48
bash produce.sh 05  48     54
bash produce.sh 06  54     64
bash produce.sh 07a 64     72
bash produce.sh 07b 72     78
bash produce.sh 07c 78     84
bash produce.sh 08a 84     94
bash produce.sh 08b 94    104.5
bash produce.sh 09 104.5  114
bash produce.sh 10 114    120
bash recode.sh
bash validate.sh
