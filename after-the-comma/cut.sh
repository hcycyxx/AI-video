#!/bin/bash
set -eo pipefail
export XDG_CACHE_HOME=$PWD/.cache
export OPENBLAS_NUM_THREADS=1
python3 -u render.py movie "$2" "$3" 24 "cuts/$1.mp4" faster 16 | tee "cuts/$1.log"
