#!/bin/bash
set -eu
export XDG_CACHE_HOME=$PWD/.cache
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
python3 movie.py movie "$2" "$3" "cuts/$1new.mp4" veryfast "${4:-17.6}" >cuts/$1.log 2>&1
mv "cuts/$1new.mp4" "cuts/$1.mp4"
echo completed "$1"
