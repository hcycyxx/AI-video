#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work delivery
python3 prepare_dialogue.py
export OPENBLAS_NUM_THREADS=1
python3 tools/atlas.py
cp assets/Lumen07.mesh work/geometry.bin
python3 tools/dialog.py
python3 tools/score.py
ffmpeg -v error -i work/mix.wav -af volume=-1.35dB -c:a aac -b:a 256k -y work/mix.m4a
bash tools/poster.sh
bash tools/build.sh
bash tools/frames.sh 0 2880 A
bash tools/frames.sh 2880 6510 B
bash tools/frames.sh 6510 10920 C
bash tools/mux.sh
python3 tools/quality.py
